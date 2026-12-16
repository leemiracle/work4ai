<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/magvit · page 4 Datasets · fetched 2026-11-24 -->

# Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a technical overview of the datasets used for training and evaluating MAGVIT models. For detailed information about specific model architectures and components, please see [System Architecture](#2).

## Dataset Overview

MAGVIT leverages four primary datasets across its various video generation tasks. Each dataset has specific characteristics that make it suitable for particular video synthesis applications.

```mermaid
flowchart TD
    subgraph "MAGVIT Datasets"
        BAIR["BAIR Robot Pushing"]
        UCF["UCF-101"]
        KIN["Kinetics-600"]
        SSV2["Something-Something-v2"]
    end

    subgraph "Primary Tasks"
        FP["Frame Prediction"]
        CG["Class-conditional Generation"]
        MT["Multi-task Learning"]
    end

    BAIR --> FP
    BAIR --> MT
    UCF --> CG
    KIN --> FP
    SSV2 --> MT
    SSV2 --> FP
```

Sources: [README.md:72-98]()

## Dataset Specifications

Each dataset used in MAGVIT has specific technical specifications that determine how models are trained and evaluated on them.

| Dataset | Resolution | Frame Count | Primary Task(s) | Model Variants | Codebook Size |
|---------|------------|-------------|----------------|----------------|---------------|
| BAIR Robot Pushing | 64×64 | 16 frames | Frame prediction, Multi-task | B, L | 1024 |
| UCF-101 | 128×128 | 16 frames | Class-conditional generation | B, L | 1024 |
| Kinetics-600 | 128×128 | 16 frames | Frame prediction | B, L | 1024 |
| Something-Something-v2 | 128×128 | 16 frames | Multi-task, Frame prediction | B, L | 1024 |

Sources: [README.md:72-81]()

## Dataset-Model Compatibility

The MAGVIT architecture requires specific tokenizer-transformer pairings for each dataset. Each 3D-VQ tokenizer and transformer model is trained on a particular dataset, and they must be used together for optimal performance.

```mermaid
graph TD
    subgraph "3D-VQ Tokenizers"
        TB["BAIR_3DVQ_B"]
        TBL["BAIR_3DVQ_L"]
        TU["UCF_3DVQ_B"]
        TUL["UCF_3DVQ_L"]
        TK["KIN_3DVQ_B"]
        TKL["KIN_3DVQ_L"]
        TS["SS_3DVQ_B"]
        TSL["SS_3DVQ_L"]
    end

    subgraph "Transformer Models"
        MB["BAIR_Transformer_B"]
        MBL["BAIR_Transformer_L"]
        MU["UCF_Transformer_B"]
        MUL["UCF_Transformer_L"]
        MK["KIN_Transformer_B"]
        MKL["KIN_Transformer_L"]
        MS["SS_Transformer_B"]
        MSL["SS_Transformer_L"]
    end

    TB --> MB
    TBL --> MBL
    TU --> MU
    TUL --> MUL
    TK --> MK
    TKL --> MKL
    TS --> MS
    TSL --> MSL
```

Sources: [README.md:83-86]()

## Dataset Processing Pipeline

The following diagram illustrates how video data from each dataset flows through the MAGVIT preprocessing and tokenization pipeline:

```mermaid
flowchart TD
    A["Raw Video Datasets"]
    B["Preprocess Video"]
    C["Extract 16 Frames"]
    D["Resize to Dataset Resolution"]
    E["3D-VQ Tokenization"]
    F["Temporal Compression 4x"]
    G["Spatial Compression 16x16"]
    H["Discrete Tokens"]
    I["Transformer Processing"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    
    BR["BAIR: 64×64"]
    UC["UCF-101: 128×128"]
    KI["Kinetics-600: 128×128"]
    SS["SS-v2: 128×128"]
    
    BR -.-> D
    UC -.-> D
    KI -.-> D
    SS -.-> D
```

Sources: [README.md:72-81]()

## Performance Benchmarks

The table below shows the performance of MAGVIT models on different datasets, measured using Fréchet Video Distance (FVD) metric (lower is better):

| Dataset | Task | Model Size | FVD Score |
|---------|------|------------|-----------|
| UCF-101 | Class-conditional | B | 159 |
| UCF-101 | Class-conditional | L | 76 |
| BAIR Robot Pushing | Frame prediction | B | 76 (48) |
| BAIR Robot Pushing | Frame prediction | L | 62 (31) |
| Kinetics-600 | Frame prediction (5) | B | 24.5 |
| Kinetics-600 | Frame prediction (5) | L | 9.9 |
| BAIR Robot Pushing | Multi-task-8 | B | 32.8 |
| BAIR Robot Pushing | Multi-task-8 | L | 22.8 |
| Something-Something-v2 | Multi-task-10 | B | 43.4 |
| Something-Something-v2 | Multi-task-10 | L | 27.3 |

Sources: [README.md:87-98]()

## Dataset-Task Relationship

Different datasets enable different video synthesis capabilities in the MAGVIT system:

```mermaid
graph TD
    subgraph "Datasets"
        BAIR["BAIR Robot Pushing"]
        UCF["UCF-101"]
        KIN["Kinetics-600"]
        SSV2["Something-Something-v2"]
    end

    subgraph "Tasks"
        FP["Frame Prediction"]
        CG["Class-conditional Generation"]
        MT["Multi-task Learning"]
        subgraph "Multi-task Capabilities"
            FI["Frame Interpolation"]
            OP["Outpainting"]
            IP["Inpainting"]
        end
    end

    BAIR --> FP
    BAIR --> MT
    MT --> FI
    MT --> OP
    MT --> IP
    UCF --> CG
    KIN --> FP
    SSV2 --> MT
    SSV2 --> FP
```

Sources: [README.md:28-30](), [README.md:87-98]()

## Dataset Details

For comprehensive information about each dataset, please refer to their dedicated pages:

- [BAIR Robot Pushing](#4.1): Robot arm manipulation dataset used for frame prediction and multi-task learning
- [UCF-101](#4.2): Human action recognition dataset used for class-conditional video generation
- [Kinetics-600](#4.3): Large-scale action recognition dataset used for frame prediction
- [Something-Something-v2](#4.4): Object interaction dataset used for multi-task learning and frame prediction

## Dataset Usage Notes

The MAGVIT repository trains tokenizers and transformers separately for each dataset. When using pretrained models, it's essential to pair the correct tokenizer with its corresponding transformer from the same dataset and model size variant. For example, the UCF-101 B tokenizer must be used with the UCF-101 B transformer.

Additionally, note that some datasets may contain usage limitations, including non-commercial use restrictions. Users should review the terms and conditions of each dataset before using the models trained on them.

Sources: [README.md:43-48](), [README.md:83-86]()

---

