# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [README_CNSCHEMA.md](README_CNSCHEMA.md)
- [README_CNSCHEMA_CN.md](README_CNSCHEMA_CN.md)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/setup_docker.py](docker/setup_docker.py)
- [example/ae/standard/predict.py](example/ae/standard/predict.py)
- [example/ae/standard/run.py](example/ae/standard/run.py)
- [example/llm/InstructKGC/README.md](example/llm/InstructKGC/README.md)
- [example/llm/InstructKGC/README_CN.md](example/llm/InstructKGC/README_CN.md)
- [example/llm/InstructKGC/ft_scripts/fine_qwen2.bash](example/llm/InstructKGC/ft_scripts/fine_qwen2.bash)
- [example/llm/InstructKGC/infer_scripts/infer_qwen2.bash](example/llm/InstructKGC/infer_scripts/infer_qwen2.bash)
- [example/llm/README.md](example/llm/README.md)
- [example/llm/README_CN.md](example/llm/README_CN.md)
- [example/llm/assets/qwen_logo.png](example/llm/assets/qwen_logo.png)
- [example/ner/standard/run_bert.py](example/ner/standard/run_bert.py)
- [example/re/standard/conf/config.yaml](example/re/standard/conf/config.yaml)
- [example/re/standard/conf/train.yaml](example/re/standard/conf/train.yaml)
- [example/re/standard/predict.py](example/re/standard/predict.py)
- [example/re/standard/run.py](example/re/standard/run.py)
- [pics/architectures.png](pics/architectures.png)
- [pics/logo.png](pics/logo.png)
- [pics/logo_cnschema.png](pics/logo_cnschema.png)
- [pics/logo_zju_klab.png](pics/logo_zju_klab.png)
- [pretrained/README_CN.md](pretrained/README_CN.md)
- [pretrained/readme.md](pretrained/readme.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [src/deepke/attribution_extraction/standard/tools/dataset.py](src/deepke/attribution_extraction/standard/tools/dataset.py)
- [src/deepke/attribution_extraction/standard/utils/nnUtils.py](src/deepke/attribution_extraction/standard/utils/nnUtils.py)
- [src/deepke/relation_extraction/few_shot/lit_models/base.py](src/deepke/relation_extraction/few_shot/lit_models/base.py)
- [src/deepke/relation_extraction/few_shot/lit_models/transformer.py](src/deepke/relation_extraction/few_shot/lit_models/transformer.py)
- [src/deepke/relation_extraction/standard/tools/__init__.py](src/deepke/relation_extraction/standard/tools/__init__.py)
- [src/deepke/relation_extraction/standard/tools/dataset.py](src/deepke/relation_extraction/standard/tools/dataset.py)
- [src/deepke/relation_extraction/standard/tools/loss.py](src/deepke/relation_extraction/standard/tools/loss.py)
- [src/deepke/relation_extraction/standard/utils/nnUtils.py](src/deepke/relation_extraction/standard/utils/nnUtils.py)

</details>



DeepKE (Deep Knowledge Extraction) is a comprehensive knowledge extraction framework designed to support knowledge graph construction. It provides modular, extensible components for extracting entities, relations, and attributes from unstructured text. DeepKE supports multiple scenarios including standard (fully supervised), few-shot (low-resource), document-level, and multimodal (text and image) extraction. The framework has recently expanded to integrate Large Language Models (LLMs) through DeepKE-LLM.

This document provides an overview of DeepKE's architecture, main components, and fundamental workflows. For specific task implementations like Named Entity Recognition, Relation Extraction, or Attribute Extraction, see their respective wiki pages.

Sources: [README.md:31-34](), [README_CN.md:31-34]()

## System Architecture

DeepKE follows a modular architecture that separates tasks (what is being extracted), scenarios (how much data is available), and implementation components (data, model, and core functionality).

```mermaid
graph TB
    subgraph "DeepKE System Architecture"
        Core["DeepKE Core"]
        
        subgraph "Knowledge Extraction Tasks"
            NER["Named Entity Recognition (NER)"]
            RE["Relation Extraction (RE)"]
            AE["Attribute Extraction (AE)"]
            EE["Event Extraction (EE)"]
            Triple["Triple Extraction"]
            LLM_KE["LLM-based Extraction"]
        end
        
        subgraph "Extraction Scenarios"
            Standard["Standard (Fully Supervised)"]
            FewShot["Few-Shot (Low-Resource)"]
            Document["Document-Level"]
            Multimodal["Multimodal (Text+Image)"]
        end
        
        subgraph "Implementation Components"
            Data["Data Module
            - Tokenization
            - Preprocessing
            - Loading"]
            
            Model["Model Module
            - Encoders
            - Modules
            - Forwarders"]
            
            CoreFuncs["Core Functions
            - Training
            - Evaluation
            - Prediction"]
        end
        
        Core --> NER & RE & AE & EE & Triple & LLM_KE
        
        NER --> Standard & FewShot & Multimodal
        RE --> Standard & FewShot & Document & Multimodal
        AE --> Standard
        EE --> Standard
        Triple --> Standard
        LLM_KE --> Standard
        
        Standard & FewShot & Document & Multimodal --> Data & Model & CoreFuncs
    end
```

Sources: [README.md:123-126](), [README_CN.md:123-126](), [pics/architectures.png]()

## Data Flow and Processing Pipeline

The complete knowledge extraction workflow in DeepKE follows a typical machine learning pipeline, but with domain-specific components for knowledge extraction:

```mermaid
flowchart LR
    subgraph "Input"
        RawData["Raw Unstructured Text"]
    end
    
    subgraph "Processing Pipeline"
        Preprocess["Data Preprocessing"]
        Training["Model Training"]
        Inference["Model Inference"]
        Models["Trained Models"]
    end
    
    subgraph "Output"
        Entities["Extracted Entities"]
        Relations["Extracted Relations"]
        Attributes["Extracted Attributes"]
        Events["Extracted Events"]
        Triples["Knowledge Triples"]
    end
    
    subgraph "Knowledge Construction"
        KG["Knowledge Graph"]
    end
    
    RawData --> Preprocess
    Preprocess --> Training
    Training --> Models
    Models --> Inference
    RawData --> Inference
    Inference --> Entities & Relations & Attributes & Events & Triples
    Entities & Relations & Attributes & Events & Triples --> KG
```

Sources: [README.md:127-128](), [README_CN.md:127-128]()

## Task-Specific Implementations

DeepKE provides dedicated implementations for different knowledge extraction tasks:

| Task | Description | Scenarios | Entry Points |
|------|-------------|-----------|--------------|
| Named Entity Recognition (NER) | Identifies and classifies named entities in text | Standard, Few-shot, Multimodal | `example/ner/standard`, `example/ner/few-shot`, `example/ner/multimodal` |
| Relation Extraction (RE) | Extracts semantic relations between entities | Standard, Few-shot, Document-level, Multimodal | `example/re/standard`, `example/re/few-shot`, `example/re/document`, `example/re/multimodal` |
| Attribute Extraction (AE) | Extracts attributes of entities | Standard | `example/ae/standard` |
| Event Extraction (EE) | Extracts events, triggers, and arguments | Standard | `example/ee/standard` |
| Triple Extraction | Joint extraction of entity and relation triples | Multiple approaches (PRGC, ASP, PURE, etc.) | `example/triple/PRGC`, `example/triple/ASP`, etc. |
| LLM-based Extraction | Uses large language models for knowledge extraction | Various approaches | `example/llm` |

Sources: [README.md:266-281](), [README.md:347-363](), [README.md:478-484](), [README.md:519-520](), [README_CN.md:266-281](), [README_CN.md:347-363](), [README_CN.md:478-484](), [README_CN.md:519-520]()

## Model Architectures

DeepKE supports various model architectures for different knowledge extraction tasks:

```mermaid
graph TB
    subgraph "Model Architectures in DeepKE"
        subgraph "Traditional Models"
            BiLSTM["BiLSTM-CRF"]
            CNN["CNN/PCNN"]
            RNN["RNN"]
            GCN["Graph Convolutional Network"]
            W2NER["W2NER (AAAI'22)"]
        end
        
        subgraph "Pretrained Language Models"
            BERT["BERT/RoBERTa"]
            BART["BART/mBART"]
            MT5["MT5"]
        end
        
        subgraph "Large Language Models"
            LLaMA["LLaMA Series"]
            ChatGLM["ChatGLM"]
            MOSS["MOSS"]
            Baichuan["Baichuan"]
            GPT["GPT Series"]
            Qwen["Qwen"]
            OneKE["OneKE"]
        end
        
        subgraph "Integration Methods"
            FullFineTuning["Full Fine-tuning"]
            FewShot["Few-shot Learning"]
            PromptTuning["Prompt Tuning"]
            ICL["In-Context Learning"]
            LoRA["LoRA Fine-tuning"]
            PTuning["P-Tuning"]
        end
        
        Traditional --> FullFineTuning
        Pretrained --> FullFineTuning & FewShot & PromptTuning
        LLMs --> ICL & LoRA & PTuning
    end
```

Sources: [README.md:34-37](), [README_CN.md:34-37](), [example/llm/README.md:34-35](), [example/llm/README_CN.md:34-35]()

## DeepKE-LLM: LLM-based Knowledge Extraction

DeepKE-LLM is an extension of DeepKE that leverages Large Language Models for knowledge extraction tasks. It provides methods for both in-context learning and fine-tuning approaches:

```mermaid
flowchart TB
    subgraph "DeepKE-LLM Pipeline"
        Input["Input Text"] --> Instruction["Create Instruction"]
        Instruction --> Schema["Add Schema Definition"]
        Schema --> Examples["Add Few-shot Examples"]
        Examples --> LLM["Large Language Model"]
        LLM --> Parsing["Parse Response"]
        Parsing --> Knowledge["Structured Knowledge"]
    end
    
    subgraph "Training Methods"
        ICL["In-Context Learning"]
        LoRA["LoRA Fine-tuning"]
        PTuning["P-Tuning"]
        FullFT["Full Fine-tuning"]
    end
    
    subgraph "Supported LLMs"
        LLaMA2["LLaMA Series"]
        ChatGLM2["ChatGLM"]
        MOSS2["MOSS"]
        Baichuan2["Baichuan"]
        Qwen2["Qwen"]
        GPT2["GPT Series"]
        OneKE2["OneKE"]
    end
    
    Training --> LLM
    LLaMA2 & ChatGLM2 & MOSS2 & Baichuan2 & Qwen2 & GPT2 & OneKE2 --> LLM
    ICL & LoRA & PTuning & FullFT --> Training
```

Sources: [example/llm/README.md:28-29](), [example/llm/README.md:62-75](), [example/llm/README_CN.md:28-29](), [example/llm/README_CN.md:62-75]()

## System Components and Integration

The core system components of DeepKE are organized by task and scenario, with a consistent structure across different implementations:

```mermaid
graph TB
    subgraph "DeepKE File Structure"
        Root["DeepKE/"]
        
        Example["example/"]
        Src["src/"]
        
        NERDir["ner/"]
        REDir["re/"]
        AEDir["ae/"]
        EEDir["ee/"]
        LLMDir["llm/"]
        TripleDir["triple/"]
        
        Standard["standard/"]
        FewShot["few-shot/"]
        Document["document/"]
        Multimodal["multimodal/"]
        
        Run["run.py"]
        Predict["predict.py"]
        Config["conf/"]
        Data["data/"]
        
        SrcDeepKE["deepke/"]
        TaskImpl["task_implementations/"]
    end
    
    Root --> Example & Src
    Example --> NERDir & REDir & AEDir & EEDir & LLMDir & TripleDir
    NERDir --> Standard & FewShot & Multimodal
    REDir --> Standard & FewShot & Document & Multimodal
    AEDir --> Standard
    EEDir --> Standard
    
    Standard --> Run & Predict & Config & Data
    FewShot --> Run & Predict & Config & Data
    Document --> Run & Predict & Config & Data
    Multimodal --> Run & Predict & Config & Data
    
    Src --> SrcDeepKE
    SrcDeepKE --> TaskImpl
```

Sources: [README.md:154-173](), [README.md:364-384](), [README.md:485-496](), [README_CN.md:154-173](), [README_CN.md:364-384](), [README_CN.md:485-496]()

## Entry Points and Workflow

DeepKE uses consistent entry points across different tasks and scenarios:

1. **Training**: Use `run.py` to train models with configurations specified in the `conf` folder.
   ```bash
   cd DeepKE/example/<task>/<scenario>
   python run.py
   ```

2. **Prediction**: Use `predict.py` for making predictions with trained models.
   ```bash
   cd DeepKE/example/<task>/<scenario>
   python predict.py
   ```

3. **Configuration**: Configurations are managed through YAML files in the `conf` directory using Hydra.

4. **LLM-based approaches**: Use specialized scripts in the `example/llm` directory.

Sources: [README.md:183-211](), [README.md:383-399](), [README.md:500-512](), [README_CN.md:183-211](), [README_CN.md:383-399](), [README_CN.md:500-512]()

## Installation and Setup

DeepKE can be installed through multiple methods:

1. **Manual environment setup**:
   ```bash
   git clone --depth 1 https://github.com/zjunlp/DeepKE.git
   conda create -n deepke python=3.8
   conda activate deepke
   pip install -r requirements.txt
   python setup.py install
   python setup.py develop
   ```

2. **Docker-based setup**:
   ```bash
   docker pull zjunlp/deepke:latest
   docker run -it zjunlp/deepke:latest /bin/bash
   ```

3. **PyPI installation** (not recommended due to potential package conflicts):
   ```bash
   pip install deepke
   ```

For DeepKE-LLM, a separate environment is required:
```bash
conda create -n deepke-llm python=3.9
conda activate deepke-llm
cd example/llm
pip install -r requirements.txt
```

Sources: [README.md:149-171](), [README.md:218-232](), [README.md:134-143](), [README_CN.md:149-171](), [README_CN.md:218-232](), [README_CN.md:134-143]()

## Data Format and Processing

DeepKE supports different data formats for different tasks:

1. **Named Entity Recognition (NER)**: Text files with entity annotations.
2. **Relation Extraction (RE)**: CSV files with sentence, relation, head, and tail entities.
3. **Attribute Extraction (AE)**: CSV files with sentence, attribute, entity, and value.
4. **Event Extraction (EE)**: TSV files with sentence, event type, trigger, role, and argument.

For LLM-based approaches, the data is formatted as JSON with instruction, schema, and input text.

Each task implementation includes data preprocessing components that handle tokenization, feature extraction, and data loading.

Sources: [README.md:272-278](), [README.md:364-370](), [README.md:465-471](), [README.md:520-571](), [README_CN.md:272-278](), [README_CN.md:364-370](), [README_CN.md:465-471](), [README_CN.md:520-571](), [example/llm/README.md:62-96](), [example/llm/README_CN.md:62-96]()

## Supported Model Implementations

DeepKE implements various model architectures for different knowledge extraction tasks:

| Task | Supported Models | Configuration |
|------|-----------------|---------------|
| NER | BiLSTM-CRF, BERT, RoBERTa, W2NER | Set in `conf/model.yaml` |
| RE | CNN, RNN, Transformer, GCN, Capsule, BERT, RoBERTa | Set in `conf/config.yaml` as `model_name` |
| AE | CNN, RNN, Transformer, GCN, Capsule, BERT, RoBERTa | Set in `conf/config.yaml` as `model_name` |
| EE | Various task-specific architectures | Set in task-specific configuration files |
| LLM-based | LLaMA, Alpaca, Vicuna, ZhiXi, ChatGLM, MOSS, Baichuan, Qwen, GPT series | Set in LLM-specific configuration files |

Sources: [example/re/standard/run.py:35-42](), [example/ae/standard/run.py:35-42](), [example/ner/standard/run_bert.py:118](), [example/llm/README.md:257-258](), [example/llm/README_CN.md:257-258]()

## Special Features

DeepKE includes several special features and extensions:

1. **DeepKE-cnSchema**: A pre-trained version that supports knowledge extraction based on the Chinese cnSchema, allowing out-of-the-box extraction of 28 entity types and 50 relation types.

2. **DeepKE-LLM**: Integration with large language models for knowledge extraction using both in-context learning and fine-tuning approaches.

3. **OneKE**: A specialized LLM for knowledge extraction based on Chinese-Alpaca-2-13B.

4. **Multi-scenario support**: Implementations for standard, few-shot, document-level, and multimodal scenarios.

5. **Comprehensive task coverage**: Support for entity, relation, attribute, and event extraction.

Sources: [README.md:34-35](), [README.md:90](), [README_CN.md:34-35](), [README_CN.md:90](), [README_CNSCHEMA.md:30-31](), [README_CNSCHEMA_CN.md:30-31](), [example/llm/README.md:27-28](), [example/llm/README_CN.md:27-28]()

This overview provides a high-level understanding of the DeepKE framework. For detailed information about specific tasks and scenarios, please refer to the respective wiki pages.

---

# Page: Installation and Setup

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

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [README_CNSCHEMA.md](README_CNSCHEMA.md)
- [README_CNSCHEMA_CN.md](README_CNSCHEMA_CN.md)
- [example/ae/standard/predict.py](example/ae/standard/predict.py)
- [example/ae/standard/run.py](example/ae/standard/run.py)
- [example/llm/InstructKGC/README.md](example/llm/InstructKGC/README.md)
- [example/llm/InstructKGC/README_CN.md](example/llm/InstructKGC/README_CN.md)
- [example/llm/InstructKGC/ft_scripts/fine_qwen2.bash](example/llm/InstructKGC/ft_scripts/fine_qwen2.bash)
- [example/llm/InstructKGC/infer_scripts/infer_qwen2.bash](example/llm/InstructKGC/infer_scripts/infer_qwen2.bash)
- [example/llm/README.md](example/llm/README.md)
- [example/llm/README_CN.md](example/llm/README_CN.md)
- [example/llm/assets/qwen_logo.png](example/llm/assets/qwen_logo.png)
- [example/ner/standard/run_bert.py](example/ner/standard/run_bert.py)
- [example/re/standard/conf/config.yaml](example/re/standard/conf/config.yaml)
- [example/re/standard/conf/train.yaml](example/re/standard/conf/train.yaml)
- [example/re/standard/predict.py](example/re/standard/predict.py)
- [example/re/standard/run.py](example/re/standard/run.py)
- [pics/architectures.png](pics/architectures.png)
- [pics/logo.png](pics/logo.png)
- [pics/logo_cnschema.png](pics/logo_cnschema.png)
- [pics/logo_zju_klab.png](pics/logo_zju_klab.png)
- [src/deepke/attribution_extraction/standard/tools/dataset.py](src/deepke/attribution_extraction/standard/tools/dataset.py)
- [src/deepke/attribution_extraction/standard/utils/nnUtils.py](src/deepke/attribution_extraction/standard/utils/nnUtils.py)
- [src/deepke/relation_extraction/standard/tools/dataset.py](src/deepke/relation_extraction/standard/tools/dataset.py)
- [src/deepke/relation_extraction/standard/utils/nnUtils.py](src/deepke/relation_extraction/standard/utils/nnUtils.py)

</details>



This document describes the overall architecture of DeepKE (Deep Knowledge Extraction), a comprehensive framework for knowledge extraction and knowledge graph construction. DeepKE provides a unified architecture for various knowledge extraction tasks including named entity recognition (NER), relation extraction (RE), attribute extraction (AE), and event extraction (EE). For specific task functionalities, see [Named Entity Recognition](#5.1), [Relation Extraction](#5.2), and [Attribute Extraction](#5.3).

## High-Level Architecture Overview

DeepKE implements a modular and extensible architecture that supports multiple knowledge extraction tasks across different scenarios, from standard supervised learning to few-shot learning, document-level processing, and multimodal extraction. Recently, large language model (LLM) capabilities have been integrated through DeepKE-LLM.

```mermaid
graph TB
    subgraph "DeepKE Framework"
        Core["Core Framework"]
        
        subgraph "Task Modules"
            NER["Named Entity Recognition"]
            RE["Relation Extraction"]
            AE["Attribute Extraction"]
            EE["Event Extraction"]
            Triple["Triple Extraction"]
            LLM_KE["LLM-based Knowledge Extraction"]
        end
        
        subgraph "Scenarios"
            Standard["Standard (Supervised)"]
            FewShot["Few-Shot"]
            Document["Document-level"]
            Multimodal["Multimodal"]
        end
        
        Core --> NER & RE & AE & EE & Triple & LLM_KE
        NER & RE & AE --> Standard & FewShot & Multimodal
        RE --> Document
        EE --> Standard
    end
```

Sources: [README.md:116-124](), [pics/architectures.png]()

## Key Components and Layers

DeepKE follows a three-tier architecture for each task and scenario, providing consistent interfaces and abstractions:

```mermaid
graph TB
    subgraph "DeepKE Component Architecture"
        subgraph "Data Layer"
            Tokenizer["Tokenizer"]
            Preprocessor["Preprocessor"]
            Loader["Data Loader"]
        end
        
        subgraph "Model Layer"
            Module["Module"]
            Encoder["Encoder"]
            Forwarder["Forwarder"]
        end
        
        subgraph "Core Layer"
            Training["Training"]
            Evaluation["Evaluation"]
            Prediction["Prediction"]
        end
        
        Data_Input[("Input Data")] --> Tokenizer --> Preprocessor --> Loader
        Loader --> Module --> Encoder --> Forwarder
        Forwarder --> Training & Evaluation & Prediction
        Training & Evaluation & Prediction --> Output[("Extraction Results")]
    end
```

Sources: [README.md:123-126](), [pics/architectures.png]()

### Data Layer

The data layer is responsible for preprocessing input text data and preparing it for model consumption:

- **Tokenizer**: Processes raw text into tokens, with support for different tokenization strategies depending on the language and model
- **Preprocessor**: Converts tokenized data into features suitable for model input, such as adding position encodings, entity markers, or converting tokens to IDs
- **Loader**: Loads data from files and creates appropriate dataset objects for training, validation, and testing

Sources: [src/deepke/relation_extraction/standard/tools/dataset.py](), [example/re/standard/conf/config.yaml]()

### Model Layer

The model layer contains the neural network models used for knowledge extraction:

- **Module**: Defines the core model architecture (CNN, RNN, Transformer, etc.)
- **Encoder**: Encodes input features into vector representations
- **Forwarder**: Implements the forward pass through the network

DeepKE supports a wide range of model architectures:

```mermaid
graph TB
    subgraph "Model Architectures"
        subgraph "Traditional Models"
            LSTM["BiLSTM-CRF"]
            CNN["CNN/PCNN"]
            RNN["RNN"]
            Capsule["Capsule Network"]
            GCN["Graph Convolutional Network"]
            W2NER["W2NER (AAAI'22)"]
        end
        
        subgraph "Pre-trained Language Models"
            BERT["BERT/RoBERTa"]
            BART["BART/mBART"]
            MT5["MT5"]
        end
        
        subgraph "Large Language Models"
            LLaMA["LLaMA Series"]
            ChatGLM["ChatGLM"]
            MOSS["MOSS"]
            Baichuan["Baichuan"]
            GPT["GPT Series"]
            Qwen["Qwen"]
            Zhixi["Zhixi (KnowLM)"]
        end
    end
```

Sources: [example/re/standard/run.py:34-42](), [example/ae/standard/run.py:35-42](), [README.md:33-36](), [example/llm/README.md:36-58]()

### Core Layer

The core layer handles model training, evaluation, and prediction:

- **Training**: Implements the training loop, loss calculation, and optimization
- **Evaluation**: Evaluates model performance on validation data
- **Prediction**: Uses trained models to make predictions on new data

Sources: [example/re/standard/run.py](), [example/ner/standard/run_bert.py](), [example/ae/standard/run.py]()

## Configuration System

DeepKE uses Hydra for configuration management, allowing for flexible and modular configuration of different components:

```mermaid
graph LR
    subgraph "Configuration System"
        MainConfig["config.yaml"] --> PreprocessConfig["preprocess.yaml"]
        MainConfig --> TrainConfig["train.yaml"] 
        MainConfig --> EmbeddingConfig["embedding.yaml"]
        MainConfig --> ModelConfig["model/*.yaml"]
        MainConfig --> PredictConfig["predict.yaml"]
    end
```

The configuration system enables:
- Separation of concerns (data processing, training, model architecture)
- Easy parameter tuning without code changes
- Composition of different configurations for different experiments

Sources: [example/re/standard/conf/config.yaml](), [example/re/standard/conf/train.yaml]()

## Workflow and Data Flow

The overall workflow in DeepKE follows a standard machine learning pipeline:

```mermaid
sequenceDiagram
    participant User
    participant RunScript as "run.py"
    participant Config as "Configuration System"
    participant DataModule as "Data Module"
    participant ModelModule as "Model Module"
    participant TrainingModule as "Training Module"
    participant Evaluator as "Evaluator"
    
    User->>RunScript: Execute with parameters
    RunScript->>Config: Load configuration
    RunScript->>DataModule: Preprocess data
    DataModule->>DataModule: Tokenize
    DataModule->>DataModule: Create features
    DataModule->>ModelModule: Feed data
    RunScript->>ModelModule: Initialize model
    ModelModule->>TrainingModule: Train model
    TrainingModule->>Evaluator: Evaluate on validation
    Evaluator->>TrainingModule: Return metrics
    TrainingModule->>User: Return trained model
```

For prediction, a separate workflow is used:

```mermaid
sequenceDiagram
    participant User
    participant PredictScript as "predict.py"
    participant Config as "Configuration System"
    participant DataModule as "Data Module"
    participant ModelModule as "Model Module"
    participant OutputProcessor as "Output Processor"
    
    User->>PredictScript: Submit input text
    PredictScript->>Config: Load configuration
    PredictScript->>ModelModule: Load trained model
    PredictScript->>DataModule: Preprocess input
    DataModule->>ModelModule: Feed processed input
    ModelModule->>OutputProcessor: Generate predictions
    OutputProcessor->>User: Return structured output
```

Sources: [example/re/standard/run.py](), [example/re/standard/predict.py](), [example/ae/standard/predict.py]()

## Task-Specific Architectures

DeepKE implements specialized architectures for each knowledge extraction task, sharing the core framework but with task-specific components.

### Named Entity Recognition (NER)

The NER module identifies and classifies named entities in text:

```mermaid
graph TB
    subgraph "NER Architecture"
        NER_Input["Input Text"] --> Tokenization
        Tokenization --> FeatureExtraction["Feature Extraction"]
        FeatureExtraction --> Encoder["BERT/BiLSTM Encoder"]
        Encoder --> TokenClassifier["Token Classification Layer"]
        TokenClassifier --> CRF["Conditional Random Field (optional)"]
        CRF --> EntityExtraction["Entity Extraction"]
        EntityExtraction --> NER_Output["Extracted Entities"]
    end
```

Key implementations:
- Standard NER using BERT, RoBERTa, or BiLSTM-CRF models
- Few-shot NER with prototype learning
- Multimodal NER incorporating visual information

Sources: [example/ner/standard/run_bert.py]()

### Relation Extraction (RE)

The RE module identifies relationships between entities:

```mermaid
graph TB
    subgraph "RE Architecture"
        RE_Input["Input Text + Entity Pairs"] --> Tokenization
        Tokenization --> EntityMarking["Entity Marking"]
        EntityMarking --> PositionEncoding["Position Encoding"]
        PositionEncoding --> Encoder["Text Encoder (PCNN/BiLSTM/Transformer)"]
        Encoder --> RelationClassifier["Relation Classifier"]
        RelationClassifier --> RE_Output["Extracted Relations"]
    end
```

Key implementations:
- Standard RE with various neural architectures
- Few-shot RE with prompt learning (KnowPrompt)
- Document-level RE for capturing long-range dependencies
- Multimodal RE incorporating visual information

Sources: [example/re/standard/run.py:34-42](), [example/re/standard/predict.py:95-103]()

### Attribute Extraction (AE)

The AE module extracts attributes associated with entities:

```mermaid
graph TB
    subgraph "AE Architecture"
        AE_Input["Input Text + Entity"] --> Tokenization
        Tokenization --> EntityHighlighting["Entity Highlighting"]
        EntityHighlighting --> Encoder["Text Encoder"]
        Encoder --> AttributeClassifier["Attribute Classifier"]
        AttributeClassifier --> ValueExtractor["Value Extractor"]
        ValueExtractor --> AE_Output["Extracted Attributes"]
    end
```

Sources: [example/ae/standard/run.py:35-42](), [example/ae/standard/predict.py]()

## LLM Integration (DeepKE-LLM)

DeepKE-LLM integrates large language models for knowledge extraction tasks, using techniques like in-context learning, LoRA fine-tuning, and P-tuning:

```mermaid
graph TB
    subgraph "DeepKE-LLM Architecture"
        LLM_Input["Input Text"] --> InstructionCreation["Create Instruction"]
        InstructionCreation --> SchemaAddition["Add Schema"]
        SchemaAddition --> ExampleAddition["Add Examples (optional)"]
        ExampleAddition --> LLMProcessing["Large Language Model"]
        LLMProcessing --> ResponseParsing["Parse Response"]
        ResponseParsing --> StructuredOutput["Structured Knowledge"]
        
        subgraph "LLM Techniques"
            ICL["In-Context Learning"]
            LoRA["LoRA Fine-tuning"]
            PTuning["P-Tuning"]
            FullFineTuning["Full Fine-tuning"]
        end
        
        LLMProcessing --- LLM_Techniques
        ICL & LoRA & PTuning & FullFineTuning --- LLM_Techniques
    end
```

DeepKE-LLM supports several large language models:
- LLaMA series
- ChatGLM
- MOSS
- Baichuan
- GPT series
- Qwen
- OneKE (specialized model for knowledge extraction)

Sources: [example/llm/README.md:36-58](), [example/llm/README.md:62-73](), [example/llm/InstructKGC/README.md:52-71]()

## Entry Points and User Interface

DeepKE provides several entry points for different operations:

```mermaid
graph TB
    subgraph "Entry Points"
        Run["run.py"] --> Training["Model Training"]
        Predict["predict.py"] --> Prediction["Model Prediction"]
        Convert["convert_func.py"] --> DataConversion["Data Format Conversion"]
    end
    
    Training --> TrainedModel["Trained Model"]
    TrainedModel --> Prediction
    DataConversion --> Training
    DataConversion --> Prediction
```

Sources: [example/re/standard/run.py](), [example/re/standard/predict.py](), [example/ae/standard/predict.py](), [example/llm/InstructKGC/README.md:180-201]()

## Implementation Details

DeepKE is implemented in Python using PyTorch as the deep learning framework. It uses Hugging Face's Transformers library for pre-trained language models and Hydra for configuration management. For LLM-based extraction, it leverages frameworks like LoRA and P-Tuning for efficient fine-tuning.

```mermaid
graph TB
    subgraph "Implementation Stack"
        Python["Python"] --> PyTorch["PyTorch"]
        PyTorch --> Transformers["Hugging Face Transformers"]
        PyTorch --> NLP_Libraries["NLP Libraries (seqeval, nltk)"]
        Python --> Hydra["Hydra (Configuration)"]
        Python --> Wandb["Weights & Biases (Monitoring)"]
        PyTorch --> LoRA["LoRA (LLM Fine-tuning)"]
        PyTorch --> PTuning["P-Tuning (LLM Fine-tuning)"]
    end
```

Key implementation notes:
- Modular design allows for easy extension to new tasks and models
- Consistent interfaces across different tasks and scenarios
- Support for multiple languages, with special focus on Chinese and English
- Integration with modern monitoring tools like Weights & Biases
- Comprehensive configuration system for easy experimentation

Sources: [example/re/standard/run.py](), [example/ner/standard/run_bert.py](), [example/ae/standard/run.py](), [README.md:227-263]()

## Summary

DeepKE provides a comprehensive framework for knowledge extraction with a modular, extensible architecture. Its key strengths include:

1. **Unified Architecture**: Consistent design across different tasks and scenarios
2. **Multiple Task Support**: NER, RE, AE, and more in a single framework
3. **Scenario Flexibility**: Standard, few-shot, document-level, and multimodal extraction
4. **Model Diversity**: From traditional models to pre-trained language models to LLMs
5. **Configuration System**: Flexible parameter tuning and experiment management
6. **LLM Integration**: Cutting-edge capabilities through DeepKE-LLM

This architecture enables DeepKE to serve as a versatile toolkit for knowledge extraction across different domains, languages, and resource constraints.

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [README_CNSCHEMA.md](README_CNSCHEMA.md)
- [README_CNSCHEMA_CN.md](README_CNSCHEMA_CN.md)
- [example/ae/standard/predict.py](example/ae/standard/predict.py)
- [example/ae/standard/run.py](example/ae/standard/run.py)
- [example/llm/InstructKGC/README.md](example/llm/InstructKGC/README.md)
- [example/llm/InstructKGC/README_CN.md](example/llm/InstructKGC/README_CN.md)
- [example/llm/InstructKGC/ft_scripts/fine_qwen2.bash](example/llm/InstructKGC/ft_scripts/fine_qwen2.bash)
- [example/llm/InstructKGC/infer_scripts/infer_qwen2.bash](example/llm/InstructKGC/infer_scripts/infer_qwen2.bash)
- [example/llm/README.md](example/llm/README.md)
- [example/llm/README_CN.md](example/llm/README_CN.md)
- [example/llm/assets/qwen_logo.png](example/llm/assets/qwen_logo.png)
- [example/ner/standard/run_bert.py](example/ner/standard/run_bert.py)
- [example/re/standard/conf/config.yaml](example/re/standard/conf/config.yaml)
- [example/re/standard/conf/train.yaml](example/re/standard/conf/train.yaml)
- [example/re/standard/predict.py](example/re/standard/predict.py)
- [example/re/standard/run.py](example/re/standard/run.py)
- [pics/architectures.png](pics/architectures.png)
- [pics/logo.png](pics/logo.png)
- [pics/logo_cnschema.png](pics/logo_cnschema.png)
- [pics/logo_zju_klab.png](pics/logo_zju_klab.png)
- [src/deepke/attribution_extraction/standard/tools/dataset.py](src/deepke/attribution_extraction/standard/tools/dataset.py)
- [src/deepke/attribution_extraction/standard/utils/nnUtils.py](src/deepke/attribution_extraction/standard/utils/nnUtils.py)
- [src/deepke/relation_extraction/standard/tools/dataset.py](src/deepke/relation_extraction/standard/tools/dataset.py)
- [src/deepke/relation_extraction/standard/utils/nnUtils.py](src/deepke/relation_extraction/standard/utils/nnUtils.py)

</details>



This document details the core architecture and components of DeepKE (Deep Knowledge Extraction), a comprehensive framework for extracting structured knowledge from unstructured text. The focus here is on the fundamental building blocks that enable DeepKE's capabilities across various knowledge extraction tasks.

For task-specific implementations, see [LLM-based Knowledge Extraction](#4) and [Standard Knowledge Extraction Models](#5).

## Architectural Overview

DeepKE follows a modular architecture with a unified design pattern across all supported knowledge extraction tasks. This architecture allows for flexibility while maintaining consistency in the codebase.

```mermaid
flowchart TB
    subgraph "DeepKE Core Architecture"
        direction TB
        subgraph "Data Components" 
            Tokenizer["Tokenizer"] --> Preprocessor["Preprocessor"]
            Preprocessor --> Loader["DataLoader"]
        end
        
        subgraph "Model Components"
            Module["Module"] --> Encoder["Encoder"]
            Encoder --> Forwarder["Forwarder"]
        end
        
        subgraph "Core Components"
            Training["Training"] --> Evaluation["Evaluation"]
            Evaluation --> Prediction["Prediction"]
        end
        
        Data["Input Data"] --> Tokenizer
        Loader --> Module
        Forwarder --> Training
        Prediction --> Output["Knowledge Output"]
    end
```

Sources: [README.md:123-126](). [README_CN.md:123-126]()

The architecture is divided into three main component groups:

1. **Data Components**: Handle data processing and preparation
2. **Model Components**: Implement the neural network architectures
3. **Core Components**: Manage the training, evaluation, and prediction workflows

## Component Hierarchy

DeepKE is organized as a hierarchical framework that supports multiple tasks, scenarios, and models:

```mermaid
flowchart TD
    DeepKE["DeepKE Framework"] --> Tasks["Knowledge Extraction Tasks"]
    Tasks --> NER["Named Entity Recognition"]
    Tasks --> RE["Relation Extraction"] 
    Tasks --> AE["Attribute Extraction"]
    Tasks --> EE["Event Extraction"]
    Tasks --> TE["Triple Extraction"]
    
    NER --> NER_Scenarios["Scenarios"]
    RE --> RE_Scenarios["Scenarios"]
    AE --> AE_Scenarios["Scenarios"] 
    
    subgraph "Implementation Scenarios"
        NER_Scenarios --> NER_Standard["Standard"]
        NER_Scenarios --> NER_FewShot["Few-Shot"]
        NER_Scenarios --> NER_Multimodal["Multimodal"]
        
        RE_Scenarios --> RE_Standard["Standard"]
        RE_Scenarios --> RE_FewShot["Few-Shot"]
        RE_Scenarios --> RE_Document["Document-level"]
        RE_Scenarios --> RE_Multimodal["Multimodal"]
        
        AE_Scenarios --> AE_Standard["Standard"]
    end
    
    subgraph "Model Architectures"
        Models["Available Models"] --> CNN["CNN/PCNN"]
        Models --> RNN["BiLSTM/RNN"]
        Models --> Transformer["Transformer"]
        Models --> GCN["GCN"]
        Models --> Capsule["Capsule"]
        Models --> LM["Language Models"]
    end
    
    NER_Standard --> Models
    RE_Standard --> Models
    AE_Standard --> Models
```

Sources: [README.md:116-126](). [README_CN.md:116-126]()

Each task can be implemented in different scenarios (standard supervised learning, few-shot learning, document-level, multimodal), which can utilize various model architectures.

## Data Components

The data components are responsible for transforming raw textual data into formats suitable for model training and inference.

### Tokenizer

The tokenizer converts raw text into tokens. DeepKE supports multiple tokenization approaches:

- Character-based tokenization
- Word-based tokenization (with options for Chinese word segmentation)
- Subword tokenization (when using pre-trained language models)

### Preprocessor

The preprocessor handles task-specific data transformations:

```mermaid
flowchart TB
    subgraph "Preprocessor Components"
        direction LR
        Raw["Raw Data"] --> Serializer["Serializer"]
        Serializer --> TokenIndexer["Token Indexer"]
        TokenIndexer --> PosAdder["Position Feature Adder"]
        PosAdder --> TaskProcessor["Task-Specific Processor"]
        TaskProcessor --> Processed["Processed Data"]
    end
```

Main preprocessing functions include:

- Sentence serialization: Converting sentences to token sequences
- Entity/relation marking: Identifying entity positions and relations
- Position encoding: Adding positional information for relation extraction
- Label encoding: Converting labels to numerical indices

Sources: [example/re/standard/predict.py:17-42](). [example/ae/standard/predict.py:20-41](). [src/deepke/relation_extraction/standard/tools/dataset.py:8-17]()

### Loader

The data loader is responsible for batching processed examples and feeding them to the model:

- Implements `CustomDataset` extending PyTorch's `Dataset` class
- Provides collation functions to handle variable-length sequences
- Supports batch sampling strategies (random for training, sequential for evaluation)

Sources: [example/re/standard/run.py:14-15](). [example/ae/standard/run.py:15]()

## Model Components

The model components implement the neural network architectures for various knowledge extraction tasks.

### Module

This component defines the overall model architecture for a specific task:

```mermaid
flowchart TB
    subgraph "Model Modules"
        direction LR
        
        subgraph "NER Models"
            BERT_NER["BertForTokenClassification"]
            BiLSTM_CRF["BiLSTM-CRF"]
            W2NER["W2NER"]
        end
        
        subgraph "RE Models"
            PCNN["PCNN"]
            BiLSTM["BiLSTM"]
            Transformer["Transformer"]
            GCN["GCN"]
            Capsule["Capsule"]
            LM_RE["LM (BERT/RoBERTa)"]
        end
        
        subgraph "AE Models"
            PCNN_AE["PCNN"]
            BiLSTM_AE["BiLSTM"]
            Transformer_AE["Transformer"]
            GCN_AE["GCN"]
            Capsule_AE["Capsule"]
            LM_AE["LM (BERT/RoBERTa)"]
        end
    end
```

Sources: [example/ner/standard/run_bert.py:21-62](). [example/re/standard/run.py:35-41](). [example/ae/standard/run.py:35-41]()

### Encoder

The encoder processes the input tokens to create contextualized representations:

- Word embeddings (pre-trained or trained from scratch)
- Position embeddings (for relation extraction)
- Neural encoders (CNN, RNN, Transformer, GCN)

### Forwarder

The forwarder implements the task-specific prediction logic:

- For NER: Sequence labeling with CRF layer
- For RE: Classification over entity pairs
- For AE: Extraction of entity attributes and their values

## Core Components

The core components handle the training, evaluation, and prediction workflows.

### Training

The training component implements the training loop:

```mermaid
flowchart LR
    subgraph "Training Workflow"
        direction TB
        Data["Training Data"] --> Model["Model"]
        Model --> Loss["Loss Calculation"]
        Loss --> Optimizer["Optimizer Update"]
        Optimizer --> Model
        Model --> Evaluation["Periodic Evaluation"]
        Evaluation -- "Early Stopping" --> Model
    end
```

Key features:
- Support for various optimizers (AdamW is commonly used)
- Learning rate scheduling
- Gradient clipping
- Early stopping based on validation metrics
- Checkpoint saving

Sources: [example/re/standard/run.py:22-28](). [example/re/standard/conf/train.yaml:1-13](). [example/ner/standard/run_bert.py:65-130]()

### Evaluation

The evaluation component calculates performance metrics:

- For NER: Precision, Recall, F1-score at entity level
- For RE: Precision, Recall, F1-score at relation level
- For AE: Precision, Recall, F1-score at attribute level

### Prediction

The prediction component handles inference on new data:

```mermaid
flowchart TB
    subgraph "Prediction Workflow"
        direction TB
        Input["Input Text"] --> Preprocess["Preprocess"]
        Preprocess --> ModelInference["Model Inference"]
        ModelInference --> PostProcess["Post-processing"]
        PostProcess --> Output["Structured Output"]
    end
```

Key features:
- Loading trained models
- Preprocessing input text
- Running model inference
- Post-processing predictions into structured format

Sources: [example/re/standard/predict.py:80-155](). [example/ae/standard/predict.py:43-120]()

## Configuration System

DeepKE uses Hydra for configuration management, providing a flexible way to customize model parameters and experiment settings.

### Configuration Hierarchy

```mermaid
flowchart TD
    subgraph "Configuration System"
        direction TB
        ConfigYAML["config.yaml"] --> PreprocessYAML["preprocess.yaml"]
        ConfigYAML --> TrainYAML["train.yaml"]
        ConfigYAML --> EmbeddingYAML["embedding.yaml"]
        ConfigYAML --> ModelYAML["model/*.yaml"]
        
        subgraph "Runtime Override"
            CmdLine["Command Line Arguments"]
            CmdLine --> HydraOutput["Hydra Configuration"]
        end
        
        ConfigYAML --> HydraOutput
    end
```

Sources: [example/re/standard/conf/config.yaml:1-14]()

### Main Configuration Parameters

Key configuration areas include:

1. **Preprocessing Parameters**:
   - Text processing options
   - Entity/relation marking methods
   - Position encoding settings

2. **Model Parameters**:
   - Model architecture selection
   - Hidden dimensions
   - Number of layers
   - Dropout rates

3. **Training Parameters**:
   - Learning rate
   - Batch size
   - Number of epochs
   - Early stopping criteria
   - Optimization settings

4. **System Parameters**:
   - GPU usage
   - Random seed
   - Logging configuration
   - Output directories

Sources: [example/re/standard/conf/train.yaml:1-13]()

## Entry Points

DeepKE provides several entry points for different operations:

```mermaid
flowchart LR
    subgraph "Entry Points"
        direction TB
        RunPy["run.py"] -- "Training" --> ModelA["Model"]
        PredictPy["predict.py"] -- "Inference" --> ModelB["Model"]
    end
```

### Training Entry Point

The `run.py` script is the main entry point for training models. It handles:

- Loading and preprocessing data
- Initializing the model
- Training and validation loops
- Saving model checkpoints

Sources: [example/re/standard/run.py:22-28](). [example/ae/standard/run.py:23-29]()

### Prediction Entry Point

The `predict.py` script is the main entry point for inference. It handles:

- Loading a trained model
- Processing input text
- Running inference
- Formatting and presenting results

Sources: [example/re/standard/predict.py:80-155](). [example/ae/standard/predict.py:43-120]()

## Integration with Pre-trained Models

DeepKE integrates with pre-trained language models to improve performance:

- BERT and RoBERTa for English and Chinese
- Domain-specific pre-trained models through the Hugging Face interface
- Custom pre-trained embeddings

The integration is implemented through model adapters that connect pre-trained models to task-specific layers.

Sources: [example/ner/standard/run_bert.py:9-10](). [README_CNSCHEMA_CN.md:52-62]()

## Conclusion

The core components of DeepKE provide a unified framework for knowledge extraction tasks, offering flexibility in model selection and configuration while maintaining consistency in the overall workflow. This modular architecture enables easy extension to new tasks, scenarios, and model architectures.

The framework is designed to handle the complete knowledge extraction pipeline, from data preprocessing to model training and inference, with support for various extraction tasks and learning paradigms.

---

# Page: LLM-based Knowledge Extraction

# LLM-based Knowledge Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [example/llm/InstructKGC/README.md](example/llm/InstructKGC/README.md)
- [example/llm/InstructKGC/README_CN.md](example/llm/InstructKGC/README_CN.md)
- [example/llm/InstructKGC/ft_scripts/fine_qwen2.bash](example/llm/InstructKGC/ft_scripts/fine_qwen2.bash)
- [example/llm/InstructKGC/infer_scripts/infer_qwen2.bash](example/llm/InstructKGC/infer_scripts/infer_qwen2.bash)
- [example/llm/OneKE.md](example/llm/OneKE.md)
- [example/llm/README.md](example/llm/README.md)
- [example/llm/README_CN.md](example/llm/README_CN.md)
- [example/llm/assets/oneke.gif](example/llm/assets/oneke.gif)
- [example/llm/assets/oneke_logo.png](example/llm/assets/oneke_logo.png)
- [example/llm/assets/oneke_results.png](example/llm/assets/oneke_results.png)
- [example/llm/assets/qwen_logo.png](example/llm/assets/qwen_logo.png)
- [example/llm/assets/supervision_ee.jpg](example/llm/assets/supervision_ee.jpg)
- [example/llm/assets/supervision_ner.jpg](example/llm/assets/supervision_ner.jpg)
- [example/llm/assets/supervision_re.jpg](example/llm/assets/supervision_re.jpg)
- [example/llm/assets/zero_en.jpg](example/llm/assets/zero_en.jpg)
- [example/llm/assets/zero_zh.jpg](example/llm/assets/zero_zh.jpg)

</details>



DeepKE-LLM is a framework that leverages Large Language Models (LLMs) to extract structured knowledge from unstructured text. This approach builds upon DeepKE's traditional supervised methods and offers new capabilities through instruction-tuning, in-context learning, and efficient fine-tuning techniques. For information about traditional supervised knowledge extraction methods in DeepKE, see [Standard Knowledge Extraction Models](#5).

## Overview of LLM-based Knowledge Extraction

LLM-based knowledge extraction utilizes the powerful text understanding and generation capabilities of large language models to extract entities, relations, and events from text without requiring extensive labeled data. This approach typically converts knowledge extraction tasks into instruction-based generation tasks where the LLM follows natural language instructions to produce structured outputs.

```mermaid
flowchart LR
    subgraph "Knowledge Extraction Input"
        Text[/"Unstructured Text"/]
        Schema[/"Schema Definition"/]
    end

    subgraph "LLM-based Knowledge Extraction"
        Instruction["Instruction Construction"]
        LLM["Large Language Model"]
        Output["Structured Output"]
    end

    subgraph "Knowledge Graph"
        Entities["Entities"]
        Relations["Relations"]
        Attributes["Attributes"]
        Events["Events"]
    end

    Text --> Instruction
    Schema --> Instruction
    Instruction --> LLM
    LLM --> Output
    Output --> Entities & Relations & Attributes & Events
```

Sources: [example/llm/README.md:28-29](example/llm/README.md:28-29), [README.md:32-35](README.md:32-35)

## Core Components

DeepKE-LLM consists of several key components that enable different knowledge extraction approaches using large language models:

```mermaid
flowchart TD
    subgraph "DeepKE-LLM Framework"
        direction LR
        LLM_Core["DeepKE-LLM Core"]
        
        subgraph "Key Components"
            OneKE["OneKE: Bilingual Knowledge Extraction Model"]
            LLMICL["LLMICL: In-Context Learning Framework"]
            UnleashLLM["UnleashLLMRE: Few-shot Relation Extraction"]
            CodeKGC["CodeKGC: Code-based Knowledge Graph Construction"]
            KG2Instruction["KG2Instruction: Knowledge Graph to Instruction"]
        end
        
        subgraph "Tasks"
            NER["Named Entity Recognition"]
            RE["Relation Extraction"]
            EE["Event Extraction"]
            KGC["Knowledge Graph Construction"]
        end
        
        LLM_Core --> OneKE & LLMICL & UnleashLLM & CodeKGC & KG2Instruction
        OneKE & LLMICL & UnleashLLM & CodeKGC & KG2Instruction --> NER & RE & EE & KGC
    end
```

Sources: [README.md:34-35](README.md:34-35), [example/llm/README.md:32-55](example/llm/README.md:32-55)

### OneKE

OneKE is a bilingual (Chinese and English) large language model specifically designed for schema-based knowledge extraction. It's built on the Chinese-Alpaca-2-13B model and supports multi-task knowledge extraction across various scenarios.

Key features:
- Built on Chinese-Alpaca-2-13B with full parameter fine-tuning
- Supports both Chinese and English extraction
- Multi-domain and multi-task capabilities
- Various inference acceleration options (vLLM, ollama)

Sources: [example/llm/OneKE.md:22-33](example/llm/OneKE.md:22-33)

### LLMICL

LLMICL provides in-context learning capabilities for knowledge extraction. It uses demonstrations and examples to guide LLMs without parameter updates, making it suitable for zero-shot and few-shot extraction scenarios.

Sources: [example/llm/README.md:247-251](example/llm/README.md:247-251)

### UnleashLLMRE

UnleashLLMRE is a framework designed to leverage LLMs for few-shot relation extraction, allowing models to extract relations with limited labeled examples.

Sources: [example/llm/README.md:256](example/llm/README.md:256)

### CodeKGC

CodeKGC is a code-based approach for knowledge graph construction that uses code language models to generate structured knowledge. It transforms relational triple extraction into code generation tasks.

Sources: [example/llm/README.md:258-260](example/llm/README.md:258-260)

### KG2Instruction

KG2Instruction provides methods to convert knowledge graph tasks into instructions suitable for LLMs.

## LLM-based Knowledge Extraction Pipeline

The knowledge extraction pipeline with LLMs follows a structured workflow that transforms unstructured text into structured knowledge:

```mermaid
flowchart TB
    Text["Input Text"] --> Instruction["Create Instruction"]
    Schema["Schema Definition"] --> Instruction
    Instruction --> Examples["Add In-Context Examples (Optional)"]
    Examples --> Model["Large Language Model"]
    Model --> Response["Parse LLM Response"]
    Response --> Knowledge["Structured Knowledge"]
    
    subgraph "Instruction Components"
        TaskDesc["Task Description"]
        SchemaFormat["Schema Format"]
        OutputFormat["Output Format Requirements"]
    end
    
    Instruction --- TaskDesc
    Instruction --- SchemaFormat
    Instruction --- OutputFormat
    
    subgraph "Knowledge Types"
        Entities["Named Entities"]
        Relations["Relations"]
        Events["Events"]
        Triples["Knowledge Triples"]
    end
    
    Knowledge --> Entities & Relations & Events & Triples
```

Sources: [README.md:32-35](README.md:32-35), [example/llm/InstructKGC/README.md:52-59](example/llm/InstructKGC/README.md:52-59)

## Instruction-based Knowledge Extraction

At the core of DeepKE-LLM is the instruction-based approach, which reformulates knowledge extraction as a natural language instruction-following task. This approach enables more flexible and dynamic knowledge extraction compared to traditional methods.

### Instruction Format

The instruction typically follows a JSON-like structure consisting of three main components:

1. **Instruction**: Task description explaining what the model should extract
2. **Schema**: A list of schema elements to extract (entity types, relation types, event types)
3. **Input**: The text from which to extract information

Example instruction for Named Entity Recognition:

```json
{
  "instruction": "You are an expert in named entity recognition. Please extract entities that match the schema definition from the input. Return an empty list if the entity type does not exist. Please respond in the format of a JSON string.",
  "schema": ["person", "organization", "location"],
  "input": "Satya Nadella became the CEO of Microsoft in 2014, succeeding Steve Ballmer."
}
```

Expected output:

```json
{
  "person": ["Satya Nadella", "Steve Ballmer"],
  "organization": ["Microsoft"],
  "location": []
}
```

Sources: [example/llm/InstructKGC/README.md:62-70](example/llm/InstructKGC/README.md:62-70), [example/llm/README.md:145-163](example/llm/README.md:145-163)

## Supported Models and Methods

DeepKE-LLM supports a wide range of large language models and training methods:

```mermaid
flowchart LR
    subgraph "Supported Models"
        LLaMA["LLaMA/Alpaca/Vicuna/LLaMA3"]
        ZhiXi["ZhiXi (KnowLM)"]
        ChatGLM["ChatGLM"]
        Baichuan["Baichuan"]
        Qwen["Qwen"]
        MOSS["MOSS"]
        GPT["GPT-3/4"]
        CodeLLM["Code Language Models"]
    end
    
    subgraph "Training Methods"
        ICL["In-Context Learning (ICL)"]
        LoRA["Low-Rank Adaptation (LoRA)"]
        PTuning["P-Tuning"]
        FullFT["Full Fine-tuning"]
    end
    
    subgraph "Extraction Tasks"
        NER["Named Entity Recognition"]
        RE["Relation Extraction"]
        EE["Event Extraction"]
        JointExt["Joint Extraction"]
    end
    
    LLaMA & ZhiXi & ChatGLM & Baichuan & Qwen & MOSS & GPT & CodeLLM --> ICL & LoRA & PTuning & FullFT
    ICL & LoRA & PTuning & FullFT --> NER & RE & EE & JointExt
```

Sources: [example/llm/README.md:177-258](example/llm/README.md:177-258)

### In-Context Learning (ICL)

In-Context Learning allows models to perform knowledge extraction without parameter updates by providing demonstrations and examples. This method is particularly useful for zero-shot and few-shot scenarios where limited or no labeled data is available.

Key advantages:
- No training required
- Flexible and adaptable to new schemas
- Works with API-based models (e.g., GPT-4)

Sources: [example/llm/README.md:267-268](example/llm/README.md:267-268)

### Fine-tuning Methods

DeepKE-LLM supports several efficient fine-tuning methods:

1. **LoRA (Low-Rank Adaptation)**:
   - Reduces trainable parameters by learning low-rank decomposition matrices
   - Freezes original model weights
   - Enables efficient task switching without inference latency
   - Widely used for adapting LLMs to knowledge extraction tasks

2. **P-Tuning**:
   - Adds trainable parameters to model embeddings and/or preceding layers
   - Particularly designed for large models like ChatGLM
   - More parameter-efficient than full fine-tuning

3. **Full Fine-tuning**:
   - Updates all parameters of the model
   - Requires more computational resources
   - Usually provides best performance but is more expensive

Sources: [example/llm/README.md:269-275](example/llm/README.md:269-275), [example/llm/README_CN.md:258-267](example/llm/README_CN.md:258-267)

## Knowledge Extraction Datasets

DeepKE-LLM provides specialized datasets for training and fine-tuning LLMs for knowledge extraction:

1. **InstructIE**:
   - Bilingual (Chinese and English) topic-based Information Extraction instruction dataset
   - 300k+ instances
   - Covers 12 themes (characters, vehicles, art, natural science, etc.)
   - Targeted at relation extraction tasks

2. **IEPile**:
   - Large-scale (0.32B tokens) bilingual instruction dataset
   - 2 million+ instances
   - Supports multiple extraction tasks (NER, RE, EE, etc.)
   - High-quality examples with consistent formatting

Sources: [example/llm/README.md:90-97](example/llm/README.md:90-97), [example/llm/InstructKGC/README.md:105-110](example/llm/InstructKGC/README.md:105-110)

## Usage Workflow

### Data Preparation

To use DeepKE-LLM, you first need to prepare your data in the required format. The toolkit provides scripts to convert standard knowledge extraction data into instruction format:

1. Training data conversion:
```bash
python ie2instruction/convert_func.py \
    --src_path data/NER/sample.json \
    --tgt_path data/NER/train.json \
    --schema_path data/NER/schema.json \
    --language zh \
    --task NER \
    --split_num 6 \       
    --random_sort \
    --split train
```

2. Testing data conversion:
```bash
python ie2instruction/convert_func.py \
    --src_path data/NER/sample.json \
    --tgt_path data/NER/test.json \
    --schema_path data/NER/schema.json \
    --language zh \
    --task NER \
    --split_num 6 \
    --split test
```

Sources: [example/llm/InstructKGC/README.md:180-226](example/llm/InstructKGC/README.md:180-226)

### Model Training

DeepKE-LLM provides scripts for training LLMs using different methods. For example, LoRA fine-tuning can be performed as follows:

```bash
CUDA_VISIBLE_DEVICES="0" python3 src/finetune.py \
    --do_train --do_eval \
    --overwrite_output_dir \
    --model_name_or_path 'models/llama2-13b-chat' \
    --stage 'sft' \
    --model_name 'llama' \
    --template 'llama2' \
    --train_file 'data/train.json' \
    --valid_file 'data/dev.json' \
    --output_dir='lora/llama2-13b-chat-v1' \
    --per_device_train_batch_size 2 \
    --per_device_eval_batch_size 2 \
    --gradient_accumulation_steps 4 \
    --preprocessing_num_workers 16 \
    --num_train_epochs 10 \
    --learning_rate 5e-5 \
    --max_grad_norm 0.5 \
    --optim "adamw_torch" \
    --max_source_length 400 \
    --cutoff_len 700 \
    --max_target_length 300 \
    --evaluation_strategy "epoch" \
    --save_strategy "epoch" \
    --save_total_limit 10 \
    --lora_r 16 \
    --lora_alpha 32 \
    --lora_dropout 0.05 \
    --bf16 \
    --bits 4
```

Sources: [example/llm/InstructKGC/README.md:278-320](example/llm/InstructKGC/README.md:278-320)

### Model Inference

After training, you can use the model for knowledge extraction:

```python
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM

model_path = "zjunlp/OneKE"  # or your fine-tuned model path
tokenizer = AutoTokenizer.from_pretrained(model_path, trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained(
    model_path,
    device_map="auto",
    torch_dtype=torch.bfloat16,
    trust_remote_code=True
)

system_prompt = '<<SYS>>\nYou are a helpful assistant. 你是一个乐于助人的助手。\n<</SYS>>\n\n'
instruction = "{\"instruction\": \"You are an expert in named entity recognition. Please extract entities that match the schema definition from the input. Return an empty list if the entity type does not exist. Please respond in the format of a JSON string.\", \"schema\": [\"person\", \"organization\", \"location\"], \"input\": \"Satya Nadella became the CEO of Microsoft in 2014, succeeding Steve Ballmer.\"}"
prompt = f"[INST] {system_prompt}{instruction}[/INST]"

input_ids = tokenizer.encode(prompt, return_tensors="pt").to(model.device)
outputs = model.generate(input_ids, max_new_tokens=512)
result = tokenizer.decode(outputs[0][input_ids.shape[1]:], skip_special_tokens=True)
print(result)  # Structured JSON output
```

Sources: [example/llm/OneKE.md:52-98](example/llm/OneKE.md:52-98)

## Integration with Traditional DeepKE

DeepKE-LLM complements the traditional supervised learning approaches in DeepKE by offering:

1. **Low-resource extraction**: Extract knowledge with fewer or no labeled examples
2. **Schema flexibility**: Dynamically adapt to new entity types, relations, or event types
3. **Zero-shot capabilities**: Extract information for unseen schemas
4. **Unified architecture**: Handle multiple extraction tasks within a single model
5. **Cross-lingual transfer**: Extract knowledge across different languages

```mermaid
flowchart TD
    Input["Input Text"] --> TraditionalPath & LLMPath
    
    subgraph "Traditional DeepKE"
        TraditionalPath["Supervised Learning Path"]
        TokenizeEmbed["Tokenize & Embed"]
        ClassifyLabel["Classify/Label Tokens"]
        StructuredOutput["Structured Output"]
        
        TraditionalPath --> TokenizeEmbed --> ClassifyLabel --> StructuredOutput
    end
    
    subgraph "DeepKE-LLM"
        LLMPath["LLM-based Path"]
        InstructionConstruction["Instruction Construction"]
        ModelInference["LLM Inference"]
        OutputParsing["Parse Generated Text"]
        
        LLMPath --> InstructionConstruction --> ModelInference --> OutputParsing
    end
    
    StructuredOutput & OutputParsing --> KnowledgeGraph["Knowledge Graph"]
```

Sources: [README.md:32-35](README.md:32-35), [README_CN.md:31-38](README_CN.md:31-38)

## Advantages of LLM-based Knowledge Extraction

DeepKE-LLM offers several advantages over traditional knowledge extraction methods:

1. **Reduced annotation burden**: Requires fewer labeled examples
2. **Schema flexibility**: Can handle dynamic schemas without retraining
3. **Multi-task capability**: One model can handle multiple extraction tasks
4. **Natural language interface**: Instructions in natural language make the system more accessible
5. **Improved generalization**: Better performance on unseen entity and relation types
6. **Cross-lingual capabilities**: Models like OneKE support both Chinese and English extraction
7. **Complex reasoning**: LLMs can leverage world knowledge to resolve ambiguous cases

Sources: [example/llm/README.md:14-55](example/llm/README.md:14-55), [example/llm/README_CN.md:61-85](example/llm/README_CN.md:61-85)

## Future Development

The DeepKE-LLM framework continues to evolve with ongoing developments:

1. Further enhancements to OneKE for multi-domain, multi-task extraction
2. Integration with more LLM architectures and efficient fine-tuning methods
3. Expansion of multilingual capabilities
4. Development of multi-agent knowledge extraction systems
5. Improved evaluation frameworks for LLM-based extraction

Sources: [README.md:616-619](README.md:616-619), [README_CN.md:605-607](README_CN.md:605-607)

---

# Page: DeepKE-LLM

# DeepKE-LLM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [example/llm/InstructKGC/README.md](example/llm/InstructKGC/README.md)
- [example/llm/InstructKGC/README_CN.md](example/llm/InstructKGC/README_CN.md)
- [example/llm/InstructKGC/ft_scripts/fine_qwen2.bash](example/llm/InstructKGC/ft_scripts/fine_qwen2.bash)
- [example/llm/InstructKGC/infer_scripts/infer_qwen2.bash](example/llm/InstructKGC/infer_scripts/infer_qwen2.bash)
- [example/llm/README.md](example/llm/README.md)
- [example/llm/README_CN.md](example/llm/README_CN.md)
- [example/llm/assets/qwen_logo.png](example/llm/assets/qwen_logo.png)
- [example/triple/mt5/requirements.txt](example/triple/mt5/requirements.txt)

</details>



DeepKE-LLM is a large language model-based knowledge extraction toolkit for knowledge graph construction within the DeepKE framework. It extends the original DeepKE capabilities by leveraging large language models (LLMs) to perform extraction tasks like named entity recognition, relation extraction, and event extraction. This document covers the architecture, components, methods, and usage workflows of DeepKE-LLM, focusing on how it enables instruction-based knowledge extraction using various LLM models.

For information about the standard DeepKE capabilities without LLMs, see [DeepKE](#5).

## 1. Overview

DeepKE-LLM enables knowledge extraction through various large language models, supporting both in-context learning methods and fine-tuning approaches. It processes unstructured text and extracts structured knowledge based on schema definitions provided in instructions. The system supports multiple models including LLaMA, ChatGLM, Baichuan, MOSS, Qwen, and GPT-series models, with specialized techniques for optimizing performance on knowledge extraction tasks.

```mermaid
flowchart TB
    Input[Input Text] --> Instructions[Create Instruction]
    Instructions --> Schema[Add Schema]
    Schema --> Examples[Add Examples]
    Examples --> LLM[Large Language Model]
    LLM --> Parsing[Parse Response]
    Parsing --> StructuredData[Structured Knowledge]
    
    subgraph "Instruction Construction"
        InstructTask["Task Description"]
        InstructSchema["Schema Definition"]
        InstructFormat["Output Format"]
    end
    
    subgraph "LLM Training Methods"
        PipeMethods["Training Methods"]
        ICL["In-Context Learning"] --> PipeMethods
        LoRA["LoRA Fine-tuning"] --> PipeMethods
        P_Tuning["P-Tuning"] --> PipeMethods
        Full["Full Fine-tuning"] --> PipeMethods
    end
    
    subgraph "Outputs"
        Entities["Named Entities"]
        Relations["Relations"]
        Attributes["Attributes"]
        Events["Events"]
        Triples["Knowledge Triples"]
    end
    
    InstructTask & InstructSchema & InstructFormat -.-> Instructions
    PipeMethods --> LLM
    StructuredData -.-> Entities & Relations & Attributes & Events & Triples
```

Sources: [example/llm/README.md:27-120](). [example/llm/InstructKGC/README.md:51-94]().

## 2. Architecture and Components

DeepKE-LLM consists of several key components working together to enable LLM-based knowledge extraction. It adopts an instruction-based approach where tasks are framed as prompts for language models, with specific components handling data conversion, model interaction, and result processing.

```mermaid
graph TB
    subgraph "DeepKE-LLM System"
        DataModule["Data Module"]
        ModelModule["Model Module"] 
        CoreModule["Core Module"]
        
        subgraph "Data Module"
            Converter["IE2Instruction Converter"]
            DataLoader["Instruction Dataloader"]
            Template["Template Manager"]
        end
        
        subgraph "Model Module"
            LLMAdapters["LLM Adapters"]
            FineTuning["Fine-tuning Methods"]
            ICLModule["In-Context Learning"]
        end
        
        subgraph "Core Module"
            Trainer["Model Trainer"]
            Inference["Inference Engine"]
            Evaluator["Result Evaluator"]
        end
    end
    
    RawData["Raw IE Data"] --> Converter
    Converter --> DataLoader
    DataLoader --> ModelModule
    Template --> ModelModule
    ModelModule --> CoreModule
    CoreModule --> Results["Structured Knowledge"]
    
    subgraph "External Models"
        OneKE["OneKE"]
        LLaMaSeries["LLaMA Series"]
        ChatGLM["ChatGLM"]
        Baichuan["Baichuan"]
        Qwen["Qwen"]
        GPTSeries["GPT Series"]
        MOSS["MOSS"]
    end
    
    External["External Models"] -.-> LLMAdapters
    OneKE & LLaMaSeries & ChatGLM & Baichuan & Qwen & GPTSeries & MOSS -.-> External
```

Sources: [example/llm/README.md:63-72](), [example/llm/README.md:168-258](), [example/llm/InstructKGC/README.md:235-261]()

### 2.1. Key Components

1. **IE2Instruction Converter**: Transforms traditional information extraction data into instruction format that LLMs can understand. Supports conversion for various IE tasks including NER, RE, and EE.

2. **Template Manager**: Manages different prompt templates for various LLM models, ensuring appropriate formatting for each model type (e.g., LLaMA, ChatGLM, Baichuan).

3. **LLM Adapters**: Interface with various language models, implementing model-specific handling for inputs and outputs.

4. **Fine-tuning Methods**: Implements various parameter-efficient fine-tuning methods like LoRA and P-Tuning.

5. **Inference Engine**: Handles prediction using fine-tuned models or in-context learning approaches.

6. **Model Evaluator**: Evaluates extraction performance using standard metrics for different IE tasks.

Sources: [example/llm/InstructKGC/README.md:180-232](), [example/llm/InstructKGC/README.md:262-307]()

## 3. Data Format and Datasets

DeepKE-LLM uses a specific instruction-based data format designed for knowledge extraction tasks. This format structures information as JSON-like strings with three key components: instruction, schema, and input text.

### 3.1. Data Format

The instruction format used by DeepKE-LLM adopts a JSON-like structure containing three main fields:

```
{
  "instruction": "Task description in natural language",
  "schema": ["entity_type1", "entity_type2", ...] or ["relation1", "relation2", ...],
  "input": "Text to extract information from"
}
```

The output is also formatted as a JSON object, with schema elements as keys and extracted information as values.

Sample data instance for NER:

```json
{
  "task": "NER", 
  "source": "CoNLL2003", 
  "instruction": "{\"instruction\": \"You are an expert in named entity recognition. Please extract entities that match the schema definition from the input. Return an empty list if the entity type does not exist. Please respond in the format of a JSON string.\", \"schema\": [\"person\", \"organization\", \"else\", \"location\"], \"input\": \"284 Robert Allenby ( Australia ) 69 71 71 73 , Miguel Angel Martin ( Spain ) 75 70 71 68 ( Allenby won at first play-off hole )\"}", 
  "output": "{\"person\": [\"Robert Allenby\", \"Allenby\", \"Miguel Angel Martin\"], \"organization\": [], \"else\": [], \"location\": [\"Australia\", \"Spain\"]}"
}
```

Sources: [example/llm/InstructKGC/README.md:53-96](), [example/llm/README.md:90-176]()

### 3.2. Datasets

DeepKE-LLM provides and supports two primary datasets for instruction-based knowledge extraction:

1. **InstructIE**: A bilingual (Chinese and English) topic-based information extraction instruction dataset with over 300,000 examples covering 12 different thematic categories.

2. **IEPile**: A large-scale (0.32B tokens) high-quality bilingual information extraction instruction dataset with over 2 million examples, supporting five task types: NER, RE, EE, EET, and EEA.

Sources: [example/llm/README.md:90-176](), [example/llm/InstructKGC/README.md:105-179]()

## 4. Methods and Models

DeepKE-LLM supports multiple methods for leveraging large language models for knowledge extraction, along with various pretrained models tailored for these tasks.

### 4.1. Methods

```mermaid
graph LR
    subgraph "DeepKE-LLM Methods"
        ICL["In-Context Learning (ICL)"]
        LoRA["Low-Rank Adaptation (LoRA)"]
        PTuning["P-Tuning"]
        CodeKGC["Code-based KGC"]
    end
    
    ICL --> ZeroShot["Zero-shot Learning"]
    ICL --> FewShot["Few-shot Learning"]
    LoRA --> LoRAConfig["8-16 Rank Adaptation<br>Parameter-Efficient Tuning"]
    PTuning --> PTSoft["Soft Prompt Tuning"]
    CodeKGC --> CodePrompt["Code-style Prompts"]
    
    ZeroShot & FewShot --> LLMICL["LLMICL Module"]
    LoRAConfig --> LoRAImplementation["LoRA Implementation"]
    PTSoft --> PTImplementation["P-Tuning Implementation"]
    CodePrompt --> CodeKGCImplementation["CodeKGC Implementation"]
```

1. **In-Context Learning (ICL)**: Uses examples and prompts to guide LLMs without parameter updates, implemented in the LLMICL module.

2. **LoRA Fine-tuning**: Adapts LLMs with low-rank decomposition matrices while freezing original weights, significantly reducing training parameters.

3. **P-Tuning**: Adds new parameters to model embeddings and/or preceding layers while keeping most parameters frozen.

4. **Code-based KGC**: Uses code-style prompts with code language models to enhance knowledge graph construction accuracy.

Sources: [example/llm/README.md:264-275](), [example/llm/InstructKGC/README.md:262-268]()

### 4.2. Supported Models

DeepKE-LLM works with a wide range of large language models, including:

1. **OneKE**: A specialized bilingual large language model fine-tuned specifically for information extraction.

2. **LLaMA-series**: Models including LLaMA, LLaMA2, and Alpaca, with specialized versions like ZhiXi (智析) optimized for knowledge extraction.

3. **ChatGLM**: A bilingual conversational language model series developed by Tsinghua University.

4. **Baichuan**: Chinese large language models with strong performance on knowledge extraction tasks.

5. **Qwen**: A series of large language models developed by Alibaba.

6. **MOSS**: An open-source conversational language model from Fudan University.

7. **GPT-series**: Models from OpenAI including GPT-3 and GPT-4, used primarily for in-context learning.

DeepKE-LLM also provides several ready-to-use models trained with information extraction instruction data:
- zjunlp/llama2-13b-iepile-lora
- zjunlp/baichuan2-13b-iepile-lora
- zjunlp/llama3-8b-iepile-lora
- zjunlp/qwen1.5-14b-iepile-lora
- zjunlp/OneKE

Sources: [example/llm/README.md:168-258](), [example/llm/InstructKGC/README.md:264-271]()

## 5. Usage Workflow

Using DeepKE-LLM involves several steps, from environment setup to model inference, with different approaches depending on whether you're using in-context learning or fine-tuning methods.

```mermaid
graph TD
    Start["Start"] --> Environment["Setup Environment"]
    Environment --> DataPrep["Prepare Data"]
    DataPrep --> ModelChoice["Choose Model & Method"]
    
    ModelChoice --> ICLPath["In-Context Learning Path"]
    ModelChoice --> FineTunePath["Fine-tuning Path"]
    
    ICLPath --> PreparePrompt["Prepare Prompts"]
    PreparePrompt --> RunICL["Run LLMICL Module"]
    RunICL --> EvalResults["Evaluate Results"]
    
    FineTunePath --> ConvertData["Convert Data to Instructions"]
    ConvertData --> ChooseTuningMethod["Choose Tuning Method<br>(LoRA/P-Tuning)"]
    ChooseTuningMethod --> RunFineTune["Run Fine-tuning"]
    RunFineTune --> RunInference["Run Inference"]
    RunInference --> EvalResults
    
    EvalResults --> End["End"]
    
    subgraph "Environment Setup"
        EnvStep1["conda create -n deepke-llm python=3.9"]
        EnvStep2["conda activate deepke-llm"]
        EnvStep3["cd example/llm"]
        EnvStep4["pip install -r requirements.txt"]
    end
    
    subgraph "Data Conversion"
        ConvStep1["Run convert_func.py"]
        ConvStep2["Specify task (NER/RE/EE)"]
        ConvStep3["Set schema parameters"]
    end
    
    Environment -.-> EnvStep1
    EnvStep1 -.-> EnvStep2
    EnvStep2 -.-> EnvStep3
    EnvStep3 -.-> EnvStep4
    
    ConvertData -.-> ConvStep1
    ConvStep1 -.-> ConvStep2
    ConvStep2 -.-> ConvStep3
```

Sources: [example/llm/README.md:63-72](), [example/llm/InstructKGC/README.md:235-261](), [example/llm/InstructKGC/README.md:180-232]()

### 5.1. Environment Setup

Setting up the environment for DeepKE-LLM requires creating a separate conda environment:

```bash
conda create -n deepke-llm python=3.9
conda activate deepke-llm
cd example/llm
pip install -r requirements.txt
```

Important: Note that DeepKE-LLM uses different dependencies from the core DeepKE package, and you need to use the `requirements.txt` file located in the `example/llm` folder.

Sources: [example/llm/README.md:63-72]()

### 5.2. Data Preparation

Data preparation involves converting task-specific datasets into the instruction format required by DeepKE-LLM:

```bash
python ie2instruction/convert_func.py \
    --src_path data/NER/sample.json \
    --tgt_path data/NER/train.json \
    --schema_path data/NER/schema.json \
    --language zh \
    --task NER \
    --split_num 6 \
    --random_sort \
    --split train
```

Key parameters:
- `language`: Language of instructions (zh/en)
- `task`: NER, RE, EE, EET, EEA or KG
- `split_num`: Maximum number of schemas per instruction
- `split`: train or test

Sources: [example/llm/InstructKGC/README.md:180-232]()

### 5.3. Model Fine-tuning

For LoRA fine-tuning, use the `finetune.py` script with appropriate parameters:

```bash
CUDA_VISIBLE_DEVICES="0" python3 src/finetune.py \
    --do_train --do_eval \
    --overwrite_output_dir \
    --model_name_or_path 'models/llama2-13b-chat' \
    --stage 'sft' \
    --model_name 'llama' \
    --template 'llama2' \
    --train_file 'data/train.json' \
    --valid_file 'data/dev.json' \
    --output_dir='lora/llama2-13b-chat-v1' \
    --per_device_train_batch_size 2 \
    --per_device_eval_batch_size 2 \
    --gradient_accumulation_steps 4 \
    --preprocessing_num_workers 16 \
    --num_train_epochs 10 \
    --learning_rate 5e-5 \
    --max_grad_norm 0.5 \
    --optim "adamw_torch" \
    --max_source_length 400 \
    --cutoff_len 700 \
    --max_target_length 300 \
    --evaluation_strategy "epoch" \
    --save_strategy "epoch" \
    --save_total_limit 10 \
    --lora_r 16 \
    --lora_alpha 32 \
    --lora_dropout 0.05 \
    --bf16 \
    --bits 4
```

Important parameters:
- `model_name`: Specifies model architecture
- `model_name_or_path`: Path to base model
- `template`: Template name for instruction formatting
- `lora_r`: Rank for LoRA adaptation

Sources: [example/llm/InstructKGC/README.md:273-334](), [example/llm/InstructKGC/ft_scripts/fine_qwen2.bash:1-31]()

### 5.4. Inference

For inference with a fine-tuned model:

```bash
CUDA_VISIBLE_DEVICES=0 python src/inference.py \
    --stage sft \
    --model_name_or_path 'your model path' \
    --checkpoint_dir 'lora/model-v1' \
    --model_name 'model_type' \
    --template 'model_template' \
    --do_predict \
    --input_file 'data/NER/test.json' \
    --output_file 'results/model-lora.json' \
    --finetuning_type lora \
    --output_dir 'lora/test' \
    --predict_with_generate \
    --cutoff_len 512 \
    --bf16 \
    --max_new_tokens 300 \
    --bits 4
```

Sources: [example/llm/InstructKGC/infer_scripts/infer_qwen2.bash:1-16]()

## 6. Evaluation and Outputs

DeepKE-LLM generates outputs in a structured JSON format that can be directly used for knowledge graph construction or integrated with other systems. The evaluation process compares the predicted structured outputs with gold standard annotations.

### 6.1. Output Format

The output of DeepKE-LLM is a JSON string containing extracted information organized by schema types. For example:

For NER:
```json
{
  "person": ["Robert Allenby", "Allenby", "Miguel Angel Martin"],
  "organization": [],
  "else": [],
  "location": ["Australia", "Spain"]
}
```

For RE:
```json
{
  "国籍": [],
  "作者": [{
    "subject": "你的名字",
    "object": "新海诚"
  }],
  "毕业院校": [],
  "主角": []
}
```

For EE:
```json
{
  "人生-求婚": [],
  "人生-订婚": [{
    "trigger": "订婚",
    "arguments": {
      "订婚主体": ["向佐", "郭碧婷"],
      "时间": "NAN"
    }
  }],
  "灾害/意外-坍/垮塌": [],
  "人生-失联": []
}
```

Sources: [example/llm/InstructKGC/README.md:53-96](), [example/llm/InstructKGC/README_CN.md:79-88]()

## 7. Integrations and Related Modules

DeepKE-LLM includes several specialized modules for different aspects of LLM-based knowledge extraction:

1. **InstructKGC**: Focuses on instruction-based knowledge graph construction, with tools for fine-tuning models with structural knowledge extraction tasks.

2. **LLMICL**: Implements in-context learning approaches for knowledge extraction without fine-tuning the models.

3. **UnleashLLMRE**: Specializes in relation extraction with large language models.

4. **CodeKGC**: Uses code language models for knowledge graph construction, transforming triples into code-like representations.

5. **IE2Instruction Converter**: Converts traditional IE datasets into instruction format for LLMs.

Sources: [example/llm/README.md:32-58](), [example/llm/README.md:247-261]()

## 8. Conclusion

DeepKE-LLM represents a significant advancement in knowledge extraction by leveraging the capabilities of large language models. By formulating knowledge extraction as an instruction-following task, it enables flexible and adaptable extraction across various domains and languages. The system supports multiple methods (ICL, LoRA, P-Tuning) and models, allowing users to choose the most appropriate approach for their specific needs and computational constraints.

The framework continues to evolve with new models like OneKE, specialized datasets like IEPile, and innovative approaches like code-based knowledge graph construction. These developments are expanding the capabilities and performance of LLM-based knowledge extraction, making it an increasingly powerful tool for knowledge graph construction and related applications.

Sources: [example/llm/README.md:75-85](), [example/llm/README.md:275-287]()

---

# Page: OneKE

# OneKE

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/llm/OneKE.md](example/llm/OneKE.md)
- [example/llm/assets/oneke.gif](example/llm/assets/oneke.gif)
- [example/llm/assets/oneke_logo.png](example/llm/assets/oneke_logo.png)
- [example/llm/assets/oneke_results.png](example/llm/assets/oneke_results.png)
- [example/llm/assets/supervision_ee.jpg](example/llm/assets/supervision_ee.jpg)
- [example/llm/assets/supervision_ner.jpg](example/llm/assets/supervision_ner.jpg)
- [example/llm/assets/supervision_re.jpg](example/llm/assets/supervision_re.jpg)
- [example/llm/assets/zero_en.jpg](example/llm/assets/zero_en.jpg)
- [example/llm/assets/zero_zh.jpg](example/llm/assets/zero_zh.jpg)

</details>



OneKE is a large language model-based knowledge extraction framework within the DeepKE ecosystem. It provides comprehensive capabilities for extracting structured knowledge from unstructured text, supporting both Chinese and English languages across multiple domains and knowledge extraction tasks.

For information about the broader DeepKE framework, see [Overview](#1).

## Architecture and Position in DeepKE

OneKE is a specialized LLM system within the larger DeepKE framework, focused on knowledge extraction tasks. It represents one of the latest advancements in the project's evolution from traditional supervised learning approaches to large language model-based methods.

### OneKE in the DeepKE Ecosystem

```mermaid
graph TB
    subgraph "DeepKE Framework"
        Core["DeepKE Core"]
        
        subgraph "Traditional Methods"
            NER["Named Entity Recognition"]
            RE["Relation Extraction"]
            AE["Attribute Extraction"]
            Triple["Triple Extraction"]
        end
        
        subgraph "LLM-based Methods"
            style LLMModules fill:#f9f9f9,stroke:#333,stroke-width:1px
            DeepKE_LLM["DeepKE-LLM"]
            OneKE["OneKE"]
            LLMICL["LLM-ICL"]
            UnleashLLMRE["UnleashLLMRE"]
            CodeKGC["CodeKGC"]
            KG2Instruction["KG2Instruction"]
        end
        
        Core --> NER
        Core --> RE
        Core --> AE
        Core --> Triple
        Core --> DeepKE_LLM
        DeepKE_LLM --> OneKE
        DeepKE_LLM --> LLMICL
        DeepKE_LLM --> UnleashLLMRE
        DeepKE_LLM --> CodeKGC
        DeepKE_LLM --> KG2Instruction
    end
```

Sources: [example/llm/OneKE.md:24-26](). [System architecture diagrams from the provided content]

## Core Features

OneKE provides powerful knowledge extraction capabilities with the following key features:

- **Bilingual Support**: Handles both Chinese and English text for knowledge extraction
- **Multi-Domain Extraction**: Works across different knowledge domains
- **Multi-Task Extraction**: Supports various extraction tasks including:
  - Named Entity Recognition (NER)
  - Relation Extraction (RE)
  - Event Extraction (EE)
  - Event Type Extraction (EET)
  - Event Argument Extraction (EEA)
  - Knowledge Graph Construction (KG)
- **Instruction-Based Interface**: Uses structured prompts to define extraction tasks
- **Unified Architecture**: Single model capable of handling multiple extraction tasks
- **Dynamic Schema Support**: Adapts to user-defined extraction schemas

Sources: [example/llm/OneKE.md:26-27]()

## Technical Architecture

OneKE utilizes a sophisticated LLM-based architecture that transforms knowledge extraction tasks into instruction-following problems. It operates through a structured workflow from input to extracted knowledge.

### Knowledge Extraction Pipeline

```mermaid
flowchart TB
    Input["Input Text"] --> InstructionCreation["Instruction Creation"]
    InstructionCreation --> SchemaAddition["Schema Addition"]
    SchemaAddition --> ModelInference["OneKE Model Inference"]
    ModelInference --> ResponseParsing["Response Parsing"]
    ResponseParsing --> StructuredOutput["Structured Knowledge"]
    
    subgraph "Instruction Components"
        TaskDesc["Task Description"]
        SchemaDefinition["Schema Definition"]
        OutputFormat["Output Format Requirements"]
    end
    
    TaskDesc --> InstructionCreation
    SchemaDefinition --> SchemaAddition
    OutputFormat --> InstructionCreation
    
    subgraph "Knowledge Types"
        Entities["Named Entities"]
        Relations["Relations"]
        Events["Events"]
        Triples["Knowledge Triples"]
    end
    
    StructuredOutput --> Entities
    StructuredOutput --> Relations
    StructuredOutput --> Events
    StructuredOutput --> Triples
```

Sources: [example/llm/OneKE.md:26-27](), [LLM-based Knowledge Extraction Pipeline diagram from the provided content]

### Model Foundation

OneKE is built upon a foundational LLM architecture with task-specific fine-tuning. The model can be used in different configurations:

- **Base Model**: LLaMA-based architecture
- **Quantized Models**: Supports 4-bit quantization for more efficient deployment
- **Deployment Options**: 
  - Standard Python interface
  - vLLM for optimized inference
  - Ollama for local deployment
  - Multi-GPU distribution

Sources: [example/llm/OneKE.md:36-270]()

## Installation and Setup

OneKE can be installed from various model repositories and requires specific environment setup for optimal performance.

### Model Download

OneKE model is available from several repositories:
- HuggingFace: `zjunlp/OneKE`
- ModelScope: `ZJUNLP/OneKE`
- WiseModel: `zjunlp/OneKE`

### Environment Requirements

```
conda create -n OneKE python=3.9
conda activate OneKE
pip install -r requirements.txt
```

Hardware recommendations:
- Minimum 20GB VRAM for training and inference
- CUDA-compatible GPU

Sources: [example/llm/OneKE.md:35-49]()

## Usage Guide

OneKE can be used through different interfaces, each with its own setup and workflow.

### Standard Python Interface

The most direct way to use OneKE is through the HuggingFace Transformers library:

```python
import torch
from transformers import (
    AutoConfig,
    AutoTokenizer,
    AutoModelForCausalLM,
    GenerationConfig,
    BitsAndBytesConfig
)

# Load tokenizer and model
model_path = 'zjunlp/OneKE'
tokenizer = AutoTokenizer.from_pretrained(model_path, trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained(
    model_path,
    device_map="auto",
    quantization_config=BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_compute_dtype=torch.bfloat16,
        bnb_4bit_use_double_quant=True,
        bnb_4bit_quant_type="nf4",
    ),
    torch_dtype=torch.bfloat16,
    trust_remote_code=True,
)
```

Sources: [example/llm/OneKE.md:52-97]()

### Input Format and Prompt Structure

OneKE uses a specific instruction format to define extraction tasks:

```json
{
  "instruction": "You are an expert in named entity recognition. Please extract entities that match the schema definition from the input. Return an empty list if the entity type does not exist. Please respond in the format of a JSON string.",
  "schema": ["person", "organization", "location"],
  "input": "Robert Allenby (Australia) won against Miguel Angel Martin (Spain) at the first play-off hole"
}
```

This is then wrapped with the system prompt and instruction markers:

```
[INST] <<SYS>>You are a helpful assistant. 你是一个乐于助人的助手。<</SYS>>

{"instruction": "...", "schema": [...], "input": "..."}[/INST]
```

Sources: [example/llm/OneKE.md:89-99]()

### Alternative Deployment Options

#### vLLM Deployment

For higher throughput inference:

```bash
python -m vllm.entrypoints.openai.api_server --model zjunlp/OneKE
```

#### Ollama Deployment

For easier local deployment:

1. Create a Modelfile
2. Run `ollama serve` and `ollama create oneke -f Modelfile`
3. Use with `ollama run oneke`

#### Multi-GPU Inference

For larger models requiring distributed inference:

```python
# Device mapping for multiple GPUs
device_map = infer_auto_device_map(model, max_memory=max_memory, no_split_module_classes=no_split_module_classes)
```

Sources: [example/llm/OneKE.md:102-270]()

## Data Preparation and Training

OneKE supports further fine-tuning on custom data through different approaches.

### Data Format

Training data requires specific formatting with these fields:
- `task`: Task type (NER, RE, EE, EET, EEA, KG)
- `source`: Data source identifier
- `instruction`: Task description in JSON format
- `output`: Expected model output

Example NER task data:

```json
{
  "task": "NER", 
  "source": "NER", 
  "instruction": "{\"instruction\": \"You are an expert in named entity recognition. Please extract entities that match the schema definition from the input. Return an empty list if the entity type does not exist. Please respond in the format of a JSON string.\", \"schema\": [\"organization\", \"person\", \"location\"], \"input\": \"Text to be analyzed\"}", 
  "output": "{\"organization\": [\"Org1\", \"Org2\"], \"person\": [], \"location\": [\"Location1\"]}"
}
```

Sources: [example/llm/OneKE.md:273-362]()

### Data Conversion

Raw data can be converted to the required format using the provided utility script:

```bash
python ie2instruction/convert_func.py \
    --src_path data/NER/sample.json \
    --tgt_path data/NER/train.json \
    --schema_path data/NER/schema.json \
    --language zh \
    --task NER \
    --split_num 6 \       
    --random_sort \
    --split train
```

Key parameters:
- `language`: Supports `zh` (Chinese) or `en` (English)
- `task`: One of `NER`, `RE`, `EE`, `EET`, `EEA`, `KG`
- `split_num`: Maximum schema entries per instruction (task-specific recommendations available)
- `split`: `train` or `test`

Sources: [example/llm/OneKE.md:297-314]()

### Fine-tuning Methods

OneKE supports two primary fine-tuning approaches:

#### LoRA Fine-tuning

For parameter-efficient fine-tuning with limited hardware:

```bash
CUDA_VISIBLE_DEVICES="0,1,2,3" torchrun --nproc_per_node=4 --master_port=1287 src/finetune.py \
    --do_train --do_eval \
    --model_name_or_path 'models/OneKE' \
    --stage 'sft' \
    --model_name 'llama' \
    --template 'llama2_zh' \
    --train_file 'data/train.json' \
    --valid_file 'data/dev.json' \
    --output_dir=${output_dir} \
    --lora_r 64 \
    --lora_alpha 64 \
    --lora_dropout 0.05 \
    --bf16 \
    --bits 4
```

#### Full Fine-tuning

For comprehensive model adaptation with sufficient compute resources:

```bash
CUDA_VISIBLE_DEVICES="0,1,2,3" torchrun --nproc_per_node=4 --master_port=1287 src/finetune.py \
    --do_train --do_eval \
    --model_name_or_path 'models/OneKE' \
    --stage 'sft' \
    --finetuning_type 'full' \
    --model_name 'llama' \
    --template 'llama2_zh' \
    --train_file 'data/train.json' \
    --valid_file 'data/dev.json'
```

Sources: [example/llm/OneKE.md:385-466]()

## Evaluation

OneKE's performance can be evaluated using the provided evaluation script:

```bash
python ie2instruction/eval_func.py \
  --path1 data/NER/processed.json \
  --task NER 
```

The evaluation reports F1 scores for each knowledge extraction task, with options to:
- Sort results by data source (`--sort_by source`)
- Evaluate specific tasks (NER, RE, EE, EET, EEA)

Sources: [example/llm/OneKE.md:468-479]()

## Task Examples and Results

### Knowledge Extraction Tasks

OneKE supports a variety of extraction tasks. Here's how they are structured:

| Task | Description | Schema | Output Format |
|------|-------------|--------|--------------|
| NER | Named Entity Recognition | List of entity types | JSON with entity types mapped to extracted entities |
| RE | Relation Extraction | List of relation types | JSON with relation instances and their arguments |
| EE | Event Extraction | List of event types with arguments | JSON with events and their arguments |
| EET | Event Type Extraction | List of event types | JSON with identified event types |
| EEA | Event Argument Extraction | List of argument roles | JSON with argument roles and values |
| KG | Knowledge Graph Construction | List of entity and relation types | JSON with entities and relations |

### Example Input-Output

**Input (NER task):**
```json
{
  "instruction": "你是专门进行实体抽取的专家。请从input中抽取出符合schema定义的实体，不存在的实体类型返回空列表。请按照JSON字符串的格式回答。",
  "schema": ["人物", "地理位置", "组织机构"],
  "input": "在这里恕弟不恭之罪，敢在尊前一诤：前人论书，每曰'字字有来历，笔笔有出处'，细读公字，何尝跳出前人藩篱，自隶变而后，直至明季，兄有何新出？"
}
```

**Output:**
```json
{"人物": [], "地理位置": [], "组织机构": []}
```

Sources: [example/llm/OneKE.md:136-178]()

## Integration with DeepKE

OneKE integrates with the broader DeepKE framework through consistent interfaces and data structures. The workflow for using OneKE within DeepKE follows this pattern:

```mermaid
flowchart LR
    InputData["Raw Text Data"] --> Preprocessing["Data Preprocessing"]
    Preprocessing --> InstructionFormation["Instruction Formation"]
    InstructionFormation --> OneKEModel["OneKE Model"]
    OneKEModel --> StructuredData["Structured Knowledge"]
    StructuredData --> DeepKEPipeline["DeepKE Downstream Tasks"]
    
    subgraph "OneKE Processing"
        InstructionFormation
        OneKEModel
    end
    
    subgraph "DeepKE Framework"
        Preprocessing
        DeepKEPipeline
    end
```

Sources: [System architecture diagrams from the provided content]

## Implementation Details

### Model Architecture

OneKE is derived from LLaMA-based architectures with optimizations for knowledge extraction tasks. The model has been specifically fine-tuned on a diverse knowledge extraction dataset to enable its multi-task, multi-domain capabilities.

### Instruction Templates

The system uses pre-defined instruction templates that can be customized for each task. Templates include:

1. Basic schema-based templates:
```json
{
  "instruction": "Task description",
  "schema": ["Type1", "Type2", ...],
  "input": "Text to analyze"
}
```

2. Schema with descriptions:
```json
{
  "instruction": "Task description",
  "schema": {
    "Type1": "Description of Type1",
    "Type2": "Description of Type2"
  },
  "input": "Text to analyze"
}
```

3. Templates with examples:
```json
{
  "instruction": "Task description",
  "schema": ["Type1", "Type2", ...],
  "example": [
    {
      "input": "Example input",
      "output": {"Type1": [...], "Type2": [...]}
    }
  ],
  "input": "Text to analyze"
}
```

Sources: [example/llm/OneKE.md:315-363]()

## Common Issues and Troubleshooting

- **vLLM Deployment**: Requires specific CUDA versions as per vLLM's documentation
- **Precision Issues**: OneKE is trained with bfloat16; using fp16 may cause problems
- **ModelScope Deployment**: Direct deployment may impact model effectiveness
- **Model Path**: Ensure correct local model path in your configurations

Sources: [example/llm/OneKE.md:480-487]()

---

# Page: Instruction-based Knowledge Extraction

# Instruction-based Knowledge Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/llm/InstructKGC/CCKS2024.md](example/llm/InstructKGC/CCKS2024.md)
- [example/llm/InstructKGC/data/EE/sample.json](example/llm/InstructKGC/data/EE/sample.json)
- [example/llm/InstructKGC/data/NER/sample.json](example/llm/InstructKGC/data/NER/sample.json)
- [example/llm/InstructKGC/data/NER/schema.json](example/llm/InstructKGC/data/NER/schema.json)
- [example/llm/InstructKGC/data/RE/sample.json](example/llm/InstructKGC/data/RE/sample.json)
- [example/llm/InstructKGC/data/RE/schema.json](example/llm/InstructKGC/data/RE/schema.json)
- [example/llm/InstructKGC/kg2instruction/README.md](example/llm/InstructKGC/kg2instruction/README.md)
- [example/llm/InstructKGC/kg2instruction/README_ZH.md](example/llm/InstructKGC/kg2instruction/README_ZH.md)
- [example/llm/InstructKGC/kg2instruction/__init__.py](example/llm/InstructKGC/kg2instruction/__init__.py)
- [example/llm/InstructKGC/kg2instruction/convert.py](example/llm/InstructKGC/kg2instruction/convert.py)
- [example/llm/InstructKGC/kg2instruction/convert_test.py](example/llm/InstructKGC/kg2instruction/convert_test.py)
- [example/llm/InstructKGC/kg2instruction/evaluate.py](example/llm/InstructKGC/kg2instruction/evaluate.py)
- [example/llm/InstructKGC/kg2instruction/schema.py](example/llm/InstructKGC/kg2instruction/schema.py)
- [example/llm/InstructKGC/kg2instruction/utils.py](example/llm/InstructKGC/kg2instruction/utils.py)

</details>



This document explains the approach for transforming traditional knowledge extraction tasks into instruction-based prompts for Large Language Models (LLMs) within the DeepKE framework. The instruction-based approach provides a unified methodology for various knowledge extraction tasks by framing them as natural language instructions that LLMs can understand and respond to.

For information about the broader LLM-based extraction approach, see [LLM-based Knowledge Extraction](#4), and for specific details about the OneKE system which implements many of these concepts, see [OneKE](#4.2).

## 1. Overview of Instruction-based Knowledge Extraction

Instruction-based knowledge extraction transforms structured information extraction tasks (such as Named Entity Recognition, Relation Extraction, and Event Extraction) into natural language instructions for LLMs. This paradigm shift leverages the reasoning capabilities and world knowledge of LLMs without requiring task-specific architectures.

The core idea is to formulate knowledge extraction as a text generation task guided by natural language instructions that specify:
1. The knowledge extraction task
2. The schema of target entities, relations, or events
3. The expected output format

This approach enables zero/few-shot learning as the model understands task requirements directly from the instruction itself.

```mermaid
flowchart LR
    subgraph "Traditional Extraction"
        Task["Specific Task Model"]
        StructData["Structured Data"]
        Labels["Label Set"]
    end
    
    subgraph "Instruction-based Extraction"
        Text["Input Text"]
        Schema["Schema Definition"]
        Format["Output Format"]
        Instruction["Natural Language Instruction"]
        LLM["Large Language Model"]
        Output["Structured Knowledge"]
    end
    
    Text --> Instruction
    Schema --> Instruction
    Format --> Instruction
    Instruction --> LLM
    LLM --> Output
```

Sources: [example/llm/InstructKGC/kg2instruction/README.md:1-33]()

## 2. The Instruction Template System

The instruction template system forms the foundation of instruction-based knowledge extraction, converting traditional structured extraction tasks into natural language instructions.

### 2.1 Template Structure

Each instruction template consists of three key components:

1. **Task Description**: A natural language description explaining the task and what the model should extract
2. **Schema Definition** (optional): A list of candidate labels (entity types, relation types, event types) 
3. **Output Format**: Specification of how the model should structure its extraction results

```mermaid
graph TD
    subgraph "Instruction Template Components"
        Instruction["Complete Instruction"]
        TaskDesc["Task Description<br/>Explains model's role and task"]
        Schema["Schema Definition<br/>Lists candidate labels"]
        Format["Output Format<br/>Defines structured output"]
    end
    
    Instruction --> TaskDesc
    Instruction --> Schema
    Instruction --> Format
    
    TaskDesc --> DescExample["Example:<br/>'You are an expert in extracting<br/>relation triples...'"]
    Schema --> SchemaExample["Example:<br/>'...with candidate relation list:<br/>['founder', 'country', 'award']...'"]
    Format --> FormatExample["Example:<br/>'...answer in the format of<br/>(Subject,Relation,Object)'"]
```

Sources: [example/llm/InstructKGC/kg2instruction/README.md:15-36](), [example/llm/InstructKGC/kg2instruction/README_ZH.md:18-25]()

### 2.2 Task-Specific Templates

DeepKE provides templates for five main knowledge extraction tasks:

| Task | Description | Template Example | Output Format |
|------|-------------|------------------|---------------|
| Named Entity Recognition (NER) | Extract entities and their types | `You are an expert specialized in entity extraction. With the candidate entity types list: {s_schema}, please extract possible entities from the input below...` | `(Entity,Entity Type)` |
| Relation Extraction (RE) | Extract relationship triples | `You are an expert in extracting relation triples. With the candidate relation list: {s_schema}, please extract the possible head entities and tail entities...` | `(Subject,Relation,Object)` |
| Event Extraction (EE) | Extract events with triggers, types and arguments | `You are a specialist in event extraction. Given the candidate event dictionary: {s_schema}, please extract any possible events...` | `(Event Trigger,Event Type,Argument1#Argument Role1;Argument2#Argument Role2)` |
| Event Type Extraction (EET) | Extract event types and triggers | `As an event analysis specialist, you need to review the input and determine possible events based on the event type directory: {s_schema}...` | `(Event Trigger,Event Type)` |
| Event Argument Extraction (EEA) | Extract arguments for specified event types | `You are an expert in event argument extraction. Given the event dictionary: {s_schema1}, and the event type and trigger words: {s_schema2}...` | `(Event Trigger,Event Type,Argument1#Argument Role1;Argument2#Argument Role2)` |

Sources: [example/llm/InstructKGC/kg2instruction/README.md:22-32](), [example/llm/InstructKGC/kg2instruction/README_ZH.md:27-38]()

## 3. Data Conversion Pipeline

The system includes utilities to transform traditional knowledge extraction datasets into instruction-based formats suitable for LLM training and inference.

### 3.1 Data Transformation Process

```mermaid
flowchart TD
    subgraph "Data Conversion Pipeline"
        Input["Input Dataset<br/>(Traditional Format)"]
        Schema["Schema File<br/>schema.json"]
        
        subgraph "Convert Process (convert.py)"
            Sampler["Sampler Creation<br/>From Schema"]
            Converter["Converter Selection<br/>(Based on Task)"]
            ConvertIE["convert_ie() Function<br/>Transforms Data"]
            Templating["Template Selection<br/>& Formatting"]
        end
        
        Output["Output Dataset<br/>(Instruction Format)"]
    end
    
    Input --> ConvertIE
    Schema --> Sampler
    Sampler --> ConvertIE
    ConvertIE --> Templating
    Templating --> Output
    
    subgraph "Task Selection"
        TaskType["Task Type<br/>(NER/RE/EE/EET/EEA)"]
        TaskType --> Converter
        Converter --> ConvertIE
    end
```

Sources: [example/llm/InstructKGC/kg2instruction/convert.py:122-174](), [example/llm/InstructKGC/kg2instruction/README.md:92-103]()

### 3.2 Example Transformation

Below is an example of how a traditional NER dataset entry is transformed into the instruction format:

**Original Format:**
```json
{
    "text": "相比之下，青岛海牛队和广州松日队的雨中之战虽然也是0∶0，但乏善可陈。",
    "entity": [
        {"entity": "广州松日队", "entity_type": "组织机构"},
        {"entity": "青岛海牛队", "entity_type": "组织机构"}
    ]
}
```

**Transformed Format:**
```json
{
    "id": "e88d2b42f8ca14af1b77474fcb18671ed3cacc0c75cf91f63375e966574bd187",
    "instruction": "请在所给文本中找出并列举['组织机构', '人物', '地理位置']提及的实体类型，不存在的类型请注明为NAN。回答应按(实体,实体类型)格式进行。",
    "input": "相比之下，青岛海牛队和广州松日队的雨中之战虽然也是0∶0，但乏善可陈。",
    "output": "(青岛海牛队,组织机构)\n(广州松日队,组织机构)\nNAN\nNAN"
}
```

Sources: [example/llm/InstructKGC/kg2instruction/README.md:186-201](), [example/llm/InstructKGC/kg2instruction/README_ZH.md:186-201](), [example/llm/InstructKGC/data/NER/sample.json:2]()

### 3.3 Schema File Format

The schema file (schema.json) defines the candidate labels for knowledge extraction tasks. Below are examples for different tasks:

**NER Schema:**
```json
["人物", "地理位置", "组织机构"]  // Entity types list
[]                            // Empty list 
{}                            // Empty dictionary
```

**RE Schema:**
```json
[]                            // Empty list
["创始人", "号", "注册资本", ...] // Relation types list
{}                            // Empty dictionary
```

**EE Schema:**
```json
["交往-感谢", "组织行为-开幕", ...]  // Event types list
["解雇方", "解约方", ...]           // Argument roles list
{"组织关系-裁员": ["裁员方", ...]}    // Event types dictionary
```

Sources: [example/llm/InstructKGC/kg2instruction/README.md:109-159](), [example/llm/InstructKGC/data/NER/schema.json](), [example/llm/InstructKGC/data/RE/schema.json]()

## 4. Implementation Details

### 4.1 Code Structure and Key Components

```mermaid
classDiagram
    class convert_py {
        +process()
        +convert_ie()
        +get_schema()
    }
    
    class convert_test_py {
        +process()
        +convert_ie()
        +split_by_num()
    }
    
    class evaluate_py {
        +evaluate()
        +normalize_answer()
    }
    
    class Sampler {
        +negative_sample()
        +read_from_file()
    }
    
    class NERConverter {
        +convert()
    }
    
    class REConverter {
        +convert()
    }
    
    class EEConverter {
        +convert()
    }
    
    class EETConverter {
        +convert()
    }
    
    class EEAConverter {
        +convert()
    }
    
    convert_py --> Sampler
    convert_py --> NERConverter
    convert_py --> REConverter
    convert_py --> EEConverter
    convert_py --> EETConverter
    convert_py --> EEAConverter
    
    convert_test_py --> Sampler
    convert_test_py --> NERConverter
    convert_test_py --> REConverter
    convert_test_py --> EEConverter
    convert_test_py --> EETConverter
    convert_test_py --> EEAConverter
    
    evaluate_py --> "eval/extracter.py"
    evaluate_py --> "eval/metrics.py"
```

Sources: [example/llm/InstructKGC/kg2instruction/convert.py](), [example/llm/InstructKGC/kg2instruction/convert_test.py](), [example/llm/InstructKGC/kg2instruction/evaluate.py]()

### 4.2 Converting Knowledge Extraction Tasks to Instructions

The `convert_ie()` function in [kg2instruction/convert.py:42-117]() handles the transformation of traditional knowledge extraction data to instruction-based format:

1. Determines instruction and output format templates (using `sample` parameter)
2. Optionally applies negative sampling
3. Processes task-specific transformations for various knowledge extraction tasks
4. Invokes the appropriate converter class to generate instruction and expected output
5. Returns the formatted instruction and output text

```mermaid
flowchart TD
    subgraph "convert_ie() Function Flow"
        InputRecord["Input Record"] --> SampleSelection["Select Template Sample"]
        SampleSelection --> NegSampling{"Apply Negative<br/>Sampling?"}
        NegSampling -->|"Yes"| AddNeg["Add Negative Examples"]
        NegSampling -->|"No"| TaskType{"Determine Task Type"}
        AddNeg --> TaskType
        
        TaskType -->|"NER"| NER["Process NER Data"]
        TaskType -->|"RE"| RE["Process RE Data"]
        TaskType -->|"EE"| EE["Process EE Data"]
        TaskType -->|"EET"| EET["Process EET Data"] 
        TaskType -->|"EEA"| EEA["Process EEA Data"]
        
        NER & RE & EE & EET & EEA --> ConverterInvoke["Invoke Appropriate Converter"]
        ConverterInvoke --> OutputFormat["Return Formatted<br/>Instruction & Output"]
    end
```

Sources: [example/llm/InstructKGC/kg2instruction/convert.py:42-117]()

### 4.3 Negative Sampling

The system supports negative sampling to improve model robustness:

- If the dataset includes labels [a, b, c, d, e, f] but a sample only contains a and b
- Negative sampling will randomly introduce other labels like c and d in the instruction
- In the output, c and d will be marked as "NAN" to indicate they don't exist in the text

This technique ensures the model properly recognizes when certain entity/relation types are absent in the text.

Sources: [example/llm/InstructKGC/kg2instruction/README.md:124-126](), [example/llm/InstructKGC/kg2instruction/README_ZH.md:124-126]()

## 5. Usage

### 5.1 Converting Training Data

```bash
python kg2instruction/convert.py \
  --src_path data/NER/sample.json \
  --tgt_path data/NER/processed.json \
  --schema_path data/NER/schema.json \
  --language zh \      # Language for conversion script and template
  --task NER \         # Task type: ['RE', 'NER', 'EE', 'EET', 'EEA']
  --sample -1 \        # Template selection (-1 for random, 0-19 for specific)
  --neg_ratio 1 \      # Ratio for negative sampling (0-1)
  --neg_schema 1 \     # Ratio of schema to include in negative sampling
  --random_sort        # Whether to randomly sort schema list in instruction
```

Sources: [example/llm/InstructKGC/kg2instruction/README.md:112-123](), [example/llm/InstructKGC/kg2instruction/README_ZH.md:112-123]()

### 5.2 Converting Test Data

```bash
python kg2instruction/convert_test.py \
  --src_path data/NER/sample.json \
  --tgt_path data/NER/processed.json \
  --schema_path data/NER/schema.json \
  --language zh \
  --task NER \
  --sample 0 \
  --schema_num 4       # For schema splitting (if schema_num=4, each data point will
                       # be split into multiple test data with 4 schema labels each)
```

Sources: [example/llm/InstructKGC/kg2instruction/README.md:172-181](), [example/llm/InstructKGC/kg2instruction/README_ZH.md:172-181]()

### 5.3 Evaluating Model Output

The system includes utilities to convert LLM text outputs back into structured format and calculate F1 scores:

```bash
python kg2instruction/evaluate.py \
  --standard_path data/NER/processed.json \
  --submit_path data/NER/processed.json \
  --task NER \
  --language zh
```

Sources: [example/llm/InstructKGC/kg2instruction/README.md:264-272](), [example/llm/InstructKGC/kg2instruction/README_ZH.md:264-272]()

## 6. Integration with LLM-based Knowledge Extraction

The instruction-based approach integrates seamlessly with the broader DeepKE-LLM framework. An example of complete inference workflow with OneKE model:

```mermaid
flowchart TB
    subgraph "Instruction-based Extraction Flow"
        RawData["Raw Text Data"]
        Schema["Entity/Relation Schema"]
        
        subgraph "Instruction Preparation"
            KG2Instruction["kg2instruction<br/>Conversion Tools"]
            JSON["JSON-formatted<br/>Instruction"]
        end
        
        subgraph "LLM Processing"
            OneKE["OneKE LLM Model"]
            Response["Structured Response"]
        end
        
        subgraph "Post-Processing"
            Evaluator["Result Evaluation<br/>evaluate.py"]
            KG["Knowledge Graph<br/>Construction"]
        end
    end
    
    RawData --> KG2Instruction
    Schema --> KG2Instruction
    KG2Instruction --> JSON
    JSON --> OneKE
    OneKE --> Response
    Response --> Evaluator
    Response --> KG
```

Sources: [example/llm/InstructKGC/CCKS2024.md:112-176]()

### 6.1 Example Inference with OneKE

```python
import json
import torch
from transformers import AutoConfig, AutoTokenizer, AutoModelForCausalLM, GenerationConfig, BitsAndBytesConfig

# Create instruction using the instruction-based format
instruction = json.dumps({
    "instruction": "你是一个图谱实体知识结构化专家...",
    "schema": [...],  # Entity/relation types
    "input": "周杰伦（Jay Chou），1979年1月18日出生于台湾省新北市..."
}, ensure_ascii=False)

# Format for model input
system_prompt = '<<SYS>>\nYou are a helpful assistant. 你是一个乐于助人的助手。\n<</SYS>>\n\n'
formatted_input = '[INST] ' + system_prompt + instruction + '[/INST]'

# Generate structured output using OneKE
input_ids = tokenizer.encode(formatted_input, return_tensors="pt").to(device)
generation_output = model.generate(input_ids=input_ids, ...)
output = tokenizer.decode(generation_output[input_length:], skip_special_tokens=True)
```

Sources: [example/llm/InstructKGC/CCKS2024.md:128-176]()

## 7. Conclusion

Instruction-based knowledge extraction represents a significant advancement in the DeepKE framework, enabling a unified approach to extract structured knowledge using LLMs. By converting traditional information extraction tasks into natural language instructions, this approach leverages the reasoning capabilities and world knowledge of LLMs while maintaining a structured output format suitable for knowledge graph construction.

The key advantages of this approach include:
- Unified methodology for diverse knowledge extraction tasks
- Flexibility to handle different schemas through instruction modification
- Support for zero/few-shot learning without task-specific fine-tuning
- Integration with existing LLM models like OneKE

For comprehensive implementation details, refer to the source code in the `example/llm/InstructKGC/kg2instruction` directory.

Sources: [example/llm/InstructKGC/kg2instruction/README.md](), [example/llm/InstructKGC/CCKS2024.md]()

---

# Page: In-Context Learning & Data Augmentation

# In-Context Learning & Data Augmentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/llm/CodeKGC/README.md](example/llm/CodeKGC/README.md)
- [example/llm/CodeKGC/README_CN.md](example/llm/CodeKGC/README_CN.md)
- [example/llm/LLMICL/README.md](example/llm/LLMICL/README.md)
- [example/llm/LLMICL/README_CN.md](example/llm/LLMICL/README_CN.md)
- [example/llm/LLMICL/conf/config.yaml](example/llm/LLMICL/conf/config.yaml)
- [example/llm/LLMICL/conf/run.yaml](example/llm/LLMICL/conf/run.yaml)
- [example/llm/LLMICL/run.py](example/llm/LLMICL/run.py)
- [example/llm/UnleashLLMRE/LLM.png](example/llm/UnleashLLMRE/LLM.png)
- [example/llm/UnleashLLMRE/README.md](example/llm/UnleashLLMRE/README.md)
- [example/llm/UnleashLLMRE/README_CN.md](example/llm/UnleashLLMRE/README_CN.md)
- [example/llm/UnleashLLMRE/gpt3DA.py](example/llm/UnleashLLMRE/gpt3DA.py)
- [example/llm/UnleashLLMRE/gpt3ICL.py](example/llm/UnleashLLMRE/gpt3ICL.py)
- [example/re/few-shot/DA/DA.py](example/re/few-shot/DA/DA.py)
- [example/re/few-shot/DA/README.md](example/re/few-shot/DA/README.md)
- [example/re/few-shot/DA/merge_dataset.py](example/re/few-shot/DA/merge_dataset.py)

</details>



This page documents the In-Context Learning (ICL) and Data Augmentation (DA) capabilities in DeepKE. These techniques enable few-shot learning and data enhancement for information extraction tasks, particularly valuable in low-resource scenarios.

For information about general LLM-based knowledge extraction, see [LLM-based Knowledge Extraction](#4).

## Introduction

In-Context Learning allows Large Language Models (LLMs) to perform tasks by learning from examples provided in the prompt without updating model parameters. Data Augmentation techniques enhance training data by creating variations or generating new examples.

DeepKE implements both approaches to address the challenge of limited labeled data in knowledge extraction tasks.

## In-Context Learning

### Architecture and Workflow

```mermaid
flowchart TD
    Input["Input Text"] --> PreprocessExamples["Prepare Examples (preprocess.py)"]
    PreprocessExamples --> BuildPrompt["Build Prompt (IEPrompt.build_prompt)"]
    BuildPrompt --> LLM["Call LLM API (IEPrompt.get_openai_result)"]
    LLM --> ParseResponse["Parse Response"]
    ParseResponse --> Result["Extraction Result"]
    
    subgraph "Example Storage (data/*.json)"
        NER_Ex["ner_en.json/ner_ch.json"]
        RE_Ex["re_en.json/re_ch.json"]
        EE_Ex["ee_en.json/ee_ch.json"]
        RTE_Ex["rte_en.json/rte_ch.json"]
        DA_Ex["da_en.json/da_ch.json"]
    end
    
    subgraph "Configuration (conf/run.yaml)"
        Task["task"]
        Language["language"]
        Engine["engine"]
        API_Key["api_key"]
        Zero_Shot["zero_shot"]
        Text_Input["text_input"]
        Custom_Instruction["instruction"]
        Domain["domain"]
        Labels["labels"]
    end
    
    PreprocessExamples -.-> NER_Ex & RE_Ex & EE_Ex & RTE_Ex & DA_Ex
    Task & Language & Engine & API_Key & Zero_Shot & Text_Input & Custom_Instruction & Domain & Labels -.-> BuildPrompt
```

Sources: [example/llm/LLMICL/run.py:13-60](), [example/llm/LLMICL/README.md:1-38]()

### Supported Tasks

DeepKE's ICL supports the following information extraction tasks:

| Task | Description | Output Format |
|:-----|:------------|:--------------|
| NER | Named Entity Recognition | `[{'E': 'EntityType', 'W': 'EntityText'}, ...]` |
| RE | Relation Extraction | Relation label (e.g., "works_for") |
| EE | Event Extraction | `event_list: [event_type: [arguments: [role: X, argument: Y], ...]]` |
| RTE | Relational Triple Extraction | `[[head, relation, tail], ...]` |

Sources: [example/llm/LLMICL/README.md:51-59]()

### Prompt Types

DeepKE implements various prompt formats for ICL:

1. **Text Prompt**: Basic format with input-output examples
2. **Text Prompt with Schema**: Adds entity/relation type information
3. **Instruct Prompt**: Includes task instructions
4. **Instruct Prompt with Schema**: Combines instructions with schema

Example relation extraction prompt with schema:
```
Given a context, a pair of head and tail entities in the context, decide the relationship between the head and tail entities from candidate relations.

Context: The Dutch newspaper Brabants Dagblad said the boy was probably from Tilburg in the southern Netherlands and that he had been on safari in South Africa with his mother Trudy, 41, father Patrick, 40, and brother Enzo, 11.
The relation between person 'mother Trudy' and person 'the boy' in the context is parents.

Context: [Input text]
The relation between [head_type] '[head_entity]' and [tail_type] '[tail_entity]' in the context is [?]
```

Sources: [example/llm/UnleashLLMRE/README.md:30-36](), [example/llm/UnleashLLMRE/gpt3ICL.py:119-143]()

### Configuration

ICL is configured through YAML files in the `example/llm/LLMICL/conf/` directory:

```yaml
task: "rte"                 # Task type [ner, re, ee, rte, da]
language: "en"              # Language ["en", "ch"]
engine: "text-davinci-003"  # LLM engine name
api_key: ""                 # OpenAI API key
text_input: ""              # Input text
zero_shot: True             # Whether to use zero-shot mode
instruction: None           # Custom instruction (optional)
data_path: ""               # Path to examples data
domain: ""                  # Domain of the text (optional)
labels: None                # Entity or relation type labels (optional)
```

For relation extraction, additional parameters are needed:
```yaml
head_entity: ""             # Head entity text
head_type: ""               # Head entity type
tail_entity: ""             # Tail entity text
tail_type: ""               # Tail entity type
```

Sources: [example/llm/LLMICL/conf/run.yaml:1-14](), [example/llm/LLMICL/README.md:10-36]()

## Data Augmentation

DeepKE implements two data augmentation approaches:

1. **Traditional NLP-based methods**: Create variations through text transformations
2. **LLM-based generation**: Generate new examples using large language models

### Traditional DA Techniques

### Workflow

```mermaid
flowchart TD
    OriginalData["Original Dataset"] --> SplitText["Split Text Components (DA.py:99-107)"]
    SplitText --> ApplyAugmentation["Apply Augmentation Method (DA.py:113-127)"]
    ApplyAugmentation --> MergeComponents["Merge Components (DA.py:130-147)"]
    MergeComponents --> FilterSamples["Filter Invalid Samples"]
    FilterSamples --> RemoveDuplicates["Remove Duplicates (merge_dataset.py)"]
    RemoveDuplicates --> AugmentedData["Augmented Dataset"]
    
    subgraph "Text Components"
        Sent1["sent1 (before head entity)"]
        Ent1["ent1 (head entity)"]
        Sent2["sent2 (between entities)"]
        Ent2["ent2 (tail entity)"]
        Sent3["sent3 (after tail entity)"]
    end
    
    subgraph "Augmentation Methods"
        Word2Vec["Word2Vec (word substitution)"]
        TFIDF["TF-IDF (word substitution)"]
        BERT["BERT (contextual substitution)"]
        RoBERTa["RoBERTa (contextual substitution)"]
        RandomSwap["Random Word Swap"]
        Synonym["Synonym Replacement"]
    end
    
    SplitText -.-> Sent1 & Ent1 & Sent2 & Ent2 & Sent3
    ApplyAugmentation -.-> Word2Vec & TFIDF & BERT & RoBERTa & RandomSwap & Synonym
```

Sources: [example/re/few-shot/DA/DA.py:36-146](), [example/re/few-shot/DA/README.md:10-46]()

#### Supported Methods

For English (using nlpaug):
- Word2Vec-based word substitution
- TF-IDF-based substitution
- Contextual word embeddings using BERT or RoBERTa
- Random word swapping
- WordNet synonym replacement

For Chinese (using nlpcda):
- Synonym replacement

These methods can be applied to different parts of the text: contexts, entities, or both.

Sources: [example/re/few-shot/DA/DA.py:68-86](), [example/re/few-shot/DA/README.md:12-15]()

#### Configuration

Traditional DA is configured through command-line arguments:

```bash
python DA.py \
    -i train.txt \               # Input file path
    -o aug \                     # Output directory
    -lan en \                    # Language (en, cn)
    -l sent1 sent2 sent3 \       # Text locations to augment
    -d word_embedding_bert \     # DA method
    -mn bert-base-uncased \      # Model name
    -cr 0.3                      # Change rate (0-1)
```

Sources: [example/re/few-shot/DA/README.md:18-44]()

### LLM-based Data Augmentation

LLM-based DA leverages large language models to generate entirely new examples based on existing ones.

#### Workflow

```mermaid
flowchart TD
    FewShotExamples["Few-shot Examples"] --> CreatePrompt["Create Prompt (gpt3DA.py:72-78)"]
    CreatePrompt --> AddExamples["Add K-shot Examples (gpt3DA.py:74-77)"]
    AddExamples --> RequestGeneration["Request LLM Generation (gpt3DA.py:79-84)"]
    RequestGeneration --> ProcessResponse["Process Response (gpt3DA.py:86-191)"]
    ProcessResponse --> ExtractTriples["Extract Valid Examples"]
    ExtractTriples --> AugmentedData["Augmented Dataset"]
    
    subgraph "Prompt Construction"
        DataFormat["Data Structure Description"]
        EntityTypes["Entity Type Definitions"]
        RelationInfo["Relation Description"]
        ExampleFormat["Example Format"]
        DemoExamples["Demonstration Examples"]
        GenerationRequest["Generation Request"]
    end
    
    subgraph "Response Processing"
        ExtractFields["Extract Context, Entities, Types"]
        ValidateTypes["Validate Entity Types"]
        FindPositions["Find Entity Positions in Text"]
        CreateSample["Create Sample with Metadata"]
    end
    
    CreatePrompt -.-> DataFormat & EntityTypes & RelationInfo & ExampleFormat & DemoExamples & GenerationRequest
    ProcessResponse -.-> ExtractFields & ValidateTypes & FindPositions & CreateSample
```

Sources: [example/llm/UnleashLLMRE/gpt3DA.py:32-191](), [example/llm/UnleashLLMRE/README.md:57-75]()

#### Example Prompt Template

```
One sample in relation extraction datasets consists of a relation, a context, a pair of head and tail entities in the context and their entity types. 

The head entity has the relation with the tail entity and entities are pre-categorized as the following types: URL, LOCATION, IDEOLOGY, CRIMINAL CHARGE, TITLE, STATE OR PROVINCE, DATE, PERSON, NUMBER, CITY, DURATION, CAUSE OF DEATH, COUNTRY, NATIONALITY, RELIGION, ORGANIZATION, MISCELLANEOUS. 

Here are some samples for relation 'org:founded_by':

Relation: org:founded_by. Context: Talansky is also the US contact for the New Jerusalem Foundation, an organization founded by Olmert while he was Jerusalem's mayor. Head Entity: New Jerusalem Foundation. Head Type: ORGANIZATION. Tail Entity: Olmert. Tail Type: PERSON.

[Additional examples...]

Generate more samples for the relation 'org:founded_by'.
```

Sources: [example/llm/LLMICL/README.md:82-104](), [example/llm/UnleashLLMRE/gpt3DA.py:59-68]()

#### Configuration

For LLM-based DA in LLMICL:

```yaml
task: "da"                       # Set to "da" for data augmentation
text_input: "org:founded_by"     # Relation label to augment
zero_shot: False                 # Use few-shot examples
labels: ["PERSON", "ORGANIZATION"] # Optional entity labels
```

For LLM-based DA in UnleashLLMRE:

```bash
python gpt3DA.py \
    --api_key YOUR_API_KEY \
    --demo_path path/to/examples.json \
    --output_dir output_directory \
    --dataset tacred \
    --k 3                        # k-shot demonstrations
```

Sources: [example/llm/LLMICL/README.md:66-69](), [example/llm/UnleashLLMRE/README.md:62-74]()

## Integration with DeepKE

```mermaid
flowchart TD
    LimitedData["Limited Labeled Data"] --> DataAugmentationPath["Data Augmentation Path"]
    LimitedData --> InContextPath["In-Context Learning Path"]
    
    DataAugmentationPath --> TraditionalDA["Traditional DA (example/re/few-shot/DA)"]
    DataAugmentationPath --> LLMDA["LLM-based DA (gpt3DA.py)"]
    
    TraditionalDA --> EnhancedData["Enhanced Training Data"]
    LLMDA --> EnhancedData
    
    EnhancedData --> ModelTraining["Model Training"]
    ModelTraining --> TrainedModel["Trained DeepKE Model"]
    
    InContextPath --> PreprocessExamples["Prepare ICL Examples"]
    PreprocessExamples --> PromptConstruction["Construct LLM Prompt"]
    PromptConstruction --> CallLLM["Call LLM API"]
    CallLLM --> ParseResponse["Parse LLM Response"]
    
    TrainedModel --> Inference["Inference"]
    ParseResponse --> Inference
    
    Inference --> ExtractionResults["Knowledge Extraction Results"]
```

Sources: [example/llm/UnleashLLMRE/README.md:9-15](), [example/llm/LLMICL/README.md:39-60]()

Benefits of these techniques:

1. **Traditional DA**: Improves model performance by 2-5% in few-shot settings
2. **LLM-based DA**: Can improve F1 scores by 5-10% in few-shot settings
3. **ICL**: Enables zero/few-shot extraction without model training

## Performance

Performance example for ICL in Relational Triple Extraction (5-shot, CCKS2023 dataset with ChatGPT):

| Metric | Result |
| :----: | :----: |
| F1 | 0.3995 |
| Rouge-2 | 0.7730 |
| Overall Score | 0.5863 |

Sources: [example/llm/LLMICL/README.md:192-201]()

## Usage Examples

### In-Context Learning Example

```bash
# Configure run.yaml
task: "rte"
language: "ch"
engine: "gpt-3.5-turbo"
api_key: "your-api-key"
text_input: "2006年，弗雷泽出战中国天津举行的女子水球世界杯，协助国家队夺得冠军。"
zero_shot: False
instruction: "使用自然语言抽取三元组..."

# Run ICL
python run.py
```

Example output:
```
[[弗雷泽, 获奖, 铜牌], [女子水球世界杯, 举办地点, 天津], [弗雷泽, 属于, 国家队], ...]
```

Sources: [example/llm/LLMICL/README.md:176-190]()

### Data Augmentation Example

For traditional DA:

```bash
# Generate augmented samples
python DA.py -i train.txt -o aug -d word_embedding_bert -mn bert-base-uncased -l sent1 sent2 sent3

# Merge original and augmented data
python merge_dataset.py -i train.txt aug/aug.txt -o aug/merge.txt
```

For LLM-based DA:

```bash
# Using UnleashLLMRE
python gpt3DA.py --api_key YOUR_KEY --demo_path demo.json --output_dir output --dataset tacred --k 3

# Using LLMICL with run.yaml configuration
task: "da"
text_input: "org:founded_by"
zero_shot: False

python run.py
```

Sources: [example/re/few-shot/DA/README.md:47-77](), [example/llm/UnleashLLMRE/README.md:62-74]()

---

# Page: Standard Knowledge Extraction Models

# Standard Knowledge Extraction Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README_CNSCHEMA.md](README_CNSCHEMA.md)
- [README_CNSCHEMA_CN.md](README_CNSCHEMA_CN.md)
- [example/ae/standard/README.md](example/ae/standard/README.md)
- [example/ae/standard/README_CN.md](example/ae/standard/README_CN.md)
- [example/ae/standard/conf/model/lm.yaml](example/ae/standard/conf/model/lm.yaml)
- [example/ae/standard/predict.py](example/ae/standard/predict.py)
- [example/ae/standard/run.py](example/ae/standard/run.py)
- [example/ner/standard/README.md](example/ner/standard/README.md)
- [example/ner/standard/README_CN.md](example/ner/standard/README_CN.md)
- [example/ner/standard/run_bert.py](example/ner/standard/run_bert.py)
- [example/ner/standard/w2ner/README.md](example/ner/standard/w2ner/README.md)
- [example/ner/standard/w2ner/README_CN.md](example/ner/standard/w2ner/README_CN.md)
- [example/re/prepare-data/README.md](example/re/prepare-data/README.md)
- [example/re/prepare-data/README_CN.md](example/re/prepare-data/README_CN.md)
- [example/re/prepare-data/ds_label_data.py](example/re/prepare-data/ds_label_data.py)
- [example/re/standard/README.md](example/re/standard/README.md)
- [example/re/standard/README_CN.md](example/re/standard/README_CN.md)
- [example/re/standard/conf/config.yaml](example/re/standard/conf/config.yaml)
- [example/re/standard/conf/model/lm.yaml](example/re/standard/conf/model/lm.yaml)
- [example/re/standard/conf/train.yaml](example/re/standard/conf/train.yaml)
- [example/re/standard/predict.py](example/re/standard/predict.py)
- [example/re/standard/run.py](example/re/standard/run.py)
- [pics/architectures.png](pics/architectures.png)
- [pics/logo.png](pics/logo.png)
- [pics/logo_cnschema.png](pics/logo_cnschema.png)
- [pics/logo_zju_klab.png](pics/logo_zju_klab.png)
- [src/deepke/attribution_extraction/standard/tools/dataset.py](src/deepke/attribution_extraction/standard/tools/dataset.py)
- [src/deepke/attribution_extraction/standard/utils/nnUtils.py](src/deepke/attribution_extraction/standard/utils/nnUtils.py)
- [src/deepke/relation_extraction/standard/tools/dataset.py](src/deepke/relation_extraction/standard/tools/dataset.py)
- [src/deepke/relation_extraction/standard/utils/nnUtils.py](src/deepke/relation_extraction/standard/utils/nnUtils.py)

</details>



This page documents the traditional knowledge extraction models implemented in DeepKE for tasks including Named Entity Recognition (NER), Relation Extraction (RE), and Attribute Extraction (AE). These standard models are designed for scenarios with sufficient labeled data, as opposed to the few-shot learning approaches covered in other sections or the LLM-based approaches in [LLM-based Knowledge Extraction](#4).

## Model Overview

DeepKE's standard knowledge extraction modules provide multiple model architectures for each extraction task. These models range from traditional neural network approaches (CNN, RNN) to transformer-based architectures, allowing users to select the most appropriate model for their specific requirements.

```mermaid
flowchart LR
    subgraph "Standard Knowledge Extraction Models"
        NER["Named Entity Recognition"]
        RE["Relation Extraction"]
        AE["Attribute Extraction"]
    end
    
    subgraph "NER Models"
        BiLSTM-CRF
        BERT-NER["BERT for NER"]
        W2NER
    end
    
    subgraph "RE Models"
        CNN/PCNN
        BiLSTM-RE["BiLSTM for RE"]
        Transformer-RE["Transformer"]
        GCN["Graph Convolutional Network"]
        Capsule
        BERT-RE["BERT for RE"]
    end
    
    subgraph "AE Models"
        CNN-AE["CNN/PCNN"]
        BiLSTM-AE["BiLSTM"]
        Transformer-AE["Transformer"]
        GCN-AE["GCN"]
        Capsule-AE["Capsule"]
        BERT-AE["BERT"]
    end
    
    NER --- BiLSTM-CRF & BERT-NER & W2NER
    RE --- CNN/PCNN & BiLSTM-RE & Transformer-RE & GCN & Capsule & BERT-RE
    AE --- CNN-AE & BiLSTM-AE & Transformer-AE & GCN-AE & Capsule-AE & BERT-AE
```

Sources:
- [example/ner/standard/README.md](example/ner/standard/README.md)
- [example/re/standard/README.md](example/re/standard/README.md)
- [example/ae/standard/README.md](example/ae/standard/README.md)

## Common Architecture and Workflow

All standard knowledge extraction models in DeepKE follow a similar workflow despite their architectural differences:

```mermaid
flowchart LR
    subgraph "DeepKE Standard Extraction Pipeline"
        direction LR
        Data[("Raw Text Data")] --> Preprocess["Data Preprocessing"]
        Preprocess --> Features["Feature Representation"]
        Features --> Training["Model Training"]
        Features --> Inference["Model Inference"]
        Training --> Model[("Trained Model")]
        Model --> Inference
        Inference --> Extraction["Extraction Results"]
        
        subgraph "Model Architectures"
            Traditional["Traditional Neural Networks"]
            PLM["Pre-trained Language Models"]
        end
        
        Traditional -.- CNN & RNN & GCN & Capsule
        PLM -.- BERT
        
        Training --- Model_Selection["Model Selection"]
        Model_Selection --- Traditional & PLM
    end
    
    style Data fill:#f9f9f9,stroke:#333
    style Model fill:#f9f9f9,stroke:#333
```

Sources:
- [example/re/standard/run.py](example/re/standard/run.py)
- [example/ner/standard/run_bert.py](example/ner/standard/run_bert.py)
- [example/ae/standard/run.py](example/ae/standard/run.py)

### Key Components

1. **Data Preprocessing**: Converts raw text into formats suitable for model input, including tokenization and feature extraction
2. **Feature Representation**: Transforms preprocessed data into tensor representations
3. **Model Selection**: Allows users to choose from various architectures
4. **Training/Inference**: Trains models on labeled data or uses trained models for extraction
5. **Extraction Results**: Outputs structured information (entities, relations, or attributes)

## Named Entity Recognition (NER) Models

Named Entity Recognition identifies and classifies named entities (like persons, organizations, locations) in text. DeepKE provides three main architectures for standard NER:

### BiLSTM-CRF

The BiLSTM-CRF model combines bidirectional LSTM with Conditional Random Fields for sequence labeling. This architecture is particularly effective for capturing contextual information and enforcing valid tag sequences.

```mermaid
flowchart TD
    subgraph "BiLSTM-CRF Architecture"
        direction TB
        Input["Input Text"] --> Embedding["Word Embedding"]
        Embedding --> BiLSTM["Bidirectional LSTM"]
        BiLSTM --> CRF["Conditional Random Field"]
        CRF --> Output["Entity Tags"]
    end
```

Sources:
- [src/deepke/name_entity_re/standard/models/BiLSTM_CRF.py](src/deepke/name_entity_re/standard/models/BiLSTM_CRF.py)
- [example/ner/standard/README_CN.md](example/ner/standard/README_CN.md)

### BERT-based NER

The BERT-based NER model fine-tunes the pre-trained BERT model for token classification. It leverages the contextual representations from BERT and adds a classification layer for NER tagging.

```mermaid
flowchart TD
    subgraph "BERT-based NER Architecture"
        direction TB
        Input["Input Text"] --> Tokenizer["BERT Tokenizer"]
        Tokenizer --> BERT["BERT Encoder"]
        BERT --> Classification["Token Classification Layer"]
        Classification --> Output["Entity Tags"]
    end
```

Sources:
- [example/ner/standard/run_bert.py](example/ner/standard/run_bert.py)
- [src/deepke/name_entity_re/standard/models/InferBert.py](src/deepke/name_entity_re/standard/models/InferBert.py)

### W2NER

W2NER (Word-to-Word Named Entity Recognition) is a novel approach that models NER as word-word relation classification. It can handle flat, nested, and discontinuous entities simultaneously.

```mermaid
flowchart TD
    subgraph "W2NER Architecture"
        direction TB
        Input["Input Text"] --> Embedding["Word Embedding"]
        Embedding --> Encoder["Encoder Layer"]
        Encoder --> BiaffineLayer["Biaffine Layer"]
        BiaffineLayer --> RelationMatrix["Word-Word Relation Matrix"]
        RelationMatrix --> Decoder["Entity Decoder"]
        Decoder --> Entities["Extracted Entities"]
    end
```

Sources:
- [example/ner/standard/w2ner/README.md](example/ner/standard/w2ner/README.md)
- [example/ner/standard/w2ner/README_CN.md](example/ner/standard/w2ner/README_CN.md)

### Performance Comparison

| Model | Precision | Recall | F1 Score | Inference Speed (People's Daily) |
|-------|-----------|--------|----------|----------------------------------|
| BERT  | 91.15%    | 93.68% | 92.40%   | 106s                             |
| BiLSTM-CRF | 92.11% | 88.56% | 90.29% | 39s                             |
| W2NER | 96.76%    | 96.11% | 96.43%   | -                                |

Sources:
- [example/ner/standard/README.md](example/ner/standard/README.md)

## Relation Extraction (RE) Models

Relation Extraction identifies semantic relationships between entities in text. DeepKE supports several architectures for standard RE:

### CNN/PCNN

The CNN/PCNN model uses convolutional neural networks to capture local features for relation extraction. PCNN (Piecewise CNN) divides the sentence into three segments based on the positions of the two entities, applying pooling separately to better capture entity-specific information.

```mermaid
flowchart TD
    subgraph "CNN/PCNN Architecture"
        direction TB
        Input["Input Text + Entity Positions"] --> Embedding["Word Embedding + Position Embedding"]
        Embedding --> Convolution["Convolution Layers"]
        Convolution --> Pooling["(Piecewise) Max Pooling"]
        Pooling --> FC["Fully Connected Layers"]
        FC --> Output["Relation Classification"]
    end
```

Sources:
- [example/re/standard/predict.py:90-102](example/re/standard/predict.py:90-102)

### BiLSTM

The BiLSTM model uses bidirectional LSTM to capture sequential information for relation extraction, effectively modeling long-distance dependencies between entities.

```mermaid
flowchart TD
    subgraph "BiLSTM Architecture"
        direction TB
        Input["Input Text + Entity Positions"] --> Embedding["Word Embedding + Position Embedding"]
        Embedding --> BiLSTM["Bidirectional LSTM"]
        BiLSTM --> Attention["Attention Mechanism"]
        Attention --> FC["Fully Connected Layers"]
        FC --> Output["Relation Classification"]
    end
```

Sources:
- [example/re/standard/predict.py:90-102](example/re/standard/predict.py:90-102)

### GCN

The GCN model leverages Graph Convolutional Networks to model dependency parsing trees, capturing syntactic information for relation extraction.

```mermaid
flowchart TD
    subgraph "GCN Architecture"
        direction TB
        Input["Input Text + Entity Positions"] --> Embedding["Word Embedding + Position Embedding"]
        Embedding --> DependencyParsing["Dependency Parsing"]
        DependencyParsing --> AdjacencyMatrix["Adjacency Matrix"]
        AdjacencyMatrix --> GCNLayers["GCN Layers"]
        GCNLayers --> Pooling["Pooling"]
        Pooling --> FC["Fully Connected Layers"]
        FC --> Output["Relation Classification"]
    end
```

Sources:
- [example/re/standard/predict.py:90-102](example/re/standard/predict.py:90-102)
- [example/re/standard/README.md:73-74](example/re/standard/README.md:73-74)

### Transformer and Capsule

DeepKE also supports Transformer and Capsule networks for relation extraction:

- **Transformer** uses self-attention mechanisms to capture contextual relationships
- **Capsule Networks** model hierarchical relationships between features using dynamic routing

### Pre-trained Language Models (BERT)

The BERT-based RE model fine-tunes pre-trained language models for relation classification.

```mermaid
flowchart TD
    subgraph "BERT for Relation Extraction"
        direction TB
        Input["Input Text + Entity Markers"] --> Tokenizer["BERT Tokenizer"]
        Tokenizer --> BERT["BERT Encoder"]
        BERT --> Pooling["Pooled Representation"]
        Pooling --> FC["Fully Connected Layers"]
        FC --> Output["Relation Classification"]
    end
```

Sources:
- [example/re/standard/conf/model/lm.yaml](example/re/standard/conf/model/lm.yaml)
- [example/re/standard/predict.py:101-102](example/re/standard/predict.py:101-102)

## Attribute Extraction (AE) Models

Attribute Extraction identifies descriptive properties of entities. DeepKE supports similar model architectures for AE as it does for RE:

### Supported Architectures

- CNN/PCNN
- BiLSTM
- Transformer
- GCN
- Capsule
- Pre-trained Language Models (BERT)

The implementation of these models for attribute extraction follows a similar pattern to relation extraction, but with a focus on entity-attribute pairs rather than entity-entity relationships.

```mermaid
flowchart TD
    subgraph "Attribute Extraction Architecture"
        direction TB
        Input["Input Text + Entity Position + Attribute Value Position"] --> Embedding["Word & Position Embedding"]
        Embedding --> ModelEncoder["Model Encoder (CNN/RNN/Transformer/GCN/Capsule/BERT)"]
        ModelEncoder --> Representation["Contextual Representation"]
        Representation --> Classification["Attribute Classification"]
        Classification --> Output["Attribute Type"]
    end
```

Sources:
- [example/ae/standard/predict.py:90-97](example/ae/standard/predict.py:90-97)
- [example/ae/standard/run.py:35-42](example/ae/standard/run.py:35-42)

## Data Processing and Configuration

### Data Formats and Preprocessing

DeepKE supports various data formats including JSON, CSV, and TXT. The preprocessing pipeline includes:

1. Text tokenization
2. Entity/position marking
3. Feature extraction
4. Conversion to tensor format

For standard NER:
```
Text: "张冬梅，女，汉族，1968年2月生，河南淇县人"
Label: [('张', 'B-PER'), ('冬', 'I-PER'), ('梅', 'I-PER'), ('，', 'O'), ('女', 'O'), ('，', 'O'), ('汉', 'B-NATION'), ('族', 'I-NATION'), ...]
```

For standard RE:
```
{
  "sentence": "歌曲《人生长路》出自刘德华国语专辑《男人的爱》，由李泉作词作曲，2001年出行发版",
  "head": "男人的爱",
  "tail": "人生长路",
  "relation": "所属专辑"
}
```

Sources:
- [example/ner/standard/predict.py](example/ner/standard/predict.py)
- [example/re/standard/predict.py:45-78](example/re/standard/predict.py:45-78)
- [src/deepke/relation_extraction/standard/tools/dataset.py](src/deepke/relation_extraction/standard/tools/dataset.py)

### Configuration System

DeepKE uses Hydra for configuration management, allowing users to easily customize model parameters:

```mermaid
flowchart LR
    subgraph "Configuration System"
        direction LR
        ConfigFiles["Configuration Files (.yaml)"] --> Hydra["Hydra Configuration Manager"]
        Hydra --> ModelConfig["Model Configuration"]
        Hydra --> TrainingConfig["Training Configuration"]
        Hydra --> DataConfig["Data Processing Configuration"]
        
        ModelConfig --> ModelSelection["Model Selection & Parameters"]
        TrainingConfig --> TrainingParameters["Learning Rate, Batch Size, etc."]
        DataConfig --> DataParameters["Preprocessing Parameters"]
        
        ModelSelection & TrainingParameters & DataParameters --> Pipeline["DeepKE Pipeline"]
    end
```

Sources:
- [example/re/standard/conf/config.yaml](example/re/standard/conf/config.yaml)
- [example/re/standard/conf/train.yaml](example/re/standard/conf/train.yaml)
- [example/re/standard/conf/model/lm.yaml](example/re/standard/conf/model/lm.yaml)

### Key Configuration Parameters

**Model Configuration**:
- `model_name`: Model architecture to use (cnn, rnn, transformer, capsule, gcn, lm)
- `lm_file`: Path to pre-trained language model (for lm model)
- `hidden_size`: Hidden dimension size
- `dropout`: Dropout rate

**Training Configuration**:
- `batch_size`: Number of samples per batch
- `learning_rate`: Learning rate for optimization
- `epoch`: Number of training epochs
- `early_stopping_patience`: Patience for early stopping

**Data Configuration**:
- `chinese_split`: Whether to perform Chinese word segmentation
- `max_seq_length`: Maximum sequence length
- `pos_limit`: Position embedding limit

Sources:
- [example/re/standard/conf/train.yaml](example/re/standard/conf/train.yaml)
- [example/re/standard/conf/model/lm.yaml](example/re/standard/conf/model/lm.yaml)

## Usage Examples

### Training a Model

To train a standard model, users can run the corresponding script with their desired configuration:

For NER:
```bash
# Train BERT-based NER model
python run_bert.py

# Train BiLSTM-CRF model
python run_lstmcrf.py

# Train W2NER model
cd w2ner
python run.py
```

For RE/AE:
```bash
# Train relation/attribute extraction model
python run.py
```

The training process includes:
1. Data preprocessing
2. Model initialization
3. Training loop with validation
4. Early stopping based on validation performance
5. Model saving

Sources:
- [example/ner/standard/README.md:82-102](example/ner/standard/README.md:82-102)
- [example/re/standard/README.md:49-59](example/re/standard/README.md:49-59)
- [example/ae/standard/README.md:50-59](example/ae/standard/README.md:50-59)

### Inference with Trained Models

To perform inference with trained models:

```bash
# Predict with trained model
python predict.py
```

The prediction process includes:
1. Loading the trained model
2. Preprocessing input text
3. Model inference
4. Post-processing output to obtain structured information

For example, in relation extraction:
```
Input: "歌曲《人生长路》出自刘德华国语专辑《男人的爱》，由李泉作词作曲，2001年出行发版"
Entity Pair: "男人的爱" and "人生长路"
Output Relation: "所属专辑" (confidence: 0.99)
```

Sources:
- [example/re/standard/predict.py:79-170](example/re/standard/predict.py:79-170)
- [example/ner/standard/README.md:111-115](example/ner/standard/README.md:111-115)

## Chinese Knowledge Schema Support (cnSchema)

DeepKE provides pre-trained models for Chinese knowledge extraction (DeepKE-cnSchema), supporting 50 relation types and 28 entity types aligned with cnSchema. These pre-trained models allow for out-of-the-box knowledge extraction in Chinese without additional training.

### Supported Entity and Relation Types

**Entity Types**: Person, Location, Organization, Work, Event, etc.
**Relation Types**: Birth place, Nationality, Capital, Author, etc.

For specific entity and relation schemas, see the detailed documentation in README_CNSCHEMA.md.

Sources:
- [README_CNSCHEMA.md:145-196](README_CNSCHEMA.md:145-196)
- [README_CNSCHEMA_CN.md:145-198](README_CNSCHEMA_CN.md:145-198)

## Data Preparation and Labeling

For users with only raw text data and entity dictionaries but no labeled training data, DeepKE provides tools for automated data labeling:

1. **NER**: Dictionary-based entity labeling
2. **RE**: Distant supervision with relation triples

These tools help generate weakly supervised training data, which can be used to train standard models.

```mermaid
flowchart TD
    subgraph "Weak Supervision Data Preparation"
        RawText["Raw Text Data"] --> EntityRecognition["Dictionary-based Entity Recognition"]
        EntityRecognition --> EntityPairs["Entity Pairs Extraction"]
        EntityPairs --> DistantSupervision["Distant Supervision with Knowledge Base"]
        DistantSupervision --> LabeledData["Weakly Labeled Training Data"]
        LabeledData --> Training["Model Training"]
    end
```

Sources:
- [example/ner/standard/README.md:117-130](example/ner/standard/README.md:117-130)
- [example/re/prepare-data/README.md](example/re/prepare-data/README.md)
- [example/re/prepare-data/ds_label_data.py](example/re/prepare-data/ds_label_data.py)

## Conclusion

DeepKE's standard knowledge extraction models provide a comprehensive suite of approaches for named entity recognition, relation extraction, and attribute extraction tasks. These models range from traditional neural networks to transformer-based architectures, offering flexibility and performance for knowledge extraction in various scenarios.

The unified configuration system, standardized data flow, and consistent API design make it easy to experiment with different model architectures and hyperparameters. Additionally, pre-trained models for Chinese knowledge extraction provide off-the-shelf capabilities for users working with Chinese text.

For knowledge extraction in low-resource scenarios, see the few-shot learning modules, and for extraction from text and images, see the multimodal extraction modules.

---

# Page: Named Entity Recognition (NER)

# Named Entity Recognition (NER)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/ae/standard/README.md](example/ae/standard/README.md)
- [example/ae/standard/README_CN.md](example/ae/standard/README_CN.md)
- [example/ae/standard/conf/model/lm.yaml](example/ae/standard/conf/model/lm.yaml)
- [example/ner/standard/README.md](example/ner/standard/README.md)
- [example/ner/standard/README_CN.md](example/ner/standard/README_CN.md)
- [example/ner/standard/conf/config.yaml](example/ner/standard/conf/config.yaml)
- [example/ner/standard/conf/hydra/model/bert.yaml](example/ner/standard/conf/hydra/model/bert.yaml)
- [example/ner/standard/conf/hydra/model/lstmcrf.yaml](example/ner/standard/conf/hydra/model/lstmcrf.yaml)
- [example/ner/standard/conf/train.yaml](example/ner/standard/conf/train.yaml)
- [example/ner/standard/predict.py](example/ner/standard/predict.py)
- [example/ner/standard/run_lstmcrf.py](example/ner/standard/run_lstmcrf.py)
- [example/ner/standard/w2ner/README.md](example/ner/standard/w2ner/README.md)
- [example/ner/standard/w2ner/README_CN.md](example/ner/standard/w2ner/README_CN.md)
- [example/re/prepare-data/README.md](example/re/prepare-data/README.md)
- [example/re/prepare-data/README_CN.md](example/re/prepare-data/README_CN.md)
- [example/re/prepare-data/ds_label_data.py](example/re/prepare-data/ds_label_data.py)
- [example/re/standard/README.md](example/re/standard/README.md)
- [example/re/standard/README_CN.md](example/re/standard/README_CN.md)
- [example/re/standard/conf/model/lm.yaml](example/re/standard/conf/model/lm.yaml)
- [src/deepke/name_entity_re/standard/models/BiLSTM_CRF.py](src/deepke/name_entity_re/standard/models/BiLSTM_CRF.py)
- [src/deepke/name_entity_re/standard/models/InferBert.py](src/deepke/name_entity_re/standard/models/InferBert.py)
- [src/deepke/name_entity_re/standard/models/__init__.py](src/deepke/name_entity_re/standard/models/__init__.py)
- [src/deepke/name_entity_re/standard/tools/__init__.py](src/deepke/name_entity_re/standard/tools/__init__.py)
- [src/deepke/name_entity_re/standard/tools/dataset.py](src/deepke/name_entity_re/standard/tools/dataset.py)
- [src/deepke/name_entity_re/standard/tools/preprocess.py](src/deepke/name_entity_re/standard/tools/preprocess.py)

</details>



## Overview

This document covers the Named Entity Recognition (NER) component of DeepKE, which identifies and classifies named entities in text. NER is a fundamental task in knowledge extraction that locates and categorizes entities such as person names, organizations, locations, and other entity types within unstructured text.

For multimodal NER which incorporates both text and image data, see [Multimodal NER](#5.1.3). For few-shot learning approaches with limited labeled data, see [Few-Shot NER](#5.1.2).

Sources: [example/ner/standard/README.md:6-12](), [example/ner/standard/README_CN.md:9-14]()

## Architecture

The standard NER module in DeepKE implements three main model architectures, each with different strengths and trade-offs:

```mermaid
flowchart TB
    subgraph "DeepKE NER Architecture"
        Input["Input Text"] --> Preprocess["Preprocessing"]
        Preprocess --> Models

        subgraph "Models"
            BiLSTM_CRF["BiLSTM-CRF Model"]
            BERT["BERT Model"]
            W2NER["W2NER Model"]
        end

        Models --> Decode["Decode & Post-process"]
        Decode --> Output["Named Entities"]
    end

    subgraph "Data Processing Flow"
        Raw["Raw Text"] --> Tokenize["Tokenization"]
        Tokenize --> Convert["Convert to Features"]
        Convert --> DataLoader["DataLoader"]
    end

    DataLoader --> BiLSTM_CRF & BERT & W2NER
```

The NER module follows a pipeline architecture where text is first preprocessed, then passed through one of the supported models, and finally decoded to produce entity predictions.

Sources: [src/deepke/name_entity_re/standard/models/BiLSTM_CRF.py](), [src/deepke/name_entity_re/standard/models/InferBert.py](), [example/ner/standard/w2ner/README.md:8-20]()

## Supported Models

### 1. BiLSTM-CRF

```mermaid
flowchart LR
    subgraph "BiLSTM-CRF Model"
        direction TB
        Input["Input Tokens"] --> Embedding["Word Embedding"]
        Embedding --> BiLSTM["Bidirectional LSTM"]
        BiLSTM --> Linear["Linear Layer"]
        Linear --> CRF["Conditional Random Field"]
        CRF --> Output["Entity Labels"]
    end
```

The BiLSTM-CRF model combines bidirectional LSTM with a Conditional Random Field for sequence labeling. It captures both character-level and contextual information and models label dependencies through the CRF layer.

**Implementation**: [src/deepke/name_entity_re/standard/models/BiLSTM_CRF.py:4-38]()

Sources: [src/deepke/name_entity_re/standard/models/BiLSTM_CRF.py:4-38](), [example/ner/standard/README_CN.md:12]()

### 2. BERT-based Model

```mermaid
flowchart LR
    subgraph "BERT-based NER Model"
        direction TB
        Input["Input Tokens"] --> BERT["BERT Encoder"]
        BERT --> DropOut["Dropout Layer"]
        DropOut --> Classifier["Classifier"]
        Classifier --> Output["Entity Labels"]
    end
```

The BERT-based model leverages pre-trained language models to obtain contextual representations of tokens. The implementation in DeepKE extends `BertForTokenClassification` for the NER task.

**Implementation**: [src/deepke/name_entity_re/standard/models/InferBert.py:16-36]()

Sources: [src/deepke/name_entity_re/standard/models/InferBert.py:16-36](), [example/ner/standard/README_CN.md:13]()

### 3. W2NER

```mermaid
flowchart TB
    subgraph "W2NER Model"
        Input["Input Text"] --> WordRep["Word Representation"]
        WordRep --> Encoder["Encoder"]
        Encoder --> Biaffine["Biaffine Module"]
        Biaffine --> Decoder["Decoder"]
        Decoder --> Output["Entity Recognition Results"]
    end
```

W2NER (Word-to-Word Named Entity Recognition) is a unified approach for handling flat, nested, and discontinuous named entities. It models NER as a word-word relation classification task, providing an alternative to traditional sequence labeling.

Sources: [example/ner/standard/w2ner/README.md:8-20](), [example/ner/standard/README_CN.md:14]()

## Model Performance

Performance comparison of the supported models on benchmark datasets:

| Model       | Precision | Recall | F1 Score | Inference Speed (People's Daily) |
|-------------|-----------|--------|----------|----------------------------------|
| BERT        | 91.15     | 93.68  | 92.40    | 106s                             |
| BiLSTM-CRF  | 92.11     | 88.56  | 90.29    | 39s                              |
| W2NER       | 96.76     | 96.11  | 96.43    | -                                |

The W2NER model achieves the highest F1 score, while BiLSTM-CRF offers significantly faster inference speed compared to BERT.

Sources: [example/ner/standard/README.md:18-22](), [example/ner/standard/README_CN.md:18-24]()

## Data Preprocessing

```mermaid
flowchart TB
    subgraph "NER Data Processing Pipeline"
        Raw["Raw Text Data"] --> ReadFile["Read Files"]
        ReadFile --> CreateExamples["Create InputExamples"]
        CreateExamples --> ConvertFeatures["Convert to Features"]
        ConvertFeatures --> DataBatching["Batch Processing"]
    end

    subgraph "Feature Conversion Detail"
        Text["Text"] --> Tokenize["Tokenize"]
        Tokenize --> AddSpecial["Add Special Tokens"]
        AddSpecial --> ConvertIDs["Convert to IDs"]
        ConvertIDs --> CreateMasks["Create Masks"]
        CreateMasks --> FeatureObj["InputFeatures Object"]
    end
```

The preprocessing pipeline transforms raw text data into features compatible with the NER models:

1. **Data Loading**: Reads data from JSON, docx, or text files
2. **Example Creation**: Creates `InputExample` objects containing text and labels
3. **Feature Conversion**: Converts examples into features with token IDs, masks, and label IDs
4. **Batching**: Groups features into batches for model processing

Key preprocessing components include:
- `NerProcessor`: Handles dataset loading and processing
- `InputExample`: Represents a single training/test example
- `InputFeatures`: Contains processed features for model input
- `collate_fn`: Custom function for creating batches

Sources: [src/deepke/name_entity_re/standard/tools/dataset.py:3-97](), [src/deepke/name_entity_re/standard/tools/preprocess.py:14-158]()

## Configuration System

DeepKE uses Hydra for configuration management, allowing for modular and hierarchical configuration:

```mermaid
flowchart TB
    subgraph "NER Configuration System"
        MainConfig["config.yaml"] --> ModelConfig["Model Config"]
        MainConfig --> TrainConfig["train.yaml"]
        MainConfig --> PredictConfig["predict.yaml"]
        MainConfig --> CustomConfig["custom.yaml"]
        
        subgraph "Model Configurations"
            ModelConfig --> BertConfig["bert.yaml"]
            ModelConfig --> LSTMCRFConfig["lstmcrf.yaml"]
            ModelConfig --> W2NERConfig["w2ner/model.yaml"]
        end
    end
```

Important configuration files:

1. **Model Configuration**:
   - **BERT**: Configuration in `conf/hydra/model/bert.yaml`
   - **BiLSTM-CRF**: Configuration in `conf/hydra/model/lstmcrf.yaml`
   - **W2NER**: Configuration in `w2ner/model.yaml`

2. **Training Configuration**:
   - Learning rate, batch size, number of epochs, etc. in `conf/train.yaml`

3. **Prediction Configuration**:
   - Settings for inference in `conf/predict.yaml`

4. **General Configuration**:
   - Language setting, output paths, etc. in `conf/config.yaml`

Sources: [example/ner/standard/conf/config.yaml](), [example/ner/standard/conf/train.yaml](), [example/ner/standard/conf/hydra/model/bert.yaml](), [example/ner/standard/conf/hydra/model/lstmcrf.yaml]()

## Training Process

```mermaid
flowchart TB
    subgraph "NER Training Process"
        LoadData["Load Dataset"] --> CreateModel["Initialize Model"]
        CreateModel --> SetOptimizer["Set Optimizer"]
        SetOptimizer --> TrainLoop["Training Loop"]
        TrainLoop --> Evaluation["Evaluation"]
        Evaluation --> SaveModel["Save Model"]
    end

    subgraph "Training Loop Detail"
        Batch["Get Batch"] --> Forward["Forward Pass"]
        Forward --> Loss["Calculate Loss"]
        Loss --> Backward["Backward Pass"]
        Backward --> UpdateParams["Update Parameters"]
        UpdateParams --> NextBatch["Next Batch"]
    end
```

The training process involves:

1. **Data Preparation**: Loading and preprocessing the dataset
2. **Model Initialization**: Creating the selected model (BiLSTM-CRF, BERT, or W2NER)
3. **Training Loop**: Iterating through batches, computing loss, and updating parameters
4. **Evaluation**: Calculating metrics (precision, recall, F1 score) on validation data
5. **Model Saving**: Storing the best model based on F1 score

For BiLSTM-CRF, the training script is `run_lstmcrf.py`, for BERT, it's `run_bert.py`, and for W2NER, it's `w2ner/run.py`.

Sources: [example/ner/standard/run_lstmcrf.py:27-160](), [example/ner/standard/README.md:82-102](), [example/ner/standard/README_CN.md:86-112]()

## Inference and Prediction

The prediction process loads a trained model and applies it to new text data:

```mermaid
flowchart LR
    subgraph "NER Prediction Pipeline"
        Text["Input Text"] --> Preprocess["Preprocess Text"]
        Preprocess --> ModelInference["Model Inference"]
        ModelInference --> EntityExtraction["Extract Entities"]
        EntityExtraction --> Result["Structured Entity Results"]
    end
```

Key components of the prediction process:

1. **Model Loading**: Loading a trained model from checkpoints
2. **Text Preprocessing**: Converting raw text into model-compatible features
3. **Inference**: Running the model to obtain predictions
4. **Post-processing**: Converting predictions into entity labels and positions

The prediction is handled by the `predict.py` script, which uses the `InferNer` class to manage model inference.

Sources: [example/ner/standard/predict.py:1-40](), [src/deepke/name_entity_re/standard/models/InferBert.py:38-191]()

## Usage Guide

### Installation

```bash
git clone https://github.com/zjunlp/DeepKE.git
cd DeepKE/example/ner/standard
conda create -n deepke python=3.8
conda activate deepke
pip install -r requirements.txt
```

Sources: [example/ner/standard/README.md:28-45](), [example/ner/standard/README_CN.md:29-48]()

### Data Preparation

Place data files in the `data` folder:
- `train.txt`: Training dataset
- `valid.txt`: Validation dataset
- `test.txt`: Test dataset

The default format follows the CoNLL format with tokens and labels:

```
我 O
是 O
张 B-PER
三 I-PER
. O
```

Sources: [example/ner/standard/README.md:70-80](), [example/ner/standard/README_CN.md:74-82]()

### Training Models

#### BERT Model

```bash
python run_bert.py
```

Configuration tips:
- For the default dataset, recommended settings: `learning_rate=2e-5`, `num_train_epochs=10`
- For multi-GPU training, set `use_multi_gpu=True` in `train.yaml`

#### BiLSTM-CRF Model

```bash
python run_lstmcrf.py
```

#### W2NER Model

```bash
cd w2ner
python run.py
```

Sources: [example/ner/standard/README.md:82-102](), [example/ner/standard/README_CN.md:85-112]()

### Prediction

```bash
python predict.py
```

For English datasets, update the `lan` parameter in `config.yaml` to `en` and install the required NLTK package:

```python
import nltk
nltk.download('punkt')
```

Sources: [example/ner/standard/README.md:110-115](), [example/ner/standard/README_CN.md:115-119]()

## Weak Supervision Data Preparation

For scenarios where only text data and entity dictionaries are available (without labeled training data), DeepKE provides an automated labeling tool to generate weakly supervised formatted training data.

Requirements:
- High-quality entity dictionaries
- Sufficient text data

The process is similar to the distant supervision approach used in relation extraction, but adapted for NER.

Sources: [example/ner/standard/README.md:117-130](), [example/ner/standard/README_CN.md:122-128]()

## Integration with Other DeepKE Components

The NER module is designed to work seamlessly with other components in the DeepKE framework:

```mermaid
flowchart TB
    subgraph "DeepKE Integration Flow"
        NER["Named Entity Recognition"] --> RE["Relation Extraction"]
        NER --> AE["Attribute Extraction"]
        NER & RE & AE --> KGC["Knowledge Graph Construction"]
    end
```

The output entities from NER can be passed to:
- **Relation Extraction**: To identify relationships between extracted entities
- **Attribute Extraction**: To extract attributes of the identified entities
- **Triple Extraction**: To extract knowledge triples directly from text

Sources: [example/re/standard/README.md:1-85](), [example/ae/standard/README.md:1-74]()

## Conclusion

The Named Entity Recognition module in DeepKE provides a comprehensive solution for entity extraction with multiple model options to balance accuracy and performance. From traditional BiLSTM-CRF to state-of-the-art W2NER, the framework supports various approaches to entity recognition across different domains and languages.

By configuring the appropriate model and parameters, users can customize the NER system for their specific requirements, whether optimizing for accuracy, speed, or handling specialized entity types.

---

# Page: Standard NER

# Standard NER

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/ae/standard/README.md](example/ae/standard/README.md)
- [example/ae/standard/README_CN.md](example/ae/standard/README_CN.md)
- [example/ae/standard/conf/model/lm.yaml](example/ae/standard/conf/model/lm.yaml)
- [example/ner/standard/README.md](example/ner/standard/README.md)
- [example/ner/standard/README_CN.md](example/ner/standard/README_CN.md)
- [example/ner/standard/conf/config.yaml](example/ner/standard/conf/config.yaml)
- [example/ner/standard/conf/hydra/model/bert.yaml](example/ner/standard/conf/hydra/model/bert.yaml)
- [example/ner/standard/conf/hydra/model/lstmcrf.yaml](example/ner/standard/conf/hydra/model/lstmcrf.yaml)
- [example/ner/standard/conf/train.yaml](example/ner/standard/conf/train.yaml)
- [example/ner/standard/predict.py](example/ner/standard/predict.py)
- [example/ner/standard/run_lstmcrf.py](example/ner/standard/run_lstmcrf.py)
- [example/ner/standard/w2ner/README.md](example/ner/standard/w2ner/README.md)
- [example/ner/standard/w2ner/README_CN.md](example/ner/standard/w2ner/README_CN.md)
- [example/re/prepare-data/README.md](example/re/prepare-data/README.md)
- [example/re/prepare-data/README_CN.md](example/re/prepare-data/README_CN.md)
- [example/re/prepare-data/ds_label_data.py](example/re/prepare-data/ds_label_data.py)
- [example/re/standard/README.md](example/re/standard/README.md)
- [example/re/standard/README_CN.md](example/re/standard/README_CN.md)
- [example/re/standard/conf/model/lm.yaml](example/re/standard/conf/model/lm.yaml)
- [src/deepke/name_entity_re/standard/models/BiLSTM_CRF.py](src/deepke/name_entity_re/standard/models/BiLSTM_CRF.py)
- [src/deepke/name_entity_re/standard/models/InferBert.py](src/deepke/name_entity_re/standard/models/InferBert.py)
- [src/deepke/name_entity_re/standard/models/__init__.py](src/deepke/name_entity_re/standard/models/__init__.py)
- [src/deepke/name_entity_re/standard/tools/__init__.py](src/deepke/name_entity_re/standard/tools/__init__.py)
- [src/deepke/name_entity_re/standard/tools/dataset.py](src/deepke/name_entity_re/standard/tools/dataset.py)
- [src/deepke/name_entity_re/standard/tools/preprocess.py](src/deepke/name_entity_re/standard/tools/preprocess.py)

</details>



## Purpose and Scope

This document covers the Standard Named Entity Recognition (NER) module of DeepKE, which provides supervised learning approaches for entity extraction with full training data. This module allows users to recognize and classify named entities such as person names, locations, organizations, and other custom entity types from text.

For few-shot NER with limited labeled data, see [Few-Shot NER](#5.1.2).  
For multi-modal NER combining text and images, see [Multimodal NER](#5.1.3).

Sources: [example/ner/standard/README.md:7-12](), [example/ner/standard/README_CN.md:9-14]()

## Overview

Standard NER is a supervised sequence labeling approach that identifies and classifies entities in text. The module supports three model architectures: BERT, BiLSTM-CRF, and W2NER, each with different performance characteristics and trade-offs. The system handles data preprocessing, model training, evaluation, and prediction workflows through a unified interface.

```mermaid
flowchart TB
    subgraph "Standard NER Module"
        Input["Input Text"] --> Preprocessing["Preprocessing"]
        Preprocessing --> Training["Model Training"]
        Preprocessing --> Inference["Model Inference"]
        
        subgraph "Models"
            BERT["BERT Model"]
            BiLSTM_CRF["BiLSTM-CRF Model"]
            W2NER["W2NER Model"]
        end
        
        Training --> |"Selects"| BERT & BiLSTM_CRF & W2NER
        BERT & BiLSTM_CRF & W2NER --> Inference
        Inference --> Output["Recognized Named Entities"]
        
        subgraph "Configuration"
            ModelConfig["Model Config\n(bert.yaml/lstmcrf.yaml)"]
            TrainConfig["Training Config\n(train.yaml)"]
            PredictConfig["Prediction Config\n(predict.yaml)"]
        end
        
        ModelConfig --> Training
        TrainConfig --> Training
        PredictConfig --> Inference
    end
```

Sources: [example/ner/standard/README.md:7-22](), [example/ner/standard/README_CN.md:9-25]()

## Performance Comparison

The Standard NER module provides different models with varying performance characteristics:

| Model        | Precision | Recall | F1 Score | Inference Speed (People's Daily Dataset) |
|--------------|----------|--------|----------|-----------------------------------------|
| BERT         | 91.15    | 93.68  | 92.40    | 106s                                    |
| BiLSTM-CRF   | 92.11    | 88.56  | 90.29    | 39s                                     |
| W2NER        | 96.76    | 96.11  | 96.43    | -                                       |

Sources: [example/ner/standard/README.md:16-22](), [example/ner/standard/README_CN.md:18-25]()

## Supported Models

### BiLSTM-CRF

BiLSTM-CRF combines a bidirectional LSTM for feature extraction with a Conditional Random Field (CRF) layer for optimal sequence labeling. The model is lighter and faster than transformer-based approaches with acceptable performance for many use cases.

```mermaid
graph TD
    subgraph "BiLSTM-CRF Model"
        Embed["Word Embedding Layer"] --> LSTM["Bidirectional LSTM"]
        LSTM --> Linear["Linear Layer"]
        Linear --> CRF["Conditional Random Field"]
        CRF --> Output["Entity Labels"]
    end
```

Sources: [src/deepke/name_entity_re/standard/models/BiLSTM_CRF.py:4-39]()

### BERT

The BERT model fine-tunes a pre-trained BERT model with a token classification head for NER tasks. It leverages contextual word representations for improved entity recognition accuracy.

```mermaid
graph TD
    subgraph "BERT NER Model"
        Input["Input Text"] --> Tokenize["BERT Tokenizer"]
        Tokenize --> CLSToken["Add [CLS] Token"]
        CLSToken --> SEPToken["Add [SEP] Token"]
        SEPToken --> PretrainedBERT["Pre-trained BERT"]
        PretrainedBERT --> Dropout["Dropout Layer"]
        Dropout --> Classifier["Token Classification Head"]
        Classifier --> Labels["Entity Labels"]
    end
```

Sources: [src/deepke/name_entity_re/standard/models/InferBert.py:16-36]()

### W2NER

W2NER (Word-to-Word Named Entity Recognition) is a unified approach that models NER as word-word relation classification, handling various entity types including nested and discontinuous entities. It offers the highest performance metrics among the three models.

```mermaid
graph TD
    subgraph "W2NER Model"
        Inputs["Input Text"] --> Encoder["Text Encoder"]
        Encoder --> NNWRelation["Next-Neighboring-Word Relations"]
        Encoder --> THWRelation["Tail-Head-Word Relations"]
        NNWRelation & THWRelation --> EntityRecognizer["Entity Recognizer"]
        EntityRecognizer --> Entities["Recognized Entities"]
    end
```

Sources: [example/ner/standard/w2ner/README.md:9-20](), [example/ner/standard/w2ner/README_CN.md:9-19]()

## Data Processing Pipeline

The Standard NER module uses a sophisticated pipeline to process input data for both training and inference:

```mermaid
flowchart TB
    subgraph "NER Data Processing Pipeline"
        TextData["Raw Text Data"] --> TextParsing["Text Parsing"]
        TextParsing --> Tokenization["Tokenization"]
        Tokenization --> FeatureExtraction["Feature Extraction"]
        FeatureExtraction --> SequenceLabeling["Sequence Labeling (BIO/BIOES)"]
        
        subgraph "Data Formats"
            JSON["JSON Format"]
            TXT["TXT Format (word, label pairs)"]
            DOCX["DOCX Format"]
        end
        
        JSON & TXT & DOCX --> Processor["NerProcessor"]
        Processor --> DatasetCreation["Dataset Creation"]
        DatasetCreation --> ModelInputFeatures["Model Input Features"]
        
        SequenceLabeling --> Processor
        
        ModelInputFeatures --> |"For Training"| TrainingData["Training Data"]
        ModelInputFeatures --> |"For Evaluation"| ValidationData["Validation Data"]
        ModelInputFeatures --> |"For Testing"| TestData["Test Data"]
    end
```

Sources: [src/deepke/name_entity_re/standard/tools/preprocess.py:14-158](), [src/deepke/name_entity_re/standard/tools/dataset.py:1-97]()

## Configuration System

The configuration system uses Hydra to manage various settings for models, training, and prediction:

```mermaid
flowchart LR
    subgraph "Configuration System"
        ConfigYAML["config.yaml\n(Main Config)"] --> ModelConfig["Model Configs"]
        ConfigYAML --> TrainYAML["train.yaml\n(Training Parameters)"]
        ConfigYAML --> PredictYAML["predict.yaml\n(Prediction Settings)"]
        
        subgraph "Model Configs"
            BertYAML["bert.yaml\n(BERT Settings)"]
            LSTMCrfYAML["lstmcrf.yaml\n(BiLSTM-CRF Settings)"]
            W2NerYAML["model.yaml\n(W2NER Settings)"]
        end
        
        Hydra["Hydra Framework"] --> ConfigYAML
        
        BertYAML & LSTMCrfYAML & W2NerYAML --> |"Selected based on"| ModelType["Model Type Setting"]
        ModelType --> RunScript["Run Script\n(run_bert.py/run_lstmcrf.py/run.py)"]
    end
```

Sources: [example/ner/standard/conf/config.yaml:1-14](), [example/ner/standard/conf/train.yaml:1-26](), [example/ner/standard/conf/hydra/model/bert.yaml:1-10](), [example/ner/standard/conf/hydra/model/lstmcrf.yaml:1-8]()

## Training Workflow

The training workflow for Standard NER varies slightly depending on the model being used:

### BERT Training

```mermaid
flowchart TB
    subgraph "BERT NER Training Workflow"
        BertConfig["bert.yaml Configuration"] --> RunBert["run_bert.py"]
        TrainConfig["train.yaml Parameters"] --> RunBert
        RunBert --> PreprocessData["Preprocess Data"]
        PreprocessData --> InitializeModel["Initialize BERT Model"]
        InitializeModel --> TrainEpochs["Training Epochs Loop"]
        TrainEpochs --> |"Each Epoch"| ForwardPass["Forward Pass"]
        ForwardPass --> LossCalculation["Loss Calculation"]
        LossCalculation --> Backpropagation["Backpropagation"]
        Backpropagation --> OptimizationStep["Optimization Step"]
        OptimizationStep --> Evaluation["Evaluation on Dev Set"]
        Evaluation --> |"Best F1"| SaveModel["Save Best Model"]
        TrainEpochs --> |"End of Training"| FinalEvaluation["Final Evaluation"]
    end
```

Sources: [example/ner/standard/README.md:84-91](), [example/ner/standard/README_CN.md:87-94]()

### BiLSTM-CRF Training

```mermaid
flowchart TB
    subgraph "BiLSTM-CRF Training Workflow"
        LSTMCRFConfig["lstmcrf.yaml Configuration"] --> RunLSTMCRF["run_lstmcrf.py"]
        TrainConfig["train.yaml Parameters"] --> RunLSTMCRF
        RunLSTMCRF --> BuildCorpus["Build Corpus & Vocabulary"]
        BuildCorpus --> InitializeModel["Initialize BiLSTM-CRF Model"]
        InitializeModel --> InitCRFParams["Initialize CRF Parameters"]
        InitCRFParams --> TrainEpochs["Training Epochs Loop"]
        TrainEpochs --> |"Each Epoch"| ForwardPass["Model Forward Pass"]
        ForwardPass --> CRFLoss["CRF Loss Calculation"]
        CRFLoss --> Backpropagation["Backpropagation"]
        Backpropagation --> OptimizationStep["Optimization Step"]
        OptimizationStep --> LRScheduler["Learning Rate Scheduler"]
        LRScheduler --> Evaluation["Evaluation on Dev Set"]
        Evaluation --> |"Best F1"| SaveModel["Save Best Model"]
    end
```

Sources: [example/ner/standard/run_lstmcrf.py:27-163]()

## Inference Process

The inference process for NER models allows users to apply trained models to new text:

```mermaid
flowchart LR
    subgraph "NER Inference Pipeline"
        InputText["Input Text"] --> ModelSelection["Model Selection\n(BERT/BiLSTM-CRF)"]
        ModelSelection --> LoadModel["Load Trained Model"]
        
        subgraph "BERT Inference"
            BERTPreprocess["Tokenize & Special Tokens"]
            BERTForward["BERT Forward Pass"]
            BERTPostprocess["Extract Valid Predictions"]
        end
        
        subgraph "BiLSTM-CRF Inference"
            LSTMPreprocess["Convert Words to IDs"]
            LSTMForward["BiLSTM Forward Pass"]
            CRFDecode["CRF Decoding"]
        end
        
        LoadModel --> |"If BERT"| BERTPreprocess
        LoadModel --> |"If BiLSTM-CRF"| LSTMPreprocess
        
        BERTPreprocess --> BERTForward --> BERTPostprocess
        LSTMPreprocess --> LSTMForward --> CRFDecode
        
        BERTPostprocess --> EntityFilter["Filter Non-O Entities"]
        CRFDecode --> EntityFilter
        
        EntityFilter --> FormattedOutput["Formatted Entity Output\n(word, label) pairs"]
    end
```

Sources: [src/deepke/name_entity_re/standard/models/InferBert.py:38-191](), [example/ner/standard/predict.py:1-40]()

## Usage Examples

### Training a BERT NER Model

1. Prepare your data in the required format (JSON, DOCX, or TXT)
2. Configure model parameters in `conf/hydra/model/bert.yaml`
3. Set training parameters in `conf/train.yaml`
4. Run the training script:

```bash
python run_bert.py
```

Sources: [example/ner/standard/README.md:84-91]()

### Training a BiLSTM-CRF Model

1. Prepare your data in the required format
2. Configure model parameters in `conf/hydra/model/lstmcrf.yaml`
3. Set training parameters in `conf/train.yaml`
4. Run the training script:

```bash
python run_lstmcrf.py
```

Sources: [example/ner/standard/README.md:92-96]()

### Training a W2NER Model

1. Prepare your data in the required format
2. Configure parameters in `w2ner/model.yaml`
3. Run the training script:

```bash
cd w2ner
python run.py
```

Sources: [example/ner/standard/README.md:97-102]()

### Making Predictions

To use a trained model for prediction:

1. Ensure the model path is properly configured
2. For Chinese or English text, set the `lan` parameter in `config.yaml`
3. Run the prediction script:

```bash
python predict.py
```

Sources: [example/ner/standard/README.md:111-115]()

## Key Configuration Parameters

### BERT Model Parameters

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| bert_model | BERT model path or name | "bert-base-chinese" |
| do_lower_case | Whether to lowercase input text | True |
| max_seq_length | Maximum sequence length | 128 |
| learning_rate | Recommended learning rate | 2e-5 |
| num_train_epochs | Recommended training epochs | 10 |

Sources: [example/ner/standard/conf/hydra/model/bert.yaml:1-10](), [example/ner/standard/README.md:90-91]()

### BiLSTM-CRF Parameters

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| word_dim | Word embedding dimension | 128 |
| hidden_dim | LSTM hidden dimension | 384 |
| drop_out | Dropout probability | 0.5 |
| num_layers | Number of LSTM layers | 2 |
| bidirectional | Use bidirectional LSTM | True |
| model_vocab_path | Path to vocabulary file | "data_bilstm.pkl" |

Sources: [example/ner/standard/conf/hydra/model/lstmcrf.yaml:1-8]()

### Training Parameters

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| learning_rate | Learning rate | 1e-3 |
| train_batch_size | Batch size for training | 128 |
| eval_batch_size | Batch size for evaluation | 8 |
| num_train_epochs | Number of training epochs | 3 |
| use_gpu | Whether to use GPU | True |
| gpu_id | GPU ID to use | 0 |
| use_multi_gpu | Whether to use multiple GPUs | False |

Sources: [example/ner/standard/conf/train.yaml:1-26]()

## Automated Data Labeling

For users who only have text data and entity dictionaries without labeled training data, DeepKE provides an automated labeling tool to generate weakly supervised training data. This approach creates formatted training data for standard NER models.

Requirements:
- High-quality entity dictionaries
- Sufficient text data

More details can be found in the [prepare-data](#) section.

Sources: [example/ner/standard/README.md:117-130](), [example/ner/standard/README_CN.md:122-128]()

## Language Support

The Standard NER module supports both Chinese and English languages:

- Chinese is supported by default
- For English data, update the `lan` parameter in `config.yaml` to "en"
- English mode requires the `nltk` package with `punkt` tokenizer

Sources: [example/ner/standard/README.md:69-70](), [example/ner/standard/README_CN.md:76-77]()

---

# Page: Few-Shot NER

# Few-Shot NER

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/ner/few-shot/README.md](example/ner/few-shot/README.md)
- [example/ner/few-shot/README_CN.md](example/ner/few-shot/README_CN.md)
- [example/ner/few-shot/conf/train/few_shot_cn.yaml](example/ner/few-shot/conf/train/few_shot_cn.yaml)
- [example/ner/few-shot/predict.py](example/ner/few-shot/predict.py)
- [example/ner/few-shot/run.py](example/ner/few-shot/run.py)
- [src/deepke/name_entity_re/few_shot/__init__.py](src/deepke/name_entity_re/few_shot/__init__.py)
- [src/deepke/name_entity_re/few_shot/models/model.py](src/deepke/name_entity_re/few_shot/models/model.py)
- [src/deepke/name_entity_re/few_shot/models/modeling_bart.py](src/deepke/name_entity_re/few_shot/models/modeling_bart.py)
- [src/deepke/name_entity_re/few_shot/module/datasets.py](src/deepke/name_entity_re/few_shot/module/datasets.py)
- [src/deepke/name_entity_re/few_shot/module/mapping_type.py](src/deepke/name_entity_re/few_shot/module/mapping_type.py)
- [src/deepke/name_entity_re/few_shot/module/metrics.py](src/deepke/name_entity_re/few_shot/module/metrics.py)
- [src/deepke/name_entity_re/few_shot/module/train.py](src/deepke/name_entity_re/few_shot/module/train.py)
- [src/deepke/name_entity_re/few_shot/utils/__init__.py](src/deepke/name_entity_re/few_shot/utils/__init__.py)
- [src/deepke/name_entity_re/few_shot/utils/util.py](src/deepke/name_entity_re/few_shot/utils/util.py)
- [src/deepke/name_entity_re/standard/__init__.py](src/deepke/name_entity_re/standard/__init__.py)

</details>



## Purpose and Scope

The Few-Shot NER module in DeepKE provides a lightweight tuning paradigm for Named Entity Recognition (NER) in scenarios with limited labeled data. This implementation is based on the LightNER approach, which uses a prompt-based method to effectively recognize entities with as few as 10-50 examples per entity type.

This page covers the model architecture, data processing, training methodology, and usage of the Few-Shot NER component in DeepKE. For standard supervised NER with abundant training data, see [Standard NER](#5.1.1), and for NER that leverages both text and image inputs, see [Multimodal NER](#5.1.3).

## Architecture Overview

The Few-Shot NER system is built around LightNER, a model that adapts a pre-trained sequence-to-sequence model (BART) for entity recognition tasks through lightweight tuning with pluggable prompts.

### LightNER Model Architecture

```mermaid
graph TD
    subgraph "LightNER Architecture"
        Input["Input Text"] --> EMB["BART Embeddings"]
        EMB --> ENC["PromptBartEncoder"]
        
        PP["Prompt Parameters"] --> EPE["Encoder Prompt Embedding"]
        PP --> DPE["Decoder Prompt Embedding"]
        PP --> CPE["Cross-Attention Prompt Embedding"]
        
        EPE --> EPM["Encoder Prompt MLP"]
        DPE --> DPM["Decoder Prompt MLP"]
        CPE --> CPM["Cross-Attention MLP"]
        
        EPM --> ENC
        ENC --> CH["Contextual Hidden States"]
        CH --> DEC["PromptBartDecoder"]
        
        DPM --> DEC
        CPM --> DEC
        
        DEC --> OUT["Output Probabilities"]
        OUT --> ES["Entity Spans"]
    end
```

Sources:
- [src/deepke/name_entity_re/few_shot/models/model.py:208-316]
- [example/ner/few-shot/README.md:8-13]

### Data Processing Pipeline

```mermaid
flowchart LR
    subgraph "Data Processing Pipeline"
        Raw["Raw Text with BIO Tags"] --> Processor["ConllNERProcessor"]
        Processor --> AddTags["Add Special Entity Tags to Tokenizer"]
        AddTags --> Dataset["ConllNERDataset"]
        Dataset --> Loader["DataLoader"]
        Loader --> Model["PromptBartModel"]
        Model --> Metric["Seq2SeqSpanMetric"]
        Metric --> Entities["Named Entities"]
    end
```

Sources:
- [src/deepke/name_entity_re/few_shot/module/datasets.py:14-185]
- [example/ner/few-shot/run.py:94-110]

## Core Components

### PromptBartModel

The `PromptBartModel` is the central component that handles the prompt-tuning approach:

```mermaid
classDiagram
    class PromptBartModel {
        +tokenizer
        +label_ids
        +use_prompt: bool
        +prompt_len: int
        +prompt_dim: int
        +prompt_encoder: PromptBartEncoder
        +prompt_decoder: PromptBartDecoder
        +encoder_prompt_embed: Embedding
        +decoder_prompt_embed: Embedding
        +prompt_cross_embed: Embedding
        +forward(src_tokens, tgt_tokens, src_seq_len, first)
        +generator(src_tokens, src_seq_len, first)
        +get_prompt(batch_size)
    }
    
    class PromptBartEncoder {
        +bart_encoder
        +forward(src_tokens, attention_mask, past_key_values)
    }
    
    class PromptBartDecoder {
        +bart_decoder
        +pad_token_id
        +label_ids
        +use_prompt
        +prompt_len
        +forward(tgt_tokens, prompt_state)
        +decode(tokens, state)
    }
    
    class PromptGeneratorModel {
        +prompt_model
        +decoder
        +generate_func
        +forward(src_tokens, tgt_tokens, src_seq_len, first)
        +predict(src_tokens, src_seq_len, first)
    }
    
    PromptBartModel --> PromptBartEncoder
    PromptBartModel --> PromptBartDecoder
    PromptGeneratorModel --> PromptBartModel
```

Sources:
- [src/deepke/name_entity_re/few_shot/models/model.py:208-421]

The key functionality includes:

1. **Prompt Generation** - Creates learnable prompt embeddings for encoder, decoder, and cross-attention
2. **Encoder-Decoder Architecture** - Adapts BART for sequence-to-sequence NER
3. **Entity Span Prediction** - Outputs entity spans encoded with special tokens

### Entity Representation

Entities are represented using special tokens like `<<organization>>` for easier recognition by the model:

```
Original Text: "EU rejects German call to boycott British lamb."
Entity Tags: ['B-ORG', 'O', 'B-MISC', 'O', 'O', 'O', 'B-MISC', 'O', 'O']
Processed Target: [BOS, <<organization>>, word_id(EU), <<misc>>, word_id(German), EOS]
```

The model generates these special tokens followed by entity word IDs, which are then converted back to BIO tags.

Sources:
- [src/deepke/name_entity_re/few_shot/utils/util.py:85-141]
- [src/deepke/name_entity_re/few_shot/module/datasets.py:159-186]

## Supported Datasets and Entity Types

The Few-Shot NER system supports multiple datasets with different entity types:

| Dataset | Entity Types | Few-shot Configurations |
|---------|-------------|------------------------|
| CoNLL2003 | Location, Person, Organization, Miscellaneous | Full dataset or few-shot |
| MIT-Movie | Genre, Actor, Year, Title, Rating, Director, etc. | 10, 20, 50, 100, 200, 500 shot |
| MIT-Restaurant | Location, Cuisine, Amenity, Restaurant Name, etc. | 10, 20, 50, 100, 200, 500 shot |
| ATIS | Flight-related entities (locations, dates, times) | 10, 20, 50, 100, 200, 500 shot |
| CLUENER (Chinese) | Scene, Address, Book, Name, Company, etc. | 10, 20, 50, 100, 200, 500 shot |

Sources:
- [example/ner/few-shot/run.py:46-69]
- [src/deepke/name_entity_re/few_shot/module/mapping_type.py:1-124]

## Training Process

The training flow in the Few-Shot NER system:

```mermaid
sequenceDiagram
    participant Config as Hydra Configuration
    participant Processor as ConllNERProcessor
    participant Dataset as ConllNERDataset
    participant Loader as DataLoader
    participant Model as PromptBartModel
    participant Generator as PromptGeneratorModel
    participant Trainer as Trainer
    participant Metrics as Seq2SeqSpanMetric
    
    Config->>Processor: Load configuration
    Processor->>Processor: Add entity tags to tokenizer
    Processor->>Dataset: Process data
    Dataset->>Loader: Create batches
    Loader->>Trainer: Feed data batches
    Trainer->>Model: Forward pass
    Model->>Trainer: Return logits
    Trainer->>Trainer: Compute loss
    Trainer->>Model: Backpropagate
    Model->>Generator: Generate predictions
    Generator->>Metrics: Evaluate predictions
    Metrics->>Trainer: Report F1, precision, recall
    Trainer->>Model: Save best checkpoint
```

Sources:
- [src/deepke/name_entity_re/few_shot/module/train.py:7-207]
- [example/ner/few-shot/run.py:71-115]

## Usage Guide

### Data Preparation

First, download and extract the dataset:

```bash
wget 120.27.214.45/Data/ner/few_shot/data.tar.gz
tar -xzvf data.tar.gz
```

The datasets are stored in the `data` directory, which includes:

- **CoNLL2003**: `train.txt`, `valid.txt`, `test.txt`, `indomain-train.txt`
- **MIT-movie, MIT-restaurant, ATIS**: `k-shot-train.txt` (k=10,20,50,100,200,500), `test.txt`

Sources:
- [example/ner/few-shot/README.md:38-59]

### Training

Parameters, model paths, and configurations for training are in the `conf` folder.

For standard training on CoNLL2003:
```bash
python run.py
```

For few-shot training:
```bash
python run.py +train=few_shot
```

For Chinese few-shot training:
```bash
python run.py +train=few_shot_cn
```

Key configuration parameters (from `few_shot_cn.yaml`):

| Parameter | Description | Example Value |
|-----------|-------------|--------------|
| bart_name | BART model name/path | "bart-large-chinese" |
| use_prompt | Whether to use prompt tuning | True |
| prompt_len | Number of prompt tokens | 10 |
| prompt_dim | Dimension of prompt projections | 800 |
| batch_size | Batch size for training | 5 |
| learning_rate | Learning rate | 5e-5 |
| num_epochs | Number of training epochs | 45 |
| freeze_plm | Whether to freeze pretrained LM | True |

Sources:
- [example/ner/few-shot/README.md:60-87]
- [example/ner/few-shot/conf/train/few_shot_cn.yaml:1-26]

### Prediction

For prediction with a trained model:

1. Add `- predict` in `config.yaml`
2. Modify `load_path` and `write_path` in `predict.yaml`
3. Run:
```bash
python predict.py
```

Sources:
- [example/ner/few-shot/README.md:89-97]
- [example/ner/few-shot/predict.py:70-102]

## Evaluation Metrics

The system evaluates performance using:

- **Precision**: Ratio of correctly identified entities to all predicted entities
- **Recall**: Ratio of correctly identified entities to all actual entities
- **F1 Score**: Harmonic mean of precision and recall
- **Exact Match (EM)**: Percentage of exactly matching predictions

Evaluation is handled by the `Seq2SeqSpanMetric` class, which computes true positives, false positives, and false negatives at the entity level.

Sources:
- [src/deepke/name_entity_re/few_shot/module/metrics.py:4-111]
- [src/deepke/name_entity_re/few_shot/module/train.py:95-125]

## Integration with DeepKE

The Few-Shot NER component integrates with the broader DeepKE framework:

```mermaid
graph TD
    subgraph "DeepKE NER Framework"
        NER["Named Entity Recognition"]
        
        NER --> StandardNER["Standard NER"]
        NER --> FewShotNER["Few-Shot NER (LightNER)"]
        NER --> MultimodalNER["Multimodal NER"]
        
        FewShotNER --> PromptBart["PromptBartModel"]
        PromptBart --> Datasets["Datasets (ConllNERDataset)"]
        Datasets --> Processor["Data Processor (ConllNERProcessor)"]
        PromptBart --> Generator["Model Generator (PromptGeneratorModel)"]
        Generator --> Trainer["Trainer"]
        Trainer --> Metrics["Metrics (Seq2SeqSpanMetric)"]
    end
```

Sources:
- [example/ner/few-shot/run.py:94-115]
- [example/ner/few-shot/README.md:7-14]

## Advanced Features

### Custom Tokenizer

If you need to customize your tokenizer (for example, `MBartTokenizer` for multilingual processing), you can modify the tokenizer implementation at [src/deepke/name_entity_re/few_shot/module/datasets.py:18]().

Sources:
- [example/ner/few-shot/README.md:99-103]

### Modifying Entity Types

You can define custom entity types by modifying the mapping dictionaries like `cluener2020_mapping`, `mit_movie_mapping`, etc., in [src/deepke/name_entity_re/few_shot/module/mapping_type.py]().

Sources:
- [src/deepke/name_entity_re/few_shot/module/mapping_type.py:1-124]

## Conclusion

The Few-Shot NER module in DeepKE provides an effective solution for named entity recognition in low-resource scenarios. By leveraging prompt-based learning with the LightNER approach and BART, it achieves strong performance with limited labeled examples.

For further details, refer to the paper [LightNER: A Lightweight Tuning Paradigm for Low-resource NER via Pluggable Prompting](https://aclanthology.org/2022.coling-1.209.pdf) and the follow-up work [One Model for All Domains: Collaborative Domain-Prefix Tuning for Cross-Domain NER](https://arxiv.org/abs/2301.10410).

Sources:
- [example/ner/few-shot/README.md:1-153]

---

# Page: Multimodal NER

# Multimodal NER

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/ner/multimodal/README.md](example/ner/multimodal/README.md)
- [example/ner/multimodal/README_CN.md](example/ner/multimodal/README_CN.md)
- [example/ner/multimodal/conf/config.yaml](example/ner/multimodal/conf/config.yaml)
- [example/ner/multimodal/conf/hydra/output/custom.yaml](example/ner/multimodal/conf/hydra/output/custom.yaml)
- [example/ner/multimodal/conf/predict.yaml](example/ner/multimodal/conf/predict.yaml)
- [example/ner/multimodal/conf/train.yaml](example/ner/multimodal/conf/train.yaml)
- [example/ner/multimodal/mner_model.png](example/ner/multimodal/mner_model.png)
- [example/ner/multimodal/predict.py](example/ner/multimodal/predict.py)
- [example/ner/multimodal/run.py](example/ner/multimodal/run.py)
- [example/re/multimodal/README.md](example/re/multimodal/README.md)
- [example/re/multimodal/README_CN.md](example/re/multimodal/README_CN.md)
- [example/re/multimodal/mre_model.png](example/re/multimodal/mre_model.png)
- [src/deepke/name_entity_re/multimodal/modules/dataset.py](src/deepke/name_entity_re/multimodal/modules/dataset.py)
- [src/deepke/name_entity_re/multimodal/modules/train.py](src/deepke/name_entity_re/multimodal/modules/train.py)

</details>



This document describes DeepKE's Multimodal Named Entity Recognition (NER) module, which integrates both textual and visual information to identify and classify named entities. This module is part of the broader NER capabilities in DeepKE. For standard text-only NER, see [Standard NER](#5.1.1); for few-shot learning approaches to NER, see [Few-Shot NER](#5.1.2).

## 1. Overview

Multimodal NER extends traditional text-based NER by incorporating visual information from images associated with text, improving entity recognition accuracy by leveraging visual context. This approach is particularly effective for social media content where text and images often complement each other.

DeepKE implements this capability using the IFAformer model, which combines text encoding via BERT with image encoding via Vision Transformer (ViT) using an implicit feature alignment mechanism rather than explicit cross-modal alignment structures.

```mermaid
graph TD
    subgraph "Multimodal NER Overview"
        Text["Text Input"] --> Processor["MMPNERProcessor"]
        Images["Image Input"] --> Processor
        
        Processor --> Dataset["MMPNERDataset"]
        Dataset --> Model["IFANERCRFModel"]
        
        Model --> Results["NER Results<br>(B-PER, I-PER, B-LOC, etc.)"]
    end
```

Sources: [example/ner/multimodal/README.md:1-171](). [example/ner/multimodal/run.py:1-107]()

## 2. System Architecture

DeepKE's Multimodal NER system follows a pipeline architecture that processes text and images through several stages:

```mermaid
graph TD
    subgraph "Input Data"
        Text["Text Input<br>(ConLL format)"]
        MainImg["Original Images"]
        AuxImg["Auxiliary Images<br>(Visual Grounding)"]
        RCNNImg["RCNN-Detected Objects"]
    end

    subgraph "Data Processing"
        MMPNERProc["MMPNERProcessor"]
        BERTTok["BERT Tokenizer"]
        CLIPProc["CLIP Processor"]
        AuxProc["Auxiliary Processor"]
        RCNNProc["RCNN Processor"]
    end

    subgraph "Dataset Management"
        MMPNERData["MMPNERDataset"]
        DataLoader["DataLoader"]
    end

    subgraph "Model Components"
        IFAModel["IFANERCRFModel"]
        TextEnc["Text Encoder<br>(BERT)"]
        VisEnc["Vision Encoder<br>(ViT)"]
        IFA["Implicit Feature Alignment"]
        CRF["Conditional Random Field"]
    end

    subgraph "Training & Inference"
        Trainer["Trainer"]
        Metrics["Evaluation<br>(Precision, Recall, F1)"]
    end

    Text --> MMPNERProc
    MainImg --> MMPNERProc
    AuxImg --> MMPNERProc
    RCNNImg --> MMPNERProc
    
    MMPNERProc --> MMPNERData
    BERTTok --> MMPNERProc
    CLIPProc --> MMPNERProc
    AuxProc --> MMPNERProc
    RCNNProc --> MMPNERProc
    
    MMPNERData --> DataLoader
    DataLoader --> Trainer
    
    Trainer --> IFAModel
    
    IFAModel --> TextEnc
    IFAModel --> VisEnc
    TextEnc --> IFA
    VisEnc --> IFA
    IFA --> CRF
    
    Trainer --> Metrics
```

Sources: [example/ner/multimodal/run.py:1-107](), [src/deepke/name_entity_re/multimodal/modules/dataset.py:1-151]()

### 2.1 Key Components

1. **MMPNERProcessor**: Handles the preprocessing of multimodal data, including text tokenization and image processing.
   
2. **MMPNERDataset**: Manages the dataset of text and associated images, creating batches for model training and inference.

3. **IFANERCRFModel**: The neural network model that combines text and image features for entity recognition, including:
   - Text Encoder (BERT)
   - Vision Encoder (ViT)
   - Implicit Feature Alignment (IFA)
   - Conditional Random Field (CRF) layer for sequence labeling

4. **Trainer**: Orchestrates model training, evaluation, and prediction processes.

Sources: [example/ner/multimodal/run.py:90-101](), [src/deepke/name_entity_re/multimodal/modules/dataset.py:11-54](), [src/deepke/name_entity_re/multimodal/modules/dataset.py:57-151]()

## 3. Data Processing

The Multimodal NER system processes two primary types of data:

### 3.1 Text Data

- Uses ConLL format for text data (each token on a separate line with its label)
- Processes tokens through BERT tokenizer
- Maps entity labels to the BIO tagging scheme (B-PER, I-PER, B-LOC, I-LOC, etc.)
- LABEL_LIST includes entities such as PER (person), ORG (organization), LOC (location), and MISC (miscellaneous)

### 3.2 Image Data

The system utilizes three types of visual data:

1. **Original Images**: Complete images associated with texts
2. **Visual Grounding Objects**: Objects detected through visual grounding techniques
3. **RCNN-Detected Objects**: Objects detected using Faster R-CNN

```mermaid
graph TD
    subgraph "Image Processing Pipeline"
        OrigImg["Original Images"] --> CLIPProc["CLIP Processor<br>(Main Image)"]
        OrigImg --> VG["Visual Grounding<br>Detection"]
        OrigImg --> RCNN["RCNN<br>Detection"]
        
        VG --> AuxImages["Auxiliary Images"]
        RCNN --> RCNNImages["RCNN Object Images"]
        
        AuxImages --> AuxProc["Auxiliary Processor<br>(aux_size=128)"]
        RCNNImages --> RCNNProc["RCNN Processor<br>(rcnn_size=64)"]
        
        CLIPProc --> ImageFeatures["Main Image Features"]
        AuxProc --> AuxFeatures["Auxiliary Object Features"]
        RCNNProc --> RCNNFeatures["RCNN Object Features"]
        
        ImageFeatures --> ViT["Vision Transformer"]
        AuxFeatures --> ViT
        RCNNFeatures --> ViT
    end
```

Sources: [src/deepke/name_entity_re/multimodal/modules/dataset.py:57-151](), [example/ner/multimodal/run.py:23-56]()

## 4. The IFAformer Model

IFAformer (AAAI SA'23) is a dual Multimodal Transformer model with implicit feature alignment that leverages both text and image data for NER tasks.

### 4.1 Architecture

The model architecture has several key components:

```mermaid
graph TB
    subgraph "IFAformer Architecture"
        Input["Input (Text + Images)"]
        
        subgraph "Text Branch"
            BERT["BERT Encoder"]
            TextEmb["Text Embeddings"]
        end
        
        subgraph "Vision Branch"
            ViT["Vision Transformer"]
            ImgEmb["Image Embeddings"]
            AuxEmb["Auxiliary Object Embeddings"]
            RCNNEmb["RCNN Object Embeddings"]
        end
        
        subgraph "Fusion & Classification"
            IFA["Implicit Feature Alignment"]
            FC["Fully Connected Layer"]
            CRF["Conditional Random Field"]
        end
        
        Input --> BERT
        Input --> ViT
        
        BERT --> TextEmb
        ViT --> ImgEmb
        ViT --> AuxEmb
        ViT --> RCNNEmb
        
        TextEmb --> IFA
        ImgEmb --> IFA
        AuxEmb --> IFA
        RCNNEmb --> IFA
        
        IFA --> FC
        FC --> CRF
        CRF --> Output["NER Tags"]
    end
```

Sources: [example/ner/multimodal/README.md:9-13](), [example/ner/multimodal/run.py:99]()

### 4.2 Key Features

1. **Implicit Feature Alignment**: Unlike other multimodal models that use explicit alignment structures, IFAformer aligns textual and visual features implicitly through the Transformer architecture.

2. **Visual Processing**:
   - Main image is processed through CLIP's Vision Transformer
   - Auxiliary objects from visual grounding enhance local visual information
   - RCNN-detected objects provide additional object-level features

3. **CRF Layer**: Used for sequence labeling, improving entity boundary detection by modeling label dependencies.

Sources: [example/ner/multimodal/README.md:9-76]()

## 5. Training and Evaluation

### 5.1 Training Process

The training process is orchestrated by the `Trainer` class, which:

1. Loads and processes the training data
2. Initializes the IFAformer model
3. Trains the model with different learning rates for text encoder, vision encoder, and CRF layers
4. Evaluates model performance on the development set
5. Saves the best model based on F1 score

```mermaid
sequenceDiagram
    participant User
    participant Runner as run.py
    participant Processor as MMPNERProcessor
    participant Dataset as MMPNERDataset
    participant Model as IFANERCRFModel
    participant Trainer
    
    User->>Runner: Execute training
    Runner->>Processor: Initialize with config
    Runner->>Dataset: Create train/dev/test datasets
    Runner->>Model: Initialize model
    Runner->>Trainer: Initialize with data & model
    
    Trainer->>Trainer: Set learning rates<br>(Text: lr, Vision: 3e-5, CRF: 5e-2)
    Trainer->>Model: Train for num_epochs
    loop Each epoch
        Model-->>Trainer: Forward pass & loss
        Trainer->>Model: Backward pass & optimization
        Trainer->>Trainer: Evaluate on dev set
        Trainer->>Trainer: Save if best F1 score
    end
    Trainer-->>User: Report final metrics
```

Sources: [example/ner/multimodal/run.py:68-106](), [src/deepke/name_entity_re/multimodal/modules/train.py:8-334]()

### 5.2 Evaluation Metrics

The model performance is measured using standard NER evaluation metrics:

- **Precision**: Accuracy of identified entities
- **Recall**: Coverage of actual entities
- **F1 Score**: Harmonic mean of precision and recall

The system uses the `classification_report` from the `seqeval` library to calculate these metrics.

Sources: [src/deepke/name_entity_re/multimodal/modules/train.py:113-179](), [example/ner/multimodal/README.md:16-77]()

### 5.3 Performance

IFAformer demonstrates significant improvements over text-only and other multimodal approaches:

| Approach | Model | Precision | Recall | F1 |
|----------|-------|-----------|--------|-------|
| Text only | CNN-BiLSTM-CRF | 80.00 | 78.76 | 79.37 |
| Text only | BERT-CRF | 83.32 | 83.57 | 83.44 |
| Text only | MTB | 83.88 | 83.22 | 83.55 |
| Text+Image | AdapCoAtt-BERT-CRF | 85.13 | 83.20 | 84.10 |
| Text+Image | VisualBERT_base | 84.06 | 85.39 | 84.72 |
| Text+Image | ViLBERT_base | 84.62 | 85.47 | 85.04 |
| Text+Image | UMT | 85.28 | 85.34 | 85.31 |
| Text+Image | **IFAformer** | **86.88** | **87.91** | **87.39** |

Sources: [example/ner/multimodal/README.md:16-77]()

## 6. Usage Guide

### 6.1 Installation and Setup

```
git clone https://github.com/zjunlp/DeepKE.git
cd DeepKE/example/ner/multimodal
pip install -r requirements.txt
```

Note: While the general DeepKE requires `transformers==3.4.0`, the multimodal NER component requires `transformers==4.11.3` or higher to load the CLIP model.

Sources: [example/ner/multimodal/README.md:93-102]()

### 6.2 Dataset Preparation

DeepKE's Multimodal NER uses the Twitter2015 and Twitter2017 datasets, which can be downloaded with:

```
wget 120.27.214.45/Data/ner/multimodal/data.tar.gz
tar -xzvf data.tar.gz
```

The dataset structure includes:
- `twitter15_detect`: RCNN-detected objects
- `twitter2015_aux_images`: Visual grounding objects
- `twitter2015_images`: Original images
- `train.txt`, `valid.txt`, `test.txt`: Text data in ConLL format

Sources: [example/ner/multimodal/README.md:105-118]()

### 6.3 Training

Training can be started with:

```
python run.py
```

The configuration is controlled by YAML files in the `conf` directory, including:
- `config.yaml`: Main configuration
- `train.yaml`: Training-specific parameters
- `predict.yaml`: Prediction parameters

Key configuration parameters include:
- `bert_name`: BERT model name
- `vit_name`: Vision Transformer model path
- `num_epochs`: Number of training epochs
- `batch_size`: Batch size
- `lr`: Learning rate
- `save_path`: Path to save the trained model

Sources: [example/ner/multimodal/README.md:125-139](), [example/ner/multimodal/conf/config.yaml:1-14](), [example/ner/multimodal/conf/train.yaml:1-22]()

### 6.4 Prediction

To make predictions with a trained model:

```
python predict.py
```

DeepKE also provides pre-trained models on Twitter2017 for direct use.

Sources: [example/ner/multimodal/README.md:140-145]()

## 7. Summary

The Multimodal NER module in DeepKE leverages the IFAformer architecture to integrate text and image information for enhanced named entity recognition. By using implicit feature alignment between BERT-based text encoding and ViT-based image encoding, it achieves state-of-the-art performance on benchmark datasets. The system's comprehensive approach to visual information processing—handling both original images and detected objects—makes it particularly effective for social media content analysis.

Sources: [example/ner/multimodal/README.md:9-13](), [example/ner/multimodal/README.md:16-77]()

---

# Page: Relation Extraction (RE)

# Relation Extraction (RE)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/ae/standard/README.md](example/ae/standard/README.md)
- [example/ae/standard/README_CN.md](example/ae/standard/README_CN.md)
- [example/ae/standard/conf/model/lm.yaml](example/ae/standard/conf/model/lm.yaml)
- [example/ner/standard/README.md](example/ner/standard/README.md)
- [example/ner/standard/README_CN.md](example/ner/standard/README_CN.md)
- [example/ner/standard/w2ner/README.md](example/ner/standard/w2ner/README.md)
- [example/ner/standard/w2ner/README_CN.md](example/ner/standard/w2ner/README_CN.md)
- [example/re/document/README.md](example/re/document/README.md)
- [example/re/document/conf/config.yaml](example/re/document/conf/config.yaml)
- [example/re/document/conf/hydra/output/custom.yaml](example/re/document/conf/hydra/output/custom.yaml)
- [example/re/document/conf/train.yaml](example/re/document/conf/train.yaml)
- [example/re/document/predict.py](example/re/document/predict.py)
- [example/re/document/run.py](example/re/document/run.py)
- [example/re/prepare-data/README.md](example/re/prepare-data/README.md)
- [example/re/prepare-data/README_CN.md](example/re/prepare-data/README_CN.md)
- [example/re/prepare-data/ds_label_data.py](example/re/prepare-data/ds_label_data.py)
- [example/re/standard/README.md](example/re/standard/README.md)
- [example/re/standard/README_CN.md](example/re/standard/README_CN.md)
- [example/re/standard/conf/model/lm.yaml](example/re/standard/conf/model/lm.yaml)

</details>



Relation Extraction (RE) is a fundamental task in knowledge extraction that identifies semantic relationships between entities in text. For example, in the sentence "Apple Inc. was founded by Steve Jobs," RE would identify the "founder" relationship between the entities "Apple Inc." and "Steve Jobs."

DeepKE implements multiple approaches for relation extraction to accommodate different scenarios and data availability. For named entity recognition, see [Named Entity Recognition (NER)](#5.1), and for attribute extraction, see [Attribute Extraction (AE)](#5.3).

## Overview

DeepKE's relation extraction framework encompasses several distinct approaches:

```mermaid
graph TB
    RE["Relation Extraction (RE)"]
    
    StandardRE["Standard RE"]
    FewShotRE["Few-Shot RE"]
    DocumentRE["Document-level RE"]
    MultimodalRE["Multimodal RE"]
    
    RE --> StandardRE
    RE --> FewShotRE
    RE --> DocumentRE
    RE --> MultimodalRE
    
    StandardRE --> CNN["CNN"]
    StandardRE --> RNN["RNN"]
    StandardRE --> Capsule["Capsule"]
    StandardRE --> GCN["GCN"]
    StandardRE --> Transformer["Transformer"]
    StandardRE --> BERT["BERT"]
    
    DocumentRE --> DocuNet["DocuNet"]
    
    FewShotRE --> KnowPrompt["KnowPrompt"]
    
    MultimodalRE --> IFAformer["IFAformer"]
```

Sources: [example/re/standard/README.md](example/re/standard/README.md), [example/re/standard/README_CN.md](example/re/standard/README_CN.md), [example/re/document/README.md](example/re/document/README.md)

## Standard Relation Extraction

Standard RE implements supervised learning approaches for extracting relations between entities in text using various neural network architectures. It requires a sufficient amount of labeled training data.

### Supported Models

DeepKE's standard RE module supports multiple model architectures:

1. **CNN**: Convolutional Neural Networks for relation extraction
2. **RNN**: Recurrent Neural Networks for capturing sequential information
3. **Capsule**: Capsule Networks for relation extraction
4. **GCN**: Graph Convolutional Networks based on dependency trees (implements the paper "Graph Convolution over Pruned Dependency Trees Improves Relation Extraction")
5. **Transformer**: Transformer-based architecture for relation extraction
6. **BERT**: Pre-trained language models for relation extraction

Sources: [example/re/standard/README.md:68-76](example/re/standard/README.md), [example/re/standard/README_CN.md:51-63](example/re/standard/README_CN.md)

### Data Format

The standard RE module supports three data formats:
- JSON
- CSV
- XLSX

The data should include:
- Sentences containing entity pairs
- Relation labels
- Entity positions (optional)

Example training data structure:
```
sentence,relation,head,tail
Apple Inc. was founded by Steve Jobs,founder,Apple Inc.,Steve Jobs
```

Sources: [example/re/standard/README.md:33-47](example/re/standard/README.md), [example/re/standard/README_CN.md:31-44](example/re/standard/README_CN.md)

### Training and Prediction Workflow

```mermaid
graph LR
    InputData["Input Data (CSV/JSON/XLSX)"]
    
    Preprocess["Data Preprocessing"]
    Train["Model Training (run.py)"]
    Evaluate["Model Evaluation"]
    Predict["Prediction (predict.py)"]
    
    InputData --> Preprocess
    Preprocess --> Train
    Train --> Evaluate
    Evaluate --> Predict
    
    Config["Configuration (conf/*.yaml)"]
    Config --> Train
    Config --> Evaluate
    Config --> Predict
    
    Models["Model Selection (conf/model/*.yaml)"]
    Models --> Train
    
    Checkpoints["Checkpoints"]
    Train --> Checkpoints
    Checkpoints --> Predict
    
    Logs["Training Logs"]
    Train --> Logs
```

Sources: [example/re/standard/README.md:49-66](example/re/standard/README.md), [example/re/standard/README_CN.md:45-50](example/re/standard/README_CN.md)

### Configuration

Configuration is managed using YAML files in the `conf` directory:
- `train.yaml`: Contains general training parameters
- `model/*.yaml`: Contains model-specific parameters
- `predict.yaml`: Contains parameters for prediction

For pre-trained language models, configuration is specified in `conf/model/lm.yaml`:

```yaml
model_name: lm
lm_file: 'bert-base-chinese'
num_hidden_layers: 1
type_rnn: 'LSTM'
input_size: 768
hidden_size: 100
num_layers: 1
dropout: 0.3
bidirectional: True
last_layer_hn: True
```

The training process supports multiple GPUs by setting `use_multi_gpu` to `True` in `train.yaml` and specifying GPU IDs with `gpu_ids`.

Sources: [example/re/standard/conf/model/lm.yaml](example/re/standard/conf/model/lm.yaml), [example/re/standard/README.md:51-53](example/re/standard/README.md)

## Document-level Relation Extraction

Document-level RE extracts relations from longer documents, capturing relationships that span across multiple sentences. This approach is particularly valuable when relations extend beyond sentence boundaries.

### DocuNet Model

DeepKE implements the DocuNet model for document-level relation extraction, based on the paper [DocuNet](https://arxiv.org/abs/2106.03618). The model is designed to handle the complexity of identifying relations in long texts.

Sources: [example/re/document/README.md:79-81](example/re/document/README.md)

### Training Process

The training process for document-level RE is implemented in `run.py` and includes specialized components for document processing:

```python
# Configuration and model initialization
config = AutoConfig.from_pretrained(
    cfg.config_name if cfg.config_name else cfg.model_name_or_path,
    num_labels=cfg.num_class,
)
tokenizer = AutoTokenizer.from_pretrained(
    cfg.tokenizer_name if cfg.tokenizer_name else cfg.model_name_or_path,
)
model = AutoModel.from_pretrained(
    cfg.model_name_or_path,
    from_tf=bool(".ckpt" in cfg.model_name_or_path),
    config=config,
)
model = DocREModel(config, cfg, model, num_labels=cfg.num_labels)
```

The configuration parameters specific to document-level RE include:
- `max_seq_length`: Maximum sequence length (typically 1024 for documents)
- `channel_type`: Type of channel for relation extraction (context-based)
- `max_height`: Maximum height parameter for the DocuNet model architecture

Sources: [example/re/document/run.py:212-246](example/re/document/run.py), [example/re/document/conf/train.yaml](example/re/document/conf/train.yaml)

## Data Preparation for Relation Extraction

DeepKE provides tools for preparing relation extraction data using distant supervision. This approach automatically generates relation labels by matching entity pairs in text with a knowledge base.

### Distant Supervision Process

```mermaid
graph LR
    SourceData["Source Data (JSON)"]
    TripleFile["Triple File (CSV)"]
    
    EntityPairMatching["Entity Pair Matching (ds_label_data.py)"]
    
    SourceData --> EntityPairMatching
    TripleFile --> EntityPairMatching
    
    EntityPairMatching --> LabeledData["Labeled Data"]
    
    LabeledData --> TrainingSet["Training Set (labeled_train.json)"]
    LabeledData --> DevSet["Development Set (labeled_dev.json)"]
    LabeledData --> TestSet["Test Set (labeled_test.json)"]
```

Sources: [example/re/prepare-data/ds_label_data.py](example/re/prepare-data/ds_label_data.py), [example/re/prepare-data/README.md](example/re/prepare-data/README.md), [example/re/prepare-data/README_CN.md](example/re/prepare-data/README_CN.md)

### Requirements

The distant supervision labeling tool requires:

1. **Source data** in JSON format with entity pairs:
   ```json
   [
     {
       "sentence": "This summer, the United States Embassy in Beirut, Lebanon, once again made its presence felt.",
       "head": "Lebanon",
       "tail": "Beirut",
       "head_offset": "50",
       "tail_offset": "42"
     }
   ]
   ```

2. **Triple file** in CSV format with known relations:
   ```
   head,tail,rel
   Lebanon,Beirut,/location/location/contains
   ```

3. The tool automatically:
   - Matches entity pairs with triples to generate relation labels
   - Splits data into training (80%), development (10%), and test (10%) sets by default

This approach is particularly useful when manual relation annotation is expensive or unavailable.

Sources: [example/re/prepare-data/README.md:28-119](example/re/prepare-data/README.md), [example/re/prepare-data/ds_label_data.py:20-58](example/re/prepare-data/ds_label_data.py)

## Few-Shot Relation Extraction

Few-shot RE employs the KnowPrompt methodology to extract relations when limited labeled data is available. This approach leverages prompt-based learning techniques to improve performance with small training datasets.

## Multimodal Relation Extraction

Multimodal RE uses the IFAformer model to extract relations from both text and image data, enabling the system to leverage visual cues when determining relationships between entities.

## Usage Examples

### Standard RE

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Download and prepare data**:
   ```bash
   wget 120.27.214.45/Data/re/standard/data.tar.gz
   tar -xzvf data.tar.gz
   ```

3. **Train a model**:
   ```bash
   python run.py
   ```
   
4. **Make predictions**:
   ```bash
   python predict.py
   ```

### Document-level RE

1. **Download and prepare data**:
   ```bash
   wget 120.27.214.45/Data/re/document/data.tar.gz
   tar -xzvf data.tar.gz
   ```

2. **Train a model**:
   ```bash
   python run.py
   ```
   
3. **Make predictions**:
   ```bash
   python predict.py
   ```

Sources: [example/re/standard/README.md:26-66](example/re/standard/README.md), [example/re/document/README.md:24-78](example/re/document/README.md)

## Summary

DeepKE's Relation Extraction module provides a comprehensive framework for extracting relationships between entities in text. By supporting multiple approaches (standard, few-shot, document-level, and multimodal) and various model architectures, DeepKE enables users to select the most appropriate method based on their specific use case, data availability, and computational resources.

---

# Page: Standard RE

# Standard RE

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/ae/standard/README.md](example/ae/standard/README.md)
- [example/ae/standard/README_CN.md](example/ae/standard/README_CN.md)
- [example/ae/standard/conf/model/lm.yaml](example/ae/standard/conf/model/lm.yaml)
- [example/ner/standard/README.md](example/ner/standard/README.md)
- [example/ner/standard/README_CN.md](example/ner/standard/README_CN.md)
- [example/ner/standard/w2ner/README.md](example/ner/standard/w2ner/README.md)
- [example/ner/standard/w2ner/README_CN.md](example/ner/standard/w2ner/README_CN.md)
- [example/re/prepare-data/README.md](example/re/prepare-data/README.md)
- [example/re/prepare-data/README_CN.md](example/re/prepare-data/README_CN.md)
- [example/re/prepare-data/ds_label_data.py](example/re/prepare-data/ds_label_data.py)
- [example/re/standard/README.md](example/re/standard/README.md)
- [example/re/standard/README_CN.md](example/re/standard/README_CN.md)
- [example/re/standard/conf/model/lm.yaml](example/re/standard/conf/model/lm.yaml)

</details>



## Purpose and Scope

This document details the Standard Relation Extraction (RE) module of DeepKE, which is designed for extracting relationships between entities in text using supervised learning approaches. This module supports multiple neural network architectures and works with structured training data in a standard supervised learning paradigm.

For few-shot relation extraction with limited labeled data, see [Few-Shot RE](#5.2.2). For document-level relation extraction that captures relationships across longer texts, see [Document-level RE](#5.2.3). For extraction using both text and images, see [Multimodal RE](#5.2.4).

## Architecture Overview

The Standard RE module provides an end-to-end pipeline for relation extraction tasks, from data preprocessing to model training and inference. It supports various neural network architectures and can be configured through YAML files.

### Relation Extraction Workflow

```mermaid
flowchart LR
    subgraph "Standard RE Pipeline"
        Data[("Input Data\n(CSV/JSON/XLSX)")] --> Preprocessing["DataProcessor\nTokenization/Entity Marking"]
        Preprocessing --> |"Processed Data"| Training["ModelTrainer\n(run.py)"]
        Preprocessing --> |"Processed Data"| Inference["ModelPredictor\n(predict.py)"]
        Training --> Models[("Trained Models\n(checkpoints/)")]
        Models --> Inference
        Inference --> Results["Extracted Relations"]
    end
    
    subgraph "Model Options"
        CNN["CNN"] --> Training
        RNN["BiLSTM"] --> Training
        Capsule["Capsule Network"] --> Training
        GCN["GCN"] --> Training
        Transformer["Transformer"] --> Training
        BERT["Pre-trained LM\n(BERT)"] --> Training
    end
```

Sources: [example/re/standard/README.md:68-76](), [example/re/standard/README_CN.md:51-63]()

### Data Processing and Model Architecture

```mermaid
flowchart TB
    subgraph "Input Data Structure"
        sentence["Sentence Text"] 
        head_entity["Head Entity"]
        tail_entity["Tail Entity"]
        relation["Relation Label"]
    end
    
    subgraph "Data Processing"
        tokenize["Tokenize Text"]
        mark_entities["Mark Entity Positions"]
        encode["Convert to Model Inputs"]
    end
    
    subgraph "Model Architecture"
        embedding["Word/Token Embeddings"]
        encoder["Encoder Layer\n(CNN/RNN/BERT/etc)"]
        classifier["Relation Classifier"]
    end
    
    sentence & head_entity & tail_entity --> tokenize
    tokenize --> mark_entities
    mark_entities --> encode
    encode --> embedding
    embedding --> encoder
    encoder --> classifier
    classifier --> prediction["Relation Prediction"]
```

Sources: [example/re/standard/README.md:69-75](), [example/re/standard/README_CN.md:52-62]()

## Supported Models

The Standard RE module includes multiple model architectures for relation extraction tasks:

| Model | Description | Key Features |
|-------|-------------|-------------|
| CNN | Convolutional Neural Network | Fast training, captures local patterns |
| RNN | Recurrent Neural Network | Captures sequential information |
| Capsule | Capsule Network | Better handling of spatial hierarchies |
| GCN | Graph Convolutional Network | Leverages dependency parse tree information |
| Transformer | Self-attention based model | Captures long-range dependencies |
| BERT | Pre-trained language model | Leverages contextual representations |

Each model can be selected and configured through the configuration files in the `conf` folder.

Sources: [example/re/standard/README.md:68-76](), [example/re/standard/README_CN.md:51-63]()

## Data Format and Preparation

### Supported Data Formats

The module supports three data formats:
- JSON
- CSV
- XLSX

### Data Structure

Each entry in the dataset should contain:
- A sentence
- A head entity
- A tail entity
- A relation label

### Data Files

Standard dataset structure requires:
- `train.csv`: Training dataset
- `valid.csv`: Validation dataset
- `test.csv`: Test dataset
- `relation.csv`: Relation type definitions

### Data Labeling with Distant Supervision

For cases where only sentences and entity pairs are available without relation labels, DeepKE provides a distant supervision based relation labeling tool:

```mermaid
flowchart LR
    subgraph "Distant Supervision Labeling Process"
        source["Source Data\n(Sentences + Entity Pairs)"] --> matching["Entity Pair Matching"]
        triples["Knowledge Base Triples"] --> matching
        matching --> labeled["Labeled Data"]
        labeled --> split["Train/Dev/Test Split"]
        split --> output["Output Files\n(JSON format)"]
    end
```

The labeling tool matches entity pairs in your sentences against a knowledge base of triples (head, tail, relation) to automatically assign relation labels.

Sources: [example/re/prepare-data/README.md:5-153](), [example/re/prepare-data/README_CN.md:5-152](), [example/re/prepare-data/ds_label_data.py:1-63]()

## Configuration System

The Standard RE module uses a configuration system based on YAML files to control model parameters, training settings, and prediction options.

### Configuration Files Structure

```mermaid
flowchart TD
    root["conf/"] --> model_dir["model/"]
    root --> train["train.yaml"]
    root --> predict["predict.yaml"]
    root --> config["config.yaml"]
    
    model_dir --> cnn["cnn.yaml"]
    model_dir --> rnn["rnn.yaml"]
    model_dir --> lm["lm.yaml"]
    model_dir --> capsule["capsule.yaml"]
    model_dir --> gcn["gcn.yaml"]
    model_dir --> transformer["transformer.yaml"]
```

### Key Configuration Parameters

| Config File | Parameter | Description |
|-------------|-----------|-------------|
| model/*.yaml | model_name | Name of the model architecture |
| lm.yaml | lm_file | Path or name of pre-trained language model |
| lm.yaml | num_hidden_layers | Number of transformer layers to use |
| train.yaml | learning_rate | Learning rate for optimization |
| train.yaml | batch_size | Batch size for training |
| train.yaml | epochs | Number of training epochs |
| train.yaml | use_multi_gpu | Whether to use multiple GPUs for training |
| train.yaml | gpu_ids | IDs of GPUs to use, comma-separated |
| predict.yaml | fp | Path to the trained model for prediction |

Sources: [example/re/standard/conf/model/lm.yaml:1-21]()

## Training Process

### Setting Up Training

1. Clone the repository:
   ```bash
   git clone https://github.com/zjunlp/DeepKE.git
   cd DeepKE/example/re/standard
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Download the dataset:
   ```bash
   wget 120.27.214.45/Data/re/standard/data.tar.gz
   tar -xzvf data.tar.gz
   ```

### Running Training

To start training, run:
```bash
python run.py
```

Training logs are saved in the `logs` folder, and model checkpoints are saved in the `checkpoints` folder.

### Multi-GPU Training

The Standard RE module supports multi-GPU training. To enable it:
1. Set `use_multi_gpu` to `True` in `train.yaml`
2. Configure `gpu_ids` with comma-separated GPU indices

The first GPU listed will be the main computation device and requires slightly more memory.

Sources: [example/re/standard/README.md:21-59](), [example/re/standard/README_CN.md:20-49]()

## Inference Process

### Setting Up Prediction

1. Edit `conf/predict.yaml` to specify the path to the trained model checkpoint
2. Ensure you're using the absolute path to the model file, such as `xxx/checkpoints/2019-12-03_17-35-30/cnn_epoch21.pth`

### Running Prediction

To make predictions, run:
```bash
python predict.py
```

Sources: [example/re/standard/README.md:60-66](), [example/re/standard/README_CN.md:48-49]()

## Model Details and Implementation

### Language Model Integration

When using pre-trained language models like BERT, the Standard RE module offers several configuration options:

```yaml
model_name: lm
lm_file: 'bert-base-chinese'  # Path or name of pre-trained model
num_hidden_layers: 1  # Number of transformer layers to use

# BiLSTM parameters when combined with language model
type_rnn: 'LSTM'
input_size: 768  # Size of BERT embeddings
hidden_size: 100
num_layers: 1
dropout: 0.3
bidirectional: True
```

For smaller datasets, reducing the number of transformer layers may improve convergence and performance.

Sources: [example/re/standard/conf/model/lm.yaml:1-21]()

### GCN Model for Dependency Parsing

The GCN model is based on the paper ["Graph Convolution over Pruned Dependency Trees Improves Relation Extraction"](https://aclanthology.org/D18-1244.pdf). It leverages dependency parsing information to better capture the structural relationships between entities.

```mermaid
flowchart TB
    subgraph "GCN Model Architecture"
        input["Input Sentence"] --> parsing["Dependency Parsing"]
        parsing --> tree["Dependency Tree"]
        tree --> pruning["Tree Pruning"]
        pruning --> gcn["Graph Convolution"]
        gcn --> features["Entity Representations"]
        features --> classifier["Relation Classifier"]
    end
```

The GCN model:
1. Parses the dependency structure of the input sentence
2. Prunes the dependency tree to focus on relevant paths
3. Applies graph convolution operations to capture structural information
4. Generates entity representations informed by syntactic structure
5. Classifies the relation between entities

Sources: [example/re/standard/README.md:73-74](), [example/re/standard/README_CN.md:58-59]()

## Comparison with Other RE Modules

The Standard RE module differs from other relation extraction approaches in DeepKE in several ways:

| Module | Learning Paradigm | Key Features | Use Case |
|--------|------------------|--------------|----------|
| Standard RE | Full supervision | Multiple model architectures<br>Traditional and pre-trained models | When you have sufficient labeled data |
| Few-Shot RE | Few-shot learning | Knowledge-aware prompt tuning<br>KnowPrompt methodology | When labeled data is limited |
| Document-level RE | Full supervision | Cross-sentence relation extraction<br>Document-level context | When relations span across sentences |
| Multimodal RE | Full supervision | Text-image fusion<br>IFAformer architecture | When you have both text and image data |

This module is most suitable for scenarios with sufficient labeled training data and where relations exist within single sentences.

Sources: [example/re/standard/README.md:1-85](), [example/re/standard/README_CN.md:1-72]()

## Related Modules and Extensions

The Standard RE module is part of DeepKE's broader knowledge extraction framework, which includes:

- **Named Entity Recognition (NER)**: Identifies entities in text that can be used for relation extraction
- **Attribute Extraction (AE)**: Extracts attributes of entities
- **Triple Extraction**: Joint extraction of entities and relations in a single pass
- **LLM-based Knowledge Extraction**: Newer approaches using large language models

For attribute extraction, which shares similar model architectures with relation extraction, see [Standard AE](#5.3).

Sources: Content derived from the high-level diagrams provided in the prompt

---

# Page: Few-Shot RE

# Few-Shot RE

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/re/few-shot/README.md](example/re/few-shot/README.md)
- [example/re/few-shot/README_CN.md](example/re/few-shot/README_CN.md)
- [example/re/few-shot/conf/config.yaml](example/re/few-shot/conf/config.yaml)
- [example/re/few-shot/conf/hydra/output/custom.yaml](example/re/few-shot/conf/hydra/output/custom.yaml)
- [example/re/few-shot/conf/train.yaml](example/re/few-shot/conf/train.yaml)
- [example/re/few-shot/predict.py](example/re/few-shot/predict.py)
- [example/re/few-shot/run.py](example/re/few-shot/run.py)

</details>



## Purpose and Scope

This document provides detailed information about the Few-Shot Relation Extraction (RE) module in DeepKE. Few-Shot RE addresses the challenge of extracting relations between entities when only limited labeled data is available. It implements the KnowPrompt methodology, which leverages prompt-tuning with knowledge integration for effective relation extraction in low-resource scenarios.

For information about standard supervised relation extraction, see [Standard RE](#5.2.1). For document-level relation extraction, see [Document-level RE](#5.2.3).

Sources: [example/re/few-shot/README.md:16-22]()

## Model Architecture

Few-Shot RE in DeepKE is based on the KnowPrompt approach, introduced in the paper "KnowPrompt: Knowledge-aware Prompt-tuning with Synergistic Optimization for Relation Extraction" (WWW 2022). The model utilizes a pre-trained language model (typically BERT) combined with prompt-based tuning to improve relation extraction in scenarios with limited labeled data.

### KnowPrompt Model

```mermaid
flowchart TD
    subgraph "KnowPrompt Architecture"
        PT["Pre-trained Language Model<br>(BERT)"]
        
        subgraph "Knowledge-aware Prompting"
            EP["Entity Prompt<br>(ptune_k tokens)"]
            RP["Relation Prompt<br>(label words)"]
            MT["Marker Tokens<br>[E1], [/E1], [E2], [/E2]"]
        end
        
        subgraph "Synergistic Optimization"
            TO["Template Optimizer"]
            LO["Label Word Optimizer"]
        end
        
        Input["Input Text"] --> MT
        MT --> EP
        EP & RP --> PT
        PT --> LO
        PT --> TO
        LO & TO --> Output["Relation Prediction"]
    end
```

The KnowPrompt architecture enhances prompt-tuning with relation-specific knowledge by:

1. **Entity Markers**: Using special tokens (`[E1]`, `[/E1]`, `[E2]`, `[/E2]`) to highlight subject and object entities in the text
2. **Entity Prompts**: Introducing learnable prompt tokens (`ptune_k` parameter in configuration) around entity mentions
3. **Relation Prompts**: Using label words (verbalizations) that represent relations semantically
4. **Synergistic Optimization**: Jointly optimizing the template and label word selection

Sources: [example/re/few-shot/README.md:16-22](), [example/re/few-shot/conf/train.yaml:60]()

## Implementation Details

The Few-Shot RE module implementation consists of several key components working together to enable effective relation extraction with limited training examples.

### System Components and Data Flow

```mermaid
flowchart TD
    subgraph "Few-Shot RE System"
        RD["REDataset<br>(Data Loading/Processing)"]
        BLM["BertLitModel<br>(Training Logic)"]
        BERT["AutoModelForMaskedLM<br>(Transformer Model)"]
        HC["Hydra Configuration<br>(config.yaml, train.yaml)"]
        
        subgraph "Data Processing"
            LW["get_label_word()<br>(Map Relations to Words)"]
            KS["generate_k_shot()<br>(Few-Shot Sampling)"]
        end
        
        subgraph "Training Pipeline"
            OP["Optimizer<br>(AdamW)"]
            SC["Scheduler<br>(Linear with Warmup)"]
            LS["Loss Calculation"]
        end
    end
    
    HC --> RD
    HC --> BLM
    RD --> LW
    RD --> KS
    KS --> RD
    LW --> RD
    RD --> BLM
    BLM --> BERT
    BLM --> OP
    OP --> SC
    BLM --> LS
    BERT --> LS
```

### Key Classes and Methods

- **REDataset**: Handles data loading, preprocessing, and tokenization
- **BertLitModel**: Contains the training logic, loss calculation, and evaluation metrics
- **get_label_word()**: Maps relation labels to their verbalized forms as tokens
- **generate_k_shot()**: Creates k-shot (few-shot) datasets from the original data

Sources: [example/re/few-shot/run.py:16-67](), [example/re/few-shot/predict.py:16-31]()

## Configuration

The Few-Shot RE module uses Hydra for configuration management, with settings defined in YAML files.

### Main Configuration Parameters

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `model_name_or_path` | Pre-trained model identifier | `bert-base-uncased` |
| `ptune_k` | Number of prompt tokens | 7 |
| `t_lambda` | Synergistic optimization parameter | 0.001 |
| `data_dir` | Dataset directory | `data/k-shot/8-1` |
| `max_seq_length` | Maximum sequence length | 256 |
| `batch_size` | Training batch size | 16 |
| `lr` | Learning rate | 3e-05 |
| `num_train_epochs` | Number of training epochs | 30 |
| `use_prompt` | Whether to use prompt-tuning | True |

The configuration can be customized through the YAML files in the `conf` directory.

Sources: [example/re/few-shot/conf/config.yaml:1-6](), [example/re/few-shot/conf/train.yaml:1-84]()

## Training Process

The training process for Few-Shot RE follows these steps:

1. **Data Preparation**: Loads and processes the few-shot dataset
2. **Model Initialization**: Initializes a pre-trained language model (BERT by default)
3. **Prompt Construction**: Sets up entity markers and prompt tokens
4. **Training Loop**: Trains the model with synergistic optimization
5. **Evaluation**: Evaluates the model on validation data using F1 score
6. **Model Saving**: Saves the best model based on validation performance

```mermaid
sequenceDiagram
    participant U as User
    participant R as run.py
    participant D as REDataset
    participant M as BertLitModel
    participant B as BERT Model
    participant O as Optimizer
    
    U->>R: Execute python run.py
    R->>R: Load configuration
    R->>D: Initialize dataset
    R->>D: Process label words
    R->>D: Generate k-shot samples
    R->>B: Initialize pre-trained model
    R->>M: Create BertLitModel
    R->>D: Setup data loaders
    
    loop For each epoch
        R->>M: Training step
        M->>B: Forward pass
        B->>M: Return logits
        M->>M: Calculate loss
        M->>O: Backpropagate and update
        
        R->>M: Validation step
        M->>M: Calculate metrics
        M->>R: Return F1 score
        
        alt Best F1 score
            R->>R: Save model checkpoint
        end
    end
```

Sources: [example/re/few-shot/run.py:33-157]()

## Prediction Process

The prediction process involves:

1. **Model Loading**: Loads a trained model from a checkpoint
2. **Data Processing**: Processes test data
3. **Inference**: Runs the model on test data
4. **Evaluation**: Calculates and reports test metrics

Sources: [example/re/few-shot/predict.py:31-78]()

## Usage Guide

### Installation

```
git clone https://github.com/zjunlp/DeepKE.git
cd DeepKE/example/re/few-shot
pip install -r requirements.txt
```

### Data Preparation

The module uses the SEMEVAL dataset by default:
```
wget 120.27.214.45/Data/re/few_shot/data.tar.gz
tar -xzvf data.tar.gz
```

Key data files:
- `rel2id.json`: Relation labels to IDs mapping
- `train.txt`: Training data
- `val.txt`: Validation data
- `test.txt`: Test data

Sources: [example/re/few-shot/README.md:24-54]()

### Training

```
python run.py
```

Training parameters can be configured in the YAML files:
- `conf/config.yaml`: Main configuration file
- `conf/train.yaml`: Training-specific configuration

### Prediction

```
python predict.py
```

Sources: [example/re/few-shot/README.md:56-65]()

## Data Augmentation

DeepKE provides data augmentation methods to enhance performance with limited labeled data. These methods are available in the `DA` directory under the few-shot RE module.

Sources: [example/re/few-shot/README.md:55](), [example/re/few-shot/README_CN.md:53]()

## Integration with Other DeepKE Components

The Few-Shot RE module can be integrated with other DeepKE components through the shared configuration system and data structures. The module adheres to the overall DeepKE architecture, making it compatible with the broader knowledge extraction pipeline.

## References

- Chen, X., Zhang, N., Xie, X., Deng, S., Yao, Y., Tan, C., Huang, F., Si, L., & Chen, H. (2022). KnowPrompt: Knowledge-aware Prompt-tuning with Synergistic Optimization for Relation Extraction. In Proceedings of the ACM Web Conference 2022 (WWW '22).

Sources: [example/re/few-shot/README.md:80-115]()

---

# Page: Document-level RE

# Document-level RE

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/re/document/README.md](example/re/document/README.md)
- [example/re/document/conf/config.yaml](example/re/document/conf/config.yaml)
- [example/re/document/conf/hydra/output/custom.yaml](example/re/document/conf/hydra/output/custom.yaml)
- [example/re/document/conf/train.yaml](example/re/document/conf/train.yaml)
- [example/re/document/predict.py](example/re/document/predict.py)
- [example/re/document/run.py](example/re/document/run.py)

</details>



## Purpose and Scope

This document explains the Document-level Relation Extraction (DocRE) module in DeepKE, which extracts relationships between entities across an entire document. Unlike sentence-level RE (see [Standard RE](#5.2.1) and [Few-Shot RE](#5.2.2)), document-level RE addresses the challenge of capturing long-range dependencies and reasoning across multiple sentences to identify complex relations.

The DeepKE Document-level RE implementation is based on DocuNet, a state-of-the-art architecture for document-level relation extraction that leverages transformer-based language models and advanced context modeling techniques.

## System Overview

Document-level RE processes entire documents to extract relationships between entities that might be mentioned in different parts of the text. This task requires modeling complex document structure and understanding cross-sentence context.

```mermaid
flowchart TB
    subgraph "Document-level RE System"
        InputDocument["Input Document"] --> DataPreprocessing["Data Preprocessing"]
        DataPreprocessing --> EntityRecognition["Entity Recognition & Positioning"]
        EntityRecognition --> ContextModeling["Context-based Encoding"]
        ContextModeling --> RelationClassification["Relation Classification"]
        RelationClassification --> OutputTriples["Entity-Relation Triples"]
    end
```

Sources: [example/re/document/README.md:79-81](), [example/re/document/run.py:13-14]()

## Architecture Components

The Document-level RE module consists of several key components that work together to process documents and extract relations.

```mermaid
flowchart TB
    subgraph "DeepKE Document-level RE Architecture"
        Input["Input Document"] --> Tokenizer["AutoTokenizer"]
        Tokenizer --> Dataset["ReadDataset"]
        Dataset --> DataLoader["DataLoader"]
        
        DataLoader --> DocREModel["DocREModel"]
        
        subgraph "DocREModel Components"
            BertModel["Transformer Model\n(RoBERTa)"]
            Extractor["Entity Context Extractor"]
            Bilinear["Relation Classifier"]
        end
        
        DocREModel --> OutputPredict["Relation Predictions"]
        OutputPredict --> PostProcess["to_official\nConverter"]
        PostProcess --> FinalOutput["JSON Results"]
    end
```

Sources: [example/re/document/run.py:217-243](), [example/re/document/predict.py:49-75]()

## Model Architecture

The core of the Document-level RE module is the DocREModel, which implements the DocuNet architecture. DocuNet is designed specifically for document-level relation extraction with efficient context modeling.

```mermaid
flowchart LR
    subgraph "DocREModel"
        I["Input Tokens"] --> E["Encoder\n(Transformer)"]
        E --> C["Context Modeling"]
        C --> EE["Entity Representation"]
        EE --> B["Bilinear Layer"]
        B --> O["Relation Classification"]
    end
```

Key components of the model include:
- **Transformer Encoder**: Processes the document text (RoBERTa by default)
- **Entity Context Extractor**: Extracts entity representations from the encoded document
- **Relation Classifier**: Determines the relationships between entity pairs

Sources: [example/re/document/run.py:242-243](), [example/re/document/README.md:79-81]()

## Data Processing

### Dataset Format

The Document-level RE module uses the DocRED dataset format, which includes:

| File | Description |
|------|-------------|
| `train_annotated.json` | Manually annotated training data |
| `train_distant.json` | Training data generated by distant supervision |
| `dev.json` | Validation set |
| `test.json` | Test set for final evaluation |
| `rel_info.json` | Relation set information |
| `rel2id.json` | Mapping from relation labels to IDs |

Sources: [example/re/document/README.md:40-51]()

### Data Processing Pipeline

```mermaid
flowchart LR
    subgraph "Data Processing Pipeline"
        J["JSON Document"] --> T["Tokenization"]
        T --> EP["Entity Position Marking"]
        EP --> HT["Head-Tail Entity Pair Generation"]
        HT --> FM["Feature Matrix Creation"]
        FM --> B["Batch Creation"]
    end
```

The `ReadDataset` class handles this processing, converting raw JSON documents into features that can be fed into the model.

Sources: [example/re/document/run.py:220](), [example/re/document/predict.py:57]()

## Training Process

The training process for Document-level RE involves the following steps:

1. **Data Loading**: Load and preprocess documents from the DocRED dataset
2. **Model Initialization**: Initialize the DocREModel with a pre-trained transformer
3. **Training Loop**: Train the model using mini-batch gradient descent
4. **Evaluation**: Periodically evaluate the model on the validation set
5. **Model Saving**: Save the best model based on F1 score

```mermaid
flowchart TB
    subgraph "Training Process"
        Dataset["Dataset Loading"] --> ModelInit["Model Initialization"]
        ModelInit --> TrainingLoop["Training Loop"]
        TrainingLoop --> BatchProcess["Process Batch"]
        BatchProcess --> Forward["Forward Pass"]
        Forward --> Loss["Calculate Loss"]
        Loss --> Backward["Backward Pass"]
        Backward --> OptimStep["Optimizer Step"]
        OptimStep --> Evaluation["Periodic Evaluation"]
        Evaluation --> ModelSave["Save Best Model"]
        
        TrainingLoop --> |Next Epoch| BatchProcess
    end
```

Sources: [example/re/document/run.py:18-153]()

### Training Configuration

Key training parameters (from `train.yaml`):

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `model_name_or_path` | `roberta-base` | Pre-trained model to use |
| `max_seq_length` | 1024 | Maximum sequence length |
| `train_batch_size` | 2 | Training batch size |
| `learning_rate` | 0.0004 | Learning rate for optimizer |
| `bert_lr` | 3e-05 | Learning rate for BERT layers |
| `num_train_epochs` | 30 | Number of training epochs |
| `gradient_accumulation_steps` | 2 | Steps before parameter update |
| `warmup_ratio` | 0.06 | Ratio of warmup steps |

Sources: [example/re/document/conf/train.yaml:1-32]()

## Inference Process

Inference is performed using the `predict.py` script, which loads a trained model and runs prediction on new documents:

```mermaid
flowchart LR
    subgraph "Inference Process"
        I["Input Document"] --> P["Preprocessing"]
        P --> M["Model Inference"]
        M --> PP["Post-processing"]
        PP --> O["JSON Output"]
    end
```

The prediction output is a JSON file containing the extracted relation triples from the document.

Sources: [example/re/document/predict.py:16-84]()

## Example Usage

### Training

To train a Document-level RE model:

1. First, download the required DocRED dataset:
   ```bash
   wget 120.27.214.45/Data/re/document/data.tar.gz
   tar -xzvf data.tar.gz
   ```

2. Run the training script:
   ```bash
   python run.py
   ```

The trained model will be saved at the path specified in the configuration (default: `./model_roberta.pt`).

Sources: [example/re/document/README.md:53-69]()

### Prediction

To make predictions with a trained model:

```bash
python predict.py
```

This will generate a `result.json` file containing the extracted relations.

Sources: [example/re/document/README.md:71-77]()

## Configuration Options

DeepKE Document-level RE uses Hydra for configuration management. The main configuration files are:

- `conf/config.yaml`: Main configuration file
- `conf/train.yaml`: Training-specific parameters

You can modify these files to customize model architecture, training parameters, data paths, and other settings.

Sources: [example/re/document/conf/config.yaml:1-5](), [example/re/document/conf/train.yaml:1-32]()

## Performance and Limitations

The Document-level RE module using DocuNet architecture achieves state-of-the-art performance on the DocRED dataset. However, it has some limitations:

1. High computational requirements due to processing long documents
2. Limited by the maximum sequence length of the transformer model (1024 tokens by default)
3. May struggle with extremely complex reasoning patterns across distant sentences

## Conclusion

The Document-level RE module in DeepKE provides a powerful solution for extracting relations across entire documents. By leveraging transformer-based models and specialized architectures like DocuNet, it can effectively capture long-range dependencies and complex relationships between entities mentioned throughout a document.

---

# Page: Multimodal RE

# Multimodal RE

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/ner/multimodal/README.md](example/ner/multimodal/README.md)
- [example/ner/multimodal/README_CN.md](example/ner/multimodal/README_CN.md)
- [example/ner/multimodal/mner_model.png](example/ner/multimodal/mner_model.png)
- [example/re/multimodal/README.md](example/re/multimodal/README.md)
- [example/re/multimodal/README_CN.md](example/re/multimodal/README_CN.md)
- [example/re/multimodal/mre_model.png](example/re/multimodal/mre_model.png)

</details>



## Purpose and Scope

This document covers the Multimodal Relation Extraction (Multimodal RE) component of DeepKE, which extracts relationships between entities using both text and image data. Multimodal RE extends traditional text-based relation extraction by incorporating visual information, enhancing extraction accuracy, especially for visually-related entities and relationships.

For information about other relation extraction approaches in DeepKE, see:
- Standard RE for text-only supervised relation extraction [(5.2.1)](#5.2.1)
- Few-Shot RE for low-resource scenarios [(5.2.2)](#5.2.2)
- Document-level RE for capturing relationships across longer texts [(5.2.3)](#5.2.3)

Sources: [example/re/multimodal/README.md:1-9]()

## Model Architecture: IFAformer

IFAformer (Implicit Feature Alignment Transformer) is the core model for the Multimodal RE component in DeepKE. It features a dual-encoder architecture with implicit feature alignment, using unified Transformer structures for both visual and textual processing without explicitly designing modal alignment modules.

```mermaid
flowchart TD
    subgraph "IFAformer Architecture"
        Input["Input: Text + Image"]
        TextEncoder["Text Encoder (BERT)"]
        VisualEncoder["Visual Encoder (CLIP-ViT)"]
        LocalVisual["Local Visual Features\n(Visual Objects)"]
        CrossModal["Cross-Modal Feature Processing"]
        Classifier["Relation Classifier"]
        Output["Relation Prediction"]
        
        Input --> TextEncoder
        Input --> VisualEncoder
        Input --> LocalVisual
        TextEncoder --> CrossModal
        VisualEncoder --> CrossModal
        LocalVisual --> CrossModal
        CrossModal --> Classifier
        Classifier --> Output
    end
```

The architecture has the following key components:

1. **Text Encoder**: Processes the textual input using a pre-trained BERT model to extract contextual embeddings.

2. **Visual Encoder**: Uses CLIP-ViT (Vision Transformer from CLIP) to extract global visual features from the entire image.

3. **Local Visual Features**: Incorporates visual objects detected using:
   - RCNN (Region-based Convolutional Neural Network)
   - Visual grounding techniques

4. **Cross-Modal Processing**: Implements implicit feature alignment between text and visual modalities without explicit alignment structures.

5. **Relation Classifier**: A classification layer that predicts relationship types based on the fused multimodal features.

Sources: [example/re/multimodal/README.md:7-13](), [example/re/multimodal/README_CN.md:7-14]()

## Implementation Structure

The Multimodal RE component is organized as follows in the DeepKE codebase:

```mermaid
graph TD
    subgraph "Multimodal RE Directory Structure"
        root["example/re/multimodal/"]
        conf["conf/ (Configuration Files)"]
        train_yaml["conf/train.yaml"]
        predict_yaml["conf/predict.yaml"]
        model_yaml["conf/model/*.yaml"]
        
        data["data/ (MNRE Dataset)"]
        img_detect["data/img_detect/ (RCNN Detected Objects)"]
        img_vg["data/img_vg/ (Visual Grounding Objects)"]
        img_org["data/img_org/ (Original Images)"]
        txt["data/txt/ (Text Data)"]
        rel2id["data/ours_rel2id.json (Relation Set)"]
        
        code["Code Files"]
        run["run.py (Training Entry)"]
        predict["predict.py (Prediction Entry)"]
        
        checkpoint["checkpoint/ (Saved Models)"]
        
        root --> conf
        root --> data
        root --> code
        root --> checkpoint
        
        conf --> train_yaml
        conf --> predict_yaml
        conf --> model_yaml
        
        data --> img_detect
        data --> img_vg
        data --> img_org
        data --> txt
        data --> rel2id
        
        code --> run
        code --> predict
    end
```

The implementation integrates with the broader DeepKE framework while maintaining a modular structure specific to multimodal relation extraction tasks.

Sources: [example/re/multimodal/README.md:114-166](), [example/re/multimodal/README_CN.md:113-145]()

## Dataset: MNRE

The Multimodal RE component uses the MNRE (Multimodal Named Relation Extraction) dataset, which contains:

1. Text data with annotated entity pairs and their relations
2. Corresponding images related to the text
3. Detected visual objects to enhance relational understanding

The dataset is organized as follows:

| Component | Description |
|-----------|-------------|
| `img_detect` | Objects detected using RCNN |
| `img_vg` | Objects detected using visual grounding |
| `img_org` | Original images |
| `txt` | Text data with relation annotations |
| `vg_data` | Binding between original images and visual grounding data |
| `ours_rel2id.json` | Relation set mapping |

Visual objects are detected using two complementary approaches:
- **RCNN (Faster R-CNN)**: Region-based object detection
- **Visual Grounding**: Alignment of textual entities with image regions

Sources: [example/re/multimodal/README.md:126-137](), [example/re/multimodal/README_CN.md:126-137]()

## Usage Workflow

```mermaid
flowchart LR
    subgraph "Multimodal RE Workflow"
        download["Download Code & Data"]
        install["Install Dependencies"]
        configure["Configure Parameters"]
        train["Train Model (run.py)"]
        checkpoint["Save Checkpoint"]
        predict["Predict Relations (predict.py)"]
        
        download --> install
        install --> configure
        configure --> train
        train --> checkpoint
        checkpoint --> predict
    end
```

### Installation and Setup

1. Clone the DeepKE repository:
   ```bash
   git clone https://github.com/zjunlp/DeepKE.git
   cd DeepKE/example/re/multimodal
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Download the MNRE dataset:
   ```bash
   wget 120.27.214.45/Data/re/multimodal/data.tar.gz
   tar -xzvf data.tar.gz
   ```

> **Note:** There is a compatibility issue with transformers versions. While DeepKE generally requires `transformers==3.4.0`, the CLIP-ViT model needs `transformers==4.11.3`. Consider downloading the pre-trained model from Hugging Face and using the local path to load it.

Sources: [example/re/multimodal/README.md:100-137](), [example/re/multimodal/README_CN.md:101-128]()

### Training and Evaluation

1. **Configuration**: 
   - Parameters, model paths, and other configurations are stored in `.yaml` files in the `conf` directory.
   - Key configuration files:
     - `train.yaml`: Training parameters
     - `predict.yaml`: Prediction parameters

2. **Training**:
   ```bash
   python run.py
   ```
   - Trained models are saved in the `checkpoint` directory by default.
   - To continue training from a previous checkpoint, modify `load_path` in `train.yaml`.

3. **Prediction**:
   ```bash
   python predict.py
   ```
   - Set the trained model path in `predict.yaml` before prediction.
   - Pre-trained models for MNRE are available for direct use.

Sources: [example/re/multimodal/README.md:147-166](), [example/re/multimodal/README_CN.md:138-145]()

## Experimental Results

IFAformer achieves state-of-the-art performance on the MNRE dataset, significantly outperforming both text-only and other multimodal approaches.

### Performance Comparison

| Methods | Acc | Precision | Recall | F1 |
|---------|-----|-----------|--------|------|
| **Text-Only** |
| PCNN* | 73.36 | 69.14 | 43.75 | 53.59 |
| BERT* | 71.13 | 58.51 | 60.16 | 59.32 |
| MTB* | 75.34 | 63.28 | 65.16 | 64.20 |
| **Text+Image** |
| BERT+SG+Att | 74.59 | 60.97 | 66.56 | 63.64 |
| ViLBERT | 74.89 | 64.50 | 61.86 | 63.61 |
| MEGA | 76.15 | 64.51 | 68.44 | 66.41 |
| **IFAformer (Ours)** |
| Vanilla IFAformer | 87.75 | 69.90 | 68.11 | 68.99 |
| w/o Text Attn. | 76.21 | 66.95 | 61.72 | 64.23 |
| w/ Visual Objects | **92.38** | **82.59** | **80.78** | **81.67** |

### Key Findings

1. **Visual Objects Impact**: The most significant improvement comes from incorporating visual objects (RCNN + visual grounding), achieving 81.67% F1 score.

2. **Text Attention Importance**: Removing text attention mechanisms reduces performance significantly, highlighting the importance of textual context.

3. **Multimodal Superiority**: All multimodal approaches outperform text-only methods, demonstrating the value of visual information for relation extraction.

Sources: [example/re/multimodal/README.md:15-98](), [example/re/multimodal/README_CN.md:16-99]()

## Integration with DeepKE Framework

```mermaid
flowchart TD
    subgraph "DeepKE Framework Integration"
        Core["DeepKE Core"]
        
        subgraph "Relation Extraction"
            RE_Standard["Standard RE"]
            RE_FewShot["Few-Shot RE"]
            RE_Document["Document-level RE"]
            RE_Multimodal["Multimodal RE (IFAformer)"]
        end
        
        subgraph "Other Tasks"
            NER["Named Entity Recognition"]
            AE["Attribute Extraction"]
            Triple["Triple Extraction"]
            LLM["LLM-based Extraction"]
        end
        
        Core --> RE_Standard & RE_FewShot & RE_Document & RE_Multimodal
        Core --> NER & AE & Triple & LLM
        
        subgraph "Multimodal RE Components"
            IFAformer["IFAformer Model"]
            TextEnc["Text Encoder"]
            VisualEnc["Visual Encoder"]
            ObjDetection["Object Detection"]
            DataProc["Data Processing"]
        end
        
        RE_Multimodal --> IFAformer
        IFAformer --> TextEnc & VisualEnc & ObjDetection & DataProc
    end
```

The Multimodal RE component fits into the broader DeepKE framework as one of the specialized relation extraction modules. It shares the core infrastructure with other components while implementing its unique multimodal architecture.

Key integration points:

1. **Configuration System**: Uses the same Hydra-based configuration system as other DeepKE components.

2. **Entry Points**: Shares common entry point patterns with `run.py` for training and `predict.py` for inference.

3. **Extension of RE**: Extends the standard relation extraction capabilities with multimodal features.

4. **Model Architecture**: Contributes the IFAformer architecture for multimodal processing.

Sources: [example/re/multimodal/README.md:7-13](), [example/re/multimodal/README_CN.md:7-14]()

## Requirements and Dependencies

The Multimodal RE component has the following dependencies:

- Python 3.8
- torch 1.5
- transformers 3.4.0 (but CLIP-ViT requires transformers 4.11.3)
- hydra-core 1.0.6
- deepke

Handling the transformers version conflict:
1. Download the pre-trained CLIP-ViT model from Hugging Face: `openai/clip-vit-base-patch32`
2. Use the local path to load the model instead of downloading it at runtime

Sources: [example/re/multimodal/README.md:100-110](), [example/re/multimodal/README_CN.md:101-109]()

## References

The IFAformer model is described in detail in the following paper:

```
Li, L., Chen, X., Qiao, S., Xiong, F., Chen, H., & Zhang, N. (2022). 
On Analyzing the Role of Image for Visual-enhanced Relation Extraction. 
AAAI Student Abstract and Poster Program (AAAI SA'23).
```

The original paper provides detailed technical explanations and analysis of visual information's role in relation extraction.

Sources: [example/re/multimodal/README.md:168-191](), [example/re/multimodal/README_CN.md:147-170]()

---

# Page: Attribute Extraction (AE)

# Attribute Extraction (AE)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/ae/standard/README.md](example/ae/standard/README.md)
- [example/ae/standard/README_CN.md](example/ae/standard/README_CN.md)
- [example/ae/standard/conf/model/lm.yaml](example/ae/standard/conf/model/lm.yaml)
- [example/ner/standard/README.md](example/ner/standard/README.md)
- [example/ner/standard/README_CN.md](example/ner/standard/README_CN.md)
- [example/ner/standard/w2ner/README.md](example/ner/standard/w2ner/README.md)
- [example/ner/standard/w2ner/README_CN.md](example/ner/standard/w2ner/README_CN.md)
- [example/re/prepare-data/README.md](example/re/prepare-data/README.md)
- [example/re/prepare-data/README_CN.md](example/re/prepare-data/README_CN.md)
- [example/re/prepare-data/ds_label_data.py](example/re/prepare-data/ds_label_data.py)
- [example/re/standard/README.md](example/re/standard/README.md)
- [example/re/standard/README_CN.md](example/re/standard/README_CN.md)
- [example/re/standard/conf/model/lm.yaml](example/re/standard/conf/model/lm.yaml)

</details>



Attribute Extraction (AE) is a core knowledge extraction task in DeepKE that focuses on identifying and extracting attributes or properties associated with entities. While Named Entity Recognition (NER) identifies entities and Relation Extraction (RE) focuses on relationships between entities, Attribute Extraction completes the knowledge graph by extracting specific properties that characterize individual entities.

This page documents the standard Attribute Extraction implementation in DeepKE, covering its architecture, supported models, data formats, and usage instructions.

## System Architecture

Attribute Extraction in DeepKE follows a supervised learning approach where the system learns to classify entity-attribute pairs from annotated training data.

```mermaid
flowchart TD
    subgraph "Attribute Extraction System"
        Input["Input Text + Entity"] --> Preprocess["Text Preprocessing"]
        Preprocess --> FeatureExtract["Feature Extraction"]
        FeatureExtract --> AttributeClassifier["Attribute Classification"]
        AttributeClassifier --> Output["Attribute Type"]
    
        subgraph "Model Components"
            Models["Supported Models"] --> CNN["CNN"]
            Models --> RNN["RNN"]
            Models --> Capsule["Capsule Networks"]
            Models --> GCN["Graph Convolutional Networks"]
            Models --> Transformer["Transformer"]
            Models --> BERT["Pre-trained LMs (BERT)"]
        end
    
        Models -.- FeatureExtract
        Models -.- AttributeClassifier
    end
```

Sources: [example/ae/standard/README.md](example/ae/standard/README.md)

### Data Flow and Training Pipeline

The pipeline for training and evaluating an Attribute Extraction model involves data processing, model training, and evaluation steps:

```mermaid
flowchart LR
    subgraph "AE Pipeline"
        direction LR
        RawData["Raw Data (.csv)"] --> DataProcessor["Data Processor"]
        DataProcessor --> Dataset["DeepKE Dataset"]
        Dataset --> DataLoader["PyTorch DataLoader"]
        DataLoader --> |"Batches"| Model["AE Model"]
        
        subgraph "Training Loop"
            Model --> Loss["Loss Computation"]
            Loss --> Backprop["Backpropagation"]
            Backprop --> Optimizer["Parameter Update"]
            Optimizer --> |"Next Iteration"| Model
        end
        
        Model --> |"Inference"| Prediction["Attribute Prediction"]
        Prediction --> Evaluation["Evaluation Metrics"]
        Evaluation --> Checkpoints["Save Checkpoint"]
    end
```

Sources: [example/ae/standard/README.md](example/ae/standard/README.md), [example/ae/standard/README_CN.md](example/ae/standard/README_CN.md)

## Supported Models

DeepKE supports multiple model architectures for Attribute Extraction, allowing flexibility based on dataset characteristics and performance requirements:

| Model Architecture | Description | Use Case |
|-------------------|-------------|----------|
| CNN | Convolutional Neural Networks for feature extraction | Efficient for short text |
| RNN | Recurrent Neural Networks (LSTM/GRU) | Sequential text data |
| Capsule | Capsule Networks for preserving hierarchical relationships | Complex attribute relationships |
| GCN | Graph Convolutional Networks | Leverage syntactic structure |
| Transformer | Self-attention based models | Capturing long-range dependencies |
| BERT | Pre-trained language models | Transfer learning from large corpora |

When using pre-trained language models like BERT, DeepKE supports customizing the number of transformer layers and adding a BiLSTM layer on top of the transformer outputs for task-specific adaptation.

Sources: [example/ae/standard/README.md](example/ae/standard/README.md), [example/ae/standard/conf/model/lm.yaml](example/ae/standard/conf/model/lm.yaml)

## Data Format and Preparation

### Data Organization

The Attribute Extraction task requires the following data files:

```mermaid
flowchart TD
    subgraph "Data Directory Structure"
        DataDir["data/origin/"] --> TrainCSV["train.csv"]
        DataDir --> ValidCSV["valid.csv"]
        DataDir --> TestCSV["test.csv"]
        DataDir --> AttrCSV["attribute.csv"]
    end
```

- `train.csv`: Contains training examples
- `valid.csv`: Contains validation examples
- `test.csv`: Contains test examples
- `attribute.csv`: Lists all possible attribute types for classification

### Data Acquisition

DeepKE provides sample data for Attribute Extraction that can be downloaded and extracted using:

```bash
wget 120.27.214.45/Data/ae/standard/data.tar.gz
tar -xzvf data.tar.gz
```

This data follows the standard format used by DeepKE for attribute extraction tasks, similar to the format used for relation extraction.

Sources: [example/ae/standard/README.md](example/ae/standard/README.md)

## Configuration System

DeepKE uses a configuration-driven approach to manage parameters for the Attribute Extraction task:

```mermaid
flowchart TD
    subgraph "Configuration System"
        ConfDir["conf/"] --> ModelConf["conf/model/*.yaml"]
        ConfDir --> TrainConf["conf/train.yaml"]
        ConfDir --> CustomConf["conf/custom.yaml"]
        
        ModelConf --> CNN_Conf["cnn.yaml"]
        ModelConf --> RNN_Conf["rnn.yaml"]
        ModelConf --> LM_Conf["lm.yaml"]
        ModelConf --> TransConf["transformer.yaml"]
        ModelConf --> GCNConf["gcn.yaml"]
        ModelConf --> CapsuleConf["capsule.yaml"]
    end
```

### Language Model Configuration

When using pre-trained language models like BERT, key parameters can be configured in `conf/model/lm.yaml`:

```yaml
model_name: lm
lm_file: 'bert-base-chinese'  # Path to pre-trained model
num_hidden_layers: 1          # Number of transformer layers to use
type_rnn: 'LSTM'              # Type of RNN to use on top of LM
input_size: 768               # Input size from BERT
hidden_size: 100              # Size of hidden state
num_layers: 1                 # Number of RNN layers
dropout: 0.3                  # Dropout rate
bidirectional: True           # Whether to use bidirectional RNN
```

Sources: [example/ae/standard/conf/model/lm.yaml](example/ae/standard/conf/model/lm.yaml)

## Training and Inference

### Training Process

To train an Attribute Extraction model:

1. Ensure data is prepared in the correct format and location
2. Configure the model and training parameters in the configuration files
3. Run the training script:

```bash
python run.py
```

Training logs are saved in the `logs` folder, and model checkpoints are saved in the `checkpoints` folder.

### Multi-GPU Training

DeepKE supports multi-GPU training for the Attribute Extraction task. To enable multi-GPU training:

1. Set `use_multi_gpu` to `True` in `train.yaml`
2. Configure `gpu_ids` with the desired GPUs, separated by commas
3. Note that the first GPU in the list will be the main computation card and requires more memory

### Visualization

To visualize the loss during training, set `show_plot` to `True` in the configuration file.

### Inference

To perform inference with a trained model:

```bash
python predict.py
```

Sources: [example/ae/standard/README.md](example/ae/standard/README.md), [example/ae/standard/README_CN.md](example/ae/standard/README_CN.md)

## Integration with Knowledge Graph Construction

Attribute Extraction complements other knowledge extraction tasks in DeepKE to build comprehensive knowledge graphs:

```mermaid
flowchart LR
    subgraph "Knowledge Graph Construction"
        NER["Named Entity Recognition"] --> Entities["Identified Entities"]
        RE["Relation Extraction"] --> Relations["Entity Relations"]
        AE["Attribute Extraction"] --> Attributes["Entity Attributes"]
        
        Entities --> KG["Knowledge Graph"]
        Relations --> KG
        Attributes --> KG
    end
```

The Attribute Extraction module outputs entity-attribute pairs that provide properties for entities in the knowledge graph, complementing the entity-relation-entity triples from relation extraction.

## Comparison with Other Extraction Tasks

| Task | Focus | Output | Use in Knowledge Graph |
|------|-------|--------|------------------------|
| Named Entity Recognition (NER) | Identifying entity mentions and their types | Entity spans and types | Nodes in the graph |
| Relation Extraction (RE) | Identifying relationships between entities | Entity-relation-entity triples | Edges between nodes |
| Attribute Extraction (AE) | Identifying properties of entities | Entity-attribute pairs | Properties of nodes |
| Triple Extraction | Joint extraction of entities and relations | Complete knowledge triples | Complete subgraphs |

Sources: [example/ae/standard/README.md](example/ae/standard/README.md), [example/re/standard/README.md](example/re/standard/README.md), [example/ner/standard/README.md](example/ner/standard/README.md)

## Conclusion

The Attribute Extraction module in DeepKE provides a flexible and powerful framework for extracting entity attributes from text. With support for multiple model architectures and integration with other knowledge extraction tasks, it forms an essential component of the DeepKE knowledge extraction pipeline.

For information about other extraction tasks, see:
- [Named Entity Recognition (NER)](#5.1)
- [Relation Extraction (RE)](#5.2)
- [Triple Extraction](#5.4)

---

# Page: Triple Extraction

# Triple Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/triple/ASP/ASP.png](example/triple/ASP/ASP.png)
- [example/triple/ASP/README.md](example/triple/ASP/README.md)
- [example/triple/ASP/README_CN.md](example/triple/ASP/README_CN.md)
- [example/triple/PRGC/PRGC.png](example/triple/PRGC/PRGC.png)
- [example/triple/PRGC/README.md](example/triple/PRGC/README.md)
- [example/triple/PRGC/README_CN.md](example/triple/PRGC/README_CN.md)
- [example/triple/PURE/PURE.png](example/triple/PURE/PURE.png)
- [example/triple/PURE/README.md](example/triple/PURE/README.md)
- [example/triple/PURE/README_CN.md](example/triple/PURE/README_CN.md)
- [example/triple/cnschema/README.md](example/triple/cnschema/README.md)
- [example/triple/cnschema/README_CN.md](example/triple/cnschema/README_CN.md)
- [example/triple/mt5/.gitignore](example/triple/mt5/.gitignore)
- [example/triple/mt5/README.md](example/triple/mt5/README.md)
- [example/triple/mt5/README_ZH.md](example/triple/mt5/README_ZH.md)
- [example/triple/mt5/arguments.py](example/triple/mt5/arguments.py)
- [example/triple/mt5/configs/ds_mt5_z3_config_bf16.json](example/triple/mt5/configs/ds_mt5_z3_config_bf16.json)
- [example/triple/mt5/convert.py](example/triple/mt5/convert.py)
- [example/triple/mt5/run_finetune.py](example/triple/mt5/run_finetune.py)
- [example/triple/mt5/run_finetune_ds.bash](example/triple/mt5/run_finetune_ds.bash)
- [example/triple/mt5/run_infer_ds.bash](example/triple/mt5/run_infer_ds.bash)
- [example/triple/mt5/utils.py](example/triple/mt5/utils.py)

</details>



Triple extraction focuses on the joint extraction of entities and their relations from text, producing structured knowledge in the form of (subject, relation, object) triples. This component of DeepKE provides several state-of-the-art approaches to extract knowledge triples directly from unstructured text, which is essential for knowledge graph construction and information extraction tasks.

For other extraction tasks in DeepKE, see [Named Entity Recognition (NER)](#5.1), [Relation Extraction (RE)](#5.2), and [Attribute Extraction (AE)](#5.3).

## Overview of Triple Extraction

Triple extraction aims to identify both entities and their relations simultaneously from text. Unlike the pipeline approach of first identifying entities (NER) and then determining relations between them (RE), triple extraction models perform both tasks jointly, which can reduce error propagation and improve overall performance.

DeepKE provides the following models for triple extraction:

| Model | Description | Paper |
|-------|-------------|-------|
| PRGC | Potential Relation and Global Correspondence based joint extraction | ACL 2021 |
| ASP | Autoregressive Structured Prediction with Language Models | EMNLP 2022 |
| PURE | A Frustratingly Easy Approach for Entity and Relation Extraction | NAACL 2021 |
| MT5 | Multilingual T5-based extraction via sequence-to-sequence learning | - |
| cnSchema | Chinese schema-based extraction supporting standard entity and relation types | - |

Sources: [example/triple/PRGC/README.md](example/triple/PRGC/README.md), [example/triple/ASP/README.md](example/triple/ASP/README.md), [example/triple/PURE/README.md](example/triple/PURE/README.md), [example/triple/mt5/README.md](example/triple/mt5/README.md), [example/triple/cnschema/README.md](example/triple/cnschema/README.md)

### Triple Extraction Architecture

```mermaid
flowchart TD
    subgraph "Triple Extraction Models"
        PRGC["PRGC Model"]
        ASP["ASP Model"]
        PURE["PURE Model"]
        MT5["MT5 Model"]
        cnSchema["cnSchema Model"]
    end

    subgraph "Input Text Processing"
        TextInput["Raw Text Input"]
        Preprocessing["Text Preprocessing"]
    end

    subgraph "Triple Extraction Process"
        EntityDetection["Entity Detection"]
        RelationClassification["Relation Classification"]
        TripleConstruction["Triple Construction"]
    end

    subgraph "Output"
        ExtractedTriples["Extracted Triples (subject, relation, object)"]
        KnowledgeGraph["Knowledge Graph Construction"]
    end

    TextInput --> Preprocessing
    Preprocessing --> PRGC & ASP & PURE & MT5 & cnSchema
    
    PRGC & ASP & PURE & MT5 & cnSchema --> EntityDetection
    PRGC & ASP & PURE & MT5 & cnSchema --> RelationClassification
    EntityDetection & RelationClassification --> TripleConstruction
    TripleConstruction --> ExtractedTriples
    ExtractedTriples --> KnowledgeGraph
```

Sources: [example/triple/PRGC/README.md](example/triple/PRGC/README.md), [example/triple/ASP/README.md](example/triple/ASP/README.md), [example/triple/PURE/README.md](example/triple/PURE/README.md), [example/triple/mt5/README.md](example/triple/mt5/README.md)

## PRGC Model

PRGC (Potential Relation and Global Correspondence Based Joint Relational Triple Extraction) is a model published in ACL 2021 that addresses the challenge of overlapping triples in relation extraction.

### PRGC Architecture

```mermaid
flowchart TD
    Input["Input Text"] --> Encoder["BERT Encoder"]
    Encoder --> PotentialRel["Potential Relation Prediction"]
    Encoder --> GlobalCorr["Global Correspondence Matrix"]
    
    subgraph "Entity Extraction"
        GlobalCorr --> SubjectExtraction["Subject Extraction"]
        GlobalCorr --> ObjectExtraction["Object Extraction"]
    end
    
    PotentialRel --> RelFilter["Relation Filtering"]
    SubjectExtraction & ObjectExtraction & RelFilter --> TripleFormation["Triple Formation"]
    TripleFormation --> Output["Extracted Triples"]
```

Sources: [example/triple/PRGC/README.md](example/triple/PRGC/README.md)

### Using PRGC

To use the PRGC model:

1. Clone the DeepKE repository and navigate to the PRGC directory:
   ```bash
   git clone https://github.com/zjunlp/DeepKE.git
   cd DeepKE/example/triple/PRGC
   ```

2. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Download the dataset:
   ```bash
   wget 120.27.214.45/Data/triple/PRGC/CMeIE.zip
   unzip ./CMeIE.zip
   ```

4. Get a pre-trained BERT model (BERT-Base-Cased or BERT-Base-Chinese).

5. Train the model:
   ```bash
   python run.py
   ```

6. Make predictions:
   ```bash
   python predict.py
   ```

Sources: [example/triple/PRGC/README.md](example/triple/PRGC/README.md)

## ASP Model

ASP (Autoregressive Structured Prediction with Language Models) is a model published in EMNLP 2022 that leverages language models for structured prediction in an autoregressive manner.

### ASP Architecture

```mermaid
flowchart TD
    Input["Input Text"] --> LM["Language Model"]
    LM --> AutoReg["Autoregressive Decoder"]
    AutoReg --> LinProj["Linear Projection"]
    LinProj --> Output["Structured Output"]
    
    subgraph "Autoregressive Triple Generation"
        AutoReg --> Entity1["Entity 1 Generation"]
        Entity1 --> Relation["Relation Generation"]
        Relation --> Entity2["Entity 2 Generation"]
        Entity1 & Relation & Entity2 --> Triple["Triple Formation"]
    end
```

Sources: [example/triple/ASP/README.md](example/triple/ASP/README.md)

### Using ASP

To use the ASP model:

1. Clone the DeepKE repository and navigate to the ASP directory:
   ```bash
   git clone https://github.com/zjunlp/DeepKE.git
   cd DeepKE/example/triple/ASP
   ```

2. Create a virtual environment and install dependencies:
   ```bash
   conda create -n asp python=3.8.16
   conda activate asp
   pip install -r requirements.txt
   ```

3. Download the dataset:
   ```bash
   cd data
   wget 120.27.214.45/Data/triple/ASP/CMeIE.zip
   unzip ./CMeIE.zip
   cd ..
   ```

4. Train the model:
   ```bash
   export ASP=$PWD
   python run_ere.py CMeIE
   ```

5. Evaluate the model:
   ```bash
   CUDA_VISIBLE_DEVICES=0 python evaluate_ere.py CMeIE Mar05_19-39-56_2000 0
   ```

Sources: [example/triple/ASP/README.md](example/triple/ASP/README.md)

## PURE Model

PURE (A Frustratingly Easy Approach for Entity and Relation Extraction) is a model published in NAACL 2021 that presents a simple yet effective approach to entity and relation extraction.

### PURE Architecture

```mermaid
flowchart TD
    Input["Input Text"] --> BERT["BERT Encoder"]
    
    subgraph "Entity Model"
        BERT --> EntitySpanRep["Entity Span Representation"]
        EntitySpanRep --> EntityClassifier["Entity Type Classifier"]
        EntityClassifier --> EntityPredictions["Entity Predictions"]
    end
    
    subgraph "Relation Model"
        BERT --> RelationExtractor["Relation Extractor"]
        EntityPredictions --> RelationExtractor
        RelationExtractor --> RelationPredictions["Relation Predictions"]
    end
    
    EntityPredictions & RelationPredictions --> TripleFormation["Triple Formation"]
    TripleFormation --> Output["Extracted Triples"]
```

Sources: [example/triple/PURE/README.md](example/triple/PURE/README.md)

### Using PURE

To use the PURE model:

1. Clone the DeepKE repository and navigate to the PURE directory:
   ```bash
   git clone https://github.com/zjunlp/DeepKE.git
   cd DeepKE/example/triple/PURE
   ```

2. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Download the dataset:
   ```bash
   cd data/
   wget 120.27.214.45/Data/triple/PURE/CMeIE.zip
   unzip CMeIE.zip
   ```

4. Train the model:
   ```bash
   python run.py
   ```

5. Make predictions:
   ```bash
   python predict.py
   ```

Sources: [example/triple/PURE/README.md](example/triple/PURE/README.md)

## MT5 Model

MT5 is a multilingual extension of the T5 (Text-To-Text Transfer Transformer) model. DeepKE leverages MT5 for sequence-to-sequence triple extraction by fine-tuning it to directly generate structured triples from input text.

### MT5 Fine-tuning Process

```mermaid
flowchart TD
    Input["Input Text"] --> Instruction["Add Instruction"]
    Instruction --> TokenizedInput["Tokenized Input"]
    TokenizedInput --> MT5["MT5 Model"]
    MT5 --> TokenizedOutput["Tokenized Output"]
    TokenizedOutput --> Decode["Decode Output"]
    Decode --> ProcessOutput["Process Output"]
    ProcessOutput --> ExtractTriples["Extract Triples"]
    
    subgraph "MT5 Fine-tuning Pipeline"
        TrainData["Training Data (JSON)"] --> Preprocess["Preprocess Data"]
        Preprocess --> TrainMT5["Train MT5 with DeepSpeed"]
        TrainMT5 --> SaveModel["Save Fine-tuned Model"]
        SaveModel --> Inference["Inference"]
    end
```

Sources: [example/triple/mt5/run_finetune.py](example/triple/mt5/run_finetune.py), [example/triple/mt5/README.md](example/triple/mt5/README.md)

### Using MT5

To use the MT5 model for triple extraction:

1. Clone the DeepKE repository and navigate to the MT5 directory:
   ```bash
   git clone https://github.com/zjunlp/DeepKE.git
   cd DeepKE/example/triple/mt5
   ```

2. Create a virtual environment and install dependencies:
   ```bash
   conda create -n ccks-mt5 python=3.9
   conda activate ccks-mt5
   pip install -r requirements.txt
   ```

3. Download the required data and place it in the `./data` directory.

4. Fine-tune the model using DeepSpeed:
   ```bash
   bash run_finetune_ds.bash
   ```

5. Alternatively, set your own parameters:
   ```bash
   deepspeed --include localhost:0,1 run_finetune.py \
       --do_train --do_eval --do_predict \
       --num_train_epochs 10 \
       --per_device_train_batch_size 16 \
       --per_device_eval_batch_size 48 \
       --gradient_accumulation_steps 2 \
       --predict_with_generate \
       --model_name_or_path google/mt5-base \
       --output_dir output/mt5-base \
       --train_file data/train.json \
       --test_file data/valid.json
   ```

6. For inference:
   ```bash
   deepspeed --include localhost:0 run_finetune.py \
       --do_predict \
       --predict_with_generate \
       --per_device_eval_batch_size 16 \
       --test_file data/valid.json \
       --model_name_or_path output/mt5-base \
       --output_dir output/mt5-base-result
   ```

7. Convert the output format if needed:
   ```bash
   python convert.py \
       --src_path="data/valid.json" \
       --pred_path="output/mt5-base/test_preds.json" \
       --tgt_path="output/valid_result.json"
   ```

Sources: [example/triple/mt5/run_finetune.py](example/triple/mt5/run_finetune.py), [example/triple/mt5/README.md](example/triple/mt5/README.md), [example/triple/mt5/convert.py](example/triple/mt5/convert.py)

## cnSchema Model

DeepKE-cnSchema is a special version designed for Chinese knowledge graph construction that supports extraction of entity and relation types defined in the cnSchema ontology.

### cnSchema Pipeline

```mermaid
flowchart TD
    Input["Chinese Text Input"] --> NER["Named Entity Recognition"]
    NER --> EntityOutput["Extracted Entities with Types"]
    EntityOutput --> RE["Relation Extraction"]
    RE --> TripleOutput["Extracted Triples"]
    TripleOutput --> JsonLD["Format as JSON-LD"]
    
    subgraph "Models"
        RoBERTa["RoBERTa-wwm-ext, Chinese"]
        BERT["BERT-wwm, Chinese"]
        BiLSTM["BiLSTM-CRF, Chinese"]
    end
    
    subgraph "Schema Types"
        EntityTypes["28 Entity Types (e.g., Person, Location, Organization)"]
        RelationTypes["50 Relation Types (e.g., birthPlace, nationality)"]
    end
    
    RoBERTa & BERT & BiLSTM --> NER & RE
    EntityTypes --> EntityOutput
    RelationTypes --> TripleOutput
```

Sources: [example/triple/cnschema/README.md](example/triple/cnschema/README.md)

### Using cnSchema

To use the cnSchema model:

1. Download the pre-trained models from the links provided in the README.

2. Place the models in the appropriate directories.

3. Modify the `text` field in `predict.yaml` in the `conf` directory to the sentence you want to predict.

4. Set `nerfp` as the directory of the trained NER model and `refp` as the directory of the trained RE model.

5. Run the prediction:
   ```bash
   python predict.py
   ```

6. The output will include:
   - NER results
   - Processed entity results with types
   - Relation extraction results with confidence scores
   - JSON-LD formatted output for knowledge graph integration

Sources: [example/triple/cnschema/README.md](example/triple/cnschema/README.md)

## Triple Extraction Data Processing

DeepKE's triple extraction components work with various data formats and implement different data processing pipelines.

### MT5 Data Processing Flow

```mermaid
flowchart TD
    RawData["Raw JSON Data"] --> LoadDataset["Load Dataset"]
    LoadDataset --> Preprocess["Preprocess Function"]
    
    subgraph "Preprocessing Steps"
        Preprocess --> CombineInputs["Combine Input with Instruction"]
        CombineInputs --> Tokenize["Tokenize Input"]
        Tokenize --> SetupLabels["Setup Targets for Training"]
        SetupLabels --> CreateModel["Create Model Inputs"]
    end
    
    CreateModel --> ModelTraining["Model Training"]
    ModelTraining --> ModelInference["Model Inference"]
    ModelInference --> DecodeOutput["Decode Generated Output"]
    DecodeOutput --> ParseTriples["Parse Triples from Text"]
    
    subgraph "Triple Parsing"
        ParseTriples --> RegexMatch["Regex Pattern Matching"]
        RegexMatch --> CleanOutput["Clean Triple Components"]
        CleanOutput --> ConstructTriples["Construct Triple Objects"]
    end
```

Sources: [example/triple/mt5/run_finetune.py:142-222](example/triple/mt5/run_finetune.py:142-222), [example/triple/mt5/utils.py:52-66](example/triple/mt5/utils.py:52-66)

### Code Details

The triple extraction data processing involves converting raw text into structured triples. Let's look at an example from the MT5 implementation:

1. Text Preprocessing:
   - The input text is combined with an instruction.
   - The combined text is tokenized using the MT5 tokenizer.
   - For training, target outputs are also tokenized.

```python
# Input preprocessing for training
def preprocess_function(examples):
    targets = examples["output"]
    inputs = [instruct + inp for inp, instruct in zip(examples["input"], examples["instruction"])]
    model_inputs = tokenizer(inputs, max_length=data_args.max_source_length, padding=padding, truncation=True)

    # Setup the tokenizer for targets
    with tokenizer.as_target_tokenizer():
        labels = tokenizer(targets, max_length=max_target_length, padding=padding, truncation=True)

    model_inputs["labels"] = labels["input_ids"]
    return model_inputs
```

2. Triple Parsing:
   - After model inference, the generated text is parsed to extract triples.
   - Regular expressions are used to match triple patterns.
   - Triple components are cleaned and formatted.

```python
# Triple parsing from generated text
def rte_post_process(result):    
    def clean(spt, i):
        try:
            s = spt[i]
        except IndexError:
            s = ""
        return s
    rst = result.replace("\n", "")
    matches = re.findall(RE_triple, rst)
    new_record = []
    for m in matches:
        spt = m.split(",")
        new_record.append([clean(spt, 0), clean(spt, 1), clean(spt, 2)])
    return new_record
```

Sources: [example/triple/mt5/run_finetune.py:168-182](example/triple/mt5/run_finetune.py:168-182), [example/triple/mt5/utils.py:52-66](example/triple/mt5/utils.py:52-66)

## Evaluation Metrics

Triple extraction models are typically evaluated using precision, recall, and F1 scores at the triple level:

| Metric | Description |
|--------|-------------|
| Precision | The proportion of correctly extracted triples among all the extracted triples |
| Recall | The proportion of correctly extracted triples among all the actual triples |
| F1 Score | The harmonic mean of precision and recall |

For example, the cnSchema models report the following performance on Chinese datasets:

| Model | Precision | Recall | F1 Score |
|-------|-----------|--------|----------|
| DeepKE(RE), RoBERTa-wwm-ext | 0.7890 | 0.7370 | 0.7327 |
| DeepKE(RE), BERT-wwm | 0.7861 | 0.7506 | 0.7473 |

Sources: [example/triple/cnschema/README.md](example/triple/cnschema/README.md), [example/triple/mt5/utils.py:16-38](example/triple/mt5/utils.py:16-38)

## Summary

DeepKE's triple extraction component provides a comprehensive set of models for extracting relational triples from text:

1. **PRGC**: Uses potential relation prediction and global correspondence for joint entity and relation extraction.
2. **ASP**: Employs autoregressive structured prediction with language models.
3. **PURE**: Presents a simple yet effective approach to entity and relation extraction.
4. **MT5**: Leverages multilingual T5 for sequence-to-sequence triple extraction.
5. **cnSchema**: Offers pre-trained models specifically for Chinese knowledge graph construction.

These models provide flexibility for different languages, domains, and computational constraints, making DeepKE a versatile toolkit for knowledge extraction and knowledge graph construction.

---

# Page: Data Processing and Utilities

# Data Processing and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/llm/InstructKGC/data/EE/sample.json](example/llm/InstructKGC/data/EE/sample.json)
- [example/llm/InstructKGC/data/NER/sample.json](example/llm/InstructKGC/data/NER/sample.json)
- [example/llm/InstructKGC/data/NER/schema.json](example/llm/InstructKGC/data/NER/schema.json)
- [example/llm/InstructKGC/data/RE/sample.json](example/llm/InstructKGC/data/RE/sample.json)
- [example/llm/InstructKGC/data/RE/schema.json](example/llm/InstructKGC/data/RE/schema.json)
- [example/llm/InstructKGC/kg2instruction/convert.py](example/llm/InstructKGC/kg2instruction/convert.py)
- [example/llm/InstructKGC/kg2instruction/convert_test.py](example/llm/InstructKGC/kg2instruction/convert_test.py)
- [example/ner/prepare-data/README.md](example/ner/prepare-data/README.md)
- [example/ner/prepare-data/README_CN.md](example/ner/prepare-data/README_CN.md)
- [example/ner/prepare-data/pics/en_input_data_format.png](example/ner/prepare-data/pics/en_input_data_format.png)
- [example/ner/prepare-data/pics/en_output_data_format.png](example/ner/prepare-data/pics/en_output_data_format.png)
- [example/ner/prepare-data/prepare_weaksupervised_data.py](example/ner/prepare-data/prepare_weaksupervised_data.py)
- [example/re/few-shot/DA/DA.py](example/re/few-shot/DA/DA.py)
- [example/re/few-shot/DA/README.md](example/re/few-shot/DA/README.md)
- [example/re/few-shot/DA/merge_dataset.py](example/re/few-shot/DA/merge_dataset.py)

</details>



This page documents the data processing utilities and workflows in the DeepKE framework. These utilities enable tasks like data format conversion, augmentation, and preparation that support knowledge extraction tasks. For information about specific knowledge extraction components like NER, RE, or Triple Extraction, see the corresponding pages ([Named Entity Recognition](#5.1), [Relation Extraction](#5.2), and [Triple Extraction](#5.4)).

## Data Processing Workflows

DeepKE provides several data processing workflows that transform raw text into suitable formats for knowledge extraction models. These include weak supervision for entity recognition, data augmentation for few-shot learning, and instruction generation for LLM-based knowledge extraction.

```mermaid
flowchart TD
    subgraph "Input Data Sources"
        RawText["Raw Text"]
        EntityDict["Entity Dictionary"]
        RelationData["Relation Examples"]
        NERData["NER Data"]
        IESchema["Information Extraction Schema"]
    end
    
    subgraph "Data Processing Tools"
        WeakSup["Dictionary-based Weak Supervision"]
        DataAug["Data Augmentation"]
        InstConv["Instruction Conversion"]
    end
    
    subgraph "Output Formats"
        BIOFormat["BIO-formatted Data"]
        AugmentedData["Augmented Training Data"]
        Instructions["LLM Instructions"]
    end
    
    RawText --> WeakSup
    EntityDict --> WeakSup
    WeakSup --> BIOFormat
    
    RelationData --> DataAug
    DataAug --> AugmentedData
    
    NERData --> InstConv
    RelationData --> InstConv
    IESchema --> InstConv
    InstConv --> Instructions
```

Sources: 
- [example/ner/prepare-data/prepare_weaksupervised_data.py]()
- [example/re/few-shot/DA/DA.py]()
- [example/llm/InstructKGC/kg2instruction/convert.py]()

## Dictionary-based Weak Supervision for NER

For Named Entity Recognition (NER), DeepKE provides a weak supervision approach that automatically generates labeled data from raw text using entity dictionaries. This approach is especially useful when manually labeled data is scarce.

### Process Overview

The weak supervision tool uses Jieba for Chinese or simple tokenization for English, combined with entity dictionaries to assign BIO (Beginning-Inside-Outside) tags to tokens.

```mermaid
flowchart LR
    RawText["Raw Text"] --> Tokenization
    EntityDict["Entity Dictionary\n(CSV Format)"] --> AddToJieba["Add Entities to Jieba"]
    AddToJieba --> Tokenization["Tokenization/Segmentation"]
    Tokenization --> POSTagging["POS Tagging"]
    POSTagging --> BIOTagging["BIO Tagging"]
    BIOTagging --> DataSplit["Train/Dev/Test Split"]
    DataSplit --> Output["BIO-formatted Files"]
```

Sources: 
- [example/ner/prepare-data/prepare_weaksupervised_data.py]()
- [example/ner/prepare-data/README.md]()

### Entity Dictionary Format

The entity dictionary is a CSV file with two columns:
1. Entity text
2. Entity type 

Example:

| Entity | Label |
|--------|-------|
| Washington | LOC |
| Google | ORG |
| Einstein | PER |

### Usage

The weak supervision tool can be run with the following command:

```bash
python prepare_weaksupervised_data.py --language [cn|en] --dict_dir vocab_dict.csv
```

Key parameters:
- `--language`: Choose between Chinese (`cn`) or English (`en`)
- `--source_dir`: Directory containing raw text files (default: `source_data`)
- `--dict_dir`: Path to entity dictionary CSV file
- `--train_rate`, `--dev_rate`, `--test_rate`: Distribution of output data (default: 0.8:0.1:0.1)

### Output Format

The tool generates three files:
- `example_{language}_train.txt`
- `example_{language}_dev.txt`
- `example_{language}_test.txt`

Each follows the BIO tagging format:

```
Apple O
Inc. O
is O
a O
company O
from O
Cupertino B-LOC
, O
California B-LOC
. O

```

Sources: 
- [example/ner/prepare-data/prepare_weaksupervised_data.py]()
- [example/ner/prepare-data/README.md]()
- [example/ner/prepare-data/README_CN.md]()

## Data Augmentation for Few-Shot Learning

DeepKE provides data augmentation tools to address the challenge of limited training data in few-shot learning scenarios. These tools are particularly useful for relation extraction tasks with limited annotated examples.

### Augmentation Methods

```mermaid
flowchart TD
    Input["Input Data"] --> Language{"Language?"}
    Language -->|English| EnMethods["English DA Methods"]
    Language -->|Chinese| CnMethods["Chinese DA Methods"]
    
    subgraph "English Methods (nlpaug)"
        Word2Vec["Word2Vec\nSubstitution"]
        TFIDF["TF-IDF\nSubstitution"]
        BERTCtx["BERT Context\nEmbedding"]
        RoBERTaCtx["RoBERTa Context\nEmbedding"]
        RandomSwap["Random Word\nSwapping"]
        WordNet["WordNet\nSynonym"]
    end
    
    subgraph "Chinese Methods (nlpcda)"
        Synonym["Synonym\nReplacement"]
    end
    
    EnMethods --> Word2Vec & TFIDF & BERTCtx & RoBERTaCtx & RandomSwap & WordNet
    CnMethods --> Synonym
    
    subgraph "Augmentation Locations"
        Sent1["Context Part 1"]
        Ent1["Entity 1"]
        Sent2["Context Part 2"]
        Ent2["Entity 2"]
        Sent3["Context Part 3"]
    end
    
    Word2Vec & TFIDF & BERTCtx & RoBERTaCtx & RandomSwap & WordNet & Synonym --> Sent1 & Ent1 & Sent2 & Ent2 & Sent3
    
    Sent1 & Ent1 & Sent2 & Ent2 & Sent3 --> Merge["Merge Components"]
    Merge --> Filter["Filter Duplicates"]
    Filter --> Output["Augmented Dataset"]
```

Sources:
- [example/re/few-shot/DA/DA.py]()
- [example/re/few-shot/DA/README.md]()

### Implementation Details

The data augmentation pipeline:
1. Splits each input example into parts (context and entities)
2. Applies augmentation to selected parts
3. Merges parts back into complete examples
4. Filters out duplicates using `merge_dataset.py`

For English, augmentation is implemented using the `nlpaug` library, while Chinese augmentation uses `nlpcda`.

### Usage

To apply data augmentation:

```bash
python DA.py -i train.txt -o aug -d word_embedding_bert -mn bert-base-uncased -l sent1 sent2 sent3
```

Key parameters:
- `-i/--input_file`: Path to the input training file
- `-o/--output_dir`: Directory for storing augmented data
- `-l/--locations`: Which parts to augment (sent1, sent2, sent3, ent1, ent2)
- `-d/--DAmethod`: Augmentation method to use
- `-mn/--model_name`: Model name for contextualized embedding methods
- `-cr/--change_rate`: Text modification rate (for Chinese)

To merge and filter datasets:

```bash
python merge_dataset.py -i train.txt aug/aug.txt -o aug/merge.txt
```

Sources:
- [example/re/few-shot/DA/DA.py]()
- [example/re/few-shot/DA/merge_dataset.py]()
- [example/re/few-shot/DA/README.md]()

## Data Conversion for Instruction-based Knowledge Extraction

DeepKE provides utilities to convert standard knowledge extraction datasets into instruction formats suitable for large language models (LLMs). This enables users to apply instruction-tuned LLMs for knowledge extraction tasks.

### Conversion Process

```mermaid
flowchart TD
    Input["Input Dataset"] --> SchemaExtract["Schema Extraction"]
    SchemaFile["Schema File\n(Optional)"] --> SchemaLoad["Schema Loading"]
    SchemaExtract --> SchemaOrLoad{"Schema\nSource?"}
    SchemaLoad --> SchemaOrLoad
    SchemaOrLoad --> SchemaNegative["Negative Schema Sampling"]
    
    Input --> TaskSelection["Task Selection\n(NER/RE/EE/EET/EEA)"]
    
    TaskSelection --> ConverterSelection["Converter Selection"]
    SchemaNegative --> ConverterSelection
    
    Input --> InstanceProcessing["Instance Processing"]
    InstanceProcessing --> NegativeSampling["Instance Negative Sampling"]
    NegativeSampling --> RandomSort["Optional Random Sorting"]
    
    RandomSort --> FormatSelection["Instruction Format Selection"]
    ConverterSelection --> FormatSelection
    
    FormatSelection --> Output["Output Instructions"]
```

Sources:
- [example/llm/InstructKGC/kg2instruction/convert.py]()
- [example/llm/InstructKGC/kg2instruction/convert_test.py]()

### Supported Tasks

The conversion utilities support multiple knowledge extraction tasks:

| Task | Description | Input Example Format | Output Format |
|------|-------------|---------------------|---------------|
| NER  | Named Entity Recognition | `{"text": "...", "entity": [{"entity": "...", "entity_type": "..."}]}` | Instruction + entities list |
| RE   | Relation Extraction | `{"text": "...", "relation": [{"head": "...", "relation": "...", "tail": "..."}]}` | Instruction + relations list |
| EE   | Event Extraction | `{"text": "...", "event": [{"event_trigger": "...", "event_type": "...", "arguments": [{"argument": "...", "role": "..."}]}]}` | Instruction + events list |
| EET  | Event Extraction (Trigger) | Same as EE | Instruction + event triggers |
| EEA  | Event Extraction (Arguments) | Same as EE | Instruction + event arguments |

### Schema Files

Schema files define the types of entities, relations, and events for extraction. Example structure:

```
NER schema:
["Person", "Organization", "Location"]
[]
{}

RE schema:
[]
["founder", "CEO", "birthPlace", "worksFor", ...]
{}

EE schema:
["Acquisition", "Merger", "Bankruptcy", ...]
["acquirer", "acquired", "date", ...]
{"Acquisition": ["acquirer", "acquired", "date", ...], ...}
```

### Usage

```bash
python kg2instruction/convert.py \
    --src_path data/NER/sample.json \
    --tgt_path data/NER/processed.json \
    --schema_path data/NER/schema.json \
    --language zh \
    --task NER \
    --sample -1 \
    --neg_ratio 1 \
    --neg_schema 1 \
    --random_sort
```

Key parameters:
- `--src_path`: Source dataset path
- `--tgt_path`: Output path
- `--schema_path`: Schema definition
- `--language`: Language (zh/en)
- `--task`: Task type (NER/RE/EE/EET/EEA)
- `--sample`: Instruction format (-1 for random)
- `--neg_ratio`: Ratio of negative samples
- `--neg_schema`: Ratio of negative schema elements
- `--random_sort`: Whether to randomly sort schema elements

Sources:
- [example/llm/InstructKGC/kg2instruction/convert.py]()
- [example/llm/InstructKGC/kg2instruction/convert_test.py]()
- [example/llm/InstructKGC/data/RE/schema.json]()
- [example/llm/InstructKGC/data/NER/schema.json]()

## Data Formats and Utilities

DeepKE supports various data formats for different knowledge extraction tasks. Here's an overview of the key formats and utilities for handling them.

### Standard Data Formats

```mermaid
flowchart TD
    subgraph "NER Data Format"
        NERInput["Input: Raw Text"]
        NEROutput["Output: Entity List"]
        NERInput --> NERProcess["NER Processing"]
        NERProcess --> NEROutput
        NERFormat["Format:\n{\n  text: str,\n  entity: [{\n    entity: str,\n    entity_type: str\n  }]\n}"]
    end
    
    subgraph "RE Data Format"
        REInput["Input: Text with Entities"]
        REOutput["Output: Relation List"]
        REInput --> REProcess["RE Processing"]
        REProcess --> REOutput
        REFormat["Format:\n{\n  text: str,\n  relation: [{\n    head: str,\n    relation: str,\n    tail: str\n  }]\n}"]
    end
    
    subgraph "EE Data Format"
        EEInput["Input: Event Text"]
        EEOutput["Output: Event List"]
        EEInput --> EEProcess["EE Processing"]
        EEProcess --> EEOutput
        EEFormat["Format:\n{\n  text: str,\n  event: [{\n    event_trigger: str,\n    event_type: str,\n    arguments: [{\n      argument: str,\n      role: str\n    }]\n  }]\n}"]
    end
```

Sources:
- [example/llm/InstructKGC/data/NER/sample.json]()
- [example/llm/InstructKGC/data/RE/sample.json]()
- [example/llm/InstructKGC/data/EE/sample.json]()

### Utility Functions

The codebase includes several utility functions for data processing:

1. **stable_hash** - Creates consistent hashes for text inputs to generate stable IDs
2. **get_schema** - Extracts schema information from datasets
3. **get_positive_type_role** - Extracts positive entity/relation types from annotations
4. **random sorting functions** - Sort entities/relations randomly for diverse instruction generation:
   - `ent_sort` - Sorts entities by type and position
   - `rel_sort` - Sorts relations by type and entity positions
   - `ee_sort` - Sorts events by type and arguments
   - `eet_sort` - Sorts event triggers

These utilities are used across different data processing components to ensure consistent handling of knowledge extraction data formats.

Sources:
- [example/llm/InstructKGC/kg2instruction/convert.py]()

## Integration with DeepKE Components

The data processing utilities are integrated with other DeepKE components, particularly the knowledge extraction modules for NER, RE, and event extraction.

```mermaid
flowchart LR
    subgraph "Data Processing"
        WeakSup["Weak Supervision"]
        DataAug["Data Augmentation"]
        InstConv["Instruction Conversion"]
    end
    
    subgraph "Knowledge Extraction"
        NER["Named Entity Recognition"]
        RE["Relation Extraction"]
        EE["Event Extraction"]
        LLM["LLM-based Extraction"]
    end
    
    WeakSup --> NER
    DataAug --> RE
    InstConv --> LLM
    
    BIOData["BIO-formatted Data"] --> WeakSup
    WeakSup --> NERData["NER Training Data"]
    NERData --> NER
    
    REData["RE Examples"] --> DataAug
    DataAug --> AugmentedRE["Augmented RE Data"]
    AugmentedRE --> RE
    
    KEData["Knowledge Extraction Data"] --> InstConv
    InstConv --> Instructions["LLM Instructions"]
    Instructions --> LLM
    
    Schema["Schema Definitions"] --> InstConv
    Schema --> NER & RE & EE
```

Sources:
- Repository architecture diagrams
- [example/ner/prepare-data/prepare_weaksupervised_data.py]()
- [example/re/few-shot/DA/DA.py]()
- [example/llm/InstructKGC/kg2instruction/convert.py]()

## Summary

DeepKE provides a comprehensive set of data processing utilities that support various knowledge extraction tasks:

1. **Dictionary-based Weak Supervision** - Automatically generates NER training data from raw text using entity dictionaries
2. **Data Augmentation** - Expands limited training data for few-shot learning scenarios
3. **Instruction Conversion** - Transforms standard knowledge extraction datasets into instruction formats for LLMs
4. **Schema Management** - Defines and handles entity types, relation types, and event structures

These utilities allow users to adapt DeepKE to different domains and scenarios, particularly when labeled data is scarce or when integrating with large language models for knowledge extraction.

---

# Page: Configuration and Customization

# Configuration and Customization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [README_CNSCHEMA.md](README_CNSCHEMA.md)
- [README_CNSCHEMA_CN.md](README_CNSCHEMA_CN.md)
- [example/ae/standard/README.md](example/ae/standard/README.md)
- [example/ae/standard/README_CN.md](example/ae/standard/README_CN.md)
- [example/ae/standard/conf/model/lm.yaml](example/ae/standard/conf/model/lm.yaml)
- [example/ae/standard/predict.py](example/ae/standard/predict.py)
- [example/ae/standard/run.py](example/ae/standard/run.py)
- [example/llm/InstructKGC/README.md](example/llm/InstructKGC/README.md)
- [example/llm/InstructKGC/README_CN.md](example/llm/InstructKGC/README_CN.md)
- [example/llm/InstructKGC/ft_scripts/fine_qwen2.bash](example/llm/InstructKGC/ft_scripts/fine_qwen2.bash)
- [example/llm/InstructKGC/infer_scripts/infer_qwen2.bash](example/llm/InstructKGC/infer_scripts/infer_qwen2.bash)
- [example/llm/README.md](example/llm/README.md)
- [example/llm/README_CN.md](example/llm/README_CN.md)
- [example/llm/assets/qwen_logo.png](example/llm/assets/qwen_logo.png)
- [example/ner/standard/README.md](example/ner/standard/README.md)
- [example/ner/standard/README_CN.md](example/ner/standard/README_CN.md)
- [example/ner/standard/run_bert.py](example/ner/standard/run_bert.py)
- [example/ner/standard/w2ner/README.md](example/ner/standard/w2ner/README.md)
- [example/ner/standard/w2ner/README_CN.md](example/ner/standard/w2ner/README_CN.md)
- [example/re/prepare-data/README.md](example/re/prepare-data/README.md)
- [example/re/prepare-data/README_CN.md](example/re/prepare-data/README_CN.md)
- [example/re/prepare-data/ds_label_data.py](example/re/prepare-data/ds_label_data.py)
- [example/re/standard/README.md](example/re/standard/README.md)
- [example/re/standard/README_CN.md](example/re/standard/README_CN.md)
- [example/re/standard/conf/config.yaml](example/re/standard/conf/config.yaml)
- [example/re/standard/conf/model/lm.yaml](example/re/standard/conf/model/lm.yaml)
- [example/re/standard/conf/train.yaml](example/re/standard/conf/train.yaml)
- [example/re/standard/predict.py](example/re/standard/predict.py)
- [example/re/standard/run.py](example/re/standard/run.py)
- [pics/architectures.png](pics/architectures.png)
- [pics/logo.png](pics/logo.png)
- [pics/logo_cnschema.png](pics/logo_cnschema.png)
- [pics/logo_zju_klab.png](pics/logo_zju_klab.png)
- [src/deepke/attribution_extraction/standard/tools/dataset.py](src/deepke/attribution_extraction/standard/tools/dataset.py)
- [src/deepke/attribution_extraction/standard/utils/nnUtils.py](src/deepke/attribution_extraction/standard/utils/nnUtils.py)
- [src/deepke/relation_extraction/standard/tools/dataset.py](src/deepke/relation_extraction/standard/tools/dataset.py)
- [src/deepke/relation_extraction/standard/utils/nnUtils.py](src/deepke/relation_extraction/standard/utils/nnUtils.py)

</details>



This section provides a comprehensive overview of DeepKE's configuration system and explains how to customize the toolkit for specific knowledge extraction tasks. DeepKE uses Hydra, a flexible configuration framework, to manage different aspects of the system including data processing, model architecture, training parameters, and prediction settings.

For information about specific extraction tasks like Named Entity Recognition or Relation Extraction, see [Named Entity Recognition (NER)](#5.1) and [Relation Extraction (RE)](#5.2).

## Configuration System Overview

DeepKE uses the Hydra configuration framework to manage all configurable aspects of the system. This provides a consistent way to set parameters across different components while allowing for easy overrides through command-line arguments.

```mermaid
flowchart TB
    subgraph "Configuration System"
        config["config.yaml (Main)"]
        train["train.yaml (Training)"]
        predict["predict.yaml (Prediction)"]
        custom["custom.yaml (User-defined)"]
        model["model/*.yaml (Model-specific)"]
        
        config --> train
        config --> predict
        config --> custom
        config --> model
    end
    
    subgraph "Entry Points"
        run["run.py"]
        predict_script["predict.py"]
        finetune["finetune.py"]
    end
    
    run --> |"@hydra.main"| config
    predict_script --> |"@hydra.main"| config
    finetune --> |"@hydra.main"| config
```

Sources: [README.md:49-52](README.md), [example/ner/standard/README_CN.md:54-62](example/ner/standard/README_CN.md), [example/re/standard/README.md:50-53](example/re/standard/README.md), [example/ner/standard/run_bert.py:13-19](example/ner/standard/run_bert.py)

## Configuration File Structure

The configuration files in DeepKE follow a hierarchical structure with task-specific organization. Each task directory contains a `conf` folder with configuration files.

```mermaid
flowchart LR
    subgraph "conf/"
        config["config.yaml"]
        train["train.yaml"]
        predict["predict.yaml"]
        custom["custom.yaml"]
        
        subgraph "hydra/"
            subgraph "model/"
                bert["bert.yaml"]
                lstmcrf["lstmcrf.yaml"]
                w2ner["w2ner.yaml"]
                cnn["cnn.yaml"]
                rnn["rnn.yaml"]
                transformer["transformer.yaml"]
                capsule["capsule.yaml"]
                gcn["gcn.yaml"]
                lm["lm.yaml"]
            end
        end
        
        config --> train
        config --> predict
        config --> custom
        config --> hydra
    end
    
    subgraph "Task-specific folders"
        ner["NER configurations"]
        re["RE configurations"]
        ae["AE configurations"]
        llm["LLM configurations"]
    end
    
    config --> ner & re & ae & llm
```

Sources: [example/ner/standard/README.md:51-52](example/ner/standard/README.md), [example/re/standard/README_CN.md:45-46](example/re/standard/README_CN.md), [example/re/standard/run.py:7-10](example/re/standard/run.py)

### Core Configuration Files

1. **config.yaml**: Main configuration file that defines which model to use and other global settings
2. **train.yaml**: Contains training-specific parameters
3. **predict.yaml**: Contains prediction-specific parameters
4. **custom.yaml**: Contains user-defined parameters that override default settings

### Model-Specific Configuration Files

Located in `conf/hydra/model/`, these files contain parameters specific to each model architecture:

| Model File | Task | Description |
|------------|------|-------------|
| bert.yaml | NER, RE, AE | Configuration for BERT-based models |
| lstmcrf.yaml | NER | Configuration for BiLSTM-CRF models |
| w2ner.yaml | NER | Configuration for W2NER models |
| cnn.yaml | RE | Configuration for CNN models |
| rnn.yaml | RE | Configuration for RNN models |
| transformer.yaml | RE | Configuration for Transformer models |
| capsule.yaml | RE | Configuration for Capsule Network models |
| gcn.yaml | RE | Configuration for GCN models |
| lm.yaml | RE, AE | Configuration for language model-based approaches |

Sources: [example/ner/standard/README_CN.md:54-63](example/ner/standard/README_CN.md), [example/re/standard/README.md:68-76](example/re/standard/README.md)

## Common Configuration Parameters

### Data Parameters

```yaml
# Data paths and processing options
data_path: "data"             # Path to data directory
train_file: "train.txt"       # Training file name
valid_file: "valid.txt"       # Validation file name
test_file: "test.txt"         # Test file name
save_path: "checkpoints"      # Path to save model checkpoints
load_path: null               # Path to load a pre-trained model
```

### Model Parameters

```yaml
# Model selection and architecture
model_name: "bert"            # Model name (bert, lstmcrf, cnn, etc.)
hidden_size: 768              # Hidden layer size
dropout: 0.1                  # Dropout rate
freeze: false                 # Whether to freeze pre-trained weights
case_sensitive: true          # Whether the model is case-sensitive
```

### Training Parameters

```yaml
# Training hyperparameters
batch_size: 32                # Batch size for training
epoch: 10                     # Number of training epochs
learning_rate: 2e-5           # Learning rate
weight_decay: 0.01            # Weight decay for regularization
warmup_ratio: 0.1             # Ratio of warmup steps
max_grad_norm: 1.0            # Maximum gradient norm for clipping
seed: 1234                    # Random seed for reproducibility
use_wandb: false              # Whether to use Weights & Biases for tracking
use_multi_gpu: false          # Whether to use multiple GPUs for training
gpu_ids: "0,1,2,3"            # GPU IDs to use for multi-GPU training
show_plot: false              # Whether to visualize loss during training
```

### Prediction Parameters

```yaml
# Prediction settings
fp: "checkpoints/best_model.pth"  # Path to the model for prediction
out_path: "results"               # Path to save prediction results
max_seq_len: 128                  # Maximum sequence length
threshold: 0.5                    # Prediction threshold
```

Sources: [example/ner/standard/README.md:56-62](example/ner/standard/README.md), [example/re/standard/README_CN.md:45-46](example/re/standard/README_CN.md), [example/ner/standard/run_bert.py:125-145](example/ner/standard/run_bert.py)

## Customizing Models

DeepKE allows customization of models through configuration files without changing the code. The main ways to customize models are:

### Selecting Model Architecture

To select a model architecture, modify the `hydra/model` parameter in the `config.yaml` file:

```yaml
# In config.yaml
defaults:
  - hydra/model: bert  # Can be changed to lstmcrf, w2ner, cnn, rnn, etc.
```

### Modifying Model Parameters

Model-specific parameters can be modified in the corresponding model configuration file (`conf/hydra/model/<model_name>.yaml`):

```yaml
# Example for bert.yaml
bert:
  model_name_or_path: "bert-base-cased"  # Pre-trained model path
  cache_dir: "pretrained"                # Cache directory for pre-trained models
  max_seq_length: 128                    # Maximum sequence length
  hidden_dropout_prob: 0.1               # Hidden layer dropout probability
  attention_probs_dropout_prob: 0.1      # Attention dropout probability
```

### Using Pre-trained Models

DeepKE supports using pre-trained language models. You can specify the model path and type in the model configuration file:

```yaml
# Example for lm.yaml
lm:
  lm_file: "path/to/pretrained/model"    # Path to pre-trained model
  model_type: "bert"                     # Model type (bert, roberta, etc.)
```

Sources: [example/ner/standard/README.md:85-91](example/ner/standard/README.md), [example/re/standard/README.md:51-52](example/re/standard/README.md)

## Task-Specific Configuration

Each task in DeepKE has its own configuration specifics. The following diagram shows the key configuration components for different tasks:

```mermaid
flowchart TD
    subgraph "Task-Specific Configuration"
        ner["Named Entity Recognition (NER)"]
        re["Relation Extraction (RE)"]
        ae["Attribute Extraction (AE)"]
        ee["Event Extraction (EE)"]
        llm["LLM-based Extraction"]
    end
    
    subgraph "NER Configuration"
        ner_models["Models: BERT, BiLSTM-CRF, W2NER"]
        ner_params["Key Parameters:
        - label_scheme
        - lstm_hidden
        - word_embedding_dim
        - max_seq_length
        - case_sensitive"]
    end
    
    subgraph "RE Configuration"
        re_models["Models: CNN, RNN, Capsule, 
        GCN, Transformer, BERT"]
        re_params["Key Parameters:
        - pos_emb_dim
        - conv_filter_sizes
        - attn_heads
        - gcn_layers
        - pretrained_model_path"]
    end
    
    subgraph "AE Configuration"
        ae_models["Models: BERT, CNN"]
        ae_params["Key Parameters:
        - attribute_types
        - entity_types
        - value_types
        - max_seq_length"]
    end
    
    subgraph "LLM Configuration"
        llm_models["Models: LLaMA, ChatGLM, MOSS, etc."]
        llm_params["Key Parameters:
        - model_name
        - template
        - lora_r/lora_alpha
        - bits (for quantization)
        - max_source_length
        - max_target_length"]
    end
    
    ner --> ner_models
    ner --> ner_params
    re --> re_models
    re --> re_params
    ae --> ae_models
    ae --> ae_params
    llm --> llm_models
    llm --> llm_params
```

Sources: [example/ner/standard/README_CN.md:9-14](example/ner/standard/README_CN.md), [example/re/standard/README.md:69-76](example/re/standard/README.md), [example/llm/README.md:279-312](example/llm/README.md), [example/llm/InstructKGC/README.md:320-333](example/llm/InstructKGC/README.md)

### Named Entity Recognition (NER)

For NER tasks, key configurations include:

1. **Model Selection**: Choose between BERT, BiLSTM-CRF, or W2NER models
2. **Tokenization**: Configure tokenization settings for different languages
3. **Label Scheme**: Configure the labeling scheme (BIOES, BIO, etc.)

Tips for NER configuration:
- For BERT model with People's Daily dataset, recommended settings: `learning_rate=2e-5, num_train_epochs=10`
- For small datasets, use a smaller learning rate to avoid rapid parameter updates
- For large datasets, increase the learning rate to accelerate model convergence

Sources: [example/ner/standard/README_CN.md:92-94](example/ner/standard/README_CN.md)

### Relation Extraction (RE)

For RE tasks, key configurations include:

1. **Model Selection**: Choose between CNN, RNN, Capsule, GCN, Transformer, or BERT models
2. **Entity Handling**: Configure how entities are represented in the input
3. **Position Embeddings**: Configure position embeddings to capture relative positions

RE-specific configuration tips:
- Multi-GPU training: Set `use_multi_gpu=True` and specify `gpu_ids` in `train.yaml`
- Visualization: Set `show_plot=True` to visualize loss during training
- Sentence preprocessing: Control Chinese splitting, entity replacement options

Sources: [example/re/standard/README_CN.md:45-46](example/re/standard/README_CN.md)

### Attribute Extraction (AE)

For AE tasks, key configurations include:

1. **Model Selection**: Choose between BERT or CNN models
2. **Entity and Attribute Types**: Configure entity and attribute types
3. **Value Recognition**: Configure value extraction settings

Sources: [example/ae/standard/README.md:31-46](example/ae/standard/README.md)

### LLM-based Knowledge Extraction

For LLM-based knowledge extraction tasks:

1. **Model Selection**: Choose from LLaMA, ChatGLM, MOSS, Baichuan, etc.
2. **Fine-tuning Method**: Configure LoRA, P-Tuning, or In-Context Learning
3. **Instruction Templates**: Configure templates for different tasks
4. **Quantization**: Configure quantization settings for efficient inference

LLM-specific tips:
- Set appropriate values for `max_source_length`, `max_target_length`, and `cutoff_len` based on memory constraints
- For RTX3090, recommended batch size is 2-4 and use 4-bit quantization
- Different models require different templates (e.g., `alpaca`, `baichuan`, `llama2`)

Sources: [example/llm/README.md:325-333](example/llm/README.md), [example/llm/InstructKGC/README.md:325-331](example/llm/InstructKGC/README.md)

## Using Hydra for Advanced Configuration

DeepKE leverages Hydra's features for advanced configuration management:

### Command-line Overrides

Parameters can be overridden through command-line arguments:

```bash
python run.py learning_rate=1e-5 batch_size=16 epoch=20
```

### Configuration Composition

Hydra allows composing configurations from multiple sources:

```bash
python run.py +train=few_shot
```

This command loads the base configuration and overrides it with settings from `few_shot.yaml`.

### Multirun for Parameter Sweeps

Hydra supports parameter sweeps for hyperparameter tuning:

```bash
python run.py -m learning_rate=1e-5,2e-5,3e-5 batch_size=16,32,64
```

This runs the model with all combinations of the specified learning rates and batch sizes.

Sources: [example/ner/standard/README_CN.md:308-323](example/ner/standard/README_CN.md), [example/ner/standard/run_bert.py:13-19](example/ner/standard/run_bert.py)

## Data Configuration and Customization

DeepKE supports various data formats and preprocessing options that can be configured:

### Supported Data Formats

- **NER**: JSON, DOCX, TXT formats with word-label pairs
- **RE**: JSON, XLSX, CSV formats with sentence-relation-entity triplets
- **AE**: CSV format with sentence-attribute-entity-value quadruplets

### Data Preprocessing Options

Configure data preprocessing through parameters in configuration files:

```yaml
# Data preprocessing options
chinese_split: true           # Whether to split Chinese text
replace_entity_with_type: false  # Replace entity mentions with their types
replace_entity_with_scope: false  # Replace entity mentions with their scopes
add_special_tokens: true      # Add special tokens for pre-trained models
```

### Data Augmentation and Weak Supervision

DeepKE supports data augmentation and weak supervision through configuration:

1. **Automatic Labeling**: Configure paths to dictionaries and raw text for weak supervision
2. **Data Augmentation**: Configure augmentation strategies for low-resource scenarios

Sources: [example/ner/standard/README.md:67-81](example/ner/standard/README.md), [example/re/standard/README.md:43-48](example/re/standard/README.md)

## Best Practices and Tips

### General Configuration Tips

1. **Model Selection**: Choose the appropriate model based on your task, data size, and available resources
2. **Hyperparameter Tuning**: Use wandb for tracking and visualizing model performance during hyperparameter tuning
3. **Resource Management**: Configure batch size and sequence length based on your hardware limitations

### Memory Management

1. **Reduce Batch Size**: If encountering out-of-memory errors, reduce the batch size
2. **Model Quantization**: For large models, use quantization (e.g., set `bits=4` for 4-bit quantization)
3. **Gradient Accumulation**: Use gradient accumulation to simulate larger batch sizes

### Performance Optimization

1. **Multi-GPU Training**: Enable multi-GPU training for faster processing
2. **Learning Rate Scheduling**: Configure learning rate scheduling for better convergence
3. **Preprocessing Parallelization**: Set `preprocessing_num_workers` to use multiple workers for data preprocessing

### Common Issues and Solutions

1. **ModuleNotFoundError**: Ensure all dependencies are installed correctly
2. **CUDA Out of Memory**: Reduce batch size, sequence length, or model size
3. **Slow Online Installation**: Download pre-trained models beforehand and save them in the `pretrained` folder

Sources: [README.md:600-617](README.md), [example/ner/standard/README_CN.md:92-94](example/ner/standard/README_CN.md), [example/llm/InstructKGC/README.md:330-335](example/llm/InstructKGC/README.md)

## Configuration Examples

### Example 1: Configuring BERT for NER

```yaml
# In config.yaml
defaults:
  - hydra/model: bert

# In bert.yaml
bert:
  model_name_or_path: "bert-base-chinese"
  max_seq_length: 128
  hidden_dropout_prob: 0.1
  
# In train.yaml
batch_size: 32
learning_rate: 2e-5
num_train_epochs: 10
```

### Example 2: Configuring CNN for Relation Extraction

```yaml
# In config.yaml
defaults:
  - hydra/model: cnn

# In cnn.yaml
cnn:
  input_size: 100
  filter_sizes: [2, 3, 4, 5]
  filter_num: 200
  
# In train.yaml
batch_size: 64
learning_rate: 1e-3
num_train_epochs: 30
```

### Example 3: Configuring LoRA for LLM Fine-tuning

```yaml
# In config.yaml
model_name: "llama"
template: "alpaca"

# Training parameters
per_device_train_batch_size: 2
gradient_accumulation_steps: 4
learning_rate: 5e-5
max_source_length: 400
max_target_length: 300

# LoRA parameters
lora_r: 16
lora_alpha: 32
lora_dropout: 0.05
```

Sources: [example/ner/standard/README.md:85-91](example/ner/standard/README.md), [example/re/standard/README.md:51-53](example/re/standard/README.md), [example/llm/InstructKGC/README.md:280-311](example/llm/InstructKGC/README.md)

## Configuration for Specific Scenarios

### Low-Resource (Few-Shot) Scenario

For few-shot learning scenarios, adjust the configuration to optimize for small datasets:

```yaml
# In train.yaml for few-shot learning
batch_size: 4
learning_rate: 1e-5
num_train_epochs: 20
```

### Document-Level Scenario

For document-level tasks, configure the model to handle longer texts:

```yaml
# In config.yaml for document-level RE
max_seq_length: 512
max_entity_pair_distance: 100
```

### Multimodal Scenario

For multimodal tasks, configure both text and visual components:

```yaml
# In config.yaml for multimodal NER/RE
vision_model: "faster_rcnn"
text_model: "bert-base-uncased"
fusion_method: "concatenation"
```

Sources: [example/ner/standard/README_CN.md:307-321](example/ner/standard/README_CN.md), [example/re/standard/README_CN.md:412-434](example/re/standard/README_CN.md)

By following these configuration guidelines, you can customize DeepKE for various knowledge extraction tasks and scenarios without modifying the source code.

---

# Page: Examples and Use Cases

# Examples and Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [README_CNSCHEMA.md](README_CNSCHEMA.md)
- [README_CNSCHEMA_CN.md](README_CNSCHEMA_CN.md)
- [example/ae/standard/predict.py](example/ae/standard/predict.py)
- [example/ae/standard/run.py](example/ae/standard/run.py)
- [example/llm/InstructKGC/README.md](example/llm/InstructKGC/README.md)
- [example/llm/InstructKGC/README_CN.md](example/llm/InstructKGC/README_CN.md)
- [example/llm/InstructKGC/ft_scripts/fine_qwen2.bash](example/llm/InstructKGC/ft_scripts/fine_qwen2.bash)
- [example/llm/InstructKGC/infer_scripts/infer_qwen2.bash](example/llm/InstructKGC/infer_scripts/infer_qwen2.bash)
- [example/llm/OneKE.md](example/llm/OneKE.md)
- [example/llm/README.md](example/llm/README.md)
- [example/llm/README_CN.md](example/llm/README_CN.md)
- [example/llm/assets/oneke.gif](example/llm/assets/oneke.gif)
- [example/llm/assets/oneke_logo.png](example/llm/assets/oneke_logo.png)
- [example/llm/assets/oneke_results.png](example/llm/assets/oneke_results.png)
- [example/llm/assets/qwen_logo.png](example/llm/assets/qwen_logo.png)
- [example/llm/assets/supervision_ee.jpg](example/llm/assets/supervision_ee.jpg)
- [example/llm/assets/supervision_ner.jpg](example/llm/assets/supervision_ner.jpg)
- [example/llm/assets/supervision_re.jpg](example/llm/assets/supervision_re.jpg)
- [example/llm/assets/zero_en.jpg](example/llm/assets/zero_en.jpg)
- [example/llm/assets/zero_zh.jpg](example/llm/assets/zero_zh.jpg)
- [example/ner/standard/run_bert.py](example/ner/standard/run_bert.py)
- [example/re/standard/conf/config.yaml](example/re/standard/conf/config.yaml)
- [example/re/standard/conf/train.yaml](example/re/standard/conf/train.yaml)
- [example/re/standard/predict.py](example/re/standard/predict.py)
- [example/re/standard/run.py](example/re/standard/run.py)
- [pics/architectures.png](pics/architectures.png)
- [pics/logo.png](pics/logo.png)
- [pics/logo_cnschema.png](pics/logo_cnschema.png)
- [pics/logo_zju_klab.png](pics/logo_zju_klab.png)
- [src/deepke/attribution_extraction/standard/tools/dataset.py](src/deepke/attribution_extraction/standard/tools/dataset.py)
- [src/deepke/attribution_extraction/standard/utils/nnUtils.py](src/deepke/attribution_extraction/standard/utils/nnUtils.py)
- [src/deepke/relation_extraction/standard/tools/dataset.py](src/deepke/relation_extraction/standard/tools/dataset.py)
- [src/deepke/relation_extraction/standard/utils/nnUtils.py](src/deepke/relation_extraction/standard/utils/nnUtils.py)

</details>



This page provides practical examples and use cases for DeepKE, a deep learning-based knowledge extraction toolkit for knowledge graph construction. We'll demonstrate how to use various components of DeepKE across different scenarios including standard supervised learning, few-shot learning, multimodal, and LLM-based approaches. For installation and setup details, see [Installation and Setup](#2), and for architectural information, see [Architecture](#3).

## Standard Knowledge Extraction Examples

DeepKE provides straightforward workflows for three primary knowledge extraction tasks: Named Entity Recognition (NER), Relation Extraction (RE), and Attribute Extraction (AE). Below are examples for each task using the standard supervised learning approach.

### Named Entity Recognition (NER)

The following example shows how to use DeepKE for recognizing entities in Chinese text:

```
# Example text
本报北京9月4日讯记者杨涌报道：部分省区人民日报宣传发行工作座谈会9月3日在4日在京举行。

# Extracted entities
人物: 杨涌
地理位置: 北京
组织机构: 人民日报
```

The process involves:
1. Data preprocessing and tokenization
2. Model training with a predefined schema
3. Entity prediction from new text

**Standard NER Workflow:**

```mermaid
flowchart LR
    A["Input Text"] --> B["Tokenization"]
    B --> C["Model Prediction"]
    C --> D["Entity Recognition"]
    D --> E["Entities with Types"]
    
    subgraph "NER Models"
        M1["BERT-based"]
        M2["BiLSTM-CRF"]
        M3["W2NER"]
    end
    
    C --- M1 & M2 & M3
```

Sources: [example/ner/standard/run_bert.py](), [README.md:256-304]()

### Relation Extraction (RE)

DeepKE can extract relationships between entities in text:

```
# Example text
《岳父也是爹》是王军执导的电视剧，由马恩然、范明主演。

# Extracted relation
关系: 导演
头实体: 岳父也是爹
尾实体: 王军
```

The workflow includes:
1. Identifying entity pairs in text
2. Classifying the relationship between them
3. Outputting structured relation triples

**Standard RE Workflow:**

```mermaid
flowchart LR
    A["Text with Entity Pairs"] --> B["Feature Extraction"]
    B --> C["Relation Classification"]
    C --> D["Relation Triples"]
    
    subgraph "Entity Processing"
        E1["Entity Marking"]
        E2["Position Encoding"]
    end
    
    B --- E1 & E2
```

Sources: [example/re/standard/run.py](), [example/re/standard/predict.py](), [README.md:348-384]()

### Attribute Extraction (AE)

DeepKE can extract attributes of entities:

```
# Example text
张冬梅，女，汉族，1968年2月生，河南淇县人

# Extracted attribute
实体: 张冬梅
属性: 民族
属性值: 汉族
```

**Standard AE Workflow:**

```mermaid
flowchart LR
    A["Text with Entities"] --> B["Entity Context Analysis"]
    B --> C["Attribute Value Extraction"]
    C --> D["Entity-Attribute-Value Triples"]
```

Sources: [example/ae/standard/run.py](), [example/ae/standard/predict.py](), [README.md:464-496]()

## Low-Resource Scenarios

DeepKE provides solutions for knowledge extraction in low-resource settings where limited labeled data is available.

### Few-Shot Named Entity Recognition

```mermaid
flowchart LR
    A["Limited Labeled Data"] --> B["Few-Shot Learning Model"]
    B --> C["Protocol Training"]
    C --> D["Entity Recognition"]
    
    subgraph "Few-Shot Techniques"
        F1["Prototypical Networks"]
        F2["LightNER"]
        F3["Data Augmentation"]
    end
    
    B --- F1 & F2 & F3
```

The workflow typically includes:
1. Preparing a small set of labeled examples (e.g., 5-10 examples per entity type)
2. Leveraging prototypical networks or similar few-shot learning techniques
3. Training models that can generalize from limited examples

Sources: [README.md:294-318]()

### Few-Shot Relation Extraction

DeepKE supports relation extraction with few labeled samples using techniques like KnowPrompt:

```mermaid
flowchart LR
    A["Small Set of Examples"] --> B["Template Construction"]
    B --> C["KnowPrompt Model"]
    C --> D["Relation Prediction"]
    
    subgraph "Data Enhancement"
        E1["Data Augmentation"]
        E2["Prompt Engineering"]
    end
    
    B --- E1 & E2
```

Sources: [README.md:386-410]()

## Multimodal Knowledge Extraction

DeepKE supports knowledge extraction from both text and images, using visual information to enhance extraction quality.

### Multimodal NER

```mermaid
flowchart LR
    T["Text Input"] --> F["Text Feature Extraction"]
    I["Image Input"] --> V["Visual Feature Extraction"]
    V --> VO["Visual Objects (RCNN)"]
    V --> VG["Visual Grounding"]
    
    F & VO & VG --> FM["Multimodal Fusion"]
    FM --> NE["Named Entity Recognition"]
    
    subgraph "Visual Processing"
        RCNN["Faster RCNN"]
        OSG["One-Stage Grounding"]
    end
    
    V --- RCNN & OSG
```

The multimodal approach:
1. Processes both text and corresponding images
2. Extracts visual objects using Faster RCNN and visual grounding
3. Fuses text and visual features to improve entity recognition

Sources: [README.md:320-345]()

### Multimodal Relation Extraction

```mermaid
flowchart LR
    T["Text with Entity Pairs"] --> TF["Text Feature Extraction"]
    I["Associated Image"] --> VF["Visual Feature Extraction"]
    VF --> VO["Visual Objects"]
    
    TF & VO --> MF["Multimodal Fusion (IFAformer)"]
    MF --> RP["Relation Prediction"]
```

Sources: [README.md:436-461]()

## LLM-based Knowledge Extraction

DeepKE-LLM leverages large language models for knowledge extraction tasks through various methods.

### Instruction-based Knowledge Extraction

```mermaid
flowchart TB
    I["Input Text"] --> InC["Instruction Construction"]
    InC --> S["Schema Definition"]
    S --> LLM["Large Language Model"]
    LLM --> P["Parse Response"]
    P --> O["Structured Knowledge"]
    
    subgraph "Method Options"
        ICL["In-Context Learning"]
        LoRA["LoRA Fine-tuning"]
        PT["P-Tuning"]
    end
    
    LLM --- ICL & LoRA & PT
```

Example workflow:
1. Format text with instructions and schema definition
2. Submit to LLM (e.g., LLaMA, ChatGLM, Baichuan)
3. Parse structured output (JSON) into knowledge graph triples

Input-output example:

```
# Input instruction
{"instruction": "You are an expert in named entity recognition. Please extract entities that match the schema definition from the input. Return an empty list if the entity type does not exist.", 
 "schema": ["person", "organization", "location"], 
 "input": "Robert Allenby from Australia and Miguel Angel Martin from Spain competed in the tournament."}

# LLM output
{"person": ["Robert Allenby", "Miguel Angel Martin"], "organization": [], "location": ["Australia", "Spain"]}
```

Sources: [example/llm/README.md:234-255](), [example/llm/InstructKGC/README.md:51-96]()

### OneKE: Bilingual Knowledge Extraction

DeepKE provides OneKE, a bilingual (Chinese and English) model for schema-based information extraction:

```mermaid
flowchart LR
    I["Input Text + Schema"] --> P["System Prompt Construction"]
    P --> M["OneKE LLM"]
    M --> O["JSON-formatted Knowledge"]
    
    subgraph "Model Variants"
        A["Chinese-Alpaca-2-13B"]
        L["LLaMA2-based Models"]
        B["Baichuan2-based Models"]
    end
    
    M --- A & L & B
```

Example usage:
```python
system_prompt = '<<SYS>>\nYou are a helpful assistant. 你是一个乐于助人的助手。\n<</SYS>>\n\n'
instruction = {"instruction": "You are an expert in named entity recognition...", 
               "schema": ["person", "organization", "else", "location"], 
               "input": "..."}
formatted_input = '[INST] ' + system_prompt + json.dumps(instruction) + '[/INST]'
```

Sources: [example/llm/OneKE.md:48-97]()

## Connection between User Queries and System Components

The following diagram illustrates how user queries are processed through DeepKE's pipeline, connecting natural language space with code components:

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        Query["User Query Text"]
        Task["Task Selection (NER/RE/AE/EE)"]
        Result["Extracted Knowledge"]
    end
    
    subgraph "Code Entity Space"
        Preprocess["preprocess() Function"]
        Tokenize["Tokenizer Component"]
        Model["Model Selection"]
        Predict["predict.py Execution"]
    end
    
    Query --> Task
    Task --> |"run.py or predict.py"| Preprocess
    Preprocess --> |"_serialize_sentence()"| Tokenize
    Tokenize --> |"_convert_tokens_into_index()"| Model
    Model --> |"model.forward()"| Predict
    Predict --> Result
    
    subgraph "Model Selection Logic"
        BERT["BERT/RoBERTa Models"]
        LSTM["BiLSTM-CRF Models"]
        LLM["LLM-based Models"]
    end
    
    Model --- BERT & LSTM & LLM
```

Sources: [example/re/standard/predict.py:45-78](), [example/ner/standard/run_bert.py:66-102]()

## Integration with DeepKE-cnSchema

DeepKE provides pre-trained models for Chinese knowledge extraction based on the cnSchema ontology:

```mermaid
flowchart LR
    T["Chinese Text"] --> PM["Pre-trained Model"]
    PM --> E["Entities (28 Types)"]
    PM --> R["Relations (50 Types)"]
    
    subgraph "Available Models"
        B["DeepKE(NER/RE), BERT-wwm, Chinese"]
        RB["DeepKE(NER/RE), RoBERTa-wwm-ext, Chinese"]
        BL["DeepKE(NER), BiLSTM-CRF, Chinese"]
    end
    
    PM --- B & RB & BL
    
    E --> |"cns:人物, cns:地点, etc."| KG["Knowledge Graph"]
    R --> |"cns:祖籍, cns:出生地, etc."| KG
```

Example usage:
```python
# Load pre-trained Chinese NER model
model = torch.load('checkpoints_robert/pytorch_model.bin')
# Input Chinese text
text = "张冬梅，女，汉族，1968年2月生，河南淇县人"
# Get entity predictions
entities = model.predict(text)
# Result: {'人物': ['张冬梅'], '地理位置': ['河南淇县']}
```

Sources: [README_CNSCHEMA_CN.md:57-79](), [README_CNSCHEMA_CN.md:149-193]()

## LLM-ICL Examples

DeepKE supports in-context learning (ICL) with large language models for various extraction tasks:

```mermaid
flowchart TB
    T["Input Text"] --> P["Prompt Construction"]
    P --> E["Example Selection"]
    E --> L["LLM (e.g., GPT)"]
    L --> O["Structured Output"]
    
    subgraph "ICL Applications"
        IE["Information Extraction"]
        DA["Data Augmentation"]
        KG["Knowledge Graph Construction"]
    end
    
    L --- IE & DA & KG
```

Example ICL applications:
1. Zero-shot information extraction
2. Few-shot relation extraction with demonstration examples
3. Generating synthetic training data for downstream models
4. Instruction-based KG construction with specific schemas

Sources: [example/llm/README.md:247-259]()

## Data Format Examples

### NER Data Format

```
本报北京9月4日讯记者杨涌报道：部分省区人民日报宣传发行工作座谈会9月3日在4日在京举行。

Entity annotations:
人物: 杨涌
地理位置: 北京
组织机构: 人民日报
```

### RE Data Format

```
Sentence,Relation,Head,Head_offset,Tail,Tail_offset
《岳父也是爹》是王军执导的电视剧，由马恩然、范明主演。,导演,岳父也是爹,1,王军,8
《九玄珠》是在纵横中文网连载的一部小说，作者是龙马。,连载网站,九玄珠,1,纵横中文网,7
提起杭州的美景，西湖总是第一个映入脑海的词语。,所在城市,西湖,8,杭州,2
```

### AE Data Format

```
Sentence,Att,Ent,Ent_offset,Val,Val_offset
张冬梅，女，汉族，1968年2月生，河南淇县人,民族,张冬梅,0,汉族,6
诸葛亮，字孔明，三国时期杰出的军事家、文学家、发明家。,朝代,诸葛亮,0,三国时期,8
```

### LLM Instruction Format

```json
{
  "instruction": "You are an expert in named entity recognition. Please extract entities that match the schema definition from the input. Return an empty list if the entity type does not exist. Please respond in the format of a JSON string.", 
  "schema": ["person", "organization", "else", "location"], 
  "input": "284 Robert Allenby ( Australia ) 69 71 71 73 , Miguel Angel Martin ( Spain ) 75 70 71 68 ( Allenby won at first play-off hole )"
}
```

Sources: [example/llm/InstructKGC/README.md:62-73](), [README.md:261-278](), [README.md:351-370](), [README.md:466-479]()

## Advanced Use Cases

### Cross-Modal Knowledge Extraction

Use case: Extract knowledge from text with corresponding images to improve extraction quality.

### Cross-Domain Knowledge Extraction

Use OneKE for domain adaptation with instruction fine-tuning.

### Code-based Knowledge Graph Construction

Use CodeKGC to leverage code language models for structured knowledge graph construction.

Sources: [example/llm/README.md:250-255]()

## Expected Outputs

For all methods, DeepKE outputs structured knowledge that can be used for knowledge graph construction:

| Task | Input | Output Format | Example Output |
|------|-------|---------------|----------------|
| NER | Text | Entity types and mentions | `{"人物": ["张冬梅"], "地理位置": ["河南淇县"]}` |
| RE | Text with entities | Subject-relation-object triples | `{"国籍": [], "作者": [{"subject": "你的名字", "object": "新海诚"}]}` |
| AE | Text with entities | Entity-attribute-value triples | `{"民族": {"张冬梅": "汉族"}}` |
| EE | Text | Event types with arguments | `{"人生-订婚": [{"trigger": "订婚", "arguments": {"订婚主体": ["向佐", "郭碧婷"], "时间": "NAN"}}]}` |

Sources: [example/llm/InstructKGC/README_CN.md:65-86](), [README.md:479-488]()

---

# Page: Contribution Guide

# Contribution Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/setup_docker.py](docker/setup_docker.py)
- [example/llm/InstructKGC/README.md](example/llm/InstructKGC/README.md)
- [example/llm/InstructKGC/README_CN.md](example/llm/InstructKGC/README_CN.md)
- [example/llm/InstructKGC/ft_scripts/fine_qwen2.bash](example/llm/InstructKGC/ft_scripts/fine_qwen2.bash)
- [example/llm/InstructKGC/infer_scripts/infer_qwen2.bash](example/llm/InstructKGC/infer_scripts/infer_qwen2.bash)
- [example/llm/README.md](example/llm/README.md)
- [example/llm/README_CN.md](example/llm/README_CN.md)
- [example/llm/assets/qwen_logo.png](example/llm/assets/qwen_logo.png)
- [pretrained/README_CN.md](pretrained/README_CN.md)
- [pretrained/readme.md](pretrained/readme.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [src/deepke/relation_extraction/few_shot/lit_models/base.py](src/deepke/relation_extraction/few_shot/lit_models/base.py)
- [src/deepke/relation_extraction/few_shot/lit_models/transformer.py](src/deepke/relation_extraction/few_shot/lit_models/transformer.py)
- [src/deepke/relation_extraction/standard/tools/__init__.py](src/deepke/relation_extraction/standard/tools/__init__.py)
- [src/deepke/relation_extraction/standard/tools/loss.py](src/deepke/relation_extraction/standard/tools/loss.py)

</details>



This guide explains how to contribute to the DeepKE repository, a deep learning-based knowledge extraction toolkit for knowledge graph construction. It covers setting up your development environment, coding standards, submitting pull requests, and other important aspects for contributors. For information about using DeepKE for specific knowledge extraction tasks, please refer to the task-specific guides in the documentation.

## Table of Contents

- [Development Environment Setup](#development-environment-setup)
- [Repository Structure](#repository-structure)
- [Contribution Workflow](#contribution-workflow)
- [Coding Standards](#coding-standards)
- [Testing Your Changes](#testing-your-changes)
- [Documentation Guidelines](#documentation-guidelines)
- [Adding New Features](#adding-new-features)
- [Community Guidelines](#community-guidelines)

## Development Environment Setup

DeepKE supports both manual environment setup and Docker-based development. Choose the method that works best for you.

### Manual Setup

```bash
# Clone the repository
git clone --depth 1 https://github.com/zjunlp/DeepKE.git
cd DeepKE

# Create and activate a virtual environment
conda create -n deepke python=3.8
conda activate deepke

# Install dependencies and the package in development mode
pip install -r requirements.txt
python setup.py install
python setup.py develop
```

### Docker Setup

```bash
# Pull the Docker image
docker pull zjunlp/deepke:latest

# Run the container
docker run -it zjunlp/deepke:latest /bin/bash
```

### Dependencies

DeepKE has specific version requirements for its dependencies. The main dependencies are listed in the table below:

| Dependency | Version |
|------------|---------|
| Python | 3.8 |
| PyTorch | >=1.5, <=1.11 |
| Transformers | 4.26.0 |
| Hydra-core | 1.0.6 |
| Scikit-learn | 0.24.1 |

For a complete list of dependencies, refer to [requirements.txt](). If you're working on DeepKE-LLM, a separate environment with Python 3.9 is required.

Sources: [requirements.txt:1-23](), [README.md:134-146](), [README.md:226-262]()

## Repository Structure

Understanding the repository structure is important for making effective contributions. Below is a diagram showing the main components of DeepKE:

```mermaid
graph TD
    subgraph "Repository Structure"
        root["DeepKE Repository Root"]
        src["src/ - Source Code"]
        example["example/ - Task Examples"]
        docs["docs/ - Documentation"]
        pretrained["pretrained/ - Model Weights"]
        docker["docker/ - Docker Files"]
        
        src --> deepke["deepke/ - Main Package"]
        
        deepke --> ner["Named Entity Recognition (NER)"]
        deepke --> re["Relation Extraction (RE)"]
        deepke --> ae["Attribute Extraction (AE)"]
        deepke --> ee["Event Extraction (EE)"]
        deepke --> common["common/ - Shared Utilities"]
        
        example --> ex_ner["ner/ - NER Examples"]
        example --> ex_re["re/ - RE Examples"]
        example --> ex_ae["ae/ - AE Examples"]
        example --> ex_ee["ee/ - EE Examples"]
        example --> ex_llm["llm/ - Large Language Models"]
    end
```

Sources: [README.md:71-126](), [setup.py:7-24]()

### Code Organization

DeepKE follows a modular architecture where each task type (NER, RE, AE, EE) has its own module. Within each task module, there are implementations for different scenarios (standard, few-shot, document-level, multimodal):

```mermaid
graph TD
    subgraph "Code Organization"
        deepke["src/deepke/"]
        
        deepke --> ner["ner/"]
        deepke --> re["relation_extraction/"]
        deepke --> ae["attribute_extraction/"]
        deepke --> ee["event_extraction/"]
        
        ner --> ner_std["standard/"]
        ner --> ner_few["few_shot/"]
        ner --> ner_mm["multimodal/"]
        
        re --> re_std["standard/"]
        re --> re_few["few_shot/"]
        re --> re_doc["document/"]
        re --> re_mm["multimodal/"]
        
        ae --> ae_std["standard/"]
        
        re_std --> models["models/"]
        re_std --> tools["tools/"]
        re_std --> modules["modules/"]
    end
```

Sources: [README.md:116-126](), [src/deepke/relation_extraction/standard/tools/__init__.py:1-7]()

## Contribution Workflow

The following diagram illustrates the typical workflow for contributing to DeepKE:

```mermaid
sequenceDiagram
    participant Contributor
    participant Fork as "Your Fork"
    participant Origin as "DeepKE Repository"
    
    Contributor->>Origin: 1. Fork repository
    Contributor->>Fork: 2. Clone your fork
    Contributor->>Fork: 3. Create feature branch
    Contributor->>Fork: 4. Make changes
    Contributor->>Fork: 5. Run tests
    Contributor->>Fork: 6. Commit changes
    Contributor->>Fork: 7. Push to your fork
    Contributor->>Origin: 8. Create pull request
    Origin->>Contributor: 9. Code review feedback
    Contributor->>Fork: 10. Address feedback
    Contributor->>Fork: 11. Push updates
    Origin->>Origin: 12. Merge pull request
```

### Step-by-Step Process

1. **Fork the Repository**: Create your own fork of the repository on GitHub.

2. **Clone Your Fork**:
   ```bash
   git clone https://github.com/YOUR_USERNAME/DeepKE.git
   cd DeepKE
   ```

3. **Add Upstream Remote**:
   ```bash
   git remote add upstream https://github.com/zjunlp/DeepKE.git
   ```

4. **Create a Feature Branch**:
   ```bash
   git checkout -b feature-name
   ```
   Use a descriptive branch name related to your contribution.

5. **Make Your Changes**: Implement your feature or fix, following the coding standards outlined below.

6. **Commit Your Changes**:
   ```bash
   git add .
   git commit -m "Descriptive commit message"
   ```
   Write clear, concise commit messages that explain what and why (not how).

7. **Pull Latest Changes from Upstream**:
   ```bash
   git pull upstream main
   ```
   Resolve any conflicts that may arise.

8. **Push to Your Fork**:
   ```bash
   git push origin feature-name
   ```

9. **Create a Pull Request**: Go to the DeepKE repository on GitHub and create a pull request from your fork's feature branch.

10. **Respond to Feedback**: Address any feedback from reviewers by making additional commits to your branch.

Sources: [README.md:685-692]()

## Coding Standards

DeepKE follows specific coding standards to ensure consistency across the codebase. Here are the key guidelines:

### Python Version

- Use Python 3.8 for the main codebase and Python 3.9 for LLM-related code.

### Code Style

- Follow PEP 8 guidelines for Python code formatting.
- Use 4 spaces for indentation (not tabs).
- Keep line length to a maximum of 100 characters.
- Use meaningful variable and function names.
- Add docstrings to all classes and functions.

### Documentation

- Document all public classes and methods with docstrings.
- Include examples in docstrings where appropriate.
- Keep documentation up-to-date with code changes.

### Imports

- Organize imports in the following order:
  1. Standard library imports
  2. Related third-party imports
  3. Local application/library specific imports
- Use absolute imports when referencing modules from outside the current package.

### Example Code Style

```python
# Example of proper code style for a DeepKE module
import torch
import torch.nn as nn
from transformers import BertModel

class EntityExtractor(nn.Module):
    """
    Entity extraction model using pre-trained BERT.
    
    Args:
        model_name (str): Name or path of the pre-trained model
        num_labels (int): Number of entity types to classify
    """
    
    def __init__(self, model_name, num_labels):
        super().__init__()
        self.bert = BertModel.from_pretrained(model_name)
        self.classifier = nn.Linear(self.bert.config.hidden_size, num_labels)
        
    def forward(self, input_ids, attention_mask=None, token_type_ids=None):
        """
        Forward pass of the model.
        
        Args:
            input_ids (torch.Tensor): Token IDs
            attention_mask (torch.Tensor, optional): Attention mask
            token_type_ids (torch.Tensor, optional): Token type IDs
            
        Returns:
            torch.Tensor: Logits for each token and label
        """
        outputs = self.bert(
            input_ids=input_ids,
            attention_mask=attention_mask,
            token_type_ids=token_type_ids
        )
        
        sequence_output = outputs.last_hidden_state
        logits = self.classifier(sequence_output)
        
        return logits
```

Sources: [src/deepke/relation_extraction/few_shot/lit_models/base.py:1-11](), [src/deepke/relation_extraction/standard/tools/loss.py:1-36]()

## Testing Your Changes

Before submitting a pull request, make sure to thoroughly test your changes:

1. **Test on Sample Data**:
   - Each task example directory contains sample data for testing.
   - Use these samples to verify your implementation works correctly.

2. **Run Existing Tests**:
   - Run any existing tests to ensure your changes don't break existing functionality.

3. **Add New Tests**:
   - For new features, add appropriate tests.
   - For bug fixes, add tests that would have caught the bug.

4. **Test in Different Scenarios**:
   - If applicable, test your changes in different settings (standard, few-shot, document-level, multimodal).

## Documentation Guidelines

Good documentation is crucial for maintainability and usability. When contributing to DeepKE, follow these documentation guidelines:

### README Updates

- If you add a new feature, update the relevant README file.
- Keep the main README.md and README_CN.md in sync.
- For significant changes, consider updating the documentation website.

### Code Documentation

- Add docstrings to all new classes, methods, and functions.
- Use clear, concise language.
- Include parameters, return types, and examples where appropriate.

### Example Code

- Provide example code for new features.
- Place examples in the appropriate `example/` subdirectory.
- Include sample data or instructions for generating it.

## Adding New Features

When adding new features to DeepKE, follow these guidelines to ensure your contribution integrates well with the existing codebase:

```mermaid
flowchart TD
    subgraph "Feature Addition Process"
        identify["1. Identify Feature Type"]
        plan["2. Plan Implementation"]
        implement["3. Implement Feature"]
        test["4. Test Feature"]
        document["5. Document Feature"]
        submit["6. Submit Pull Request"]
        
        identify --> plan --> implement --> test --> document --> submit
    end
    
    subgraph "Feature Types"
        model["New Model"]
        task["New Task"]
        scenario["New Scenario"]
        utility["Utility Function"]
        enhancement["Enhancement"]
    end
    
    identify --> Feature_Types
```

### Adding a New Model

1. **Location**: Place your model in the appropriate task directory (e.g., `src/deepke/relation_extraction/standard/models/`).
2. **Interface**: Follow the existing model interfaces for consistency.
3. **Configuration**: Update configuration files to include your model.
4. **Documentation**: Add documentation explaining your model's architecture and usage.
5. **Example**: Provide an example showing how to use your model.

### Adding a New Task Scenario

1. **Structure**: Follow the existing directory structure for similar scenarios.
2. **Integration**: Ensure integration with the core DeepKE framework.
3. **README**: Create a detailed README explaining the new scenario.
4. **Examples**: Provide comprehensive examples.

### Adding a Utility Function

1. **Location**: Place utility functions in the appropriate tools directory.
2. **Documentation**: Document the function's purpose, parameters, and return values.
3. **Testing**: Add tests for your utility function.

Sources: [src/deepke/relation_extraction/standard/tools/loss.py:1-106](), [src/deepke/relation_extraction/few_shot/lit_models/transformer.py:1-96]()

## Community Guidelines

DeepKE is a community project, and we value all contributions. To ensure a positive and productive community:

1. **Be Respectful**: Treat all contributors with respect, regardless of experience level.
2. **Be Constructive**: Provide constructive feedback on pull requests and issues.
3. **Be Patient**: Maintainers are volunteers who review contributions in their spare time.
4. **Stay Focused**: Keep discussions on-topic and relevant to DeepKE development.

### Reporting Issues

When reporting issues, include:

- A clear, descriptive title
- Steps to reproduce the issue
- Expected behavior
- Actual behavior
- DeepKE version and environment details
- Any relevant logs or error messages

### Questions and Discussions

For general questions or discussions:

- Use GitHub Discussions
- Clearly state your question or topic
- Provide context and, if applicable, code examples

Sources: [README.md:597-607](), [README.md:685-692]()

## Conclusion

Contributing to DeepKE can be a rewarding experience that helps advance the field of knowledge extraction. By following these guidelines, you can ensure that your contributions are effective and maintainable. If you have any questions about the contribution process, don't hesitate to reach out to the maintainers.

Thank you for your interest in improving DeepKE!