<!-- source: DeepWiki mcp.deepwiki.com · repo multimodal-art-projection/MAP-NEO · page 1 Overview · fetched 2026-11-26 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [figure/eval_radar.png](figure/eval_radar.png)

</details>



This page provides a comprehensive introduction to the MAP-NEO project, a fully open-sourced Large Language Model (LLM) ecosystem. It presents the purpose, key components, and primary features of the MAP-NEO system, offering a foundation for understanding the more detailed discussions in subsequent pages.

For specific information about the Matrix Data Pipeline, see [Matrix Data Pipeline](#2). For model architecture details, see [Model Architecture and Checkpoints](#3).

## Project Purpose

MAP-NEO is a fully transparent large language model trained from scratch on 4.5T English and Chinese tokens. The project aims to achieve complete transparency in the LLM training process by releasing:

- The final and intermediate model checkpoints
- A self-trained tokenizer
- The pre-training corpus
- An efficient and stable optimized pre-training codebase

The model delivers performance comparable to LLaMA2 7B, with particular strengths in reasoning, mathematics, and coding tasks.

Sources: [README.md:1-36]()

## System Architecture

The MAP-NEO system consists of three primary components:

1. **Matrix Data Pipeline**: Processes and prepares training data
2. **Megatron-LM-NEO**: Provides the training infrastructure 
3. **MAP-NEO Models**: The resulting language models in various sizes and configurations

The following diagram illustrates the high-level architecture of the MAP-NEO system:

### MAP-NEO System Overview

```mermaid
flowchart TD
    subgraph "MAP-NEO System"
        A["MAP-NEO Models"] --- B["Matrix Data Pipeline"]
        A --- C["Megatron-LM-NEO"]
        
        B --- D["Document Conversion System"]
        B --- E["Data Cleaning Pipelines"]
        B --- F["High-Quality Data Acquisition"]
        
        E --- E1["English Pipeline"]
        E --- E2["Chinese Pipeline"]
        
        A --- G["Model Variants"]
        G --- G1["7B Series (Base/Instruct/SFT)"]
        G --- G2["2B Base"]
        G --- G3["Scaling Law Models (980M/460M/250M)"]
    end
```

Sources: [README.md:48-66]()

## Matrix Data Pipeline

The Matrix Data Pipeline is responsible for preparing high-quality training data for the MAP-NEO models. It includes specialized processing for different types of content:

### Matrix Pipeline Components

```mermaid
flowchart TD
    A["Matrix Data Pipeline"] --- B["English Data Cleaning"]
    A --- C["Chinese Data Cleaning"]
    A --- D["Document Conversion"]
    A --- E["High-Quality Data Acquisition"]
    
    B --- B1["Filtering"]
    B --- B2["Deduplication"]
    
    C --- C1["Filtering"]
    C --- C2["Language-Specific Processing"]
    
    D --- D1["multi_thread_process_to_doc.py"]
    D --- D2["OCR and Layout Analysis"]
    D --- D3["Format Conversion"]
    D --- D4["LLM Post-Processing"]
```

The Matrix pipeline processes both English and Chinese text data through specialized cleaning pipelines that handle filtering and deduplication. It also includes a document conversion system that transforms PDFs and other document formats into high-quality training data using OCR, layout analysis, and LLM-based post-processing.

For detailed information about each component of the Matrix pipeline, see:
- [Data Cleaning Pipelines](#2.1)
- [Document Conversion System](#2.2)
- [High-Quality Data Acquisition](#2.3)

## Model Architecture and Variants

MAP-NEO is available in multiple sizes and variants to accommodate different use cases:

| Model Name | Parameters | Description |
|------------|------------|-------------|
| MAP-NEO 7B Base | 7 Billion | Foundation model trained on 4.5T tokens |
| MAP-NEO 7B Instruct | 7 Billion | Instruction-tuned variant of the base model |
| MAP-NEO 7B SFT | 7 Billion | Supervised fine-tuned variant |
| MAP-NEO 2B Base | 2 Billion | Smaller general-purpose model |
| MAP-NEO Scaling Law Models | 980M/460M/250M | Models of decreasing size for scaling law research |

### Model Lineage

```mermaid
flowchart LR
    A["Raw Data"] --> B["Matrix Data Pipeline"]
    B --> C["Processed Training Data"]
    C --> D["Megatron-LM-NEO Training"]
    D --> E["MAP-NEO 7B Base"]
    
    E --> F1["Instruction Tuning"]
    E --> F2["Supervised Fine-Tuning"]
    
    F1 --> G1["MAP-NEO 7B Instruct"]
    F2 --> G2["MAP-NEO 7B SFT"]
    
    D --> H["MAP-NEO 2B Base"]
    D --> I["Scaling Law Models"]
    I --> I1["980M Model"]
    I --> I2["460M Model"]
    I --> I3["250M Model"]
```

The base models are trained using the Megatron-LM-NEO framework, with some models further fine-tuned for instruction following or specific tasks. For detailed information about the models, see [Model Architecture and Checkpoints](#3).

Sources: [README.md:48-66]()

## Key Features and Capabilities

MAP-NEO offers several distinctive features that set it apart:

1. **Full Transparency**: Complete release of pretraining data, data processing pipeline, training scripts, and alignment code
2. **Bilingual Proficiency**: Strong capabilities in both English and Chinese
3. **Specialized Task Performance**: Particularly strong in reasoning, mathematics, and coding tasks
4. **Research Support**: Release of intermediate checkpoints and scaling law models to support LLM research
5. **Comprehensive Documentation**: Detailed explanation of the entire model development process

### Performance Evaluation

Based on evaluation results mentioned in the README, MAP-NEO 7B models demonstrate performance comparable to LLaMA2 7B across various benchmarks, with particular strengths in certain domains.

Sources: [README.md:38-47]()

## Repository Structure

The MAP-NEO repository contains:

1. **Model Checkpoints**: Final and intermediate model weights
2. **Matrix Data Pipeline**: Code for data preparation and processing
3. **Training Scripts**: Based on the Megatron-LM-NEO framework
4. **Documentation**: Comprehensive explanations of the system components

The repository follows an open-source approach, making all components available under the MIT License.

Sources: [README.md:67-68]()

## Getting Started

For information on how to download the models, set up the environment, and use MAP-NEO, see the [Getting Started](#5) section.

---

