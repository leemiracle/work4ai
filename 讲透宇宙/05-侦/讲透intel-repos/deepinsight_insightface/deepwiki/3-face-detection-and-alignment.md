<!-- source: DeepWiki mcp.deepwiki.com · repo deepinsight/insightface · page 3 Face Detection and Alignment · fetched 2026-11-19 -->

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

