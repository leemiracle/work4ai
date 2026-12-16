# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [chirp/train_tests/frontend_test.py](chirp/train_tests/frontend_test.py)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

Perch is a comprehensive bioacoustics research framework designed for analyzing, classifying, and understanding animal vocalizations, with a primary focus on bird species identification. This system provides end-to-end capabilities for processing raw audio data, training machine learning models, generating embeddings, and performing inference tasks across diverse bioacoustic applications.

This document provides a high-level overview of the Perch system architecture, core capabilities, and main components. For detailed installation and setup instructions, see [Getting Started](#2). For information about specific model architectures, see [Model Architectures](#9). For interactive workflow details, see [Interactive Workflows](#7).

## Core Capabilities

Perch offers four primary capabilities that work together to enable comprehensive bioacoustics research:

| Capability | Description | Key Components |
|------------|-------------|----------------|
| **Model Training** | Train classifiers on 10k+ bird species using taxonomic and soundscape data | `chirp.train.classifier`, `chirp.models.taxonomy_model` |
| **Agile Modeling** | Combine search and active learning to rapidly develop classifiers for novel concepts | `chirp.inference.classify`, Jupyter notebooks |
| **Embedding Generation** | Process large-scale audio datasets to generate searchable embeddings | `chirp.inference.embed_lib`, Apache Beam pipelines |
| **Call Density Estimation** | Statistically estimate the proportion of audio containing target species | `chirp.inference.call_density` |

**System Architecture Overview**

```mermaid
graph TB
    subgraph "Data Processing Layer"
        A[Raw Audio Files]
        B[pipeline.py<br/>Data Pipelines]
        C[audio_utils.py<br/>Audio Processing]
        D[frontend.py<br/>Signal Processing]
        A --> B
        A --> C
        C --> D
    end
    
    subgraph "Model Training Layer"
        E[classifier.py<br/>Training Loops]
        F[configs/<br/>Model Configurations]
        G[models/<br/>Neural Architectures]
        B --> E
        F --> E
        E --> G
    end
    
    subgraph "Inference Layer"
        H[embed_lib.py<br/>Embedding Generation]
        I[classify/<br/>Classification Systems]
        J[zoo/<br/>Pre-trained Models]
        G --> H
        H --> I
        J --> H
    end
    
    subgraph "Evaluation Layer"
        K[eval/<br/>Benchmarking]
        L[metrics.py<br/>Performance Analysis]
        I --> K
        G --> K
        K --> L
    end
    
    subgraph "User Interfaces"
        M[Jupyter Notebooks<br/>Interactive Analysis]
        N[main.py<br/>Command Line Tools]
        O[Dockerfiles<br/>Container Deployment]
    end
    
    H --> M
    I --> M
    E --> N
    K --> N
    N --> O
    M --> O
```

Sources: [README.md:1-136](), [pyproject.toml:1-52](), [chirp/train_tests/frontend_test.py:1-264]()

## Core Data Flow Architecture

The system processes audio through a standardized pipeline from diverse input sources to various inference applications:

**Data Processing Pipeline**

```mermaid
graph LR
    subgraph "Input Sources"
        A1[bird_taxonomy/<br/>Xeno-Canto Audio]
        A2[soundscapes/<br/>Environmental Audio]
        A3[Custom Audio Files]
    end
    
    subgraph "Processing Pipeline"
        B1[librosa_input<br/>Audio Loading]
        B2[frontend.py<br/>Feature Extraction]
        B3[pipeline.py<br/>Data Augmentation]
        B4[tf.train.Example<br/>TFRecord Generation]
    end
    
    subgraph "Model Training"
        C1[TaxonomyModel<br/>Classification]
        C2[HuBERTModel<br/>Self-Supervised]
        C3[SeparationModel<br/>Source Separation]
        C4[export_utils.py<br/>Model Export]
    end
    
    subgraph "Inference Applications"
        D1[embed_lib.EmbedFn<br/>Embedding Generation]
        D2[classify.search<br/>Similarity Search]
        D3[classify.inference<br/>Classification]
        D4[call_density.py<br/>Statistical Analysis]
    end
    
    A1 --> B1
    A2 --> B1
    A3 --> B1
    B1 --> B2
    B2 --> B3
    B3 --> B4
    B4 --> C1
    B4 --> C2
    B4 --> C3
    C1 --> C4
    C2 --> C4
    C3 --> C4
    C4 --> D1
    D1 --> D2
    D1 --> D3
    D1 --> D4
```

Sources: [README.md:19-26](), [pyproject.toml:8-31]()

## Model Architecture Ecosystem

Perch supports multiple model architectures with modular frontend processing and flexible output configurations:

**Frontend and Model Architecture Integration**

```mermaid
graph TD
    subgraph "Frontend Processing"
        F1[Raw Audio Input]
        F2[frontend.STFT<br/>Spectral Analysis]
        F3[frontend.MelSpectrogram<br/>Mel-scale Features]
        F4[frontend.LearnedFrontend<br/>Trainable Features]
        F5[frontend.PCEN<br/>Normalization]
        F1 --> F2
        F1 --> F3
        F1 --> F4
        F3 --> F5
    end
    
    subgraph "Core Models"
        M1[TaxonomyModel<br/>Multi-label Classification]
        M2[HuBERTModel<br/>Self-supervised Learning]
        M3[SeparationModel<br/>Source Separation]
        M4[EfficientNet<br/>Feature Extraction]
        M5[Conformer<br/>Attention + Convolution]
    end
    
    subgraph "Output Heads"
        O1[Species Classification<br/>10k+ bird species]
        O2[Taxonomic Hierarchy<br/>Genus/Family/Order]
        O3[Background Labels<br/>Non-bird sounds]
        O4[Embeddings<br/>Vector representations]
        O5[Separated Audio<br/>Source isolation]
    end
    
    F2 --> M1
    F3 --> M1
    F4 --> M3
    F5 --> M1
    
    M1 --> M4
    M1 --> M5
    M2 --> M5
    M3 --> M4
    
    M1 --> O1
    M1 --> O2
    M1 --> O3
    M1 --> O4
    M3 --> O5
```

Sources: [chirp/train_tests/frontend_test.py:46-78](), [README.md:21-22]()

## User Interfaces and Deployment

Perch provides multiple interfaces to accommodate different user needs and deployment scenarios:

| Interface Type | Primary Use Case | Key Components |
|----------------|------------------|----------------|
| **Jupyter Notebooks** | Interactive analysis and agile modeling | `embed_audio.ipynb`, `agile_modeling.ipynb`, `analysis.ipynb` |
| **Command Line Tools** | Batch processing and training | `chirp.main.py`, `chirp.projects.main` |
| **Docker Containers** | Reproducible deployment | `Dockerfile`, containerized environments |
| **Apache Beam** | Large-scale distributed processing | `embed_lib.py` beam pipelines |

**Deployment Architecture**

```mermaid
graph TB
    subgraph "Interactive Development"
        N1[embed_audio.ipynb<br/>Mass Audio Embedding]
        N2[agile_modeling.ipynb<br/>Search & Active Learning]
        N3[analysis.ipynb<br/>Call Density Analysis]
        N4[colab_utils.py<br/>Google Colab Integration]
    end
    
    subgraph "Production Deployment"
        P1[main.py<br/>CLI Interface]
        P2[Apache Beam<br/>Distributed Processing]
        P3[Docker Container<br/>Reproducible Environment]
        P4[TFLite Export<br/>Mobile/Edge Deployment]
    end
    
    subgraph "Model Serving"
        S1[Kaggle Models<br/>Pre-trained Weights]
        S2[TensorFlow SavedModel<br/>Inference Serving]
        S3[JAX Checkpoints<br/>Research Flexibility]
    end
    
    N1 --> P2
    N2 --> P1
    N3 --> P1
    P1 --> P3
    P2 --> P3
    P3 --> S2
    S3 --> S2
    S1 --> S2
    S2 --> P4
```

Sources: [README.md:33-40](), [README.md:119-136](), [Dockerfile:1-20]()

## Key System Components

The following core modules form the foundation of the Perch system:

- **Data Processing**: `chirp.data.pipeline` handles audio preprocessing and augmentation
- **Model Training**: `chirp.train.classifier` provides training loops for various architectures
- **Inference**: `chirp.inference.embed_lib` generates embeddings at scale using Apache Beam
- **Evaluation**: `chirp.eval` implements benchmarking protocols including the BIRB benchmark
- **Configuration**: `chirp.configs` manages experiment parameters and model presets
- **Export**: `chirp.export_utils` converts models between JAX, TensorFlow, and TFLite formats

For detailed coverage of data processing workflows, see [Data Processing and Datasets](#4). For model training procedures, see [Model Training](#5). For inference and embedding generation, see [Inference and Embeddings](#6).

Sources: [README.md:1-136](), [pyproject.toml:1-52]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [agile_modeling.ipynb](agile_modeling.ipynb)
- [analysis.ipynb](analysis.ipynb)
- [chirp/eval/callbacks.py](chirp/eval/callbacks.py)
- [chirp/inference/call_density.py](chirp/inference/call_density.py)
- [chirp/inference/search/bootstrap.py](chirp/inference/search/bootstrap.py)
- [chirp/inference/tests/call_density_test.py](chirp/inference/tests/call_density_test.py)
- [chirp/train_tests/frontend_test.py](chirp/train_tests/frontend_test.py)
- [embed_audio.ipynb](embed_audio.ipynb)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



This document provides installation instructions and basic setup guidance for the Perch bioacoustics research framework. It covers the essential steps to get Perch running on your system and introduces the primary entry points for different workflows.

For detailed information about specific components, see [Audio Processing Fundamentals](#3), [Model Training](#5), [Inference and Embeddings](#6), and [Interactive Workflows](#7).

## Installation Overview

Perch supports multiple installation methods to accommodate different use cases and environments. The framework is designed to work on Linux systems with optional GPU acceleration.

### Installation Flow

```mermaid
graph TD
    Start["Start Installation"]
    CheckReqs["Check System Requirements"]
    ChooseMethod{"Choose Installation Method"}
    Poetry["Poetry Installation"]
    Docker["Docker Installation"]
    Lightweight["Lightweight Installation"]
    
    PoetrySteps["Install Poetry<br/>Install System Dependencies<br/>poetry install --with jaxtrain"]
    DockerSteps["docker build . --tag perch"]
    LightweightSteps["poetry install<br/>(inference only)"]
    
    Verify["Verify Installation"]
    TestFull["Run Full Test Suite"]
    TestInference["Run Inference Tests"]
    Ready["Ready to Use"]
    
    Start --> CheckReqs
    CheckReqs --> ChooseMethod
    ChooseMethod --> Poetry
    ChooseMethod --> Docker
    ChooseMethod --> Lightweight
    
    Poetry --> PoetrySteps
    Docker --> DockerSteps
    Lightweight --> LightweightSteps
    
    PoetrySteps --> Verify
    DockerSteps --> Verify
    LightweightSteps --> Verify
    
    Verify --> TestFull
    Verify --> TestInference
    TestFull --> Ready
    TestInference --> Ready
```

**Sources:** [README.md:72-136](), [pyproject.toml:1-52](), [Dockerfile:1-20]()

## System Requirements

Perch requires Python 3.10 or 3.11 and runs on Linux systems. GPU acceleration is recommended for training and large-scale inference tasks.

### Required System Dependencies

| Component | Purpose | Installation |
|-----------|---------|--------------|
| `libsndfile1` | Audio file I/O | `sudo apt-get install libsndfile1` |
| `ffmpeg` | Audio format conversion | `sudo apt-get install ffmpeg` |
| Poetry | Package management | `curl -sSL https://install.python-poetry.org | python3 -` |

**Sources:** [README.md:84-95](), [pyproject.toml:13]()

## Installation Methods

### Method 1: Full Installation with Poetry

This is the recommended method for development and training workflows.

```bash
# Install Poetry
curl -sSL https://install.python-poetry.org | python3 -

# Install system dependencies
sudo apt-get install libsndfile1 ffmpeg

# Clone and install
git clone https://github.com/google-research/perch
cd perch
poetry install --with jaxtrain --with nonwindows
```

### Method 2: Lightweight Installation

For inference-only workflows using pre-trained models.

```bash
# Install only core dependencies
poetry install

# Verify inference capabilities
poetry run python -m unittest discover -s chirp/inference/tests -p "*test.py"
```

### Method 3: Docker Installation

For containerized deployment and reproducible environments.

```bash
# Build container
docker build . --tag perch

# Run tests
docker run --rm -t perch python -m unittest discover -s chirp/tests -p "*test.py"
```

**Sources:** [README.md:84-136](), [pyproject.toml:8-48](), [Dockerfile:1-20]()

## Configuration Structure

Perch uses a hierarchical configuration system based on `ml_collections.ConfigDict` for managing different components and workflows.

### Core Configuration Components

```mermaid
graph TB
    subgraph "Configuration System"
        BaseConfig["config_dict.ConfigDict"]
        
        subgraph "Model Configurations"
            ModelConfig["model_config"]
            EmbedConfig["embed_fn_config"]
            TrainConfig["train_config"]
        end
        
        subgraph "Data Configurations"
            DataConfig["source_file_patterns"]
            OutputConfig["output_dir"]
            ShardConfig["shard_len_s"]
        end
        
        subgraph "Inference Configurations"
            InferenceConfig["inference_config"]
            ClassifierConfig["classifier_config"]
        end
    end
    
    BaseConfig --> ModelConfig
    BaseConfig --> EmbedConfig
    BaseConfig --> TrainConfig
    BaseConfig --> DataConfig
    BaseConfig --> OutputConfig
    BaseConfig --> ShardConfig
    BaseConfig --> InferenceConfig
    BaseConfig --> ClassifierConfig
```

**Sources:** [embed_audio.ipynb:111-140](), [agile_modeling.ipynb:111-140]()

## Basic Usage Patterns

### Entry Point Overview

Perch provides multiple entry points for different workflows:

```mermaid
graph LR
    subgraph "Entry Points"
        CLI["chirp.main"]
        Notebooks["Jupyter Notebooks"]
        DirectAPI["Direct API Usage"]
        Docker["Docker Container"]
    end
    
    subgraph "Workflow Types"
        Embedding["Embedding Generation"]
        Training["Model Training"]
        Inference["Classification/Search"]
        Analysis["Analysis & Visualization"]
    end
    
    subgraph "Core Components"
        EmbedLib["embed_lib.EmbedFn"]
        TrainLoop["train.classifier"]
        SearchLib["search.search_embeddings_parallel"]
        ClassifyLib["classify.classify"]
    end
    
    CLI --> Embedding
    CLI --> Training
    Notebooks --> Embedding
    Notebooks --> Inference
    Notebooks --> Analysis
    DirectAPI --> EmbedLib
    DirectAPI --> TrainLoop
    DirectAPI --> SearchLib
    DirectAPI --> ClassifyLib
    
    Embedding --> EmbedLib
    Training --> TrainLoop
    Inference --> SearchLib
    Inference --> ClassifyLib
    Analysis --> ClassifyLib
```

**Sources:** [embed_audio.ipynb:1-267](), [agile_modeling.ipynb:1-900](), [analysis.ipynb:1-362]()

## Quick Start Workflows

### 1. Audio Embedding Generation

The most common starting point is generating embeddings from audio files:

```bash
# Using the embed_audio.ipynb notebook
poetry run jupyter notebook embed_audio.ipynb
```

Key configuration parameters:
- `source_file_patterns`: List of audio file glob patterns
- `model_choice`: Model to use (e.g., 'perch_8', 'birdnet_V2.3')
- `output_dir`: Directory for embedding outputs
- `shard_len_s`: Audio chunk duration (default: 60 seconds)

### 2. Interactive Search and Classification

After generating embeddings, use the agile modeling workflow:

```bash
# Using the agile_modeling.ipynb notebook
poetry run jupyter notebook agile_modeling.ipynb
```

This workflow supports:
- Query-based search using audio examples
- Active learning for custom classifier training
- Integration with pre-trained models

### 3. Analysis and Call Density Estimation

For analyzing results and estimating call densities:

```bash
# Using the analysis.ipynb notebook
poetry run jupyter notebook analysis.ipynb
```

**Sources:** [embed_audio.ipynb:36-267](), [agile_modeling.ipynb:36-900](), [analysis.ipynb:22-362]()

## Verification and Testing

### Test Suite Structure

| Test Category | Command | Purpose |
|---------------|---------|---------|
| Core Tests | `poetry run python -m unittest discover -s chirp/tests -p "*test.py"` | Basic functionality |
| Inference Tests | `poetry run python -m unittest discover -s chirp/inference/tests -p "*test.py"` | Inference workflows |
| Training Tests | `poetry run python -m unittest discover -s chirp/train_tests -p "*test.py"` | Training components |

### Basic Setup Verification

```bash
# Test core audio processing
poetry run python -c "from chirp import audio_utils; print('Audio utils loaded successfully')"

# Test embedding functionality
poetry run python -c "from chirp.inference import embed_lib; print('Embedding lib loaded successfully')"

# Test model zoo
poetry run python -c "from perch_hoplite.zoo import model_configs; print('Model configs loaded successfully')"
```

**Sources:** [README.md:97-117](), [chirp/train_tests/frontend_test.py:1-264](), [chirp/inference/tests/call_density_test.py:1-190]()

## Next Steps

After completing the basic setup:

1. **For Audio Processing**: See [Audio Processing Fundamentals](#3) for detailed information about signal processing components
2. **For Model Training**: See [Model Training](#5) for training custom models
3. **For Embedding Generation**: See [Embedding Generation](#6.1) for large-scale processing
4. **For Interactive Workflows**: See [Interactive Workflows](#7) for step-by-step notebook guides
5. **For Evaluation**: See [Model Evaluation](#8) for benchmarking and metrics

The [Configuration System](#10) documentation provides detailed information about customizing system behavior for specific use cases.

**Sources:** [README.md:1-136](), [embed_audio.ipynb:1-267](), [agile_modeling.ipynb:1-900]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [chirp/train_tests/frontend_test.py](chirp/train_tests/frontend_test.py)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



This document covers the installation and setup procedures for the Perch bioacoustics research framework. It provides detailed instructions for dependency management, environment configuration, and verification procedures required to run Perch locally or in containerized environments.

For information about using Perch after installation, see [Quick Start Guide](#2.2). For advanced configuration and model training setup, see [Model Training](#5).

## Installation Methods Overview

Perch supports two primary installation approaches: Poetry-based local installation and Docker containerization. The framework requires Python 3.10 or 3.11 and several system-level audio processing libraries.

### Installation Flow Architecture

```mermaid
graph TD
    A[Start] --> B["Check Python Version"]
    B --> C{"Python >=3.10,<3.12?"}
    C -->|No| D["Install Compatible Python"]
    C -->|Yes| E["Choose Installation Method"]
    D --> E
    E --> F["Poetry Installation"]
    E --> G["Docker Installation"]
    
    subgraph "Poetry Path"
        F --> H["Install Poetry"]
        H --> I["Install System Dependencies"]
        I --> J["poetry install"]
        J --> K["Select Dependency Groups"]
        K --> L["Run Tests"]
    end
    
    subgraph "Docker Path"
        G --> M["docker build"]
        M --> N["Container Ready"]
        N --> O["Run Tests in Container"]
    end
    
    L --> P["Installation Complete"]
    O --> P
```

Sources: [README.md:72-136](), [pyproject.toml:13](), [Dockerfile:1-20]()

## Poetry-Based Installation

Poetry is the primary dependency management tool for Perch, providing reproducible builds and virtual environment isolation.

### System Requirements

Before installing Perch, ensure your system has the required dependencies:

| Component | Requirement | Purpose |
|-----------|-------------|---------|
| Python | >=3.10,<3.12 | Core runtime |
| Poetry | Latest | Package management |
| libsndfile1 | System package | Audio file I/O |
| ffmpeg | System package | Audio processing |

### Installation Steps

1. **Install Poetry**
   ```bash
   curl -sSL https://install.python-poetry.org | python3 -
   ```

2. **Install System Dependencies**
   ```bash
   sudo apt-get install libsndfile1 ffmpeg
   ```

3. **Install Perch Dependencies**
   
   Full installation with training capabilities:
   ```bash
   poetry install --with jaxtrain --with nonwindows
   ```
   
   Lightweight installation for inference only:
   ```bash
   poetry install
   ```

The `jaxtrain` group includes additional dependencies for model training, while the `nonwindows` group contains platform-specific packages that may not build on Windows systems.

Sources: [README.md:84-95](), [pyproject.toml:33-48]()

### Dependency Groups Configuration

```mermaid
graph LR
    subgraph "pyproject.toml Configuration"
        A["main group"] --> B["Core Dependencies"]
        C["jaxtrain group"] --> D["Training Dependencies"]
        
        B --> E["apache-beam[gcp]"]
        B --> F["tensorflow"]
        B --> G["jax"]
        B --> H["flax"]
        B --> I["pandas[gcp]"]
        
        D --> J["tensorflow-io"]
        D --> K["tensorflow-datasets"]
        D --> L["scenic"]
        D --> M["aqtp"]
        D --> N["ratelimiter"]
    end
    
    subgraph "Installation Commands"
        O["poetry install"] --> B
        P["poetry install --with jaxtrain"] --> B
        P --> D
    end
```

Sources: [pyproject.toml:8-48]()

## Docker-Based Installation

Docker provides a containerized environment that eliminates system-specific dependency issues.

### Docker Setup Process

1. **Clone Repository**
   ```bash
   git clone https://github.com/google-research/perch
   cd perch
   ```

2. **Build Container**
   ```bash
   docker build . --tag perch
   ```

3. **Run Container**
   ```bash
   docker run --rm -t perch python -m unittest discover -s chirp/tests -p "*test.py"
   ```

### Docker Environment Architecture

```mermaid
graph TD
    subgraph "Dockerfile Build Process"
        A["FROM python:3.11"] --> B["Install Poetry"]
        B --> C["Install System Dependencies"]
        C --> D["Copy Application Code"]
        D --> E["poetry install"]
        E --> F["Set Entry Point"]
    end
    
    subgraph "Runtime Environment"
        G["Container Start"] --> H["poetry run"]
        H --> I["Python Scripts"]
        H --> J["Jupyter Notebooks"]
        H --> K["Test Suites"]
    end
    
    F --> G
```

The Docker configuration uses Python 3.11 as the base image and installs all dependencies in a controlled environment. The `ENTRYPOINT` is set to `poetry run`, allowing direct execution of Python commands within the containerized environment.

Sources: [Dockerfile:1-20](), [README.md:119-134]()

## Dependency Management

Perch uses Poetry's lock file mechanism to ensure reproducible builds across different environments.

### Key Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `apache-beam[gcp]` | ^2.50.0 | Large-scale data processing |
| `tensorflow` | ^2.19 | Deep learning framework |
| `jax` | ^0.6 | Numerical computing |
| `flax` | ^0.10 | Neural network library |
| `perch_hoplite` | git | Audio processing utilities |

### Version Constraints

The `pyproject.toml` file specifies version constraints to ensure compatibility:

- Python version locked to `>=3.10,<3.12` for JAX compatibility
- TensorFlow and TensorFlow-IO versions must be synchronized
- Optional dependencies grouped by functionality

Sources: [pyproject.toml:8-48](), [poetry.lock:1-50]()

## Testing Installation

Verify your installation by running the test suites:

### Core Tests
```bash
poetry run python -m unittest discover -s chirp/tests -p "*test.py"
```

### Inference Tests
```bash
poetry run python -m unittest discover -s chirp/inference/tests -p "*test.py"
```

### Docker Tests
```bash
docker run --rm -t perch python -m unittest discover -s chirp/tests -p "*test.py"
```

The test suites validate core functionality including:
- Audio processing pipeline
- Model inference
- Data loading utilities
- Configuration management

Sources: [README.md:97-117](), [README.md:129-133]()

## Platform-Specific Considerations

### Linux (Recommended)
- Full compatibility with all features
- GPU support available
- Tested in CI/CD pipeline

### Windows
- Use Windows Subsystem for Linux (WSL)
- Omit `--with nonwindows` flag during installation
- Some dependencies may require manual compilation

### macOS
- Installation possible but not officially supported
- Audio dependencies may require additional configuration
- Consider using Docker for consistent environment

### Cloud Environments
- Docker containers work well in cloud VMs
- Google Cloud Platform integration available via `apache-beam[gcp]`
- GPU instances recommended for training workloads

Sources: [README.md:74-81](), [pyproject.toml:92-94]()

## Troubleshooting

### Common Issues

1. **Poetry Installation Fails**
   - Ensure Python 3.10+ is installed
   - Check PATH configuration for Poetry

2. **Audio Dependencies Missing**
   - Install libsndfile1 and ffmpeg via system package manager
   - Verify library linking with `ldconfig`

3. **JAX GPU Support**
   - Install appropriate CUDA drivers
   - Verify GPU compatibility with JAX documentation

4. **TensorFlow Version Conflicts**
   - Ensure TensorFlow and TensorFlow-IO versions are synchronized
   - Check compatibility matrix in dependency documentation

### Verification Commands

```bash
# Check Python version
python --version

# Verify Poetry installation
poetry --version

# Test audio library access
python -c "import librosa; print('Audio libraries OK')"

# Verify JAX installation
python -c "import jax; print(f'JAX devices: {jax.devices()}')"
```

Sources: [README.md:74-95](), [pyproject.toml:37-40]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agile_modeling.ipynb](agile_modeling.ipynb)
- [analysis.ipynb](analysis.ipynb)
- [chirp/eval/callbacks.py](chirp/eval/callbacks.py)
- [chirp/inference/call_density.py](chirp/inference/call_density.py)
- [chirp/inference/search/bootstrap.py](chirp/inference/search/bootstrap.py)
- [chirp/inference/tests/call_density_test.py](chirp/inference/tests/call_density_test.py)
- [embed_audio.ipynb](embed_audio.ipynb)

</details>



This guide provides a hands-on introduction to the core Perch workflows using interactive Jupyter notebooks. It covers the essential steps for processing bioacoustic audio data: embedding generation, search-based data labeling, custom classifier training, and analysis.

For detailed installation instructions, see [Installation and Setup](#2.1). For comprehensive coverage of model architectures, see [Model Architectures](#9). For evaluation protocols, see [Model Evaluation](#8).

## Overview

The Perch framework provides three main interactive notebooks that form a complete workflow for bioacoustic analysis:

| Notebook | Purpose | Key Outputs |
|----------|---------|-------------|
| `embed_audio.ipynb` | Mass embedding generation | TFRecord files containing embeddings |
| `agile_modeling.ipynb` | Search, labeling, and custom classifier training | Labeled datasets, trained models |
| `analysis.ipynb` | Inference and statistical analysis | CSV inference results, call density estimates |

## Core Workflow

```mermaid
flowchart TD
    A[Audio Files] --> B["embed_audio.ipynb"]
    B --> C["TFRecord Embeddings"]
    C --> D["agile_modeling.ipynb"]
    D --> E["Labeled Data"]
    D --> F["Custom Classifier"]
    E --> D
    F --> G["analysis.ipynb"]
    G --> H["Inference Results"]
    G --> I["Call Density Analysis"]
    
    J["Query Audio<br/>(Xeno-Canto, Local)"] --> D
    K["Separation Model<br/>(Optional)"] --> D
    
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#bbf,stroke:#333,stroke-width:2px
    style G fill:#bfb,stroke:#333,stroke-width:2px
```

**Workflow Components and Key Classes**

Sources: [embed_audio.ipynb:1-267](), [agile_modeling.ipynb:1-655](), [analysis.ipynb:1-362]()

## Step 1: Audio Embedding Generation

The first step involves processing audio files to generate embeddings using pre-trained models.

### Key Configuration Components

```mermaid
flowchart TD
    A["config.source_file_patterns"] --> B["embed_lib.create_source_infos()"]
    B --> C["embed_lib.SourceInfo objects"]
    C --> D["embed_lib.EmbedFn"]
    D --> E["model_configs.get_preset_model_config()"]
    E --> F["zoo_interface.EmbeddingModel"]
    F --> G["tf_examples.EmbeddingsTFRecordMultiWriter"]
    G --> H["TFRecord files"]
    
    I["Model Selection<br/>perch_8, humpback, etc."] --> E
    J["audio_utils.multi_load_audio_window()"] --> D
```

### Basic Setup

1. **Install and Import Dependencies**
   ```python
   %pip install git+https://github.com/google-research/perch.git
   from chirp.inference import embed_lib
   from perch_hoplite.zoo import model_configs
   ```

2. **Configure Model and Paths**
   - Set `model_choice` (e.g., `'perch_8'`, `'humpback'`, `'multispecies_whale'`)
   - Define `source_file_patterns` as list of audio file globs
   - Set `output_dir` for embedding storage

3. **Initialize Embedding Function**
   The `embed_lib.EmbedFn` class handles model loading and audio processing:
   ```python
   embed_fn = embed_lib.EmbedFn(**config.embed_fn_config)
   embed_fn.setup()
   ```

4. **Process Audio Files**
   Audio files are processed in chunks and embeddings are written to TFRecord format using `tf_examples.EmbeddingsTFRecordMultiWriter`.

Sources: [embed_audio.ipynb:36-175](), [chirp/inference/embed_lib.py](), [perch_hoplite/zoo/model_configs.py]()

## Step 2: Search and Active Learning

Once embeddings are generated, use the agile modeling workflow to search for examples and train custom classifiers.

### Search Bootstrap Architecture

```mermaid
flowchart TD
    A["BootstrapConfig"] --> B["BootstrapState"]
    B --> C["zoo_interface.EmbeddingModel"]
    B --> D["tf_examples.create_embeddings_dataset()"]
    
    E["Query Audio"] --> F["audio_utils.load_audio()"]
    F --> G["project_state.embedding_model.embed()"]
    G --> H["search.search_embeddings_parallel()"]
    
    D --> H
    H --> I["search.TopKSearchResults"]
    I --> J["display.display_paged_results()"]
    J --> K["User Labeling"]
    K --> L["results.write_labeled_data()"]
    
    L --> M["data_lib.MergedDataset"]
    M --> N["classify.train_embedding_model()"]
    N --> O["Custom Classifier Model"]
```

### Key Steps

1. **Load Project State**
   ```python
   bootstrap_config = bootstrap.BootstrapConfig.load_from_embedding_path(
       embeddings_path=embeddings_path,
       annotated_path=labeled_data_path)
   project_state = bootstrap.BootstrapState(bootstrap_config)
   ```

2. **Query Creation**
   - Load audio from various sources (local files, Xeno-Canto IDs, URLs)
   - Optional separation using `separator` models
   - Generate query embeddings using `project_state.embedding_model.embed()`

3. **Execute Search**
   ```python
   results, all_scores = search.search_embeddings_parallel(
       ds, query, top_k=top_k, score_fn=metric)
   ```

4. **Interactive Labeling**
   - Display results using `display.display_paged_results()`
   - User labels examples through interactive widgets
   - Save labeled data using `results.write_labeled_data()`

5. **Train Custom Classifier**
   ```python
   merged = data_lib.MergedDataset.from_folder_of_folders(
       base_dir=labeled_data_path,
       embedding_model=project_state.embedding_model)
   model = classify.train_embedding_model(model, merged, ...)
   ```

Sources: [agile_modeling.ipynb:114-579](), [chirp/inference/search/bootstrap.py:35-228](), [chirp/inference/search/search.py](), [chirp/inference/search/display.py]()

## Step 3: Analysis and Inference

The final step involves running inference on large datasets and performing statistical analysis.

### Inference Pipeline

```mermaid
flowchart TD
    A["Custom Classifier"] --> B["zoo_interface.LogitsOutputHead"]
    B --> C["embeddings_ds"]
    C --> D["classify.write_inference_csv()"]
    D --> E["CSV with Detections"]
    
    F["Validation Setup"] --> G["call_density.prune_random_results()"]
    G --> H["User Validation"]
    H --> I["call_density.ValidationExample"]
    I --> J["call_density.estimate_call_density()"]
    J --> K["Call Density + ROC-AUC"]
    
    L["class_thresholds"] --> D
    M["quantile_bounds"] --> G
```

### Key Operations

1. **Load Custom Classifier**
   ```python
   cfg = config_dict.ConfigDict({
       'model_path': custom_classifier_path,
       'logits_key': 'custom',
   })
   logits_head = zoo_interface.LogitsOutputHead.from_config(cfg)
   ```

2. **Write Inference CSV**
   ```python
   classify.write_inference_csv(
       embeddings_ds=embeddings_ds,
       model=logits_head,
       labels=class_list.classes,
       output_filepath=output_filepath,
       threshold=class_thresholds)
   ```

3. **Call Density Estimation**
   - Sample validation examples across score quantiles
   - User validates examples through interactive display
   - Estimate call density using `call_density.estimate_call_density()`
   - Calculate ROC-AUC using `call_density.estimate_roc_auc()`

Sources: [analysis.ipynb:96-314](), [chirp/inference/call_density.py:1-346](), [chirp/inference/classify/classify.py]()

## Key Classes and Modules

### Core Components

| Class/Module | Purpose | Key Methods |
|--------------|---------|-------------|
| `embed_lib.EmbedFn` | Audio embedding generation | `setup()`, `audio_to_example()` |
| `bootstrap.BootstrapState` | Project state management | `create_embeddings_dataset()` |
| `search.TopKSearchResults` | Search result container | `write_labeled_data()` |
| `data_lib.MergedDataset` | Labeled dataset management | `from_folder_of_folders()` |
| `zoo_interface.EmbeddingModel` | Model interface | `embed()`, `batch_embed()` |
| `call_density.ValidationExample` | Validation data wrapper | `to_search_result()` |

### File System Layout

```
working_dir/
├── embeddings/
│   ├── config.json
│   └── embeddings-*.tfrecord
├── labeled/
│   ├── class_name_1/
│   └── class_name_2/
├── custom_classifier/
│   ├── saved_model.pb
│   └── class_list.csv
├── inference.csv
└── validation_*.csv
```

Sources: [chirp/inference/embed_lib.py](), [chirp/inference/search/bootstrap.py](), [chirp/inference/classify/data_lib.py]()

## Next Steps

- For advanced model training workflows, see [Model Training](#5)
- For large-scale embedding generation using Apache Beam, see [Embedding Generation](#6.1)
- For comprehensive evaluation protocols, see [Model Evaluation](#8)
- For detailed model architecture information, see [Model Architectures](#9)

---

# Page: Audio Processing Fundamentals

# Audio Processing Fundamentals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chirp/audio_utils.py](chirp/audio_utils.py)
- [chirp/models/frontend.py](chirp/models/frontend.py)
- [chirp/tests/audio_utils_test.py](chirp/tests/audio_utils_test.py)

</details>



This page covers the core audio processing utilities, signal processing functions, and frontend models that form the foundation of the Perch bioacoustics framework. These components handle audio loading, feature extraction, and transformation into representations suitable for machine learning models.

For model training workflows that use these audio processing components, see [Model Training](#5). For data pipeline integration, see [Data Processing and Datasets](#4).

## Audio Loading and File Handling

The Perch framework provides comprehensive audio loading capabilities through the `audio_utils` module, supporting multiple audio formats and data sources.

### Supported Audio Sources

```mermaid
graph TB
    subgraph "Audio Sources"
        A[local_files] --> B["load_audio_file()"]
        C[xeno_canto] --> D["load_xc_audio()"]
        E[url_sources] --> F["load_url_audio()"]
    end
    
    subgraph "Format Support"
        G[WAV] --> B
        H[FLAC] --> B
        I[MP3] --> B
        J[OGG] --> B
        K[OPUS] --> B
    end
    
    subgraph "Loading Strategy"
        B --> L["soundfile + librosa"]
        D --> M["requests + temp files"]
        F --> N["requests + temp files"]
    end
    
    subgraph "Output"
        L --> O["jnp.ndarray"]
        M --> O
        N --> O
    end
```

**Audio Loading Functions**

| Function | Purpose | Input | Output |
|----------|---------|--------|--------|
| `load_audio` | General audio loader with format detection | Path/URL/XC ID | Audio array |
| `load_audio_file` | Load from local file with resampling | File path | Audio array |
| `load_xc_audio` | Load from Xeno-Canto database | XC ID (e.g., "xc12345") | Audio array |
| `load_url_audio` | Load from web URL | HTTP URL | Audio array |

### Efficient Audio Window Loading

For processing large audio files or datasets, the framework provides windowed loading capabilities:

```mermaid
graph LR
    subgraph "Single Window Loading"
        A[audio_file] --> B["load_audio_window()"]
        B --> C["load_audio_window_soundfile()"]
        C --> D[audio_segment]
    end
    
    subgraph "Parallel Window Loading"
        E[file_paths] --> F["multi_load_audio_window()"]
        F --> G["ThreadPoolExecutor"]
        G --> H[audio_segments]
    end
    
    subgraph "Parameters"
        I[offset_s] --> B
        J[window_size_s] --> B
        K[sample_rate] --> B
        L[max_workers] --> F
    end
```

**Sources**: [chirp/audio_utils.py:113-175](), [chirp/audio_utils.py:178-243]()

## Core Signal Processing Functions

The audio processing pipeline relies on several fundamental signal processing operations implemented in JAX for efficient computation.

### STFT Implementation

```mermaid
graph TD
    subgraph "STFT Processing Chain"
        A[raw_audio] --> B["stft_tf()"]
        B --> C["window_fn (hann/hamming)"]
        C --> D["tf.signal.stft()"]
        D --> E["matrix_transpose()"]
        E --> F["scaling (* 2/nperseg)"]
        F --> G[complex_spectrogram]
    end
    
    subgraph "Configuration"
        H[nperseg] --> B
        I[noverlap] --> B
        J[nfft] --> B
        K[boundary] --> B
        L[padded] --> B
    end
    
    subgraph "Window Functions"
        M["_WINDOW_FNS"] --> N["hann: tf.signal.hann_window"]
        M --> O["hamming: tf.signal.hamming_window"]
    end
```

**Sources**: [chirp/audio_utils.py:292-368]()

### PCEN Normalization

Per-Channel Energy Normalization (PCEN) is a key preprocessing step for bioacoustic analysis:

```mermaid
graph TB
    subgraph "PCEN Processing"
        A[filterbank_energy] --> B["ema() or ema_conv1d()"]
        B --> C[smoothed_energy]
        A --> D["pcen()"]
        C --> D
        D --> E["(x / (eps + smoothed)**gain + bias)**(1/root) - bias**(1/root)"]
        E --> F[normalized_output]
    end
    
    subgraph "Parameters"
        G[smoothing_coef] --> B
        H[gain] --> D
        I[bias] --> D
        J[root] --> D
        K[eps] --> D
    end
    
    subgraph "EMA Options"
        L["conv_width = 0"] --> M["ema() - scan-based"]
        N["conv_width > 0"] --> O["ema_conv1d() - convolution-based"]
    end
```

**Sources**: [chirp/audio_utils.py:429-496](), [chirp/audio_utils.py:371-394](), [chirp/audio_utils.py:397-426]()

## Frontend Models Architecture

The frontend models transform raw audio into features suitable for downstream processing. All frontends inherit from a common base class and follow consistent interfaces.

### Frontend Class Hierarchy

```mermaid
graph TB
    subgraph "Base Classes"
        A["Frontend"] --> B["features: int"]
        A --> C["stride: int"]
        A --> D["_magnitude_scale()"]
        
        E["InverseFrontend"] --> F["stride: int"]
    end
    
    subgraph "Concrete Frontends"
        A --> G["STFT"]
        A --> H["MelSpectrogram"]
        A --> I["MFCC"]
        A --> J["LearnedFrontend"]
        A --> K["MorletWaveletTransform"]
        A --> L["SimpleMelspec"]
    end
    
    subgraph "Inverse Frontends"
        E --> M["ISTFT"]
        E --> N["InverseLearnedFrontend"]
    end
    
    subgraph "Scaling Configurations"
        O["LogScalingConfig"] --> P["floor, offset, scalar"]
        Q["PCENScalingConfig"] --> R["smoothing_coef, gain, bias, root"]
        S["ScalingConfig"] --> O
        S --> Q
    end
```

### Frontend Processing Pipeline

```mermaid
graph LR
    subgraph "Input Processing"
        A[raw_audio] --> B["shape: (..., time)"]
    end
    
    subgraph "Feature Extraction"
        B --> C["STFT/MelSpec/etc"]
        C --> D["magnitude_spectrogram"]
        D --> E["_magnitude_scale()"]
    end
    
    subgraph "Scaling Options"
        F["LogScalingConfig"] --> G["audio_utils.log_scale()"]
        H["PCENScalingConfig"] --> I["audio_utils.pcen()"]
        E --> G
        E --> I
    end
    
    subgraph "Output"
        G --> J["shape: (..., frames, features)"]
        I --> J
    end
```

**Sources**: [chirp/models/frontend.py:78-121]()

### MelSpectrogram Frontend Implementation

```mermaid
graph TD
    subgraph "MelSpectrogram Pipeline"
        A[audio_input] --> B["jsp.signal.stft()"]
        B --> C["jnp.abs(stfts) ** power"]
        C --> D["magnitude_spectrograms"]
        D --> E["linear_to_mel_weight_matrix()"]
        E --> F["@ mel_matrix"]
        F --> G["_magnitude_scale()"]
        G --> H[mel_spectrogram]
    end
    
    subgraph "Configuration"
        I[kernel_size] --> B
        J[sample_rate] --> E
        K[freq_range] --> E
        L[power] --> C
        M[scaling_config] --> G
        N[nfft] --> B
    end
    
    subgraph "Frame Management"
        O["inputs.shape[-1] % stride == 0"] --> P["stfts[..., :-1]"]
        Q["jnp.swapaxes(stfts, -1, -2)"] --> C
    end
```

**Sources**: [chirp/models/frontend.py:211-268]()

## Audio Analysis and Processing Pipelines

The framework provides specialized functions for audio analysis, including peak detection and noise reduction.

### Peak Detection Pipeline

```mermaid
graph TB
    subgraph "Peak Detection Workflow"
        A[audio] --> B["find_peaks_from_audio()"]
        B --> C["jsp.signal.stft()"]
        C --> D["magnitude_spectrogram"]
        D --> E["linear_to_mel_weight_matrix()"]
        E --> F["mel_spectrograms"]
        F --> G["log_scale()"]
        G --> H["apply_mixture_denoising()"]
        H --> I["find_peaks_from_melspec()"]
        I --> J["scipy_signal.find_peaks_cwt()"]
        J --> K[peak_indices]
    end
    
    subgraph "Parameters"
        L[sample_rate_hz] --> B
        M[max_peaks] --> B
        N[num_mel_bins] --> E
        O[melspec_rate_hz] --> I
    end
    
    subgraph "Peak Filtering"
        P["threshold = mean * 1.5"] --> Q["filter by threshold"]
        R["min_width = 0.5 * fps"] --> S["cwt parameters"]
        T["max_width = 2 * fps"] --> S
        Q --> K
        S --> J
    end
```

### Mixture Denoising Algorithm

```mermaid
graph LR
    subgraph "Noise Estimation"
        A[melspec] --> B["estimate mean + std"]
        B --> C["remove extreme values"]
        C --> D["re-estimate noise params"]
    end
    
    subgraph "Signal/Noise Classification"
        D --> E["classify as signal/noise"]
        E --> F["threshold * noise_std"]
        F --> G["is_signal mask"]
    end
    
    subgraph "Reconstruction"
        G --> H["signal_part = is_signal * x"]
        D --> I["noise_part = is_noise * noise_mean"]
        H --> J["reconstructed = signal_part + noise_part - noise_mean"]
        I --> J
    end
```

**Sources**: [chirp/audio_utils.py:626-721](), [chirp/audio_utils.py:564-604]()

## Integration with Model Training

The audio processing components integrate seamlessly with the model training pipeline through standardized interfaces.

### Frontend-to-Model Integration

```mermaid
graph TD
    subgraph "Data Flow"
        A[raw_audio] --> B["Frontend.__call__()"]
        B --> C["features: (..., frames, channels)"]
        C --> D["TaxonomyModel"]
        C --> E["HuBERTModel"]
        C --> F["SeparationModel"]
    end
    
    subgraph "Frontend Selection"
        G["config.frontend"] --> H["STFT"]
        G --> I["MelSpectrogram"]
        G --> J["LearnedFrontend"]
    end
    
    subgraph "Model Configuration"
        K["model_config"] --> L["frontend_config"]
        L --> M["features, stride, scaling"]
        M --> B
    end
    
    subgraph "Training Pipeline"
        N["train_state"] --> O["apply_fn"]
        C --> O
        O --> P["loss_computation"]
    end
```

### Configuration Integration

| Component | Configuration Class | Key Parameters |
|-----------|-------------------|----------------|
| `STFT` | `STFTConfig` | `features`, `stride`, `power`, `scaling_config` |
| `MelSpectrogram` | `MelSpectrogramConfig` | `kernel_size`, `sample_rate`, `freq_range` |
| `PCEN` | `PCENScalingConfig` | `smoothing_coef`, `gain`, `bias`, `root` |
| `LogScaling` | `LogScalingConfig` | `floor`, `offset`, `scalar` |

**Sources**: [chirp/models/frontend.py:35-58](), [chirp/models/frontend.py:140-189]()

## Performance Considerations

The audio processing pipeline is optimized for efficiency through several design choices:

- **JAX Implementation**: Core functions use JAX for JIT compilation and GPU acceleration
- **Vectorized Operations**: Batch processing support for multiple audio files
- **Streaming Support**: PCEN includes state management for streaming applications
- **Parallel Loading**: `multi_load_audio_window()` uses ThreadPoolExecutor for I/O-bound operations
- **Memory Efficiency**: Windowed loading reduces memory footprint for large files

**Sources**: [chirp/audio_utils.py:178-243](), [chirp/audio_utils.py:429-496]()

---

# Page: Data Processing and Datasets

# Data Processing and Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chirp/configs/baseline.py](chirp/configs/baseline.py)
- [chirp/data/bird_taxonomy/bird_taxonomy.py](chirp/data/bird_taxonomy/bird_taxonomy.py)
- [chirp/data/bird_taxonomy/metadata/ssw_stats.json](chirp/data/bird_taxonomy/metadata/ssw_stats.json)
- [chirp/data/bird_taxonomy/premade_queries.py](chirp/data/bird_taxonomy/premade_queries.py)
- [chirp/data/filter_scrub_utils.py](chirp/data/filter_scrub_utils.py)
- [chirp/data/sampling_utils.py](chirp/data/sampling_utils.py)
- [chirp/data/soundevents/soundevents.py](chirp/data/soundevents/soundevents.py)
- [chirp/data/soundscapes/soundscapes_lib.py](chirp/data/soundscapes/soundscapes_lib.py)
- [chirp/path_utils.py](chirp/path_utils.py)

</details>



This document covers how raw audio data is processed, organized, and made available for training and inference in the Perch bioacoustics framework. The data processing system transforms diverse audio sources into standardized TensorFlow datasets with consistent features, labels, and metadata.

For information about the core audio processing algorithms and frontend models, see [Audio Processing Fundamentals](#3). For training-specific data pipelines and augmentation, see [Data Pipelines](#4.1).

## Overview

The Perch data processing system handles multiple types of bioacoustic datasets:

- **Bird Taxonomy Datasets**: Curated bird recordings from Xeno-Canto with taxonomic labels
- **Soundscape Datasets**: Long-form environmental recordings with temporal annotations  
- **Sound Events Datasets**: General audio event data from sources like FSD50K
- **Custom Datasets**: User-provided audio with flexible annotation formats

The system provides a unified interface through TensorFlow Datasets (TFDS) builders, with configurable processing pipelines that support various audio localization strategies, filtering operations, and metadata handling.

## Data Processing Architecture

### Core Data Flow

The following diagram shows how raw audio sources are transformed into structured datasets:

**Dataset Processing Pipeline**
```mermaid
graph TB
    subgraph "Raw Audio Sources"
        A1[Xeno-Canto Audio Files]
        A2[Soundscape Recordings]
        A3[FSD50K Audio Events]
        A4[Custom Audio Files]
    end
    
    subgraph "Metadata Processing"
        B1[taxonomy_info.json]
        B2[Annotation CSVs]
        B3[Class Lists]
        B4[filter_scrub_utils.QuerySequence]
    end
    
    subgraph "Dataset Builders"
        C1[BirdTaxonomy]
        C2[SoundscapesDataset]
        C3[Soundevents]
        C4[CustomDataset]
    end
    
    subgraph "Audio Processing"
        D1[librosa.load]
        D2[audio_utils.slice_peaked_audio]
        D3[audio_utils.pad_to_length_if_shorter]
        D4[Resampling & Clipping]
    end
    
    subgraph "TensorFlow Datasets"
        E1[TFRecord Files]
        E2[tfds_features.Int16AsFloatTensor]
        E3[ClassLabel Features]
        E4[Metadata Features]
    end
    
    A1 --> C1
    A2 --> C2
    A3 --> C3
    A4 --> C4
    
    B1 --> C1
    B2 --> C2
    B3 --> C1
    B4 --> C1
    
    C1 --> D1
    C2 --> D1
    C3 --> D1
    C4 --> D1
    
    D1 --> D2
    D1 --> D3
    D1 --> D4
    
    D2 --> E1
    D3 --> E1
    D4 --> E1
    
    E1 --> E2
    E1 --> E3
    E1 --> E4
```

Sources: [chirp/data/bird_taxonomy/bird_taxonomy.py:83-541](), [chirp/data/soundscapes/soundscapes_lib.py:88-443](), [chirp/data/soundevents/soundevents.py:97-338]()

### Dataset Builder Architecture

The system uses a modular architecture with TFDS builders for each dataset type:

**TFDS Builder Architecture**
```mermaid
graph TB
    subgraph "Base TFDS Infrastructure"
        A1[tfds.core.GeneratorBasedBuilder]
        A2[tfds.core.BuilderConfig]
        A3[tfds.core.DatasetInfo]
    end
    
    subgraph "Perch Dataset Builders"
        B1[BirdTaxonomy]
        B2[SoundscapesDataset]
        B3[Soundevents]
        B4[BirdTaxonomyConfig]
        B5[SoundeventsConfig]
    end
    
    subgraph "Processing Components"
        C1[_generate_examples]
        C2[_process_example]
        C3[_split_generators]
        C4[localization_fn]
        C5[data_processing_query]
    end
    
    subgraph "Feature Definitions"
        D1[tfds_features.Int16AsFloatTensor]
        D2[tfds.features.ClassLabel]
        D3[tfds.features.Sequence]
        D4[tfds.features.Text]
        D5[tfds.features.Scalar]
    end
    
    A1 --> B1
    A1 --> B2
    A1 --> B3
    A2 --> B4
    A2 --> B5
    
    B1 --> C1
    B2 --> C1
    B3 --> C1
    
    C1 --> C2
    C1 --> C3
    C1 --> C4
    C1 --> C5
    
    B1 --> D1
    B1 --> D2
    B1 --> D3
    B1 --> D4
    B1 --> D5
```

Sources: [chirp/data/bird_taxonomy/bird_taxonomy.py:62-82](), [chirp/data/soundevents/soundevents.py:84-96](), [chirp/data/tfds_features.py]()

## Dataset Configuration System

### Configuration Classes

Each dataset type uses a configuration class that extends `tfds.core.BuilderConfig`:

| Configuration Class | Purpose | Key Parameters |
|---------------------|---------|----------------|
| `BirdTaxonomyConfig` | Bird taxonomy dataset variants | `sample_rate_hz`, `localization_fn`, `data_processing_query` |
| `SoundeventsConfig` | Sound events dataset variants | `sample_rate_hz`, `localization_fn`, `class_list_name` |
| Custom configs | User-defined dataset configurations | Depends on dataset type |

### Built-in Dataset Variants

The `BirdTaxonomy` builder includes several pre-configured variants:

| Variant Name | Localization | Description |
|--------------|--------------|-------------|
| `slice_peaked` | `slice_peaked_audio` | 6-second audio segments with peak detection |
| `full_length` | None | Complete audio recordings |
| `upstream_slice_peaked` | `slice_peaked_audio` | Upstream data split with peak detection |
| `downstream_slice_peaked` | `slice_peaked_audio` | Downstream data split with peak detection |
| `seabird_slice_peaked` | `slice_peaked_audio` | Seabird-specific dataset |

Sources: [chirp/data/bird_taxonomy/bird_taxonomy.py:134-269]()

## Data Filtering and Scrubbing System

### Query-Based Processing

The system uses a sophisticated query-based approach for data filtering and scrubbing:

**Query Processing Architecture**
```mermaid
graph TB
    subgraph "Query Types"
        A1[Query]
        A2[QuerySequence]
        A3[QueryParallel]
        A4[QueryComplement]
    end
    
    subgraph "Operations"
        B1[MaskOp.IN]
        B2[MaskOp.CONTAINS_ANY]
        B3[MaskOp.CONTAINS_NO]
        B4[TransformOp.FILTER]
        B5[TransformOp.SCRUB]
        B6[TransformOp.SAMPLE]
    end
    
    subgraph "Processing Functions"
        C1[apply_query]
        C2[apply_sequence]
        C3[apply_parallel]
        C4[apply_complement]
    end
    
    subgraph "Data Transformations"
        D1[filter_df]
        D2[scrub]
        D3[sample_recordings]
        D4[is_in]
        D5[contains_any]
    end
    
    A1 --> B1
    A1 --> B2
    A1 --> B3
    A1 --> B4
    A1 --> B5
    A1 --> B6
    
    A2 --> C2
    A3 --> C3
    A4 --> C4
    A1 --> C1
    
    C1 --> D1
    C1 --> D2
    C1 --> D3
    C1 --> D4
    C1 --> D5
```

Sources: [chirp/data/filter_scrub_utils.py:65-636]()

### Premade Query Configurations

The system includes several predefined query configurations for common data splits:

| Query Function | Purpose | Key Operations |
|----------------|---------|----------------|
| `get_upstream_data_query()` | Generate upstream training data | Filter out downstream species, sample AR species |
| `get_downstream_data_query()` | Generate downstream evaluation data | Complement of upstream, scrub irrelevant labels |
| `get_class_representatives_data_query()` | Generate class representative data | Combine multiple class lists, parallel processing |

Sources: [chirp/data/bird_taxonomy/premade_queries.py:34-264]()

## Dataset Types and Features

### Bird Taxonomy Datasets

The bird taxonomy datasets are built from Xeno-Canto recordings with the following feature schema:

```python
features = {
    'audio': Int16AsFloatTensor(shape=[audio_length], sample_rate=32000),
    'recording_id': Scalar(dtype=tf.uint64),
    'segment_id': Scalar(dtype=tf.int64),
    'segment_start': Scalar(dtype=tf.uint64),
    'segment_end': Scalar(dtype=tf.uint64),
    'label': Sequence(ClassLabel(names=class_names)),
    'bg_labels': Sequence(ClassLabel(names=class_names)),
    'filename': Text(),
    'quality_score': Text(),
    'license': Text(),
    # ... additional metadata fields
}
```

### Processing Pipeline

The bird taxonomy processing pipeline performs these steps:

1. **Metadata Loading**: Load `taxonomy_info.json` with species information and Xeno-Canto IDs
2. **Query Application**: Apply filtering and scrubbing queries to select relevant recordings
3. **Audio Processing**: Download and process audio files using librosa
4. **Localization**: Apply audio localization functions like `slice_peaked_audio`
5. **Feature Generation**: Create TensorFlow features with audio, labels, and metadata

Sources: [chirp/data/bird_taxonomy/bird_taxonomy.py:274-541]()

### Soundscape Datasets

Soundscape datasets handle long-form environmental recordings with temporal annotations:

**Soundscape Processing Flow**
```mermaid
graph TB
    subgraph "Input Data"
        A1[Audio Files]
        A2[Annotation CSVs]
        A3[Metadata Files]
    end
    
    subgraph "Segment Processing"
        B1[create_segments_df]
        B2[combine_annotations_with_metadata]
        B3[add_annotated_urls]
    end
    
    subgraph "Localization"
        C1[LocalizationFn]
        C2[get_labeled_intervals]
        C3[get_full_length_annotations]
    end
    
    subgraph "Output Features"
        D1[Audio Segments]
        D2[Temporal Labels]
        D3[Metadata]
    end
    
    A1 --> B1
    A2 --> B1
    A3 --> B2
    
    B1 --> B2
    B2 --> B3
    
    B3 --> C1
    C1 --> C2
    C1 --> C3
    
    C2 --> D1
    C2 --> D2
    C3 --> D3
```

Sources: [chirp/data/soundscapes/soundscapes_lib.py:88-443]()

### Sound Events Datasets

Sound events datasets like FSD50K provide general audio event classification data:

- **Source**: FSD50K dataset with 200 AudioSet ontology classes
- **Processing**: Similar to bird taxonomy but with different class lists
- **Features**: Audio segments with multi-label classification targets

Sources: [chirp/data/soundevents/soundevents.py:97-338]()

## Data Sampling and Constraints

### Constrained Sampling

The system supports sophisticated sampling strategies for balanced datasets:

```python
def sample_recordings_under_constraints(
    df: pd.DataFrame,
    target_fg: Dict[str, int],  # Foreground targets per species
    target_bg: Dict[str, int],  # Background targets per species
    prng_seed: int
) -> pd.DataFrame
```

The sampling system uses depth-first search to find recording combinations that satisfy both foreground and background label constraints simultaneously.

Sources: [chirp/data/sampling_utils.py:85-198]()

### Statistics-Guided Sampling

For artificially rare species, the system uses pre-computed statistics to guide sampling decisions:

- **SSW Stats**: Statistics for artificially rare species after filtering
- **Constraint Satisfaction**: DFS algorithm to find valid recording combinations
- **Reproducibility**: Consistent PRNG seeding for deterministic results

Sources: [chirp/data/bird_taxonomy/metadata/ssw_stats.json:1-320](), [chirp/data/sampling_utils.py:85-198]()

## Integration with Training Pipelines

### Configuration Integration

Dataset configurations integrate with training pipelines through the configuration system:

```python
# Example from baseline.py
config.train_dataset_config = presets.get_supervised_train_pipeline(
    config,
    mixin_prob=0.75,
    train_dataset_dir='bird_taxonomy/slice_peaked:1.4.0',
)
```

### Data Loading

The processed datasets are loaded using TensorFlow's dataset API with support for:

- **Batch Processing**: Efficient batching for training
- **Shuffling**: Random sample ordering
- **Prefetching**: Overlapped data loading and computation
- **Caching**: In-memory caching for frequently accessed data

Sources: [chirp/configs/baseline.py:28-35]()

This data processing system provides a robust foundation for handling diverse bioacoustic datasets while maintaining consistency and flexibility for different research applications.

---

# Page: Data Pipelines

# Data Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chirp/configs/baseline.py](chirp/configs/baseline.py)

</details>



## Purpose and Scope

This document covers the data pipeline system in Perch, which handles preprocessing operations, data augmentation, and pipeline configuration for training and inference workflows. Data pipelines transform raw audio files into processed formats suitable for model training and evaluation.

For information about specific datasets that flow through these pipelines, see [Bird Taxonomy Datasets](#4.2) and [Soundscape Datasets](#4.3). For details about the underlying audio processing utilities, see [Audio Processing Fundamentals](#3).

## Pipeline Architecture Overview

The data pipeline system in Perch follows a modular architecture that separates configuration from implementation. Pipelines are configured through preset functions and can be customized for different training and evaluation scenarios.

```mermaid
graph TD
    subgraph "Input Sources"
        A[Raw Audio Files]
        B["bird_taxonomy/slice_peaked:1.4.0"]
        C["soundscapes/powdermill:1.3.0"]
    end
    
    subgraph "Pipeline Configuration"
        D[presets.get_supervised_train_pipeline]
        E[presets.get_supervised_eval_pipeline]
        F[presets.get_base_config]
    end
    
    subgraph "Data Processing Operations"
        G[Audio Loading]
        H[Feature Extraction]
        I[Data Augmentation]
        J[Mixing Operations]
        K[TFRecord Generation]
    end
    
    subgraph "Pipeline Outputs"
        L[Training Dataset]
        M[Evaluation Dataset]
        N[Model Input Tensors]
    end
    
    A --> G
    B --> D
    C --> E
    F --> D
    F --> E
    D --> G
    E --> G
    G --> H
    H --> I
    I --> J
    J --> K
    K --> L
    K --> M
    L --> N
    M --> N
```

**Pipeline Configuration and Data Flow Architecture**

The pipeline system uses a configuration-driven approach where preset functions define the structure and parameters of data processing workflows. Raw audio from various dataset sources flows through configurable processing stages to produce training and evaluation datasets.

Sources: [chirp/configs/baseline.py:24-63]()

## Configuration System

Data pipelines are configured using preset functions that encapsulate common processing workflows. The configuration system allows for flexible composition of pipeline components while maintaining consistency across experiments.

### Training Pipeline Configuration

Training pipelines are configured with data augmentation and mixing operations to improve model robustness:

```mermaid
graph LR
    subgraph "Training Configuration"
        A[get_supervised_train_pipeline]
        B[mixin_prob=0.75]
        C[train_dataset_dir]
        D[config object]
    end
    
    subgraph "Pipeline Components"
        E[Audio Mixing]
        F[Data Augmentation]
        G[Feature Extraction]
        H[Batch Processing]
    end
    
    A --> E
    B --> E
    C --> G
    D --> F
    E --> H
    F --> H
    G --> H
```

**Training Pipeline Component Configuration**

The training pipeline configuration includes parameters for data mixing probability, dataset directories, and various processing components that transform raw audio into training-ready tensors.

Sources: [chirp/configs/baseline.py:28-32]()

### Evaluation Pipeline Configuration

Evaluation pipelines typically use different datasets and processing parameters compared to training pipelines:

| Pipeline Type | Configuration Function | Dataset Source | Key Parameters |
|---------------|----------------------|----------------|----------------|
| Training | `get_supervised_train_pipeline` | `bird_taxonomy/slice_peaked:1.4.0` | `mixin_prob=0.75` |
| Evaluation | `get_supervised_eval_pipeline` | `soundscapes/powdermill:1.3.0` | Standard evaluation settings |

Sources: [chirp/configs/baseline.py:33-35]()

## Pipeline Implementation Components

The data pipeline system integrates several key components that work together to process audio data:

### Data Loading and Preprocessing

```mermaid
graph TB
    subgraph "Raw Audio Processing"
        A[Audio Files]
        B[librosa.load]
        C[soundfile.read]
        D[Sample Rate Conversion]
        E[Windowing]
    end
    
    subgraph "Feature Extraction"
        F[STFT Frontend]
        G[MelSpectrogram]
        H[PCEN Normalization]
        I[Learned Frontends]
    end
    
    subgraph "Data Augmentation"
        J[MixAudio]
        K[Audio Slicing]
        L[Noise Addition]
        M[Time Shifting]
    end
    
    A --> B
    A --> C
    B --> D
    C --> D
    D --> E
    E --> F
    E --> G
    F --> H
    G --> H
    H --> I
    I --> J
    J --> K
    K --> L
    L --> M
```

**Audio Processing Pipeline Components**

The pipeline processes raw audio through multiple stages including loading, feature extraction, and data augmentation. Each stage can be configured independently through the preset system.

Sources: [chirp/configs/baseline.py:41-51]()

### Frontend Integration

The pipeline system integrates with frontend models for feature extraction:

```mermaid
graph LR
    subgraph "Frontend Configuration"
        A[get_new_pcen_melspec_config]
        B[model_config.frontend]
        C[presets system]
    end
    
    subgraph "Frontend Types"
        D[PCEN MelSpec]
        E[Raw STFT]
        F[Learned Frontend]
        G[Custom Frontend]
    end
    
    A --> D
    B --> D
    C --> E
    C --> F
    C --> G
```

**Frontend Integration in Pipeline Configuration**

The pipeline configuration system allows for flexible frontend selection and configuration, enabling different feature extraction approaches for various model architectures.

Sources: [chirp/configs/baseline.py:51]()

## Dataset Integration

Data pipelines integrate with the dataset system to process specific audio collections:

### Dataset Directory Structure

The pipeline configuration references specific dataset versions and directories:

- **Training Dataset**: `bird_taxonomy/slice_peaked:1.4.0`
- **Evaluation Dataset**: `soundscapes/powdermill:1.3.0`

These directories contain pre-processed audio data in TFRecord format, organized for efficient batch processing during training and evaluation.

### Pipeline-Dataset Interaction

```mermaid
graph TB
    subgraph "Dataset Sources"
        A["bird_taxonomy/slice_peaked:1.4.0"]
        B["soundscapes/powdermill:1.3.0"]
    end
    
    subgraph "Pipeline Processing"
        C[TFRecord Reader]
        D[Audio Decoder]
        E[Feature Processor]
        F[Batch Generator]
    end
    
    subgraph "Model Interface"
        G[Training Batches]
        H[Evaluation Batches]
        I[Model Input Format]
    end
    
    A --> C
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    F --> H
    G --> I
    H --> I
```

**Dataset Integration Architecture**

The pipeline system reads from versioned dataset directories and processes the contained TFRecord files through a series of transformations before delivering batches to the model training or evaluation process.

Sources: [chirp/configs/baseline.py:31-34]()

## Configuration Parameters

The pipeline system exposes several key configuration parameters that affect data processing:

### Audio Processing Parameters

- **Sample Rate**: Defined in base configuration and referenced throughout pipeline
- **Window Size**: Configurable for different model input requirements
- **Mixing Probability**: Controls data augmentation intensity (`mixin_prob=0.75`)

### Model Integration Parameters

The pipeline configuration integrates with model configuration to ensure compatibility:

```mermaid
graph LR
    subgraph "Shared Parameters"
        A[sample_rate_hz]
        B[eval_window_size_s]
        C[num_train_steps]
    end
    
    subgraph "Pipeline Usage"
        D[Audio Loading]
        E[Feature Extraction]
        F[Batch Processing]
    end
    
    subgraph "Model Usage"
        G[Input Shape]
        H[Export Config]
        I[Training Loop]
    end
    
    A --> D
    A --> G
    B --> E
    B --> H
    C --> F
    C --> I
```

**Parameter Sharing Between Pipeline and Model**

The configuration system ensures that parameters are consistently shared between pipeline processing and model configuration, maintaining compatibility across the entire training workflow.

Sources: [chirp/configs/baseline.py:58-61]()

---

# Page: Bird Taxonomy Datasets

# Bird Taxonomy Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chirp/data/bird_taxonomy/bird_taxonomy.py](chirp/data/bird_taxonomy/bird_taxonomy.py)
- [chirp/data/bird_taxonomy/metadata/ssw_stats.json](chirp/data/bird_taxonomy/metadata/ssw_stats.json)
- [chirp/data/bird_taxonomy/premade_queries.py](chirp/data/bird_taxonomy/premade_queries.py)
- [chirp/data/filter_scrub_utils.py](chirp/data/filter_scrub_utils.py)
- [chirp/data/sampling_utils.py](chirp/data/sampling_utils.py)
- [chirp/data/soundevents/soundevents.py](chirp/data/soundevents/soundevents.py)
- [chirp/data/soundscapes/soundscapes_lib.py](chirp/data/soundscapes/soundscapes_lib.py)
- [chirp/path_utils.py](chirp/path_utils.py)

</details>



This document covers the bird taxonomy dataset system in Perch, which provides access to Xeno-Canto audio recordings organized by taxonomic classification. The system includes TFDS builders, data processing pipelines, and various dataset configurations for different research scenarios.

For information about soundscape datasets with environmental audio, see [Soundscape Datasets](#4.3). For general data processing utilities, see [Data Utilities](#4.4).

## System Architecture

The bird taxonomy system is built around the `BirdTaxonomy` TFDS builder, which processes Xeno-Canto audio files and metadata to create structured datasets for training and evaluation.

```mermaid
graph TD
    subgraph "Data Sources"
        A["Xeno-Canto Audio Files<br/>gs://chirp-public-bucket/xeno-canto"]
        B["taxonomy_info_2022-07-18.json<br/>Species metadata"]
        C["namespace_db<br/>Class lists & taxonomies"]
    end
    
    subgraph "Core Components"
        D["BirdTaxonomy<br/>tfds.GeneratorBasedBuilder"]
        E["BirdTaxonomyConfig<br/>Builder configuration"]
        F["filter_scrub_utils<br/>Query processing"]
        G["premade_queries<br/>Predefined data splits"]
    end
    
    subgraph "Processing Pipeline"
        H["_split_generators()<br/>Load taxonomy metadata"]
        I["_generate_examples()<br/>Process audio files"]
        J["LocalizationFn<br/>Audio segmentation"]
        K["Query processing<br/>Filter & scrub data"]
    end
    
    subgraph "Dataset Variants"
        L["slice_peaked<br/>6-second segments"]
        M["full_length<br/>Complete recordings"]
        N["upstream_*<br/>Training data"]
        O["downstream_*<br/>Evaluation data"]
    end
    
    A --> D
    B --> D
    C --> D
    D --> E
    D --> F
    D --> G
    
    D --> H
    H --> I
    I --> J
    I --> K
    
    D --> L
    D --> M
    D --> N
    D --> O
```

**Dataset Processing Flow**: The system loads Xeno-Canto metadata, applies filtering queries, processes audio files, and generates multiple dataset variants.

Sources: [chirp/data/bird_taxonomy/bird_taxonomy.py:83-541](), [chirp/data/filter_scrub_utils.py:1-637](), [chirp/data/bird_taxonomy/premade_queries.py:1-265]()

## BirdTaxonomy TFDS Builder

The `BirdTaxonomy` class serves as the main entry point for creating bird taxonomy datasets. It inherits from `tfds.GeneratorBasedBuilder` and provides multiple configuration options.

```mermaid
graph TD
    subgraph "BirdTaxonomy Class Structure"
        A["BirdTaxonomy<br/>tfds.GeneratorBasedBuilder"]
        B["BirdTaxonomyConfig<br/>Configuration dataclass"]
        C["BUILDER_CONFIGS<br/>Predefined variants"]
        D["_info()<br/>Dataset metadata"]
        E["_split_generators()<br/>Data loading"]
        F["_generate_examples()<br/>Example generation"]
    end
    
    subgraph "Configuration Fields"
        G["sample_rate_hz: int<br/>Audio sampling rate"]
        H["localization_fn: LocalizationFn<br/>Audio segmentation"]
        I["interval_length_s: float<br/>Segment duration"]
        J["data_processing_query<br/>Filter/scrub operations"]
        K["metadata_processing_query<br/>Metadata operations"]
        L["class_list_name: str<br/>Taxonomy namespace"]
    end
    
    subgraph "Key Methods"
        M["_load_taxonomy_metadata()<br/>Load class lists"]
        N["_process_example()<br/>Audio processing"]
        O["localize_intervals_fn<br/>Audio segmentation"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    
    B --> G
    B --> H
    B --> I
    B --> J
    B --> K
    B --> L
    
    A --> M
    A --> N
    A --> O
```

**Core Builder Architecture**: The `BirdTaxonomy` class uses configuration objects to define dataset variants and processing parameters.

Sources: [chirp/data/bird_taxonomy/bird_taxonomy.py:62-82](), [chirp/data/bird_taxonomy/bird_taxonomy.py:134-269]()

## Data Processing Pipeline

The system uses a sophisticated query-based approach to filter and process the raw Xeno-Canto data according to different research requirements.

```mermaid
graph LR
    subgraph "Raw Data"
        A["taxonomy_info.json<br/>Species + XC metadata"]
        B["Audio files<br/>gs://chirp-public-bucket"]
    end
    
    subgraph "Query Processing"
        C["QuerySequence<br/>Sequential operations"]
        D["Query<br/>Individual operations"]
        E["MaskOp<br/>Filtering operations"]
        F["TransformOp<br/>Data transformations"]
    end
    
    subgraph "Operations"
        G["FILTER<br/>Select subsets"]
        H["SCRUB<br/>Remove labels"]
        I["SCRUB_ALL_BUT<br/>Keep specific labels"]
        J["SAMPLE<br/>Subsample recordings"]
    end
    
    subgraph "Processed Data"
        K["Filtered metadata<br/>source_info DataFrame"]
        L["Processed audio<br/>Resampled & segmented"]
        M["TFRecord examples<br/>Final dataset"]
    end
    
    A --> C
    B --> C
    C --> D
    D --> E
    D --> F
    E --> G
    F --> H
    F --> I
    F --> J
    G --> K
    H --> K
    I --> K
    J --> K
    K --> L
    L --> M
```

**Query Processing System**: Data flows through sequential query operations that filter, scrub, and transform the metadata and audio files.

Sources: [chirp/data/filter_scrub_utils.py:65-115](), [chirp/data/bird_taxonomy/bird_taxonomy.py:409-412]()

## Dataset Configurations

The system provides multiple predefined configurations for different research scenarios, each with specific data processing requirements.

| Configuration | Localization | Query Type | Description |
|---------------|-------------|------------|-------------|
| `slice_peaked` | `slice_peaked_audio` | None | 6-second segments from peak audio |
| `full_length` | None | None | Complete recordings |
| `upstream_slice_peaked` | `slice_peaked_audio` | Upstream | Training data with AR species |
| `downstream_slice_peaked` | `slice_peaked_audio` | Downstream | Evaluation data |
| `class_representatives_slice_peaked` | `slice_peaked_audio` | Class reps | Multi-region species data |
| `seabird_slice_peaked` | `slice_peaked_audio` | Seabird filter | Seabird-specific dataset |

```mermaid
graph TD
    subgraph "Configuration Types"
        A["Base Configurations<br/>slice_peaked, full_length"]
        B["Research Splits<br/>upstream_*, downstream_*"]
        C["Specialized Datasets<br/>seabird_*, class_representatives_*"]
    end
    
    subgraph "Processing Parameters"
        D["interval_length_s: 6.0<br/>Segment duration"]
        E["sample_rate_hz: 32000<br/>Audio sampling rate"]
        F["localization_fn<br/>slice_peaked_audio"]
    end
    
    subgraph "Query Applications"
        G["get_upstream_data_query()<br/>Training data logic"]
        H["get_downstream_data_query()<br/>Evaluation data logic"]
        I["filter_in_class_list()<br/>Species filtering"]
        J["scrub_all_but_class_list()<br/>Label scrubbing"]
    end
    
    A --> D
    A --> E
    A --> F
    B --> G
    B --> H
    C --> I
    C --> J
```

**Configuration Hierarchy**: Different dataset variants are created through combinations of audio processing parameters and query operations.

Sources: [chirp/data/bird_taxonomy/bird_taxonomy.py:134-269](), [chirp/data/bird_taxonomy/premade_queries.py:34-142]()

## Class Lists and Taxonomy Structure

The system uses hierarchical class lists managed through the `namespace_db` system to organize species taxonomies.

```mermaid
graph TD
    subgraph "Class List System"
        A["namespace_db.load_db()<br/>Taxonomy database"]
        B["class_lists<br/>Species groupings"]
        C["xenocanto<br/>Full XC taxonomy"]
        D["downstream_species_v2<br/>Evaluation species"]
        E["artificially_rare_species_v2<br/>AR species"]
        F["ebird2021_global_seabirds<br/>Seabird species"]
    end
    
    subgraph "Taxonomy Hierarchy"
        G["species_code<br/>Primary identifier"]
        H["genus<br/>Taxonomic genus"]
        I["family<br/>Taxonomic family"]
        J["order<br/>Taxonomic order"]
        K["scientific_name<br/>Latin name"]
        L["common_name<br/>English name"]
    end
    
    subgraph "Processing Logic"
        M["filter_in_class_list()<br/>Include species"]
        N["scrub_all_but_class_list()<br/>Remove labels"]
        O["_load_taxonomy_metadata()<br/>Load class info"]
    end
    
    A --> B
    B --> C
    B --> D
    B --> E
    B --> F
    
    C --> G
    G --> H
    H --> I
    I --> J
    G --> K
    G --> L
    
    B --> M
    B --> N
    B --> O
```

**Taxonomy Organization**: Species are organized into hierarchical class lists that support different research scenarios and data splits.

Sources: [chirp/data/bird_taxonomy/bird_taxonomy.py:274-286](), [chirp/data/filter_scrub_utils.py:487-508](), [chirp/data/bird_taxonomy/premade_queries.py:29-31]()

## Query System Architecture

The query system provides a flexible framework for data filtering and transformation operations.

```mermaid
graph TD
    subgraph "Query Components"
        A["QuerySequence<br/>Sequential operations"]
        B["Query<br/>Individual operation"]
        C["QueryParallel<br/>Parallel operations"]
        D["QueryComplement<br/>Complement operations"]
    end
    
    subgraph "Operation Types"
        E["MaskOp<br/>Boolean filtering"]
        F["TransformOp<br/>Data transformation"]
        G["MergeStrategy<br/>Parallel merge logic"]
    end
    
    subgraph "Mask Operations"
        H["IN / NOT_IN<br/>Value membership"]
        I["CONTAINS_ANY / CONTAINS_NO<br/>Sequence membership"]
    end
    
    subgraph "Transform Operations"
        J["FILTER<br/>Apply mask"]
        K["SCRUB<br/>Remove values"]
        L["SCRUB_ALL_BUT<br/>Keep only values"]
        M["SAMPLE<br/>Subsample data"]
    end
    
    A --> B
    A --> C
    A --> D
    B --> E
    B --> F
    C --> G
    
    E --> H
    E --> I
    F --> J
    F --> K
    F --> L
    F --> M
```

**Query Operation Flow**: The system supports complex data transformations through composable query operations.

Sources: [chirp/data/filter_scrub_utils.py:65-115](), [chirp/data/filter_scrub_utils.py:162-230]()

## Audio Processing Features

The system includes comprehensive audio processing capabilities for different research needs.

| Feature | Type | Description |
|---------|------|-------------|
| `audio` | `Int16AsFloatTensor` | Audio waveform data |
| `recording_id` | `Scalar(uint64)` | Unique recording identifier |
| `segment_id` | `Scalar(int64)` | Segment within recording |
| `segment_start/end` | `Scalar(uint64)` | Sample-level timing |
| `label` | `Sequence(ClassLabel)` | Foreground species |
| `bg_labels` | `Sequence(ClassLabel)` | Background species |
| `filename` | `Text` | Original XC filename |
| `quality_score` | `Text` | XC quality rating |
| `country` | `Text` | Recording location |
| `recordist` | `Text` | Person who made recording |

The audio processing pipeline handles resampling, segmentation, and metadata extraction automatically.

Sources: [chirp/data/bird_taxonomy/bird_taxonomy.py:288-341](), [chirp/data/bird_taxonomy/bird_taxonomy.py:427-541]()

---

# Page: Soundscape Datasets

# Soundscape Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chirp/data/soundscapes/dataset_fns.py](chirp/data/soundscapes/dataset_fns.py)
- [chirp/data/soundscapes/soundscapes.py](chirp/data/soundscapes/soundscapes.py)

</details>



This document covers the soundscape dataset processing system in Perch, which handles environmental audio recordings containing multiple species and background sounds. The system builds upon the bird taxonomy framework to process long-form recordings with temporal annotations.

For bird taxonomy datasets focused on single-species recordings, see [Bird Taxonomy Datasets](#4.2). For general data pipeline operations, see [Data Pipelines](#4.1).

## Overview

The soundscape dataset system extends the bird taxonomy framework to handle environmental recordings that contain multiple species vocalizations over time. Unlike single-species recordings, soundscape data requires temporal annotation processing and supports both segmented and full-length audio variants.

```mermaid
graph TD
    subgraph "Soundscape Dataset Architecture"
        A[SoundscapesConfig] --> B[Soundscapes]
        B --> C[BirdTaxonomy]
        C --> D[tfds.core.GeneratorBasedBuilder]
        
        A --> E[audio_glob]
        A --> F[annotation_load_fn]
        A --> G[metadata_load_fn]
        A --> H[class_list_name]
        
        B --> I[_split_generators]
        B --> J[_generate_examples]
        
        I --> K[create_segments_df]
        J --> L[get_labeled_intervals]
        J --> M[get_full_length_annotations]
    end
    
    subgraph "Data Processing"
        N["Audio Files"] --> O[soundscapes_lib]
        P["Annotations CSV"] --> O
        Q["Metadata"] --> O
        O --> R[segments DataFrame]
        R --> S[TFRecord Examples]
    end
```

**Sources:** [chirp/data/soundscapes/soundscapes.py:52-97](), [chirp/data/soundscapes/soundscapes.py:99-134]()

## SoundscapesConfig Class

The `SoundscapesConfig` class extends `BirdTaxonomyConfig` with soundscape-specific parameters for handling temporal annotations, metadata, and audio processing.

| Attribute | Type | Purpose |
|-----------|------|---------|
| `audio_glob` | `str` | Pattern to match audio files |
| `class_list_name` | `str` | Name of ClassList for species labels |
| `annotation_load_fn` | `Callable` | Function to load annotation files |
| `metadata_load_fn` | `MetadataLoaderType` | Function to load metadata |
| `metadata_fields` | `dict` | Maps metadata fields to TFDS features |
| `keep_unknown_annotation` | `bool` | Whether to preserve "unknown" labels |
| `full_length_unknown_guard` | `bool` | Add unknown padding to full recordings |
| `supervised` | `bool` | Whether dataset is supervised |

```mermaid
graph LR
    subgraph "Configuration Types"
        A[SoundscapesConfig] --> B[audio_glob]
        A --> C[annotation_load_fn]
        A --> D[metadata_load_fn]
        A --> E[class_list_name]
        
        F[BirdTaxonomyConfig] --> G[sample_rate_hz]
        F --> H[interval_length_s]
        F --> I[localization_fn]
        
        A --> F
    end
    
    subgraph "Annotation Functions"
        J[load_cornell_annotations] --> C
        K[load_caples_annotations] --> C
        L[load_powdermill_annotations] --> C
        M[load_weldy_annotations] --> C
        N[load_anuraset_annotations] --> C
    end
```

**Sources:** [chirp/data/soundscapes/soundscapes.py:52-97]()

## Available Dataset Configurations

The system provides pre-configured datasets for various soundscape collections, each with specific annotation formats and metadata requirements.

### Core Soundscape Datasets

| Dataset | Description | Source |
|---------|-------------|---------|
| `caples` | Caples recordings 2018/2019 | Custom annotation format |
| `hawaii` | Fully annotated Hawaii recordings | Cornell/Zenodo format |
| `ssw` | Sapsucker Woods recordings | Cornell/Zenodo format |
| `coffee_farms` | Colombian/Costa Rican coffee farms | Cornell/Zenodo format |
| `high_sierras` | High Sierras recordings | Cornell/Zenodo format |
| `sierras_kahl` | Sierra Nevada recordings | Cornell/Zenodo format |
| `powdermill` | Powdermill Nature Reserve | KitzesLab format |
| `peru` | SW Amazon basin soundscapes | Cornell/Zenodo format |
| `weldy_calltype` | PNW call type annotations | Weldy format |
| `anuraset` | Frog vocalizations | AnuraSet format |

### Variant Types

Each dataset typically provides two variants:
- **Standard**: 5-second segments with peak-based localization
- **Full-length**: Complete recordings with temporal annotations

```mermaid
graph TD
    subgraph "Dataset Variants"
        A[Base Dataset] --> B[Standard Variant]
        A --> C[Full Length Variant]
        
        B --> D[interval_length_s=5.0]
        B --> E[localization_fn=slice_peaked_audio]
        B --> F[Segmented Examples]
        
        C --> G[localization_fn=None]
        C --> H[keep_unknown_annotation=True]
        C --> I[Full Recording Examples]
    end
    
    subgraph "Example Configs"
        J[hawaii] --> K[5s segments]
        L[hawaii_full_length] --> M[complete recordings]
        
        N[ssw] --> O[peaked audio slices]
        P[ssw_full_length] --> Q[temporal annotations]
    end
```

**Sources:** [chirp/data/soundscapes/soundscapes.py:135-362]()

## Annotation Processing Pipeline

The system processes different annotation formats through specialized loading functions and converts them to a common DataFrame structure for segment generation.

```mermaid
graph TB
    subgraph "Annotation Loading"
        A[Annotation Files] --> B[annotation_load_fn]
        B --> C[annotations_df]
        
        D[load_cornell_annotations] --> B
        E[load_caples_annotations] --> B
        F[load_powdermill_annotations] --> B
        G[load_weldy_annotations] --> B
        H[load_anuraset_annotations] --> B
    end
    
    subgraph "Segment Generation"
        C --> I[create_segments_df]
        J[all_audio_filenames] --> I
        K[metadata_load_fn] --> I
        I --> L[segments DataFrame]
    end
    
    subgraph "Example Generation"
        L --> M[_generate_examples]
        M --> N[get_labeled_intervals]
        M --> O[get_full_length_annotations]
        N --> P[Segmented Examples]
        O --> Q[Full-length Examples]
    end
```

**Sources:** [chirp/data/soundscapes/soundscapes.py:426-465](), [chirp/data/soundscapes/soundscapes.py:466-609]()

## Data Processing Flow

The `_generate_examples` method processes audio files and annotations to create TFRecord examples with proper labeling and metadata.

### Audio Processing Steps

1. **File Loading**: Load audio using `librosa` with specified sample rate
2. **Clipping**: Ensure audio stays within [-1, 1) range
3. **Segmentation**: Either slice into fixed intervals or use full-length
4. **Labeling**: Apply temporal annotations to segments
5. **Feature Extraction**: Convert to TFRecord format with metadata

```mermaid
graph LR
    subgraph "Audio Processing Pipeline"
        A[Audio File] --> B[librosa.load]
        B --> C[np.clip]
        C --> D{full_length?}
        
        D -->|Yes| E[get_full_length_annotations]
        D -->|No| F[get_labeled_intervals]
        
        E --> G[Single Example]
        F --> H[Multiple Segments]
        
        G --> I[TFRecord Example]
        H --> I
    end
    
    subgraph "Feature Structure"
        I --> J[audio]
        I --> K[label]
        I --> L[filename]
        I --> M[recording_id]
        I --> N[segment_id]
        I --> O[segment_start/end]
        I --> P[metadata fields]
    end
```

**Sources:** [chirp/data/soundscapes/soundscapes.py:490-609]()

## Metadata Handling

The system supports flexible metadata integration through configurable loading functions and feature mappings.

### BirdClef Metadata Example

The BirdClef datasets demonstrate metadata processing with geographic and recording information:

```mermaid
graph TD
    subgraph "Metadata Processing"
        A[JSON Metadata Files] --> B[load_birdclef_metadata]
        B --> C[metadata DataFrame]
        
        D[MetadataFeature] --> E[source_key]
        D --> F[target_key]
        D --> G[convert_fn]
        D --> H[feature_type]
        
        C --> I[Feature Mapping]
        I --> J[TFDS Features]
    end
    
    subgraph "Feature Types"
        K[filename] --> L[Text]
        M[country] --> L
        N[longitude] --> O[Scalar float32]
        P[latitude] --> O
        Q[elevation] --> O
        R[recordist] --> L
    end
```

**Sources:** [chirp/data/soundscapes/dataset_fns.py:34-89]()

## Integration with Training Pipeline

Soundscape datasets integrate with the broader Perch training ecosystem through the TFDS interface and common feature structure.

```mermaid
graph LR
    subgraph "Dataset Integration"
        A[Soundscapes] --> B[tfds.load]
        B --> C[Dataset Pipeline]
        C --> D[Data Augmentation]
        D --> E[Model Training]
        
        F[SoundscapesConfig] --> G[Class Lists]
        G --> H[Label Mapping]
        H --> I[Multi-label Classification]
    end
    
    subgraph "Output Features"
        J[audio] --> K[Int16AsFloatTensor]
        L[label] --> M[Sequence ClassLabel]
        N[temporal info] --> O[Scalar uint64]
        P[metadata] --> Q[Various Types]
    end
```

**Sources:** [chirp/data/soundscapes/soundscapes.py:364-424]()

---

# Page: Data Utilities

# Data Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chirp/data/bird_taxonomy/placeholder_data/taxonomy_info.json](chirp/data/bird_taxonomy/placeholder_data/taxonomy_info.json)
- [chirp/data/species_code_rationales.json](chirp/data/species_code_rationales.json)
- [chirp/data/utils.py](chirp/data/utils.py)

</details>



This document covers the data loading utilities, dataset management functions, and Xeno-Canto integration components in the Perch bioacoustics framework. These utilities provide standardized interfaces for loading and combining multiple audio datasets, managing species taxonomy mappings, and handling Xeno-Canto audio file organization.

For information about data preprocessing pipelines, see [Data Pipelines](#4.1). For details about specific dataset implementations, see [Bird Taxonomy Datasets](#4.2) and [Soundscape Datasets](#4.3).

## Core Dataset Loading Functions

The primary dataset loading functionality is provided through three main functions in `chirp/data/utils.py` that handle different dataset loading scenarios:

```mermaid
graph TD
    subgraph "Dataset Loading Functions"
        A[get_dataset] --> B["Pipeline Processing"]
        C[get_base_dataset] --> D["Raw Dataset"]
        E[get_multi_dataset] --> F["Unified Dataset"]
    end
    
    subgraph "TFDS Integration"
        G["tfds.builder_from_directory"] --> A
        H["tfds.load"] --> A
        I["tfds.ReadConfig"] --> A
    end
    
    subgraph "Dataset Sources"
        J["bird_taxonomy"] --> A
        K["soundscapes"] --> A
        L["Custom Datasets"] --> A
    end
    
    A --> M["tf.data.Dataset"]
    C --> N["tf.data.Dataset"]
    E --> O["tf.data.Dataset"]
    
    B --> P["Preprocessed Data"]
    D --> Q["Raw Data"]
    F --> R["Multi-Source Data"]
```

**Dataset Loading Architecture**

The `get_dataset()` function serves as the primary entry point for loading preprocessed datasets with pipeline transformations applied. It supports both directory-based and TFDS-based dataset loading, with optional distributed processing via TensorFlow Data Service.

Sources: [chirp/data/utils.py:35-113]()

### Standard Dataset Loading

The `get_dataset()` function handles the most common use case of loading a single dataset with preprocessing pipeline applied:

| Parameter | Type | Description |
|-----------|------|-------------|
| `split` | `str` | Data split specification (e.g., 'train', 'test', 'train[:80%]') |
| `is_train` | `bool` | Whether dataset is for training (affects shuffling and distribution) |
| `dataset_directory` | `str \| Iterable[str]` | Path(s) to dataset directories |
| `tfds_data_dir` | `str \| None` | TFDS data directory for `tfds.load()` |
| `pipeline` | `Pipeline \| None` | Required preprocessing pipeline |

The function automatically handles:
- Multiple dataset directories with uniform sampling
- TFDS integration via `tfds.builder_from_directory()` or `tfds.load()`
- TensorFlow Data Service distribution for training
- Automatic prefetching with `prefetch(2)`

Sources: [chirp/data/utils.py:35-113]()

### Raw Dataset Access

The `get_base_dataset()` function provides access to datasets without pipeline processing, useful for inspection or custom preprocessing:

```mermaid
graph LR
    A["get_base_dataset()"] --> B["tfds.ReadConfig"]
    B --> C["add_tfds_id=True"]
    A --> D["Dataset Directory"]
    A --> E["TFDS Data Dir"]
    D --> F["tfds.builder_from_directory()"]
    E --> G["tfds.load()"]
    F --> H["Raw tf.data.Dataset"]
    G --> H
```

**Raw Dataset Loading Flow**

Sources: [chirp/data/utils.py:116-160]()

## Multi-Dataset Management

The `get_multi_dataset()` function enables combining multiple heterogeneous datasets into a unified training dataset, essential for multi-domain model training:

```mermaid
graph TD
    subgraph "Input Datasets"
        A1["Dataset 1"] --> B1["Pipeline 1"]
        A2["Dataset 2"] --> B2["Pipeline 2"]
        A3["Dataset N"] --> B3["Pipeline N"]
    end
    
    subgraph "Unification Process"
        B1 --> C["AddTensorOp.from_datasets()"]
        B2 --> C
        B3 --> C
        C --> D["Feature Alignment"]
        D --> E["tf.data.Dataset.sample_from_datasets()"]
    end
    
    subgraph "Output"
        E --> F["Final Pipeline"]
        F --> G["Unified Dataset"]
    end
    
    H["Sampling Weights"] --> E
    I["TFDataService"] --> G
```

**Multi-Dataset Unification Architecture**

The multi-dataset functionality addresses the challenge of combining datasets with different feature schemas by:

1. **Feature Alignment**: Using `AddTensorOp.from_datasets()` to identify all features across datasets
2. **Schema Unification**: Adding placeholder tensors for missing features in each dataset
3. **Weighted Sampling**: Supporting custom sampling weights for balanced training
4. **Final Processing**: Applying a unified pipeline to the combined dataset

Sources: [chirp/data/utils.py:163-251]()

### Multi-Dataset Configuration

| Parameter | Type | Description |
|-----------|------|-------------|
| `dataset_directories` | `Sequence[str]` | List of dataset directory paths |
| `pipelines` | `Sequence[Pipeline]` | Per-dataset preprocessing pipelines |
| `final_pipeline` | `Pipeline` | Unified pipeline applied to combined dataset |
| `weights` | `Sequence[float] \| None` | Sampling probability weights per dataset |

The function performs validation to ensure all parameter sequences have matching lengths and creates a balanced sampling distribution by default.

Sources: [chirp/data/utils.py:163-251]()

## Xeno-Canto Integration

The data utilities provide specialized support for Xeno-Canto audio recordings, including filename standardization and directory organization:

```mermaid
graph TD
    subgraph "Xeno-Canto Processing"
        A["Original Filename"] --> B["xeno_canto_filename()"]
        C["Xeno-Canto ID"] --> B
        B --> D["Standardized Filename"]
        B --> E["MD5 Hash Prefix"]
        E --> F["Directory Distribution"]
    end
    
    subgraph "File Organization"
        D --> G["XC{id}{ext}"]
        F --> H["2-character subdirectory"]
        G --> I["Final File Path"]
        H --> I
    end
    
    J["File Extension Processing"] --> K["Lowercase + Space Removal"]
    K --> D
```

**Xeno-Canto File Management**

The `xeno_canto_filename()` function addresses several challenges with Xeno-Canto recordings:

- **Invalid Characters**: Original filenames may contain invalid Unix characters (e.g., slashes)
- **Inconsistent Extensions**: Some files have spaces in extensions (e.g., ". mp3")
- **Directory Distribution**: Files are distributed across 256 subdirectories for filesystem efficiency

Sources: [chirp/data/utils.py:254-281]()

### Filename Standardization Process

The function performs the following transformations:

1. **Extension Normalization**: `os.path.splitext()` followed by lowercase conversion and space removal
2. **ID-Based Naming**: Files renamed to `XC{id}{ext}` format using Xeno-Canto ID
3. **Hash-Based Distribution**: MD5 hash of filename determines 2-character subdirectory
4. **Balanced Distribution**: Results in approximately 2900 files per directory

```python
# Example transformation
original_filename = "song recording.mp3"
xc_id = 123456
# Result: ("XC123456.mp3", "a1")
```

Sources: [chirp/data/utils.py:254-281]()

## Species Code Mapping

The data utilities include comprehensive species code mappings between Xeno-Canto and eBird taxonomies, stored in `species_code_rationales.json`:

```mermaid
graph TD
    subgraph "Species Code Mapping"
        A["Xeno-Canto Species"] --> B["Species Code"]
        C["eBird Species"] --> B
        B --> D["Rationale"]
        B --> E["Scientific Names"]
        B --> F["Common Names"]
    end
    
    subgraph "Mapping Categories"
        G["Exact Scientific Match"] --> H["High Confidence"]
        I["Common Name Match"] --> J["Medium Confidence"]
        K["Wikipedia Connection"] --> L["Verified Match"]
        M["Subspecies Relationship"] --> N["Taxonomic Link"]
    end
    
    D --> O["Mapping Quality Assessment"]
    H --> O
    J --> O
    L --> O
    N --> O
```

**Species Code Mapping Structure**

The mapping file contains 341 species code mappings with the following structure:

| Field | Description |
|-------|-------------|
| `species_code` | Standardized species identifier |
| `xc_common_name` | Xeno-Canto common name |
| `ebird_common_name` | eBird common name |
| `xc_scientific_name` | Xeno-Canto scientific name |
| `ebird_scientific_name` | eBird scientific name |
| `wikipedia_url` | Wikipedia verification URL |
| `rationale` | Justification for the mapping |

Sources: [chirp/data/species_code_rationales.json:1-3080]()

### Mapping Quality Categories

The rationales fall into several categories indicating mapping confidence:

1. **Exact Scientific Match**: "Scientific names match exactly"
2. **Common Name Equivalence**: "Common names match up to a negligible variation"
3. **Wikipedia Verification**: "Connected in Wikipedia"
4. **Subspecies Relationships**: Taxonomic connections between species and subspecies

These mappings enable consistent species identification across different audio databases and taxonomic systems.

Sources: [chirp/data/species_code_rationales.json:1-3080]()

## Architecture Integration

The data utilities integrate with the broader Perch system through several key interfaces:

```mermaid
graph TD
    subgraph "Data Utilities Core"
        A["get_dataset()"] --> B["Dataset Loading"]
        C["get_multi_dataset()"] --> D["Multi-Source Training"]
        E["xeno_canto_filename()"] --> F["File Organization"]
    end
    
    subgraph "Pipeline Integration"
        B --> G["pipeline.Pipeline"]
        D --> G
        G --> H["Preprocessed Data"]
    end
    
    subgraph "TFDS Integration"
        I["bird_taxonomy"] --> B
        J["soundscapes"] --> B
        K["Custom TFDS"] --> B
    end
    
    subgraph "Training Integration"
        H --> L["Model Training"]
        D --> M["Multi-Domain Learning"]
    end
    
    subgraph "Species Management"
        N["species_code_rationales.json"] --> O["Taxonomy Mapping"]
        O --> P["Cross-Database Consistency"]
    end
```

**System Integration Architecture**

The data utilities serve as the foundation layer for all data access in Perch, providing:

- **Standardized Loading**: Consistent interface for all dataset types
- **Pipeline Integration**: Seamless connection with preprocessing pipelines
- **Multi-Domain Support**: Unified training across heterogeneous datasets
- **Taxonomic Consistency**: Species code mapping across databases

Sources: [chirp/data/utils.py:1-281](), [chirp/data/species_code_rationales.json:1-3080]()

### Default Configuration

The module defines default configuration values that can be overridden:

```python
_DEFAULT_DATASET_DIR = None
_DEFAULT_TFDS_DATADIR = None
_DEFAULT_PIPELINE = None
```

These defaults ensure that all dataset loading functions require explicit configuration, preventing accidental use of inappropriate settings.

Sources: [chirp/data/utils.py:30-32]()

---

# Page: Model Training

# Model Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chirp/train/classifier.py](chirp/train/classifier.py)
- [chirp/train/hubert.py](chirp/train/hubert.py)
- [chirp/train/mae.py](chirp/train/mae.py)
- [chirp/train/separator.py](chirp/train/separator.py)

</details>



The model training system in Perch provides comprehensive training loops, initialization procedures, and export functionality for various deep learning models used in bioacoustic analysis. This system supports supervised learning for taxonomy classification, self-supervised learning with HuBERT, source separation, and masked autoencoder approaches.

For information about model architectures and components, see [Model Architectures](#9). For configuration management and experiment setup, see [Configuration System](#10).

## Training Architecture Overview

The training system is built around a common pattern of model initialization, training loops, evaluation, and export, with specialized implementations for different model types.

**Training System Architecture**

```mermaid
graph TB
    subgraph "Model Initialization"
        A["initialize_model()"]
        B["ModelBundle"]
        C["TrainState"]
        D["Checkpoint"]
        A --> B
        A --> C
        A --> D
    end
    
    subgraph "Training Loop"
        E["train()"]
        F["update_step()"]
        G["forward()"]
        H["jax.pmap"]
        E --> F
        F --> G
        F --> H
    end
    
    subgraph "Evaluation"
        I["evaluate()"]
        J["get_metrics()"]
        K["checkpoint_iterator()"]
        I --> J
        I --> K
    end
    
    subgraph "Export"
        L["export_tf_model()"]
        M["Jax2TfModelWrapper"]
        N["SavedModel/TFLite"]
        L --> M
        M --> N
    end
    
    B --> E
    C --> E
    D --> E
    E --> I
    C --> L
    
    style A fill:#e8f5e8
    style E fill:#fff3e0
    style I fill:#f3e5f5
    style L fill:#e1f5fe
```

Sources: [chirp/train/classifier.py:72-148](), [chirp/train/hubert.py:370-714](), [chirp/train/separator.py:81-124]()

## Model Types and Initialization

The training system supports four main model types, each with its own initialization pattern and requirements.

**Model Type Initialization Map**

```mermaid
graph LR
    subgraph "Classifier Models"
        A["TaxonomyModel"]
        B["initialize_model()"]
        C["output_head_metadatas"]
        B --> A
        C --> B
    end
    
    subgraph "Separator Models"
        D["SeparationModel"]
        E["initialize_model()"]
        F["class_lists"]
        E --> D
        F --> E
    end
    
    subgraph "HuBERT Models"
        G["HuBERTModel"]
        H["initialize_model()"]
        I["quantizer_list"]
        J["frontend"]
        H --> G
        I --> H
        J --> H
    end
    
    subgraph "MAE Models"
        K["MaskedAutoencoder"]
        L["initialize_model()"]
        M["Encoder/Decoder"]
        L --> K
        M --> L
    end
    
    style A fill:#e8f5e8
    style D fill:#fff3e0
    style G fill:#f3e5f5
    style K fill:#e1f5fe
```

Sources: [chirp/train/classifier.py:72-148](), [chirp/train/separator.py:81-124](), [chirp/train/hubert.py:370-714](), [chirp/train/mae.py:36-85]()

### ModelBundle and TrainState

All training implementations use a common pattern with `ModelBundle` and `TrainState` objects:

| Component | Purpose | Key Fields |
|-----------|---------|------------|
| `ModelBundle` | Static training objects | `model`, `key`, `ckpt`, `optimizer`, `output_head_metadatas` |
| `TrainState` | Mutable training state | `step`, `params`, `opt_state`, `model_state` |

The `ModelBundle` contains immutable objects needed throughout training, while `TrainState` tracks the evolving model parameters and optimizer state.

Sources: [chirp/train/train_utils.py](), [chirp/train/classifier.py:136-148]()

## Training Loops

### Core Training Pattern

All training loops follow a consistent JAX/Flax pattern with `jax.pmap` for multi-device training:

**Training Loop Flow**

```mermaid
graph TD
    A["train()"] --> B["train_iterator"]
    B --> C["update_step()"]
    C --> D["forward()"]
    C --> E["jax.grad()"]
    E --> F["optimizer.update()"]
    F --> G["optax.apply_updates()"]
    G --> H["TrainState"]
    H --> I["Checkpoint Save"]
    
    D --> J["Model Forward Pass"]
    J --> K["Loss Computation"]
    K --> L["Metrics Collection"]
    
    subgraph "JAX Parallelization"
        M["jax.pmap"]
        N["flax_utils.replicate()"]
        O["jax.lax.pmean()"]
        M --> C
        N --> H
        O --> E
    end
    
    style A fill:#e8f5e8
    style C fill:#fff3e0
    style M fill:#f3e5f5
```

Sources: [chirp/train/classifier.py:151-260](), [chirp/train/hubert.py:717-879]()

### Model-Specific Training Details

#### Classifier Training

The classifier training loop handles multi-label taxonomic classification with configurable output heads:

```python
# Key components in classifier training
def forward(params, key, batch, model_state):
    # Model forward pass with dropout and masking
    model_outputs, model_state = model_bundle.model.apply(
        variables, batch["audio"], train=True, rngs={"dropout": dropout_key}
    )
    # Loss computation across output heads
    losses = train_utils.output_head_loss(
        outputs=model_outputs, output_head_metadatas=model_bundle.output_head_metadatas
    )
```

Sources: [chirp/train/classifier.py:181-209]()

#### HuBERT Training

HuBERT training includes quantizer pretraining and multiple loss components:

```python
# HuBERT-specific training features
def final_loss(outputs, alpha, quant_loss_mult, readout_loss_mult, hubert_loss_mult):
    # Combines quantization, HuBERT, and supervised losses
    quant_loss = quantizer_loss(outputs, quant_loss_mult)
    hubert_loss = hubert_loss_from_outputs(outputs, alpha, hubert_loss_mult)
    readout_loss = supervised_loss(outputs, readout_loss_mult)
```

Sources: [chirp/train/hubert.py:205-236]()

#### Separator Training

Separator training uses MixIT loss for source separation with optional classification:

```python
# Separator training with MixIT loss
estimate, _ = metrics.least_squares_mixit(
    reference=batch['source_audio'], 
    estimate=model_outputs.separated_audio
)
mixit_neg_snr = p_log_snr_loss(batch['source_audio'], estimate, loss_max_snr)
```

Sources: [chirp/train/separator.py:290-303]()

## Loss Functions and Metrics

### Loss Function Hierarchy

**Loss Function Organization**

```mermaid
graph TB
    subgraph "Classification Losses"
        A["optax.sigmoid_binary_cross_entropy"]
        B["taxonomy_loss()"]
        C["output_head_loss()"]
        A --> B
        B --> C
    end
    
    subgraph "Self-Supervised Losses"
        D["hubert_loss_from_outputs()"]
        E["quantizer_loss()"]
        F["filter_loss()"]
        D --> F
        E --> F
    end
    
    subgraph "Separation Losses"
        G["p_log_snr_loss()"]
        H["least_squares_mixit()"]
        I["negative_snr_loss()"]
        G --> I
        H --> G
    end
    
    subgraph "Reconstruction Losses"
        J["MAE MSE Loss"]
        K["Patch Reconstruction"]
        J --> K
    end
    
    style A fill:#e8f5e8
    style D fill:#fff3e0
    style G fill:#f3e5f5
    style J fill:#e1f5fe
```

Sources: [chirp/train/classifier.py:45-52](), [chirp/train/hubert.py:99-114](), [chirp/train/separator.py:52-58]()

### Metrics Collection

Training metrics are collected using CLU (Common Loop Utils) with custom metric types:

| Metric Type | Purpose | Usage |
|-------------|---------|-------|
| `clu_metrics.Average` | Scalar averages | Loss values, learning rates |
| `train_utils.MultiAverage` | Multi-class averages | Per-class losses |
| `train_utils.CollectingMetrics` | Rank-based metrics | ROC-AUC, cMAP |

Sources: [chirp/train/classifier.py:55-69](), [chirp/train/hubert.py:273-340]()

## Checkpointing and Export

### Checkpoint Management

All training loops use `checkpoint.MultihostCheckpoint` for distributed checkpointing:

```python
# Checkpoint initialization and restoration
ckpt = checkpoint.MultihostCheckpoint(workdir)
train_state = ckpt.restore_or_initialize(train_state)

# Periodic checkpointing during training
if (step + 1) % checkpoint_every_steps == 0:
    model_bundle.ckpt.save(flax_utils.unreplicate(train_state))
```

Sources: [chirp/train/classifier.py:135-136](), [chirp/train/classifier.py:256-258]()

### Model Export

The export system converts trained JAX models to TensorFlow SavedModel and TFLite formats:

**Export Pipeline**

```mermaid
graph LR
    A["JAX Model"] --> B["Jax2TfModelWrapper"]
    B --> C["infer_fn()"]
    C --> D["tf.function"]
    D --> E["SavedModel"]
    E --> F["TFLite"]
    
    G["class_lists"] --> H["export_converted_model()"]
    H --> E
    
    subgraph "Export Configuration"
        I["polymorphic_batch"]
        J["output_keys"]
        K["tf_lite_dtype"]
        I --> B
        J --> C
        K --> F
    end
    
    style A fill:#e8f5e8
    style E fill:#fff3e0
    style F fill:#f3e5f5
```

Sources: [chirp/train/classifier.py:391-444](), [chirp/train/separator.py:442-491]()

## Evaluation Loops

### Evaluation Architecture

Evaluation runs continuously during training, monitoring checkpoints and computing validation metrics:

```python
# Evaluation loop pattern
for train_state in train_utils.checkpoint_iterator(
    train_state, model_bundle.ckpt, workdir, num_train_steps, eval_sleep_s
):
    # Compute metrics on validation set
    valid_metrics = valid_metrics_collection.empty()
    for batch in valid_dataset.as_numpy_iterator():
        new_valid_metrics = get_metrics(batch, train_state)
        valid_metrics = valid_metrics.merge(new_valid_metrics)
```

Sources: [chirp/train/classifier.py:339-387](), [chirp/train/hubert.py:966-995]()

### Evaluation Metrics

Evaluation includes both training metrics and additional rank-based metrics:

| Metric Category | Examples | Purpose |
|----------------|----------|---------|
| Loss Metrics | Cross-entropy, SNR loss | Training progress |
| Classification Metrics | ROC-AUC, cMAP | Model performance |
| Clustering Metrics | Cluster diversity, usage | Quantizer analysis |

Sources: [chirp/train/classifier.py:276-290](), [chirp/train/hubert.py:910-923]()

## Run Mode Configuration

The training system supports multiple run modes through the `run()` function:

**Run Mode Flow**

```mermaid
graph TD
    A["run()"] --> B{"mode"}
    B -->|"train"| C["Training Loop"]
    B -->|"eval"| D["Evaluation Loop"] 
    B -->|"export"| E["Model Export"]
    
    C --> F["get_dataset()"]
    C --> G["initialize_model()"]
    C --> H["train()"]
    
    D --> I["get_dataset()"]
    D --> J["initialize_model()"]
    D --> K["evaluate()"]
    
    E --> L["initialize_model()"]
    E --> M["export_tf_model()"]
    
    style A fill:#e8f5e8
    style C fill:#fff3e0
    style D fill:#f3e5f5
    style E fill:#e1f5fe
```

Sources: [chirp/train/classifier.py:447-528](), [chirp/train/hubert.py:998-1109]()

This training system provides a flexible, scalable foundation for training various bioacoustic models while maintaining consistency across different model types and training paradigms.

---

# Page: Classifier Training

# Classifier Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chirp/train/classifier.py](chirp/train/classifier.py)
- [chirp/train/hubert.py](chirp/train/hubert.py)
- [chirp/train/mae.py](chirp/train/mae.py)
- [chirp/train/separator.py](chirp/train/separator.py)

</details>



## Purpose and Scope

This document covers the training workflows for taxonomy classification models in the Perch bioacoustics framework. Classifier training focuses on supervised learning for species identification and taxonomic classification tasks using the `TaxonomyModel` architecture.

For self-supervised learning approaches, see [Self-Supervised Learning](#5.2). For model architectures and components, see [Core Model Components](#9.1).

## Overview

The classifier training system provides end-to-end workflows for training, evaluating, and exporting multi-label taxonomic classification models. The system supports training on bird taxonomy datasets with hierarchical labels (species, genus, family, order) and includes comprehensive evaluation metrics and model export capabilities.

```mermaid
graph TD
    subgraph "Training Modes"
        A["run()"] --> B["train mode"]
        A --> C["eval mode"]
        A --> D["export mode"]
    end
    
    subgraph "Core Components"
        E["initialize_model()"] --> F["TaxonomyModel"]
        E --> G["ModelBundle"]
        E --> H["TrainState"]
        F --> I["optimizer"]
        F --> J["checkpoint"]
    end
    
    subgraph "Training Pipeline"
        K["train()"] --> L["update_step()"]
        K --> M["forward()"]
        L --> N["gradient computation"]
        M --> O["loss computation"]
        N --> P["parameter updates"]
    end
    
    subgraph "Evaluation Pipeline"
        Q["evaluate()"] --> R["get_metrics()"]
        Q --> S["validation loop"]
        R --> T["metric computation"]
        S --> U["checkpoint iteration"]
    end
    
    B --> K
    C --> Q
    D --> V["export_tf_model()"]
    E --> K
    E --> Q
    E --> V
    
    style F fill:#f9f9f9
    style G fill:#f9f9f9
    style H fill:#f9f9f9
```

**Training System Architecture**

Sources: [chirp/train/classifier.py:447-528]()

## Model Initialization

Model initialization creates the `TaxonomyModel` instance along with optimizer state and checkpointing infrastructure. The `initialize_model` function handles model architecture setup, parameter initialization, and optional checkpoint restoration.

```mermaid
graph TB
    subgraph "Model Creation"
        A["initialize_model()"] --> B["TaxonomyModel"]
        B --> C["num_classes configuration"]
        B --> D["model architecture"]
        C --> E["output_head_metadatas"]
    end
    
    subgraph "Training State"
        F["TrainState"] --> G["params"]
        F --> H["opt_state"]
        F --> I["model_state"]
        F --> J["step"]
    end
    
    subgraph "Model Bundle"
        K["ModelBundle"] --> L["model"]
        K --> M["optimizer"]
        K --> N["checkpoint"]
        K --> O["key"]
        K --> P["output_head_metadatas"]
    end
    
    A --> F
    A --> K
    B --> L
    Q["model.init()"] --> R["parameter initialization"]
    R --> G
    S["optimizer.init()"] --> H
    T["MultihostCheckpoint"] --> N
    
    style B fill:#f9f9f9
    style F fill:#f9f9f9
    style K fill:#f9f9f9
```

**Model Initialization Components**

The initialization process involves several key steps:

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `TaxonomyModel` | Core classification model | `num_classes`, `model_config` |
| `TrainState` | Training state management | `params`, `opt_state`, `model_state`, `step` |
| `ModelBundle` | Training infrastructure | `model`, `optimizer`, `checkpoint`, `key` |
| `MultihostCheckpoint` | Distributed checkpointing | `workdir` |

Sources: [chirp/train/classifier.py:72-148]()

## Training Workflow

The training loop implements a standard supervised learning workflow with distributed training support via JAX `pmap`. Training includes forward passes, loss computation, gradient calculation, and parameter updates.

```mermaid
graph TD
    subgraph "Training Loop"
        A["train()"] --> B["train_iterator"]
        B --> C["for step in range()"]
        C --> D["next(train_iterator)"]
        D --> E["update_step()"]
        E --> F["forward()"]
        F --> G["model.apply()"]
        G --> H["loss computation"]
        H --> I["metrics collection"]
        I --> J["gradient computation"]
        J --> K["parameter updates"]
        K --> L["checkpoint saving"]
        L --> C
    end
    
    subgraph "Loss Functions"
        M["output_head_loss()"] --> N["sigmoid_binary_cross_entropy"]
        M --> O["multi-label classification"]
        N --> P["taxonomic losses"]
        O --> P
    end
    
    subgraph "Metrics"
        Q["get_train_metrics()"] --> R["Average"]
        Q --> S["MultiAverage"]
        R --> T["loss tracking"]
        S --> U["per-class metrics"]
        U --> V["average_precision"]
    end
    
    F --> M
    I --> Q
    E --> W["jax.pmap distributed"]
    
    style A fill:#f9f9f9
    style E fill:#f9f9f9
    style M fill:#f9f9f9
```

**Training Loop Architecture**

The training process uses several key functions:

- `forward()` - Executes model forward pass with data augmentation
- `update_step()` - Computes gradients and updates parameters  
- `output_head_loss()` - Computes multi-label classification losses
- `get_train_metrics()` - Defines training metrics collection

Sources: [chirp/train/classifier.py:151-260](), [chirp/train/classifier.py:55-69]()

## Evaluation Workflow

Evaluation runs continuously during training, processing validation datasets and computing comprehensive metrics including ranking-based measures like cMAP and ROC-AUC.

```mermaid
graph TB
    subgraph "Evaluation Loop"
        A["evaluate()"] --> B["checkpoint_iterator()"]
        B --> C["for train_state in checkpoints"]
        C --> D["validation dataset"]
        D --> E["get_metrics()"]
        E --> F["model.apply()"]
        F --> G["loss computation"]
        G --> H["metrics collection"]
        H --> I["write_metrics()"]
        I --> C
    end
    
    subgraph "Evaluation Metrics"
        J["train metrics"] --> K["Average"]
        J --> L["MultiAverage"]
        M["rank metrics"] --> N["cmap"]
        M --> O["roc_auc"]
        N --> P["CollectingMetrics"]
        O --> P
    end
    
    subgraph "Batch Processing"
        Q["split_batch()"] --> R["device batching"]
        Q --> S["remainder handling"]
        R --> T["even_batch processing"]
        S --> U["remainder_batch processing"]
    end
    
    E --> J
    E --> M
    D --> Q
    
    style A fill:#f9f9f9
    style E fill:#f9f9f9
    style P fill:#f9f9f9
```

**Evaluation System Components**

The evaluation system includes specialized batch processing to handle variable batch sizes across devices and comprehensive metric computation for multi-label classification tasks.

Sources: [chirp/train/classifier.py:262-389](), [chirp/train/classifier.py:315-333]()

## Model Export

Model export converts trained JAX models to TensorFlow SavedModel and TFLite formats for deployment and inference. The export process supports polymorphic batch dimensions and selective output extraction.

```mermaid
graph LR
    subgraph "Export Process"
        A["export_tf_model()"] --> B["checkpoint_iterator()"]
        B --> C["Jax2TfModelWrapper"]
        C --> D["infer_fn()"]
        D --> E["model.apply()"]
        E --> F["output selection"]
        F --> G["export_converted_model()"]
    end
    
    subgraph "Output Keys"
        H["output_head_metadatas"] --> I["classification heads"]
        J["embedding"] --> K["feature embeddings"]
        L["frontend"] --> M["frontend outputs"]
        I --> N["output filtering"]
        K --> N
        M --> N
    end
    
    subgraph "Export Formats"
        O["SavedModel"] --> P["TensorFlow serving"]
        Q["TFLite"] --> R["mobile deployment"]
        G --> O
        G --> Q
    end
    
    F --> H
    F --> J
    F --> L
    N --> G
    
    style C fill:#f9f9f9
    style G fill:#f9f9f9
```

**Model Export Pipeline**

The export process includes several configurable options:

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `polymorphic_batch` | Variable batch size support | `True` |
| `output_keys` | Selective output extraction | All available |
| `tf_lite_dtype` | TFLite precision | `"float16"` |
| `enable_xla` | XLA optimization | `True` |

Sources: [chirp/train/classifier.py:391-444]()

## Configuration and Usage

The classifier training system is configured through `ConfigDict` objects that specify model architecture, training parameters, and dataset configuration. The main entry point `run()` function handles different execution modes.

```mermaid
graph TD
    subgraph "Configuration"
        A["config"] --> B["init_config"]
        A --> C["train_config"]  
        A --> D["eval_config"]
        A --> E["export_config"]
        B --> F["model_config"]
        B --> G["learning_rate"]
        B --> H["output_head_metadatas"]
    end
    
    subgraph "Execution Modes"
        I["run()"] --> J["mode: train"]
        I --> K["mode: eval"]
        I --> L["mode: export"]
        J --> M["initialize_model()"]
        J --> N["train()"]
        K --> O["evaluate()"]
        L --> P["export_tf_model()"]
    end
    
    subgraph "Dataset Handling"
        Q["get_dataset()"] --> R["train_dataset"]
        Q --> S["valid_dataset"]
        Q --> T["dataset_info"]
        R --> N
        S --> O
    end
    
    B --> M
    C --> N
    D --> O
    E --> P
    
    style I fill:#f9f9f9
    style M fill:#f9f9f9
```

**Configuration and Execution Flow**

The system validates sample rates between datasets and configuration, initializes models with appropriate parameters, and executes the requested mode with proper error handling and logging.

Sources: [chirp/train/classifier.py:447-528]()

---

# Page: Self-Supervised Learning

# Self-Supervised Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chirp/configs/hubert_base_pq.py](chirp/configs/hubert_base_pq.py)
- [chirp/models/hubert.py](chirp/models/hubert.py)

</details>



This page covers the self-supervised learning framework in Perch, primarily focused on the HuBERT (Hidden Unit BERT) model implementation. The system enables learning audio representations without manual labels through masked prediction tasks and quantization techniques.

For supervised classifier training workflows, see [Classifier Training](#5.1). For embedding generation and inference, see [Embedding Generation](#6.1).

## Architecture Overview

The self-supervised learning system is built around the HuBERT architecture, which applies masked language modeling concepts to audio spectrograms. The model learns representations by predicting quantized audio features at masked time steps.

### HuBERT Model Architecture

```mermaid
graph TB
    subgraph "Input Processing"
        A[Raw Audio] --> B[Early Feature Extractor]
        A --> C[Frontend]
        C --> D[Quantizer Targets]
    end
    
    subgraph "Feature Extraction"
        B --> E[Masked Embeddings]
        E --> F[Late Feature Extractor]
        F --> G[Conformer Blocks]
        G --> H[Multiple Readout Points]
    end
    
    subgraph "Quantization System"
        I[Vector Quantizer] --> J[Codebook]
        J --> K[Projected Codes]
        D --> I
    end
    
    subgraph "Output Heads"
        H --> L[Classification Logits]
        H --> M[Final Projection]
        M --> N[Cosine Similarity]
        K --> N
        N --> O[Prediction Logits]
    end
    
    subgraph "Training Objectives"
        O --> P[Masked Prediction Loss]
        L --> Q[Supervised Classification Loss]
        I --> R[Quantization Loss]
    end
```

Sources: [chirp/models/hubert.py:221-297](), [chirp/models/hubert.py:146-219]()

## Core Components

### HuBERTModel Class

The `HuBERTModel` is the main self-supervised learning model that implements the HuBERT architecture with the following key components:

| Component | Type | Purpose |
|-----------|------|---------|
| `early_feature_extractor` | `nn.Module` | Processes raw audio or frontend features |
| `late_feature_extractor` | `nn.Module` | Stack of Conformer blocks for high-level features |
| `quantizer` | `list[nn.Module]` | List of quantization modules for discrete targets |
| `frontend` | `nn.Module` | Audio preprocessing frontend |
| `mask_config` | `dict` | Configuration for masking strategy |
| `classifier_config` | `dict` | Configuration for supervised readout heads |

Sources: [chirp/models/hubert.py:221-297]()

### HuBERTEval Class

The `HuBERTEval` class provides a streamlined interface for inference and evaluation:

```python
# Key parameters from HuBERTEval
early_feature_extractor: nn.Module | None
late_feature_extractor: nn.Module
frontend: nn.Module | None = None
use_raw_audio: bool = True
add_positional_embeddings: bool = False
```

The `__call__` method processes audio and returns embeddings from a specified Conformer block via the `block_to_readout` parameter.

Sources: [chirp/models/hubert.py:146-219]()

### Output Structure

The model returns a `HubertOutput` dataclass containing:

| Field | Type | Description |
|-------|------|-------------|
| `embedding` | `list[jnp.ndarray]` | Embeddings from each readout point |
| `logits` | `list[jnp.ndarray]` | Prediction logits for each quantizer |
| `targets` | `list[jnp.ndarray]` | Quantization targets |
| `mask_idc` | `jnp.ndarray` | Mask indices for training |
| `quantization_loss` | `list[jnp.ndarray]` | Loss from quantization |
| `label` | `list[jnp.ndarray]` | Supervised classification labels |

Sources: [chirp/models/hubert.py:28-39]()

## Training Workflow

### Self-Supervised Training Process

```mermaid
graph LR
    subgraph "Input Preparation"
        A[Audio Input] --> B[compute_mask_indices]
        B --> C[Masked Audio Features]
    end
    
    subgraph "Feature Processing"
        C --> D[early_feature_extractor]
        D --> E[late_feature_extractor]
        E --> F[apply_final_projection]
    end
    
    subgraph "Target Generation"
        A --> G[frontend]
        G --> H[add_projected_quantizer]
        H --> I[QuantizerBundle]
    end
    
    subgraph "Loss Computation"
        F --> J[get_logits]
        I --> J
        J --> K[Cosine Similarity Loss]
        H --> L[quantization_loss]
        E --> M[classify]
        M --> N[taxonomy_loss]
    end
    
    subgraph "Combined Loss"
        K --> O[Masked Prediction Loss]
        L --> P[Quantization Loss]
        N --> Q[Classification Loss]
        O --> R[Total Loss]
        P --> R
        Q --> R
    end
```

Sources: [chirp/models/hubert.py:490-679]()

### Quantization Points

The `QuantizerPoints` enum defines where quantizers can be applied:

| Point | Value | Location |
|-------|-------|----------|
| `FRONTEND` | -2 | After frontend processing |
| `EARLY_FS` | -1 | After early feature extractor |
| Non-negative integers | 0+ | After specific Conformer blocks |

Sources: [chirp/models/hubert.py:41-46]()

## Masking Strategy

The masking mechanism follows BERT-style random masking adapted for audio:

### Mask Generation

The `compute_mask_indices` function implements probabilistic masking:

```python
# Key parameters for masking
mask_prob: float        # Probability for each token to start a masked span
mask_length: int        # Length of each masked span
min_masks: int = 0     # Minimum number of masked spans
```

The function generates random mask spans across the time dimension, replacing masked audio features with a learnable `mask_emb` token during training.

Sources: [chirp/models/hubert.py:48-135](), [chirp/models/hubert.py:591-604]()

## Quantization System

### Product Quantization

The system supports multiple quantization strategies through the `QuantizerBundle` dataclass:

| Field | Type | Purpose |
|-------|------|---------|
| `quantization_loss` | `jnp.ndarray` | Training loss for quantizer |
| `targets` | `jnp.ndarray` | Discrete quantization targets |
| `codebook` | `jnp.ndarray` | Learned codebook vectors |
| `projected_feature_codes` | `jnp.ndarray` | Projected codebook for similarity |

The `add_projected_quantizer` method creates quantizers at specified points in the architecture, enabling hierarchical discrete representations.

Sources: [chirp/models/hubert.py:138-144](), [chirp/models/hubert.py:385-417]()

### Logits Computation

The `get_logits` method computes prediction logits via cosine similarity:

1. L2-normalize projected features and codes
2. Compute dot product between features and transposed codes
3. Apply temperature scaling via `logit_temp` parameter
4. Handle product quantization sections appropriately

Sources: [chirp/models/hubert.py:449-488]()

## Configuration

### Model Configuration

The HuBERT model configuration is defined in preset files:

```python
# Key configuration components
model_config.late_feature_extractor = _c("conformer.Conformer", conformer_config)
model_config.mask_config = mask_config
model_config.classifier_config = classifier_config
model_config.quantizer_config = quantizer_config
```

### Training Configuration

Training uses specialized datasets and hyperparameters:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `mixin_prob` | 0.75 | Probability for data augmentation |
| `train_dataset_dir` | `"bird_taxonomy/slice_peaked:1.4.0"` | Training data source |
| `eval_dataset_config` | `"soundscapes/caples:1.1.0"` | Evaluation data source |
| `learning_rate` | 0.0001 | Optimizer learning rate |

Sources: [chirp/configs/hubert_base_pq.py:24-81]()

### Hyperparameter Sweeps

The configuration supports hyperparameter sweeps through the `get_hyper` function:

```python
def get_hyper(hyper):
  return hyper.sweep(
      "config.init_config.learning_rate", hyper.discrete([0.0001])
  )
```

Sources: [chirp/configs/hubert_base_pq.py:77-81]()

---

# Page: Inference and Embeddings

# Inference and Embeddings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chirp/inference/README.md](chirp/inference/README.md)
- [chirp/inference/classify/classify.py](chirp/inference/classify/classify.py)
- [chirp/inference/classify/data_lib.py](chirp/inference/classify/data_lib.py)
- [chirp/inference/embed.py](chirp/inference/embed.py)
- [chirp/inference/embed_lib.py](chirp/inference/embed_lib.py)
- [chirp/inference/search/search.py](chirp/inference/search/search.py)
- [chirp/inference/tests/classify_test.py](chirp/inference/tests/classify_test.py)
- [chirp/inference/tf_examples.py](chirp/inference/tf_examples.py)

</details>



This page covers the inference system for generating embeddings from audio data and using those embeddings for downstream tasks like search and classification. The inference system provides scalable pipelines for processing large audio corpora and interactive tools for building custom classifiers.

For model training workflows, see [Model Training](#5). For evaluation frameworks and benchmarks, see [Model Evaluation](#8). For interactive notebook workflows using these inference tools, see [Interactive Workflows](#7).

## Overview

The inference system consists of three main components:

1. **Embedding Generation**: Large-scale processing of audio files to create vector embeddings using Apache Beam pipelines
2. **Search and Classification**: Tools for searching embedding datasets and training custom classifiers
3. **Interactive Workflows**: Jupyter notebook interfaces for agile modeling and active learning

The system is designed to handle both batch processing of large audio datasets and interactive exploration for research and development.

## System Architecture

```mermaid
graph TB
    subgraph "Audio Input"
        A[Audio Files]
        B[File Patterns]
        C[SourceInfo Objects]
        A --> B
        B --> C
    end
    
    subgraph "Embedding Generation"
        D[EmbedFn]
        E[Apache Beam Pipeline]
        F[TFRecord Output]
        C --> D
        D --> E
        E --> F
    end
    
    subgraph "Search & Classification"
        G[SearchResult]
        H[TopKSearchResults]
        I[MergedDataset]
        J[Custom Classifiers]
        F --> G
        G --> H
        F --> I
        I --> J
    end
    
    subgraph "Interactive Tools"
        K[Jupyter Notebooks]
        L[Bootstrap State]
        M[Active Learning]
        H --> K
        I --> L
        J --> M
    end
```

**Inference System Architecture**

Sources: [chirp/inference/embed_lib.py:1-422](), [chirp/inference/search/search.py:1-356](), [chirp/inference/classify/data_lib.py:1-659]()

## Core Components

### Embedding Generation Pipeline

The embedding generation system uses Apache Beam to process large audio corpora in parallel. The main components are:

- **`SourceInfo`**: Data class containing file path, shard number, and shard length information
- **`EmbedFn`**: Apache Beam `DoFn` that processes audio files and generates embeddings
- **`create_source_infos()`**: Function that expands file patterns into processable work units

```mermaid
graph LR
    subgraph "Source Processing"
        A[source_file_patterns]
        B[create_source_infos]
        C[SourceInfo objects]
        A --> B
        B --> C
    end
    
    subgraph "Beam Pipeline"
        D[EmbedFn.setup]
        E[EmbedFn.process]
        F[audio_to_example]
        G[TFRecord Writer]
        C --> D
        D --> E
        E --> F
        F --> G
    end
    
    subgraph "Output Storage"
        H[TFRecord Files]
        I[config.json]
        J[Embedding Dataset]
        G --> H
        H --> I
        I --> J
    end
```

**Embedding Generation Data Flow**

The `EmbedFn` class handles the core processing logic:

- **Audio Loading**: Uses `load_audio()` to read audio segments with proper windowing
- **Model Inference**: Applies embedding models to generate feature vectors
- **TFExample Creation**: Converts model outputs to TensorFlow Example format
- **Error Handling**: Tracks and logs various audio processing failures

Sources: [chirp/inference/embed_lib.py:156-366](), [chirp/inference/embed.py:44-96]()

### Search and Classification System

The search system provides tools for finding similar audio segments and building classifiers:

- **`SearchResult`**: Container for individual search results with embeddings, scores, and metadata
- **`TopKSearchResults`**: Efficient heap-based container for maintaining top-k search results
- **`search_embeddings_parallel()`**: Parallelized search using TensorFlow dataset operations

```mermaid
graph TB
    subgraph "Search Operations"
        A[embeddings_dataset]
        B[query_embedding_batch]
        C[score_fn]
        D[search_embeddings_parallel]
        A --> D
        B --> D
        C --> D
    end
    
    subgraph "Scoring Functions"
        E[_euclidean_score]
        F[_cosine_score]
        G[_mip_score]
        H[_update_sort_scores]
        E --> H
        F --> H
        G --> H
    end
    
    subgraph "Result Management"
        I[SearchResult]
        J[TopKSearchResults]
        K[will_filter]
        L[update]
        D --> I
        I --> J
        J --> K
        J --> L
    end
```

**Search System Components**

The classification system builds on search results to train custom models:

- **`MergedDataset`**: In-memory dataset combining embeddings with labels
- **`train_embedding_model()`**: Function to train classifiers on embedded data
- **`ClassifierMetrics`**: Evaluation metrics including accuracy, AUC, and class-specific performance

Sources: [chirp/inference/search/search.py:33-318](), [chirp/inference/classify/classify.py:30-156]()

### Data Management

The system uses several key data structures for managing embeddings and metadata:

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `SourceInfo` | Audio file metadata | `file_id()`, sharding info |
| `SourceId` | Unique identifier for audio segments | filepath + offset |
| `MergedDataset` | In-memory labeled dataset | `from_folder_of_folders()`, `create_random_train_test_split()` |
| `EmbeddingsTFRecordMultiWriter` | Sharded TFRecord output | `write()`, `flush()`, `close()` |

The TFRecord format stores embeddings along with metadata:

- **`EMBEDDING`**: Serialized embedding tensors
- **`TIMESTAMP_S`**: Time offset in source file
- **`FILE_NAME`**: Source file identifier
- **`LOGITS`**: Optional classification outputs
- **`RAW_AUDIO`**: Optional raw audio data

Sources: [chirp/inference/tf_examples.py:29-264](), [chirp/inference/classify/data_lib.py:44-659]()

## Configuration and Execution

The inference system uses configuration files to manage different processing scenarios:

- **Model Configuration**: Specifies embedding model type and parameters
- **Processing Configuration**: Controls sharding, output format, and parallelism
- **Pipeline Configuration**: Defines Apache Beam execution parameters

The main execution entry point is `embed.py`, which:

1. Loads configuration using `get_config()`
2. Creates source infos from file patterns
3. Optionally runs dry-run validation
4. Executes the Apache Beam pipeline
5. Writes configuration metadata alongside outputs

Sources: [chirp/inference/embed.py:62-96](), [chirp/inference/embed_lib.py:368-422]()

## Integration with Model Zoo

The inference system integrates with the model zoo through the `EmbeddingModel` interface:

- **Model Loading**: Uses `model_configs.get_model_class()` to instantiate models
- **Inference**: Calls `embedding_model.embed()` for audio processing
- **Output Handling**: Processes `InferenceOutputs` containing embeddings and optional logits

The system supports various model types including TaxonomyModel, HuBERT, and separation models, all accessed through the unified interface.

Sources: [chirp/inference/embed_lib.py:225-242](), [chirp/inference/tf_examples.py:143-201]()

## Child Pages

- **[Embedding Generation](#6.1)**: Detailed coverage of the Apache Beam pipeline for large-scale embedding generation
- **[Search and Classification](#6.2)**: In-depth documentation of search algorithms and custom classifier training
- **[Inference Configuration](#6.3)**: Configuration file formats and deployment scenarios

---

# Page: Embedding Generation

# Embedding Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chirp/inference/README.md](chirp/inference/README.md)
- [chirp/inference/embed.py](chirp/inference/embed.py)
- [chirp/inference/embed_lib.py](chirp/inference/embed_lib.py)
- [chirp/inference/tf_examples.py](chirp/inference/tf_examples.py)

</details>



This document covers the large-scale embedding generation system for converting audio corpora into searchable vector representations. The system provides distributed processing capabilities using Apache Beam to generate embeddings from trained models across thousands of audio files.

For information about searching and classifying existing embeddings, see [Search and Classification](#6.2). For configuration details specific to inference scenarios, see [Inference Configuration](#6.3).

## Purpose and Architecture

The embedding generation system transforms raw audio files into high-dimensional vector representations (embeddings) that capture semantic audio content. These embeddings enable downstream tasks like audio search, classification, and similarity analysis.

### System Overview

```mermaid
graph TB
    subgraph "Input Layer"
        A["Audio Files<br/>(glob patterns)"]
        B["SourceInfo<br/>Objects"]
        C["Configuration<br/>(embed_lib.get_config)"]
    end
    
    subgraph "Processing Pipeline"
        D["EmbedFn<br/>(Apache Beam DoFn)"]
        E["EmbeddingModel<br/>(zoo_interface)"]
        F["TFRecord<br/>Serialization"]
    end
    
    subgraph "Output Layer"
        G["Embeddings<br/>TFRecord Files"]
        H["Config Metadata<br/>(config.json)"]
        I["Processing Metrics<br/>(Beam Counters)"]
    end
    
    A --> B
    B --> D
    C --> D
    D --> E
    E --> F
    F --> G
    D --> H
    D --> I
    
    style D fill:#f9f9f9
    style E fill:#f9f9f9
    style G fill:#f9f9f9
```

Sources: [chirp/inference/embed_lib.py:1-422](), [chirp/inference/embed.py:1-100]()

## Core Components

### SourceInfo and Audio Sharding

The system processes audio files by dividing them into manageable chunks called shards. Each shard is represented by a `SourceInfo` object containing the file path, shard number, and duration.

```mermaid
graph LR
    subgraph "Audio File Processing"
        A["Audio File<br/>(example.wav)"]
        B["create_source_infos"]
        C["SourceInfo<br/>filepath: str<br/>shard_num: int<br/>shard_len_s: float"]
        D["SourceId<br/>filepath: str<br/>offset: float"]
    end
    
    A --> B
    B --> C
    C --> D
    
    style B fill:#f9f9f9
    style C fill:#f9f9f9
```

| Field | Type | Description |
|-------|------|-------------|
| `filepath` | `str` | Full path to the audio file |
| `shard_num` | `int` | Sequential shard number within the file |
| `shard_len_s` | `float` | Duration of each shard in seconds |

The `create_source_infos` function automatically determines the number of shards per file based on audio duration and the configured `shard_len_s` parameter.

Sources: [chirp/inference/embed_lib.py:42-119]()

### EmbedFn Apache Beam Worker

The `EmbedFn` class serves as the core Apache Beam `DoFn` that processes individual `SourceInfo` objects. It handles audio loading, model inference, and result serialization.

```mermaid
graph TB
    subgraph "EmbedFn Processing Flow"
        A["SourceInfo<br/>Input"]
        B["load_audio<br/>(audio_utils.load_audio_window)"]
        C["validate_audio<br/>(duration, quality checks)"]
        D["embedding_model.embed<br/>(model inference)"]
        E["logits_head.add_logits<br/>(optional classification)"]
        F["model_outputs_to_tf_example<br/>(TFRecord creation)"]
        G["TFExample<br/>Output"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    
    style D fill:#f9f9f9
    style F fill:#f9f9f9
```

The `EmbedFn.process` method includes comprehensive error handling for various audio loading failures:

| Error Type | Counter Name | Description |
|------------|--------------|-------------|
| `LibsndfileError` | `audio_libsndfile_error` | Soundfile library parsing errors |
| `ValueError` | `audio_bad_offset` | Invalid audio offset parameters |
| `NoBackendError` | `audio_no_backend` | Missing audio codec support |
| `EOFError` | `audio_eof_error` | Truncated audio files |

Sources: [chirp/inference/embed_lib.py:156-366]()

### TFRecord Output Format

The system serializes embedding results using TensorFlow's `TFRecord` format. Each record contains multiple data types based on configuration:

```mermaid
graph TB
    subgraph "TFExample Structure"
        A["TFExample"]
        B["filename<br/>(bytes)"]
        C["timestamp_s<br/>(float32)"]
        D["embedding<br/>(serialized tensor)"]
        E["embedding_shape<br/>(int64 sequence)"]
        F["logits<br/>(serialized tensor)"]
        G["separated_audio<br/>(serialized tensor)"]
        H["raw_audio<br/>(serialized tensor)"]
        I["frontend<br/>(serialized tensor)"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
    A --> I
    
    style A fill:#f9f9f9
```

The `model_outputs_to_tf_example` function creates these records based on configuration flags:

| Configuration Flag | Output Data | Description |
|-------------------|-------------|-------------|
| `write_embeddings` | `embedding` | Model embedding vectors |
| `write_logits` | `logits` | Classification logits |
| `write_separated_audio` | `separated_audio` | Source-separated audio tracks |
| `write_raw_audio` | `raw_audio` | Original input audio |
| `write_frontend` | `frontend` | Model frontend features |

Sources: [chirp/inference/tf_examples.py:143-201]()

## Pipeline Execution

### Configuration System

The embedding pipeline uses a configuration-based approach where predefined configs specify model parameters, data sources, and output settings.

```mermaid
graph LR
    subgraph "Configuration Flow"
        A["Config Key<br/>(e.g., 'raw_soundscapes')"]
        B["get_config<br/>(importlib.import_module)"]
        C["ConfigDict<br/>(ml_collections)"]
        D["EmbedFn<br/>Initialization"]
        E["Pipeline<br/>Execution"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    
    style B fill:#f9f9f9
    style C fill:#f9f9f9
```

Example configuration structure:

```python
config.source_file_patterns = ['/path/to/audio/*/*.wav']
config.shard_len_s = 60.0
config.output_dir = '/path/to/embeddings'
config.embed_fn_config = {
    'model_key': 'perch',
    'write_embeddings': True,
    'write_logits': True
}
```

Sources: [chirp/inference/embed_lib.py:368-383]()

### Apache Beam Pipeline

The main pipeline orchestrates the distributed processing workflow:

```mermaid
graph TB
    subgraph "build_run_pipeline Workflow"
        A["beam.Create<br/>(source_infos)"]
        B["beam.ParDo<br/>(EmbedFn)"]
        C["beam.Filter<br/>(remove None results)"]
        D["beam.Reshuffle<br/>(load balancing)"]
        E["WriteToTFRecord<br/>(output storage)"]
        F["Pipeline Metrics<br/>(monitoring)"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    
    style B fill:#f9f9f9
    style E fill:#f9f9f9
```

The pipeline handles worker failures gracefully by filtering out `None` results from failed audio processing attempts.

Sources: [chirp/inference/embed_lib.py:404-422]()

### Incremental Processing

The system supports incremental processing by checking for existing embeddings and only processing new audio files:

```mermaid
graph LR
    subgraph "Incremental Processing"
        A["get_existing_source_ids<br/>(scan output TFRecords)"]
        B["SourceId Set<br/>(filepath, offset)"]
        C["get_new_source_infos<br/>(filter existing)"]
        D["New SourceInfo<br/>Objects"]
        E["Pipeline<br/>Processing"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    
    style A fill:#f9f9f9
    style C fill:#f9f9f9
```

This prevents redundant processing when adding new audio files to an existing corpus.

Sources: [chirp/inference/embed_lib.py:121-154]()

## Usage Patterns

### Command Line Interface

The primary interface is through the `embed.py` script:

```bash
poetry run python chirp/inference/embed.py --config=raw_soundscapes --dry_run=False
```

The `--dry_run` flag enables testing with a single randomly selected file before running the full pipeline.

Sources: [chirp/inference/embed.py:62-96]()

### Dry Run Validation

The `dry_run` function provides pipeline validation:

```mermaid
graph LR
    subgraph "Dry Run Process"
        A["Random SourceInfo<br/>Selection"]
        B["EmbedFn.setup<br/>(model loading)"]
        C["EmbedFn.process<br/>(single file test)"]
        D["Validation<br/>Success/Failure"]
        E["Timing<br/>Metrics"]
    end
    
    A --> B
    B --> C
    C --> D
    C --> E
    
    style B fill:#f9f9f9
    style C fill:#f9f9f9
```

This helps identify configuration or model loading issues before launching expensive distributed jobs.

Sources: [chirp/inference/embed.py:44-60]()

### Integration with Model Zoo

The system integrates with Perch's model zoo through the `zoo_interface.EmbeddingModel` abstraction:

```mermaid
graph TB
    subgraph "Model Integration"
        A["model_key<br/>(e.g., 'perch')"]
        B["model_configs.get_model_class<br/>(model registry)"]
        C["EmbeddingModel<br/>(zoo_interface)"]
        D["model.embed<br/>(inference method)"]
        E["InferenceOutputs<br/>(embeddings, logits, etc.)"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    
    style B fill:#f9f9f9
    style C fill:#f9f9f9
    style E fill:#f9f9f9
```

This allows seamless switching between different embedding models (Perch, BirdNET, etc.) without changing the pipeline code.

Sources: [chirp/inference/embed_lib.py:225-241]()

---

# Page: Search and Classification

# Search and Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chirp/inference/classify/classify.py](chirp/inference/classify/classify.py)
- [chirp/inference/classify/data_lib.py](chirp/inference/classify/data_lib.py)
- [chirp/inference/search/search.py](chirp/inference/search/search.py)
- [chirp/inference/tests/classify_test.py](chirp/inference/tests/classify_test.py)

</details>



This document covers the search and classification functionality within Perch's inference system. The search components enable finding similar audio segments through embedding similarity, while the classification components support training custom classifiers on embeddings and running inference workflows.

For information about embedding generation, see [Embedding Generation](#6.1). For broader inference configuration, see [Inference Configuration](#6.3).

## Purpose and Scope

The search and classification system provides:

- **Embedding Search**: Brute-force similarity search over embedding datasets using various distance metrics
- **Custom Classifier Training**: Training lightweight neural networks on pre-computed embeddings for specialized classification tasks
- **Classification Inference**: Running trained classifiers over embedding datasets to generate predictions and CSV outputs
- **Data Management**: Handling labeled embedding datasets with train/test splits and data organization

## System Architecture

The search and classification system consists of three main components working together:

```mermaid
graph TB
    subgraph "Data Layer"
        A[MergedDataset] --> B["embeddings: np.ndarray"]
        A --> C["labels: np.ndarray"]
        A --> D["label_hot: np.ndarray"]
        A --> E["filename: np.ndarray"]
    end
    
    subgraph "Search Layer"
        F[search_embeddings_parallel] --> G[TopKSearchResults]
        H[SearchResult] --> G
        I["_euclidean_score"] --> F
        J["_cosine_score"] --> F
        K["_mip_score"] --> F
    end
    
    subgraph "Classification Layer"
        L[get_linear_model] --> M[tf.keras.Model]
        N[get_two_layer_model] --> M
        O[train_embedding_model] --> P[ClassifierMetrics]
        Q[get_inference_dataset] --> R[write_inference_csv]
    end
    
    A --> F
    A --> O
    M --> O
    G --> S["Interactive Notebooks"]
    P --> S
    R --> T["detection_results.csv"]
    
    style A fill:#f9f9f9
    style G fill:#f9f9f9
    style M fill:#f9f9f9
    style P fill:#f9f9f9
```

**Core Data Flow Architecture**

Sources: [chirp/inference/classify/data_lib.py:44-60](), [chirp/inference/search/search.py:33-68](), [chirp/inference/classify/classify.py:30-38]()

## Search Functionality

### Search Components

The search system provides similarity search over embedding datasets using multiple distance metrics:

```mermaid
graph TD
    A[tf.data.Dataset] --> B[search_embeddings_parallel]
    C["query_embedding_batch"] --> B
    D["score_fn"] --> B
    
    B --> E[TopKSearchResults]
    E --> F[SearchResult]
    F --> G["embedding: np.ndarray"]
    F --> H["score: float"]
    F --> I["filename: str"]
    F --> J["timestamp_offset: float"]
    
    K["_euclidean_score"] --> D
    L["_cosine_score"] --> D
    M["_mip_score"] --> D
    N["classifer_search_embeddings_parallel"] --> D
    
    style B fill:#f9f9f9
    style E fill:#f9f9f9
    style F fill:#f9f9f9
```

**Search System Components**

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `SearchResult` | Container for individual search results | `__hash__()`, `__lt__()`, `__gt__()` |
| `TopKSearchResults` | Heap-based top-k results manager | `update()`, `will_filter()`, `write_labeled_data()` |
| `search_embeddings_parallel` | Main search function with tf.data parallelization | Scoring, filtering, result collection |

### Distance Metrics

The search system supports multiple distance metrics for embedding similarity:

| Metric | Function | Use Case | Score Behavior |
|--------|----------|----------|----------------|
| Euclidean | `_euclidean_score` | General similarity | Lower scores = more similar |
| Cosine | `_cosine_score` | Normalized similarity | Higher scores = more similar |
| MIP | `_mip_score` | Maximum inner product | Higher scores = more similar |

Sources: [chirp/inference/search/search.py:149-196](), [chirp/inference/search/search.py:223-355]()

### Search Workflow

```mermaid
flowchart TD
    A["embeddings_dataset: tf.data.Dataset"] --> B[search_embeddings_parallel]
    C["query_embedding_batch: np.ndarray"] --> B
    D["score_fn: str or function"] --> B
    
    B --> E["score_fn(ex, query_batch)"]
    E --> F["_update_sort_scores(ex, invert, target_score)"]
    F --> G["tf.data.Dataset.map(ex_map_fn)"]
    
    G --> H["TopKSearchResults.update(SearchResult)"]
    H --> I["TopKSearchResults.will_filter(score)"]
    I --> J{"Keep result?"}
    J -->|Yes| K["heapq.heappush(result)"]
    J -->|No| L["Skip result"]
    
    K --> M["Sorted results by sort_score"]
    L --> M
    
    style B fill:#f9f9f9
    style H fill:#f9f9f9
    style M fill:#f9f9f9
```

**Search Processing Pipeline**

Sources: [chirp/inference/search/search.py:223-318](), [chirp/inference/search/search.py:99-112]()

## Classification Training

### Model Architecture

The classification system provides simple neural network architectures for training on embeddings:

```mermaid
graph TD
    A["embedding_dim: int"] --> B[get_linear_model]
    A --> C[get_two_layer_model]
    D["num_classes: int"] --> B
    D --> C
    E["num_hiddens: int"] --> C
    F["batch_norm: bool"] --> C
    
    B --> G["tf.keras.Sequential"]
    C --> G
    G --> H["tf.keras.layers.Dense(num_classes)"]
    G --> I["tf.keras.layers.Dense(num_hiddens, activation='relu')"]
    I --> H
    
    J["BatchNormalization"] --> G
    
    style B fill:#f9f9f9
    style C fill:#f9f9f9
    style G fill:#f9f9f9
```

**Classification Model Construction**

### Training Process

The training workflow handles data splitting, model compilation, and metric computation:

```mermaid
flowchart TD
    A[MergedDataset] --> B[create_random_train_test_split]
    B --> C["train_locs: np.ndarray"]
    B --> D["test_locs: np.ndarray"]
    
    E[tf.keras.Model] --> F[train_from_locs]
    C --> F
    D --> F
    A --> F
    
    F --> G["model.compile(optimizer=Adam, loss=BCE)"]
    G --> H["model.fit(train_features, train_labels)"]
    H --> I["model.predict(test_features)"]
    
    I --> J[ClassifierMetrics]
    J --> K["top1_accuracy: float"]
    J --> L["auc_roc: float"]
    J --> M["cmap_value: float"]
    J --> N["class_maps: dict"]
    
    style F fill:#f9f9f9
    style J fill:#f9f9f9
```

**Training Workflow**

### Metrics Computation

The `ClassifierMetrics` dataclass stores comprehensive evaluation metrics:

| Metric | Description | Computation |
|--------|-------------|-------------|
| `top1_accuracy` | Top-1 classification accuracy | `np.mean(test_labels == top_logit_idxs)` |
| `auc_roc` | ROC-AUC scores | `metrics.roc_auc(test_logits, test_labels_hot)` |
| `cmap_value` | Class-mean average precision | `metrics.cmap(test_logits, test_labels_hot)` |
| `class_maps` | Per-class metrics | Individual class performance |

Sources: [chirp/inference/classify/classify.py:40-62](), [chirp/inference/classify/classify.py:64-127](), [chirp/inference/classify/classify.py:130-155]()

## Data Management

### MergedDataset Class

The `MergedDataset` class serves as the primary data container for labeled embedding datasets:

```mermaid
graph TD
    A[MergedDataset] --> B["data: Dict[str, np.ndarray]"]
    B --> C["embeddings"]
    B --> D["label"]
    B --> E["label_str"]
    B --> F["label_hot"]
    B --> G["filename"]
    
    H[from_folder_of_folders] --> A
    I[from_tfrecords] --> A
    J[from_merged_datasets] --> A
    
    A --> K[create_random_train_test_split]
    A --> L[write_embeddings_to_tf_records]
    A --> M[embeddings_to_tf_examples]
    
    style A fill:#f9f9f9
    style B fill:#f9f9f9
```

**MergedDataset Structure and Methods**

### Data Loading Strategies

The system supports multiple data loading approaches:

| Method | Source | Purpose |
|--------|--------|---------|
| `from_folder_of_folders` | Audio files in class subdirectories | Fresh embedding generation |
| `from_tfrecords` | Pre-computed TFRecord embeddings | Reusing cached embeddings |
| `from_merged_datasets` | Multiple MergedDataset instances | Combining datasets |

### Data Processing Pipeline

```mermaid
flowchart TD
    A["base_dir: str"] --> B[labels_from_folder_of_folders]
    B --> C["labels: Sequence[str]"]
    
    D[embedding_model] --> E[embed_dataset]
    A --> E
    C --> E
    
    E --> F["audio_utils.multi_load_audio_window"]
    F --> G["embedding_model.embed(audio)"]
    G --> H["outputs.pooled_embeddings(time_pooling, channel_pooling)"]
    
    H --> I["merged['embeddings'].append(embeds)"]
    I --> J["np.stack(merged[k])"]
    J --> K[MergedDataset]
    
    style E fill:#f9f9f9
    style K fill:#f9f9f9
```

**Data Processing Flow**

Sources: [chirp/inference/classify/data_lib.py:61-194](), [chirp/inference/classify/data_lib.py:467-584]()

## Inference Workflows

### Batch Inference

The system supports batch inference over embedding datasets with CSV output:

```mermaid
graph TD
    A["embeddings_ds: tf.data.Dataset"] --> B[get_inference_dataset]
    C["model: LogitsOutputHead"] --> B
    B --> D["classify_batch(batch)"]
    
    D --> E["emb = batch[EMBEDDING]"]
    E --> F["flat_emb = tf.reshape(emb, [-1, emb_shape[-1]])"]
    F --> G["logits = model(flat_emb)"]
    G --> H["logits = tf.reshape(logits, [shape])"]
    H --> I["logits = tf.reduce_max(logits, axis=-2)"]
    
    I --> J["batch['logits'] = logits"]
    J --> K[write_inference_csv]
    
    K --> L["output_filepath: str"]
    L --> M["CSV with columns: filename, timestamp_s, label, logit"]
    
    style B fill:#f9f9f9
    style K fill:#f9f9f9
```

**Inference Processing Pipeline**

### CSV Output Format

The inference system generates CSV files with the following structure:

| Column | Description | Example |
|--------|-------------|---------|
| `filename` | Source audio file | `"audio_file.wav"` |
| `timestamp_s` | Time offset in seconds | `"12.34"` |
| `label` | Predicted class name | `"species_name"` |
| `logit` | Model confidence score | `"2.45"` |

### Threshold-Based Filtering

The inference system supports threshold-based filtering for detection results:

```python
# Example usage from write_inference_csv
if threshold is None or ex['logits'][t, i] > threshold[label]:
    # Include detection in CSV
    detection_count += 1
else:
    # Skip detection
    nondetection_count += 1
```

Sources: [chirp/inference/classify/classify.py:158-181](), [chirp/inference/classify/classify.py:184-224]()

## Integration with Zoo Interface

The search and classification system integrates with the Perch model zoo through standardized interfaces:

```mermaid
graph TB
    A[zoo_interface.EmbeddingModel] --> B[embed_dataset]
    C[zoo_interface.LogitsOutputHead] --> D[get_inference_dataset]
    E[zoo_interface.InferenceOutputs] --> F[tf_examples.model_outputs_to_tf_example]
    
    B --> G[MergedDataset]
    D --> H[write_inference_csv]
    F --> I["embeddings_to_tf_examples"]
    
    G --> J["Interactive Workflows"]
    H --> J
    I --> K["TFRecord Storage"]
    
    style A fill:#f9f9f9
    style C fill:#f9f9f9
    style G fill:#f9f9f9
```

**Zoo Interface Integration**

The system leverages zoo interface standards for model compatibility and ensures consistent embedding formats across different model architectures.

Sources: [chirp/inference/classify/data_lib.py:284-304](), [chirp/inference/classify/classify.py:160-176](), [chirp/inference/tests/classify_test.py:86-98]()

---

# Page: Inference Configuration

# Inference Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chirp/inference/configs/birdnet_soundscapes.py](chirp/inference/configs/birdnet_soundscapes.py)
- [chirp/inference/configs/raw_soundscapes.py](chirp/inference/configs/raw_soundscapes.py)
- [chirp/inference/configs/separate_soundscapes.py](chirp/inference/configs/separate_soundscapes.py)
- [chirp/inference/configs/separated_seabirds.py](chirp/inference/configs/separated_seabirds.py)

</details>



This document covers the configuration system for running inference on audio data in Perch. It focuses on the predefined configuration files that define how to embed audio using different models and processing strategies. For information about the underlying embedding generation pipeline, see [Embedding Generation](#6.1). For details on how to use generated embeddings for search and classification, see [Search and Classification](#6.2).

## Overview

The inference configuration system provides standardized templates for running large-scale audio embedding generation with different model types and processing strategies. Each configuration file defines the complete pipeline parameters including input sources, model selection, processing options, and output specifications.

## Configuration Structure

All inference configurations follow a consistent structure built around the `get_config()` function that returns a `config_dict.ConfigDict`. The configuration system supports multiple inference scenarios through different model keys and processing strategies.

### Core Configuration Components

```mermaid
graph TB
    A["`get_config()`"] --> B["`ConfigDict`"]
    B --> C["`output_dir`"]
    B --> D["`source_file_patterns`"]
    B --> E["`shard_len_s`"]
    B --> F["`num_shards_per_file`"]
    B --> G["`num_direct_workers`"]
    B --> H["`embed_fn_config`"]
    
    H --> I["`write_embeddings`"]
    H --> J["`write_logits`"]
    H --> K["`write_separated_audio`"]
    H --> L["`write_raw_audio`"]
    H --> M["`file_id_depth`"]
    H --> N["`model_key`"]
    H --> O["`model_config`"]
    
    O --> P["`model_path`"]
    O --> Q["`window_size_s`"]
    O --> R["`hop_size_s`"]
    O --> S["`sample_rate`"]
```

**Configuration Hierarchy**

The configuration system organizes parameters into logical groups that control different aspects of the inference process.

Sources: [chirp/inference/configs/raw_soundscapes.py:25-54](), [chirp/inference/configs/birdnet_soundscapes.py:25-55]()

## Model Configuration Types

The system supports several model configuration types through the `model_key` parameter, each designed for specific use cases and model architectures.

### Standard Taxonomy Model

The `taxonomy_model_tf` configuration provides basic embedding generation using trained taxonomy classifiers without additional processing steps.

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `model_key` | Model identifier | `'taxonomy_model_tf'` |
| `model_path` | Path to model checkpoint | User-defined |
| `window_size_s` | Analysis window duration | `5.0` |
| `hop_size_s` | Hop size between windows | `5.0` |
| `sample_rate` | Audio sample rate | `32000` |

### BirdNET Integration

The `birdnet` configuration enables inference using BirdNET models, supporting both TensorFlow Lite and SavedModel formats.

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `model_key` | Model identifier | `'birdnet'` |
| `model_path` | Path to `.tflite` file or SavedModel directory | User-defined |
| `window_size_s` | Analysis window duration | `3.0` |
| `hop_size_s` | Hop size between windows | `3.0` |
| `sample_rate` | Audio sample rate | `48000` |

### Separation + Embedding Pipeline

The `separate_embed_model` configuration combines source separation with embedding generation, using two separate model checkpoints.

```mermaid
graph LR
    A["`Raw Audio`"] --> B["`Separator Model`"]
    B --> C["`Separated Audio`"]
    C --> D["`Taxonomy Model`"]
    D --> E["`Embeddings`"]
    
    F["`separator_model_tf_config`"] --> B
    G["`taxonomy_model_tf_config`"] --> D
    
    H["`model_config`"] --> F
    H --> G
```

**Separation + Embedding Configuration Structure**

This configuration type requires two nested model configurations for the separation and embedding stages.

Sources: [chirp/inference/configs/separate_soundscapes.py:40-63](), [chirp/inference/configs/separated_seabirds.py:41-63]()

## Processing Configuration

### Audio File Sharding

The configuration system supports automatic sharding of large audio files to enable distributed processing and memory management.

| Parameter | Description | Usage |
|-----------|-------------|--------|
| `shard_len_s` | Maximum shard duration in seconds | Set to `-1` for no sharding |
| `num_shards_per_file` | Number of shards per input file | Set to `-1` for automatic |

### Worker Configuration

The `num_direct_workers` parameter controls parallelization when using Apache Beam's DirectRunner for local processing.

### Output Control

The `embed_fn_config` section provides fine-grained control over what outputs are generated during inference.

```mermaid
graph TB
    A["`embed_fn_config`"] --> B["`write_embeddings`"]
    A --> C["`write_logits`"]
    A --> D["`write_separated_audio`"]
    A --> E["`write_raw_audio`"]
    A --> F["`file_id_depth`"]
    
    B --> G["`Embedding TFRecords`"]
    C --> H["`Logit TFRecords`"]
    D --> I["`Separated Audio Files`"]
    E --> J["`Raw Audio Files`"]
    F --> K["`Output Directory Structure`"]
```

**Output Configuration Options**

Each boolean flag controls whether specific output types are written to disk during the inference process.

Sources: [chirp/inference/configs/raw_soundscapes.py:40-53](), [chirp/inference/configs/birdnet_soundscapes.py:41-54]()

## Predefined Configurations

The system includes several predefined configurations for common inference scenarios:

### Raw Soundscapes Configuration

Located in [chirp/inference/configs/raw_soundscapes.py:25-54](), this configuration provides basic embedding generation without source separation.

**Key Features:**
- Uses `taxonomy_model_tf` model key
- 5-second analysis windows with 5-second hop size
- 32kHz sample rate
- Optimized for continuous soundscape analysis

### BirdNET Soundscapes Configuration

Located in [chirp/inference/configs/birdnet_soundscapes.py:25-55](), this configuration integrates BirdNET models for species classification.

**Key Features:**
- Uses `birdnet` model key
- 3-second analysis windows with 3-second hop size
- 48kHz sample rate
- Supports both TensorFlow Lite and SavedModel formats

### Separated Soundscapes Configuration

Located in [chirp/inference/configs/separate_soundscapes.py:25-63](), this configuration combines source separation with embedding generation.

**Key Features:**
- Uses `separate_embed_model` model key
- Dual model configuration for separation and embedding
- 32kHz sample rate for both models
- Enables separation of target sounds from background noise

### Separated Seabirds Configuration

Located in [chirp/inference/configs/separated_seabirds.py:25-63](), this configuration specializes in seabird acoustic analysis with source separation.

**Key Features:**
- Uses `separate_embed_model` model key
- Configured for seabird-specific acoustic characteristics
- Default soundscape file patterns
- Optimized for marine acoustic environments

## Configuration Usage

These configurations are typically used with the embedding generation pipeline through the Apache Beam framework. The configuration files serve as templates that can be customized for specific datasets and use cases.

```mermaid
graph LR
    A["`Configuration File`"] --> B["`get_config()`"]
    B --> C["`Apache Beam Pipeline`"]
    C --> D["`EmbedFn`"]
    D --> E["`TFRecord Outputs`"]
    
    F["`Model Checkpoints`"] --> D
    G["`Input Audio Files`"] --> C
```

**Configuration Integration with Inference Pipeline**

The configuration files integrate with the broader inference system to provide standardized parameter sets for different acoustic analysis scenarios.

Sources: [chirp/inference/configs/separate_soundscapes.py:1-64](), [chirp/inference/configs/birdnet_soundscapes.py:1-56](), [chirp/inference/configs/raw_soundscapes.py:1-55](), [chirp/inference/configs/separated_seabirds.py:1-64]()

---

# Page: Interactive Workflows

# Interactive Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agile_modeling.ipynb](agile_modeling.ipynb)
- [analysis.ipynb](analysis.ipynb)
- [chirp/eval/callbacks.py](chirp/eval/callbacks.py)
- [chirp/inference/call_density.py](chirp/inference/call_density.py)
- [chirp/inference/colab_utils.py](chirp/inference/colab_utils.py)
- [chirp/inference/search/bootstrap.py](chirp/inference/search/bootstrap.py)
- [chirp/inference/tests/call_density_test.py](chirp/inference/tests/call_density_test.py)
- [embed_audio.ipynb](embed_audio.ipynb)

</details>



This document covers the interactive Jupyter notebook workflows in Perch that enable agile modeling, active learning, and data exploration for bioacoustics research. These workflows provide a user-friendly interface for creating custom classifiers through iterative search, labeling, and training cycles.

For information about the underlying embedding generation infrastructure, see [Embedding Generation](#6.1). For details about the search and classification algorithms, see [Search and Classification](#6.2).

## Overview

The interactive workflows in Perch are designed around three main Jupyter notebooks that work together to enable rapid prototyping of bioacoustic classifiers:

| Notebook | Purpose | Key Functions |
|----------|---------|---------------|
| `embed_audio.ipynb` | Mass embedding generation | Batch processing audio files into embeddings |
| `agile_modeling.ipynb` | Interactive model development | Search, labeling, and custom classifier training |
| `analysis.ipynb` | Model validation and analysis | Call density estimation and performance evaluation |

These notebooks implement an active learning workflow where users can quickly iterate between searching for examples, labeling them, and training increasingly refined classifiers.

## Core Workflow Architecture

The interactive workflows are built around a bootstrap system that manages project state and coordinates between different components:

```mermaid
graph TB
    subgraph "Project Initialization"
        A[BootstrapConfig] --> B[BootstrapState]
        C[EmbeddingConfig] --> A
        D[ModelConfig] --> A
    end
    
    subgraph "Interactive Notebooks"
        E[embed_audio.ipynb] --> F[EmbedFn]
        G[agile_modeling.ipynb] --> H[SearchLoop]
        I[analysis.ipynb] --> J[ValidationLoop]
    end
    
    subgraph "Core Components"
        K[EmbeddingModel] --> L[TopKSearchResults]
        M[ClassifierTraining] --> N[CustomClassifier]
        O[CallDensityEstimation] --> P[ValidationExample]
    end
    
    B --> K
    F --> K
    H --> L
    L --> M
    N --> O
    P --> J
    
    subgraph "Data Flow"
        Q[AudioFiles] --> E
        E --> R[EmbeddingsTFRecord]
        R --> G
        G --> S[LabeledDataset]
        S --> I
        I --> T[InferenceCSV]
    end
```

**Interactive Workflow Components and Data Flow**

Sources: [embed_audio.ipynb:1-267](), [agile_modeling.ipynb:1-655](), [analysis.ipynb:1-362](), [chirp/inference/search/bootstrap.py:35-228]()

## Embedding Generation Workflow

The embedding generation process converts raw audio files into numerical representations that can be efficiently searched and classified:

```mermaid
graph LR
    subgraph "Configuration"
        A[source_file_patterns] --> B[EmbedFnConfig]
        C[model_choice] --> B
        D[shard_len_s] --> B
    end
    
    subgraph "Processing Pipeline"
        E[create_source_infos] --> F[EmbedFn.setup]
        F --> G[audio_to_example]
        G --> H[EmbeddingsTFRecordMultiWriter]
    end
    
    subgraph "Model Loading"
        I[model_configs.get_preset_model_config] --> J[EmbeddingModel]
        J --> K[embed_fn.embedding_model]
    end
    
    subgraph "Output"
        L[embeddings-*.tfrecord] --> M[tf_examples.create_embeddings_dataset]
        M --> N[ProjectState]
    end
    
    B --> F
    K --> G
    H --> L
    E --> O[SourceInfo]
    O --> G
```

**Embedding Generation Pipeline in embed_audio.ipynb**

The embedding workflow supports file sharding to handle large audio files efficiently. The `use_file_sharding` parameter automatically splits files into manageable chunks, typically 60-second windows, which helps with memory management and parallel processing.

Sources: [embed_audio.ipynb:109-175](), [chirp/inference/embed_lib.py:150-400](), [chirp/inference/tf_examples.py:200-300]()

## Active Learning Search Workflow

The core of the interactive modeling process is the search-label-train cycle implemented in `agile_modeling.ipynb`:

```mermaid
graph TD
    subgraph "Query Creation"
        A[audio_path] --> B[load_audio]
        B --> C[embedding_model.embed]
        C --> D[query_embedding]
    end
    
    subgraph "Search Execution"
        E[search_embeddings_parallel] --> F[TopKSearchResults]
        G[embeddings_dataset] --> E
        D --> E
        H[target_score] --> E
        I[metric] --> E
    end
    
    subgraph "Interactive Labeling"
        F --> J[display_paged_results]
        J --> K[label_widgets]
        K --> L[write_labeled_data]
    end
    
    subgraph "Classifier Training"
        M[MergedDataset.from_folder_of_folders] --> N[train_embedding_model]
        L --> M
        N --> O[custom_classifier]
    end
    
    subgraph "Model Validation"
        O --> P[classifer_search_embeddings_parallel]
        P --> Q[ValidationResults]
        Q --> R[active_learning_loop]
    end
    
    R --> E
```

**Active Learning Workflow in agile_modeling.ipynb**

The search process uses several key parameters:
- `top_k`: Number of results to retrieve
- `target_score`: Target similarity score for boundary examples
- `metric`: Distance metric ('mip', 'cosine', 'euclidean')
- `random_sample`: Whether to use random sampling instead of similarity

Sources: [agile_modeling.ipynb:285-333](), [chirp/inference/search/search.py:100-200](), [chirp/inference/search/display.py:100-200]()

## Project State Management

The bootstrap system provides centralized management of project configuration and state through the `BootstrapConfig` and `BootstrapState` classes:

```mermaid
graph TB
    subgraph "Configuration Loading"
        A[embed_config.json] --> B[BootstrapConfig.load_from_embedding_path]
        C[embeddings_path] --> B
        D[annotated_path] --> B
    end
    
    subgraph "State Initialization"
        B --> E[BootstrapState.__post_init__]
        E --> F[model_configs.get_model_class]
        F --> G[EmbeddingModel.from_config]
        E --> H[create_embeddings_dataset]
        E --> I[filesystem_source_map]
    end
    
    subgraph "Runtime Operations"
        J[search_results_audio_iterator] --> K[multi_load_audio_window]
        L[create_embeddings_dataset] --> M[shuffle_files]
        N[embedding_config_hash] --> O[cache_validation]
    end
    
    G --> J
    H --> L
    I --> K
```

**Bootstrap Configuration and State Management**

The `BootstrapConfig` class extracts key parameters from the embedding configuration:
- `embedding_hop_size_s`: Time step between embeddings
- `file_id_depth`: Directory depth for file identification
- `model_key` and `model_config`: Model specification
- `audio_globs`: Source file patterns

Sources: [chirp/inference/search/bootstrap.py:121-202](), [chirp/inference/search/bootstrap.py:35-82]()

## Call Density Estimation and Validation

The analysis workflow provides statistical validation of classifier performance through call density estimation:

```mermaid
graph LR
    subgraph "Validation Sampling"
        A[quantile_bounds] --> B[get_random_sample_size]
        B --> C[classifer_search_embeddings_parallel]
        C --> D[prune_random_results]
    end
    
    subgraph "Interactive Validation"
        D --> E[display_paged_results]
        E --> F[ValidationExample.from_search_result]
        F --> G[write_validation_log]
    end
    
    subgraph "Statistical Analysis"
        H[load_validation_log] --> I[estimate_call_density]
        H --> J[estimate_roc_auc]
        I --> K[beta_distribution_sampling]
        J --> L[pairwise_score_comparison]
    end
    
    subgraph "Output"
        K --> M[density_ev]
        K --> N[confidence_intervals]
        L --> O[roc_auc_estimate]
    end
    
    G --> H
```

**Call Density Estimation and Validation Pipeline**

The validation process uses stratified sampling across score quantiles to ensure representative validation examples across the full range of classifier outputs. The `quantile_bounds` parameter (e.g., [0.0, 0.9, 0.99, 1.0]) defines the strata for sampling.

Key validation metrics include:
- **Call Density**: Estimated proportion of positive examples using Beta distribution sampling
- **ROC-AUC**: Area under the receiver operating characteristic curve
- **Confidence Intervals**: Uncertainty estimates for all metrics

Sources: [analysis.ipynb:200-314](), [chirp/inference/call_density.py:203-345](), [chirp/inference/call_density.py:120-157]()

## Colab Integration and Utilities

The interactive workflows are optimized for Google Colab environments with specialized utilities:

```mermaid
graph TB
    subgraph "Environment Setup"
        A[colab_utils.initialize] --> B[use_tf_gpu]
        A --> C[disable_warnings]
        B --> D[tf.config.experimental.set_memory_growth]
        C --> E[logging.set_verbosity]
    end
    
    subgraph "Installation"
        F[pip_install] --> G[git+https://github.com/google-research/perch.git]
        G --> H[dependency_resolution]
    end
    
    subgraph "Convenience Functions"
        I[prstats] --> J[array_statistics]
        K[display_utilities] --> L[audio_playback]
        M[widget_management] --> N[ipywidgets_setup]
    end
    
    subgraph "Model Loading"
        O[model_configs.get_preset_model_config] --> P[preset_models]
        P --> Q[perch_8, birdnet_V2.3, humpback, etc]
    end
```

**Colab Integration Architecture**

The notebooks include configuration cells that handle:
- Automatic installation of Perch dependencies
- GPU memory management for TensorFlow
- Warning suppression for cleaner output
- Preset model configuration for common use cases

Sources: [chirp/inference/colab_utils.py:27-56](), [embed_audio.ipynb:36-65](), [agile_modeling.ipynb:37-75]()

## Configuration Parameters

The interactive workflows expose key configuration parameters through notebook cells:

| Parameter | Purpose | Default | Notes |
|-----------|---------|---------|-------|
| `model_choice` | Embedding model selection | 'perch_8' | Common options: perch_8, birdnet_V2.3, humpback |
| `working_dir` | Base project directory | '/tmp/agile' | Contains embeddings, labeled data, models |
| `top_k` | Search results count | 50 | Number of examples to retrieve |
| `target_score` | Similarity threshold | None | For boundary example mining |
| `samples_per_bin` | Validation sample size | 25 | Per quantile bin for density estimation |
| `train_ratio` | Training data proportion | 0.9 | Fraction of labeled data for training |
| `num_epochs` | Training iterations | 128 | For custom classifier training |

Sources: [embed_audio.ipynb:75-89](), [agile_modeling.ipynb:86-110](), [analysis.ipynb:70-86]()

---

# Page: Agile Modeling Notebooks

# Agile Modeling Notebooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agile_modeling.ipynb](agile_modeling.ipynb)
- [analysis.ipynb](analysis.ipynb)
- [chirp/eval/callbacks.py](chirp/eval/callbacks.py)
- [chirp/inference/call_density.py](chirp/inference/call_density.py)
- [chirp/inference/search/bootstrap.py](chirp/inference/search/bootstrap.py)
- [chirp/inference/tests/call_density_test.py](chirp/inference/tests/call_density_test.py)
- [embed_audio.ipynb](embed_audio.ipynb)

</details>



## Purpose and Scope

This document covers the interactive Jupyter notebook workflows in Perch that enable rapid development of custom audio classifiers through embedding-based search and active learning. The agile modeling system allows researchers to bootstrap custom classifiers from minimal labeled data by leveraging pre-trained embedding models and interactive labeling workflows.

For information about the underlying embedding generation infrastructure, see [Embedding Generation](#6.1). For details about the evaluation framework used to assess classifier performance, see [Evaluation Framework](#8.1).

## Workflow Overview

The agile modeling process follows a structured pipeline from raw audio to deployed custom classifiers:

```mermaid
graph TD
    A[Raw Audio Files] --> B["embed_audio.ipynb"]
    B --> C["Embedding TFRecords"]
    C --> D["agile_modeling.ipynb"]
    D --> E["Search & Label Loop"]
    E --> F["Custom Classifier Training"]
    F --> G["analysis.ipynb"]
    G --> H["Call Density Analysis"]
    
    E --> I["Bootstrap Search"]
    I --> J["Interactive Labeling"]
    J --> K["MergedDataset"]
    K --> L["Active Learning"]
    L --> E
    
    subgraph "Core Notebooks"
        B
        D
        G
    end
    
    subgraph "Supporting Infrastructure"
        M["bootstrap.py"]
        N["search.py"]
        O["classify.py"]
        P["call_density.py"]
    end
    
    D --> M
    D --> N
    F --> O
    G --> P
```

**Sources:** [embed_audio.ipynb:1-267](), [agile_modeling.ipynb:1-654](), [analysis.ipynb:1-361]()

## Core Notebook Components

### Embedding Generation Notebook

The `embed_audio.ipynb` notebook handles large-scale audio embedding generation using pre-trained models:

| Component | Purpose | Key Classes |
|-----------|---------|-------------|
| Model Loading | Load pre-trained embedding models | `EmbedFn`, `model_configs.get_preset_model_config` |
| Audio Processing | Process audio files in batches | `audio_utils.multi_load_audio_window` |
| TFRecord Writing | Write embeddings to TFRecord format | `EmbeddingsTFRecordMultiWriter` |
| Configuration | Manage embedding parameters | `config.embed_fn_config` |

The notebook processes audio files through the following pipeline:

```mermaid
graph LR
    A["source_file_patterns"] --> B["create_source_infos"]
    B --> C["multi_load_audio_window"]
    C --> D["embed_fn.audio_to_example"]
    D --> E["EmbeddingsTFRecordMultiWriter"]
    E --> F["embeddings-*.tfrecord"]
    
    G["EmbedFn"] --> D
    H["model_configs"] --> G
    I["config.embed_fn_config"] --> G
```

**Sources:** [embed_audio.ipynb:109-239](), [chirp/inference/embed_lib.py]()

### Agile Modeling Notebook

The `agile_modeling.ipynb` notebook implements the core interactive workflow for custom classifier development:

#### Bootstrap Configuration

```mermaid
graph TD
    A["BootstrapConfig"] --> B["load_from_embedding_path"]
    B --> C["embedding_config"]
    C --> D["model_key"]
    C --> E["model_config"]
    C --> F["embedding_hop_size_s"]
    
    G["BootstrapState"] --> H["embedding_model"]
    G --> I["embeddings_dataset"]
    G --> J["source_map"]
    
    A --> G
```

The bootstrap system initializes project state from embedding configurations:

- `BootstrapConfig.load_from_embedding_path()` extracts model and data parameters from embedding outputs
- `BootstrapState` manages loaded models and datasets for the interactive workflow
- `filesystem_source_map()` resolves embedding filenames to full audio file paths

**Sources:** [agile_modeling.ipynb:120-163](), [chirp/inference/search/bootstrap.py:120-202]()

#### Search and Query System

The search system enables similarity-based audio discovery:

```mermaid
graph TD
    A["Query Audio"] --> B["embedding_model.embed"]
    B --> C["query_embedding"]
    C --> D["search_embeddings_parallel"]
    D --> E["TopKSearchResults"]
    
    F["embeddings_dataset"] --> D
    G["target_score"] --> D
    H["score_fn"] --> D
    
    I["display_paged_results"] --> E
    J["write_labeled_data"] --> E
```

Key search parameters:
- `top_k`: Number of results to retrieve
- `target_score`: Target similarity threshold for boundary exploration
- `score_fn`: Distance metric (`'mip'`, `'cosine'`, `'euclidean'`)
- `random_sample`: Boolean flag for random sampling vs. similarity search

**Sources:** [agile_modeling.ipynb:285-371](), [chirp/inference/search/search.py]()

#### Active Learning Loop

The active learning system iteratively improves classifiers through strategic data selection:

```mermaid
graph TD
    A["MergedDataset.from_folder_of_folders"] --> B["labeled_data_path"]
    B --> C["train_embedding_model"]
    C --> D["Linear/TwoLayer Model"]
    D --> E["classifer_search_embeddings_parallel"]
    E --> F["target_logit"]
    F --> G["display_paged_results"]
    G --> H["write_labeled_data"]
    H --> A
    
    I["embedding_model"] --> A
    J["time_pooling"] --> A
    K["target_class_idx"] --> E
```

The `MergedDataset` class manages labeled training data:
- Loads audio files from structured directory hierarchies
- Generates embeddings using the project's embedding model
- Supports configurable time pooling strategies (`'mean'`, `'first'`, etc.)
- Maintains label mappings and one-hot encodings

**Sources:** [agile_modeling.ipynb:383-558](), [chirp/inference/classify/data_lib.py]()

### Analysis Notebook

The `analysis.ipynb` notebook provides tools for classifier evaluation and call density estimation:

#### Inference Pipeline

```mermaid
graph TD
    A["LogitsOutputHead"] --> B["custom_classifier_path"]
    B --> C["logits_model"]
    C --> D["write_inference_csv"]
    D --> E["inference.csv"]
    
    F["class_thresholds"] --> D
    G["embeddings_ds"] --> D
    H["embedding_hop_size_s"] --> D
```

The inference system writes detection results to CSV format with configurable thresholds per class.

#### Call Density Estimation

The call density system implements the "All Thresholds Barred" methodology:

```mermaid
graph TD
    A["classifer_search_embeddings_parallel"] --> B["quantile_bounds"]
    B --> C["prune_random_results"]
    C --> D["ValidationExample"]
    D --> E["estimate_call_density"]
    E --> F["Beta Distribution"]
    
    G["samples_per_bin"] --> B
    H["target_class"] --> A
    I["validation_log"] --> D
```

Key components:
- `ValidationExample`: Stores labeled validation data with bin assignments
- `estimate_call_density()`: Uses Beta distributions to estimate call rates
- `estimate_roc_auc()`: Computes ROC-AUC from validation samples
- `write_validation_log()`: Persists validation results for reproducibility

**Sources:** [analysis.ipynb:200-314](), [chirp/inference/call_density.py:203-345]()

## Supporting Infrastructure

### Bootstrap System

The bootstrap system provides configuration management and state initialization:

| Class | Purpose | Key Methods |
|-------|---------|-------------|
| `BootstrapConfig` | Configuration container | `load_from_embedding_path()`, `embedding_config_hash()` |
| `BootstrapState` | Runtime state management | `create_embeddings_dataset()`, `search_results_audio_iterator()` |

The bootstrap system handles multiple data sources:
- Filesystem-based audio files with glob patterns
- Australian Acoustic Observatory (A2O) integration via `baw_utils`
- Automatic model configuration detection from embedding outputs

**Sources:** [chirp/inference/search/bootstrap.py:35-228]()

### Search Infrastructure

The search system provides embedding-based similarity search capabilities:

```mermaid
graph TD
    A["TopKSearchResults"] --> B["search_results"]
    B --> C["SearchResult"]
    C --> D["filename"]
    C --> E["timestamp_offset"]
    C --> F["score"]
    C --> G["embedding"]
    
    H["search_embeddings_parallel"] --> A
    I["classifer_search_embeddings_parallel"] --> A
    
    J["display_paged_results"] --> K["PageState"]
    K --> L["Interactive Widgets"]
```

Key search functions:
- `search_embeddings_parallel()`: Embedding similarity search
- `classifer_search_embeddings_parallel()`: Classifier-based search
- `display_paged_results()`: Interactive result display with labeling widgets

**Sources:** [chirp/inference/search/search.py](), [chirp/inference/search/display.py]()

### Classification Infrastructure

The classification system manages custom classifier training and inference:

| Function | Purpose | Parameters |
|----------|---------|------------|
| `get_linear_model()` | Creates linear classifier | `embedding_dim`, `num_classes` |
| `get_two_layer_model()` | Creates MLP classifier | `num_hiddens`, `embedding_dim`, `num_classes` |
| `train_embedding_model()` | Trains classifier on embeddings | `model`, `merged_dataset`, `train_ratio` |
| `write_inference_csv()` | Writes detections to CSV | `embeddings_ds`, `model`, `threshold` |

The training pipeline supports:
- Configurable train/test splits via `train_ratio` or `train_examples_per_class`
- Multiple random seeds for stability assessment
- Comprehensive metrics including ROC-AUC and class-wise average precision

**Sources:** [chirp/inference/classify/classify.py]()

## Technical Integration Points

### Model Export and Loading

The agile modeling system integrates with the broader Perch ecosystem through standardized model interfaces:

```mermaid
graph TD
    A["LogitsOutputHead"] --> B["zoo_interface"]
    B --> C["save_model"]
    C --> D["custom_classifier_path"]
    
    E["ClassList"] --> F["namespace"]
    F --> G["merged.labels"]
    
    H["from_config"] --> I["model_path"]
    I --> J["logits_key"]
    J --> K["class_list"]
```

The `LogitsOutputHead` wrapper enables custom classifiers to be used with the broader Perch inference infrastructure, including evaluation protocols and deployment pipelines.

### Evaluation Integration

Custom classifiers trained through agile modeling can be evaluated using Perch's evaluation framework:

```mermaid
graph TD
    A["TaxonomyModelCallback"] --> B["EvalModelCallable"]
    B --> C["learned_representations"]
    
    D["EmbeddingModelCallback"] --> E["model_key"]
    E --> F["model_config"]
    
    G["pmap_with_remainder"] --> H["Multi-device Evaluation"]
```

The callback system allows custom classifiers to be integrated into large-scale evaluation protocols with support for multi-device inference and learned representation extraction.

**Sources:** [chirp/eval/callbacks.py:83-152](), [chirp/eval/callbacks.py:239-282]()

---

# Page: Bootstrap Search Workflows

# Bootstrap Search Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chirp/models/class_average.py](chirp/models/class_average.py)

</details>



## Purpose and Scope

This document covers the bootstrap search workflows used in Perch for interactive model development and data exploration. Bootstrap search workflows enable researchers to iteratively discover, label, and train models on bioacoustic data through an active learning approach. These workflows bridge the gap between large-scale embedding generation and targeted model development for specific research questions.

For information about the underlying embedding generation infrastructure, see [Embedding Generation](#6.1). For details about the notebook-based interactive interfaces, see [Agile Modeling Notebooks](#7.1). For broader search and classification capabilities, see [Search and Classification](#6.2).

## Bootstrap Search Concept

Bootstrap search workflows implement an iterative process where researchers start with a small set of labeled examples (the "bootstrap" set) and use embedding-based search to find similar examples in large unlabeled datasets. This approach is particularly valuable in bioacoustics research where labeled data is scarce but large amounts of unlabeled audio data are available.

### Core Bootstrap Search Flow

```mermaid
graph TB
    subgraph "Bootstrap Phase"
        B1[Bootstrap_Examples]
        B2[EmbeddingModel]
        B3[QueryEmbeddings]
        B1 --> B2
        B2 --> B3
    end
    
    subgraph "Search Phase"
        S1[UnlabeledCorpus]
        S2[EmbeddingSearch]
        S3[SimilarityScoring]
        S4[TopKResults]
        S1 --> S2
        B3 --> S2
        S2 --> S3
        S3 --> S4
    end
    
    subgraph "Labeling Phase"
        L1[SearchResults]
        L2[UserLabeling]
        L3[ValidationSet]
        L4[LabeledDataset]
        S4 --> L1
        L1 --> L2
        L2 --> L3
        L2 --> L4
    end
    
    subgraph "Model Training Phase"
        M1[MergedDataset]
        M2[CustomClassifier]
        M3[ModelEvaluation]
        M4[PerformanceMetrics]
        L4 --> M1
        M1 --> M2
        M2 --> M3
        M3 --> M4
    end
    
    subgraph "Iteration Phase"
        I1[ModelPredictions]
        I2[UncertaintyScoring]
        I3[ActiveSampling]
        I4[NewBootstrapSet]
        M2 --> I1
        I1 --> I2
        I2 --> I3
        I3 --> I4
        I4 --> B1
    end
```

**Bootstrap Search Workflow Architecture**

The bootstrap search workflow consists of five interconnected phases that form an iterative loop for model development and data discovery.

Sources: System architecture diagrams, [chirp/models/class_average.py:1-56]()

## Search Infrastructure Components

### Embedding-Based Search

The search component relies on pre-computed embeddings from large audio corpora. The search process uses similarity metrics to find audio segments that are acoustically similar to the bootstrap examples.

```mermaid
graph LR
    subgraph "Embedding Infrastructure"
        E1[EmbedFn]
        E2[TFRecordEmbeddings]
        E3[EmbeddingIndex]
        E1 --> E2
        E2 --> E3
    end
    
    subgraph "Search Operations"
        S1[QueryEmbedding]
        S2[SimilaritySearch]
        S3[CosineSimilarity]
        S4[EuclideanDistance]
        S5[TopKSearch]
        S1 --> S2
        S2 --> S3
        S2 --> S4
        S3 --> S5
        S4 --> S5
    end
    
    subgraph "Result Processing"
        R1[SearchResults]
        R2[ScoreRanking]
        R3[DuplicateFiltering]
        R4[CandidateSet]
        S5 --> R1
        R1 --> R2
        R2 --> R3
        R3 --> R4
    end
    
    E3 --> S2
```

**Embedding Search Architecture**

The search infrastructure processes queries through similarity computation and ranking to produce candidate results for user labeling.

Sources: System architecture diagrams, embedding generation workflows

### Performance Evaluation

Bootstrap search workflows incorporate evaluation metrics to assess the quality of discovered examples and model performance during iterative development.

```mermaid
graph TD
    subgraph "Class-Level Metrics"
        C1[ClassAverage]
        C2[ClassTotal]
        C3[ClassCount]
        C4[ClassMeans]
        C1 --> C2
        C1 --> C3
        C2 --> C4
        C3 --> C4
    end
    
    subgraph "Search Quality Assessment"
        Q1[SearchPrecision]
        Q2[SearchRecall]
        Q3[LabelingEfficiency]
        Q4[DiscoveryRate]
        C4 --> Q1
        C4 --> Q2
        Q1 --> Q3
        Q2 --> Q4
    end
    
    subgraph "Model Performance"
        P1[ValidationMetrics]
        P2[CrossValidation]
        P3[PerformanceTracking]
        P4[IterationComparison]
        Q3 --> P1
        Q4 --> P1
        P1 --> P2
        P2 --> P3
        P3 --> P4
    end
```

**Performance Evaluation Framework**

The evaluation framework tracks both search quality and model performance across bootstrap iterations, enabling researchers to monitor progress and optimize workflows.

Sources: [chirp/models/class_average.py:24-56]()

## Interactive Development Process

### Workflow States and Transitions

Bootstrap search workflows maintain state across multiple iterations, tracking labeled examples, model checkpoints, and performance metrics.

| Workflow State | Description | Key Components |
|---------------|-------------|----------------|
| **Bootstrap** | Initial seed examples and embedding generation | `QueryEmbeddings`, `BootstrapSet` |
| **Search** | Similarity search across unlabeled corpus | `SimilaritySearch`, `TopKResults` |
| **Labeling** | User annotation of search results | `UserLabeling`, `ValidationSet` |
| **Training** | Custom classifier training on labeled data | `CustomClassifier`, `MergedDataset` |
| **Evaluation** | Model performance assessment | `ClassAverage`, `PerformanceMetrics` |
| **Iteration** | Active sampling for next bootstrap round | `UncertaintyScoring`, `ActiveSampling` |

### Active Learning Integration

The bootstrap search workflow implements active learning principles by selecting the most informative examples for labeling in each iteration.

```mermaid
graph TB
    subgraph "Uncertainty Estimation"
        U1[ModelPredictions]
        U2[PredictionConfidence]
        U3[EntropyScoring]
        U4[UncertaintyRanking]
        U1 --> U2
        U2 --> U3
        U3 --> U4
    end
    
    subgraph "Sampling Strategy"
        S1[HighUncertainty]
        S2[DiversityConstraints]
        S3[BalancedSampling]
        S4[NextBootstrapSet]
        U4 --> S1
        S1 --> S2
        S2 --> S3
        S3 --> S4
    end
    
    subgraph "Feedback Loop"
        F1[UpdatedLabels]
        F2[ModelRetraining]
        F3[ImprovedPredictions]
        F4[IterativeRefinement]
        S4 --> F1
        F1 --> F2
        F2 --> F3
        F3 --> F4
        F4 --> U1
    end
```

**Active Learning Loop**

The active learning component selects the most informative examples for labeling, maximizing the improvement in model performance with each iteration.

Sources: Active learning workflows, uncertainty estimation methods

## Integration with Perch Ecosystem

### Notebook Integration

Bootstrap search workflows are primarily accessed through Jupyter notebooks that provide interactive interfaces for researchers to explore data, label examples, and train models.

| Integration Point | Component | Purpose |
|------------------|-----------|---------|
| **Embedding Generation** | `EmbedFn`, Apache Beam pipeline | Large-scale embedding computation |
| **Search Interface** | Interactive widgets, visualization | User-friendly search and exploration |
| **Labeling Tools** | Annotation interfaces, audio playback | Efficient example labeling |
| **Model Training** | Custom classifier training loops | Iterative model development |
| **Evaluation Dashboard** | Performance metrics, visualization | Progress tracking and analysis |

### Data Flow Architecture

```mermaid
graph LR
    subgraph "Data Sources"
        D1[AudioCorpus]
        D2[TFRecordData]
        D3[EmbeddingDataset]
        D1 --> D2
        D2 --> D3
    end
    
    subgraph "Bootstrap Workflow"
        B1[BootstrapSearch]
        B2[LabelingInterface]
        B3[ModelTraining]
        B4[PerformanceEvaluation]
        D3 --> B1
        B1 --> B2
        B2 --> B3
        B3 --> B4
    end
    
    subgraph "Output Products"
        O1[CustomClassifier]
        O2[LabeledDataset]
        O3[PerformanceReport]
        O4[ModelCheckpoint]
        B3 --> O1
        B2 --> O2
        B4 --> O3
        B3 --> O4
    end
```

**Data Flow in Bootstrap Search**

The workflow processes embedding datasets through iterative search and labeling cycles, producing custom classifiers and labeled datasets for downstream analysis.

Sources: System architecture, data processing pipelines

## Implementation Considerations

### Scalability and Performance

Bootstrap search workflows are designed to handle large-scale embedding datasets while maintaining interactive response times for user labeling and model training.

### Quality Assurance

The `ClassAverage` metric implementation provides robust evaluation of model performance across different taxonomic classes, handling edge cases such as classes without positive labels by avoiding NaN values in computation.

```python
# Example metric computation pattern from ClassAverage
class_means = jnp.where(self.count > 0, self.total / self.count, 0.0)
return jnp.sum(class_means) / jnp.sum(self.count > 0)
```

This approach ensures stable performance metrics throughout the iterative bootstrap process.

Sources: [chirp/models/class_average.py:52-55]()

---

# Page: Colab Integration

# Colab Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chirp/inference/colab_utils.py](chirp/inference/colab_utils.py)

</details>



This document covers the Google Colab integration utilities provided by Perch for cloud-based interactive development and experimentation. The integration focuses on setup, configuration, and helper functions that enable seamless operation of Perch workflows in Google Colab environments.

For information about the broader interactive notebook workflows that utilize these utilities, see [Agile Modeling Notebooks](#7.1). For details about the search and bootstrap utilities used within these notebooks, see [Bootstrap Search Workflows](#7.2).

## Purpose and Scope

The Colab integration system provides utilities specifically designed for running Perch in Google Colab environments. This includes initialization functions for GPU/CPU configuration, warning suppression, and debugging utilities that enhance the notebook development experience.

## Initialization and Setup

The primary entry point for Colab integration is the `initialize()` function, which configures the runtime environment for optimal performance in cloud-based Jupyter notebooks.

### Environment Configuration

```mermaid
graph TD
    A[initialize_function] --> B[use_tf_gpu_parameter]
    A --> C[disable_warnings_parameter]
    
    B --> D[GPU_Configuration]
    B --> E[CPU_Only_Configuration]
    
    D --> F[tf_config_set_memory_growth]
    D --> G[list_physical_devices_GPU]
    
    E --> H[tf_config_set_visible_devices_empty]
    
    C --> I[logging_set_verbosity_ERROR]
    C --> J[warnings_filterwarnings_ignore]
    
    K[TensorFlow_Computations] --> L[Must_Run_Before]
    L --> A
```

**Colab Environment Setup Flow**

The `initialize()` function handles two main configuration aspects:

1. **GPU/CPU Configuration**: Controls whether TensorFlow operations use GPU acceleration or run on CPU only
2. **Warning Suppression**: Reduces verbose logging output that can clutter notebook displays

Sources: [chirp/inference/colab_utils.py:27-46]()

### GPU Memory Management

For GPU-enabled configurations, the system implements memory growth mode to prevent TensorFlow from reserving all available GPU memory at startup. This is particularly important in Colab environments where GPU memory is limited and shared.

```mermaid
graph LR
    A[tf_config_list_physical_devices] --> B[GPU_Device_List]
    B --> C[tf_config_set_memory_growth]
    C --> D[Dynamic_Memory_Allocation]
    
    E[use_tf_gpu_False] --> F[tf_config_set_visible_devices_empty]
    F --> G[CPU_Only_Mode]
```

**GPU Memory Configuration Process**

Sources: [chirp/inference/colab_utils.py:41-45]()

## Debugging and Analysis Utilities

The Colab integration provides specialized debugging functions for analyzing audio processing results and model outputs within notebook environments.

### Array Statistics Function

The `prstats()` function provides formatted output for numpy array analysis, displaying key statistics in a compact, readable format suitable for notebook cells.

```mermaid
graph TD
    A[prstats_function] --> B[title_parameter]
    A --> C[ar_numpy_array]
    
    B --> D[tmpl_format_string]
    C --> E[np_shape]
    C --> F[np_min]
    C --> G[np_mean]
    C --> H[np_max]
    C --> I[np_std]
    
    D --> J[formatted_output]
    E --> J
    F --> J
    G --> J
    H --> J
    I --> J
```

**Array Statistics Analysis Flow**

The function outputs statistics in a standardized format showing shape, minimum, mean, maximum, and standard deviation values for any numpy array.

Sources: [chirp/inference/colab_utils.py:48-56]()

## Integration with Perch Workflows

The Colab utilities integrate with the broader Perch ecosystem through several key connections:

```mermaid
graph TD
    A[colab_utils_initialize] --> B[embed_lib_EmbedFn]
    A --> C[config_utils_module]
    
    D[Agile_Modeling_Notebooks] --> A
    D --> E[prstats_debugging]
    
    F[Audio_Processing] --> E
    G[Embedding_Generation] --> E
    H[Search_Results] --> E
    
    I[TensorFlow_Operations] --> J[Memory_Growth_Mode]
    A --> J
    
    K[Warning_Suppression] --> L[Clean_Notebook_Output]
    A --> K
```

**Colab Integration in Perch Ecosystem**

The utilities serve as a foundation layer that enables:

1. **Embedding Generation**: Proper GPU configuration for large-scale audio processing
2. **Interactive Development**: Clean output formatting for iterative experimentation
3. **Resource Management**: Efficient memory usage in constrained cloud environments
4. **Debugging Support**: Quick statistical analysis of processing results

Sources: [chirp/inference/colab_utils.py:18-25]()

## Technical Configuration Options

| Function | Parameter | Type | Default | Purpose |
|----------|-----------|------|---------|---------|
| `initialize()` | `use_tf_gpu` | `bool` | `True` | Enable GPU acceleration |
| `initialize()` | `disable_warnings` | `bool` | `True` | Suppress library warnings |
| `prstats()` | `title` | `str` | Required | Display label for array |
| `prstats()` | `ar` | `np.ndarray` | Required | Array to analyze |

### Dependencies and Imports

The module imports core Perch components and external dependencies:

```mermaid
graph TD
    A[colab_utils_module] --> B[warnings_stdlib]
    A --> C[absl_logging]
    A --> D[config_utils_chirp]
    A --> E[embed_lib_inference]
    A --> F[numpy_np]
    A --> G[tensorflow_tf]
    
    H[Interactive_Notebooks] --> A
    I[Agile_Modeling_Workflows] --> A
```

**Module Dependencies and Usage**

The integration relies on both standard Python libraries and Perch-specific modules to provide a complete setup environment for Colab-based workflows.

Sources: [chirp/inference/colab_utils.py:18-24]()

## Usage Patterns

The typical usage pattern involves calling `initialize()` at the beginning of notebook sessions, followed by using `prstats()` for debugging throughout the workflow:

1. **Session Setup**: Call `initialize()` in the first cell to configure the environment
2. **Processing Workflows**: Use standard Perch functions for audio processing and analysis
3. **Debugging**: Apply `prstats()` to inspect intermediate results and model outputs
4. **Memory Management**: Rely on the configured memory growth mode for efficient resource usage

This integration enables the full Perch toolkit to operate effectively in Google Colab's cloud-based environment while maintaining the interactive development experience that notebooks provide.

Sources: [chirp/inference/colab_utils.py:27-56]()

---

# Page: Model Evaluation

# Model Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chirp/configs/debugging/baseline.py](chirp/configs/debugging/baseline.py)
- [chirp/configs/debugging/presets.py](chirp/configs/debugging/presets.py)
- [chirp/configs/eval_protocol_v2_base.py](chirp/configs/eval_protocol_v2_base.py)
- [chirp/eval/eval.py](chirp/eval/eval.py)
- [chirp/eval/eval_lib.py](chirp/eval/eval_lib.py)
- [chirp/models/metrics.py](chirp/models/metrics.py)

</details>



This document covers the evaluation framework for bioacoustic models in Perch, including evaluation protocols, metrics computation, and search-based evaluation workflows. The evaluation system supports benchmarking trained models against standardized datasets and protocols to measure performance on species identification and retrieval tasks.

For information about training models, see [Model Training](#5). For details on inference and embedding generation, see [Inference and Embeddings](#6). For configuration management, see [Configuration System](#10).

## Overview

The evaluation framework provides a comprehensive system for assessing bioacoustic model performance through search-based evaluation protocols. The system evaluates models by their ability to retrieve relevant audio examples when given class representatives as queries.

```mermaid
graph TD
    subgraph "Evaluation Pipeline"
        A["`load_eval_datasets()`"] --> B["`get_embeddings()`"]
        B --> C["`prepare_eval_sets()`"]
        C --> D["`search()`"]
        D --> E["`compute_metrics()`"]
        E --> F["`write_results_to_csv()`"]
    end
    
    subgraph "Data Structures"
        G["`EvalSetSpecification`"] --> C
        H["`EvalSet`"] --> D
        I["`ClasswiseEvalSet`"] --> D
    end
    
    subgraph "Metrics"
        J["`roc_auc()`"] --> E
        K["`average_precision()`"] --> E
        L["`cmap()`"] --> E
    end
    
    subgraph "Configuration"
        M["`eval_protocol_v2_base`"] --> A
        N["`baseline configs`"] --> A
    end
```

**Sources:** [chirp/eval/eval_lib.py:1-899](), [chirp/eval/eval.py:1-134](), [chirp/configs/eval_protocol_v2_base.py:1-294]()

## Evaluation Protocol Architecture

The evaluation system supports multiple protocol versions with different specifications for class representatives, search corpora, and evaluation regions.

```mermaid
graph TB
    subgraph "Protocol V2 Components"
        A["`EvalSetSpecification.v2_specification()`"] --> B["`_EVAL_REGIONS`"]
        A --> C["`_CORPUS_TYPES`"]
        A --> D["`_NUM_REPS`"]
        A --> E["`_SEEDS`"]
        
        B --> F["`ssw`"]
        B --> G["`coffee_farms`"]
        B --> H["`hawaii`"]
        B --> I["`peru`"]
        B --> J["`high_sierras`"]
        B --> K["`sierras_kahl`"]
        
        C --> L["`xc_fg`"]
        C --> M["`xc_bg`"]
        C --> N["`soundscapes`"]
    end
    
    subgraph "Evaluation Sets"
        O["`search_corpus_df`"] --> P["`search()`"]
        Q["`class_representatives_df`"] --> P
        R["`search_corpus_mask`"] --> P
    end
    
    subgraph "Dataset Sources"
        S["`xc_class_reps`"] --> Q
        T["`xc_downstream`"] --> O
        U["`soundscapes_*`"] --> O
    end
```

**Sources:** [chirp/eval/eval_lib.py:191-276](), [chirp/configs/eval_protocol_v2_base.py:33-43](), [chirp/configs/eval_protocol_v2_base.py:46-72]()

## Core Data Structures

### EvalSetSpecification

The `EvalSetSpecification` class defines the parameters for constructing evaluation sets, including class names, search corpus criteria, and class representative selection.

| Field | Description |
|-------|-------------|
| `class_names` | Species classes to evaluate |
| `search_corpus_global_mask_expr` | Global filtering criteria for search corpus |
| `search_corpus_classwise_mask_fn` | Per-class filtering for search corpus |
| `class_representative_global_mask_expr` | Global filtering for class representatives |
| `class_representative_classwise_mask_fn` | Per-class filtering for representatives |
| `num_representatives_per_class` | Number of representatives to sample per class |

### EvalSet and ClasswiseEvalSet

The evaluation framework uses nested data structures to organize search corpora and class representatives:

```mermaid
graph LR
    subgraph "EvalSet"
        A["`name: str`"]
        B["`search_corpus_df: DataFrame`"]
        C["`classwise_eval_sets: tuple`"]
    end
    
    subgraph "ClasswiseEvalSet"
        D["`class_name: str`"]
        E["`class_representatives_df: DataFrame`"]
        F["`search_corpus_mask: Series`"]
    end
    
    C --> D
    C --> E
    C --> F
```

**Sources:** [chirp/eval/eval_lib.py:278-290](), [chirp/eval/eval_lib.py:61-106]()

## Search Operations

The search system performs similarity-based retrieval using learned embeddings and configurable scoring functions.

### Search Workflow

```mermaid
graph TD
    A["`class_representatives_df`"] --> B["`create_species_query()`"]
    B --> C["`query_embeddings`"]
    D["`search_corpus_df`"] --> E["`corpus_embeddings`"]
    C --> F["`search_score()`"]
    E --> F
    F --> G["`scores_matrix`"]
    G --> H["`_make_species_scores_df()`"]
    H --> I["`species_scores_df`"]
    
    subgraph "Score Functions"
        J["`cosine_similarity()`"] --> F
        K["`create_averaged_query()`"] --> B
    end
```

The `search()` function performs matrix operations to compute similarity scores between all queries and search corpus embeddings efficiently.

**Sources:** [chirp/eval/eval_lib.py:658-718](), [chirp/eval/eval_lib.py:720-761](), [chirp/eval/eval_lib.py:857-899]()

## Metrics and Performance Evaluation

### Core Metrics

The evaluation system provides several key metrics for model assessment:

| Metric | Function | Description |
|--------|----------|-------------|
| ROC-AUC | `roc_auc()` | Area under ROC curve with macro/geometric averaging |
| Average Precision | `average_precision()` | Area under precision-recall curve |
| Class MAP | `cmap()` | Class-wise mean average precision |
| Generalized Mean Rank | `generalized_mean_rank()` | Ranking-based metric with variance |

### Metrics Computation Pipeline

```mermaid
graph TD
    A["`eval_set_results: Dict[str, DataFrame]`"] --> B["`compute_metrics()`"]
    B --> C["`species_scores: ndarray`"]
    B --> D["`species_labels: ndarray`"]
    B --> E["`label_mask: ndarray`"]
    
    C --> F["`metrics.roc_auc()`"]
    C --> G["`metrics.average_precision()`"]
    D --> F
    D --> G
    E --> F
    E --> G
    
    F --> H["`macro_roc_auc`"]
    G --> I["`average_precision`"]
    H --> J["`species_metric_results`"]
    I --> J
    J --> K["`write_results_to_csv()`"]
```

**Sources:** [chirp/eval/eval_lib.py:763-821](), [chirp/models/metrics.py:58-99](), [chirp/models/metrics.py:128-182]()

## Configuration System

### Evaluation Protocol Configuration

The evaluation system uses structured configuration to define protocols and datasets:

```python
# Example evaluation configuration structure
config.eval_set_specifications = {
    'ssw_xc_fg_4_seed1': EvalSetSpecification.v2_specification(
        location='ssw',
        corpus_type='xc_fg', 
        num_representatives_per_class=4
    )
}
```

### Dataset Configuration

Different dataset types require specific pipeline configurations:

| Dataset Type | Pipeline Operations |
|-------------|-------------------|
| `xc_class_reps` | `Slice()`, `OnlyKeep()`, `LabelsToString()` |
| `xc_downstream` | `ExtractStridedWindows()`, `OnlyKeep()`, `LabelsToString()` |
| `soundscapes_*` | `ExtractStridedWindows()`, `DenselyAnnotateWindows()`, `OnlyKeep()`, `LabelsToString()` |

**Sources:** [chirp/configs/eval_protocol_v2_base.py:75-294](), [chirp/configs/eval_protocol_v2_base.py:119-262]()

## Embedding Generation for Evaluation

The evaluation system generates embeddings for all datasets using the `get_embeddings()` function, which applies model callbacks to audio data:

```mermaid
graph LR
    A["`tf.data.Dataset`"] --> B["`get_embeddings()`"]
    B --> C["`model_callback`"]
    C --> D["`embedded_dataset`"]
    D --> E["`_create_embeddings_dataframe()`"]
    E --> F["`embeddings_df`"]
    
    subgraph "DataFrame Columns"
        G["`embedding: ndarray`"]
        H["`label: string`"]
        I["`bg_labels: string`"]
        J["`dataset_name: string`"]
        K["`recording_id: int`"]
        L["`segment_id: int`"]
    end
    
    F --> G
    F --> H
    F --> I
    F --> J
    F --> K
    F --> L
```

**Sources:** [chirp/eval/eval_lib.py:319-351](), [chirp/eval/eval_lib.py:558-597]()

## Evaluation Execution

### Command Line Interface

The main evaluation script provides a command-line interface for running evaluations:

```bash
python -m chirp.eval.eval --config=path/to/eval_config.py
```

### Required Configuration Fields

The evaluation script requires specific configuration fields:

| Field | Type | Description |
|-------|------|-------------|
| `create_species_query` | `Callable` | Function to create query from representatives |
| `score_search` | `Callable` | Function to score query-corpus pairs |
| `sort_descending` | `bool` | Sort order for ranking metrics |
| `model_callback` | `Callable` | Model inference function |
| `batch_size` | `int` | Batch size for embedding generation |

**Sources:** [chirp/eval/eval.py:42-123](), [chirp/eval/eval.py:57-85]()

## Results Output

The evaluation system outputs results in CSV format with the following structure:

| Column | Description |
|--------|-------------|
| `eval_species` | Species identifier |
| `average_precision` | Average precision score |
| `roc_auc` | ROC-AUC score |
| `num_pos_match` | Number of positive examples |
| `num_neg_match` | Number of negative examples |
| `eval_set_name` | Evaluation set identifier |

**Sources:** [chirp/eval/eval_lib.py:823-851](), [chirp/eval/eval.py:31-38]()

---

# Page: Evaluation Framework

# Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chirp/configs/eval_protocol_v2_base.py](chirp/configs/eval_protocol_v2_base.py)
- [chirp/eval/eval.py](chirp/eval/eval.py)
- [chirp/eval/eval_lib.py](chirp/eval/eval_lib.py)

</details>



The Evaluation Framework provides the core infrastructure for evaluating bioacoustic models in Perch. It implements standardized evaluation protocols for measuring model performance on species recognition tasks through embedding-based search operations. The framework supports multiple evaluation protocols, manages search corpora, and computes standard metrics like ROC-AUC and average precision.

For information about specific metrics and benchmark protocols, see [Metrics and Benchmarks](#8.2). For model training procedures, see [Model Training](#5).

## Architecture Overview

The evaluation framework follows a pipeline-based architecture that transforms raw audio datasets into evaluation results through embedding generation, search operations, and metric computation.

### Evaluation Pipeline Flow

```mermaid
graph TB
    subgraph "Dataset Preparation"
        A[Raw Audio Datasets] --> B[DatasetConfigs]
        B --> C[TensorFlow Datasets]
        C --> D[Pipeline Processing]
    end
    
    subgraph "Embedding Generation"
        D --> E[get_embeddings]
        E --> F[Embedded Datasets]
        F --> G[create_embeddings_dataframe]
    end
    
    subgraph "Eval Set Construction"
        G --> H[EvalSetSpecification]
        H --> I[prepare_eval_sets]
        I --> J[ClasswiseEvalSet]
        I --> K[EvalSet]
    end
    
    subgraph "Search Operations"
        J --> L[search]
        K --> L
        L --> M[Search Results DataFrame]
    end
    
    subgraph "Metric Computation"
        M --> N[compute_metrics]
        N --> O[ROC-AUC, Average Precision]
        O --> P[CSV Results]
    end
    
    style A fill:#f9f9f9
    style O fill:#f9f9f9
    style P fill:#f9f9f9
```

Sources: [chirp/eval/eval_lib.py:304-351](), [chirp/eval/eval.py:42-123]()

## Core Components

### EvalSetSpecification

The `EvalSetSpecification` class defines how evaluation sets are constructed by specifying class names, search corpus selection criteria, and class representative selection rules.

```mermaid
graph TB
    subgraph "EvalSetSpecification"
        A[class_names] --> B[Species List]
        C[search_corpus_global_mask_expr] --> D[Global Corpus Filter]
        E[search_corpus_classwise_mask_fn] --> F[Per-Class Corpus Filter]
        G[class_representative_global_mask_expr] --> H[Global Representative Filter]
        I[class_representative_classwise_mask_fn] --> J[Per-Class Representative Filter]
        K[num_representatives_per_class] --> L[Representative Count]
    end
    
    subgraph "Protocol Variants"
        M[v1_specification] --> N[Legacy Protocol]
        O[v2_specification] --> P[Current Protocol]
    end
    
    A --> M
    A --> O
    D --> M
    D --> O
    F --> M
    F --> O
    H --> M
    H --> O
    J --> M
    J --> O
    L --> M
    L --> O
```

Sources: [chirp/eval/eval_lib.py:61-276]()

### Evaluation Data Structures

The framework uses structured data containers to organize evaluation datasets and results:

| Class | Purpose | Key Attributes |
|-------|---------|----------------|
| `ClasswiseEvalSet` | Per-class evaluation data | `class_name`, `class_representatives_df`, `search_corpus_mask` |
| `EvalSet` | Complete evaluation set | `name`, `search_corpus_df`, `classwise_eval_sets` |
| `_HashedEmbeddingsDataFrame` | Cached DataFrame operations | `df` with hash-based caching |

Sources: [chirp/eval/eval_lib.py:278-290](), [chirp/eval/eval_lib.py:404-418]()

## Dataset Loading and Processing

### Dataset Configuration

The framework loads evaluation datasets through configuration dictionaries that specify TFDS datasets, data directories, and processing pipelines.

```mermaid
graph LR
    subgraph "Dataset Loading"
        A[dataset_configs] --> B[load_eval_datasets]
        B --> C[get_dataset]
        C --> D[TensorFlow Dataset]
    end
    
    subgraph "Pipeline Processing"
        D --> E[ExtractStridedWindows]
        E --> F[DenselyAnnotateWindows]
        F --> G[OnlyKeep]
        G --> H[LabelsToString]
    end
    
    subgraph "Embedding Generation"
        H --> I[get_embeddings]
        I --> J[model_callback]
        J --> K[Embedded Dataset]
    end
```

Sources: [chirp/eval/eval_lib.py:292-316](), [chirp/configs/eval_protocol_v2_base.py:155-262]()

### Supported Dataset Types

The evaluation framework supports multiple dataset types for different evaluation scenarios:

- **XC Class Representatives**: Slice-peaked Xeno-Canto recordings for class representatives
- **XC Downstream**: Full-length Xeno-Canto recordings for search corpora
- **Soundscapes**: Environmental recordings from various geographic locations (SSW, coffee farms, Hawaii, Peru, Sierra Nevada)

Sources: [chirp/configs/eval_protocol_v2_base.py:119-154]()

## Evaluation Protocols

### Protocol V2 (Current)

The current evaluation protocol supports multiple geographic regions and corpus types:

```mermaid
graph TB
    subgraph "Geographic Regions"
        A[ssw] --> G[Evaluation Regions]
        B[coffee_farms] --> G
        C[hawaii] --> G
        D[high_sierras] --> G
        E[sierras_kahl] --> G
        F[peru] --> G
    end
    
    subgraph "Corpus Types"
        H[xc_fg] --> I[Corpus Types]
        J[xc_bg] --> I
        K[soundscapes] --> I
    end
    
    subgraph "Representative Counts"
        L[1] --> M[Representative Numbers]
        N[2] --> M
        O[4] --> M
        P[8] --> M
        Q[16] --> M
    end
    
    subgraph "Seeds"
        R[1] --> S[Random Seeds]
        T[2] --> S
        U[3] --> S
        V[4] --> S
        W[5] --> S
    end
    
    G --> X[build_eval_set_specs]
    I --> X
    M --> X
    S --> X
    X --> Y[EvalSetSpecification Dictionary]
```

Sources: [chirp/configs/eval_protocol_v2_base.py:33-72](), [chirp/eval/eval_lib.py:191-275]()

## Search Operations

### Embedding-Based Search

The search functionality performs similarity-based retrieval using learned embeddings:

```mermaid
graph TB
    subgraph "Query Generation"
        A[class_representatives_df] --> B[create_species_query]
        C[learned_representations] --> D[Precomputed Queries]
        B --> E[Query Vectors]
        D --> E
    end
    
    subgraph "Search Execution"
        E --> F[search_score]
        G[search_corpus_df] --> H[Corpus Embeddings]
        H --> F
        F --> I[Similarity Scores]
    end
    
    subgraph "Result Processing"
        I --> J[_make_species_scores_df]
        J --> K[Species Match Labels]
        J --> L[Search Corpus Mask]
        K --> M[Search Results DataFrame]
        L --> M
    end
```

Sources: [chirp/eval/eval_lib.py:658-717](), [chirp/eval/eval_lib.py:720-760]()

### Search Scoring Functions

The framework provides standard similarity functions:

- `create_averaged_query`: Creates search queries by averaging class representative embeddings
- `cosine_similarity`: Computes cosine similarity between query and corpus embeddings

Sources: [chirp/eval/eval_lib.py:857-898]()

## Metric Computation

### Performance Metrics

The framework computes standard retrieval metrics for each species:

```mermaid
graph TB
    subgraph "Input Processing"
        A[eval_set_results] --> B[Species DataFrames]
        B --> C[score]
        B --> D[species_match]
        B --> E[label_mask]
    end
    
    subgraph "Metric Calculation"
        C --> F[metrics.roc_auc]
        D --> F
        E --> F
        F --> G[ROC-AUC Score]
        
        C --> H[metrics.average_precision]
        D --> H
        E --> H
        H --> I[Average Precision]
    end
    
    subgraph "Result Aggregation"
        G --> J[species_metric_eval_set]
        I --> J
        J --> K[CSV Output]
    end
```

Sources: [chirp/eval/eval_lib.py:763-820]()

### Output Format

Results are written to CSV files with the following structure:

| Column | Description |
|--------|-------------|
| `eval_species` | Species identifier |
| `average_precision` | Average precision score |
| `roc_auc` | ROC-AUC score |
| `num_pos_match` | Number of positive matches |
| `num_neg_match` | Number of negative matches |
| `eval_set_name` | Evaluation set identifier |

Sources: [chirp/eval/eval.py:31-38](), [chirp/eval/eval_lib.py:823-851]()

## Configuration and Execution

### Main Evaluation Script

The main evaluation script orchestrates the entire evaluation process:

```mermaid
graph TB
    subgraph "Initialization"
        A[Config Loading] --> B[parse_config]
        B --> C[Validation Checks]
        C --> D[GPU Setup]
    end
    
    subgraph "Dataset Processing"
        D --> E[load_eval_datasets]
        E --> F[get_embeddings]
        F --> G[embedded_datasets]
    end
    
    subgraph "Evaluation Loop"
        G --> H[prepare_eval_sets]
        H --> I[search]
        I --> J[compute_metrics]
        J --> K[write_results_to_csv]
    end
```

Sources: [chirp/eval/eval.py:42-123]()

### Required Configuration Fields

The evaluation script requires specific configuration fields:

- `create_species_query`: Function to create species queries from representatives
- `score_search`: Function to compute similarity scores
- `sort_descending`: Boolean indicating score sorting order
- `model_callback`: Function to generate embeddings from audio
- `pipeline`: Data processing pipeline for each dataset

Sources: [chirp/eval/eval.py:57-85]()

## Caching and Optimization

### Embedding Caching

The framework supports caching of embedded datasets to avoid recomputation during development:

```mermaid
graph LR
    A[embedded_dataset] --> B[cache_path_check]
    B --> C[cached_dataset]
    B --> D[compute_embeddings]
    C --> E[load_from_cache]
    D --> F[save_to_cache]
    E --> G[embeddings_df]
    F --> G
```

Sources: [chirp/eval/eval_lib.py:581-584](), [chirp/configs/eval_protocol_v2_base.py:269-279]()

### Performance Optimizations

- **Hashed DataFrame**: Uses object ID-based hashing for fast DataFrame operations
- **Batch Processing**: Processes embeddings in configurable batch sizes
- **Progress Logging**: Provides progress updates during long-running operations

Sources: [chirp/eval/eval_lib.py:404-422](), [chirp/eval/eval_lib.py:546-555]()

---

# Page: Metrics and Benchmarks

# Metrics and Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chirp/configs/debugging/baseline.py](chirp/configs/debugging/baseline.py)
- [chirp/configs/debugging/presets.py](chirp/configs/debugging/presets.py)
- [chirp/models/metrics.py](chirp/models/metrics.py)

</details>



This page documents the metrics and benchmarking protocols used for evaluating bioacoustic models in Perch. It covers the core evaluation metrics, benchmark datasets, and standardized evaluation procedures for model performance assessment.

For information about the broader evaluation framework and search operations, see [Evaluation Framework](#8.1). For model training procedures, see [Model Training](#5).

## Core Metrics

The Perch framework provides a comprehensive set of metrics for evaluating model performance across different tasks including classification, ranking, and source separation.

### Classification Metrics

The primary classification metrics are implemented in [chirp/models/metrics.py:25-99]():

```mermaid
graph TD
    subgraph "Classification Metrics"
        A[logits] --> B["map_()"]
        A --> C["cmap()"]
        A --> D["roc_auc()"]
        E[labels] --> B
        E --> C
        E --> D
        
        B --> F["Average Precision"]
        C --> G["Class Mean AP"]
        D --> H["ROC-AUC Scores"]
        
        G --> I["macro: arithmetic mean"]
        G --> J["individual: per-class scores"]
        
        H --> K["macro: arithmetic mean"]
        H --> L["geometric: geometric mean"]
        H --> M["individual: per-class scores"]
        H --> N["individual_var: variance"]
    end
    
    subgraph "Supporting Functions"
        O["average_precision()"] --> F
        P["generalized_mean_rank()"] --> H
    end
```

**Mean Average Precision (MAP)**
- `map_()` computes standard mean average precision
- `cmap()` computes class-wise mean average precision with sample thresholding
- Returns both macro-averaged and individual class scores

**ROC-AUC Analysis**
- `roc_auc()` computes area under receiver operating characteristic curve
- Supports both arithmetic and geometric mean aggregation
- Includes variance calculations for individual class performance

### Ranking Metrics

The `generalized_mean_rank()` function [chirp/models/metrics.py:184-238]() provides advanced ranking evaluation:

```mermaid
graph LR
    subgraph "Ranking Evaluation"
        A[scores] --> B["argsort()"]
        C[labels] --> D["take_along_axis()"]
        B --> D
        
        D --> E["Positive Count"]
        D --> F["Negative Count"]
        
        E --> G["GMR Calculation"]
        F --> G
        
        G --> H["Mean Rank"]
        G --> I["Rank Variance"]
    end
    
    subgraph "Interpretation"
        H --> J["Log-odds of ranking<br/>positive > negative"]
        I --> K["Consistency measure"]
    end
```

This metric reflects the log-odds of ranking a randomly-chosen positive example higher than a randomly-chosen negative example, providing robust evaluation for retrieval tasks.

Sources: [chirp/models/metrics.py:184-238]()

### Source Separation Metrics

For audio source separation tasks, specialized metrics are available:

**SNR-based Loss**
- `negative_snr_loss()` [chirp/models/metrics.py:101-125]() computes signal-to-noise ratio loss
- Includes bias correction and maximum SNR thresholding

**MixIt Evaluation**
- `least_squares_mixit()` [chirp/models/metrics.py:255-266]() finds optimal assignment for mixture separation
- `least_squares_solve_mix()` [chirp/models/metrics.py:241-252]() solves linear mixing equations

Sources: [chirp/models/metrics.py:101-125](), [chirp/models/metrics.py:241-266]()

## Benchmark Protocols

The framework includes standardized benchmark configurations for consistent model evaluation.

### Baseline Configuration System

```mermaid
graph TB
    subgraph "Baseline Benchmarks"
        A["get_base_config()"] --> B["Base Parameters"]
        B --> C["sample_rate_hz: 32000"]
        B --> D["train_window_size_s: 5"]
        B --> E["eval_window_size_s: 5"]
        B --> F["batch_size: 256"]
        B --> G["num_train_steps: 200000"]
    end
    
    subgraph "Evaluation Datasets"
        H["Caples Dataset"] --> I["soundscapes/caples:1.1.0"]
        J["Xeno-Canto Dataset"] --> K["bird_taxonomy/slice_peaked:1.4.0"]
    end
    
    subgraph "Model Configurations"
        L["EfficientNet-B5"] --> M["efficientnet.EfficientNet"]
        N["Conformer"] --> O["taxonomy_model.ConformerModel"]
    end
    
    A --> H
    A --> J
    A --> L
    A --> N
```

### Benchmark Variations

The baseline configuration supports several benchmark variations [chirp/configs/debugging/baseline.py:24-34]():

| Variation | Purpose | Configuration |
|-----------|---------|---------------|
| `random_slice` | Data augmentation impact | Random temporal slicing |
| `random_gain` | Normalization robustness | Random gain adjustment |
| `mixup` | Mixing augmentation | Multi-source audio mixing |
| `pcen` | Frontend comparison | PCEN vs standard preprocessing |
| `conformer` | Architecture comparison | Conformer vs EfficientNet |

Sources: [chirp/configs/debugging/baseline.py:24-34](), [chirp/configs/debugging/presets.py:23-46]()

## Data Pipeline Configuration

### Training Pipeline

```mermaid
graph LR
    subgraph "Training Data Flow"
        A["Raw Audio"] --> B["Shuffle"]
        B --> C["OnlyJaxTypes"]
        C --> D["ConvertBirdTaxonomyLabels"]
        D --> E["MixAudio"]
        E --> F["Slice/RandomSlice"]
        F --> G["Batch"]
        G --> H["Repeat"]
    end
    
    subgraph "Optional Augmentation"
        I["RandomNormalizeAudio"] --> H
    end
    
    subgraph "Configuration Parameters"
        J["target_class_list: xenocanto"]
        K["batch_size: 256"]
        L["window_size: 5s"]
    end
```

### Evaluation Pipeline

```mermaid
graph LR
    subgraph "Evaluation Data Flow"
        A["Raw Audio"] --> B["OnlyJaxTypes"]
        B --> C["ConvertBirdTaxonomyLabels"]
        C --> D["Slice"]
        D --> E["Batch"]
    end
    
    subgraph "Optional Normalization"
        F["NormalizeAudio"] --> E
    end
    
    subgraph "Multi-Dataset Support"
        G["Caples Dataset"]
        H["Xeno-Canto Dataset"]
        I["Custom Datasets"]
    end
```

Sources: [chirp/configs/debugging/presets.py:113-167](), [chirp/configs/debugging/presets.py:170-212]()

## Frontend Configuration

### PCEN Melspectrogram Setup

The Per-Channel Energy Normalization (PCEN) frontend configuration provides robust spectral features:

```mermaid
graph TB
    subgraph "PCEN Frontend Configuration"
        A["MelSpectrogram"] --> B["features: 160"]
        A --> C["stride: 320"]
        A --> D["kernel_size: 2048"]
        A --> E["sample_rate: 32000"]
        A --> F["freq_range: (60, 10000)"]
        
        A --> G["PCENScalingConfig"]
        G --> H["smoothing_coef: 0.145"]
        G --> I["gain: 0.8"]
        G --> J["bias: 10.0"]
        G --> K["root: 4.0"]
        G --> L["conv_width: 0"]
    end
```

The PCEN parameters are derived from established research with specific time constants optimized for bioacoustic analysis [chirp/configs/debugging/presets.py:85-110]().

Sources: [chirp/configs/debugging/presets.py:85-110]()

## Implementation Details

### Metric Computation Flow

The metrics system follows a consistent pattern for robust evaluation:

1. **Input Processing**: Logits and labels are validated and masked if necessary
2. **Sorting**: Scores are sorted according to the evaluation protocol
3. **Ranking**: Relative rankings are computed for positive/negative examples
4. **Aggregation**: Results are aggregated across classes and samples
5. **Output**: Structured results with individual and aggregate metrics

### Numerical Stability

Key numerical stability features:
- Epsilon values for log stabilization in SNR calculations
- Diagonal loading for matrix inversion in least squares
- Masking for empty classes in metric computation
- Extremum score assignment for masked labels

### Performance Considerations

The metrics are implemented using JAX for efficient computation:
- Vectorized operations across batch and class dimensions
- Cumulative operations for precision-recall curves
- Efficient sorting and ranking algorithms
- Memory-efficient aggregation patterns

Sources: [chirp/models/metrics.py:128-181](), [chirp/models/metrics.py:241-252]()

---

# Page: Model Architectures

# Model Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chirp/config_utils.py](chirp/config_utils.py)
- [chirp/configs/config_globals.py](chirp/configs/config_globals.py)
- [chirp/configs/hubert_base_pq.py](chirp/configs/hubert_base_pq.py)
- [chirp/models/conformer.py](chirp/models/conformer.py)
- [chirp/models/hubert.py](chirp/models/hubert.py)
- [chirp/models/layers.py](chirp/models/layers.py)
- [chirp/models/taxonomy_model.py](chirp/models/taxonomy_model.py)

</details>



This document provides a comprehensive overview of the neural network architectures implemented in the Perch bioacoustics framework. It covers the core model classes, their building blocks, and the configuration system used to instantiate them.

For information about model training procedures, see [Model Training](#5). For details on inference and embedding generation, see [Inference and Embeddings](#6). For configuration management specifics, see [Configuration System](#10).

## Overview

The Perch framework implements several specialized neural network architectures designed for bioacoustic analysis:

- **TaxonomyModel**: Multi-label classification for bird species identification
- **HuBERT**: Self-supervised learning model for audio representation learning
- **Conformer**: Transformer-based architecture combining self-attention and convolution
- **Building Blocks**: Reusable components like MBConv, EarlyFeatureExtractor, and pooling layers

## Core Model Architectures

### TaxonomyModel

The `TaxonomyModel` class serves as the primary supervised learning model for bird species classification. It implements multi-label classification across taxonomic hierarchies.

**TaxonomyModel Architecture**

```mermaid
graph TD
    A[Raw Audio] --> B[Frontend Processing]
    B --> C[Encoder Network]
    C --> D[Classification Heads]
    
    B --> E[frontend.MelSpectrogram]
    B --> F[frontend.STFT]
    B --> G[hubert.HuBERTEval]
    
    C --> H[efficientnet.EfficientNet]
    C --> I[conformer.Conformer]
    
    D --> J[Species Classification]
    D --> K[Genus Classification]
    D --> L[Family Classification]
    D --> M[Order Classification]
    D --> N[Background Labels]
    
    style A fill:#e1f5fe
    style D fill:#f3e5f5
```

The model architecture consists of three main components:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| Frontend | Audio preprocessing | `frontend` module or `HuBERTEval` |
| Encoder | Feature extraction | `efficientnet`, `conformer`, or custom networks |
| Classification Heads | Multi-label prediction | Dense layers for each taxonomic level |

**Key Features:**
- Multi-label classification across taxonomic hierarchy
- Flexible frontend selection (spectrograms, raw audio, pre-trained features)
- Support for frozen pre-trained feature extractors
- Mask-aware processing for variable-length inputs

Sources: [chirp/models/taxonomy_model.py:26-117]()

### HuBERT Architecture

The `HuBERTModel` implements self-supervised learning for audio representation learning, based on the HuBERT (Hidden-Unit BERT) approach.

**HuBERT Model Components**

```mermaid
graph TB
    subgraph "Feature Extraction"
        A[Raw Audio] --> B[Frontend]
        B --> C[EarlyFeatureExtractor]
        C --> D[Masking]
        D --> E[LateFeatureExtractor]
    end
    
    subgraph "Quantization"
        F[Quantizer Points]
        G[VectorQuantizer]
        H[ProductQuantizer]
        F --> G
        F --> H
    end
    
    subgraph "Training Objectives"
        I[Masked Language Model]
        J[Classification Tasks]
        K[Quantization Loss]
    end
    
    E --> F
    E --> I
    E --> J
    G --> K
    H --> K
    
    style A fill:#e1f5fe
    style I fill:#fff3e0
    style K fill:#e8f5e8
```

**HuBERT Configuration:**
- **Early Feature Extractor**: Convolutional layers for initial feature extraction
- **Late Feature Extractor**: Conformer blocks for contextual modeling
- **Quantizers**: Vector or Product Quantizers for discrete representations
- **Masking**: Random masking strategy for self-supervised learning

**Key Components:**

| Component | Class | Purpose |
|-----------|-------|---------|
| Early Features | `EarlyFeatureExtractor` | Initial conv-based feature extraction |
| Late Features | `conformer.Conformer` | Contextual modeling with attention |
| Quantizers | `quantizers.VectorQuantizer` | Discrete representation learning |
| Masking | `compute_mask_indices` | Self-supervised pre-training |

Sources: [chirp/models/hubert.py:221-679](), [chirp/models/hubert.py:48-135]()

### Conformer Architecture

The `Conformer` class implements the Conformer architecture, combining self-attention mechanisms with convolutional layers for sequence modeling.

**Conformer Block Structure**

```mermaid
graph TD
    A[Input] --> B[Feed Forward 1]
    B --> C[Multi-Head Self-Attention]
    C --> D[Convolution Module]
    D --> E[Feed Forward 2]
    E --> F[Layer Normalization]
    F --> G[Output]
    
    A --> H[Residual Connection]
    H --> C
    C --> I[Residual Connection]
    I --> D
    D --> J[Residual Connection]
    J --> E
    E --> K[Residual Connection]
    K --> F
    
    style A fill:#e1f5fe
    style G fill:#f3e5f5
```

**Conformer Features:**
- **Multi-Head Self-Attention**: Captures long-range dependencies
- **Convolutional Module**: Processes local patterns
- **Feed-Forward Networks**: Non-linear transformations
- **Residual Connections**: Gradient flow and training stability
- **Layer Normalization**: Input conditioning

The implementation supports multiple configuration options:

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `model_dims` | Hidden dimension size | 512 |
| `num_blocks` | Number of conformer blocks | 1 |
| `atten_num_heads` | Attention heads | 8 |
| `kernel_size` | Convolution kernel size | 32 |
| `downsample` | Downsampling configuration | [] |

Sources: [chirp/models/conformer.py:27-138](), [chirp/models/layers.py:552-717]()

## Building Blocks and Layers

### Core Layer Components

The framework provides a comprehensive set of building blocks for constructing neural networks:

**Layer Architecture Map**

```mermaid
graph LR
    subgraph "Convolutional Blocks"
        A[MBConv] --> B[FusedMBConv]
        C[SqueezeAndExcitation] --> A
        D[EarlyFeatureExtractor] --> E[GroupNorm]
    end
    
    subgraph "Attention Blocks"
        F[SelfAttentionWithNormAndResidual] --> G[MultiHeadDotProductAttention]
        H[TransformerFeedForward] --> I[LayerNorm]
    end
    
    subgraph "Conformer Components"
        J[Conformer] --> F
        J --> K[LightConv1D]
        K --> L[FeedForward]
    end
    
    subgraph "Pooling and Utilities"
        M[StridedAutopool] --> N[ConvolutionalSubsampling]
        O[PositionalEmbedding] --> J
    end
    
    style A fill:#e1f5fe
    style F fill:#fff3e0
    style J fill:#e8f5e8
    style M fill:#f3e5f5
```

### Mobile Inverted Bottleneck Convolution

The `MBConv` and `FusedMBConv` layers implement mobile inverted bottleneck convolutions, commonly used in efficient architectures:

**MBConv Structure:**
1. **Expansion**: 1x1 convolution to expand channels
2. **Depthwise**: Depthwise separable convolution
3. **Squeeze-and-Excitation**: Optional attention mechanism
4. **Projection**: 1x1 convolution to reduce channels

**Key Parameters:**
- `expand_ratio`: Channel expansion factor
- `reduction_ratio`: SE block reduction ratio
- `strides`: Convolution stride for downsampling

Sources: [chirp/models/layers.py:85-217](), [chirp/models/layers.py:220-292]()

### Early Feature Extractor

The `EarlyFeatureExtractor` serves as the initial feature extraction component in HuBERT, implementing a series of convolutional layers:

**Architecture:**
- Multiple 1D convolutional layers with configurable dimensions
- Group normalization after the first layer
- Dropout for regularization
- Configurable activation functions

**Configuration Example:**
```python
conv_layer_tuples = [(512, 10, 5), (512, 3, 2), (512, 3, 2)]  # (dim, kernel, stride)
```

Sources: [chirp/models/layers.py:750-813]()

### Pooling and Subsampling

**StridedAutopool** implements learnable pooling with attention weights:
- Parameterized pooling that learns optimal aggregation
- Strided processing for efficient computation
- Used in classification heads for temporal aggregation

**ConvolutionalSubsampling** provides efficient downsampling:
- Two 2D convolutional layers with stride 2
- Combines frequency and channel dimensions
- Adds positional embeddings for conformer compatibility

Sources: [chirp/models/layers.py:720-747](), [chirp/models/conformer.py:190-235]()

## Configuration System

### Dynamic Model Instantiation

The configuration system enables dynamic model instantiation using `callable_config` and module globals:

**Configuration Architecture**

```mermaid
graph TD
    A[config_globals.py] --> B[Model Registry]
    B --> C[callable_config]
    C --> D[ConfigDict]
    D --> E[parse_config]
    E --> F[Model Instance]
    
    G[baseline.py] --> C
    H[presets.py] --> C
    I[hubert_base_pq.py] --> C
    
    B --> J[taxonomy_model]
    B --> K[hubert]
    B --> L[conformer]
    B --> M[efficientnet]
    
    style A fill:#e1f5fe
    style F fill:#f3e5f5
```

**Global Registry:**
The `get_globals()` function provides access to all model classes and utilities:

| Module | Components | Purpose |
|--------|------------|---------|
| `taxonomy_model` | `TaxonomyModel` | Species classification |
| `hubert` | `HuBERTModel`, `HuBERTEval` | Self-supervised learning |
| `conformer` | `Conformer` | Sequence modeling |
| `efficientnet` | `EfficientNet` | Efficient CNN architectures |
| `layers` | Building blocks | Reusable components |

Sources: [chirp/configs/config_globals.py:40-60]()

### Model Configuration Examples

**TaxonomyModel Configuration:**
```python
model_config = callable_config(
    "taxonomy_model.TaxonomyModel",
    num_classes={"label": 983, "genus": 247, "family": 64},
    encoder=callable_config("efficientnet.EfficientNet", ...),
    frontend=callable_config("frontend.MelSpectrogram", ...)
)
```

**HuBERT Configuration:**
```python
model_config = callable_config(
    "hubert.HuBERTModel",
    early_feature_extractor=callable_config("layers.EarlyFeatureExtractor", ...),
    late_feature_extractor=callable_config("conformer.Conformer", ...),
    quantizer=[callable_config("quantizers.ProductQuantizer", ...)]
)
```

Sources: [chirp/configs/hubert_base_pq.py:24-74](), [chirp/config_utils.py:49-68]()

## Model Integration Patterns

### Frontend Integration

Models can integrate with different frontend processors:

**Frontend Options:**
- **MelSpectrogram**: Traditional mel-scale spectrograms
- **STFT**: Short-time Fourier transform
- **Raw Audio**: Direct audio input with learned preprocessing
- **Pre-trained Features**: Frozen feature extractors

**Integration Pattern:**
```python
# Frontend processing
if self.frontend is not None:
    x = self.frontend(inputs, train=train)
elif self.hubert_feature_extractor is not None:
    x = self.hubert_feature_extractor(inputs)
else:
    x = inputs
```

Sources: [chirp/models/taxonomy_model.py:84-99]()

### Multi-Scale Processing

The framework supports multi-scale processing through:

**Downsampling Strategies:**
- Configurable downsampling points in Conformer blocks
- Strided convolutions in early feature extraction
- Adaptive pooling for variable-length sequences

**Readout Points:**
- Multiple intermediate representations
- Hierarchical feature extraction
- Task-specific head selection

Sources: [chirp/models/conformer.py:105-112](), [chirp/models/hubert.py:248-251]()

This architecture design enables flexible model composition while maintaining efficiency and modularity across different bioacoustic analysis tasks.

---

# Page: Core Model Components

# Core Model Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chirp/config_utils.py](chirp/config_utils.py)
- [chirp/configs/config_globals.py](chirp/configs/config_globals.py)
- [chirp/models/conformer.py](chirp/models/conformer.py)
- [chirp/models/layers.py](chirp/models/layers.py)
- [chirp/models/taxonomy_model.py](chirp/models/taxonomy_model.py)

</details>



This document covers the fundamental neural network architectures and building blocks that form the core of Perch's bioacoustics models. These components include the main `TaxonomyModel` for bird song classification, the `ConformerModel` encoder architecture, and the various neural network layers that serve as building blocks for these models.

For information about specific model types like HuBERT, see [HuBERT Architecture](#9.2). For configuration management and model instantiation, see [Configuration System](#10).

## TaxonomyModel Architecture

The `TaxonomyModel` is the primary classification model in Perch, designed for multi-label bird song classification. It predicts species, genus, family, order, and background noise characteristics.

```mermaid
graph TB
    subgraph "TaxonomyModel Structure"
        Input["`Audio Input
        [batch, time]`"]
        
        Frontend{"`Frontend Processing
        frontend`"}
        HuBERT{"`HuBERT Feature Extractor
        hubert_feature_extractor`"}
        
        Encoder["`Encoder Network
        encoder`"]
        
        Embedding["`Embedding Output
        embedding`"]
        
        Species["`Species Classification
        nn.Dense(num_classes['species'])`"]
        Genus["`Genus Classification
        nn.Dense(num_classes['genus'])`"]
        Family["`Family Classification
        nn.Dense(num_classes['family'])`"]
        Order["`Order Classification
        nn.Dense(num_classes['order'])`"]
        Background["`Background Classification
        nn.Dense(num_classes['background'])`"]
    end
    
    Input --> Frontend
    Input --> HuBERT
    Frontend --> Encoder
    HuBERT --> Encoder
    Encoder --> Embedding
    Embedding --> Species
    Embedding --> Genus
    Embedding --> Family
    Embedding --> Order
    Embedding --> Background
```

The model supports two mutually exclusive frontend options:
- **Standard Frontend**: Uses traditional signal processing frontends like STFT or mel-spectrogram
- **HuBERT Feature Extractor**: Uses a frozen pre-trained self-supervised feature extractor

**Sources:** [chirp/models/taxonomy_model.py:26-117]()

## ConformerModel Architecture

The `ConformerModel` provides a specific encoder implementation using conformer blocks for sequence-to-sequence modeling with global pooling.

```mermaid
graph TB
    subgraph "ConformerModel Pipeline"
        Input2["`Input Features
        [batch, time, features]`"]
        
        Subsample["`ConvolutionalSubsampling
        features=self.features`"]
        
        ConformerBlocks["`Conformer Blocks
        num_blocks=self.num_conformer_blocks`"]
        
        GlobalPool["`Global Average Pooling
        jnp.mean(axis=-2)`"]
        
        Output2["`Global Embedding
        [batch, features]`"]
    end
    
    Input2 --> Subsample
    Subsample --> ConformerBlocks
    ConformerBlocks --> GlobalPool
    GlobalPool --> Output2
```

Key ConformerModel parameters:
- `num_conformer_blocks`: Number of conformer layers (default: 16)
- `features`: Model dimensions (default: 144)
- `num_heads`: Attention heads (default: 4)
- `kernel_size`: Convolution kernel size (default: 15)
- `downsample`: Layer-specific downsampling configuration

**Sources:** [chirp/models/taxonomy_model.py:119-157]()

## Core Building Block Layers

Perch implements several fundamental neural network building blocks used across different model architectures.

### Mobile Inverted Bottleneck (MBConv)

```mermaid
graph TB
    subgraph "MBConv Block Structure"
        MBInput["`Input
        [B, H, W, C]`"]
        
        Expand["`Expand Conv1x1
        features=expand_ratio*C`"]
        ExpandBN["`BatchNorm + Activation
        batch_norm=True`"]
        
        Depthwise["`Depthwise Conv
        kernel_size, strides`"]
        DepthwiseBN["`BatchNorm + Activation
        batch_norm=True`"]
        
        SEBlock["`Squeeze-and-Excitation
        reduction_ratio (optional)`"]
        
        Project["`Project Conv1x1
        features=output_features`"]
        ProjectBN["`BatchNorm
        batch_norm=True`"]
        
        MBOutput["`Output
        [B, H', W', features]`"]
    end
    
    MBInput --> Expand
    Expand --> ExpandBN
    ExpandBN --> Depthwise
    Depthwise --> DepthwiseBN
    DepthwiseBN --> SEBlock
    SEBlock --> Project
    Project --> ProjectBN
    ProjectBN --> MBOutput
```

### Squeeze-and-Excitation Block

The `SqueezeAndExcitation` layer implements channel attention mechanism:

| Component | Operation | Output Shape |
|-----------|-----------|--------------|
| Global Average Pool | `jnp.mean(axis=(1,2))` | `[B, C]` |
| Squeeze (Reduce) | `Dense(C//reduction_ratio)` | `[B, C//r]` |
| Activation | `activation(x)` | `[B, C//r]` |
| Excite (Expand) | `Dense(C)` | `[B, C]` |
| Sigmoid | `sigmoid(x)` | `[B, C]` |
| Scale | `input * attention` | `[B, H, W, C]` |

**Sources:** [chirp/models/layers.py:33-83](), [chirp/models/layers.py:85-218]()

## Conformer Architecture Components

The conformer implementation consists of several specialized layers that combine attention and convolution mechanisms.

### Conformer Block Structure

```mermaid
graph TB
    subgraph "Conformer Block Internal Structure"
        ConformerInput["`Input
        [B, T, D]`"]
        
        FFN1["`FeedForward Start
        TransformerFeedForward
        residual_weight=0.5`"]
        
        AttentionPath{"`Attention Path
        layer_order`"}
        MHSA["`Multi-Head Self-Attention
        SelfAttentionWithNormAndResidual`"]
        
        ConvPath["`Convolution Path
        LightConv1D`"]
        
        FFN2["`FeedForward End
        TransformerFeedForward
        residual_weight=0.5`"]
        
        LayerNorm["`Layer Normalization
        final_ln (optional)`"]
        
        ConformerOutput["`Output
        [B, T, D]`"]
    end
    
    ConformerInput --> FFN1
    FFN1 --> AttentionPath
    AttentionPath --> MHSA
    AttentionPath --> ConvPath
    MHSA --> ConvPath
    ConvPath --> MHSA
    MHSA --> FFN2
    ConvPath --> FFN2
    FFN2 --> LayerNorm
    LayerNorm --> ConformerOutput
```

### LightConv1D Architecture

The `LightConv1D` layer implements efficient 1D convolution with gating:

| Stage | Operation | Purpose |
|-------|-----------|---------|
| Layer Norm | `nn.LayerNorm()` | Input normalization |
| GLU Gating | `act_inputs * sigmoid(gated_inputs)` | Selective activation |
| Depthwise Conv | `feature_group_count=input_dims` | Efficient convolution |
| Batch Norm | `nn.BatchNorm()` | Feature normalization |
| Projection | `FeedForward(output_dims)` | Dimensionality control |
| Residual | `output = conv_out + input` | Skip connection |

**Sources:** [chirp/models/layers.py:552-718](), [chirp/models/layers.py:402-488]()

## Model Configuration System

Perch uses a sophisticated configuration system to construct models dynamically from configuration files.

### Configuration Flow

```mermaid
graph LR
    subgraph "Configuration Construction"
        ConfigDict["`ConfigDict
        ml_collections`"]
        
        CallableConfig["`callable_config()
        config_utils`"]
        
        GlobalsDict["`get_globals()
        config_globals`"]
        
        ParsedConfig["`parse_config()
        config_utils`"]
        
        ModelInstance["`Model Instance
        Instantiated Object`"]
    end
    
    ConfigDict --> CallableConfig
    CallableConfig --> ParsedConfig
    GlobalsDict --> ParsedConfig
    ParsedConfig --> ModelInstance
```

### Available Model Components

The configuration system provides access to these core components through `config_globals.py`:

| Module | Key Components | Purpose |
|--------|----------------|---------|
| `taxonomy_model` | `TaxonomyModel`, `ConformerModel` | Main classification models |
| `conformer` | `Conformer`, `ConvolutionalSubsampling` | Conformer architecture |
| `layers` | `MBConv`, `SqueezeAndExcitation`, `Conformer` | Building blocks |
| `frontend` | Various frontend processors | Audio feature extraction |
| `efficientnet` | EfficientNet architectures | CNN encoders |
| `hubert` | HuBERT components | Self-supervised models |

### Configuration Example

```python
# Example configuration construction
config.model = callable_config(
    'taxonomy_model.TaxonomyModel',
    num_classes={'species': 1000, 'genus': 500},
    encoder=callable_config(
        'conformer.ConformerModel',
        num_conformer_blocks=16,
        features=144
    ),
    frontend=callable_config(
        'frontend.MelSpectrogram',
        sample_rate=32000,
        hop_length=512
    )
)
```

**Sources:** [chirp/configs/config_globals.py:40-61](), [chirp/config_utils.py:49-68](), [chirp/config_utils.py:155-202]()

## Model Construction Flow

The complete model construction process follows this pattern:

```mermaid
graph TB
    subgraph "Model Construction Process"
        BaseConfig["`Base Configuration
        ConfigDict`"]
        
        ComponentConfigs["`Component Configurations
        callable_config() calls`"]
        
        GlobalRegistry["`Global Registry
        get_globals()`"]
        
        ConfigParser["`Configuration Parser
        parse_config()`"]
        
        ModelConstruction["`Model Construction
        eval() + **kwargs`"]
        
        InitializedModel["`Initialized Model
        Ready for training/inference`"]
    end
    
    BaseConfig --> ComponentConfigs
    ComponentConfigs --> ConfigParser
    GlobalRegistry --> ConfigParser
    ConfigParser --> ModelConstruction
    ModelConstruction --> InitializedModel
```

This system allows for:
- **Dynamic Construction**: Models are built from string references at runtime
- **Hierarchical Configuration**: Nested components with their own parameters
- **Modularity**: Easy swapping of components (e.g., different encoders or frontends)
- **Reproducibility**: Complete model specifications in serializable configuration files

**Sources:** [chirp/config_utils.py:155-202](), [chirp/configs/config_globals.py:18-61]()

---

# Page: HuBERT Architecture

# HuBERT Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chirp/configs/hubert_base_pq.py](chirp/configs/hubert_base_pq.py)
- [chirp/models/hubert.py](chirp/models/hubert.py)

</details>



This document provides detailed coverage of the HuBERT (Hidden-Unit BERT) model implementation within the Perch framework, focusing on its self-supervised learning approach for audio representation learning. The architecture supports both standard vector quantization and product quantization schemes with flexible quantizer placement throughout the network.

For information about model training workflows, see [Self-Supervised Learning](#5.2). For quantization system details, see [Quantization Systems](#9.3). For core model components shared across architectures, see [Core Model Components](#9.1).

## Architecture Overview

The HuBERT model implements a self-supervised learning approach for audio representation learning, combining masked prediction with vector quantization. The architecture consists of multiple feature extraction stages, quantization points, and classification heads that can be configured for different tasks.

### HuBERT Model Components

```mermaid
graph TB
    subgraph "Input Processing"
        A[Raw Audio] --> B["HuBERTModel.__call__()"]
        C[Preprocessed Audio] --> B
    end
    
    subgraph "Feature Extraction Pipeline"
        B --> D["early_feature_extractor"]
        B --> E["frontend"]
        E --> D
        D --> F["late_feature_extractor"]
        F --> G["Conformer blocks"]
        G --> H["x_list embeddings"]
    end
    
    subgraph "Quantization System"
        I["QuantizerPoints.FRONTEND"] --> J["add_projected_quantizer()"]
        K["QuantizerPoints.EARLY_FS"] --> J
        L["Late FS blocks"] --> J
        J --> M["QuantizerBundle"]
        M --> N["quantization_loss"]
    end
    
    subgraph "Masking and Training"
        O["compute_mask_indices()"] --> P["mask_emb"]
        P --> Q["Masked embeddings"]
        Q --> R["HuBERT loss"]
    end
    
    subgraph "Classification Heads"
        S["classify()"] --> T["readout_points"]
        T --> U["Dense layers"]
        U --> V["Species/Genus/Family predictions"]
    end
    
    H --> S
    H --> I
    H --> O
    M --> W["get_logits()"]
    W --> X["Cosine similarity"]
    X --> R
```

**HuBERT Model Architecture**: Shows the complete flow from audio input through feature extraction, quantization, masking, and classification stages.

Sources: [chirp/models/hubert.py:221-297](), [chirp/models/hubert.py:490-679]()

## Core Model Classes

### HuBERTModel Class Structure

The `HuBERTModel` class serves as the main implementation with extensive configuration options:

| Attribute | Type | Purpose |
|-----------|------|---------|
| `num_classes` | `dict[str, int]` | Number of classes for each taxonomic level |
| `early_feature_extractor` | `nn.Module` | Convolutional feature extractor |
| `late_feature_extractor` | `nn.Module` | Conformer-based transformer blocks |
| `quantizer` | `list[nn.Module]` | Vector quantization modules |
| `frontend` | `nn.Module` | Audio preprocessing frontend |
| `mask_config` | `dict[str, Any]` | Masking parameters |
| `classifier_config` | `dict[str, Any]` | Classification head parameters |
| `readout_points` | `list[int]` | Indices for classification readouts |
| `quantizer_points` | `Sequence[int]` | Quantizer placement locations |

Sources: [chirp/models/hubert.py:221-297]()

### Model Output Structure

The `HubertOutput` dataclass encapsulates all model outputs:

```mermaid
graph LR
    subgraph "HubertOutput Structure"
        A["embedding: list[jnp.ndarray]"]
        B["logits: list[jnp.ndarray]"]
        C["targets: list[jnp.ndarray]"]
        D["mask_idc: jnp.ndarray"]
        E["quantization_loss: list[jnp.ndarray]"]
        F["label: list[jnp.ndarray]"]
        G["genus: list[jnp.ndarray]"]
        H["family: list[jnp.ndarray]"]
        I["order: list[jnp.ndarray]"]
    end
```

Sources: [chirp/models/hubert.py:28-39]()

## Feature Extraction Pipeline

### Early vs Late Feature Extraction

The HuBERT model separates feature extraction into two stages:

1. **Early Feature Extractor**: Processes raw audio or frontend features through convolutional layers
2. **Late Feature Extractor**: Applies Conformer blocks to create hierarchical representations

```mermaid
graph TB
    subgraph "Raw Audio Path"
        A["Raw Audio Input"] --> B["expand_dims(-1)"]
        B --> C["early_feature_extractor(x, train)"]
        C --> D["x_earlyfs"]
    end
    
    subgraph "Frontend Path"
        E["Audio Input"] --> F["frontend(inputs)"]
        F --> G["x_frontend"]
        G --> H["early_feature_extractor(x_frontend, train)"]
        H --> I["x_earlyfs"]
    end
    
    subgraph "Late Processing"
        J["x_earlyfs"] --> K["PositionalEmbedding (optional)"]
        K --> L["stop_gradient (optional)"]
        L --> M["mask_emb replacement"]
        M --> N["late_feature_extractor"]
        N --> O["x_list: return_intermediate_list=True"]
    end
    
    D --> J
    I --> J
```

**Feature Extraction Flow**: Illustrates the dual-path processing and the transformation from early to late features.

Sources: [chirp/models/hubert.py:544-621]()

## Quantization System

### Quantizer Placement Points

The `QuantizerPoints` enum defines where quantizers can be placed:

| Point | Value | Location |
|-------|-------|----------|
| `FRONTEND` | -2 | After frontend processing |
| `EARLY_FS` | -1 | After early feature extractor |
| `0, 1, 2, ...` | Non-negative integers | After specific late feature extractor blocks |

### Quantizer Bundle Structure

Each quantizer creates a `QuantizerBundle` containing:

```mermaid
graph LR
    subgraph "QuantizerBundle Components"
        A["quantization_loss: jnp.ndarray"]
        B["targets: jnp.ndarray"] 
        C["codebook: jnp.ndarray"]
        D["projected_feature_codes: jnp.ndarray"]
    end
    
    subgraph "Processing Flow"
        E["add_projected_quantizer()"] --> F["quantizer(x, train)"]
        F --> G["codes projection"]
        G --> H["Dense layers"]
        H --> I["codes_pj"]
        I --> J["QuantizerBundle creation"]
    end
```

Sources: [chirp/models/hubert.py:138-144](), [chirp/models/hubert.py:385-417]()

## Masking Mechanism

### Mask Generation

The `compute_mask_indices` function implements the core masking strategy:

```python
def compute_mask_indices(
    key: jnp.ndarray,
    shape: tuple[int, int],
    mask_prob: float,
    mask_length: int,
    min_masks: int = 0,
) -> jnp.ndarray
```

Key parameters:
- `mask_prob`: Probability for each token to start a masked span
- `mask_length`: Length of each masked span
- `min_masks`: Minimum number of masked spans per sample

Sources: [chirp/models/hubert.py:48-135]()

### Mask Application

```mermaid
graph TB
    subgraph "Mask Generation Process"
        A["compute_mask_indices()"] --> B["mask_idc: [bsz, sz]"]
        B --> C["expand_dims + repeat"]
        C --> D["mask_idc_exp: [bsz, sz, csz]"]
    end
    
    subgraph "Embedding Replacement"
        E["mask_emb parameter"] --> F["learnable mask token"]
        F --> G["jnp.where(mask_idc_exp > 0, mask_emb, x)"]
        G --> H["Masked embeddings"]
    end
    
    subgraph "Training Objective"
        I["Masked positions"] --> J["HuBERT prediction task"]
        J --> K["Cosine similarity with quantizer codes"]
        K --> L["Cross-entropy loss"]
    end
    
    D --> G
    H --> I
```

Sources: [chirp/models/hubert.py:591-604]()

## Classification System

### Multi-Level Readout

The `classify` method implements classification heads at multiple representation levels:

```mermaid
graph TB
    subgraph "Classification Architecture"
        A["x_list embeddings"] --> B["stop_gradient (optional)"]
        B --> C["readout_points iteration"]
        C --> D["Per-frame vs aggregated prediction"]
    end
    
    subgraph "Per-Frame Classification"
        E["LayerNorm"] --> F["StridedAutopool"]
        F --> G["Conv layers"]
        G --> H["Reduction (AVG/MAX/MIDPOINT)"]
    end
    
    subgraph "Aggregated Classification"
        I["Mean over unmasked frames"] --> J["Dense readout layers"]
        J --> K["Species/Genus/Family predictions"]
    end
    
    D --> E
    D --> I
```

Sources: [chirp/models/hubert.py:298-383]()

### Classification Configuration

The classifier behavior is controlled by `classifier_config`:

| Parameter | Purpose |
|-----------|---------|
| `per_frame_predictions` | Enable per-frame classification |
| `classify_pool_width` | Pooling window size |
| `classify_stride` | Pooling stride |
| `classify_features` | Number of features in classification layers |
| `reduction_type` | Reduction method (AVG/MAX/MIDPOINT) |
| `classify_from_all` | Include masked frames in classification |

Sources: [chirp/models/hubert.py:329-382]()

## Loss Computation

### HuBERT Self-Supervised Loss

The primary loss combines masked and unmasked prediction losses:

```mermaid
graph TB
    subgraph "Loss Components"
        A["Projected embeddings"] --> B["L2 normalization"]
        C["Projected codes"] --> D["L2 normalization"]
        B --> E["Cosine similarity"]
        D --> E
        E --> F["Logits / temperature"]
        F --> G["Cross-entropy with targets"]
    end
    
    subgraph "Loss Weighting"
        H["Masked loss"] --> I["Alpha weighting"]
        J["Unmasked loss"] --> K["(1-alpha) weighting"]
        I --> L["Combined HuBERT loss"]
        K --> L
    end
    
    subgraph "Additional Losses"
        M["Quantization loss"] --> N["EMA codebook updates"]
        O["Taxonomy loss"] --> P["Supervised classification"]
        L --> Q["Total loss"]
        N --> Q
        P --> Q
    end
```

Sources: [chirp/models/hubert.py:449-488](), [chirp/models/hubert.py:670-677]()

## Model Variants

### HuBERTEval Class

The `HuBERTEval` class provides a simplified interface for inference:

```python
@nn.compact
def __call__(self, inputs: jnp.ndarray, block_to_readout=6):
    # Returns embeddings from specified block
    return jax.lax.stop_gradient(x_list[block_to_readout])
```

This variant:
- Removes training-specific components (masking, quantization)
- Provides direct access to intermediate representations
- Supports frozen feature extraction for downstream tasks

Sources: [chirp/models/hubert.py:146-218]()

### Configuration Integration

The model integrates with Perch's configuration system through preset configurations:

```python
model_config = hubert_presets.get_model_config()
model_config.late_feature_extractor = _c("conformer.Conformer", conformer_config)
```

Key configuration components:
- `hubert_presets.get_base_config()`: Base model configuration
- `hubert_presets.get_conformer_config()`: Late feature extractor setup
- `hubert_presets.get_quantizer_config()`: Quantization parameters
- `hubert_presets.get_mask_config()`: Masking strategy

Sources: [chirp/configs/hubert_base_pq.py:24-74]()

---

# Page: Quantization Systems

# Quantization Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chirp/models/quantizers.py](chirp/models/quantizers.py)

</details>



## Purpose and Scope

This document covers the quantization systems in Perch, which provide vector quantization capabilities for neural network model compression and efficient representation learning. The quantization systems are primarily used in self-supervised learning models like HuBERT to create discrete representations of continuous feature vectors.

For information about the HuBERT model architecture that uses these quantizers, see [HuBERT Architecture](#9.2). For broader model architecture concepts, see [Core Model Components](#9.1).

## Overview

The quantization system in Perch implements various vector quantization techniques to convert continuous feature representations into discrete codebook indices. This is essential for self-supervised learning approaches where discrete tokens are needed for masked prediction tasks.

## Core Quantization Architecture

The quantization system is built around a hierarchical set of quantizer classes that provide different quantization strategies:

```mermaid
graph TD
    subgraph "Base Components"
        BaseQuantizer["BaseQuantizer"]
        QuantizerOutputs["QuantizerOutputs"]
        QuantizationStrategy["QuantizationStrategy"]
    end
    
    subgraph "Quantizer Types"
        VectorQuantizer["VectorQuantizer"]
        VectorQuantizerEnt["VectorQuantizerEnt"]
        ProductQuantizer["ProductQuantizer"]
        ResidualQuantizer["ResidualQuantizer"]
    end
    
    subgraph "Codebook Management"
        refresh_codebooks["refresh_codebooks()"]
        cluster_counts["cluster_counts"]
        feature_means["feature_means"]
    end
    
    BaseQuantizer --> VectorQuantizer
    BaseQuantizer --> VectorQuantizerEnt
    BaseQuantizer --> ProductQuantizer
    BaseQuantizer --> ResidualQuantizer
    
    VectorQuantizer --> refresh_codebooks
    VectorQuantizerEnt --> refresh_codebooks
    ProductQuantizer --> refresh_codebooks
    
    BaseQuantizer --> cluster_counts
    BaseQuantizer --> feature_means
    
    QuantizerOutputs --> VectorQuantizer
    QuantizerOutputs --> VectorQuantizerEnt
    QuantizerOutputs --> ProductQuantizer
    QuantizerOutputs --> ResidualQuantizer
```

**Sources:** [chirp/models/quantizers.py:1-479]()

## Quantizer Output Structure

All quantizers return a standardized output structure that contains the quantized representations and metadata:

| Field | Type | Description |
|-------|------|-------------|
| `quantized` | `jnp.ndarray` | The quantized feature representation |
| `quantization_loss` | `jnp.ndarray` | Loss value for training the quantizer |
| `nn_idx` | `jnp.ndarray` | Nearest neighbor indices in the codebook |
| `codebook` | `jnp.ndarray` | The current codebook vectors |
| `cluster_counts` | `list[jnp.ndarray]` | Usage counts for each codebook entry |

**Sources:** [chirp/models/quantizers.py:25-32]()

## Quantization Strategies

The system supports two primary quantization strategies defined in the `QuantizationStrategy` enum:

```mermaid
graph LR
    subgraph "Quantization Strategies"
        PRODUCT["PRODUCT_QUANTIZATION"]
        RESIDUAL["RESIDUAL_QUANTIZATION"]
    end
    
    subgraph "Implementation Classes"
        ProductQuantizer["ProductQuantizer"]
        ResidualQuantizer["ResidualQuantizer"]
    end
    
    PRODUCT --> ProductQuantizer
    RESIDUAL --> ResidualQuantizer
```

**Sources:** [chirp/models/quantizers.py:34-38]()

## Base Quantizer Components

The `BaseQuantizer` class provides common functionality for all quantizer implementations:

```mermaid
graph TD
    subgraph "BaseQuantizer Methods"
        create_codebook["create_codebook()"]
        update_cluster_counts["update_cluster_counts()"]
        update_mean_estimate["update_mean_estimate()"]
        update_stdev_estimate["update_stdev_estimate()"]
        _ema_update["_ema_update()"]
    end
    
    subgraph "Configuration"
        num_centroids["num_centroids"]
        ema_decay["ema_decay"]
        cross_replica_axis["cross_replica_axis"]
        init_scale["init_scale"]
    end
    
    subgraph "State Variables"
        cluster_counts_var["cluster_counts"]
        feature_means_var["feature_means"]
        feature_stdev_var["feature_stdev"]
    end
    
    num_centroids --> create_codebook
    ema_decay --> _ema_update
    cross_replica_axis --> _ema_update
    init_scale --> create_codebook
    
    update_cluster_counts --> cluster_counts_var
    update_mean_estimate --> feature_means_var
    update_stdev_estimate --> feature_stdev_var
    
    _ema_update --> cluster_counts_var
    _ema_update --> feature_means_var
    _ema_update --> feature_stdev_var
```

**Sources:** [chirp/models/quantizers.py:111-190]()

## Vector Quantizer Types

### Standard Vector Quantizer

The `VectorQuantizer` class implements standard vector quantization with L2 distance and optional commitment loss:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `commitment_loss` | `float` | `0.0` | Weight for encoder commitment loss |
| `demean` | `bool` | `False` | Whether to demean features |
| `rescale` | `bool` | `False` | Whether to rescale features by standard deviation |

**Sources:** [chirp/models/quantizers.py:192-256]()

### Entropy-based Vector Quantizer

The `VectorQuantizerEnt` class uses entropy loss instead of L2 distance:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `gamma` | `float` | `1.0` | Weight for diversity regularization |

**Sources:** [chirp/models/quantizers.py:259-312]()

## Product Quantization

The `ProductQuantizer` enables efficient quantization by splitting the feature space into multiple sections and quantizing each independently:

```mermaid
graph TB
    subgraph "Product Quantization Flow"
        input["Input Features"]
        pca_project["pca_project()"]
        split["Split into Sections"]
        quantize_sections["Quantize Each Section"]
        concat_results["Concatenate Results"]
        pca_unproject["pca_unproject()"]
        output["Quantized Output"]
    end
    
    subgraph "Configuration"
        base_quantizers["base_quantizers"]
        pca_dim["pca_dim"]
        num_sections["num_sections"]
    end
    
    input --> pca_project
    pca_project --> split
    split --> quantize_sections
    quantize_sections --> concat_results
    concat_results --> pca_unproject
    pca_unproject --> output
    
    base_quantizers --> quantize_sections
    pca_dim --> pca_project
    pca_dim --> pca_unproject
    num_sections --> split
```

**Sources:** [chirp/models/quantizers.py:315-423]()

## Residual Quantization

The `ResidualQuantizer` applies multiple quantizers in sequence, each quantizing the residual from the previous step:

```mermaid
graph TB
    subgraph "Residual Quantization Process"
        input_residual["Input (Residual)"]
        quantizer1["Quantizer 1"]
        update_residual1["Update Residual"]
        quantizer2["Quantizer 2"]
        update_residual2["Update Residual"]
        quantizerN["Quantizer N"]
        sum_quantized["Sum All Quantized"]
        output["Final Output"]
    end
    
    input_residual --> quantizer1
    quantizer1 --> update_residual1
    update_residual1 --> quantizer2
    quantizer2 --> update_residual2
    update_residual2 --> quantizerN
    quantizerN --> sum_quantized
    sum_quantized --> output
```

**Sources:** [chirp/models/quantizers.py:426-478]()

## Codebook Management

The system includes sophisticated codebook management to handle dead codebook entries through the `refresh_codebooks` function:

| Parameter | Type | Description |
|-----------|------|-------------|
| `model_params` | `flax.core.FrozenDict` | Model parameters containing codebooks |
| `model_state` | `flax.core.FrozenDict` | Model state with usage counts |
| `utilization_thresh` | `float` | Threshold for restarting dead entries |
| `init_scalar` | `float` | Noise scale for reinitialization |

The refresh process:
1. Identifies underutilized codebook entries based on usage counts
2. Replaces them with noisy versions of popular entries
3. Resets usage counts for refreshed entries

**Sources:** [chirp/models/quantizers.py:41-108]()

## Training Integration

The quantizers integrate with the training process through several mechanisms:

```mermaid
graph LR
    subgraph "Training Integration"
        train_flag["train: bool"]
        ema_updates["EMA Updates"]
        stop_gradients["Stop Gradients"]
        cross_replica["Cross-Replica Sync"]
    end
    
    subgraph "Quantization Loss"
        quant_loss["Quantization Loss"]
        commitment_loss["Commitment Loss"]
        entropy_loss["Entropy Loss"]
    end
    
    train_flag --> ema_updates
    train_flag --> cross_replica
    ema_updates --> quant_loss
    stop_gradients --> quant_loss
    quant_loss --> commitment_loss
    quant_loss --> entropy_loss
```

**Sources:** [chirp/models/quantizers.py:149-189](), [chirp/models/quantizers.py:203-208](), [chirp/models/quantizers.py:264-272]()

## Usage Patterns

The quantization system is typically used in the following contexts:

1. **Self-supervised Learning**: Discrete representations for masked prediction tasks
2. **Model Compression**: Reducing model size while maintaining performance
3. **Efficient Inference**: Fast nearest neighbor lookup in quantized space
4. **Representation Learning**: Learning compact discrete representations

The quantizers are designed to be modular and can be combined in various ways to achieve different trade-offs between compression ratio, reconstruction quality, and computational efficiency.

**Sources:** [chirp/models/quantizers.py:1-479]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chirp/configs/baselines/logistic_regression_train_and_valid.py](chirp/configs/baselines/logistic_regression_train_and_valid.py)
- [chirp/configs/baselines/logistic_regression_train_and_valid_ablation.py](chirp/configs/baselines/logistic_regression_train_and_valid_ablation.py)
- [chirp/configs/baselines/presets.py](chirp/configs/baselines/presets.py)
- [chirp/configs/baselines/svm_train_and_valid.py](chirp/configs/baselines/svm_train_and_valid.py)
- [chirp/configs/separator.py](chirp/configs/separator.py)
- [chirp/export_utils.py](chirp/export_utils.py)

</details>



The Configuration System in Perch provides a structured framework for managing experiment parameters, model configurations, and training settings across different model types and research workflows. This system uses `ml_collections.ConfigDict` as its foundation and provides presets, utilities, and modular configuration building blocks for reproducible experiments.

For information about model training workflows, see [Model Training](#5). For details on baseline model configurations, see [Baseline Configurations](#10.1). For model export configuration, see [Model Export and Deployment](#10.2).

## Architecture Overview

The configuration system is built around a hierarchical structure that separates concerns between different aspects of machine learning experiments:

### Configuration Hierarchy

```mermaid
graph TD
    BaseConfig["get_base_config()"] --> InitConfig["get_base_init_config()"]
    BaseConfig --> TrainConfig["get_base_train_config()"]
    BaseConfig --> EvalConfig["get_base_eval_config()"]
    BaseConfig --> DatasetConfig["Dataset Configurations"]
    
    InitConfig --> ModelConfig["model_config"]
    InitConfig --> OptimizerConfig["optimizer"]
    InitConfig --> LearningRate["learning_rate"]
    
    TrainConfig --> TrainSteps["num_train_steps"]
    TrainConfig --> LoggingConfig["log_every_steps"]
    TrainConfig --> CheckpointConfig["checkpoint_every_steps"]
    
    EvalConfig --> EvalSteps["eval_steps_per_checkpoint"]
    EvalConfig --> LossConfig["loss_max_snr"]
    
    DatasetConfig --> TrainPipeline["get_supervised_train_pipeline()"]
    DatasetConfig --> EvalPipeline["get_supervised_eval_pipeline()"]
    
    ModelConfig --> FrontendConfig["frontend"]
    ModelConfig --> EncoderConfig["encoder"]
    ModelConfig --> ArchConfig["architecture_params"]
```

Sources: [chirp/configs/baselines/presets.py:46-84](), [chirp/configs/baselines/presets.py:113-135](), [chirp/configs/baselines/presets.py:137-146]()

## Core Configuration Components

### ConfigDict Foundation

The system uses `ml_collections.config_dict.ConfigDict` as the primary configuration container, which provides:

- **Immutable Configuration**: Prevents accidental modification during runtime
- **Field References**: Links between configuration values using `config.get_ref()`
- **Type Safety**: Ensures configuration values maintain expected types
- **Serialization**: JSON-compatible serialization for experiment tracking

### Configuration Utilities

The `config_utils` module provides key utilities for delayed instantiation:

| Utility | Purpose | Example Usage |
|---------|---------|---------------|
| `callable_config` | Creates callable configurations for functions/classes | `_c('pipeline.Pipeline', ops=[...])` |
| `object_config` | Creates object configurations for static objects | `_o('optax.sigmoid_binary_cross_entropy')` |
| `either` | Conditional configuration selection | `_c('config_utils.either', object_a=..., return_a=condition)` |

```mermaid
graph LR
    ConfigUtils["config_utils"] --> CallableConfig["callable_config (_c)"]
    ConfigUtils --> ObjectConfig["object_config (_o)"]
    ConfigUtils --> EitherConfig["either()"]
    
    CallableConfig --> PipelineOps["Pipeline Operations"]
    CallableConfig --> ModelClasses["Model Classes"]
    CallableConfig --> OptimizersConfig["Optimizers"]
    
    ObjectConfig --> LossFunctions["Loss Functions"]
    ObjectConfig --> StaticValues["Static Values"]
    
    EitherConfig --> ConditionalLogic["Conditional Logic"]
    EitherConfig --> FeatureToggles["Feature Toggles"]
```

Sources: [chirp/configs/baselines/presets.py:21-22](), [chirp/configs/separator.py:18-22]()

## Base Configuration Structure

### Common Parameters

The base configuration established by `get_base_config()` defines system-wide defaults:

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `sample_rate_hz` | 32,000 | Audio sampling rate |
| `train_window_size_s` | 5 | Training window duration |
| `eval_window_size_s` | 5 | Evaluation window duration |
| `frame_rate_hz` | 100 | Spectrogram frame rate |
| `num_channels` | 160 | Mel spectrogram channels |
| `batch_size` | 256 | Training batch size |
| `num_train_steps` | 1,000,000 | Total training steps |
| `target_class_list` | 'xenocanto' | Target taxonomy |

### Field References

The system uses `FieldReference` to create dependencies between configuration values:

```python
# From presets.py
frontend_stride = config.get_ref('sample_rate_hz') // config.get_ref('frame_rate_hz')
```

This ensures that derived values automatically update when base values change.

Sources: [chirp/configs/baselines/presets.py:57-76]()

## Pipeline Configuration System

### Data Pipeline Architecture

The configuration system defines complex data processing pipelines through modular operations:

```mermaid
graph TD
    PipelineConfig["Pipeline Configuration"] --> FilterOps["Filtering Operations"]
    PipelineConfig --> ShuffleOps["Shuffle Operations"]
    PipelineConfig --> SliceOps["Slicing Operations"]
    PipelineConfig --> AugmentOps["Augmentation Operations"]
    PipelineConfig --> BatchOps["Batching Operations"]
    
    FilterOps --> FilterByFeature["FilterByFeature"]
    ShuffleOps --> ShuffleBuffer["Shuffle(buffer_size=512)"]
    SliceOps --> RandomSlice["RandomSlice"]
    SliceOps --> FixedSlice["Slice(window_size, start)"]
    SliceOps --> StridedWindows["ExtractStridedWindows"]
    AugmentOps --> MixAudio["MixAudio"]
    AugmentOps --> RandomNormalize["RandomNormalizeAudio"]
    AugmentOps --> MelSpectrogram["MelSpectrogram"]
    BatchOps --> BatchConfig["Batch(batch_size, split_across_devices)"]
```

### Pipeline Operation Configuration

Pipeline operations are configured through `_get_pipeline_ops()` with parameters controlling:

- **Filtering**: Dataset filtering by features or complements
- **Shuffling**: Buffer-based shuffling for training
- **Slicing**: Random, fixed, or strided window extraction
- **Augmentation**: Audio mixing, normalization, and spectral features
- **Batching**: Device-aware batching with optional remainder handling

Sources: [chirp/configs/baselines/presets.py:233-349]()

## Model Configuration Patterns

### Taxonomy Model Configuration

The system supports complex model configurations with nested structures:

```mermaid
graph TD
    ModelConfig["model_config"] --> Frontend["frontend"]
    ModelConfig --> Encoder["encoder"]
    ModelConfig --> Architecture["architecture_params"]
    
    Frontend --> MelSpectrogram["MelSpectrogram"]
    Frontend --> PCENScaling["PCENScalingConfig"]
    Frontend --> LearnedFrontend["LearnedFrontend"]
    
    Encoder --> EfficientNet["EfficientNet"]
    Encoder --> Conformer["Conformer"]
    Encoder --> HandcraftedFeatures["HandcraftedFeatures"]
    
    Architecture --> NumChannels["num_channels"]
    Architecture --> KernelSize["kernel_size"]
    Architecture --> Stride["stride"]
```

### Separation Model Configuration

Specialized configurations for source separation models include:

| Component | Configuration | Purpose |
|-----------|---------------|---------|
| `mask_generator` | `SoundstreamUNet` | Generates separation masks |
| `bank_transform` | `LearnedFrontend` | Audio-to-feature transform |
| `unbank_transform` | `InverseLearnedFrontend` | Feature-to-audio transform |
| `num_mask_channels` | 4 | Number of separation channels |
| `classify_bottleneck` | True | Classification bottleneck |

Sources: [chirp/configs/separator.py:69-93](), [chirp/configs/separator.py:94-112]()

## Hyperparameter Sweep Configuration

### Sweep Definition

Configuration files include `get_hyper()` functions that define hyperparameter sweeps:

```python
def get_hyper(hyper):
    return hyper.product([
        hyper.sweep('config.init_config.learning_rate', 
                   hyper.discrete([1e-05, 3.16e-4, 1e-2, 3.16e-1, 1e1])),
        hyper.sweep('config.random_augmentations', 
                   hyper.discrete([False, True])),
        hyper.sweep('config.cosine_alpha', 
                   hyper.discrete([1.0, 0.0])),
    ])
```

### Sweep Operations

| Operation | Purpose | Example |
|-----------|---------|---------|
| `hyper.discrete()` | Discrete value selection | `hyper.discrete([True, False])` |
| `hyper.sweep()` | Parameter sweep definition | `hyper.sweep('path.to.param', values)` |
| `hyper.product()` | Cartesian product of sweeps | `hyper.product([sweep1, sweep2])` |

Sources: [chirp/configs/baselines/svm_train_and_valid.py:68-85](), [chirp/configs/baselines/logistic_regression_train_and_valid.py:64-81]()

## Export Configuration

### Model Export Settings

The configuration system includes export settings for model deployment:

```mermaid
graph TD
    ExportConfig["export_config"] --> FrameSize["frame_size"]
    ExportConfig --> InputShape["input_shape"]
    ExportConfig --> TrainSteps["num_train_steps"]
    
    FrameSize --> AudioLength["32000 samples"]
    InputShape --> WindowSize["eval_window_size_s * sample_rate_hz"]
    TrainSteps --> CheckpointRef["Reference to training steps"]
    
    ExportConfig --> SavedModel["TensorFlow SavedModel"]
    ExportConfig --> TFLite["TensorFlow Lite"]
    
    SavedModel --> Jax2TfWrapper["Jax2TfModelWrapper"]
    TFLite --> OptimizationConfig["Optimization Settings"]
```

### Export Utilities

The `Jax2TfModelWrapper` class handles JAX to TensorFlow conversion:

- **Polymorphic Shapes**: Variable input dimensions using coordinate identifiers
- **XLA Compilation**: Optional XLA optimization for performance
- **Variable Management**: Automatic TensorFlow variable creation from JAX parameters
- **Format Support**: Both SavedModel and TFLite export formats

Sources: [chirp/export_utils.py:27-86](), [chirp/configs/baselines/presets.py:77-81]()

## Configuration Instantiation

### Dynamic Loading

The configuration system supports dynamic instantiation of configured objects:

```python
# Callable configuration example
frontend_config = _c('frontend.MelSpectrogram',
                    features=160,
                    stride=320,
                    kernel_size=1024,
                    sample_rate=32000)

# Object configuration example  
loss_fn = _o('optax.sigmoid_binary_cross_entropy')
```

### Conditional Configuration

The `either` utility enables conditional configuration selection:

```python
normalize_op = _c('config_utils.either',
                 object_a=_c('pipeline.RandomNormalizeAudio', 
                            min_gain=0.15, max_gain=0.25),
                 object_b=_c('pipeline.NormalizeAudio', target_gain=0.2),
                 return_a=config.get_ref('random_augmentations'))
```

This pattern allows configurations to adapt based on runtime conditions or feature flags.

Sources: [chirp/configs/baselines/presets.py:298-305](), [chirp/configs/baselines/presets.py:326-340]()

---

# Page: Baseline Configurations

# Baseline Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chirp/configs/baselines/logistic_regression_train_and_valid.py](chirp/configs/baselines/logistic_regression_train_and_valid.py)
- [chirp/configs/baselines/logistic_regression_train_and_valid_ablation.py](chirp/configs/baselines/logistic_regression_train_and_valid_ablation.py)
- [chirp/configs/baselines/presets.py](chirp/configs/baselines/presets.py)
- [chirp/configs/baselines/svm_train_and_valid.py](chirp/configs/baselines/svm_train_and_valid.py)

</details>



This document covers the standard configuration presets and baseline experiment setups used in Perch. These configurations provide reference implementations for common bioacoustic model training scenarios, including traditional machine learning baselines and neural network architectures.

For information about model export and deployment configurations, see [Model Export and Deployment](#10.2). For details about the broader configuration system architecture, see [Configuration System](#10).

## Base Configuration Structure

The baseline configuration system is built around a hierarchical structure defined in `presets.py`. The foundation is the `get_base_config()` function which establishes common parameters used across all baseline experiments.

```mermaid
graph TD
    A[get_base_config] --> B["Base Parameters"]
    B --> C["sample_rate_hz: 32000"]
    B --> D["train_window_size_s: 5"]
    B --> E["eval_window_size_s: 5"]
    B --> F["frame_rate_hz: 100"]
    B --> G["num_channels: 160"]
    B --> H["batch_size: 256"]
    
    A --> I[get_base_init_config]
    I --> J["Learning Rate: 0.0001"]
    I --> K["Adam Optimizer"]
    I --> L["Cosine Decay Schedule"]
    
    A --> M[get_base_train_config]
    M --> N["num_train_steps: 1M"]
    M --> O["log_every_steps: 1250"]
    M --> P["checkpoint_every_steps: 5000"]
    
    A --> Q[get_base_eval_config]
    Q --> R["Evaluation Parameters"]
```

**Base Configuration Parameters**

The core parameters establish audio processing and training defaults:

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `sample_rate_hz` | 32,000 | Audio sampling rate |
| `train_window_size_s` | 5 | Training window duration |
| `eval_window_size_s` | 5 | Evaluation window duration |
| `frame_rate_hz` | 100 | Spectrogram frame rate |
| `num_channels` | 160 | Mel-spectrogram channels |
| `batch_size` | 256 | Training batch size |

Sources: [chirp/configs/baselines/presets.py:46-84]()

## Baseline Model Types

The system provides configurations for three baseline model types, each targeting different aspects of bioacoustic classification performance.

### Traditional Machine Learning Baselines

```mermaid
graph TD
    A["HandcraftedFeatures"] --> B["SVM Baseline"]
    A --> C["LogisticRegression Baseline"]
    
    B --> D["Hinge Loss"]
    C --> E["Sigmoid BCE Loss"]
    
    F["PCEN Melspec Frontend"] --> A
    G["Aggregation: avg_pool"] --> A
    H["Window Size: 10"] --> A
    I["Window Stride: 10"] --> A
    
    subgraph "Feature Configuration"
        J["compute_mfccs: False"]
        K["num_mfccs: 20"]
        L["aggregation: avg_pool"]
    end
    
    J --> A
    K --> A
    L --> A
```

**SVM Configuration**
- Uses `handcrafted_features.HandcraftedFeatures` encoder
- Applies hinge loss via `layers.hinge_loss`
- Supports hyperparameter sweeps for learning rate and augmentation settings

**Logistic Regression Configuration**
- Uses same `HandcraftedFeatures` encoder as SVM
- Applies sigmoid binary cross-entropy loss
- Includes ablation study variant with different dataset splits

Sources: [chirp/configs/baselines/svm_train_and_valid.py:33-46](), [chirp/configs/baselines/logistic_regression_train_and_valid.py:33-46]()

### Frontend Processing Configuration

Both baseline models use the PCEN (Per-Channel Energy Normalization) Mel-spectrogram frontend:

```mermaid
graph LR
    A["Raw Audio"] --> B["MelSpectrogram"]
    B --> C["PCEN Scaling"]
    
    subgraph "MelSpec Parameters"
        D["features: num_channels"]
        E["stride: sample_rate_hz / frame_rate_hz"]
        F["freq_range: (60, 10000)"]
        G["kernel_size: computed"]
        H["nfft: computed"]
    end
    
    D --> B
    E --> B
    F --> B
    G --> B
    H --> B
    
    subgraph "PCEN Config"
        I["conv_width: 256"]
    end
    
    I --> C
```

Sources: [chirp/configs/baselines/presets.py:25-43]()

## Data Pipeline Configuration

The baseline configurations define comprehensive data processing pipelines for both training and evaluation scenarios.

### Training Pipeline Structure

```mermaid
graph TD
    A["Raw Dataset"] --> B["FilterByFeature"]
    B --> C["Shuffle"]
    C --> D["OnlyJaxTypes"]
    D --> E["Slicing Operation"]
    E --> F["ConvertBirdTaxonomyLabels"]
    F --> G["Audio Normalization"]
    G --> H["MixAudio Augmentation"]
    H --> I["MelSpectrogram"]
    I --> J["Batch"]
    J --> K["Repeat"]
    
    subgraph "Slicing Options"
        L["RandomSlice"]
        M["Slice (fixed)"]
        N["ExtractStridedWindows"]
    end
    
    L --> E
    M --> E
    N --> E
    
    subgraph "Normalization Options"
        O["RandomNormalizeAudio"]
        P["NormalizeAudio"]
    end
    
    O --> G
    P --> G
```

**Pipeline Operations**
- `FilterByFeature`: Optional dataset filtering
- `Shuffle`: Training data shuffling with buffer size 512
- `RandomSlice`: Random 5-second windows for training
- `ConvertBirdTaxonomyLabels`: Label conversion from eBird2021 to target taxonomy
- `MixAudio`: Data augmentation with mixing ratios (1.0, 0.5, 0.25, 0.25)
- `MelSpectrogram`: Spectrogram computation with PCEN scaling

Sources: [chirp/configs/baselines/presets.py:233-349]()

### Evaluation Pipeline Variants

```mermaid
graph TD
    A["Base Eval Config"] --> B["Powdermill Dataset"]
    A --> C["Ablation Eval Configs"]
    
    C --> D["train_iid_subset"]
    C --> E["test_iid"]
    C --> F["test_label_shifted"]
    
    subgraph "Slicing Methods"
        G["strided_windows"]
        H["fixed"]
    end
    
    G --> B
    H --> D
    H --> E
    H --> F
    
    subgraph "Dataset Sources"
        I["soundscapes/powdermill_full_length:1.3.0"]
        J["bird_taxonomy/slice_peaked:2.0.0"]
    end
    
    I --> B
    J --> D
    J --> E
    J --> F
```

**Evaluation Configurations**
- **Base**: Uses Powdermill soundscape dataset with strided windows
- **Ablation**: Includes multiple evaluation sets for comprehensive testing
- **Slicing**: Fixed windows at 0.5s start for consistent evaluation

Sources: [chirp/configs/baselines/presets.py:179-230]()

## Training and Evaluation Setup

### Configuration Integration

```mermaid
graph TD
    A["get_config()"] --> B["Base Config"]
    B --> C["Init Config"]
    B --> D["Train Config"]
    B --> E["Eval Config"]
    
    C --> F["Model Config"]
    F --> G["Encoder"]
    F --> H["Frontend"]
    
    D --> I["Train Dataset Config"]
    E --> J["Eval Dataset Config"]
    
    subgraph "Model-Specific"
        K["SVM: hinge_loss"]
        L["LogReg: sigmoid_bce"]
        M["HandcraftedFeatures"]
    end
    
    K --> F
    L --> F
    M --> G
    
    subgraph "Dataset Types"
        N["upstream_slice_peaked:2.0.0"]
        O["slice_peaked:2.0.0"]
        P["powdermill_full_length:1.3.0"]
    end
    
    N --> I
    O --> I
    P --> J
```

**Configuration Assembly**
Each baseline configuration assembles the complete training setup by combining:
- Base parameters from `get_base_config()`
- Model-specific encoder and loss configurations
- Dataset pipeline configurations
- Training and evaluation schedules

Sources: [chirp/configs/baselines/svm_train_and_valid.py:49-65](), [chirp/configs/baselines/logistic_regression_train_and_valid.py:49-61]()

### Hyperparameter Sweeps

```mermaid
graph TD
    A["get_hyper()"] --> B["Hyperparameter Grid"]
    
    B --> C["random_augmentations"]
    C --> D["[False, True]"]
    
    B --> E["cosine_alpha"]
    E --> F["[1.0, 0.0]"]
    
    B --> G["learning_rate"]
    G --> H["[1e-05, 3.16e-4, 1e-2, 3.16e-1, 1e1]"]
    
    B --> I["rng_seed"]
    I --> J["Model-specific values"]
    
    subgraph "Sweep Strategy"
        K["hyper.product()"]
        L["Cartesian Product"]
    end
    
    K --> B
    L --> K
```

**Hyperparameter Search**
- **Augmentations**: Toggle random augmentations (normalization, mixup)
- **Learning Rate Decay**: Cosine decay schedule control
- **Learning Rate**: Logarithmic grid search across 5 orders of magnitude
- **Seeds**: Fixed seeds for ablation studies

Sources: [chirp/configs/baselines/svm_train_and_valid.py:68-85](), [chirp/configs/baselines/logistic_regression_train_and_valid_ablation.py:71-75]()

## Dataset Configuration Management

### Training Dataset Selection

The system supports multiple training dataset configurations:

| Configuration | Dataset | Purpose |
|---------------|---------|---------|
| `get_base_train_dataset_config` | `upstream_slice_peaked:2.0.0` | Standard training |
| `get_ablation_train_dataset_config` | `slice_peaked:2.0.0` | Ablation studies |

### Evaluation Dataset Matrix

```mermaid
graph TD
    A["Evaluation Datasets"] --> B["Powdermill"]
    A --> C["Train IID Subset"]
    A --> D["Test IID"]
    A --> E["Test Label Shifted"]
    
    B --> F["soundscapes/powdermill_full_length:1.3.0"]
    C --> G["bird_taxonomy/slice_peaked:2.0.0"]
    D --> G
    E --> G
    
    subgraph "Slicing Strategy"
        H["strided_windows"]
        I["fixed: 0.5s"]
    end
    
    H --> B
    I --> C
    I --> D
    I --> E
```

**Evaluation Strategy**
- **Powdermill**: Real-world soundscape evaluation with strided windows
- **IID Subsets**: In-distribution testing with controlled splits
- **Label Shifted**: Robustness testing with taxonomic label variations

Sources: [chirp/configs/baselines/presets.py:148-230]()

---

# Page: Model Export and Deployment

# Model Export and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chirp/configs/separator.py](chirp/configs/separator.py)
- [chirp/export_utils.py](chirp/export_utils.py)

</details>



This document covers the model export and deployment system in Perch, which converts trained JAX models into deployable TensorFlow formats including SavedModel and TFLite. The export process enables deployment of trained models across different platforms and runtime environments.

For information about model training procedures, see [Model Training](#5). For configuration management during training, see [Baseline Configurations](#10.1).

## Export Process Overview

The model export system transforms JAX-based trained models into TensorFlow formats suitable for deployment. The core workflow involves converting JAX functions to TensorFlow operations while preserving model functionality and supporting variable input shapes.

```mermaid
graph TB
    subgraph "Training Output"
        A[JAX_Model] --> B["infer_fn"]
        A --> C["jax_params"]
        D["export_config"] --> E["frame_size"]
        D --> F["num_train_steps"]
    end
    
    subgraph "Export Process"
        G["Jax2TfModelWrapper"] --> H["jax2tf.convert"]
        H --> I["tf.function"]
        I --> J["concrete_function"]
    end
    
    subgraph "Export Formats"
        K["SavedModel"] --> L["savedmodel/"]
        K --> M["ckpt.txt"]
        K --> N["class_lists.csv"]
        O["TFLite"] --> P["model.tflite"]
        O --> Q["tflite_ckpt.txt"]
    end
    
    B --> G
    C --> G
    E --> G
    J --> K
    J --> O
    
    style G fill:#f9f9f9
    style H fill:#f9f9f9
    style K fill:#e8f5e8
    style O fill:#e8f5e8
```

**Sources:** [chirp/export_utils.py:1-170]()

## JAX to TensorFlow Conversion

The `Jax2TfModelWrapper` class handles the conversion from JAX models to TensorFlow operations. This wrapper provides variable input shape support and manages the conversion process through the `jax2tf` library.

### Core Conversion Process

The conversion process involves several key steps:

| Step | Component | Purpose |
|------|-----------|---------|
| Variable Creation | `tf.nest.map_structure(tf.Variable, jax_params)` | Convert JAX parameters to TensorFlow variables |
| Shape Polymorphism | `polymorphic_shapes` | Enable variable input dimensions |
| Function Conversion | `jax2tf.convert` | Convert JAX functions to TensorFlow operations |
| TensorFlow Integration | `tf.function` | Wrap converted functions for TensorFlow execution |

### Input Shape Configuration

The wrapper supports polymorphic input shapes through coordinate identifiers:

```mermaid
graph LR
    subgraph "Shape Definition"
        A["input_shape"] --> B["[None, 32000]"]
        C["coord_ids"] --> D["bt"]
    end
    
    subgraph "Polymorphic Shape"
        E["jp_shape"] --> F["(b,_)"]
        B --> E
        D --> E
    end
    
    subgraph "TensorFlow Integration"
        G["tf.TensorSpec"] --> H["input_signature"]
        F --> G
        H --> I["tf.function"]
    end
```

**Sources:** [chirp/export_utils.py:27-84]()

## Export Formats

The export system supports two primary deployment formats: SavedModel for server-side deployment and TFLite for mobile and edge device deployment.

### SavedModel Export

SavedModel export creates a complete TensorFlow model package including:

- **Model Graph**: Complete computational graph with operations
- **Variables**: Model weights and parameters  
- **Signatures**: Input/output specifications
- **Metadata**: Training step information and class lists

The export process uses `tf.saved_model.save` with a concrete function signature derived from the converted JAX model.

### TFLite Export

TFLite export optimizes models for mobile and edge deployment:

```mermaid
graph TD
    subgraph "TFLite Conversion"
        A["tf.lite.TFLiteConverter"] --> B["from_concrete_functions"]
        B --> C["optimizations"]
        C --> D["target_spec"]
        D --> E["supported_types"]
        D --> F["supported_ops"]
    end
    
    subgraph "Optimization Options"
        G["tf.lite.Optimize.DEFAULT"] --> C
        H["float16"] --> E
        I["float32"] --> E
        J["auto"] --> E
    end
    
    subgraph "Operation Support"
        K["TFLITE_BUILTINS"] --> F
        L["SELECT_TF_OPS"] --> F
    end
    
    E --> M["tflite_model"]
    F --> M
```

**Sources:** [chirp/export_utils.py:98-169]()

## Export Configuration

Export configuration is integrated into the main configuration system through the `export_config` section. This configuration specifies parameters required for model export and deployment.

### Configuration Parameters

| Parameter | Purpose | Example |
|-----------|---------|---------|
| `frame_size` | Input frame size for exported model | `32000` |
| `num_train_steps` | Training steps for checkpoint reference | `5_000_000` |
| `export_tf_lite` | Enable TFLite export | `True` |
| `tf_lite_dtype` | TFLite precision | `'float16'` |
| `tf_lite_select_ops` | Enable TensorFlow ops in TFLite | `True` |

The `frame_size` parameter requires careful consideration of model architecture constraints. It must be divisible by the product of all downsampling strides in the model architecture.

**Sources:** [chirp/configs/separator.py:132-135]()

## Deployment Workflow

The complete deployment workflow integrates export configuration with the training process:

```mermaid
graph TB
    subgraph "Training Complete"
        A["trained_model"] --> B["TrainState"]
        B --> C["model_params"]
        B --> D["train_step"]
    end
    
    subgraph "Export Configuration"
        E["export_config"] --> F["frame_size"]
        E --> G["export_formats"]
        E --> H["optimization_settings"]
    end
    
    subgraph "Export Process"
        I["Jax2TfModelWrapper.__init__"] --> J["export_converted_model"]
        J --> K["SavedModel_export"]
        J --> L["TFLite_export"]
        J --> M["class_lists_export"]
    end
    
    subgraph "Output Artifacts"
        N["savedmodel/"] --> O["saved_model.pb"]
        N --> P["variables/"]
        N --> Q["assets/"]
        R["model.tflite"] --> S["optimized_model"]
        T["class_lists.csv"] --> U["taxonomy_mapping"]
    end
    
    C --> I
    D --> I
    F --> I
    G --> I
    H --> I
    K --> N
    L --> R
    M --> T
```

**Sources:** [chirp/export_utils.py:98-169](), [chirp/configs/separator.py:132-135]()

## Integration with Training Pipeline

Model export is seamlessly integrated with the training pipeline through configuration and checkpoint management. The export process accesses trained model parameters and configuration settings to produce deployment-ready models.

The export system maintains traceability by recording training step information in both SavedModel and TFLite outputs, enabling model versioning and performance tracking in production environments.

**Sources:** [chirp/export_utils.py:1-170](), [chirp/configs/separator.py:25-136]()

---

# Page: Testing and Development

# Testing and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/ci_no_jaxtrain.yml](.github/workflows/ci_no_jaxtrain.yml)
- [chirp/inference/tests/embed_test.py](chirp/inference/tests/embed_test.py)
- [chirp/preprocessing/pipeline.py](chirp/preprocessing/pipeline.py)
- [chirp/train_tests/pipeline_test.py](chirp/train_tests/pipeline_test.py)
- [chirp/train_tests/train_test.py](chirp/train_tests/train_test.py)

</details>



This document covers the testing infrastructure, CI/CD workflows, and development best practices for the Perch bioacoustics research framework. It describes the comprehensive test suite that validates model training, inference pipelines, data processing, and deployment workflows.

For information about model training workflows, see [Model Training](#5). For details about inference and embedding generation, see [Inference and Embeddings](#6).

## Testing Infrastructure Overview

Perch implements a multi-layered testing strategy that validates functionality across different components and dependency configurations. The testing infrastructure is designed to ensure reliability in both research and production environments.

### Test Organization Structure

```mermaid
graph TB
    subgraph "Test Directory Structure"
        A[chirp/tests/] --> B["Core functionality tests"]
        C[chirp/train_tests/] --> D["Training workflow tests"]
        E[chirp/inference/tests/] --> F["Inference pipeline tests"]
    end
    
    subgraph "Test Categories"
        G["Unit Tests"] --> H["FeaturesPreprocessOp"]
        G --> I["DatasetPreprocessOp"]
        G --> J["EmbedFn"]
        
        K["Integration Tests"] --> L["Pipeline"]
        K --> M["classifier.train"]
        K --> N["embed_lib.build_run_pipeline"]
        
        O["Model Tests"] --> P["TaxonomyModel"]
        O --> Q["EfficientNet"]
        O --> R["PlaceholderModel"]
    end
    
    subgraph "CI/CD Workflows"
        S["GitHub Actions"] --> T["ci.yml"]
        S --> U["ci_no_jaxtrain.yml"]
        T --> V["Full JAX training tests"]
        U --> W["Inference-only tests"]
    end
    
    A --> G
    C --> K
    E --> O
    T --> B
    T --> D
    T --> F
    U --> B
    U --> F
```

**Test Infrastructure Architecture**

Sources: [.github/workflows/ci.yml:1-39](), [.github/workflows/ci_no_jaxtrain.yml:1-37](), [chirp/inference/tests/embed_test.py:1-15](), [chirp/train_tests/train_test.py:1-15](), [chirp/train_tests/pipeline_test.py:1-15]()

## CI/CD Workflows

The continuous integration system uses GitHub Actions to validate code changes across multiple Python versions and dependency configurations.

### Workflow Configuration

| Workflow | Purpose | Dependencies | Test Scope |
|----------|---------|--------------|------------|
| `ci.yml` | Full testing with JAX training | `--with jaxtrain` | All tests including training |
| `ci_no_jaxtrain.yml` | Inference-only testing | `--without jaxtrain` | Core and inference tests only |

### CI Pipeline Steps

```mermaid
graph TB
    subgraph "CI Pipeline Flow"
        A["Checkout Code"] --> B["Setup Poetry"]
        B --> C["Setup Python 3.10/3.11"]
        C --> D["Install Dependencies"]
        D --> E["Install System Packages"]
        E --> F["Run Test Suites"]
        
        F --> G["unittest discover chirp/tests"]
        F --> H["unittest discover chirp/train_tests"]
        F --> I["unittest discover chirp/inference/tests"]
    end
    
    subgraph "Dependency Variants"
        J["Full JAX Training"] --> K["poetry install --with jaxtrain"]
        L["Inference Only"] --> M["poetry install --without jaxtrain"]
    end
    
    subgraph "System Requirements"
        N["libsndfile1"] --> O["Audio file handling"]
        P["ffmpeg"] --> Q["Media processing"]
    end
    
    D --> J
    D --> L
    E --> N
    E --> P
```

**CI/CD Pipeline Architecture**

Sources: [.github/workflows/ci.yml:19-38](), [.github/workflows/ci_no_jaxtrain.yml:19-36]()

## Core Testing Components

### EmbedTest Class

The `EmbedTest` class provides comprehensive testing for embedding generation and model inference workflows. It validates the core `EmbedFn` functionality that powers large-scale audio processing.

```mermaid
graph TB
    subgraph "EmbedTest Test Coverage"
        A["test_embed_fn"] --> B["EmbedFn configuration"]
        A --> C["Model output validation"]
        A --> D["TensorFlow Example serialization"]
        
        E["test_embed_fn_from_config"] --> F["Config loading"]
        E --> G["embedding_config_v0"]
        E --> H["embedding_config_v1"]
        
        I["test_embed_fn_source_variations"] --> J["SourceInfo handling"]
        I --> K["Window size validation"]
        I --> L["Audio length edge cases"]
        
        M["test_beam_pipeline"] --> N["Apache Beam integration"]
        M --> O["build_run_pipeline"]
        M --> P["Metrics collection"]
    end
    
    subgraph "Model Integration Tests"
        Q["test_logits_output_head"] --> R["LogitsOutputHead"]
        Q --> S["Model save/restore"]
        
        T["test_handcrafted_features"] --> U["HandcraftedFeaturesModel"]
        T --> V["BEANS baseline validation"]
    end
    
    subgraph "Data Processing Tests"
        W["test_tfrecord_multiwriter"] --> X["EmbeddingsTFRecordMultiWriter"]
        W --> Y["Batch processing"]
        
        Z["test_create_source_infos"] --> AA["Source file discovery"]
        Z --> AB["Automatic sharding"]
    end
```

**EmbedTest Component Architecture**

Sources: [chirp/inference/tests/embed_test.py:59-612]()

### Pipeline Testing

The pipeline testing infrastructure validates data preprocessing operations that transform raw audio into model-ready inputs.

```mermaid
graph TB
    subgraph "Pipeline Test Components"
        A["PipelineTest"] --> B["Preprocessing operation validation"]
        
        C["test_mixin"] --> D["MixAudio operation"]
        C --> E["MultiHot encoding"]
        C --> F["Label combination logic"]
        
        G["test_process_example"] --> H["OnlyJaxTypes"]
        G --> I["RandomSlice"]
        G --> J["RandomNormalizeAudio"]
        
        K["test_convert_bird_taxonomy_labels"] --> L["ConvertBirdTaxonomyLabels"]
        K --> M["Namespace mapping"]
        K --> N["Taxonomic label generation"]
    end
    
    subgraph "Audio Processing Tests"
        O["test_melspec"] --> P["MelSpectrogram"]
        O --> Q["Frontend model compatibility"]
        
        R["test_extract_strided_slices"] --> S["ExtractStridedWindows"]
        R --> T["Window overlap handling"]
        R --> U["Padding validation"]
        
        V["test_repeat_padding"] --> W["RepeatPadding"]
        V --> X["Audio duration normalization"]
    end
    
    subgraph "Data Integration Tests"
        Y["test_get_dataset"] --> Z["Dataset construction"]
        Y --> AA["Pipeline application"]
        
        BB["test_AddTensorOp"] --> CC["Dataset merging"]
        BB --> DD["Tensor shape unification"]
    end
```

**Pipeline Testing Architecture**

Sources: [chirp/train_tests/pipeline_test.py:36-638]()

## Training Tests

### TrainTest Class

The `TrainTest` class validates model training workflows, including initialization, single-step training, evaluation, and model export.

```mermaid
graph TB
    subgraph "Training Test Components"
        A["TrainTest"] --> B["Model initialization"]
        A --> C["Training workflow"]
        A --> D["Model export"]
        
        E["test_init"] --> F["baseline config"]
        E --> G["baseline_attention config"]
        E --> H["baseline_mel_conformer config"]
        
        I["test_train_one_step"] --> J["classifier.train"]
        I --> K["ConstantEncoder model"]
        I --> L["Checkpoint validation"]
        
        M["test_eval_one_step"] --> N["classifier.evaluate"]
        M --> O["Evaluation metrics"]
        
        P["test_export_model"] --> Q["export_tf_model"]
        P --> R["SavedModel creation"]
        P --> S["TensorFlow Lite export"]
    end
    
    subgraph "Model Configurations"
        T["_add_const_model_config"] --> U["ConstantEncoder"]
        V["_add_b0_model_config"] --> W["EfficientNet.B0"]
        X["_add_pcen_melspec_frontend"] --> Y["MelSpectrogram + PCEN"]
    end
    
    subgraph "Test Data Pipeline"
        Z["_get_test_config"] --> AA["Pipeline configuration"]
        Z --> BB["ConvertBirdTaxonomyLabels"]
        Z --> CC["MixAudio"]
        Z --> DD["RandomSlice"]
        Z --> EE["RandomNormalizeAudio"]
    end
```

**Training Test Architecture**

Sources: [chirp/train_tests/train_test.py:61-284]()

## Test Execution Patterns

### Parameterized Testing

The test suite uses parameterized testing to validate functionality across different configurations and model types.

```mermaid
graph TB
    subgraph "Parameterized Test Patterns"
        A["@parameterized.parameters"] --> B["Multiple config variations"]
        
        C["EmbedTest.test_embed_fn"] --> D["Output type combinations"]
        C --> E["Tensor dtype variations"]
        C --> F["Model configuration options"]
        
        G["TrainTest.test_init"] --> H["baseline"]
        G --> I["baseline_attention"]
        G --> J["baseline_mel_conformer"]
        
        K["PipelineTest.test_melspec"] --> L["ScalingConfig variants"]
        K --> M["LogScalingConfig"]
        K --> N["No scaling"]
    end
    
    subgraph "Test Data Generation"
        O["fake_dataset.FakeDataset"] --> P["Synthetic audio data"]
        O --> Q["Controlled test environment"]
        
        R["ConstantEncoder"] --> S["Deterministic model outputs"]
        R --> T["Fast test execution"]
        
        U["PlaceholderModel"] --> V["Lightweight inference testing"]
        U --> W["Model interface validation"]
    end
```

**Test Execution Pattern Architecture**

Sources: [chirp/inference/tests/embed_test.py:75-105](), [chirp/train_tests/train_test.py:160-224](), [chirp/train_tests/pipeline_test.py:330-333]()

## Development Best Practices

### Test Configuration Management

Test configurations are designed to be lightweight while maintaining structural compatibility with production configurations.

| Configuration Type | Purpose | Key Modifications |
|-------------------|---------|-------------------|
| `_get_test_config` | Reduced resource usage | `num_train_steps=1`, `window_size_s=1` |
| `_add_const_model_config` | Fast model testing | `ConstantEncoder` with fixed outputs |
| `_add_pcen_melspec_frontend` | Audio processing validation | Minimal feature dimensions |

### Error Handling and Validation

```mermaid
graph TB
    subgraph "Test Validation Patterns"
        A["Assertion Patterns"] --> B["assertIsNotNone"]
        A --> C["assertSequenceEqual"]
        A --> D["assertLen"]
        A --> E["assertSetEqual"]
        
        F["Exception Testing"] --> G["assertRaises(ValueError)"]
        F --> H["Config validation errors"]
        F --> I["Invalid tensor operations"]
        
        J["Numerical Validation"] --> K["np.testing.assert_allclose"]
        J --> L["np.testing.assert_equal"]
        J --> M["Model output consistency"]
    end
    
    subgraph "Mock and Fixture Usage"
        N["tempfile.TemporaryDirectory"] --> O["Isolated test environments"]
        P["mock.MagicMock"] --> Q["Dataset info mocking"]
        R["FakeDataset"] --> S["Controlled test data"]
    end
```

**Test Validation Architecture**

Sources: [chirp/inference/tests/embed_test.py:138-196](), [chirp/train_tests/pipeline_test.py:445-450](), [chirp/train_tests/train_test.py:65-71]()

### Import Testing

The test suite includes explicit import testing to validate that external dependencies are properly configured:

```python
def test_imports(self):
    # Test that imports work in external github environment.
    # This explicitly tests that libraries commonly used in Colab workflows
    # can be imported when Perch is installed without Jax training dependencies.
```

This ensures compatibility across different installation configurations, particularly for users who only need inference capabilities without full training dependencies.

Sources: [chirp/inference/tests/embed_test.py:61-74]()