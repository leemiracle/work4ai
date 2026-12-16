<!-- source: DeepWiki mcp.deepwiki.com · repo mli/paper-reading · page 4 Paper Categories · fetched 2026-11-19 -->

# Paper Categories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides an overview of how research papers are categorized within the Deep Learning Paper Reading project. It explains the main categories used to organize papers, their significance in the field, and how they relate to each other. For information about paper selection criteria, see [Content Organization](#2).

## Purpose of Paper Categorization

The Deep Learning Paper Reading project organizes papers into distinct categories to:

1. Provide structure to the vast landscape of deep learning research
2. Help users navigate to topics of interest
3. Highlight the evolution and relationships between different approaches
4. Ensure comprehensive coverage across the field

## Overview of Paper Categories

The project organizes papers into five primary categories, with several subcategories within each:

```mermaid
graph TD
    A["Paper Categories"] --> B["Computer Vision"]
    A --> C["Generative Models"]
    A --> D["Natural Language Processing"]
    A --> E["Systems"]
    A --> F["New Applications"]
    
    B --> B1["CNN Architectures"]
    B --> B2["Transformer Models"]
    B --> B3["Object Detection"]
    B --> B4["Contrastive Learning"]
    B --> B5["Video Understanding"]
    
    C --> C1["GANs"]
    C --> C2["Diffusion Models"]
    C --> C3["Text-to-Image/Video"]
    
    D --> D1["Transformer Architecture"]
    D --> D2["Large Language Models"]
    D --> D3["Alignment Methods"]
    
    E --> E1["Distributed Training"]
    E --> E2["Model Parallelism"]
    E --> E3["Resource Optimization"]
    
    F --> F1["Protein Structure"]
    F --> F2["Code Generation"]
    F --> F3["Mathematical Reasoning"]
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [README.md:69-242]()

## 1. Computer Vision

Papers in computer vision focus on how deep learning models process and understand visual information from images and videos.

### CNN Architectures

Convolutional Neural Networks (CNNs) form the foundation of modern computer vision and include seminal works:

| Model | Year | Key Innovation | Citations* |
|-------|------|----------------|------------|
| AlexNet | 2012 | First major CNN success in ImageNet, using ReLU | >60,000 |
| ResNet | 2015 | Residual connections allowing very deep networks | >100,000 |
| MobileNet | 2017 | Efficient architecture for mobile devices | >10,000 |
| EfficientNet | 2019 | Neural architecture search and compound scaling | >8,000 |

*Citation counts approximate from README.md

### Transformer Models in Computer Vision

This subcategory tracks the transition from CNN-dominated architectures to Transformer-based models in vision:

- Vision Transformer (ViT) - First pure transformer architecture for image classification
- Swin Transformer - Hierarchical vision transformer with shifted windows
- MAE (Masked Autoencoders) - Self-supervised learning with masked image modeling

### Object Detection

Papers that focus on identifying and localizing objects within images:

- R-CNN family (R-CNN, Fast R-CNN, Faster R-CNN)
- YOLO (You Only Look Once) series
- DETR (DEtection TRansformer) - First end-to-end transformer for detection

### Contrastive Learning

Self-supervised approaches using contrastive objectives:

```mermaid
flowchart LR
    A["Contrastive Learning Evolution"] --> B["InstDisc (2018)"]
    B --> C["MoCo (2019)"]
    C --> D["MoCov2 (2020)"]
    D --> E["MoCov3 (2021)"]
    
    A --> F["SimCLR (2020)"]
    F --> G["SimCLRv2 (2020)"]
    
    A --> H["BYOL (2020)"]
    A --> I["DINO (2021)"]
    
    classDef default stroke:#333,stroke-width:1px;
```

### Video Understanding

Papers addressing the temporal dimension of visual data:

- Two-stream networks
- 3D CNNs (C3D, I3D, R2+1D)
- Transformer-based approaches (TimeSformer)

Sources: [README.md:79-91](), [README.md:92-99](), [README.md:123-135](), [README.md:139-156](), [README.md:159-173]()

## 2. Generative Models

Generative models focus on creating new content that resembles training data. This category includes models that can generate images, text, video, and other media types.

### Evolution of Generative Models

```mermaid
timeline
    title "Evolution of Generative Models"
    section GANs
        2014 : "Original GAN"
        2015 : "DCGAN"
        2017 : "WGAN, CycleGAN"
        2018 : "StyleGAN"
        2019 : "StyleGAN2"
        2021 : "StyleGAN3"
    section Diffusion Models
        2020 : "DDPM"
        2021 : "Improved DDPM, Guided Diffusion"
        2022 : "DALL·E 2"
        2024 : "Sora, Movie Gen, HunyuanVideo"
