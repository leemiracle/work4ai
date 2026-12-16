<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/segment-anything · page 6 Command Line Tools · fetched 2026-11-19 -->

# Command Line Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/amg.py](scripts/amg.py)
- [scripts/export_onnx_model.py](scripts/export_onnx_model.py)
- [segment_anything/build_sam.py](segment_anything/build_sam.py)

</details>



This page documents the command-line tools available in the Segment Anything Model (SAM) repository. These tools provide convenient ways to perform batch processing with SAM without writing custom code. For information about using SAM programmatically, see [Core Components](#3).

The repository provides two main command-line tools:
1. **Automatic Mask Generator** (`amg.py`) - Generates segmentation masks for all objects in images
2. **ONNX Export** (`export_onnx_model.py`) - Exports SAM models to ONNX format for deployment

## Overview

```mermaid
flowchart TD
    subgraph "Command Line Tools"
        direction LR
        AMG["amg.py\n(Automatic Mask Generator)"]
        ONNX["export_onnx_model.py\n(ONNX Exporter)"]
    end
    
    subgraph "Core SAM Components"
        SAM["Sam Model"]
        SamAMG["SamAutomaticMaskGenerator"]
        SamOnnx["SamOnnxModel"]
    end
    
    AMG --> SamAMG --> SAM
    ONNX --> SamOnnx --> SAM
    
    subgraph "Outputs"
        PNG["PNG Masks"]
        CSV["Metadata CSV"]
        JSON["JSON Masks (RLE)"]
        ONNX_FILE["ONNX Model"]
        QUANT["Quantized ONNX Model"]
    end
    
    AMG --> PNG
    AMG --> CSV
    AMG --> JSON
    ONNX --> ONNX_FILE
    ONNX --> QUANT
```

**Diagram: Command Line Tools System Overview**

Sources: [scripts/amg.py](), [scripts/export_onnx_model.py]()

## Automatic Mask Generator (amg.py)

The `amg.py` script runs SAM's automatic mask generator on images to produce segmentation masks without requiring user prompts. It can process individual images or entire directories, and can output masks in either PNG or COCO RLE format.

### Usage

```
python scripts/amg.py --input <input_path> --output <output_path> --model-type <model_type> --checkpoint <checkpoint_path> [options]
```

### Required Arguments

| Argument | Description |
|----------|-------------|
| `--input` | Path to an image or folder of images |
| `--output` | Directory where masks will be saved |
| `--model-type` | Model type: `default`, `vit_h`, `vit_l`, or `vit_b` |
| `--checkpoint` | Path to the SAM model checkpoint file |

### Optional Arguments

| Argument | Default | Description |
|----------|---------|-------------|
| `--device` | `cuda` | Device to run inference on (`cuda` or `cpu`) |
| `--convert-to-rle` | `False` | Save masks as COCO RLEs in JSON format instead of PNGs |

Sources: [scripts/amg.py:16-64]()

### Automatic Mask Generator Settings

The following parameters control the behavior of the automatic mask generation:

| Parameter | Description |
|-----------|-------------|
| `--points-per-side` | Number of points to sample along each side of the image |
| `--points-per-batch` | Number of points to process simultaneously |
| `--pred-iou-thresh` | Minimum predicted IoU for a mask to be kept |
| `--stability-score-thresh` | Minimum stability score for a mask to be kept |
| `--stability-score-offset` | Offset applied when calculating stability score |
| `--box-nms-thresh` | NMS threshold for removing duplicate masks |
| `--crop-n-layers` | Number of crop layers for hierarchical mask generation |
| `--crop-nms-thresh` | NMS threshold across different crop layers |
| `--crop-overlap-ratio` | Overlap ratio between adjacent crops |
| `--crop-n-points-downscale-factor` | Factor to reduce points-per-side for each crop layer |
| `--min-mask-region-area` | Minimum area for mask regions in pixels |

Sources: [scripts/amg.py:66-149]()

### Output Format

When running in the default mode (without `--convert-to-rle`), the script creates a directory for each input image containing:

1. PNG files for each generated mask (one file per mask)
2. A `metadata.csv` file with information about each mask, including:
   - Mask ID
   - Area in pixels
   - Bounding box coordinates
   - Point coordinates used as prompt
   - Predicted IoU score
   - Stability score
   - Crop box coordinates

When using `--convert-to-rle`, a single JSON file is created for each input image containing the masks in COCO RLE format.

Sources: [scripts/amg.py:152-174](), [scripts/amg.py:211-232]()

### Workflow

```mermaid
flowchart TD
    START["Script Start"] --> LOAD["Load SAM Model\n(sam_model_registry)"]
    LOAD --> INIT["Initialize Automatic\nMask Generator"]
    INIT --> CHECK["Check Input Path"]
    
    CHECK -->|"Directory"| LIST["List Image Files"]
    CHECK -->|"Single File"| PROC["Process Single Image"]
    LIST --> FOREACH["For Each Image"]
    
    FOREACH --> READ["Read Image (CV2)"]
    READ --> GENERATE["Generate Masks\n(SamAutomaticMaskGenerator)"]
    
    GENERATE -->|"binary_mask mode"| PNG["Write PNG Files"]
    GENERATE -->|"coco_rle mode"| JSON["Write JSON File"]
    
    PNG --> NEXT["Process Next Image"]
    JSON --> NEXT
    
    NEXT --> |"More Images"| FOREACH
    NEXT --> |"Done"| END["End"]
    
    PROC --> READ
```

**Diagram: Automatic Mask Generator Workflow**

Sources: [scripts/amg.py:195-233]()

## ONNX Export Tool (export_onnx_model.py)

The `export_onnx_model.py` script exports SAM models to ONNX format, which enables deployment across various platforms and runtime environments. For more information about the ONNX format and its benefits, see [ONNX Export](#5.1).

### Usage

```
python scripts/export_onnx_model.py --checkpoint <checkpoint_path> --output <output_path> --model-type <model_type> [options]
```

### Required Arguments

| Argument | Description |
|----------|-------------|
| `--checkpoint` | Path to the SAM model checkpoint |
| `--output` | Path to save the ONNX model |
| `--model-type` | Model type: `default`, `vit_h`, `vit_l`, or `vit_b` |

### Optional Arguments

| Argument | Default | Description |
|----------|---------|-------------|
| `--return-single-mask` | `False` | Export model that returns only the best mask instead of multiple masks |
| `--opset` | `17` | ONNX opset version (must be ≥11) |
| `--quantize-out` | `None` | If set, saves a quantized model at the specified path |
| `--gelu-approximate` | `False` | Use GELU approximation with tanh (useful for runtimes with slow/missing erf ops) |
| `--use-stability-score` | `False` | Use stability score instead of predicted mask quality |
| `--return-extra-metrics` | `False` | Return additional metrics (stability scores, areas, etc.) |

Sources: [scripts/export_onnx_model.py:22-94]()

### Export Process

```mermaid
flowchart TD
    START["Script Start"] --> LOAD["Load SAM Model\n(sam_model_registry)"]
    LOAD --> WRAP["Wrap with SamOnnxModel"]
    
    WRAP --> GELU{{"Use GELU\nApproximate?"}}
    GELU -->|"Yes"| REPLACE["Replace GELU with\nTanh Approximation"]
    GELU -->|"No"| DUMMY["Create Dummy Inputs"]
    REPLACE --> DUMMY
    
    DUMMY --> TEST["Test Model with\nDummy Inputs"]
    TEST --> EXPORT["Export to ONNX\n(torch.onnx.export)"]
    
    EXPORT --> VALIDATE["Validate with\nONNXRuntime"]
    
    VALIDATE --> QUANTIZE{{"Quantize?"}}
    QUANTIZE -->|"Yes"| QUANT["Quantize Model\n(quantize_dynamic)"]
    QUANTIZE -->|"No"| END["End"]
    QUANT --> END
```

**Diagram: ONNX Export Process Workflow**

Sources: [scripts/export_onnx_model.py:97-200]()

### Code Entity Relationships

```mermaid
classDiagram
    class export_onnx_model {
        +run_export()
        +to_numpy()
        +main()
    }
    
    class SamOnnxModel {
        +forward()
        +mask_decoder
        +model
    }
    
    class Sam {
        +image_encoder
        +prompt_encoder
        +mask_decoder
    }
    
    class sam_model_registry {
        +build_sam_vit_h
        +build_sam_vit_l
        +build_sam_vit_b
    }
    
    export_onnx_model --> sam_model_registry : uses
    export_onnx_model --> SamOnnxModel : creates
    SamOnnxModel --> Sam : wraps
    sam_model_registry --> Sam : builds
```

**Diagram: ONNX Export Code Entity Relationships**

Sources: [scripts/export_onnx_model.py:97-115](), [segment_anything/build_sam.py:47-52]()

## Common Examples

### Generating Masks for a Directory of Images

To generate masks for all images in a directory:

```bash
python scripts/amg.py \
  --input ./my_images/ \
  --output ./my_masks/ \
  --model-type vit_h \
  --checkpoint sam_vit_h_4b8939.pth \
  --device cuda
```

### Exporting a Model to ONNX Format

To export a SAM model to ONNX format:

```bash
python scripts/export_onnx_model.py \
  --checkpoint sam_vit_h_4b8939.pth \
  --output sam_onnx.onnx \
  --model-type vit_h
```

To also create a quantized version of the model:

```bash
python scripts/export_onnx_model.py \
  --checkpoint sam_vit_h_4b8939.pth \
  --output sam_onnx.onnx \
  --model-type vit_h \
  --quantize-out sam_onnx_quantized.onnx
```

Sources: [scripts/amg.py:236-238](), [scripts/export_onnx_model.py:174-201]()

## Integration with Overall System

The command line tools serve as high-level interfaces to the core SAM components. They provide convenient access to the functionality exposed by the Python API classes.

```mermaid
flowchart TD
    subgraph "Command Line Interfaces"
        AMG["amg.py"]
        ONNX["export_onnx_model.py"]
    end
    
    subgraph "High-Level Python API"
        SamAMG["SamAutomaticMaskGenerator"]
        SamOnnxModel["SamOnnxModel"]
    end
    
    subgraph "Core Model"
        SAM["Sam"]
        ImgEnc["ImageEncoderViT"]
        PromptEnc["PromptEncoder"]
        MaskDec["MaskDecoder"]
        SAM --- ImgEnc
        SAM --- PromptEnc
        SAM --- MaskDec
    end
    
    AMG --> SamAMG --> SAM
    ONNX --> SamOnnxModel --> SAM
    
    subgraph "Model Registry"
        registry["sam_model_registry"]
    end
    
    AMG --> registry --> SAM
    ONNX --> registry --> SAM
```

**Diagram: Command Line Tools Integration with Overall System**

Sources: [scripts/amg.py:195-201](), [scripts/export_onnx_model.py:107-115](), [segment_anything/build_sam.py:47-52]()

## Limitations and Considerations

1. **Memory Requirements**: The SAM model, especially the larger variants like `vit_h`, requires significant GPU memory. When processing high-resolution images, consider using a machine with adequate memory or switching to CPU execution with the `--device cpu` flag.

2. **Processing Speed**: Automatic mask generation can be time-consuming for large images or directories. Consider using the `--points-per-batch` parameter to optimize memory usage and speed.

3. **ONNX Compatibility**: When exporting to ONNX, certain operations might not be supported by all ONNX runtimes. The `--gelu-approximate` flag can help in some cases.

4. **Output Size**: The automatic mask generator can produce many masks per image. Consider using the filtering parameters like `--pred-iou-thresh` and `--stability-score-thresh` to reduce the number of masks.

Sources: [scripts/amg.py:67-149](), [scripts/export_onnx_model.py:69-84]()

---

