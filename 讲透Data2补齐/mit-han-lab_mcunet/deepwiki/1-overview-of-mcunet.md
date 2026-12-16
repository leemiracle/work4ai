<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/mcunet · page 1 Overview of MCUNet · fetched 2026-11-22 -->

# Overview of MCUNet

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/figures/mcunet_demo.gif](assets/figures/mcunet_demo.gif)

</details>



MCUNet is a system-algorithm co-design framework that enables efficient deep learning on microcontroller units (MCUs). This document provides an overview of the MCUNet framework, its core components, and how it addresses the challenges of deploying deep learning models on memory-constrained devices.

## Purpose and Scope

This document introduces the fundamental concepts behind MCUNet, explains its architecture, and outlines the main challenges it solves. For detailed information about installation and setup, see [Installation and Setup](#1.2). For information about available pre-trained models, see [Model Zoo](#2).

## The Challenge: Deep Learning on Microcontrollers

Microcontrollers are low-cost, low-power hardware devices widely deployed in various IoT applications. However, they have extremely limited memory resources - typically 256KB-512KB of SRAM, which is approximately 50,000 times smaller than the memory available on GPUs. This tight memory constraint makes deploying deep learning models on MCUs particularly challenging.

```mermaid
graph LR
    subgraph "Memory Size Comparison"
        MCU["MCU (256KB-512KB)"]
        Mobile["Mobile (2-4GB)"]
        GPU["GPU (11-24GB)"]
    end
    MCU --- Mobile --- GPU
    
    style MCU stroke-width:2px
    style Mobile stroke-width:2px
    style GPU stroke-width:2px
```

Sources: [README.md:29-35]()

## MCUNet Framework Overview

MCUNet addresses the memory constraints through a system-algorithm co-design approach, consisting of two primary components:

1. **TinyNAS** - A Neural Architecture Search framework that designs efficient neural network architectures specifically optimized for microcontrollers.

2. **TinyEngine** - A memory-efficient inference engine that significantly reduces the memory footprint and improves inference speed during deployment.

These components are co-designed to optimize both the neural network architecture and the inference runtime together, resulting in better performance within tight memory budgets.

```mermaid
graph TD
    MCUNet["MCUNet Framework"] --> TinyNAS["TinyNAS: Neural Architecture Search"]
    MCUNet --> TinyEngine["TinyEngine: Inference Engine"]
    
    TinyNAS <-->|"Co-design"| TinyEngine
    
    TinyNAS -->|"Optimized Network Architectures"| Models["Efficient Neural Networks"]
    TinyEngine -->|"Memory-Efficient Runtime"| Models
    
    Models -->|"Deployed on"| MCU["Microcontroller Units"]
    
    style MCUNet stroke-width:2px
    style TinyNAS stroke-width:2px
    style TinyEngine stroke-width:2px
    style Models stroke-width:2px
    style MCU stroke-width:2px
```

Sources: [README.md:36-41]()

## Performance Improvements

Compared to existing libraries like TensorFlow Lite Micro, CMSIS-NN, and MicroTVM, MCUNet's TinyEngine delivers:
- **1.5-3x** faster inference speed
- **2.7-4.8x** reduction in peak memory usage

This significant improvement makes it possible to run complex deep learning models that were previously infeasible on microcontrollers.

```mermaid
graph LR
    subgraph "TinyEngine Benefits"
        Speed["1.5-3x Faster Inference"]
        Memory["2.7-4.8x Lower Memory Usage"]
    end
    
    TinyEngine --> Speed
    TinyEngine --> Memory
    
    style TinyEngine stroke-width:2px
    style Speed stroke-width:2px
    style Memory stroke-width:2px
```

Sources: [README.md:42-45]()

## Model Zoo

MCUNet provides a comprehensive Model Zoo with pre-trained models for various applications. These models are optimized for different memory constraints and performance targets.

### Model Categories

The Model Zoo includes:

1. **ImageNet Classification Models** - Ranging from highly compact models (mcunet-in0) to more accurate but memory-intensive models (mcunet-in4)
2. **Visual Wake Words (VWW) Models** - For binary classification tasks like person detection
3. **Object Detection Models** - For detecting objects in images

```mermaid
classDiagram
    class ModelZoo {
        +build_model(net_id, pretrained)
        +download_tflite(net_id)
    }
    
    class ImageNetModels {
        mcunet-in0: 41.5% accuracy
        mcunet-in1: 51.5% accuracy
        mcunet-in2: 60.9% accuracy
        mcunet-in3: 62.2% accuracy
        mcunet-in4: 68.4% accuracy
    }
    
    class VWWModels {
        mcunet-vww0: 87.4% accuracy
        mcunet-vww1: 88.9% accuracy
        mcunet-vww2: 91.7% accuracy
    }
    
    class DetectionModels {
        person-det: Person detection
    }
    
    ModelZoo --> ImageNetModels
    ModelZoo --> VWWModels
    ModelZoo --> DetectionModels
```

Sources: [README.md:49-123]()

### ImageNet Models

The following table shows the available ImageNet classification models with their computational requirements and accuracy metrics:

| Model ID | MACs | Parameters | SRAM | Flash | Resolution | Top-1 Accuracy (fp32/int8) |
|----------|------|------------|------|-------|------------|----------------------------|
| mcunet-in0 | 6.4M | 0.75M | 266kB | 889kB | 48 | 41.5%/40.4% |
| mcunet-in1 | 12.8M | 0.64M | 307kB | 992kB | 96 | 51.5%/49.9% |
| mcunet-in2 | 67.3M | 0.73M | 242kB | 878kB | 160 | 60.9%/60.3% |
| mcunet-in3 | 81.8M | 0.74M | 293kB | 897kB | 176 | 62.2%/61.8% |
| mcunet-in4 | 125.9M | 1.73M | 456kB | 1876kB | 160 | 68.4%/68.0% |

Sources: [README.md:86-99]()

### Visual Wake Words (VWW) Models

| Model ID | MACs | Parameters | SRAM | Flash | Resolution | Top-1 Accuracy (fp32/int8) |
|----------|------|------------|------|-------|------------|----------------------------|
| mcunet-vww0 | 6.0M | 0.37M | 146kB | 617kB | 64 | 87.4%/87.3% |
| mcunet-vww1 | 11.6M | 0.43M | 162kB | 689kB | 80 | 88.9%/88.9% |
| mcunet-vww2 | 55.8M | 0.64M | 311kB | 897kB | 144 | 91.7%/91.8% |

Sources: [README.md:102-109]()

## Using the Model Zoo

The Model Zoo provides a simple API to access pre-trained models:

```python
# Import necessary functions
from mcunet.model_zoo import net_id_list, build_model, download_tflite

# List available models
print(net_id_list)

# Build a PyTorch fp32 model
model, image_size, description = build_model(net_id="mcunet-in3", pretrained=True)

# Download a TFLite int8 model
tflite_path = download_tflite(net_id="mcunet-in3")
```

For evaluating models, MCUNet provides evaluation scripts for both PyTorch and TFLite models. See [Evaluation Tools](#3) for detailed instructions.

```mermaid
flowchart TD
    User["User Code"] -->|"build_model()"| PyTorch["PyTorch fp32 Model"]
    User -->|"download_tflite()"| TFLite["TFLite int8 Model"]
    
    PyTorch -->|"eval_torch.py"| EvalTorch["Evaluation Results"]
    TFLite -->|"eval_tflite.py"| EvalTFLite["Evaluation Results"]
    
    TFLite -->|"Deploy with TinyEngine"| MCU["Microcontroller"]
    
    style User stroke-width:2px
    style PyTorch stroke-width:2px
    style TFLite stroke-width:2px
    style EvalTorch stroke-width:2px
    style EvalTFLite stroke-width:2px
    style MCU stroke-width:2px
```

Sources: [README.md:52-79]()

## Publications and Research

MCUNet has evolved through several research papers:

1. **MCUNetV1** (NeurIPS 2020) - Introduced the basic framework for tiny deep learning on IoT devices
2. **MCUNetV2** (NeurIPS 2021) - Added memory-efficient patch-based inference for further optimization
3. **MCUNetV3/On-Device Training** (NeurIPS 2022) - Enabled on-device training under 256KB memory

For more detailed technical information about specific components, see [Technical Details](#4).

Sources: [README.md:138-166]()

## Deployment Demo

MCUNet has been successfully deployed on microcontrollers for various applications, including person detection. The repository includes a person detection demo that can run on devices like the STM32F746 microcontroller.

```mermaid
graph TD
    Input["Input Image"] --> Preprocess["Preprocess Image"]
    Preprocess --> TFLite["TFLite Model Inference"]
    TFLite --> PostProcess["Post-processing"]
    PostProcess --> Output["Detection Results"]
    
    subgraph "MCU Device (STM32F746)"
        Preprocess
        TFLite
        PostProcess
    end
    
    style Input stroke-width:2px
    style Preprocess stroke-width:2px
    style TFLite stroke-width:2px
    style PostProcess stroke-width:2px
    style Output stroke-width:2px
```

Sources: [README.md:114-123]()

## Conclusion

MCUNet represents a significant advancement in enabling deep learning on microcontrollers through its system-algorithm co-design approach. By optimizing both the neural network architecture (via TinyNAS) and the inference engine (via TinyEngine), MCUNet achieves impressive performance within the tight memory constraints of microcontrollers.

---