```

### Key Generative Model Papers

The project covers several important generative models:

1. **GAN** (Generative Adversarial Networks) - The original adversarial training approach
2. **Diffusion Models** - Newer state-of-the-art approaches that generate images through iterative denoising
3. **Text-to-Image/Video Models** - Models that generate visual content from textual descriptions:
   - DALL·E 2 - Combining CLIP with diffusion models
   - Sora - OpenAI's text-to-video model
   - Movie Gen - Text-guided video editing and generation
   - HunyuanVideo - Open source video generation framework

Sources: [README.md:101-120]()

## 3. Natural Language Processing

This category focuses on models that process, understand, and generate natural language text, with particular emphasis on transformer-based architectures.

### Transformer Architecture

The Transformer architecture (2017) revolutionized NLP through its attention mechanism, replacing recurrent networks with parallel processing and attention.

### Language Model Evolution

The project tracks the evolution of large language models:

| Model | Year | Key Features | Parameters | 
|-------|------|--------------|------------|
| GPT | 2018 | First transformer decoder for pretraining | 117M |
| BERT | 2018 | Bidirectional encoder, masked LM | 340M |
| GPT-2 | 2019 | Larger scale, zero-shot learning | 1.5B |
| GPT-3 | 2020 | Few-shot learning, massive scale | 175B |
| GPT-4 | 2023 | Multimodal capabilities | Not disclosed |
| Llama 3.1 | 2024 | Open source, dynamic scaling | 8B-405B |

### Alignment and Instruction Tuning

Specialized papers on aligning models with human feedback:
- Anthropic's Constitutional AI
- InstructGPT
- HELM (Holistic Evaluation of Language Models)

Sources: [README.md:195-204](), [README.md:13-17]()

## 4. Systems

This category covers infrastructure and techniques for training and deploying large-scale deep learning models efficiently.

### Distributed Training Approaches

```mermaid
graph TD
    A["Systems for Large-Scale Training"] --> B["Data Parallelism"]
    A --> C["Model Parallelism"]
    A --> D["Memory Optimization"]
    
    B --> B1["Parameter Server (2014)"]
    
    C --> C1["GPipe (2018)"]
    C --> C2["Megatron-LM (2019)"]
    C --> C3["Pathways (2022)"]
    
    D --> D1["ZeRO (2019)"]
    
    B1 --> E["Distributed Parameter Storage"]
    C1 --> F["Pipeline Parallelism"]
    C2 --> G["Tensor Parallelism"]
    D1 --> H["Parameter Sharding"]
    
    classDef default stroke:#333,stroke-width:1px;
```

### Key Systems Papers

1. **Parameter Server** (2014) - Distributed parameter storage and synchronization
2. **GPipe** (2018) - Pipeline parallelism for model-parallel training
3. **Megatron-LM** (2019) - Tensor parallelism for large language models
4. **ZeRO** (2019) - Parameter sharding to reduce memory footprint
5. **Pathways** (2022) - Scaling JAX to thousands of TPU cores

Sources: [README.md:206-214]()

## 5. New Applications

This category showcases novel applications of deep learning in domains beyond traditional vision and language tasks.

### Breakthrough Applications

| Application | Paper | Year | Achievement |
|-------------|-------|------|-------------|
| Game Playing | AlphaGo | 2016 | Defeated world champion in Go |
| Protein Structure | AlphaFold 2 | 2021 | Atomic-level protein structure prediction |
| Code Generation | Codex/AlphaCode | 2021/2022 | Human-level programming capabilities |
| Mathematical Reasoning | Guiding Mathematical Intuition | 2021 | Discovering new theorems and proofs |

Sources: [README.md:232-241]()

## Paper Selection Process

The papers selected for reading and analysis follow specific criteria:

1. **Influence**: Papers with significant impact and citation counts
2. **Innovation**: Works that introduce novel approaches or architectures
3. **Recency**: Recent papers addressing cutting-edge research areas
4. **Diversity**: Coverage across different categories and applications

For more detailed information on paper selection criteria, see [Paper Selection Criteria](#2.2).

Sources: [README.md:71-77]()

## Category Distribution

The distribution of papers across categories reflects their relative importance and recent developments in the field:

```mermaid
pie
    title "Distribution of Recorded Papers by Category"
    "Computer Vision" : 23
    "Generative Models" : 5
    "NLP" : 12
    "Systems" : 5
    "New Applications" : 4
```

Sources: [README.md:3-66]()

---

