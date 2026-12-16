<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/perch · page 2 Getting Started · fetched 2026-11-24 -->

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

