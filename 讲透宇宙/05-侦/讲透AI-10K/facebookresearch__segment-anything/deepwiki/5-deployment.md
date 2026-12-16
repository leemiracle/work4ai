<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/segment-anything · page 5 Deployment · fetched 2026-11-19 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/export_onnx_model.py](scripts/export_onnx_model.py)

</details>



This document outlines the various options for deploying the Segment Anything Model (SAM) in different environments. It covers deployment through Python APIs, exporting to ONNX format for broader compatibility, and running SAM in web browsers. For specific details on ONNX export options, see [ONNX Export](#5.1), and for information about the web demo application, see [Web Demo](#5.2).

## Deployment Options

SAM provides multiple deployment options depending on your use case, performance requirements, and target environment:

```mermaid
flowchart TD
    subgraph "SAM Deployment Options"
        A["SAM PyTorch Model"] --> B["Python API Deployment"]
        A --> C["ONNX Export"]
        C --> D["Browser Deployment"]
        C --> E["Mobile/Edge Deployment"]
        C --> F["Server Deployment"]
    end

    subgraph "Python API Options"
        B --> BA["SamPredictor"]
        B --> BB["SamAutomaticMaskGenerator"]
    end

    subgraph "ONNX Deployment"
        C --> CA["Standard ONNX Model"]
        C --> CB["Quantized ONNX Model"]
    end
```

**Diagram: SAM Deployment Options**

Sources: [README.md:87-99]()</file>

## Python API Deployment

The most straightforward deployment option is using SAM directly within Python applications through its provided APIs. This approach is ideal for server-side applications or local tools where you have control over the environment.

### Using SamPredictor

The `SamPredictor` class provides an interface for interactive segmentation with user-defined prompts:

```python
from segment_anything import SamPredictor, sam_model_registry
sam = sam_model_registry["<model_type>"](checkpoint="<path/to/checkpoint>")
predictor = SamPredictor(sam)
predictor.set_image(<your_image>)
masks, _, _ = predictor.predict(<input_prompts>)
```

### Using SamAutomaticMaskGenerator

For automatic generation of all potential masks in an image without user prompts:

```python
from segment_anything import SamAutomaticMaskGenerator, sam_model_registry
sam = sam_model_registry["<model_type>"](checkpoint="<path/to/checkpoint>")
mask_generator = SamAutomaticMaskGenerator(sam)
masks = mask_generator.generate(<your_image>)
```

### Command Line Interface

For quick mask generation from the command line:

```bash
python scripts/amg.py --checkpoint <path/to/checkpoint> --model-type <model_type> --input <image_or_folder> --output <path/to/output>
```

Sources: [README.md:53-80]()</file>

## ONNX Export and Deployment

Exporting SAM to ONNX format enables deployment across various environments that support ONNX runtime, including browsers, mobile devices, and edge computing platforms.

### ONNX Export Process

```mermaid
flowchart TD
    A["SAM PyTorch Model"] --> B["export_onnx_model.py"]
    B --> C["ONNX Model"]
    
    C -.-> D["Optional Quantization"]
    D -.-> E["Quantized ONNX Model"]
    
    subgraph "Export Script Components"
        F["sam_model_registry"]
        G["SamOnnxModel"]
        H["torch.onnx.export"]
    end
    
    B --> F
    B --> G
    B --> H
```

**Diagram: SAM ONNX Export Process**

Sources: [scripts/export_onnx_model.py:97-167]()</file>

### Export Command

The lightweight mask decoder can be exported to ONNX format using:

```bash
python scripts/export_onnx_model.py --checkpoint <path/to/checkpoint> --model-type <model_type> --output <path/to/output>
```

### Export Options

The export script offers several customization options:

| Parameter | Description |
|-----------|-------------|
| `--checkpoint` | Path to the SAM model checkpoint |
| `--output` | Filename to save the ONNX model |
| `--model-type` | Type of SAM model (default, vit_h, vit_l, vit_b) |
| `--return-single-mask` | Export model that returns only the best mask |
| `--opset` | ONNX opset version to use (default: 17) |
| `--quantize-out` | Optional path to save a quantized version of the model |
| `--gelu-approximate` | Replace GELU with tanh approximations |
| `--use-stability-score` | Use stability score instead of predicted quality score |
| `--return-extra-metrics` | Return additional metrics (stability scores, areas, etc.) |

Sources: [scripts/export_onnx_model.py:22-94]()</file>

### ONNX Model Architecture

```mermaid
graph TD
    subgraph "ONNX Model Interface"
        A["Inputs"] --> M["SAM ONNX Model"]
        M --> B["Outputs"]
    end

    subgraph "Input Components"
        A --> C["image_embeddings"]
        A --> D["point_coords"]
        A --> E["point_labels"]
        A --> F["mask_input"]
        A --> G["has_mask_input"]
        A --> H["orig_im_size"]
    end

    subgraph "Output Components"
        B --> I["masks"]
        B --> J["iou_predictions"]
        B --> K["low_res_masks"]
    end
```

**Diagram: SAM ONNX Model Interface**

Sources: [scripts/export_onnx_model.py:122-141]()</file>

### Using the Exported ONNX Model

The exported ONNX model expects specific inputs:
- `image_embeddings`: Output from the image encoder (which is not part of the ONNX model)
- `point_coords`: Coordinates of input points
- `point_labels`: Labels for input points
- `mask_input`: Optional input mask
- `has_mask_input`: Boolean indicating if a mask input is provided
- `orig_im_size`: Original image dimensions

And produces the following outputs:
- `masks`: Binary mask predictions
- `iou_predictions`: Predicted IoU scores for masks
- `low_res_masks`: Low-resolution mask outputs

Sources: [scripts/export_onnx_model.py:130-142]()</file>

## Web Browser Deployment

SAM can be deployed in web browsers using the exported ONNX model and ONNX Runtime Web.

### Web Demo Architecture

```mermaid
graph TD
    subgraph "Browser Environment"
        A["Web Interface"] --> B["ONNX Runtime Web"]
        B --> C["SAM ONNX Model"]
        D["Image"] --> E["Image Preprocessing"]
        E --> F["Feature Extraction"]
        F --> G["Image Embeddings"]
        G --> C
        A --> H["User Prompts"] --> C
        C --> I["Predicted Masks"]
        I --> A
    end
```

**Diagram: Web Demo Architecture**

Sources: [README.md:97-99]()</file>

### Web Demo Implementation

The SAM repository includes a React-based web demo in the `demo/` folder that demonstrates how to:
- Load and run the ONNX model in a browser
- Process images and generate embeddings
- Handle user interactions for prompts
- Visualize the segmentation masks

The web demo uses multithreading to maintain a responsive interface while performing model inference.

Sources: [README.md:97-99]()</file>

## Performance Considerations

### Model Size Options

SAM offers three model variants with different backbone sizes:

| Model Type | Description | Checkpoint |
|------------|-------------|------------|
| `default` or `vit_h` | ViT-H SAM model (largest) | sam_vit_h_4b8939.pth |
| `vit_l` | ViT-L SAM model (medium) | sam_vit_l_0b3195.pth |
| `vit_b` | ViT-B SAM model (smallest) | sam_vit_b_01ec64.pth |

Smaller models sacrifice some accuracy for faster inference and lower memory requirements.

Sources: [README.md:101-114]()</file>

### Optimization Techniques

Several options are available to optimize model performance:

1. **Model Quantization**
   - The ONNX export script provides options to quantize the model
   - Reduces model size and improves inference speed
   - Use the `--quantize-out` parameter with the export script

2. **Single Mask Return**
   - For high-resolution images, returning only the best mask can improve runtime
   - Use the `--return-single-mask` parameter with the export script

3. **GELU Approximation**
   - Replace GELU operations with approximations using tanh
   - Useful for runtimes with slow or unimplemented erf operations
   - Use the `--gelu-approximate` parameter with the export script

Sources: [scripts/export_onnx_model.py:42-74]()</file>

## Deployment Workflow Summary

```mermaid
flowchart LR
    subgraph "Development Environment"
        A["SAM PyTorch Model"] --> B["Python Development/Testing"]
        A --> C["ONNX Export"]
    end
    
    subgraph "Deployment Targets"
        C --> D["Python Server Deployment"]
        C --> E["Web Browser Deployment"]
        C --> F["Mobile/Edge Deployment"]
    end
    
    subgraph "User Interfaces"
        D --> G["API Endpoints"]
        E --> H["Interactive Web Demo"]
        F --> I["Mobile Applications"]
    end
```

**Diagram: SAM Deployment Workflow**

Sources: [README.md:87-99]()</file>

## Required Dependencies

Depending on your deployment target, different dependencies are required:

### Python API Deployment
- Python ≥ 3.8
- PyTorch ≥ 1.7
- TorchVision ≥ 0.8

### Additional Dependencies
- OpenCV (for mask post-processing)
- pycocotools (for COCO format)
- matplotlib (for visualization)
- ONNX Runtime (for running ONNX models)
- ONNX (for export)

### Web Deployment
- ONNX Runtime Web
- Web application framework (e.g., React)

Sources: [README.md:30-51]()</file>

---

