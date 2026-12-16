<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/maxim · page 3 Image Processing Tasks · fetched 2026-11-24 -->

# Image Processing Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [maxim/predict.py](maxim/predict.py)

</details>



This page provides a comprehensive overview of the image processing tasks supported by the MAXIM (Multi-Axis MLP for Image Processing) framework. MAXIM is designed to handle multiple foundational image restoration and enhancement tasks using a unified architecture with task-specific training. For information about the model architecture itself, see [Multi-Axis MLP Architecture](#5.1).

## Overview of Supported Tasks

MAXIM supports five primary image processing tasks, each addressing specific types of image degradation or enhancement needs:

```mermaid
flowchart TD
    MAXIM["MAXIM Framework"] --> Denoising["Image Denoising"]
    MAXIM --> Deblurring["Image Deblurring"]
    MAXIM --> Deraining["Image Deraining"]
    MAXIM --> Dehazing["Image Dehazing"]
    MAXIM --> Enhancement["Image Enhancement"]
    
    Denoising --> DenoisingDS["Datasets: SIDD, DND"]
    Deblurring --> DeblurringDS["Datasets: GoPro, HIDE, REDS, RealBlur"]
    Deraining --> DerainingDS["Datasets: Rain13k, Raindrop"]
    Dehazing --> DehazingDS["Datasets: RESIDE-Indoor, RESIDE-Outdoor"]
    Enhancement --> EnhancementDS["Datasets: LOL, FiveK"]
```

Sources: [README.md:86-99](). [predict.py:44-75]()

## Task-Specific Model Variants

MAXIM employs two model variants across different tasks:

```mermaid
graph TB
    subgraph "MAXIM Model Variants"
        MAXIM2S["MAXIM-2S (14.1M params, 216G FLOPs)"]
        MAXIM3S["MAXIM-3S (22.2M params, 339G FLOPs)"]
    end
    
    subgraph "Image Processing Tasks"
        Denoising["Denoising (SIDD, DND)"]
        Deblurring["Deblurring (GoPro, HIDE, REDS, RealBlur)"]
        Deraining["Deraining (Rain13k, Raindrop)"]
        Dehazing["Dehazing (RESIDE-Indoor, RESIDE-Outdoor)"]
        Enhancement["Enhancement (LOL, FiveK)"]
    end
    
    MAXIM3S --> Denoising
    MAXIM3S --> Deblurring
    MAXIM2S --> Deraining
    MAXIM2S --> Dehazing
    MAXIM2S --> Enhancement
```

Sources: [README.md:86-99]()

## Common Processing Pipeline

All image processing tasks in MAXIM follow a similar input-output pipeline, regardless of the specific task:

```mermaid
flowchart LR
    Input["Input Degraded Image"] --> Preprocessing["Preprocessing"]
    Preprocessing --> |"1. Make shape even"| Padding1["Even shape padding"]
    Preprocessing --> |"2. Pad to multiple of 64"| Padding2["Mod padding"]
    Preprocessing --> |"3. Expand dimensions"| BatchFormat["Add batch dimension"]
    
    BatchFormat --> ModelInference["MAXIM Model Inference"]
    
    ModelInference --> Postprocessing["Postprocessing"]
    Postprocessing --> |"1. Extract outputs"| ExtractOutput["Handle multi-scale outputs"]
    Postprocessing --> |"2. Remove padding"| Unpadding["Restore original dimensions"]
    Postprocessing --> |"3. Clip values"| ClipValues["Clip to range 0-1"]
    
    ClipValues --> Output["Enhanced Output Image"]
```

Sources: [predict.py:112-146]()

## Detailed Task Descriptions

### 1. Image Denoising

Image denoising focuses on removing noise artifacts from images while preserving important details and structures.

**Implementation Details:**
- Uses the MAXIM-3S model variant (22.2M parameters)
- Trained and evaluated on SIDD and DND datasets
- Achieves 39.96 PSNR / 0.960 SSIM on SIDD and 39.84 PSNR / 0.954 SSIM on DND

**Practical Applications:**
- Low-light photography enhancement
- Medical imaging clarity
- Improving computer vision system inputs

Sources: [README.md:87-88](), [predict.py:44-45]()

### 2. Image Deblurring

Image deblurring aims to restore sharp, clear images from blurry inputs caused by camera motion, defocus, or other factors.

**Implementation Details:**
- Uses the MAXIM-3S model variant (22.2M parameters)
- Multiple dataset specializations:
  - GoPro (motion blur): 32.86 PSNR / 0.961 SSIM
  - HIDE: 32.83 PSNR / 0.956 SSIM
  - REDS: 28.93 PSNR / 0.865 SSIM
  - RealBlur-R: 39.45 PSNR / 0.962 SSIM
  - RealBlur-J: 32.84 PSNR / 0.935 SSIM

**Practical Applications:**
- Surveillance footage enhancement
- Smartphone photography improvement
- Document scanning clarity

Sources: [README.md:89-93](), [predict.py:46-56]()

### 3. Image Deraining

Image deraining focuses on removing rain streaks or raindrops from images to restore clear visibility.

**Implementation Details:**
- Uses the MAXIM-2S model variant (14.1M parameters)
- Two specialized models:
  - Rain streak removal (Rain13k dataset): 33.24 PSNR / 0.933 SSIM
  - Raindrop removal (Raindrop dataset): 31.87 PSNR / 0.935 SSIM

**Practical Applications:**
- Outdoor surveillance systems
- Autonomous driving in adverse weather
- Enhancing outdoor photography

Sources: [README.md:94-95](), [predict.py:58-62]()

### 4. Image Dehazing

Image dehazing aims to remove atmospheric haze, fog, or smoke from images to restore visibility and color fidelity.

**Implementation Details:**
- Uses the MAXIM-2S model variant (14.1M parameters)
- Two environment specializations:
  - Indoor dehazing (RESIDE-Indoor): 38.11 PSNR / 0.991 SSIM
  - Outdoor dehazing (RESIDE-Outdoor): 34.19 PSNR / 0.985 SSIM

**Practical Applications:**
- Landscape photography enhancement
- Outdoor security systems
- Satellite and aerial imagery improvement

Sources: [README.md:96-97](), [predict.py:64-68]()

### 5. Image Enhancement

Image enhancement improves overall image quality, addressing issues like low-light conditions or color/contrast adjustments.

**Implementation Details:**
- Uses the MAXIM-2S model variant (14.1M parameters)
- Two enhancement specializations:
  - Low-light enhancement (LOL dataset): 23.43 PSNR / 0.863 SSIM
  - Photo retouching (FiveK dataset): 26.15 PSNR / 0.945 SSIM

**Practical Applications:**
- Night photography improvement
- Automated photo editing
- Improving visibility in dark scenes

Sources: [README.md:98-99](), [predict.py:70-74]()

## Performance Summary

The following table summarizes the performance metrics for each task and dataset:

| Task | Dataset | Model Variant | Parameters | FLOPs | PSNR | SSIM |
|:-----|:--------|:--------------|:-----------|:------|:-----|:-----|
| Denoising | SIDD | MAXIM-3S | 22.2M | 339G | 39.96 | 0.960 |
| Denoising | DND | MAXIM-3S | 22.2M | 339G | 39.84 | 0.954 |
| Deblurring | GoPro | MAXIM-3S | 22.2M | 339G | 32.86 | 0.961 |
| Deblurring | HIDE | MAXIM-3S | 22.2M | 339G | 32.83 | 0.956 |
| Deblurring | REDS | MAXIM-3S | 22.2M | 339G | 28.93 | 0.865 |
| Deblurring | RealBlur-R | MAXIM-3S | 22.2M | 339G | 39.45 | 0.962 |
| Deblurring | RealBlur-J | MAXIM-3S | 22.2M | 339G | 32.84 | 0.935 |
| Deraining | Rain13k | MAXIM-2S | 14.1M | 216G | 33.24 | 0.933 |
| Deraining | Raindrop | MAXIM-2S | 14.1M | 216G | 31.87 | 0.935 |
| Dehazing | RESIDE-Indoor | MAXIM-2S | 14.1M | 216G | 38.11 | 0.991 |
| Dehazing | RESIDE-Outdoor | MAXIM-2S | 14.1M | 216G | 34.19 | 0.985 |
| Enhancement | LOL | MAXIM-2S | 14.1M | 216G | 23.43 | 0.863 |
| Enhancement | FiveK | MAXIM-2S | 14.1M | 216G | 26.15 | 0.945 |

Sources: [README.md:86-99]()

## Task Selection and Model Loading

MAXIM's implementation allows for selecting specific task models at runtime through the prediction API:

```mermaid
graph TD
    Input["Input Image"] --> TaskSelection["Task Selection"]
    TaskSelection -->|"Image Denoising"| DenoisingModel["MAXIM-3S SIDD Model"]
    TaskSelection -->|"Image Deblurring"| DeblurringModels["MAXIM-3S Models"]
    TaskSelection -->|"Image Deraining"| DerainingModels["MAXIM-2S Models"]
    TaskSelection -->|"Image Dehazing"| DehazingModels["MAXIM-2S Models"]
    TaskSelection -->|"Image Enhancement"| EnhancementModels["MAXIM-2S Models"]
    
    DeblurringModels --> GoPro["GoPro Model"]
    DeblurringModels --> REDS["REDS Model"]
    DeblurringModels --> RealBlurR["RealBlur_R Model"]
    DeblurringModels --> RealBlurJ["RealBlur_J Model"]
    
    DerainingModels --> RainStreak["Rain Streak Model"]
    DerainingModels --> RainDrop["Rain Drop Model"]
    
    DehazingModels --> Indoor["Indoor Model"]
    DehazingModels --> Outdoor["Outdoor Model"]
    
    EnhancementModels --> LowLight["Low-light Model"]
    EnhancementModels --> Retouching["Retouching Model"]
    
    DenoisingModel --> Processing["Image Processing Pipeline"]
    GoPro --> Processing
    REDS --> Processing
    RealBlurR --> Processing
    RealBlurJ --> Processing
    RainStreak --> Processing
    RainDrop --> Processing
    Indoor --> Processing
    Outdoor --> Processing
    LowLight --> Processing
    Retouching --> Processing
    
    Processing --> Output["Enhanced Output Image"]
```

Sources: [predict.py:85-107](), [predict.py:108-112]()

## Using Task-Specific Models

To use MAXIM for a specific image processing task, you can either:

1. Use the run_eval.py command-line interface
2. Use the predict.py API directly
3. Use one of the demo interfaces (Colab, Replicate, or Hugging Face Spaces)

For usage examples, refer to the [Command Line Interface](#4.1) and [Prediction API](#4.2) documentation.

Sources: [README.md:104-171]()

---

