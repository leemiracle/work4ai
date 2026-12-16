# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/parti_overview.jpeg](images/parti_overview.jpeg)

</details>



## Purpose and Scope

This document provides an overview of Parti (Pathways Autoregressive Text-to-Image), a text-to-image generation model developed by Google Research. It introduces the core concepts, architecture, and capabilities of Parti. For detailed information about the model architecture, see [Model Architecture](#1.1). For specifics about how Parti scales to 20B parameters, see [Scaling Methodology](#1.2).

Sources: [README.md:5-16]()

## What is Parti?

Parti is an autoregressive text-to-image generation model that achieves high-fidelity photorealistic image generation and supports content-rich synthesis involving complex compositions and world knowledge. Unlike diffusion-based approaches (such as Google's Imagen), Parti treats text-to-image generation as a sequence-to-sequence modeling problem, similar to machine translation, but with image tokens as the target output instead of text tokens.

Parti leverages the ViT-VQGAN image tokenizer to encode images as sequences of discrete tokens and then reconstructs these token sequences back into high-quality, visually diverse images.

```mermaid
graph TD
    subgraph "Parti System"
        TextPrompt["Text Prompt"] --> TextEncoder["Text Encoder"]
        TextEncoder --> AutoregressiveDecoder["Autoregressive Decoder<br>(up to 20B parameters)"]
        AutoregressiveDecoder --> ImageTokens["Image Tokens"]
        ImageTokens --> ViTVQGAN["ViT-VQGAN Tokenizer"]
        ViTVQGAN --> GeneratedImage["Generated Image"]
    end
```

**Diagram: Core Parti System Components**

Sources: [README.md:17-27]()

## Key Achievements

Parti has demonstrated several significant capabilities:

- Consistent quality improvements through scaling the encoder-decoder architecture up to 20 billion parameters
- State-of-the-art zero-shot FID score of 7.23 and finetuned FID score of 3.22 on MS-COCO
- Effectiveness across a wide variety of categories and difficulty aspects, as measured on Localized Narratives and PartiPrompts (P2)

| Model Size | Capabilities |
|------------|--------------|
| 350M       | Basic image generation |
| 750M       | Improved fidelity |
| 3B         | Better compositions |
| 20B        | High fidelity and complex scenes with world knowledge |

Sources: [README.md:29-38]()

## System Architecture

Parti's architecture follows a sequence-to-sequence paradigm, with distinct stages for processing text prompts and generating images.

```mermaid
sequenceDiagram
    participant User
    participant TextEncoder as "Text Encoder"
    participant Decoder as "Autoregressive Decoder"
    participant Tokenizer as "ViT-VQGAN Tokenizer"
    
    User->>TextEncoder: Input text prompt
    Note over TextEncoder: Encodes text into representation
    TextEncoder->>Decoder: Text representation
    loop Token generation
        Decoder->>Decoder: Generate next image token autoregressively
    end
    Decoder->>Tokenizer: Sequence of image tokens
    Tokenizer->>User: Reconstructed high-quality image
```

**Diagram: Text-to-Image Generation Pipeline**

Sources: [README.md:17-27]()

## Relationship to Code Structure

The following diagram illustrates how the conceptual components of Parti relate to the codebase structure:

```mermaid
graph TD
    subgraph "Natural Language Space"
        TextPrompt["Text Prompt"]
        GeneratedImage["Generated Image"]
    end
    
    subgraph "Code Entity Space"
        TextEncoder["Text Encoder Module"]
        AutoregressiveModel["Autoregressive Model"]
        VQGANTokenizer["ViT-VQGAN Tokenizer"]
        
        TextPrompt --> TextEncoder
        TextEncoder --> AutoregressiveModel
        AutoregressiveModel --> VQGANTokenizer
        VQGANTokenizer --> GeneratedImage
    end
    
    subgraph "Evaluation Components"
        FIDMetric["FID Score Calculation"]
        P2Benchmark["PartiPrompts (P2) Benchmark"]
        
        GeneratedImage --> FIDMetric
        GeneratedImage --> P2Benchmark
    end
```

**Diagram: System Components and Code Entities**

Sources: [README.md:39-58]()

## PartiPrompts Benchmark

As part of this work, the authors released PartiPrompts (P2), a comprehensive benchmark consisting of over 1600 prompts in English. This benchmark enables measuring model capabilities across various categories and challenge aspects.

PartiPrompts includes both simple prompts to gauge progress from scaling and complex prompts that test advanced capabilities. For example, the benchmark includes detailed descriptions like a 67-word description of Vincent van Gogh's *The Starry Night*.

For more details on the PartiPrompts benchmark, see [PartiPrompts (P2) Benchmark](#2.1).

```mermaid
graph TD
    subgraph "PartiPrompts Structure"
        P2["PartiPrompts (P2)<br>1600+ prompts"] 
        P2 --> Categories["12 Categories"]
        P2 --> Challenges["11 Challenge Types"]
        
        Categories --> C1["Abstract"]
        Categories --> C2["Animals"]
        Categories --> C3["Arts"]
        Categories --> C4["Vehicles"]
        Categories --> More1["..."]
        
        Challenges --> CH1["Basic"]
        Challenges --> CH2["Complex"]
        Challenges --> CH3["Imagination"]
        Challenges --> More2["..."]
    end
```

**Diagram: PartiPrompts Benchmark Structure**

Sources: [README.md:41-57]()

## Evaluation Methodology

Parti is evaluated using both quantitative metrics and qualitative assessment:

1. **Quantitative**: FID scores on MS-COCO (zero-shot: 7.23, finetuned: 3.22)
2. **Qualitative**: Performance across different categories and challenge aspects in PartiPrompts

The evaluation framework helps demonstrate how model scaling affects performance across different dimensions of image generation capability.

For more detailed information on the evaluation methodology, see [Evaluation Framework](#2).

Sources: [README.md:29-38]()

## Repository Contents

This repository provides information about the Parti model, focusing primarily on the model architecture and evaluation framework. While it may not contain full implementation code for running the model, it includes the PartiPrompts benchmark and related documentation.

For information about the data cards included in the repository, see [Data Cards](#3).

Sources: [README.md:1-101]()

---

# Page: Model Architecture

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/parti_overview.jpeg](images/parti_overview.jpeg)

</details>



## Purpose and Scope

This document describes the architectural design of Parti (Pathways Autoregressive Text-to-Image model), focusing on its core components, data flow, and technical implementation approach. We'll cover how Parti's autoregressive sequence-to-sequence architecture works to transform text prompts into high-quality images. For details about how Parti scales to 20B parameters and the impact of scaling, see [Scaling Methodology](#1.2).

## Overview

Parti approaches text-to-image generation as a sequence-to-sequence modeling problem, similar to machine translation, but generating image tokens instead of text tokens. This approach leverages advances in large language models and applies them to visual generation.

```mermaid
flowchart LR
    subgraph "Parti Model Architecture"
        direction LR
        TextPrompt["Text Prompt"] --> TextEncoder["Text Encoder"]
        TextEncoder --> AutoregressiveDecoder["Autoregressive Decoder"]
        AutoregressiveDecoder --> ImageTokens["Image Tokens"]
        ImageTokens --> ViTVQGAN["ViT-VQGAN Tokenizer"]
        ViTVQGAN --> GeneratedImage["Generated Image"]
    end

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [README.md:7-27]()

## Sequence-to-Sequence Framework

Parti reformulates the text-to-image generation task as a sequence-to-sequence modeling problem. This architectural choice differentiates it from diffusion-based approaches (like Imagen) and provides several advantages in handling complex compositions and world knowledge.

```mermaid
sequenceDiagram
    participant User
    participant Encoder as "Text Encoder"
    participant Decoder as "Autoregressive Decoder"
    participant Tokenizer as "ViT-VQGAN Tokenizer"
    participant Image as "Generated Image"
    
    User->>Encoder: Text prompt
    Note over Encoder: Encode text into embedded representation
    Encoder->>Decoder: Text representation
    Note over Decoder: Autoregressively generate image tokens
    loop Token generation
        Decoder->>Decoder: Predict next token based on previous tokens and text
    end
    Decoder->>Tokenizer: Complete sequence of image tokens
    Note over Tokenizer: Decode discrete tokens into continuous image
    Tokenizer->>Image: Reconstruct high-quality image
    Image->>User: Final generated image
```

Sources: [README.md:18-27]()

## Core Components

### Text Encoder

The text encoder processes text prompts and converts them into embedded representations that the autoregressive decoder can use to generate corresponding images. This component plays a critical role in capturing the semantic meaning and contextual details from the user's text input.

### Autoregressive Decoder

The autoregressive decoder is the central component of Parti and functions similarly to decoders in large language models. It generates image tokens one by one, with each token prediction conditioned on both the encoded text and all previously generated image tokens.

```mermaid
flowchart TD
    subgraph "Autoregressive Decoder Operation"
        direction LR
        TextRep["Text Representation"] --> DecoderBlock1["Decoder Block 1"]
        DecoderBlock1 --> DecoderBlock2["Decoder Block 2"]
        DecoderBlock2 --> DecoderBlockN["Decoder Block N"]
        DecoderBlockN --> TokenPrediction["Token Prediction Layer"]
        
        subgraph "For Each Position"
            TokenPrediction -->|"Generate"| NextToken["Next Image Token"]
            NextToken -->|"Feed back for next position"| DecoderBlock1
        end
    end

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px
```

The decoder follows a transformer-based architecture with causal attention, ensuring that when predicting a token at position i, it can only attend to tokens at positions < i.

Sources: [README.md:18-27]()

### ViT-VQGAN Tokenizer

The ViT-VQGAN (Vision Transformer Vector Quantized Generative Adversarial Network) tokenizer serves two critical functions in the Parti pipeline:

1. **Tokenization**: During training, it encodes images into discrete tokens that serve as the target sequences for the autoregressive model
2. **Reconstruction**: During inference, it decodes the generated sequence of discrete tokens back into a continuous image

This component is what bridges the discrete token space that the autoregressive model operates in and the continuous image space that users interact with.

```mermaid
flowchart LR
    subgraph "ViT-VQGAN Tokenizer"
        ImageInput["Input Image"] --> Encoder["VQGAN Encoder"]
        Encoder --> VQ["Vector Quantization"]
        VQ --> CodebookIndices["Codebook Indices (Tokens)"]
        
        CodebookIndices --> CodebookLookup["Codebook Lookup"]
        CodebookLookup --> Decoder["VQGAN Decoder"]
        Decoder --> ReconstructedImage["Reconstructed Image"]
    end

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px
```

The ViT-VQGAN tokenizer employs a codebook of visual tokens, mapping regions of images to discrete tokens from this codebook. This quantization process allows Parti to treat image generation as a discrete sequence prediction problem.

Sources: [README.md:22-27]()

## End-to-End Data Flow

The complete data flow through Parti follows this sequence:

```mermaid
flowchart LR
    TextPrompt["Text Prompt"] --> TextTokenization["Text Tokenization"]
    TextTokenization --> TextEncoding["Text Encoding"]
    TextEncoding --> Decoding["Autoregressive Decoding"]
    Decoding --> ImageTokenSequence["Image Token Sequence"]
    ImageTokenSequence --> VisualDecoding["ViT-VQGAN Decoding"]
    VisualDecoding --> GeneratedImage["Generated Image"]

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px
```

1. A text prompt is tokenized and fed to the text encoder
2. The encoder creates a dense representation of the text
3. The autoregressive decoder uses this representation to generate a sequence of image tokens
4. The ViT-VQGAN tokenizer converts these tokens back into a continuous image

Sources: [README.md:7-27]()

## Scaling Properties

Parti demonstrates significant quality improvements as the model scales from 350M to 20B parameters. The architecture is designed to benefit from the same scaling laws observed in large language models.

| Model Size | Capabilities |
|------------|--------------|
| 350M       | Basic image generation with simple compositions |
| 750M       | Improved visual fidelity and text rendering |
| 3B         | Better handling of complex compositions |
| 20B        | High fidelity with complex scenes and strong world knowledge |

The full 20B parameter Parti model achieves state-of-the-art zero-shot FID score of 7.23 and finetuned FID score of 3.22 on MS-COCO.

Sources: [README.md:29-37]()

## Comparison with Other Approaches

Parti represents an autoregressive approach to text-to-image generation, which differs from diffusion-based approaches (like Imagen) and GAN-based approaches. This architectural choice offers complementary strengths:

```mermaid
graph TD
    T2I["Text-to-Image Approaches"]
    T2I --> AR["Autoregressive (Parti)"]
    T2I --> Diff["Diffusion Models (e.g., Imagen)"]
    T2I --> GAN["GAN-based Models"]
    
    AR --> AR1["Strengths: Sequential control,<br/>world knowledge integration"]
    AR --> AR2["Approach: Treats as sequence-to-sequence<br/>translation problem"]
    
    Diff --> Diff1["Strengths: Fine-grained details,<br/>photorealism"]
    Diff --> Diff2["Approach: Iterative denoising<br/>process"]
    
    GAN --> GAN1["Strengths: Fast generation,<br/>style control"]
    GAN --> GAN2["Approach: Adversarial training"]

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [README.md:7-16]()

## Training Methodology

Training Parti involves a multi-stage process:

1. **ViT-VQGAN Training**: First, the visual tokenizer is trained to effectively encode images into discrete tokens and reconstruct them
2. **Sequence-to-Sequence Training**: Then, the autoregressive model is trained to predict these image tokens given text prompts
3. **Scaling**: Multiple model sizes are trained (350M, 750M, 3B, 20B) to analyze scaling effects

The model is first pre-trained on large-scale text-image data and can then be fine-tuned on specific datasets (such as MS-COCO) for evaluation purposes.

Sources: [README.md:29-37]()

## Technical Specifications

The full-scale Parti model includes:
- Text encoder-decoder architecture scaled to 20B parameters
- ViT-VQGAN tokenizer for image tokenization and reconstruction
- Support for generating high-resolution images from text descriptions
- Capability to handle complex compositions and demonstrate world knowledge

This architecture enables Parti to achieve state-of-the-art performance on text-to-image generation benchmarks.

Sources: [README.md:29-37]()

---

# Page: Scaling Methodology

# Scaling Methodology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document details the scaling methodology used in the Parti (Pathways Autoregressive Text-to-Image) model, explaining how the model scales up to 20 billion parameters and analyzing the impact of scaling on generation capabilities. For information about the overall model architecture, see [Model Architecture](#1.1).

## Overview of Scaling in Parti

Parti employs a systematic scaling approach that demonstrates how increasing model size leads to consistent quality improvements in text-to-image generation. The model explores four primary scale points (350M, 750M, 3B, and 20B parameters), with each increment showing enhanced capabilities in image quality, composition complexity, and world knowledge integration.

Sources: [README.md:31-32]()

## Parameter Scaling Strategy

Parti applies scaling principles to its encoder-decoder architecture, following practices established in large language model research. The scaling strategy focuses on increasing model capacity while maintaining the core autoregressive approach to text-to-image generation.

```mermaid
flowchart LR
    subgraph "Parti Model Parameter Scaling"
        direction TB
        Parameters["Model Parameters"]
        ModelScale["Scale Points"] --> Scale1["350M parameters"]
        ModelScale --> Scale2["750M parameters"]
        ModelScale --> Scale3["3B parameters"]
        ModelScale --> Scale4["20B parameters"]
        
        Parameters --> Encoder["Text Encoder Capacity"]
        Parameters --> Decoder["Autoregressive Decoder Capacity"]
        Parameters --> Attention["Attention Mechanisms"]
        Parameters --> Layers["Layer Depth"]
    end
```

Sources: [README.md:31-32]()

### Architectural Scaling Approach

The scaling methodology increases both the width (embedding dimensions) and depth (number of layers) of the encoder-decoder architecture. This systematic scaling follows successful approaches from large language models, which have demonstrated that performance often scales predictably with model size.

```mermaid
graph TD
    subgraph "Architectural Scaling Components"
        TextEncoder["Text Encoder"] --> EncoderParameters["Scaled Parameters"]
        AutoregressiveDecoder["Autoregressive Decoder"] --> DecoderParameters["Scaled Parameters"]
        
        EncoderParameters --> EncoderWidth["Embedding Dimensions"]
        EncoderParameters --> EncoderDepth["Layer Count"]
        
        DecoderParameters --> DecoderWidth["Token Embedding Dimensions"]
        DecoderParameters --> DecoderDepth["Decoder Layers"]
        DecoderParameters --> AttentionHeads["Attention Heads"]
    end
    
    subgraph "ViT-VQGAN Tokenizer"
        Tokenizer["Image Tokenizer"]
        note["Remains constant across\nmodel scaling variants"]
    end
```

Sources: [README.md:22-27]()

## Impact of Scaling on Model Capabilities

Scaling the model from 350M to 20B parameters reveals a clear progression in capabilities, with each size increment unlocking new levels of performance across multiple dimensions.

### Capability Progression

The following table outlines how capabilities evolve with increased model scale:

| Parameter Size | Image Quality | Compositional Ability | World Knowledge |
|----------------|---------------|------------------------|-----------------|
| 350M | Basic image generation | Simple compositions | Limited knowledge |
| 750M | Improved visual fidelity | Better object relationships | Basic conceptual understanding |
| 3B | High quality images | Multi-object scenes | Improved cultural references |
| 20B | Photorealistic rendering | Complex layouts and interactions | Rich world knowledge integration |

```mermaid
graph TD
    subgraph "Capability Evolution with Scale"
        ModelScale["Model Scale"] --> Quality["Image Quality"]
        ModelScale --> Composition["Compositional Ability"]
        ModelScale --> Knowledge["World Knowledge"]
        
        Quality --> |"350M"| Q1["Basic fidelity"]
        Quality --> |"750M"| Q2["Improved details"]
        Quality --> |"3B"| Q3["High fidelity"]
        Quality --> |"20B"| Q4["Photorealistic"]
        
        Composition --> |"350M"| C1["Simple objects"]
        Composition --> |"750M"| C2["Basic relationships"]
        Composition --> |"3B"| C3["Multi-object scenes"]
        Composition --> |"20B"| C4["Complex interactions"]
        
        Knowledge --> |"350M"| K1["Limited concepts"]
        Knowledge --> |"750M"| K2["Basic understanding"]
        Knowledge --> |"3B"| K3["Improved context"]
        Knowledge --> |"20B"| K4["Rich knowledge integration"]
    end
```

Sources: [README.md:31-32]()

### Image Quality Enhancement

As model size increases, image quality improves across several dimensions:
- Detail rendering becomes more precise
- Lighting and shadows gain greater realism
- Textures appear more naturalistic
- Overall coherence of the generated image improves

### Compositional Ability Development

Larger models exhibit enhanced capabilities for handling complex compositions:
- Improved spatial relationships between objects
- Better handling of occlusion and perspective
- More accurate modeling of interactions between elements
- Ability to follow detailed compositional instructions

### World Knowledge Integration

The 20B parameter model demonstrates significantly improved incorporation of world knowledge:
- Recognizes and correctly renders famous landmarks
- Understands cultural references and artistic styles
- Correctly interprets abstract concepts and metaphors
- Generates images that reflect nuanced understanding of prompt context

## Scaling Evaluation Methodology

Parti's scaling effects were evaluated using both quantitative metrics and qualitative assessments.

```mermaid
flowchart TB
    subgraph "Scaling Evaluation Framework"
        Methods["Evaluation Methods"]
        Methods --> Quantitative["Quantitative Metrics"]
        Methods --> Qualitative["Qualitative Assessment"]
        
        Quantitative --> FID["FID Score on MS-COCO"]
        FID --> ZeroShot["Zero-shot: 7.23"]
        FID --> Finetuned["Fine-tuned: 3.22"]
        
        Qualitative --> PartiPrompts["PartiPrompts (P2)"]
        PartiPrompts --> PromptCategories["12 Categories"]
        PartiPrompts --> ChallengeTypes["11 Challenge Types"]
    end
```

Sources: [README.md:33-37]()

### Quantitative Evaluation

The 20B parameter model achieved state-of-the-art results in standard benchmarks:
- Zero-shot FID score of 7.23 on MS-COCO
- Fine-tuned FID score of 3.22 on MS-COCO

These scores represent significant improvements over smaller model variants and demonstrate the benefits of scaling.

### Qualitative Assessment with PartiPrompts

The PartiPrompts (P2) benchmark provides a systematic way to evaluate scaling effects across different categories and challenge types. The benchmark includes over 1600 prompts designed to test different aspects of model capability.

## Scaling Insights and Findings

Scaling the Parti model to 20B parameters revealed several key insights about text-to-image model scaling:

1. **Consistent Quality Improvement**: Each increase in model size produced measurable improvements in output quality.

2. **Emergent Capabilities**: Some capabilities, particularly complex compositional understanding and nuanced world knowledge integration, only emerged at larger model scales.

3. **Training Efficiency Trade-offs**: Larger models require significantly more computational resources for training but demonstrate superior performance per inference.

4. **Scaling Laws**: The improvements observed follow predictable patterns similar to those seen in large language models, suggesting common underlying principles in scaling multimodal generative models.

```mermaid
graph TD
    subgraph "Scaling Effects Analysis"
        ModelSize["Model Size Increase"] --> Improvements["Quality Improvements"]
        
        Improvements --> DirectBenefits["Direct Benefits"]
        DirectBenefits --> DB1["Higher visual fidelity"]
        DirectBenefits --> DB2["Reduced artifacts"]
        DirectBenefits --> DB3["Better prompt alignment"]
        
        Improvements --> EmergentCapabilities["Emergent Capabilities"]
        EmergentCapabilities --> EC1["Complex scene composition"]
        EmergentCapabilities --> EC2["Nuanced style transfer"]
        EmergentCapabilities --> EC3["Conceptual reasoning"]
        
        ModelSize --> Challenges["Scaling Challenges"]
        Challenges --> C1["Computational requirements"]
        Challenges --> C2["Training stability"]
        Challenges --> C3["Optimization complexity"]
    end
```

Sources: [README.md:31-37]()

## Conclusion

The scaling methodology employed in Parti demonstrates that autoregressive text-to-image models benefit substantially from increased parameter counts, following patterns similar to those observed in large language models. The progression from 350M to 20B parameters shows consistent improvements across all evaluated dimensions, with the 20B parameter model achieving state-of-the-art performance. This scaling approach validates the sequence-to-sequence framing of the text-to-image task and highlights the importance of model scale in unlocking complex compositional capabilities and world knowledge integration.

---

# Page: Evaluation Framework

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

# Page: PartiPrompts (P2) Benchmark

# PartiPrompts (P2) Benchmark

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PartiPrompts.tsv](PartiPrompts.tsv)
- [README.md](README.md)

</details>



The PartiPrompts (P2) Benchmark is a comprehensive evaluation dataset containing over 1600 English text prompts designed to assess the capabilities of text-to-image generation models, particularly the Parti model. Released as part of the Parti research, P2 enables structured qualitative evaluation across various categories and difficulty levels.

For information about quantitative evaluation metrics like FID scores, see [FID Score Evaluation](#2.2).

## Structure and Organization

P2 is organized along two primary dimensions:

1. **12 Categories**: Subject matter categories for the generated images
2. **11 Challenge Types**: Different types of generation challenges

The benchmark is implemented as a tab-separated values file (`PartiPrompts.tsv`) with four columns: Prompt, Category, Challenge, and Note.

### Categories

The 12 categories in P2 cover a broad range of subject matter:

| Category | Description |
|----------|-------------|
| Abstract | Concepts like "energy", "intelligence", or numbers |
| Animals | Various animal subjects |
| Arts | Artistic works and styles |
| Vehicles | Transportation methods |
| World Knowledge | Famous landmarks, geographic locations |
| Illustrations | Diagrams, logos, simple drawings |
| Food & Beverage | Culinary items |
| Produce & Plants | Natural vegetation |
| Artifacts | Human-made objects |
| Outdoor Scenes | Natural or urban outdoor settings |
| Indoor Scenes | Interior settings |
| People | Human subjects |

### Challenge Types

The 11 challenge types assess different text-to-image generation capabilities:

| Challenge Type | Description | Example |
|----------------|-------------|---------|
| Basic | Simple descriptions | "a cat" |
| Complex | Multi-element scenes with detailed requirements | "A raccoon wearing formal clothes, wearing a tophat and holding a cane..." |
| Fine-grained Detail | Specific attributes and details | "a cream colored labradoodle next to a white cat with black-tipped ears" |
| Imagination | Fictional or impossible scenarios | "A photo of a llama wearing sunglasses standing on the deck of a spaceship..." |
| Linguistic Structures | Grammar challenges including negation | "a concert without any fans" |
| Perspective | Specific viewpoints | "An aerial view of Ha Long Bay" |
| Properties & Positioning | Spatial relationships | "a red cube on top of a blue cube" |
| Quantity | Numerical specifications | "two baseballs next to three tennis balls" |
| Simple Detail | Basic descriptions with modest details | "a horse in a field of flowers" |
| Style & Format | Artistic styles or medium specifications | "An oil painting of a cat playing checkers" |
| Writing & Symbols | Text or symbols in images | "a robot holding a sign with 'Let's PAINT!' written on it" |

Sources: [README.md:42-57](), [PartiPrompts.tsv:1-1638]()

## Benchmark Structure and Data Flow

#### PartiPrompts Organization
```mermaid
graph TD
    P2["PartiPrompts (P2) Benchmark"] --> TSV["PartiPrompts.tsv"]
    P2 --> Categories["12 Categories"]
    P2 --> ChallengeTypes["11 Challenge Types"]
    
    Categories --> C1["Abstract"]
    Categories --> C2["Animals"]
    Categories --> C3["Arts"]
    Categories --> C4["Vehicles"]
    Categories --> C5["World Knowledge"]
    Categories --> C6["Illustrations"]
    Categories --> C7["Food & Beverage"]
    Categories --> C8["Produce & Plants"]
    Categories --> C9["Artifacts"]
    Categories --> C10["Outdoor Scenes"]
    Categories --> C11["Indoor Scenes"]
    Categories --> C12["People"]
    
    ChallengeTypes --> CH1["Basic"]
    ChallengeTypes --> CH2["Complex"]
    ChallengeTypes --> CH3["Fine-grained Detail"]
    ChallengeTypes --> CH4["Imagination"]
    ChallengeTypes --> CH5["Linguistic Structures"]
    ChallengeTypes --> CH6["Perspective"]
    ChallengeTypes --> CH7["Properties & Positioning"]
    ChallengeTypes --> CH8["Quantity"]
    ChallengeTypes --> CH9["Simple Detail"]
    ChallengeTypes --> CH10["Style & Format"]
    ChallengeTypes --> CH11["Writing & Symbols"]
    
    TSV --> TS1["Prompt Column"]
    TSV --> TS2["Category Column"]
    TSV --> TS3["Challenge Column"]
    TSV --> TS4["Note Column"]
```

Sources: [README.md:42-57](), [PartiPrompts.tsv:1-1638]()

#### P2 Evaluation Process
```mermaid
flowchart TD
    User["User"] -->|"Text Prompt"| Parti["Parti Model"]
    PartiPrompts["PartiPrompts.tsv"] -->|"1600+ Prompts"| EvalProcess["Evaluation Process"]
    EvalProcess -->|"Each Prompt"| Parti
    Parti -->|"Generated Images"| Assessment["Human Assessment"]
    
    subgraph "Evaluation Framework"
        Assessment --> CategoryAnalysis["Analysis by Category"]
        Assessment --> ChallengeAnalysis["Analysis by Challenge Type"]
        Assessment --> ScalingAnalysis["Analysis by Model Scale"]
        
        ScalingAnalysis --> M1["350M Parameters"]
        ScalingAnalysis --> M2["750M Parameters"]
        ScalingAnalysis --> M3["3B Parameters"]
        ScalingAnalysis --> M4["20B Parameters"]
    end
    
    Assessment -->|"Results"| Insights["Model Capabilities Assessment"]
```

Sources: [README.md:30-37](), [README.md:42-57]()

## Example Prompts

P2 contains a diverse range of prompts across various categories and challenge types. Here are some examples:

### Simple Prompts
These allow assessment of basic model capabilities and scaling effects:
- "a cat" (Animals, Basic)
- "a tree" (Produce & Plants, Basic)
- "a clock" (Artifacts, Basic)
- "peace" (Abstract, Basic)

### Complex Prompts
These test the model's ability to handle detailed compositions:
- "A dignified beaver wearing glasses, a vest, and colorful neck tie. He stands next to a tall stack of books in a library." (Animals, Complex)
- "A solitary figure shrouded in mists peers up from the cobble stone street at the imposing and dark gothic buildings surrounding it. an old-fashioned lamp shines nearby. oil painting." (Arts, Complex)

### Challenge-Specific Prompts
P2 includes specialized prompts that test specific capabilities:

- **Negation**: "a kitchen without a refrigerator" (Indoor Scenes, Linguistic Structures)
- **World Knowledge**: "The Statue of Liberty with the Manhattan skyline in the background." (World Knowledge, Fine-grained Detail)
- **Artistic Styles**: "a portrait of a statue of the Egyptian god Anubis wearing aviator goggles, white t-shirt and leather jacket." (World Knowledge, Complex)

The benchmark even includes a 67-word description created for Vincent van Gogh's "The Starry Night":

*"Oil-on-canvas painting of a blue night sky with roiling energy. A fuzzy and bright yellow crescent moon shining at the top. Below the exploding yellow stars and radiating swirls of blue, a distant village sits quietly on the right. Connecting earth and sky is a flame-like cypress tree with curling and swaying branches on the left. A church spire rises as a beacon over rolling blue hills."*

Sources: [README.md:48-57](), [PartiPrompts.tsv:1-1638]()

## Evaluation Methodology

The P2 benchmark serves multiple evaluation purposes:

1. **Comprehensive Capability Assessment**: By covering diverse categories and challenge types, P2 enables a holistic evaluation of a model's strengths and weaknesses.

2. **Scaling Analysis**: Simple prompts allow researchers to gauge progress from scaling model size, while complex prompts test the limits of what larger models can achieve.

3. **Qualitative Evaluation**: P2 complements quantitative metrics like FID scores by providing a structured framework for human assessment of generation quality.

When evaluating using P2:
1. Prompts from the benchmark are fed to the model
2. Generated images are collected
3. Results are analyzed by category and challenge type
4. This assessment helps identify capabilities and limitations

This qualitative benchmark plays a key role in demonstrating Parti's effectiveness across various categories and difficulty aspects, as mentioned in the project README.

Sources: [README.md:30-37](), [README.md:42-57]()

## Implementation Details

The P2 benchmark is implemented as a simple but effective TSV file:

- **File**: `PartiPrompts.tsv`
- **Format**: Tab-separated values with 4 columns
- **Structure**:
  - Column 1: Prompt (text description)
  - Column 2: Category (subject matter)
  - Column 3: Challenge (difficulty/skill type)
  - Column 4: Note (optional context)
- **Size**: Over 1600 prompts

This format makes it straightforward to:
- Filter prompts by category or challenge type
- Sort and group similar prompts
- Select representative subsets for evaluation
- Add new prompts following the same structure

Sources: [PartiPrompts.tsv:1-1638]()

---

# Page: FID Score Evaluation

# FID Score Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document explains the Fréchet Inception Distance (FID) score methodology used to evaluate the Parti text-to-image generation model. It covers the calculation process, implementation details, and Parti's performance results on the MS-COCO benchmark. For information about the complementary qualitative evaluation approach, see [PartiPrompts (P2) Benchmark](#2.1).

Sources: [README.md:32-34]()

## FID Score Overview

FID score is a quantitative metric that measures the similarity between the distribution of generated images and real images. It is widely adopted in the evaluation of text-to-image models as it correlates well with human perception of image quality and realism.

### FID Calculation Process

```mermaid
flowchart LR
    A["Real Images\n(MS-COCO)"] --> C["Inception v3\nFeature Extractor"]
    B["Parti Generated\nImages"] --> C
    C --> D["Feature\nStatistics"]
    D --> E["Calculate\nFréchet Distance"]
    E --> F["FID Score\n(Lower is better)"]
```

The FID calculation involves:

1. Extracting features from both real MS-COCO images and Parti-generated images using the Inception v3 network
2. Computing mean and covariance for both feature sets
3. Calculating the Fréchet distance between these distributions

Sources: [README.md:32-34]()

## MS-COCO FID Benchmark

MS-COCO (Microsoft Common Objects in Context) is the standard benchmark dataset used for evaluating text-to-image models. Parti was evaluated on MS-COCO in two settings:

| Evaluation Mode | FID Score | Description |
|-----------------|-----------|-------------|
| Zero-shot | 7.23 | Model evaluated directly without specific MS-COCO training |
| Fine-tuned | 3.22 | Model fine-tuned on MS-COCO before evaluation |

The state-of-the-art scores (lower is better) demonstrate Parti's effectiveness in generating high-quality images that closely match the distribution of real images.

Sources: [README.md:32-34]()

## FID Evaluation Pipeline

```mermaid
flowchart TD
    A["Text Prompts\nfrom MS-COCO"] --> B["Parti Model"]
    B --> C["Generated Images"]
    
    D["MS-COCO\nReference Images"] --> F
    C --> E["Inception v3\nFeature Extraction"] 
    E --> F["FID Score\nCalculation"]
    
    subgraph "FID Evaluation System"
        E
        F
    end
    
    B --> G["Zero-shot\nEvaluation"]
    B --> H["Fine-tuned\nEvaluation"]
    G --> I["FID: 7.23"]
    H --> J["FID: 3.22"]
```

Sources: [README.md:32-34]()

## Scaling Effects on FID Performance

A key finding in Parti's development is the consistent improvement in FID scores as the model scales up in parameter count. This relationship demonstrates the importance of model scaling for high-quality image generation.

```mermaid
flowchart LR
    A["Model Scale"] --> B["FID Performance"]
    
    subgraph "Parameter Scaling"
        C["350M Parameters"] --> D["Basic Capabilities"]
        E["750M Parameters"] --> F["Improved Image Quality"]
        G["3B Parameters"] --> H["Better Composition"]
        I["20B Parameters"] --> J["State-of-the-art FID\n(7.23 zero-shot, 3.22 fine-tuned)"]
    end
```

Sources: [README.md:31-34]()

## FID in Parti's Evaluation Framework

FID is one component of Parti's comprehensive evaluation approach. While FID provides a quantitative measure of image quality, it is complemented by the PartiPrompts benchmark for qualitative assessment across diverse categories and challenge types.

```mermaid
flowchart TD
    A["Parti Evaluation Framework"] --> B["Quantitative Metrics"]
    A --> C["Qualitative Assessment"]
    
    B --> D["FID Score on MS-COCO"]
    D --> E["Zero-shot: 7.23"]
    D --> F["Fine-tuned: 3.22"]
    
    C --> G["PartiPrompts (P2)"]
    G --> H["1600+ Prompts"]
    G --> I["12 Categories"]
    G --> J["Various Challenge Types"]
```

Sources: [README.md:32-37]()

## Implementation Considerations

When implementing FID score evaluation for text-to-image models like Parti, several technical factors must be considered:

1. **Sample Size**: Typically 30,000+ images from MS-COCO for statistically significant results
2. **Feature Space**: Using the specific layer of Inception v3 that provides the most meaningful features
3. **Image Preprocessing**: Consistent preprocessing of both real and generated images
4. **Computational Resources**: Efficient batch processing for large image sets

## Limitations and Complementary Metrics

While FID score provides valuable information about image quality, it has limitations:

1. **Text-Image Alignment**: FID doesn't directly measure how well the generated image matches the text prompt
2. **Human Perception**: Not all aspects of image quality that humans perceive are captured by FID
3. **Dataset Bias**: Performance is relative to the reference dataset

This is why Parti uses both FID scores and PartiPrompts (P2) for a more comprehensive evaluation approach.

Sources: [README.md:35-37]()

## Comparison with Other Text-to-Image Models

Parti's FID scores are competitive with contemporary text-to-image models, demonstrating the effectiveness of the autoregressive approach compared to diffusion-based models:

| Model | Approach | Zero-shot FID | Fine-tuned FID |
|-------|----------|---------------|----------------|
| Parti (20B) | Autoregressive | 7.23 | 3.22 |

These scores represent state-of-the-art performance at the time of Parti's release, positioning the autoregressive approach as a competitive alternative to diffusion models for text-to-image generation.

Sources: [README.md:9-16, 32-34]()

---

# Page: Data Cards

# Data Cards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data_cards/fit400m.md](data_cards/fit400m.md)
- [data_cards/fit400m_data_card.pdf](data_cards/fit400m_data_card.pdf)

</details>



## Purpose and Scope

Data cards in the Parti repository provide structured documentation about datasets used for training and evaluating the Pathways Autoregressive Text-to-Image model. They offer transparency regarding dataset characteristics, limitations, and ethical considerations, which helps researchers understand model behavior and potential biases. For specific information about the FIT400M dataset, see [FIT400M Data Card](#3.1).

## Data Cards in the Repository

The Parti codebase includes a dedicated `data_cards` directory containing documentation for datasets related to the project. Currently, this directory contains:

| Data Card | Repository Path | Format |
|-----------|-----------------|--------|
| FIT400M | [data_cards/fit400m.md]() | References PDF file |

The referenced file simply points to a PDF document containing the complete FIT400M data card information.

Sources:
- [data_cards/fit400m.md]()

## Data Cards in System Architecture

The following diagram illustrates how data cards relate to the Parti system components:

### Data Card Repository Integration

```mermaid
flowchart TD
    subgraph "Repository Structure"
        PartiRepo["github.com/google-research/parti"]
        DataCardsDir["data_cards/"]
        FIT400MCardFile["data_cards/fit400m.md"]
    end
    
    subgraph "Parti Core Components"
        PartiModel["Parti Model"]
        TextEncoder["Text Encoder"]
        Decoder["Autoregressive Decoder"]
        Tokenizer["ViT-VQGAN Tokenizer"]
    end
    
    subgraph "Dataset Resources"
        FIT400MDataset["FIT400M Dataset"]
    end
    
    PartiRepo --> DataCardsDir
    DataCardsDir --> FIT400MCardFile
    
    FIT400MCardFile -.->|"Documents"| FIT400MDataset
    FIT400MDataset -.->|"Potentially used for training"| PartiModel
    
    PartiModel --> TextEncoder
    PartiModel --> Decoder
    PartiModel --> Tokenizer
```

Sources:
- [data_cards/fit400m.md]()

## Data Flow and Documentation

This diagram shows how data cards document information that flows through the Parti system:

### Data and Documentation Flow

```mermaid
flowchart LR
    subgraph "ML Pipeline"
        DataAcquisition["Data Acquisition"]
        DataProcessing["Data Preprocessing"]
        ModelTraining["Model Training"]
        ModelEvaluation["Model Evaluation"]
    end
    
    subgraph "Documentation"
        DataCards["data_cards/"]
        FIT400MCard["data_cards/fit400m.md"]
    end
    
    DataAcquisition -->|"Produces"| RawData["Raw Data"]
    RawData -->|"Processed into"| ProcessedData["FIT400M Dataset"]
    ProcessedData -->|"Used for"| ModelTraining
    ModelTraining -->|"Produces"| Model["Parti Model"]
    Model -->|"Subject to"| ModelEvaluation
    
    DataCards --> FIT400MCard
    FIT400MCard -.->|"Documents"| ProcessedData
    FIT400MCard -.->|"May document"| DataProcessing
```

Sources:
- [data_cards/fit400m.md]()

## Typical Data Card Contents

While the specific content of the FIT400M data card is not directly accessible in the repository code we examined, data cards typically include the following types of information:

| Section | Technical Description |
|---------|------------------------|
| Dataset Overview | Dataset size, format specifications, and general purpose |
| Composition | Statistical breakdowns of content types, categories, and distributions |
| Collection Methodology | Technical details about data gathering processes and sources |
| Preprocessing Pipeline | Transformations, filtering criteria, and normalization procedures |
| Intended Uses | Technical applications and integration scenarios |
| Limitations | Known technical constraints, edge cases, and performance boundaries |
| Ethical Considerations | Bias metrics, fairness assessments, and potential misuse vectors |
| Maintenance Information | Version tracking, update procedures, and compatibility information |

## Purpose in Text-to-Image Generation

In the context of Parti's text-to-image generation pipeline, data cards serve several critical technical functions:

1. **Training Transparency**: Document what visual concepts, text relationships, and distributions the model was exposed to during training

2. **Debugging Aid**: Help developers trace unexpected model behaviors back to potential training data characteristics

3. **Performance Context**: Provide context for interpreting evaluation metrics based on dataset composition

4. **Deployment Guidance**: Offer technical guidelines for appropriate deployment scenarios based on training data limitations

## Accessing Data Cards

The data cards can be accessed in the repository's `data_cards` directory. The FIT400M data card is referenced in [data_cards/fit400m.md]() which points to a PDF document containing the full information.

Sources:
- [data_cards/fit400m.md]()

---

# Page: FIT400M Data Card

# FIT400M Data Card

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data_cards/fit400m.md](data_cards/fit400m.md)
- [data_cards/fit400m_data_card.pdf](data_cards/fit400m_data_card.pdf)

</details>



## Purpose and Scope

This page provides information about the FIT400M data card included in the Parti repository. Data cards are standardized documentation that describe datasets used in machine learning models, including their composition, collection methodology, intended uses, limitations, and ethical considerations.

For information about how the Parti model architecture works and processes data, see [Model Architecture](#1.1).

## Accessing the Data Card

The FIT400M data card is available in PDF format at [data_cards/fit400m_data_card.pdf]() as referenced in the repository file [data_cards/fit400m.md]().

Sources: [data_cards/fit400m.md]()

## Position in Parti System Architecture

Based on the system architecture diagrams, FIT400M appears to be categorized as a supporting system for the Parti model, potentially serving as training data. The following diagram illustrates where FIT400M fits within the broader Parti ecosystem:

```mermaid
flowchart TD
    subgraph "Data Resources"
        FIT400M["FIT400M Dataset"]
        PartiPrompts["PartiPrompts (P2)"]
    end
    
    subgraph "Processing Pipeline"
        TextProc["Text Processing"]
        ImgProc["Image Processing"]
        VitVQGAN["ViT-VQGAN Tokenizer"]
    end
    
    subgraph "Core Model Components"
        TextEncoder["Text Encoder"]
        Decoder["Autoregressive Decoder"]
        ImageReconstruction["Image Reconstruction"]
    end
    
    FIT400M -->|"Potential training data"| TextProc
    FIT400M -->|"Potential training data"| ImgProc
    PartiPrompts -->|"Evaluation prompts"| TextProc
    
    TextProc --> TextEncoder
    ImgProc --> VitVQGAN
    VitVQGAN -->|"Image tokens"| Decoder
    TextEncoder -->|"Text encoding"| Decoder
    Decoder -->|"Generated tokens"| ImageReconstruction
    VitVQGAN -->|"Token to image mapping"| ImageReconstruction
```

Sources: Based on System Components and Data Flow diagram provided in the context

## Typical Data Card Structure

While the specific contents are in the PDF document, data cards typically have a structure similar to the following:

```mermaid
flowchart TD
    DataCard["FIT400M Data Card"]
    
    DataCard --> Overview["Dataset Overview"]
    Overview --> Purpose["Purpose and Motivation"]
    Overview --> Scale["Scale and Statistics"]
    
    DataCard --> Composition["Dataset Composition"]
    Composition --> DataSources["Data Sources"]
    Composition --> ContentTypes["Content Types"]
    Composition --> Filtering["Filtering Criteria"]
    
    DataCard --> Preprocessing["Preprocessing Methodology"]
    Preprocessing --> TextProc["Text Processing"]
    Preprocessing --> ImageProc["Image Processing"]
    
    DataCard --> Ethics["Ethical Considerations"]
    Ethics --> Bias["Bias Analysis"]
    Ethics --> Privacy["Privacy Protections"]
    
    DataCard --> Usage["Usage Guidelines"]
    Usage --> Recommendations["Recommended Uses"]
    Usage --> Limitations["Limitations"]
    
    DataCard --> License["Licensing Information"]
```

Sources: Standard data card format in ML research

## Probable Dataset Characteristics

Based on the name "FIT400M" and the context of text-to-image models:

1. The "400M" likely indicates approximately 400 million entries
2. FIT may stand for "Filtered Image-Text" pairs or similar
3. The dataset likely contains paired text prompts and corresponding images
4. It's probably used for training the Parti model variants

## Likely Integration with Parti Training Pipeline

If FIT400M follows typical patterns for text-to-image training datasets, it would likely integrate with the Parti training pipeline as follows:

```mermaid
sequenceDiagram
    participant FIT400M as "FIT400M Dataset"
    participant TextPreproc as "Text Preprocessing"
    participant ImgPreproc as "Image Preprocessing"
    participant TextEnc as "Text Encoder"
    participant VQGAN as "ViT-VQGAN Tokenizer"
    participant Training as "Model Training"
    
    FIT400M->>TextPreproc: Text components (captions/prompts)
    TextPreproc->>TextEnc: Normalized & tokenized text
    TextEnc->>Training: Encoded text representations
    
    FIT400M->>ImgPreproc: Image components
    ImgPreproc->>VQGAN: Processed images
    VQGAN->>Training: Discrete image tokens
    
    Training->>Training: Train Parti to generate image tokens from text
```

Sources: Based on Text-to-Image Generation Pipeline diagram provided in the context

## Relationship to Model Scaling

If FIT400M was used for training the Parti model, it would have been used across the different model scales as shown in the Model Scaling and Performance Relationship diagram:

| Model Size | Parameters | Capabilities |
|------------|------------|--------------|
| Parti 350M | 350 million | Basic capabilities |
| Parti 750M | 750 million | Improved fidelity |
| Parti 3B | 3 billion | Better compositions |
| Parti 20B | 20 billion | High fidelity + complex scenes |

## Related Resources

- For an overview of all data cards in the repository, see [Data Cards](#3).
- For information about the evaluation framework used with Parti, see [Evaluation Framework](#2).
- For details about the PartiPrompts benchmark, see [PartiPrompts (P2) Benchmark](#2.1).

Sources: [data_cards/fit400m.md]()

---

# Page: Contributing & License

# Contributing & License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [docs/contributing.md](docs/contributing.md)

</details>



This document outlines the contribution guidelines and licensing information for the Parti (Pathways Autoregressive Text-to-Image) repository. For information about the model architecture and technical details, see [Overview](#1) and [Model Architecture](#1.1).

## Contribution Status

The Parti repository currently has specific limitations regarding external contributions.

```mermaid
flowchart TD
    A["Contribution Status"] --> B["Not Accepting Pull Requests"]
    A --> C["Contributor License Agreement Required"]
    A --> D["Google's Open Source Community Guidelines"]
    
    B --> B1["No external code contributions"]
    C --> C1["CLA must be signed via developers.google.com"]
    D --> D1["Code of conduct for participation"]
```

Sources: [docs/contributing.md:1-24]()

### Current Contribution Policy

As stated explicitly in the contribution guidelines, the Parti project is **not accepting pull requests** at this time. This means that while the code is open source and available for use according to the license terms, the maintainers are not currently incorporating community code contributions into the main repository.

```
We are not accepting pull requests at this time.
```

This limitation applies to code submissions but does not prevent users from:
- Forking the repository
- Using the code according to the license terms
- Creating derivative works (subject to license conditions)
- Reporting issues (though code fixes may not be merged)

Sources: [docs/contributing.md:3](), [docs/contributing.md:19]()

### Contributor License Agreement

Although pull requests are not being accepted currently, any future contributions to the project would require signing a Contributor License Agreement (CLA).

```mermaid
sequenceDiagram
    participant Contributor
    participant CLA as "CLA System"
    participant Google as "Google Repository"
    
    Contributor->>CLA: Visit CLA portal
    Note over Contributor,CLA: https://cla.developers.google.com/
    CLA->>Contributor: Present CLA terms
    Contributor->>CLA: Sign agreement
    CLA->>Google: Record CLA acceptance
    
    Note over Contributor,Google: CLA generally only needs to be submitted once
```

Key points about the CLA:
- Contributors retain copyright to their contributions
- The CLA gives Google permission to use and redistribute contributions
- A CLA only needs to be submitted once (even for different Google projects)
- Both individual and corporate CLAs are available

Sources: [docs/contributing.md:5-15]()

### Community Guidelines

All interactions related to this project must follow [Google's Open Source Community Guidelines](https://opensource.google/conduct/), which establish standards for respectful and constructive community participation.

Sources: [docs/contributing.md:21-24]()

## License Information

The Parti repository is licensed under the Apache License, Version 2.0, which is a permissive open source license.

```mermaid
flowchart TD
    License["Apache License 2.0"] --> Permissions["Permissions"]
    License --> Conditions["Conditions"]
    License --> Limitations["Limitations"]
    
    Permissions --> P1["Commercial use"]
    Permissions --> P2["Modification"]
    Permissions --> P3["Distribution"]
    Permissions --> P4["Patent use"]
    Permissions --> P5["Private use"]
    
    Conditions --> C1["License and copyright notice"]
    Conditions --> C2["State changes"]
    
    Limitations --> L1["Trademark use"]
    Limitations --> L2["Liability"]
    Limitations --> L3["Warranty"]
```

Sources: [LICENSE:1-202]()

### Key License Terms

The Apache License 2.0 grants users significant freedom to use and modify the code with some important conditions:

| Permission | Description |
|------------|-------------|
| Use and Modification | You can use, modify, and distribute the code |
| Commercial Use | You can use the code for commercial purposes |
| Patent Rights | The license provides an express grant of patent rights from contributors |
| Redistribution | You can redistribute the code in source or binary form |

| Requirement | Description |
|-------------|-------------|
| License Copy | Include a copy of the license with any distribution |
| Copyright Notice | Retain all copyright, patent, and attribution notices |
| Modification Notice | Clearly mark any modifications you make |
| NOTICE File | If present, include the NOTICE file with distributions |

| Limitation | Description |
|------------|-------------|
| Trademark Use | Does not grant permission to use trademarks of contributors |
| Warranty | No warranty or liability is provided |

Sources: [LICENSE:67-176]()

### License Application to Repository Components

The Apache License 2.0 applies to all components of the Parti repository, including:

```mermaid
flowchart LR
    License["Apache License 2.0"] --> Components["Repository Components"]
    
    Components --> ModelCode["Model Code"]
    Components --> Evaluation["Evaluation Framework"]
    Components --> Documentation["Documentation"]
    Components --> Benchmarks["PartiPrompts Benchmark"]
    
    ModelCode --> MC1["Text Encoder"]
    ModelCode --> MC2["Autoregressive Decoder"] 
    ModelCode --> MC3["ViT-VQGAN Tokenizer"]
    
    Evaluation --> E1["FID Score Implementation"]
    Evaluation --> E2["Benchmark Scripts"]
```

When using any component of the Parti repository, users must adhere to the terms of the Apache License 2.0, including maintaining copyright notices and documenting any changes made to the original code.

Sources: [LICENSE:1-202]()

## Relationship Between License and Contributions

The relationship between the Apache License 2.0 and the contribution process establishes the legal framework for the Parti project.

```mermaid
flowchart TD
    subgraph "License Framework"
        AL["Apache License 2.0"]
        CLA["Contributor License Agreement"]
        COND["License Conditions"]
    end
    
    subgraph "User Rights"
        USE["Use Rights"]
        MOD["Modification Rights"]
        DIST["Distribution Rights"] 
    end
    
    AL --> USE
    AL --> MOD
    AL --> DIST
    
    CLA --> CONTRIB["Contribution Process"]
    CONTRIB --> CURRENT["Currently Closed"]
    
    COND --> REQ["License Requirements"]
    REQ --> REQ1["Include License"]
    REQ --> REQ2["State Changes"]
    REQ --> REQ3["Retain Notices"]
```

Key points about this relationship:
- The Apache License 2.0 governs how the code can be used, regardless of contribution status
- The CLA would govern contributions if they were being accepted
- Users can create derivative works even without the ability to contribute back
- All derivative works must comply with the Apache License 2.0 terms

Sources: [LICENSE:131-137](), [docs/contributing.md:1-24]()

## Practical Implications for Users

Understanding how the license and contribution guidelines affect your use of the Parti repository:

| Use Case | Permitted | Requirements |
|----------|-----------|--------------|
| Using the code for research | Yes | Include license and attribution |
| Modifying the code | Yes | Document changes, include license |
| Distributing modified code | Yes | Include license, document changes |
| Contributing changes back | Not currently | N/A (not accepting PRs) |
| Commercial use | Yes | Include license and attribution |
| Patent implementation | Yes | Subject to license terms |

These practical implications help users understand what they can and cannot do with the Parti codebase while remaining compliant with the license terms.

Sources: [LICENSE:67-129](), [docs/contributing.md:3]()

## Contact Information

While the repository is not accepting direct code contributions, users with questions about the license or usage of the code should refer to:

1. The original repository: https://github.com/google-research/parti
2. Google's Open Source documentation: https://opensource.google/

For specific CLA information, visit: https://cla.developers.google.com/

Sources: [docs/contributing.md:10]()