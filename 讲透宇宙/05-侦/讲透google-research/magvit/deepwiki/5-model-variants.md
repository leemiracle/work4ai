<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/magvit · page 5 Model Variants · fetched 2026-11-24 -->

# Model Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [videogvt/configs/maskgvt_bair_config.py](videogvt/configs/maskgvt_bair_config.py)
- [videogvt/configs/maskgvt_bair_multitask_config.py](videogvt/configs/maskgvt_bair_multitask_config.py)

</details>



This page describes the different model variants available in the MAGVIT (Masked Generative Video Transformer) system. It covers the model sizes, architectures, and variants specific to different datasets and tasks. For information about the overall system architecture, see [System Architecture](#2).

## Overview of Model Variants

MAGVIT consists of two primary model components that work together: the 3D Vector Quantization (3D-VQ) tokenizer and the transformer model. Each of these components comes in different variants optimized for specific datasets and tasks.

```mermaid
flowchart TD
    subgraph "MAGVIT Model Variants"
        subgraph "Model Components"
            3DVQ["3D-VQ Tokenizer"]
            TR["Transformer"]
        end

        subgraph "Model Sizes"
            B["Base (B)"]
            L["Large (L)"]
        end

        subgraph "Dataset Variants"
            BAIR["BAIR Robot Pushing"]
            UCF["UCF-101"]
            K600["Kinetics-600"]
            SSv2["Something-Something-v2"]
        end

        subgraph "Task Variants"
            CG["Class-conditional\nGeneration"]
            FP["Frame Prediction"]
            MT["Multi-task"]
        end

        3DVQ --> B
        3DVQ --> L
        TR --> B
        TR --> L
        
        B & L --> BAIR & UCF & K600 & SSv2
        
        BAIR --> FP & MT
        UCF --> CG
        K600 --> FP
        SSv2 --> MT
    end
```

Sources: [README.md:70-98]()

## Model Size Variants

MAGVIT offers two primary model size configurations: Base (B) and Large (L). These differ in their architecture, parameter count, and training duration.

| Aspect | Base (B) | Large (L) |
|--------|----------|-----------|
| Training Epochs (BAIR Frame Prediction) | 400 | 800 |
| Training Epochs (BAIR Multi-Task) | 1200 | 1600 |
| Parameter Count | Smaller | Larger |
| Performance (FVD) | Good | Better |

For example, on UCF-101 class-conditional generation, the Base model achieves an FVD of 159, while the Large model achieves a significantly better FVD of 76.

Sources: [README.md:89-90](), [videogvt/configs/maskgvt_bair_config.py:39-40](), [videogvt/configs/maskgvt_bair_multitask_config.py:46]()

## 3D-VQ Tokenizer Variants

The 3D-VQ tokenizer is responsible for converting video frames into discrete tokens. All 3D-VQ variants in MAGVIT share a common codebook size of 1024 tokens, but differ in their input resolution and dataset optimization.

```mermaid
flowchart TD
    subgraph "3D-VQ Tokenizer Variants"
        subgraph "BAIR Robot Pushing"
            BAIRB["3D-VQ Base"]
            BAIRL["3D-VQ Large"]
        end
        
        subgraph "UCF-101"
            UCFB["3D-VQ Base"]
            UCFL["3D-VQ Large"]
        end
        
        subgraph "Kinetics-600"
            K600B["3D-VQ Base"]
            K600L["3D-VQ Large"]
        end
        
        subgraph "Something-Something-v2"
            SSv2B["3D-VQ Base"]
            SSv2L["3D-VQ Large"]
        end
        
        INPUT1["Input: 16 frames × 64×64"]
        INPUT2["Input: 16 frames × 128×128"]
        OUTPUT["Output: 4×16×16 tokens"]
        CB["Codebook size: 1024"]
        
        INPUT1 --> BAIRB & BAIRL
        INPUT2 --> UCFB & UCFL & K600B & K600L & SSv2B & SSv2L
        
        BAIRB & BAIRL & UCFB & UCFL & K600B & K600L & SSv2B & SSv2L --> OUTPUT
        CB --> BAIRB & BAIRL & UCFB & UCFL & K600B & K600L & SSv2B & SSv2L
    end
```

Sources: [README.md:72-81]()

## Transformer Model Variants

The transformer component processes the tokens from the 3D-VQ tokenizer to generate new video content. Each transformer model must be paired with its corresponding 3D-VQ tokenizer of the same dataset and model size.

### Task-specific Transformer Variants

MAGVIT's transformer models are specialized for different tasks:

1. **Class-conditional Generation Transformers**: Generate videos based on class labels
   - Available for UCF-101 in both Base and Large sizes

2. **Frame Prediction Transformers**: Predict future frames based on past frames
   - Available for BAIR Robot Pushing and Kinetics-600 in both Base and Large sizes
   - Kinetics-600 models focus on 5-frame prediction

3. **Multi-task Transformers**: Handle multiple video generation and editing tasks
   - Available for BAIR Robot Pushing (8 tasks) and Something-Something-v2 (10 tasks)
   - Support tasks including frame prediction, frame interpolation, outpainting, and inpainting

```mermaid
flowchart TD
    subgraph "Transformer Model Variants by Task"
        subgraph "Class-conditional Generation"
            UCF_CG_B["UCF-101 Base\nFVD: 159"]
            UCF_CG_L["UCF-101 Large\nFVD: 76"]
        end
        
        subgraph "Frame Prediction"
            BAIR_FP_B["BAIR Base\nFVD: 76 (48)"]
            BAIR_FP_L["BAIR Large\nFVD: 62 (31)"]
            K600_FP_B["Kinetics-600 Base\nFVD: 24.5"]
            K600_FP_L["Kinetics-600 Large\nFVD: 9.9"]
        end
        
        subgraph "Multi-task"
            BAIR_MT_B["BAIR Base\n8 tasks\nFVD: 32.8"]
            BAIR_MT_L["BAIR Large\n8 tasks\nFVD: 22.8"]
            SSv2_MT_B["Something-Something-v2 Base\n10 tasks\nFVD: 43.4"]
            SSv2_MT_L["Something-Something-v2 Large\n10 tasks\nFVD: 27.3"]
        end
        
        CG["Class-conditional\nGeneration"]
        FP["Frame Prediction"]
        MT["Multi-task Learning"]
        
        CG --> UCF_CG_B & UCF_CG_L
        FP --> BAIR_FP_B & BAIR_FP_L & K600_FP_B & K600_FP_L
        MT --> BAIR_MT_B & BAIR_MT_L & SSv2_MT_B & SSv2_MT_L
    end
```

Sources: [README.md:87-98]()

## Multi-task Model Capabilities

The multi-task variants of MAGVIT are particularly versatile, supporting a variety of video generation and editing tasks within a single model. The BAIR Robot Pushing multi-task model supports 8 different tasks:

```mermaid
flowchart TD
    subgraph "BAIR Multi-task Model Capabilities"
        BAIR_MT["MAGVIT Multi-task Model"]
        
        FP["frame_prediction"]
        FI["frame_interpolation"]
        OH["outpainting_h\n(horizontal)"]
        OV["outpainting_v\n(vertical)"]
        OC["outpainting_c\n(central)"]
        ODV["outpainting_dv\n(dynamic vertical)"]
        IC["inpainting_c\n(central)"]
        IDV["inpainting_dv\n(dynamic central)"]
        
        BAIR_MT --> FP & FI & OH & OV & OC & ODV & IC & IDV
    end
```

Sources: [videogvt/configs/maskgvt_bair_multitask_config.py:50-59]()

## Configuration Differences

The configuration for each model variant is defined in specific Python files with parameters tailored to the dataset and task. For example, BAIR Robot Pushing models use a lower resolution (64×64) compared to other datasets (128×128).

### Base vs Large Configuration Differences

Key differences in configuration between Base and Large models include:

- **Training Duration**: Large models train for approximately twice as many epochs as Base models
- **Performance**: Large models consistently achieve better FVD scores across all tasks
- **Model Size**: Large models have more parameters, enabling better performance at the cost of increased computational requirements

### Task-Specific Configuration Features

Each task has specific configuration parameters that define its behavior:

1. **Frame Prediction**: 
   - Sets the number of conditioning frames (typically 1)
   - Uses "cond->input" conditioning mode

2. **Multi-task**:
   - Defines a list of supported tasks (up to 8 for BAIR, up to 10 for Something-Something-v2)
   - Configures specific conditioning regions for different outpainting and inpainting tasks
   - Uses "mask+refine+recons" weight mode

Sources: [videogvt/configs/maskgvt_bair_config.py:58-63](), [videogvt/configs/maskgvt_bair_multitask_config.py:49-76]()

## Performance Summary

The following table summarizes the performance (measured in FVD - Fréchet Video Distance, lower is better) of different MAGVIT model variants:

| Task | Dataset | Base (B) | Large (L) |
|------|---------|----------|-----------|
| Class-conditional | UCF-101 | 159 | 76 |
| Frame prediction | BAIR Robot Pushing | 76 (48) | 62 (31) |
| Frame prediction (5) | Kinetics-600 | 24.5 | 9.9 |
| Multi-task-8 | BAIR Robot Pushing | 32.8 | 22.8 |
| Multi-task-10 | Something-Something-v2 | 43.4 | 27.3 |

Sources: [README.md:87-98]()

---

