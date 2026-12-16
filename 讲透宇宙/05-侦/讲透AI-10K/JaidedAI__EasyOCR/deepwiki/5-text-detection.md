<!-- source: DeepWiki mcp.deepwiki.com · repo JaidedAI/EasyOCR · page 5 Text Detection · fetched 2026-11-19 -->

# Text Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [easyocr/DBNet/DBNet.py](easyocr/DBNet/DBNet.py)
- [easyocr/DBNet/README.md](easyocr/DBNet/README.md)
- [easyocr/DBNet/assets/ops/dcn/functions/deform_conv.py](easyocr/DBNet/assets/ops/dcn/functions/deform_conv.py)
- [easyocr/DBNet/assets/ops/dcn/functions/deform_pool.py](easyocr/DBNet/assets/ops/dcn/functions/deform_pool.py)
- [easyocr/DBNet/assets/ops/dcn/setup.py](easyocr/DBNet/assets/ops/dcn/setup.py)
- [easyocr/craft_utils.py](easyocr/craft_utils.py)
- [easyocr/detection.py](easyocr/detection.py)
- [easyocr/detection_db.py](easyocr/detection_db.py)
- [easyocr/easyocr.py](easyocr/easyocr.py)
- [easyocr/scripts/compile_dbnet_dcn.py](easyocr/scripts/compile_dbnet_dcn.py)
- [easyocr/utils.py](easyocr/utils.py)

</details>



## Purpose and Scope

