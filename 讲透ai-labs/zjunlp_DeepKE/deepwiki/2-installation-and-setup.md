<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/DeepKE · page 2 Installation and Setup · fetched 2026-11-19 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/setup_docker.py](docker/setup_docker.py)
- [pretrained/README_CN.md](pretrained/README_CN.md)
- [pretrained/readme.md](pretrained/readme.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [src/deepke/relation_extraction/few_shot/lit_models/base.py](src/deepke/relation_extraction/few_shot/lit_models/base.py)
- [src/deepke/relation_extraction/few_shot/lit_models/transformer.py](src/deepke/relation_extraction/few_shot/lit_models/transformer.py)
- [src/deepke/relation_extraction/standard/tools/__init__.py](src/deepke/relation_extraction/standard/tools/__init__.py)
- [src/deepke/relation_extraction/standard/tools/loss.py](src/deepke/relation_extraction/standard/tools/loss.py)

</details>



This page provides detailed instructions for installing and setting up DeepKE, a comprehensive knowledge extraction toolkit. It covers installation methods, dependencies, configuration of pretrained models, and initial setup steps to prepare the system for use.

For information about the overall architecture and components of DeepKE, see [Architecture](#3).

## 1. System Requirements

Before installing DeepKE, ensure your system meets these requirements:

| Component | Requirement |
|-----------|-------------|
| Python    | 3.8 or higher (recommended) |
| CUDA      | 10.1 or higher (for GPU acceleration) |
| RAM       | 8GB minimum (16GB+ recommended) |
| Disk Space | 5GB minimum (plus space for pretrained models) |

Sources: [setup.py:1-25](), [requirements.txt:1-24]()

## 2. Installation Methods

DeepKE can be installed using different methods based on your preferences and requirements:

```mermaid
flowchart TD
    start["DeepKE Installation"]
    pip["pip Installation"]
    docker["Docker Installation"]
    source["Source Installation"]
    
    start --> pip
    start --> docker
    start --> source
    
    pip --> pip_install["pip install deepke"]
    
    docker --> docker_pull["docker pull zjunlp/deepke"]
    docker --> docker_build["Build Custom Docker Image"]
    
    source --> git_clone["git clone https://github.com/zjunlp/DeepKE.git"]
    source --> setup_run["python setup.py install"]
    
    subgraph "Verification"
        verify["Import Test: import deepke"]
    end
    
    pip_install --> verify
    docker_pull --> verify
    docker_build --> verify
    setup_run --> verify
```

### 2.1 Pip Installation

The simplest way to install DeepKE is via pip:

```bash
pip install deepke
```

This installs the stable version (2.2.7) of DeepKE from PyPI.

Sources: [setup.py:7-25]()

### 2.2 Docker Installation

DeepKE provides Docker support for containerized deployment:

1. Pull the official Docker image:
   ```bash
   docker pull zjunlp/deepke
   ```

2. Or build from the Dockerfile:
   ```bash
   git clone https://github.com/zjunlp/DeepKE.git
   cd DeepKE
   docker build -t deepke -f docker/Dockerfile .
   ```

The Docker image is based on Ubuntu 18.04 and includes all necessary dependencies.

Sources: [docker/Dockerfile:1-35](), [docker/setup_docker.py:1-20]()

### 2.3 Source Installation

For the latest development version or for customization:

1. Clone the repository:
   ```bash
   git clone https://github.com/zjunlp/DeepKE.git
   cd DeepKE
   ```

2. Install the package:
   ```bash
   python setup.py install
   ```

   Or in development mode:
   ```bash
   python setup.py develop
   ```

Sources: [setup.py:1-25](), [docker/setup_docker.py:1-20]()

## 3. Dependencies

DeepKE relies on several libraries and frameworks for its functionality:

```mermaid
graph TD
    deepke["DeepKE Framework"]
    
    subgraph "Core Dependencies"
        torch["torch (≥1.5, ≤1.11)"]
        transformers["transformers (4.26.0)"]
        hydra["hydra-core (1.0.6)"]
    end
    
    subgraph "NLP Processing"
        jieba["jieba (0.42.1)"]
        nltk["nltk (3.8)"]
        crf["pytorch-crf (0.7.2)"]
    end
    
    subgraph "Machine Learning"
        sklearn["scikit-learn (0.24.1)"]
        seqeval["seqeval (1.2.2)"]
    end
    
    subgraph "Visualization & Logging"
        tensorboard["tensorboard (2.4.1)"]
        wandb["wandb (0.12.7)"]
        matplotlib["matplotlib (3.4.1)"]
    end
    
    subgraph "LLM Integration"
        openai["openai (0.28.0)"]
        huggingface["huggingface_hub (0.11.0)"]
    end
    
    deepke --> torch & transformers & hydra
    deepke --> jieba & nltk & crf
    deepke --> sklearn & seqeval
    deepke --> tensorboard & wandb & matplotlib
    deepke --> openai & huggingface
```

### 3.1 Installing Dependencies

All required dependencies are specified in the `requirements.txt` file. To install them:

```bash
pip install -r requirements.txt
```

Key dependencies include:
- **PyTorch**: Deep learning framework (version 1.5-1.11)
- **Transformers**: For pretrained language models
- **Hydra**: Configuration management
- **Jieba/NLTK**: Text processing tools
- **Scikit-learn/Seqeval**: For evaluation metrics
- **Tensorboard/Wandb**: For experiment tracking

Sources: [requirements.txt:1-24]()

## 4. Setting Up Pretrained Models

DeepKE relies on pretrained language models (like BERT) for its knowledge extraction tasks.

### 4.1 Directory Structure

Pretrained models should be placed in the `pretrained/` directory with the following structure:

```
pretrained/
├── bert-base-chinese/
│   ├── config.json
│   ├── pytorch_model.bin
│   └── vocab.txt
└── other-models/
    ├── config.json
    ├── pytorch_model.bin
    └── vocab.txt
```

### 4.2 Recommended Models

For Chinese text processing, DeepKE recommends using Chinese BERT with whole word masking:

- [Chinese BERT-wwm](https://github.com/ymcui/Chinese-BERT-wwm)

For English and other languages, standard pretrained models from Hugging Face can be used.

Sources: [pretrained/readme.md:1-14](), [pretrained/README_CN.md:1-17]()

## 5. Initial Configuration

DeepKE uses Hydra for configuration management, which allows for flexible configuration without modifying code.

```mermaid
flowchart LR
    user["User"]
    hydra["Hydra Configuration System"]
    default["Default Configs"]
    custom["Custom Configs"]
    models["Model Configs"]
    
    subgraph "Entry Points"
        run["run.py"]
        predict["predict.py"]
        finetune["finetune.py"]
    end
    
    user --> run & predict & finetune
    run & predict & finetune --> hydra
    hydra --> default & custom & models
    
    subgraph "Configuration Files"
        config_yaml["config.yaml"]
        train_yaml["train.yaml"]
        model_yaml["model.yaml"]
    end
    
    default --> config_yaml & train_yaml & model_yaml
```

### 5.1 Basic Configuration

To start using DeepKE, you'll typically need to:

1. **Choose your task**: NER, RE, AE, or Triple Extraction
2. **Select your scenario**: Standard, Few-shot, Document-level, or Multimodal
3. **Configure your model**: Select pretrained model and parameters

Configuration is done through YAML files or command-line overrides via Hydra.

### 5.2 Task-Specific Setup

Each knowledge extraction task requires specific setup steps. The main tasks are:

| Task | Module Path | Description |
|------|-------------|-------------|
| Named Entity Recognition | `src/deepke/name_entity_recognition/` | Entity identification and classification |
| Relation Extraction | `src/deepke/relation_extraction/` | Identifying relationships between entities |
| Attribute Extraction | `src/deepke/attribute_extraction/` | Extracting attributes of entities |
| Triple Extraction | `src/deepke/triple_extraction/` | Extracting (subject, predicate, object) triples |

Sources: [src/deepke/relation_extraction/standard/tools/__init__.py:1-7](), [src/deepke/relation_extraction/standard/tools/loss.py:1-106]()

## 6. Verification and Testing

After installation, verify that DeepKE is working correctly:

1. Import the package:
   ```python
   import deepke
   ```

2. Run a simple test:
   ```python
   from deepke.relation_extraction.standard.tools.vocab import Vocab
   vocab = Vocab()
   ```

If no errors occur, the installation is successful.

## 7. Troubleshooting

### 7.1 Common Issues

| Issue | Possible Solution |
|-------|-------------------|
| ImportError | Ensure all dependencies are installed with the correct versions |
| CUDA errors | Check GPU compatibility and CUDA version |
| Memory errors | Reduce batch size or model size in configuration |
| Pretrained model loading errors | Verify model files and directory structure |

### 7.2 Environment Isolation

It's recommended to use virtual environments to avoid dependency conflicts:

```bash
# Using venv
python -m venv deepke_env
source deepke_env/bin/activate  # On Windows: deepke_env\Scripts\activate

# Using conda
conda create -n deepke python=3.8
conda activate deepke
```

Sources: [docker/Dockerfile:14-24]()

## 8. Next Steps

After successful installation and setup, you can:

1. Explore DeepKE's architecture (see [Architecture](#3))
2. Learn about LLM-based Knowledge Extraction (see [LLM-based Knowledge Extraction](#4))
3. Try standard knowledge extraction models (see [Standard Knowledge Extraction Models](#5))

For detailed examples and use cases, refer to the [Examples and Use Cases](#8) page.

---

