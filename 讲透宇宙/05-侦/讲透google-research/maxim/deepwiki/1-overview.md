<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/maxim · page 1 Overview · fetched 2026-11-24 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



MAXIM (Multi-Axis MLP for Image Processing) is an image processing framework designed to perform a variety of restoration and enhancement tasks including denoising, deblurring, deraining, dehazing, and enhancement. This document provides an introduction to the MAXIM architecture, its key components, supported tasks, and basic usage information.

For detailed installation instructions, see [Installation and Setup](#2). For specifics on individual image processing tasks, see [Image Processing Tasks](#3).

Sources: [README.md:20-33]()

## System Architecture

MAXIM employs a Multi-Axis MLP architecture built on a UNet-like structure with specialized components for image processing tasks. The architecture processes images through encoder-decoder blocks with skip connections and cross-gating mechanisms.

### High-Level Architecture Overview

```mermaid
graph TD
    subgraph "MAXIM Architecture"
        Input["Input Image"] --> Encoder["Encoder Blocks"]
        Encoder --> Bottleneck["Bottleneck"]
        Bottleneck --> Decoder["Decoder Blocks"]
        Encoder -- "Skip Connections" --> CrossGating["Cross-Gating Block"]
        CrossGating --> Decoder
        Decoder --> Output["Output Image"]
    end

    subgraph "Core Components"
        MultiAxisMLP["Multi-Axis MLP Block"] --> GridGMLP["Grid gMLP Layer"]
        MultiAxisMLP --> BlockGMLP["Block gMLP Layer"]
        CrossGating2["Cross-Gating Block"] --> FeatureFusion["Feature Fusion"]
    end
```

Sources: [README.md:62-64]()

### Image Processing Pipeline

The following diagram illustrates the standard processing pipeline for an input image in MAXIM:

```mermaid
flowchart LR
    Input["Input Image"] --> Preprocess["Preprocessing"]
    Preprocess --> Model["MAXIM Model"]
    Model --> Postprocess["Postprocessing"]
    Postprocess --> Output["Enhanced Output"]

    subgraph "Preprocessing"
        Pad1["Make dimensions even"]
        Pad2["Pad to multiple of 64"]
        BatchFormat["Add batch dimension"]
    end

    subgraph "MAXIM Model"
        MaximBlock["Multi-Axis MLP Blocks"]
        SkipConnections["Skip Connections"]
        CrossGating["Cross-Gating"]
    end

    subgraph "Postprocessing"
        RemovePad["Remove padding"]
        ClipValues["Clip values to 0-1 range"]
    end
```

Sources: [README.md:62-64]()

## Model Variants

MAXIM offers two main model variants with different parameter counts and computational requirements:

| Model Variant | Parameters | FLOPs | Primary Use Cases |
|---------------|------------|-------|------------------|
| MAXIM-2S      | 14.1M      | 216G  | Deraining, Dehazing, Enhancement |
| MAXIM-3S      | 22.2M      | 339G  | Denoising, Deblurring |

Each variant is optimized for specific image processing tasks while maintaining the same architectural principles.

Sources: [README.md:85-99]()

## Supported Tasks and Datasets

MAXIM supports five main image processing tasks, each with specific datasets and performance metrics:

```mermaid
graph TD
    MAXIM["MAXIM Framework"] --> Denoising["Denoising<br>(SIDD, DND)"]
    MAXIM --> Deblurring["Deblurring<br>(GoPro, HIDE, REDS, RealBlur)"]
    MAXIM --> Deraining["Deraining<br>(Rain13k, Raindrop)"]
    MAXIM --> Dehazing["Dehazing<br>(RESIDE-Indoor, RESIDE-Outdoor)"]
    MAXIM --> Enhancement["Enhancement<br>(LOL, FiveK)"]

    subgraph "Task Performance Metrics"
        Metrics["PSNR, SSIM"]
    end
```

### Performance Summary

| Task | Dataset | PSNR | SSIM | Model Used |
|------|---------|------|------|------------|
| Denoising | SIDD | 39.96 | 0.960 | MAXIM-3S |
| Denoising | DND  | 39.84 | 0.954 | MAXIM-3S |
| Deblurring | GoPro | 32.86 | 0.961 | MAXIM-3S |
| Deblurring | RealBlur-R | 39.45 | 0.962 | MAXIM-3S |
| Deraining | Rain13k | 33.24 | 0.933 | MAXIM-2S |
| Dehazing | RESIDE-Indoor | 38.11 | 0.991 | MAXIM-2S |
| Enhancement | LOL | 23.43 | 0.863 | MAXIM-2S |

Sources: [README.md:85-99]()

## Usage Overview

MAXIM provides multiple interfaces for using the pre-trained models:

```mermaid
flowchart TD
    subgraph "MAXIM Usage Options"
        CLI["Command Line Interface<br>run_eval.py"] --> RunModel["Run pre-trained models"]
        API["Python API<br>predict.py"] --> Integration["Integration with applications"]
        Demo["Interactive Demos"] --> Colab["Colab Notebook"]
        Demo --> Replicate["Replicate Web Demo"]
        Demo --> HFSpaces["Hugging Face Spaces"]
    end

    subgraph "Example CLI Command"
        Example["python3 maxim/run_eval.py --task Denoising --ckpt_path ${CKPT_PATH} --input_dir input --output_dir output"]
    end
```

### Basic Usage Example

To run image processing on a sample image:

1. Download the appropriate checkpoint for your task
2. Use the run_eval.py script with the appropriate parameters:

```
python3 maxim/run_eval.py --task [Task] --ckpt_path [CHECKPOINT_PATH] \
  --input_dir [INPUT_DIRECTORY] --output_dir [OUTPUT_DIRECTORY] --has_target=False
```

Replace `[Task]` with one of: Denoising, Deblurring, Deraining, Dehazing, or Enhancement.

Sources: [README.md:103-171]()

## Available Implementations

MAXIM is available in multiple implementations:

1. Official implementation (this repository)
2. PyTorch implementation: maxim-pytorch
3. TensorFlow port: maxim-tf
4. Web demos via Hugging Face Spaces and Replicate

For using specific implementations or deployment options, see [Deployment Options](#4.4).

Sources: [README.md:35-49]()

---