This document provides a comprehensive technical overview of the text detection capabilities in EasyOCR. Text detection is the critical first step in the OCR pipeline, responsible for identifying and localizing text regions within input images before passing them to the recognition module. For information about the text recognition process, see [Text Recognition](#6).

## Supported Detection Methods

EasyOCR implements two different text detection algorithms:

1. **CRAFT** (Character Region Awareness For Text detection) - The default method
2. **DBNet** (Differentiable Binarization Network) - An alternative method with different characteristics

```mermaid
flowchart LR
    A["Input Image"] --> B["Text Detection"]
    B --> C["Text Recognition"]
    B --> |"CRAFT"| D["Character Region Scores + Affinity Scores"]
    B --> |"DBNet"| E["Probability Heatmap Segmentation"]
    D --> F["Text Bounding Boxes"]
    E --> F
    F --> C
    C --> G["Text Output"]
```

Sources: [easyocr/easyocr.py:311-351](), [easyocr/detection.py:1-110](), [easyocr/detection_db.py:1-220]()

## Detection Process Flow

The text detection process follows a common flow regardless of the detection method used:

```mermaid
sequenceDiagram
    participant User as "User Application"
    participant Reader as "Reader Class"
    participant Detector as "Detector (CRAFT/DBNet)"
    participant Utils as "Utility Functions"

    User->>Reader: readtext(image)
    Reader->>Reader: reformat_input(image)
    Reader->>Reader: detect(img)
    
    alt CRAFT Detection
        Reader->>Detector: get_textbox(CRAFT parameters)
        Detector->>Detector: test_net()
        Detector->>Detector: getDetBoxes()
    else DBNet Detection
        Reader->>Detector: get_textbox(DBNet parameters)
        Detector->>Detector: test_net()
        Detector->>Detector: hmap2bbox()
    end
    
    Detector-->>Reader: text_box_list
    Reader->>Utils: group_text_box(text_box_list)
    Utils-->>Reader: horizontal_list, free_list
    Reader->>Reader: recognize()
    Reader-->>User: Return results
```

Sources: [easyocr/easyocr.py:440-474](), [easyocr/utils.py:450-555]()

## CRAFT Detection

CRAFT is the default detection method in EasyOCR. It generates two types of feature maps:

1. **Region Score Map**: Indicates the presence of individual characters
2. **Affinity Score Map**: Indicates connections between characters

These maps are then processed to identify text regions with high confidence.

```mermaid
flowchart TD
    A["Input Image"] --> B["Resize (resize_aspect_ratio)"]
    B --> C["Normalize (normalizeMeanVariance)"]
    C --> D["CRAFT CNN Model"]
    D --> E1["Region Score Map"]
    D --> E2["Affinity Score Map"]
    E1 --> F["getDetBoxes"]
    E2 --> F
    F --> G["adjustResultCoordinates"]
    G --> H["Text Bounding Boxes"]
```

Sources: [easyocr/detection.py:24-72](), [easyocr/craft_utils.py:20-251]()

### Key Components

- **Model Class**: `CRAFT` network architecture 
- **Detection Function**: `get_textbox` coordinates the detection process
- **Box Processing**: `getDetBoxes` converts score maps to text boxes, and `adjustResultCoordinates` scales them to the original image dimensions

## DBNet Detection

DBNet approaches text detection as a segmentation problem, producing a probability map that classifies each pixel as either text or non-text.

```mermaid
flowchart TD
    A["Input Image"] --> B["resize_image (multiple of 32)"]
    B --> C["normalize_image"]
    C --> D["DBNet Model (ResNet18/50 + DCN)"]
    D --> E["Probability Heatmap"]
    E --> F["binarize (thresholding)"]
    F --> G["hmap2bbox (contour extraction)"]
    G --> H1["boxes_batch"]
    G --> H2["scores_batch"]
    H1 --> I["Text Bounding Boxes"]
    H2 --> I
```

Sources: [easyocr/detection_db.py:15-220](), [easyocr/DBNet/DBNet.py:20-729]()

### Key Components

- **DBNet Class**: Main class that handles the detection process
- **Backbone Options**: 
  - `resnet18`: Faster processing (default for DBNet)
  - `resnet50`: Higher accuracy but slower
- **DCN Operations**: Deformable Convolution Network operators that require compilation for the target platform (CPU or CUDA)

### Special Requirements

DBNet requires compiled DCN operators to function:

- CPU version requires a GCC compiler > 4.9
- CUDA version requires GCC > 4.9 and CUDA Developer Toolkit > 9.0

The operators can be compiled just-in-time (JIT) when first used or ahead-of-time (AoT) using the provided setup script.

Sources: [easyocr/DBNet/README.md:1-172](), [easyocr/scripts/compile_dbnet_dcn.py:1-84]()

## Configuring the Detection Method

When initializing the `Reader` class, you can specify the detection method:

```python
# Using default CRAFT detector
reader = easyocr.Reader(['en'])

# Using DBNet detector
reader = easyocr.Reader(['en'], detect_network='dbnet18')
```

The detection method is set through the `detect_network` parameter in the `Reader` constructor:

```python
def __init__(self, lang_list, gpu=True, model_storage_directory=None,
             user_network_directory=None, detect_network="craft", 
             recog_network='standard', download_enabled=True, 
             detector=True, recognizer=True, verbose=True, 
             quantize=True, cudnn_benchmark=False):
```

Sources: [easyocr/easyocr.py:32-75](), [easyocr/easyocr.py:235-268]()

## Detection Parameters

Both detection methods share common parameters, and some are method-specific:

| Parameter | Description | Default | Applicable To |
|-----------|-------------|---------|---------------|
| `text_threshold` | Threshold for text confidence | 0.7 | Both |
| `link_threshold` | Threshold for link confidence | 0.4 | CRAFT |
| `low_text` | Lower bound for text confidence | 0.4 | Both |
| `canvas_size` | Resizing dimension for detection | 2560 | Both |
| `mag_ratio` | Image magnification ratio | 1.0 | Both |
| `slope_ths` | Slope threshold for merging boxes | 0.1 | Post-processing |
| `ycenter_ths` | Y-center threshold for merging | 0.5 | Post-processing |
| `height_ths` | Height threshold for merging | 0.5 | Post-processing |
| `width_ths` | Width threshold for merging | 0.5 | Post-processing |
| `add_margin` | Margin added to text boxes | 0.1 | Post-processing |
| `threshold` | General threshold | 0.2 | DBNet |
| `bbox_min_score` | Minimum score for a bounding box | 0.2 | Both |
| `bbox_min_size` | Minimum size for a bounding box | 3 | Both |
| `max_candidates` | Maximum number of candidates | 0 | DBNet |

These parameters can be tuned when calling the `readtext()` method to optimize detection performance for specific images.

Sources: [easyocr/easyocr.py:311-351](), [easyocr/easyocr.py:440-474]()

## Text Box Grouping

After initial detection, the `group_text_box()` function processes the detected regions to organize them into:

1. **Horizontal List**: Text in horizontal orientation
2. **Free List**: Text in arbitrary orientations

```mermaid
flowchart TD
    A["Detected Text Boxes"] --> B["Categorize by Slope"]
    B --> C1["Horizontal Text"]
    B --> C2["Free-form Text"]
    C1 --> D["Group by Y-center"]
    D --> E["Merge by Width & Height"]
    E --> F["Add Margins"]
    C2 --> G["Process as Polygons"]
    F --> H["Horizontal List"]
    G --> I["Free List"]
```

The grouping process considers several geometric properties:
- Slope between top and bottom edges (`slope_ths`)
- Vertical center positions (`ycenter_ths`)
- Height ratio between boxes (`height_ths`)
- Width-to-height relationship (`width_ths`)

Sources: [easyocr/utils.py:450-555]()

## Integration with OCR Pipeline

The text detection module integrates with the overall OCR pipeline:

```mermaid
flowchart LR
    A["Input Image"] --> B["detect()"]
    B --> C["horizontal_list, free_list"]
    C --> D["get_image_list()"]
    D --> E["Image crops"]
    E --> F["recognize()"]
    F --> G["Post-process"]
    G --> H["Final Results"]
    
    subgraph "Text Detection"
        B
        C
    end
    
    subgraph "Region Extraction"
        D
        E
    end
    
    subgraph "Text Recognition"
        F
    end
```

The `detect()` method returns two lists of bounding boxes:
- `horizontal_list`: Text regions in horizontal orientation
- `free_list`: Text regions in arbitrary orientations

These lists are used by `get_image_list()` to extract the text regions from the original image, which are then passed to the recognition module.

Sources: [easyocr/easyocr.py:353-377](), [easyocr/utils.py:580-623]()

## Performance Considerations

### Model Selection

| Detector | Memory Usage | Speed | Best For |
|----------|--------------|-------|----------|
| CRAFT | Lower | Moderate | General purpose, limited resources |
| DBNet (ResNet18) | Moderate | Moderate | Better handling of complex layouts |
| DBNet (ResNet50) | High | Slower | Highest accuracy with ample resources |

### Optimization Techniques

- **Quantization**: When `quantize=True` (default), models are quantized to int8 precision on CPU
- **GPU Acceleration**: When `gpu=True` (default) and a GPU is available, computation is offloaded to the GPU
- **Canvas Size**: Reducing `canvas_size` improves speed at the cost of potential accuracy for small text
- **Parameters**: Adjusting `text_threshold` and related parameters can balance between accuracy and speed

Sources: [easyocr/easyocr.py:76-90](), [easyocr/detection.py:74-90](), [easyocr/detection_db.py:105-146]()

## Example Detection Process

When a user calls `reader.readtext()`, the following steps occur for text detection:

1. The input image is reformatted and normalized
2. The `detect()` method is called with the configured parameters
3. The appropriate detection model (CRAFT or DBNet) processes the image
4. Text regions are identified and organized into horizontal and free-form lists
5. These regions are passed to the recognition module for text extraction

Sources: [easyocr/easyocr.py:440-474]()

## Conclusion

The Text Detection module in EasyOCR offers two powerful algorithms for identifying text regions in images. CRAFT provides robust general-purpose detection, while DBNet offers an alternative approach that may perform better for certain types of images. By understanding and configuring the available parameters, users can optimize the detection process for their specific needs.

For information about the subsequent text recognition stage, see [Text Recognition](#6).

---

