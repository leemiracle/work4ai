# Page: InsightFace Overview

# InsightFace Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [detection/scrfd/README.md](detection/scrfd/README.md)
- [web-demos/README.md](web-demos/README.md)
- [web-demos/swapping_discord/README.md](web-demos/swapping_discord/README.md)

</details>



InsightFace is an open-source 2D and 3D deep face analysis toolbox that implements state-of-the-art algorithms for face recognition, face detection, and face alignment. The project is primarily maintained by Jia Guo and Jiankang Deng, with the core mission of providing efficient implementations optimized for both training and deployment across multiple deep learning frameworks.

## Purpose and Scope

InsightFace serves as a comprehensive toolkit for face analysis research and applications, implementing algorithms optimized for both training and deployment. The toolkit supports PyTorch, MXNet, PaddlePaddle, and OneFlow frameworks, designed to serve research and practical applications with focus on accuracy, efficiency, and scalability.

The project includes training data, network settings, loss designs, pretrained models, and evaluation pipelines for deep face analysis. The master branch works with PyTorch 1.6+ and/or MXNet 1.6-1.8, with Python 3.x support.

Sources: [README.md:76-84](), [README.md:8-10](), [README.md:82-84]()

## System Architecture Overview

InsightFace Core Algorithm Architecture

```mermaid
graph TB
    subgraph "Face Analysis Pipeline"
        INPUT[Input Image/Video] --> DETECT[Face Detection]
        DETECT --> ALIGN[Face Alignment]
        ALIGN --> EXTRACT[Feature Extraction]
        EXTRACT --> APPS[Applications]
    end
    
    subgraph "Detection Methods"
        DETECT --> RETINAFACE[RetinaFace]
        DETECT --> SCRFD[SCRFD<br/>detection/scrfd]
        DETECT --> BLAZEFACE[BlazeFace<br/>detection/blazeface_paddle]
    end
    
    subgraph "Recognition Methods"
        EXTRACT --> ARCFACE[ArcFace<br/>recognition/arcface_torch]
        EXTRACT --> PARTIALFC[PartialFC<br/>recognition/partial_fc]
        EXTRACT --> VPL[VPL<br/>recognition/vpl]
        EXTRACT --> SUBCENTER[SubCenter ArcFace<br/>recognition/subcenter_arcface]
    end
    
    subgraph "Alignment Methods"
        ALIGN --> SDUNETS[SDUNets<br/>alignment/heatmap]
        ALIGN --> SIMPLEREG[SimpleRegression<br/>alignment/coordinate_reg]
    end
    
    subgraph "Applications"
        APPS --> VERIFICATION[Face Verification]
        APPS --> IDENTIFICATION[Face Identification]
        APPS --> SWAPPING[Face Swapping<br/>web-demos/swapping_discord]
        APPS --> LIVENESS[Liveness Detection]
    end
```

InsightFace Framework Implementation Architecture

```mermaid
graph TB
    subgraph "Core Algorithm Implementations"
        
        subgraph "PyTorch Ecosystem"
            TORCH_ARCFACE[ArcFace PyTorch<br/>recognition/arcface_torch]
            TORCH_PARTIAL[PartialFC PyTorch<br/>recognition/partial_fc]
            TORCH_SCRFD[SCRFD PyTorch<br/>detection/scrfd]
        end
        
        subgraph "MXNet Ecosystem"
            MXNET_ARCFACE[ArcFace MXNet<br/>recognition/arcface_mxnet]
            MXNET_PARTIAL[PartialFC MXNet<br/>recognition/partial_fc]
            MXNET_RETINA[RetinaFace MXNet<br/>detection/retinaface]
        end
        
        subgraph "PaddlePaddle Ecosystem"
            PADDLE_ARCFACE[ArcFace Paddle<br/>recognition/arcface_paddle]
            PADDLE_BLAZE[BlazeFace Paddle<br/>detection/blazeface_paddle]
        end
        
        subgraph "OneFlow Ecosystem"
            ONEFLOW_ARCFACE[ArcFace OneFlow<br/>recognition/arcface_oneflow]
        end
        
        subgraph "User Interfaces"
            PYTHON_PKG[Python Package<br/>python-package/insightface]
            CPP_SDK[C++ SDK<br/>cpp-package/inspireface]
            WEB_DEMOS[Web Demos<br/>web-demos/]
        end
    end
```

Sources: [README.md:76-84](), [README.md:109-127](), [README.md:160-178](), [README.md:182-199]()

## Key Features and Capabilities

InsightFace provides comprehensive 2D and 3D face analysis capabilities through four core components:

### Face Recognition Methods

The face recognition module implements various algorithms for facial recognition with different trade-offs between accuracy and efficiency:

| Method | Key Features | Publication | Framework Support |
|--------|--------------|-------------|------------------|
| ArcFace | Additive angular margin loss for deep face recognition | CVPR 2019 | PyTorch, MXNet, PaddlePaddle, OneFlow |
| Partial FC | Efficient training with large identity numbers, distributed training | CVPR 2022 | PyTorch, MXNet |
| SubCenter ArcFace | Boosting face recognition by large-scale noisy web faces | ECCV 2020 | PyTorch, MXNet |
| VPL | Visual-aware prior learning | CVPR 2021 | PyTorch |

The recognition methods support commonly used network backbones including IResNet, MobilefaceNet, MobileNet, InceptionResNet_v2, and DenseNet.

Sources: [README.md:109-127](), [README.md:126-127]()

### Face Detection Methods

InsightFace includes advanced face detection algorithms:

| Method | Key Features | Performance | Code Path |
|--------|--------------|-------------|-----------|
| RetinaFace | Single-shot multi-level face localisation in the wild | CVPR 2020 | `detection/retinaface` |
| SCRFD | Sample and computation redistribution for efficient face detection | 500M-34G FLOPs variants | `detection/scrfd` |
| BlazeFace | Lightweight face detection for mobile deployment | PaddlePaddle | `detection/blazeface_paddle` |

SCRFD offers multiple variants (SCRFD_500M, SCRFD_1G, SCRFD_2.5G, SCRFD_10G, SCRFD_34G) with different FLOPs to accommodate deployment scenarios from mobile devices to servers.

Sources: [README.md:160-178](), [detection/scrfd/README.md:1-14](), [detection/scrfd/README.md:119-134]()

### Face Alignment Methods

Face alignment provides methods for facial landmark detection:

| Method | Approach | Publication | Code Path |
|--------|----------|-------------|-----------|
| SDUNets | Heatmap-based method with dual transformers | BMVC 2018 | `alignment/heatmap` |
| SimpleRegression | Lightweight coordinate regression | - | `alignment/coordinate_reg` |

Sources: [README.md:182-199]()

### Framework Support

InsightFace supports multiple deep learning frameworks:

- **PyTorch**: Primary implementation with distributed training support
- **MXNet**: Legacy support with memory optimization modules
- **PaddlePaddle**: Static/dynamic training with mobile deployment focus
- **OneFlow**: High-performance implementation

Sources: [README.md:82-84](), [README.md:117-124]()

## Applications and Services

InsightFace supports various applications built on top of its core algorithms:

### Python Package

The `insightface` Python package provides an easy-to-use interface for face analysis tasks:

```mermaid
graph TD
    subgraph "insightface Python Package"
        APP[app.FaceAnalysis] --> GET[get method]
        APP --> PREPARE[prepare method]
        APP --> DRAW[draw_on method]
        
        MODEL_ZOO[model_zoo] --> ROUTER[ModelRouter]
        MODEL_ZOO --> ARCFACE_ONNX[ArcFaceONNX]
        MODEL_ZOO --> SCRFD_ONNX[SCRFD]
        MODEL_ZOO --> LANDMARK[Landmark]
        MODEL_ZOO --> INSWAPPER[INSwapper]
        
        UTILS[utils] --> STORAGE[storage]
        UTILS --> DOWNLOAD[download]
        UTILS --> FACE_ALIGN[face_align]
        
        ROUTER --> ONNX_MANAGEMENT[ONNX Model Management]
    end
    
    subgraph "Model Zoo Components"
        BUFFALO_L[buffalo_l]
        ANTELOPEV2[antelopev2]
        INSWAPPER_128[inswapper_128]
    end
    
    MODEL_ZOO --> BUFFALO_L
    MODEL_ZOO --> ANTELOPEV2
    MODEL_ZOO --> INSWAPPER_128
```

The package automatically downloads models from GitHub releases and provides a unified interface for face detection, recognition, and attribute estimation.

Sources: [README.md:86-90]()

### Face Swapping (Picsi.Ai)

InsightFace includes advanced face-swapping capabilities integrated into a Discord bot service:

- **Advanced Models**: `inswapper_cyn` and `inswapper_dax` models outperform commercial alternatives
- **Discord Integration**: Available through Discord bot with slash commands (`/saveid`, `/setid`, `/swapid`)
- **Midjourney Support**: Supports editing on Midjourney-generated images
- **Advanced Features**: Oldifying faces (`--oldify`), high-fidelity mode (`-f`), sharpening (`-s`)
- **Multi-face Support**: Supports multiple face replacement and ID mixing with `+` operator

The service provides commands like `/saveid name upload-ID-image` to register identity photos and `/swapid name(s) upload-image` to perform face swapping.

Sources: [web-demos/swapping_discord/README.md:1-22](), [web-demos/swapping_discord/README.md:122-151](), [web-demos/swapping_discord/README.md:68-71]()

### C++ SDK (InspireFace)

The `InspireFace` C++ SDK provides cross-platform face recognition capabilities:

- Cross-platform support for multiple operating systems
- Various backend support for different deployment scenarios
- Session-based API for efficient face recognition inference

Sources: [README.md:26-27](), [README.md:40-41]()

### Web Demos

InsightFace provides web-based demonstrations:

- **Face Localization Demo**: `demo.insightface.ai:7007`
- **Face Recognition Demo**: `demo.insightface.ai:7008`
- **Face Swapping Demo**: Moved to Discord bot implementation

Sources: [web-demos/README.md:14-16](), [README.md:56-57]()

## Deployment and Model Management

InsightFace provides a complete pipeline from training to deployment across multiple frameworks and inference engines:

Training to Deployment Pipeline

```mermaid
graph TB
    subgraph "Training Stage"
        DATASETS[Training Datasets<br/>MS1M, VGG2, CASIA-Webface] --> TRAINING[Model Training]
        TRAINING --> CHECKPOINT[Model Checkpoint]
    end
    
    subgraph "Training Frameworks"
        PYTORCH[PyTorch<br/>recognition/arcface_torch]
        MXNET[MXNet<br/>recognition/arcface_mxnet]
        PADDLE[PaddlePaddle<br/>recognition/arcface_paddle]
        ONEFLOW[OneFlow<br/>recognition/arcface_oneflow]
    end
    
    subgraph "Model Conversion"
        CHECKPOINT --> ONNX_CONV[ONNX Conversion<br/>tools/scrfd2onnx.py]
        ONNX_CONV --> ONNX_MODEL[ONNX Model]
    end
    
    subgraph "Deployment Targets"
        ONNX_MODEL --> PYTHON_PKG[Python Package<br/>insightface.app.FaceAnalysis]
        ONNX_MODEL --> CPP_SDK[C++ SDK<br/>InspireFace]
        ONNX_MODEL --> WEB_SERVICES[Web Services<br/>demo.insightface.ai]
        ONNX_MODEL --> MOBILE[Mobile Apps<br/>iOS/Android]
    end
    
    subgraph "Inference Engines"
        ONNX_RUNTIME[ONNX Runtime]
        TENSORRT[TensorRT]
        NCNN[NCNN]
        MNN[MNN]
        TNN[TNN]
    end
    
    TRAINING --> PYTORCH
    TRAINING --> MXNET
    TRAINING --> PADDLE
    TRAINING --> ONEFLOW
    
    PYTHON_PKG --> ONNX_RUNTIME
    CPP_SDK --> TENSORRT
    MOBILE --> NCNN
    MOBILE --> MNN
    MOBILE --> TNN
```

The deployment pipeline includes automatic model download from GitHub releases and model router functionality for automatic model type detection.

Sources: [README.md:142-159](), [detection/scrfd/README.md:135-147](), [detection/scrfd/README.md:174-184]()

## License and Usage Guidelines

InsightFace code is released under the MIT License with no limitations for both academic and commercial usage. However, the training data containing annotations (and models trained with these data) are available for non-commercial research purposes only.

Sources: [README.md:12-18]()

## Conclusion

InsightFace provides a comprehensive toolkit for face analysis research and applications, with a modular design that allows for flexible usage of its components. The repository is actively maintained and continues to add new features and improvements, as shown in the changelog and top news sections.

For detailed documentation on specific components, please refer to the respective wiki pages:
- For Face Recognition Methods, see [Face Recognition Methods](#2)
- For Framework Implementations, see [Framework Implementations](#3)
- For Python Package details, see [Python Package](#4)
- For Applications, see [Applications](#5)

---

# Page: Key Features and Capabilities

# Key Features and Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [detection/scrfd/README.md](detection/scrfd/README.md)
- [recognition/README.md](recognition/README.md)
- [web-demos/README.md](web-demos/README.md)
- [web-demos/swapping_discord/README.md](web-demos/swapping_discord/README.md)

</details>



This document details the key features and capabilities of InsightFace, a comprehensive 2D and 3D face analysis toolbox. InsightFace implements state-of-the-art algorithms for face recognition, detection, alignment, and manipulation with modular design for research and production deployment. For detailed system architecture information, see [System Architecture](#1.2).

## Core Capabilities

InsightFace provides four primary capabilities implemented across multiple framework backends:

### InsightFace Core Components and Code Structure

```mermaid
graph TD
    A["InsightFace Toolkit"] --> B["recognition/"]
    A --> C["detection/"]
    A --> D["alignment/"]
    A --> E["python-package/"]
    A --> F["cpp-package/inspireface/"]
    
    B --> B1["arcface_torch/"]
    B --> B2["arcface_mxnet/"]
    B --> B3["partial_fc/"]
    B --> B4["subcenter_arcface/"]
    B --> B5["vpl/"]
    
    C --> C1["scrfd/"]
    C --> C2["retinaface/"]
    C --> C3["blazeface_paddle/"]
    
    D --> D1["heatmap/"]
    D --> D2["coordinate_reg/"]
    
    E --> E1["insightface.app.FaceAnalysis"]
    E --> E2["insightface.model_zoo"]
    
    F --> F1["InspireFace Session API"]
```

Sources: [README.md:76-86](), [README.md:117-124](), [README.md:172-174](), [README.md:193-194]()

### Face Recognition

InsightFace implements multiple state-of-the-art face recognition algorithms with implementations across PyTorch, MXNet, PaddlePaddle, and OneFlow frameworks. The recognition system achieved 1st place on [NIST-FRVT 1:1 VISA track](https://pages.nist.gov/frvt/plots/11/visa.html) using Partial FC.

### Face Recognition Implementation Matrix

```mermaid
graph LR
    A["Face Recognition Methods"] --> B["recognition/arcface_torch/"]
    A --> C["recognition/arcface_mxnet/"]
    A --> D["recognition/partial_fc/"]
    A --> E["recognition/subcenter_arcface/"]
    A --> F["recognition/vpl/"]
    A --> G["recognition/arcface_paddle/"]
    A --> H["recognition/arcface_oneflow/"]
    
    B --> B1["ArcFace PyTorch implementation"]
    B --> B2["PartialFC PyTorch integration"]
    
    C --> C1["ArcFace MXNet implementation"]
    C --> C2["Legacy MXNet support"]
    
    D --> D1["PartialFC MXNet implementation"]
    D --> D2["Memory-efficient large-scale training"]
    
    E --> E1["SubCenter ArcFace implementation"]
    E --> E2["Noisy data handling"]
    
    F --> F1["Virtual Prototype Learning"]
    F --> F2["CVPR 2021 method"]
    
    G --> G1["PaddlePaddle implementation"]
    G --> G2["Static/Dynamic training modes"]
    
    H --> H1["OneFlow implementation"]
    H --> H2["High-performance training"]
```

Key face recognition methods with code locations:

| Method | Code Path | Framework Support | Key Features |
|--------|-----------|------------------|--------------|
| ArcFace | `recognition/arcface_torch/`, `recognition/arcface_mxnet/` | PyTorch, MXNet, PaddlePaddle, OneFlow | Additive Angular Margin Loss, CVPR 2019 |
| Partial FC | `recognition/partial_fc/`, `recognition/arcface_torch/` | PyTorch, MXNet | Memory-efficient training, CVPR 2022 |
| SubCenter ArcFace | `recognition/subcenter_arcface/` | PyTorch, MXNet | Noisy web data handling, ECCV 2020 |
| VPL | `recognition/vpl/` | PyTorch | Virtual Prototype Learning, CVPR 2021 |
| IDMMD | `recognition/idmmd/` | PyTorch | Identity-aware MMD, NeurIPS 2022 |

Sources: [README.md:109-127](), [recognition/README.md:31-41](), [README.md:31-32]()

### Face Detection

InsightFace provides efficient face detection models with performance ranging from 0.5 GFLOPs to 34 GFLOPs, optimized for various deployment scenarios from mobile devices to high-accuracy server applications.

### Face Detection Implementation Architecture

```mermaid
graph TD
    A["Face Detection Implementations"] --> B["detection/retinaface/"]
    A --> C["detection/scrfd/"]
    A --> D["detection/blazeface_paddle/"]
    
    B --> B1["RetinaFace CVPR 2020"]
    B --> B2["Single-shot multi-level detection"]
    B --> B3["MXNet implementation"]
    
    C --> C1["SCRFD ICLR 2022"]
    C --> C2["Sample & Computation Redistribution"]
    C --> C3["configs/scrfd/scrfd_*.py"]
    C --> C4["tools/scrfd2onnx.py"]
    
    D --> D1["BlazeFace PaddlePaddle"]
    D --> D2["Lightweight mobile detection"]
    
    subgraph "SCRFD Model Variants"
        S1["scrfd_500m.py"]
        S2["scrfd_1g.py"]
        S3["scrfd_2.5g.py"]
        S4["scrfd_10g.py"]
        S5["scrfd_34g.py"]
    end
    
    C3 --> S1
    C3 --> S2
    C3 --> S3
    C3 --> S4
    C3 --> S5
```

SCRFD model performance characteristics:

| Model | Config Path | Precision (Easy/Medium/Hard) | FLOPs | Parameters | Inference Time |
|-------|------------|------------------------------|-------|------------|----------------|
| SCRFD_500M | `configs/scrfd/scrfd_500m.py` | 90.57/88.12/68.51 | 500M | 0.57M | 3.6ms |
| SCRFD_2.5G | `configs/scrfd/scrfd_2.5g.py` | 93.78/92.16/77.87 | 2.5G | 0.67M | 4.2ms |
| SCRFD_10G | `configs/scrfd/scrfd_10g.py` | 95.16/93.87/83.05 | 10G | 3.86M | 4.9ms |
| SCRFD_34G | `configs/scrfd/scrfd_34g.py` | 96.06/94.92/85.29 | 34G | 9.80M | 11.7ms |

Sources: [README.md:160-178](), [detection/scrfd/README.md:1-39](), [detection/scrfd/README.md:119-133]()

### Face Alignment

InsightFace provides facial landmark localization and alignment through two complementary approaches implemented in separate modules:

### Face Alignment Implementation Structure

```mermaid
graph TD
    A["Face Alignment Methods"] --> B["alignment/heatmap/"]
    A --> C["alignment/coordinate_reg/"]
    
    B --> B1["SDUNets (BMVC 2018)"]
    B --> B2["Stacked Dense U-Nets"]
    B --> B3["Heatmap-based prediction"]
    B --> B4["Dual transformer architecture"]
    
    C --> C1["SimpleRegression"]
    C --> C2["Direct coordinate regression"]
    C --> C3["Lightweight models"]
    C --> C4["Fast inference pipeline"]
    
    subgraph "SDUNets Components"
        H1["Dense U-Net stacks"]
        H2["Dual transformers"]
        H3["Multi-scale features"]
    end
    
    subgraph "SimpleRegression Components"
        R1["Coordinate regression head"]
        R2["Lightweight backbone"]
        R3["Direct landmark output"]
    end
    
    B1 --> H1
    B1 --> H2
    B1 --> H3
    
    C1 --> R1
    C1 --> R2
    C1 --> R3
```

Face alignment implementation details:

| Method | Code Path | Type | Publication | Key Features |
|--------|-----------|------|-------------|--------------|
| SDUNets | `alignment/heatmap/` | Heatmap-based | BMVC 2018 | Stacked Dense U-Nets with dual transformers |
| SimpleRegression | `alignment/coordinate_reg/` | Coordinate Regression | - | Lightweight, direct coordinate prediction |

Sources: [README.md:182-200](), [README.md:256-261]()

## Advanced Applications

Beyond the core capabilities, InsightFace provides several advanced applications that leverage the core technologies:

### Face Swapping via Picsi.AI Discord Bot

InsightFace implements state-of-the-art face swapping through the Picsi.AI Discord bot service, accessible via the `web-demos/swapping_discord/` module:

### Face Swapping Discord Bot Architecture

```mermaid
graph TD
    A["Picsi.AI Discord Bot"] --> B["/saveid command"]
    A --> C["/setid command"]
    A --> D["/swapid command"]
    A --> E["INSwapper context menu"]
    
    B --> B1["Identity registration"]
    B --> B2["Feature extraction"]
    B --> B3["Up to 20 saved identities"]
    
    C --> C1["Default identity setting"]
    C --> C2["Preference options"]
    C --> C3["--greedy/--nogreedy modes"]
    
    D --> D1["Face replacement execution"]
    D --> D2["Multi-face support"]
    D --> D3["Enhancement options"]
    
    E --> E1["Context menu interface"]
    E --> E2["Right-click face swapping"]
    
    subgraph "INSwapper Models"
        M1["inswapper_cyn"]
        M2["inswapper_dax"]
        M3["inswapper_128 (legacy)"]
    end
    
    subgraph "Enhancement Features"
        F1["-f HiFidelity mode"]
        F2["-s Sharpening"]
        F3["-o Oldifying effect"]
    end
    
    D3 --> F1
    D3 --> F2
    D3 --> F3
```

Discord bot command structure:

| Command | Function | Parameters | Example Usage |
|---------|----------|------------|---------------|
| `/saveid` | Register identity | `name`, `upload-image` | `/saveid john <image>` |
| `/setid` | Set default identity | `name/preferences` | `/setid john,jane` |
| `/swapid` | Perform face swap | `name(s)`, `upload-image` | `/swapid john <image>` |
| `/listid` | List saved identities | None | `/listid` |
| `/delid` | Delete identity | `name` | `/delid john` |

Enhancement modes can be combined: `/swapid john -f -s -o 300`

Sources: [web-demos/swapping_discord/README.md:1-12](), [web-demos/swapping_discord/README.md:122-151](), [web-demos/swapping_discord/README.md:17-25]()

### 3D Face Analysis and Reconstruction

InsightFace provides advanced 3D face analysis capabilities through specialized reconstruction modules:

#### 3D Face Reconstruction Methods

| Method | Code Path | Publication | Key Features |
|--------|-----------|-------------|--------------|
| OSTeC | `reconstruction/ostec/` | CVPR 2021 | One-Shot Texture Completion for 3D faces |
| JMLR | `reconstruction/jmlr/` | ECCV 2022 | Perspective Projection Based Monocular 3D Face Reconstruction |
| Gaze Estimation | `reconstruction/gaze/` | - | Weak-supervision from synthetic views |

The 3D reconstruction pipeline achieved 1st place in the [ECCV-2022 WCPA Workshop](https://sites.google.com/view/wcpa2022) Perspective Projection Based Monocular 3D Face Reconstruction Challenge.

#### Web Demos and Services

InsightFace provides public web demonstrations accessible through the `web-demos/` module:

| Demo Type | URL | Code Path | Features |
|-----------|-----|-----------|----------|
| Face Localization | `http://demo.insightface.ai:7007/` | `web-demos/` | Real-time face detection |
| Face Recognition | `http://demo.insightface.ai:7008/` | `web-demos/` | Identity verification |
| Face Swapping | Discord Bot | `web-demos/swapping_discord/` | Picsi.AI service |

Sources: [README.md:22-30](), [README.md:44-46](), [README.md:58-60](), [web-demos/README.md:14-16]()

## Framework and Deployment Options

InsightFace supports multiple frameworks and deployment targets with specific implementations and optimization paths:

### Multi-Framework Implementation Matrix

```mermaid
graph TD
    A["InsightFace Framework Support"] --> B["python-package/"]
    A --> C["recognition/arcface_torch/"]
    A --> D["recognition/arcface_mxnet/"]
    A --> E["recognition/arcface_paddle/"]
    A --> F["recognition/arcface_oneflow/"]
    A --> G["cpp-package/inspireface/"]
    
    B --> B1["insightface.app.FaceAnalysis"]
    B --> B2["insightface.model_zoo"]
    B --> B3["Auto model downloading"]
    
    C --> C1["PyTorch implementations"]
    C --> C2["Distributed training"]
    C --> C3["configs/ system"]
    
    D --> D1["MXNet implementations"]
    D --> D2["Legacy model support"]
    D --> D3["Memory module"]
    
    E --> E1["PaddlePaddle implementations"]
    E --> E2["Static/Dynamic modes"]
    E --> E3["Mobile optimization"]
    
    F --> F1["OneFlow implementations"]
    F --> F2["High-performance training"]
    
    G --> G1["C++ Session API"]
    G --> G2["Cross-platform support"]
    G --> G3["Multiple backends"]
    
    subgraph "Deployment Formats"
        T1["ONNX models"]
        T2["TensorRT optimization"]
        T3["NCNN mobile"]
        T4["MNN inference"]
    end
    
    B --> T1
    C --> T1
    T1 --> T2
    T1 --> T3
    T1 --> T4
```

### Python Package Core Components

The `python-package/` module provides the primary interface through:

| Component | Class/Module | Function |
|-----------|--------------|----------|
| Face Analysis | `insightface.app.FaceAnalysis` | Complete face analysis pipeline |
| Model Zoo | `insightface.model_zoo` | Pre-trained model management |
| Detection | `insightface.detection` | Face detection interfaces |
| Recognition | `insightface.recognition` | Face recognition interfaces |

Example usage: Single line face swapping available in Python package ver 0.7+

### C++ SDK (InspireFace)

The `cpp-package/inspireface/` module provides cross-platform C++ face recognition SDK:

- **Cross-platform support**: Multiple operating systems
- **Backend flexibility**: Various inference engines
- **Session-based API**: Efficient resource management
- **Production-ready**: Optimized for deployment

Sources: [README.md:77-82](), [README.md:18-19](), [README.md:25-26](), [README.md:52-52]()

### Model Zoo and Pre-trained Models

InsightFace provides extensive pre-trained models through the `insightface.model_zoo` system with automatic downloading:

#### Model Categories and Access

```mermaid
graph LR
    A["Model Zoo System"] --> B["Face Recognition Models"]
    A --> C["Face Detection Models"]
    A --> D["Face Alignment Models"]
    A --> E["Face Swapping Models"]
    
    B --> B1["buffalo_l"]
    B --> B2["antelopev2"]
    B --> B3["glint360k models"]
    
    C --> C1["SCRFD variants"]
    C --> C2["RetinaFace models"]
    C --> C3["BlazeFace models"]
    
    D --> D1["2d106det"]
    D --> D2["landmark models"]
    
    E --> E1["inswapper_128"]
    E --> E2["inswapper_cyn"]
    E --> E3["inswapper_dax"]
    
    subgraph "Auto Download System"
        AD1["GitHub Releases"]
        AD2["Model routing"]
        AD3["Cache management"]
    end
    
    B1 --> AD1
    C1 --> AD2
    D1 --> AD3
```

The model zoo supports automatic model downloading and caching, with models distributed via GitHub releases following the non-commercial research license policy.

### Third-party Implementations

InsightFace has extensive third-party implementations across multiple frameworks:

| Framework | Implementation | Repository |
|-----------|---------------|------------|
| TensorFlow | InsightFace_TF | Multiple variants available |
| PyTorch | InsightFace_Pytorch | Community implementations |
| TensorRT | InsightFace-REST | Production deployment |
| ONNX Runtime | ArcFace-ONNXRuntime | Cross-platform inference |
| Mobile | NCNN, MNN, TNN | Mobile deployment options |

Sources: [README.md:25-26](), [README.md:140-158](), [README.md:18-19]()

## Technical Performance and Benchmarks

InsightFace has achieved top performance across multiple benchmarks and challenge platforms:

### Competition Results

| Challenge | Rank | Method | Code Path |
|-----------|------|--------|-----------|
| NIST FRVT 1:1 VISA Track | 1st | Partial FC | `recognition/partial_fc/` |
| ICCV21 Masked Face Recognition | Leading | Multiple methods | `challenges/iccv21-mfr/` |
| ECCV-2022 3D Face Reconstruction | 1st | JMLR method | `reconstruction/jmlr/` |
| CVPR23 Face Anti-Spoofing | Ongoing | FAS methods | `challenges/cvpr23-fas-wild/` |

### SCRFD Detection Performance Matrix

Performance evaluation on WIDERFace dataset with VGA resolution:

| Model Config | Easy | Medium | Hard | FLOPs | Parameters | Inference (ms) | Download |
|-------------|------|--------|------|-------|------------|----------------|----------|
| `scrfd_500m.py` | 90.57 | 88.12 | 68.51 | 500M | 0.57M | 3.6 | Available |
| `scrfd_1g.py` | 92.38 | 90.57 | 74.80 | 1G | 0.64M | 4.1 | Available |
| `scrfd_2.5g.py` | 93.78 | 92.16 | 77.87 | 2.5G | 0.67M | 4.2 | Available |
| `scrfd_10g.py` | 95.16 | 93.87 | 83.05 | 10G | 3.86M | 4.9 | Available |
| `scrfd_34g.py` | 96.06 | 94.92 | 85.29 | 34G | 9.80M | 11.7 | Available |

Keypoint detection variants (`*_kps.py`) are also available with 5-point facial landmark prediction.

### Evaluation and Testing Infrastructure

```mermaid
graph TD
    A["Evaluation System"] --> B["recognition/_evaluation_/"]
    A --> C["challenges/"]
    A --> D["tools/test_widerface.py"]
    
    B --> B1["IJB evaluation"]
    B --> B2["MegaFace evaluation"]
    B --> B3["Standard protocols"]
    
    C --> C1["challenges/iccv21-mfr/"]
    C --> C2["challenges/cvpr23-fas-wild/"]
    C --> C3["challenges/mfr/"]
    
    D --> D1["SCRFD evaluation"]
    D --> D2["WIDERFace benchmarks"]
    D --> D3["Pure Python evaluation"]
    
    subgraph "Challenge Platforms"
        P1["Codalab integration"]
        P2["Leaderboard systems"]
        P3["Automated evaluation"]
    end
    
    C1 --> P1
    C2 --> P2
    C3 --> P3
```

Sources: [README.md:30-32](), [detection/scrfd/README.md:9-39](), [detection/scrfd/README.md:119-133](), [README.md:66-72]()

## Training and Dataset Infrastructure

InsightFace provides comprehensive training infrastructure and dataset management across multiple frameworks:

### Training Pipeline Architecture

```mermaid
graph LR
    A["Training Data"] --> B["Dataset Processing"]
    B --> C["Framework Training"]
    C --> D["Model Export"]
    D --> E["Deployment"]
    
    A --> A1["recognition/_datasets_/"]
    A --> A2["MS1M, VGG2, CASIA-WebFace"]
    A --> A3["Glint360K, WebFace42M"]
    
    B --> B1["MXNet binary format"]
    B --> B2["Data preprocessing"]
    B --> B3["Augmentation pipelines"]
    
    C --> C1["recognition/arcface_torch/"]
    C --> C2["recognition/arcface_mxnet/"]
    C --> C3["recognition/partial_fc/"]
    C --> C4["Distributed training"]
    
    D --> D1["ONNX export"]
    D --> D2["Model optimization"]
    D --> D3["tools/scrfd2onnx.py"]
    
    E --> E1["python-package/"]
    E --> E2["cpp-package/inspireface/"]
    E --> E3["Web services"]
    
    subgraph "Training Configurations"
        T1["configs/ system"]
        T2["Base configs"]
        T3["Specific configs"]
    end
    
    C1 --> T1
    C2 --> T2
    T1 --> T3
```

### Dataset Management

InsightFace supports multiple large-scale face datasets through the `recognition/_datasets_/` system:

| Dataset | Identities | Images | Format | Usage |
|---------|------------|--------|---------|-------|
| MS1M | ~1M | ~5M | MXNet binary | Training, evaluation |
| Glint360K | ~360K | ~17M | MXNet binary | Large-scale training |
| WebFace42M | ~2M | ~42M | MXNet binary | Mega-scale training |
| VGG2 | ~9K | ~3M | MXNet binary | Training, evaluation |
| CASIA-WebFace | ~10K | ~500K | MXNet binary | Training, evaluation |

The dataset system includes automatic preprocessing, augmentation pipelines, and conversion utilities for different frameworks.

Sources: [README.md:109-127](), [README.md:129-135]()

## Summary

InsightFace provides a comprehensive set of tools and technologies for face analysis with the following key advantages:

1. **State-of-the-art performance**: Achieves top results on various benchmarks
2. **Scalability**: Supports training on large-scale datasets with millions of identities
3. **Deployment flexibility**: Multiple framework implementations and optimization options
4. **End-to-end solutions**: From research to production-ready applications
5. **Open-source ecosystem**: Active development and community support

The toolbox continues to evolve with regular updates and new features, maintaining its position at the forefront of face analysis technology.

Sources: [README.md:76-86](), [README.md:202-275]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [detection/scrfd/README.md](detection/scrfd/README.md)
- [recognition/README.md](recognition/README.md)
- [web-demos/README.md](web-demos/README.md)
- [web-demos/swapping_discord/README.md](web-demos/swapping_discord/README.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the InsightFace system architecture, detailing the relationships between components, module organization, and data flow. It explains how different components like face detection, recognition, and alignment interact within the system. For specific implementation details of face recognition methods like ArcFace, see [Face Recognition Methods](#2), and for Python package usage information, see [Python Package](#4).

## High-Level System Architecture

InsightFace is organized as a modular system with several key components that can be used independently or together to form complete face analysis pipelines.

### InsightFace Repository Structure

```mermaid
graph TD
    ROOT["insightface/"] --> RECOG["recognition/"]
    ROOT --> DETECT["detection/"]
    ROOT --> ALIGN["alignment/"]
    ROOT --> APPS["Applications"]
    ROOT --> PYTHON["python-package/"]
    ROOT --> CPP["cpp-package/inspireface/"]
    ROOT --> WEB["web-demos/"]
    
    RECOG --> RECOG1["arcface_torch/"]
    RECOG --> RECOG2["arcface_mxnet/"]
    RECOG --> RECOG3["arcface_paddle/"]
    RECOG --> RECOG4["arcface_oneflow/"]
    RECOG --> RECOG5["partial_fc/"]
    RECOG --> RECOG6["subcenter_arcface/"]
    RECOG --> RECOG7["vpl/"]
    
    DETECT --> DETECT1["retinaface/"]
    DETECT --> DETECT2["scrfd/"]
    DETECT --> DETECT3["blazeface_paddle/"]
    
    ALIGN --> ALIGN1["heatmap/"]
    ALIGN --> ALIGN2["coordinate_reg/"]
    
    PYTHON --> PY1["insightface/app/FaceAnalysis"]
    PYTHON --> PY2["insightface/model_zoo/ModelRouter"]
    PYTHON --> PY3["insightface/utils/storage"]
    
    WEB --> WEB1["swapping_discord/"]
    WEB --> WEB2["face-localization/"]
    WEB --> WEB3["face-recognition/"]
    
    APPS --> APP1["Picsi.AI Discord Bot"]
    APPS --> APP2["inswapper_cyn/dax models"]
    APPS --> APP3["Challenge platforms"]
```

Sources: [README.md:77-84](), [README.md:109-126](), [README.md:172-175](), [README.md:191-199]()

The system is divided into four main categories:

1. **Face Recognition**: Various algorithms including ArcFace, Partial FC, SubCenter ArcFace, and VPL for facial identity embedding generation.
2. **Face Detection**: Methods such as RetinaFace and SCRFD to locate faces in images.
3. **Face Alignment**: Including heatmap-based methods (SDUNets) and coordinate regression for facial landmark detection.
4. **Applications**: End-user applications built on top of these components, including Python package, C++ SDK, and specialized applications like face swapping.

InsightFace implements these algorithms across multiple deep learning frameworks, emphasizing its framework-agnostic approach.

## Model-Centric Architecture

InsightFace adopts an ONNX-centric architecture for model deployment, allowing models trained in different frameworks to be used with a common inference interface.

### Model Deployment Pipeline

```mermaid
graph LR
    TRAIN["Training Frameworks"] --> EXPORT["ONNX Export"]
    TRAIN --> TORCH["recognition/arcface_torch/"]
    TRAIN --> MXNET["recognition/arcface_mxnet/"]
    TRAIN --> PADDLE["recognition/arcface_paddle/"]
    TRAIN --> ONEFLOW["recognition/arcface_oneflow/"]
    
    EXPORT --> ONNX["ONNXRuntime"]
    
    ONNX --> DEPLOY["Deployment Interfaces"]
    DEPLOY --> PYTHON["python-package/insightface/"]
    DEPLOY --> CPP["cpp-package/inspireface/"]
    DEPLOY --> WEB["web-demos/"]
    
    STORAGE["~/.insightface/models/"] --> ONNX
    ROUTER["ModelRouter.get_model()"] --> ONNX
    SCRFD["detection/scrfd/tools/scrfd2onnx.py"] --> EXPORT
```

Sources: [README.md:77-84](), [detection/scrfd/README.md:135-141](), [README.md:26-40]()

This architecture allows for:

1. **Framework Flexibility**: Models can be trained in different frameworks (PyTorch, MXNet, etc.)
2. **Unified Inference**: All models are converted to ONNX format for consistent inference
3. **Multiple Deployment Options**: The same models can be deployed via Python package, C++ SDK, or web interfaces

## Python Package Architecture

The Python package provides a user-friendly interface to access InsightFace functionality.

### Python Package Architecture

```mermaid
graph TD
    PKG["python-package/insightface/"] --> APP["app/"]
    PKG --> ZOO["model_zoo/"]
    PKG --> UTILS["utils/"]
    PKG --> DATA["data/"]
    
    APP --> FACE["face_analysis.py"]
    APP --> MASK["mask_renderer.py"]
    
    ZOO --> ROUTER["model_zoo.py::ModelRouter"]
    ZOO --> ARCFACE["arcface_onnx.py::ArcFaceONNX"]
    ZOO --> RETINA["retinaface.py::RetinaFace"]
    ZOO --> LANDMARK["landmark.py::Landmark"]
    ZOO --> ATTR["attribute.py::Attribute"]
    ZOO --> SWAP["inswapper.py::INSwapper"]
    
    UTILS --> STORAGE["storage.py"]
    UTILS --> DOWNLOAD["download.py"]
    UTILS --> ALIGN["face_align.py"]
    UTILS --> FILESYSTEM["filesystem.py"]
    
    FACE --> FACEANALYSIS["FaceAnalysis"]
    FACEANALYSIS --> PREPARE["prepare(ctx_id, det_size)"]
    FACEANALYSIS --> GET["get(img, max_num)"]
    FACEANALYSIS --> DRAW["draw_on(img, faces)"]
    
    ROUTER --> GETMODEL["get_model(name, providers)"]
    ROUTER --> FINDMODEL["find_model(name)"]
    
    STORAGE --> DOWNLOAD_FUNC["download(url, path)"]
    STORAGE --> ENSURE["ensure_available(name)"]
```

Sources: [README.md:87-88](), [web-demos/swapping_discord/README.md:122-158]()

The package is structured into several key modules:

1. **app**: Contains high-level applications such as `FaceAnalysis`
2. **model_zoo**: Implements model loading and management
3. **utils**: Provides utility functions for storage, downloads, and face alignment
4. **data**: Contains dataset utilities and sample images
5. **thirdparty**: Includes third-party dependencies and implementations

The `FaceAnalysis` class is the main entry point for users, providing a simple interface for face detection, recognition, and analysis.

## Model Management Architecture

InsightFace implements a sophisticated model management system centered around the `ModelRouter` class.

### ModelRouter.get_model() Logic

```mermaid
graph TD
    START["ModelRouter.get_model(name, providers)"] --> ISPATH{"Path exists?"}
    ISPATH -->|Yes| LOAD["onnxruntime.InferenceSession(path)"]
    ISPATH -->|No| FIND["find_model(name)"]
    
    FIND --> FOUND{"Model found?"}
    FOUND -->|No| DOWNLOAD{"allow_download=True?"}
    DOWNLOAD -->|Yes| FETCH["download_onnx(name, root)"]
    DOWNLOAD -->|No| RETURN_NONE["return None"]
    FOUND -->|Yes| LOAD
    FETCH --> LOAD
    
    LOAD --> ROUTER["ModelRouter(model_path, session)"]
    ROUTER --> DETECT["detect_model_type()"]
    
    DETECT --> SHAPE_CHECK{"Check input/output shapes"}
    SHAPE_CHECK -->|"input_shape[2]==192"| LANDMARK["return Landmark(model_path, session)"]
    SHAPE_CHECK -->|"input_shape[2]==96"| ATTRIBUTE["return Attribute(model_path, session)"]
    SHAPE_CHECK -->|"len(outputs)>=5"| RETINAFACE["return RetinaFace(model_path, session)"]
    SHAPE_CHECK -->|"len(inputs)==2"| INSWAPPER["return INSwapper(model_path, session)"]
    SHAPE_CHECK -->|"input_shape[2]>=112"| ARCFACE["return ArcFaceONNX(model_path, session)"]
    
    STORAGE_ROOT["~/.insightface/models/"] --> FIND
    ENSURE["ensure_available(name)"] --> DOWNLOAD
```

Sources: [README.md:87-88](), [web-demos/swapping_discord/README.md:122-158]()

Key aspects of the model management architecture:

1. **Model Discovery**: Models can be provided as paths, loaded from a local directory, or downloaded automatically
2. **Type Detection**: The `ModelRouter` determines the model type based on input/output shapes
3. **Providers Management**: Supports different ONNX Runtime providers (CPU, CUDA, etc.)
4. **Automatic Downloads**: Can fetch missing models from remote repositories

## Face Analysis Pipeline

The face analysis pipeline combines detection, alignment, and recognition steps into a cohesive workflow.

### FaceAnalysis Pipeline

```mermaid
sequenceDiagram
    participant USER["User Code"]
    participant FA["FaceAnalysis"]
    participant DET["Detection Model (SCRFD)"]
    participant REC["Recognition Model (ArcFaceONNX)"]
    participant LAND["Landmark Model"]
    participant ATTR["Attribute Model"]
    
    USER->>FA: "FaceAnalysis(providers=['CUDAExecutionProvider'])"
    USER->>FA: "prepare(ctx_id=0, det_size=(640, 640))"
    FA->>DET: "prepare(ctx_id, input_size)"
    FA->>REC: "prepare(ctx_id)"
    FA->>LAND: "prepare(ctx_id)"
    FA->>ATTR: "prepare(ctx_id)"
    
    USER->>FA: "get(img, max_num=0)"
    FA->>DET: "detect(img, input_size, thresh=0.5)"
    DET-->>FA: "bboxes, kpss"
    
    loop For each detected face
        FA->>FA: "Face(bbox=bbox, kps=kps)"
        
        alt Recognition enabled
            FA->>REC: "get(img, face)"
            REC-->>FA: "face.embedding"
        end
        
        alt Landmark enabled
            FA->>LAND: "get(img, face)"
            LAND-->>FA: "face.landmark_2d_106"
        end
        
        alt Attribute enabled
            FA->>ATTR: "get(img, face)"
            ATTR-->>FA: "face.gender, face.age"
        end
    end
    
    FA-->>USER: "List[Face]"
```

Sources: [README.md:87-88](), [web-demos/swapping_discord/README.md:122-158]()

The pipeline operates as follows:

1. **Initialization**: Models are loaded and prepared with specific context ID (GPU/CPU)
2. **Face Detection**: The detection model locates faces in the image
3. **Face Analysis**: Other models (recognition, attribute, etc.) process each detected face
4. **Result Integration**: All results are integrated into Face objects and returned to the user

This modular pipeline design allows for flexible configuration - users can choose which models to include based on their requirements.

## Model Zoo Organization

The Model Zoo provides standardized access to pretrained models with consistent interfaces.

### Model Zoo and Storage Structure

```mermaid
graph TD
    ROOT["~/.insightface/models/"] --> PACKS["Model Packs"]
    ROOT --> USER["User Models"]
    
    PACKS --> BUFFALO_L["buffalo_l/"]
    PACKS --> BUFFALO_M["buffalo_m/"]
    PACKS --> BUFFALO_S["buffalo_s/"]
    PACKS --> BUFFALO_SC["buffalo_sc/"]
    PACKS --> ANTELOPE["antelopev2/"]
    
    BUFFALO_L --> DET_L["det_10g.onnx (SCRFD-10GF)"]
    BUFFALO_L --> REC_L["rec_r50_fp16.onnx (ResNet50@WebFace600K)"]
    BUFFALO_L --> LAND_L["2d106det.onnx (2D-106 landmarks)"]
    BUFFALO_L --> ATTR_L["genderage.onnx (Gender & Age)"]
    
    ANTELOPE --> DET_A["scrfd_10g_bnkps.onnx"]
    ANTELOPE --> REC_A["glintr100.onnx"]
    ANTELOPE --> LAND_A["2d106det.onnx"]
    ANTELOPE --> ATTR_A["genderage.onnx"]
    
    USER --> CUSTOM["Custom .onnx files"]
    
    MODELS["ModelRouter.get_model()"] --> ROOT
    DOWNLOAD["download_onnx(name, root)"] --> ROOT
    ENSURE["ensure_available(name)"] --> ROOT
    
    INSWAPPER["inswapper_128.onnx"] --> SWAP_MODELS["Face Swapping Models"]
    INSWAPPER_CYN["inswapper_cyn.onnx"] --> SWAP_MODELS
    INSWAPPER_DAX["inswapper_dax.onnx"] --> SWAP_MODELS
```

Sources: [README.md:22-38](), [web-demos/swapping_discord/README.md:2-11]()

The Model Zoo features:

1. **Standardized Model Packs**: Predefined collections of models for different use cases
2. **Automatic Download**: Models are downloaded on demand from cloud storage
3. **Consistent Interface**: All models share similar interfaces regardless of their internal implementation
4. **Multiple Model Types**: Support for detection, recognition, landmark, attribute, and face swapping models

## Storage and Resource Management

InsightFace implements a resource management system for model files and other assets.

### Storage and Download Management

```mermaid
graph TD
    STORAGE["utils/storage.py"] --> DOWNLOAD["download(url, path)"]
    STORAGE --> ENSURE["ensure_available(name)"]
    STORAGE --> DOWNLOAD_ONNX["download_onnx(name, root)"]
    
    FILESYSTEM["utils/filesystem.py"] --> ENSURE_DIR["ensure_dir(path)"]
    FILESYSTEM --> BASE_DIR["base_dir() -> ~/.insightface/"]
    
    BASE_DIR --> MODELS_DIR["models/"]
    MODELS_DIR --> BUFFALO_L["buffalo_l/"]
    MODELS_DIR --> BUFFALO_M["buffalo_m/"]
    MODELS_DIR --> BUFFALO_S["buffalo_s/"]
    MODELS_DIR --> BUFFALO_SC["buffalo_sc/"]
    MODELS_DIR --> ANTELOPE["antelopev2/"]
    MODELS_DIR --> USER_MODELS["user_models/"]
    
    GITHUB_RELEASES["GitHub Releases"] --> DOWNLOAD
    ONEDRIVE["OneDrive Storage"] --> DOWNLOAD
    GOOGLE_DRIVE["Google Drive"] --> DOWNLOAD
    
    AUTO_DOWNLOAD["Auto-download on first use"] --> ENSURE
    MODEL_ROUTER["ModelRouter.get_model()"] --> ENSURE
    
    ONNX_FILES["*.onnx files"] --> BUFFALO_L
    ONNX_FILES --> BUFFALO_M
    ONNX_FILES --> BUFFALO_S
    ONNX_FILES --> BUFFALO_SC
    ONNX_FILES --> ANTELOPE
    ONNX_FILES --> USER_MODELS
```

Sources: [README.md:87-88](), [web-demos/swapping_discord/README.md:122-158]()

The resource management system:

1. **Centralizes Resources**: All models and data are stored in the `~/.insightface/` directory
2. **Handles Downloads**: Automatically downloads missing models from cloud storage
3. **Supports Custom Models**: Users can add their own models to the system
4. **Manages Versions**: Ensures consistent model versions across installations

## Integration with Applications

InsightFace's architecture enables various applications to be built on top of its core components.

### Application and Service Integration

```mermaid
graph TD
    CORE["InsightFace Core Components"] --> SERVICES["Services & Applications"]
    
    SERVICES --> DISCORD["web-demos/swapping_discord/"]
    SERVICES --> WEB_DEMOS["web-demos/"]
    SERVICES --> CPP_SDK["cpp-package/inspireface/"]
    SERVICES --> CHALLENGES["challenges/"]
    
    DISCORD --> PICSI["Picsi.AI Discord Bot"]
    DISCORD --> COMMANDS["/saveid, /setid, /swapid, /listid"]
    DISCORD --> MODELS_ADV["inswapper_cyn.onnx, inswapper_dax.onnx"]
    
    WEB_DEMOS --> DEMO_FACE_LOC["face-localization (demo.insightface.ai:7007)"]
    WEB_DEMOS --> DEMO_FACE_REC["face-recognition (demo.insightface.ai:7008)"]
    WEB_DEMOS --> DEMO_FACE_SWAP["face-swapping (demo.insightface.ai:7009)"]
    
    CPP_SDK --> CROSS_PLATFORM["Cross-platform C++ SDK"]
    CPP_SDK --> MOBILE["iOS/Android Support"]
    CPP_SDK --> BACKENDS["Multiple backends (CPU, GPU, NPU)"]
    
    CHALLENGES --> MFR_CHALLENGE["challenges/mfr/"]
    CHALLENGES --> ICCV21_MFR["challenges/iccv21-mfr/"]
    CHALLENGES --> CVPR23_FAS["challenges/cvpr23-fas-wild/"]
    CHALLENGES --> CODALAB["CodaLab Competition Platform"]
    
    PYTHON_PKG["python-package/insightface/"] --> CORE
    PYTHON_PKG --> SERVICES
    
    ONNX_MODELS["ONNX Runtime Models"] --> CORE
    MODEL_ZOO["Model Zoo (~/.insightface/models/)"] --> ONNX_MODELS
```

Sources: [web-demos/swapping_discord/README.md:1-13](), [web-demos/README.md:13-16](), [README.md:40-48](), [README.md:65-72]()

Key application integrations include:

1. **Picsi.AI**: A face swapping service integrated with Discord
2. **Web Demos**: Online demonstrations of face analysis capabilities
3. **InspireFace**: A cross-platform C++ SDK for face recognition
4. **Python Applications**: Custom applications built using the Python package

This modular architecture allows developers to build specialized applications while leveraging InsightFace's core functionality.

## Cross-Framework Support

InsightFace's architecture supports multiple deep learning frameworks for model training and inference.

### Multi-Framework Implementation Matrix

| Framework | Recognition Methods | Detection Methods | Alignment Methods | Directory Path |
|-----------|---------------------|-------------------|-------------------|----------------|
| PyTorch   | ArcFace, PartialFC, VPL | SCRFD, RetinaFace | SDUNets, SimpleRegression | `recognition/arcface_torch/` |
| MXNet     | ArcFace, PartialFC, SubCenter | RetinaFace | SDUNets, SimpleRegression | `recognition/arcface_mxnet/` |
| PaddlePaddle | ArcFace, MobileFace | BlazeFace | - | `recognition/arcface_paddle/` |
| OneFlow   | ArcFace | - | - | `recognition/arcface_oneflow/` |
| ONNX Runtime | All (inference) | All (inference) | All (inference) | `python-package/insightface/` |

#### Framework-Specific Components

| Component | PyTorch | MXNet | PaddlePaddle | OneFlow |
|-----------|---------|-------|--------------|---------|
| Distributed Training | ✓ (DDP) | ✓ (KVStore) | ✓ (Fleet) | ✓ (Boxing) |
| Large-Scale Training | PartialFC | PartialFC | - | - |
| Mobile Deployment | ✓ | ✓ | ✓ (Lite) | - |
| Model Export | ONNX | ONNX | ONNX | ONNX |

Sources: [README.md:117-126](), [recognition/README.md:31-42](), [detection/scrfd/README.md:1-3]()

The cross-framework support enables:

1. **Framework-Agnostic Deployment**: Models can be deployed regardless of training framework
2. **Performance Optimization**: Users can choose frameworks based on their specific requirements
3. **Broader Community Support**: Lowering barriers to contribution and adoption

## Conclusion

InsightFace's system architecture is characterized by:

1. **Modularity**: Clear separation between face recognition, detection, and alignment components
2. **Framework Flexibility**: Support for multiple deep learning frameworks
3. **Deployment Options**: Python package, C++ SDK, and web demonstrations
4. **Model Management**: Sophisticated model loading and routing system
5. **ONNX-Centric Approach**: Using ONNX as a universal format for model deployment

This architecture enables both research innovation and practical applications, making InsightFace a versatile toolkit for face analysis tasks.

---

# Page: Face Recognition Methods

# Face Recognition Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recognition/README.md](recognition/README.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the face recognition algorithms implemented in InsightFace. Face recognition methods are responsible for extracting discriminative features from aligned face images and comparing them for identity verification and identification tasks. These methods form the core of the InsightFace toolkit's recognition capabilities.

For information about face detection and alignment preprocessing steps, see [Face Detection and Alignment](#3). For details about the Python package interface to these methods, see [Face Analysis App](#5.1). For framework-specific implementation details, see [Framework Implementations](#4).

## Face Recognition in the InsightFace Pipeline

Face recognition operates as the feature extraction stage in the InsightFace analysis pipeline, following face detection and alignment:

**Face Recognition Pipeline Architecture**

```mermaid
graph LR
    input[Input Image] --> detect["Face Detection<br/>(SCRFD/RetinaFace)"]
    detect --> align["Face Alignment<br/>(landmark prediction)"]
    align --> extract["Feature Extraction<br/>(ArcFace/PartialFC/VPL)"]
    extract --> compare["Identity Comparison<br/>(cosine similarity)"]
    compare --> apps["Applications<br/>(verification/identification)"]
    
    subgraph "Feature Extraction Methods"
        arcface_torch["arcface_torch"]
        arcface_mxnet["arcface_mxnet"] 
        arcface_paddle["arcface_paddle"]
        partial_fc["partial_fc"]
        vpl["vpl"]
        subcenter["subcenter_arcface"]
        idmmd["idmmd"]
    end
    
    extract --> arcface_torch
    extract --> arcface_mxnet
    extract --> arcface_paddle
    extract --> partial_fc
    extract --> vpl
    extract --> subcenter
    extract --> idmmd
```

Sources: [recognition/README.md:1-49]()

## Implemented Recognition Methods

The InsightFace repository implements multiple state-of-the-art face recognition methods across different deep learning frameworks:

| Method | Publication | Framework Support | Primary Directory |
|--------|-------------|-------------------|------------------|
| ArcFace | CVPR'2019 | PyTorch, MXNet, Paddle, OneFlow | `arcface_torch/`, `arcface_mxnet/`, `arcface_paddle/`, `arcface_oneflow/` |
| PartialFC | CVPR'2022 | PyTorch, MXNet | `arcface_torch/`, `partial_fc/` |
| SubCenter ArcFace | ECCV'2020 | PyTorch | `subcenter_arcface/` |
| VPL | CVPR'2021 | PyTorch | `vpl/` |
| IDMMD | NeurIPS'2022 | PyTorch | `idmmd/` |

Sources: [recognition/README.md:31-42]()

## Core Recognition Method Architecture

The face recognition methods in InsightFace share a common architectural pattern while implementing different loss functions and training strategies:

**Recognition Method Implementation Structure**

```mermaid
graph TB
    subgraph "Common Architecture Pattern"
        backbone["Backbone Network<br/>(ResNet/IResNet/MobileFaceNet)"]
        embedding["Feature Embedding<br/>(512-dim normalized)"]
        head["Classification Head<br/>(method-specific)"]
    end
    
    subgraph "ArcFace Implementation"
        arcface_backbone["backbone.py<br/>(iresnet.py)"]
        arcface_head["head.py<br/>(ArcFace class)"]
        arcface_loss["losses.py<br/>(ArcFace loss)"]
    end
    
    subgraph "PartialFC Implementation"
        pfc_backbone["backbone.py"]
        pfc_head["partial_fc.py<br/>(PartialFC class)"]
        pfc_dist["dist_utils.py<br/>(distributed training)"]
    end
    
    subgraph "VPL Implementation"
        vpl_backbone["backbone.py"]
        vpl_head["head.py<br/>(VPL class)"]
        vpl_loss["losses.py<br/>(VPL loss)"]
    end
    
    backbone --> embedding
    embedding --> head
    
    arcface_backbone --> arcface_head
    arcface_head --> arcface_loss
    
    pfc_backbone --> pfc_head
    pfc_head --> pfc_dist
    
    vpl_backbone --> vpl_head
    vpl_head --> vpl_loss
```

Sources: [recognition/README.md:31-42]()

## Training and Evaluation Framework

All recognition methods implement standardized training and evaluation procedures:

**Training Pipeline Components**

```mermaid
graph TB
    subgraph "Training Components"
        dataset["Dataset Loading<br/>(MXNet RecordIO/PyTorch Dataset)"]
        config["Configuration<br/>(configs/ directory)"]
        trainer["Training Script<br/>(train.py)"]
        scheduler["Learning Rate Scheduler<br/>(lr_scheduler.py)"]
        optimizer["Optimizer<br/>(SGD/AdamW)"]
        callback["Callbacks<br/>(validation/logging)"]
    end
    
    subgraph "Evaluation Components"
        eval_script["Evaluation Script<br/>(eval.py)"]
        verification["Verification Protocol<br/>(LFW/CFP-FP/IJB-C)"]
        metrics["Metrics Calculation<br/>(accuracy/TAR@FAR)"]
        model_export["Model Export<br/>(ONNX/TensorRT)"]
    end
    
    config --> dataset
    config --> trainer
    trainer --> scheduler
    trainer --> optimizer
    trainer --> callback
    
    eval_script --> verification
    verification --> metrics
    metrics --> model_export
```

Sources: [recognition/README.md:19-26]()

## Method-Specific Features

### ArcFace Family
- **Core Implementation**: Additive Angular Margin Loss for deep face recognition
- **Multi-Framework Support**: PyTorch, MXNet, PaddlePaddle, OneFlow implementations
- **Key Classes**: `ArcFace`, `ArcMarginProduct`, `CombinedMarginLoss`

### PartialFC
- **Purpose**: Distributed training framework for large-scale face recognition
- **Scalability**: Supports training on datasets with millions of identities
- **Key Components**: `PartialFC`, `PartialFCAdamW`, distributed sampling strategies

### Specialized Methods
- **SubCenter ArcFace**: Handles intra-class variation through sub-center learning
- **VPL**: Variational Prototype Learning for few-shot recognition scenarios
- **IDMMD**: Identity-aware Maximum Mean Discrepancy for domain adaptation

Sources: [recognition/README.md:31-42]()

## Dataset and Evaluation Integration

The recognition methods integrate with standardized datasets and evaluation protocols:

| Component | Purpose | Location |
|-----------|---------|----------|
| Dataset Preparation | Data loading and preprocessing | `_datasets_/` |
| Evaluation Protocols | Standardized testing procedures | `_evaluation_/` |
| Benchmark Results | Performance comparisons | Method-specific README files |

Face recognition datasets include MS1M, Glint360K, and WebFace42M, while evaluation covers LFW, CFP-FP, AgeDB, and IJB-C benchmarks.

Sources: [recognition/README.md:19-26]()

## Integration with InsightFace Ecosystem

The recognition methods are integrated into the broader InsightFace ecosystem through:

- **Python Package**: Accessible via `insightface.app.FaceAnalysis`
- **Model Zoo**: Pre-trained models available for download
- **Web Services**: Deployed in recognition demos and applications
- **C++ SDK**: Available through InspireFace for production deployment

For detailed usage instructions, see the framework-specific documentation in [Framework Implementations](#4) and the Python package guide in [Face Analysis App](#5.1).

Sources: [recognition/README.md:1-49]()

---

# Page: ArcFace

# ArcFace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [challenges/iccv21-mfr/tutorial_pytorch_cn.md](challenges/iccv21-mfr/tutorial_pytorch_cn.md)
- [recognition/arcface_torch/README.md](recognition/arcface_torch/README.md)
- [recognition/arcface_torch/backbones/__init__.py](recognition/arcface_torch/backbones/__init__.py)
- [recognition/arcface_torch/backbones/iresnet2060.py](recognition/arcface_torch/backbones/iresnet2060.py)
- [recognition/arcface_torch/backbones/mobilefacenet.py](recognition/arcface_torch/backbones/mobilefacenet.py)
- [recognition/arcface_torch/configs/base.py](recognition/arcface_torch/configs/base.py)
- [recognition/arcface_torch/configs/wf42m_pfc02_vit_h.py](recognition/arcface_torch/configs/wf42m_pfc02_vit_h.py)
- [recognition/arcface_torch/dataset.py](recognition/arcface_torch/dataset.py)
- [recognition/arcface_torch/dist.sh](recognition/arcface_torch/dist.sh)
- [recognition/arcface_torch/docs/eval.md](recognition/arcface_torch/docs/eval.md)
- [recognition/arcface_torch/docs/install.md](recognition/arcface_torch/docs/install.md)
- [recognition/arcface_torch/docs/modelzoo.md](recognition/arcface_torch/docs/modelzoo.md)
- [recognition/arcface_torch/docs/prepare_webface42m.md](recognition/arcface_torch/docs/prepare_webface42m.md)
- [recognition/arcface_torch/docs/speed_benchmark.md](recognition/arcface_torch/docs/speed_benchmark.md)
- [recognition/arcface_torch/eval/__init__.py](recognition/arcface_torch/eval/__init__.py)
- [recognition/arcface_torch/eval/verification.py](recognition/arcface_torch/eval/verification.py)
- [recognition/arcface_torch/eval_ijbc.py](recognition/arcface_torch/eval_ijbc.py)
- [recognition/arcface_torch/losses.py](recognition/arcface_torch/losses.py)
- [recognition/arcface_torch/lr_scheduler.py](recognition/arcface_torch/lr_scheduler.py)
- [recognition/arcface_torch/requirement.txt](recognition/arcface_torch/requirement.txt)
- [recognition/arcface_torch/run.sh](recognition/arcface_torch/run.sh)
- [recognition/arcface_torch/torch2onnx.py](recognition/arcface_torch/torch2onnx.py)
- [recognition/arcface_torch/train_v2.py](recognition/arcface_torch/train_v2.py)
- [recognition/arcface_torch/utils/plot.py](recognition/arcface_torch/utils/plot.py)
- [recognition/arcface_torch/utils/utils_callbacks.py](recognition/arcface_torch/utils/utils_callbacks.py)
- [recognition/arcface_torch/utils/utils_distributed_sampler.py](recognition/arcface_torch/utils/utils_distributed_sampler.py)
- [recognition/arcface_torch/utils/utils_logging.py](recognition/arcface_torch/utils/utils_logging.py)

</details>



This document covers the ArcFace face recognition algorithm implementation in the InsightFace toolkit, specifically focusing on the PyTorch distributed training framework located in `recognition/arcface_torch/`. ArcFace uses additive angular margin loss for deep face recognition and supports large-scale distributed training with multiple backbone architectures.

For information about other face recognition methods like Partial FC, see [Partial FC](#2.2). For details about the Python package interface, see [Face Analysis App](#5.1).

## Algorithm Overview

ArcFace (Additive Angular Margin Loss) is a face recognition method that enhances discriminative power by adding an angular margin penalty to the softmax loss. The method normalizes both features and weights to project them onto a hypersphere, then applies an angular margin to increase intra-class compactness and inter-class discrepancy.

The core ArcFace loss function is implemented in the `CombinedMarginLoss` class, which supports three margin parameters:
- `m1`: Multiplicative margin (typically 1.0)
- `m2`: Additive angular margin (typically 0.5)  
- `m3`: Additive cosine margin (typically 0.0)

```mermaid
graph TB
    Input["Input Features (embeddings)"] --> Normalize["L2 Normalization"]
    Normalize --> AngleCalc["Angle Calculation (arccos)"]
    AngleCalc --> MarginAdd["Add Angular Margin (m2)"]
    MarginAdd --> CosCalc["Cosine Calculation (cos)"]
    CosCalc --> Scale["Scale by s=64"]
    Scale --> Softmax["Softmax Loss"]
    
    Labels["Ground Truth Labels"] --> MarginAdd
```

Sources: [recognition/arcface_torch/losses.py:5-86](), [recognition/arcface_torch/README.md:196-207]()

## Implementation Architecture

The ArcFace implementation consists of several key components organized in a modular architecture:

### Core Components Architecture

```mermaid
graph TB
    subgraph "Training Pipeline"
        TrainV2["train_v2.py<br/>Main Training Script"]
        Config["configs/base.py<br/>Configuration Management"]
        DataLoader["dataset.py<br/>Data Loading & DALI"]
        Backbone["backbones/__init__.py<br/>Model Architectures"]
        Loss["losses.py<br/>CombinedMarginLoss"]
        PartialFC["partial_fc_v2.py<br/>PartialFC_V2"]
        Scheduler["lr_scheduler.py<br/>PolynomialLRWarmup"]
    end
    
    subgraph "Evaluation"
        Callbacks["utils_callbacks.py<br/>CallBackVerification"]
        Verification["eval/verification.py<br/>Benchmark Testing"]
        IJBC["eval_ijbc.py<br/>IJBC Evaluation"]
    end
    
    subgraph "Model Export"
        ONNX["torch2onnx.py<br/>ONNX Conversion"]
    end
    
    TrainV2 --> Config
    TrainV2 --> DataLoader
    TrainV2 --> Backbone
    TrainV2 --> Loss
    TrainV2 --> PartialFC
    TrainV2 --> Scheduler
    TrainV2 --> Callbacks
    Callbacks --> Verification
    Backbone --> ONNX
```

Sources: [recognition/arcface_torch/train_v2.py:1-258](), [recognition/arcface_torch/configs/base.py:1-60](), [recognition/arcface_torch/dataset.py:1-284]()

### Supported Backbone Architectures

The implementation supports multiple backbone architectures through the `get_model` function:

```mermaid
graph TB
    GetModel["get_model(name, **kwargs)"]
    
    subgraph "ResNet Family"
        R18["r18 → iresnet18"]
        R50["r50 → iresnet50"] 
        R100["r100 → iresnet100"]
        R200["r200 → iresnet200"]
        R2060["r2060 → iresnet2060"]
    end
    
    subgraph "MobileFaceNet Family"
        MBF["mbf → get_mbf"]
        MBFLarge["mbf_large → get_mbf_large"]
    end
    
    subgraph "Vision Transformer Family"
        ViTT["vit_t → VisionTransformer"]
        ViTS["vit_s → VisionTransformer"]
        ViTB["vit_b → VisionTransformer"]
        ViTL["vit_l_dp005_mask_005 → VisionTransformer"]
        ViTH["vit_h → VisionTransformer"]
    end
    
    GetModel --> R18
    GetModel --> R50
    GetModel --> R100
    GetModel --> R200
    GetModel --> R2060
    GetModel --> MBF
    GetModel --> MBFLarge
    GetModel --> ViTT
    GetModel --> ViTS
    GetModel --> ViTB
    GetModel --> ViTL
    GetModel --> ViTH
```

Sources: [recognition/arcface_torch/backbones/__init__.py:5-92]()

## Training Process

### Distributed Training Pipeline

The training process uses PyTorch's distributed data parallel with several optimizations:

```mermaid
graph TB
    subgraph "Initialization"
        DistInit["distributed.init_process_group('nccl')"]
        SeedSetup["setup_seed(cfg.seed)"]
        DeviceSet["torch.cuda.set_device(local_rank)"]
    end
    
    subgraph "Model Setup"
        BackboneInit["backbone = get_model(cfg.network)"]
        DDP["DistributedDataParallel(backbone)"]
        PartialFCInit["PartialFC_V2(margin_loss, cfg.embedding_size)"]
        OptimizerInit["SGD/AdamW optimizer"]
        LRScheduler["PolynomialLRWarmup scheduler"]
    end
    
    subgraph "Training Loop"
        DataLoad["DataLoader iteration"]
        Forward["local_embeddings = backbone(img)"]
        Loss["loss = module_partial_fc(embeddings, labels)"]
        Backward["loss.backward()"]
        OptimizerStep["optimizer.step()"]
        LRUpdate["lr_scheduler.step()"]
        Logging["CallBackLogging"]
        Validation["CallBackVerification"]
    end
    
    DistInit --> SeedSetup
    SeedSetup --> DeviceSet
    DeviceSet --> BackboneInit
    BackboneInit --> DDP
    DDP --> PartialFCInit
    PartialFCInit --> OptimizerInit
    OptimizerInit --> LRScheduler
    LRScheduler --> DataLoad
    DataLoad --> Forward
    Forward --> Loss
    Loss --> Backward
    Backward --> OptimizerStep
    OptimizerStep --> LRUpdate
    LRUpdate --> Logging
    Logging --> Validation
    Validation --> DataLoad
```

Sources: [recognition/arcface_torch/train_v2.py:25-249]()

### Configuration System

The training configuration is managed through a hierarchical system with base configurations and dataset-specific overrides:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `margin_list` | `(1.0, 0.5, 0.0)` | ArcFace margin parameters (m1, m2, m3) |
| `network` | `"r50"` | Backbone architecture |
| `embedding_size` | `512` | Feature embedding dimension |
| `sample_rate` | `1` | Partial FC sampling rate |
| `batch_size` | `128` | Training batch size |
| `optimizer` | `"sgd"` | Optimizer type (sgd/adamw) |
| `lr` | `0.1` | Learning rate |
| `fp16` | `False` | Mixed precision training |
| `dali` | `False` | NVIDIA DALI data loading |

Sources: [recognition/arcface_torch/configs/base.py:9-48]()

## Model Zoo and Performance

### Performance Benchmarks

The implementation provides comprehensive performance results on multiple benchmarks:

| Dataset | Backbone | MFR-ALL | IJB-C(1E-4) | IJB-C(1E-5) | Training Configuration |
|---------|----------|---------|-------------|-------------|----------------------|
| MS1MV3 | r50 | 79.14 | 96.37 | 94.47 | Single-host GPU |
| MS1MV3 | r100 | 81.97 | 96.85 | 95.02 | Single-host GPU |
| Glint360K | r50 | 86.34 | 97.16 | 95.81 | Single-host GPU |
| Glint360K | r100 | 89.52 | 97.55 | 96.38 | Single-host GPU |
| WF42M-PFC-0.2 | r100 | 96.27 | 97.70 | 96.31 | Single-host GPU |
| WF42M-PFC-0.3 | ViT-B | 97.16 | 97.91 | 97.05 | Single-host GPU |

The MFR-ALL benchmark uses the ICCV2021-MFR testset, which consists of non-celebrity faces to ensure minimal overlap with training data.

Sources: [recognition/arcface_torch/README.md:94-124]()

### Vision Transformer Performance

The implementation includes optimized Vision Transformer models for face recognition:

| Model | Parameters | FLOPs | MFR-ALL | IJB-C(1E-4) | IJB-C(1E-5) | Throughput |
|-------|------------|-------|---------|-------------|-------------|------------|
| ViT-T | 1.5G | 1.5 | 92.24 | 97.31 | 95.97 | ~35000 |
| ViT-S | 5.7G | 5.7 | 95.87 | 97.73 | 96.57 | ~25000 |
| ViT-B | 11.4G | 11.4 | 97.42 | 97.90 | 97.04 | ~13800 |
| ViT-L | 25.3G | 25.3 | 97.85 | 98.00 | 97.23 | ~9406 |

Sources: [recognition/arcface_torch/README.md:131-141]()

## Evaluation Framework

### Verification Testing Pipeline

The evaluation system provides comprehensive benchmarking capabilities:

```mermaid
graph TB
    subgraph "Verification Pipeline"
        LoadBin["load_bin(path, image_size)"]
        LoadModel["get_model(network).load_state_dict(weight)"]
        DataProcess["Image preprocessing & augmentation"]
        FeatureExtract["Feature extraction with flip test"]
        Normalize["L2 normalization"]
        Similarity["Cosine similarity calculation"]
        Metrics["ROC curve & accuracy metrics"]
    end
    
    subgraph "Benchmark Datasets"
        LFW["LFW"]
        CFP["CFP-FP"]
        AgeDB["AgeDB-30"]
        IJBC["IJB-C"]
        IJBB["IJB-B"]
    end
    
    LoadBin --> DataProcess
    LoadModel --> FeatureExtract
    DataProcess --> FeatureExtract
    FeatureExtract --> Normalize
    Normalize --> Similarity
    Similarity --> Metrics
    
    LFW --> LoadBin
    CFP --> LoadBin
    AgeDB --> LoadBin
    IJBC --> LoadBin
    IJBB --> LoadBin
```

Sources: [recognition/arcface_torch/eval/verification.py:199-275](), [recognition/arcface_torch/utils/utils_callbacks.py:14-66]()

### IJBC Evaluation

The IJB-C evaluation protocol is implemented with template-to-template verification:

1. **Image Feature Extraction**: Extract features from face images with landmarks
2. **Template Aggregation**: Combine multiple media (images/videos) per template
3. **Similarity Computation**: Calculate cosine similarity between template pairs
4. **ROC Analysis**: Generate ROC curves and compute TPR@FPR metrics

Sources: [recognition/arcface_torch/eval_ijbc.py:54-484]()

## Usage Examples

### Basic Training

```bash
# Single GPU training
python train_v2.py configs/ms1mv3_r50_onegpu

# Multi-GPU training (8 GPUs)
torchrun --nproc_per_node=8 train_v2.py configs/ms1mv3_r50

# Multi-node training (2 nodes, 8 GPUs each)
# Node 0:
torchrun --nproc_per_node=8 --nnodes=2 --node_rank=0 --master_addr="ip1" --master_port=12581 train_v2.py configs/wf42m_pfc02_16gpus_r100

# Node 1:
torchrun --nproc_per_node=8 --nnodes=2 --node_rank=1 --master_addr="ip1" --master_port=12581 train_v2.py configs/wf42m_pfc02_16gpus_r100
```

### Model Conversion

```bash
# Convert PyTorch model to ONNX
python torch2onnx.py model.pt --output model.onnx --network r50 --simplify True
```

### Evaluation

```bash
# IJBC evaluation with PyTorch model
python eval_ijbc.py \
  --model-prefix ms1mv3_arcface_r50/backbone.pth \
  --image-path IJB_release/IJBC \
  --result-dir results \
  --network iresnet50
```

Sources: [recognition/arcface_torch/README.md:22-57](), [recognition/arcface_torch/torch2onnx.py:28-54](), [recognition/arcface_torch/eval_ijbc.py:31-40]()

## Advanced Features

### Mixed Precision Training

The implementation supports mixed precision training with automatic mixed precision (AMP) for improved performance:

- Memory reduction: ~40% less GPU memory usage
- Speed improvement: ~2x faster training on modern GPUs
- Maintained accuracy with proper loss scaling

### DALI Data Loading

NVIDIA DALI integration provides accelerated data loading:

- GPU-accelerated image decoding and augmentation
- Reduced CPU-GPU data transfer overhead
- Shuffled record file support for optimal performance

### Partial FC Integration

The system integrates with Partial FC for large-scale training:

- Supports datasets with millions of identities
- Reduced memory footprint through sparse sampling
- Maintains training accuracy with efficient class center sampling

Sources: [recognition/arcface_torch/train_v2.py:174-199](), [recognition/arcface_torch/dataset.py:193-284](), [recognition/arcface_torch/README.md:161-191]()

---

# Page: Partial FC

# Partial FC

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recognition/partial_fc/README.md](recognition/partial_fc/README.md)
- [recognition/partial_fc/mxnet/README.md](recognition/partial_fc/mxnet/README.md)
- [recognition/partial_fc/mxnet/README_CN.md](recognition/partial_fc/mxnet/README_CN.md)
- [recognition/partial_fc/mxnet/callbacks.py](recognition/partial_fc/mxnet/callbacks.py)
- [recognition/partial_fc/mxnet/config.sh](recognition/partial_fc/mxnet/config.sh)
- [recognition/partial_fc/mxnet/default.py](recognition/partial_fc/mxnet/default.py)
- [recognition/partial_fc/mxnet/memory_module.py](recognition/partial_fc/mxnet/memory_module.py)
- [recognition/partial_fc/mxnet/run.sh](recognition/partial_fc/mxnet/run.sh)
- [recognition/partial_fc/mxnet/train_memory.py](recognition/partial_fc/mxnet/train_memory.py)
- [recognition/partial_fc/pytorch/README.md](recognition/partial_fc/pytorch/README.md)

</details>



Partial FC is a distributed deep learning training framework specifically designed for large-scale face recognition tasks. It enables efficient training on datasets with millions of identities (10M+ classes) using limited GPU resources by implementing a novel class center sampling strategy and distributed memory bank architecture.

This document covers the Partial FC implementation, training procedures, and dataset preparation. For general face recognition methods, see [ArcFace](#2.1). For other recognition approaches, see [Other Face Recognition Methods](#2.3).

## System Overview

Partial FC addresses the computational and memory challenges of training face recognition models on massive datasets by distributing class centers across multiple GPUs and using selective sampling during training. The framework maintains mathematically equivalent results to full softmax computation while dramatically reducing memory requirements and improving training throughput.

### Core Architecture

The system consists of several key components working together to enable distributed large-scale training:

```mermaid
graph TB
    subgraph "Partial FC Training System"
        DATA[FaceImageIter] --> BACKBONE[ResNet Backbone]
        BACKBONE --> FEATURES[Feature Extraction]
        FEATURES --> ALLGATHER[AllGather Features]
        
        ALLGATHER --> MEMBANK[MemoryBank]
        MEMBANK --> SAMPLING[Class Center Sampling]
        SAMPLING --> SOFTMAX[MarginLoss Softmax]
        SOFTMAX --> GRADIENTS[Gradient Computation]
        
        GRADIENTS --> ALLREDUCE[AllReduce Gradients]
        ALLREDUCE --> OPTIMIZER[MemoryBankSGDOptimizer]
        OPTIMIZER --> MEMBANK
        
        GRADIENTS --> BACKBONE_UPDATE[Backbone Update]
        
        subgraph "Memory Management"
            MEMBANK --> LOCAL_CENTERS[Local Class Centers]
            MEMBANK --> WEIGHT_MOM[Weight Momentum]
            LOCAL_CENTERS --> SAMPLE_DIST[SampleDistributeModule]
        end
        
        subgraph "Training Control"
            CALLBACKS[CallBackLogging]
            SAVE_CB[CallBackModelSave]  
            VERT_CB[CallBackVertification]
            CENTER_SAVE[CallBackCenterSave]
        end
    end
    
    style MEMBANK fill:#e1f5fe
    style SAMPLING fill:#fff3e0
    style ALLGATHER fill:#f3e5f5
    style ALLREDUCE fill:#f3e5f5
```

Sources: [recognition/partial_fc/mxnet/train_memory.py:75-174](), [recognition/partial_fc/mxnet/memory_module.py:14-509]()

### Memory Bank Architecture

The `MemoryBank` class manages distributed storage of class centers across multiple GPUs:

```mermaid
graph LR
    subgraph "Multi-GPU Memory Bank Distribution"
        GPU0[GPU 0<br/>MemoryBank] --> CENTERS0[Class Centers<br/>0 to N/4]
        GPU1[GPU 1<br/>MemoryBank] --> CENTERS1[Class Centers<br/>N/4 to N/2]
        GPU2[GPU 2<br/>MemoryBank] --> CENTERS2[Class Centers<br/>N/2 to 3N/4]
        GPU3[GPU 3<br/>MemoryBank] --> CENTERS3[Class Centers<br/>3N/4 to N]
        
        CENTERS0 --> SAMPLE0[Sample Centers<br/>sample_ratio * N/4]
        CENTERS1 --> SAMPLE1[Sample Centers<br/>sample_ratio * N/4]
        CENTERS2 --> SAMPLE2[Sample Centers<br/>sample_ratio * N/4]
        CENTERS3 --> SAMPLE3[Sample Centers<br/>sample_ratio * N/4]
        
        SAMPLE0 --> SOFTMAX_CALC[Distributed Softmax]
        SAMPLE1 --> SOFTMAX_CALC
        SAMPLE2 --> SOFTMAX_CALC
        SAMPLE3 --> SOFTMAX_CALC
    end
    
    style SOFTMAX_CALC fill:#e8f5e8
```

Sources: [recognition/partial_fc/mxnet/memory_module.py:98-109](), [recognition/partial_fc/mxnet/default.py:99-101]()

## Training Pipeline

### Distributed Training Flow

The training process follows a carefully orchestrated distributed pattern:

```mermaid
sequenceDiagram
    participant B as Backbone
    participant F as Features
    participant A as AllGather
    participant M as MemoryBank
    participant S as Sampling
    participant L as MarginLoss
    participant O as Optimizer
    
    B->>F: Extract features
    F->>A: Gather features from all GPUs
    A->>M: Request class centers
    M->>S: Sample subset of centers
    S->>L: Compute margin loss
    L->>A: AllReduce gradients
    A->>O: Update memory bank
    A->>B: Update backbone
```

Sources: [recognition/partial_fc/mxnet/memory_module.py:222-274](), [recognition/partial_fc/mxnet/memory_module.py:319-387]()

### Key Training Components

| Component | Class/Function | Purpose |
|-----------|---------------|---------|
| Main Training Loop | `SampleDistributeModule.fit()` | Orchestrates distributed training |
| Feature Extraction | `get_symbol_embedding()` | Creates ResNet backbone symbol |
| Memory Management | `MemoryBank` | Stores and samples class centers |
| Loss Computation | `MarginLoss` | Implements ArcFace/CosFace losses |
| Gradient Sync | `allgather()`, `hvd.allreduce()` | Synchronizes across GPUs |
| Callbacks | `CallBackLogging`, `CallBackModelSave` | Monitoring and checkpointing |

Sources: [recognition/partial_fc/mxnet/train_memory.py:66-72](), [recognition/partial_fc/mxnet/memory_module.py:90-170]()

## Configuration System

The framework uses a hierarchical configuration system defined in `default.py`:

### Dataset Configurations

```python
# Key configuration parameters
config.sample_ratio = 1.0  # Controls center sampling
config.batch_size = 64     # Per-GPU batch size
config.num_classes = 360232  # Total identity classes
config.embedding_size = 512  # Feature dimension
```

### Supported Datasets

| Dataset | Classes | Configuration | Purpose |
|---------|---------|---------------|---------|
| Glint360K | 360,232 | `glint360k_8GPU`, `glint360k_16GPU` | Large-scale training |
| MS1M-V3 | 85,742 | `emore` | Standard benchmark |
| WebFace | 10,575 | `webface` | Smaller scale testing |
| Synthetic | 1M-100M | `100w`, `1000w`, `10000w` | Scalability testing |

Sources: [recognition/partial_fc/mxnet/default.py:58-74](), [recognition/partial_fc/mxnet/default.py:84-112]()

## Sampling Strategy

### Class Center Sampling

The framework implements efficient sampling to reduce computational overhead:

```mermaid
graph TD
    subgraph "Sampling Process"
        LABELS[Batch Labels] --> POSITIVE[Extract Positive Classes]
        POSITIVE --> NEGATIVE[Sample Negative Classes]
        NEGATIVE --> CONCAT[Concat Positive + Negative]
        CONCAT --> SOFTMAX[Softmax Computation]
        
        FULL_CENTERS[Full Class Centers<br/>N classes] --> SAMPLE_CENTERS[Sampled Centers<br/>sample_ratio * N]
        SAMPLE_CENTERS --> SOFTMAX
        
        SOFTMAX --> LOSS[Loss Computation]
        LOSS --> GRADIENTS[Gradient Updates]
    end
    
    style POSITIVE fill:#e8f5e8
    style NEGATIVE fill:#fff3e0
    style SAMPLE_CENTERS fill:#e1f5fe
```

Sources: [recognition/partial_fc/mxnet/memory_module.py:388-508](), [recognition/partial_fc/README.md:114-117]()

## Performance Characteristics

### Throughput Benchmarks

The framework achieves significant performance improvements over model parallel approaches:

| Method | GPUs | Batch Size | Memory (MB) | Throughput (img/sec) |
|--------|------|------------|-------------|---------------------|
| Model Parallel | 8 RTX2080Ti | 1024 | 10,408 | 2,390 |
| **Partial FC** | **8 RTX2080Ti** | **1024** | **8,100** | **2,780** |
| Model Parallel | 64 RTX2080Ti | 2048 | 9,684 | 4,483 |
| **Partial FC** | **64 RTX2080Ti** | **4096** | **6,722** | **12,600** |

Sources: [recognition/partial_fc/README.md:123-133]()

### Memory Efficiency

The system reduces memory requirements through:

- **Distributed class centers**: Each GPU stores only `num_classes/num_gpus` centers
- **Selective sampling**: Only `sample_ratio * num_local` centers used per iteration
- **Gradient communication**: Only feature gradients synchronized, not full weight matrices

Sources: [recognition/partial_fc/mxnet/memory_module.py:99-101](), [recognition/partial_fc/README.md:94-108]()

## Deployment and Usage

### Docker Environment

The framework provides containerized deployment:

```bash
# Pull Docker image
docker pull insightface/partial_fc:v1

# Run training container
docker run -it -v /train_tmp:/train_tmp --net=host --privileged --gpus 8 --shm-size=1g insightface/partial_fc:v1 /bin/bash
```

### Training Execution

Training can be launched using either Horovod or MPI:

```bash
# Using horovodrun (8 GPUs)
horovodrun -np 8 -H localhost:8 bash config.sh

# Using horovodrun (multi-node)
horovodrun -np 16 -H ip1:8,ip2:8 bash config.sh

# Using mpirun
mpirun -np 8 -hostfile hosts/host_8 bash config.sh
```

Sources: [recognition/partial_fc/mxnet/README.md:16-29](), [recognition/partial_fc/mxnet/config.sh:1-15]()

### Key Dependencies

| Component | Version | Purpose |
|-----------|---------|---------|
| MXNet | 1.6.0.post0 | Deep learning framework |
| CUDA | 10.1 | GPU acceleration |
| Horovod | 0.19.2 | Distributed training |
| OpenMPI | 4.0.0 | Communication backend |
| NCCL | Latest | GPU communication |

Sources: [recognition/partial_fc/mxnet/README.md:2-10](), [recognition/partial_fc/mxnet/README_CN.md:26-34]()

## Glint360K Dataset

The framework includes the Glint360K dataset, the largest cleaned face recognition dataset:

### Dataset Statistics

- **Total images**: 17,091,657
- **Identities**: 360,232  
- **Average images per identity**: 47.4
- **Face alignment**: Same as MS1M-V2

### Performance Results

Evaluation on major benchmarks shows state-of-the-art results:

| Test Set | Metric | MS1M-V2 | Glint360K |
|----------|--------|---------|-----------|
| IJB-C | TAR@FAR=1e-4 | 96.4% | **97.3%** |
| Megaface | TAR@FAR=1e-6 (Id) | 98.3% | **99.1%** |
| Megaface | TAR@FAR=1e-6 (Ver) | 98.6% | **99.1%** |

Sources: [recognition/partial_fc/README.md:19-41](), [recognition/partial_fc/README.md:34-41]()

## Framework Integration

### PyTorch Integration

The PyTorch implementation has been merged into the main ArcFace framework:

```
recognition/partial_fc/pytorch/ → recognition/arcface_torch/
```

### MXNet Implementation

The MXNet version remains as a standalone implementation with:

- Complete training pipeline in `train_memory.py`
- Memory bank management in `memory_module.py`
- Optimization routines in `optimizer.py`
- Evaluation callbacks in `callbacks.py`

Sources: [recognition/partial_fc/pytorch/README.md:1-4](), [recognition/partial_fc/mxnet/train_memory.py:1-174]()

---

# Page: Other Face Recognition Methods

# Other Face Recognition Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recognition/README.md](recognition/README.md)

</details>



## Purpose and Scope

This document covers additional face recognition methods implemented in InsightFace beyond the core ArcFace and PartialFC approaches. These methods represent specialized techniques and improvements that address specific challenges in face recognition, including handling noisy data, improving generalization, and enhancing training efficiency.

For information about the primary ArcFace implementations, see [ArcFace](#2.1). For large-scale distributed training with PartialFC, see [Partial FC](#2.2).

## Overview

The InsightFace toolkit implements several advanced face recognition methods that complement the primary ArcFace approach. These methods address specific challenges in face recognition:

| Method | Year | Conference | Primary Contribution |
|--------|------|------------|---------------------|
| SubCenter ArcFace | 2020 | ECCV | Handles noisy training data with multiple subcenters |
| VPL | 2021 | CVPR | Variational prototype learning for better generalization |
| IDMMD | 2022 | NeurIPS | Inter-domain mixup for multi-domain learning |

Sources: [recognition/README.md:37-41]()

## SubCenter ArcFace

SubCenter ArcFace extends the traditional ArcFace loss function to handle noisy training data by introducing multiple subcenters for each class identity. This approach is particularly effective when dealing with datasets that contain mislabeled samples or significant intra-class variations.

### Key Features

- **Multiple Subcenters**: Each class is represented by multiple subcenters rather than a single center
- **Noise Robustness**: Improved tolerance to label noise and outliers in training data
- **Backward Compatibility**: Maintains compatibility with standard ArcFace training pipelines

### Architecture Integration

```mermaid
graph LR
    subgraph "SubCenter ArcFace Training Pipeline"
        INPUT["Input Batch"] --> BACKBONE["Backbone Network"]
        BACKBONE --> FEATURES["Feature Embeddings"]
        FEATURES --> SUBCENTER["SubCenter Layer"]
        SUBCENTER --> LOSS["SubCenter ArcFace Loss"]
        
        subgraph "SubCenter Computation"
            SUBCENTER --> SC1["Subcenter 1"]
            SUBCENTER --> SC2["Subcenter 2"]
            SUBCENTER --> SCK["Subcenter K"]
            SC1 --> SELECT["Select Best Subcenter"]
            SC2 --> SELECT
            SCK --> SELECT
        end
        
        SELECT --> LOSS
        LOSS --> OPTIMIZER["Optimizer Update"]
    end
    
    style INPUT fill:#e1f5fe
    style BACKBONE fill:#f3e5f5
    style FEATURES fill:#e8f5e8
    style SUBCENTER fill:#fff3e0
    style LOSS fill:#ffebee
```

Sources: [recognition/README.md:37]()

## VPL (Variational Prototype Learning)

VPL introduces variational inference to face recognition training, enabling better handling of uncertainty and improved generalization through prototype-based learning. This method is particularly effective for scenarios with limited training data or domain adaptation requirements.

### Core Concepts

- **Variational Prototypes**: Uses probabilistic prototypes instead of deterministic centers
- **Uncertainty Modeling**: Incorporates uncertainty estimation in the embedding space
- **Improved Generalization**: Better performance on unseen domains and limited data scenarios

### Training Process

```mermaid
graph TB
    subgraph "VPL Training Architecture"
        INPUT["Input Images"] --> ENCODER["Feature Encoder"]
        ENCODER --> LATENT["Latent Embeddings"]
        
        subgraph "Variational Component"
            LATENT --> MEAN["Mean Network μ"]
            LATENT --> VAR["Variance Network σ²"]
            MEAN --> PROTO["Prototype Distribution"]
            VAR --> PROTO
        end
        
        PROTO --> SAMPLE["Sample Prototypes"]
        SAMPLE --> SIMILARITY["Similarity Computation"]
        SIMILARITY --> VPL_LOSS["VPL Loss"]
        
        subgraph "Loss Components"
            VPL_LOSS --> RECON["Reconstruction Loss"]
            VPL_LOSS --> KL["KL Divergence"]
            VPL_LOSS --> CLASSIFY["Classification Loss"]
        end
    end
    
    style INPUT fill:#e1f5fe
    style ENCODER fill:#f3e5f5
    style LATENT fill:#e8f5e8
    style PROTO fill:#fff3e0
    style VPL_LOSS fill:#ffebee
```

Sources: [recognition/README.md:38]()

## IDMMD (Inter-Domain Mixup for Multi-Domain Learning)

IDMMD addresses the challenge of training face recognition models across multiple domains by introducing inter-domain mixup techniques. This method improves domain generalization and reduces domain gap in face recognition systems.

### Method Overview

- **Inter-Domain Mixup**: Mixes features from different domains during training
- **Domain Adaptation**: Improves generalization across different data distributions
- **Multi-Domain Training**: Simultaneously trains on multiple face recognition datasets

### Implementation Flow

```mermaid
graph LR
    subgraph "IDMMD Training Pipeline"
        DOMAIN1["Domain 1 Data"] --> EXTRACT1["Feature Extraction"]
        DOMAIN2["Domain 2 Data"] --> EXTRACT2["Feature Extraction"]
        
        EXTRACT1 --> MIXUP["Inter-Domain Mixup"]
        EXTRACT2 --> MIXUP
        
        subgraph "Mixup Process"
            MIXUP --> LAMBDA["Sample λ ~ Beta(α,α)"]
            LAMBDA --> MIX_FEAT["Mixed Features"]
            LAMBDA --> MIX_LABEL["Mixed Labels"]
        end
        
        MIX_FEAT --> CLASSIFIER["Domain Classifier"]
        MIX_LABEL --> CLASSIFIER
        CLASSIFIER --> IDMMD_LOSS["IDMMD Loss"]
        
        subgraph "Loss Components"
            IDMMD_LOSS --> RECOG_LOSS["Recognition Loss"]
            IDMMD_LOSS --> DOMAIN_LOSS["Domain Loss"]
            IDMMD_LOSS --> MIXUP_LOSS["Mixup Loss"]
        end
    end
    
    style DOMAIN1 fill:#e1f5fe
    style DOMAIN2 fill:#e1f5fe
    style MIXUP fill:#fff3e0
    style IDMMD_LOSS fill:#ffebee
```

Sources: [recognition/README.md:41]()

## Framework Integration

These alternative face recognition methods integrate seamlessly with the InsightFace framework architecture, sharing common components while providing specialized training and inference capabilities.

### Common Framework Components

```mermaid
graph TB
    subgraph "InsightFace Framework Integration"
        subgraph "Shared Components"
            BACKBONE["Backbone Networks"]
            DATALOADER["Data Loaders"]
            EVAL["Evaluation Metrics"]
            DEPLOY["Model Deployment"]
        end
        
        subgraph "Method-Specific Components"
            SUBCENTER_IMPL["SubCenter Implementation"]
            VPL_IMPL["VPL Implementation"]
            IDMMD_IMPL["IDMMD Implementation"]
        end
        
        subgraph "Training Pipeline"
            TRAIN_LOOP["Training Loop"]
            LOSS_COMP["Loss Computation"]
            OPTIM["Optimization"]
        end
        
        BACKBONE --> SUBCENTER_IMPL
        BACKBONE --> VPL_IMPL
        BACKBONE --> IDMMD_IMPL
        
        DATALOADER --> TRAIN_LOOP
        TRAIN_LOOP --> LOSS_COMP
        LOSS_COMP --> OPTIM
        
        SUBCENTER_IMPL --> LOSS_COMP
        VPL_IMPL --> LOSS_COMP
        IDMMD_IMPL --> LOSS_COMP
        
        EVAL --> DEPLOY
    end
    
    style BACKBONE fill:#e1f5fe
    style DATALOADER fill:#f3e5f5
    style EVAL fill:#e8f5e8
    style DEPLOY fill:#fff3e0
```

### Directory Structure

The alternative face recognition methods are organized within the InsightFace repository structure:

| Method | Directory Location | Key Files |
|--------|-------------------|-----------|
| SubCenter ArcFace | `recognition/subcenter_arcface/` | Training scripts, loss implementations |
| VPL | `recognition/vpl/` | Variational components, prototype learning |
| IDMMD | `recognition/idmmd/` | Inter-domain mixup implementation |

Sources: [recognition/README.md:37-41]()

## Usage and Configuration

Each method provides specific configuration options and training procedures tailored to their unique approaches:

### Training Configuration

- **SubCenter ArcFace**: Requires specification of subcenter count and noise tolerance parameters
- **VPL**: Needs variational component configuration and prototype learning settings
- **IDMMD**: Requires multi-domain dataset configuration and mixup parameters

### Performance Characteristics

These methods complement the primary ArcFace approach by addressing specific scenarios:

- Use **SubCenter ArcFace** for datasets with significant label noise
- Use **VPL** for limited data scenarios or domain adaptation
- Use **IDMMD** for multi-domain training requirements

Sources: [recognition/README.md:28-42]()

---

# Page: Face Detection and Alignment

# Face Detection and Alignment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [alignment/README.md](alignment/README.md)
- [detection/scrfd/README.md](detection/scrfd/README.md)
- [web-demos/README.md](web-demos/README.md)
- [web-demos/swapping_discord/README.md](web-demos/swapping_discord/README.md)

</details>



## Purpose and Scope

This document covers the face detection and alignment components of the InsightFace toolkit, which form the essential preprocessing steps in the face analysis pipeline. Face detection locates face regions in images, while face alignment normalizes facial landmarks to enable consistent feature extraction.

For detailed information about specific detection methods, see [SCRFD Face Detection](#3.1). For comprehensive coverage of alignment techniques, see [Face Alignment Methods](#3.2). For face recognition methods that utilize these preprocessing steps, see [Face Recognition Methods](#2).

## Face Analysis Pipeline Overview

Face detection and alignment serve as the foundation for all subsequent face analysis tasks. The following diagram illustrates their role in the overall pipeline:

```mermaid
graph LR
    INPUT["Input Image/Video"] --> DETECT["Face Detection"]
    DETECT --> ALIGN["Face Alignment"]
    ALIGN --> EXTRACT["Feature Extraction"]
    EXTRACT --> APPS["Applications"]
    
    subgraph "Detection Methods"
        SCRFD["SCRFD"]
        RETINAFACE["RetinaFace"]
        BLAZEFACE["BlazeFace"]
    end
    
    subgraph "Alignment Methods"
        SDUNETS["SDUNets"]
        SIMPLEREG["SimpleRegression"]
        SYNTHETICS["Face Synthetics"]
    end
    
    subgraph "Applications"
        RECOGNITION["Face Recognition"]
        VERIFICATION["Face Verification"]
        SWAPPING["Face Swapping"]
    end
    
    DETECT --> SCRFD
    DETECT --> RETINAFACE
    DETECT --> BLAZEFACE
    
    ALIGN --> SDUNETS
    ALIGN --> SIMPLEREG
    ALIGN --> SYNTHETICS
    
    EXTRACT --> RECOGNITION
    EXTRACT --> VERIFICATION
    EXTRACT --> SWAPPING
```

Sources: [README.md:160-200](), [alignment/README.md:28-36]()

## Face Detection Methods

Face detection in InsightFace focuses on accurate and efficient localization of face regions with optional keypoint prediction. The toolkit provides multiple detection approaches optimized for different deployment scenarios.

### Supported Detection Methods

| Method | Paper | Implementation Path | Key Features |
|--------|-------|-------------------|--------------|
| SCRFD | ICLR'2022 | `detection/scrfd/` | Efficient, NAS-optimized, multiple variants |
| RetinaFace | CVPR'2020 | `detection/retinaface/` | Multi-level face localization, keypoint prediction |
| BlazeFace | - | `detection/blazeface_paddle/` | Lightweight, mobile-optimized |

### SCRFD Performance Characteristics

SCRFD offers multiple model variants with different computational requirements:

| Model | Easy | Medium | Hard | FLOPs | Params(M) | Inference(ms) |
|-------|------|--------|------|-------|-----------|---------------|
| SCRFD_500M | 90.57 | 88.12 | 68.51 | 500M | 0.57 | 3.6 |
| SCRFD_2.5G | 93.78 | 92.16 | 77.87 | 2.5G | 0.67 | 4.2 |
| SCRFD_10G | 95.16 | 93.87 | 83.05 | 10G | 3.86 | 4.9 |
| SCRFD_34G | 96.06 | 94.92 | 85.29 | 34G | 9.80 | 11.7 |

Sources: [README.md:172-174](), [detection/scrfd/README.md:121-131]()

## Face Alignment Methods

Face alignment normalizes detected faces by localizing facial landmarks and applying geometric transformations. InsightFace provides multiple alignment approaches with different accuracy-speed trade-offs.

### Method Overview

The following diagram shows the relationship between different alignment methods and their code implementations:

```mermaid
graph TB
    subgraph "Alignment Methods"
        HEATMAP["SDUNets (Heatmap-based)"]
        COORDINATE["SimpleRegression (Coordinate-based)"]
        SYNTHETICS["Face Synthetics (Synthetic data)"]
    end
    
    subgraph "Implementation Files"
        HEATMAP_CODE["alignment/heatmap/"]
        COORD_CODE["alignment/coordinate_reg/"]
        SYNTH_CODE["alignment/synthetics/"]
    end
    
    subgraph "Core Components"
        DATASETS["alignment/_datasets_/"]
        EVALUATION["alignment/_evaluation_/"]
    end
    
    HEATMAP --> HEATMAP_CODE
    COORDINATE --> COORD_CODE
    SYNTHETICS --> SYNTH_CODE
    
    HEATMAP_CODE --> DATASETS
    COORD_CODE --> DATASETS
    SYNTH_CODE --> DATASETS
    
    HEATMAP_CODE --> EVALUATION
    COORD_CODE --> EVALUATION
    SYNTH_CODE --> EVALUATION
```

Sources: [alignment/README.md:33-35](), [README.md:193-195]()

### SDUNets (Stacked Dense U-Nets)

SDUNets represents a heatmap-based approach published in BMVC'2018, utilizing stacked dense U-Net architectures with dual transformers for robust face alignment. This method predicts facial landmarks through heatmap regression.

**Key characteristics:**
- Heatmap-based landmark prediction
- Dual transformer architecture
- Robust to pose variations
- Implementation: `alignment/heatmap/`

### SimpleRegression

SimpleRegression provides lightweight facial landmark models optimized for mobile deployment. Unlike heatmap-based methods, it performs direct coordinate regression from loose cropped face images.

**Key characteristics:**
- Direct coordinate regression
- Lightweight model design
- Fast inference for mobile devices
- Input: loose cropped face images
- Output: direct landmark coordinates
- Implementation: `alignment/coordinate_reg/`

### Alignment By Face Synthetics

This method leverages synthetic face data to improve alignment robustness across diverse conditions and demographics.

**Key characteristics:**
- Synthetic data augmentation
- Enhanced generalization
- Implementation: `alignment/synthetics/`

Sources: [README.md:197-199](), [alignment/README.md:33-35]()

## Integration Pipeline

The following diagram illustrates how detection and alignment methods integrate within the InsightFace ecosystem:

```mermaid
graph TB
    subgraph "Python Package Integration"
        FACEANALYSIS["insightface.app.FaceAnalysis"]
        DETECTION_MODELS["Detection Models"]
        ALIGNMENT_MODELS["Alignment Models"]
    end
    
    subgraph "Model Zoo"
        BUFFALO["buffalo_l"]
        ANTELOPE["antelopev2"]
        SCRFD_MODELS["SCRFD variants"]
    end
    
    subgraph "Deployment Formats"
        ONNX["ONNX Models"]
        TENSORRT["TensorRT"]
        MOBILE["Mobile Formats"]
    end
    
    subgraph "Applications"
        WEBDEMO["Web Demos"]
        DISCORD["Discord Bot"]
        CPP_SDK["C++ SDK"]
    end
    
    FACEANALYSIS --> DETECTION_MODELS
    FACEANALYSIS --> ALIGNMENT_MODELS
    
    DETECTION_MODELS --> BUFFALO
    DETECTION_MODELS --> ANTELOPE
    DETECTION_MODELS --> SCRFD_MODELS
    
    DETECTION_MODELS --> ONNX
    ALIGNMENT_MODELS --> ONNX
    
    ONNX --> TENSORRT
    ONNX --> MOBILE
    
    TENSORRT --> WEBDEMO
    MOBILE --> DISCORD
    ONNX --> CPP_SDK
```

Sources: [README.md:88](), [web-demos/README.md:14-18](), [web-demos/swapping_discord/README.md:120-160]()

## Performance Considerations

Face detection and alignment performance directly impacts downstream applications. The choice of methods depends on specific deployment requirements:

### Computational Trade-offs

| Scenario | Recommended Detection | Recommended Alignment | Rationale |
|----------|----------------------|----------------------|-----------|
| Mobile/Edge | SCRFD_500M | SimpleRegression | Minimal computational overhead |
| Server/Cloud | SCRFD_10G/34G | SDUNets | Higher accuracy for batch processing |
| Real-time Video | SCRFD_2.5G | SimpleRegression | Balanced accuracy and speed |

### Memory and Latency

Detection and alignment models are typically loaded together in production deployments. The `FaceAnalysis` class in the Python package handles this integration automatically, managing model loading and pipeline execution.

Sources: [detection/scrfd/README.md:41-49](), [README.md:84-88]()

---

# Page: SCRFD Face Detection

# SCRFD Face Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [detection/scrfd/README.md](detection/scrfd/README.md)
- [web-demos/README.md](web-demos/README.md)
- [web-demos/swapping_discord/README.md](web-demos/swapping_discord/README.md)

</details>



## Purpose and Scope

This document covers the SCRFD (Sample and Computation Redistribution for efficient Face Detection) system within the InsightFace toolkit. SCRFD is a high-accuracy, efficient face detection method that provides multiple model variants optimized for different computational budgets and deployment scenarios.

For information about other face detection methods in InsightFace, see the broader Face Detection and Alignment overview at [3](#3). For face recognition methods that typically follow face detection in the processing pipeline, see [2](#2).

## Overview

SCRFD is an efficient face detection approach initially described in an arXiv paper and accepted by ICLR-2022. The method focuses on sample and computation redistribution to achieve high accuracy while maintaining computational efficiency across different resource constraints.

The system provides multiple model variants ranging from 500M to 34G FLOPs, with some variants including facial keypoint prediction capabilities. All models are evaluated on VGA resolution (640x480) and optimized for real-time inference.

### SCRFD Model Variants Architecture

```mermaid
graph TD
    subgraph "SCRFD Model Family"
        SCRFD_500M["SCRFD_500M<br/>500M FLOPs, 0.57M params"]
        SCRFD_1G["SCRFD_1G<br/>1G FLOPs, 0.64M params"]
        SCRFD_2_5G["SCRFD_2.5G<br/>2.5G FLOPs, 0.67M params"]
        SCRFD_10G["SCRFD_10G<br/>10G FLOPs, 3.86M params"]
        SCRFD_34G["SCRFD_34G<br/>34G FLOPs, 9.80M params"]
    end
    
    subgraph "Keypoint Variants"
        SCRFD_500M_KPS["SCRFD_500M_KPS<br/>500M FLOPs, 0.57M params"]
        SCRFD_2_5G_KPS["SCRFD_2.5G_KPS<br/>2.5G FLOPs, 0.82M params"]
        SCRFD_10G_KPS["SCRFD_10G_KPS<br/>10G FLOPs, 4.23M params"]
    end
    
    subgraph "Backbone Types"
        DEPTH_WISE["Depth-wise Conv<br/>(Mobile Family)"]
        BASIC_RES["Basic Res<br/>(Lightweight)"]
        BOTTLENECK_RES["Bottleneck Res<br/>(High Performance)"]
    end
    
    SCRFD_500M --> DEPTH_WISE
    SCRFD_2_5G --> BASIC_RES
    SCRFD_34G --> BOTTLENECK_RES
    
    SCRFD_500M -.-> SCRFD_500M_KPS
    SCRFD_2_5G -.-> SCRFD_2_5G_KPS
    SCRFD_10G -.-> SCRFD_10G_KPS
```

Sources: [detection/scrfd/README.md:119-131]()

## Performance Characteristics

### Accuracy and Efficiency Metrics

SCRFD models achieve state-of-the-art performance across different computational budgets. The performance is measured on the WIDERFace dataset using Easy, Medium, and Hard subsets:

| Model | Easy | Medium | Hard | FLOPs | Params(M) | Inference(ms) |
|-------|------|--------|------|-------|-----------|---------------|
| SCRFD_500M | 90.57 | 88.12 | 68.51 | 500M | 0.57 | 3.6 |
| SCRFD_1G | 92.38 | 90.57 | 74.80 | 1G | 0.64 | 4.1 |
| SCRFD_2.5G | 93.78 | 92.16 | 77.87 | 2.5G | 0.67 | 4.2 |
| SCRFD_10G | 95.16 | 93.87 | 83.05 | 10G | 3.86 | 4.9 |
| SCRFD_34G | 96.06 | 94.92 | 85.29 | 34G | 9.80 | 11.7 |

### CPU Performance

SCRFD-0.5GF demonstrates efficient CPU inference capabilities:
- **640x480 resolution**: 28.3ms (single-thread AMD Ryzen 9 3950X)
- **320x240 resolution**: 11.4ms (single-thread AMD Ryzen 9 3950X)

Sources: [detection/scrfd/README.md:121-131](), [detection/scrfd/README.md:41-49]()

## Implementation Architecture

### SCRFD Code Structure

```mermaid
graph TB
    subgraph "Training Pipeline"
        CONFIGS["configs/scrfd/<br/>scrfd_*.py"]
        TRAIN_SCRIPT["tools/dist_train.sh"]
        TEST_SCRIPT["tools/test_widerface.py"]
    end
    
    subgraph "Model Conversion"
        ONNX_CONVERTER["tools/scrfd2onnx.py"]
        INFERENCE_TOOL["tools/scrfd.py"]
    end
    
    subgraph "Network Search"
        SEARCH_CONFIGS["search_tools/generate_configs_2.5g.py"]
        SEARCH_TRAIN["search_tools/search_train.sh"]
        SEARCH_TEST["search_tools/search_test.sh"]
    end
    
    subgraph "Data Preparation"
        WIDERFACE_DATA["data/retinaface/<br/>train/, val/"]
        ANNOTATIONS["labelv2.txt"]
    end
    
    subgraph "Framework Integration"
        MMDETECTION["mmdetection framework"]
        MMCV["mmcv library"]
    end
    
    CONFIGS --> TRAIN_SCRIPT
    TRAIN_SCRIPT --> TEST_SCRIPT
    TRAIN_SCRIPT --> ONNX_CONVERTER
    ONNX_CONVERTER --> INFERENCE_TOOL
    
    SEARCH_CONFIGS --> SEARCH_TRAIN
    SEARCH_TRAIN --> SEARCH_TEST
    
    WIDERFACE_DATA --> TRAIN_SCRIPT
    ANNOTATIONS --> TRAIN_SCRIPT
    
    MMDETECTION --> TRAIN_SCRIPT
    MMCV --> MMDETECTION
```

Sources: [detection/scrfd/README.md:104-105](), [detection/scrfd/README.md:137-138](), [detection/scrfd/README.md:146-147](), [detection/scrfd/README.md:154-167]()

## Training and Evaluation

### Training Process

SCRFD uses the mmdetection framework for training. The training process involves:

1. **Environment Setup**: Requires mmcv-full (versions 1.2.6 or 1.3.3 tested) and mmdetection installation
2. **Data Preparation**: Uses WIDERFace dataset with specific annotation format
3. **Distributed Training**: Supports multi-GPU training with example 4-GPU setup

Example training command:
```bash
CUDA_VISIBLE_DEVICES="0,1,2,3" PORT=29701 bash ./tools/dist_train.sh ./configs/scrfd/scrfd_1g.py 4
```

### Evaluation Pipeline

WIDERFace evaluation uses a pure Python script without Matlab dependency:

```bash
GPU=0
GROUP=scrfd
TASK=scrfd_2.5g
CUDA_VISIBLE_DEVICES="$GPU" python -u tools/test_widerface.py ./configs/"$GROUP"/"$TASK".py ./work_dirs/"$TASK"/model.pth --mode 0 --out wouts
```

### Annotation Format

The annotation format follows a specific structure for each image:
```
# <image_path> image_width image_height
bbox_x1 bbox_y1 bbox_x2 bbox_y2 (<keypoint,3>*N)
```

Sources: [detection/scrfd/README.md:53-60](), [detection/scrfd/README.md:102-105](), [detection/scrfd/README.md:108-116](), [detection/scrfd/README.md:82-97]()

## Network Architecture Search

SCRFD supports automated network architecture search through a two-step process:

### Search Pipeline

```mermaid
graph TD
    subgraph "Step 1: Backbone Search"
        GENERATE_CONFIGS1["generate_configs_2.5g.py --mode 1"]
        BACKBONE_CONFIGS["configs/scrfdgen2.5g/<br/>scrfdgen2.5g_1.py to scrfdgen2.5g_64.py"]
        TRAIN_BACKBONES["Train 64 configs<br/>for 80 epochs"]
        TEST_BACKBONES["Test WIDERFace<br/>precision"]
    end
    
    subgraph "Step 2: Overall Search"
        SELECT_TEMPLATE["Select top accurate<br/>config as template"]
        GENERATE_CONFIGS2["generate_configs_2.5g.py --mode 2 --template N"]
        OVERALL_CONFIGS["New generated configs"]
        FINAL_SELECTION["Select top accurate<br/>final model"]
    end
    
    GENERATE_CONFIGS1 --> BACKBONE_CONFIGS
    BACKBONE_CONFIGS --> TRAIN_BACKBONES
    TRAIN_BACKBONES --> TEST_BACKBONES
    TEST_BACKBONES --> SELECT_TEMPLATE
    SELECT_TEMPLATE --> GENERATE_CONFIGS2
    GENERATE_CONFIGS2 --> OVERALL_CONFIGS
    OVERALL_CONFIGS --> FINAL_SELECTION
```

The search targets hard mAP performance for candidate model selection and provides automated configuration generation for different computational budgets.

Sources: [detection/scrfd/README.md:148-167]()

## Deployment and Integration

### Model Conversion and Inference

SCRFD provides comprehensive deployment support through multiple conversion and inference tools:

1. **ONNX Conversion**: `tools/scrfd2onnx.py` converts trained models to ONNX format with dynamic input support
2. **ONNX Inference**: `tools/scrfd.py` provides ONNXRuntime-based inference
3. **Optimization**: Models can be optimized with onnx-simplifier for specific input shapes

### Third-Party Integration

SCRFD has been integrated into multiple deployment frameworks:

- **Mobile**: ncnn-android-scrfd for Android deployment
- **C++ Inference**: MNN, TNN, NCNN, and ONNXRuntime implementations
- **Python Services**: TensorRT Python integration
- **Commercial Applications**: Modelscope demos for rotated face and card detection

### InsightFace Ecosystem Integration

```mermaid
graph LR
    subgraph "InsightFace Python Package"
        FACE_ANALYSIS["FaceAnalysis class"]
        MODEL_ROUTER["Model Router"]
        AUTO_DOWNLOAD["Auto Download"]
    end
    
    subgraph "SCRFD Models"
        SCRFD_MODELS["SCRFD_500M, 1G, 2.5G,<br/>10G, 34G variants"]
        SCRFD_KPS["SCRFD_*_KPS variants"]
    end
    
    subgraph "Web Services"
        DISCORD_BOT["Picsi.AI Discord Bot"]
        WEB_DEMOS["Web Demos"]
        API_ENDPOINTS["API Endpoints"]
    end
    
    FACE_ANALYSIS --> MODEL_ROUTER
    MODEL_ROUTER --> AUTO_DOWNLOAD
    AUTO_DOWNLOAD --> SCRFD_MODELS
    AUTO_DOWNLOAD --> SCRFD_KPS
    
    SCRFD_MODELS --> DISCORD_BOT
    SCRFD_MODELS --> WEB_DEMOS
    SCRFD_MODELS --> API_ENDPOINTS
```

Sources: [detection/scrfd/README.md:135-142](), [detection/scrfd/README.md:174-183](), [README.md:172-178]()

## Performance Comparison

SCRFD demonstrates superior efficiency compared to existing methods:

### ResNet Family Comparison

| Method | Backbone | Easy | Medium | Hard | Params(M) | FLOPs(G) | Inference(ms) |
|--------|----------|------|--------|------|-----------|----------|---------------|
| DSFD (CVPR19) | ResNet152 | 94.29 | 91.47 | 71.39 | 120.06 | 259.55 | 55.6 |
| RetinaFace (CVPR20) | ResNet50 | 94.92 | 91.90 | 64.17 | 29.50 | 37.59 | 21.7 |
| **SCRFD-34GF** | Bottleneck Res | **96.06** | **94.92** | **85.29** | **9.80** | **34.13** | **11.7** |

### Mobile Family Comparison

| Method | Backbone | Easy | Medium | Hard | Params(M) | FLOPs(G) | Inference(ms) |
|--------|----------|------|--------|------|-----------|----------|---------------|
| RetinaFace (CVPR20) | MobileNet0.25 | 87.78 | 81.16 | 47.32 | 0.44 | 0.802 | 7.9 |
| **SCRFD-0.5GF** | Depth-wise Conv | **90.57** | **88.12** | **68.51** | **0.57** | **0.508** | **3.6** |

The comparison shows SCRFD achieving better accuracy with significantly reduced computational requirements and faster inference times.

Sources: [detection/scrfd/README.md:13-38]()

---

# Page: Face Alignment Methods

# Face Alignment Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [alignment/README.md](alignment/README.md)

</details>



## Purpose and Scope

This document covers the face alignment methods implemented in the InsightFace project. Face alignment is a crucial preprocessing step that normalizes face images by locating facial landmarks and transforming faces to a canonical pose before feature extraction. The methods documented here focus on accurate landmark detection and geometric alignment for improved face recognition performance.

For face detection methods that precede alignment in the pipeline, see [SCRFD Face Detection](#3.1). For face recognition methods that use aligned faces, see [Face Recognition Methods](#2).

## Overview

Face alignment in InsightFace serves as the bridge between face detection and feature extraction in the analysis pipeline. The alignment process takes detected face bounding boxes and produces normalized, aligned face images suitable for downstream recognition tasks.

```mermaid
graph LR
    subgraph "Face Analysis Pipeline"
        Detection["Face Detection<br/>(SCRFD/RetinaFace)"] --> Alignment["Face Alignment<br/>(SDUNets/SimpleRegression)"]
        Alignment --> Recognition["Face Recognition<br/>(ArcFace/PartialFC)"]
    end
    
    subgraph "Alignment Process"
        Input["Raw Face Crop"] --> Landmarks["Landmark Detection"]
        Landmarks --> Transform["Geometric Transform"]
        Transform --> Normalized["Normalized Face"]
    end
    
    Detection --> Input
    Normalized --> Recognition
```

Sources: [alignment/README.md:1-43]()

## Supported Methods

InsightFace implements three primary face alignment approaches, each with distinct characteristics and use cases:

| Method | Type | Publication | Implementation Path |
|--------|------|-------------|-------------------|
| SDUNets | Heatmap-based | BMVC'2018 | `heatmap/` |
| SimpleRegression | Coordinate-based | - | `coordinate_reg/` |
| Alignment By Face Synthetics | Synthetic data | - | `synthetics/` |

```mermaid
graph TB
    subgraph "Face Alignment Methods"
        Input["Input Face Image"]
        
        subgraph "SDUNets (Heatmap)"
            SDU_Model["SDUNets Model"]
            Heatmaps["Landmark Heatmaps"]
            SDU_Points["68 Facial Points"]
        end
        
        subgraph "SimpleRegression (Coordinate)"
            Reg_Model["Regression Model"]
            Direct_Coords["Direct Coordinates"]
        end
        
        subgraph "Face Synthetics"
            Synth_Model["Synthetic Training"]
            Synth_Points["Landmark Points"]
        end
        
        Output["Aligned Face Output"]
    end
    
    Input --> SDU_Model
    Input --> Reg_Model
    Input --> Synth_Model
    
    SDU_Model --> Heatmaps
    Heatmaps --> SDU_Points
    SDU_Points --> Output
    
    Reg_Model --> Direct_Coords
    Direct_Coords --> Output
    
    Synth_Model --> Synth_Points
    Synth_Points --> Output
```

Sources: [alignment/README.md:31-36]()

## SDUNets (Heatmap-based Alignment)

SDUNets represents a heatmap-based approach to facial landmark detection, published in BMVC'2018. This method predicts probability heatmaps for each facial landmark and extracts coordinates from the peak responses.

### Implementation Structure

```mermaid
graph TB
    subgraph "SDUNets Architecture"
        InputImage["Input Face Image"]
        
        subgraph "Network Components"
            Backbone["Backbone Network"]
            HeatmapHead["Heatmap Prediction Head"]
            PostProcess["Post-processing"]
        end
        
        subgraph "Output Processing"
            Heatmaps["68 Landmark Heatmaps"]
            PeakDetection["Peak Detection"]
            Coordinates["Landmark Coordinates"]
        end
        
        Transform["Geometric Transform"]
        AlignedFace["Aligned Face"]
    end
    
    InputImage --> Backbone
    Backbone --> HeatmapHead
    HeatmapHead --> PostProcess
    PostProcess --> Heatmaps
    Heatmaps --> PeakDetection
    PeakDetection --> Coordinates
    Coordinates --> Transform
    Transform --> AlignedFace
```

The SDUNets implementation is located in the `heatmap/` directory and provides robust landmark detection through learned heatmap representations.

Sources: [alignment/README.md:33]()

## SimpleRegression (Coordinate-based Alignment)

SimpleRegression implements a direct coordinate regression approach for facial landmark detection. This method bypasses heatmap generation and directly predicts landmark coordinates, offering computational efficiency advantages.

### Key Characteristics

- **Direct Prediction**: Regresses landmark coordinates without intermediate heatmap representations
- **Computational Efficiency**: Faster inference compared to heatmap-based methods
- **Implementation Path**: Located in `coordinate_reg/` directory

```mermaid
graph LR
    subgraph "SimpleRegression Pipeline"
        Face["Face Image"] --> FeatureExtractor["Feature Extractor"]
        FeatureExtractor --> RegressionHead["Regression Head"]
        RegressionHead --> Landmarks["Landmark Coordinates"]
        Landmarks --> Alignment["Face Alignment"]
    end
    
    subgraph "Coordinate Processing"
        Landmarks --> Normalization["Coordinate Normalization"]
        Normalization --> Transform["Affine Transform"]
        Transform --> AlignedOutput["Aligned Face"]
    end
```

Sources: [alignment/README.md:34]()

## Alignment By Face Synthetics

The Face Synthetics approach leverages synthetic face data for training alignment models. This method addresses data scarcity issues and provides robust landmark detection across diverse face conditions.

### Synthetic Data Advantages

- **Data Augmentation**: Generates diverse training samples
- **Controlled Conditions**: Precise ground truth landmarks
- **Robustness**: Better generalization to unseen face variations

```mermaid
graph TB
    subgraph "Face Synthetics Alignment"
        SyntheticData["Synthetic Face Data"]
        RealData["Real Face Data"]
        
        subgraph "Training Pipeline"
            DataMixing["Data Mixing"]
            ModelTraining["Model Training"]
            ValidationSet["Validation Set"]
        end
        
        subgraph "Inference Pipeline"
            InputFace["Input Face"]
            TrainedModel["Trained Model"]
            PredictedLandmarks["Predicted Landmarks"]
        end
        
        AlignmentOutput["Aligned Face Output"]
    end
    
    SyntheticData --> DataMixing
    RealData --> DataMixing
    DataMixing --> ModelTraining
    ModelTraining --> ValidationSet
    
    InputFace --> TrainedModel
    TrainedModel --> PredictedLandmarks
    PredictedLandmarks --> AlignmentOutput
```

Sources: [alignment/README.md:35]()

## Code Organization

The alignment module follows a structured organization with dedicated directories for each method:

```mermaid
graph TB
    subgraph "Alignment Module Structure"
        AlignmentRoot["alignment/"]
        
        subgraph "Method Implementations"
            HeatmapDir["heatmap/<br/>(SDUNets)"]
            CoordRegDir["coordinate_reg/<br/>(SimpleRegression)"]
            SyntheticsDir["synthetics/<br/>(Face Synthetics)"]
        end
        
        subgraph "Supporting Components"
            DatasetsDir["_datasets_/<br/>(Training Data)"]
            EvaluationDir["_evaluation_/<br/>(Evaluation Tools)"]
            ReadmeFile["README.md<br/>(Documentation)"]
        end
    end
    
    AlignmentRoot --> HeatmapDir
    AlignmentRoot --> CoordRegDir
    AlignmentRoot --> SyntheticsDir
    AlignmentRoot --> DatasetsDir
    AlignmentRoot --> EvaluationDir
    AlignmentRoot --> ReadmeFile
```

### Key Components

- **Method Directories**: Each alignment method has its own implementation directory
- **Datasets Reference**: Links to dataset preparation and training data [alignment/README.md:21]()
- **Evaluation Tools**: Comprehensive evaluation procedures [alignment/README.md:25]()

Sources: [alignment/README.md:19-26]()

## Integration with InsightFace Pipeline

Face alignment methods integrate seamlessly with the broader InsightFace ecosystem:

```mermaid
graph LR
    subgraph "Pipeline Integration"
        Detection["Face Detection<br/>(SCRFD)"] --> AlignmentMethods["Alignment Methods"]
        
        subgraph "AlignmentMethods"
            SDUNets["SDUNets"]
            SimpleReg["SimpleRegression"]
            Synthetics["Face Synthetics"]
        end
        
        AlignmentMethods --> Recognition["Face Recognition<br/>(ArcFace)"]
        
        subgraph "Framework Support"
            PyTorch["PyTorch"]
            MXNet["MXNet"]
            PaddlePaddle["PaddlePaddle"]
        end
    end
    
    AlignmentMethods --> PyTorch
    AlignmentMethods --> MXNet
    AlignmentMethods --> PaddlePaddle
```

The alignment methods support multiple deep learning frameworks and provide consistent interfaces for integration with detection and recognition components.

Sources: [alignment/README.md:1-43]()

---

# Page: Framework Implementations

# Framework Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp-package/inspireface/CMakeLists.txt](cpp-package/inspireface/CMakeLists.txt)
- [cpp-package/inspireface/README.md](cpp-package/inspireface/README.md)
- [cpp-package/inspireface/cpp/inspireface/c_api/inspireface.cc](cpp-package/inspireface/cpp/inspireface/c_api/inspireface.cc)
- [cpp-package/inspireface/cpp/inspireface/c_api/inspireface.h](cpp-package/inspireface/cpp/inspireface/c_api/inspireface.h)
- [cpp-package/inspireface/cpp/inspireface/middleware/utils.h](cpp-package/inspireface/cpp/inspireface/middleware/utils.h)
- [cpp-package/inspireface/cpp/inspireface/version.txt](cpp-package/inspireface/cpp/inspireface/version.txt)
- [cpp-package/inspireface/cpp/test/unit/api/test_face_pipeline.cpp](cpp-package/inspireface/cpp/test/unit/api/test_face_pipeline.cpp)
- [cpp-package/inspireface/cpp/test/unit/api/test_face_track.cpp](cpp-package/inspireface/cpp/test/unit/api/test_face_track.cpp)
- [cpp-package/inspireface/cpp/test/unit/api/test_feature_hub.cpp](cpp-package/inspireface/cpp/test/unit/api/test_feature_hub.cpp)
- [cpp-package/inspireface/cpp/test/unit/api/test_feature_manage.cpp](cpp-package/inspireface/cpp/test/unit/api/test_feature_manage.cpp)
- [cpp-package/inspireface/python/inspireface/modules/__init__.py](cpp-package/inspireface/python/inspireface/modules/__init__.py)
- [cpp-package/inspireface/python/inspireface/modules/core/native.py](cpp-package/inspireface/python/inspireface/modules/core/native.py)
- [cpp-package/inspireface/python/inspireface/param.py](cpp-package/inspireface/python/inspireface/param.py)
- [cpp-package/inspireface/python/sample_face_detection.py](cpp-package/inspireface/python/sample_face_detection.py)
- [cpp-package/inspireface/python/sample_face_track_from_video.py](cpp-package/inspireface/python/sample_face_track_from_video.py)
- [detection/blazeface_paddle/README_cn.md](detection/blazeface_paddle/README_cn.md)
- [detection/blazeface_paddle/README_en.md](detection/blazeface_paddle/README_en.md)
- [recognition/arcface_paddle/README.md](recognition/arcface_paddle/README.md)
- [recognition/arcface_paddle/README_cn.md](recognition/arcface_paddle/README_cn.md)
- [recognition/arcface_paddle/README_en.md](recognition/arcface_paddle/README_en.md)
- [recognition/arcface_paddle/install_cn.md](recognition/arcface_paddle/install_cn.md)
- [recognition/arcface_paddle/install_en.md](recognition/arcface_paddle/install_en.md)
- [recognition/arcface_paddle/requirement.txt](recognition/arcface_paddle/requirement.txt)
- [recognition/arcface_paddle/tools/test_recognition.py](recognition/arcface_paddle/tools/test_recognition.py)
- [recognition/arcface_torch/README.md](recognition/arcface_torch/README.md)
- [recognition/arcface_torch/configs/base.py](recognition/arcface_torch/configs/base.py)
- [recognition/arcface_torch/configs/wf42m_pfc02_vit_h.py](recognition/arcface_torch/configs/wf42m_pfc02_vit_h.py)
- [recognition/arcface_torch/dataset.py](recognition/arcface_torch/dataset.py)
- [recognition/arcface_torch/dist.sh](recognition/arcface_torch/dist.sh)
- [recognition/arcface_torch/lr_scheduler.py](recognition/arcface_torch/lr_scheduler.py)
- [recognition/arcface_torch/train_v2.py](recognition/arcface_torch/train_v2.py)
- [recognition/arcface_torch/utils/utils_distributed_sampler.py](recognition/arcface_torch/utils/utils_distributed_sampler.py)

</details>



This document covers the different deep learning framework implementations available in InsightFace, including PyTorch, PaddlePaddle, and the cross-platform C++ SDK. Each implementation provides face recognition and detection capabilities with framework-specific optimizations and deployment options.

For core face recognition algorithms, see [Face Recognition Methods](#2). For face detection methods, see [Face Detection and Alignment](#3). For the Python package interface, see [Python Package](#5).

## Implementation Overview

InsightFace provides multiple framework implementations to support different development environments, deployment targets, and performance requirements. Each implementation maintains the core ArcFace algorithm while optimizing for specific framework capabilities.

```mermaid
graph TB
    subgraph "Framework Implementations"
        PYTORCH["PyTorch Implementation<br/>recognition/arcface_torch/"]
        PADDLE["PaddlePaddle Implementation<br/>recognition/arcface_paddle/"]
        CPP["C++ SDK (InspireFace)<br/>cpp-package/inspireface/"]
        
        subgraph "PyTorch Features"
            PT_TRAIN["Distributed Training<br/>train_v2.py"]
            PT_PFC["PartialFC<br/>partial_fc_v2.py"]
            PT_CONFIG["Config System<br/>configs/base.py"]
            PT_DATA["Dataset Handling<br/>dataset.py"]
        end
        
        subgraph "PaddlePaddle Features"
            PD_STATIC["Static Mode Training<br/>scripts/train_static.sh"]
            PD_DYNAMIC["Dynamic Mode Training<br/>scripts/train_dynamic.sh"]
            PD_MOBILE["Mobile Optimization<br/>MobileFace"]
            PD_DETECT["Face Detection<br/>BlazeFace"]
        end
        
        subgraph "C++ SDK Features"
            CPP_CROSS["Cross-Platform<br/>CMakeLists.txt"]
            CPP_BACKEND["Multiple Backends<br/>MNN/CUDA/CoreML"]
            CPP_API["C API<br/>inspireface.h"]
            CPP_PYTHON["Python Bindings<br/>python/"]
        end
        
        PYTORCH --> PT_TRAIN
        PYTORCH --> PT_PFC
        PYTORCH --> PT_CONFIG
        PYTORCH --> PT_DATA
        
        PADDLE --> PD_STATIC
        PADDLE --> PD_DYNAMIC
        PADDLE --> PD_MOBILE
        PADDLE --> PD_DETECT
        
        CPP --> CPP_CROSS
        CPP --> CPP_BACKEND
        CPP --> CPP_API
        CPP --> CPP_PYTHON
    end
```

Sources: [recognition/arcface_torch/README.md:1-50](), [recognition/arcface_paddle/README.md:1-50](), [cpp-package/inspireface/README.md:1-50]()

## Framework Comparison

| Feature | PyTorch | PaddlePaddle | C++ SDK |
|---------|---------|--------------|---------|
| **Primary Use Case** | Research & Training | Production Training | Deployment |
| **Distributed Training** | ✓ Multi-node | ✓ Multi-GPU | ✗ |
| **Mobile Support** | Limited | ✓ Optimized | ✓ Native |
| **Cross-Platform** | Limited | Limited | ✓ Full |
| **Memory Efficiency** | PartialFC | Pure FP16 | Optimized |
| **Backend Support** | CUDA | CUDA/CPU | MNN/CUDA/CoreML/RKNN |
| **API Language** | Python | Python | C/C++/Python |

Sources: [recognition/arcface_torch/README.md:92-112](), [recognition/arcface_paddle/README.md:183-235](), [cpp-package/inspireface/README.md:288-318]()

## Training Workflow Architecture

```mermaid
graph LR
    subgraph "Data Pipeline"
        DATASET["Dataset<br/>get_dataloader()"]
        MX_REC["MXNet Records<br/>MXFaceDataset"]
        IMG_FOLDER["Image Folders<br/>ImageFolder"]
        DALI["DALI Acceleration<br/>dali_data_iter()"]
    end
    
    subgraph "Model Architecture"
        BACKBONE["Backbone Networks<br/>get_model()"]
        MARGIN_LOSS["CombinedMarginLoss<br/>losses.py"]
        PARTIAL_FC["PartialFC_V2<br/>partial_fc_v2.py"]
    end
    
    subgraph "Training Process"
        TRAIN_V2["train_v2.py<br/>Main Training Script"]
        OPTIMIZER["SGD/AdamW<br/>Optimizer"]
        SCHEDULER["PolynomialLRWarmup<br/>lr_scheduler.py"]
        DIST["Distributed Training<br/>torch.distributed"]
    end
    
    subgraph "Configuration"
        BASE_CONFIG["base.py<br/>Base Configuration"]
        SPECIFIC_CONFIG["Dataset Configs<br/>ms1mv3_*.py"]
        CMD_ARGS["Command Line<br/>Arguments"]
    end
    
    DATASET --> MX_REC
    DATASET --> IMG_FOLDER
    DATASET --> DALI
    
    MX_REC --> TRAIN_V2
    BACKBONE --> MARGIN_LOSS
    MARGIN_LOSS --> PARTIAL_FC
    PARTIAL_FC --> TRAIN_V2
    
    BASE_CONFIG --> TRAIN_V2
    SPECIFIC_CONFIG --> TRAIN_V2
    CMD_ARGS --> TRAIN_V2
    
    TRAIN_V2 --> OPTIMIZER
    TRAIN_V2 --> SCHEDULER
    TRAIN_V2 --> DIST
```

Sources: [recognition/arcface_torch/train_v2.py:1-50](), [recognition/arcface_torch/dataset.py:19-78](), [recognition/arcface_torch/configs/base.py:1-60]()

## Deployment Architecture

```mermaid
graph TB
    subgraph "Training Outputs"
        PT_MODEL["PyTorch Models<br/>.pt files"]
        PD_MODEL["PaddlePaddle Models<br/>.pdparams files"]
        ONNX_MODEL["ONNX Models<br/>.onnx files"]
    end
    
    subgraph "Inference Backends"
        MNN_BACKEND["MNN Backend<br/>CPU/GPU/NPU"]
        CUDA_BACKEND["CUDA Backend<br/>TensorRT"]
        COREML_BACKEND["CoreML Backend<br/>Apple ANE"]
        RKNN_BACKEND["RKNN Backend<br/>Rockchip NPU"]
    end
    
    subgraph "Deployment Targets"
        SERVER["Server Deployment<br/>Linux x86_64"]
        MOBILE["Mobile Deployment<br/>iOS/Android"]
        EDGE["Edge Devices<br/>Rockchip/Jetson"]
        EMBEDDED["Embedded Systems<br/>ARM Cortex"]
    end
    
    subgraph "Language Interfaces"
        C_API["C API<br/>inspireface.h"]
        CPP_API["C++ API<br/>inspireface.hpp"]
        PYTHON_API["Python API<br/>inspireface module"]
        JAVA_API["Java API<br/>Android SDK"]
    end
    
    PT_MODEL --> ONNX_MODEL
    PD_MODEL --> ONNX_MODEL
    
    ONNX_MODEL --> MNN_BACKEND
    ONNX_MODEL --> CUDA_BACKEND
    ONNX_MODEL --> COREML_BACKEND
    ONNX_MODEL --> RKNN_BACKEND
    
    MNN_BACKEND --> SERVER
    MNN_BACKEND --> MOBILE
    CUDA_BACKEND --> SERVER
    COREML_BACKEND --> MOBILE
    RKNN_BACKEND --> EDGE
    
    SERVER --> C_API
    MOBILE --> CPP_API
    EDGE --> PYTHON_API
    EMBEDDED --> JAVA_API
```

Sources: [cpp-package/inspireface/CMakeLists.txt:88-124](), [cpp-package/inspireface/README.md:261-318](), [cpp-package/inspireface/cpp/inspireface/c_api/inspireface.h:1-50]()

## Configuration Management

### PyTorch Configuration System

The PyTorch implementation uses a hierarchical configuration system with base configurations and dataset-specific overrides:

```python
# Base configuration in configs/base.py
config.network = "r50"
config.embedding_size = 512
config.batch_size = 128
config.optimizer = "sgd"
config.sample_rate = 1
```

**Key Configuration Files:**
- `configs/base.py` - Base configuration template
- `configs/ms1mv3_r50.py` - MS1MV3 dataset with ResNet-50
- `configs/wf42m_pfc02_r100.py` - WebFace42M with PartialFC

Sources: [recognition/arcface_torch/configs/base.py:8-30]()

### PaddlePaddle Configuration System

PaddlePaddle uses YAML-based configuration with modular includes:

```yaml
# blazeface_fpn_ssh_1000e.yml
_BASE_: [
  '../datasets/wider_face.yml',
  '../runtime.yml', 
  '_base_/optimizer_1000e.yml',
  '_base_/blazeface_fpn.yml'
]
```

Sources: [detection/blazeface_paddle/README_en.md:96-124]()

### C++ SDK Configuration

The C++ SDK uses compile-time CMake options and runtime API parameters:

```cmake
# CMake Build Options
option(ISF_ENABLE_TENSORRT "Enable TensorRT" OFF)
option(ISF_ENABLE_RKNN "Use RKNPU" OFF)
option(ISF_ENABLE_APPLE_EXTENSION "Enable CoreML" OFF)
```

```c
// Runtime Session Configuration
HFSessionCustomParameter parameter = {0};
parameter.enable_recognition = 1;
parameter.enable_liveness = 1;
parameter.enable_mask_detect = 1;
```

Sources: [cpp-package/inspireface/CMakeLists.txt:88-156](), [cpp-package/inspireface/cpp/inspireface/c_api/inspireface.h:385-396]()

## Performance Optimization Strategies

### Memory Optimization

**PartialFC for Large-Scale Training:**
- Samples negative classes dynamically
- Reduces GPU memory from 32GB to ~6GB for 1.4M identities
- Maintains accuracy while providing 3x speed improvement

**Pure FP16 Training (PaddlePaddle):**
- Supports up to 60M identities on 8 V100 GPUs
- Better memory efficiency than mixed precision

### Computational Optimization

**DALI Data Loading:**
```python
# Enable DALI for faster data loading
def dali_data_iter(batch_size, rec_file, idx_file, 
                   num_threads, local_rank, dali_aug=False):
    # Hardware-accelerated data preprocessing
```

**Multi-Backend Support (C++ SDK):**
- MNN for CPU optimization
- CUDA/TensorRT for GPU acceleration  
- CoreML for Apple Neural Engine
- RKNN for Rockchip NPU

Sources: [recognition/arcface_torch/README.md:161-191](), [recognition/arcface_paddle/README.md:222-235](), [recognition/arcface_torch/dataset.py:193-264]()

## Cross-Platform Deployment

### Platform Support Matrix

The C++ SDK provides comprehensive cross-platform support:

| Platform | Architecture | Backend | Status |
|----------|-------------|---------|--------|
| Linux | x86_64 | CPU/CUDA | ✓ |
| Linux | ARM64 | CPU/NPU | ✓ |
| Linux | ARMv7 | CPU/NPU | ✓ |
| macOS | Intel/Apple Silicon | CPU/CoreML | ✓ |
| iOS | ARM64 | CPU/CoreML/ANE | ✓ |
| Android | ARM64/ARMv7 | CPU/GPU | ✓ |
| Windows | x86_64 | CPU/CUDA | ✓ |

### Build System Architecture

```mermaid
graph TB
    subgraph "Build Configuration"
        CMAKE["CMakeLists.txt<br/>Main Build Script"]
        TOOLCHAIN["Toolchain Files<br/>Cross-compilation"]
        DOCKER["Docker Images<br/>Multi-platform Build"]
    end
    
    subgraph "Platform-Specific Builds"
        LINUX_BUILD["Linux Build<br/>build.sh"]
        IOS_BUILD["iOS Build<br/>build_ios.sh"] 
        ANDROID_BUILD["Android Build<br/>build_android.sh"]
        TENSORRT_BUILD["TensorRT Build<br/>build_linux_tensorrt.sh"]
    end
    
    subgraph "Output Artifacts"
        STATIC_LIB["Static Libraries<br/>libInspireFace.a"]
        SHARED_LIB["Shared Libraries<br/>libInspireFace.so"]
        FRAMEWORK["iOS Framework<br/>InspireFace.framework"]
        AAR["Android AAR<br/>inspireface.aar"]
    end
    
    CMAKE --> LINUX_BUILD
    CMAKE --> IOS_BUILD
    CMAKE --> ANDROID_BUILD
    CMAKE --> TENSORRT_BUILD
    
    LINUX_BUILD --> STATIC_LIB
    LINUX_BUILD --> SHARED_LIB
    IOS_BUILD --> FRAMEWORK
    ANDROID_BUILD --> AAR
```

Sources: [cpp-package/inspireface/CMakeLists.txt:1-50](), [cpp-package/inspireface/README.md:204-275]()

## API Integration Patterns

### Session Management Pattern

All implementations follow a consistent session-based API pattern:

```c
// C API Session Creation
HFSessionCustomParameter parameter = {0};
parameter.enable_recognition = 1;
HFSession session;
HFCreateInspireFaceSession(parameter, HF_DETECT_MODE_ALWAYS_DETECT, 
                          5, 320, -1, &session);
```

```python
# Python API Session Creation  
opt = isf.HF_ENABLE_FACE_RECOGNITION | isf.HF_ENABLE_QUALITY
session = isf.InspireFaceSession(opt, isf.HF_DETECT_MODE_ALWAYS_DETECT)
```

### Image Processing Pipeline

```mermaid
graph LR
    subgraph "Input Processing"
        RAW_IMAGE["Raw Image<br/>cv::Mat/np.array"]
        IMAGE_STREAM["HFImageStream<br/>Format Conversion"]
        IMAGE_BITMAP["HFImageBitmap<br/>Memory Management"]
    end
    
    subgraph "Face Processing"
        FACE_DETECT["HFExecuteFaceTrack<br/>Face Detection"]
        FACE_FEATURE["HFFaceFeatureExtract<br/>Feature Extraction"]
        FACE_PIPELINE["HFFacePipelineProcess<br/>Extended Analysis"]
    end
    
    subgraph "Output Processing"
        FACE_DATA["HFMultipleFaceData<br/>Detection Results"]
        FACE_FEATURE_DATA["HFFaceFeature<br/>512D Embeddings"]
        EXTENDED_DATA["HFFaceExtended<br/>Quality/Liveness/Mask"]
    end
    
    RAW_IMAGE --> IMAGE_STREAM
    IMAGE_STREAM --> IMAGE_BITMAP
    IMAGE_BITMAP --> FACE_DETECT
    
    FACE_DETECT --> FACE_DATA
    FACE_DATA --> FACE_FEATURE
    FACE_DATA --> FACE_PIPELINE
    
    FACE_FEATURE --> FACE_FEATURE_DATA
    FACE_PIPELINE --> EXTENDED_DATA
```

Sources: [cpp-package/inspireface/cpp/inspireface/c_api/inspireface.h:24-248](), [cpp-package/inspireface/python/sample_face_detection.py:23-45]()

## Framework-Specific Optimizations

### PyTorch Distributed Training

The PyTorch implementation supports large-scale distributed training with specialized optimizations:

```python
# Multi-node distributed setup
torchrun --nproc_per_node=8 --nnodes=2 --node_rank=0 \
         --master_addr="ip1" --master_port=12581 \
         train_v2.py configs/wf42m_pfc02_16gpus_r100
```

**Key Features:**
- Automatic mixed precision (AMP) support
- Gradient compression hooks
- Dynamic sampling with PartialFC
- Large dataset support (WebFace42M: 42.5M images)

Sources: [recognition/arcface_torch/train_v2.py:85-135](), [recognition/arcface_torch/README.md:38-50]()

### PaddlePaddle Static/Dynamic Modes

PaddlePaddle provides both static and dynamic graph modes for different optimization needs:

```bash
# Static mode training (better performance)
sh scripts/train_static.sh

# Dynamic mode training (easier debugging)  
sh scripts/train_dynamic.sh
```

**Performance Comparison:**
- Static mode: 60M identities on 8 V100 GPUs
- Dynamic mode: 59M identities on 8 V100 GPUs
- Pure FP16 precision for maximum efficiency

Sources: [recognition/arcface_paddle/README.md:116-126](), [recognition/arcface_paddle/README.md:222-235]()

### C++ SDK Backend Switching

The C++ SDK supports runtime backend selection based on hardware capabilities:

```cpp
// Enable different inference backends
#define ISF_ENABLE_TENSORRT     // NVIDIA GPU acceleration
#define ISF_ENABLE_RKNN        // Rockchip NPU acceleration  
#define ISF_ENABLE_APPLE_EXTENSION  // Apple CoreML acceleration
```

**Backend Selection Logic:**
1. Hardware detection at runtime
2. Automatic backend selection based on capabilities
3. Fallback to CPU implementation if specialized hardware unavailable

Sources: [cpp-package/inspireface/CMakeLists.txt:88-156](), [cpp-package/inspireface/cpp/inspireface/c_api/inspireface.cc:14-17]()

---

# Page: PyTorch Implementation

# PyTorch Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [challenges/iccv21-mfr/tutorial_pytorch_cn.md](challenges/iccv21-mfr/tutorial_pytorch_cn.md)
- [recognition/arcface_torch/README.md](recognition/arcface_torch/README.md)
- [recognition/arcface_torch/backbones/__init__.py](recognition/arcface_torch/backbones/__init__.py)
- [recognition/arcface_torch/backbones/iresnet2060.py](recognition/arcface_torch/backbones/iresnet2060.py)
- [recognition/arcface_torch/backbones/mobilefacenet.py](recognition/arcface_torch/backbones/mobilefacenet.py)
- [recognition/arcface_torch/configs/base.py](recognition/arcface_torch/configs/base.py)
- [recognition/arcface_torch/configs/wf42m_pfc02_vit_h.py](recognition/arcface_torch/configs/wf42m_pfc02_vit_h.py)
- [recognition/arcface_torch/dataset.py](recognition/arcface_torch/dataset.py)
- [recognition/arcface_torch/dist.sh](recognition/arcface_torch/dist.sh)
- [recognition/arcface_torch/docs/eval.md](recognition/arcface_torch/docs/eval.md)
- [recognition/arcface_torch/docs/install.md](recognition/arcface_torch/docs/install.md)
- [recognition/arcface_torch/docs/modelzoo.md](recognition/arcface_torch/docs/modelzoo.md)
- [recognition/arcface_torch/docs/prepare_webface42m.md](recognition/arcface_torch/docs/prepare_webface42m.md)
- [recognition/arcface_torch/docs/speed_benchmark.md](recognition/arcface_torch/docs/speed_benchmark.md)
- [recognition/arcface_torch/eval/__init__.py](recognition/arcface_torch/eval/__init__.py)
- [recognition/arcface_torch/eval/verification.py](recognition/arcface_torch/eval/verification.py)
- [recognition/arcface_torch/eval_ijbc.py](recognition/arcface_torch/eval_ijbc.py)
- [recognition/arcface_torch/losses.py](recognition/arcface_torch/losses.py)
- [recognition/arcface_torch/lr_scheduler.py](recognition/arcface_torch/lr_scheduler.py)
- [recognition/arcface_torch/requirement.txt](recognition/arcface_torch/requirement.txt)
- [recognition/arcface_torch/run.sh](recognition/arcface_torch/run.sh)
- [recognition/arcface_torch/torch2onnx.py](recognition/arcface_torch/torch2onnx.py)
- [recognition/arcface_torch/train_v2.py](recognition/arcface_torch/train_v2.py)
- [recognition/arcface_torch/utils/plot.py](recognition/arcface_torch/utils/plot.py)
- [recognition/arcface_torch/utils/utils_callbacks.py](recognition/arcface_torch/utils/utils_callbacks.py)
- [recognition/arcface_torch/utils/utils_distributed_sampler.py](recognition/arcface_torch/utils/utils_distributed_sampler.py)
- [recognition/arcface_torch/utils/utils_logging.py](recognition/arcface_torch/utils/utils_logging.py)

</details>



## Purpose and Scope

The PyTorch implementation provides a comprehensive training and evaluation framework for the ArcFace algorithm, supporting distributed training, multiple backbone architectures, and large-scale datasets. This implementation is specifically designed for face recognition tasks and includes advanced features like Partial FC for efficient large-scale training, mixed precision training, and support for datasets up to 42 million images.

For information about other framework implementations, see [PaddlePaddle Implementation](#4.2). For the high-level Python package interface, see [Python Package](#5).

## System Architecture

### Training Pipeline Architecture

```mermaid
graph TB
    subgraph "Training Pipeline"
        CFG["config (base.py)"] --> TRAIN["train_v2.py"]
        TRAIN --> LOADER["get_dataloader()"]
        TRAIN --> BACKBONE["get_model()"]
        TRAIN --> LOSS["CombinedMarginLoss"]
        TRAIN --> PFC["PartialFC_V2"]
        
        LOADER --> DATASET["MXFaceDataset"]
        LOADER --> DALI["DALIWarper"]
        LOADER --> SYNTHETIC["SyntheticDataset"]
        
        BACKBONE --> IRESNET["iresnet50/100/200"]
        BACKBONE --> MOBILENET["MobileFaceNet"]
        BACKBONE --> VIT["VisionTransformer"]
        
        PFC --> OPTIMIZER["SGD/AdamW"]
        OPTIMIZER --> SCHEDULER["PolynomialLRWarmup"]
        
        TRAIN --> CALLBACKS["CallBackVerification"]
        TRAIN --> LOGGING["CallBackLogging"]
        TRAIN --> WANDB["WandB Logger"]
    end
    
    subgraph "Data Sources"
        MS1MV3["MS1MV3 Dataset"]
        GLINT360K["Glint360K Dataset"]
        WF42M["WebFace42M Dataset"]
        CUSTOM["Custom Dataset"]
    end
    
    subgraph "Output"
        MODEL["model.pt"]
        ONNX["model.onnx"]
        LOGS["training.log"]
        TENSORBOARD["TensorBoard"]
    end
    
    MS1MV3 --> LOADER
    GLINT360K --> LOADER
    WF42M --> LOADER
    CUSTOM --> LOADER
    
    TRAIN --> MODEL
    TRAIN --> LOGS
    TRAIN --> TENSORBOARD
    MODEL --> ONNX
```

**Sources:** [recognition/arcface_torch/train_v2.py:1-258](), [recognition/arcface_torch/dataset.py:19-77](), [recognition/arcface_torch/backbones/__init__.py:5-93]()

### Configuration System

```mermaid
graph LR
    subgraph "Configuration Hierarchy"
        BASE["base.py"] --> SPECIFIC["ms1mv3_r50.py"]
        BASE --> LARGE["wf42m_pfc02_vit_h.py"]
        BASE --> CUSTOM["custom_config.py"]
        
        BASE --> MARGIN["margin_list (1.0, 0.5, 0.0)"]
        BASE --> NETWORK["network = 'r50'"]
        BASE --> EMBEDDING["embedding_size = 512"]
        BASE --> BATCH["batch_size = 128"]
        BASE --> OPTIMIZER_CONFIG["optimizer = 'sgd'"]
        BASE --> LR["lr = 0.1"]
        BASE --> PARTIALFC["sample_rate = 1"]
        BASE --> FP16["fp16 = False"]
        BASE --> DALI_CONFIG["dali = False"]
        
        SPECIFIC --> OVERRIDE["Override specific params"]
        LARGE --> VITH["network = 'vit_h'"]
        LARGE --> ADAMW["optimizer = 'adamw'"]
        LARGE --> SAMPLE_RATE["sample_rate = 0.5"]
    end
    
    subgraph "Runtime Configuration"
        CONFIG["get_config()"] --> PARSED["EasyDict Config"]
        PARSED --> TRAIN_PARAMS["Training Parameters"]
        PARSED --> MODEL_PARAMS["Model Parameters"]
        PARSED --> DATA_PARAMS["Data Parameters"]
    end
    
    BASE --> CONFIG
    SPECIFIC --> CONFIG
    LARGE --> CONFIG
```

**Sources:** [recognition/arcface_torch/configs/base.py:1-60](), [recognition/arcface_torch/configs/wf42m_pfc02_vit_h.py:1-29](), [recognition/arcface_torch/utils/utils_config.py]()

## Core Components

### Backbone Model Factory

The `get_model()` function serves as the central factory for all backbone architectures:

| Model Type | Network Name | Parameters | Use Case |
|------------|--------------|------------|----------|
| ResNet | `r18`, `r34`, `r50`, `r100`, `r200` | Standard ResNet variants | General face recognition |
| MobileFaceNet | `mbf`, `mbf_large` | Lightweight mobile models | Mobile deployment |
| Vision Transformer | `vit_t`, `vit_s`, `vit_b`, `vit_l`, `vit_h` | Transformer-based models | Large-scale training |
| Custom ResNet | `r2060` | Very deep ResNet | Specialized applications |

**Sources:** [recognition/arcface_torch/backbones/__init__.py:5-93](), [recognition/arcface_torch/backbones/mobilefacenet.py:1-148]()

### Loss Function Implementation

```mermaid
graph TB
    subgraph "Loss Functions"
        COMBINED["CombinedMarginLoss"] --> ARCFACE_LOGIC["ArcFace Logic"]
        COMBINED --> COSFACE_LOGIC["CosFace Logic"]
        COMBINED --> FILTERING["Interclass Filtering"]
        
        ARCFACE_LOGIC --> MARGIN_CALC["cos(θ + m)"]
        COSFACE_LOGIC --> COSINE_CALC["cos(θ) - m"]
        FILTERING --> THRESHOLD["interclass_filtering_threshold"]
        
        STANDALONE_ARCFACE["ArcFace"] --> SIMPLE_MARGIN["Simple Margin"]
        STANDALONE_COSFACE["CosFace"] --> COSINE_MARGIN["Cosine Margin"]
        
        COMBINED --> SCALE["Scale Factor s=64"]
        STANDALONE_ARCFACE --> SCALE
        STANDALONE_COSFACE --> SCALE
    end
    
    subgraph "Parameters"
        M1["m1 = 1.0 (multiplicative)"]
        M2["m2 = 0.5 (additive)"]
        M3["m3 = 0.0 (cosine)"]
        S["s = 64 (scale)"]
    end
    
    M1 --> COMBINED
    M2 --> COMBINED
    M3 --> COMBINED
    S --> COMBINED
```

**Sources:** [recognition/arcface_torch/losses.py:5-101]()

### Dataset and Data Loading

```mermaid
graph TB
    subgraph "DataLoader Factory"
        GET_DATALOADER["get_dataloader()"] --> FORMAT_CHECK["Check Data Format"]
        FORMAT_CHECK --> SYNTHETIC_PATH["root_dir == 'synthetic'"]
        FORMAT_CHECK --> MXNET_PATH["train.rec + train.idx exist"]
        FORMAT_CHECK --> FOLDER_PATH["ImageFolder format"]
        FORMAT_CHECK --> DALI_PATH["dali = True"]
        
        SYNTHETIC_PATH --> SYNTHETIC_DATASET["SyntheticDataset"]
        MXNET_PATH --> MXFACE_DATASET["MXFaceDataset"]
        FOLDER_PATH --> IMAGE_FOLDER["ImageFolder"]
        DALI_PATH --> DALI_ITER["dali_data_iter()"]
        
        MXFACE_DATASET --> RECORD_IO["mx.recordio.MXIndexedRecordIO"]
        DALI_ITER --> DALI_PIPELINE["DALI Pipeline"]
        
        GET_DATALOADER --> DISTRIBUTED_SAMPLER["DistributedSampler"]
        GET_DATALOADER --> DATALOADER_X["DataLoaderX"]
        
        DATALOADER_X --> BACKGROUND_GEN["BackgroundGenerator"]
        BACKGROUND_GEN --> PREFETCH["CUDA Stream Prefetch"]
    end
    
    subgraph "Data Transforms"
        TRANSFORMS["transforms.Compose"] --> FLIP["RandomHorizontalFlip"]
        TRANSFORMS --> TENSOR["ToTensor"]
        TRANSFORMS --> NORMALIZE["Normalize(0.5, 0.5)"]
        
        DALI_PIPELINE --> DALI_TRANSFORMS["DALI Augmentations"]
        DALI_TRANSFORMS --> DALI_RESIZE["Random Resize"]
        DALI_TRANSFORMS --> DALI_BLUR["Gaussian Blur"]
        DALI_TRANSFORMS --> DALI_HSV["HSV Adjustment"]
    end
```

**Sources:** [recognition/arcface_torch/dataset.py:19-284]()

## Training and Optimization

### Distributed Training Workflow

```mermaid
graph TB
    subgraph "Distributed Training Setup"
        TORCHRUN["torchrun --nproc_per_node=8"] --> INIT_PROCESS["distributed.init_process_group()"]
        INIT_PROCESS --> RANK_SETUP["rank, local_rank, world_size"]
        RANK_SETUP --> CUDA_DEVICE["torch.cuda.set_device(local_rank)"]
        
        BACKBONE_SETUP["backbone = get_model()"] --> DDP["DistributedDataParallel"]
        DDP --> STATIC_GRAPH["_set_static_graph()"]
        DDP --> COMM_HOOK["fp16_compress_hook"]
        
        PARTIAL_FC_SETUP["PartialFC_V2"] --> DISTRIBUTED_FC["Distributed Classification"]
        DISTRIBUTED_FC --> SAMPLE_RATE["sample_rate for large datasets"]
        
        OPTIMIZER_SETUP["SGD/AdamW"] --> PARAM_GROUPS["backbone + partial_fc params"]
        PARAM_GROUPS --> LR_SCHEDULER["PolynomialLRWarmup"]
        
        TRAINING_LOOP["Training Loop"] --> FORWARD["local_embeddings = backbone(img)"]
        FORWARD --> LOSS_CALC["loss = partial_fc(embeddings, labels)"]
        LOSS_CALC --> BACKWARD["loss.backward()"]
        BACKWARD --> GRADIENT_CLIP["clip_grad_norm_()"]
        GRADIENT_CLIP --> OPTIMIZER_STEP["optimizer.step()"]
        OPTIMIZER_STEP --> LR_STEP["scheduler.step()"]
    end
    
    subgraph "Mixed Precision"
        FP16_CHECK["cfg.fp16"] --> AMP_SCALER["GradScaler"]
        AMP_SCALER --> SCALE_LOSS["amp.scale(loss)"]
        SCALE_LOSS --> UNSCALE["amp.unscale_()"]
        UNSCALE --> AMP_STEP["amp.step()"]
        AMP_STEP --> AMP_UPDATE["amp.update()"]
    end
    
    subgraph "Checkpointing"
        SAVE_STATES["cfg.save_all_states"] --> CHECKPOINT_SAVE["checkpoint_gpu_{rank}.pt"]
        CHECKPOINT_SAVE --> BACKBONE_STATE["state_dict_backbone"]
        CHECKPOINT_SAVE --> SOFTMAX_STATE["state_dict_softmax_fc"]
        CHECKPOINT_SAVE --> OPTIMIZER_STATE["state_optimizer"]
        CHECKPOINT_SAVE --> SCHEDULER_STATE["state_lr_scheduler"]
        
        RESUME_CHECK["cfg.resume"] --> LOAD_CHECKPOINT["torch.load(checkpoint)"]
        LOAD_CHECKPOINT --> RESTORE_STATES["Restore all states"]
    end
```

**Sources:** [recognition/arcface_torch/train_v2.py:25-258](), [recognition/arcface_torch/lr_scheduler.py:6-43]()

### Partial FC Architecture

Partial FC is a key optimization for large-scale training that reduces memory usage and increases training speed:

```mermaid
graph TB
    subgraph "Partial FC Implementation"
        PARTIAL_FC["PartialFC_V2"] --> MARGIN_LOSS["margin_loss"]
        PARTIAL_FC --> EMBEDDING_SIZE["embedding_size = 512"]
        PARTIAL_FC --> NUM_CLASSES["num_classes (up to 29M)"]
        PARTIAL_FC --> SAMPLE_RATE["sample_rate (0.1 to 1.0)"]
        
        FORWARD_CALL["forward(embeddings, labels)"] --> SAMPLE_CLASSES["Sample subset of classes"]
        SAMPLE_CLASSES --> COMPUTE_LOGITS["Compute logits for sampled classes"]
        COMPUTE_LOGITS --> APPLY_MARGIN["Apply margin loss"]
        APPLY_MARGIN --> SOFTMAX["Softmax computation"]
        SOFTMAX --> CROSS_ENTROPY["Cross entropy loss"]
        
        MEMORY_SAVINGS["Memory Savings"] --> SPARSE_UPDATE["Only update sampled class weights"]
        SPARSE_UPDATE --> REDUCED_MEMORY["3x less GPU memory"]
        REDUCED_MEMORY --> FASTER_TRAINING["2.5x faster training"]
    end
    
    subgraph "Performance Comparison"
        DATA_PARALLEL["Data Parallel"] --> MEMORY_LIMIT["Limited by GPU memory"]
        MODEL_PARALLEL["Model Parallel"] --> COMMUNICATION_OVERHEAD["Communication overhead"]
        PARTIAL_FC_OPT["Partial FC"] --> SCALABLE["Scalable to 29M identities"]
        
        SPEED_COMPARISON["Speed (samples/sec)"] --> DP_SPEED["Data: 1672 (1.4M ids)"]
        SPEED_COMPARISON --> MP_SPEED["Model: 3043 (1.4M ids)"]
        SPEED_COMPARISON --> PFC_SPEED["Partial: 4738 (1.4M ids)"]
    end
```

**Sources:** [recognition/arcface_torch/partial_fc_v2.py](), [recognition/arcface_torch/README.md:161-191]()

### Performance Benchmarks

According to the speed benchmarks, Partial FC provides significant advantages:

| Number of Identities | Data Parallel | Model Parallel | Partial FC 0.1 |
|----------------------|---------------|----------------|----------------|
| 125,000 | 4,681 | 4,824 | 5,004 |
| 1,400,000 | 1,672 | 3,043 | 4,738 |
| 5,500,000 | - | 1,389 | 3,975 |
| 29,000,000 | - | - | 1,855 |

**Sources:** [recognition/arcface_torch/README.md:172-190](), [recognition/arcface_torch/docs/speed_benchmark.md:63-94]()

## Model Conversion and Deployment

### ONNX Conversion Pipeline

```mermaid
graph TB
    subgraph "Model Conversion"
        PYTORCH_MODEL["model.pt"] --> CONVERT_ONNX["convert_onnx()"]
        CONVERT_ONNX --> LOAD_WEIGHTS["torch.load(path_module)"]
        LOAD_WEIGHTS --> LOAD_STATE["net.load_state_dict()"]
        LOAD_STATE --> TORCH_EXPORT["torch.onnx.export()"]
        
        TORCH_EXPORT --> ONNX_MODEL["model.onnx"]
        ONNX_MODEL --> SIMPLIFY_CHECK["simplify = True"]
        SIMPLIFY_CHECK --> ONNX_SIMPLIFY["onnxsim.simplify()"]
        ONNX_SIMPLIFY --> FINAL_ONNX["Optimized ONNX"]
        
        DUMMY_INPUT["Random 112x112x3 image"] --> NORMALIZE["(img/255 - 0.5) / 0.5"]
        NORMALIZE --> TORCH_TENSOR["torch.Tensor"]
        TORCH_TENSOR --> TORCH_EXPORT
        
        BATCH_DIMENSION["Dynamic batch dimension"] --> ONNX_MODEL
        OPSET_VERSION["opset_version = 11"] --> TORCH_EXPORT
    end
    
    subgraph "CLI Interface"
        TORCH2ONNX["torch2onnx.py"] --> INPUT_ARG["--input backbone.pth"]
        TORCH2ONNX --> OUTPUT_ARG["--output model.onnx"]
        TORCH2ONNX --> NETWORK_ARG["--network r50"]
        TORCH2ONNX --> SIMPLIFY_ARG["--simplify True"]
        
        AUTO_DETECT["Auto-detect from directory"] --> MODEL_PT["model.pt"]
        MODEL_PT --> GET_MODEL["get_model(network)"]
        GET_MODEL --> CONVERT_ONNX
    end
```

**Sources:** [recognition/arcface_torch/torch2onnx.py:6-54]()

### Evaluation Framework

```mermaid
graph TB
    subgraph "Evaluation Pipeline"
        EVAL_IJBC["eval_ijbc.py"] --> LOAD_MODEL["Load PyTorch model"]
        EVAL_IJBC --> LOAD_IMAGES["Load IJB-C images"]
        EVAL_IJBC --> EXTRACT_FEATURES["Extract embeddings"]
        EVAL_IJBC --> TEMPLATE_AGGREGATION["Template aggregation"]
        EVAL_IJBC --> VERIFICATION["Template verification"]
        
        LOAD_MODEL --> EMBEDDING_CLASS["Embedding class"]
        EMBEDDING_CLASS --> FACE_ALIGNMENT["5-point alignment"]
        EMBEDDING_CLASS --> BATCH_PROCESSING["Batch processing"]
        
        EXTRACT_FEATURES --> FLIP_TEST["Flip test augmentation"]
        FLIP_TEST --> FEATURE_NORM["Feature normalization"]
        FEATURE_NORM --> TEMPLATE_AGGREGATION
        
        TEMPLATE_AGGREGATION --> MEDIA_AGGREGATION["Media-level aggregation"]
        MEDIA_AGGREGATION --> TEMPLATE_FEATURES["Template features"]
        TEMPLATE_FEATURES --> VERIFICATION
        
        VERIFICATION --> SIMILARITY_SCORES["Cosine similarity"]
        SIMILARITY_SCORES --> ROC_CURVE["ROC curve"]
        ROC_CURVE --> METRICS["TPR@FAR metrics"]
    end
    
    subgraph "Validation Datasets"
        LFW["LFW"] --> LOAD_BIN["load_bin()"]
        CFP_FP["CFP-FP"] --> LOAD_BIN
        AGEDB_30["AgeDB-30"] --> LOAD_BIN
        IJB_C["IJB-C"] --> LOAD_BIN
        
        LOAD_BIN --> ISSAME_LIST["issame_list"]
        LOAD_BIN --> IMAGE_PAIRS["Image pairs"]
        IMAGE_PAIRS --> VERIFICATION_TEST["verification.test()"]
        VERIFICATION_TEST --> ACCURACY_METRICS["Accuracy metrics"]
    end
```

**Sources:** [recognition/arcface_torch/eval_ijbc.py:54-484](), [recognition/arcface_torch/eval/verification.py:199-275](), [recognition/arcface_torch/utils/utils_callbacks.py:14-66]()

## Training Commands and Usage

### Single and Multi-GPU Training

The training system supports various distributed configurations:

```bash
# Single GPU (not recommended)
python train_v2.py configs/ms1mv3_r50_onegpu

# Single machine, 8 GPUs
torchrun --nproc_per_node=8 train_v2.py configs/ms1mv3_r50

# Multi-machine distributed training
# Node 0:
torchrun --nproc_per_node=8 --nnodes=2 --node_rank=0 --master_addr="ip1" --master_port=12581 train_v2.py configs/wf42m_pfc02_16gpus_r100

# Node 1:
torchrun --nproc_per_node=8 --nnodes=2 --node_rank=1 --master_addr="ip1" --master_port=12581 train_v2.py configs/wf42m_pfc02_16gpus_r100
```

**Sources:** [recognition/arcface_torch/README.md:22-50](), [recognition/arcface_torch/run.sh:1-2](), [recognition/arcface_torch/dist.sh:1-15]()

### Model Performance Results

The implementation achieves state-of-the-art results on standard benchmarks:

| Dataset | Backbone | MFR-ALL | IJB-C(1E-4) | IJB-C(1E-5) |
|---------|----------|---------|-------------|-------------|
| WF42M-PFC-0.2 | r100 | 96.27 | 97.70 | 96.31 |
| WF42M-PFC-0.3 | ViT-B | 97.16 | 97.91 | 97.05 |
| WF42M-PFC-0.3 | ViT-L | 97.85 | 98.00 | 97.23 |

**Sources:** [recognition/arcface_torch/README.md:94-141]()

---

# Page: PaddlePaddle Implementation

# PaddlePaddle Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [detection/blazeface_paddle/README_cn.md](detection/blazeface_paddle/README_cn.md)
- [detection/blazeface_paddle/README_en.md](detection/blazeface_paddle/README_en.md)
- [recognition/arcface_paddle/README.md](recognition/arcface_paddle/README.md)
- [recognition/arcface_paddle/README_cn.md](recognition/arcface_paddle/README_cn.md)
- [recognition/arcface_paddle/README_en.md](recognition/arcface_paddle/README_en.md)
- [recognition/arcface_paddle/install_cn.md](recognition/arcface_paddle/install_cn.md)
- [recognition/arcface_paddle/install_en.md](recognition/arcface_paddle/install_en.md)
- [recognition/arcface_paddle/requirement.txt](recognition/arcface_paddle/requirement.txt)
- [recognition/arcface_paddle/tools/test_recognition.py](recognition/arcface_paddle/tools/test_recognition.py)

</details>



The PaddlePaddle implementation provides face recognition and detection capabilities through the `Arcface-Paddle` toolkit. This implementation supports both static and dynamic execution modes, distributed training with Partial FC, and various deployment options.

## Overview

The PaddlePaddle implementation centers around the `InsightFace` class in [recognition/arcface_paddle/tools/test_recognition.py:567-706]() which orchestrates face detection and recognition pipelines. The system supports three main pre-trained models: `BlazeFace` for detection, `ArcFace` and `MobileFace` for recognition.

**Core Components Architecture**

```mermaid
graph TD
    InsightFace[InsightFace] --> Detector[Detector]
    InsightFace --> Recognizer[Recognizer]
    
    Detector --> BasePredictor[BasePredictor]
    Recognizer --> BasePredictor
    
    BasePredictor --> load_predictor["load_predictor()"]
    BasePredictor --> preprocess["preprocess()"]
    BasePredictor --> predict["predict()"]
    
    Detector --> det_config["det_config<br/>target_size: [640, 640]<br/>thresh: 0.8"]
    Recognizer --> rec_config["rec_config<br/>max_batch_size<br/>thresh: 0.45<br/>index gallery"]
    
    subgraph "Model Files"
        BlazeFace_model["BlazeFace<br/>blazeface_fpn_ssh_1000e_v1.0_infer"]
        ArcFace_model["ArcFace<br/>arcface_iresnet50_v1.0_infer"]
        MobileFace_model["MobileFace<br/>mobileface_v1.0_infer"]
    end
    
    Detector --> BlazeFace_model
    Recognizer --> ArcFace_model
    Recognizer --> MobileFace_model
```

Sources:
- [recognition/arcface_paddle/tools/test_recognition.py:567-706]()
- [recognition/arcface_paddle/tools/test_recognition.py:440-486]()
- [recognition/arcface_paddle/tools/test_recognition.py:488-565]()
- [recognition/arcface_paddle/README.md:25-33]()

## Training and Inference Pipeline

The PaddlePaddle implementation provides a complete training and inference pipeline through shell scripts and Python tools:

**Training Pipeline Architecture**

```mermaid
flowchart TD
    mx_recordio_2_images["mx_recordio_2_images.py"] --> dataset_prep["Dataset Preparation<br/>MS1M_v2/MS1M_v3"]
    
    dataset_prep --> train_config["Training Configuration<br/>configs/ms1mv2_mobileface.py"]
    train_config --> train_py["tools/train.py"]
    
    train_py --> static_mode["Static Mode<br/>scripts/train_static.sh"]
    train_py --> dynamic_mode["Dynamic Mode<br/>scripts/train_dynamic.sh"]
    
    static_mode --> validation_static["scripts/validation_static.sh"]
    dynamic_mode --> validation_dynamic["scripts/validation_dynamic.sh"]
    
    validation_static --> export_static["scripts/export_static.sh"]
    validation_dynamic --> export_dynamic["scripts/export_dynamic.sh"]
    
    export_static --> inference_model["Inference Model<br/>inference.pdmodel<br/>inference.pdiparams"]
    export_dynamic --> inference_model
    
    inference_model --> inference_script["scripts/inference.sh"]
    inference_model --> onnx_export["ONNX Export<br/>--export_type onnx"]
```

**Script Configuration System**

| Script | Purpose | Key Parameters |
|--------|---------|----------------|
| `train_static.sh` | Multi-GPU static training | `--config_file`, `--embedding_size`, `--sample_ratio` |
| `train_dynamic.sh` | Multi-GPU dynamic training | `--batch_size`, `--dataset`, `--num_classes` |
| `validation_static.sh` | Static model validation | Model checkpoints, validation datasets |
| `validation_dynamic.sh` | Dynamic model validation | LFW, CFP-FP, AgeDB-30 evaluation |
| `export_static.sh` | Static model export | PaddleInference format |
| `export_dynamic.sh` | Dynamic model export | ONNX format support |
| `inference.sh` | Model inference | Batch inference, GPU/CPU modes |

Sources:
- [recognition/arcface_paddle/README.md:90-176]()
- [recognition/arcface_paddle/README_en.md:90-176]()
- [recognition/arcface_paddle/tools/test_recognition.py:39-106]()

## Training Pipeline

The training pipeline supports both single GPU and multi-GPU distributed training scenarios. The implementation provides scripts for both static and dynamic modes of PaddlePaddle.

## Data Preparation

The data preparation process converts MXNet RecordIO datasets to image formats compatible with PaddlePaddle training:

**Data Conversion Process**

```mermaid
flowchart LR
    recordio_input["MXNet RecordIO<br/>ms1m-retinaface-t1/"] --> mx_tool["tools/mx_recordio_2_images.py<br/>--root_dir<br/>--output_dir"]
    
    mx_tool --> output_structure["MS1M_v3/<br/>├── images/<br/>│   ├── 00000001.jpg<br/>│   └── ...<br/>├── label.txt<br/>├── agedb_30.bin<br/>├── cfp_ff.bin<br/>├── cfp_fp.bin<br/>└── lfw.bin"]
    
    output_structure --> label_format["Label Format<br/>images/00000001.jpg\\t0<br/>Tab-separated values"]
    
    label_format --> train_config["Training Configuration<br/>--data_dir MS1M_v2/<br/>--label_file MS1M_v2/label.txt<br/>--num_classes 85742"]
```

**Dataset Structure Requirements**

| Component | Purpose | Format |
|-----------|---------|--------|
| `images/` | Training images | JPEG files with numeric names |
| `label.txt` | Image-to-class mapping | Tab-separated: `path\tclass_id` |
| `agedb_30.bin` | Age verification dataset | Binary verification pairs |
| `cfp_ff.bin` | Frontal-to-frontal verification | Binary verification pairs |
| `cfp_fp.bin` | Frontal-to-profile verification | Binary verification pairs |
| `lfw.bin` | Labeled Faces in Wild verification | Binary verification pairs |

Sources:
- [recognition/arcface_paddle/README.md:57-86]()
- [recognition/arcface_paddle/README_en.md:57-86]()

## Training Configuration

The training system supports both static and dynamic execution modes with configurable parameters:

**Training Parameters**

```mermaid
graph TD
    tools_train["tools/train.py"] --> config_params["Configuration Parameters"]
    
    config_params --> config_file["--config_file<br/>configs/ms1mv2_mobileface.py"]
    config_params --> embedding_size["--embedding_size 128"]
    config_params --> sample_ratio["--sample_ratio 1.0"]
    config_params --> loss_type["--loss ArcFace"]
    config_params --> batch_size["--batch_size 512"]
    config_params --> dataset_name["--dataset MS1M_v2"]
    config_params --> num_classes["--num_classes 85742"]
    config_params --> data_dir["--data_dir MS1M_v2/"]
    config_params --> label_file["--label_file MS1M_v2/label.txt"]
    config_params --> fp16_flag["--fp16 False"]
    
    subgraph "Execution Modes"
        static_sh["scripts/train_static.sh<br/>Static graph execution"]
        dynamic_sh["scripts/train_dynamic.sh<br/>Dynamic graph execution"]
    end
    
    tools_train --> static_sh
    tools_train --> dynamic_sh
```

**Training Command Examples**

Single GPU training:
```bash
export CUDA_VISIBLE_DEVICES=1
python tools/train.py \
    --config_file configs/ms1mv2_mobileface.py \
    --embedding_size 128 \
    --sample_ratio 1.0 \
    --loss ArcFace \
    --batch_size 512 \
    --dataset MS1M_v2 \
    --num_classes 85742 \
    --data_dir MS1M_v2/ \
    --label_file MS1M_v2/label.txt \
    --fp16 False
```

Multi-GPU distributed training:
- Static mode: `sh scripts/train_static.sh`
- Dynamic mode: `sh scripts/train_dynamic.sh`

Sources:
- [recognition/arcface_paddle/README.md:95-126]()
- [recognition/arcface_paddle/README_en.md:95-126]()

## Model Export and Inference

The model export process converts trained models to deployment-ready formats:

**Model Export Pipeline**

```mermaid
flowchart TD
    trained_model["Trained Model<br/>Checkpoint"] --> export_choice["Export Mode Choice"]
    
    export_choice --> export_static["scripts/export_static.sh<br/>Static graph export"]
    export_choice --> export_dynamic["scripts/export_dynamic.sh<br/>Dynamic graph export"]
    
    export_static --> paddle_format["PaddlePaddle Format<br/>├── inference.pdmodel<br/>├── inference.pdiparams<br/>└── inference.pdiparams.info"]
    export_dynamic --> paddle_format
    
    export_static --> onnx_format["ONNX Format<br/>--export_type onnx"]
    export_dynamic --> onnx_format
    
    paddle_format --> inference_deployment["Inference Deployment<br/>scripts/inference.sh"]
    onnx_format --> onnx_runtime["ONNX Runtime<br/>Cross-platform inference"]
```

**Inference Configuration**

The inference system supports multiple deployment modes through [recognition/arcface_paddle/tools/test_recognition.py:567-706]():

```mermaid
graph TD
    test_recognition["test_recognition.py"] --> predictor_config["Predictor Configuration<br/>use_gpu: True/False<br/>enable_mkldnn: True/False<br/>cpu_threads: 1"]
    
    predictor_config --> det_predictor["Detector<br/>BlazeFace model<br/>target_size: [640, 640]<br/>thresh: 0.8"]
    
    predictor_config --> rec_predictor["Recognizer<br/>ArcFace/MobileFace model<br/>max_batch_size: 1<br/>thresh: 0.45"]
    
    det_predictor --> face_detection["Face Detection<br/>predict() method"]
    rec_predictor --> face_recognition["Face Recognition<br/>predict() method"]
    
    face_detection --> pipeline_output["Pipeline Output<br/>box_list, features, labels"]
    face_recognition --> pipeline_output
```

Sources:
- [recognition/arcface_paddle/README.md:150-176]()
- [recognition/arcface_paddle/README_en.md:150-176]()
- [recognition/arcface_paddle/tools/test_recognition.py:567-706]()

## Face Detection Integration

The PaddlePaddle implementation integrates BlazeFace detection with ArcFace recognition for complete face analysis:

**BlazeFace Detection Architecture**

```mermaid
graph TD
    blazeface_config["BlazeFace Configuration<br/>configs/face_detection/blazeface_fpn_ssh_1000e.yml"] --> blazenet["BlazeNet Backbone<br/>blaze_filters<br/>double_blaze_filters<br/>act: hard_swish"]
    
    blazenet --> blazeneck["BlazeNeck<br/>neck_type: fpn_ssh<br/>in_channel: [96,96]"]
    
    blazeneck --> wider_face["WIDER FACE Training<br/>Easy: 0.9187<br/>Medium: 0.8979<br/>Hard: 0.8168"]
    
    wider_face --> inference_model["Inference Model<br/>blazeface_fpn_ssh_1000e_v1.0_infer<br/>CPU: 31.7ms<br/>GPU: 5.6ms"]
    
    inference_model --> test_blazeface["test_blazeface.py<br/>--input friends1.jpg<br/>--output ./output"]
```

**Detection Performance Metrics**

| Model | Input Size | Easy/Medium/Hard Set | CPU Time | GPU Time | Model Size |
|-------|------------|---------------------|----------|----------|------------|
| BlazeFace-FPN-SSH | 640×640 | 0.9187/0.8979/0.8168 | 31.7ms | 5.6ms | 0.646MB |
| RetinaFace | 480×640 | -/-/0.8250 | 182.0ms | 17.4ms | 1.680MB |

Sources:
- [detection/blazeface_paddle/README_en.md:32-47]()
- [detection/blazeface_paddle/README_cn.md:32-47]()

## Complete Face Analysis Pipeline

The `tools/test_recognition.py` script provides end-to-end face analysis combining detection and recognition:

**Pipeline Implementation**

```mermaid
flowchart TD
    test_recognition["test_recognition.py<br/>--det --rec<br/>--index=index.bin<br/>--input=friends2.jpg<br/>--output=./output"] --> InsightFace_init["InsightFace.__init__()<br/>Initialize predictors"]
    
    InsightFace_init --> det_predictor["Detector<br/>BlazeFace model<br/>check_model_file('BlazeFace')"]
    InsightFace_init --> rec_predictor["Recognizer<br/>ArcFace/MobileFace model<br/>check_model_file('ArcFace'/'MobileFace')"]
    
    det_predictor --> predict_np_img["predict_np_img()<br/>Face detection pipeline"]
    rec_predictor --> predict_np_img
    
    predict_np_img --> det_predict["det_predictor.predict()<br/>Box detection"]
    predict_np_img --> rec_predict["rec_predictor.predict()<br/>Feature extraction"]
    
    rec_predict --> retrieval["rec_predictor.retrieval()<br/>Index gallery matching<br/>cosine_similarity()"]
    
    retrieval --> visualization["draw()<br/>PIL ImageDraw<br/>Bounding boxes + labels"]
    
    visualization --> output_writer["output_writer.write()<br/>Save results"]
```

**Command Line Interface**

```bash
# Detection + Recognition pipeline
python3.7 tools/test_recognition.py --det --rec --index=index.bin --input=friends2.jpg --output="./output"

# Detection only
python3.7 tools/test_recognition.py --det --input=friends2.jpg --output="./output"

# Recognition only 
python3.7 tools/test_recognition.py --rec --input=friends2.jpg --output="./output"
```

**Index Gallery System**

The recognition system uses a pre-built index gallery with cosine similarity matching:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `index.bin` | Pre-computed face features | Pickle format with `label` and `feature` keys |
| `cosine_similarity()` | Feature matching | sklearn.metrics.pairwise implementation |
| `retrieval()` | Candidate selection | Top-k matching with threshold filtering |
| `cdd_num` | Candidate count | Default 5 candidates per query |
| `rec_thresh` | Similarity threshold | Default 0.45 minimum similarity |

Sources:
- [recognition/arcface_paddle/tools/test_recognition.py:567-706]()
- [recognition/arcface_paddle/tools/test_recognition.py:527-544]()
- [recognition/arcface_paddle/README.md:257-276]()

## Performance Benchmarks

The PaddlePaddle implementation provides comprehensive performance metrics across different model configurations:

### Model Performance Comparison

**Lightweight Model Performance**

| Model Structure | LFW | CFP_FP | AgeDB30 | CPU Time | GPU Time | Inference Model |
|-----------------|-----|--------|---------|----------|----------|----------------|
| MobileFace-Paddle | 0.9952 | 0.9280 | 0.9612 | 4.3ms | 2.3ms | mobileface_v1.0_infer |
| MobileFace-MXNet | 0.9950 | 0.8894 | 0.9591 | 7.3ms | 4.7ms | - |

**Verification Dataset Accuracy**

Configuration: 8 NVIDIA Tesla V100 32G, Pure FP16, BatchSize 128/1024

| Mode | Datasets | Backbone | Ratio | AgeDB30 | CFP_FP | LFW |
|------|----------|----------|--------|---------|--------|-----|
| Static | MS1MV3 | r50 | 0.1 | 0.98317 | 0.98943 | 0.99850 |
| Static | MS1MV3 | r50 | 1.0 | 0.98283 | 0.98843 | 0.99850 |
| Dynamic | MS1MV3 | r50 | 0.1 | 0.98333 | 0.98900 | 0.99833 |
| Dynamic | MS1MV3 | r50 | 1.0 | 0.98317 | 0.98900 | 0.99833 |

### Large-Scale Training Capabilities

**Maximum Identity Support**

Configuration: 8 NVIDIA Tesla V100 32G, BatchSize 64/512, SampleRatio 0.1

| Mode | Precision | ResNet50 | ResNet100 |
|------|-----------|----------|-----------|
| Framework1 (static) | AMP | 42,000,000 (31,792MiB) | 39,000,000 (31,938MiB) |
| Framework2 (dynamic) | AMP | 30,000,000 (31,702MiB) | 29,000,000 (32,286MiB) |
| Paddle (static) | Pure FP16 | 60,000,000 (32,018MiB) | 60,000,000 (32,018MiB) |
| Paddle (dynamic) | Pure FP16 | 59,000,000 (31,970MiB) | 59,000,000 (31,970MiB) |

Note: Environment variable `FLAGS_allocator_strategy=naive_best_fit` required for optimal memory allocation.

### Throughput Performance

The implementation shows superior throughput compared to other frameworks across different hardware configurations:

**Hardware Specifications:**
- BatchSize: 128/1024, SampleRatio: 0.1, Dataset: MS1MV3
- V100: Driver 450.80.02, CUDA 11.0  
- A100: Driver 460.32.03, CUDA 11.2

For detailed throughput comparisons, see the performance charts in the [PLSC repository](https://github.com/PaddlePaddle/PLSC).

Sources:
- [recognition/arcface_paddle/README.md:184-250]()
- [recognition/arcface_paddle/README_en.md:184-250]()

## Installation and Environment Setup

### Environment Requirements

The PaddlePaddle implementation requires specific environment setup for optimal performance:

**System Requirements**
- Python 3.x
- CUDA >= 10.1 (for GPU support)
- cuDNN >= 7.6.4 (for GPU support)
- NCCL >= 2.1.2 (for distributed training)
- GCC >= 8.2

**PaddlePaddle Installation**

```bash
# GPU version
pip3 install paddlepaddle-gpu==2.2.0rc0 --upgrade -i https://mirror.baidu.com/pypi/simple

# CPU version  
pip3 install paddlepaddle==2.2.0rc0 --upgrade -i https://mirror.baidu.com/pypi/simple
```

**Dependencies**

The [recognition/arcface_paddle/requirement.txt:1-16]() file specifies required packages:

```
visualdl
opencv-python==4.4.0.46
pillow
numpy
easydict
scipy
scikit-learn==0.23.2
requests
prettytable
tqdm
onnxruntime
onnx
paddle2onnx
```

Install dependencies:
```bash
pip3 install -r requirement.txt
```

### Docker Environment (Recommended)

```bash
# CPU environment
sudo docker run --name face_paddle -v $PWD:/paddle --shm-size=8G --network=host -it paddlepaddle/paddle:2.2.0rc0 /bin/bash

# GPU environment
sudo nvidia-docker run --name face_paddle -v $PWD:/paddle --shm-size=8G --network=host -it paddlepaddle/paddle:2.2.0rc0-gpu-cuda11.2-cudnn8 /bin/bash
```

### Verification

```python
import paddle
paddle.utils.run_check()
print(paddle.__version__)
```

Sources:
- [recognition/arcface_paddle/install_en.md:8-83]()
- [recognition/arcface_paddle/install_cn.md:8-83]()
- [recognition/arcface_paddle/requirement.txt:1-16]()

## Model Architecture and Key Classes

### Core API Classes

The PaddlePaddle implementation provides several key classes for face analysis:

**Main Pipeline Classes**

```mermaid
classDiagram
    class InsightFace {
        +args
        +font_path
        +det_predictor: Detector
        +rec_predictor: Recognizer
        +color_map: ColorMap
        +__init__(args, print_info)
        +predict(input_data, print_info)
        +predict_np_img(img)
        +draw(img, box_list, labels)
        +init_reader_writer(input_data)
    }
    
    class Detector {
        +det_config
        +target_size
        +thresh: float
        +__init__(det_config, predictor_config)
        +preprocess(img)
        +postprocess(np_boxes)
        +predict(img)
    }
    
    class Recognizer {
        +rec_config
        +cdd_num: int
        +thresh: float
        +max_batch_size: int
        +index_feature
        +label
        +__init__(rec_config, predictor_config)
        +preprocess(img, box_list)
        +predict(img, box_list)
        +retrieval(np_feature)
        +load_index(file_path)
    }
    
    class BasePredictor {
        +predictor_config
        +predictor
        +input_names
        +output_names
        +__init__(predictor_config)
        +load_predictor(model_file, params_file)
        +preprocess()
        +postprocess()
        +predict(img)
    }
    
    InsightFace --> Detector
    InsightFace --> Recognizer
    Detector --> BasePredictor
    Recognizer --> BasePredictor
```

**Model Download and Management**

```mermaid
classDiagram
    class ModelManager {
        +BASE_INFERENCE_MODEL_DIR
        +BASE_DOWNLOAD_URL
        +model_map
        +check_model_file(model)
        +download_with_progressbar(url, save_path)
    }
    
    class ImageReader {
        +idx: int
        +image_list: list
        +__init__(inputs)
        +__iter__()
        +__next__()
        +__len__()
    }
    
    class ImageWriter {
        +output_dir: str
        +__init__(output_dir)
        +write(image, file_name)
    }
    
    class VideoReader {
        +capture
        +file_name: str
        +__init__(inputs)
        +get_info()
        +__iter__()
        +__next__()
    }
    
    ModelManager --> ImageReader
    ModelManager --> ImageWriter
    ModelManager --> VideoReader
```

### Model File Structure

The implementation uses a standardized model file structure:

| Component | File | Purpose |
|-----------|------|---------|
| Model Graph | `inference.pdmodel` | Model architecture definition |
| Parameters | `inference.pdiparams` | Trained model weights |
| Metadata | `inference.pdiparams.info` | Parameter metadata |
| Configuration | `infer_cfg.yml` | Inference configuration |

**Model Auto-Download System**

```mermaid
graph TD
    check_model_file["check_model_file()"] --> model_exists{"Model exists?"}
    model_exists -->|No| download_model["download_with_progressbar()<br/>BASE_DOWNLOAD_URL"]
    model_exists -->|Yes| return_paths["Return model paths"]
    
    download_model --> extract_tar["tarfile.open()<br/>Extract model files"]
    extract_tar --> return_paths
    
    subgraph "Model Types"
        BlazeFace_map["BlazeFace → blazeface_fpn_ssh_1000e_v1.0_infer"]
        ArcFace_map["ArcFace → arcface_iresnet50_v1.0_infer"]
        MobileFace_map["MobileFace → mobileface_v1.0_infer"]
    end
    
    check_model_file --> BlazeFace_map
    check_model_file --> ArcFace_map
    check_model_file --> MobileFace_map
```

Sources:
- [recognition/arcface_paddle/tools/test_recognition.py:567-706]()
- [recognition/arcface_paddle/tools/test_recognition.py:440-486]()
- [recognition/arcface_paddle/tools/test_recognition.py:488-565]()
- [recognition/arcface_paddle/tools/test_recognition.py:142-199]()

## Testing and Validation

The implementation includes tools for:

1. Model validation on standard face recognition benchmarks (LFW, CFP-FP, AgeDB-30)
2. Model inference for feature extraction
3. End-to-end face recognition pipeline with detection and recognition

```bash
# Model validation
sh scripts/validation_static.sh
sh scripts/validation_dynamic.sh

# Model inference
sh scripts/inference.sh
```

Sources:
- [recognition/arcface_paddle/scripts/validation_static.sh](recognition/arcface_paddle/scripts/validation_static.sh)
- [recognition/arcface_paddle/scripts/validation_dynamic.sh](recognition/arcface_paddle/scripts/validation_dynamic.sh)
- [recognition/arcface_paddle/scripts/inference.sh](recognition/arcface_paddle/scripts/inference.sh)

## Training and Inference Pipeline Certification (TIPC)

The implementation includes a comprehensive testing framework for Training and Inference Pipeline Certification (TIPC), ensuring the robustness of the training and deployment pipeline:

```mermaid
flowchart TD
    A["TIPC Testing"] --> B["Prepare Data/Models"]
    B --> C["Run Test Scripts"]
    C --> D["Analyze Results"]
    
    subgraph "Test Types"
    E["Python Training/Inference"]
    F["Serving Deployment"]
    end
    
    C --- E
    C --- F
```

The TIPC framework tests:
1. Basic training and inference functionality
2. PaddleServing deployment capabilities
3. Multi-card distributed training
4. Mixed precision training
5. CPU and GPU inference with different configurations

Sources:
- [recognition/arcface_paddle/test_tipc/readme.md](recognition/arcface_paddle/test_tipc/readme.md)
- [recognition/arcface_paddle/test_tipc/docs/test_train_inference_python.md](recognition/arcface_paddle/test_tipc/docs/test_train_inference_python.md)
- [recognition/arcface_paddle/test_tipc/docs/test_serving.md](recognition/arcface_paddle/test_tipc/docs/test_serving.md)

## Integration with Face Detection

The PaddlePaddle implementation of InsightFace supports a full face analysis pipeline by integrating with BlazeFace, a lightweight face detection model:

```mermaid
flowchart LR
    A["Input Image"] --> B["BlazeFace Detection"]
    B --> C["Face Alignment"]
    C --> D["ArcFace/MobileFace\nFeature Extraction"]
    D --> E["Face Recognition"]
```

The detection module is implemented based on PaddleDetection:
- Supports FPN and SSH neck structures for improved accuracy
- Achieves 0.9187/0.8979/0.8168 on WIDER FACE Easy/Medium/Hard set
- Provides 5.6ms GPU inference time on 640×640 resolution

Sources:
- [detection/blazeface_paddle/README_en.md](detection/blazeface_paddle/README_en.md)
- [detection/blazeface_paddle/README_cn.md](detection/blazeface_paddle/README_cn.md)

## Summary

The PaddlePaddle implementation of InsightFace provides a complete solution for face recognition tasks:

1. **High Performance**: Achieves state-of-the-art accuracy while maintaining efficient inference
2. **Scalability**: Supports large-scale training with up to 60 million identities on 8 GPUs
3. **Flexibility**: Offers both static and dynamic execution modes for different usage scenarios
4. **Deployment Options**: Supports multiple deployment options including PaddleInference and PaddleServing
5. **Complete Pipeline**: Integrates face detection and recognition for end-to-end face analysis

The implementation is well-documented and tested, making it suitable for both research and production environments.

---

# Page: C++ SDK (InspireFace)

# C++ SDK (InspireFace)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp-package/inspireface/CMakeLists.txt](cpp-package/inspireface/CMakeLists.txt)
- [cpp-package/inspireface/README.md](cpp-package/inspireface/README.md)
- [cpp-package/inspireface/cpp/inspireface/c_api/inspireface.cc](cpp-package/inspireface/cpp/inspireface/c_api/inspireface.cc)
- [cpp-package/inspireface/cpp/inspireface/c_api/inspireface.h](cpp-package/inspireface/cpp/inspireface/c_api/inspireface.h)
- [cpp-package/inspireface/cpp/inspireface/middleware/utils.h](cpp-package/inspireface/cpp/inspireface/middleware/utils.h)
- [cpp-package/inspireface/cpp/inspireface/version.txt](cpp-package/inspireface/cpp/inspireface/version.txt)
- [cpp-package/inspireface/cpp/test/unit/api/test_face_pipeline.cpp](cpp-package/inspireface/cpp/test/unit/api/test_face_pipeline.cpp)
- [cpp-package/inspireface/cpp/test/unit/api/test_face_track.cpp](cpp-package/inspireface/cpp/test/unit/api/test_face_track.cpp)
- [cpp-package/inspireface/cpp/test/unit/api/test_feature_hub.cpp](cpp-package/inspireface/cpp/test/unit/api/test_feature_hub.cpp)
- [cpp-package/inspireface/cpp/test/unit/api/test_feature_manage.cpp](cpp-package/inspireface/cpp/test/unit/api/test_feature_manage.cpp)
- [cpp-package/inspireface/python/inspireface/modules/__init__.py](cpp-package/inspireface/python/inspireface/modules/__init__.py)
- [cpp-package/inspireface/python/inspireface/modules/core/native.py](cpp-package/inspireface/python/inspireface/modules/core/native.py)
- [cpp-package/inspireface/python/inspireface/param.py](cpp-package/inspireface/python/inspireface/param.py)
- [cpp-package/inspireface/python/sample_face_detection.py](cpp-package/inspireface/python/sample_face_detection.py)
- [cpp-package/inspireface/python/sample_face_track_from_video.py](cpp-package/inspireface/python/sample_face_track_from_video.py)

</details>



## Purpose and Scope

The InspireFace C++ SDK is a cross-platform face recognition and analysis library developed in C/C++, supporting multiple operating systems and various backend types for inference including CPU, GPU, and NPU. This document covers the SDK's architecture, core API components, session management, and usage patterns for integrating face detection, tracking, recognition, and analysis capabilities into C/C++ applications.

For information about the Python package interface, see [Python Package](#5). For framework-specific implementations in PyTorch or PaddlePaddle, see [PyTorch Implementation](#4.1) and [PaddlePaddle Implementation](#4.2).

## Architecture Overview

The InspireFace C++ SDK follows a modular architecture with clear separation between the C API interface, core implementation, and platform-specific backends.

### High-Level Architecture

```mermaid
graph TB
    subgraph "C API Layer"
        CAPI["C API Interface<br/>inspireface.h"]
        TYPES["Type Definitions<br/>intypedef.h"]
        ERRORS["Error Handling<br/>herror.h"]
    end
    
    subgraph "Core Implementation"
        SESSION["HF_FaceAlgorithmSession<br/>Session Management"]
        STREAM["HF_CameraStream<br/>Image Processing"]
        DETECTION["Face Detection<br/>& Tracking"]
        RECOGNITION["Face Recognition<br/>Feature Extraction"]
        PIPELINE["Extended Pipeline<br/>Liveness, Attributes"]
    end
    
    subgraph "Backend Engines"
        MNN["MNN Backend<br/>CPU/GPU/NPU"]
        TENSORRT["TensorRT Backend<br/>NVIDIA GPU"]
        COREML["CoreML Backend<br/>Apple ANE"]
        RKNN["RKNN Backend<br/>Rockchip NPU"]
    end
    
    subgraph "Resource Management"
        LAUNCH["Launch System<br/>Model Loading"]
        MEMORY["Memory Management<br/>Resource Tracking"]
        CONFIG["Configuration<br/>Platform Specific"]
    end
    
    CAPI --> SESSION
    CAPI --> STREAM
    SESSION --> DETECTION
    SESSION --> RECOGNITION
    SESSION --> PIPELINE
    DETECTION --> MNN
    RECOGNITION --> TENSORRT
    PIPELINE --> COREML
    DETECTION --> RKNN
    LAUNCH --> CONFIG
    MEMORY --> SESSION
```

Sources: [cpp-package/inspireface/cpp/inspireface/c_api/inspireface.h:1-50](), [cpp-package/inspireface/cpp/inspireface/c_api/inspireface.cc:1-50](), [cpp-package/inspireface/CMakeLists.txt:1-100]()

### Core API Components

```mermaid
graph LR
    subgraph "Session Creation"
        CREATE["HFCreateInspireFaceSession"]
        CUSTOM["HFSessionCustomParameter"]
        MODE["HFDetectMode"]
    end
    
    subgraph "Image Handling"
        IMGSTREAM["HFImageStream"]
        IMGDATA["HFImageData"]
        BITMAP["HFImageBitmap"]
        FORMAT["HFImageFormat"]
    end
    
    subgraph "Face Processing"
        TRACK["HFExecuteFaceTrack"]
        MULTIFACE["HFMultipleFaceData"]
        TOKEN["HFFaceBasicToken"]
        ANGLES["HFFaceEulerAngle"]
    end
    
    subgraph "Feature Extraction"
        EXTRACT["HFFaceFeatureExtract"]
        FEATURE["HFFaceFeature"]
        COMPARE["HFFaceFeatureCompare"]
    end
    
    subgraph "Extended Functions"
        PIPELINE["HFMultipleFacePipelineProcess"]
        LIVENESS["HFGetRGBLivenessConfidence"]
        QUALITY["HFGetFaceQualityConfidence"]
        ATTRIBUTE["HFGetFaceAttributeResult"]
    end
    
    CREATE --> IMGSTREAM
    IMGSTREAM --> TRACK
    TRACK --> MULTIFACE
    MULTIFACE --> EXTRACT
    EXTRACT --> FEATURE
    TRACK --> PIPELINE
    PIPELINE --> LIVENESS
    PIPELINE --> QUALITY
    PIPELINE --> ATTRIBUTE
```

Sources: [cpp-package/inspireface/cpp/inspireface/c_api/inspireface.h:385-500](), [cpp-package/inspireface/cpp/inspireface/c_api/inspireface.h:677-750]()

## Session Management

The SDK uses a session-based approach where `HFSession` handles manage the lifecycle of face analysis operations.

### Session Configuration

Sessions are configured using `HFSessionCustomParameter` or bitwise flags with `HOption`:

| Component | Enable Flag | Description |
|-----------|-------------|-------------|
| Face Recognition | `HF_ENABLE_FACE_RECOGNITION` | Enable face feature extraction |
| RGB Liveness | `HF_ENABLE_LIVENESS` | Enable anti-spoofing detection |
| IR Liveness | `HF_ENABLE_IR_LIVENESS` | Enable infrared liveness detection |
| Mask Detection | `HF_ENABLE_MASK_DETECT` | Enable face mask detection |
| Face Attributes | `HF_ENABLE_FACE_ATTRIBUTE` | Enable age, gender, race prediction |
| Face Quality | `HF_ENABLE_QUALITY` | Enable face quality assessment |
| Interaction | `HF_ENABLE_INTERACTION` | Enable blink, head movement detection |
| Face Pose | `HF_ENABLE_FACE_POSE` | Enable head pose estimation |
| Face Emotion | `HF_ENABLE_FACE_EMOTION` | Enable emotion recognition |

### Detection Modes

The SDK supports three detection modes via `HFDetectMode`:

- `HF_DETECT_MODE_ALWAYS_DETECT`: Image detection mode, suitable for single images
- `HF_DETECT_MODE_LIGHT_TRACK`: Video tracking mode for live streams and front cameras  
- `HF_DETECT_MODE_TRACK_BY_DETECTION`: High-resolution tracking for monitoring applications

Sources: [cpp-package/inspireface/cpp/inspireface/c_api/inspireface.h:30-41](), [cpp-package/inspireface/cpp/inspireface/c_api/inspireface.h:385-409](), [cpp-package/inspireface/cpp/inspireface/c_api/inspireface.cc:388-419]()

## Image Processing Pipeline

### Image Stream Creation

The SDK processes images through `HFImageStream` objects that support multiple formats and rotations:

```mermaid
graph TD
    subgraph "Image Input"
        FILE["Image File"]
        BUFFER["Raw Buffer"]
        BITMAP["HFImageBitmap"]
    end
    
    subgraph "Stream Creation"
        CREATE["HFCreateImageStream"]
        FROMFILE["HFCreateImageBitmapFromFilePath"]
        FROMBITMAP["HFCreateImageStreamFromImageBitmap"]
    end
    
    subgraph "Stream Processing"
        STREAM["HFImageStream"]
        FORMAT["Format: RGB/BGR/YUV/GRAY"]
        ROTATION["Rotation: 0/90/180/270"]
        BUFFER_SET["HFImageStreamSetBuffer"]
    end
    
    subgraph "Face Processing"
        DETECT["HFExecuteFaceTrack"]
        PROCESS["HFMultipleFacePipelineProcess"]
    end
    
    FILE --> FROMFILE
    BUFFER --> CREATE
    BITMAP --> FROMBITMAP
    CREATE --> STREAM
    FROMFILE --> STREAM
    FROMBITMAP --> STREAM
    STREAM --> FORMAT
    STREAM --> ROTATION
    STREAM --> BUFFER_SET
    STREAM --> DETECT
    STREAM --> PROCESS
```

### Supported Image Formats

The SDK supports various image formats through `HFImageFormat`:

| Format | Description | Use Case |
|--------|-------------|----------|
| `HF_STREAM_RGB` | RGB color format | Standard RGB images |
| `HF_STREAM_BGR` | BGR color format | OpenCV default format |
| `HF_STREAM_RGBA` | RGB with alpha channel | Images with transparency |
| `HF_STREAM_BGRA` | BGR with alpha channel | Graphics applications |
| `HF_STREAM_YUV_NV12` | YUV NV12 format | Mobile/camera streams |
| `HF_STREAM_YUV_NV21` | YUV NV21 format | Android camera format |
| `HF_STREAM_I420` | I420 YUV format | Video streams |
| `HF_STREAM_GRAY` | Grayscale format | IR/depth cameras |

Sources: [cpp-package/inspireface/cpp/inspireface/c_api/inspireface.h:45-55](), [cpp-package/inspireface/cpp/inspireface/c_api/inspireface.cc:24-81]()

## Face Detection and Tracking

### Face Detection Process

Face detection returns `HFMultipleFaceData` containing detected faces with bounding boxes, tracking IDs, and pose angles:

```mermaid
graph LR
    subgraph "Input"
        SESSION["HFSession"]
        IMGSTREAM["HFImageStream"]
    end
    
    subgraph "Detection Function"
        EXECUTE["HFExecuteFaceTrack"]
    end
    
    subgraph "Output Structure"
        MULTIFACE["HFMultipleFaceData"]
        NUM["detectedNum"]
        RECTS["rects[]"]
        TRACKIDS["trackIds[]"]
        CONFIDENCE["detConfidence[]"]
        ANGLES["angles.yaw/pitch/roll"]
        TOKENS["tokens[]"]
    end
    
    SESSION --> EXECUTE
    IMGSTREAM --> EXECUTE
    EXECUTE --> MULTIFACE
    MULTIFACE --> NUM
    MULTIFACE --> RECTS
    MULTIFACE --> TRACKIDS
    MULTIFACE --> CONFIDENCE
    MULTIFACE --> ANGLES
    MULTIFACE --> TOKENS
```

### Face Tracking Configuration

The session provides various configuration options for tracking behavior:

| Function | Purpose | Default Value |
|----------|---------|---------------|
| `HFSessionSetTrackPreviewSize` | Set detection input resolution | 320px |
| `HFSessionSetFilterMinimumFacePixelSize` | Filter small faces | 0px |
| `HFSessionSetFaceDetectThreshold` | Detection confidence threshold | 0.5 |
| `HFSessionSetTrackModeSmoothRatio` | Tracking smoothness | 0.05 |
| `HFSessionSetTrackModeDetectInterval` | Re-detection interval | 20 frames |

Sources: [cpp-package/inspireface/cpp/inspireface/c_api/inspireface.h:512-584](), [cpp-package/inspireface/cpp/inspireface/c_api/inspireface.cc:584-675]()

## Feature Extraction and Recognition

### Feature Extraction Pipeline

Face recognition features are extracted using `HFFaceFeatureExtract` which requires a valid face token from detection:

```mermaid
graph TD
    subgraph "Prerequisites"
        SESSION["HFSession<br/>(with recognition enabled)"]
        STREAM["HFImageStream"]
        TOKEN["HFFaceBasicToken<br/>(from detection)"]
    end
    
    subgraph "Extraction"
        EXTRACT["HFFaceFeatureExtract"]
        FEATURE["HFFaceFeature"]
        SIZE["feature.size = 512"]
        DATA["feature.data = float[]"]
    end
    
    subgraph "Operations"
        COMPARE["HFFaceFeatureCompare"]
        SIMILARITY["Similarity Score"]
        SEARCH["Feature Search"]
        STORAGE["Feature Storage"]
    end
    
    SESSION --> EXTRACT
    STREAM --> EXTRACT
    TOKEN --> EXTRACT
    EXTRACT --> FEATURE
    FEATURE --> SIZE
    FEATURE --> DATA
    FEATURE --> COMPARE
    FEATURE --> SEARCH
    FEATURE --> STORAGE
    COMPARE --> SIMILARITY
```

### Feature Comparison

Face features can be compared using cosine similarity:

- `HFFaceFeatureCompare`: Computes similarity between two feature vectors
- Feature size: 512-dimensional float array
- Similarity range: -1.0 to 1.0 (higher values indicate better matches)
- Typical recognition threshold: 0.48-0.55

Sources: [cpp-package/inspireface/cpp/inspireface/c_api/inspireface.h:685-730](), [cpp-package/inspireface/cpp/inspireface/c_api/inspireface.cc:1100-1150]()

## Extended Pipeline Functions

The SDK provides extended analysis capabilities through the pipeline system:

### Pipeline Processing

Extended functions are executed using `HFMultipleFacePipelineProcess` with option flags:

| Function | Result Structure | Purpose |
|----------|------------------|---------|
| RGB Liveness | `HFRGBLivenessConfidence` | Anti-spoofing detection |
| Face Quality | `HFFaceQualityConfidence` | Face image quality assessment |
| Face Attributes | `HFFaceAttributeResult` | Age, gender, race prediction |
| Face Emotion | `HFFaceEmotionResult` | Emotion classification |
| Interaction | `HFInteractionResult` | Blink, head movement detection |

### Landmark Extraction

The SDK supports dense facial landmarks and key points:

- `HFGetFaceDenseLandmarkFromFaceToken`: Extract dense landmarks (106 points)
- `HFGetFaceFiveKeyPointsFromFaceToken`: Extract 5 key facial points
- Landmark engines: `HF_LANDMARK_HYPLMV2_0_25`, `HF_LANDMARK_HYPLMV2_0_50`, `HF_LANDMARK_INSIGHTFACE_2D106_TRACK`

Sources: [cpp-package/inspireface/cpp/inspireface/c_api/inspireface.h:637-675](), [cpp-package/inspireface/cpp/test/unit/api/test_face_pipeline.cpp:1-100]()

## Platform Support and Build System

### Supported Platforms

The SDK supports multiple platforms and architectures:

| Platform | Architecture | Backend Support | Status |
|----------|-------------|-----------------|--------|
| Linux | x86_64, ARMv7, ARMv8 | MNN, TensorRT | ✓ |
| macOS | Intel, Apple Silicon | MNN, CoreML, ANE | ✓ |
| iOS | ARM64 | MNN, CoreML, ANE | ✓ |
| Android | ARMv7, ARMv8, x86_64 | MNN | ✓ |
| Windows | x86_64 | MNN | ✓ |
| Rockchip | RV1109/1126, RV1103/1106, RK3566/3568/3588 | RKNN | ✓ |

### Build Configuration

Key CMake options for building the SDK:

| Option | Purpose | Default |
|--------|---------|---------|
| `ISF_BUILD_WITH_SAMPLE` | Build sample applications | ON |
| `ISF_BUILD_WITH_TEST` | Build unit tests | ON |
| `ISF_ENABLE_TENSORRT` | Enable TensorRT backend | OFF |
| `ISF_ENABLE_RKNN` | Enable Rockchip NPU | OFF |
| `ISF_ENABLE_APPLE_EXTENSION` | Enable CoreML/ANE | OFF |
| `ISF_INSTALL_CPP_HEADER` | Install C++ headers | ON |

### Resource Management

The SDK uses a global resource management system:

- `HFLaunchInspireFace`: Initialize SDK with model resources
- `HFTerminateInspireFace`: Cleanup and release resources
- `HFQueryInspireFaceLaunchStatus`: Check initialization status
- `RESOURCE_MANAGE`: Tracks sessions, streams, and memory usage

Sources: [cpp-package/inspireface/CMakeLists.txt:88-200](), [cpp-package/inspireface/README.md:288-318](), [cpp-package/inspireface/cpp/inspireface/c_api/inspireface.cc:472-490]()

## Usage Example

### Basic Face Detection and Recognition

```c
// Initialize SDK
HResult ret = HFLaunchInspireFace(resourcePath);

// Create session with recognition enabled
HOption option = HF_ENABLE_FACE_RECOGNITION | HF_ENABLE_QUALITY;
HFSession session;
ret = HFCreateInspireFaceSessionOptional(option, HF_DETECT_MODE_ALWAYS_DETECT, 
                                        20, 320, -1, &session);

// Load image
HFImageBitmap bitmap;
ret = HFCreateImageBitmapFromFilePath(imagePath, 3, &bitmap);

// Create image stream
HFImageStream stream;
ret = HFCreateImageStreamFromImageBitmap(bitmap, HF_CAMERA_ROTATION_0, &stream);

// Detect faces
HFMultipleFaceData faceData = {0};
ret = HFExecuteFaceTrack(session, stream, &faceData);

// Extract features for first face
HFFaceFeature feature = {0};
ret = HFFaceFeatureExtract(session, stream, faceData.tokens[0], &feature);

// Cleanup
HFReleaseImageStream(stream);
HFReleaseImageBitmap(bitmap);
HFReleaseInspireFaceSession(session);
HFTerminateInspireFace();
```

Sources: [cpp-package/inspireface/README.md:349-434](), [cpp-package/inspireface/cpp/test/unit/api/test_face_track.cpp:18-71]()

---

# Page: Python Package

# Python Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/in_swapper/inswapper_main.py](examples/in_swapper/inswapper_main.py)
- [python-package/README.md](python-package/README.md)
- [python-package/insightface/__init__.py](python-package/insightface/__init__.py)
- [python-package/insightface/app/__init__.py](python-package/insightface/app/__init__.py)
- [python-package/insightface/app/face_analysis.py](python-package/insightface/app/face_analysis.py)
- [python-package/insightface/model_zoo/__init__.py](python-package/insightface/model_zoo/__init__.py)
- [python-package/insightface/model_zoo/inswapper.py](python-package/insightface/model_zoo/inswapper.py)
- [python-package/insightface/model_zoo/model_store.py](python-package/insightface/model_zoo/model_store.py)
- [python-package/insightface/model_zoo/model_zoo.py](python-package/insightface/model_zoo/model_zoo.py)
- [python-package/insightface/utils/__init__.py](python-package/insightface/utils/__init__.py)
- [python-package/insightface/utils/download.py](python-package/insightface/utils/download.py)
- [python-package/insightface/utils/face_align.py](python-package/insightface/utils/face_align.py)
- [python-package/insightface/utils/filesystem.py](python-package/insightface/utils/filesystem.py)
- [python-package/insightface/utils/storage.py](python-package/insightface/utils/storage.py)
- [python-package/pyproject.toml](python-package/pyproject.toml)
- [python-package/setup.py](python-package/setup.py)

</details>



The InsightFace Python Package provides a user-friendly interface to access InsightFace's face analysis capabilities. It offers tools for face detection, recognition, alignment, attribute analysis, and face swapping with a simple API. This page documents the structure, usage, and components of the Python package.

For information about the C++ SDK implementation, see [C++ SDK](#3.3).

## Architecture Overview

The Python package is organized into several modules that work together to provide a complete face analysis solution:

```mermaid
graph TD
    A["insightface Python Package"] --> B["app"]
    A --> C["model_zoo"]
    A --> D["utils"]
    A --> E["data"]
    A --> F["thirdparty"]
    
    B --> B1["FaceAnalysis"]
    B --> B2["MaskRenderer"]
    
    C --> C1["ModelRouter"]
    C --> C2["ArcFaceONNX"]
    C --> C3["RetinaFace"]
    C --> C4["Landmark"]
    C --> C5["Attribute"]
    C --> C6["INSwapper"]
    
    D --> D1["Storage"]
    D --> D2["Download"]
    D --> D3["Face Alignment"]
    
    B1 --> G["get"]
    B1 --> H["prepare"]
    B1 --> I["draw_on"]
    
    C1 --> J["ONNX Models"]
    D1 --> J
```

Sources: [python-package/insightface/__init__.py:14-21](), [python-package/insightface/model_zoo/model_zoo.py:11-18](), [python-package/insightface/app/face_analysis.py:1-22]()

## Installation

### Requirements

The InsightFace package requires several dependencies to function properly:

```
numpy
onnx
onnxruntime
tqdm
requests
matplotlib
Pillow
scipy
scikit-learn
scikit-image
easydict
cython
albumentations
prettytable
```

Sources: [python-package/setup.py:44-59]()

### Installing the Package

You can install the InsightFace Python package using pip:

```
pip install insightface
```

For GPU inference support, you need to install `onnxruntime-gpu` manually:

```
pip install onnxruntime-gpu
```

Sources: [python-package/README.md:11-17]()

## Core Components

### FaceAnalysis App

The `FaceAnalysis` class is the main entry point for users, providing high-level functions for face analysis. It automatically loads and manages multiple models for different tasks.

```mermaid
graph TD
    A["FaceAnalysis"] --> B["prepare"]
    A --> C["get"]
    A --> D["draw_on"]
    
    B["prepare"] --> B1["Set detection threshold"]
    B --> B2["Set detection size"]
    B --> B3["Initialize models"]
    
    C["get"] --> C1["Detect faces"]
    C --> C2["Analyze face attributes"]
    C --> C3["Return Face objects"]
    
    D["draw_on"] --> D1["Draw bounding boxes"]
    D --> D2["Draw keypoints"]
    D --> D3["Add attributes text"]
```

Key methods:
- `prepare(ctx_id, det_thresh, det_size)`: Sets up detection parameters and initializes models
- `get(img, max_num, det_metric)`: Detects and analyzes faces in an image
- `draw_on(img, faces)`: Visualizes detection results on the image

Sources: [python-package/insightface/app/face_analysis.py:23-108]()

### Model Zoo

The `model_zoo` module manages the available models and provides a centralized way to load them. It includes a `ModelRouter` class that identifies and loads appropriate models based on their characteristics.

```mermaid
graph TD
    A["get_model"] --> B["Check if model exists"]
    B -->|"Yes"| C["Load model"]
    B -->|"No"| D["Download model"]
    D --> C
    
    C --> E["Create ModelRouter"]
    E --> F["Identify model type"]
    
    F -->|"Detection model"| G["Return RetinaFace"]
    F -->|"Recognition model"| H["Return ArcFaceONNX"]
    F -->|"Landmark model"| I["Return Landmark"]
    F -->|"Attribute model"| J["Return Attribute"]
    F -->|"Face swapper"| K["Return INSwapper"]
```

The `ModelRouter` class determines the model type based on input and output shapes of the ONNX file. This allows for automatic model selection without requiring explicit type specification.

Sources: [python-package/insightface/model_zoo/model_zoo.py:22-97]()

### Model Auto-Download Mechanism

InsightFace provides an automatic model downloading mechanism that retrieves models from the official repository when needed.

```mermaid
graph TD
    A["ensure_available"] --> B["download"]
    B --> C["Check if model exists"]
    C -->|"Yes"| D["Return model path"]
    C -->|"No"| E["Download from repository"]
    E --> F["Extract zip file"]
    F --> D
    
    G["download_onnx"] --> H["Check if model file exists"]
    H -->|"Yes"| I["Return model file path"]
    H -->|"No"| J["Download model file"]
    J --> I
```

Sources: [python-package/insightface/utils/storage.py:1-52]()

## Available Model Packs

InsightFace provides several pre-trained model packs with different performance characteristics:

| Name | Detection | Recognition | Alignment | Attributes | Size | Auto-Download |
|------|-----------|-------------|-----------|------------|------|---------------|
| **buffalo_l** | SCRFD-10GF | ResNet50@WebFace600K | 2d106 & 3d68 | Gender&Age | 326MB | Yes |
| buffalo_m | SCRFD-2.5GF | ResNet50@WebFace600K | 2d106 & 3d68 | Gender&Age | 313MB | No |
| buffalo_s | SCRFD-500MF | MBF@WebFace600K | 2d106 & 3d68 | Gender&Age | 159MB | No |
| buffalo_sc | SCRFD-500MF | MBF@WebFace600K | - | - | 16MB | No |
| antelopev2 | SCRFD-10GF | ResNet100@Glint360K | 2d106 & 3d68 | Gender&Age | 407MB | No |

The default model pack is `buffalo_l`, which provides a good balance between accuracy and performance.

Sources: [python-package/README.md:69-84](), [python-package/insightface/utils/constant.py:1-3]()

## Basic Usage

Here's a simple example demonstrating how to use the InsightFace Python package for face analysis:

```python
import cv2
import numpy as np
import insightface
from insightface.app import FaceAnalysis
from insightface.data import get_image as ins_get_image

# Initialize the FaceAnalysis application
app = FaceAnalysis(providers=['CUDAExecutionProvider', 'CPUExecutionProvider'])

# Prepare the model
app.prepare(ctx_id=0, det_size=(640, 640))

# Get an image
img = ins_get_image('t1')

# Detect faces
faces = app.get(img)

# Draw the detection results
rimg = app.draw_on(img, faces)

# Save the result
cv2.imwrite("./t1_output.jpg", rimg)
```

Sources: [python-package/README.md:48-63]()

## Face Swapping

Starting from version 0.7, InsightFace added support for face swapping through the `INSwapper` model:

```python
import insightface
from insightface.app import FaceAnalysis
from insightface.data import get_image as ins_get_image

# Initialize face analysis
app = FaceAnalysis(name='buffalo_l')
app.prepare(ctx_id=0, det_size=(640, 640))

# Load the face swapper model
swapper = insightface.model_zoo.get_model('inswapper_128.onnx', download=True, download_zip=True)

# Get an image and detect faces
img = ins_get_image('t1')
faces = app.get(img)

# Select source face (face to be applied to others)
source_face = faces[2]

# Apply face swapping
result = img.copy()
for face in faces:
    result = swapper.get(result, face, source_face, paste_back=True)
```

Sources: [examples/in_swapper/inswapper_main.py:1-34]()

## API Reference

### FaceAnalysis Class

The main interface for face analysis tasks:

```python
FaceAnalysis(name=DEFAULT_MP_NAME, root='~/.insightface', allowed_modules=None, **kwargs)
```

Parameters:
- `name`: Model pack name (default: 'buffalo_l')
- `root`: Root directory for model storage
- `allowed_modules`: List of modules to load (e.g., ['detection', 'recognition'])
- `**kwargs`: Additional parameters passed to model initialization

Methods:
- `prepare(ctx_id, det_thresh=0.5, det_size=(640, 640))`: Prepares models for inference
- `get(img, max_num=0, det_metric='default')`: Detects and analyzes faces in an image
- `draw_on(img, faces)`: Draws detection results on an image

Sources: [python-package/insightface/app/face_analysis.py:23-108]()

### ModelRouter Class

Routes model loading based on ONNX file characteristics:

```python
ModelRouter(onnx_file)
```

Methods:
- `get_model(**kwargs)`: Returns the appropriate model instance based on the ONNX file

Sources: [python-package/insightface/model_zoo/model_zoo.py:35-59]()

## Model Storage and Management

Models are stored in `~/.insightface/models/` by default. When a model is requested but not found locally, the package will attempt to download it automatically from the official repository.

For versions >= 0.3.3, models are downloaded automatically when initializing `FaceAnalysis`. For version 0.3.2, models need to be downloaded manually using the CLI:

```
insightface-cli model.download buffalo_l
```

Custom models can be used by placing them in a directory under `~/.insightface/models/` and specifying the directory name when initializing `FaceAnalysis`.

Sources: [python-package/README.md:102-114](), [python-package/insightface/utils/storage.py:1-52]()

## Version History

Important version changes:

- **0.7.1 (2022-12-14)**: Changed model downloading provider to cloudfront
- **0.7.0 (2022-11-28)**: Added face swapping model and set default ORT provider to CUDA and CPU
- **0.6.0 (2022-01-29)**: Added pose estimation in face-analysis app and changed model download URL
- **Prior to 0.2**: Used MXNet as inference backend
- **0.2 and later**: Uses ONNX Runtime as inference backend

Sources: [python-package/README.md:19-46](), [python-package/insightface/__init__.py:14]()

## Implementation Details

### Model Inference

InsightFace uses ONNX Runtime for model inference, which provides cross-platform compatibility and optimized performance. The package supports both CPU and GPU inference through appropriate ONNX Runtime providers.

The default providers are:
```python
['CUDAExecutionProvider', 'CPUExecutionProvider']
```

This ensures that GPU is used when available, falling back to CPU otherwise.

Sources: [python-package/insightface/model_zoo/model_zoo.py:70-74]()

### Face Alignment

Face alignment is a critical preprocessing step for face recognition. The package includes utilities for aligning faces based on detected keypoints:

```mermaid
graph TD
    A["detect_face"] --> B["extract_keypoints"]
    B --> C["estimate_norm"]
    C --> D["norm_crop"]
    D --> E["aligned_face"]
```

The alignment process transforms the face to a standardized position and orientation, which improves the accuracy of face recognition.

Sources: [python-package/insightface/utils/face_align.py:1-103]()

## Integrations and Applications

InsightFace Python package is used in various applications and services, including:

1. Face recognition systems
2. Face swapping applications
3. Age and gender estimation
4. Face-based authentication
5. Picsi.AI Discord bot for face swapping

The Picsi.AI Discord bot, for example, uses InsightFace's face swapping models to provide face swapping services through Discord.

Sources: [web-demos/swapping_discord/README.md:1-13]()

## Best Practices

1. **GPU Acceleration**: Use GPU acceleration when available for significantly better performance
2. **Detection Size**: Tune the detection size based on your use case. Larger sizes improve accuracy but require more computational resources
3. **Model Selection**: Choose a model pack based on your performance requirements and resource constraints
4. **Face Quality**: For recognition tasks, use high-quality, frontal-view face images without occlusions
5. **Batch Processing**: When processing multiple images, consider implementing batch processing for better efficiency

## Troubleshooting

Common issues and solutions:

1. **Import Error**: Ensure onnxruntime is installed. For GPU support, install onnxruntime-gpu manually
2. **Model Download Failure**: Check internet connection or manually download models from the repository
3. **GPU Not Used**: Verify that CUDA and onnxruntime-gpu are properly installed and compatible
4. **Low Recognition Accuracy**: Ensure proper face alignment and use higher quality images
5. **Memory Issues**: Consider using a smaller model pack or reducing image sizes

---

# Page: Face Analysis App

# Face Analysis App

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/in_swapper/inswapper_main.py](examples/in_swapper/inswapper_main.py)
- [python-package/README.md](python-package/README.md)
- [python-package/insightface/__init__.py](python-package/insightface/__init__.py)
- [python-package/insightface/app/__init__.py](python-package/insightface/app/__init__.py)
- [python-package/insightface/app/face_analysis.py](python-package/insightface/app/face_analysis.py)
- [python-package/insightface/model_zoo/__init__.py](python-package/insightface/model_zoo/__init__.py)
- [python-package/insightface/model_zoo/inswapper.py](python-package/insightface/model_zoo/inswapper.py)
- [python-package/insightface/model_zoo/model_store.py](python-package/insightface/model_zoo/model_store.py)
- [python-package/insightface/model_zoo/model_zoo.py](python-package/insightface/model_zoo/model_zoo.py)
- [python-package/insightface/utils/__init__.py](python-package/insightface/utils/__init__.py)
- [python-package/insightface/utils/download.py](python-package/insightface/utils/download.py)
- [python-package/insightface/utils/face_align.py](python-package/insightface/utils/face_align.py)
- [python-package/insightface/utils/filesystem.py](python-package/insightface/utils/filesystem.py)
- [python-package/insightface/utils/storage.py](python-package/insightface/utils/storage.py)
- [python-package/pyproject.toml](python-package/pyproject.toml)
- [python-package/setup.py](python-package/setup.py)

</details>



The Face Analysis App provides a unified interface for performing comprehensive face analysis tasks including face detection, recognition, alignment, and attribute estimation. This system is implemented through the `FaceAnalysis` class which serves as the primary entry point for the InsightFace Python package. For information about the underlying model zoo and pre-trained models, see [Model Zoo](#5.2).

## System Overview

The `FaceAnalysis` class acts as a high-level orchestrator that automatically loads and coordinates multiple specialized models to perform end-to-end face analysis. It provides a simple API that abstracts the complexity of managing different model types and their interactions.

```mermaid
graph TB
    subgraph "FaceAnalysis Class"
        FA["FaceAnalysis"]
        INIT["__init__()"]
        PREP["prepare()"]
        GET["get()"]
        DRAW["draw_on()"]
    end
    
    subgraph "Model Management"
        MZ["model_zoo.get_model()"]
        MR["ModelRouter"]
        SESS["PickableInferenceSession"]
    end
    
    subgraph "Model Types"
        DET["detection"]
        REC["recognition"]
        ALIGN["alignment"]
        ATTR["attributes"]
        SWAP["swapping"]
    end
    
    subgraph "Storage System"
        ENSURE["ensure_available()"]
        DOWNLOAD["download()"]
        MODELDIR["~/.insightface/models/"]
    end
    
    FA --> INIT
    INIT --> ENSURE
    ENSURE --> DOWNLOAD
    DOWNLOAD --> MODELDIR
    INIT --> MZ
    MZ --> MR
    MR --> SESS
    MR --> DET
    MR --> REC
    MR --> ALIGN
    MR --> ATTR
    MR --> SWAP
    
    FA --> PREP
    PREP --> DET
    
    FA --> GET
    GET --> DET
    GET --> REC
    GET --> ALIGN
    GET --> ATTR
    
    FA --> DRAW
```

Sources: [python-package/insightface/app/face_analysis.py:23-110](), [python-package/insightface/model_zoo/model_zoo.py:35-98]()

## Model Loading and Initialization

The `FaceAnalysis` class automatically discovers and loads ONNX models from the specified model pack directory during initialization. The system uses a model router to automatically detect model types based on input/output characteristics.

### Initialization Process

```mermaid
graph TB
    subgraph "Initialization Flow"
        INIT["FaceAnalysis.__init__()"]
        ENSURE["ensure_available()"]
        GLOB["glob.glob('*.onnx')"]
        ROUTER["ModelRouter.get_model()"]
        TASKCHECK["Check taskname"]
        STORE["Store in self.models"]
    end
    
    subgraph "Model Router Logic"
        SESS["Create PickableInferenceSession"]
        INPUTS["Analyze inputs/outputs"]
        SHAPE["Check input_shape"]
        OUTPUTS["Check output count"]
        CLASSIFY["Classify model type"]
    end
    
    subgraph "Model Types Classification"
        RETINA["RetinaFace<br/>len(outputs)>=5"]
        LANDMARK["Landmark<br/>192x192 input"]
        ATTRIBUTE["Attribute<br/>96x96 input"]
        INSWAPPER["INSwapper<br/>2 inputs, 128x128"]
        ARCFACE["ArcFaceONNX<br/>Square input >=112"]
    end
    
    INIT --> ENSURE
    ENSURE --> GLOB
    GLOB --> ROUTER
    ROUTER --> SESS
    SESS --> INPUTS
    INPUTS --> SHAPE
    INPUTS --> OUTPUTS
    SHAPE --> CLASSIFY
    OUTPUTS --> CLASSIFY
    CLASSIFY --> RETINA
    CLASSIFY --> LANDMARK
    CLASSIFY --> ATTRIBUTE
    CLASSIFY --> INSWAPPER
    CLASSIFY --> ARCFACE
    ROUTER --> TASKCHECK
    TASKCHECK --> STORE
```

The initialization process includes several key steps:

1. **Model Directory Setup**: Uses `ensure_available()` to download the specified model pack if not present locally
2. **Model Discovery**: Scans the model directory for ONNX files using `glob.glob()`
3. **Model Classification**: Each model is analyzed by `ModelRouter` to determine its type based on input/output characteristics
4. **Task Filtering**: Models are filtered based on the `allowed_modules` parameter if specified
5. **Model Storage**: Valid models are stored in `self.models` dictionary indexed by task name

Sources: [python-package/insightface/app/face_analysis.py:24-45](), [python-package/insightface/model_zoo/model_zoo.py:35-60]()

## Face Analysis Workflow

The core face analysis workflow is orchestrated through the `get()` method, which processes an input image through multiple stages to extract comprehensive face information.

### Analysis Pipeline

```mermaid
graph LR
    subgraph "Input Processing"
        IMG["Input Image"]
        DETECT["det_model.detect()"]
        BBOX["Extract bboxes"]
        KPS["Extract keypoints"]
    end
    
    subgraph "Face Object Creation"
        FACE["Face(bbox, kps, det_score)"]
        LOOP["For each detected face"]
    end
    
    subgraph "Feature Extraction"
        RECOGNITION["recognition model"]
        ALIGNMENT["alignment model"]
        ATTRIBUTES["attributes model"]
        SWAPPING["swapping model"]
    end
    
    subgraph "Output"
        FACELIST["List[Face]"]
        EMBEDDING["face.embedding"]
        LANDMARKS["face.landmark_*"]
        GENDER["face.gender"]
        AGE["face.age"]
    end
    
    IMG --> DETECT
    DETECT --> BBOX
    DETECT --> KPS
    BBOX --> FACE
    KPS --> FACE
    FACE --> LOOP
    LOOP --> RECOGNITION
    LOOP --> ALIGNMENT
    LOOP --> ATTRIBUTES
    LOOP --> SWAPPING
    RECOGNITION --> EMBEDDING
    ALIGNMENT --> LANDMARKS
    ATTRIBUTES --> GENDER
    ATTRIBUTES --> AGE
    LOOP --> FACELIST
```

The workflow follows these stages:

1. **Face Detection**: The detection model identifies face bounding boxes and keypoints
2. **Face Object Creation**: Each detection creates a `Face` object with basic detection information
3. **Feature Extraction**: Each face is processed through available models to extract additional features
4. **Result Aggregation**: All extracted features are stored in the `Face` object and returned as a list

Sources: [python-package/insightface/app/face_analysis.py:58-77](), [python-package/insightface/app/common.py]()

## Model Integration Architecture

The system integrates with the broader InsightFace model ecosystem through a standardized interface that supports multiple model types and automatic model routing.

### Model Type Detection

```mermaid
graph TB
    subgraph "Model Classification Logic"
        ONNX["ONNX File"]
        SESSION["Create InferenceSession"]
        ANALYZE["Analyze Model Structure"]
        
        OUTPUTS["Check Output Count"]
        SHAPE["Check Input Shape"]
        INPUTS["Check Input Count"]
        
        RETINA_CHECK["len(outputs) >= 5"]
        LANDMARK_CHECK["input_shape[2:3] == [192,192]"]
        ATTR_CHECK["input_shape[2:3] == [96,96]"]
        SWAP_CHECK["len(inputs)==2 && shape==[128,128]"]
        ARC_CHECK["square input >= 112 && %16==0"]
        
        RETINA["RetinaFace<br/>Face Detection"]
        LANDMARK["Landmark<br/>Face Alignment"]
        ATTR["Attribute<br/>Age/Gender"]
        SWAP["INSwapper<br/>Face Swapping"]
        ARC["ArcFaceONNX<br/>Face Recognition"]
        NONE["None<br/>Unrecognized"]
    end
    
    ONNX --> SESSION
    SESSION --> ANALYZE
    ANALYZE --> OUTPUTS
    ANALYZE --> SHAPE
    ANALYZE --> INPUTS
    
    OUTPUTS --> RETINA_CHECK
    SHAPE --> LANDMARK_CHECK
    SHAPE --> ATTR_CHECK
    SHAPE --> SWAP_CHECK
    SHAPE --> ARC_CHECK
    INPUTS --> SWAP_CHECK
    
    RETINA_CHECK -->|Yes| RETINA
    LANDMARK_CHECK -->|Yes| LANDMARK
    ATTR_CHECK -->|Yes| ATTR
    SWAP_CHECK -->|Yes| SWAP
    ARC_CHECK -->|Yes| ARC
    ARC_CHECK -->|No| NONE
```

The model router uses a hierarchical classification system:

1. **Output Analysis**: Models with 5+ outputs are classified as RetinaFace detection models
2. **Input Shape Analysis**: Square input dimensions determine model type (192x192 for landmarks, 96x96 for attributes, etc.)
3. **Input Count Analysis**: Models with 2 inputs are classified as face swapping models
4. **Fallback Classification**: Models with square inputs ≥112 pixels are assumed to be recognition models

Sources: [python-package/insightface/model_zoo/model_zoo.py:47-59]()

## Configuration and Usage

The `FaceAnalysis` class supports various configuration options for different deployment scenarios and performance requirements.

### Configuration Options

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `name` | str | `buffalo_l` | Model pack name to load |
| `root` | str | `~/.insightface` | Root directory for models |
| `allowed_modules` | list | `None` | Filter specific model types |
| `providers` | list | `['CUDAExecutionProvider', 'CPUExecutionProvider']` | ONNX Runtime execution providers |
| `ctx_id` | int | `0` | GPU device ID |
| `det_thresh` | float | `0.5` | Face detection threshold |
| `det_size` | tuple | `(640, 640)` | Detection input size |

### Basic Usage Example

```python
from insightface.app import FaceAnalysis
import cv2

# Initialize with default model pack
app = FaceAnalysis()
app.prepare(ctx_id=0, det_size=(640, 640))

# Process image
img = cv2.imread('image.jpg')
faces = app.get(img)

# Draw results
result_img = app.draw_on(img, faces)
cv2.imwrite('result.jpg', result_img)
```

### Advanced Configuration

```python
# Use specific models only
app = FaceAnalysis(
    name='buffalo_l',
    allowed_modules=['detection', 'recognition'],
    providers=['CPUExecutionProvider']
)

# Custom detection settings
app.prepare(ctx_id=-1, det_thresh=0.3, det_size=(320, 320))

# Process with custom parameters
faces = app.get(img, max_num=5, det_metric='default')
```

Sources: [python-package/insightface/app/face_analysis.py:24-56](), [python-package/README.md:50-63]()

## Model Pack Integration

The system automatically integrates with the InsightFace model zoo to provide access to pre-trained models optimized for different use cases.

### Available Model Packs

| Name | Detection | Recognition | Alignment | Attributes | Size | Auto-Download |
|------|-----------|-------------|-----------|------------|------|---------------|
| `buffalo_l` | SCRFD-10GF | ResNet50@WebFace600K | 2d106 & 3d68 | Gender&Age | 326MB | Yes |
| `buffalo_m` | SCRFD-2.5GF | ResNet50@WebFace600K | 2d106 & 3d68 | Gender&Age | 313MB | No |
| `buffalo_s` | SCRFD-500MF | MBF@WebFace600K | 2d106 & 3d68 | Gender&Age | 159MB | No |
| `antelopev2` | SCRFD-10GF | ResNet100@Glint360K | 2d106 & 3d68 | Gender&Age | 407MB | No |

### Model Download Process

```mermaid
graph TB
    subgraph "Model Download Flow"
        INIT["FaceAnalysis.__init__()"]
        CHECK["Check local models"]
        DOWNLOAD["Download if missing"]
        EXTRACT["Extract model pack"]
        LOAD["Load ONNX models"]
    end
    
    subgraph "Storage System"
        ENSURE["ensure_available()"]
        BASEURL["BASE_REPO_URL"]
        ZIPFILE["Download .zip"]
        EXTRACT_ZIP["Extract to ~/.insightface/models/"]
    end
    
    subgraph "Model Validation"
        GLOB["Find .onnx files"]
        VALIDATE["Validate model structure"]
        ROUTER["Route to appropriate class"]
        STORE["Store in self.models"]
    end
    
    INIT --> CHECK
    CHECK --> DOWNLOAD
    DOWNLOAD --> ENSURE
    ENSURE --> BASEURL
    BASEURL --> ZIPFILE
    ZIPFILE --> EXTRACT_ZIP
    EXTRACT_ZIP --> EXTRACT
    EXTRACT --> LOAD
    LOAD --> GLOB
    GLOB --> VALIDATE
    VALIDATE --> ROUTER
    ROUTER --> STORE
```

The model download system automatically handles:

1. **Local Model Detection**: Checks if models exist in the local cache
2. **Automatic Download**: Downloads model packs from GitHub releases if missing
3. **Model Extraction**: Extracts and organizes models in the standard directory structure
4. **Model Validation**: Ensures downloaded models are valid and properly structured

Sources: [python-package/insightface/utils/storage.py:7-28](), [python-package/README.md:69-84]()

## Integration with Face Processing Pipeline

The `FaceAnalysis` class integrates seamlessly with other InsightFace components to provide a complete face processing pipeline.

### Pipeline Integration

```mermaid
graph LR
    subgraph "Face Analysis Pipeline"
        INPUT["Input Image"]
        FACEANALYSIS["FaceAnalysis.get()"]
        FACES["List[Face]"]
        APPLICATIONS["Applications"]
    end
    
    subgraph "Face Object Attributes"
        BBOX["face.bbox"]
        KPS["face.kps"]
        EMBED["face.embedding"]
        GENDER["face.gender"]
        AGE["face.age"]
        LANDMARKS["face.landmark_*"]
    end
    
    subgraph "Downstream Applications"
        VERIFICATION["Face Verification"]
        IDENTIFICATION["Face Identification"]
        SWAPPING["Face Swapping"]
        ANALYSIS["Demographic Analysis"]
    end
    
    INPUT --> FACEANALYSIS
    FACEANALYSIS --> FACES
    FACES --> BBOX
    FACES --> KPS
    FACES --> EMBED
    FACES --> GENDER
    FACES --> AGE
    FACES --> LANDMARKS
    
    FACES --> APPLICATIONS
    APPLICATIONS --> VERIFICATION
    APPLICATIONS --> IDENTIFICATION
    APPLICATIONS --> SWAPPING
    APPLICATIONS --> ANALYSIS
```

The Face Analysis App serves as the foundation for various face analysis applications by providing:

1. **Standardized Face Objects**: Consistent data structure for face information
2. **Multi-Model Coordination**: Automatic coordination of detection, recognition, and attribute models
3. **Flexible Configuration**: Support for different model configurations and performance requirements
4. **Seamless Integration**: Easy integration with downstream applications and services

Sources: [python-package/insightface/app/face_analysis.py:58-110](), [examples/in_swapper/inswapper_main.py:14-35]()

---

# Page: Model Zoo

# Model Zoo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/in_swapper/inswapper_main.py](examples/in_swapper/inswapper_main.py)
- [model_zoo/README.md](model_zoo/README.md)
- [python-package/README.md](python-package/README.md)
- [python-package/insightface/__init__.py](python-package/insightface/__init__.py)
- [python-package/insightface/app/__init__.py](python-package/insightface/app/__init__.py)
- [python-package/insightface/app/face_analysis.py](python-package/insightface/app/face_analysis.py)
- [python-package/insightface/model_zoo/__init__.py](python-package/insightface/model_zoo/__init__.py)
- [python-package/insightface/model_zoo/inswapper.py](python-package/insightface/model_zoo/inswapper.py)
- [python-package/insightface/model_zoo/model_store.py](python-package/insightface/model_zoo/model_store.py)
- [python-package/insightface/model_zoo/model_zoo.py](python-package/insightface/model_zoo/model_zoo.py)
- [python-package/insightface/utils/__init__.py](python-package/insightface/utils/__init__.py)
- [python-package/insightface/utils/download.py](python-package/insightface/utils/download.py)
- [python-package/insightface/utils/face_align.py](python-package/insightface/utils/face_align.py)
- [python-package/insightface/utils/filesystem.py](python-package/insightface/utils/filesystem.py)
- [python-package/insightface/utils/storage.py](python-package/insightface/utils/storage.py)
- [python-package/pyproject.toml](python-package/pyproject.toml)
- [python-package/setup.py](python-package/setup.py)

</details>



The Model Zoo provides a comprehensive collection of pre-trained models for face analysis tasks, including detection, recognition, alignment, and attribute estimation. It handles automatic model downloading, storage management, and model routing based on ONNX model characteristics.

For information about using these models through the high-level interface, see [Face Analysis App](#5.1).

## Model Package Structure

The Model Zoo organizes models into coherent packages that bundle multiple models for different tasks. Each package contains detection, recognition, alignment, and attribute estimation models that work together seamlessly.

```mermaid
graph TB
    subgraph "Model Packages"
        buffalo_l["buffalo_l<br/>(Default Package)"]
        buffalo_m["buffalo_m<br/>(Medium Package)"]
        buffalo_s["buffalo_s<br/>(Small Package)"]
        buffalo_sc["buffalo_sc<br/>(Compact Package)"]
        antelopev2["antelopev2<br/>(Premium Package)"]
    end
    
    subgraph "Model Components"
        detection["Detection Models<br/>SCRFD/RetinaFace"]
        recognition["Recognition Models<br/>ResNet50/ResNet100"]
        alignment["Alignment Models<br/>2d106 & 3d68"]
        attributes["Attribute Models<br/>Gender & Age"]
    end
    
    buffalo_l --> detection
    buffalo_l --> recognition
    buffalo_l --> alignment
    buffalo_l --> attributes
    
    buffalo_m --> detection
    buffalo_m --> recognition
    buffalo_m --> alignment
    buffalo_m --> attributes
    
    buffalo_s --> detection
    buffalo_s --> recognition
    buffalo_s --> alignment
    buffalo_s --> attributes
    
    buffalo_sc --> detection
    buffalo_sc --> recognition
    
    antelopev2 --> detection
    antelopev2 --> recognition
    antelopev2 --> alignment
    antelopev2 --> attributes
```

**Sources:** [model_zoo/README.md:21-28](), [python-package/README.md:77-84]()

### Available Model Packages

| Package | Detection | Recognition | Alignment | Attributes | Size | Default |
|---------|-----------|-------------|-----------|------------|------|---------|
| buffalo_l | RetinaFace-10GF | ResNet50@WebFace600K | 2d106 & 3d68 | Gender&Age | 326MB | ✓ |
| buffalo_m | RetinaFace-2.5GF | ResNet50@WebFace600K | 2d106 & 3d68 | Gender&Age | 313MB | |
| buffalo_s | RetinaFace-500MF | MBF@WebFace600K | 2d106 & 3d68 | Gender&Age | 159MB | |
| buffalo_sc | RetinaFace-500MF | MBF@WebFace600K | - | - | 16MB | |
| antelopev2 | RetinaFace-10GF | ResNet100@Glint360K | 2d106 & 3d68 | Gender&Age | 407MB | |

**Sources:** [model_zoo/README.md:21-28](), [python-package/README.md:77-84]()

## Model Routing System

The Model Zoo uses an intelligent routing system that automatically identifies model types based on their ONNX input/output characteristics. The `ModelRouter` class analyzes model metadata to determine the appropriate model wrapper.

```mermaid
graph TB
    subgraph "Model Router Logic"
        onnx_file["ONNX File Input"]
        session["PickableInferenceSession"]
        inputs["Analyze Input Shape"]
        outputs["Analyze Output Count"]
        
        onnx_file --> session
        session --> inputs
        session --> outputs
    end
    
    subgraph "Routing Decisions"
        retinaface_check["len(outputs) >= 5"]
        landmark_check["input_shape[2:3] == [192,192]"]
        attribute_check["input_shape[2:3] == [96,96]"]
        inswapper_check["len(inputs) == 2 AND<br/>input_shape[2:3] == [128,128]"]
        arcface_check["input_shape[2] == input_shape[3]<br/>AND >= 112 AND % 16 == 0"]
    end
    
    subgraph "Model Wrappers"
        RetinaFace_wrapper["RetinaFace<br/>(Face Detection)"]
        Landmark_wrapper["Landmark<br/>(Face Alignment)"]
        Attribute_wrapper["Attribute<br/>(Gender/Age)"]
        INSwapper_wrapper["INSwapper<br/>(Face Swapping)"]
        ArcFaceONNX_wrapper["ArcFaceONNX<br/>(Face Recognition)"]
    end
    
    inputs --> retinaface_check
    outputs --> retinaface_check
    retinaface_check -->|True| RetinaFace_wrapper
    
    inputs --> landmark_check
    landmark_check -->|True| Landmark_wrapper
    
    inputs --> attribute_check
    attribute_check -->|True| Attribute_wrapper
    
    inputs --> inswapper_check
    inswapper_check -->|True| INSwapper_wrapper
    
    inputs --> arcface_check
    arcface_check -->|True| ArcFaceONNX_wrapper
```

**Sources:** [python-package/insightface/model_zoo/model_zoo.py:35-60]()

### Model Type Detection Logic

The routing system uses the following criteria to identify model types:

- **Face Detection**: Models with 5 or more outputs are classified as RetinaFace detection models
- **Face Alignment**: Models with 192x192 input resolution are landmark/alignment models  
- **Attribute Estimation**: Models with 96x96 input resolution are attribute estimation models
- **Face Swapping**: Models with 2 inputs and 128x128 resolution are INSwapper models
- **Face Recognition**: Models with square input (≥112, divisible by 16) are ArcFace recognition models

**Sources:** [python-package/insightface/model_zoo/model_zoo.py:47-59]()

## Download and Storage Architecture

The Model Zoo implements a sophisticated download and storage system that automatically manages model packages and individual ONNX files. It supports both automatic downloading during initialization and manual model management.

```mermaid
graph TB
    subgraph "Storage Locations"
        user_home["~/.insightface/"]
        models_dir["~/.insightface/models/"]
        package_dir["~/.insightface/models/{package_name}/"]
        onnx_files["*.onnx files"]
    end
    
    subgraph "Download Sources"
        github_releases["GitHub Releases<br/>v0.7 endpoint"]
        cloudfront["CloudFront CDN<br/>(Primary)"]
        base_repo["BASE_REPO_URL"]
    end
    
    subgraph "Download Process"
        ensure_available["ensure_available()"]
        download_func["download()"]
        download_onnx["download_onnx()"]
        download_file["download_file()"]
        extract["ZIP Extraction"]
    end
    
    subgraph "Usage Patterns"
        FaceAnalysis_init["FaceAnalysis.__init__()"]
        model_zoo_get["model_zoo.get_model()"]
        manual_download["Manual Download"]
    end
    
    user_home --> models_dir
    models_dir --> package_dir
    package_dir --> onnx_files
    
    github_releases --> base_repo
    cloudfront --> base_repo
    
    ensure_available --> download_func
    download_func --> download_file
    download_onnx --> download_file
    download_file --> extract
    
    FaceAnalysis_init --> ensure_available
    model_zoo_get --> download_onnx
    manual_download --> download_func
```

**Sources:** [python-package/insightface/utils/storage.py:7-53](), [python-package/insightface/app/face_analysis.py:24-27]()

### Download Configuration

The download system is configured with the following parameters:

- **Base Repository URL**: `https://github.com/deepinsight/insightface/releases/download/v0.7`
- **Storage Location**: `~/.insightface/models/` (expandable via `root` parameter)
- **Package Format**: ZIP files containing ONNX models
- **Download Methods**: Automatic via `ensure_available()` or manual via `download_onnx()`

**Sources:** [python-package/insightface/utils/storage.py:7]()

## Model Loading and Initialization

The Model Zoo integrates with the `FaceAnalysis` class to provide seamless model loading and initialization. The system automatically discovers and loads all ONNX models from a specified package directory.

```mermaid
graph TB
    subgraph "FaceAnalysis Initialization"
        face_analysis_init["FaceAnalysis.__init__()"]
        model_dir["ensure_available('models', name)"]
        glob_onnx["glob.glob('*.onnx')"]
        sorted_files["sorted(onnx_files)"]
    end
    
    subgraph "Model Loading Loop"
        get_model["model_zoo.get_model()"]
        model_router["ModelRouter.get_model()"]
        task_check["Check taskname"]
        allowed_modules["allowed_modules filter"]
        store_model["self.models[taskname] = model"]
    end
    
    subgraph "Model Registry"
        detection_model["models['detection']"]
        recognition_model["models['recognition']"]
        alignment_model["models['landmark']"]
        attribute_model["models['attribute']"]
        swapper_model["models['swapper']"]
    end
    
    face_analysis_init --> model_dir
    model_dir --> glob_onnx
    glob_onnx --> sorted_files
    sorted_files --> get_model
    
    get_model --> model_router
    model_router --> task_check
    task_check --> allowed_modules
    allowed_modules --> store_model
    
    store_model --> detection_model
    store_model --> recognition_model
    store_model --> alignment_model
    store_model --> attribute_model
    store_model --> swapper_model
```

**Sources:** [python-package/insightface/app/face_analysis.py:24-44]()

### Model Filtering and Validation

The loading process includes several validation steps:

- **Model Recognition**: Unrecognized models are skipped with a warning
- **Module Filtering**: Only models in `allowed_modules` are loaded (if specified)
- **Task Deduplication**: Only the first model of each task type is kept
- **Detection Requirement**: Face detection model is mandatory for FaceAnalysis

**Sources:** [python-package/insightface/app/face_analysis.py:31-44]()

## Individual Model Categories

### Face Recognition Models

The Model Zoo provides extensive face recognition models with varying architectures and training datasets:

| Backbone | Dataset | MR-ALL | LFW | CFP-FP | AgeDB-30 | IJB-C(E4) |
|----------|---------|--------|-----|--------|----------|-----------|
| ResNet50 | WebFace600K | 90.566 | 99.800 | 99.200 | 98.100 | 97.120 |
| ResNet100 | Glint360K | 90.659 | 99.817 | 99.143 | 98.450 | 97.130 |
| MobileFaceNet | WebFace600K | 71.865 | 99.70 | 98.00 | 96.58 | 95.02 |

**Sources:** [model_zoo/README.md:95-125]()

### Face Detection Models

Detection models are available in different computational complexity levels:

| Model | Easy | Medium | Hard | FLOPs | Params | Inference Time |
|-------|------|--------|------|-------|--------|----------------|
| SCRFD_500M | 90.57 | 88.12 | 68.51 | 500M | 0.57M | 3.6ms |
| SCRFD_2.5G | 93.78 | 92.16 | 77.87 | 2.5G | 0.67M | 4.2ms |
| SCRFD_10G | 95.16 | 93.87 | 83.05 | 10G | 3.86M | 4.9ms |

**Sources:** [model_zoo/README.md:149-159]()

### Face Alignment Models

Alignment models provide both 2D and 3D facial keypoint detection:

| Type | Points | Backbone | Parameters |
|------|--------|----------|------------|
| 2D Alignment | 106 | MobileNet-0.5 | 1.2M |
| 3D Alignment | 68 | ResNet-50 | 34.2M |

**Sources:** [model_zoo/README.md:166-174]()

## Usage Examples

### Basic Model Loading

```python
from insightface.app import FaceAnalysis

# Load default model pack (buffalo_l)
app = FaceAnalysis()
app.prepare(ctx_id=0, det_size=(640, 640))

# Load specific model pack
app = FaceAnalysis(name='buffalo_s')
app.prepare(ctx_id=0, det_size=(640, 640))
```

### Direct Model Access

```python
import insightface

# Load individual model
detector = insightface.model_zoo.get_model('your_detection_model.onnx')
detector.prepare(ctx_id=0, input_size=(640, 640))

# Load with automatic download
swapper = insightface.model_zoo.get_model('inswapper_128.onnx', 
                                         download=True, 
                                         download_zip=True)
```

**Sources:** [python-package/README.md:122-151](), [examples/in_swapper/inswapper_main.py:15-17]()

### Custom Model Directory

```python
# Use custom model directory
app = FaceAnalysis(name='your_model_zoo', root='/custom/path')
```

**Sources:** [python-package/README.md:114]()

---

# Page: Applications and Services

# Applications and Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [detection/scrfd/README.md](detection/scrfd/README.md)
- [web-demos/README.md](web-demos/README.md)
- [web-demos/swapping_discord/README.md](web-demos/swapping_discord/README.md)

</details>



This page documents the applications and services built using InsightFace, including web demonstrations, Discord bots, mobile applications, and third-party integrations. These applications serve as practical implementations of the core face analysis algorithms and provide user-friendly interfaces for face detection, recognition, and swapping capabilities.

For information about the underlying algorithms and models, see [Face Recognition Methods](#2). For details about the Python package APIs, see [Python Package](#5).

## Overview

InsightFace applications and services are designed to make face analysis capabilities accessible to end users through various interfaces. The main categories include web-based demonstrations, Discord bot services, mobile applications, and third-party platform integrations.

```mermaid
graph TB
    subgraph "User Interfaces"
        WEB["Web Demos<br/>demo.insightface.ai"]
        DISCORD["Picsi.AI Discord Bot<br/>Face Swapping Service"]
        MOBILE["Mobile Applications<br/>Android/iOS Demos"]
        THIRD["Third-party Integrations<br/>TensorRT, ONNX, etc."]
    end
    
    subgraph "Core Services"
        DETECTION["Face Detection Service<br/>SCRFD Models"]
        RECOGNITION["Face Recognition Service<br/>ArcFace Models"]
        SWAPPING["Face Swapping Service<br/>INSwapper Models"]
        ALIGNMENT["Face Alignment Service<br/>Landmark Detection"]
    end
    
    subgraph "Infrastructure"
        MODELS["Model Zoo<br/>Pre-trained Models"]
        API["REST APIs<br/>HTTP Endpoints"]
        QUEUE["Queue System<br/>Request Management"]
    end
    
    WEB --> DETECTION
    WEB --> RECOGNITION
    WEB --> SWAPPING
    
    DISCORD --> SWAPPING
    DISCORD --> ALIGNMENT
    DISCORD --> QUEUE
    
    MOBILE --> DETECTION
    MOBILE --> RECOGNITION
    
    THIRD --> MODELS
    THIRD --> API
    
    DETECTION --> MODELS
    RECOGNITION --> MODELS
    SWAPPING --> MODELS
    ALIGNMENT --> MODELS
```

**Sources:** [README.md:56-57](), [web-demos/README.md:1-19](), [web-demos/swapping_discord/README.md:1-234]()

## Web Demonstrations

InsightFace provides several web-based demonstrations accessible through `demo.insightface.ai` that showcase different face analysis capabilities. These demos serve as public showcases and testing interfaces for the core algorithms.

### Available Web Services

The web demonstration platform includes three main services:

| Service | URL | Functionality |
|---------|-----|---------------|
| Face Localization | `http://demo.insightface.ai:7007/` | Face detection and landmark localization |
| Face Recognition | `http://demo.insightface.ai:7008/` | Identity matching and verification |
| Face Swapping | `http://demo.insightface.ai:7009/` | Real-time face replacement |

```mermaid
graph LR
    subgraph "Web Demo Architecture"
        USER["User Browser"]
        FRONTEND["Frontend Interface<br/>HTML/JavaScript"]
        BACKEND["Backend Services<br/>HTTP API"]
        MODELS["Model Inference<br/>ONNX/PyTorch"]
    end
    
    subgraph "Service Endpoints"
        DETECT_API["Face Detection API<br/>:7007"]
        RECOG_API["Face Recognition API<br/>:7008"]
        SWAP_API["Face Swapping API<br/>:7009"]
    end
    
    USER --> FRONTEND
    FRONTEND --> BACKEND
    BACKEND --> DETECT_API
    BACKEND --> RECOG_API
    BACKEND --> SWAP_API
    
    DETECT_API --> MODELS
    RECOG_API --> MODELS
    SWAP_API --> MODELS
```

**Sources:** [README.md:56](), [web-demos/README.md:14-18]()

## Picsi.AI Discord Bot

The Picsi.AI Discord Bot represents the most advanced face swapping service in the InsightFace ecosystem. It integrates the latest `inswapper_cyn` and `inswapper_dax` models and provides a comprehensive set of Discord slash commands for face manipulation.

### Bot Command Structure

The Discord bot implements a command-based interface using Discord's slash command system:

```mermaid
graph TB
    subgraph "Discord Bot Commands"
        SAVEID["/saveid<br/>Upload and register ID"]
        SETID["/setid<br/>Set default identity"]
        LISTID["/listid<br/>List registered IDs"]
        DELID["/delid<br/>Delete specific ID"]
        DELALL["/delall<br/>Delete all IDs"]
        SWAPID["/swapid<br/>Perform face swap"]
    end
    
    subgraph "Context Menu Actions"
        INSWAPPER["Apps/INSwapper<br/>Context menu swap"]
    end
    
    subgraph "Advanced Features"
        HIFIDELITY["HiFidelity Mode<br/>-f flag"]
        SHARPEN["Sharpen Option<br/>-s flag"]
        OLDIFY["Oldification<br/>--oldify flag"]
        MIXING["ID Mixing<br/>+ operator"]
    end
    
    SAVEID --> SETID
    SETID --> SWAPID
    SETID --> INSWAPPER
    SWAPID --> HIFIDELITY
    SWAPID --> SHARPEN
    SWAPID --> OLDIFY
    SWAPID --> MIXING
    
    LISTID --> DELID
    DELID --> DELALL
```

**Sources:** [web-demos/swapping_discord/README.md:122-158](), [web-demos/swapping_discord/README.md:17-25]()

### Service Architecture

The Discord bot implements a queue-based processing system to handle concurrent requests:

```mermaid
graph TB
    subgraph "Discord Bot Service"
        DISCORD_API["Discord API<br/>Slash Commands"]
        COMMAND_PARSER["Command Parser<br/>Argument Processing"]
        QUEUE_MANAGER["Queue Manager<br/>Request Batching"]
        INFERENCE_ENGINE["Inference Engine<br/>Model Processing"]
    end
    
    subgraph "Storage Systems"
        ID_STORAGE["ID Storage<br/>User Face Features"]
        MODEL_CACHE["Model Cache<br/>inswapper_cyn/dax"]
        TEMP_STORAGE["Temporary Storage<br/>Processing Images"]
    end
    
    subgraph "Processing Pipeline"
        FACE_DETECTION["Face Detection<br/>Input Validation"]
        FEATURE_EXTRACTION["Feature Extraction<br/>ID Encoding"]
        FACE_SWAPPING["Face Swapping<br/>Image Generation"]
        POST_PROCESSING["Post-processing<br/>Enhancement"]
    end
    
    DISCORD_API --> COMMAND_PARSER
    COMMAND_PARSER --> QUEUE_MANAGER
    QUEUE_MANAGER --> INFERENCE_ENGINE
    
    INFERENCE_ENGINE --> FACE_DETECTION
    FACE_DETECTION --> FEATURE_EXTRACTION
    FEATURE_EXTRACTION --> FACE_SWAPPING
    FACE_SWAPPING --> POST_PROCESSING
    
    ID_STORAGE --> FEATURE_EXTRACTION
    MODEL_CACHE --> FACE_SWAPPING
    TEMP_STORAGE --> POST_PROCESSING
```

**Sources:** [web-demos/swapping_discord/README.md:74-76](), [web-demos/swapping_discord/README.md:202-204]()

## Mobile and Platform Demonstrations

InsightFace provides demonstrations across multiple platforms and deployment scenarios, showcasing the versatility of the face analysis algorithms.

### Platform Coverage

The following table shows the supported platforms and their corresponding implementations:

| Platform | Implementation | Key Features |
|----------|---------------|--------------|
| Android | ncnn-android-scrfd | SCRFD face detection |
| iOS | Mobile deployment | Cross-platform SDK |
| ONNX Runtime | C++ implementation | High performance inference |
| TensorRT | GPU acceleration | NVIDIA GPU optimization |
| MNN | Mobile neural network | Lightweight deployment |
| NCNN | Mobile framework | ARM optimization |

```mermaid
graph LR
    subgraph "Mobile Platforms"
        ANDROID["Android Apps<br/>ncnn-android-scrfd"]
        IOS["iOS Apps<br/>Cross-platform SDK"]
    end
    
    subgraph "Inference Frameworks"
        ONNX["ONNX Runtime<br/>scrfd.cpp"]
        TENSORRT["TensorRT<br/>GPU Acceleration"]
        MNN["MNN Framework<br/>mnn_scrfd.cpp"]
        NCNN["NCNN Framework<br/>ncnn_scrfd.cpp"]
    end
    
    subgraph "Core Models"
        SCRFD_MODEL["SCRFD Models<br/>Face Detection"]
        ARCFACE_MODEL["ArcFace Models<br/>Face Recognition"]
        INSWAPPER_MODEL["INSwapper Models<br/>Face Swapping"]
    end
    
    ANDROID --> SCRFD_MODEL
    IOS --> ARCFACE_MODEL
    ONNX --> SCRFD_MODEL
    TENSORRT --> ARCFACE_MODEL
    MNN --> SCRFD_MODEL
    NCNN --> SCRFD_MODEL
    
    SCRFD_MODEL --> INSWAPPER_MODEL
    ARCFACE_MODEL --> INSWAPPER_MODEL
```

**Sources:** [detection/scrfd/README.md:176-183](), [README.md:152-159]()

## Third-Party Integrations

InsightFace has been integrated into numerous third-party platforms and services, demonstrating the broad adoption of the algorithms.

### Integration Categories

The integrations span multiple frameworks and use cases:

```mermaid
graph TB
    subgraph "Deep Learning Frameworks"
        TENSORFLOW["TensorFlow<br/>InsightFace_TF"]
        PYTORCH["PyTorch<br/>InsightFace_Pytorch"]
        CAFFE["Caffe<br/>arcface-caffe"]
        ONEFLOW["OneFlow<br/>Native Support"]
    end
    
    subgraph "Inference Engines"
        ONNX_RUNTIME["ONNXRuntime<br/>C++/Go/Python"]
        TENSORRT_INT["TensorRT<br/>InsightFace-REST"]
        MNN_INT["MNN<br/>lite.ai.toolkit"]
        TNN_INT["TNN<br/>Mobile Inference"]
    end
    
    subgraph "Cloud Services"
        MODELSCOPE["ModelScope<br/>Alibaba Cloud"]
        HUGGINGFACE["Hugging Face<br/>Spaces Demo"]
        CODALAB["CodaLab<br/>Challenge Platform"]
    end
    
    subgraph "Commercial Applications"
        REST_API["REST APIs<br/>HTTP Services"]
        MOBILE_SDK["Mobile SDKs<br/>Production Apps"]
        EDGE_DEVICES["Edge Devices<br/>IoT Applications"]
    end
    
    TENSORFLOW --> ONNX_RUNTIME
    PYTORCH --> TENSORRT_INT
    CAFFE --> MNN_INT
    ONEFLOW --> TNN_INT
    
    ONNX_RUNTIME --> MODELSCOPE
    TENSORRT_INT --> HUGGINGFACE
    MNN_INT --> CODALAB
    
    MODELSCOPE --> REST_API
    HUGGINGFACE --> MOBILE_SDK
    CODALAB --> EDGE_DEVICES
```

**Sources:** [README.md:144-159](), [detection/scrfd/README.md:5](), [detection/scrfd/README.md:181-183]()

## Service Deployment and Management

The InsightFace applications implement robust deployment and management systems to handle production workloads.

### Deployment Architecture

```mermaid
graph TB
    subgraph "Load Balancing"
        NGINX["NGINX<br/>Reverse Proxy"]
        LOAD_BALANCER["Load Balancer<br/>Request Distribution"]
    end
    
    subgraph "Application Servers"
        WEB_SERVER_1["Web Server 1<br/>demo.insightface.ai:7007"]
        WEB_SERVER_2["Web Server 2<br/>demo.insightface.ai:7008"]
        WEB_SERVER_3["Web Server 3<br/>demo.insightface.ai:7009"]
        DISCORD_BOT["Discord Bot<br/>Picsi.AI Service"]
    end
    
    subgraph "Processing Backend"
        QUEUE_SYSTEM["Queue System<br/>Request Management"]
        WORKER_POOL["Worker Pool<br/>Model Inference"]
        CACHE_LAYER["Cache Layer<br/>Model/Result Caching"]
    end
    
    subgraph "Storage"
        MODEL_STORAGE["Model Storage<br/>Pre-trained Weights"]
        USER_DATA["User Data<br/>Discord IDs/Features"]
        TEMP_FILES["Temporary Files<br/>Processing Results"]
    end
    
    NGINX --> LOAD_BALANCER
    LOAD_BALANCER --> WEB_SERVER_1
    LOAD_BALANCER --> WEB_SERVER_2
    LOAD_BALANCER --> WEB_SERVER_3
    LOAD_BALANCER --> DISCORD_BOT
    
    WEB_SERVER_1 --> QUEUE_SYSTEM
    WEB_SERVER_2 --> QUEUE_SYSTEM
    WEB_SERVER_3 --> QUEUE_SYSTEM
    DISCORD_BOT --> QUEUE_SYSTEM
    
    QUEUE_SYSTEM --> WORKER_POOL
    WORKER_POOL --> CACHE_LAYER
    
    WORKER_POOL --> MODEL_STORAGE
    DISCORD_BOT --> USER_DATA
    CACHE_LAYER --> TEMP_FILES
```

**Sources:** [web-demos/swapping_discord/README.md:74-76](), [web-demos/swapping_discord/README.md:202-204]()

## Usage Statistics and Limitations

The applications implement various usage controls and limitations to manage resource consumption and ensure fair access.

### Service Limitations

| Service | Daily Limit | Per-Request Limit | Special Features |
|---------|-------------|-------------------|------------------|
| Discord Bot | 50 commands/user | 2 commands/image | Pro members: 75 GIF frames |
| Web Demos | Unlimited | Rate limited | Public access |
| Mobile Apps | Device dependent | Memory constrained | Offline capable |

### Processing Constraints

```mermaid
graph LR
    subgraph "Input Constraints"
        IMAGE_SIZE["Image Size<br/>Max 2048px"]
        FILE_SIZE["File Size<br/>Max 10MB GIF"]
        FRAME_COUNT["Frame Count<br/>Max 75 frames"]
        ID_LIMIT["ID Storage<br/>Max 20 IDs/user"]
    end
    
    subgraph "Processing Limits"
        QUEUE_SIZE["Queue Size<br/>Request Batching"]
        TIMEOUT["Timeout<br/>Processing Deadline"]
        MEMORY_USAGE["Memory Usage<br/>GPU/CPU Limits"]
        CONCURRENCY["Concurrency<br/>Parallel Processing"]
    end
    
    subgraph "Output Constraints"
        RESOLUTION["Output Resolution<br/>Dynamic Resizing"]
        QUALITY["Output Quality<br/>Compression Balance"]
        FORMAT["Output Format<br/>PNG/JPEG/GIF"]
    end
    
    IMAGE_SIZE --> QUEUE_SIZE
    FILE_SIZE --> TIMEOUT
    FRAME_COUNT --> MEMORY_USAGE
    ID_LIMIT --> CONCURRENCY
    
    QUEUE_SIZE --> RESOLUTION
    TIMEOUT --> QUALITY
    MEMORY_USAGE --> FORMAT
    CONCURRENCY --> RESOLUTION
```

**Sources:** [web-demos/swapping_discord/README.md:81-84](), [web-demos/swapping_discord/README.md:228-230](), [web-demos/swapping_discord/README.md:28-33]()

---

# Page: Face Swapping (Picsi.AI)

# Face Swapping (Picsi.AI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [detection/scrfd/README.md](detection/scrfd/README.md)
- [web-demos/README.md](web-demos/README.md)
- [web-demos/swapping_discord/README.md](web-demos/swapping_discord/README.md)

</details>



## Purpose and Scope

This document covers the Picsi.AI face swapping service, a Discord bot application that provides advanced face swapping capabilities using InsightFace's state-of-the-art models. The system allows users to register facial identities, swap faces in images, and perform various face transformation operations through Discord slash commands and context menus.

For information about the underlying face swapping algorithms and models, see [Python Package](#5) and [Model Zoo](#5.2). For web-based demonstrations, see [Web Demos](#6.2).

## System Overview

Picsi.AI is a production-ready Discord bot service that integrates InsightFace's most advanced face swapping models (`inswapper_cyn` and `inswapper_dax`) into a user-friendly chat interface. The system provides both slash commands and context menu interactions for face swapping operations.

```mermaid
graph TB
    subgraph "Picsi.AI Discord Bot Architecture"
        USER[Discord User] --> SLASH[Slash Commands]
        USER --> CONTEXT[Context Menu]
        
        SLASH --> SAVEID["/saveid"]
        SLASH --> SETID["/setid"] 
        SLASH --> SWAPID["/swapid"]
        SLASH --> LISTID["/listid"]
        SLASH --> DELID["/delid"]
        SLASH --> DELALL["/delall"]
        
        CONTEXT --> INSWAPPER["Apps/INSwapper"]
        
        subgraph "Backend Services"
            QUEUE[Request Queue]
            IDENTITY[Identity Management]
            SWAP[Face Swapping Engine]
            STORAGE[Feature Storage]
        end
        
        SAVEID --> IDENTITY
        SETID --> IDENTITY
        LISTID --> IDENTITY
        DELID --> IDENTITY
        DELALL --> IDENTITY
        
        SWAPID --> QUEUE
        INSWAPPER --> QUEUE
        QUEUE --> SWAP
        
        IDENTITY --> STORAGE
        SWAP --> MODELS[inswapper_cyn/inswapper_dax]
    end
    
    subgraph "InsightFace Integration"
        MODELS --> INSIGHTFACE[InsightFace Core]
        INSIGHTFACE --> DETECTION[Face Detection]
        INSIGHTFACE --> RECOGNITION[Face Recognition]
        INSIGHTFACE --> ALIGNMENT[Face Alignment]
    end
```

Sources: [README.md:22-48](), [web-demos/swapping_discord/README.md:1-12]()

## Discord Bot Commands

The Picsi.AI Discord bot implements a comprehensive command system for face swapping operations. The bot uses Discord's slash command API and provides both command-line and context menu interfaces.

### Core Command Structure

```mermaid
graph LR
    subgraph "Identity Management Commands"
        SAVEID["/saveid name image"] --> REGISTER["Register ID Feature"]
        SETID["/setid name"] --> DEFAULT["Set Default Identity"]
        LISTID["/listid"] --> DISPLAY["Display Registered IDs"]
        DELID["/delid name"] --> REMOVE["Remove Specific ID"]
        DELALL["/delall"] --> CLEAR["Clear All IDs"]
    end
    
    subgraph "Face Swapping Commands"
        SWAPID["/swapid name(s) image"] --> PROCESS["Process Face Swap"]
        CONTEXT_SWAP["Apps/INSwapper"] --> PROCESS
        PROCESS --> QUEUE["Backend Queue"]
        QUEUE --> ENGINE["Face Swapping Engine"]
    end
    
    subgraph "Advanced Features"
        GREEDY["--greedy mode"] --> SIMILARITY["Higher Identity Similarity"]
        OLDIFY["--oldify intensity"] --> AGING["Age Transformation"]
        HIFIDELITY["-f flag"] --> QUALITY["Enhanced Quality"]
        SHARPEN["-s flag"] --> SHARPNESS["Extra Sharpness"]
    end
```

Sources: [web-demos/swapping_discord/README.md:118-162]()

### Command Specifications

| Command | Parameters | Function | Limitations |
|---------|------------|----------|-------------|
| `/saveid` | `name`, `image` | Register facial identity | Max 20 IDs, 10 char names |
| `/setid` | `name/preferences` | Set default identity or preferences | Comma-separated for multiple |
| `/swapid` | `name(s)`, `image` | Swap faces with registered ID | Supports ID mixing with `+` |
| `/listid` | None | List registered identities | Display only |
| `/delid` | `name` | Delete specific identity | Single ID removal |
| `/delall` | None | Delete all identities | Complete reset |

Sources: [web-demos/swapping_discord/README.md:122-148]()

## Technical Features and Models

### Advanced Face Swapping Models

Picsi.AI leverages the most sophisticated face swapping models in the InsightFace ecosystem:

- **inswapper_cyn**: Advanced model optimized for identity preservation
- **inswapper_dax**: High-quality model for complex lighting conditions
- **inswapper_128**: Legacy open-source model (superseded)

```mermaid
graph TB
    subgraph "Face Swapping Pipeline"
        INPUT[Input Image] --> DETECT[Face Detection]
        DETECT --> EXTRACT[Feature Extraction]
        EXTRACT --> ALIGN[Face Alignment]
        
        subgraph "Identity Processing"
            STORED[Stored Identity] --> FEATURE[Feature Vector]
            FEATURE --> NORMALIZE[Normalization]
        end
        
        ALIGN --> SWAP[Face Swapping Engine]
        NORMALIZE --> SWAP
        
        subgraph "Post-Processing"
            SWAP --> BLEND[Face Blending]
            BLEND --> ENHANCE[Quality Enhancement]
            ENHANCE --> SHARPEN[Sharpening - Optional]
            SHARPEN --> OUTPUT[Final Output]
        end
    end
    
    subgraph "Model Selection"
        QUEUE[Request Queue] --> MODEL_ROUTER[Model Router]
        MODEL_ROUTER --> INSWAPPER_CYN[inswapper_cyn]
        MODEL_ROUTER --> INSWAPPER_DAX[inswapper_dax]
    end
```

Sources: [README.md:24-38](), [web-demos/swapping_discord/README.md:59-66]()

### Advanced Processing Features

#### HiFidelity Mode
- Activated with `-f` flag
- Enhanced identity preservation
- Improved detail retention
- Compatible with other features

#### Aging Transformation
- `--oldify` or `-o` parameter
- Intensity range: 1-1000 (default: 300)
- Real-time age progression
- Combinable with face swapping

#### Quality Enhancement
- Automatic sharpening with `-s` flag
- Improved skin tone handling
- Optimized glasses processing
- Enhanced bang/fringe handling

Sources: [web-demos/swapping_discord/README.md:17-25](), [web-demos/swapping_discord/README.md:37-66]()

## System Architecture and Integration

### Backend Infrastructure

The Picsi.AI service implements a robust backend architecture designed for high availability and scalability:

```mermaid
graph TB
    subgraph "Client Layer"
        DISCORD[Discord API] --> BOT[Discord Bot Client]
        BOT --> COMMAND_PARSER[Command Parser]
        BOT --> CONTEXT_HANDLER[Context Menu Handler]
    end
    
    subgraph "Application Layer"
        COMMAND_PARSER --> QUEUE_MANAGER[Queue Manager]
        CONTEXT_HANDLER --> QUEUE_MANAGER
        QUEUE_MANAGER --> WORKER_POOL[Worker Pool]
        
        subgraph "Identity Service"
            ID_MANAGER[Identity Manager]
            ID_STORAGE[Identity Storage]
            ID_VALIDATOR[ID Validator]
        end
        
        WORKER_POOL --> ID_MANAGER
        ID_MANAGER --> ID_STORAGE
        ID_MANAGER --> ID_VALIDATOR
    end
    
    subgraph "Processing Layer"
        WORKER_POOL --> SWAP_ENGINE[Face Swap Engine]
        SWAP_ENGINE --> MODEL_LOADER[Model Loader]
        MODEL_LOADER --> INSWAPPER_MODELS[InSwapper Models]
        SWAP_ENGINE --> POSTPROCESS[Post-Processing]
    end
    
    subgraph "Storage Layer"
        ID_STORAGE --> FEATURE_DB[Feature Database]
        POSTPROCESS --> RESULT_CACHE[Result Cache]
    end
```

Sources: [web-demos/swapping_discord/README.md:74-76](), [web-demos/swapping_discord/README.md:202-204]()

### Integration with InsightFace Ecosystem

Picsi.AI serves as a production application layer built on top of InsightFace's core technologies:

```mermaid
graph TB
    subgraph "Picsi.AI Application Layer"
        DISCORD_BOT[Discord Bot Service]
        WEB_INTERFACE[Web Interface - picsi.ai]
        SUBSCRIPTION[Subscription Service]
        USER_MANAGEMENT[User Management]
    end
    
    subgraph "InsightFace Core Services"
        FACE_ANALYSIS[FaceAnalysis Class]
        MODEL_ZOO[Model Zoo]
        DETECTION_MODELS[Detection Models]
        RECOGNITION_MODELS[Recognition Models]
        SWAPPING_MODELS[Swapping Models]
    end
    
    subgraph "Infrastructure Services"
        QUEUE_SYSTEM[Request Queue System]
        RATE_LIMITING[Rate Limiting - 50 cmd/day]
        CREDIT_SYSTEM[Credit System]
        STORAGE_BACKEND[Feature Storage Backend]
    end
    
    DISCORD_BOT --> FACE_ANALYSIS
    WEB_INTERFACE --> FACE_ANALYSIS
    FACE_ANALYSIS --> MODEL_ZOO
    MODEL_ZOO --> SWAPPING_MODELS
    
    DISCORD_BOT --> QUEUE_SYSTEM
    QUEUE_SYSTEM --> RATE_LIMITING
    RATE_LIMITING --> CREDIT_SYSTEM
    
    USER_MANAGEMENT --> STORAGE_BACKEND
    SUBSCRIPTION --> CREDIT_SYSTEM
```

Sources: [README.md:47-48](), [web-demos/swapping_discord/README.md:9-11](), [web-demos/swapping_discord/README.md:228-232]()

## Usage Patterns and Limitations

### Multi-Face Processing

The system supports sophisticated multi-face replacement scenarios:

- **Comma-separated IDs**: `me,you,him,her` for sequential face mapping
- **Underscore placeholder**: `me,_,him` for selective face replacement
- **ID mixing**: `father+mother` for feature blending (up to 3 IDs)
- **Order sensitivity**: `mother+father` vs `father+mother` produces different results

### System Limitations

| Limitation | Value | Notes |
|------------|-------|-------|
| Daily commands | 50 per Discord account | Basic tier limitation |
| ID name length | 10 characters | Alphanumeric only |
| Max registered IDs | 20 per user | Permanent storage |
| Commands per image | 2 maximum | Even with 4+ faces detected |
| GIF frame limit | 75 (Pro), 20 (Basic) | Credit-based pricing |
| GIF file size | 10MB maximum | Increased from 7MB |

Sources: [web-demos/swapping_discord/README.md:69-86](), [web-demos/swapping_discord/README.md:210-232]()

### Performance Optimizations

The system implements several performance optimizations:

- **Queue-based processing**: Handles load balancing during peak usage
- **Model caching**: Reduces inference latency
- **Feature vector storage**: Eliminates re-computation of registered identities
- **Automatic model routing**: Selects optimal model based on input characteristics
- **Dynamic resolution scaling**: Adapts to input image dimensions

Sources: [web-demos/swapping_discord/README.md:74-76](), [web-demos/swapping_discord/README.md:202-204]()

---

# Page: Web Demos

# Web Demos

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [detection/scrfd/README.md](detection/scrfd/README.md)
- [web-demos/README.md](web-demos/README.md)
- [web-demos/swapping_discord/README.md](web-demos/swapping_discord/README.md)

</details>



This document covers the web-based demonstration applications provided by the InsightFace project. These demos showcase core face analysis capabilities through accessible web interfaces and services, allowing users to test face detection, recognition, and swapping functionalities without requiring local installation.

For information about the Python package implementation of these capabilities, see [Python Package](#5). For details about the underlying face swapping models and Discord bot implementation, see [Face Swapping (Picsi.AI)](#6.1).

## Overview

The InsightFace web demos provide three primary demonstration services that showcase the project's core face analysis capabilities through web-accessible interfaces.

```mermaid
graph TB
    subgraph "InsightFace Web Demo Ecosystem"
        WEBDEMOS["Web Demos<br/>demo.insightface.ai"]
        
        subgraph "Hosted Web Services"
            LOCALIZATION["Face Localization Demo<br/>demo.insightface.ai:7007"]
            RECOGNITION["Face Recognition Demo<br/>demo.insightface.ai:7008"]
            SWAPPING_OLD["Face Swapping Demo<br/>demo.insightface.ai:7009<br/>(Legacy)"]
        end
        
        subgraph "Discord-Based Services"
            DISCORD_BOT["Picsi.AI Discord Bot<br/>Client ID: 1090660574196674713"]
            PICSI_WEB["Picsi.AI Website<br/>www.picsi.ai"]
        end
        
        subgraph "Third-Party Integrations"
            HUGGINGFACE["Hugging Face Spaces<br/>SCRFD Demo"]
            GRADIO["Gradio Web Demo<br/>SCRFD Interface"]
        end
    end
    
    WEBDEMOS --> LOCALIZATION
    WEBDEMOS --> RECOGNITION
    WEBDEMOS --> SWAPPING_OLD
    
    DISCORD_BOT --> PICSI_WEB
    DISCORD_BOT --> SWAPPING_OLD
    
    HUGGINGFACE --> GRADIO
    
    style WEBDEMOS fill:#e1f5fe,stroke:#333,stroke-width:2px
    style DISCORD_BOT fill:#f3e5f5,stroke:#333,stroke-width:2px
```

Sources: [README.md:56-57](), [web-demos/README.md:4-18](), [detection/scrfd/README.md:5]()

## Demo Architecture

The web demos are structured as separate services running on different ports, each specializing in specific face analysis tasks.

```mermaid
graph LR
    subgraph "Demo Server Infrastructure"
        subgraph "Port 7007"
            DETECT_SERVER["Face Detection Service<br/>SCRFD Models"]
            DETECT_UI["Localization UI<br/>Upload & Visualize"]
        end
        
        subgraph "Port 7008"
            RECOG_SERVER["Face Recognition Service<br/>ArcFace Models"]
            RECOG_UI["Recognition UI<br/>Compare & Identify"]
        end
        
        subgraph "Port 7009"
            SWAP_SERVER["Face Swapping Service<br/>INSwapper Models"]
            SWAP_UI["Swapping UI<br/>(Deprecated)"]
        end
        
        subgraph "Discord Integration"
            DISCORD_API["Discord API Gateway"]
            BOT_COMMANDS["Bot Commands<br/>/saveid, /setid, /swapid"]
            PICSI_BACKEND["Picsi.AI Backend<br/>inswapper_cyn, inswapper_dax"]
        end
    end
    
    DETECT_SERVER --> DETECT_UI
    RECOG_SERVER --> RECOG_UI
    SWAP_SERVER --> SWAP_UI
    
    DISCORD_API --> BOT_COMMANDS
    BOT_COMMANDS --> PICSI_BACKEND
    
    SWAP_UI -.->|"Migrated to"| DISCORD_API
    
    style DETECT_SERVER fill:#e8f5e8,stroke:#333,stroke-width:2px
    style RECOG_SERVER fill:#fff3e0,stroke:#333,stroke-width:2px
    style SWAP_SERVER fill:#ffebee,stroke:#333,stroke-width:2px
    style DISCORD_API fill:#e3f2fd,stroke:#333,stroke-width:2px
```

Sources: [README.md:56-57](), [web-demos/README.md:4-18](), [web-demos/swapping_discord/README.md:1-10]()

## Face Localization Demo

The face localization demo provides a web interface for testing face detection capabilities using SCRFD models. It runs on port 7007 and allows users to upload images and visualize detected faces with bounding boxes and keypoints.

### Service Details

| Feature | Description |
|---------|-------------|
| **URL** | `http://demo.insightface.ai:7007/` |
| **Model** | SCRFD face detection models |
| **Capabilities** | Face detection, bounding box visualization, keypoint detection |
| **Input** | Image upload via web interface |
| **Output** | Annotated images with detected faces |

### Third-Party Integration

The SCRFD model is also available through Hugging Face Spaces, providing an alternative access point for face detection testing.

```mermaid
graph TB
    subgraph "Face Detection Demo Ecosystem"
        MAIN_DEMO["demo.insightface.ai:7007<br/>Official Demo"]
        
        subgraph "SCRFD Model Integration"
            SCRFD_MODELS["SCRFD Models<br/>500M, 1G, 2.5G, 10G, 34G"]
            SCRFD_KPS["SCRFD_KPS Models<br/>With Keypoint Detection"]
        end
        
        subgraph "Third-Party Platforms"
            HF_SPACES["Hugging Face Spaces<br/>hysts/insightface-SCRFD"]
            GRADIO_DEMO["Gradio Web Interface<br/>Interactive Demo"]
        end
    end
    
    MAIN_DEMO --> SCRFD_MODELS
    MAIN_DEMO --> SCRFD_KPS
    
    HF_SPACES --> GRADIO_DEMO
    GRADIO_DEMO --> SCRFD_MODELS
    
    style MAIN_DEMO fill:#e1f5fe,stroke:#333,stroke-width:2px
    style SCRFD_MODELS fill:#f1f8e9,stroke:#333,stroke-width:2px
    style HF_SPACES fill:#fff3e0,stroke:#333,stroke-width:2px
```

Sources: [README.md:56-57](), [detection/scrfd/README.md:5](), [detection/scrfd/README.md:120-133]()

## Face Recognition Demo

The face recognition demo runs on port 7008 and provides functionality for comparing and identifying faces using ArcFace models. Users can upload images and perform face verification or identification tasks.

### Recognition Capabilities

The demo showcases the following face recognition features:

- **Face Verification**: Compare two faces to determine if they belong to the same person
- **Face Identification**: Identify a face against a database of known faces
- **Feature Extraction**: Extract face embeddings for comparison
- **Similarity Scoring**: Provide confidence scores for face matches

```mermaid
graph TB
    subgraph "Face Recognition Demo Flow"
        UPLOAD["Image Upload<br/>Single or Multiple Faces"]
        
        subgraph "Processing Pipeline"
            DETECT["Face Detection<br/>SCRFD Models"]
            ALIGN["Face Alignment<br/>Landmark Detection"]
            EXTRACT["Feature Extraction<br/>ArcFace Models"]
        end
        
        subgraph "Recognition Tasks"
            VERIFY["Face Verification<br/>1:1 Comparison"]
            IDENTIFY["Face Identification<br/>1:N Search"]
            SIMILARITY["Similarity Scoring<br/>Distance Metrics"]
        end
        
        RESULTS["Results Display<br/>Matches & Scores"]
    end
    
    UPLOAD --> DETECT
    DETECT --> ALIGN
    ALIGN --> EXTRACT
    
    EXTRACT --> VERIFY
    EXTRACT --> IDENTIFY
    EXTRACT --> SIMILARITY
    
    VERIFY --> RESULTS
    IDENTIFY --> RESULTS
    SIMILARITY --> RESULTS
    
    style UPLOAD fill:#e3f2fd,stroke:#333,stroke-width:2px
    style EXTRACT fill:#fff3e0,stroke:#333,stroke-width:2px
    style RESULTS fill:#e8f5e8,stroke:#333,stroke-width:2px
```

Sources: [README.md:56-57](), [web-demos/README.md:14-18]()

## Face Swapping Demo

The face swapping demonstration has evolved from a standalone web service to a sophisticated Discord bot implementation. The original web service on port 7009 has been superseded by the Picsi.AI Discord bot, which provides enhanced capabilities and user experience.

### Discord Bot Implementation

The Picsi.AI Discord bot represents the current state-of-the-art face swapping service, featuring advanced models and comprehensive user management.

```mermaid
graph TB
    subgraph "Picsi.AI Discord Bot Architecture"
        subgraph "Discord Interface"
            SLASH_COMMANDS["Slash Commands<br/>/saveid, /setid, /swapid, /listid"]
            CONTEXT_MENU["Context Menu<br/>Apps/INSwapper"]
            BOT_CLIENT["Discord Bot Client<br/>ID: 1090660574196674713"]
        end
        
        subgraph "Backend Services"
            PICSI_BACKEND["Picsi.AI Backend<br/>www.picsi.ai"]
            MODEL_ROUTER["Model Router<br/>inswapper_cyn, inswapper_dax"]
            USER_MGMT["User Management<br/>ID Storage, Quotas"]
        end
        
        subgraph "Advanced Models"
            INSWAPPER_CYN["inswapper_cyn<br/>Commercial Grade"]
            INSWAPPER_DAX["inswapper_dax<br/>High Fidelity"]
            LEGACY_MODEL["inswapper_128<br/>Open Source"]
        end
        
        subgraph "Processing Options"
            HIFIDELITY["HiFidelity Mode<br/>-f flag"]
            SHARPEN["Sharpen Mode<br/>-s flag"]
            OLDIFY["Oldify Feature<br/>-o flag"]
            GIF_SUPPORT["GIF Processing<br/>Up to 75 frames"]
        end
    end
    
    SLASH_COMMANDS --> BOT_CLIENT
    CONTEXT_MENU --> BOT_CLIENT
    BOT_CLIENT --> PICSI_BACKEND
    
    PICSI_BACKEND --> MODEL_ROUTER
    PICSI_BACKEND --> USER_MGMT
    
    MODEL_ROUTER --> INSWAPPER_CYN
    MODEL_ROUTER --> INSWAPPER_DAX
    MODEL_ROUTER --> LEGACY_MODEL
    
    MODEL_ROUTER --> HIFIDELITY
    MODEL_ROUTER --> SHARPEN
    MODEL_ROUTER --> OLDIFY
    MODEL_ROUTER --> GIF_SUPPORT
    
    style BOT_CLIENT fill:#e3f2fd,stroke:#333,stroke-width:2px
    style PICSI_BACKEND fill:#f3e5f5,stroke:#333,stroke-width:2px
    style INSWAPPER_CYN fill:#e8f5e8,stroke:#333,stroke-width:2px
    style INSWAPPER_DAX fill:#e8f5e8,stroke:#333,stroke-width:2px
```

Sources: [web-demos/swapping_discord/README.md:1-10](), [web-demos/swapping_discord/README.md:118-158](), [README.md:24-25](), [README.md:38-39]()

### Discord Bot Commands

The bot provides comprehensive command interface for face swapping operations:

| Command | Purpose | Example Usage |
|---------|---------|---------------|
| `/saveid` | Register identity photo | `/saveid john <upload-image>` |
| `/setid` | Set default identity | `/setid john` or `/setid --greedy` |
| `/listid` | List registered identities | `/listid` |
| `/delid` | Delete specific identity | `/delid john` |
| `/delall` | Delete all identities | `/delall` |
| `/swapid` | Perform face swapping | `/swapid john <upload-image>` |

### Advanced Features

The Discord bot includes sophisticated processing options:

- **HiFidelity Mode**: Enhanced quality processing using `-f` flag
- **Sharpen Mode**: Additional sharpening using `-s` flag  
- **Oldify Feature**: Age transformation using `-o` flag with intensity 1-1000
- **ID Mixing**: Combine multiple identities using `+` operator
- **GIF Support**: Process animated GIFs up to 75 frames for Pro users
- **Multi-Face Processing**: Handle multiple faces in single image

Sources: [web-demos/swapping_discord/README.md:118-158](), [web-demos/swapping_discord/README.md:17-25](), [web-demos/swapping_discord/README.md:68-72]()

## Service Migration and Evolution

The web demos have evolved significantly, with the face swapping service transitioning from a standalone web application to a comprehensive Discord bot service.

### Migration Timeline

| Date | Update | Impact |
|------|--------|---------|
| **2022-09-22** | Initial web demos launched | Three services on ports 7007, 7008, 7009 |
| **2023-04-01** | Discord bot integration | Face swapping moved to Discord platform |
| **2023-04-18** | Slash commands support | Enhanced Discord bot interface |
| **2024-08-01** | Advanced models deployment | `inswapper_cyn` and `inswapper_dax` integration |

### Current Status

```mermaid
graph TB
    subgraph "Current Web Demo Status"
        subgraph "Active Services"
            DETECT_ACTIVE["Face Localization<br/>demo.insightface.ai:7007<br/>Status: Active"]
            RECOG_ACTIVE["Face Recognition<br/>demo.insightface.ai:7008<br/>Status: Active"]
        end
        
        subgraph "Migrated Services"
            SWAP_LEGACY["Face Swapping<br/>demo.insightface.ai:7009<br/>Status: Legacy"]
            DISCORD_CURRENT["Picsi.AI Discord Bot<br/>Status: Primary Platform"]
        end
        
        subgraph "Third-Party"
            HF_ACTIVE["Hugging Face Spaces<br/>SCRFD Demo<br/>Status: Active"]
        end
    end
    
    SWAP_LEGACY -.->|"Migrated to"| DISCORD_CURRENT
    
    style DETECT_ACTIVE fill:#e8f5e8,stroke:#333,stroke-width:2px
    style RECOG_ACTIVE fill:#e8f5e8,stroke:#333,stroke-width:2px
    style SWAP_LEGACY fill:#ffebee,stroke:#333,stroke-width:2px
    style DISCORD_CURRENT fill:#e3f2fd,stroke:#333,stroke-width:2px
```

Sources: [README.md:56-57](), [web-demos/README.md:4-6](), [web-demos/swapping_discord/README.md:1-10]()

## Access and Usage

### Web Service Access

The remaining web demos are accessible through direct HTTP endpoints:

- **Face Localization**: `http://demo.insightface.ai:7007/`
- **Face Recognition**: `http://demo.insightface.ai:7008/`

### Discord Bot Access

The Picsi.AI Discord bot requires invitation and setup:

1. **Bot Invitation**: Use the OAuth2 authorization link with client ID `1090660574196674713`
2. **Discord Server**: Join the discussion server for support and updates
3. **Website**: Visit `www.picsi.ai` for documentation and subscription options
4. **User Guide**: Access comprehensive documentation at `www.picsi.ai/docs`

### Usage Limitations

| Service | Limitation | Details |
|---------|------------|---------|
| **Discord Bot** | 50 commands/day | Per Discord account |
| **GIF Processing** | 75 frames max | Pro users only |
| **ID Storage** | 20 identities max | Per user account |
| **ID Name Length** | 10 characters | Alphanumeric only |

Sources: [web-demos/swapping_discord/README.md:5-11](), [web-demos/swapping_discord/README.md:229-230](), [web-demos/swapping_discord/README.md:69](), [web-demos/swapping_discord/README.md:210-212]()

---

# Page: Evaluation and Benchmarks

# Evaluation and Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [challenges/README.md](challenges/README.md)
- [challenges/cvpr23-fas-wild/README.md](challenges/cvpr23-fas-wild/README.md)
- [challenges/iccv21-mfr/README.md](challenges/iccv21-mfr/README.md)
- [challenges/mfr/README.md](challenges/mfr/README.md)

</details>



This document covers the evaluation infrastructure, benchmark datasets, and challenge platforms maintained by InsightFace for assessing face recognition, detection, and anti-spoofing algorithms. The evaluation system includes multiple test datasets, standardized metrics, and automated submission platforms for academic and industry research.

For information about specific model implementations and training procedures, see [Dataset Preparation and Training](#7.2). For details about challenge-specific platforms and competitions, see [Challenge Platforms](#7.1).

## Overview of Evaluation Infrastructure

The InsightFace evaluation system provides comprehensive benchmarking capabilities across multiple face analysis tasks through standardized datasets, metrics, and automated evaluation platforms.

```mermaid
graph TB
    subgraph "Evaluation Infrastructure"
        CODALAB["Codalab Competitions<br/>codalab.lisn.upsaclay.fr"]
        SUBMIT_SERVER["Submission Server<br/>iccv21-mfr.com"]
        EVAL_ENGINE["Evaluation Engine<br/>ONNX Runtime GPU"]
        LEADERBOARD["Public Leaderboards<br/>insightface.ai/mfr21"]
    end
    
    subgraph "Challenge Platforms"
        ICCV21_MFR["ICCV21-MFR<br/>Masked Face Recognition"]
        CVPR23_FAS["CVPR23-FAS-Wild<br/>Face Anti-spoofing"]
        MFR_ONGOING["MFR-Ongoing<br/>Continuous Evaluation"]
    end
    
    subgraph "Test Datasets"
        MASK_SET["Mask Test Set<br/>6,964 identities"]
        CHILDREN_SET["Children Test Set<br/>14,344 identities"]
        MULTIRACIAL_SET["Multi-racial Test Set<br/>242,143 identities"]
        PUBLIC_BENCHMARKS["Public Benchmarks<br/>IJBC, LFW, CFPFP, AgeDB"]
    end
    
    subgraph "Evaluation Metrics"
        TAR_METRICS["TAR at FAR thresholds<br/>e-4, e-5, e-6"]
        FAS_METRICS["Anti-spoofing Metrics<br/>APCER, BPCER, ACER"]
        COSINE_SIM["Cosine Similarity<br/>Matching Scores"]
    end
    
    ICCV21_MFR --> SUBMIT_SERVER
    CVPR23_FAS --> CODALAB
    MFR_ONGOING --> SUBMIT_SERVER
    
    SUBMIT_SERVER --> EVAL_ENGINE
    CODALAB --> EVAL_ENGINE
    EVAL_ENGINE --> LEADERBOARD
    
    EVAL_ENGINE --> MASK_SET
    EVAL_ENGINE --> CHILDREN_SET
    EVAL_ENGINE --> MULTIRACIAL_SET
    EVAL_ENGINE --> PUBLIC_BENCHMARKS
    
    MASK_SET --> TAR_METRICS
    CHILDREN_SET --> TAR_METRICS
    MULTIRACIAL_SET --> TAR_METRICS
    PUBLIC_BENCHMARKS --> FAS_METRICS
    
    TAR_METRICS --> COSINE_SIM
    FAS_METRICS --> COSINE_SIM
```

**Sources:** [challenges/README.md:1-30](), [challenges/iccv21-mfr/README.md:1-188](), [challenges/cvpr23-fas-wild/README.md:1-173](), [challenges/mfr/README.md:1-140]()

## Test Datasets and Benchmarks

The evaluation system encompasses multiple specialized datasets designed to test different aspects of face recognition performance under various conditions.

### Core Test Datasets

The primary evaluation datasets focus on challenging scenarios that are underrepresented in typical training data:

| Dataset | Identities | Images | Positive Pairs | Negative Pairs | Purpose |
|---------|------------|--------|----------------|----------------|---------|
| Mask Test Set | 6,964 | 20,892 | 13,928 | 96,983,824 | Masked vs non-masked evaluation |
| Children Test Set | 14,344 | 157,280 | 1,773,428 | 24,735,067,692 | Age 2-16 recognition |
| Multi-racial Test Set | 242,143 | 1,624,305 | 4,689,037 | 2,638,360,419,683 | Cross-racial performance |

### Multi-racial Test Set Breakdown

The multi-racial dataset provides comprehensive evaluation across different ethnic groups:

| Race Category | Identities | Images | Positive Pairs | Negative Pairs |
|---------------|------------|--------|----------------|----------------|
| African | 43,874 | 298,010 | 870,091 | 88,808,791,999 |
| Caucasian | 103,293 | 697,245 | 2,024,609 | 486,147,868,171 |
| Indian | 35,086 | 237,080 | 688,259 | 56,206,001,061 |
| Asian | 59,890 | 391,970 | 1,106,078 | 153,638,982,852 |

### Public Benchmark Integration

The system also evaluates performance on established public benchmarks:

- **IJBC**: Evaluated at FAR ≤ 1e-5 and FAR ≤ 1e-4
- **LFW**: 1:1 verification protocol
- **CFPFP**: Cross-pose face verification
- **AgeDB-30**: Age-invariant face verification

**Sources:** [challenges/iccv21-mfr/README.md:43-89](), [challenges/mfr/README.md:26-76](), [challenges/cvpr23-fas-wild/README.md:98-173]()

## Evaluation Metrics and Protocols

### Face Recognition Metrics

The evaluation system uses True Acceptance Rate (TAR) at fixed False Acceptance Rate (FAR) thresholds:

```mermaid
graph LR
    subgraph "TAR Evaluation Protocol"
        INPUT["Model Predictions<br/>Cosine Similarity Scores"]
        THRESHOLD["Threshold Selection<br/>Based on FAR"]
        TAR_CALC["TAR Calculation<br/>At Fixed FAR"]
        RANKING["Final Ranking<br/>Combined Score"]
    end
    
    subgraph "Dataset-Specific FAR Thresholds"
        MASK_FAR["Mask Set<br/>FAR ≤ 1e-4"]
        CHILDREN_FAR["Children Set<br/>FAR ≤ 1e-4"]
        MULTIRACIAL_FAR["Multi-racial Set<br/>FAR ≤ 1e-6"]
        IJBC_FAR["IJBC<br/>FAR ≤ 1e-5, 1e-4"]
    end
    
    subgraph "Scoring Formula"
        COMBINED_SCORE["Combined Score<br/>0.25 × TAR@Mask + 0.75 × TAR@MR-All"]
    end
    
    INPUT --> THRESHOLD
    THRESHOLD --> TAR_CALC
    TAR_CALC --> RANKING
    
    MASK_FAR --> COMBINED_SCORE
    MULTIRACIAL_FAR --> COMBINED_SCORE
    COMBINED_SCORE --> RANKING
```

### Anti-spoofing Metrics

For face anti-spoofing challenges, the system uses ISO/IEC 30107-3 standardized metrics:

- **APCER**: Attack Presentation Classification Error Rate
- **BPCER**: Bona Fide Presentation Classification Error Rate  
- **ACER**: Average Classification Error Rate (final evaluation criterion)

**Sources:** [challenges/iccv21-mfr/README.md:90-99](), [challenges/mfr/README.md:78-89](), [challenges/cvpr23-fas-wild/README.md:60-96]()

## Submission and Evaluation Process

### Model Submission Pipeline

The evaluation system processes ONNX model submissions through an automated pipeline:

```mermaid
graph TB
    subgraph "Submission Process"
        ONNX_MODEL["ONNX Model<br/>model.onnx"]
        ZIP_PACKAGE["ZIP Package<br/>zip xxx.zip model.onnx"]
        VALIDATION["Model Validation<br/>onnx_helper.py"]
        SUBMISSION["Platform Submission<br/>Codalab/Submission Server"]
    end
    
    subgraph "Evaluation Runtime"
        ONNX_RUNTIME["ONNX Runtime GPU 1.8<br/>CUDA 11.1, cuDNN 8.0.5"]
        GPU_EVAL["GPU Evaluation<br/>RTX3090/Tesla V100"]
        INFERENCE["Inference Pipeline<br/>3×112×112 RGB input"]
        SCORING["Score Calculation<br/>Cosine Similarity"]
    end
    
    subgraph "Result Processing"
        LEADERBOARD_UPDATE["Leaderboard Update<br/>Public/Private Rankings"]
        METRIC_CALC["Metric Calculation<br/>TAR/APCER/BPCER/ACER"]
        FINAL_RANKING["Final Ranking<br/>Combined Scores"]
    end
    
    ONNX_MODEL --> ZIP_PACKAGE
    ZIP_PACKAGE --> VALIDATION
    VALIDATION --> SUBMISSION
    
    SUBMISSION --> ONNX_RUNTIME
    ONNX_RUNTIME --> GPU_EVAL
    GPU_EVAL --> INFERENCE
    INFERENCE --> SCORING
    
    SCORING --> METRIC_CALC
    METRIC_CALC --> LEADERBOARD_UPDATE
    LEADERBOARD_UPDATE --> FINAL_RANKING
```

### Submission Requirements

**Technical Constraints:**
- Input shape: `[*, 3, 112, 112]` (RGB order)
- Model format: ONNX
- Model size: ≤ 1GB
- Feature length: ≤ 512 (Sub-Track A) or ≤ 1024 (Sub-Track B)
- Inference time: ≤ 10ms (Sub-Track A) or ≤ 20ms (Sub-Track B) on Tesla V100
- Float-16 weights prohibited

**Submission Limits:**
- Maximum 3 submissions per day per participant
- ZIP packaging required: `zip xxx.zip model.onnx`
- Real organization names required for registration

**Sources:** [challenges/iccv21-mfr/README.md:124-141](), [challenges/mfr/README.md:118-131](), [challenges/cvpr23-fas-wild/README.md:34-46]()

## Baseline Performance Analysis

### Face Recognition Baselines

The evaluation system provides comprehensive baseline results across different backbones and training datasets:

| Backbone | Dataset | Method | Mask TAR | Children TAR | MR-All TAR | Model Size | Inference Time |
|----------|---------|---------|----------|--------------|------------|------------|----------------|
| ResNet18 | MS1MV3 | ArcFace | 47.853% | 41.047% | 68.326% | 91.658 MB | 1.856 ms |
| ResNet34 | MS1MV3 | ArcFace | 58.723% | 55.834% | 77.365% | 130.245 MB | 3.054 ms |
| ResNet50 | MS1MV3 | ArcFace | 63.850% | 60.457% | 80.533% | 166.305 MB | 4.262 ms |
| ResNet100 | MS1MV3 | ArcFace | 69.091% | 66.864% | 84.312% | 248.590 MB | 7.031 ms |
| ResNet100 | Glint360K | ArcFace | 75.567% | 75.202% | 90.659% | 248.590 MB | 7.038 ms |

### Anti-spoofing Baselines

| Backbone | Input Size | FLOPs | APCER | BPCER | ACER |
|----------|------------|-------|--------|--------|-------|
| ResNet18 | 224×224 | 1.8G | 4.244% | 4.245% | 4.245% (Dev) |
| ResNet18 | 224×224 | 1.8G | 6.145% | 8.874% | 7.509% (Test) |

**Sources:** [challenges/iccv21-mfr/README.md:101-117](), [challenges/mfr/README.md:93-112](), [challenges/cvpr23-fas-wild/README.md:152-166]()

## Evaluation Server Architecture

### Hardware and Software Stack

The evaluation infrastructure runs on standardized hardware configurations:

```mermaid
graph TB
    subgraph "Evaluation Server Stack"
        HARDWARE["Hardware Layer<br/>Tesla V100 / RTX3090 GPU"]
        CUDA["CUDA Runtime<br/>CUDA 11.1, cuDNN 8.0.5"]
        ONNX_RT["ONNX Runtime<br/>onnxruntime-gpu==1.8"]
        EVAL_SERVICE["Evaluation Service<br/>Model Loading & Inference"]
    end
    
    subgraph "Model Processing Pipeline"
        MODEL_LOAD["Model Loading<br/>ONNX Model Validation"]
        BATCH_PROC["Batch Processing<br/>Test Image Inference"]
        FEATURE_EXTRACT["Feature Extraction<br/>512/1024-dim vectors"]
        SIMILARITY_CALC["Similarity Calculation<br/>Cosine Distance"]
    end
    
    subgraph "Result Management"
        SCORE_DB["Score Database<br/>Submission Results"]
        LEADERBOARD_SVC["Leaderboard Service<br/>Public/Private Rankings"]
        NOTIFICATION["Result Notification<br/>Email/Web Interface"]
    end
    
    HARDWARE --> CUDA
    CUDA --> ONNX_RT
    ONNX_RT --> EVAL_SERVICE
    
    EVAL_SERVICE --> MODEL_LOAD
    MODEL_LOAD --> BATCH_PROC
    BATCH_PROC --> FEATURE_EXTRACT
    FEATURE_EXTRACT --> SIMILARITY_CALC
    
    SIMILARITY_CALC --> SCORE_DB
    SCORE_DB --> LEADERBOARD_SVC
    LEADERBOARD_SVC --> NOTIFICATION
```

### Validation and Quality Assurance

The system includes automated validation to ensure submission quality:

- **Model Validation**: `onnx_helper.py` checks for valid ONNX format
- **Input Shape Validation**: Ensures `[*, 3, 112, 112]` RGB input
- **Weight Precision Check**: Prohibits float-16 weights
- **Size Constraints**: Enforces model size limits
- **Inference Time Monitoring**: Tracks execution performance

**Sources:** [challenges/iccv21-mfr/README.md:136-141](), [challenges/mfr/README.md:124-131](), [challenges/cvpr23-fas-wild/README.md:34-41]()

---

# Page: Challenge Platforms

# Challenge Platforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [challenges/README.md](challenges/README.md)
- [challenges/cvpr23-fas-wild/README.md](challenges/cvpr23-fas-wild/README.md)
- [challenges/iccv21-mfr/README.md](challenges/iccv21-mfr/README.md)
- [challenges/mfr/README.md](challenges/mfr/README.md)

</details>



## Overview

InsightFace maintains several challenge platforms for evaluating face analysis algorithms across different domains. These platforms provide standardized benchmarks, evaluation metrics, and submission systems for the research community. The main challenge platforms include face recognition, face anti-spoofing, and specialized evaluation scenarios.

Challenge Platform Architecture
```mermaid
graph TD
    subgraph "InsightFace Challenge Platforms"
        A["challenges/"]
        
        A --> B["mfr/"]
        A --> C["iccv21-mfr/"]
        A --> D["cvpr23-fas-wild/"]
        A --> E["iccv19-lfr/"]
        
        B --> B1["MFR-Ongoing<br>README.md"]
        C --> C1["ICCV21-MFR<br>README.md"]
        D --> D1["CVPR23-FAS<br>README.md"]
        E --> E1["LFR19<br>README.md"]
        
        B1 --> B2["Submission Server<br>iccv21-mfr.com"]
        C1 --> C2["Leaderboard<br>insightface.ai/mfr21"]
        D1 --> D3["Codalab Platform<br>competitions/12933"]
    end
```

Sources: [challenges/README.md:20-24](), [challenges/mfr/README.md:22](), [challenges/iccv21-mfr/README.md:26](), [challenges/cvpr23-fas-wild/README.md:9]()

## Platform Types and Domains

The challenge platforms cover three main domains with different evaluation methodologies:

| Platform | Domain | Primary Focus | Evaluation System |
|----------|---------|---------------|-------------------|
| MFR-Ongoing | Face Recognition | Masked faces, children, multi-racial | Custom submission server |
| ICCV21-MFR | Face Recognition | Workshop competition with sub-tracks | Leaderboard ranking |
| CVPR23-FAS | Face Anti-Spoofing | Wild anti-spoofing detection | Codalab competitions |
| LFR19 | Face Recognition | Lightweight face recognition | Historical benchmark |

Sources: [challenges/README.md:20-24](), [challenges/mfr/README.md:1-7](), [challenges/iccv21-mfr/README.md:18-24](), [challenges/cvpr23-fas-wild/README.md:1-27]()

## MFR Challenge Platform

### Platform Structure

The MFR (Masked Face Recognition) platform consists of two main components: the original ICCV21-MFR workshop challenge and the ongoing MFR-Ongoing service. Both are also referred to as IFRT (InsightFace Recognition Test).

MFR Platform Components
```mermaid
graph LR
    subgraph "MFR Platform Architecture"
        A["challenges/iccv21-mfr/"]
        B["challenges/mfr/"]
        
        A --> A1["README.md"]
        A --> A2["tutorial_pytorch_cn.md"]
        A --> A3["onnx_helper.py"]
        
        B --> B1["README.md"]
        B --> B2["Submission Server<br>iccv21-mfr.com"]
        
        A1 --> C["Leaderboard<br>insightface.ai/mfr21"]
        B1 --> C
        
        A3 --> D["Model Validation<br>zip xxx.zip model.onnx"]
        B2 --> D
    end
```

### Test Datasets

The MFR platform maintains several private test datasets with minimal overlap with public training datasets:

#### Mask Test Set
- **Purpose**: Evaluate mask-to-nonmask face matching
- **Composition**: 6,964 identities, 6,964 masked images, 13,928 non-masked images
- **Evaluation**: 13,928 positive pairs, 96,983,824 negative pairs
- **Protocol**: TAR @ FAR≤10^-4 on mask-to-nonmask 1:1 protocol

#### Children Test Set
- **Purpose**: Evaluate face recognition on children (2-16 years old)
- **Composition**: 14,344 identities, 157,280 images
- **Evaluation**: 1,773,428 positive pairs, 24,735,067,692 negative pairs
- **Protocol**: TAR @ FAR≤10^-4 on all-to-all 1:1 protocol

#### Multi-Racial Test Set
- **Purpose**: Evaluate performance across different racial groups
- **Composition**: 242,143 identities, 1,624,305 images across 4 racial categories
- **Protocol**: TAR @ FAR≤10^-6 on all-to-all 1:1 protocol

| Race-Set | Identities | Images | Positive Pairs | Negative Pairs |
|----------|------------|--------|----------------|----------------|
| African | 43,874 | 298,010 | 870,091 | 88,808,791,999 |
| Caucasian | 103,293 | 697,245 | 2,024,609 | 486,147,868,171 |
| Indian | 35,086 | 237,080 | 688,259 | 56,206,001,061 |
| Asian | 59,890 | 391,970 | 1,106,078 | 153,638,982,852 |

### ICCV21-MFR Sub-Tracks

The ICCV21-MFR challenge defined two sub-tracks with different constraints:

| Sub-Track | Training Dataset | Feature Length | Inference Time | Model Size |
|-----------|------------------|----------------|----------------|------------|
| A | MS1M-V3 | ≤512 | ≤10ms on V100 | ≤1GB |
| B | Glint360K | ≤1024 | ≤20ms on V100 | ≤1GB |

Sources: [challenges/iccv21-mfr/README.md:126-128](), [challenges/mfr/README.md:43-71](), [challenges/iccv21-mfr/README.md:55-83]()

## CVPR23-FAS Challenge Platform

### Platform Overview

The CVPR23-FAS (Face Anti-Spoofing) challenge focuses on wild anti-spoofing detection with over 800K spoof photos and 500K live photos across 3 major categories and 17 subcategories.

CVPR23-FAS Platform Architecture
```mermaid
graph TD
    subgraph "CVPR23-FAS Challenge System"
        A["challenges/cvpr23-fas-wild/"]
        
        A --> B["README.md"]
        A --> C["Dataset Application<br>insightface.challenge@gmail.com"]
        A --> D["Codalab Platform<br>competitions/12933"]
        
        B --> E["Rules & Regulations"]
        B --> F["Evaluation Criteria"]
        B --> G["Submission Format"]
        
        E --> E1["Single DL model<br><5G FLOPs"]
        E --> E2["No external data<br>or pretrained models"]
        
        F --> F1["APCER Metric"]
        F --> F2["BPCER Metric"]
        F --> F3["ACER = (APCER + BPCER) / 2"]
        
        G --> G1["dev.txt predictions<br>140,058 lines"]
        G --> G2["test.txt predictions<br>755,179 lines"]
    end
```

### Technical Requirements

The CVPR23-FAS challenge enforces strict technical constraints:

- **Model Constraints**: Single deep learning model only, no model fusion
- **Computational Cost**: Less than 5G FLOPs (calculated using `ptflops` library)
- **External Data**: Prohibited - no external datasets or pretrained models
- **Reproducibility**: Top-3 winners must submit complete code

### Evaluation Methodology

The challenge uses ISO/IEC 30107-3 standardized metrics:

| Metric | Definition | Purpose |
|--------|------------|---------|
| APCER | Attack Presentation Classification Error Rate | Measures error rate on fake samples |
| BPCER/NPCER | Bona Fide/Normal Presentation Classification Error Rate | Measures error rate on live samples |
| ACER | Average Classification Error Rate = (APCER + BPCER) / 2 | Final evaluation criterion |

### Submission Format

The challenge uses a two-phase submission system:

**Phase 1 (Dev)**: Submit predictions for 140,058 dev samples
```
dev/000001.jpg 0.15361
dev/000002.jpg 0.23451
...
dev/140058.jpg 0.23394
```

**Phase 2 (Test)**: Submit combined predictions for 895,237 samples (dev + test)
```
dev/000001.jpg 0.15361
...
dev/140058.jpg 0.23394
test/000001.jpg 0.15361
...
test/755179.jpg 0.23394
```

### Baseline Performance

| Backbone | Input Crop | FLOPs | Dev ACER | Test ACER |
|----------|------------|-------|----------|-----------|
| ResNet18 | 224x224 | 1.8G | 4.245% | 7.509% |

Sources: [challenges/cvpr23-fas-wild/README.md:27-39](), [challenges/cvpr23-fas-wild/README.md:62-95](), [challenges/cvpr23-fas-wild/README.md:154-166]()

## Platform Technical Architecture

### Submission and Evaluation Systems

The challenge platforms use different submission and evaluation systems tailored to their specific requirements:

Challenge Platform Submission Systems
```mermaid
graph TD
    subgraph "Challenge Submission Architecture"
        A["MFR Platforms"]
        B["CVPR23-FAS Platform"]
        
        A --> A1["iccv21-mfr.com<br>Submission Server"]
        A --> A2["onnx_helper.py<br>Model Validation"]
        A --> A3["insightface.ai/mfr21<br>Leaderboard"]
        
        B --> B1["codalab.lisn.upsaclay.fr<br>competitions/12933"]
        B --> B2["ptflops<br>FLOPs Calculation"]
        B --> B3["ISO/IEC 30107-3<br>Evaluation Metrics"]
        
        A1 --> A4["ONNX Model<br>zip xxx.zip model.onnx"]
        A2 --> A4
        
        B1 --> B4["Prediction File<br>.txt in ZIP format"]
        B2 --> B4
    end
```

### Technical Requirements by Platform

| Platform | Input Format | Model Format | Hardware | Evaluation Framework |
|----------|--------------|--------------|----------|---------------------|
| MFR-Ongoing | 112×112 RGB | ONNX | RTX 3090, onnxruntime-gpu 1.8 | Custom server |
| ICCV21-MFR | 112×112 RGB | ONNX | Tesla V100, onnxruntime-gpu 1.6 | Custom server |
| CVPR23-FAS | Variable | Any DL model | Not specified | Codalab system |

### Model Validation and Constraints

**MFR Platforms**:
- Input shape: `[batch, 3, 112, 112]` (RGB order)
- Model packaging: `zip xxx.zip model.onnx`
- Validation tool: `onnx_helper.py` in [challenges/iccv21-mfr/onnx_helper.py]()
- Cosine similarity matching
- Float-16 weights prohibited

**CVPR23-FAS Platform**:
- Computational constraint: <5G FLOPs (validated using `ptflops` library)
- Single model only (no fusion)
- No external data or pretrained models
- Code submission required for top-3 winners

Sources: [challenges/mfr/README.md:123-129](), [challenges/iccv21-mfr/README.md:132-138](), [challenges/cvpr23-fas-wild/README.md:35-39]()

## Baseline Models and Performance

### MFR Platform Baselines

The MFR platforms provide comprehensive baseline models with different architectures and training datasets:

| Backbone | Dataset | Method | Mask TAR | MR-All TAR | Model Size (MB) | Inference (ms) |
|----------|---------|--------|----------|------------|-----------------|----------------|
| R18 | MS1MV3 | ArcFace | 47.853 | 68.326 | 91.658 | 1.856 |
| R34 | MS1MV3 | ArcFace | 58.723 | 77.365 | 130.245 | 3.054 |
| R50 | MS1MV3 | ArcFace | 63.850 | 80.533 | 166.305 | 4.262 |
| R100 | MS1MV3 | ArcFace | 69.091 | 84.312 | 248.590 | 7.031 |
| R18 | Glint360K | ArcFace | 53.317 | 72.074 | 91.658 | 2.013 |
| R34 | Glint360K | ArcFace | 65.106 | 83.015 | 130.245 | 3.044 |
| R50 | Glint360K | ArcFace | 70.233 | 87.077 | 166.305 | 4.340 |
| R100 | Glint360K | ArcFace | 75.567 | 90.659 | 248.590 | 7.038 |

**Final Ranking Formula**: `0.25 × TAR@Mask + 0.75 × TAR@MR-All`

### CVPR23-FAS Platform Baselines

The CVPR23-FAS platform provides baseline performance on both development and test sets:

| Backbone | Input Crop | FLOPs | Dev APCER | Dev BPCER | Dev ACER | Test APCER | Test BPCER | Test ACER |
|----------|------------|-------|-----------|-----------|----------|------------|------------|-----------|
| ResNet18 | 224×224 | 1.8G | 4.244% | 4.245% | 4.245% | 6.145% | 8.874% | 7.509% |

Performance Analysis
```mermaid
graph LR
    subgraph "Challenge Performance Factors"
        A["Performance Drivers"]
        
        A --> B["MFR Platform"]
        A --> C["CVPR23-FAS Platform"]
        
        B --> B1["Network Architecture<br>R18 → R34 → R50 → R100"]
        B --> B2["Training Dataset<br>MS1MV3 → Glint360K"]
        B --> B3["Ranking Formula<br>0.25×Mask + 0.75×MR-All"]
        
        C --> C1["Model Complexity<br>FLOPs constraint <5G"]
        C --> C2["Evaluation Metrics<br>APCER, BPCER, ACER"]
        C --> C3["Dataset Quality<br>800K+ spoof samples"]
    end
```

Sources: [challenges/mfr/README.md:99-116](), [challenges/iccv21-mfr/README.md:104-116](), [challenges/cvpr23-fas-wild/README.md:154-166]()

## Connection to InsightFace Ecosystem

The MFR Challenge is part of the broader InsightFace ecosystem, which includes various face analysis benchmarks and challenges. The relationship is shown below:

```mermaid
graph TD
    subgraph "InsightFace Challenges Ecosystem"
        A["InsightFace<br>Challenges"]
        
        A --> B["MFR-Ongoing<br>(This Document)"]
        A --> C["MFR21<br>(ICCVW'2021)"]
        A --> D["LFR19<br>(ICCVW'2019)"]
        
        B --> B1["Masked Faces"]
        B --> B2["Children Faces"]
        B --> B3["Multi-Racial"]
        B --> B4["Public Benchmarks"]
    end
```

Sources: [challenges/README.md:11-23]()

## Submission Guidelines

Participants must follow these guidelines when submitting to the MFR Challenge:

1. Package the ONNX model using `zip xxx.zip model.onnx`
2. Each participant can submit a maximum of three times per day
3. Organization names should be properly set (hiding not allowed for academic track)
4. Models can be set as public or private on the leaderboard
5. Model validation using `onnx_helper.py` is recommended before submission

The submission server is available at http://iccv21-mfr.com/ (note: may be temporarily offline due to resource constraints).

Sources: [challenges/mfr/README.md:134-139](), [challenges/mfr/README.md:3-4]()

## Current Status

As noted in the repository, the MFR Challenge service may be temporarily offline due to GPU resource constraints. Interested organizations or individuals who wish to host this service can contact the maintainers at the email address provided in the README.

Sources: [challenges/mfr/README.md:3-4]()

---

# Page: Dataset Preparation and Training

# Dataset Preparation and Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recognition/arcface_torch/README.md](recognition/arcface_torch/README.md)
- [recognition/arcface_torch/backbones/iresnet2060.py](recognition/arcface_torch/backbones/iresnet2060.py)
- [recognition/arcface_torch/configs/base.py](recognition/arcface_torch/configs/base.py)
- [recognition/arcface_torch/configs/wf42m_pfc02_vit_h.py](recognition/arcface_torch/configs/wf42m_pfc02_vit_h.py)
- [recognition/arcface_torch/dataset.py](recognition/arcface_torch/dataset.py)
- [recognition/arcface_torch/dist.sh](recognition/arcface_torch/dist.sh)
- [recognition/arcface_torch/docs/eval.md](recognition/arcface_torch/docs/eval.md)
- [recognition/arcface_torch/docs/install.md](recognition/arcface_torch/docs/install.md)
- [recognition/arcface_torch/docs/modelzoo.md](recognition/arcface_torch/docs/modelzoo.md)
- [recognition/arcface_torch/docs/prepare_webface42m.md](recognition/arcface_torch/docs/prepare_webface42m.md)
- [recognition/arcface_torch/eval/__init__.py](recognition/arcface_torch/eval/__init__.py)
- [recognition/arcface_torch/eval/verification.py](recognition/arcface_torch/eval/verification.py)
- [recognition/arcface_torch/eval_ijbc.py](recognition/arcface_torch/eval_ijbc.py)
- [recognition/arcface_torch/lr_scheduler.py](recognition/arcface_torch/lr_scheduler.py)
- [recognition/arcface_torch/run.sh](recognition/arcface_torch/run.sh)
- [recognition/arcface_torch/train_v2.py](recognition/arcface_torch/train_v2.py)
- [recognition/arcface_torch/utils/plot.py](recognition/arcface_torch/utils/plot.py)
- [recognition/arcface_torch/utils/utils_distributed_sampler.py](recognition/arcface_torch/utils/utils_distributed_sampler.py)

</details>



This document covers the procedures for preparing datasets and training face recognition models using the InsightFace ArcFace PyTorch implementation. It provides detailed guidance on dataset formats, configuration management, training procedures, and evaluation protocols.

For information about the Python package interface and model zoo, see [Python Package](#5). For details about challenge platforms and benchmarks, see [Challenge Platforms](#7.1).

## Dataset Preparation

### Supported Datasets

The InsightFace ArcFace PyTorch implementation supports multiple large-scale face recognition datasets:

| Dataset | Identities | Images | Description |
|---------|------------|--------|-------------|
| MS1MV2 | 87k | 5.8M | ArcFace training set |
| MS1MV3 | 93k | 5.2M | RetinaFace cleaned version |
| Glint360K | 360k | 17.1M | Large-scale dataset |
| WebFace42M | 2M | 42.5M | Largest open-source dataset |

### Dataset Format Requirements

The training system supports three primary data formats:

```mermaid
graph TD
    INPUT["Input Data Sources"] --> MXREC["MXNet RecordIO Format"]
    INPUT --> FOLDER["Image Folder Format"]
    INPUT --> SYNTHETIC["Synthetic Data"]
    
    MXREC --> TRAINREC["train.rec"]
    MXREC --> TRAINIDX["train.idx"]
    MXREC --> TRAINLST["train.lst"]
    
    FOLDER --> IMAGEFOLDER["ImageFolder Structure"]
    FOLDER --> TRANSFORMS["Data Transforms"]
    
    SYNTHETIC --> TESTDATA["SyntheticDataset"]
    
    TRAINREC --> MXFACE["MXFaceDataset"]
    TRAINIDX --> MXFACE
    IMAGEFOLDER --> IMGFOLDER["ImageFolder Dataset"]
    TESTDATA --> SYNTH["Synthetic Dataset"]
    
    MXFACE --> DATALOADER["get_dataloader"]
    IMGFOLDER --> DATALOADER
    SYNTH --> DATALOADER
```

**MXNet RecordIO Format**: The preferred format for large-scale training, requiring `train.rec` and `train.idx` files. The `MXFaceDataset` class handles this format with optimized loading.

**Image Folder Format**: Standard directory structure where each subdirectory represents an identity. Processed by PyTorch's `ImageFolder` with custom transforms.

**Synthetic Format**: Used for testing with artificially generated data via the `SyntheticDataset` class.

Sources: [recognition/arcface_torch/dataset.py:19-77](), [recognition/arcface_torch/dataset.py:137-174](), [recognition/arcface_torch/dataset.py:176-191]()

### WebFace42M Dataset Preparation

WebFace42M requires specific preparation steps for optimal training performance:

```mermaid
graph LR
    DOWNLOAD["Download WebFace42M"] --> EXTRACT["Extract 10 Sub-directories"]
    EXTRACT --> GENLIST["Generate train.lst"]
    GENLIST --> GENREC["Generate train.rec/idx"]
    GENREC --> SHUFFLE["Shuffle for DALI"]
    
    GENLIST --> IMREC["mxnet.tools.im2rec --list"]
    GENREC --> IMREC2["mxnet.tools.im2rec --num-thread 16"]
    SHUFFLE --> SHUFFLEPY["scripts/shuffle_rec.py"]
```

The preparation process involves:

1. **Download and Extract**: Obtain WebFace42M from the official source and extract the 10 subdirectories (0-9)
2. **Generate Lists**: Create `train.lst` using `mxnet.tools.im2rec --list --recursive`
3. **Generate Records**: Create `train.rec` and `train.idx` using `mxnet.tools.im2rec --num-thread 16 --quality 100`
4. **Shuffle for DALI**: Use `scripts/shuffle_rec.py` to create shuffled records for DALI acceleration

Sources: [recognition/arcface_torch/docs/prepare_webface42m.md:4-58](), [recognition/arcface_torch/README.md:67-72]()

## Training Configuration

### Configuration System Architecture

The training system uses a hierarchical configuration approach:

```mermaid
graph TB
    BASECONFIG["configs/base.py"] --> SPECIFIC["Specific Config Files"]
    SPECIFIC --> MS1MV3["configs/ms1mv3_r50"]
    SPECIFIC --> WF42M["configs/wf42m_pfc02_16gpus_r100"]
    SPECIFIC --> VITCONFIG["configs/wf42m_pfc03_40epoch_8gpu_vit_b"]
    
    BASECONFIG --> MARGIN["margin_list"]
    BASECONFIG --> NETWORK["network"]
    BASECONFIG --> BATCHSIZE["batch_size"]
    BASECONFIG --> OPTIMIZER["optimizer"]
    BASECONFIG --> PARTIALFC["sample_rate"]
    BASECONFIG --> DALI["dali"]
    
    GETCONFIG["utils_config.get_config"] --> PARSECONFIG["Parse Configuration"]
    PARSECONFIG --> TRAINV2["train_v2.py"]
```

**Base Configuration**: The `base.py` file defines default parameters including margin settings, network architecture, batch size, optimizer configuration, and Partial FC sampling rate.

**Specific Configurations**: Individual config files inherit from base settings and override specific parameters for different training scenarios.

Key configuration parameters:

- `margin_list`: ArcFace margin parameters (m1, m2, m3)
- `network`: Backbone architecture (r50, r100, vit_b, etc.)
- `sample_rate`: Partial FC sampling rate for large-scale training
- `dali`: Enable NVIDIA DALI for accelerated data loading
- `fp16`: Mixed precision training flag

Sources: [recognition/arcface_torch/configs/base.py:1-60](), [recognition/arcface_torch/train_v2.py:44-45]()

### Training Parameters

Essential training parameters are configured through the config system:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `embedding_size` | Feature dimension | 512 |
| `batch_size` | Training batch size | 128 |
| `lr` | Learning rate | 0.1 (SGD) / 0.001 (AdamW) |
| `momentum` | SGD momentum | 0.9 |
| `weight_decay` | Weight decay | 5e-4 |
| `sample_rate` | Partial FC sampling | 1.0 |
| `fp16` | Mixed precision | False |
| `num_workers` | Data loading workers | 2 |

Sources: [recognition/arcface_torch/configs/base.py:10-50]()

## Training Procedures

### Training Script Architecture

The main training workflow is implemented in `train_v2.py`:

```mermaid
graph TD
    MAIN["main(args)"] --> GETCONFIG["get_config"]
    GETCONFIG --> SETUPSEED["setup_seed"]
    SETUPSEED --> INITLOG["init_logging"]
    INITLOG --> DATALOADER["get_dataloader"]
    DATALOADER --> BACKBONE["get_model"]
    BACKBONE --> PARTIALFC["PartialFC_V2"]
    PARTIALFC --> OPTIMIZER["SGD/AdamW"]
    OPTIMIZER --> SCHEDULER["PolynomialLRWarmup"]
    SCHEDULER --> TRAINLOOP["Training Loop"]
    
    TRAINLOOP --> FORWARD["backbone(img)"]
    FORWARD --> LOSS["module_partial_fc(embeddings, labels)"]
    LOSS --> BACKWARD["loss.backward()"]
    BACKWARD --> STEP["opt.step()"]
    STEP --> CALLBACK["CallBackLogging/Verification"]
    CALLBACK --> CHECKPOINT["Save Checkpoint"]
```

The training process involves:

1. **Initialization**: Load configuration, set random seeds, initialize logging
2. **Data Loading**: Create distributed data loader with appropriate dataset
3. **Model Setup**: Initialize backbone network and Partial FC module
4. **Optimization**: Configure SGD or AdamW optimizer with learning rate scheduling
5. **Training Loop**: Forward pass, loss computation, backward pass, parameter updates
6. **Callbacks**: Logging, validation, and checkpoint saving

Sources: [recognition/arcface_torch/train_v2.py:42-250]()

### Single GPU Training

For single GPU training, use:

```bash
python train_v2.py configs/ms1mv3_r50_onegpu
```

Note: Single GPU training is not recommended for production use due to performance limitations.

### Multi-GPU Training

For training on a single machine with 8 GPUs:

```bash
torchrun --nproc_per_node=8 train_v2.py configs/ms1mv3_r50
```

### Distributed Training

For multi-node distributed training across 2 machines:

**Node 0:**
```bash
torchrun --nproc_per_node=8 --nnodes=2 --node_rank=0 --master_addr="ip1" --master_port=12581 train_v2.py configs/wf42m_pfc02_16gpus_r100
```

**Node 1:**
```bash
torchrun --nproc_per_node=8 --nnodes=2 --node_rank=1 --master_addr="ip1" --master_port=12581 train_v2.py configs/wf42m_pfc02_16gpus_r100
```

The distributed training setup automatically handles:
- Process group initialization via `distributed.init_process_group("nccl")`
- Rank and world size detection from environment variables
- Model parallelization using `DistributedDataParallel`
- Gradient synchronization with FP16 compression hooks

Sources: [recognition/arcface_torch/README.md:22-51](), [recognition/arcface_torch/train_v2.py:25-40]()

## Data Loading and Processing

### Data Loading Architecture

The data loading system provides optimized performance for large-scale training:

```mermaid
graph TB
    GETDATALOADER["get_dataloader"] --> CHECKFORMAT["Check Data Format"]
    CHECKFORMAT --> SYNTHETIC["Synthetic Dataset"]
    CHECKFORMAT --> MXRECORD["MXNet RecordIO"]
    CHECKFORMAT --> IMAGEFOLDER["Image Folder"]
    
    MXRECORD --> MXFACEDATASET["MXFaceDataset"]
    IMAGEFOLDER --> IMGFOLDER["ImageFolder + Transforms"]
    
    DALI["DALI Enabled?"] --> DALITER["dali_data_iter"]
    DALI --> REGULARDL["DataLoaderX"]
    
    MXFACEDATASET --> DISTSAMPLER["DistributedSampler"]
    DISTSAMPLER --> REGULARDL
    
    DALITER --> PIPELINE["DALI Pipeline"]
    PIPELINE --> AUGMENTATION["DALI Augmentation"]
    AUGMENTATION --> DALWRAPPER["DALIWarper"]
    
    REGULARDL --> BACKGROUND["BackgroundGenerator"]
    BACKGROUND --> PREFETCH["Prefetching"]
```

**DataLoaderX**: Enhanced data loader with background generation and GPU prefetching for improved performance.

**DALI Integration**: NVIDIA DALI support for accelerated data loading with built-in augmentation pipeline.

**Distributed Sampling**: Custom `DistributedSampler` ensures proper data distribution across multiple GPUs.

Sources: [recognition/arcface_torch/dataset.py:19-77](), [recognition/arcface_torch/dataset.py:107-135](), [recognition/arcface_torch/dataset.py:193-264]()

### Data Augmentation

The system supports two augmentation approaches:

**Standard PyTorch Transforms**:
- Random horizontal flip
- Normalization: `mean=[0.5, 0.5, 0.5], std=[0.5, 0.5, 0.5]`

**DALI Augmentation** (when `dali_aug=True`):
- Random resize (10% probability)
- Gaussian blur (20% probability)
- HSV color adjustment (20% probability)
- Grayscale conversion (10% probability)

Sources: [recognition/arcface_torch/dataset.py:44-48](), [recognition/arcface_torch/dataset.py:215-258]()

## Evaluation Protocols

### Evaluation System Architecture

The evaluation system supports multiple benchmark protocols:

```mermaid
graph TB
    EVALIJBC["eval_ijbc.py"] --> LOADMODEL["Load Model Weights"]
    LOADMODEL --> EMBEDDING["Embedding Class"]
    EMBEDDING --> GETFEATURES["get_image_feature"]
    GETFEATURES --> TEMPLATE["image2template_feature"]
    TEMPLATE --> VERIFICATION["verification"]
    VERIFICATION --> ROCSCORE["ROC Analysis"]
    
    CALLBACK["CallBackVerification"] --> VALTARGETS["val_targets"]
    VALTARGETS --> LOADBIN["load_bin"]
    LOADBIN --> TEST["test function"]
    TEST --> EVALUATE["evaluate"]
    EVALUATE --> METRICS["Accuracy, TPR, FPR"]
```

**IJB-C Evaluation**: Comprehensive evaluation on IJB-C dataset with template-to-template verification.

**Callback Verification**: Integrated validation during training using multiple test sets.

**Metrics**: Standard face recognition metrics including accuracy, TPR@FPR, and ROC curves.

Key evaluation parameters:
- `use_flip_test`: Enable test-time augmentation
- `use_norm_score`: Use feature normalization 
- `use_detector_score`: Weight features by face detection confidence

Sources: [recognition/arcface_torch/eval_ijbc.py:54-110](), [recognition/arcface_torch/eval/verification.py:179-198]()

### Performance Benchmarks

The system achieves state-of-the-art performance on standard benchmarks:

| Dataset | Backbone | MFR-ALL | IJB-C(1E-4) | IJB-C(1E-5) |
|---------|----------|---------|-------------|-------------|
| MS1MV3 | R50 | 79.14 | 96.37 | 94.47 |
| MS1MV3 | R100 | 81.97 | 96.85 | 95.02 |
| Glint360K | R50 | 86.34 | 97.16 | 95.81 |
| WebFace42M-PFC-0.2 | R100 | 96.27 | 97.70 | 96.31 |
| WebFace42M-PFC-0.3 | ViT-B | 97.16 | 97.91 | 97.05 |

Sources: [recognition/arcface_torch/README.md:94-141]()

## Key Code Components

### Core Training Components

The main training components and their relationships:

```mermaid
graph TB
    TRAINV2["train_v2.py"] --> CONFIGUTILS["utils.utils_config"]
    TRAINV2 --> BACKBONE["backbones.get_model"]
    TRAINV2 --> DATASET["dataset.get_dataloader"]
    TRAINV2 --> PARTIALFC["partial_fc_v2.PartialFC_V2"]
    TRAINV2 --> LOSS["losses.CombinedMarginLoss"]
    TRAINV2 --> SCHEDULER["lr_scheduler.PolynomialLRWarmup"]
    TRAINV2 --> CALLBACKS["utils.utils_callbacks"]
    
    DATASET --> MXFACEDATASET["MXFaceDataset"]
    DATASET --> DATALOADERX["DataLoaderX"]
    DATASET --> DALIWARPER["DALIWarper"]
    
    CALLBACKS --> LOGGING["CallBackLogging"]
    CALLBACKS --> VERIFICATION["CallBackVerification"]
```

**Primary Classes**:
- `MXFaceDataset`: Handles MXNet RecordIO format data loading
- `DataLoaderX`: Optimized data loader with background prefetching
- `PartialFC_V2`: Implements Partial FC for large-scale training
- `CombinedMarginLoss`: ArcFace margin loss implementation
- `PolynomialLRWarmup`: Learning rate scheduler with warmup

**Key Functions**:
- `get_dataloader()`: Creates appropriate data loader based on configuration
- `get_model()`: Instantiates backbone network
- `setup_seed()`: Ensures reproducible training

Sources: [recognition/arcface_torch/train_v2.py:8-19](), [recognition/arcface_torch/dataset.py:19-27](), [recognition/arcface_torch/dataset.py:137-174]()