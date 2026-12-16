<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/magvit · page 7 Pretrained Models · fetched 2026-11-24 -->

# Pretrained Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [videogvt/configs/maskgvt_bair_config.py](videogvt/configs/maskgvt_bair_config.py)

</details>



This page documents the pretrained models available in the MAGVIT system, including their specifications, capabilities, and usage patterns. For information about model architecture details, see [Transformer Models](#2.2) and [3D-VQ Tokenizer](#2.1).

## Model Overview

MAGVIT provides two categories of pretrained models that work together:

1. **3D-VQ Tokenizers**: Convert video frames into discrete tokens
2. **Transformer Models**: Process tokens for various video generation and prediction tasks

Each transformer model must be paired with its corresponding 3D-VQ tokenizer trained on the same dataset and with the same model size.

Sources: [README.md:70-81](). [README.md:83-98]().

## Model Variants and Capabilities

### Available Model Sizes

MAGVIT models come in two primary sizes:

- **Base (B)**: Smaller parameter count, faster inference
- **Large (L)**: Larger parameter count, better quality results

```mermaid
flowchart LR
    subgraph "Model Sizes"
        B["Base (B)"]
        L["Large (L)"]
    end
    
    subgraph "Performance"
        B --> BP["Faster Inference\nLower Memory Requirements"]
        L --> LP["Higher Quality Results\nBetter Metrics"]
    end
```

Sources: [README.md:72-81](). [README.md:89-98]().

### Dataset-Specific Models

Models are trained on specific datasets to handle different video domains and tasks:

| Dataset | Resolution | Typical Use Cases |
|---------|------------|-------------------|
| BAIR Robot Pushing | 64×64 | Robot action prediction, controlled generation |
| UCF-101 | 128×128 | Human action generation, class-conditional generation |
| Kinetics-600 | 128×128 | Diverse action prediction, human activities |
| Something-Something-v2 | 128×128 | Object interaction, multi-task generation |

Sources: [README.md:72-81]().

### Task-Specific Models

MAGVIT transformer models are specialized for different video synthesis tasks:

```mermaid
flowchart TD
    subgraph "MAGVIT Transformer Models"
        CC["Class-conditional\nGeneration"]
        FP["Frame Prediction"]
        MT["Multi-task"]
    end
    
    CC --> UC["UCF-101 Dataset\nGenerate videos from class labels"]
    FP --> BR["BAIR Robot Pushing\nPredict future frames"]
    FP --> KI["Kinetics-600\nPredict future frames"]
    MT --> MBR["BAIR Robot Pushing\nMultiple video editing tasks"]
    MT --> SS["Something-Something-v2\nMultiple video editing tasks"]
```

Sources: [README.md:83-98]().

## 3D-VQ Tokenizer Models

The following table lists the available 3D-VQ tokenizer models:

| Size | Input Dimensions | Output Dimensions | Codebook Size | Dataset |
|------|-----------------|------------------|--------------|----------|
| B | 16 frames × 64×64 | 4×16×16 | 1024 | BAIR Robot Pushing |
| L | 16 frames × 64×64 | 4×16×16 | 1024 | BAIR Robot Pushing |
| B | 16 frames × 128×128 | 4×16×16 | 1024 | UCF-101 |
| L | 16 frames × 128×128 | 4×16×16 | 1024 | UCF-101 |
| B | 16 frames × 128×128 | 4×16×16 | 1024 | Kinetics-600 |
| L | 16 frames × 128×128 | 4×16×16 | 1024 | Kinetics-600 |
| B | 16 frames × 128×128 | 4×16×16 | 1024 | Something-Something-v2 |
| L | 16 frames × 128×128 | 4×16×16 | 1024 | Something-Something-v2 |

All tokenizers compress videos both spatially (16× reduction) and temporally (4× reduction), converting them into sequences of discrete tokens from a codebook of 1024 possible values.

Sources: [README.md:70-81]().

## Transformer Models

The following transformer models are available for different tasks:

| Task | Size | Dataset | FVD Score |
|------|------|---------|-----------|
| Class-conditional | B | UCF-101 | 159 |
| Class-conditional | L | UCF-101 | 76 |
| Frame prediction | B | BAIR Robot Pushing | 76 (48) |
| Frame prediction | L | BAIR Robot Pushing | 62 (31) |
| Frame prediction (5) | B | Kinetics-600 | 24.5 |
| Frame prediction (5) | L | Kinetics-600 | 9.9 |
| Multi-task-8 | B | BAIR Robot Pushing | 32.8 |
| Multi-task-8 | L | BAIR Robot Pushing | 22.8 |
| Multi-task-10 | B | Something-Something-v2 | 43.4 |
| Multi-task-10 | L | Something-Something-v2 | 27.3 |

*Lower FVD (Fréchet Video Distance) scores indicate better quality results.*

Sources: [README.md:83-98]().

## Model Pairing and Dependencies

The relationship between tokenizers and transformers is critical to using the models properly:

```mermaid
flowchart TD
    subgraph "3D-VQ Tokenizers"
        VQB_BAIR["BAIR 3D-VQ B"]
        VQL_BAIR["BAIR 3D-VQ L"]
        VQB_UCF["UCF-101 3D-VQ B"]
        VQL_UCF["UCF-101 3D-VQ L"]
        VQB_KIN["Kinetics-600 3D-VQ B"]
        VQL_KIN["Kinetics-600 3D-VQ L"]
        VQB_SS["Something-Something 3D-VQ B"]
        VQL_SS["Something-Something 3D-VQ L"]
    end
    
    subgraph "Transformer Models"
        TB_BAIR_FP["BAIR Frame Prediction B"]
        TL_BAIR_FP["BAIR Frame Prediction L"]
        TB_BAIR_MT["BAIR Multi-task B"]
        TL_BAIR_MT["BAIR Multi-task L"]
        TB_UCF_CC["UCF-101 Class-conditional B"]
        TL_UCF_CC["UCF-101 Class-conditional L"]
        TB_KIN_FP["Kinetics-600 Frame Prediction B"]
        TL_KIN_FP["Kinetics-600 Frame Prediction L"]
        TB_SS_MT["Something-Something Multi-task B"]
        TL_SS_MT["Something-Something Multi-task L"]
    end
    
    VQB_BAIR --> TB_BAIR_FP
    VQL_BAIR --> TL_BAIR_FP
    VQB_BAIR --> TB_BAIR_MT
    VQL_BAIR --> TL_BAIR_MT
    VQB_UCF --> TB_UCF_CC
    VQL_UCF --> TL_UCF_CC
    VQB_KIN --> TB_KIN_FP
    VQL_KIN --> TL_KIN_FP
    VQB_SS --> TB_SS_MT
    VQL_SS --> TL_SS_MT
```

**Important**: Each transformer model must be used with its corresponding 3D-VQ tokenizer of the same dataset and model size. Mismatched models will not function properly.

Sources: [README.md:85](). [videogvt/configs/maskgvt_bair_config.py:65-67]().

## Model Checkpoints and Availability

The repository includes references to checkpoint paths for evaluation purposes. For example, the BAIR Robot Pushing models have checkpoint paths defined in the configuration:

```
'B': 'gs://magvit/models/bair_gvt_base_fp1'
'L': 'gs://magvit/models/bair_gvt_large_fp1'
```

According to the README, there's a note regarding the release of pretrained model weights, which is discussed in issue #16 of the repository. Users should refer to this issue for the latest information on accessing the pretrained models.

Sources: [README.md:66-68](). [videogvt/configs/maskgvt_bair_config.py:88-91]().

## Using Pretrained Models

When using pretrained models, it's important to note:

1. Model pairs must match in both dataset and size
2. Input dimensions must match the expected tokenizer input
3. For frame prediction tasks, the number of conditioning frames must be specified
4. For class-conditional generation, valid class labels must be provided

The codebase contains configuration files for each dataset, which specify the appropriate parameters for using pretrained models. For example, the BAIR Robot Pushing configuration (`maskgvt_bair_config.py`) sets up frame prediction with specific parameters:

- Frame prediction uses 1 conditioning frame
- Input resolution is 64×64
- The appropriate VQ model configuration is loaded based on model size

Sources: [videogvt/configs/maskgvt_bair_config.py:58-67]().

## Model Performance Metrics

MAGVIT models are evaluated using various metrics, with Fréchet Video Distance (FVD) being the primary quality metric (lower is better). As shown in the tables above, the Large (L) models consistently outperform Base (B) models across all tasks and datasets.

For specific tasks, additional metrics may be used:
- SSIM and PSNR for frame prediction quality
- LPIPS for perceptual similarity
- Inception Score for class-conditional generation

Sources: [README.md:87-98](). [videogvt/configs/maskgvt_bair_config.py:100-102]().

---

