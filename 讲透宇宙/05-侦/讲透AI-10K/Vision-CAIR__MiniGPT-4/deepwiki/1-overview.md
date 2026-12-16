<!-- source: DeepWiki mcp.deepwiki.com · repo Vision-CAIR/MiniGPT-4 · page 1 Overview · fetched 2026-11-19 -->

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

