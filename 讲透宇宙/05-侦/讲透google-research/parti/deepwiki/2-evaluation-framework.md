<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/parti · page 2 Evaluation Framework · fetched 2026-11-24 -->

# Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PartiPrompts.tsv](PartiPrompts.tsv)
- [README.md](README.md)

</details>



This document details the evaluation methodology used to assess the Parti model's text-to-image generation capabilities. It covers both quantitative metrics and qualitative benchmarks developed specifically for evaluating Parti's performance across diverse categories and challenge types.

For information about the model architecture itself, see [Model Architecture](#1.1). For detailed information on the PartiPrompts benchmark specifically, see [PartiPrompts (P2) Benchmark](#2.1).

## Overview

The Parti evaluation framework employs two complementary approaches to measure image generation quality:

1. **Quantitative Metrics**: FID score evaluation on the MS-COCO dataset
2. **Qualitative Assessment**: The PartiPrompts (P2) benchmark, a comprehensive collection of over 1600 English prompts

Together, these provide a holistic assessment of Parti's capabilities in text-to-image generation, allowing for both objective comparative measurements and nuanced qualitative analysis.

```mermaid
flowchart TD
    subgraph "Parti Evaluation Framework"
        PartiModel["Parti Model Output"] --> Metrics["Evaluation Methods"]
        
        subgraph "Quantitative Metrics"
            Metrics --> FIDScore["FID Score"]
            FIDScore --> ZeroShot["Zero-shot: 7.23"]
            FIDScore --> Finetuned["Fine-tuned: 3.22"]
        end
        
        subgraph "Qualitative Evaluation"
            Metrics --> P2["PartiPrompts (P2)"]
            P2 --> Categories["12 Categories"]
            P2 --> Challenges["11 Challenge Types"]
        end
    end
```

Sources: README.md:31-37

## FID Score Evaluation

The Fréchet Inception Distance (FID) score is a widely-adopted quantitative metric that measures the distance between the feature distributions of real and generated images. Lower FID scores indicate higher image fidelity and better alignment with the distribution of real images.

Parti achieved the following FID scores on the MS-COCO dataset:
- **Zero-shot**: 7.23 (state-of-the-art at time of publication)
- **Fine-tuned**: 3.22 (state-of-the-art at time of publication)

These scores position Parti as a leading text-to-image generation model, demonstrating its effectiveness in generating high-quality images that align with the distribution of real images in the MS-COCO dataset.

```mermaid
sequenceDiagram
    participant PM as "Parti Model"
    participant IG as "Image Generator"
    participant FID as "FID Calculator"
    participant COCO as "MS-COCO Dataset"
    
    PM->>IG: Process text prompts from MS-COCO
    IG->>FID: Generated images
    COCO->>FID: Real images
    FID->>FID: Extract feature statistics (InceptionV3)
    FID->>FID: Calculate distribution distance
    Note over FID: Zero-shot: 7.23
    Note over FID: Fine-tuned: 3.22
```

Sources: README.md:31-34

## PartiPrompts (P2) Benchmark

The PartiPrompts (P2) benchmark is a rich set of over 1600 prompts in English created specifically to evaluate text-to-image models across diverse scenarios. P2 serves as a holistic benchmark that assesses model performance across various categories and challenge aspects.

### Structure and Organization

The PartiPrompts dataset is organized along two dimensions:

1. **Categories** - Subject matter domains (12 total)
2. **Challenge Types** - Types of generation difficulties (11 total)

Each prompt in the dataset is annotated with both a category and a challenge type, allowing for targeted evaluation of specific capabilities.

```mermaid
flowchart LR
    subgraph "PartiPrompts Dataset Structure"
        P2["PartiPrompts Dataset"] --> Prompts["1600+ Text Prompts"]
        Prompts --> |"Categorized by"| Dimensions["Two Dimensions"]
        
        Dimensions --> Categories["12 Content Categories"]
        Dimensions --> Challenges["11 Challenge Types"]
        
        Categories --> C1["Abstract"]
        Categories --> C2["Animals"]
        Categories --> C3["Arts"]
        Categories --> C4["Food & Beverage"]
        Categories --> C5["...8 more"]
        
        Challenges --> Ch1["Basic"]
        Challenges --> Ch2["Complex"]
        Challenges --> Ch3["Fine-grained Detail"]
        Challenges --> Ch4["Imagination"]
        Challenges --> Ch5["...7 more"]
    end
```

Sources: README.md:41-57, PartiPrompts.tsv

### Categories

The PartiPrompts benchmark covers 12 categories, ensuring broad coverage across different domains:

| Category | Description | Example Prompts |
|----------|-------------|----------------|
| Abstract | Concepts, ideas, mathematical notions | "intelligence", "infinity", "gravity" |
| Animals | Various animal species and behaviors | "a shiba inu", "a corgi", "a whale" |
| Arts | Artistic styles and famous works | "The Starry Night", "Oil-on-canvas painting" |
| Artifacts | Man-made objects and items | "a chair", "an espresso machine", "a robot" |
| Food & Beverage | Edible items and drinks | "a cup of boba", "a cocktail" |
| Illustrations | Diagrams, shapes, abstract visuals | "a red circle", "concentric circles" |
| Indoor Scenes | Interior settings and rooms | "a living room", "a kitchen" |
| Outdoor Scenes | Natural and built exterior environments | "a sunset", "a city", "a canal" |
| People | Human figures and portraits | "a child", "a team", "a family" |
| Produce & Plants | Vegetation and natural products | "a banana", "a tree", "a flower" |
| Vehicles | Transportation methods | "an F1", "a boat", "a hot air balloon" |
| World Knowledge | Landmarks, locations, cultural references | "The Oriental Pearl", "Ha Long Bay" |

Sources: PartiPrompts.tsv

### Challenge Types

The challenge types in PartiPrompts assess different aspects of text-to-image generation capability:

| Challenge Type | Description | Example |
|----------------|-------------|---------|
| Basic | Simple, straightforward concepts | "a chair", "a tree" |
| Complex | Multiple elements with relationships | "A raccoon wearing formal clothes, a tophat and holding a cane" |
| Fine-grained Detail | Specific visual attributes and details | "a cream colored labradoodle next to a white cat with black-tipped ears" |
| Imagination | Novel or impossible scenes | "a castle made of tortilla chips, in a river made of salsa" |
| Linguistic Structures | Various linguistic phenomena | "The dog chased the cat, which ran up a tree. It waited at the bottom." |
| Negation | Concepts involving absence | "a concert without any fans", "a bookshelf without any books" |
| Perspective | Specific viewpoints or angles | "an aerial view of downtown Manhattan" |
| Properties & Positioning | Spatial relationships | "a red cube on top of a blue cube" |
| Quantity | Numerical specifications | "ten red apples", "two baseballs to the left of three tennis balls" |
| Simple Detail | Basic descriptive elements | "a white country home", "a green clock" |
| Style & Format | Artistic and rendering styles | "a Dutch baroque painting of a horse", "Wood engraving of the Greek letter Omega" |
| Writing & Symbols | Text and symbols in images | "a yellow sticky note with 'BUY MILK' written on it" |

Sources: PartiPrompts.tsv

## Evaluation Workflow

The evaluation process for Parti involves both quantitative assessment using FID scores and qualitative assessment using the PartiPrompts benchmark:

```mermaid
flowchart TD
    subgraph "Input"
        TP["Text Prompts"]
    end
    
    subgraph "Parti System"
        TP --> PM["Parti Model"]
        PM --> GI["Generated Images"]
    end
    
    subgraph "Evaluation"
        GI --> QE["Quantitative Evaluation"]
        GI --> QL["Qualitative Evaluation"]
        
        QE --> FIDC["FID Calculation"]
        MSCI["MS-COCO Images"] --> FIDC
        FIDC --> FIDS["FID Scores (7.23/3.22)"]
        
        QL --> P2A["PartiPrompts Assessment"]
        P2Prompts["P2 Dataset"] --> P2A
        P2A --> CAT["Category Performance"]
        P2A --> CHAL["Challenge Performance"]
    end
    
    FIDS --> Results["Evaluation Results"]
    CAT --> Results
    CHAL --> Results
```

Sources: README.md:31-37

## Scaling Effects on Evaluation

A key finding from Parti's evaluation is the consistent quality improvement observed as the model scales up to 20 billion parameters. The evaluation framework reveals several patterns in scaling effects:

1. **Image Quality**: Larger models produce more photorealistic images
2. **Compositions**: Larger models better handle complex compositions with multiple objects
3. **World Knowledge**: Larger models demonstrate improved understanding of world concepts

This relationship between model scale and generation quality is consistently captured by both the quantitative FID metrics and qualitative PartiPrompts assessments.

```mermaid
flowchart LR
    subgraph "Model Scale Impact on Evaluation Metrics"
        Scale["Model Scale"] --> Quality["Image Quality"]
        Scale --> Composition["Composition Ability"]
        Scale --> Knowledge["World Knowledge"]
        
        Scale -->|"350M"| Basic["Basic Generation"]
        Scale -->|"750M"| Improved["Improved Fidelity"]
        Scale -->|"3B"| Better["Better Compositions"]
        Scale -->|"20B"| High["High Fidelity + Complex Scenes"]
        
        Quality --> FID["FID Score Improvement"]
        Composition --> P2Complex["P2 Complex Challenge Performance"]
        Knowledge --> P2World["P2 World Knowledge Performance"]
    end
```

Sources: README.md:29-37

## Comparison with Other Models

The evaluation framework allows for comparison between Parti and other text-to-image generation models:

| Model | Approach | Zero-shot FID | Fine-tuned FID |
|-------|----------|--------------|----------------|
| Parti | Autoregressive | 7.23 | 3.22 |
| Imagen | Diffusion | - | - |
| DALL-E 2 | Diffusion | - | - |
| Previous SOTA | Various | > 7.23 | > 3.22 |

The FID scores position Parti as state-of-the-art at the time of its release, while the PartiPrompts benchmark provides qualitative insights that complement the quantitative metrics.

Sources: README.md:10-16, README.md:31-34

## Summary

The Parti evaluation framework offers a comprehensive approach to assessing text-to-image generation capabilities through:

1. **Quantitative evaluation** via FID scores on MS-COCO
2. **Qualitative assessment** using the PartiPrompts benchmark
3. **Scaling analysis** across different model sizes
4. **Comparative assessment** against other text-to-image models

Together, these evaluation components demonstrate Parti's state-of-the-art performance in generating high-fidelity photorealistic images with complex compositions and world knowledge integration.

Sources: README.md:7-37, PartiPrompts.tsv

---

