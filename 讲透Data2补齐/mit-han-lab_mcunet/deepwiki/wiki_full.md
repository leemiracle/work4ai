# Page: Overview of MCUNet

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

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mcunet/tinyengine/README.md](mcunet/tinyengine/README.md)

</details>



## Purpose and Scope

This document describes the system architecture of MCUNet, focusing on its co-design approach of neural architecture search and inference engine optimization. It explains how TinyNAS and TinyEngine work together to enable efficient deep learning on microcontrollers with tight memory constraints. For information about installation and setup, see [Installation and Setup](#1.2). For details about using pre-trained models, see [Using Pre-trained Models](#2.2).

## Co-Design Philosophy

MCUNet addresses the fundamental challenge of deploying deep learning on microcontrollers with extremely limited memory resources (typically 256KB-512KB SRAM and 1MB-2MB Flash, which is 50,000× smaller than GPUs). The system employs a **system-algorithm co-design** approach, where the neural network architecture (TinyNAS) and the inference engine (TinyEngine) are designed together to optimize for the target hardware constraints.

```mermaid
flowchart TD
    subgraph "MCUNet Framework"
        direction TB
        TinyNAS["TinyNAS: Neural Architecture Search"]
        TinyEngine["TinyEngine: Inference Runtime"]
        
        TinyNAS <-->|"Co-design & Feedback"| TinyEngine
    end
    
    TinyNAS -->|"Optimized Model\nArchitectures"| Models["Model Zoo"]
    TinyEngine -->|"Memory-Efficient\nOperators"| Runtime["Runtime on MCU"]
    
    Models -->|"PyTorch Models\n(fp32)"| Evaluation1["Evaluation\n(eval_torch.py)"]
    Models -->|"TFLite Models\n(int8)"| Evaluation2["Evaluation\n(eval_tflite.py)"]
    Models -->|"Detection Models"| Evaluation3["Evaluation\n(eval_det.py)"]
    
    Runtime -->|"Deploys on"| MCU["Microcontroller\n(e.g., STM32F746)"]
```

Sources: [README.md:36-41]()

## Core Components

MCUNet consists of two primary components that are co-designed to optimize deep learning performance within tight memory budgets:

1. **TinyNAS** - A neural architecture search framework that generates optimized model architectures specifically for microcontrollers
2. **TinyEngine** - A memory-efficient inference runtime that significantly reduces memory usage and improves execution speed

The co-design approach ensures that model architectures generated by TinyNAS can be efficiently executed by TinyEngine on resource-constrained microcontrollers.

Sources: [README.md:37-38]()

## TinyNAS Overview

TinyNAS is a specialized neural architecture search framework designed to find optimal neural network architectures that fit within the strict memory constraints of microcontrollers while maximizing accuracy.

Key features:

- Generates architectures that are optimized for the target hardware constraints (SRAM, Flash)
- Considers both model size and runtime memory usage during the search process
- Produces models with different computational complexities (MACs) and parameter counts for different applications

Sources: [README.md:37]()

## TinyEngine Overview

TinyEngine is an inference runtime that dramatically reduces the memory footprint and improves the execution speed of neural networks on microcontrollers.

```mermaid
flowchart LR
    subgraph "TinyEngine Optimization"
        direction TB
        MemOpt["Memory-Efficient\nOperators"]
        CompOpt["Computation\nOptimization"]
        CodeGen["Code Generation"]
    end
    
    MemOpt -->|"Reduces"| SRAM["SRAM Usage\n(2.7-4.8× reduction)"]
    CompOpt -->|"Improves"| Speed["Inference Speed\n(1.5-3× faster)"]
    CodeGen -->|"Generates"| Deploy["Deployable Code\nfor MCU"]
    
    TinyEngine -->|"Incorporates"| MemOpt
    TinyEngine -->|"Incorporates"| CompOpt
    TinyEngine -->|"Incorporates"| CodeGen
    
    TinyEngine -->|"Outperforms"| Others["Other Frameworks\n(TF-Lite Micro, CMSIS-NN, MicroTVM)"]
```

Key advantages compared to other frameworks (TF-Lite Micro, CMSIS-NN, MicroTVM):

- **1.5-3× faster** inference speed
- **2.7-4.8× reduction** in peak memory usage
- Optimized for different microcontroller architectures

Sources: [README.md:42-45]()

## System Workflow

The typical workflow in the MCUNet system follows these steps:

```mermaid
flowchart TD
    NAS["TinyNAS Search"] -->|"Generate Architecture"| PT["PyTorch fp32 Model"]
    PT --> Quantize["Quantization"]
    Quantize -->|"Quantize to int8"| TFL["TFLite int8 Model"]
    
    PT -->|"Store"| ModelZoo["Model Zoo"]
    TFL -->|"Store"| ModelZoo
    
    ModelZoo -->|"build_model()"| UserPT["PyTorch Model Usage"]
    ModelZoo -->|"download_tflite()"| UserTFL["TFLite Model Usage"]
    
    UserPT -->|"Evaluate with"| EvalTorch["eval_torch.py"]
    UserTFL -->|"Evaluate with"| EvalTFLite["eval_tflite.py"]
    UserTFL -->|"Deploy with"| TinyEngine["TinyEngine"]
    
    TinyEngine -->|"Run on"| MCU["Microcontroller"]
```

Sources: [README.md:49-64]()

## Model Zoo Interface

The Model Zoo serves as a repository for pre-trained models and provides a simple interface for accessing them:

```mermaid
classDiagram
    class ModelZoo {
        +net_id_list: List[str]
        +build_model(net_id: str, pretrained: bool): Tuple[Model, int, str]
        +download_tflite(net_id: str): str
    }
    
    class User {
        +access_models()
    }
    
    User --> ModelZoo: uses
    
    note for ModelZoo "Provides access to pretrained models\nin different formats"
```

Example usage:

```python
from mcunet.model_zoo import net_id_list, build_model, download_tflite

# List available models
print(net_id_list)

# Get PyTorch fp32 model
model, image_size, description = build_model(net_id="mcunet-in3", pretrained=True)

# Download TFLite int8 model
tflite_path = download_tflite(net_id="mcunet-in3")
```

Sources: [README.md:52-64]()

## Performance Comparison

The co-design approach of MCUNet enables significant performance improvements for deep learning on microcontrollers:

| Component | Improvement | Comparison |
|-----------|-------------|------------|
| TinyEngine | 1.5-3× faster inference | vs. TF-Lite Micro, CMSIS-NN, MicroTVM |
| TinyEngine | 2.7-4.8× lower peak memory | vs. TF-Lite Micro, CMSIS-NN, MicroTVM |
| MCUNet Models | Higher accuracy | vs. baseline models (MobileNetV2, ProxylessNet) |

This demonstrates how the system-algorithm co-design approach leads to more efficient deep learning on microcontrollers with the same tight memory budgets.

Sources: [README.md:42-45](), [README.md:87-99]()

## Model Categories

MCUNet provides various pre-trained models optimized for different memory constraints and applications:

```mermaid
graph TD
    ModelZoo["Model Zoo"] --> ImageNet["ImageNet Classification Models"]
    ModelZoo --> VWW["Visual Wake Words Models"]
    ModelZoo --> Detection["Person Detection Models"]
    
    ImageNet --> IN0["mcunet-in0\n(266KB SRAM, 889KB Flash)"]
    ImageNet --> IN1["mcunet-in1\n(307KB SRAM, 992KB Flash)"]
    ImageNet --> IN2["mcunet-in2\n(242KB SRAM, 878KB Flash)"]
    ImageNet --> IN3["mcunet-in3\n(293KB SRAM, 897KB Flash)"]
    ImageNet --> IN4["mcunet-in4\n(456KB SRAM, 1876KB Flash)"]
    
    VWW --> VWW0["mcunet-vww0\n(146KB SRAM, 617KB Flash)"]
    VWW --> VWW1["mcunet-vww1\n(162KB SRAM, 689KB Flash)"]
    VWW --> VWW2["mcunet-vww2\n(311KB SRAM, 897KB Flash)"]
    
    Detection --> PersonDet["person-det\n(For person detection demo)"]
```

Each model is optimized for specific memory constraints and applications, providing options for different microcontroller platforms.

Sources: [README.md:87-122]()

## Evaluation Pipeline

The evaluation pipeline for TFLite models consists of the following components:

```mermaid
flowchart TD
    Args["Command-line Arguments"] --> Load["Load TFLite Model"]
    Load --> Prep["Prepare Dataset"]
    Prep --> Pool["Create Worker Pool"]
    
    Pool -->|"Process Images"| Worker1["Worker 1"]
    Pool -->|"Process Images"| Worker2["Worker 2"]
    Pool -->|"Process Images"| WorkerN["Worker N..."]
    
    subgraph "Per-Image Processing"
        Image["Input Image"] --> Resize["Resize to Model Resolution"]
        Resize --> Normalize["Normalize: (img*255-128).astype(int8)"]
        Normalize --> SetInput["Set TFLite Input Tensor"]
        SetInput --> Invoke["interpreter.invoke()"]
        Invoke --> GetOutput["Get Output Tensor"]
        GetOutput --> PostProcess["Post-Process Results"]
    end
    
    Worker1 -.->|"Uses"| "Per-Image Processing"
    Worker2 -.->|"Uses"| "Per-Image Processing"
    WorkerN -.->|"Uses"| "Per-Image Processing"
    
    "Per-Image Processing" --> Results["Aggregate Results"]
    Results --> Accuracy["Calculate Accuracy"]
```

Sources: [README.md:67-79]()

## Detection System Architecture

For applications like person detection, MCUNet includes a specialized detection system:

```mermaid
flowchart TD
    Input["Input Image (128x160)"] --> Preprocess["Preprocess Image"]
    Preprocess --> Inference["Run Inference with TFLite Model"]
    Inference --> YOLO["YOLO Output Processing"]
    
    YOLO --> NMS["Non-Maximum Suppression"]
    NMS --> Results["Filtered Detection Results"]
    
    subgraph "YOLO Processing"
        Anchors["Anchor Boxes"]
        Scale1["Feature Scale 1"]
        Scale2["Feature Scale 2"]
        Scale3["Feature Scale 3"]
    end
    
    YOLO -->|"Uses"| "YOLO Processing"
```

The detection system takes a small input resolution (128x160) to reduce memory usage while still providing reasonable detection performance for microcontroller applications.

Sources: [README.md:114-123]()

## Impact and Performance

The system-algorithm co-design approach of MCUNet has demonstrated significant improvements in deep learning performance on microcontrollers:

1. Enables deep learning on devices with as little as 256KB SRAM and 1MB Flash
2. Achieves up to 10fps inference speed on STM32F746 microcontrollers
3. Provides higher accuracy compared to baseline models while using similar or less memory

These improvements make it possible to deploy sophisticated deep learning applications on resource-constrained IoT devices.

Sources: [README.md:95-109]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This page provides step-by-step instructions for installing and setting up the MCUNet framework for tiny deep learning on microcontrollers. For information about the overall system architecture, see [System Architecture](#1.1).

## Overview

MCUNet is a framework designed for deploying deep learning models on resource-constrained microcontrollers. It consists of two main components: TinyNAS for neural architecture search and TinyEngine for efficient inference. This document focuses on the installation of the Python package that provides access to the model zoo and evaluation tools.

## System Requirements

Before installing MCUNet, ensure your system meets these requirements:

| Requirement | Version |
|-------------|---------|
| Python      | 3.6+    |
| PyTorch     | 1.4.0+  |
| TensorFlow  | 1.15 (optional, CPU support only) |

Note: TensorFlow is only required if you plan to evaluate TFLite models.

Sources: [README.md:125-132]()

## Installation Process

### Installation Workflow

The diagram below illustrates the recommended installation workflow:

```mermaid
flowchart TD
    CloneRepo["Clone Repository"] -->|"git clone"| NavDir["Navigate to Directory"]
    NavDir -->|"cd mcunet"| InstallPkg["Install Package"]
    InstallPkg -->|"pip install -e ."| InstallDeps["Install Dependencies"]
    InstallDeps -->|"pip install -r requirements.txt"| InstallTF["Optional: Install TensorFlow"]
    InstallTF -->|"pip install tensorflow==1.15"| VerifyInst["Verify Installation"]
    VerifyInst -->|"import mcunet.model_zoo"| Ready["Ready to Use"]
```

Sources: [README.md:125-132](), [setup.py:35-55]()

### Step-by-Step Instructions

1. **Clone the repository**:
   ```bash
   git clone https://github.com/mit-han-lab/mcunet.git
   cd mcunet
   ```

2. **Install the package**:
   ```bash
   pip install -e .
   ```
   This installs the package in development mode, allowing you to update the code by pulling from the repository without reinstalling.

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
   This installs PyTorch and TorchVision, which are the core dependencies.

4. **Install TensorFlow (optional)**:
   ```bash
   pip install tensorflow==1.15
   ```
   This is only required if you plan to evaluate TFLite models.

Sources: [setup.py:25-28](), [requirements.txt:1-2]()

## MCUNet Components and Code Structure

The following diagram shows the relationship between MCUNet components and the corresponding code entities:

```mermaid
graph TD
    MCUNetFramework["MCUNet Framework"] --> TinyNAS["TinyNAS: Neural Architecture Search"]
    MCUNetFramework --> TinyEngine["TinyEngine: Inference Engine"]
    
    TinyNAS -->|"generates models for"| ModelZoo["mcunet.model_zoo"]
    ModelZoo --> NetIDList["net_id_list: Available Models"]
    ModelZoo --> BuildModel["build_model(): PyTorch fp32 Models"]
    ModelZoo --> DownloadTFLite["download_tflite(): TFLite int8 Models"]
    
    TinyEngine -->|"runs"| DownloadTFLite
    TinyEngine -->|"deployed on"| MCUs["Microcontroller Units"]
    
    subgraph "External Repository"
        TinyEngineRepo["github.com/mit-han-lab/tinyengine"]
    end
    
    TinyEngine -.->|"implemented in"| TinyEngineRepo
```

Note: TinyEngine is implemented in a separate repository, as mentioned in the README.

Sources: [README.md:18](), [README.md:37-46](), [README.md:53-64]()

## Verification and Basic Usage

To verify that MCUNet is installed correctly, run the following Python code:

```python
from mcunet.model_zoo import net_id_list, build_model, download_tflite

# List available models
print(net_id_list)

# Build a PyTorch model
model, image_size, description = build_model(net_id="mcunet-in3", pretrained=True)

# Download a TFLite model
tflite_path = download_tflite(net_id="mcunet-in3")
```

This code imports the necessary functions from the `mcunet.model_zoo` module and demonstrates how to list available models, build a PyTorch model, and download a TFLite model.

```mermaid
flowchart LR
    ImportStat["from mcunet.model_zoo import *"] --> ListModels["List Models: net_id_list"]
    ImportStat --> PyTorchModel["Build PyTorch Model: build_model()"]
    ImportStat --> TFLiteModel["Download TFLite: download_tflite()"]
    
    PyTorchModel --> EvalTorch["Evaluate: python eval_torch.py"]
    TFLiteModel --> EvalTFLite["Evaluate: python eval_tflite.py"]
    
    subgraph "Model Evaluation"
        EvalTorch
        EvalTFLite
    end
```

The diagram above illustrates the basic workflow for accessing and evaluating models after installation. For more detailed information about model evaluation, see [Evaluation Tools](#3).

Sources: [README.md:53-64](), [README.md:69-79]()

## Dependency Structure

The following diagram shows the dependency structure of the MCUNet package:

```mermaid
graph TD
    MCUNetPkg["mcunet Package"] --> PyTorch["PyTorch (Required)"]
    MCUNetPkg --> TorchVision["TorchVision (Required)"]
    MCUNetPkg --> TensorFlow["TensorFlow 1.15 (Optional)"]
    
    PyTorch --> ModelBuild["Model Building"]
    PyTorch --> ModelEval["Model Evaluation"]
    
    TorchVision --> ImageProcess["Image Processing"]
    TorchVision --> DataLoader["Data Loading"]
    
    TensorFlow --> TFLiteInterpreter["TFLite Interpreter"]
    TFLiteInterpreter --> Int8Inference["Int8 Quantized Inference"]
```

Sources: [setup.py:25-28](), [requirements.txt:1-2](), [README.md:128-132]()

## Troubleshooting

If you encounter issues during installation or setup, check the following:

1. **Python version compatibility**: Ensure you're using Python 3.6 or newer
2. **PyTorch installation**: Verify PyTorch 1.4.0+ is correctly installed
3. **Path issues**: Make sure the installation directory is in your Python path
4. **TensorFlow conflicts**: If you have multiple TensorFlow versions, consider using a virtual environment

For more specific issues, refer to the project's GitHub repository.

## Next Steps

After successfully installing MCUNet, you can:

- Explore the available pre-trained models in the [Model Zoo](#2)
- Learn how to use pre-trained models in the [Using Pre-trained Models](#2.2) page
- Evaluate model performance using the tools described in [Evaluation Tools](#3)

Sources: [README.md:49-79]()

---

# Page: Model Zoo

# Model Zoo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mcunet/model_zoo.py](mcunet/model_zoo.py)

</details>



The Model Zoo provides access to a collection of pre-trained deep learning models optimized for microcontroller units (MCUs). It serves as a central repository for models developed using the MCUNet framework, offering ready-to-use solutions for various tasks including image classification and person detection. This page explains how to access and use these pre-trained models.

For information about evaluating these models, see [Evaluation Tools](#3).

## Model Zoo Architecture

The Model Zoo is implemented as a Python module that provides simplified access to pre-trained models through two primary functions: `build_model()` for PyTorch models and `download_tflite()` for quantized TFLite models.

```mermaid
graph TD
    subgraph "Model Zoo Interface"
        build["build_model(net_id, pretrained)"]
        download["download_tflite(net_id)"]
    end
    
    User(["User"]) -->|"Access models"| build
    User -->|"Access models"| download
    
    build -->|"Returns"| PyTorchOutput["PyTorch Model\nResolution\nDescription"]
    download -->|"Returns"| TFLitePath["Path to TFLite Model"]
    
    build -->|"Uses"| NET_INFO["NET_INFO Dictionary"]
    download -->|"Uses"| NET_INFO
    
    NET_INFO -->|"Contains metadata for"| ImageNetModels["ImageNet Models\n(mcunet-in0, mcunet-in1, ...)"]
    NET_INFO -->|"Contains metadata for"| VWWModels["VWW Models\n(mcunet-vww0, mcunet-vww1, ...)"]
    NET_INFO -->|"Contains metadata for"| DetectionModels["Detection Models\n(person-det)"]
    
    build -->|"Downloads"| Config["Model Configuration"]
    build -->|"Downloads"| Weights["Model Weights"]
    download -->|"Downloads"| TFLiteModel["TFLite Model"]
```

Sources: [mcunet/model_zoo.py:1-92](), [README.md:49-64]()

## Model Catalog Structure

The Model Zoo organizes models by task and performance characteristics. Each model is identified by a unique `net_id` and contains metadata such as its internal name and description.

```mermaid
classDiagram
    class NET_INFO {
        Dictionary~string, Dictionary~
    }
    
    class ModelEntry {
        +net_name: String
        +description: String
    }
    
    class ImageNetModels {
        mcunet-in0
        mcunet-in1
        mcunet-in2
        mcunet-in3
        mcunet-in4
        mbv2-w0.35
        proxyless-w0.3
    }
    
    class VWWModels {
        mcunet-vww0
        mcunet-vww1
        mcunet-vww2
    }
    
    class DetectionModels {
        person-det
    }
    
    NET_INFO --> ImageNetModels: contains
    NET_INFO --> VWWModels: contains
    NET_INFO --> DetectionModels: contains
    
    ImageNetModels --> ModelEntry: "maps to"
    VWWModels --> ModelEntry: "maps to"
    DetectionModels --> ModelEntry: "maps to"
```

Sources: [mcunet/model_zoo.py:9-63]()

## Available Models

The Model Zoo contains models optimized for different tasks and memory/performance constraints:

### ImageNet Classification Models

| Model ID | MACs | Parameters | SRAM | Flash | Resolution | Top-1 Accuracy (fp32/int8) | Top-5 Accuracy (fp32/int8) | Description |
|----------|------|------------|------|-------|------------|----------------------------|----------------------------|-------------|
| mcunet-in0 | 6.4M | 0.75M | 266kB | 889kB | 48 | 41.5%/40.4% | 66.3%/65.2% | Runs at 10fps on STM32F746 |
| mcunet-in1 | 12.8M | 0.64M | 307kB | 992kB | 96 | 51.5%/49.9% | 75.5%/74.1% | Runs at 5fps on STM32F746 |
| mcunet-in2 | 67.3M | 0.73M | 242kB | 878kB | 160 | 60.9%/60.3% | 83.3%/82.6% | Fits 256KB SRAM and 1MB Flash |
| mcunet-in3 | 81.8M | 0.74M | 293kB | 897kB | 176 | 62.2%/61.8% | 84.5%/84.2% | Fits 320KB SRAM and 1MB Flash |
| mcunet-in4 | 125.9M | 1.73M | 456kB | 1876kB | 160 | 68.4%/68.0% | 88.4%/88.1% | Fits 512KB SRAM and 2MB Flash |
| mbv2-w0.35 | 23.5M | 0.75M | 308kB | 862kB | 144 | 49.7%/49.0% | 74.6%/73.8% | MobileNetV2 baseline |
| proxyless-w0.3 | 38.3M | 0.75M | 292kB | 892kB | 176 | 57.0%/56.2% | 80.2%/79.7% | ProxylessNet baseline |

Sources: [README.md:87-99]()

### Visual Wake Words (VWW) Models

| Model ID | MACs | Parameters | SRAM | Flash | Resolution | Top-1 Accuracy (fp32/int8) | Description |
|----------|------|------------|------|-------|------------|----------------------------|-------------|
| mcunet-vww0 | 6.0M | 0.37M | 146kB | 617kB | 64 | 87.4%/87.3% | Runs at 10fps on STM32F746 |
| mcunet-vww1 | 11.6M | 0.43M | 162kB | 689kB | 80 | 88.9%/88.9% | Runs at 5fps on STM32F746 |
| mcunet-vww2 | 55.8M | 0.64M | 311kB | 897kB | 144 | 91.7%/91.8% | Fits 320KB SRAM and 1MB Flash |

Sources: [README.md:105-109]()

### Person Detection Model

The Model Zoo also includes a person detection model used for demonstration purposes. This model takes a small input resolution (128x160) to reduce memory usage and is suitable for basic person detection tasks on microcontrollers.

Sources: [README.md:113-123]()

## Using the Model Zoo

The Model Zoo provides two main functions for accessing pre-trained models:

### Getting a PyTorch Model

To build a PyTorch `fp32` model from the Model Zoo:

```python
from mcunet.model_zoo import build_model

# Build a model with pre-trained weights
model, image_size, description = build_model(net_id="mcunet-in3", pretrained=True)
```

The `build_model()` function:
1. Validates the provided `net_id`
2. Downloads the model configuration JSON
3. Builds the model using `ProxylessNASNets.build_from_config()`
4. Downloads and loads pre-trained weights if `pretrained=True`
5. Returns the model, input resolution, and model description

```mermaid
sequenceDiagram
    participant User
    participant ModelZoo as "Model Zoo"
    participant Server as "Remote Server"
    participant ProxylessNASNets
    
    User->>ModelZoo: "build_model(net_id, pretrained=True)"
    ModelZoo->>ModelZoo: "Check if net_id exists in NET_INFO"
    ModelZoo->>ModelZoo: "Get net_info for the requested model"
    ModelZoo->>Server: "Download model configuration JSON"
    Server-->>ModelZoo: "Return configuration file"
    ModelZoo->>ProxylessNASNets: "build_from_config(net_config)"
    ProxylessNASNets-->>ModelZoo: "Return initialized model"
    
    alt pretrained=True
        ModelZoo->>Server: "Download model weights (.pth)"
        Server-->>ModelZoo: "Return weight file"
        ModelZoo->>ModelZoo: "Load weights into model"
    end
    
    ModelZoo-->>User: "Return model, resolution, description"
```

Sources: [mcunet/model_zoo.py:70-84](), [README.md:55-60]()

### Getting a TFLite Model

To download a TFLite `int8` quantized model:

```python
from mcunet.model_zoo import download_tflite

# Download TFLite model to a local path
tflite_path = download_tflite(net_id="mcunet-in3")
```

The `download_tflite()` function:
1. Validates the provided `net_id`
2. Downloads the corresponding TFLite model from the remote server
3. Returns the local path to the downloaded TFLite model file

Sources: [mcunet/model_zoo.py:87-91](), [README.md:62-63]()

### Listing Available Models

To see all available models in the Model Zoo:

```python
from mcunet.model_zoo import net_id_list
print(net_id_list)  # Prints a list of all available model IDs
```

Sources: [mcunet/model_zoo.py:65](), [README.md:56-57]()

## Model Metrics and Profiling

All memory (SRAM, Flash) and latency metrics for the models are profiled using **TinyEngine** on the STM32F746 microcontroller. These metrics represent real-world performance on target devices.

For both accuracy metrics (Top-1, Top-5), the Model Zoo reports the accuracy of both the `fp32` PyTorch models and the quantized `int8` TFLite models.

Sources: [README.md:83-85]()

## Next Steps

For instructions on how to evaluate these models:
- See [Evaluating PyTorch Models](#3.1) for evaluating the accuracy of PyTorch fp32 models
- See [Evaluating TFLite Models](#3.2) for evaluating the accuracy of quantized TFLite int8 models
- See [Person Detection Demo](#3.3) for evaluating the person detection model

Sources: [README.md:67-123]()

---

# Page: Available Models

# Available Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mcunet/model_zoo.py](mcunet/model_zoo.py)

</details>



This page provides a detailed catalog of pre-trained models available in the MCUNet model zoo. These models are optimized for deployment on microcontroller units (MCUs) with varying memory constraints and performance requirements. For information on how to use these models in your application, see [Using Pre-trained Models](#2.2).

## Model Organization

The MCUNet model zoo includes models optimized for three different tasks:

1. **ImageNet Classification** - Models trained on the ImageNet dataset for 1000-class image classification
2. **Visual Wake Words (VWW)** - Models trained on the Visual Wake Words dataset for binary person detection
3. **Person Detection** - A specialized model for person detection with bounding boxes

All models are available in both PyTorch floating-point (`fp32`) format and TensorFlow Lite quantized (`int8`) format, except for the person detection model which is available only in TFLite format.

```mermaid
graph TD
    ModelZoo["Model Zoo"] --> ImageNet["ImageNet Classification Models"]
    ModelZoo --> VWW["Visual Wake Words Models"]
    ModelZoo --> Detection["Person Detection Model"]
    
    ImageNet --> MCUNetIm["MCUNet Models<br>(mcunet-in0 to mcunet-in4)"]
    ImageNet --> BaselineIm["Baseline Models<br>(mbv2-w0.35, proxyless-w0.3)"]
    
    VWW --> MCUNETVWW["MCUNet Models<br>(mcunet-vww0 to mcunet-vww2)"]
    
    MCUNetIm --> Formats1["Available in:<br>PyTorch fp32<br>TFLite int8"]
    BaselineIm --> Formats2["Available in:<br>PyTorch fp32<br>TFLite int8"]
    MCUNETVWW --> Formats3["Available in:<br>PyTorch fp32<br>TFLite int8"]
    Detection --> FormatsDet["Available in:<br>TFLite int8 only"]
```

Sources: [README.md:81-123](), [mcunet/model_zoo.py:10-63]()

## Model Identifiers and Access

Models in the zoo are accessed through their unique identifiers (`net_id`). Each model has associated metadata including its name and description. The model zoo provides functions to build PyTorch models or download TFLite models using these identifiers.

```mermaid
classDiagram
    class ModelZoo {
        +NET_INFO: Dictionary
        +net_id_list: List~String~
        +build_model(net_id, pretrained): Model, Resolution, Description
        +download_tflite(net_id): TFLitePath
    }
    
    class NET_INFO {
        +String net_id
        +String net_name
        +String description
    }
    
    class ModelClient {
        +Use models
    }
    
    ModelZoo --> NET_INFO: contains
    ModelClient --> ModelZoo: uses
    
    note for ModelZoo "Provides access to pre-trained models"
    note for NET_INFO "Maps net_id to model metadata"
```

Sources: [mcunet/model_zoo.py:1-8](), [mcunet/model_zoo.py:65-91]()

## ImageNet Classification Models

MCUNet provides several models for ImageNet classification, optimized for different memory constraints and performance targets. All metrics (latency, SRAM, Flash) are profiled using TinyEngine on STM32F746 microcontroller.

### MCUNet Models

| net_id | Description | MACs | Parameters | SRAM | Flash | Resolution | Top-1 (fp32/int8) | Top-5 (fp32/int8) |
|--------|-------------|------|------------|------|-------|------------|-------------------|-------------------|
| mcunet-in0 | 10fps on STM32F746 | 6.4M | 0.75M | 266kB | 889kB | 48 | 41.5%/40.4% | 66.3%/65.2% |
| mcunet-in1 | 5fps on STM32F746 | 12.8M | 0.64M | 307kB | 992kB | 96 | 51.5%/49.9% | 75.5%/74.1% |
| mcunet-in2 | 256KB SRAM/1MB Flash | 67.3M | 0.73M | 242kB | 878kB | 160 | 60.9%/60.3% | 83.3%/82.6% |
| mcunet-in3 | 320KB SRAM/1MB Flash | 81.8M | 0.74M | 293kB | 897kB | 176 | 62.2%/61.8% | 84.5%/84.2% |
| mcunet-in4 | 512KB SRAM/2MB Flash | 125.9M | 1.73M | 456kB | 1876kB | 160 | 68.4%/68.0% | 88.4%/88.1% |

### Baseline Models

| net_id | Description | MACs | Parameters | SRAM | Flash | Resolution | Top-1 (fp32/int8) | Top-5 (fp32/int8) |
|--------|-------------|------|------------|------|-------|------------|-------------------|-------------------|
| mbv2-w0.35 | Scaled MobileNetV2 | 23.5M | 0.75M | 308kB | 862kB | 144 | 49.7%/49.0% | 74.6%/73.8% |
| proxyless-w0.3 | Scaled ProxylessNet | 38.3M | 0.75M | 292kB | 892kB | 176 | 57.0%/56.2% | 80.2%/79.7% |

Sources: [README.md:87-99](), [mcunet/model_zoo.py:13-41]()

## Visual Wake Words Models

Visual Wake Words (VWW) is a binary classification task to detect whether a person is present in the image or not. These models are optimized for different memory constraints and performance targets.

| net_id | Description | MACs | Parameters | SRAM | Flash | Resolution | Top-1 (fp32/int8) |
|--------|-------------|------|------------|------|-------|------------|-------------------|
| mcunet-vww0 | 10fps on STM32F746 | 6.0M | 0.37M | 146kB | 617kB | 64 | 87.4%/87.3% |
| mcunet-vww1 | 5fps on STM32F746 | 11.6M | 0.43M | 162kB | 689kB | 80 | 88.9%/88.9% |
| mcunet-vww2 | 320KB SRAM/1MB Flash | 55.8M | 0.64M | 311kB | 897kB | 144 | 91.7%/91.8% |

Sources: [README.md:101-109](), [mcunet/model_zoo.py:44-55]()

## Person Detection Model

A specialized model for person detection with bounding boxes is available. This model is used in the demo shown in the MCUNet documentation. Unlike the other models, it is only available in TFLite format.

| net_id | Description | Input Resolution |
|--------|-------------|------------------|
| person-det | Person detection model used in demo | 128x160 |

The person detection model has been optimized for very small input resolution (128x160) to reduce memory usage, making it suitable for deployment on microcontrollers with tight memory constraints. While it may not achieve state-of-the-art performance due to these constraints, it provides decent performance for tinyML applications.

Sources: [README.md:114-123](), [mcunet/model_zoo.py:58-62]()

## Performance-Memory Trade-off

The models in the MCUNet model zoo represent different points in the performance-memory trade-off space. This visualization helps illustrate how the models are positioned with respect to their accuracy and memory requirements:

```mermaid
graph LR
    subgraph "Accuracy vs. Memory"
        start["Low Accuracy<br>Low Memory"] --> mid["Medium Accuracy<br>Medium Memory"] --> end["High Accuracy<br>High Memory"]
        
        %% ImageNet models
        in0["mcunet-in0<br>41.5% acc / 266kB SRAM"]
        in1["mcunet-in1<br>51.5% acc / 307kB SRAM"]
        in2["mcunet-in2<br>60.9% acc / 242kB SRAM"]
        in3["mcunet-in3<br>62.2% acc / 293kB SRAM"]
        in4["mcunet-in4<br>68.4% acc / 456kB SRAM"]
        
        %% VWW models
        vww0["mcunet-vww0<br>87.4% acc / 146kB SRAM"]
        vww1["mcunet-vww1<br>88.9% acc / 162kB SRAM"]
        vww2["mcunet-vww2<br>91.7% acc / 311kB SRAM"]
        
        %% Baselines
        mbv2["mbv2-w0.35<br>49.7% acc / 308kB SRAM"]
        proxy["proxyless-w0.3<br>57.0% acc / 292kB SRAM"]
    end
```

Sources: [README.md:87-109]()

## Model Selection Guide

To help you select the appropriate model for your application, consider the following factors:

1. **Memory constraints**: Different MCUs have different SRAM and Flash limitations. Choose a model that fits within your hardware constraints.
   
2. **Performance requirements**: If you need real-time inference, look for models with higher fps ratings (e.g., mcunet-in0, mcunet-vww0).

3. **Accuracy needs**: Applications requiring higher accuracy might need models with larger memory footprints (e.g., mcunet-in4 for ImageNet, mcunet-vww2 for VWW).

```mermaid
flowchart TD
    start["Start Selection Process"] --> mem["Determine Memory Constraints"]
    mem --> perf["Identify Performance Requirements"]
    perf --> acc["Consider Accuracy Needs"]
    acc --> task["Select Task<br>ImageNet/VWW/Detection"]
    
    task --> im["ImageNet Classification"]
    task --> vww["Visual Wake Words"]
    task --> det["Person Detection"]
    
    im --> imSmall["Small Memory (<256KB SRAM)<br>mcunet-in0, mcunet-in2"]
    im --> imMedium["Medium Memory (256-320KB SRAM)<br>mcunet-in1, mcunet-in3,<br>mbv2-w0.35, proxyless-w0.3"]
    im --> imLarge["Large Memory (>320KB SRAM)<br>mcunet-in4"]
    
    vww --> vwwSmall["Small Memory (<160KB SRAM)<br>mcunet-vww0"]
    vww --> vwwMedium["Medium Memory (160-320KB SRAM)<br>mcunet-vww1, mcunet-vww2"]
    
    det --> detModel["person-det"]
```

Sources: [README.md:87-123](), [mcunet/model_zoo.py:10-63]()

## Using the Model Zoo

To access these models, use the functions provided by the model zoo:

```python
from mcunet.model_zoo import net_id_list, build_model, download_tflite

# List all available models
print(net_id_list)

# Build a PyTorch fp32 model
model, image_size, description = build_model(net_id="mcunet-in3", pretrained=True)

# Download a TFLite int8 model
tflite_path = download_tflite(net_id="mcunet-in3")
```

For detailed instructions on using these models, see [Using Pre-trained Models](#2.2).

Sources: [README.md:53-64](), [mcunet/model_zoo.py:70-91]()

---

# Page: Using Pre-trained Models

# Using Pre-trained Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mcunet/model_zoo.py](mcunet/model_zoo.py)

</details>



This document provides a step-by-step guide on how to access and use pre-trained models from the MCUNet Model Zoo. It covers how to build PyTorch models and download TFLite models for inference purposes. For information about what specific models are available and their performance metrics, see [Available Models](#2.1).

## Model Zoo Overview

The MCUNet Model Zoo offers a collection of pre-trained models optimized for microcontroller deployment. These models are designed with various memory and performance constraints in mind, allowing developers to select the right model for their specific hardware limitations.

The Model Zoo interface is implemented in [mcunet/model_zoo.py](), providing three main components:
- A list of available model IDs
- A function to build PyTorch models
- A function to download quantized TFLite models

```mermaid
flowchart TD
    ModelZoo["Model Zoo Interface"]
    ModelZoo --> NetIDList["net_id_list: List of available models"]
    ModelZoo --> BuildModel["build_model(): Creates PyTorch model"]
    ModelZoo --> DownloadTFLite["download_tflite(): Gets TFLite models"]
    
    BuildModel --> PyTorchModel["PyTorch fp32 model"]
    BuildModel --> Resolution["Input resolution"]
    BuildModel --> Description["Model description"]
    
    DownloadTFLite --> TFLitePath["Path to TFLite int8 model"]
    
    subgraph ModelTypes["Model Categories"]
        ImageNetModels["ImageNet Classification Models"]
        VWWModels["Visual Wake Words Models"]
        DetectionModels["Person Detection Models"]
    end
    
    NetIDList --> ModelTypes
```

Sources: [mcunet/model_zoo.py:1-92](), [README.md:49-64]()

## Model ID Structure

Each model in the Model Zoo is identified by a unique `net_id`. These IDs follow a consistent naming convention that indicates the model's target dataset and performance characteristics:

```mermaid
classDiagram
    class ModelID{
        +prefix: "mcunet"
        +dataset: "-in" or "-vww"
        +variant: 0-4 (performance tier)
    }
    
    class SpecialModels{
        +mbv2-w0.35: "MobileNetV2 baseline"
        +proxyless-w0.3: "ProxylessNet baseline"  
        +person-det: "Person detection model"
    }
```

For example:
- `mcunet-in0`: MCUNet model for ImageNet, variant 0 (10fps on STM32F746)
- `mcunet-vww2`: MCUNet model for Visual Wake Words, variant 2 (320KB SRAM/1MB Flash)

Sources: [mcunet/model_zoo.py:9-63](), [README.md:87-109]()

## Accessing Pre-trained Models

The Model Zoo provides two main functions for accessing pre-trained models:

### Building PyTorch Models

To load a pre-trained PyTorch model:

```python
from mcunet.model_zoo import build_model

# Returns the model, required input resolution, and description
model, image_size, description = build_model(net_id="mcunet-in3", pretrained=True)
```

The `build_model()` function:
1. Downloads the model configuration JSON file
2. Builds the model architecture using ProxylessNASNets
3. Downloads and loads the pre-trained weights if `pretrained=True`

```mermaid
flowchart TD
    Start["build_model(net_id, pretrained)"] --> ValidateID["Validate net_id"]
    ValidateID --> GetURLs["Determine config & weights URLs"]
    GetURLs --> DownloadConfig["Download & parse JSON config"]
    DownloadConfig --> BuildModel["Build model from config"]
    
    BuildModel --> Pretrained{"pretrained=True?"}
    Pretrained -->|Yes| DownloadWeights["Download weights"]
    DownloadWeights --> LoadWeights["Load weights into model"]
    Pretrained -->|No| SkipWeights["Skip weights loading"]
    
    LoadWeights --> Return["Return model, resolution, description"]
    SkipWeights --> Return
```

Sources: [mcunet/model_zoo.py:70-84](), [README.md:55-60]()

### Downloading TFLite Models

To download a quantized int8 TFLite model:

```python
from mcunet.model_zoo import download_tflite

# Returns the file path to the downloaded TFLite model
tflite_path = download_tflite(net_id="mcunet-in3")
```

The `download_tflite()` function:
1. Validates the provided model ID
2. Determines the download URL for the TFLite model
3. Downloads the model and returns the path to the local file

```mermaid
flowchart LR
    Start["download_tflite(net_id)"] --> ValidateID["Validate net_id"]
    ValidateID --> GetURL["Determine TFLite URL"]
    GetURL --> DownloadFile["Download TFLite file"]
    DownloadFile --> ReturnPath["Return file path"]
```

Sources: [mcunet/model_zoo.py:87-91](), [README.md:62-64]()

## List of Available Models

To see all available models, you can access the `net_id_list` variable:

```python
from mcunet.model_zoo import net_id_list
print(net_id_list)  # List all available models
```

The models are categorized into three main groups:

1. **ImageNet Classification Models**:
   - Optimized for different memory constraints and performance targets
   - Includes baseline models (MobileNetV2, ProxylessNet) for comparison

2. **Visual Wake Words (VWW) Models**:
   - Person detection models with binary classification
   - Optimized for different memory budgets

3. **Person Detection Demo Model**:
   - Object detection model for person detection
   - Used in the MCUNet demo

These models are organized in the `NET_INFO` dictionary in [mcunet/model_zoo.py:10-63]().

Sources: [mcunet/model_zoo.py:65](), [README.md:87-123]()

## Complete Usage Example

Below is a complete example of how to use the Model Zoo:

```python
from mcunet.model_zoo import net_id_list, build_model, download_tflite

# List available models
print(net_id_list)

# Build a PyTorch fp32 model
model, image_size, description = build_model(net_id="mcunet-in2", pretrained=True)
print(f"Model description: {description}")
print(f"Input resolution: {image_size}x{image_size}")

# Get model information
num_parameters = sum(p.numel() for p in model.parameters() if p.requires_grad)
print(f"Number of parameters: {num_parameters}")

# Download TFLite int8 model
tflite_path = download_tflite(net_id="mcunet-in2")
print(f"TFLite model downloaded to: {tflite_path}")
```

This code will output the list of available models, build a specific PyTorch model with pre-trained weights, provide information about the model, and download the corresponding TFLite model.

Sources: [README.md:49-64]()

## Pre-processing Requirements

When using these models, it's important to apply the correct pre-processing to input images:

1. **Resize images** to the resolution returned by `build_model()`
2. **Normalize** the inputs according to the dataset requirements:
   - For PyTorch models: Normalize with mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]
   - For TFLite models: Convert to int8 with (img*255-128).astype(int8)

For evaluation and inference examples, see [Evaluating PyTorch Models](#3.1) and [Evaluating TFLite Models](#3.2).

Sources: [README.md:68-79]()

## Memory and Performance Considerations

When selecting a model, consider the following factors:

1. **Memory constraints** of your target device:
   - SRAM usage (runtime memory)
   - Flash usage (model storage)

2. **Inference speed** requirements:
   - Models with "10fps" or "5fps" in their description are benchmarked on STM32F746

3. **Accuracy requirements** for your application:
   - Generally, larger models achieve higher accuracy
   - Models with higher resolution inputs require more computation but achieve better accuracy

All performance metrics reported in the model descriptions are measured using **TinyEngine** on STM32F746 microcontrollers. The actual performance may vary on different hardware.

Sources: [README.md:83-85](), [README.md:87-109]()

---

# Page: Evaluation Tools

# Evaluation Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [eval_det.py](eval_det.py)
- [eval_tflite.py](eval_tflite.py)
- [eval_torch.py](eval_torch.py)

</details>



The MCUNet framework provides a comprehensive set of tools for evaluating the performance of neural network models on microcontroller targets. This page documents the evaluation tools available in the codebase, their purpose, and usage instructions. These tools enable users to measure model accuracy across different model formats and visualize detection results.

For information about available pre-trained models, see [Model Zoo](#2). For detailed instructions on deploying models to microcontrollers, see the TinyEngine documentation.

## Overview of Evaluation Tools

MCUNet provides three main evaluation tools, each designed for a specific evaluation purpose:

1. **PyTorch Model Evaluation** ([eval_torch.py]()) - Evaluates the accuracy of floating-point (fp32) PyTorch models
2. **TFLite Model Evaluation** ([eval_tflite.py]()) - Evaluates the accuracy of quantized integer (int8) TFLite models
3. **Person Detection Demo** ([eval_det.py]()) - Demonstrates and visualizes person detection capability

The evaluation tools interface with the Model Zoo to access pre-trained models and produce various metrics and visualizations.

```mermaid
graph TD
    ModelZoo["ModelZoo\n(model_zoo.py)"]
    
    eval_torch["eval_torch.py\n(PyTorch fp32 evaluation)"]
    eval_tflite["eval_tflite.py\n(TFLite int8 evaluation)"]
    eval_det["eval_det.py\n(Person detection demo)"]
    
    PyTorchModel["PyTorch fp32 models"]
    TFLiteModel["TFLite int8 models"]
    DetectionModel["Person detection model"]
    
    Dataset["Validation Dataset\n(ImageNet/VWW)"]
    SampleImage["Sample Image\n(person_det.jpg)"]
    
    AccuracyTorch["PyTorch Accuracy\n(Top-1, Top-5)"]
    AccuracyTFLite["TFLite Accuracy\n(Top-1)"]
    DetectionVis["Detection Visualization\n(person_det_vis.jpg)"]
    
    ModelZoo -- "build_model()" --> PyTorchModel
    ModelZoo -- "download_tflite()" --> TFLiteModel
    ModelZoo -- "download_tflite('person-det')" --> DetectionModel
    
    PyTorchModel --> eval_torch
    TFLiteModel --> eval_tflite
    DetectionModel --> eval_det
    
    Dataset --> eval_torch
    Dataset --> eval_tflite
    SampleImage --> eval_det
    
    eval_torch --> AccuracyTorch
    eval_tflite --> AccuracyTFLite
    eval_det --> DetectionVis
```

**Evaluation Tools Workflow Diagram**

Sources: [README.md:67-79](), [eval_torch.py](), [eval_tflite.py](), [eval_det.py]()

## Common Command Line Arguments

The evaluation tools share several common command-line arguments:

| Argument | Description | Default Value | Used In |
|----------|-------------|---------------|---------|
| `--net_id` | Model identifier from the Model Zoo | (Required) | All tools |
| `--dataset` | Dataset to evaluate on (imagenet/vww) | imagenet | eval_torch.py, eval_tflite.py |
| `--data-dir` | Path to validation data | /dataset/imagenet/val | eval_torch.py, eval_tflite.py |
| `--batch-size` | Input batch size | 128 (torch), 256 (tflite) | eval_torch.py, eval_tflite.py |
| `--workers` | Number of data loading workers | 8 (torch), 16 (tflite) | eval_torch.py, eval_tflite.py |
| `--image_path` | Path to sample input image | assets/sample_images/person_det.jpg | eval_det.py |

Sources: [eval_torch.py:16-26](), [eval_tflite.py:17-26](), [eval_det.py:16-20]()

## PyTorch Model Evaluation

The PyTorch evaluation script ([eval_torch.py]()) provides a way to evaluate the floating-point (fp32) versions of models. It measures both top-1 and top-5 accuracy on the specified dataset.

### Usage Example

```bash
python eval_torch.py --net_id mcunet-in2 --dataset imagenet --data-dir PATH/TO/DATA/val
```

### PyTorch Evaluation Process

```mermaid
flowchart TD
    Start["Start eval_torch.py"] --> ParseArgs["Parse arguments\n--net_id, --dataset, etc."]
    ParseArgs --> BuildModel["build_model(net_id, pretrained=True)\nFrom model_zoo.py"]
    BuildModel --> MoveToDevice["Move model to device\nmodel.to(device)"]
    MoveToDevice --> LoadData["Load validation data\nbuild_val_data_loader(resolution)"]
    LoadData --> ProfileModel["Profile model\ncount_net_flops()\ncount_parameters()"]
    ProfileModel --> RunValidation["Run validation\nvalidate(model, val_loader)"]
    
    subgraph ValidationProcess["validate() function"]
        InitMetrics["Initialize metrics\nAverageMeter()"] --> LoadBatch["Load next batch"]
        LoadBatch --> MoveDataToDevice["Move data to device\ndata.to(device)"]
        MoveDataToDevice --> ForwardPass["Forward pass\nmodel(data)"]
        ForwardPass --> CalcMetrics["Calculate metrics\naccuracy(output, target, topk=(1,))"]
        CalcMetrics --> UpdateMetrics["Update metrics"]
        UpdateMetrics --> CheckDone{"All batches\nprocessed?"}
        CheckDone -- "No" --> LoadBatch
        CheckDone -- "Yes" --> ReturnAcc["Return accuracy"]
    end
    
    RunValidation --> ValidationProcess
    ValidationProcess --> PrintResults["Print results\n'Accuracy: {:.2f}%'"]
    PrintResults --> End["End"]
```

**PyTorch Evaluation Workflow Diagram**

Sources: [eval_torch.py:58-76](), [eval_torch.py:79-92]()

## TFLite Model Evaluation

The TFLite evaluation script ([eval_tflite.py]()) is used to evaluate the quantized integer (int8) models. This evaluation is important because quantized models may have slight accuracy degradation compared to their floating-point counterparts, but they are what will actually run on microcontrollers.

### Performance Optimization

The TFLite evaluator uses two key optimizations to speed up the evaluation process:
1. It caches the entire validation dataset in memory to reduce data loading time
2. It leverages multiprocessing for parallel inference across multiple CPU cores

### Usage Example

```bash
python eval_tflite.py --net_id mcunet-in2 --dataset imagenet --data-dir PATH/TO/DATA/val
```

### TFLite Evaluation Process

```mermaid
flowchart TD
    Start["Start eval_tflite.py"] --> ParseArgs["Parse arguments\n--net_id, --dataset, etc."]
    ParseArgs --> DownloadModel["Download TFLite model\ndownload_tflite(net_id)"]
    DownloadModel --> InitInterpreter["Initialize TFLite interpreter\ntf.lite.Interpreter()"]
    InitInterpreter --> GetDetails["Get input & output details"]
    GetDetails --> GetRes["Get input resolution\ninput_shape[1]"]
    GetRes --> PrepareDataset["Prepare validation dataset\nget_val_dataset(resolution)"]
    PrepareDataset --> CacheDataset["Cache dataset in memory\nval_loader_cache = [v for v in val_loader]"]
    
    CacheDataset --> CreatePool["Create worker pool\nPool(n_thread=32)"]
    CreatePool --> ParallelEval["Parallel evaluation\nimap_unordered(eval_image, val_loader_cache)"]
    
    subgraph EvalImageFunc["eval_image() function"]
        GetData["Get image and target"] --> Preprocess["Preprocess image\n(image_np*255-128).astype(np.int8)"]
        Preprocess --> SetInput["Set input tensor\ninterpreter.set_tensor()"]
        SetInput --> Invoke["Invoke interpreter\ninterpreter.invoke()"]
        Invoke --> GetOutput["Get output tensor\ninterpreter.get_tensor()"]
        GetOutput --> CheckCorrect["Check prediction\ntorch.argmax(output) == target"]
        CheckCorrect --> ReturnCorrect["Return is_correct"]
    end
    
    ParallelEval --> EvalImageFunc
    EvalImageFunc --> CollectResults["Collect results\ncorrectness.append(correct)"]
    CollectResults --> CalcAccuracy["Calculate top-1 accuracy\nsum(correctness)/len(correctness)*100"]
    CalcAccuracy --> PrintResults["Print results\n'top1: {:.2f}%'"]
    PrintResults --> End["End"]
```

**TFLite Evaluation Workflow Diagram**

Sources: [eval_tflite.py:54-68](), [eval_tflite.py:71-110]()

## Person Detection Demo

The person detection demo ([eval_det.py]()) provides a way to visualize object detection capabilities of MCUNet models. It uses a pre-trained person detection model to identify people in images.

### Usage Example

```bash
python eval_det.py
```

By default, it runs on a sample image located at `assets/sample_images/person_det.jpg` and produces visualization output at `assets/sample_images/person_det_vis.jpg`.

### Detection Components

The detection system utilizes two main components for post-processing:

1. **YOLO Output Processing** - Implemented in `Yolo3Output` class, processes raw model outputs at multiple scales
2. **Non-Maximum Suppression** - Implemented in `MergeNMS` class, filters redundant detections

```mermaid
flowchart TD
    Start["Start eval_det.py"] --> ParseArgs["Parse arguments\n--image_path"]
    ParseArgs --> DownloadModel["Download TFLite model\ndownload_tflite('person-det')"]
    DownloadModel --> InitInterpreter["Initialize TFLite interpreter"]
    
    InitInterpreter --> BuildHelper["Build detection helper\nbuild_det_helper()"]
    
    subgraph BuildHelperFunc["build_det_helper() function"]
        BuildNMS["Build NMS layer\nMergeNMS.build_from_config()"] --> BuildYOLO["Build YOLO output layers\nYolo3Output()"]
        BuildYOLO --> ReturnHelpers["Return nms_layer, output_layers"]
    end
    
    BuildHelper --> GetDetails["Get input & output details"]
    GetDetails --> GetRes["Get input resolution\ninput_shape[1:3]"]
    GetRes --> LoadImage["Load sample image\nload_example_image()"]
    LoadImage --> PreprocessImage["Preprocess image\n(image_np/255)*2-1"]
    PreprocessImage --> RunInference["Run inference\neval_image(image)"]
    
    subgraph EvalImageFunc["eval_image() function"]
        SetTensor["Set input tensor"] --> Invoke["Invoke interpreter\ninterpreter.invoke()"]
        Invoke --> GetOutputs["Get output tensors"]
        GetOutputs --> ProcessYOLO["Process with YOLO layers\noutput_layer(output)"]
        ProcessYOLO --> ApplyNMS["Apply NMS\nnms_layer(outputs)"]
        ApplyNMS --> FilterBoxes["Filter boxes by threshold\nscores > 0.3"]
        FilterBoxes --> DrawBoxes["Draw bounding boxes\nimage_draw.rectangle()"]
        DrawBoxes --> SaveImage["Save visualization"]
    end
    
    RunInference --> EvalImageFunc
    EvalImageFunc --> End["End"]
```

**Person Detection Workflow Diagram**

Sources: [eval_det.py:25-60](), [eval_det.py:63-80](), [eval_det.py:83-100]()

## Model Evaluation Process

The three evaluation tools provide a complete pipeline for assessing model performance at different stages:

1. **PyTorch Evaluation** - Provides the baseline floating-point accuracy
2. **TFLite Evaluation** - Measures the impact of quantization on accuracy
3. **Detection Demo** - Visually demonstrates the model's performance on real images

This workflow allows researchers and developers to understand the trade-offs between model size, computational requirements, and accuracy in the context of microcontroller deployment.

```mermaid
flowchart LR
    PyTorchModel["PyTorch fp32 Model"] --> EvalTorch["eval_torch.py"]
    EvalTorch --> PyTorchAccuracy["fp32 Accuracy"]
    
    PyTorchModel --> Quantization["Quantization\nProcess"]
    Quantization --> TFLiteModel["TFLite int8 Model"]
    TFLiteModel --> EvalTFLite["eval_tflite.py"]
    EvalTFLite --> TFLiteAccuracy["int8 Accuracy"]
    
    TFLiteModel --> MCUDeployment["MCU Deployment\n(TinyEngine)"]
    
    TFLiteDetModel["Person Detection\nTFLite Model"] --> EvalDet["eval_det.py"]
    EvalDet --> VisualResults["Visual Detection\nResults"]
    
    CompareAccuracy["Compare Accuracies\nQuantization Impact"] --- PyTorchAccuracy
    CompareAccuracy --- TFLiteAccuracy
```

**Overall Model Evaluation Process**

Sources: [README.md:67-79](), [README.md:86-109]()

## Adding Custom Evaluation Scripts

If you need to evaluate models on custom datasets or with specialized metrics, you can create new evaluation scripts following the patterns established in the existing tools:

1. Import necessary models from the Model Zoo
2. Load or prepare your evaluation dataset
3. Run inference on the dataset
4. Calculate and report your metrics

The key interfaces to use from the Model Zoo are:
- `build_model(net_id, pretrained=True)` - For PyTorch models
- `download_tflite(net_id)` - For TFLite models

Sources: [README.md:55-64]()

---

# Page: Evaluating PyTorch Models

# Evaluating PyTorch Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [eval_torch.py](eval_torch.py)

</details>



## Purpose and Scope

This page provides detailed instructions for evaluating the accuracy of PyTorch fp32 models in the MCUNet framework using the `eval_torch.py` script. The evaluation process measures the Top-1 accuracy (and Top-5 for ImageNet) of models on validation datasets. For evaluating quantized TFLite int8 models, see [Evaluating TFLite Models](#3.2).

Sources: [README.md:68-73](), [eval_torch.py:1-96]()

## Evaluation Workflow

The PyTorch model evaluation process follows this general workflow:

```mermaid
flowchart TD
    A["Build Pretrained Model"] --> B["Prepare Validation Data"]
    B --> C["Model Profiling<br>(MACs & Parameters)"]
    C --> D["Inference on Validation Set"]
    D --> E["Calculate Accuracy Metrics"]
    
    classDef default stroke-width:2px;
```

Sources: [eval_torch.py:79-92]()

## Command-line Interface

The `eval_torch.py` script accepts the following arguments:

| Argument | Description | Default |
|----------|-------------|---------|
| `--net_id` | Model identifier (e.g., `mcunet-in0`, `mcunet-vww1`) | Required |
| `--dataset` | Dataset type (`imagenet` or `vww`) | `imagenet` |
| `--data-dir` | Path to validation data directory | `/dataset/imagenet/val` |
| `--batch-size` | Batch size for evaluation | 128 |
| `-j, --workers` | Number of data loading workers | 8 |

Sources: [eval_torch.py:15-26]()

## System Components

The evaluation system consists of several interacting components:

```mermaid
classDiagram
    class "eval_torch.py" {
        main()
        validate()
        build_val_data_loader()
    }
    
    class "model_zoo" {
        build_model(net_id, pretrained)
    }
    
    class "utils" {
        AverageMeter
        accuracy()
        count_net_flops()
        count_parameters()
    }
    
    class "ValidationDataLoader" {
        Transformations
        ImageFolder
    }
    
    "eval_torch.py" --> "model_zoo" : uses
    "eval_torch.py" --> "utils" : uses
    "eval_torch.py" --> "ValidationDataLoader" : creates
```

Sources: [eval_torch.py:1-14](), [eval_torch.py:34-55]()

## Data Preparation

The script supports two datasets: ImageNet and Visual Wake Words (VWW). Different preprocessing transformations are applied depending on the dataset:

```mermaid
flowchart TD
    subgraph "Data Preparation"
        A["Input Image"] --> B{"Dataset Type?"}
        B -- "ImageNet" --> C["Resize to resolution * 256/224"]
        C --> D["Center Crop to resolution"]
        B -- "VWW" --> E["Resize to square (resolution x resolution)"]
        D --> F["Convert to Tensor"]
        E --> F
        F --> G["Normalize: mean=[0.5,0.5,0.5], std=[0.5,0.5,0.5]"]
    end
```

Sources: [eval_torch.py:34-55]()

### ImageNet Preprocessing
For ImageNet, images are resized and center-cropped to the model's target resolution to maintain the aspect ratio.

### VWW Preprocessing
For Visual Wake Words dataset, images are directly resized to a square without center cropping to avoid potentially excluding the person in the image.

Sources: [eval_torch.py:38-51]()

## Validation Process

The validation function (`validate`) processes the validation dataset and calculates the model's accuracy:

```mermaid
flowchart LR
    A["Load Batch"] --> B["Move Data to GPU"]
    B --> C["Forward Pass"]
    C --> D["Calculate Loss"]
    D --> E["Calculate Top-1 Accuracy"]
    E --> F["Update Moving Averages"]
```

Sources: [eval_torch.py:58-76]()

## Model Profiling

During evaluation, the script profiles the model to display:
- MACs (Multiply-Accumulate Operations) in millions
- Number of parameters in millions

This information is useful for comparing model efficiency alongside accuracy metrics.

Sources: [eval_torch.py:86-88]()

## Example Usage

### Example 1: Evaluating an ImageNet model

```bash
python eval_torch.py --net_id mcunet-in2 --dataset imagenet --data-dir /path/to/imagenet/val
```

### Example 2: Evaluating a Visual Wake Words model

```bash
python eval_torch.py --net_id mcunet-vww1 --dataset vww --data-dir /path/to/vww/val
```

Expected output:
```
 * FLOPs: 67.3M, param: 0.73M
Validate: 100%|██████████| 40/40 [00:45<00:00,  1.13s/it, loss=1.71, top1=60.2]
 * Accuracy: 60.20%
```

Sources: [README.md:68-73](), [eval_torch.py:91-92]()

## Available Models for Evaluation

You can evaluate any model from the model zoo using its `net_id`. The main model categories include:

1. **ImageNet models**: `mcunet-in0` through `mcunet-in4`, `mbv2-w0.35`, `proxyless-w0.3`
2. **Visual Wake Words models**: `mcunet-vww0` through `mcunet-vww2`

For a complete list of available models and their specifications, see [Available Models](#2.1).

Sources: [README.md:87-109]()

## Implementation Details

The evaluation script implements a standard deep learning validation process:

1. **Model Loading**: Uses the `build_model` function from the model zoo to load the pretrained model:
   ```python
   model, resolution, description = build_model(args.net_id, pretrained=True)
   ```

2. **Data Loading**: Creates a data loader with appropriate transformations for the specified dataset:
   ```python
   val_loader = build_val_data_loader(resolution)
   ```

3. **Evaluation Loop**: Processes batches of validation data and calculates metrics:
   - Performs forward pass with the model
   - Calculates cross-entropy loss
   - Computes accuracy metrics
   - Updates running averages

4. **Results Reporting**: Displays the final accuracy along with model statistics

Sources: [eval_torch.py:79-92](), [eval_torch.py:58-76]()

## Accuracy Metrics

The script reports Top-1 accuracy, which measures the percentage of samples where the model's highest probability prediction matches the correct label. For ImageNet models, Top-5 accuracy is also calculated in the accuracy function, though the evaluation script currently only reports Top-1.

Sources: [eval_torch.py:70-71]()

---

# Page: Evaluating TFLite Models

# Evaluating TFLite Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [eval_tflite.py](eval_tflite.py)

</details>



## Purpose and Scope

This page describes how to evaluate the accuracy of quantized TensorFlow Lite (TFLite) int8 models in the MCUNet framework using the `eval_tflite.py` script. This evaluation process helps validate the performance of quantized models before deployment to microcontroller units.

For evaluating unquantized PyTorch fp32 models, see [Evaluating PyTorch Models](#3.1). For evaluating and visualizing person detection models, see [Person Detection Demo](#3.3).

## Overview of TFLite Evaluation Process

```mermaid
flowchart TD
    A["Download TFLite model"] --> B["Initialize TFLite interpreter"]
    B --> C["Load validation dataset"]
    C --> D["Cache dataset in memory"]
    D --> E["Create worker pool"]
    E --> F["Perform parallel inference"]
    F --> G["Calculate top-1 accuracy"]
    
    subgraph "Single image evaluation process"
        H["Preprocess image\n(int8 quantization)"] --> I["Set input tensor"]
        I --> J["Run inference"]
        J --> K["Get output tensor"]
        K --> L["Check prediction correctness"]
    end
    
    F -.-> H
```

Sources: [eval_tflite.py:70-110]()

## Running the Evaluation Script

To evaluate a TFLite model, use the following command:

```bash
python eval_tflite.py --net_id MODEL_ID --dataset {imagenet/vww} --data-dir PATH/TO/DATA/val
```

### Required Parameters

| Parameter | Description | Example |
|-----------|-------------|---------|
| `--net_id` | Identifier for the model in the Model Zoo | `mcunet-in2` |
| `--dataset` | Dataset to evaluate on (imagenet or vww) | `imagenet` |
| `--data-dir` | Path to validation data directory | `/dataset/imagenet/val` |

### Optional Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--batch-size` | Batch size for data loading | 256 |
| `-j, --workers` | Number of data loading workers | 16 |

Sources: [eval_tflite.py:17-28](), [README.md:77-79]()

## Technical Implementation Details

### TFLite Model Loading

The evaluation process begins by downloading the appropriate TFLite model using the `download_tflite` function from the model_zoo. The TensorFlow Lite interpreter is then initialized to handle the model operations.

```mermaid
classDiagram
    class "TFLite Evaluation Process" {
        +download_tflite(net_id)
        +tf.lite.Interpreter()
        +interpreter.allocate_tensors()
        +interpreter.get_input_details()
        +interpreter.get_output_details()
        +get_input_shape()
    }
```

Sources: [eval_tflite.py:72-81]()

### Dataset Preparation

The validation dataset is loaded and transformed based on the input resolution required by the model. Different preprocessing is applied depending on whether the dataset is ImageNet or Visual Wake Words (VWW).

```mermaid
flowchart LR
    A["Dataset Selection"] --> B{"ImageNet or VWW?"}
    B -->|"ImageNet"| C["Resize(resolution*256/224)"]
    B -->|"VWW"| D["Resize(resolution,resolution)"]
    C --> E["CenterCrop(resolution)"]
    E --> F["ToTensor()"]
    D --> F
    F --> G["DataLoader Creation"]
    G --> H["Cache entire dataset\nin memory"]
```

Sources: [eval_tflite.py:31-51](), [eval_tflite.py:83-92]()

### Image Preprocessing and Inference

For each image, the following preprocessing and inference steps are performed:

1. Rearrange dimensions from pytorch format (B,C,H,W) to TensorFlow format (B,H,W,C)
2. Convert to numpy array
3. Apply int8 quantization: `(image * 255 - 128).astype(np.int8)`
4. Set the processed image as input to the TFLite interpreter
5. Invoke the interpreter to run inference
6. Retrieve and process the output tensor
7. Determine if the prediction matches the ground truth

```mermaid
sequenceDiagram
    participant Image as "Input Image"
    participant Prep as "Preprocessing"
    participant Interp as "TFLite Interpreter"
    participant Output as "Output Processing"
    
    Image->>Prep: Original image tensor
    Prep->>Prep: permute(0,2,3,1)
    Prep->>Prep: Convert to numpy
    Prep->>Prep: int8 quantization
    Prep->>Interp: set_tensor(input_details[0]['index'], image_np)
    Interp->>Interp: invoke()
    Interp->>Output: get_tensor(output_details[0]['index'])
    Output->>Output: Convert to torch tensor
    Output->>Output: Compare predicted class with target
```

Sources: [eval_tflite.py:54-68]()

### Performance Optimization Techniques

The evaluation script incorporates two key optimizations to improve evaluation speed:

1. **Dataset Caching**: The entire validation dataset is loaded into memory before evaluation begins. This reduces disk I/O during evaluation, decreasing evaluation time from approximately 20 minutes to 2 minutes.

2. **Parallel Processing**: Multiple worker processes (default: 32) are used to evaluate images concurrently. This leverages multi-core CPUs to speed up the overall evaluation process.

```mermaid
flowchart TD
    A["Cached Dataset"] --> B["Worker Pool\n(32 threads)"]
    B --> C1["Worker 1"]
    B --> C2["Worker 2"]
    B --> C3["..."]
    B --> C4["Worker 32"]
    C1 --> D["Aggregate Results"]
    C2 --> D
    C3 --> D
    C4 --> D
    D --> E["Calculate Final\nTop-1 Accuracy"]
```

Sources: [eval_tflite.py:85-92](), [eval_tflite.py:96-110]()

## Interpreting Results

The evaluation script will display the progress of evaluation with a progress bar and the current top-1 accuracy. Once evaluation is complete, the final top-1 accuracy will be displayed.

For reference, here are the expected top-1 accuracies for some of the models in the Model Zoo:

### ImageNet Models (int8 quantized)

| Model ID | Resolution | Top-1 Accuracy |
|----------|------------|----------------|
| mcunet-in0 | 48 | 40.4% |
| mcunet-in1 | 96 | 49.9% |
| mcunet-in2 | 160 | 60.3% |
| mcunet-in3 | 176 | 61.8% |
| mcunet-in4 | 160 | 68.0% |

### VWW Models (int8 quantized)

| Model ID | Resolution | Top-1 Accuracy |
|----------|------------|----------------|
| mcunet-vww0 | 64 | 87.3% |
| mcunet-vww1 | 80 | 88.9% |
| mcunet-vww2 | 144 | 91.8% |

Sources: [README.md:87-109]()

## Technical Notes

- The evaluation is performed using only CPU (GPU is explicitly disabled) since TFLite models will be deployed on CPU-based microcontrollers.
- The input normalization for TFLite models differs from the standard PyTorch normalization: images are quantized to int8 range rather than using the standard ImageNet normalization.
- Preprocessing is designed to match how these models will be deployed on microcontroller units with TinyEngine.
- Unlike PyTorch evaluation, TFLite evaluation only reports top-1 accuracy, not top-5.

Sources: [eval_tflite.py:13-15](), [eval_tflite.py:32-33](), [eval_tflite.py:60]()

---

# Page: Person Detection Demo

# Person Detection Demo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/sample_images/person_det.jpg](assets/sample_images/person_det.jpg)
- [eval_det.py](eval_det.py)

</details>



## Purpose and Overview

This page provides a comprehensive guide to the person detection demo in MCUNet, which demonstrates how to use a pre-trained object detection model to identify people in images. The demo is designed to show MCUNet's capabilities for running lightweight object detection on memory-constrained microcontroller environments.

For information about evaluating PyTorch models, see [Evaluating PyTorch Models](#3.1). For information about evaluating TFLite models, see [Evaluating TFLite Models](#3.2).

The person detection demo shows how a small, optimized YOLO-based detection model can be used to identify people in images with minimal computational resources. This demo model takes a small input resolution (128×160) to reduce memory requirements while still providing functional detection capabilities for tinyML applications.

Sources: [README.md:114-123]()

## Demo Architecture

The person detection demo involves several components working together to perform detection on images. The following diagram illustrates the high-level architecture and workflow:

```mermaid
flowchart TD
    subgraph "Input Processing"
        A["load_example_image()"] --> B["preprocess_image()"]
        B --> C["interpreter.set_tensor()"]
    end
    
    subgraph "Inference"
        C --> D["interpreter.invoke()"]
        D --> E["interpreter.get_tensor()"]
    end
    
    subgraph "Detection Processing"
        E --> F["Yolo3Output"]
        F --> G["MergeNMS"]
        G --> H["Visualization"]
    end
    
    I["download_tflite()"] --> J["TFLite Interpreter"]
    K["build_det_helper()"] --> L["Detection Helpers"]
    
    J --> C
    L --> F
    L --> G
```

Sources: [eval_det.py:1-101]()

## Detection System Components

The person detection system uses a two-stage approach to process detection results:

```mermaid
classDiagram
    class Yolo3Output {
        +process feature maps
        +convert raw outputs to bounding boxes
        +handle multi-scale detections
    }
    
    class MergeNMS {
        +filter overlapping boxes
        +merge similar detections
        +apply confidence thresholds
    }
    
    class TFLiteModel {
        +process input image
        +generate feature maps
    }
    
    TFLiteModel --> Yolo3Output : raw feature maps
    Yolo3Output --> MergeNMS : candidate boxes
    MergeNMS --> FinalDetections : filtered boxes
```

The detection system has these key components:

1. **TFLite Model**: A quantized model that processes input images and outputs feature maps at different scales
2. **Yolo3Output**: Processes the feature maps from the model at three different scales (strides 8, 16, and 32)
3. **MergeNMS**: Applies Non-Maximum Suppression to filter and merge overlapping detections

Sources: [eval_det.py:63-80]()

## How to Run the Demo

Running the person detection demo is straightforward. By default, the demo will:
1. Download the pre-trained person detection model
2. Run inference on a sample image located at `assets/sample_images/person_det.jpg`
3. Save the visualization with detection boxes at `assets/sample_images/person_det_vis.jpg`

To run the demo with default settings:

```
python eval_det.py
```

You can also specify a custom image path:

```
python eval_det.py --image_path path/to/your/image.jpg
```

Sources: [README.md:116-119](), [eval_det.py:16-22]()

## Demo Execution Flow

The following diagram shows the detailed execution flow of the person detection demo:

```mermaid
sequenceDiagram
    participant User
    participant Script as "eval_det.py"
    participant ModelZoo as "model_zoo"
    participant TFLite as "TensorFlow Lite"
    participant DetHelper as "det_helper"
    participant ImageProc as "Image Processing"
    
    User->>Script: Run script
    Script->>ModelZoo: download_tflite("person-det")
    ModelZoo-->>Script: tflite_path
    Script->>TFLite: Initialize interpreter
    Script->>DetHelper: build_det_helper()
    DetHelper-->>Script: nms_layer, output_layers
    Script->>ImageProc: load_example_image()
    ImageProc-->>Script: sample_image
    Script->>ImageProc: preprocess_image()
    ImageProc-->>Script: preprocessed_image
    Script->>TFLite: Set input tensor
    Script->>TFLite: Invoke inference
    TFLite-->>Script: output_data
    Script->>DetHelper: Process outputs through Yolo3Output
    Script->>DetHelper: Apply MergeNMS
    DetHelper-->>Script: ids, scores, bboxes
    Script->>ImageProc: Draw bounding boxes
    Script->>ImageProc: Save visualization
```

Sources: [eval_det.py:25-49](), [eval_det.py:83-100]()

## Understanding Detection Parameters

The person detection system is configured with specific parameters that affect its performance:

| Parameter | Value | Description |
|-----------|-------|-------------|
| Input Resolution | 128×160 | Size of input images (height × width) |
| Confidence Threshold | 0.3 | Minimum confidence score for displaying a detection |
| NMS Threshold | 0.45 | Threshold for Non-Maximum Suppression |
| Number of Classes | 1 | Only person detection is supported |

The detection model uses a YOLO architecture with three different output scales:

| Scale | Stride | Anchor Boxes | Purpose |
|-------|--------|-------------|---------|
| Scale 1 | 32 | [116,90], [156,198], [373,326] | Large objects |
| Scale 2 | 16 | [30,61], [62,45], [59,119] | Medium objects |
| Scale 3 | 8 | [10,13], [16,30], [33,23] | Small objects |

Sources: [eval_det.py:64-78]()

## Detection Processing Pipeline

The detection processing pipeline consists of several key stages:

```mermaid
flowchart LR
    A["Input Image"] --> B["Resize to 128×160"]
    B --> C["Preprocess: scale to [-1,1]"]
    C --> D["TFLite Inference"]
    D --> E["Raw Feature Maps"]
    E --> F["Yolo3Output Processing"]
    F --> G["Candidate Boxes"]
    G --> H["MergeNMS Filtering"]
    H --> I["Final Detections"]
    I --> J["Visualization"]
```

1. **Image Preprocessing**:
   - Resize the input image to 128×160
   - Normalize pixel values from [0,255] to [-1,1]

2. **Inference**:
   - Run the TFLite model to get raw feature maps

3. **Detection Processing**:
   - Process feature maps through `Yolo3Output` layers
   - Convert raw outputs to bounding box candidates
   - Apply `MergeNMS` to filter overlapping boxes
   - Select boxes above the confidence threshold (0.3)

4. **Visualization**:
   - Draw bounding boxes on the image
   - Save the result

Sources: [eval_det.py:25-49](), [eval_det.py:57-60]()

## Model Performance Considerations

The person detection model is designed for microcontroller deployment with the following characteristics:

- **Small input resolution** (128×160) to reduce memory usage
- **Lightweight architecture** optimized for MCU deployment
- **Int8 quantized** model for efficient execution
- **Reasonable accuracy** for tinyML applications

While this model doesn't achieve state-of-the-art performance compared to larger models, it provides a good balance between detection capabilities and resource efficiency for microcontroller applications.

Sources: [README.md:121-123]()

## Related Components

The person detection demo integrates with several other MCUNet components:

1. **Model Zoo**: For downloading the pre-trained person detection model
2. **Detection Helpers**: Specialized post-processing code for object detection
3. **TFLite Evaluation**: Framework for running inference with TFLite models

For more details on these components, see [Model Zoo](#2), [Detection Helper System](#4.1), and [TFLite Inference Process](#4.2).

Sources: [README.md:49-123](), [eval_det.py:8-10]()

---

# Page: Technical Details

# Technical Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mcunet/utils/det_helper.py](mcunet/utils/det_helper.py)

</details>



This document provides an in-depth explanation of the key technical components that power the MCUNet framework. It focuses on the underlying structures, algorithms, and processing mechanisms that enable deep learning on resource-constrained microcontroller units (MCUs). For an introduction to MCUNet and its purpose, see [Overview of MCUNet](#1).

## System Architecture Technical Components

The MCUNet framework achieves efficient deep learning on microcontrollers through a system-algorithm co-design approach, where the neural architecture search (TinyNAS) and inference engine (TinyEngine) are developed together to optimize performance within memory constraints.

### Core Components and Their Relationships

```mermaid
graph TD
    MCUNet["MCUNet Framework"] --> TinyNAS["TinyNAS: Neural Architecture Search"]
    MCUNet --> TinyEngine["TinyEngine: Inference Engine"]
    
    %% Co-design relationship
    TinyNAS <-->|"Co-design"| TinyEngine
    
    %% TinyNAS components
    TinyNAS --> SearchSpace["Search Space Design"]
    TinyNAS --> ResourceConstraints["Resource Constraints"]
    TinyNAS --> OptimizationStrategy["Optimization Strategy"]
    
    %% TinyEngine components
    TinyEngine --> MemoryScheduler["Memory Scheduler"]
    TinyEngine --> InPlaceOperations["In-Place Operations"]
    TinyEngine --> CodeGen["Code Generator"]
    
    %% Deployment & Evaluation
    TinyEngine --> Deployment["MCU Deployment"]
    ModelZoo["Model Zoo"] --> TFLiteModels["TFLite int8 Models"]
    ModelZoo --> PyTorchModels["PyTorch fp32 Models"]
    TFLiteModels --> TinyEngine
    
    %% Evaluation workflows
    PyTorchModels --> EvalTorch["eval_torch.py"]
    TFLiteModels --> EvalTFLite["eval_tflite.py"]
    TFLiteModels --> EvalDet["eval_det.py"]
```

Sources: [README.md:37-41](), [README.md:43-45]()

The key technical components include:

1. **TinyNAS**: A specialized neural architecture search framework that generates optimized neural network architectures under tight memory constraints.

2. **TinyEngine**: An inference engine optimized for microcontrollers that significantly reduces memory usage through:
   - Memory scheduling to minimize peak memory usage
   - In-place operations that overwrite input tensor memory with outputs
   - Specialized code generation for MCU targets

3. **Memory Optimization Strategy**: Compared to existing solutions like TF-Lite Micro and CMSIS-NN, TinyEngine improves inference speed by 1.5-3x and reduces peak memory by 2.7-4.8x.

## Detection Helper System

The Detection Helper System provides components for processing object detection outputs, particularly for YOLO-based models. These components handle the transformation of raw network outputs into usable detection results and the filtering of redundant detections.

### Object Detection Pipeline

```mermaid
flowchart LR
    RawOutput["Raw Model Output"] --> Yolo3Output["Yolo3Output\nProcessing"]
    Yolo3Output --> Detections["Raw Detections\n(class_id, score, bbox)"]
    Detections --> NMSModule["Non-Maximum Suppression"]
    NMSModule --> FilteredDetections["Filtered Detections"]
    
    subgraph "NMS Variants"
        direction TB
        StandardNMS["StandardNMS"]
        MergeNMS["MergeNMS"]
    end
    
    NMSModule --- NMS["NMS Variants"]
    NMS --- StandardNMS
    NMS --- MergeNMS
```

Sources: [mcunet/utils/det_helper.py:1-8]()

### Non-Maximum Suppression (NMS) Implementations

The codebase provides two implementations of Non-Maximum Suppression:

1. **StandardNMS** [mcunet/utils/det_helper.py:77-136](): Performs standard NMS to filter overlapping bounding boxes, keeping only the highest confidence detection when multiple boxes overlap beyond a threshold.

2. **MergeNMS** [mcunet/utils/det_helper.py:139-153](): Extends StandardNMS by merging overlapping bounding boxes instead of just keeping the highest-scoring one. This is achieved by taking a weighted average of box coordinates based on their confidence scores.

Both implementations rely on the core `standard_nms` function [mcunet/utils/det_helper.py:34-74](), which takes detection predictions and filters them according to confidence thresholds and box overlap metrics.

```mermaid
classDiagram
    class StandardNMS {
        +nms_valid_thres: float
        +nms_thres: float
        +nms_topk: int
        +post_nms: int
        +pad_val: int
        +merge: bool = False
        +set_nms(nms_valid_thres, nms_thres, nms_topk, post_nms): void
        +__call__(detections): Tuple[ids, scores, bboxes]
        +build_from_config(config): StandardNMS
    }
    
    class MergeNMS {
        +merge: bool = True
        +build_from_config(config): MergeNMS
    }
    
    StandardNMS <|-- MergeNMS
    
    class bbox_iou {
        <<function>>
        +box1: Tensor
        +box2: Tensor
        +offset: int = 0
        +return: Tensor
    }
    
    class standard_nms {
        <<function>>
        +prediction: Tensor
        +valid_thres: float = 0.01
        +nms_thres: float = 0.45
        +topk: int = -1
        +merge: bool = False
        +pad_val: int = -1
        +return: list
    }
    
    StandardNMS ..> standard_nms: uses
    MergeNMS ..> standard_nms: uses
    standard_nms ..> bbox_iou: uses to calculate overlap
```

Sources: [mcunet/utils/det_helper.py:10-153]()

The key parameters for NMS processing include:

| Parameter | Description |
|-----------|-------------|
| `nms_valid_thres` | Minimum confidence threshold for a detection to be considered valid |
| `nms_thres` | IoU threshold above which boxes are considered overlapping |
| `nms_topk` | Number of top-scoring boxes to keep before NMS (if > 0) |
| `post_nms` | Maximum number of detections to keep after NMS |
| `merge` | Whether to merge overlapping boxes (MergeNMS) or keep highest score (StandardNMS) |

The core function supporting NMS is `bbox_iou` [mcunet/utils/det_helper.py:10-31](), which calculates the Intersection over Union (IoU) between two bounding boxes - a critical metric for determining how much boxes overlap.

### YOLO Output Processing

The `Yolo3Output` class [mcunet/utils/det_helper.py:156-254]() handles the processing of raw network outputs from YOLO-based detection models. It transforms the feature maps into bounding box coordinates, objectness scores, and class predictions.

```mermaid
flowchart TD
    Input["Network Feature Map\nx: Tensor"] --> Reshape1["Reshape to\n(batch, pred_per_pixel, h*w)"]
    Reshape1 --> Permute["Permute to\n(batch, h*w, num_anchor, num_pred)"]
    
    Permute --> Split["Split into Components"]
    
    Split --> RawCenters["raw_box_centers\n(cx, cy)"]
    Split --> RawScales["raw_box_scales\n(width, height)"]
    Split --> Objness["objness"]
    Split --> ClassPred["class_pred"]
    
    RawCenters --> ProcessCenters["box_centers = sigmoid(raw) + offsets"]
    RawScales --> ProcessScales["box_scales = exp(raw) * anchors"]
    
    ProcessCenters --> BoxCoordinates["Calculate bbox coordinates\n(x1, y1, x2, y2)"]
    ProcessScales --> BoxCoordinates
    
    BoxCoordinates --> CheckMode{"Training Mode?"}
    CheckMode -->|"Yes"| ReturnTraining["Return training components"]
    
    CheckMode -->|"No"| ProcessInference["Process for inference"]
    Objness --> ProcessInference
    ClassPred --> ProcessInference
    
    ProcessInference --> Confidence["confidence = sigmoid(objness)"]
    ProcessInference --> ClassScore["class_score = sigmoid(class_pred) * confidence"]
    
    Confidence --> CombineDetections["Combine into detections\n(class_id, score, x1, y1, x2, y2)"]
    ClassScore --> CombineDetections
    BoxCoordinates --> CombineDetections
    
    CombineDetections --> Reshape2["Reshape to\n(batch, num_detections, 6)"]
    Reshape2 --> Output["Output Detections"]
```

Sources: [mcunet/utils/det_helper.py:156-246]()

The `Yolo3Output` class is configured with:

- `num_class`: Number of object classes to detect
- `anchors`: Predefined anchor box dimensions
- `stride`: Feature map stride (e.g., 8, 16, or 32)
- `alloc_size`: Allocated size for anchor and offset maps

During inference, the class:

1. Processes the input feature map from the network
2. Extracts raw box centers, scales, objectness scores, and class predictions
3. Applies sigmoid and exponential transformations to convert raw outputs to actual coordinates
4. Combines everything into detection results in the format `(class_id, score, x1, y1, x2, y2)`
5. Returns the processed detections that can then be passed to NMS for filtering

## TFLite Inference Process

The MCUNet framework supports TensorFlow Lite models for efficient deployment on microcontrollers. The evaluation tools in the codebase demonstrate the TFLite inference workflow.

### Inference Pipeline

```mermaid
flowchart LR
    subgraph "Model Preparation"
        PyTorchModel["PyTorch fp32 Model"] -->|"Quantization"| TFLiteModel["TFLite int8 Model"]
    end
    
    subgraph "Inference Process"
        InputImage["Input Image"] --> Preprocessing["Preprocessing\nResize & Normalize"]
        Preprocessing --> Interpreter["TFLite Interpreter"]
        Interpreter --> RawOutput["Raw Output Tensor"]
        RawOutput --> Postprocessing["Task-Specific\nPostprocessing"]
        Postprocessing --> Results["Final Results"]
    end
    
    TFLiteModel --> Interpreter
```

Sources: [README.md:53-64](), [README.md:68-79]()

### Model Quantization and Memory Efficiency

The MCUNet models are quantized from `fp32` to `int8` format to reduce memory requirements and improve inference speed on microcontrollers:

| Format | Description | Usage |
|--------|-------------|-------|
| `fp32` | 32-bit floating point | PyTorch models for training and high-precision evaluation |
| `int8` | 8-bit quantized integer | TFLite models for memory-efficient deployment on MCUs |

The TFLite models used in MCUNet are optimized for the memory constraints of microcontrollers:

- **SRAM Usage**: Ranges from 146KB (for smallest VWW models) to 456KB (for largest ImageNet models)
- **Flash Usage**: Ranges from 617KB to 1876KB depending on model complexity

### TFLite Model Evaluation

The codebase provides tools for evaluating TFLite models, which follow these steps:

1. **Load the model**: Using the TFLite interpreter
2. **Prepare the dataset**: Load and preprocess validation images
3. **Run inference**: Process each image through the interpreter
4. **Calculate metrics**: Compute accuracy or other performance metrics

For classification models, the output is typically a probability distribution across classes. For detection models, the output requires additional processing using the Detection Helper System described above.

Sources: [README.md:68-79](), [README.md:115-121]()

## Implementation Efficiency

The technical implementation in MCUNet prioritizes memory efficiency through several techniques:

1. **Resource-Aware Architecture Design**: TinyNAS generates models optimized for specific memory constraints.
2. **In-Place Operations**: TinyEngine uses operations that directly modify input tensors to reduce memory needs.
3. **Memory Scheduling**: Careful planning of tensor allocation and deallocation to minimize peak memory usage.
4. **Quantization**: Converting from 32-bit floating point to 8-bit integer representation.

These techniques collectively enable running deep learning models on devices with as little as 256KB of SRAM and 1MB of Flash memory.

Sources: [README.md:37-46]()

---

# Page: Detection Helper System

# Detection Helper System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval_det.py](eval_det.py)
- [mcunet/utils/det_helper.py](mcunet/utils/det_helper.py)

</details>



The Detection Helper System provides post-processing components for object detection models in the MCUNet framework. These components transform raw neural network outputs into usable detection results by processing YOLO-style outputs and applying Non-Maximum Suppression (NMS) to filter redundant detections. This page explains the key components, their implementation, and how they work together to produce accurate detection results.

For information about running the person detection demo, see [Person Detection Demo](#3.3). For details about the TFLite inference process, see [TFLite Inference Process](#4.2).

## System Architecture

The Detection Helper System consists of two primary components:

1. **YOLO Output Processing** (`Yolo3Output`): Transforms raw feature maps from different scales into detection boxes with class probabilities and confidence scores.
2. **Non-Maximum Suppression** (`StandardNMS`/`MergeNMS`): Filters redundant and overlapping detections to produce the final detection results.

**Detection Pipeline Overview**

```mermaid
flowchart TD
    subgraph "Detection Helper System"
        direction LR
        YoloProcess["Yolo3Output<br>Processing"]
        NMS["Non-Maximum Suppression<br>(StandardNMS/MergeNMS)"]
        YoloProcess --> ProcessedDet
        ProcessedDet --> NMS
    end
    DetectModel["Neural Network Model"] --> RawOutput["Raw Feature Maps<br>(Multiple Scales)"]
    RawOutput --> YoloProcess
    NMS --> FinalDet["Final Detections<br>(ids, scores, bboxes)"]
    FinalDet --> Visualization["Visualization/Application"]
```

Sources: [mcunet/utils/det_helper.py:156-245](), [eval_det.py:63-80]()

## YOLO Output Processing

The `Yolo3Output` class processes raw feature maps from the detection model, transforming them into properly formatted detections by applying anchor boxes and decoding predicted coordinates.

### Key Features

- Supports multiple scales (strides) for detecting objects of different sizes
- Applies anchor boxes to improve detection of objects with varying aspect ratios
- Processes raw network outputs into standard detection format: class ID, confidence score, and bounding box coordinates

**YOLO Output Processing Components**

```mermaid
classDiagram
    class Yolo3Output {
        +num_class: int
        +anchors: list
        +stride: int
        +alloc_size: list
        +anchors_buffer: Tensor
        +offsets_buffer: Tensor
        +forward(x): Tensor
        +build_from_config(config): Yolo3Output
    }
    
    class YoloConfig {
        +num_class: int
        +anchors: list[int]
        +stride: int
        +alloc_size: list[int]
    }
    
    Yolo3Output ..> YoloConfig: "instantiated from"
    
    note for Yolo3Output "Transforms raw feature maps into\ndetections using anchor boxes"
```

**YOLO Output Processing Flow**

```mermaid
flowchart TD
    RawFeatures["Raw Feature Maps"] --> Reshape["Reshape to (batch, pred_per_pixel, h*w)"]
    Reshape --> Permute["Permute to (batch, h*w, num_anchor, num_pred)"]
    Permute --> Split["Split Components"]
    
    Split --> RawCenters["raw_box_centers\n(x,y coordinates)"]
    Split --> RawScales["raw_box_scales\n(width,height)"]
    Split --> Objness["objness\n(confidence)"]
    Split --> ClassPred["class_pred\n(class probabilities)"]
    
    RawCenters --> BoxCenters["Apply sigmoid + add offsets\nscale by stride"]
    RawScales --> BoxScales["Apply exp + multiply by anchors"]
    
    BoxCenters --> BBox["Convert to [x1,y1,x2,y2] format"]
    BoxScales --> BBox
    
    Objness --> Confidence["Apply sigmoid"]
    ClassPred --> ClassScore["Apply sigmoid * confidence"]
    
    BBox --> Detections["Detections:\n(cls_id, score, x1, y1, x2, y2)"]
    ClassScore --> Detections
```

Sources: [mcunet/utils/det_helper.py:156-245](), [eval_det.py:72-79]()

### Multi-Scale Detection

The `Yolo3Output` class processes feature maps at different scales (strides) to detect objects of various sizes:

- **Stride 32**: For detecting large objects (anchors: 116×90, 156×198, 373×326)
- **Stride 16**: For detecting medium objects (anchors: 30×61, 62×45, 59×119)
- **Stride 8**: For detecting small objects (anchors: 10×13, 16×30, 33×23)

Each scale uses three anchor boxes with predetermined dimensions optimized for detecting objects of different shapes and sizes.

Sources: [eval_det.py:72-76](), [mcunet/utils/det_helper.py:173-179]()

## Non-Maximum Suppression

The Non-Maximum Suppression (NMS) components filter redundant and overlapping detections to produce clean, non-duplicative results. The system provides two NMS implementations:

1. **StandardNMS**: Standard NMS implementation that removes overlapping boxes
2. **MergeNMS**: Enhanced version that merges overlapping boxes by weighted averaging

**NMS Class Structure**

```mermaid
classDiagram
    class StandardNMS {
        +nms_valid_thres: float
        +nms_thres: float
        +nms_topk: int
        +post_nms: int
        +pad_val: int
        +merge: bool
        +__call__(detections): Tuple
        +build_from_config(config): StandardNMS
    }
    
    class MergeNMS {
        +merge: bool = true
        +build_from_config(config): MergeNMS
    }
    
    class standard_nms {
        <<function>>
        +prediction: Tensor
        +valid_thres: float
        +nms_thres: float
        +topk: int
        +merge: bool
        +pad_val: int
        +returns: list[Tensor]
    }
    
    class bbox_iou {
        <<function>>
        +box1: Tensor
        +box2: Tensor
        +offset: int
        +returns: Tensor
    }
    
    MergeNMS --|> StandardNMS: "inherits"
    StandardNMS ..> standard_nms: "calls"
    standard_nms ..> bbox_iou: "calls"
```

Sources: [mcunet/utils/det_helper.py:77-153]()

### NMS Algorithm

The NMS process works as follows:

```mermaid
flowchart TD
    AllBoxes["All Detections"] --> FilterLowConf["Filter Boxes with\nConfidence < valid_thres"]
    FilterLowConf --> SortByConf["Sort by Confidence\n(Descending)"]
    SortByConf --> InitResults["Initialize Empty Results"]
    
    subgraph NMSLoop["NMS Process Loop"]
        direction TB
        TakeHighest["Take Highest Confidence Box"] --> CalcIoU["Calculate IoU with\nAll Remaining Boxes"]
        CalcIoU --> FindOverlaps["Find Boxes with\nIoU > nms_thres\nand Same Class"]
        FindOverlaps --> MergeCheck{"merge=True?"}
        MergeCheck -->|"Yes"| MergeBoxes["Merge Overlapping Boxes\nby Weighted Average"]
        MergeCheck -->|"No"| SkipMerge["Skip Merging"]
        MergeBoxes --> AddToResults["Add Box to Results"]
        SkipMerge --> AddToResults
        AddToResults --> RemoveOverlaps["Remove Overlapping Boxes\nfrom Candidates"]
        RemoveOverlaps --> More{"Any Boxes\nRemaining?"}
        More -->|"Yes"| TakeHighest
    end
    
    InitResults --> NMSLoop
    More -->|"No"| FinalBoxes["Return Final Detection Boxes"]
```

Sources: [mcunet/utils/det_helper.py:34-74]()

### StandardNMS vs MergeNMS

- **StandardNMS**: Simply removes overlapping boxes with IoU > threshold
- **MergeNMS**: Instead of just removing overlapping boxes, it merges them by computing a weighted average based on confidence scores, which can provide more accurate localization

The `bbox_iou` function calculates the Intersection over Union between bounding boxes, which is a critical measurement for determining overlap in the NMS process.

Sources: [mcunet/utils/det_helper.py:10-31](), [mcunet/utils/det_helper.py:139-153]()

## Integration and Usage

The Detection Helper System is typically used in the following way:

1. Initialize the YOLO output processors (one for each scale)
2. Initialize the NMS processor
3. Process raw model outputs through the YOLO processors
4. Concatenate the results
5. Apply NMS to get final detections

**Example Usage Flow**

```mermaid
flowchart LR
    subgraph ModelOutput["Model Output"]
        Scale1["Feature Map\nStride 8"]
        Scale2["Feature Map\nStride 16"]
        Scale3["Feature Map\nStride 32"]
    end
    
    subgraph YoloProcessing["YOLO Processing"]
        Yolo1["Yolo3Output\nStride 8"]
        Yolo2["Yolo3Output\nStride 16"]
        Yolo3["Yolo3Output\nStride 32"]
    end
    
    Scale1 --> Yolo1
    Scale2 --> Yolo2
    Scale3 --> Yolo3
    
    Yolo1 --> Concat["torch.cat()"]
    Yolo2 --> Concat
    Yolo3 --> Concat
    
    Concat --> NMSLayer["MergeNMS"]
    NMSLayer --> FinalDetections["ids, scores, bboxes"]
```

Sources: [eval_det.py:25-36](), [eval_det.py:63-80]()

### Configuring the Detection Helper

The detection system is highly configurable through parameter dictionaries. Key configuration options include:

**NMS Configuration Parameters:**
- `nms_valid_thres`: Minimum confidence threshold for considering detections (default: 0.01)
- `nms_thres`: IoU threshold for considering boxes as overlapping (default: 0.45)
- `nms_topk`: Maximum number of detections to consider before NMS (default: 400)
- `post_nms`: Maximum number of detections to keep after NMS (default: 100)

**YOLO Output Configuration Parameters:**
- `num_class`: Number of object classes to detect
- `anchors`: Anchor box dimensions
- `stride`: Feature map stride (8, 16, or 32)
- `alloc_size`: Allocation size for feature maps (default: [128, 128])

Sources: [eval_det.py:63-80](), [mcunet/utils/det_helper.py:246-254]()

## Example Implementation

In the person detection demo, the detection helper system is implemented as follows:

1. The helpers are built using `build_det_helper()` which creates:
   - Three `Yolo3Output` instances for different scales
   - One `MergeNMS` instance for filtering overlapping detections
   
2. The detection process:
   - Preprocesses the input image
   - Runs TFLite inference
   - Processes outputs through the YOLO output layers
   - Applies NMS to filter redundant detections
   - Draws bounding boxes on the image for visualization

This implementation demonstrates how the detection helper system is used in a complete detection pipeline, from raw model outputs to final visualized results.

Sources: [eval_det.py:25-50](), [eval_det.py:63-80](), [eval_det.py:83-100]()

---

# Page: TFLite Inference Process

# TFLite Inference Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval_det.py](eval_det.py)
- [eval_tflite.py](eval_tflite.py)

</details>



## Purpose and Scope

This document provides a technical overview of the TensorFlow Lite (TFLite) inference process in the MCUNet framework. It covers how quantized TFLite models are loaded, how input data is prepared, how inference is executed, and how results are processed. This document focuses on both image classification and object detection use cases. For information about evaluating model performance metrics, see [Evaluating TFLite Models](#3.2).

## Overview of TFLite Inference

TFLite inference in MCUNet involves converting input data to a format compatible with quantized models, executing the model using the TFLite interpreter, and processing the output tensors. The framework supports both image classification and object detection tasks, with task-specific pre- and post-processing steps.

```mermaid
flowchart LR
    Input["Input Image"] --> Preprocess["Preprocess Image"]
    Preprocess --> Interpreter["TFLite Interpreter"]
    Interpreter --> Invoke["interpreter.invoke()"]
    Invoke --> Output["Output Tensors"]
    Output --> PostProcess["Task-specific Post-processing"]
    PostProcess --> Results["Results (class labels/bounding boxes)"]
```

Sources: [eval_tflite.py:54-68](), [eval_det.py:25-48]()

## TFLite Model Initialization

Before inference can begin, the TFLite model must be loaded and prepared for execution. This involves:

1. Downloading the appropriate TFLite model
2. Creating a TFLite interpreter
3. Allocating memory for the model
4. Getting information about input and output tensors

```mermaid
sequenceDiagram
    participant App as "Application"
    participant MZ as "Model Zoo"
    participant TFI as "TFLite Interpreter"
    
    App->>MZ: "download_tflite(net_id)"
    MZ-->>App: "tflite_path"
    App->>TFI: "tf.lite.Interpreter(tflite_path)"
    App->>TFI: "allocate_tensors()"
    App->>TFI: "get_input_details()"
    TFI-->>App: "input_details"
    App->>TFI: "get_output_details()"
    TFI-->>App: "output_details"
```

Sources: [eval_tflite.py:72-78](), [eval_det.py:84-92]()

## Image Classification Inference Process

### Data Preparation

For classification tasks, images are preprocessed to match the input requirements of the quantized int8 model:

1. Images are loaded and resized to the required resolution
2. Data is converted to NumPy arrays
3. Values are scaled and normalized: `(image * 255 - 128).astype(np.int8)`

### Inference Execution

The inference process involves:

1. Setting the input tensor with the preprocessed image data
2. Invoking the interpreter to run inference
3. Getting the output tensor (classification logits)
4. Processing the output to determine the predicted class

```mermaid
flowchart TD
    subgraph "Image Classification Inference"
        A["Input Image"] --> B["Convert to numpy array"]
        B --> C["Normalize: (image*255-128).astype(np.int8)"]
        C --> D["Set Input Tensor"]
        D --> E["interpreter.invoke()"]
        E --> F["Get Output Tensor"]
        F --> G["Get argmax class"]
        G --> H["Predicted Class"]
    end
```

Sources: [eval_tflite.py:54-68]()

## Object Detection Inference Process

The detection inference process is more complex, involving additional post-processing steps:

### Data Preparation for Detection

1. Images are loaded and resized to the model's expected resolution
2. Images are normalized differently: `(image/255)*2-1`, resulting in float32 values

### Detection Inference and Post-processing

1. Input tensor is set with preprocessed image
2. Interpreter runs inference
3. Multiple output tensors are retrieved
4. YOLO-specific output processing is applied
5. Non-Maximum Suppression (NMS) filters overlapping detections
6. Bounding boxes are drawn on the original image

```mermaid
flowchart TD
    subgraph "Object Detection Inference"
        A["Input Image"] --> B["Resize to model resolution"]
        B --> C["Normalize: (image/255)*2-1"]
        C --> D["Set Input Tensor"]
        D --> E["interpreter.invoke()"]
        E --> F["Get Output Tensors"]
        F --> G["YOLO Output Processing"]
        G --> H["Non-Maximum Suppression"]
        H --> I["Draw Bounding Boxes"]
    end
```

Sources: [eval_det.py:25-48](), [eval_det.py:51-60]()

## Detection Post-processing Components

The detection models in MCUNet use YOLO-based architectures with specific post-processing components:

### Yolo3Output

This component processes the raw output tensors from different scales (strides 8, 16, and 32) to extract bounding box coordinates, objectness scores, and class probabilities.

### Non-Maximum Suppression (NMS)

MCUNet supports two types of NMS:
1. Standard NMS: Removes overlapping boxes by selecting the highest confidence detection
2. Merge NMS: Merges highly overlapping boxes for improved accuracy

```mermaid
classDiagram
    class Yolo3Output {
        +stride: int
        +num_class: int
        +anchors: list
        +process_output(feature_map)
    }
    
    class NMS {
        +nms_valid_thres: float
        +nms_thres: float
        +nms_topk: int
        +filter_detections(detections)
    }
    
    class MergeNMS {
        +merge_overlapping_boxes(detections)
    }
    
    NMS <|-- MergeNMS
```

Sources: [eval_det.py:63-80]()

## Parallel Processing for Efficient Evaluation

For evaluating models on large datasets, MCUNet implements a parallel processing approach:

1. The validation dataset is cached in memory for faster access
2. A pool of worker processes is created
3. Each worker independently processes a batch of images
4. Results are collected and aggregated

This approach significantly reduces evaluation time (from ~20 minutes to ~2 minutes according to code comments).

```mermaid
flowchart LR
    subgraph "Parallel Evaluation"
        Cache["Cache Dataset in Memory"] --> Pool["Create Worker Pool"]
        Pool --> W1["Worker 1"]
        Pool --> W2["Worker 2"]
        Pool --> WN["Worker N..."]
        W1 --> Results["Aggregate Results"]
        W2 --> Results
        WN --> Results
    end
```

Sources: [eval_tflite.py:83-110]()

## TFLite Inference Data Flow

The complete data flow from input to output for TFLite inference can be represented as:

```mermaid
flowchart TD
    subgraph "Input Processing"
        LoadImage["Load Image"] --> Resize["Resize to Resolution"]
        Resize --> Convert["Convert to NumPy Array"]
        Convert --> Normalize["Task-specific Normalization"]
    end
    
    subgraph "TFLite Inference"
        Normalize --> SetInput["Set Input Tensor"]
        SetInput --> Invoke["interpreter.invoke()"]
        Invoke --> GetOutput["Get Output Tensor(s)"]
    end
    
    subgraph "Output Processing"
        GetOutput --> TaskSpecific["Task-specific Processing"]
        TaskSpecific --> ClassificationOutput["Classification: argmax"]
        TaskSpecific --> DetectionOutput["Detection: YOLO + NMS"]
    end
```

Sources: [eval_tflite.py:54-68](), [eval_det.py:25-48]()

## Key Differences: Classification vs. Detection

| Aspect | Classification | Detection |
|--------|---------------|-----------|
| Input Normalization | `(image * 255 - 128).astype(np.int8)` | `(image/255)*2-1` (float32) |
| Output Tensors | Single tensor (class logits) | Multiple tensors (features at different scales) |
| Post-processing | ArgMax to get predicted class | YOLO output processing + NMS |
| Result Visualization | Accuracy metrics | Bounding boxes on image |

Sources: [eval_tflite.py:60](), [eval_det.py:59]()

## TFLite Interpreter Interface

The TFLite interpreter provides a simple API for executing models:

1. `interpreter = tf.lite.Interpreter(model_path)`: Creates a new interpreter
2. `interpreter.allocate_tensors()`: Allocates memory for the model's tensors
3. `interpreter.get_input_details()`: Returns details about input tensors
4. `interpreter.get_output_details()`: Returns details about output tensors
5. `interpreter.set_tensor(tensor_index, value)`: Sets the value of an input tensor
6. `interpreter.invoke()`: Runs inference
7. `interpreter.get_tensor(tensor_index)`: Gets the value of an output tensor

Sources: [eval_tflite.py:72-77](), [eval_det.py:84-92]()

## Conclusion

The TFLite inference process in MCUNet is designed to efficiently execute quantized models on resource-constrained devices. The framework provides utilities for both classification and detection tasks, with appropriate pre-processing and post-processing steps for each task type. The implementation supports parallel processing for faster evaluation on large datasets.