# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [MiniGPT4_Train.md](MiniGPT4_Train.md)
- [README.md](README.md)
- [environment.yml](environment.yml)

</details>



This document provides an introduction to the MiniGPT-4 repository, which contains the implementation of MiniGPT-4 and its successor MiniGPT-v2. These are multimodal AI systems that combine vision and language capabilities, allowing them to understand images and communicate about them in natural language.

For detailed instructions on installing and setting up the environment, see [Installation and Setup](#1.1).

## What are MiniGPT-4 and MiniGPT-v2?

MiniGPT-4 and MiniGPT-v2 are vision-language models that connect visual encoders with large language models (LLMs). They enable a range of multimodal capabilities:

- Describing and reasoning about images in detail
- Answering questions about visual content
- Creating stories, poems, or captions based on images
- Visual grounding (MiniGPT-v2), such as identifying and localizing objects in images

MiniGPT-v2 is the evolution of MiniGPT-4, offering improved visual understanding and reasoning capabilities through a simplified architecture and enhanced training methodology.

Sources: [README.md:3-14]()

## System Architecture Overview

The MiniGPT-4 repository is organized around several key systems that work together:

```mermaid
flowchart TD
    subgraph "Core Components"
        ModelArch["Model Architecture
        (MiniGPT4 & MiniGPTv2)"]
        Config["Configuration System
        YAML-based configs"]
        Registry["Model & Dataset Registry"]
    end
    
    subgraph "Training Pipeline"
        Train["Training System
        train.py"]
        Eval["Evaluation System
        eval_vqa.py, eval_ref.py"]
        Datasets["Dataset Management
        builders, processors"]
    end
    
    subgraph "User Interface"
        Demo["Demo System
        demo.py, demo_v2.py"]
        Conv["Conversation Management
        Conversation, Chat classes"]
        Vis["Visualization Tools
        Object detection visualization"]
    end
    
    ModelArch --> Train
    ModelArch --> Eval
    ModelArch --> Demo
    
    Config --> ModelArch
    Config --> Train
    Config --> Eval
    Config --> Datasets
    
    Registry --> ModelArch
    Registry --> Datasets
    
    Datasets --> Train
    Datasets --> Eval
    
    Conv --> Demo
    Vis --> Demo
```

This diagram shows the three main component groups of the system:
1. **Core Components**: The model architecture, configuration system, and registry mechanisms
2. **Training Pipeline**: Components for training, evaluation, and dataset management
3. **User Interface**: Demo interfaces and supporting components for user interaction

Sources: [README.md:73-150]()

## Model Architecture

Both MiniGPT-4 and MiniGPT-v2 connect vision encoders with large language models, but differ in their approach to this integration:

```mermaid
flowchart TD
    subgraph "Image Input"
        Image["Image"]
    end

    subgraph "Vision Encoding"
        VisionEncoder["EVA-ViT Vision Encoder"]
        
        subgraph "Projection Methods"
            QFormer["Q-Former
            (MiniGPT-4 only)"]
            DirectProj["Direct Projection
            (MiniGPT-v2)"]
        end
    end
    
    subgraph "Language Modeling"
        LLM["Large Language Model
        Vicuna / Llama2"]
        
        subgraph "LLM Variants"
            Vicuna13B["Vicuna V0 13B"]
            Vicuna7B["Vicuna V0 7B"]
            Llama2["Llama2 Chat 7B"]
        end
    end
    
    subgraph "Output"
        Text["Text Output"]
        BBoxes["Bounding Boxes
        (MiniGPT-v2 only)"]
    end
    
    Image --> VisionEncoder
    VisionEncoder --> QFormer
    VisionEncoder --> DirectProj
    
    QFormer --> LLM
    DirectProj --> LLM
    
    LLM --> Vicuna13B
    LLM --> Vicuna7B
    LLM --> Llama2
    
    LLM --> Text
    LLM --> BBoxes
```

**Key architectural differences:**
- **MiniGPT-4** uses a Q-Former module to translate visual features into tokens the language model can understand
- **MiniGPT-v2** replaces the Q-Former with a direct projection approach, simplifying the architecture while enhancing performance
- Both models use EVA-ViT as the vision encoder and can work with various LLM backends (Vicuna 13B/7B or Llama2 7B)

Sources: [README.md:90-95](), [README.md:124-129]()

## Training Process

The training process for MiniGPT-4 and MiniGPT-v2 occurs in multiple stages:

```mermaid
flowchart LR
    subgraph "MiniGPT-4 Training"
        MGP4S1["Stage 1: Pretraining
        Vision-Language Alignment
        Laion/CC datasets"]
        MGP4S2["Stage 2: Finetuning
        Instruction Tuning
        High-quality data"]
    end
    
    subgraph "MiniGPT-v2 Training"
        MGPV2S1["Stage 1: Pretraining
        Vision-Language Alignment"]
        MGPV2S2["Stage 2: Finetuning
        General Instruction Tuning"]
        MGPV2S3["Stage 3: Advanced Finetuning
        Visual Grounding Capabilities"]
    end
    
    MGP4S1 --> MGP4S2
    MGPV2S1 --> MGPV2S2
    MGPV2S2 --> MGPV2S3
```

**Training stages:**
- **Pretraining (Stage 1)**: Aligns visual features with language models using large-scale image-text datasets
- **Finetuning (Stage 2)**: Uses smaller, high-quality datasets to teach the model to follow instructions and generate coherent responses
- **Advanced Finetuning (MiniGPT-v2 Stage 3)**: Enhances the model with visual grounding capabilities like object detection

The configuration for training is handled through YAML files that specify model parameters, dataset configurations, and training hyperparameters.

Sources: [MiniGPT4_Train.md:1-41](), [README.md:165-168]()

## Available Models and Checkpoints

The repository provides several pretrained model checkpoints:

| Model | Base LLM | Checkpoint |
|-------|----------|------------|
| MiniGPT-4 | Vicuna 13B | Available ([README.md:124]()) |
| MiniGPT-4 | Vicuna 7B | Available ([README.md:124]()) |
| MiniGPT-4 | Llama2 Chat 7B | Available ([README.md:124]()) |
| MiniGPT-v2 (after stage 2) | Llama2 Chat 7B | Available ([README.md:114]()) |
| MiniGPT-v2 (after stage 3) | Llama2 Chat 7B | Available ([README.md:114]()) |
| MiniGPT-v2 (demo version) | Llama2 Chat 7B | Available ([README.md:114]()) |

Sources: [README.md:109-129]()

## Demo and Interaction

The repository includes demo interfaces for both MiniGPT-4 and MiniGPT-v2:

```mermaid
flowchart TD
    subgraph "Demo Entry Points"
        Demo["demo.py
        Basic MiniGPT-4 Interface"]
        DemoV2["demo_v2.py
        Enhanced MiniGPT-v2 Interface"]
    end
    
    subgraph "Conversation Management"
        Chat["Chat Class
        - ask()
        - answer()
        - encode_img()"]
        
        Conversation["Conversation Class
        - append_message()
        - get_prompt()
        - to_gradio_chatbot()"]
    end
    
    subgraph "Model Integration"
        ModelLoader["Model Loading
        - load_checkpoint()
        - init_vision_encoder()
        - init_llm()"]
        
        Inference["Inference Process
        - generate()
        - prompt_wrap()"]
    end
    
    subgraph "User Interface (Gradio)"
        ImageUpload["Image Upload"]
        ChatInterface["Chat Interface"]
        BBoxVisualization["Bounding Box Visualization
        (MiniGPT-v2 only)"]
    end
    
    Demo --> Chat
    DemoV2 --> Chat
    Chat --> Conversation
    Chat --> ModelLoader
    Chat --> Inference
    
    Chat --> ImageUpload
    Chat --> ChatInterface
    DemoV2 --> BBoxVisualization
```

The demos allow users to:
- Upload images for the model to analyze
- Chat with the model about the images
- Receive detailed descriptions and answers about visual content
- See object detection results (MiniGPT-v2 only)

Sources: [README.md:133-156]()

## Evaluation System

The repository includes scripts for evaluating model performance on standard vision-language tasks:

```mermaid
flowchart TD
    subgraph "Evaluation Entry Points"
        EvalVQA["eval_vqa.py
        Visual Question Answering"]
        EvalRef["eval_ref.py
        Referring Expression"]
    end
    
    subgraph "Evaluation Datasets"
        VQADatasets["VQA Datasets
        - OKVQA
        - VizWiz
        - IconQA
        - GQA, etc."]
        
        RefDatasets["Referring Expression Datasets
        - RefCOCO
        - RefCOCO+
        - RefCOCOg"]
    end
    
    subgraph "Evaluation Metrics"
        VQAMetrics["VQA Metrics
        - Accuracy"]
        
        RefMetrics["Referring Expression Metrics
        - IoU scores"]
    end
    
    subgraph "Configuration"
        EvalConfig["Evaluation Configs
        - minigptv2_eval.yaml
        - minigpt4_eval.yaml"]
    end
    
    EvalConfig --> EvalVQA
    EvalConfig --> EvalRef
    
    VQADatasets --> EvalVQA
    RefDatasets --> EvalRef
    
    EvalVQA --> VQAMetrics
    EvalRef --> RefMetrics
```

The evaluation system tests the models on:
- **Visual Question Answering (VQA)**: Assessing the model's ability to answer questions about images
- **Referring Expression Comprehension**: Evaluating the model's ability to identify specific objects in images based on textual descriptions

Sources: [README.md:172-173]()

## Installation and Dependencies

MiniGPT-4 requires a Python environment with the following key dependencies:

- Python 3.9
- PyTorch 2.0.0
- Transformers 4.30.0
- Gradio 3.47.1
- PEFT 0.2.0
- Accelerate 0.20.3
- BitsAndBytes 0.37.0

A complete list of dependencies can be found in the environment.yml file. For detailed installation instructions, see [Installation and Setup](#1.1).

Sources: [environment.yml:1-36](), [README.md:73-85]()

## Code Organization

The repository is organized into several key directories:

| Directory | Purpose |
|-----------|---------|
| `minigpt4/` | Core model implementation and components |
| `minigpt4/models/` | Model architecture definitions |
| `minigpt4/configs/` | Configuration files for models |
| `minigpt4/datasets/` | Dataset builders and processors |
| `minigpt4/common/` | Common utilities and registry |
| `minigpt4/conversation/` | Conversation management classes |
| `train_configs/` | Configuration files for training |
| `eval_configs/` | Configuration files for evaluation |
| `eval_scripts/` | Evaluation scripts |

Sources: [README.md]()

## Conclusion

MiniGPT-4 and MiniGPT-v2 represent significant advancements in vision-language understanding, combining the capabilities of vision encoders and large language models to create systems that can see, understand, and communicate about visual content in natural language.

The repository provides all the necessary components for training, evaluating, and deploying these models, along with pretrained checkpoints for immediate use.

For more details about the specific model architectures, see [Model Architecture](#2), [MiniGPT-4 Architecture](#2.1), and [MiniGPT-v2 Architecture](#2.2).

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [MiniGPT4_Train.md](MiniGPT4_Train.md)
- [README.md](README.md)
- [environment.yml](environment.yml)

</details>



This document provides a comprehensive guide for setting up the MiniGPT-4 and MiniGPT-v2 environment, including repository cloning, environment configuration, model preparation, and launching the demo applications. For information about model architecture, see [Model Architecture](#2).

## 1. System Requirements

MiniGPT-4/v2 has specific hardware and software requirements for proper functioning:

| Requirement | Minimum | Recommended |
|-------------|---------|-------------|
| GPU Memory | 12GB VRAM (7B models, 8-bit) | 24GB+ VRAM (13B models or 16-bit precision) |
| CUDA | Compatible GPU | CUDA Toolkit installed |
| Python | 3.9 | 3.9 |

Sources: [README.md:74-161](). [environment.yml:1-36]()

## 2. Installation Process

### Repository Setup Diagram

```mermaid
flowchart TD
    Clone["Clone Repository"] --> CreateEnv["Create Conda Environment"]
    CreateEnv --> ActivateEnv["Activate Environment"]
    ActivateEnv --> Prepare["Prepare Model Components"]
    
    subgraph "PreparationSteps"
        Prepare --> DownloadLLM["Download LLM Weights"]
        DownloadLLM --> DownloadCheckpoints["Download Model Checkpoints"]
        DownloadCheckpoints --> ConfigurePaths["Configure Model Paths"]
    end
    
    ConfigurePaths --> LaunchDemo["Launch Demo Application"]
```

### 2.1 Clone the Repository

First, clone the MiniGPT-4 repository:

```bash
git clone https://github.com/Vision-CAIR/MiniGPT-4.git
cd MiniGPT-4
```

Sources: [README.md:80-82]()

### 2.2 Create and Activate the Conda Environment

MiniGPT-4 uses a Conda environment to manage dependencies:

```bash
conda env create -f environment.yml
conda activate minigptv
```

The environment includes the following key dependencies:

| Dependency | Version | Purpose |
|------------|---------|---------|
| Python | 3.9 | Base programming language |
| PyTorch | 2.0.0 | Deep learning framework |
| Transformers | 4.30.0 | Hugging Face transformers library |
| Accelerate | 0.20.3 | Optimization library |
| Gradio | 3.47.1 | Web interface framework |
| PEFT | 0.2.0 | Parameter-efficient fine-tuning |
| BitsAndBytes | 0.37.0 | Quantization library |

Sources: [environment.yml:1-36](). [README.md:83-85]()

## 3. Model Preparation

### Configuration and Model Component Relationship

```mermaid
flowchart TD
    subgraph "ConfigurationFiles"
        ModelConfigs["Model Configuration Files"] --> MiniGPTv2Config["minigpt_v2.yaml"]
        ModelConfigs --> MiniGPT4Llama2["minigpt4_llama2.yaml"]
        ModelConfigs --> MiniGPT4Vicuna["minigpt4_vicuna0.yaml"]
        
        EvalConfigs["Evaluation Configuration Files"] --> MiniGPTv2Eval["minigptv2_eval.yaml"]
        EvalConfigs --> MiniGPT4Llama2Eval["minigpt4_llama2_eval.yaml"]
        EvalConfigs --> MiniGPT4VicunaEval["minigpt4_eval.yaml"]
    end
    
    subgraph "ExternalModels"
        LLMModels["LLM Models"] --> Llama2["Llama2 Chat 7B"]
        LLMModels --> Vicuna13B["Vicuna V0 13B"]
        LLMModels --> Vicuna7B["Vicuna V0 7B"]
        
        Checkpoints["Model Checkpoints"] --> MiniGPTv2CP["MiniGPT-v2 Checkpoint"]
        Checkpoints --> MiniGPT4Llama2CP["MiniGPT-4 (Llama2) Checkpoint"]
        Checkpoints --> MiniGPT4VicunaCP["MiniGPT-4 (Vicuna) Checkpoint"]
    end
    
    MiniGPTv2Config -->|"llama_model path"| Llama2
    MiniGPT4Llama2 -->|"llama_model path"| Llama2
    MiniGPT4Vicuna -->|"llama_model path"| Vicuna13B
    MiniGPT4Vicuna -->|"llama_model path"| Vicuna7B
    
    MiniGPTv2Eval -->|"checkpoint path"| MiniGPTv2CP
    MiniGPT4Llama2Eval -->|"checkpoint path"| MiniGPT4Llama2CP
    MiniGPT4VicunaEval -->|"checkpoint path"| MiniGPT4VicunaCP
```

### 3.1 Download Pretrained LLM Weights

Download the appropriate LLM weights based on which model you want to use:

| Model | Source |
|-------|--------|
| Llama 2 Chat 7B | [Hugging Face](https://huggingface.co/meta-llama/Llama-2-7b-chat-hf/tree/main) |
| Vicuna V0 13B | [Hugging Face](https://huggingface.co/Vision-CAIR/vicuna/tree/main) |
| Vicuna V0 7B | [Hugging Face](https://huggingface.co/Vision-CAIR/vicuna-7b/tree/main) |

After downloading, update the path to the LLM weights in the corresponding model configuration file:

- For MiniGPT-v2: Update `llama_model` path in [minigpt4/configs/models/minigpt_v2.yaml:15](). 
- For MiniGPT-4 (Llama2): Update the path in [minigpt4/configs/models/minigpt4_llama2.yaml:15]().
- For MiniGPT-4 (Vicuna): Update the path in [minigpt4/configs/models/minigpt4_vicuna0.yaml:18]().

Sources: [README.md:88-107]()

### 3.2 Download Model Checkpoints

Download the appropriate model checkpoint:

#### MiniGPT-v2 Checkpoints

| Version | Download Link |
|---------|---------------|
| After Stage-2 | [Google Drive](https://drive.google.com/file/d/1Vi_E7ZtZXRAQcyz4f8E6LtLh2UXABCmu/view?usp=sharing) |
| After Stage-3 | [Google Drive](https://drive.google.com/file/d/1HkoUUrjzFGn33cSiUkI-KcT-zysCynAz/view?usp=sharing) |
| Online Demo | [Google Drive](https://drive.google.com/file/d/1aVbfW7nkCSYx99_vCRyP1sOlQiWVSnAl/view?usp=sharing) |

#### MiniGPT-4 Checkpoints

| Version | Download Link |
|---------|---------------|
| Vicuna 13B | [Google Drive](https://drive.google.com/file/d/1a4zLvaiDBr-36pasffmgpvH5P7CKmpze/view?usp=share_link) |
| Vicuna 7B | [Google Drive](https://drive.google.com/file/d/1RY9jV0dyqLX-o38LrumkKRh6Jtaop58R/view?usp=sharing) |
| LLaMA-2 Chat 7B | [Google Drive](https://drive.google.com/file/d/11nAPjEok8eAGGEG1N2vXo3kBLCg0WgUk/view?usp=sharing) |

After downloading, set the path to the checkpoint in the evaluation configuration file:

- For MiniGPT-v2: Update path in [eval_configs/minigptv2_eval.yaml:10]().
- For MiniGPT-4 (Vicuna): Update path in [eval_configs/minigpt4_eval.yaml:10]().
- For MiniGPT-4 (Llama2): Update path in [eval_configs/minigpt4_llama2_eval.yaml:10]().

Sources: [README.md:109-130]()

## 4. Launching the Demo

### Runtime System Architecture

```mermaid
flowchart TD
    subgraph "userInterface"
        Image["Input Image"] --> GradioUI["Gradio UI (demo.py/demo_v2.py)"]
        UserPrompt["User Text Prompt"] --> GradioUI
    end
    
    subgraph "modelPipeline"
        VisionEncoder["EVA-ViT Vision Encoder"] --> Connector["Connector"]
        Connector --> LLM["Language Model (Vicuna/Llama2)"]
        
        subgraph "connectorTypes"
            QFormer["Q-Former (MiniGPT-4)"]
            DirectProj["Direct Projection (MiniGPT-v2)"]
        end
    end
    
    subgraph "memoryOptions"
        LowRes["8-bit mode (low_resource=True)"]
        HighRes["16-bit mode (low_resource=False)"]
    end
    
    GradioUI -->|"Image"| VisionEncoder
    GradioUI -->|"Text"| LLM
    LLM --> GradioUI
    
    Connector -.->|"implements"| QFormer
    Connector -.->|"implements"| DirectProj
    
    LowRes -->|"configures"| LLM
    HighRes -->|"configures"| LLM
```

### 4.1 Running MiniGPT-v2 Demo

To launch the MiniGPT-v2 demo:

```bash
python demo_v2.py --cfg-path eval_configs/minigptv2_eval.yaml --gpu-id 0
```

Sources: [README.md:136-138]()

### 4.2 Running MiniGPT-4 Demo

For MiniGPT-4 with Vicuna:

```bash
python demo.py --cfg-path eval_configs/minigpt4_eval.yaml --gpu-id 0
```

For MiniGPT-4 with Llama2:

```bash
python demo.py --cfg-path eval_configs/minigpt4_llama2_eval.yaml --gpu-id 0
```

Sources: [README.md:140-150]()

### 4.3 Memory Optimization

By default, models load in 8-bit precision to save GPU memory, with beam search width of 1.

Memory requirements:
- 13B LLM models: ~23GB VRAM
- 7B LLM models: ~11.5GB VRAM

For better performance on more powerful GPUs, you can run in 16-bit precision by setting `low_resource` to `False` in the relevant evaluation config file:

- MiniGPT-v2: [eval_configs/minigptv2_eval.yaml:6]()
- MiniGPT-4 (Llama2): [eval_configs/minigpt4_llama2_eval.yaml:6]()
- MiniGPT-4 (Vicuna): [eval_configs/minigpt4_eval.yaml:6]()

Sources: [README.md:153-160]()

## 5. Troubleshooting Common Issues

| Issue | Solution |
|-------|----------|
| CUDA Out of Memory | Ensure `low_resource` is set to `True` in config file |
| Module Not Found | Verify all dependencies are installed correctly |
| Model Loading Errors | Check paths to LLM weights and checkpoints in config files |

Google Colab option: MiniGPT-4 can also be run on Google Colab using [this notebook](https://colab.research.google.com/drive/1OK4kYsZphwt5DXchKkzMBjYF6jnkqh4R?usp=sharing).

Sources: [README.md:162-164]()

---

# Page: Model Architecture

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval_configs/minigptv2_eval.yaml](eval_configs/minigptv2_eval.yaml)
- [minigpt4/common/config.py](minigpt4/common/config.py)
- [minigpt4/configs/models/minigpt_v2.yaml](minigpt4/configs/models/minigpt_v2.yaml)
- [minigpt4/datasets/builders/image_text_pair_builder.py](minigpt4/datasets/builders/image_text_pair_builder.py)
- [minigpt4/models/__init__.py](minigpt4/models/__init__.py)
- [minigpt4/models/base_model.py](minigpt4/models/base_model.py)
- [minigpt4/models/minigpt4.py](minigpt4/models/minigpt4.py)
- [minigpt4/models/minigpt_base.py](minigpt4/models/minigpt_base.py)
- [minigpt4/models/minigpt_v2.py](minigpt4/models/minigpt_v2.py)

</details>



This document explains the high-level architecture of the MiniGPT-4 and MiniGPT-v2 models, focusing on how they integrate vision and language capabilities. For specific implementation details about each model variant, see [MiniGPT-4 Architecture](#2.1) and [MiniGPT-v2 Architecture](#2.2).

## High-Level Overview

MiniGPT-4 and MiniGPT-v2 are multimodal models that connect a vision encoder with a large language model (LLM) to enable image understanding and text generation. Both models share a similar foundation but differ in how they bridge the vision and language components.

```mermaid
flowchart TD
    subgraph "Model Architecture"
        VE["Vision Encoder
        (EVA-ViT)"]
        
        subgraph "Cross-Modal Bridge"
            QF["Q-Former
            (MiniGPT-4 only)"]
            DP["Direct Projection
            (MiniGPT-v2)"]
        end
        
        LLM["Language Model
        (Vicuna/LLaMA)"]
        
        VE --> QF
        VE --> DP
        QF --> LLM
        DP --> LLM
    end
```

Sources: [minigpt4/models/minigpt_base.py:14-391](minigpt4/models/minigpt_base.py:14-391), [minigpt4/models/minigpt4.py:14-196](minigpt4/models/minigpt4.py:14-196), [minigpt4/models/minigpt_v2.py:14-140](minigpt4/models/minigpt_v2.py:14-140)

## Base Architecture

Both models extend the `MiniGPTBase` class, which provides the common foundation for initialization, image encoding, and text generation.

```mermaid
classDiagram
    class BaseModel {
        +init_vision_encoder()
        +init_llm()
        +load_checkpoint()
        +device
        +maybe_autocast()
    }
    class MiniGPTBase {
        +get_context_emb()
        +prompt_wrap()
        +preparing_embedding()
        +encode_img()*
        +generate()
        +forward()
    }
    class MiniGPT4 {
        +Qformer
        +query_tokens
        +llama_proj
        +encode_img()
    }
    class MiniGPTv2 {
        +llama_proj
        +encode_img()
    }
    
    BaseModel <|-- MiniGPTBase
    MiniGPTBase <|-- MiniGPT4
    MiniGPTBase <|-- MiniGPTv2
```

The `MiniGPTBase` class handles the initialization of both the vision encoder and language model, providing methods for:

1. Processing image inputs through the vision encoder
2. Managing context between images and text prompts
3. Generating text responses
4. Forward pass during training

Sources: [minigpt4/models/base_model.py:30-244](minigpt4/models/base_model.py:30-244), [minigpt4/models/minigpt_base.py:14-391](minigpt4/models/minigpt_base.py:14-391)

## Vision Encoder

Both models use the EVA-ViT (EVA-CLIP Giant) visual encoder to process images:

```mermaid
flowchart LR
    Image["Image Input
    (224x224 or 448x448)"] --> VE["EVA-ViT
    Vision Encoder"]
    VE --> LN["LayerNorm
    (visual_encoder.num_features)"]
    LN --> PE["Processed
    Image Embeddings"]
```

Key characteristics of the vision encoder:
- EVA-CLIP Giant (EVA-ViT) architecture
- Frozen during training (by default)
- Input image sizes: 224x224 (MiniGPT-4) or 448x448 (MiniGPT-v2)
- Output embedding dimension: `visual_encoder.num_features`

The vision encoder and layer normalization are typically frozen during training to preserve the pre-trained visual understanding capabilities.

Sources: [minigpt4/models/base_model.py:142-169](minigpt4/models/base_model.py:142-169)

## Cross-Modal Bridging Mechanisms

### MiniGPT-4: Q-Former Approach

MiniGPT-4 uses a Q-Former architecture to bridge the vision and language models:

```mermaid
flowchart TD
    IE["Image Embeddings
    (visual_encoder output)"] --> Attn["Image Attention Mask"]
    
    QT["Query Tokens
    (32 learnable tokens)"] --> QF["Q-Former
    (BERT-based)"]
    
    IE --> QF
    Attn --> QF
    
    QF --> QO["Q-Former Output
    (last_hidden_state)"]
    
    QO --> Proj["Linear Projection
    (llama_proj)"]
    
    Proj --> LE["Language Model
    Input Embeddings"]
```

The Q-Former uses:
- A fixed number of learnable query tokens (default: 32)
- Cross-attention to extract relevant features from the image embeddings
- BERT-based architecture with cross-attention layers
- Linear projection to map to the LLM's hidden dimension

Sources: [minigpt4/models/minigpt4.py:25-146](minigpt4/models/minigpt4.py:25-146)

### MiniGPT-v2: Direct Projection Approach

MiniGPT-v2 simplifies the architecture by removing the Q-Former and using a direct projection approach:

```mermaid
flowchart LR
    IE["Image Embeddings
    (visual_encoder output)"] --> RS1["Reshape
    (remove CLS token)"]
    
    RS1 --> RS2["Reshape
    (to token groups)"]
    
    RS2 --> Proj["Linear Projection
    (llama_proj)"]
    
    Proj --> LE["Language Model
    Input Embeddings"]
```

The direct projection approach:
- Removes the CLS token from image embeddings (first token)
- Reshapes the remaining embeddings to group every 4 patches (4x dimension increase)
- Directly projects these grouped embeddings to the language model's hidden dimension

Sources: [minigpt4/models/minigpt_v2.py:25-89](minigpt4/models/minigpt_v2.py:25-89)

## End-to-End Processing Flow

The following diagram illustrates the end-to-end processing flow from input to output:

```mermaid
flowchart TD
    subgraph "Inputs"
        IMG["Image Input"] 
        TXT["Text Prompt"]
    end
    
    subgraph "MiniGPTBase"
        IMG --> VE["encode_img()"]
        VE --> IMGF["Image Features"]
        
        TXT --> TP["prompt_wrap()"]
        
        IMGF --> GCE["get_context_emb()"]
        TP --> GCE
        
        GCE --> COMB["Combined Embeddings"]
    end
    
    subgraph "Generation"
        COMB --> GEN["generate()"]
        GEN --> OUT["Text Output"]
    end
```

During inference:
1. The image is processed through `encode_img()` which uses the vision encoder and applies model-specific processing (Q-Former or direct projection)
2. The text prompt is processed and combined with image embeddings
3. The combined embeddings are passed to the language model for generation
4. The language model generates the text output

Sources: [minigpt4/models/minigpt_base.py:317-391](minigpt4/models/minigpt_base.py:317-391)

## Configuration Management

The model architecture is configured through YAML configuration files:

```mermaid
flowchart LR
    CONFIG["YAML Configuration"] --> REG["Registry System"]
    REG --> MODEL["Model Creation"]
    
    subgraph "Config Files"
        MC["minigpt_v2.yaml"]
        EC["minigptv2_eval.yaml"]
    end
    
    subgraph "Registry"
        RM["register_model()"]
    end
    
    MC --> REG
    EC --> REG
```

Key configuration parameters include:
- Vision encoder settings (model type, image size, precision)
- LLM settings (model path, max text length)
- Training settings (LoRA parameters, freezing strategy)
- Prompt templates and special tokens

The registry system allows dynamic loading of model implementations based on the specified architecture name in the configuration.

Sources: [minigpt4/configs/models/minigpt_v2.yaml:1-32](minigpt4/configs/models/minigpt_v2.yaml:1-32), [eval_configs/minigptv2_eval.yaml:1-25](eval_configs/minigptv2_eval.yaml:1-25), [minigpt4/common/config.py:16-496](minigpt4/common/config.py:16-496)

## Implementation Details

The following table summarizes the key implementation details of both models:

| Component | MiniGPT-4 | MiniGPT-v2 |
|-----------|-----------|------------|
| Vision Encoder | EVA-ViT | EVA-ViT |
| Image Size | 224x224 | 448x448 |
| Cross-Modal Bridge | Q-Former (32 tokens) | Direct Projection |
| Language Model | Vicuna/LLaMA | LLaMA2 |
| Max Text Length | 32 tokens | 300 tokens |
| Training Method | Full model / LoRA | LoRA (r=64, alpha=16) |

Both models support:
- Low-resource mode (8-bit quantization)
- Frozen vision encoder
- Customizable prompt templates
- Multi-image inputs (image sequences)
- Conversation-based generation

Sources: [minigpt4/models/minigpt4.py:25-187](minigpt4/models/minigpt4.py:25-187), [minigpt4/models/minigpt_v2.py:25-131](minigpt4/models/minigpt_v2.py:25-131)

## Checkpoint Loading

The models support loading pre-trained checkpoints:

```python
# Load model checkpoint
ckpt_path = cfg.get("ckpt", "")
if ckpt_path:
    ckpt = torch.load(ckpt_path, map_location="cpu")
    model.load_state_dict(ckpt['model'], strict=False)
```

This allows for initializing the model with pre-trained weights from different training stages:
- Stage 1: Pre-training on large-scale image-text datasets
- Stage 2: Fine-tuning on high-quality instruction datasets

Sources: [minigpt4/models/minigpt4.py:189-194](minigpt4/models/minigpt4.py:189-194), [minigpt4/models/minigpt_v2.py:133-137](minigpt4/models/minigpt_v2.py:133-137), [minigpt4/models/base_model.py:40-67](minigpt4/models/base_model.py:40-67)

---

# Page: MiniGPT-4 Architecture

# MiniGPT-4 Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval_configs/minigpt4_eval.yaml](eval_configs/minigpt4_eval.yaml)
- [eval_configs/minigpt4_llama2_eval.yaml](eval_configs/minigpt4_llama2_eval.yaml)
- [eval_configs/minigptv2_eval.yaml](eval_configs/minigptv2_eval.yaml)
- [minigpt4/common/config.py](minigpt4/common/config.py)
- [minigpt4/configs/models/minigpt4_llama2.yaml](minigpt4/configs/models/minigpt4_llama2.yaml)
- [minigpt4/configs/models/minigpt4_vicuna0.yaml](minigpt4/configs/models/minigpt4_vicuna0.yaml)
- [minigpt4/configs/models/minigpt_v2.yaml](minigpt4/configs/models/minigpt_v2.yaml)
- [minigpt4/datasets/builders/image_text_pair_builder.py](minigpt4/datasets/builders/image_text_pair_builder.py)
- [minigpt4/models/base_model.py](minigpt4/models/base_model.py)
- [minigpt4/models/minigpt_base.py](minigpt4/models/minigpt_base.py)

</details>



This document details the architecture of MiniGPT-4, a vision-language model that connects a powerful visual encoder with a large language model. For information about MiniGPT-v2, which uses a different architecture with direct projection instead of Q-Former, see [MiniGPT-v2 Architecture](#2.2).

## 1. Architecture Overview

MiniGPT-4 is a multimodal model that bridges computer vision and language capabilities, enabling tasks such as image-based conversations, visual question answering, and image description generation. The architecture consists of three main components:

1. **Vision Encoder**: An EVA-ViT (Vision Transformer) that extracts features from images
2. **Q-Former Bridge**: A Query Transformer that connects the visual features to the language model
3. **Large Language Model**: Either Vicuna or Llama2 that generates text based on the visual context

```mermaid
flowchart LR
    subgraph Input
        Image["Image Input"]
        Prompt["Text Prompt"]
    end

    subgraph MiniGPT4Architecture["MiniGPT-4 Architecture"]
        VisionEncoder["EVA-ViT Vision Encoder"]
        LN["LayerNorm"]
        QFormer["Q-Former (32 Query Tokens)"]
        LinearProj["Linear Projection Layer"]
        LLM["Large Language Model 
        (Vicuna/Llama2)"]
    end

    Output["Generated Text Output"]

    Image --> VisionEncoder
    VisionEncoder --> LN
    LN --> QFormer
    QFormer --> LinearProj
    LinearProj --> LLM
    Prompt --> LLM
    LLM --> Output
```

Sources: [minigpt4/models/base_model.py:142-169](), [minigpt4/configs/models/minigpt4_vicuna0.yaml:1-33]()

## 2. Model Implementation 

MiniGPT-4 is implemented through a hierarchical class structure with two main abstract classes that provide the foundation for the model:

```mermaid
classDiagram
    class BaseModel {
        +device
        +load_checkpoint()
        +init_vision_encoder()
        +init_llm()
        +maybe_autocast()
    }
    
    class MiniGPTBase {
        +visual_encoder
        +ln_vision
        +llama_model
        +llama_tokenizer
        +get_context_emb()
        +prompt_wrap()
        +encode_img()
        +forward()
        +generate()
    }
    
    class MiniGPT4 {
        +Qformer
        +query_tokens
        +llama_proj
        +encode_img()
    }
    
    BaseModel <|-- MiniGPTBase
    MiniGPTBase <|-- MiniGPT4
```

The `BaseModel` class provides core functionality such as checkpoint loading and component initialization, while `MiniGPTBase` implements shared functionality between MiniGPT-4 and MiniGPT-v2. The `MiniGPT4` class implements the specific architecture for MiniGPT-4.

Sources: [minigpt4/models/base_model.py:30-228](), [minigpt4/models/minigpt_base.py:14-410]()

## 3. Vision Encoder Component

MiniGPT-4 uses EVA-ViT (Extended Visual Attention Vision Transformer) as its visual backbone. It processes input images into feature representations that can be further processed by the Q-Former.

### Key Details:
- **Model Type**: EVA-CLIP-g (giant variant)
- **Default Image Size**: 224px (can be changed in configuration)
- **Precision**: fp16 by default for efficiency
- **Freezing**: The vision encoder is typically frozen during training for stability

The vision encoder is initialized in the `init_vision_encoder` method of the `BaseModel` class:

```python
@classmethod
def init_vision_encoder(
    cls, model_name, img_size, drop_path_rate, use_grad_checkpoint, precision, freeze
):
    # Creates the EVA-ViT model and layer normalization
    visual_encoder = create_eva_vit_g(
        img_size, drop_path_rate, use_grad_checkpoint, precision
    )
    ln_vision = LayerNorm(visual_encoder.num_features)
    
    # Optionally freeze the vision encoder
    if freeze:
        for name, param in visual_encoder.named_parameters():
            param.requires_grad = False
        # ... (similar for ln_vision)
    
    return visual_encoder, ln_vision
```

Sources: [minigpt4/models/base_model.py:142-169]()

## 4. Q-Former Bridge Component

A distinctive feature of MiniGPT-4 is its use of a Q-Former (Query Transformer) as a bridge between the vision encoder and language model. This component was first introduced in BLIP-2 and serves to align visual features with the language model's representation space.

### Key Details:
- **Query Tokens**: Uses 32 learnable query tokens by default
- **Function**: Transforms high-dimensional visual features into a suitable format for the language model
- **Freezing**: Can be frozen during certain training stages

The Q-Former is a key architectural feature that differentiates MiniGPT-4 from MiniGPT-v2, which uses direct projection instead.

```mermaid
flowchart LR
    subgraph VisionFeatures["Vision Feature Processing"]
        ViT["EVA-ViT 
        (Dim=1408)"]
        LN["LayerNorm"]
    end
    
    subgraph QFormerBridge["Q-Former Bridge"]
        QueryTokens["32 Learnable 
        Query Tokens"]
        QFormerAttn["Q-Former
        Cross-Attention"]
        QFormerOutput["Q-Former Output
        (32 tokens)"]
    end
    
    subgraph ProjectionLayer
        LinearProj["Linear Projection
        to LLM Dimension"]
    end
    
    ViT --> LN
    LN --> QFormerAttn
    QueryTokens --> QFormerAttn
    QFormerAttn --> QFormerOutput
    QFormerOutput --> LinearProj
    LinearProj --> LLM["LLM Input
    Embedding Space"]
```

Sources: [minigpt4/configs/models/minigpt4_vicuna0.yaml:12-13]()

## 5. Language Model Integration

MiniGPT-4 uses either Vicuna (based on LLaMA) or Llama2 as its language model component:

### Key Details:
- **Models Supported**: 
  - Vicuna 0/7B/13B (for original MiniGPT-4)
  - Llama2-chat-7B (for newer versions)
- **Low-Resource Option**: 8-bit quantization for improved memory efficiency
- **LoRA Support**: Low-Rank Adaptation for efficient fine-tuning

The LLM is initialized in the `init_llm` method of the `BaseModel` class:

```python
def init_llm(cls, llama_model_path, low_resource=False, low_res_device=0, lora_r=0,
             lora_target_modules=["q_proj","v_proj"], **lora_kargs):
    # Initialize tokenizer
    llama_tokenizer = LlamaTokenizer.from_pretrained(llama_model_path, use_fast=False)
    llama_tokenizer.pad_token = "$$"
    
    # Load model with potential 8-bit quantization
    if low_resource:
        llama_model = LlamaForCausalLM.from_pretrained(
            llama_model_path,
            torch_dtype=torch.float16,
            load_in_8bit=True,
            device_map={'': low_res_device}
        )
    else:
        llama_model = LlamaForCausalLM.from_pretrained(
            llama_model_path,
            torch_dtype=torch.float16,
        )
    
    # Add LoRA if specified
    if lora_r > 0:
        llama_model = prepare_model_for_int8_training(llama_model)
        loraconfig = LoraConfig(
            r=lora_r,
            bias="none",
            task_type="CAUSAL_LM",
            target_modules=lora_target_modules,
            **lora_kargs
        )
        llama_model = get_peft_model(llama_model, loraconfig)
    else:
        # Freeze model if not using LoRA
        for name, param in llama_model.named_parameters():
            param.requires_grad = False
            
    return llama_model, llama_tokenizer
```

Sources: [minigpt4/models/base_model.py:171-207]()

## 6. Data Flow and Inference Process

Understanding how data flows through MiniGPT-4 during inference is essential. Here's the typical flow of data through the architecture:

```mermaid
sequenceDiagram
    participant Image as Image Input
    participant Text as Text Prompt
    participant VE as Vision Encoder
    participant QF as Q-Former
    participant LP as Linear Projection
    participant LLM as Large Language Model
    participant Output as Text Output
    
    Image->>VE: Image features extraction
    VE->>QF: Visual features (1408 dim)
    
    QF->>LP: 32 Query token outputs
    LP->>LLM: LLM-dimension embeddings
    
    Text->>LLM: Tokenized prompt
    
    LLM->>LLM: Generate text based on<br>visual and text context
    LLM->>Output: Generated response
```

The key method for generation in MiniGPT-4 is the `generate` method in the `MiniGPTBase` class, which handles:
1. Image encoding through `encode_img`
2. Context embedding creation through `get_context_emb`
3. Text generation through the LLM

Sources: [minigpt4/models/minigpt_base.py:317-391]()

## 7. Configuration System

MiniGPT-4 uses a YAML-based configuration system for model specification. The key configuration files include:

### Model Configuration

The model configuration specifies architecture details such as:
- Vision encoder settings (image size, precision, freezing)
- Q-Former settings (number of query tokens, freezing)
- LLM path and settings

```yaml
# Example configuration for MiniGPT-4 with Vicuna
model:
  arch: minigpt4
  image_size: 224
  drop_path_rate: 0
  use_grad_checkpoint: False
  vit_precision: "fp16"
  freeze_vit: True
  freeze_qformer: True
  num_query_token: 32
  prompt: ""
  llama_model: "[path to vicuna model]"
```

### Evaluation Configuration

For evaluation, a separate configuration is used:

```yaml
model:
  arch: minigpt4
  model_type: pretrain_vicuna0
  max_txt_len: 160
  end_sym: "###"
  low_resource: True
  prompt_template: '###Human: {} ###Assistant: '
  ckpt: '[path to checkpoint]'
```

Sources: [minigpt4/configs/models/minigpt4_vicuna0.yaml:1-33](), [eval_configs/minigpt4_eval.yaml:1-23](), [eval_configs/minigpt4_llama2_eval.yaml:1-23]()

## 8. Comparison with MiniGPT-v2

The primary architectural difference between MiniGPT-4 and MiniGPT-v2 is the visual-language connection:

| Feature | MiniGPT-4 | MiniGPT-v2 |
|---------|-----------|------------|
| Vision-Language Bridge | Q-Former | Direct projection |
| Image Size | 224px | 448px |
| Visual Grounding | Limited | Advanced |
| LLM Integration | Vicuna/Llama2 | Llama2 |
| LoRA Parameters | Optional | r=64, alpha=16 |

MiniGPT-4 uses the Q-Former as an intermediate bridge between vision and language, while MiniGPT-v2 employs a direct projection approach that simplifies the architecture.

Sources: [minigpt4/configs/models/minigpt4_vicuna0.yaml:1-33](), [minigpt4/configs/models/minigpt_v2.yaml:1-32]()

---

# Page: MiniGPT-v2 Architecture

# MiniGPT-v2 Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval_configs/minigptv2_eval.yaml](eval_configs/minigptv2_eval.yaml)
- [minigpt4/common/config.py](minigpt4/common/config.py)
- [minigpt4/configs/models/minigpt_v2.yaml](minigpt4/configs/models/minigpt_v2.yaml)
- [minigpt4/datasets/builders/image_text_pair_builder.py](minigpt4/datasets/builders/image_text_pair_builder.py)
- [minigpt4/models/base_model.py](minigpt4/models/base_model.py)
- [minigpt4/models/minigpt_base.py](minigpt4/models/minigpt_base.py)

</details>



## Purpose and Scope

This document details the architecture of MiniGPT-v2, an advanced multimodal model that connects vision and language. We focus on the model's core components, how they interact, and the improvements over its predecessor. For information about the original MiniGPT-4 architecture, see [MiniGPT-4 Architecture](#2.1).

## Architecture Overview

MiniGPT-v2 simplifies and improves upon MiniGPT-4's design by replacing the Q-Former intermediate component with a direct projection mechanism, enabling more efficient visual-language alignment and enhanced visual grounding capabilities.

### High-Level Architecture

```mermaid
graph TD
    subgraph "Input"
        Image["Input Image"]
        Text["Input Text/Prompt"]
    end
    
    subgraph "Vision Encoder"
        EVA["EVA-ViT"]
        LN["LayerNorm"]
    end
    
    subgraph "Connector"
        DirectProj["Direct Projection Layer"]
    end
    
    subgraph "Language Model"
        LLM["Llama2 LLM"]
        LoRA["LoRA Adaptation"]
    end
    
    subgraph "Output"
        GenText["Generated Text"]
        VG["Visual Grounding"]
    end
    
    Image --> EVA
    EVA --> LN
    LN --> DirectProj
    DirectProj --> LLM
    Text --> LLM
    LLM --> GenText
    LLM --> VG
    LoRA --> LLM
```

Sources: [minigpt4/models/base_model.py:140-169](), [minigpt4/configs/models/minigpt_v2.yaml:1-32]()

## Class Hierarchy

MiniGPT-v2 inherits from the `MiniGPTBase` class, which provides common functionality for both MiniGPT-4 and MiniGPT-v2 variants:

```mermaid
classDiagram
    BaseModel <|-- MiniGPTBase
    MiniGPTBase <|-- MiniGPT4
    MiniGPTBase <|-- MiniGPTv2
    
    class BaseModel {
        +init_vision_encoder()
        +init_llm()
        +load_checkpoint()
        +device
        +maybe_autocast()
    }
    
    class MiniGPTBase {
        +embed_tokens()
        +get_context_emb()
        +prompt_wrap()
        +forward()
        +generate()
    }
    
    class MiniGPT4 {
        +Q-Former
        +projection
        +encode_img()
    }
    
    class MiniGPTv2 {
        +direct_projection
        +visual_grounding
        +encode_img()
    }
```

Sources: [minigpt4/models/minigpt_base.py:14-40](), [minigpt4/models/base_model.py:30-35]()

## Key Components

### Vision Encoder (EVA-ViT)

MiniGPT-v2 uses the EVA-ViT model as its visual encoder. The encoder:

1. Processes input images at a resolution of 448×448 pixels
2. Extracts rich feature representations from images
3. Outputs feature maps that are processed by a LayerNorm

Configuration parameters:

| Parameter | Default Value | Description |
|-----------|--------------|------------|
| image_size | 448 | Input resolution for images |
| drop_path_rate | 0 | Regularization technique parameter |
| use_grad_checkpoint | False | Memory optimization flag |
| vit_precision | "fp16" | Precision used for the vision encoder |
| freeze_vit | True | Whether to freeze the vision encoder during training |

Sources: [minigpt4/configs/models/minigpt_v2.yaml:4-9](), [minigpt4/models/base_model.py:142-169]()

### Direct Projection Mechanism

Unlike MiniGPT-4 which uses a Q-Former, MiniGPT-v2 employs a direct projection approach:

```mermaid
graph LR
    subgraph "MiniGPT-4"
        EVA4["EVA-ViT"] --> LN4["LayerNorm"]
        LN4 --> QFormer["Q-Former"]
        QFormer --> Proj4["Projection Layer"]
        Proj4 --> LLM4["LLM Input"]
    end
    
    subgraph "MiniGPT-v2"
        EVA2["EVA-ViT"] --> LN2["LayerNorm"]
        LN2 --> DirectProj["Direct Projection"]
        DirectProj --> LLM2["LLM Input"]
    end
```

Benefits of direct projection:
- Simplifies the architecture
- Reduces computational overhead
- Maintains or improves performance
- Enables better visual grounding capabilities

Sources: [minigpt4/models/minigpt_base.py:68-81]()

### Large Language Model (LLM)

MiniGPT-v2 uses Llama2 as its language model:

- Default configuration uses Llama2-7B-chat
- Employs LoRA (Low-Rank Adaptation) for efficient fine-tuning
- 16-bit precision for memory efficiency

LoRA configuration:

| Parameter | Value | Description |
|-----------|-------|------------|
| lora_r | 64 | Rank of the low-rank matrices |
| lora_alpha | 16 | Scaling factor for the low-rank updates |
| lora_target_modules | ["q_proj", "v_proj"] | Which modules to apply LoRA to |

Sources: [minigpt4/configs/models/minigpt_v2.yaml:14-16](), [minigpt4/models/base_model.py:171-207]()

## Processing Pipeline

### Embedding Generation

The process of generating embeddings from input images and text:

```mermaid
flowchart TD
    subgraph "Image Processing"
        img["Image Input"] --> vis_proc["Visual Processor"]
        vis_proc --> eva["EVA-ViT"]
        eva --> ln["LayerNorm"]
        ln --> proj["Direct Projection"]
        proj --> img_emb["Image Embeddings"]
    end
    
    subgraph "Text Processing"
        txt["Text Input"] --> tok["Tokenizer"]
        tok --> emb["Token Embeddings"]
    end
    
    subgraph "Combined Processing"
        img_emb --> ctx_emb["Context Embeddings"]
        emb --> ctx_emb
        ctx_emb --> gen["Generation"]
    end
```

Sources: [minigpt4/models/minigpt_base.py:68-81](), [minigpt4/models/minigpt_base.py:211-271]()

### Forward Pass

During the forward pass:

1. The model processes images through the vision encoder and direct projection
2. Text input is tokenized and embedded
3. Visual and text embeddings are combined into a unified context
4. The concatenated embeddings are passed to the LLM
5. The model computes a loss based on target tokens

Sources: [minigpt4/models/minigpt_base.py:273-308]()

### Generation Process

During inference:

1. Images are encoded using the vision encoder and projection layer
2. Images are combined with the text prompt
3. The LLM generates output text based on the combined embeddings

```mermaid
sequenceDiagram
    participant I as Image
    participant T as Text
    participant VE as Vision Encoder
    participant P as Projection
    participant L as LLM
    participant O as Output

    I->>VE: Process image
    VE->>P: Extract features
    T->>L: Tokenize prompt
    P->>L: Project visual features
    L->>L: Process combined embeddings
    L->>O: Generate text response
```

Sources: [minigpt4/models/minigpt_base.py:317-391]()

## Configuration

MiniGPT-v2's configuration is specified in YAML files:

### Model Configuration

```yaml
model:
  arch: minigpt_v2
  image_size: 448
  drop_path_rate: 0
  use_grad_checkpoint: False
  vit_precision: "fp16"
  freeze_vit: True
  prompt: ""
  llama_model: "path/to/llama2-chat-7b"
  lora_r: 64
  lora_alpha: 16
```

### Evaluation Configuration

```yaml
model:
  arch: minigpt_v2
  model_type: pretrain
  max_txt_len: 500
  end_sym: "</s>"
  low_resource: True
  prompt_template: '[INST] {} [/INST]'
  lora_r: 64
  lora_alpha: 16
```

Sources: [minigpt4/configs/models/minigpt_v2.yaml:1-17](), [eval_configs/minigptv2_eval.yaml:1-24]()

## Visual Grounding Capabilities

MiniGPT-v2 incorporates advanced visual grounding features:

- Better understanding of spatial relationships in images
- More accurate identification of objects and their attributes
- Improved ability to reference specific elements in an image
- Enhanced context retention across multi-turn conversations

These capabilities are built upon the direct projection approach, which provides a more effective alignment between visual features and language tokens.

Sources: [minigpt4/models/minigpt_base.py:317-391]()

## Model Initialization

The model is initialized with the following steps:

1. Initialize the vision encoder (EVA-ViT)
2. Initialize the language model (Llama2)
3. Apply LoRA adaptation if specified
4. Set up the direct projection mechanism
5. Configure tokenizer and processing parameters

```python
# Simplified initialization process
visual_encoder, ln_vision = init_vision_encoder(
    vit_model="eva_clip_g", 
    img_size=448, 
    freeze_vit=True
)

llama_model, llama_tokenizer = init_llm(
    llama_model_path="path/to/llama2-chat-7b",
    lora_r=64,
    lora_alpha=16
)
```

Sources: [minigpt4/models/minigpt_base.py:38-59](), [minigpt4/models/base_model.py:140-207]()

## Integration with Training Pipeline

MiniGPT-v2 integrates with the training pipeline through:

1. Registration in the model registry with the "minigpt_v2" key
2. Configuration through YAML files
3. Implementation of standard methods for training and inference
4. Support for various datasets via the dataset builder system

Sources: [minigpt4/common/config.py:58-82](), [minigpt4/datasets/builders/image_text_pair_builder.py:505-535]()

## Conclusion

MiniGPT-v2 represents a significant advancement over MiniGPT-4 by simplifying the architecture through direct projection while enhancing visual grounding capabilities. The model maintains compatibility with the overall training and evaluation pipeline of the repository, allowing for consistent experimentation and deployment.

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [MiniGPT4_Train.md](MiniGPT4_Train.md)
- [README.md](README.md)
- [train.py](train.py)
- [train_configs/minigpt4_llama2_stage1_pretrain.yaml](train_configs/minigpt4_llama2_stage1_pretrain.yaml)
- [train_configs/minigpt4_llama2_stage2_finetune.yaml](train_configs/minigpt4_llama2_stage2_finetune.yaml)
- [train_configs/minigpt4_stage1_pretrain.yaml](train_configs/minigpt4_stage1_pretrain.yaml)
- [train_configs/minigpt4_stage2_finetune.yaml](train_configs/minigpt4_stage2_finetune.yaml)
- [train_configs/minigptv2_finetune.yaml](train_configs/minigptv2_finetune.yaml)

</details>



The MiniGPT-4 training pipeline provides a structured framework for training vision-language models using a two-stage approach. This document explains the architecture, components, and workflow of the training process for both MiniGPT-4 and MiniGPT-v2 models. For information about the model architecture itself, see [Model Architecture](#2).

## Training Pipeline Architecture

The training pipeline consists of several interconnected components that handle different aspects of the training process. These components work together to initialize the model, prepare datasets, configure training parameters, and execute the training loop.

```mermaid
flowchart TD
    subgraph "Training Entry Point"
        train["train.py
        - Parse arguments
        - Initialize distributed training
        - Set up seeds and logging"]
    end

    subgraph "Configuration System"
        cfg["Config
        - Model configuration
        - Dataset configuration
        - Training parameters"]
        yaml["YAML Config Files
        - Stage 1: Pretrain
        - Stage 2: Finetune"]
    end

    subgraph "Task Initialization"
        task["Task Setup
        - build_datasets()
        - build_model()
        - get_optim_params()"]
    end

    subgraph "Model Construction"
        model["Model Initialization
        - Vision encoder
        - Q-Former (MiniGPT-4)
        - Projection (MiniGPT-v2)
        - LLM (Vicuna/Llama2)"]
    end

    subgraph "Dataset Preparation"
        datasets["Dataset Building
        - Pretraining datasets
        - Finetuning datasets"]
        processor["Data Processors
        - vis_processor
        - text_processor"]
    end

    subgraph "Training Loop"
        runner["Runner
        - train()
        - train_epoch()
        - eval_epoch()
        - save_checkpoint()"]
        optim["Optimization
        - Optimizer setup
        - LR scheduler
        - Gradient checkpointing"]
    end

    train --> cfg
    yaml --> cfg
    cfg --> task
    task --> model
    task --> datasets
    datasets --> processor
    model --> runner
    datasets --> runner
    cfg --> runner
    runner --> optim
```

Sources: [train.py:1-105](), [minigpt4/common/config.py]()

## Two-Stage Training Approach

Both MiniGPT-4 and MiniGPT-v2 utilize a multi-stage training approach to effectively align vision and language capabilities.

```mermaid
flowchart TD
    subgraph "Stage 1: Pretraining"
        s1_data["Large-scale Datasets
        - LAION (115:1 ratio)
        - CC-SBU (14:1 ratio)"]
        s1_goal["Goals
        - Align visual features
        - Connect vision encoder to LLM
        - Enable basic understanding"]
        s1_params["Parameters
        - Image size: 224x224
        - Higher learning rate
        - 4 epochs"]
    end

    subgraph "Stage 2: Finetuning"
        s2_data["High-quality Datasets
        - CC-SBU-Align (MiniGPT-4)
        - Conversation data (MiniGPT-v2)
        - Visual grounding data (MiniGPT-v2)"]
        s2_goal["Goals
        - Improve conversation ability
        - Enhance instruction following
        - Develop visual reasoning"]
        s2_params["Parameters
        - Lower learning rate
        - Conversational format
        - Specific prompt templates"]
    end

    s1_data --> s1_goal
    s1_params --> s1_goal
    s1_goal --> checkpoint["Pretrained Checkpoint"]
    checkpoint --> s2_goal
    s2_data --> s2_goal
    s2_params --> s2_goal
    s2_goal --> final["Final Model"]
```

Sources: [MiniGPT4_Train.md:1-42](), [train_configs/minigpt4_stage1_pretrain.yaml:1-58](), [train_configs/minigpt4_stage2_finetune.yaml:1-52]()

### Stage 1: Pretraining

In the first stage, the model is trained on large-scale image-text pairs to establish a fundamental alignment between the vision encoder and language model:

- **Purpose**: Align visual features with the language model to enable the LLM to understand visual inputs
- **Datasets**: Uses LAION and CC-SBU datasets in specific sampling ratios (115:1 and 14:1 respectively)
- **Configuration**: Uses higher learning rates (1e-4 initial, 8e-5 minimum)
- **Image Size**: Smaller image size (224×224) during this stage
- **Process**: The vision encoder extracts features that are then projected into the language model's embedding space

#### Configuration Parameters for Stage 1

| Parameter | Value | Description |
|-----------|-------|-------------|
| Batch size | 64 | Batch size for training |
| Initial learning rate | 1e-4 | Starting learning rate |
| Minimum learning rate | 8e-5 | Ending learning rate after decay |
| Warmup steps | 5000 | Steps for learning rate warmup |
| Max epochs | 4 | Number of training epochs |
| Image size | 224 | Size of input images |
| LR scheduler | linear_warmup_cosine_lr | Learning rate schedule |

Sources: [train_configs/minigpt4_stage1_pretrain.yaml:1-58](), [train_configs/minigpt4_llama2_stage1_pretrain.yaml:1-58]()

### Stage 2: Finetuning

The second stage uses higher-quality data in a conversational format to improve the model's ability to generate coherent, helpful responses:

- **Purpose**: Refine the model's ability to follow instructions and generate user-friendly, coherent responses about images
- **Datasets**: Uses a curated high-quality dataset with conversational format
- **MiniGPT-4 Approach**: Uses a specific prompt template and alignment data
- **MiniGPT-v2 Approach**: Uses a more diverse set of finetuning data including visual grounding tasks
- **Process**: Takes the pretrained checkpoint from Stage 1 and further aligns it with instruction-following and conversational capabilities

#### Configuration Parameters for Stage 2 (MiniGPT-4)

| Parameter | Value | Description |
|-----------|-------|-------------|
| Batch size | 12 | Batch size for finetuning |
| Initial learning rate | 3e-5 | Starting learning rate (lower than Stage 1) |
| Minimum learning rate | 1e-5 | Ending learning rate after decay |
| Warmup steps | 200 | Steps for learning rate warmup |
| Max epochs | 5 | Number of training epochs |
| Image size | 224 | Size of input images |
| Max text length | 160 | Maximum text length for processing |
| Prompt template | `'###Human: {} ###Assistant: '` (Vicuna) | Template for conversation formatting |
| Prompt template | `'[INST] {} [/INST] '` (Llama2) | Template for conversation formatting |

Sources: [train_configs/minigpt4_stage2_finetune.yaml:1-52](), [train_configs/minigpt4_llama2_stage2_finetune.yaml:1-52]()

#### Configuration Parameters for MiniGPT-v2 Finetuning

MiniGPT-v2 uses a more sophisticated multi-task approach with various datasets for different capabilities:

| Dataset Type | Sample Ratio | Purpose |
|--------------|--------------|---------|
| multitask_conversation | 50 | General conversation ability |
| llava_conversation | 30 | Image-based conversation |
| unnatural_instruction | 10 | Instruction following |
| refvg | 40 | Visual grounding |
| refcoco/refcocop/refcocog | 25 each | Referring expression comprehension |
| invrefcoco/invrefcocop/invrefcocog | 10 each | Inverse referring expression |
| coco_caption | 10 | Image captioning |
| textcaps_caption | 30 | Text-in-image captioning |
| coco_vqa | 15 | Visual question answering |
| ok_vqa | 8 | Knowledge-based VQA |
| aok_vqa | 12 | A-OK VQA |
| gqa | 50 | Compositional question answering |
| ocrvqa | 30 | OCR-based VQA |

Sources: [train_configs/minigptv2_finetune.yaml:1-294]()

## Training Process Workflow

The actual training process follows a specific workflow that ties together all the components:

```mermaid
sequenceDiagram
    participant User
    participant train.py
    participant Config
    participant Task
    participant Model
    participant Datasets
    participant Runner
    participant Optimizer

    User->>train.py: Execute with config path
    train.py->>Config: Load and parse config
    train.py->>train.py: Set up distributed training
    train.py->>train.py: Set up seeds and logging
    train.py->>Task: Set up task
    Task->>Datasets: build_datasets()
    Task->>Model: build_model()
    train.py->>Runner: Initialize runner
    Runner->>Optimizer: Set up optimizer and LR scheduler
    loop For each epoch
        Runner->>Runner: train_epoch()
        loop For each batch
            Runner->>Datasets: Get batch data
            Runner->>Model: Forward pass
            Runner->>Runner: Compute loss
            Runner->>Optimizer: Backward pass and update
        end
        Runner->>Runner: Evaluate if needed
        Runner->>Runner: Save checkpoint
    end
    Runner->>User: Return trained model
```

Sources: [train.py:72-100]()

## Configuration System

The training pipeline uses a comprehensive YAML-based configuration system to specify all aspects of the training process:

- **Model Configuration**: Architecture type, checkpoint paths, model-specific parameters
- **Dataset Configuration**: Dataset types, batch sizes, processors, sampling ratios
- **Training Parameters**: Learning rates, epochs, optimization settings, distributed training setup

### Example Configuration Structure

```
model:
  arch: [model architecture]
  model_type: [model type]
  [model-specific parameters]

datasets:
  [dataset_name]:
    batch_size: [batch size]
    vis_processor:
      train:
        name: [vision processor name]
        image_size: [image size]
    text_processor:
      train:
        name: [text processor name]
    sample_ratio: [sampling ratio]
  [additional datasets]

run:
  task: [task name]
  lr_sched: [learning rate scheduler]
  init_lr: [initial learning rate]
  min_lr: [minimum learning rate]
  warmup_lr: [warmup learning rate]
  weight_decay: [weight decay value]
  max_epoch: [maximum epochs]
  [additional training parameters]
```

Sources: [train_configs/minigpt4_stage1_pretrain.yaml:1-58](), [train_configs/minigpt4_stage2_finetune.yaml:1-52](), [train_configs/minigptv2_finetune.yaml:1-294]()

## Training Script Usage

The training process is initiated using the `train.py` script with a specific configuration file:

```bash
torchrun --nproc-per-node NUM_GPU train.py --cfg-path [configuration file path]
```

The script handles:
- Parsing of configuration and arguments
- Setting up distributed training environment
- Initializing random seeds
- Loading and constructing the model
- Building datasets
- Setting up the training runner
- Launching the training process

Sources: [train.py:1-105](), [MiniGPT4_Train.md:12-18](), [MiniGPT4_Train.md:37-39]()

## Runner and Optimization

The runner is responsible for executing the training loop and handles:

- Epoch-based training iterations
- Gradient computation and optimization steps
- Learning rate scheduling
- Checkpoint saving and loading
- Evaluation when specified
- Logging and metrics tracking

The optimization process utilizes:
- Cosine learning rate scheduling with linear warmup
- Gradient checkpointing for memory efficiency (in MiniGPT-v2)
- Weight decay for regularization
- Mixed precision training (AMP) for efficiency

Sources: [train_configs/minigpt4_stage1_pretrain.yaml:29-58](), [train_configs/minigpt4_stage2_finetune.yaml:23-52](), [train_configs/minigptv2_finetune.yaml:265-294]()

## Practical Training Examples

### MiniGPT-4 Stage 1 Training

```bash
# Run on 4 GPUs for MiniGPT-4 Stage 1
torchrun --nproc-per-node 4 train.py --cfg-path train_configs/minigpt4_stage1_pretrain.yaml
```

### MiniGPT-4 Stage 2 Finetuning

```bash
# Run on 1 GPU for MiniGPT-4 Stage 2
torchrun --nproc-per-node 1 train.py --cfg-path train_configs/minigpt4_stage2_finetune.yaml
```

### MiniGPT-v2 Finetuning

```bash
# Run MiniGPT-v2 finetuning
torchrun --nproc-per-node NUM_GPU train.py --cfg-path train_configs/minigptv2_finetune.yaml
```

Sources: [MiniGPT4_Train.md:12-18](), [MiniGPT4_Train.md:37-39]()

## Key Differences Between MiniGPT-4 and MiniGPT-v2 Training

| Aspect | MiniGPT-4 | MiniGPT-v2 |
|--------|-----------|------------|
| Training Stages | Two-stage (pretrain + finetune) | Three-stage approach |
| Vision-Language Connection | Q-Former for feature alignment | Direct projection approach |
| Finetuning Data | Single-task conversation data | Multi-task data (detection, VQA, etc.) |
| Visual Capabilities | Basic visual understanding | Advanced visual grounding |
| Image Size | 224px in training | 448px in training |
| LoRA Usage | Not used in original model | Uses LoRA for efficient finetuning |
| End Symbol | "###" for Vicuna, "</s>" for Llama2 | "</s>" token |

Sources: [train_configs/minigpt4_stage2_finetune.yaml:1-52](), [train_configs/minigptv2_finetune.yaml:1-294](), [README.md:114-116]()

---

# Page: Pretraining (Stage 1)

# Pretraining (Stage 1)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [minigpt4/datasets/datasets/coco_caption.py](minigpt4/datasets/datasets/coco_caption.py)
- [minigpt4/datasets/datasets/llava_dataset.py](minigpt4/datasets/datasets/llava_dataset.py)
- [minigpt4/datasets/datasets/vqa_datasets.py](minigpt4/datasets/datasets/vqa_datasets.py)
- [train.py](train.py)
- [train_configs/minigpt4_llama2_stage1_pretrain.yaml](train_configs/minigpt4_llama2_stage1_pretrain.yaml)
- [train_configs/minigpt4_llama2_stage2_finetune.yaml](train_configs/minigpt4_llama2_stage2_finetune.yaml)
- [train_configs/minigpt4_stage1_pretrain.yaml](train_configs/minigpt4_stage1_pretrain.yaml)
- [train_configs/minigpt4_stage2_finetune.yaml](train_configs/minigpt4_stage2_finetune.yaml)

</details>



## Purpose and Overview

This document details the first stage of training in the MiniGPT-4 and MiniGPT-v2 systems, known as the pretraining stage. The pretraining phase focuses on aligning visual features from the vision encoder with the large language model (LLM) using large-scale image-text paired datasets. This stage is essential for establishing the foundation of vision-language capabilities before more refined instruction tuning occurs in the fine-tuning stage. For information about the subsequent fine-tuning phase, see [Fine-tuning (Stage 2)](#3.2).

## Pretraining Architecture and Flow

The pretraining stage employs a specific configuration that focuses on teaching the model to associate visual features with corresponding textual descriptions. During this phase, only the projection layers between the vision encoder and the language model are trained, while both the vision encoder and LLM weights remain frozen.

```mermaid
flowchart TD
    subgraph "Pretraining Pipeline"
        Config["Configuration
        minigpt4_stage1_pretrain.yaml"]
        
        subgraph "Datasets"
            LAION["LAION Dataset
            (115:14 sampling ratio)"]
            CC_SBU["CC-SBU Dataset
            (14:115 sampling ratio)"]
        end
        
        subgraph "Model Components"
            VisionEncoder["Vision Encoder (EVA-ViT)
            (Frozen)"]
            ProjectionLayer["Projection Layer
            (Trainable)"]
            LLM["Language Model
            (Vicuna/Llama2)
            (Frozen)"]
        end
        
        Train["train.py
        task: image_text_pretrain"]
        
        DataLoader["Batch Processing
        batch_size: 64"]
        
        Optimizer["Optimizer
        lr_sched: linear_warmup_cosine_lr
        init_lr: 1e-4"]
        
        Checkpoint["Checkpoint
        output_dir: minigpt4_stage1_pretrain"]
    end
    
    Config --> Train
    LAION --> DataLoader
    CC_SBU --> DataLoader
    DataLoader --> Train
    Train --> VisionEncoder
    VisionEncoder --> ProjectionLayer
    ProjectionLayer --> LLM
    Train --> Optimizer
    Optimizer --> ProjectionLayer
    Train --> Checkpoint
```

Sources: [train_configs/minigpt4_stage1_pretrain.yaml:1-58](), [train_configs/minigpt4_llama2_stage1_pretrain.yaml:1-58](), [train.py:72-100]()

## Pretraining Configuration

The pretraining phase is configured through YAML files that specify the model architecture, datasets, and training hyperparameters. Two main configuration files exist for different language model variants:

| Config File | Language Model | Architecture |
|-------------|---------------|-------------|
| minigpt4_stage1_pretrain.yaml | Vicuna 0 | minigpt4 with Q-Former |
| minigpt4_llama2_stage1_pretrain.yaml | Llama 2 | minigpt4 with Q-Former |

The configuration specifies:
- **Model**: Architecture (`minigpt4`) and type (`pretrain_vicuna0` or `pretrain_llama2`)
- **Datasets**: LAION and CC-SBU with specific batch sizes and processors
- **Training parameters**: Learning rate, epochs, optimization strategy

```mermaid
flowchart TD
    subgraph "Configuration Structure"
        ConfigFile["Pretraining Config File"]
        
        subgraph "Model Section"
            ModelArch["arch: minigpt4"]
            ModelType["model_type: pretrain_vicuna0/llama2"]
        end
        
        subgraph "Datasets Section"
            DSConfig["datasets:"]
            LAION["laion: 
            - batch_size: 64
            - sample_ratio: 115"]
            CCSBU["cc_sbu:
            - batch_size: 64
            - sample_ratio: 14"]
            VisProcessor["vis_processor: blip2_image_train"]
            TextProcessor["text_processor: blip_caption"]
        end
        
        subgraph "Run Section"
            TaskConfig["task: image_text_pretrain"]
            LRConfig["lr_sched: linear_warmup_cosine_lr
            init_lr: 1e-4
            min_lr: 8e-5"]
            TrainingParams["max_epoch: 4
            iters_per_epoch: 5000
            warmup_steps: 5000"]
            OutputConfig["output_dir: output/minigpt4_stage1_pretrain"]
            WandBConfig["wandb_log: True
            job_name: minigpt4_pretrain"]
        end
    end
    
    ConfigFile --> ModelArch
    ConfigFile --> ModelType
    ConfigFile --> DSConfig
    DSConfig --> LAION
    DSConfig --> CCSBU
    LAION --> VisProcessor
    LAION --> TextProcessor
    CCSBU --> VisProcessor
    CCSBU --> TextProcessor
    ConfigFile --> TaskConfig
    ConfigFile --> LRConfig
    ConfigFile --> TrainingParams
    ConfigFile --> OutputConfig
    ConfigFile --> WandBConfig
```

Sources: [train_configs/minigpt4_stage1_pretrain.yaml:1-58](), [train_configs/minigpt4_llama2_stage1_pretrain.yaml:1-58]()

## Pretraining Datasets

The pretraining stage uses two large-scale image-text paired datasets with specific sampling ratios to balance data distribution:

### LAION Dataset
- A large-scale dataset with millions of image-text pairs scraped from the web
- Sample ratio: 115 (indicating higher weight in training)
- Used for building general vision-language understanding

### CC-SBU Dataset
- Conceptual Captions and SBU Captions dataset with cleaner, more descriptive captions
- Sample ratio: 14 (lower weight than LAION)
- Provides higher quality image-caption pairs

Both datasets are processed using:
- Visual processor: `blip2_image_train` that resizes images to 224×224 pixels
- Text processor: `blip_caption` for caption normalization

The sampling ratios (115:14) indicate that for every ~8 LAION examples, 1 CC-SBU example is used, giving more weight to the larger, more diverse LAION dataset.

Sources: [train_configs/minigpt4_stage1_pretrain.yaml:6-26](), [train_configs/minigpt4_llama2_stage1_pretrain.yaml:6-26]()

## Training Workflow

The pretraining workflow follows a structured process:

```mermaid
sequenceDiagram
    participant TR as "train.py"
    participant CFG as "Configuration"
    participant TSK as "Task Builder"
    participant DS as "Dataset Builder"
    participant MDL as "Model Builder"
    participant RUN as "Runner"
    participant OPT as "Optimizer"
    participant LOG as "WandB Logger"
    
    TR->>CFG: Parse configuration
    TR->>TR: Setup seeds and distributed mode
    TR->>TSK: setup_task(cfg)
    TSK->>DS: build_datasets(cfg)
    TSK->>MDL: build_model(cfg)
    TR->>LOG: Initialize WandB logging
    TR->>RUN: Initialize Runner
    RUN->>OPT: Setup optimizer and scheduler
    
    loop For each epoch
        loop For each iteration
            RUN->>DS: Get batch of data
            RUN->>MDL: Forward pass
            RUN->>OPT: Compute loss
            RUN->>OPT: Backward pass and update weights
            RUN->>LOG: Log metrics to WandB
        end
        RUN->>RUN: Save checkpoint
    end
```

The key components of the training workflow are:

1. **Task Initialization**: The image-text pretraining task is initialized via the registry system
2. **Dataset Building**: LAION and CC-SBU datasets are loaded with appropriate sampling
3. **Model Building**: MiniGPT-4 architecture is initialized with frozen vision encoder and LLM
4. **Training Loop**: 
   - 4 epochs with 5000 iterations per epoch
   - Linear warmup followed by cosine decay learning rate schedule
   - Starting learning rate: 1e-4
   - Minimum learning rate: 8e-5
   - Warmup steps: 5000

Sources: [train.py:72-100](), [train_configs/minigpt4_stage1_pretrain.yaml:29-58](), [train_configs/minigpt4_llama2_stage1_pretrain.yaml:29-58]()

## Optimization Strategy

The pretraining phase employs a specific optimization strategy:

- **Scheduler**: Linear warmup followed by cosine decay (`linear_warmup_cosine_lr`)
- **Learning Rates**:
  - Initial: 1e-4
  - Minimum: 8e-5
  - Warmup: 1e-6
- **Weight Decay**: 0.05
- **Mixed Precision Training**: Enabled (`amp: True`)
- **Distributed Training**: Enabled with environment-based initialization

This careful optimization approach ensures stable training of the projection layers while keeping the large pretrained components (vision encoder and LLM) frozen.

Sources: [train_configs/minigpt4_stage1_pretrain.yaml:29-58](), [train_configs/minigpt4_llama2_stage1_pretrain.yaml:29-58]()

## Running Pretraining

To execute the pretraining stage, the system uses the main `train.py` script with the appropriate configuration:

```
python train.py --cfg-path train_configs/minigpt4_stage1_pretrain.yaml
```

For the Llama 2 variant:
```
python train.py --cfg-path train_configs/minigpt4_llama2_stage1_pretrain.yaml
```

The training progress is logged to Weights & Biases with the job name `minigpt4_pretrain` or `minigpt4_llama2_pretrain`, allowing for monitoring of loss values and learning rates throughout the training process.

Checkpoints are saved to the specified output directory (`output/minigpt4_stage1_pretrain`), which can then be used for:
1. Evaluation of the pretrained model
2. Starting point for Stage 2 fine-tuning
3. Direct inference for basic image-text tasks

Sources: [train.py:36-49](), [train_configs/minigpt4_stage1_pretrain.yaml:43-58](), [train_configs/minigpt4_llama2_stage1_pretrain.yaml:43-58]()

---

# Page: Fine-tuning (Stage 2)

# Fine-tuning (Stage 2)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [train.py](train.py)
- [train_configs/minigpt4_llama2_stage1_pretrain.yaml](train_configs/minigpt4_llama2_stage1_pretrain.yaml)
- [train_configs/minigpt4_llama2_stage2_finetune.yaml](train_configs/minigpt4_llama2_stage2_finetune.yaml)
- [train_configs/minigpt4_stage1_pretrain.yaml](train_configs/minigpt4_stage1_pretrain.yaml)
- [train_configs/minigpt4_stage2_finetune.yaml](train_configs/minigpt4_stage2_finetune.yaml)
- [train_configs/minigptv2_finetune.yaml](train_configs/minigptv2_finetune.yaml)

</details>



## Introduction

This document details the Stage 2 fine-tuning process for MiniGPT-4 and MiniGPT-v2 models. After the initial pretraining phase (Stage 1) that aligns visual features with language representations using large datasets (see [Pretraining (Stage 1)](#3.1)), Stage 2 further refines the model on carefully curated, high-quality datasets to improve its instruction-following ability, visual grounding, and multimodal reasoning.

## Fine-tuning Process Overview

Stage 2 fine-tuning is the critical phase that transforms a base-aligned multimodal model into a capable vision-language assistant with enhanced reasoning, visual grounding, and instruction-following capabilities.

```mermaid
flowchart TB
    subgraph "Fine-tuning Process"
        direction TB
        PT["Pretrained Checkpoint
        (from Stage 1)"] --> FT["Fine-tuning
        (Stage 2)"]
        
        subgraph "Key Components"
            direction TB
            CFG["Configuration 
            (YAML files)"] --> |"configures"| FT
            DS["Task-specific Datasets"] --> |"used by"| FT
            Prompts["Instruction Templates"] --> |"formats"| FT
        end
        
        FT --> |"produces"| Final["Fine-tuned Model
        (Instruction-following
        Multimodal Assistant)"]
    end
```

Sources: [train_configs/minigpt4_stage2_finetune.yaml](), [train_configs/minigpt4_llama2_stage2_finetune.yaml](), [train_configs/minigptv2_finetune.yaml]()

## Fine-tuning Configurations

### MiniGPT-4 Fine-tuning

MiniGPT-4 fine-tuning uses a relatively simple configuration focused on the CC-SBU Align dataset with instruction templates for improved conversation capabilities.

```mermaid
flowchart TD
    subgraph "MiniGPT4_Finetune"
        direction TD
        Stage1["Pretrained Checkpoint"] --> |"loads"| Config["MiniGPT-4 Fine-tuning Configuration"]
        Config --> |"configures"| Model["minigpt4 Architecture"]
        Config --> |"sets"| Params["Training Parameters:
        - lr: 3e-5 → 1e-5
        - epochs: 5
        - iters_per_epoch: 200"]
        
        Config --> |"uses"| Dataset["cc_sbu_align Dataset
        batch_size: 12"]
        
        Config --> |"applies"| Prompt["Prompt Template:
        - Vicuna: '###Human: {} ###Assistant: '
        - Llama2: '[INST] {} [/INST] '"]
        
        Dataset --> |"processes with"| ImgProc["Image Processor:
        blip2_image_train (224px)"]
        Dataset --> |"processes with"| TxtProc["Text Processor:
        blip_caption"]
    end
```

Sources: [train_configs/minigpt4_stage2_finetune.yaml](), [train_configs/minigpt4_llama2_stage2_finetune.yaml]()

The MiniGPT-4 fine-tuning configuration has two variants depending on the base language model:

1. **Vicuna-based**:
   - Uses model_type: `pretrain_vicuna0`
   - End symbol: `###`
   - Prompt template: `###Human: {} ###Assistant: `

2. **Llama2-based**:
   - Uses model_type: `pretrain_llama2`
   - End symbol: `</s>`
   - Prompt template: `[INST] {} [/INST] `

Both variants share the same training configuration, working with the `cc_sbu_align` dataset and using a cosine learning rate scheduler with warm-up.

Sources: [train_configs/minigpt4_stage2_finetune.yaml](), [train_configs/minigpt4_llama2_stage2_finetune.yaml]()

### MiniGPT-v2 Fine-tuning

MiniGPT-v2 employs a more sophisticated fine-tuning approach with a diverse mix of datasets to enhance various capabilities.

```mermaid
flowchart TD
    subgraph "MiniGPTv2_Finetune"
        direction TD
        Checkpoint["Pretrained Checkpoint"] --> Config["MiniGPTv2 Fine-tuning Configuration"]
        Config --> Model["minigpt_v2 Architecture"]
        Config --> Params["Training Parameters:
        - lr: 1e-5 → 1e-6
        - epochs: 50
        - iters_per_epoch: 1000"]
        
        Config --> LoRA["LoRA Adaptation:
        - lora_r: 64
        - lora_alpha: 16"]
        
        Config --> DatasetMix["Multi-dataset Mix"]
        
        DatasetMix --> ConvDS["Conversation Datasets"]
        DatasetMix --> VQADS["VQA Datasets"]
        DatasetMix --> RefDS["Referring Expression Datasets"]
        DatasetMix --> CaptionDS["Caption Datasets"]
        
        ImgProc["Image Processor:
        blip2_image_train (448px)"] --> |"used by all datasets"| DatasetMix
        TxtProc["Text Processor:
        blip_caption"] --> |"used by all datasets"| DatasetMix
    end
```

Sources: [train_configs/minigptv2_finetune.yaml]()

MiniGPT-v2 fine-tuning introduces several advancements:

1. **Larger image size**: Uses 448px images (compared to 224px in MiniGPT-4)
2. **Longer context**: Supports 1024 token length (compared to 160 in MiniGPT-4)
3. **LoRA fine-tuning**: Employs parameter-efficient fine-tuning with r=64, alpha=16
4. **Multi-dataset mix**: Uses a diverse set of datasets with different sampling ratios
5. **Chat template support**: Uses modern chat template formatting

Sources: [train_configs/minigptv2_finetune.yaml]()

## Dataset Composition

MiniGPT-v2 fine-tuning uses a sophisticated mix of datasets with carefully calibrated sampling ratios to balance different capabilities:

```mermaid
graph TD
    subgraph "MiniGPTv2_Dataset_Mix"
        direction TD
        AllDS["All Datasets"] --> Conversation["Conversation Datasets"]
        AllDS --> Grounding["Visual Grounding"]
        AllDS --> VQA["Visual Question Answering"]
        AllDS --> Caption["Captioning"]
        
        Conversation --> |"sample_ratio: 50"| Multi["multitask_conversation"]
        Conversation --> |"sample_ratio: 30"| Llava["llava_conversation"]
        Conversation --> |"sample_ratio: 20"| Detail["llava_detail"]
        Conversation --> |"sample_ratio: 80"| Reason["llava_reason"]
        Conversation --> |"sample_ratio: 10"| Unnatural["unnatural_instruction"]
        
        Grounding --> |"sample_ratio: 40"| Refvg["refvg"]
        Grounding --> |"sample_ratio: 80"| FlickrGC["flickr_grounded_caption"]
        Grounding --> |"sample_ratio: 80"| FlickrC2P["flickr_CaptionToPhrase"]
        Grounding --> |"sample_ratio: 80"| FlickrO2P["flickr_ObjectToPhrase"]
        Grounding --> |"sample_ratio: 25"| RefCOCO["refcoco"]
        Grounding --> |"sample_ratio: 25"| RefCOCOP["refcocop"]
        Grounding --> |"sample_ratio: 25"| RefCOCOG["refcocog"]
        Grounding --> |"sample_ratio: 10*3"| InvRefCOCO["invrefcoco/p/g"]
        
        VQA --> |"sample_ratio: 15"| COCOVQA["coco_vqa"]
        VQA --> |"sample_ratio: 8"| OKVQA["ok_vqa"]
        VQA --> |"sample_ratio: 12"| AOKVQA["aok_vqa"]
        VQA --> |"sample_ratio: 50"| GQA["gqa"]
        VQA --> |"sample_ratio: 30"| OCRVQA["ocrvqa"]
        
        Caption --> |"sample_ratio: 10"| COCO["coco_caption"]
        Caption --> |"sample_ratio: 30"| TextCaps["textcaps_caption"]
    end
```

Sources: [train_configs/minigptv2_finetune.yaml]()

This carefully balanced dataset mix ensures the model develops strong capabilities across:
- Conversational ability (through conversation datasets)
- Visual reasoning (through VQA datasets)
- Visual grounding (through referring expression datasets)
- Captioning and description (through caption datasets)

## Training Pipeline Integration

The fine-tuning process integrates with the training pipeline through the `train.py` script, which handles configuration loading, model initialization, dataset building, and training execution.

```mermaid
flowchart TD
    subgraph "Fine-tuning_Pipeline"
        direction TD
        CFG["Configuration YAML"] --> |"loads"| Train["train.py"]
        
        Train --> |"builds"| Task["Task 
        (image_text_pretrain)"]
        
        Task --> |"builds"| Model["Model 
        (MiniGPT-4/v2)"]
        Task --> |"builds"| Datasets["Datasets
        (per config)"]
        
        Train --> |"initializes"| Runner["RunnerBase"]
        
        Model --> Runner
        Datasets --> Runner
        Task --> Runner
        
        Runner --> |"executes"| Training["Training Loop"]
        
        Training --> |"produces"| Checkpoint["Fine-tuned Checkpoint"]
    end
```

Sources: [train.py]()

## Key Differences Between Stage 1 and Stage 2

The following table highlights the main differences between pretraining (Stage 1) and fine-tuning (Stage 2):

| Aspect | Pretraining (Stage 1) | Fine-tuning (Stage 2) |
|--------|----------------------|----------------------|
| **Purpose** | Align visual features with language model | Enhance instruction-following and reasoning |
| **Datasets** | Large-scale image-text pairs (LAION, CC-SBU) | Curated high-quality datasets (conversations, VQA, etc.) |
| **Image Size** | 224px | 224px (MiniGPT-4), 448px (MiniGPT-v2) |
| **Learning Rate** | 1e-4 | 3e-5 (MiniGPT-4), 1e-5 (MiniGPT-v2) |
| **Prompt Format** | Raw captions | Instruction templates with specific formats |
| **Training Scale** | 4 epochs, 5000 iters/epoch | 5 epochs, 200 iters/epoch (MiniGPT-4), 50 epochs, 1000 iters/epoch (MiniGPT-v2) |
| **Focus** | Feature alignment | Task performance and instruction following |

Sources: [train_configs/minigpt4_stage1_pretrain.yaml](), [train_configs/minigpt4_stage2_finetune.yaml](), [train_configs/minigptv2_finetune.yaml]()

## Running Fine-tuning

To run Stage 2 fine-tuning, use the `train.py` script with the appropriate configuration file:

For MiniGPT-4 with Vicuna:
```
python train.py --cfg-path train_configs/minigpt4_stage2_finetune.yaml
```

For MiniGPT-4 with Llama2:
```
python train.py --cfg-path train_configs/minigpt4_llama2_stage2_finetune.yaml
```

For MiniGPT-v2:
```
python train.py --cfg-path train_configs/minigptv2_finetune.yaml
```

Before running, ensure the configuration files are updated with correct paths for:
- Pretrained checkpoint from Stage 1 (`model.ckpt`)
- LLM model path (for MiniGPT-v2)
- Output directory (`run.output_dir`)
- Dataset paths (environment variables or direct paths)

Sources: [train.py](), [train_configs/minigpt4_stage2_finetune.yaml](), [train_configs/minigpt4_llama2_stage2_finetune.yaml](), [train_configs/minigptv2_finetune.yaml]()

---

# Page: Dataset Management

# Dataset Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dataset/README_MINIGPTv2_FINETUNE.md](dataset/README_MINIGPTv2_FINETUNE.md)
- [minigpt4/configs/datasets/coco_bbox/invrefcocop.yaml](minigpt4/configs/datasets/coco_bbox/invrefcocop.yaml)
- [minigpt4/configs/datasets/coco_bbox/refcoco.yaml](minigpt4/configs/datasets/coco_bbox/refcoco.yaml)
- [minigpt4/configs/datasets/coco_bbox/refcocog.yaml](minigpt4/configs/datasets/coco_bbox/refcocog.yaml)
- [minigpt4/configs/datasets/coco_bbox/refcocop.yaml](minigpt4/configs/datasets/coco_bbox/refcocop.yaml)
- [minigpt4/configs/datasets/flickr/caption_to_phrase.yaml](minigpt4/configs/datasets/flickr/caption_to_phrase.yaml)
- [minigpt4/configs/datasets/flickr/default.yaml](minigpt4/configs/datasets/flickr/default.yaml)
- [minigpt4/configs/datasets/multitask_conversation/default.yaml](minigpt4/configs/datasets/multitask_conversation/default.yaml)
- [minigpt4/configs/datasets/nlp/unnatural_instruction.yaml](minigpt4/configs/datasets/nlp/unnatural_instruction.yaml)
- [minigpt4/configs/datasets/ocrvqa/ocrvqa.yaml](minigpt4/configs/datasets/ocrvqa/ocrvqa.yaml)
- [minigpt4/configs/datasets/okvqa/defaults.yaml](minigpt4/configs/datasets/okvqa/defaults.yaml)
- [minigpt4/configs/datasets/textcaps/caption.yaml](minigpt4/configs/datasets/textcaps/caption.yaml)
- [minigpt4/configs/datasets/vg/ref.yaml](minigpt4/configs/datasets/vg/ref.yaml)

</details>



The Dataset Management system in MiniGPT-4 handles the configuration, loading, preprocessing, and integration of diverse datasets used for training and evaluating MiniGPT-4 and MiniGPT-v2 models. This document explains how datasets are structured, configured, and utilized within the project framework.

For information about how datasets are used in training, see [Training Pipeline](#3).

## Dataset Management Architecture

The dataset management system follows a modular architecture that enables flexible configuration and seamless integration of various datasets.

```mermaid
flowchart TD
    subgraph ConfigFiles["Configuration Files"]
        YAML["YAML Config Files
        minigpt4/configs/datasets/*.yaml"]
        EnvVar["Environment Variable
        ${MINIGPTv2_DATASET}"]
    end
    
    subgraph BuilderClasses["Builder Classes"]
        BaseBuilder["BaseDatasetBuilder"]
        RefCOCOBuilder["RefCOCOBuilder"]
        VQABuilder["VQABuilder"]
        CaptionBuilder["CaptionBuilder"]
        LlavaBuilder["LlavaBuilder"]
    end
    
    subgraph RegistrySystem["Registry System"]
        registry_utils["registry_utils.py"]
        DatasetRegistry["DATASET_REGISTRY"]
    end
    
    subgraph Processors["Processor Classes"]
        VisProcessor["vis_processor"]
        TextProcessor["text_processor"]
    end
    
    YAML --> DatasetRegistry
    EnvVar --> YAML
    DatasetRegistry --> BaseBuilder
    BaseBuilder --> RefCOCOBuilder
    BaseBuilder --> VQABuilder
    BaseBuilder --> CaptionBuilder
    BaseBuilder --> LlavaBuilder
    
    RefCOCOBuilder --> VisProcessor
    RefCOCOBuilder --> TextProcessor
    VQABuilder --> VisProcessor
    VQABuilder --> TextProcessor
    CaptionBuilder --> VisProcessor
    CaptionBuilder --> TextProcessor
    LlavaBuilder --> VisProcessor
    LlavaBuilder --> TextProcessor
    
    VisProcessor --> ModelInput["Model Input Data"]
    TextProcessor --> ModelInput
```

Sources:
- `dataset/README_MINIGPTv2_FINETUNE.md`
- Various dataset configuration files in `minigpt4/configs/datasets/`

## Dataset Configuration System

Datasets are configured using YAML files located in the `minigpt4/configs/datasets/` directory. These files specify:

1. Dataset name and type
2. Paths to image directories and annotation files
3. Dataset-specific parameters

The environment variable `${MINIGPTv2_DATASET}` serves as the base directory for dataset storage.

Example configuration for a referring expression dataset:

```yaml
datasets:
  refcoco:
    data_type: images
    build_info:
      image_path: /path/to/coco/images
      ann_path: /path/to/refcoco_annotations
      dataset: refcoco
      splitBy: unc
```

Sources:
- `minigpt4/configs/datasets/coco_bbox/refcoco.yaml`
- `dataset/README_MINIGPTv2_FINETUNE.md`

## Supported Datasets

MiniGPT-4 supports a wide variety of datasets categorized by their purpose and structure:

| Category | Datasets | Purpose | Configuration Files |
|----------|----------|---------|---------------------|
| Image-Text | COCO Captions, Visual Genome | General vision-language understanding | `minigpt4/configs/datasets/coco/caption.yaml`, `minigpt4/configs/datasets/vg/ref.yaml` |
| Visual Question Answering | COCO VQA, OKVQA, AOK-VQA, OCR-VQA, GQA | Teaching the model to answer questions about images | `minigpt4/configs/datasets/coco/defaults_vqa.yaml`, `minigpt4/configs/datasets/okvqa/defaults.yaml`, etc. |
| Referring Expression | RefCOCO, RefCOCO+, RefCOCOg | Training visual grounding capabilities | `minigpt4/configs/datasets/coco_bbox/refcoco.yaml`, etc. |
| Conversation | Multi-task conversation, LLaVA | Training dialog capabilities | `minigpt4/configs/datasets/multitask_conversation/default.yaml`, `minigpt4/configs/datasets/llava/*.yaml` |
| Text-Only | Filtered unnatural instruction | Improving language capabilities | `minigpt4/configs/datasets/nlp/unnatural_instruction.yaml` |
| Specialized | TextCaps, Filtered Flickr-30k | Task-specific capabilities | `minigpt4/configs/datasets/textcaps/caption.yaml`, `minigpt4/configs/datasets/flickr/*.yaml` |

Sources:
- `dataset/README_MINIGPTv2_FINETUNE.md`

## Dataset Organization and Setup

The following diagram illustrates how datasets are organized and their role in different training stages:

```mermaid
flowchart TD
    subgraph DatasetTypes["Dataset Types"]
        ImageText["Image-Text Datasets"]
        VQA["VQA Datasets"]
        RefExp["Referring Expression"]
        Conversation["Conversation Datasets"]
        NLP["Text-only Datasets"]
    end
    
    subgraph TrainingStages["Training Stages"]
        Pretrain["Pretraining (Stage 1)"]
        Finetune["Finetuning (Stage 2)"]
    end
    
    subgraph Evaluation["Evaluation Tasks"]
        VQAEval["VQA Evaluation"]
        RefEval["Referring Expression Evaluation"]
        GenEval["Generation Quality"]
    end
    
    ImageText --> Pretrain
    ImageText --> Finetune
    VQA --> Finetune
    VQA --> VQAEval
    RefExp --> Finetune
    RefExp --> RefEval
    Conversation --> Finetune
    Conversation --> GenEval
    NLP --> Finetune
    
    Pretrain --> Finetune
```

Sources:
- `dataset/README_MINIGPTv2_FINETUNE.md`

### Setting Up Datasets

To properly set up datasets for MiniGPT-4/v2:

1. Set the environment variable `${MINIGPTv2_DATASET}` to your base dataset directory
2. Download the required datasets from their respective sources
3. Organize files according to the expected directory structure
4. Update configuration files with correct paths

For example, to set up COCO Captions:

```
${MINIGPTv2_DATASET}
├── coco
│   ├── images
├── coco_captions
│   └── annotations
│       ├── coco_karpathy_train.json
```

Sources:
- `dataset/README_MINIGPTv2_FINETUNE.md:26-47`

## Integration with Training Pipeline

Dataset management integrates with the training pipeline through a well-defined workflow:

```mermaid
flowchart TD
    subgraph ConfigSystem["Configuration System"]
        train_config["train_config.yaml"]
        dataset_config["dataset_config.yaml"]
    end
    
    subgraph RunnerSystem["Training Pipeline"]
        train_script["train.py"]
        RunnerClass["RunnerBase"]
        TaskClass["BaseTask"]
    end
    
    subgraph DatasetSystem["Dataset System"]
        DATASET_REGISTRY["DATASET_REGISTRY.get_builder()"]
        DatasetBuilder["dataset_builder.build_dataset()"]
        DataLoader["torch.utils.data.DataLoader"]
    end
    
    subgraph ModelSystem["Model System"]
        ModelClass["MiniGPTBase"]
        ModuleRegistry["MODULE_REGISTRY"]
    end
    
    train_config --> train_script
    dataset_config --> DATASET_REGISTRY
    train_script --> RunnerClass
    RunnerClass --> TaskClass
    
    train_script --> DATASET_REGISTRY
    DATASET_REGISTRY --> DatasetBuilder
    DatasetBuilder --> DataLoader
    
    train_script --> ModuleRegistry
    ModuleRegistry --> ModelClass
    
    DataLoader --> TaskClass
    ModelClass --> TaskClass
```

Sources:
- `dataset/README_MINIGPTv2_FINETUNE.md`

## Dataset Details by Category

### Image-Text Datasets

#### COCO Captions
Used for training the model to generate descriptive captions for images.

**Configuration File:** `minigpt4/configs/datasets/coco/caption.yaml`
**Directory Structure:**
```
${MINIGPTv2_DATASET}
├── coco
│   ├── images  # COCO 2014 images
├── coco_captions
│   └── annotations
│       ├── coco_karpathy_train.json
```

#### Visual Genome
Contains region descriptions and visual relationships.

**Configuration File:** `minigpt4/configs/datasets/vg/ref.yaml`
**Directory Structure:**
```
${MINIGPTv2_DATASET}
├── visual_genome
│   ├── VG_100K
│   ├── VG_100K_2
│   └── region_descriptions.json
│   └── image_data.json
```

Sources:
- `dataset/README_MINIGPTv2_FINETUNE.md:26-47`
- `dataset/README_MINIGPTv2_FINETUNE.md:69-84`

### Visual Question Answering Datasets

The project uses several VQA datasets, including:

- **COCO VQA**: Basic visual question answering
- **OKVQA**: Requires outside knowledge beyond the image
- **AOK-VQA**: Advanced version with more complex questions
- **OCR-VQA**: Focuses on text within images
- **GQA**: Requires compositional reasoning over scene graphs

Each dataset has its own configuration file in the `minigpt4/configs/datasets/` directory.

Sources:
- `dataset/README_MINIGPTv2_FINETUNE.md:53-65`
- `dataset/README_MINIGPTv2_FINETUNE.md:138-210`
- `minigpt4/configs/datasets/okvqa/defaults.yaml`
- `minigpt4/configs/datasets/ocrvqa/ocrvqa.yaml`

### Referring Expression Datasets

Three main datasets train the model to identify objects based on natural language expressions:

- **RefCOCO**: Standard referring expressions
- **RefCOCO+**: Expressions avoiding location descriptions
- **RefCOCOg**: Longer, more complex expressions

**Configurations:**
- `minigpt4/configs/datasets/coco_bbox/refcoco.yaml`
- `minigpt4/configs/datasets/coco_bbox/refcocop.yaml`
- `minigpt4/configs/datasets/coco_bbox/refcocog.yaml`

Sources:
- `dataset/README_MINIGPTv2_FINETUNE.md:103-132`
- `minigpt4/configs/datasets/coco_bbox/refcoco.yaml`
- `minigpt4/configs/datasets/coco_bbox/refcocop.yaml`
- `minigpt4/configs/datasets/coco_bbox/refcocog.yaml`

### Conversation Datasets

#### Multi-task Conversation
Training data for conversational abilities across multiple visual tasks.

**Configuration:** `minigpt4/configs/datasets/multitask_conversation/default.yaml`

#### LLaVA
Comprehensive multimodal conversation dataset split into three components:
- Complex reasoning
- Detailed descriptions
- Conversation

**Configurations:**
- `minigpt4/configs/datasets/llava/conversation.yaml`
- `minigpt4/configs/datasets/llava/detail.yaml`
- `minigpt4/configs/datasets/llava/reason.yaml`

Sources:
- `dataset/README_MINIGPTv2_FINETUNE.md:236-249`
- `dataset/README_MINIGPTv2_FINETUNE.md:268-285`
- `minigpt4/configs/datasets/multitask_conversation/default.yaml`

### Text-Only Datasets

#### Filtered Unnatural Instruction
Text-only dataset with very long sentences removed from the original Unnatural Instruction dataset.

**Configuration:** `minigpt4/configs/datasets/nlp/unnatural_instruction.yaml`

Sources:
- `dataset/README_MINIGPTv2_FINETUNE.md:253-265`
- `minigpt4/configs/datasets/nlp/unnatural_instruction.yaml`

### Specialized Datasets

#### TextCaps
Focuses on generating captions that include text found in images.

**Configuration:** `minigpt4/configs/datasets/textcaps/caption.yaml`

#### Filtered Flickr-30k
Contains grounded image captions with bounding box annotations.

**Configurations:**
- `minigpt4/configs/datasets/flickr/default.yaml`
- `minigpt4/configs/datasets/flickr/caption_to_phrase.yaml`
- `minigpt4/configs/datasets/flickr/object_to_phrase.yaml`

Sources:
- `dataset/README_MINIGPTv2_FINETUNE.md:88-100`
- `dataset/README_MINIGPTv2_FINETUNE.md:215-233`
- `minigpt4/configs/datasets/textcaps/caption.yaml`
- `minigpt4/configs/datasets/flickr/default.yaml`
- `minigpt4/configs/datasets/flickr/caption_to_phrase.yaml`

## Dataset Processing Flow

The dataset processing flow follows these general steps:

1. YAML configuration files define dataset parameters
2. The Dataset Registry identifies and instantiates the appropriate builder
3. Dataset builders load and process raw data
4. Vision and text processors transform inputs into model-compatible format
5. DataLoaders provide batched data to the training/evaluation pipeline

This modular approach allows for easy addition of new datasets and processing methods.

Sources:
- `dataset/README_MINIGPTv2_FINETUNE.md`

## Conclusion

The Dataset Management system in MiniGPT-4 provides a flexible framework for incorporating diverse datasets into training and evaluation pipelines. By properly configuring paths and parameters in the YAML files, users can leverage a wide range of vision-language datasets to train and evaluate MiniGPT-4 and MiniGPT-v2 models.

For information on how these datasets are used in training, see [Training Pipeline](#3), [Pretraining (Stage 1)](#3.1), and [Fine-tuning (Stage 2)](#3.2).

---

# Page: Training Datasets

# Training Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dataset/README_MINIGPTv2_FINETUNE.md](dataset/README_MINIGPTv2_FINETUNE.md)
- [dataset/download_cc_sbu.sh](dataset/download_cc_sbu.sh)
- [dataset/download_laion.sh](dataset/download_laion.sh)
- [minigpt4/configs/datasets/gqa/balanced_val.yaml](minigpt4/configs/datasets/gqa/balanced_val.yaml)
- [minigpt4/configs/datasets/llava/conversation.yaml](minigpt4/configs/datasets/llava/conversation.yaml)
- [minigpt4/configs/datasets/llava/detail.yaml](minigpt4/configs/datasets/llava/detail.yaml)
- [minigpt4/configs/datasets/llava/reason.yaml](minigpt4/configs/datasets/llava/reason.yaml)

</details>



This document details the datasets used for training MiniGPT-4 and MiniGPT-v2 models. It covers both pretraining (Stage 1) and fine-tuning (Stage 2) datasets, their organization, and configuration. For information about evaluation datasets, see [Evaluation Datasets](#4.2).

## 1. Dataset Overview

MiniGPT-4/v2 uses a two-stage training approach, with different datasets for each stage:

```mermaid
flowchart TD
    subgraph "Training Pipeline"
        direction TB
        Stage1["Stage 1: Pretraining
        (Vision-Language Alignment)"]
        Stage2["Stage 2: Fine-tuning
        (Task-specific Adaptation)"]
    end
    
    subgraph "Pretraining Datasets"
        LAION["LAION Dataset
        (Web-scale image-text pairs)"]
        CCSBU["CC-SBU Dataset
        (Web-scale image-text pairs)"]
    end
    
    subgraph "Fine-tuning Datasets"
        Visual["Visual Understanding
        - COCO Captions
        - TextCaps
        - Visual Genome"]
        
        QA["Question Answering
        - COCO VQA
        - OKVQA
        - AOKVQA
        - OCRVQA
        - GQA"]
        
        Ref["Referring Expressions
        - RefCOCO
        - RefCOCO+
        - RefCOCOg"]
        
        Conv["Conversation
        - LLaVA
        - Multi-task Conversation
        - Filtered Flickr-30k"]
        
        NLP["Text-only
        - Unnatural Instruction"]
    end
    
    Stage1 --> Stage2
    
    LAION --> Stage1
    CCSBU --> Stage1
    
    Visual --> Stage2
    QA --> Stage2
    Ref --> Stage2
    Conv --> Stage2
    NLP --> Stage2
```

Sources: [dataset/README_MINIGPTv2_FINETUNE.md](). [dataset/download_laion.sh](). [dataset/download_cc_sbu.sh]().

## 2. Pretraining Datasets

Pretraining (Stage 1) focuses on aligning the vision encoder with the language model using large-scale web datasets:

### 2.1 LAION Dataset

The LAION dataset is a large-scale dataset of image-text pairs collected from the web. It's used for the initial pretraining stage.

- **Download script**: [dataset/download_laion.sh]()
- **Format**: WebDataset
- **Processing**: The script uses `img2dataset` to convert TSV files to WebDataset format

```
img2dataset --url_list laion_synthetic_filtered_large.tsv --input_format "tsv"\
         --url_col "url" --caption_col "caption" --output_format webdataset\
           --output_folder laion_dataset --processes_count 16 --thread_count 128 --image_size 224
```

Sources: [dataset/download_laion.sh]()

### 2.2 CC-SBU Dataset

The CC-SBU dataset (Conceptual Captions and SBU Captions) is another large-scale web dataset of image-text pairs used in pretraining.

- **Download script**: [dataset/download_cc_sbu.sh]()
- **Format**: WebDataset
- **Processing**: Similar to LAION, converted from TSV to WebDataset

```
img2dataset --url_list ccs_synthetic_filtered_large.tsv --input_format "tsv"\
         --url_col "url" --caption_col "caption" --output_format webdataset\
           --output_folder cc_sbu_dataset --processes_count 16 --thread_count 128 --image_size 224
```

Sources: [dataset/download_cc_sbu.sh]()

## 3. Fine-tuning Datasets

Fine-tuning (Stage 2) uses more curated, task-specific datasets to teach the model various capabilities:

### 3.1 Visual Understanding Datasets

#### 3.1.1 COCO Captions

- **Content**: Images with high-quality human annotations
- **Location**: Set by `${MINIGPTv2_DATASET}` environment variable
- **Directory structure**:
  ```
  ${MINIGPTv2_DATASET}
  ├── coco
  │   ├── images
  ├── coco_captions
  │   └── annotations
  │       ├── coco_karpathy_train.json
  ```
- **Configuration**: [minigpt4/configs/datasets/coco/caption.yaml]()

#### 3.1.2 TextCaps

- **Content**: Images with text and corresponding captions
- **Directory structure**:
  ```
  ${MINIGPTv2_DATASET}
  ├── textcaps
  │   ├── train_images
  │   ├── TextCaps_0.1_train.json
  ```
- **Configuration**: [minigpt4/configs/datasets/textcaps/caption.yaml]()

#### 3.1.3 Visual Genome

- **Content**: Dense annotations of objects, attributes, and relationships
- **Directory structure**:
  ```
  ${MINIGPTv2_DATASET}
  ├── visual_genome
  │   ├── VG_100K
  │   ├── VG_100K_2
  │   └── region_descriptions.json
  │   └── image_data.json
  ```
- **Configuration**: [minigpt4/configs/datasets/vg/ref.yaml]()

Sources: [dataset/README_MINIGPTv2_FINETUNE.md:26-50](), [dataset/README_MINIGPTv2_FINETUNE.md:67-84](), [dataset/README_MINIGPTv2_FINETUNE.md:87-100]()

### 3.2 Question Answering Datasets

```mermaid
flowchart LR
    subgraph "Dataset Configuration"
        ConfigFiles["YAML Configuration Files"]
        EnvVar["${MINIGPTv2_DATASET}
        Environment Variable"]
    end
    
    subgraph "Question Answering Datasets"
        VQAV2["COCO VQA
        (Visual Question Answering)"]
        OKVQA["OKVQA
        (Outside Knowledge VQA)"]
        AOKVQA["AOKVQA
        (A-OK Visual Question Answering)"]
        OCRVQA["OCRVQA
        (Optical Character Recognition VQA)"]
        GQA["GQA
        (Grounded Question Answering)"]
    end
    
    subgraph "Dataset Registry System"
        Registry["Dataset Registry"]
        Builder["Dataset Builders"]
        Processor["Data Processors"]
    end
    
    ConfigFiles --> Registry
    EnvVar --> ConfigFiles
    
    Registry --> Builder
    Builder --> Processor
    
    VQAV2 --> Builder
    OKVQA --> Builder
    AOKVQA --> Builder
    OCRVQA --> Builder
    GQA --> Builder
    
    Processor --> ModelInput["Model Input"]
```

#### 3.2.1 COCO VQA

- **Content**: Visual question-answering pairs based on COCO images
- **Directory structure**:
  ```
  ${MINIGPTv2_DATASET}
  ├── vqav2
  │   ├── vqa_train.json
  │   ├── vqa_val.json
  ```
- **Configuration**: [minigpt4/configs/datasets/coco/defaults_vqa.yaml]()

#### 3.2.2 OKVQA

- **Content**: Questions requiring outside knowledge to answer
- **Directory structure**:
  ```
  ${MINIGPTv2_DATASET}
  ├── okvqa
  │   ├── okvqa_train.json
  ```
- **Configuration**: [minigpt4/configs/datasets/okvqa/defaults.yaml]()

#### 3.2.3 AOKVQA

- **Content**: Advanced version of OKVQA with more complex questions
- **Directory structure**:
  ```
  ${MINIGPTv2_DATASET}
  ├── aokvqa
  │   ├── aokvqa_v1p0_train.json
  ```
- **Configuration**: [minigpt4/configs/datasets/aokvqa/defaults.yaml]()

#### 3.2.4 OCRVQA

- **Content**: Questions about text visible in images
- **Directory structure**:
  ```
  ${MINIGPTv2_DATASET}
  ├── ocrvqa
  │   ├── images
  │   ├── dataset.json
  ```
- **Configuration**: [minigpt4/configs/datasets/ocrvqa/ocrvqa.yaml]()

#### 3.2.5 GQA

- **Content**: Compositional questions requiring reasoning over images
- **Directory structure**:
  ```
  ${MINIGPTv2_DATASET}
  ├── gqa
  │   ├── images
  │   ├── train_balanced_questions.json
  ```
- **Configuration**: [minigpt4/configs/datasets/gqa/balanced_val.yaml]()

Sources: [dataset/README_MINIGPTv2_FINETUNE.md:53-65](), [dataset/README_MINIGPTv2_FINETUNE.md:137-149](), [dataset/README_MINIGPTv2_FINETUNE.md:158-177](), [dataset/README_MINIGPTv2_FINETUNE.md:181-195](), [dataset/README_MINIGPTv2_FINETUNE.md:197-212]()

### 3.3 Referring Expression Datasets

These datasets teach the model to understand and identify objects from natural language descriptions.

#### 3.3.1 RefCOCO, RefCOCO+, RefCOCOg

- **Content**: Images with bounding box annotations linked to referring expressions
- **Directory structure**:
  ```
  ${MINIGPTv2_DATASET}
  ├── refcoco_annotations
  │   ├── refcoco
  │   │   ├── instances.json
  │   │   ├── refs(google).p
  │   │   └── refs(unc).p
  │   ├── refcoco+
  │   │   ├── instances.json
  │   │   └── refs(unc).p
  │   └── refcocog
  │       ├── instances.json
  │       ├── refs(google).p
  │       └─── refs(und).p
  ```
- **Configurations**:
  - [minigpt4/configs/datasets/coco_bbox/refcoco.yaml]()
  - [minigpt4/configs/datasets/coco_bbox/refcocog.yaml]()
  - [minigpt4/configs/datasets/coco_bbox/refcocop.yaml]()
  - [minigpt4/configs/datasets/coco_bbox/invrefcoco.yaml]()
  - [minigpt4/configs/datasets/coco_bbox/invrefcocog.yaml]()
  - [minigpt4/configs/datasets/coco_bbox/invrefcocop.yaml]()

Sources: [dataset/README_MINIGPTv2_FINETUNE.md:102-133]()

### 3.4 Conversation Datasets

These datasets teach the model to engage in multi-turn conversations about images.

#### 3.4.1 LLaVA

- **Content**: Three types of image-based conversations:
  - Complex reasoning (77k samples)
  - Detailed description (23k samples)
  - General conversation (58k samples)
- **Directory structure**:
  ```
  ${MINIGPTv2_DATASET}
  ├── llava
  │   ├── conversation_58k.json
  │   ├── detail_23k.json
  │   ├── complex_reasoning_77k.json
  ```
- **Configurations**:
  - [minigpt4/configs/datasets/llava/conversation.yaml]()
  - [minigpt4/configs/datasets/llava/detail.yaml]()
  - [minigpt4/configs/datasets/llava/reason.yaml]()

#### 3.4.2 Multi-task Conversation

- **Content**: Curated conversations covering multiple vision-language tasks
- **Directory structure**:
  ```
  ${MINIGPTv2_DATASET}
  ├── multitask_conversation
  │   └── multitask_conversation.json
  ```
- **Configuration**: [minigpt4/configs/datasets/multitask_conversation/default.yaml]()

#### 3.4.3 Filtered Flickr-30k

- **Content**: Filtered version of Flickr-30k with grounded captions and phrases
- **Directory structure**:
  ```
  ${MINIGPTv2_DATASET}
  ├── filtered_flickr
  │   ├── images
  │   ├── captiontobbox.json
  │   ├── groundedcaption.json
  │   └── phrasetobbox.json
  ```
- **Configurations**:
  - [minigpt4/configs/datasets/flickr/default.yaml]()
  - [minigpt4/configs/datasets/flickr/caption_to_phrase.yaml]()
  - [minigpt4/configs/datasets/flickr/object_to_phrase.yaml]()

Sources: [dataset/README_MINIGPTv2_FINETUNE.md:268-285](), [dataset/README_MINIGPTv2_FINETUNE.md:236-250](), [dataset/README_MINIGPTv2_FINETUNE.md:214-233]()

### 3.5 Text-Only Datasets

#### 3.5.1 Unnatural Instruction

- **Content**: Filtered version of Unnatural Instruction dataset (NLP instructions)
- **Directory structure**:
  ```
  ${MINIGPTv2_DATASET}
  ├── unnatural_instructions
  │   ├── filtered_unnatural_instruction.json
  ```
- **Configuration**: [minigpt4/configs/datasets/nlp/unnatural_instruction.yaml]()

Sources: [dataset/README_MINIGPTv2_FINETUNE.md:252-265]()

## 4. Dataset Configuration System

MiniGPT-4/v2 uses a YAML-based configuration system to specify dataset paths and processing parameters. This system allows for consistent dataset handling across the training pipeline.

```mermaid
flowchart TD
    subgraph "Dataset Configuration Flow"
        EnvVar["Environment Variable
        ${MINIGPTv2_DATASET}"]
        
        YAMLConfigs["YAML Configuration Files
        in minigpt4/configs/datasets/"]
        
        DatasetBuilders["Dataset Builders
        (BaseDatasetBuilder and subclasses)"]
        
        Processors["Data Processors
        (vis_processor, text_processor)"]
        
        Registry["Dataset Registry
        (connects configs to builders)"]
        
        ModelDataInput["Processed Data
        (Ready for model training)"]
    end
    
    EnvVar --> YAMLConfigs
    YAMLConfigs --> Registry
    Registry --> DatasetBuilders
    DatasetBuilders --> Processors
    Processors --> ModelDataInput
    
    subgraph "Example Config (LLaVA Reasoning)"
        ConfigStructure["datasets:
  llava_reason:
    data_type: images
    build_info:
      image_path: /path/to/coco/images
      ann_path: /path/to/llava/complex_reasoning_77k.json"]
    end
    
    YAMLConfigs --- ConfigStructure
```

Each dataset has a corresponding YAML configuration file that specifies:

1. **Dataset identifier**: Used to register the dataset in the system
2. **Data type**: Typically `images` for vision-language datasets
3. **Build information**:
   - `image_path`: Directory containing the image files
   - `ann_path`: Path to annotation files (JSON format)

The environment variable `${MINIGPTv2_DATASET}` serves as the base directory for dataset paths, making it easier to configure datasets across different environments.

Sources: [minigpt4/configs/datasets/llava/reason.yaml](), [minigpt4/configs/datasets/llava/detail.yaml](), [minigpt4/configs/datasets/llava/conversation.yaml](), [minigpt4/configs/datasets/gqa/balanced_val.yaml]()

## 5. Dataset Organization and Usage

The datasets are organized in a structured directory hierarchy, with the base path defined by the `${MINIGPTv2_DATASET}` environment variable. This table summarizes the key datasets and their usage in training:

| Dataset Category | Specific Datasets | Training Stage | Purpose |
|------------------|-------------------|----------------|---------|
| Pretraining | LAION, CC-SBU | Stage 1 | Vision-language alignment with web-scale data |
| Visual Understanding | COCO Captions, TextCaps, Visual Genome | Stage 2 | Image captioning and region description |
| Question Answering | VQA, OKVQA, AOKVQA, OCRVQA, GQA | Stage 2 | Visual reasoning and knowledge application |
| Referring Expression | RefCOCO, RefCOCO+, RefCOCOg | Stage 2 | Object localization and grounding |
| Conversation | LLaVA, Multi-task Conversation, Flickr-30k | Stage 2 | Multi-turn dialogue about images |
| Text-Only | Unnatural Instruction | Stage 2 | General instruction following |

During training, these datasets are combined in specified ratios to balance different capabilities. The exact combination depends on the training configuration and goals.

Sources: [dataset/README_MINIGPTv2_FINETUNE.md]()

---

# Page: Evaluation Datasets

# Evaluation Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval_scripts/eval_data/refcoco+_testA.json](eval_scripts/eval_data/refcoco+_testA.json)
- [eval_scripts/eval_data/refcoco+_testB.json](eval_scripts/eval_data/refcoco+_testB.json)
- [eval_scripts/eval_data/refcoco+_val.json](eval_scripts/eval_data/refcoco+_val.json)
- [eval_scripts/eval_data/refcoco_testA.json](eval_scripts/eval_data/refcoco_testA.json)
- [eval_scripts/eval_data/refcoco_testB.json](eval_scripts/eval_data/refcoco_testB.json)
- [eval_scripts/eval_data/refcoco_val.json](eval_scripts/eval_data/refcoco_val.json)
- [eval_scripts/eval_data/refcocog_test.json](eval_scripts/eval_data/refcocog_test.json)
- [eval_scripts/eval_data/refcocog_val.json](eval_scripts/eval_data/refcocog_val.json)
- [minigpt4/configs/datasets/aokvqa/defaults.yaml](minigpt4/configs/datasets/aokvqa/defaults.yaml)
- [minigpt4/configs/datasets/coco/caption.yaml](minigpt4/configs/datasets/coco/caption.yaml)
- [minigpt4/configs/datasets/coco/defaults_vqa.yaml](minigpt4/configs/datasets/coco/defaults_vqa.yaml)
- [minigpt4/configs/datasets/coco_bbox/invrefcoco.yaml](minigpt4/configs/datasets/coco_bbox/invrefcoco.yaml)
- [minigpt4/configs/datasets/coco_bbox/invrefcocog.yaml](minigpt4/configs/datasets/coco_bbox/invrefcocog.yaml)

</details>



This page details the datasets used for evaluating the MiniGPT-4 and MiniGPT-v2 models. These datasets focus on testing the models' capabilities in visual understanding, multimodal reasoning, and object grounding. For information about training datasets, see [Training Datasets](#4.1).

## 1. Overview of Evaluation Tasks

MiniGPT-4/v2 is evaluated on two primary types of tasks:

1. **Visual Question Answering (VQA)** - Testing the model's ability to answer questions about images
2. **Referring Expression Comprehension** - Evaluating the model's capability to locate and identify objects in images based on natural language descriptions

```mermaid
flowchart TD
    subgraph "Evaluation Tasks"
        VQA["Visual Question Answering"]
        RefExp["Referring Expression Comprehension"]
    end
    
    subgraph "VQA Datasets"
        COCO_VQA["COCO VQA"]
        AOKVQA["A-OK VQA"]
        GQA["GQA"]
        VizWiz["VizWiz"]
        OKVQA["OK-VQA"]
        TextVQA["TextVQA"]
    end
    
    subgraph "Referring Expression Datasets"
        RefCOCO["RefCOCO"]
        RefCOCOPlus["RefCOCO+"]
        RefCOCOg["RefCOCOg"]
    end

    VQA --> COCO_VQA
    VQA --> AOKVQA
    VQA --> GQA
    VQA --> VizWiz
    VQA --> OKVQA
    VQA --> TextVQA
    
    RefExp --> RefCOCO
    RefExp --> RefCOCOPlus
    RefExp --> RefCOCOg
```

Sources: Based on dataset configurations in `minigpt4/configs/datasets/` directory

## 2. Visual Question Answering Datasets

### 2.1 COCO VQA

COCO VQA is built upon the MS COCO dataset and contains open-ended questions about images. The questions require understanding of vision, language, and common sense knowledge to answer correctly.

**Dataset characteristics:**
- Based on COCO images
- Contains a diverse set of questions about object attributes, counting, and relationships
- Used as a standard benchmark for visual reasoning capabilities

**Configuration:**
COCO VQA is configured in the MiniGPT-4 repository through YAML configuration files.

Sources: `minigpt4/configs/datasets/coco/defaults_vqa.yaml`

### 2.2 A-OK VQA

A-OK VQA (A More Diverse VQA Dataset) extends beyond COCO VQA by requiring more external knowledge and reasoning.

**Dataset characteristics:**
- Questions that require outside knowledge beyond what's visible in the image
- Tests deeper reasoning capabilities and knowledge integration
- Uses COCO images as the visual foundation

**Configuration:**
```yaml
datasets:
  aok_vqa:
    data_type: images
    build_info:
      annotations:
        train:
          url:
              - https://storage.googleapis.com/sfr-vision-language-research/LAVIS/datasets/aokvqa/aokvqa_v1p0_train.json
          storage:
              - /path/to/aokvqa_v1p0_train.json
      images:
          storage: /path/to/coco/images
```

Sources: `minigpt4/configs/datasets/aokvqa/defaults.yaml`

### 2.3 Other VQA Datasets

While not explicitly shown in the available configuration files, the system is designed to support evaluation on additional VQA datasets:

- **GQA**: Focuses on compositional question answering
- **VizWiz**: Questions collected from visually impaired users
- **OK-VQA**: Requires outside knowledge to answer questions
- **TextVQA**: Focuses on reading and reasoning about text in images

## 3. Referring Expression Datasets

The RefCOCO family of datasets tests a model's ability to ground natural language expressions to regions in an image.

```mermaid
flowchart TD
    subgraph "RefCOCO Dataset Family"
        RefCOCO["RefCOCO
        - UNC dataset
        - Interactive game collection"]
        RefCOCOPlus["RefCOCO+
        - No location words
        - More appearance-based"]
        RefCOCOg["RefCOCOg
        - Longer expressions
        - Non-interactive collection"]
    end
    
    subgraph "Dataset Splits"
        Train["Train Split"]
        Val["Validation Split"]
        TestA["TestA Split
        - Person-centric"]
        TestB["TestB Split
        - Object-centric"]
        Test["Test Split (RefCOCOg)"]
    end
    
    RefCOCO --> Train
    RefCOCO --> Val
    RefCOCO --> TestA
    RefCOCO --> TestB
    
    RefCOCOPlus --> Train
    RefCOCOPlus --> Val
    RefCOCOPlus --> TestA
    RefCOCOPlus --> TestB
    
    RefCOCOg --> Train
    RefCOCOg --> Val
    RefCOCOg --> Test
```

Sources: `eval_scripts/eval_data/refcoco_testA.json`, `eval_scripts/eval_data/refcoco+_testA.json`, `eval_scripts/eval_data/refcocog_test.json`

### 3.1 RefCOCO

RefCOCO is collected via an interactive game (ReferitGame) where one player creates referring expressions for objects in COCO images, and another player must select the correct object.

**Dataset structure:**
- Each item contains:
  - `img_id`: COCO image identifier
  - `sents`: The referring expression (e.g., "person bottom left")
  - `bbox`: Bounding box coordinates `[x, y, width, height]`
  - `height` and `width`: Image dimensions

**Dataset splits:**
- **train**: Training split
- **val**: Validation split
- **testA**: Test split with a bias toward people
- **testB**: Test split with a bias toward objects

Example from `refcoco_testA.json`:
```json
{
    "img_id": "COCO_train2014_000000581282_10",
    "sents": "person bottom left",
    "bbox": [3.24, 159.31, 156.4, 312.81],
    "height": 480,
    "width": 640
}
```

Sources: `eval_scripts/eval_data/refcoco_testA.json`, `eval_scripts/eval_data/refcoco_val.json`, `eval_scripts/eval_data/refcoco_testB.json`

### 3.2 RefCOCO+

RefCOCO+ is a variant of RefCOCO that specifically prohibits the use of location-based words in referring expressions, forcing descriptions to be based on appearance.

**Key differences from RefCOCO:**
- No spatial/location words (e.g., "left", "right", "top", "bottom")
- More focus on appearance attributes (colors, sizes, etc.)
- Same dataset structure and splits as RefCOCO

Example from `refcoco+_testA.json`:
```json
{
    "img_id": "COCO_train2014_000000581282_10",
    "sents": "guy holding purp umbrella in corner near us",
    "bbox": [3.24, 159.31, 156.4, 312.81],
    "height": 480,
    "width": 640
}
```

Sources: `eval_scripts/eval_data/refcoco+_testA.json`, `eval_scripts/eval_data/refcoco+_val.json`, `eval_scripts/eval_data/refcoco+_testB.json`

### 3.3 RefCOCOg

RefCOCOg contains longer, more descriptive referring expressions compared to RefCOCO and RefCOCO+. It was collected in a non-interactive setting, resulting in more detailed descriptions.

**Key characteristics:**
- Longer, more descriptive expressions (full sentences)
- More natural language descriptions
- Collected via non-interactive crowdsourcing

**Dataset splits:**
- **train**: Training split
- **val**: Validation split
- **test**: Single test split (no A/B division)

Example from `refcocog_test.json`:
```json
{
    "img_id": "COCO_train2014_000000380440_491042", 
    "sents": "the man in yellow coat", 
    "bbox": [374.31, 65.06, 136.04, 201.94], 
    "height": 376, 
    "width": 640
}
```

Sources: `eval_scripts/eval_data/refcocog_test.json`, `eval_scripts/eval_data/refcocog_val.json`

## 4. Dataset Configuration and Usage

MiniGPT-4 uses YAML configuration files to manage dataset paths and properties. The configuration files are located in the `minigpt4/configs/datasets/` directory.

```mermaid
flowchart LR
    subgraph "Configuration Files"
        VQA_Config["coco/defaults_vqa.yaml"]
        AOK_Config["aokvqa/defaults.yaml"]
        RefCOCO_Config["coco_bbox/invrefcoco.yaml"]
        RefCOCOg_Config["coco_bbox/invrefcocog.yaml"]
    end
    
    subgraph "Evaluation Scripts"
        Eval_VQA["eval_vqa.py
        - Loads configurations
        - Processes questions
        - Calculates accuracy"]
        
        Eval_Ref["eval_ref.py
        - Processes referring expressions
        - Calculates IoU scores"]
    end
    
    VQA_Config --> Eval_VQA
    AOK_Config --> Eval_VQA
    RefCOCO_Config --> Eval_Ref
    RefCOCOg_Config --> Eval_Ref
```

### 4.1 VQA Dataset Configuration

For VQA datasets, the configuration specifies the annotation paths and image storage locations:

```yaml
datasets:
  coco_vqa:
    data_type: images
    build_info:
      annotations:
        train:
          url:
              - https://storage.googleapis.com/sfr-vision-language-research/LAVIS/datasets/vqav2/vqa_train.json
              - https://storage.googleapis.com/sfr-vision-language-research/LAVIS/datasets/vqav2/vqa_val.json
          storage:
              - /path/to/vqav2/vqa_train.json
              - /path/to/vqav2/vqa_val.json
      images:
          storage: /path/to/coco/images
```

Sources: `minigpt4/configs/datasets/coco/defaults_vqa.yaml`

### 4.2 Referring Expression Dataset Configuration

For RefCOCO datasets, the configuration is more specific to the referring expression task:

```yaml
datasets:
  invrefcoco:
    data_type: images
    build_info:
      image_path: /path/to/coco/images
      ann_path: /path/to/refcoco_annotations
      dataset: invrefcoco
      splitBy: unc
```

```yaml
datasets:
  invrefcocog:
    data_type: images
    build_info:
      image_path: /path/to/coco/images
      ann_path: /path/to/refcoco_annotations
      dataset: invrefcocog
      splitBy: umd
```

Sources: `minigpt4/configs/datasets/coco_bbox/invrefcoco.yaml`, `minigpt4/configs/datasets/coco_bbox/invrefcocog.yaml`

## 5. Evaluation Process

The evaluation process for MiniGPT-4 on these datasets typically follows these steps:

1. **Dataset Loading**: Load the evaluation dataset according to the configuration
2. **Model Initialization**: Initialize the MiniGPT-4/v2 model with pretrained weights
3. **Inference**: Generate responses/predictions for each input
4. **Metrics Calculation**: Calculate metrics specific to the task:
   - For VQA: Accuracy
   - For referring expressions: IoU (Intersection over Union) between predicted and ground truth bounding boxes

```mermaid
flowchart TD
    subgraph "Evaluation Pipeline"
        LoadModel["Load MiniGPT-4/v2 Model"]
        LoadData["Load Evaluation Dataset"]
        
        subgraph "Task-Specific Evaluation"
            EvalVQA["VQA Evaluation
            - Process questions
            - Generate answers
            - Calculate accuracy"]
            
            EvalRef["Referring Expression Evaluation
            - Process expressions
            - Generate bounding boxes
            - Calculate IoU scores"]
        end
        
        Results["Generate Evaluation Results"]
    end
    
    LoadModel --> EvalVQA
    LoadModel --> EvalRef
    LoadData --> EvalVQA
    LoadData --> EvalRef
    EvalVQA --> Results
    EvalRef --> Results
```

The evaluation datasets serve as standardized benchmarks to assess and compare model performance across different versions and with other state-of-the-art multimodal models. The diverse range of datasets ensures thorough evaluation of various capabilities, from simple object recognition to complex reasoning and spatial understanding.

---

# Page: Evaluation System

# Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval_configs/minigptv2_benchmark_evaluation.yaml](eval_configs/minigptv2_benchmark_evaluation.yaml)
- [eval_scripts/EVAL_README.md](eval_scripts/EVAL_README.md)
- [eval_scripts/eval_ref.py](eval_scripts/eval_ref.py)
- [eval_scripts/eval_vqa.py](eval_scripts/eval_vqa.py)
- [minigpt4/common/eval_utils.py](minigpt4/common/eval_utils.py)
- [minigpt4/common/vqa_tools/VQA/PythonEvaluationTools/vqaEvalDemo.py](minigpt4/common/vqa_tools/VQA/PythonEvaluationTools/vqaEvalDemo.py)
- [minigpt4/common/vqa_tools/VQA/PythonEvaluationTools/vqaEvaluation/__init__.py](minigpt4/common/vqa_tools/VQA/PythonEvaluationTools/vqaEvaluation/__init__.py)
- [minigpt4/common/vqa_tools/VQA/PythonEvaluationTools/vqaEvaluation/vqaEval.py](minigpt4/common/vqa_tools/VQA/PythonEvaluationTools/vqaEvaluation/vqaEval.py)
- [minigpt4/common/vqa_tools/VQA/PythonHelperTools/vqaDemo.py](minigpt4/common/vqa_tools/VQA/PythonHelperTools/vqaDemo.py)
- [minigpt4/common/vqa_tools/VQA/PythonHelperTools/vqaTools/__init__.py](minigpt4/common/vqa_tools/VQA/PythonHelperTools/vqaTools/__init__.py)
- [minigpt4/common/vqa_tools/VQA/PythonHelperTools/vqaTools/vqa.py](minigpt4/common/vqa_tools/VQA/PythonHelperTools/vqaTools/vqa.py)
- [minigpt4/common/vqa_tools/VQA/QuestionTypes/abstract_v002_question_types.txt](minigpt4/common/vqa_tools/VQA/QuestionTypes/abstract_v002_question_types.txt)

</details>



The Evaluation System in MiniGPT-4/MiniGPT-v2 provides a standardized framework for assessing model performance on various vision-language tasks. This page documents the structure, components, and usage of the evaluation pipeline for benchmarking model capabilities on visual question answering and referring expression comprehension tasks.

For information about the model architecture, see [Model Architecture](#2), and for training details, see [Training Pipeline](#3).

## System Overview

The Evaluation System consists of two primary evaluation pathways:

1. **Visual Question Answering (VQA) Evaluation**: Assesses the model's ability to answer questions about images
2. **Referring Expression Evaluation**: Measures the model's ability to locate objects in images based on textual descriptions

```mermaid
flowchart TD
    subgraph "Evaluation System"
        Config["Configuration System"]
        
        subgraph "Evaluation Scripts"
            VQAEval["eval_vqa.py"]
            RefEval["eval_ref.py"]
            EvalUtils["eval_utils.py"]
        end
        
        subgraph "VQA Datasets"
            OKVQA["OKVQA"]
            VizWiz["VizWiz"]
            IconQA["IconQA"]
            GQA["GQA"]
            VSR["VSR"]
            HM["Hateful Memes"]
        end
        
        subgraph "Referring Expression Datasets"
            RefCOCO["RefCOCO"]
            RefCOCOPlus["RefCOCO+"]
            RefCOCOg["RefCOCOg"]
        end
        
        Model["MiniGPT-4/v2 Model"]
        Results["Results JSON Files"]
    end
    
    Config --> VQAEval
    Config --> RefEval
    EvalUtils --> VQAEval
    EvalUtils --> RefEval
    
    VQADatasets["VQA Datasets"] --> VQAEval
    RefDatasets["Ref Datasets"] --> RefEval
    
    VQAEval --> Results
    RefEval --> Results
    
    Model --> VQAEval
    Model --> RefEval
    
    VQADatasets --> OKVQA
    VQADatasets --> VizWiz
    VQADatasets --> IconQA
    VQADatasets --> GQA
    VQADatasets --> VSR
    VQADatasets --> HM
    
    RefDatasets --> RefCOCO
    RefDatasets --> RefCOCOPlus
    RefDatasets --> RefCOCOg
```

Sources: [eval_scripts/EVAL_README.md](), [eval_scripts/eval_vqa.py](), [eval_scripts/eval_ref.py](), [eval_configs/minigptv2_benchmark_evaluation.yaml]()

## Evaluation Datasets

The evaluation framework supports multiple datasets for comprehensive assessment across different vision-language tasks.

### Visual Question Answering Datasets

| Dataset | Description | Task Type |
|---------|-------------|-----------|
| OKVQA | Questions requiring outside knowledge beyond the image | Knowledge-based VQA |
| VizWiz | Images taken by visually impaired users | Real-world accessibility |
| IconQA | Questions about diagrams, charts, and icons | Abstract reasoning |
| GQA | Compositional questions requiring multi-step reasoning | Reasoning |
| VSR | Visual spatial reasoning | Spatial reasoning |
| HM (Hateful Memes) | Detecting hate speech in memes | Classification |

### Referring Expression Datasets

| Dataset | Description | Evaluation Splits |
|---------|-------------|-------------------|
| RefCOCO | Standard referring expressions | val, testA, testB |
| RefCOCO+ | Expressions avoiding location words | val, testA, testB |
| RefCOCOg | More complex, longer expressions | val, test |

Sources: [eval_scripts/EVAL_README.md:6-14](), [eval_scripts/eval_ref.py:29-31]()

## Dataset Organization

The evaluation datasets should be organized in a specific directory structure, referenced by the environment variable `${MINIGPTv2_EVALUATION_DATASET}`:

```
${MINIGPTv2_EVALUATION_DATASET}
├── gqa
│   └── test_balanced_questions.json
│   ├── testdev_balanced_questions.json
│   ├── gqa_images
├── hateful_meme
│   └── hm_images
│   ├── dev.jsonl
├── iconvqa
│   └── iconvqa_images
│   ├── choose_text_val.json
├── vizwiz
│   └── vizwiz_images
│   ├── val.json
├── vsr
│   └── vsr_images
├── okvqa
│   ├── okvqa_test_split.json
│   ├── mscoco_val2014_annotations_clean.json
│   ├── OpenEnded_mscoco_val2014_questions_clean.json
├── refcoco
│   └── instances.json
│   ├── refs(google).p
│   ├── refs(unc).p
├── refcoco+
│   └── instances.json
│   ├── refs(unc).p
├── refercocog
│   └── instances.json
│   ├── refs(google).p
│   ├── refs(und).p
```

Sources: [eval_scripts/EVAL_README.md:16-51]()

## Evaluation Workflow

The evaluation process follows a standardized workflow across both VQA and referring expression tasks.

```mermaid
sequenceDiagram
    participant Config as "Configuration System"
    participant Eval as "Evaluation Script"
    participant Model as "MiniGPT-4/v2 Model"
    participant Dataset as "Dataset Loader"
    participant Results as "Results Storage"
    
    Config->>Eval: Load configuration (paths, parameters)
    Eval->>Model: Initialize model with checkpoint
    Eval->>Dataset: Load evaluation dataset
    
    loop For each batch of samples
        Dataset->>Eval: Provide images and questions/expressions
        Eval->>Model: Prepare conversation template
        Eval->>Model: Generate responses
        Model->>Eval: Return answers/bounding boxes
        Eval->>Eval: Process and evaluate responses
    end
    
    Eval->>Results: Save predictions and metrics to JSON
    Eval->>Eval: Print evaluation metrics
```

Sources: [eval_scripts/eval_vqa.py:34-251](), [eval_scripts/eval_ref.py:34-128]()

## Configuration System

The evaluation system uses YAML configuration files to specify model parameters, dataset paths, and evaluation settings.

### Configuration Example

```yaml
model:
  arch: minigpt_v2
  model_type: pretrain
  max_txt_len: 500
  end_sym: "</s>"
  low_resource: False
  prompt_template: '[INST] {} [/INST]'
  llama_model: ""  # Path to LLaMA model
  ckpt: ""         # Path to checkpoint
  lora_r: 64
  lora_alpha: 16

evaluation_datasets:
  refcoco:
    eval_file_path: /path/to/eval/annotation/path  
    img_path: /path/to/eval/image/path      
    max_new_tokens: 20
    batch_size: 10
  # Other datasets follow similar structure...

run:
  task: image_text_pretrain
  name: minigptv2_evaluation
  save_path: /path/to/save/folder_path
```

Sources: [eval_configs/minigptv2_benchmark_evaluation.yaml]()

## Running Evaluations

### Environment Setup

Before running evaluations, set the Python path to include the MiniGPT-4 repository:

```bash
export PYTHONPATH=$PYTHONPATH:/path/to/directory/of/MiniGPT-4
```

### VQA Evaluation

To evaluate on VQA tasks:

```bash
torchrun --master-port ${port} --nproc_per_node 1 eval_vqa.py \
 --cfg-path ${cfg_path} --dataset okvqa,vizwiz,iconvqa,gqa,vsr,hm
```

The script processes each specified dataset, generating answers for questions and computing accuracy metrics:

```mermaid
flowchart TD
    subgraph "VQA Evaluation Pipeline"
        init["Initialize model and processors"]
        load["Load dataset and create dataloader"]
        process["Process batches of images and questions"]
        generate["Generate answers using model"]
        evaluate["Calculate accuracy metrics"]
        save["Save results to JSON"]
    end
    
    config["Configuration YAML"] --> init
    init --> load
    load --> process
    process --> generate
    generate --> evaluate
    evaluate --> save
    
    datasets{{"Dataset selection"}} --> load
    
    subgraph "Dataset Processing Code Paths"
        okvqa["OKVQAEvalData"]
        vizwiz["VizWizEvalData"]
        iconqa["IconQAEvalData"]
        gqa["GQAEvalData"]
        vsr["VSREvalData"]
        hm["HMEvalData"]
    end
    
    datasets --> okvqa
    datasets --> vizwiz
    datasets --> iconqa
    datasets --> gqa
    datasets --> vsr
    datasets --> hm
```

Sources: [eval_scripts/eval_vqa.py:33-252](), [eval_scripts/EVAL_README.md:87-100]()

### Referring Expression Evaluation

To evaluate on referring expression tasks:

```bash
torchrun --master-port ${port} --nproc_per_node 1 eval_ref.py \
 --cfg-path ${cfg_path} --dataset refcoco,refcoco+,refcocog --resample
```

The referring expression evaluation includes:
- Generating bounding box coordinates in format `{<x1><y1><x2><y2>}`
- Computing IoU (Intersection over Union) between predictions and ground truth
- Optional resampling for cases where valid bounding boxes aren't generated

```mermaid
flowchart TD
    subgraph "Referring Expression Evaluation"
        init["Initialize model and processors"]
        load["Load dataset for each split"]
        process["Process images and ref expressions"]
        generate["Generate bounding box coordinates"]
        validate["Validate coordinate format"]
        resample["Resample failures (optional)"]
        iou["Compute IoU metrics"]
        save["Save results to JSON"]
    end
    
    config["Configuration YAML"] --> init
    init --> load
    load --> process
    process --> generate
    generate --> validate
    
    validate -->|Valid format| iou
    validate -->|Invalid format| resample
    resample --> generate
    
    iou --> save
    
    subgraph "Code Components"
        refdata["RefCOCOEvalData"]
        computeIoU["computeIoU function"]
        regex["Regex pattern validation"]
    end
    
    load --> refdata
    iou --> computeIoU
    validate --> regex
```

Sources: [eval_scripts/eval_ref.py:33-128](), [eval_scripts/EVAL_README.md:73-84](), [minigpt4/common/eval_utils.py:64-76]()

## Evaluation Metrics

### VQA Metrics

The VQA evaluation uses standard metrics from the VQA evaluation tools:

- **Accuracy**: The primary metric for VQA tasks
- Special handling for different answer types in datasets like OKVQA, VizWiz
- Binary classification accuracy for tasks like Hateful Memes

### Referring Expression Metrics

For referring expression tasks, the primary metrics include:

- **IoU (Intersection over Union)**: Measures overlap between predicted and ground truth bounding boxes
- **Success Rate**: Percentage of predictions with IoU > 0.5
- Results reported per dataset split (val, testA, testB)

Sources: [minigpt4/common/eval_utils.py:64-76](), [eval_scripts/eval_ref.py:122-128](), [minigpt4/common/vqa_tools/VQA/PythonEvaluationTools/vqaEvaluation/vqaEval.py:69-128]()

## Evaluation Components and Implementation

### Core Evaluation Utilities

The `eval_utils.py` module provides essential utilities for evaluation:

- `eval_parser()`: Parses command-line arguments
- `prepare_texts()`: Prepares texts with conversation templates
- `init_model()`: Initializes the model from configuration
- `computeIoU()`: Calculates IoU between two bounding boxes

Sources: [minigpt4/common/eval_utils.py:17-76]()

### VQA Evaluation Implementation

The VQA evaluation in `eval_vqa.py` follows a consistent pattern for each dataset:
1. Load dataset configuration from YAML
2. Initialize dataset-specific evaluation class
3. Create dataloader for batch processing
4. Generate responses using the model
5. Process predictions and calculate metrics
6. Save results to JSON file

Different VQA datasets have specialized handling:
- OKVQA: Uses VQA evaluation tools
- VizWiz: Handles multiple ground truth answers
- IconQA: Uses multiple-choice format
- GQA: Handles short-answer format
- VSR: Simple match-based accuracy
- Hateful Memes: Binary classification

Sources: [eval_scripts/eval_vqa.py:41-252]()

### Referring Expression Evaluation Implementation

The referring expression evaluation in `eval_ref.py`:
1. Processes each dataset and split (RefCOCO, RefCOCO+, RefCOCOg)
2. Generates bounding box coordinates in standard format
3. Validates outputs with regex pattern matching
4. Optionally resamples failed generations
5. Normalizes predictions to image dimensions
6. Computes IoU and success rate metrics

Sources: [eval_scripts/eval_ref.py:46-128]()

## Result Interpretation

The evaluation scripts generate JSON results that include:
- Predictions from the model
- Ground truth answers/coordinates
- Evaluation metrics

Example output format for VQA evaluation:
```json
[
  {
    "answer": "model generated answer",
    "question_id": 123456
  },
  ...
]
```

Example output format for referring expression evaluation:
```json
{
  "image_id1": ["{<x1><y1><x2><y2>}", ...],
  "image_id2": ["{<x1><y1><x2><y2>}", ...],
  ...
}
```

For more detailed information about specific evaluation tasks:
- For VQA evaluation details, see [VQA Evaluation](#5.1)
- For referring expression evaluation details, see [Referring Expression Evaluation](#5.2)

Sources: [eval_scripts/eval_vqa.py:68-70, 112-114, 173-175, 204-206, 250-252](), [eval_scripts/eval_ref.py:91-93]()

---

# Page: VQA Evaluation

# VQA Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval_configs/minigptv2_benchmark_evaluation.yaml](eval_configs/minigptv2_benchmark_evaluation.yaml)
- [eval_scripts/EVAL_README.md](eval_scripts/EVAL_README.md)
- [eval_scripts/eval_ref.py](eval_scripts/eval_ref.py)
- [eval_scripts/eval_vqa.py](eval_scripts/eval_vqa.py)
- [minigpt4/common/eval_utils.py](minigpt4/common/eval_utils.py)
- [minigpt4/common/vqa_tools/VQA/PythonEvaluationTools/vqaEvalDemo.py](minigpt4/common/vqa_tools/VQA/PythonEvaluationTools/vqaEvalDemo.py)
- [minigpt4/common/vqa_tools/VQA/PythonEvaluationTools/vqaEvaluation/__init__.py](minigpt4/common/vqa_tools/VQA/PythonEvaluationTools/vqaEvaluation/__init__.py)
- [minigpt4/common/vqa_tools/VQA/PythonEvaluationTools/vqaEvaluation/vqaEval.py](minigpt4/common/vqa_tools/VQA/PythonEvaluationTools/vqaEvaluation/vqaEval.py)
- [minigpt4/common/vqa_tools/VQA/PythonHelperTools/vqaDemo.py](minigpt4/common/vqa_tools/VQA/PythonHelperTools/vqaDemo.py)
- [minigpt4/common/vqa_tools/VQA/PythonHelperTools/vqaTools/__init__.py](minigpt4/common/vqa_tools/VQA/PythonHelperTools/vqaTools/__init__.py)
- [minigpt4/common/vqa_tools/VQA/PythonHelperTools/vqaTools/vqa.py](minigpt4/common/vqa_tools/VQA/PythonHelperTools/vqaTools/vqa.py)
- [minigpt4/common/vqa_tools/VQA/QuestionTypes/abstract_v002_question_types.txt](minigpt4/common/vqa_tools/VQA/QuestionTypes/abstract_v002_question_types.txt)
- [minigpt4/datasets/datasets/coco_caption.py](minigpt4/datasets/datasets/coco_caption.py)
- [minigpt4/datasets/datasets/llava_dataset.py](minigpt4/datasets/datasets/llava_dataset.py)
- [minigpt4/datasets/datasets/vqa_datasets.py](minigpt4/datasets/datasets/vqa_datasets.py)

</details>



This document details the process, tools, and methodology for evaluating MiniGPT-4 and MiniGPT-v2 models on Visual Question Answering (VQA) tasks. For information about evaluating models on referring expression comprehension tasks, see [Referring Expression Evaluation](#5.2).

## Overview of VQA Evaluation in MiniGPT-4

The VQA evaluation system assesses the model's ability to answer questions about images across multiple benchmark datasets. It provides a standardized pipeline to measure performance and compare between different model versions.

```mermaid
flowchart TD
    subgraph "Evaluation Configuration"
        Config["Configuration File
        (minigptv2_benchmark_evaluation.yaml)"]
    end

    subgraph "Evaluation Script"
        Script["eval_vqa.py"]
        EvalUtils["eval_utils.py"]
    end

    subgraph "Dataset Handlers"
        OKVQAData["OKVQAEvalData"]
        VizWizData["VizWizEvalData"]
        IconQAData["IconQAEvalData"]
        GQAData["GQAEvalData"]
        VSRData["VSREvalData"]
        HMData["HMEvalData"]
    end

    subgraph "Metrics"
        VQATools["VQA Evaluation Tools"]
    end

    subgraph "Results"
        JSONOutput["JSON Result Files"]
        AccuracyMetrics["Accuracy Metrics"]
    end

    Config --> Script
    Script --> EvalUtils
    EvalUtils --> Model["MiniGPT-4/v2 Model"]
    Script --> OKVQAData & VizWizData & IconQAData & GQAData & VSRData & HMData
    OKVQAData & VizWizData & IconQAData & GQAData & VSRData & HMData --> Script
    Script --> VQATools
    Script --> JSONOutput
    VQATools --> AccuracyMetrics
```

Sources:
- [eval_scripts/eval_vqa.py]()
- [minigpt4/common/eval_utils.py]()
- [minigpt4/datasets/datasets/vqa_datasets.py]()

## Supported VQA Datasets

MiniGPT-4 supports evaluation on various VQA benchmarks, each addressing different aspects of visual question answering capabilities:

| Dataset | Description | Metric | Implementation |
|---------|-------------|--------|---------------|
| OKVQA | Questions requiring outside knowledge | Accuracy | `OKVQAEvalData` |
| VizWiz | VQA for visually impaired users | Accuracy | `VizWizEvalData` |
| IconQA | Icon-based reasoning questions | Accuracy | `IconQAEvalData` |
| GQA | Compositional visual reasoning | Accuracy | `GQAEvalData` |
| VSR | Visual spatial reasoning | Accuracy | `VSREvalData` |
| HM | Hateful meme detection | Accuracy | `HMEvalData` |

Sources:
- [eval_scripts/EVAL_README.md:6-11]()
- [minigpt4/datasets/datasets/vqa_datasets.py:25-148]()

## Dataset Preparation

Before evaluation, you need to prepare the datasets by downloading the necessary images and annotations:

```mermaid
flowchart TD
    Download["Download Dataset Images and Annotations"]
    Organize["Organize Files in Expected Structure"]
    EnvSetup["Set MINIGPTv2_EVALUATION_DATASET Environment Variable"]
    Config["Update Configuration File Paths"]
    Ready["Ready for Evaluation"]
    
    Download --> Organize
    Organize --> EnvSetup
    EnvSetup --> Config
    Config --> Ready
```

The expected directory structure is:

```
${MINIGPTv2_EVALUATION_DATASET}
├── gqa
│   └── test_balanced_questions.json
│   ├── testdev_balanced_questions.json
│   ├── gqa_images
├── hateful_meme
│   └── hm_images
│   ├── dev.jsonl
├── iconvqa
│   └── iconvqa_images
│   ├── choose_text_val.json
├── vizwiz
│   └── vizwiz_images
│   ├── val.json
├── okvqa
│   ├── okvqa_test_split.json
│   ├── mscoco_val2014_annotations_clean.json
│   ├── OpenEnded_mscoco_val2014_questions_clean.json
...
```

Sources:
- [eval_scripts/EVAL_README.md:3-50]()

## Evaluation Configuration

The evaluation is configured using YAML files. The primary configuration file for VQA evaluation is `minigptv2_benchmark_evaluation.yaml`:

Key configuration parameters include:
- `llama_model`: Path to the LLaMA model
- `ckpt`: Path to the pretrained MiniGPT model checkpoint
- For each dataset:
  - `eval_file_path`: Path to annotation files
  - `img_path`: Path to image directory
  - `max_new_tokens`: Maximum tokens to generate
  - `batch_size`: Batch size for evaluation
  - `save_path`: Where to save results

Sources:
- [eval_configs/minigptv2_benchmark_evaluation.yaml]()
- [eval_scripts/EVAL_README.md:60-66]()

## Evaluation Workflow

The evaluation process follows these steps:

```mermaid
flowchart TD
    Start["Start Evaluation"]
    LoadConfig["Load Configuration"]
    InitModel["Initialize Model and Visual Processor"]
    
    subgraph "For Each Dataset"
        LoadData["Load Dataset Annotations"]
        CreateDataset["Create Dataset Instance"]
        CreateLoader["Create DataLoader"]
        
        subgraph "Process Batches"
            LoadBatch["Load Batch of Images/Questions"]
            PrepText["Prepare Text with Conversation Template"]
            Generate["Generate Model Predictions"]
            Process["Process Predictions"]
        end
        
        SaveResults["Save Predictions to JSON"]
        CalcMetrics["Calculate Accuracy Metrics"]
    end
    
    PrintResults["Print Final Results"]
    
    Start --> LoadConfig
    LoadConfig --> InitModel
    InitModel --> LoadData
    LoadData --> CreateDataset
    CreateDataset --> CreateLoader
    CreateLoader --> LoadBatch
    LoadBatch --> PrepText
    PrepText --> Generate
    Generate --> Process
    Process --> |More Batches| LoadBatch
    Process --> |Done| SaveResults
    SaveResults --> CalcMetrics
    CalcMetrics --> |More Datasets| LoadData
    CalcMetrics --> |Done| PrintResults
```

Sources:
- [eval_scripts/eval_vqa.py:34-251]()
- [minigpt4/common/eval_utils.py:37-62]()

## Dataset Implementations

Each VQA dataset has a specialized implementation class that handles dataset-specific preprocessing and formatting:

```mermaid
classDiagram
    class OKVQAEvalData {
        +__init__(loaded_data, vis_processor, root_path)
        +__getitem__(idx)
        +formats question with "[vqa]" prefix
    }
    
    class VizWizEvalData {
        +__init__(loaded_data, vis_processor, root_path)
        +__getitem__(idx)
        +handles 'unanswerable' questions
    }
    
    class IconQAEvalData {
        +__init__(loaded_data, vis_processor, root_path)
        +__getitem__(idx)
        +processes multiple choice answers
    }
    
    class GQAEvalData {
        +__init__(loaded_data, vis_processor, root_path)
        +__getitem__(idx)
    }
    
    class VSREvalData {
        +__init__(loaded_data, vis_processor, root_path)
        +__getitem__(idx)
        +formats true/false questions
    }
    
    class HMEvalData {
        +__init__(loaded_data, vis_processor, root_path)
        +__getitem__(idx)
        +formats hateful content detection
    }
```

Key implementation details:
1. All dataset classes inherit a common structure for loading data
2. Each dataset implements custom prompt formatting specific to its task
3. Each handles its own answer formatting for proper evaluation

Sources:
- [minigpt4/datasets/datasets/vqa_datasets.py:25-148]()

## Running VQA Evaluation

To run the evaluation on VQA datasets:

```bash
torchrun --master-port ${port} --nproc_per_node 1 eval_vqa.py \
 --cfg-path ${cfg_path} --dataset okvqa,vizwiz,iconvqa,gqa,vsr,hm
```

Where:
- `port`: Network port for distributed evaluation
- `cfg_path`: Path to configuration file
- `dataset`: Comma-separated list of datasets to evaluate

The script supports evaluating on multiple datasets in a single run by providing them as a comma-separated list.

Sources:
- [eval_scripts/EVAL_README.md:87-100]()

## VQA Evaluation Metrics

The VQA evaluation uses standardized metrics to calculate model performance:

```mermaid
flowchart TD
    PredAnswer["Model Predicted Answer"]
    GTAnswers["Ground Truth Answers
    (Multiple per Question)"]
    
    PredAnswer --> Preprocess["Preprocess Answer
    - Remove Punctuation
    - Normalize Articles
    - Handle Contractions"]
    
    GTAnswers --> GTPreprocess["Preprocess GT Answers"]
    
    Preprocess --> Match["Match Prediction Against GT"]
    GTPreprocess --> Match
    
    Match --> Score["Calculate Score
    min(# matching answers / 3, 1)"]
    
    Score --> Average["Average Scores Across Questions"]
    Average --> FinalAccuracy["Final Accuracy (%)"]
```

For OKVQA, the evaluation uses the official VQA evaluation tools, which implement a specialized matching algorithm that accounts for:
- Answer variations
- Partial credit for semantically similar answers
- Consensus among multiple ground truth answers

For other datasets (VizWiz, IconQA, GQA, VSR, HM), exact match accuracy is calculated with dataset-specific adaptations.

Sources:
- [minigpt4/common/vqa_tools/VQA/PythonEvaluationTools/vqaEvaluation/vqaEval.py:11-192]()
- [eval_scripts/eval_vqa.py:78-83]()

## Results and Analysis

The evaluation produces JSON files with model predictions and calculates accuracy metrics for each dataset:

1. For OKVQA:
   - Outputs a JSON file with question IDs and predicted answers
   - Calculates overall accuracy and per-question-type accuracy

2. For VizWiz:
   - Handles "unanswerable" questions
   - Calculates accuracy based on match with multiple possible answers

3. For IconQA:
   - Evaluates multiple-choice selection accuracy

4. For GQA, VSR, and HM:
   - Calculates exact match accuracy with dataset-specific processing

Results are saved to the path specified in the configuration file and summary metrics are printed to the console.

Sources:
- [eval_scripts/eval_vqa.py:68-252]()

## Example Output Format

The output JSON files follow this general structure:

For OKVQA:
```json
[
  {
    "question_id": 123456,
    "answer": "predicted answer"
  },
  ...
]
```

For other datasets like GQA:
```json
[
  {
    "pred": "predicted answer",
    "gt": "ground truth answer"
  },
  ...
]
```

The console output shows accuracy percentages for each evaluated dataset:

```
Overall OKVQA Accuracy is: 54.36
vizwiz Acc: 47.21
iconqa Acc: 62.85
gqa val: 59.72
vsr test: 68.54
hm val: 70.12
```

Sources:
- [eval_scripts/eval_vqa.py:68-75]()
- [eval_scripts/eval_vqa.py:112-114]()
- [eval_scripts/eval_vqa.py:171-175]()

---

# Page: Referring Expression Evaluation

# Referring Expression Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval_configs/minigptv2_benchmark_evaluation.yaml](eval_configs/minigptv2_benchmark_evaluation.yaml)
- [eval_scripts/EVAL_README.md](eval_scripts/EVAL_README.md)
- [eval_scripts/eval_data/refcoco+_testA.json](eval_scripts/eval_data/refcoco+_testA.json)
- [eval_scripts/eval_data/refcoco+_testB.json](eval_scripts/eval_data/refcoco+_testB.json)
- [eval_scripts/eval_data/refcoco+_val.json](eval_scripts/eval_data/refcoco+_val.json)
- [eval_scripts/eval_data/refcoco_testA.json](eval_scripts/eval_data/refcoco_testA.json)
- [eval_scripts/eval_data/refcoco_testB.json](eval_scripts/eval_data/refcoco_testB.json)
- [eval_scripts/eval_data/refcoco_val.json](eval_scripts/eval_data/refcoco_val.json)
- [eval_scripts/eval_data/refcocog_test.json](eval_scripts/eval_data/refcocog_test.json)
- [eval_scripts/eval_data/refcocog_val.json](eval_scripts/eval_data/refcocog_val.json)
- [eval_scripts/eval_ref.py](eval_scripts/eval_ref.py)
- [eval_scripts/eval_vqa.py](eval_scripts/eval_vqa.py)
- [minigpt4/common/eval_utils.py](minigpt4/common/eval_utils.py)

</details>



This page documents the referring expression evaluation system for MiniGPT-4 and MiniGPT-v2 models. Referring expression evaluation measures how accurately models can identify and locate objects in images based on natural language descriptions (referring expressions). For information about other evaluation methods such as Visual Question Answering (VQA), see [VQA Evaluation](#5.1).

## Overview

Referring expression evaluation tests a model's ability to understand and ground natural language descriptions to specific objects in images. The model is given an image and a textual description of an object (e.g., "the man in the red shirt" or "the cup on the table"), and it must return bounding box coordinates to locate the described object. The evaluation compares these predicted coordinates against ground truth annotations using Intersection over Union (IoU) metrics.

```mermaid
flowchart TD
    subgraph "Evaluation Flow"
        I["Image"] --> Model
        T["Referring Expression Text"] --> Model
        Model["MiniGPT-4/v2 Model"] --> BBox["Predicted Bounding Box"]
        GT["Ground Truth Bounding Box"] --> IOUCalc
        BBox --> IOUCalc["IoU Calculator"]
        IOUCalc --> Score["Accuracy (IoU > 0.5)"]
    end
```

Sources: [eval_scripts/eval_ref.py](), [eval_scripts/EVAL_README.md]()

## Evaluation Datasets

The system supports three standard referring expression datasets:

- **RefCOCO**: Contains natural language referring expressions for objects in COCO images, focused on relatively simple descriptions
- **RefCOCO+**: Similar to RefCOCO but expressions avoid using location information (e.g., "left", "right")
- **RefCOCOg**: Contains longer and more detailed referring expressions

Each dataset is split into validation, testA, and testB sets (RefCOCOg uses validation and test). The testA set usually focuses on people, while testB focuses on other objects.

```mermaid
flowchart LR
    subgraph "Referring Expression Datasets Structure"
        RefEvalData["Referring Expression Evaluation"]
        
        RefEvalData --> RefCOCO
        RefEvalData --> RefCOCOPlus["RefCOCO+"]
        RefEvalData --> RefCOCOg

        RefCOCO --> RefCOCOVal["val"]
        RefCOCO --> RefCOCOTestA["testA"]
        RefCOCO --> RefCOCOTestB["testB"]
        
        RefCOCOPlus --> RefCOCOPlusVal["val"]
        RefCOCOPlus --> RefCOCOPlusTestA["testA"]
        RefCOCOPlus --> RefCOCOPlusTestB["testB"]
        
        RefCOCOg --> RefCOCOgVal["val"]
        RefCOCOg --> RefCOCOgTest["test"]
    end
```

Sources: [eval_scripts/EVAL_README.md](), [eval_configs/minigptv2_benchmark_evaluation.yaml]()

## Data Format

The annotation data follows this structure:

```
{
  "img_id": "COCO_train2014_000000580668_5",
  "sents": "man on right",
  "bbox": [385.79, 208.07, 123.97, 205.17],
  "height": 425,
  "width": 640
}
```

Where:
- `img_id`: The image identifier
- `sents`: The referring expression (natural language description)
- `bbox`: The ground truth bounding box coordinates [x, y, width, height]
- `height`, `width`: Image dimensions

Sources: [eval_scripts/eval_data/refcoco_testA.json](), [eval_scripts/eval_data/refcoco+_testA.json](), [eval_scripts/eval_data/refcocog_test.json]()

## Evaluation Process

The referring expression evaluation follows these steps:

1. **Data Loading**: Load the model, images, and referring expressions from the specified dataset
2. **Text Preparation**: Format the referring expressions within the conversation template
3. **Model Inference**: Generate bounding box predictions from the model
4. **Validation**: Check if the output follows the expected format `{<x1><y1><x2><y2>}`
5. **Resampling (Optional)**: If the output doesn't match the expected format, retry generation
6. **IoU Calculation**: Compute IoU between predicted and ground truth boxes
7. **Accuracy Computation**: Calculate the percentage of predictions with IoU > 0.5

```mermaid
sequenceDiagram
    participant ED as "Evaluation Dataset"
    participant DR as "DataLoader"
    participant M as "MiniGPT-4/v2 Model"
    participant P as "Pattern Matcher"
    participant MT as "Metrics Calculator"

    ED->>DR: Load referring expressions + images
    DR->>M: Prepare texts with conversation template
    M->>P: Generate bounding box predictions
    
    alt Valid format {<x1><y1><x2><y2>}
        P->>MT: Process coordinates
    else Invalid format
        P->>M: Resample (retry generation)
        M->>P: Re-generate bounding box
        P->>MT: Process coordinates
    end

    MT->>MT: Calculate IoU
    MT->>MT: Compute accuracy (IoU > 0.5)
```

Sources: [eval_scripts/eval_ref.py:52-128](), [minigpt4/common/eval_utils.py:64-76]()

## Bounding Box Representation

The model's output should be in the format `{<x1><y1><x2><y2>}` where:
- `x1`, `y1`: Top-left coordinates
- `x2`, `y2`: Bottom-right coordinates

The IoU metric measures the overlap between the predicted and ground truth boxes:

```mermaid
graph TD
    subgraph "IoU Calculation"
        direction TB
        GTBox["Ground Truth Box"]
        PredBox["Predicted Box"]
        Intersection["Intersection Area"]
        Union["Union Area"]
        IoU["IoU = Intersection Area / Union Area"]
        
        GTBox --> Intersection
        PredBox --> Intersection
        GTBox --> Union
        PredBox --> Union
        Intersection --> IoU
        Union --> IoU
    end
```

Sources: [minigpt4/common/eval_utils.py:64-76]()

## Running the Evaluation

To run the referring expression evaluation:

1. Prepare the dataset structure as described in the EVAL_README.md
2. Configure the evaluation parameters in the configuration file
3. Run the evaluation script with the appropriate dataset flags

Example command:
```bash
torchrun --master-port ${port} --nproc_per_node 1 eval_ref.py \
 --cfg-path ${cfg_path} --dataset refcoco,refcoco+,refcocog --resample
```

Key configuration parameters include:

| Parameter | Description |
|-----------|-------------|
| eval_file_path | Path to the annotation files |
| img_path | Path to the image directory |
| max_new_tokens | Maximum tokens for generation |
| batch_size | Batch size for evaluation |
| save_path | Directory to save results |
| res | Resolution scale factor (default 100.0) |
| resample | Whether to retry if output format is invalid |

Sources: [eval_scripts/EVAL_README.md:73-84](), [eval_configs/minigptv2_benchmark_evaluation.yaml:25-39]()

## Implementation Details

### Prompt Format

The referring expressions are formatted using a conversation template to ensure the model understands the task. The standard prompt follows this structure:

```
[INST] <Img><ImageHere></Img> [refer] give me the location of {referring_expression} [/INST]
```

The model is expected to respond with bounding box coordinates in the format `{<x1><y1><x2><y2>}`.

### Validation and Resampling

If the model doesn't output a valid bounding box format, the system can optionally resample (retry) up to 20 times:

```mermaid
flowchart TD
    subgraph "Resampling Mechanism"
        Generate["Generate Prediction"] --> Check["Check Format"]
        Check -->|Valid Format| Process["Process Coordinates"]
        Check -->|Invalid Format| Resampling{"Resampling Enabled?"}
        Resampling -->|Yes| MaxAttempts{"Max Attempts?"}
        MaxAttempts -->|No| Retry["Retry Generation"]
        Retry --> Check
        MaxAttempts -->|Yes| Process
        Resampling -->|No| Process
    end
```

Sources: [eval_scripts/eval_ref.py:72-89]()

### IoU Calculation

The system uses the following algorithm to compute IoU between predicted and ground truth boxes:

1. Convert the predicted coordinates to match the original image scale
2. Convert ground truth [x, y, width, height] format to [x1, y1, x2, y2]
3. Compute intersection area of the two boxes
4. Compute union area of the two boxes
5. Calculate IoU as intersection area divided by union area
6. Count as correct if IoU > 0.5

Sources: [eval_scripts/eval_ref.py:110-126](), [minigpt4/common/eval_utils.py:64-76]()

## Example Results Processing

After running the evaluation, the script counts the number of correctly localized objects (IoU > 0.5) and outputs the accuracy percentage for each dataset split:

```python
print(f'{dataset} {split}:', count / total * 100, flush=True)
```

Results are also saved to JSON files in the configured save path for later analysis.

Sources: [eval_scripts/eval_ref.py:127-128]()

---

# Page: Demo and Interactive Interface

# Demo and Interactive Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MiniGPT4_Train.md](MiniGPT4_Train.md)
- [README.md](README.md)
- [demo.py](demo.py)
- [demo_v2.py](demo_v2.py)
- [minigpt4/conversation/conversation.py](minigpt4/conversation/conversation.py)

</details>



This page explains the interactive demo systems included in the MiniGPT-4 repository that allow users to interact with the models through user-friendly interfaces. These demos enable visual-language conversations where users can upload images and chat with the model about the content. For details about the model architecture, see [Model Architecture](#2), and for information about running inference and training, see [Running MiniGPT-4/v2](#7).

## Overview of Demo Systems

MiniGPT-4 provides two demo interfaces:

1. **Basic Demo** (demo.py) - A simple interface for image-text conversations with MiniGPT-4
2. **Advanced Demo** (demo_v2.py) - A more sophisticated interface for MiniGPT-v2 with visual grounding capabilities

Both demos use [Gradio](https://gradio.app/) to create web interfaces that allow users to upload images, enter text prompts, and receive responses from the model. The interfaces handle conversation state management, image processing, and response generation.

```mermaid
flowchart TD
    subgraph "Demo Applications"
        Demo["Basic Demo (demo.py)"]
        DemoV2["Advanced Demo (demo_v2.py)"]
    end
    
    subgraph "Conversation System"
        Chat["Chat Class
        - ask()
        - answer()
        - encode_img()
        - stream_answer()"]
        
        Conversation["Conversation Class
        - get_prompt()
        - append_message()
        - to_gradio_chatbot()"]
    end
    
    subgraph "Model Integration"
        Model["MiniGPT4/v2 Model"]
        VisProcessor["Vision Processor"]
        LLMIntegration["LLM Generation"]
    end
    
    subgraph "User Interface (Gradio)"
        ImageUpload["Image Upload"]
        TextInput["Text Input"]
        Chatbot["Chatbot Display"]
        TaskSelect["Task Selection (v2 only)"]
        VisTools["Visualization Tools (v2 only)"]
    end
    
    Demo --> Chat
    DemoV2 --> Chat
    
    Chat --> Conversation
    Chat --> Model
    
    Model --> VisProcessor
    Model --> LLMIntegration
    
    Demo --> ImageUpload
    Demo --> TextInput
    Demo --> Chatbot
    
    DemoV2 --> ImageUpload
    DemoV2 --> TextInput
    DemoV2 --> Chatbot
    DemoV2 --> TaskSelect
    DemoV2 --> VisTools
```

Sources: [demo.py](), [demo_v2.py](), [minigpt4/conversation/conversation.py]()

## Conversation Management System

The conversation system manages the dialogue between users and the model. It provides structures to maintain conversation history, format prompts, and handle the interaction between images and text.

### Key Components

1. **Conversation Class**: Maintains conversation state and history
   - Stores system prompts, roles, and messages
   - Formats prompt templates for different LLM types (Vicuna, Llama2)
   - Converts conversation to Gradio chatbot format

2. **Chat Class**: Handles the interaction logic between user, images, and model
   - Processes image inputs
   - Manages conversation flow
   - Generates model responses
   - Provides real-time streaming of responses

```mermaid
classDiagram
    class Conversation {
        +string system
        +List~string~ roles
        +List~List~string~~ messages
        +int offset
        +SeparatorStyle sep_style
        +string sep
        +string sep2
        +get_prompt()
        +append_message(role, message)
        +to_gradio_chatbot()
        +copy()
    }
    
    class Chat {
        +Model model
        +VisProcessor vis_processor
        +string device
        +StoppingCriteria stopping_criteria
        +ask(text, conv)
        +answer(conv, img_list, params)
        +stream_answer(conv, img_list, params)
        +encode_img(img_list)
        +upload_img(image, conv, img_list)
    }
    
    class SeparatorStyle {
        <<enumeration>>
        SINGLE
        TWO
    }
    
    Conversation -- SeparatorStyle : uses
    Chat -- Conversation : manages
```

Sources: [minigpt4/conversation/conversation.py:16-138](), [minigpt4/conversation/conversation.py:139-233]()

## Running the Demo Interfaces

### Basic Demo (MiniGPT-4)

The basic demo provides a clean interface for image-based conversations with MiniGPT-4. It allows users to upload an image and chat with the model about it.

To launch the basic demo:

```bash
python demo.py --cfg-path eval_configs/minigpt4_eval.yaml --gpu-id 0
```

For the Llama2 version:

```bash
python demo.py --cfg-path eval_configs/minigpt4_llama2_eval.yaml --gpu-id 0
```

The interface includes:
- Image upload panel
- Chat display
- Text input area
- Controls for beam search and temperature settings

```mermaid
sequenceDiagram
    participant User
    participant Gradio as "Gradio Interface"
    participant Chat as "Chat System"
    participant Model as "MiniGPT-4 Model"
    
    User->>Gradio: Upload image
    Gradio->>Chat: upload_img()
    Chat->>Model: encode_img()
    
    User->>Gradio: Enter text message
    Gradio->>Chat: ask(text, conv)
    Chat->>Chat: append_message to conversation
    
    Gradio->>Chat: answer(conv, img_list, params)
    Chat->>Model: get_context_emb(prompt, img_list)
    Model->>Chat: Return embeddings
    Chat->>Model: Generate text from embeddings
    Model->>Chat: Return generated text
    Chat->>Gradio: Update chatbot display
    Gradio->>User: Show model response
```

Sources: [demo.py:121-171](), [minigpt4/conversation/conversation.py:151-194]()

### Advanced Demo (MiniGPT-v2)

The advanced demo (demo_v2.py) provides a more sophisticated interface with visual grounding capabilities. It allows users to:
- Upload images and chat about them
- Generate grounded image descriptions
- Perform object detection
- Use referring expressions
- Identify objects with bounding boxes
- Ask visual questions

To launch the advanced demo:

```bash
python demo_v2.py --cfg-path eval_configs/minigptv2_eval.yaml --gpu-id 0
```

The interface includes all the basic demo features plus:
- Task selection shortcuts
- Bounding box visualization
- Interactive drawing tools
- Task-specific instructions

Sources: [demo_v2.py:519-647](), [README.md:136-151]()

## Key Features and Functionalities

### Basic Conversation

The basic functionality in both demos allows users to upload images and chat with the model about them. The conversation flow is:

1. User uploads an image
2. User enters a prompt/question about the image
3. Model generates a response based on the image and prompt
4. Conversation continues as user adds more messages

Sources: [demo.py:83-120](), [minigpt4/conversation/conversation.py:151-194]()

### Visual Grounding (Advanced Demo)

The advanced demo includes visual grounding capabilities that allow the model to identify and locate objects in images. Key functionalities include:

1. **Grounding**: Generating detailed image descriptions with object locations
2. **Referring**: Locating objects based on textual descriptions
3. **Detection**: Identifying multiple objects in an image
4. **Identify**: Determining what's in a user-drawn bounding box
5. **VQA**: Answering visual questions about the image

```mermaid
flowchart TD
    subgraph "Visual Grounding Pipeline"
        Upload["Image Upload"]
        Process["Image Processing
        - resize
        - normalize"]
        Encode["Image Encoding
        - extract visual features"]
        
        subgraph "Grounding Commands"
            Grounding["[grounding] command
            - Generate descriptions with locations"]
            Refer["[refer] command
            - Locate referred objects"]
            Detect["[detection] command
            - Find all instances of object"]
            Identify["[identify] command
            - Identify drawn region"]
        end
        
        Visualize["Visualization
        - Draw bounding boxes
        - Color-code objects
        - Render text labels"]
        
        Response["Model Response 
        with Visual Grounding"]
    end
    
    Upload --> Process
    Process --> Encode
    Encode --> Grounding
    Encode --> Refer
    Encode --> Detect
    Encode --> Identify
    
    Grounding --> Visualize
    Refer --> Visualize
    Detect --> Visualize
    Identify --> Visualize
    
    Visualize --> Response
```

Sources: [demo_v2.py:189-380](), [demo_v2.py:499-515]()

### Bounding Box Visualization

The advanced demo includes robust visualization tools for bounding boxes. The process involves:

1. Extracting bounding box coordinates from model responses
2. Scaling coordinates to match the displayed image size
3. Drawing colored rectangles around identified objects
4. Adding text labels with background highlights
5. Handling overlapping bounding boxes and labels

Key functions include:
- `visualize_all_bbox_together()`: Renders all detected objects with bounding boxes
- `mask2bbox()`: Converts mask drawings to bounding box coordinates
- `extract_substrings()`: Parses model output to find bounding box information

Sources: [demo_v2.py:81-380]()

## User Interface Components and Workflow

### Basic Demo Interface

The basic demo interface is organized into a simple layout:

| Component | Purpose |
|-----------|---------|
| Image Upload | Upload and display images for analysis |
| Chatbot Display | Show conversation history between user and model |
| Text Input | Enter prompts and questions |
| Control Panel | Adjust parameters like beam search and temperature |
| Restart Button | Clear conversation and start over |

The workflow is linear:
1. Upload image
2. Type message
3. Receive response
4. Continue conversation or reset

Sources: [demo.py:129-169]()

### Advanced Demo Interface

The advanced demo has a more complex interface with additional components:

| Component | Purpose |
|-----------|---------|
| Image Upload with Drawing | Upload images and draw bounding boxes |
| Task Shortcuts | Quick access to different visual grounding capabilities |
| Task Instructions | Contextual help for each task type |
| Temperature Control | Adjust model response randomness |
| Example Gallery | Pre-loaded examples demonstrating capabilities |
| Visualization Display | Show annotated images with bounding boxes |

The workflow is task-oriented:
1. Upload image
2. Select task type (grounding, referring, detection, etc.)
3. Type appropriate prompt for the task
4. View visual results and text response
5. Continue conversation or try another task

Sources: [demo_v2.py:541-644]()

## Technical Implementation

### Conversation State Management

Both demos manage conversation state through the Conversation class, which:
- Maintains a list of messages with roles (human/assistant)
- Formats messages according to the LLM's expected prompt structure
- Tracks conversation history and converts it to Gradio's format

The system prompts and separators are tailored to the model type (Vicuna vs. Llama2):

```python
# Vicuna prompt format
CONV_VISION_Vicuna0 = Conversation(
    system="Give the following image: <Img>ImageContent</Img>. "
           "You will be able to see the image once I provide it to you. Please answer my questions.",
    roles=("Human: ", "Assistant: "),
    messages=[],
    offset=2,
    sep_style=SeparatorStyle.SINGLE,
    sep="###",
)

# Llama2 prompt format
CONV_VISION_LLama2 = Conversation(
    system="Give the following image: <Img>ImageContent</Img>. "
           "You will be able to see the image once I provide it to you. Please answer my questions.",
    roles=("<s>[INST] ", " [/INST] "),
    messages=[],
    offset=2,
    sep_style=SeparatorStyle.SINGLE,
    sep="",
)
```

Sources: [minigpt4/conversation/conversation.py:110-137]()

### Image Processing Pipeline

The demo interfaces handle image processing through:

1. **Upload**: Converting uploaded images to PIL Image format
2. **Processing**: Applying vision processor transformations (resize, normalize)
3. **Encoding**: Extracting visual features using the model's encoder
4. **Storage**: Maintaining visual features in the img_list for conversation

The Chat class includes methods to handle these steps:
- `upload_img()`: Adds image to conversation and img_list
- `encode_img()`: Processes image and extracts embeddings

Sources: [minigpt4/conversation/conversation.py:210-232](), [demo_v2.py:115-139]()

### Response Generation and Streaming

The demos support two modes of response generation:

1. **Standard Generation**: Get complete response before displaying
2. **Streaming Generation**: Display tokens as they're generated

The streaming implementation uses TextIteratorStreamer and threading for real-time display:

```python
def stream_answer(self, conv, img_list, **kargs):
    generation_kwargs = self.answer_prepare(conv, img_list, **kargs)
    streamer = TextIteratorStreamer(self.model.llama_tokenizer, skip_special_tokens=True)
    generation_kwargs['streamer'] = streamer
    thread = Thread(target=self.model_generate, kwargs=generation_kwargs)
    thread.start()
    return streamer
```

Sources: [minigpt4/conversation/conversation.py:196-203](), [demo_v2.py:464-480]()

### Visual Grounding Functions

The advanced demo implements several specialized functions for visual grounding:

1. **Bounding Box Extraction**: Parsing model outputs to find coordinates
2. **Coordinate Scaling**: Converting between model space (100x100) and display space
3. **Visualization**: Drawing boxes and labels on images
4. **Overlap Handling**: Managing overlapping labels and boxes
5. **Color Coding**: Assigning consistent colors to detected objects

Key utility functions include:
- `extract_substrings()`: Extract object-bounding box pairs from text
- `mask2bbox()`: Convert user-drawn masks to bounding boxes
- `visualize_all_bbox_together()`: Render annotated images

Sources: [demo_v2.py:81-191](), [demo_v2.py:189-380]()

## Conclusion

The MiniGPT-4/v2 demo interfaces provide intuitive ways to interact with the models' visual-language capabilities. The basic demo offers a simple chat experience, while the advanced demo showcases sophisticated visual grounding features. Both demos effectively demonstrate the models' ability to understand and communicate about visual content.

For more details about specific interfaces, see [Basic Demo Interface](#6.1) and [Advanced Visual Grounding Demo](#6.2).

---

# Page: Basic Demo Interface

# Basic Demo Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MiniGPT4_Train.md](MiniGPT4_Train.md)
- [README.md](README.md)
- [demo.py](demo.py)
- [demo_v2.py](demo_v2.py)
- [minigpt4/conversation/conversation.py](minigpt4/conversation/conversation.py)

</details>



## Purpose and Scope

This document describes the basic demonstration interface for MiniGPT-4, which allows users to interact with the model through a simple web-based UI. This interface enables users to upload images and chat with the model about the image content. The basic demo focuses on fundamental image-text conversation capabilities without advanced visual grounding features (for the advanced visual grounding capabilities, see [Advanced Visual Grounding Demo](#6.2)).

The basic demo interface serves as an entry point for users to experience MiniGPT-4's core visual-language capabilities through a clean, straightforward user experience.

## Architecture Overview

The basic demo interface integrates several components from the MiniGPT-4 system to create an interactive user experience.

### Component Diagram

```mermaid
flowchart TD
    subgraph "User Interface Layer"
        GradioUI["Gradio Web Interface"]
        UIComponents["UI Components
        - Image Upload
        - Text Input
        - Chat History
        - Control Elements"]
    end

    subgraph "Interaction Layer"
        HandlerFunctions["Handler Functions
        - upload_img()
        - gradio_ask()
        - gradio_answer()
        - gradio_reset()"]
        ChatClass["Chat Class
        - ask()
        - answer()
        - encode_img()
        - upload_img()"]
    end

    subgraph "Conversation Management"
        ConvClass["Conversation Class
        - get_prompt()
        - append_message()
        - to_gradio_chatbot()"]
        ConvTemplates["Conversation Templates
        - CONV_VISION_Vicuna0
        - CONV_VISION_LLama2"]
    end

    subgraph "Model Layer"
        MiniGPT4Model["MiniGPT-4 Model"]
        VisionEncoder["Vision Encoder"]
        LLM["Large Language Model
        (Vicuna/Llama2)"]
    end

    GradioUI --> UIComponents
    UIComponents --> HandlerFunctions
    HandlerFunctions --> ChatClass
    ChatClass --> MiniGPT4Model
    ChatClass --> ConvClass
    ConvClass --> ConvTemplates
    MiniGPT4Model --> VisionEncoder
    MiniGPT4Model --> LLM
```

Sources: [demo.py:52-77](), [minigpt4/conversation/conversation.py:16-109]()

### Data Flow Diagram

```mermaid
sequenceDiagram
    participant User
    participant GradioUI as "Gradio Interface"
    participant Handlers as "Handler Functions"
    participant Chat as "Chat Class"
    participant MiniGPT4 as "MiniGPT-4 Model"

    User->>GradioUI: Upload Image
    GradioUI->>Handlers: upload_img()
    Handlers->>Chat: upload_img()
    Chat->>MiniGPT4: encode_img()
    MiniGPT4-->>Chat: Image Embeddings
    Chat-->>Handlers: Confirmation
    Handlers-->>GradioUI: Enable Chat Input

    User->>GradioUI: Enter Message
    GradioUI->>Handlers: gradio_ask()
    Handlers->>Chat: ask()
    Chat->>MiniGPT4: Prepare Conversation
    
    GradioUI->>Handlers: gradio_answer()
    Handlers->>Chat: answer()
    Chat->>MiniGPT4: Generate Response
    MiniGPT4-->>Chat: Model Output
    Chat-->>Handlers: Processed Response
    Handlers-->>GradioUI: Display Response

    User->>GradioUI: Click Restart
    GradioUI->>Handlers: gradio_reset()
    Handlers-->>GradioUI: Reset Interface
```

Sources: [demo.py:83-169]()

## Setting Up and Starting the Demo

### Prerequisites

Before running the demo, ensure you have:
1. Installed all dependencies as specified in `environment.yml`
2. Downloaded the required model weights (either Vicuna or Llama 2)
3. Downloaded the MiniGPT-4 checkpoint

### Launching the Demo

The basic demo can be started using the following command:

```bash
python demo.py --cfg-path eval_configs/minigpt4_eval.yaml --gpu-id 0
```

For the Llama 2 version:

```bash
python demo.py --cfg-path eval_configs/minigpt4_llama2_eval.yaml --gpu-id 0
```

Sources: [README.md:142-150]()

## User Interface Components

The basic demo interface consists of the following key components:

| Component | Description | Purpose |
|-----------|-------------|---------|
| Image Upload Area | Canvas for uploading an image | Allows users to provide the visual input |
| Upload Button | "Upload & Start Chat" button | Initializes the conversation with the uploaded image |
| Text Input | Text field for entering messages | Enables users to ask questions about the image |
| Chat History | Displays the conversation | Shows the history of messages between user and model |
| Beam Search Slider | Controls the beam search parameter | Allows adjusting the generation diversity |
| Temperature Slider | Controls the temperature parameter | Allows adjusting the randomness of responses |
| Restart Button | Resets the conversation | Enables users to start a new conversation |

Sources: [demo.py:129-169]()

### Screenshot of Interface

The interface is built with Gradio and displays:
- A title and description at the top
- Image upload area and controls on the left
- Chat interface on the right

## Conversation Workflow

### Initialization Process

```mermaid
flowchart TD
    A["Start Demo"] --> B["Parse Configuration"]
    B --> C["Load Model"]
    C --> D["Initialize Vision Processor"]
    D --> E["Setup Chat Instance"]
    E --> F["Create Gradio Interface"]
    F --> G["Launch Web UI"]
```

Sources: [demo.py:52-77](), [demo.py:129-171]()

### User Interaction Flow

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> ImageUploaded: Upload Image
    ImageUploaded --> Conversation: Send First Message
    Conversation --> Conversation: Send Additional Messages
    Conversation --> Idle: Click Restart
    Idle --> [*]: Close Demo
```

Sources: [demo.py:83-169]()

## Core Components

### Chat Class

The `Chat` class is the central component that manages the interaction between the user interface and the model. It handles:

1. Image encoding and processing
2. Managing conversation state
3. Generating responses from the model

Key methods include:

| Method | Purpose | Description |
|--------|---------|-------------|
| `upload_img` | Image initialization | Adds the image to the conversation and initializes the chat state |
| `encode_img` | Image processing | Processes the image through the vision encoder to get embeddings |
| `ask` | Add user message | Adds the user's message to the conversation history |
| `answer` | Generate response | Uses the model to generate a response based on the conversation history and image |

Sources: [minigpt4/conversation/conversation.py:139-232]()

### Conversation Class

The `Conversation` class manages the state and formatting of the conversation. It:

1. Stores all messages in the conversation
2. Formats the conversation into a prompt for the model
3. Converts the conversation data for display in the Gradio UI

Key methods include:

| Method | Purpose | Description |
|--------|---------|-------------|
| `get_prompt` | Create model input | Formats the conversation history into a prompt for the model |
| `append_message` | Add message | Adds a new message to the conversation history |
| `to_gradio_chatbot` | UI formatting | Converts the conversation to the format expected by Gradio's chatbot component |

Sources: [minigpt4/conversation/conversation.py:23-94]()

### Conversation Templates

The demo uses different conversation templates depending on the language model:

1. `CONV_VISION_Vicuna0` - For Vicuna-based models
2. `CONV_VISION_LLama2` - For Llama 2-based models

These templates define:
- The system prompt
- Roles in the conversation
- Separators between messages

Sources: [minigpt4/conversation/conversation.py:110-128]()

## Handler Functions

The Gradio interface uses several handler functions to manage the interaction:

| Function | Purpose | Description |
|----------|---------|-------------|
| `upload_img` | Process uploaded image | Initializes the conversation with an uploaded image |
| `gradio_ask` | Process user message | Adds the user's message to the conversation |
| `gradio_answer` | Generate model response | Generates and displays the model's response |
| `gradio_reset` | Reset conversation | Clears the conversation and allows uploading a new image |

Sources: [demo.py:85-169]()

## Configuration Options

The demo behavior can be customized through:

1. Command-line arguments:
   - `--cfg-path`: Path to the configuration file
   - `--gpu-id`: GPU ID for model loading

2. Model generation parameters:
   - Beam search width (controls diversity)
   - Temperature (controls randomness)
   - Max token generation limits

Sources: [demo.py:25-37](), [demo.py:140-156]()

3. Low resource mode:
   - Can be set in the config file to use 8-bit quantization for reduced memory usage

Sources: [README.md:153-160]()

## Differences from Advanced Demo

The basic demo differs from the advanced visual grounding demo in several ways:

| Feature | Basic Demo | Advanced Demo (v2) |
|---------|------------|-------------------|
| Visual Grounding | No | Yes (bounding boxes, object detection) |
| Task Types | General image-text conversation | Multiple specialized tasks (grounding, referring, detection, etc.) |
| Interface Complexity | Simple | More complex with task selection |
| Visualization | No special visualization | Bounding box visualization |
| Streaming Responses | No | Yes |

Sources: [README.md:134-150](), [demo.py](), [demo_v2.py]()

## Integration with Model Architecture

The basic demo interface connects to the core MiniGPT-4 model architecture, using the model's capabilities to process images and generate text responses.

```mermaid
flowchart LR
    subgraph "Demo Interface"
        GradioUI["Gradio UI"]
        Chat["Chat Class"]
    end
    
    subgraph "MiniGPT-4 Architecture"
        VisionEncoder["Vision Encoder
        (EVA-ViT/CLIP)"]
        QFormer["Q-Former 
        (MiniGPT-4 only)"]
        Projection["Projection Layer"]
        LLM["Large Language Model
        (Vicuna/Llama2)"]
    end
    
    GradioUI <-->|"User Interaction"| Chat
    Chat -->|"Image"| VisionEncoder
    VisionEncoder -->|"Visual Features"| QFormer
    QFormer -->|"Query Features"| Projection
    Projection -->|"Text Embeddings"| LLM
    LLM -->|"Generated Text"| Chat
```

Sources: [minigpt4/conversation/conversation.py:139-232]()

## Conclusion

The Basic Demo Interface provides a user-friendly way to interact with MiniGPT-4, allowing users to test the model's capabilities for visual question answering and image-based conversation. It implements a clean, straightforward workflow for uploading images and chatting with the model, without the complexity of the advanced visual grounding features.

For users who need more advanced features like object detection and visual grounding, the [Advanced Visual Grounding Demo](#6.2) provides extended capabilities.

---

# Page: Advanced Visual Grounding Demo

# Advanced Visual Grounding Demo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo.py](demo.py)
- [demo_v2.py](demo_v2.py)
- [examples_v2/2000x1372_wmkn_0012149409555.jpg](examples_v2/2000x1372_wmkn_0012149409555.jpg)
- [examples_v2/KFC-20-for-20-Nuggets.jpg](examples_v2/KFC-20-for-20-Nuggets.jpg)
- [examples_v2/cockdial.png](examples_v2/cockdial.png)
- [examples_v2/float.png](examples_v2/float.png)
- [examples_v2/glip_test.jpg](examples_v2/glip_test.jpg)
- [examples_v2/office.jpg](examples_v2/office.jpg)
- [examples_v2/sofa.jpg](examples_v2/sofa.jpg)
- [minigpt4/conversation/conversation.py](minigpt4/conversation/conversation.py)

</details>



This page documents the advanced visual grounding capabilities in MiniGPT-v2 and explains how the enhanced demo interface (`demo_v2.py`) enables richer visual-language interactions beyond the basic demo covered in [Basic Demo Interface](#6.1). 

Visual grounding refers to the ability of a model to connect language with specific regions in an image, such as identifying objects, generating bounding boxes, and responding to region-specific queries. The advanced demo provides multiple interaction modes including image description with region grounding, object detection, referring expressions, and region identification.

## System Architecture Overview

The Advanced Visual Grounding Demo extends the basic demo framework with specialized components for visual grounding. The system integrates the MiniGPT-v2 model with a Gradio interface that supports various grounding tasks.

```mermaid
flowchart TD
    subgraph "User Interface"
        GradioUI["Gradio Interface"]
        ImageInput["Image Input with\nSketch Tool"]
        TextInput["Text Input with\nTask Selection"]
        ResultsDisplay["Results Display\n(Text + Visualizations)"]
    end

    subgraph "Core Components"
        Chat["Chat Class\nHandles model interaction"]
        Conversation["Conversation Class\nManages dialogue history"]
        VisualizationTools["Visualization Tools\nRender bounding boxes"]
        ModelWrapper["MiniGPT-v2 Model"]
    end

    subgraph "Processing Pipeline"
        InputHandler["Input Processing\ngradio_ask()"]
        ResponseGenerator["Response Generation\ngradio_stream_answer()"]
        Visualizer["Visualization\ngradio_visualize()"]
    end

    GradioUI --> ImageInput
    GradioUI --> TextInput
    GradioUI --> ResultsDisplay
    
    ImageInput --> InputHandler
    TextInput --> InputHandler
    
    InputHandler --> Chat
    Chat --> ModelWrapper
    Chat --> Conversation
    
    ResponseGenerator --> Chat
    ResponseGenerator --> ResultsDisplay
    
    Visualizer --> VisualizationTools
    Visualizer --> ResultsDisplay
    
    InputHandler --> ResponseGenerator --> Visualizer
```

Sources: [demo_v2.py:519-645](), [minigpt4/conversation/conversation.py:23-82](), [minigpt4/conversation/conversation.py:139-232]()

## Visual Grounding Capabilities

The demo supports several visual grounding tasks, each activated by specific prefixes in the user's input:

```mermaid
graph TD
    subgraph "Task Types"
        Grounding["[grounding]\nDescribe image with\ngrounded regions"]
        Detection["[detection]\nLocate objects based on\ntext description"]
        Referring["[refer]\nIdentify specific object\nmentioned in text"]
        Identification["[identify]\nRecognize object in\nuser-drawn region"]
        VQA["[vqa]\nVisual question\nanswering"]
        FreeForm["No Tag\nFree-form conversation"]
    end

    subgraph "Processing Flow"
        UserInput["User Input\nWith Task Prefix"]
        TaskParser["Task Detection\ngradio_taskselect()"]
        ModelProcessing["Model Processing\nwith Visual Grounding"]
        OutputGeneration["Output Generation\nwith Visualizations"]
    end

    UserInput --> TaskParser
    Grounding --> ModelProcessing
    Detection --> ModelProcessing
    Referring --> ModelProcessing
    Identification --> ModelProcessing
    VQA --> ModelProcessing
    FreeForm --> ModelProcessing
    TaskParser --> ModelProcessing
    ModelProcessing --> OutputGeneration
```

Sources: [demo_v2.py:499-515](), [demo_v2.py:527-537]()

### Grounding Mode

In grounding mode, the model generates detailed image descriptions with regions of the image highlighted by bounding boxes. This helps users understand which parts of the image the model is referring to in its descriptions.

### Detection Mode

Detection mode allows users to specify objects, and the model will locate and highlight all instances of those objects in the image with bounding boxes.

### Referring Mode

In referring mode, users can mention specific objects, and the model identifies and highlights the exact instance being referred to.

### Identification Mode

Identification mode enables users to draw a bounding box on the image and ask the model to identify what is contained within that region.

### Task Selection Interface

The demo provides task shortcuts to help users easily switch between different grounding tasks:

| Task | Prefix | Description |
|------|--------|-------------|
| No Tag | (none) | Free-form conversation |
| Grounding | [grounding] | Generate grounded image descriptions |
| Refer | [refer] | Locate specific objects mentioned in text |
| Detection | [detection] | Find all instances of objects mentioned |
| Identify | [identify] | Identify what's in a user-drawn bounding box |
| VQA | [vqa] | Answer questions about the image |

Sources: [demo_v2.py:499-515](), [demo_v2.py:572-574]()

## Bounding Box Visualization System

The core of the visual grounding functionality lies in the ability to visualize detected regions using bounding boxes. This is implemented through a sophisticated visualization system that processes model outputs and renders them on the image.

```mermaid
flowchart TD
    subgraph "Bounding Box Processing"
        ModelOutput["Model Output\nwith Region Data"]
        ExtractBBoxes["Extract Bounding Boxes\nextract_substrings()"]
        ProcessBBoxes["Process Bounding Box Coordinates"]
        DrawBBoxes["Draw Bounding Boxes\nand Labels"]
        OutputImage["Output Image\nwith Visualizations"]
    end

    subgraph "Drawing Components"
        Colors["Color Selection\nfor Different Objects"]
        TextRendering["Text Label Rendering"]
        BBoxDrawing["Bounding Box Drawing"]
        OverlapPrevention["Overlap Prevention\nfor Labels"]
    end

    subgraph "Mask Processing"
        UserDrawing["User Drawing\n(for identify mode)"]
        MaskConversion["Mask to Bbox Conversion\nmask2bbox()"]
    end

    ModelOutput --> ExtractBBoxes
    ExtractBBoxes --> ProcessBBoxes
    ProcessBBoxes --> DrawBBoxes
    DrawBBoxes --> OutputImage
    
    Colors --> DrawBBoxes
    TextRendering --> DrawBBoxes
    BBoxDrawing --> DrawBBoxes
    OverlapPrevention --> DrawBBoxes
    
    UserDrawing --> MaskConversion
    MaskConversion --> ProcessBBoxes
```

Sources: [demo_v2.py:122-139](), [demo_v2.py:189-379]()

### Mask to Bounding Box Conversion

For identification tasks, the system converts user-drawn masks to bounding box coordinates:

1. The mask drawn by the user is resized to a standard size (100x100)
2. The system identifies the minimum bounding rectangle containing the mask
3. The coordinates are formatted as a bounding box string for the model

Sources: [demo_v2.py:122-139]()

### Visualization Process

The visualization process involves several key steps:

1. Parsing model output to extract bounding box information
2. Converting normalized coordinates to image coordinates
3. Drawing bounding boxes on the image with appropriate labels
4. Handling label placement to avoid overlaps
5. Colorizing the output text to match bounding box colors

The `visualize_all_bbox_together` function handles this complex process, supporting different modes including 'all' (for multiple regions) and 'single' (for individual regions).

Sources: [demo_v2.py:189-379]()

## User Interaction Flow

The user interaction follows a specific flow that connects the UI components with the underlying model and visualization systems.

```mermaid
sequenceDiagram
    participant User
    participant GradioUI as "Gradio Interface"
    participant InputProcessor as "Input Processor"
    participant Model as "MiniGPT-v2 Model"
    participant Visualizer as "Visualizer"
    
    User->>GradioUI: Upload Image
    GradioUI->>InputProcessor: Process Image (image_upload_trigger)
    InputProcessor->>GradioUI: Update UI State
    
    User->>GradioUI: Select Task
    GradioUI->>InputProcessor: Set Task Prefix (gradio_taskselect)
    InputProcessor->>GradioUI: Update Text Input & Instructions
    
    User->>GradioUI: Enter Text Query
    GradioUI->>InputProcessor: Process Query (gradio_ask)
    
    alt Is Identify Mode
        User->>GradioUI: Draw Region on Image
        GradioUI->>InputProcessor: Convert Mask to BBox (mask2bbox)
    end
    
    InputProcessor->>Model: Process Query & Image
    Model->>GradioUI: Stream Response (gradio_stream_answer)
    GradioUI->>User: Display Text Response
    
    GradioUI->>Visualizer: Visualize Result (gradio_visualize)
    Visualizer->>GradioUI: Return Visualized Image
    GradioUI->>User: Display Image with Bounding Boxes
```

Sources: [demo_v2.py:383-496](), [demo_v2.py:615-643]()

### Input Processing

User input is processed through the `gradio_ask` function, which:

1. Handles image uploads
2. Processes text input with task prefixes
3. For identification tasks, converts drawn masks to bounding boxes
4. Adds messages to the conversation history

Sources: [demo_v2.py:411-451]()

### Response Generation

The model's response is generated and streamed through `gradio_stream_answer`, which:

1. Encodes the image if necessary
2. Streams the model's response token by token
3. Updates the UI as tokens are generated

Sources: [demo_v2.py:464-480]()

### Visualization

After the response is generated, `gradio_visualize` processes it to create visual output:

1. Parses the response to extract bounding box information
2. Applies the visualization to the image
3. Updates the UI with the visualized image

Sources: [demo_v2.py:483-495]()

## Implementation Details

### Conversation Management

The demo uses the `Conversation` class to manage dialogue history and format prompts for the model:

```mermaid
classDiagram
    class Conversation {
        +String system
        +List~String~ roles
        +List~List~String~~ messages
        +int offset
        +SeparatorStyle sep_style
        +String sep
        +String sep2
        +get_prompt()
        +append_message(role, message)
        +to_gradio_chatbot()
        +copy()
    }
    
    class Chat {
        +Model model
        +VisProcessor vis_processor
        +String device
        +StoppingCriteria stopping_criteria
        +ask(text, conv)
        +answer_prepare(conv, img_list, params)
        +answer(conv, img_list, params)
        +stream_answer(conv, img_list, params)
        +model_generate(args, kwargs)
        +encode_img(img_list)
        +upload_img(image, conv, img_list)
    }
    
    Conversation <-- Chat : uses
```

Sources: [minigpt4/conversation/conversation.py:23-93](), [minigpt4/conversation/conversation.py:139-232]()

### Bounding Box Processing

The demo includes specialized functions for processing and visualizing bounding boxes:

- `extract_substrings`: Extracts bounding box data from model output
- `is_overlapping`: Checks if two rectangles overlap
- `computeIoU`: Computes the Intersection over Union of two bounding boxes
- `mask2bbox`: Converts a mask to bounding box coordinates
- `visualize_all_bbox_together`: Renders bounding boxes and labels on images

Sources: [demo_v2.py:81-379]()

## User Interface Components

The Gradio interface provides several key components for interaction:

1. **Image Input**: Allows uploading and drawing on images with the sketch tool
2. **Text Input**: For entering queries with appropriate task prefixes
3. **Task Selection**: Shortcuts for different visual grounding modes
4. **Temperature Slider**: Controls the randomness of model outputs
5. **Results Display**: Shows text responses and visualized images
6. **Example Gallery**: Provides pre-configured examples of different tasks

Sources: [demo_v2.py:539-645]()

### Gradio Component Relationships

```mermaid
graph TD
    subgraph "UI Components"
        img["Image Component\nwith sketch tool"]
        txt["Text Input"]
        send["Send Button"]
        tasks["Task Shortcuts"]
        temp["Temperature Slider"]
        chat["Chatbot Component"]
        restart["Restart Button"]
        examples["Example Gallery"]
    end

    subgraph "Handler Functions"
        ask["gradio_ask()"]
        answer["gradio_stream_answer()"]
        viz["gradio_visualize()"]
        reset["gradio_reset()"]
        taskselect["gradio_taskselect()"]
        example["example_trigger()"]
        upload["image_upload_trigger()"]
    end

    img -->|"upload"| upload
    img -->|"draw for identify"| ask
    txt -->|"submit"| ask
    send -->|"click"| ask
    
    tasks -->|"select"| taskselect
    taskselect --> txt
    
    ask --> answer --> viz
    viz --> chat
    
    restart -->|"click"| reset
    reset --> img
    reset --> txt
    reset --> chat
    
    examples -->|"click"| example
    example --> img
    example --> txt
```

Sources: [demo_v2.py:539-645](), [demo_v2.py:615-645]()

## Example Workflows

### Grounding Workflow

1. User uploads an image
2. User enters "[grounding] describe this image in detail"
3. Model generates a detailed description with bounding boxes highlighting regions
4. Visualization is displayed with colored text matching bounding box colors

### Detection Workflow

1. User uploads an image
2. User enters "[detection] chairs" (or other objects)
3. Model identifies all instances of the specified objects
4. Visualization displays bounding boxes around all detected objects

### Referring Workflow

1. User uploads an image
2. User enters "[refer] the man on the left"
3. Model identifies the specific object being referred to
4. Visualization displays a bounding box around the referred object

### Identification Workflow

1. User uploads an image
2. User draws a bounding box on a region of interest
3. User enters "[identify] what is this"
4. Model identifies the content within the drawn region
5. Visualization displays the recognized region with a label

Sources: [demo_v2.py:496-618]()

## Conclusion

The Advanced Visual Grounding Demo provides a sophisticated interface for interacting with MiniGPT-v2's visual grounding capabilities. By supporting multiple modes of interaction—description, detection, referring, and identification—it enables users to explore the model's ability to connect language with specific regions in images. The demo's implementation combines careful processing of model outputs with effective visualization techniques to create an intuitive and informative user experience.

---

# Page: Running MiniGPT-4/v2

# Running MiniGPT-4/v2

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MiniGPT4_Train.md](MiniGPT4_Train.md)
- [README.md](README.md)
- [minigpt4/datasets/data_utils.py](minigpt4/datasets/data_utils.py)
- [minigpt4/runners/runner_base.py](minigpt4/runners/runner_base.py)
- [minigpt4/tasks/base_task.py](minigpt4/tasks/base_task.py)

</details>



This page provides practical guidance on running MiniGPT-4 and MiniGPT-v2 models for inference, training, and evaluation. For installation and setup instructions, see [Installation and Setup](#1.1). For detailed information about model architecture, see [Model Architecture](#2).

## Prerequisites

Before running MiniGPT-4/v2, ensure you have:

1. Completed the installation process from the repository
2. Downloaded appropriate LLM weights (Llama 2 Chat 7B, Vicuna V0 13B, or Vicuna V0 7B)
3. Downloaded the pretrained model checkpoints

## Running Inference with Pretrained Checkpoints

MiniGPT-4/v2 provides interactive demo interfaces for easy model inference using pretrained checkpoints. 

### Setting Up Model Checkpoints

1. Download the appropriate checkpoint for your desired model:

| Model | Checkpoint Link |
|-------|----------------|
| MiniGPT-v2 (Stage 2) | [Download](https://drive.google.com/file/d/1Vi_E7ZtZXRAQcyz4f8E6LtLh2UXABCmu/view?usp=sharing) |
| MiniGPT-v2 (Stage 3) | [Download](https://drive.google.com/file/d/1HkoUUrjzFGn33cSiUkI-KcT-zysCynAz/view?usp=sharing) |
| MiniGPT-v2 (Demo) | [Download](https://drive.google.com/file/d/1aVbfW7nkCSYx99_vCRyP1sOlQiWVSnAl/view?usp=sharing) |
| MiniGPT-4 (Vicuna 13B) | [Download](https://drive.google.com/file/d/1a4zLvaiDBr-36pasffmgpvH5P7CKmpze/view?usp=share_link) |
| MiniGPT-4 (Vicuna 7B) | [Download](https://drive.google.com/file/d/1RY9jV0dyqLX-o38LrumkKRh6Jtaop58R/view?usp=sharing) |
| MiniGPT-4 (LLaMA-2 7B) | [Download](https://drive.google.com/file/d/11nAPjEok8eAGGEG1N2vXo3kBLCg0WgUk/view?usp=sharing) |

2. Configure the model checkpoint path in the appropriate evaluation config file:
   - For MiniGPT-v2: [eval_configs/minigptv2_eval.yaml:8]()
   - For MiniGPT-4 (Vicuna): [eval_configs/minigpt4_eval.yaml:8]()
   - For MiniGPT-4 (LLama2): [eval_configs/minigpt4_llama2_eval.yaml:8]()

### Launching Demo Interface

To start the interactive demo interface:

#### For MiniGPT-v2:
```bash
python demo_v2.py --cfg-path eval_configs/minigptv2_eval.yaml --gpu-id 0
```

#### For MiniGPT-4 (Vicuna version):
```bash
python demo.py --cfg-path eval_configs/minigpt4_eval.yaml --gpu-id 0
```

#### For MiniGPT-4 (Llama2 version):
```bash
python demo.py --cfg-path eval_configs/minigpt4_llama2_eval.yaml --gpu-id 0
```

### Memory Optimization

By default, the models load in 8-bit precision to save GPU memory:
- 13B LLM requires approximately 23GB GPU memory
- 7B LLM requires approximately 11.5GB GPU memory

For more powerful GPUs, you can run the model in 16-bit by setting `low_resource` to `False` in the relevant config file:
- MiniGPT-v2: [eval_configs/minigptv2_eval.yaml:6]()
- MiniGPT-4 (Llama2): [eval_configs/minigpt4_llama2_eval.yaml:6]()
- MiniGPT-4 (Vicuna): [eval_configs/minigpt4_eval.yaml:6]()

Sources: [README.md:135-161]()

## Inference Processing Flow

The following diagram illustrates the inference flow when running the demo:

```mermaid
flowchart TD
    subgraph Input["Input Processing"]
        UserInput["User Input (Text)"]
        ImageUpload["Image Upload"]
        ImgProcess["Image Processing
        - Resize
        - Normalize"]
    end
    
    subgraph Model["Model Pipeline"]
        VisionEncoder["Vision Encoder
        (EVA-ViT)"]
        VisualFeatures["Visual Features"]
        Projection["Visual-Language Projection
        (Q-Former or Direct)"]
        LLM["Large Language Model
        (Vicuna/Llama2)"]
    end
    
    subgraph Output["Response Generation"]
        TextGen["Text Generation"]
        Visualization["Visual Grounding
        (MiniGPT-v2 only)"]
        Response["Final Response"]
    end
    
    UserInput --> LLM
    ImageUpload --> ImgProcess
    ImgProcess --> VisionEncoder
    VisionEncoder --> VisualFeatures
    VisualFeatures --> Projection
    Projection --> LLM
    LLM --> TextGen
    TextGen --> Response
    TextGen --> Visualization
    Visualization --> Response
```

Sources: [README.md:50-67]()

## Demo Architecture

The demo interface architecture shows how the different components interact:

```mermaid
flowchart TD
    subgraph UI["User Interface"]
        GradioInterface["Gradio Web Interface"]
        ImageUploader["Image Uploader"]
        ChatHistory["Chat History"]
    end
    
    subgraph Backend["Backend Processing"]
        ModelLoader["Model Loader
        - load_checkpoint()"]
        ChatProcessor["Chat Processor
        - ask()
        - answer()"]
        VisualProcessor["Visual Processor
        - encode_img()
        - visualize_bbox()"]
    end
    
    subgraph ModelComponents["Model Components"]
        ConfigManager["Config Manager
        (YAML files)"]
        ModelInstance["MiniGPT-4/v2 Model
        - generate()
        - prompt_wrap()"]
        Conversation["Conversation Manager
        - append_message()
        - get_prompt()"]
    end
    
    GradioInterface <--> ImageUploader
    GradioInterface <--> ChatHistory
    ImageUploader --> VisualProcessor
    ChatHistory <--> Conversation
    VisualProcessor --> ModelInstance
    ChatProcessor <--> ModelInstance
    ModelLoader --> ModelInstance
    ConfigManager --> ModelLoader
    Conversation --> ChatProcessor
```

Sources: [README.md:135-146]()

## Training MiniGPT-4/v2

MiniGPT-4 and MiniGPT-v2 require multi-stage training processes to achieve optimal performance.

### Training Stages for MiniGPT-4

MiniGPT-4 training involves two stages:

1. **Pretraining Stage (Stage 1)**: Aligns visual features with language models using large datasets (LAION and CC-SBU)
2. **Finetuning Stage (Stage 2)**: Further aligns the model using high-quality conversation data

#### Running Stage 1 Training

```bash
torchrun --nproc-per-node NUM_GPU train.py --cfg-path train_configs/minigpt4_stage1_pretrain.yaml
```

#### Running Stage 2 Training

```bash
torchrun --nproc-per-node NUM_GPU train.py --cfg-path train_configs/minigpt4_stage2_finetune.yaml
```

Before running Stage 2, make sure to update the checkpoint path in the configuration file to point to the Stage 1 checkpoint.

Sources: [MiniGPT4_Train.md:1-41]()

### Training Pipeline Architecture

The following diagram illustrates the training workflow:

```mermaid
flowchart TD
    subgraph Config["Configuration Setup"]
        TrainCfg["Training Config YAML"]
        ModelCfg["Model Config"]
        DatasetCfg["Dataset Config"]
    end
    
    subgraph Execution["Execution Flow"]
        TrainScript["train.py"]
        RunnerBase["RunnerBase Class
        - train()
        - train_epoch()
        - eval_epoch()"]
        Task["BaseTask
        - train_step()
        - valid_step()"]
    end
    
    subgraph Components["System Components"]
        Model["MiniGPT-4/v2 Model"]
        Optimizer["Optimizer"]
        LrScheduler["Learning Rate Scheduler"]
        DataLoader["Data Loaders"]
        Checkpoint["Checkpoint Management"]
    end
    
    TrainCfg --> TrainScript
    ModelCfg --> Model
    DatasetCfg --> DataLoader
    
    TrainScript --> RunnerBase
    RunnerBase --> Task
    Task --> Model
    
    RunnerBase --> Optimizer
    RunnerBase --> LrScheduler
    RunnerBase --> DataLoader
    RunnerBase --> Checkpoint
```

Sources: [minigpt4/runners/runner_base.py:37-48](), [minigpt4/tasks/base_task.py:19-36]()

### Important Training Parameters

Key training parameters for MiniGPT-4/v2 include:

| Parameter | Description | Location |
|-----------|-------------|----------|
| `max_epoch` | Maximum number of training epochs | train_configs/*.yaml |
| `init_lr` | Initial learning rate | train_configs/*.yaml |
| `min_lr` | Minimum learning rate | train_configs/*.yaml |
| `weight_decay` | Weight decay parameter | train_configs/*.yaml |
| `batch_size` | Training batch size | train_configs/*.yaml |
| `accum_grad_iters` | Gradient accumulation steps | train_configs/*.yaml |

Sources: [minigpt4/runners/runner_base.py:276-299]()

## Evaluation

Evaluation of MiniGPT-4/v2 can be performed on various datasets to assess model performance.

### Running Evaluation

For MiniGPT-v2 evaluation:
```bash
# Refer to eval_scripts/EVAL_README.md for specific evaluation commands
```

The evaluation process is handled by the `eval_epoch` method in the `RunnerBase` class, which:
1. Loads the model checkpoint
2. Initializes evaluation datasets
3. Executes the evaluation loop
4. Calculates evaluation metrics

Sources: [minigpt4/runners/runner_base.py:449-482](), [README.md:171-173]()

### Evaluation Data Flow

```mermaid
flowchart TD
    subgraph Input["Evaluation Input"]
        EvalConfig["Evaluation Config"]
        ModelCheckpoint["Model Checkpoint"]
        EvalDatasets["Evaluation Datasets
        - VQA
        - RefCOCO
        - Others"]
    end
    
    subgraph Process["Evaluation Process"]
        ModelLoad["Load Model"]
        DataLoad["Load Evaluation Data"]
        Evaluate["Run Evaluation
        - eval_epoch()
        - task.evaluation()"]
    end
    
    subgraph Output["Evaluation Output"]
        Metrics["Compute Metrics"]
        Results["Save Results
        - JSON format"]
    end
    
    EvalConfig --> ModelLoad
    EvalConfig --> DataLoad
    ModelCheckpoint --> ModelLoad
    EvalDatasets --> DataLoad
    
    ModelLoad --> Evaluate
    DataLoad --> Evaluate
    Evaluate --> Metrics
    Metrics --> Results
```

Sources: [minigpt4/runners/runner_base.py:422-432]()

## Dataset Processing Pipeline

MiniGPT-4/v2 relies on a flexible dataset management system to handle different data sources:

```mermaid
flowchart TD
    subgraph Config["Dataset Configuration"]
        DatasetYAML["Dataset YAML Configs"]
        EnvVars["Environment Variables"]
    end
    
    subgraph Registry["Registry System"]
        BuilderRegistry["Dataset Builder Registry"]
        DatasetDict["Dataset Dictionary"]
    end
    
    subgraph Processing["Data Processing"]
        DataBuilder["Dataset Builder
        - build_datasets()"]
        Processors["Data Processors
        - vis_processor
        - text_processor"]
        Samplers["Data Samplers"]
        DataLoader["DataLoader Creation"]
    end
    
    DatasetYAML --> BuilderRegistry
    EnvVars --> DatasetYAML
    BuilderRegistry --> DataBuilder
    DataBuilder --> Processors
    DataBuilder --> DatasetDict
    DatasetDict --> DataLoader
    Samplers --> DataLoader
```

Sources: [minigpt4/datasets/data_utils.py:33-198]()

## Common Issues and Solutions

When running MiniGPT-4/v2, you might encounter these common issues:

1. **GPU Memory Issues**: 
   - Solution: Set `low_resource` to `True` in config files to use 8-bit quantization
   - For MiniGPT-v2: [eval_configs/minigptv2_eval.yaml:6]()
   - For MiniGPT-4: [eval_configs/minigpt4_eval.yaml:6]() or [eval_configs/minigpt4_llama2_eval.yaml:6]()

2. **Checkpoint Loading Failures**:
   - Solution: Ensure the checkpoint path is correctly specified in the evaluation config file
   - Check that the model architecture in the config matches the checkpoint

3. **Training Dataset Access Issues**:
   - Solution: Verify environment variables for dataset paths are correctly set
   - Refer to dataset preparation instructions in the repository

Sources: [README.md:152-160]()

## Conclusion

This guide covered how to run inference, training, and evaluation with MiniGPT-4/v2. For more detailed information about specific components, refer to the following wiki pages:

- [Model Architecture](#2) for details on model structure
- [Training Pipeline](#3) for in-depth information on training
- [Evaluation System](#5) for comprehensive evaluation details
- [Demo and Interactive Interface](#6) for more on the user interface

---

# Page: Inference and Generation

# Inference and Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MiniGPT4_Train.md](MiniGPT4_Train.md)
- [README.md](README.md)
- [eval_configs/minigptv2_eval.yaml](eval_configs/minigptv2_eval.yaml)
- [minigpt4/common/dist_utils.py](minigpt4/common/dist_utils.py)
- [minigpt4/configs/models/minigpt_v2.yaml](minigpt4/configs/models/minigpt_v2.yaml)
- [minigpt4/datasets/datasets/cc_sbu_dataset.py](minigpt4/datasets/datasets/cc_sbu_dataset.py)
- [minigpt4/datasets/datasets/laion_dataset.py](minigpt4/datasets/datasets/laion_dataset.py)
- [minigpt4/models/minigpt_base.py](minigpt4/models/minigpt_base.py)

</details>



This page explains how to use MiniGPT-4 and MiniGPT-v2 for inference and text generation in response to image-text inputs. It covers the internal generation pipeline, configuration options, and practical usage examples. For information about training the models, see [Training Pipeline](#3), and for evaluation methods, see [Evaluation System](#5).

## Core Generation Pipeline

The MiniGPT-4/v2 generation process follows a multi-step pipeline that converts images and prompts into coherent text responses:

```mermaid
flowchart TD
    subgraph Input
        Image["Image Input"]
        Prompt["Text Prompt"]
    end

    subgraph Processing["Embedding Processing"]
        ImgEncode["encode_img()
        - Visual encoding
        - Feature extraction"]
        
        ContextEmb["get_context_emb()
        - Combines text and image embeddings
        - Handles image placeholders"]
    end

    subgraph Generation["Text Generation"]
        LLMGen["llama_model.generate()
        - Token generation
        - Beam search/sampling"]
        
        PostProc["Post-processing
        - Special token removal
        - Instruction formatting"]
    end

    subgraph Output
        Response["Generated Text Response"]
    end

    Image --> ImgEncode
    Prompt --> ContextEmb
    ImgEncode --> ContextEmb
    ContextEmb --> LLMGen
    LLMGen --> PostProc
    PostProc --> Response
```

Sources: [minigpt4/models/minigpt_base.py:317-391]()

### Key Components

1. **Image Encoding**: Images are processed through the vision encoder (EVA-ViT) to produce visual feature embeddings.

2. **Context Creation**: The `get_context_emb` method merges text prompts with image embeddings by splitting the prompt at `<ImageHere>` placeholders and interleaving image embeddings.

3. **Text Generation**: The prepared embeddings are passed to the large language model (Vicuna/Llama2) for text generation.

4. **Post-processing**: Generated tokens are decoded and cleaned by removing special tokens and extracting the meaningful response content.

The main generation logic is implemented in the `generate` method of `MiniGPTBase`, which is inherited by both MiniGPT-4 and MiniGPT-v2 implementations.

Sources: [minigpt4/models/minigpt_base.py:68-81](), [minigpt4/models/minigpt_base.py:317-391]()

## Generation Parameters

MiniGPT-4/v2 offers several parameters to control the generation process:

| Parameter | Description | Default | Effect |
|-----------|-------------|---------|--------|
| `num_beams` | Number of beams for beam search | 1 | Higher values produce more diverse outputs but slower generation |
| `max_new_tokens` | Maximum number of tokens to generate | 20 | Controls response length |
| `min_length` | Minimum number of tokens to generate | 1 | Ensures responses aren't too short |
| `top_p` | Nucleus sampling probability threshold | 0.9 | Controls randomness of generation |
| `repetition_penalty` | Penalty for repeating tokens | 1 | Higher values discourage repetition |
| `length_penalty` | Penalty for longer sequences | 1 | Higher values favor shorter responses |
| `temperature` | Sampling temperature | 1 | Higher values increase randomness |
| `do_sample` | Whether to use sampling instead of greedy decoding | False | Enables more creative responses |

Sources: [minigpt4/models/minigpt_base.py:317-330]()

## Running Inference

### Basic Usage with Demo Scripts

MiniGPT-4/v2 provides demo scripts that allow interactive inference through a Gradio interface:

For MiniGPT-v2:
```bash
python demo_v2.py --cfg-path eval_configs/minigptv2_eval.yaml --gpu-id 0
```

For MiniGPT-4 (Vicuna version):
```bash
python demo.py --cfg-path eval_configs/minigpt4_eval.yaml --gpu-id 0
```

For MiniGPT-4 (Llama2 version):
```bash
python demo.py --cfg-path eval_configs/minigpt4_llama2_eval.yaml --gpu-id 0
```

Sources: [README.md:136-150]()

### Configuration Management

The inference process is controlled through YAML configuration files. Key configuration parameters include:

```mermaid
flowchart TD
    subgraph "Configuration Parameters"
        ModelArch["model.arch
        - minigpt_v2
        - minigpt4_vicuna
        - minigpt4_llama2"]
        
        ResourceCfg["Resource Management
        - low_resource (8-bit mode)
        - vit_precision"]
        
        GenSettings["Generation Settings
        - max_txt_len
        - end_sym
        - prompt_template"]
        
        ModelPath["Model Loading
        - ckpt (checkpoint path)
        - llama_model (LLM path)"]
        
        LoRAConfig["LoRA Configuration
        - lora_r
        - lora_alpha"]
    end
    
    ModelArch --> ModelInit["Model Initialization"]
    ResourceCfg --> ModelInit
    ModelPath --> ModelInit
    LoRAConfig --> ModelInit
    
    ModelInit --> GenProcess["Generation Process"]
    GenSettings --> GenProcess
```

Sources: [eval_configs/minigptv2_eval.yaml:1-24](), [minigpt4/configs/models/minigpt_v2.yaml:1-31]()

### Memory Optimization

The models can operate in different resource modes:

- **Low Resource Mode** (default): Models are loaded in 8-bit precision, requiring approximately:
  - 11.5GB GPU memory for 7B LLM
  - 23GB GPU memory for 13B LLM

- **High Performance Mode**: For more powerful GPUs, set `low_resource` to `False` in the config file to run in 16-bit precision for better quality at the cost of higher memory usage.

Sources: [README.md:153-160]()

## Programmatic Inference

Beyond the demo interface, you can use MiniGPT-4/v2 programmatically for inference in Python applications:

```python
# Example of programmatic inference
from minigpt4.models import load_model
from PIL import Image

# Load model
model = load_model("path/to/config.yaml", "path/to/checkpoint")

# Prepare inputs
image = Image.open("image.jpg").convert("RGB")
prompt = "What can you see in this image?"

# Generate response
response = model.generate(
    images=[image], 
    texts=[prompt],
    max_new_tokens=100,
    temperature=0.7
)
```

The `generate` method accepts the parameters listed in the Generation Parameters section above to customize the generation behavior for specific use cases.

Sources: [minigpt4/models/minigpt_base.py:317-391]()

## Advanced Features

### Multiple-Choice Selection

MiniGPT-4/v2 includes a `multi_select` method that can evaluate multiple candidate answers and rank them based on their likelihood:

```mermaid
flowchart TD
    subgraph Input
        Image["Image Input"]
        Prompt["Text Prompt"]
        Answers["Candidate Answers Array"]
    end
    
    subgraph Processing
        ModelFwd["Forward Pass
        For each candidate answer"]
        LossCalc["Calculate Loss for Each Answer"]
        Ranking["Sort by Loss Score"]
    end
    
    subgraph Output
        RankedAnswers["Ranked Answer Indices"]
    end
    
    Image --> ModelFwd
    Prompt --> ModelFwd
    Answers --> ModelFwd
    ModelFwd --> LossCalc
    LossCalc --> Ranking
    Ranking --> RankedAnswers
```

This feature is particularly useful for VQA (Visual Question Answering) tasks, where selecting from a predefined set of answers is required.

Sources: [minigpt4/models/minigpt_base.py:393-410]()

### Visual Grounding in MiniGPT-v2

MiniGPT-v2 extends the core functionality with enhanced visual grounding capabilities, allowing it to:

1. Identify and refer to specific objects in images
2. Generate bounding boxes around referenced objects
3. Provide more detailed visual descriptions

These capabilities are accessible through the enhanced `demo_v2.py` interface, which provides visualization tools for bounding boxes and object references.

Sources: [README.md:136-138]()

## Internal Embedding Process

Understanding how text and image embeddings are combined is crucial to comprehending the generation process:

```mermaid
flowchart LR
    subgraph TextProcessing["Text Processing"]
        TextInput["Text Input"]
        TokenSplit["Split at <ImageHere>"]
        TextTokenize["Tokenize Text Segments"]
        TextEmbed["embed_tokens()"]
    end
    
    subgraph ImageProcessing["Image Processing"]
        ImageInput["Image Input"]
        VisualEncode["visual_encoder()"]
        ImgEmbed["Image Embeddings"]
    end
    
    subgraph Combination["Embedding Combination"]
        Interleave["Interleave Text and Image Embeddings"]
        ConcatEmb["Concatenate Combined Embeddings"]
        AttentionMask["Create Attention Mask"]
    end
    
    TextInput --> TokenSplit
    TokenSplit --> TextTokenize
    TextTokenize --> TextEmbed
    
    ImageInput --> VisualEncode
    VisualEncode --> ImgEmbed
    
    TextEmbed --> Interleave
    ImgEmbed --> Interleave
    Interleave --> ConcatEmb
    ConcatEmb --> AttentionMask
    
    AttentionMask --> FinalEmb["Final Combined Embeddings"]
```

This process occurs in the `get_context_emb` and `prompt_wrap` methods of the `MiniGPTBase` class.

Sources: [minigpt4/models/minigpt_base.py:68-135]()

## Practical Considerations

When using MiniGPT-4/v2 for inference:

1. **GPU Memory Management**: Consider using 8-bit precision (default) if GPU memory is limited.

2. **Prompt Engineering**: The quality of generated responses can be significantly affected by prompt design. The default prompt template can be customized in the configuration files.

3. **Generation Parameters**: Adjust parameters like `temperature` and `top_p` to control the trade-off between deterministic and creative responses.

4. **Batch Processing**: The model supports batch processing of multiple images, but be mindful of memory constraints.

5. **Checkpoint Selection**:
   - Stage 1 checkpoints tend to generate incomplete and repetitive text
   - Stage 2/3 checkpoints (especially MiniGPT-v2) provide more coherent and contextually relevant responses

Sources: [README.md:110-127](), [MiniGPT4_Train.md:20-23]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval_configs/minigpt4_eval.yaml](eval_configs/minigpt4_eval.yaml)
- [eval_configs/minigpt4_llama2_eval.yaml](eval_configs/minigpt4_llama2_eval.yaml)
- [minigpt4/common/config.py](minigpt4/common/config.py)
- [minigpt4/configs/models/minigpt4_llama2.yaml](minigpt4/configs/models/minigpt4_llama2.yaml)
- [minigpt4/configs/models/minigpt4_vicuna0.yaml](minigpt4/configs/models/minigpt4_vicuna0.yaml)
- [minigpt4/datasets/builders/image_text_pair_builder.py](minigpt4/datasets/builders/image_text_pair_builder.py)
- [minigpt4/models/base_model.py](minigpt4/models/base_model.py)
- [train.py](train.py)
- [train_configs/minigpt4_llama2_stage1_pretrain.yaml](train_configs/minigpt4_llama2_stage1_pretrain.yaml)
- [train_configs/minigpt4_llama2_stage2_finetune.yaml](train_configs/minigpt4_llama2_stage2_finetune.yaml)
- [train_configs/minigpt4_stage1_pretrain.yaml](train_configs/minigpt4_stage1_pretrain.yaml)
- [train_configs/minigpt4_stage2_finetune.yaml](train_configs/minigpt4_stage2_finetune.yaml)

</details>



The MiniGPT-4 configuration system provides a structured, hierarchical approach to configure all aspects of the model, training pipeline, and evaluation process. This page explains how the configuration system works, its structure, and how it's used throughout the codebase.

For information about running models with specific configurations, see [Running MiniGPT-4/v2](#7.1).

## Configuration Architecture

The configuration system in MiniGPT-4 follows a hierarchical structure that allows for flexible customization while maintaining sensible defaults. It combines configuration from multiple sources, with each higher level able to override settings from lower levels.

```mermaid
graph TD
    subgraph "Configuration Sources"
        CMDL["Command Line Options"]
        USER["User YAML Config"]
        DEFAULT["Default YAML Configs"]
    end
    
    subgraph "Configuration Loading"
        CONFIG["Config Class"]
        REGISTRY["Registry"]
    end
    
    subgraph "Configuration Components"
        MODEL["Model Config"]
        DATASET["Dataset Config"]
        RUNNER["Runner Config"]
        EVAL["Evaluation Config"]
    end
    
    subgraph "System Usage"
        MODELOBJ["Model Initialization"]
        DATASETOBJ["Dataset Building"]
        RUNNEROBJ["Runner Setup"]
        EVALUATION["Evaluation Process"]
    end
    
    CMDL -->|"--options"| CONFIG
    USER -->|"--cfg-path"| CONFIG
    DEFAULT --> CONFIG
    
    CONFIG --> MODEL
    CONFIG --> DATASET
    CONFIG --> RUNNER
    CONFIG --> EVAL
    
    REGISTRY <--> CONFIG
    
    MODEL --> MODELOBJ
    DATASET --> DATASETOBJ
    RUNNER --> RUNNEROBJ
    EVAL --> EVALUATION
```

Sources: [minigpt4/common/config.py:1-196](), [train.py:36-49]()

## Configuration Class and Loading Process

The primary class responsible for configuration management is `Config` in `minigpt4/common/config.py`. This class:

1. Loads the configuration YAML file specified via `--cfg-path`
2. Applies any command-line overrides specified via `--options`
3. Builds and merges model, dataset, and runner configurations
4. Validates the configuration through type and value checking

```mermaid
classDiagram
    class Config {
        +__init__(args)
        +get_config()
        +build_model_config(config)
        +build_dataset_config(config)
        +build_runner_config(config)
        +build_evaluation_dataset_config(config)
        +run_cfg
        +datasets_cfg
        +model_cfg
        +pretty_print()
        +to_dict()
    }
    
    class ConfigValidator {
        +add_argument(name, choices, type, help)
        +validate(config)
        +format_help()
        +print_help()
    }
    
    Config --> ConfigValidator : uses for validation
```

Configuration loading follows this process:

1. `train.py` parses command-line arguments using `argparse`
2. The `Config` class is instantiated with these arguments
3. The main YAML config is loaded using OmegaConf
4. Model, dataset, and runner configurations are built and merged
5. User-provided options override any existing settings
6. The final configuration is made available through property getters

Sources: [minigpt4/common/config.py:16-196](), [train.py:78-80]()

## Configuration Hierarchy and Structure

The configuration system follows a hierarchical structure:

### 1. Default Model Configurations
Located in `minigpt4/configs/models/`, these define the basic model architecture:
- `minigpt4_vicuna0.yaml` - Configuration for MiniGPT-4 with Vicuna
- `minigpt4_llama2.yaml` - Configuration for MiniGPT-4 with Llama2

### 2. Training Configurations
Located in `train_configs/`, these define training parameters:
- `minigpt4_stage1_pretrain.yaml` - Configuration for stage 1 pretraining
- `minigpt4_stage2_finetune.yaml` - Configuration for stage 2 fine-tuning

### 3. Evaluation Configurations
Located in `eval_configs/`, these define evaluation settings:
- `minigpt4_eval.yaml` - Basic evaluation configuration
- `minigpt4_llama2_eval.yaml` - Evaluation specific to Llama2 models

All configuration files follow a consistent YAML structure with three main sections:

```yaml
model:                # Model-specific configurations
  arch: minigpt4      # Model architecture
  model_type: ...     # Model type (pretrain_vicuna0, pretrain_llama2, etc.)
  # Other model parameters...

datasets:             # Dataset configurations
  dataset_name:       # Name of the dataset
    batch_size: ...   # Batch size
    vis_processor:    # Visual processor settings
      train: ...
    text_processor:   # Text processor settings
      train: ...
    # Other dataset parameters...

run:                  # Runner configurations
  task: ...           # Task type
  lr_sched: ...       # Learning rate scheduler
  # Other training/evaluation parameters...
```

Sources: [eval_configs/minigpt4_eval.yaml:1-23](), [train_configs/minigpt4_stage1_pretrain.yaml:1-58](), [minigpt4/configs/models/minigpt4_vicuna0.yaml:1-33]()

## Configuration Registry System

MiniGPT-4 uses a registry system to dynamically load model classes, dataset builders, and other components based on configuration values. This allows for flexible architecture without hardcoded dependencies.

The key registry interactions in the configuration system:

1. **Model Registration**: Models are registered with `registry.register_model_class` and retrieved using the `arch` field
2. **Dataset Registration**: Dataset builders are registered with `registry.register_builder` and retrieved using dataset names
3. **Task Registration**: Tasks are registered and retrieved based on the task name defined in configurations

This architecture allows the configuration system to dynamically instantiate the appropriate classes based on configuration values.

Example of model class retrieval from registry:
```python
model_cls = registry.get_model_class(model.arch)
model_config_path = model_cls.default_config_path(model_type=model_type)
```

Example of dataset builder retrieval:
```python
builder_cls = registry.get_builder_class(dataset_name)
dataset_config_path = builder_cls.default_config_path(type=dataset_config_type)
```

Sources: [minigpt4/common/config.py:62-82](), [minigpt4/common/config.py:98-106]()

## Model Configuration

Model configuration defines the architecture and parameters for MiniGPT-4/v2. The configuration includes:

1. **Architecture specification** (`arch`): Identifies the model architecture (e.g., "minigpt4")
2. **Model type** (`model_type`): Specifies the variant (e.g., "pretrain_vicuna0", "pretrain_llama2")
3. **Vision encoder settings**: Configurations for the vision component
4. **Language model settings**: Configurations for the language model component
5. **Checkpoint loading**: Paths to pretrained or finetuned model checkpoints

The `BaseModel` class uses these configurations to initialize the appropriate model components and load checkpoints:

```mermaid
graph TD
    subgraph "Model Configuration"
        ARCH["model.arch"]
        TYPE["model.model_type"]
        VIT["Vision Encoder Config"]
        LLM["Language Model Config"]
        CKPT["Checkpoint Paths"]
    end
    
    subgraph "Model Initialization"
        BASE["BaseModel"]
        FROM["from_pretrained()"]
        LOAD["load_checkpoint()"]
        INIT_VIT["init_vision_encoder()"]
        INIT_LLM["init_llm()"]
    end
    
    ARCH --> BASE
    TYPE --> FROM
    VIT --> INIT_VIT
    LLM --> INIT_LLM
    CKPT --> LOAD
    
    FROM --> BASE
    INIT_VIT --> BASE
    INIT_LLM --> BASE
    LOAD --> BASE
```

Example model configuration from `minigpt4_vicuna0.yaml`:
```yaml
model:
  arch: minigpt4
  image_size: 224
  drop_path_rate: 0
  use_grad_checkpoint: False
  vit_precision: "fp16"
  freeze_vit: True
  freeze_qformer: True
  num_query_token: 32
  llama_model: "path/to/vicuna/model"
```

Sources: [minigpt4/models/base_model.py:30-228](), [minigpt4/configs/models/minigpt4_vicuna0.yaml:1-33](), [minigpt4/configs/models/minigpt4_llama2.yaml:1-30]()

## Dataset Configuration

Dataset configuration defines the datasets used for training and evaluation, including:

1. **Dataset names**: Identifies which datasets to use
2. **Batch sizes**: Specifies batch sizes for training and evaluation
3. **Visual processors**: Configurations for processing images
4. **Text processors**: Configurations for processing text
5. **Sampling ratios**: Balancing between different datasets
6. **Data paths**: Locations of datasets

The dataset configuration is organized by dataset name, with each dataset having its own configuration section:

```yaml
datasets:
  laion:  # Dataset name
    batch_size: 64
    vis_processor:
      train:
        name: "blip2_image_train"
        image_size: 224
    text_processor:
      train:
        name: "blip_caption"
    sample_ratio: 115
  cc_sbu:  # Another dataset
    batch_size: 64
    # Other settings...
```

Each dataset is registered with the registry system through `register_builder` decorators, allowing dynamic loading based on configuration names:

```python
@registry.register_builder("refcoco")
class RefCOCOBuilder(AllRefCOCOBuilder):
    train_dataset_cls = ReferCOCODataset
    DATASET_CONFIG_DICT = {
        "default": "configs/datasets/coco_bbox/refcoco.yaml",
    }
```

Sources: [minigpt4/datasets/builders/image_text_pair_builder.py:23-536](), [train_configs/minigpt4_stage1_pretrain.yaml:6-26]()

## Training and Evaluation Configuration

The `run` section of configuration files specifies parameters for training and evaluation:

### Training Configuration Parameters

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `task` | The training task | `"image_text_pretrain"` |
| `lr_sched` | Learning rate scheduler | `"linear_warmup_cosine_lr"` |
| `init_lr` | Initial learning rate | `1e-4` |
| `min_lr` | Minimum learning rate | `8e-5` |
| `warmup_lr` | Starting learning rate for warmup | `1e-6` |
| `weight_decay` | Weight decay rate | `0.05` |
| `max_epoch` | Maximum number of epochs | `4` |
| `warmup_steps` | Number of warmup steps | `5000` |
| `output_dir` | Output directory | `"output/minigpt4_stage1_pretrain"` |
| `distributed` | Whether to use distributed training | `True` |

Example training configuration from `minigpt4_stage1_pretrain.yaml`:
```yaml
run:
  task: image_text_pretrain
  lr_sched: "linear_warmup_cosine_lr"
  init_lr: 1e-4
  min_lr: 8e-5
  warmup_lr: 1e-6
  weight_decay: 0.05
  max_epoch: 4
  num_workers: 4
  warmup_steps: 5000
  iters_per_epoch: 5000
  seed: 42
  output_dir: "output/minigpt4_stage1_pretrain"
  amp: True
  resume_ckpt_path: null
  evaluate: False 
  train_splits: ["train"]
  device: "cuda"
  world_size: 1
  dist_url: "env://"
  distributed: True
```

### Evaluation Configuration Parameters

Evaluation configurations are simpler and focus on model loading and inference:

```yaml
model:
  arch: minigpt4
  model_type: pretrain_vicuna0
  max_txt_len: 160
  end_sym: "###"
  low_resource: True
  prompt_template: '###Human: {} ###Assistant: '
  ckpt: 'path/to/pretrained/checkpoint'

datasets:
  cc_sbu_align:
    vis_processor:
      train:
        name: "blip2_image_eval"
        image_size: 224
    text_processor:
      train:
        name: "blip_caption"

run:
  task: image_text_pretrain
```

Sources: [train_configs/minigpt4_stage1_pretrain.yaml:29-58](), [eval_configs/minigpt4_eval.yaml:1-23]()

## Configuration Validation

MiniGPT-4 implements a configuration validation system through the `ConfigValidator` class. This ensures configurations are valid before execution:

1. **Type checking**: Ensures settings have the correct data type
2. **Value validation**: Checks that values are within expected ranges or choices
3. **Required settings**: Verifies that required settings are present

The validator is initialized with supported arguments and their expected types, valid choices, and help messages:

```python
validator.add_argument(
    "lr_sched",
    type=str,
    choices=lr_scheds_choices,
    help="Learning rate scheduler to use, from {}".format(lr_scheds_choices),
)
```

When the configuration is loaded, the validator checks all settings against these definitions and raises errors for invalid configurations.

Sources: [minigpt4/common/config.py:201-496]()

## Using the Configuration System

### Command-Line Configuration

To use the configuration system, you specify a configuration file path and optional overrides:

```bash
python train.py --cfg-path train_configs/minigpt4_stage1_pretrain.yaml --options model.model_type=pretrain_llama2
```

This loads the specified configuration file and overrides the `model.model_type` setting with the value `pretrain_llama2`.

### Accessing Configuration Values

In code, configuration values are accessed through the `Config` object:

```python
# Get the entire configuration
config = cfg.get_config()

# Get specific configuration sections
run_cfg = cfg.run_cfg
model_cfg = cfg.model_cfg
datasets_cfg = cfg.datasets_cfg

# Access individual settings
output_dir = run_cfg.output_dir
model_type = model_cfg.model_type
```

### Configuration for Different Stages

MiniGPT-4 uses different configurations for different stages:

1. **Stage 1 (Pretraining)**: Uses `minigpt4_stage1_pretrain.yaml` with LAION and CC_SBU datasets
2. **Stage 2 (Fine-tuning)**: Uses `minigpt4_stage2_finetune.yaml` with high-quality instruction data
3. **Evaluation**: Uses `minigpt4_eval.yaml` for inference and evaluation

Sources: [train.py:78-86](), [train_configs/minigpt4_stage1_pretrain.yaml:1-58](), [train_configs/minigpt4_stage2_finetune.yaml:1-52]()

## Configuration Examples

### Stage 1 Pretraining Configuration

```yaml
model:
  arch: minigpt4
  model_type: pretrain_vicuna0  # or pretrain_llama2

datasets:
  laion:
    batch_size: 64
    vis_processor:
      train:
        name: "blip2_image_train"
        image_size: 224
    text_processor:
      train:
        name: "blip_caption"
    sample_ratio: 115
  cc_sbu:
    batch_size: 64
    vis_processor:
      train:
        name: "blip2_image_train"
        image_size: 224
    text_processor:
      train:
        name: "blip_caption"
    sample_ratio: 14

run:
  task: image_text_pretrain
  lr_sched: "linear_warmup_cosine_lr"
  init_lr: 1e-4
  min_lr: 8e-5
  warmup_lr: 1e-6
  weight_decay: 0.05
  max_epoch: 4
  warmup_steps: 5000
  output_dir: "output/minigpt4_stage1_pretrain"
```

### Stage 2 Fine-tuning Configuration

```yaml
model:
  arch: minigpt4
  model_type: pretrain_vicuna0
  max_txt_len: 160
  end_sym: "###"  # or "</s>" for Llama2
  prompt_path: "prompts/alignment.txt"
  prompt_template: '###Human: {} ###Assistant: '  # or '[INST] {} [/INST] ' for Llama2
  ckpt: '/path/to/stage1/checkpoint/'

datasets:
  cc_sbu_align:
    batch_size: 12
    vis_processor:
      train:
        name: "blip2_image_train"
        image_size: 224
    text_processor:
      train:
        name: "blip_caption"

run:
  task: image_text_pretrain
  lr_sched: "linear_warmup_cosine_lr"
  init_lr: 3e-5
  min_lr: 1e-5
  warmup_lr: 1e-6
  weight_decay: 0.05
  max_epoch: 5
  iters_per_epoch: 200
  warmup_steps: 200
  output_dir: "output/minigpt4_stage2_finetune"
```

Sources: [train_configs/minigpt4_stage1_pretrain.yaml:1-58](), [train_configs/minigpt4_stage2_finetune.yaml:1-52]()

## Conclusion

The configuration system in MiniGPT-4 provides a flexible, hierarchical approach to configuring all aspects of the model, training pipeline, and evaluation process. By using YAML files and command-line overrides, it allows for easy customization while maintaining sensible defaults. The system is built on OmegaConf and integrated with a registry system for dynamic loading of components based on configuration values.

Understanding the configuration system is essential for working with MiniGPT-4, as it controls everything from model architecture to training parameters and evaluation settings.