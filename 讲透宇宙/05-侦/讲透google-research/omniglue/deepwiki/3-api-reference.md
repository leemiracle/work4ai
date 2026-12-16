<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/omniglue · page 3 API Reference · fetched 2026-11-24 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [__init__.py](__init__.py)
- [src/omniglue/__init__.py](src/omniglue/__init__.py)

</details>



This page provides a comprehensive reference for the OmniGlue API, outlining the core classes, methods, and parameters used for performing feature matching between images. The API is designed to be simple yet powerful, allowing users to leverage OmniGlue's generalizable feature matching capabilities with minimal code.

For installation instructions, please see [Installation Guide](#2). For practical examples and usage tutorials, refer to [Demo Walkthrough](#4).

## OmniGlue Class Architecture

OmniGlue exposes a simple, high-level API through its main `OmniGlue` class, which orchestrates the feature detection, extraction, and matching process.

```mermaid
classDiagram
    class OmniGlue {
        -og_model: "TensorFlow Model"
        -sp_model: "SuperPoint Model"
        -dino_model: "DINOv2 Model"
        +__init__(og_export, sp_export, dino_export)
        +FindMatches(image0, image1): "tuple"
    }
```

Sources: [src/omniglue/__init__.py:15-17](), [README.md:107-111]()

## Constructor

The `OmniGlue` class constructor initializes the system with paths to the required model weights.

| Parameter | Type | Description |
|-----------|------|-------------|
| `og_export` | `str` | Path to the OmniGlue model weights directory |
| `sp_export` | `str` | Path to the SuperPoint model weights directory |
| `dino_export` | `str` | Path to the DINOv2 model weights file |

**Example:**
```python
og = omniglue.OmniGlue(
  og_export='./models/og_export',
  sp_export='./models/sp_v6',
  dino_export='./models/dinov2_vitb14_pretrain.pth',
)
```

Sources: [README.md:107-111]()

## Methods

### FindMatches

The primary method for performing feature matching between two input images.

| Parameter | Type | Description |
|-----------|------|-------------|
| `image0` | `numpy.ndarray` | First input image as a numpy array |
| `image1` | `numpy.ndarray` | Second input image as a numpy array |

**Returns:**

| Return Value | Type | Description |
|--------------|------|-------------|
| `match_kp0s` | `numpy.ndarray` | (N, 2) array of (x,y) coordinates in image0 |
| `match_kp1s` | `numpy.ndarray` | (N, 2) array of (x,y) coordinates in image1 |
| `match_confidences` | `numpy.ndarray` | N-dim array of confidence scores for each match |

**Example:**
```python
match_kp0s, match_kp1s, match_confidences = og.FindMatches(image0, image1)
```

Sources: [README.md:113-117]()

## Processing Pipeline

The following sequence diagram illustrates the internal processing pipeline when using the OmniGlue API:

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant OmniGlue as "OmniGlue"
    participant SuperPoint as "SuperPoint (sp_model)"
    participant DINOv2 as "DINOv2 (dino_model)"
    participant OGMatcher as "OmniGlue Matcher (og_model)"
    
    Client->>OmniGlue: __init__(og_export, sp_export, dino_export)
    OmniGlue->>SuperPoint: "Load model from sp_export"
    OmniGlue->>DINOv2: "Load model from dino_export"
    OmniGlue->>OGMatcher: "Load model from og_export"
    
    Client->>OmniGlue: FindMatches(image0, image1)
    OmniGlue->>SuperPoint: "Detect keypoints"
    SuperPoint-->>OmniGlue: "keypoints0, keypoints1"
    OmniGlue->>DINOv2: "Extract foundation model features"
    DINOv2-->>OmniGlue: "features0, features1"
    OmniGlue->>OGMatcher: "Match with keypoint position-guided attention"
    OGMatcher-->>OmniGlue: "matches, confidences"
    OmniGlue-->>Client: "match_kp0s, match_kp1s, match_confidences"
```

Sources: [README.md:107-117]()

## Data Flow Architecture

This diagram illustrates how data flows through the OmniGlue system during the feature matching process:

```mermaid
graph TD
    subgraph "Input Images"
        image0["image0: numpy.ndarray"]
        image1["image1: numpy.ndarray"]
    end
    
    subgraph "OmniGlue.FindMatches"
        superpoint["SuperPoint: Keypoint Detection"]
        dinov2["DINOv2: Feature Extraction"]
        kpga["Keypoint Position-Guided Attention"]
        matcher["OmniGlue Matcher: Feature Matching"]
    end
    
    subgraph "Output Matches"
        match_kp0s["match_kp0s: numpy.ndarray[N,2]"]
        match_kp1s["match_kp1s: numpy.ndarray[N,2]"]
        match_confidences["match_confidences: numpy.ndarray[N]"]
    end
    
    image0 --> superpoint
    image1 --> superpoint
    superpoint --> dinov2
    dinov2 --> kpga
    kpga --> matcher
    matcher --> match_kp0s
    matcher --> match_kp1s
    matcher --> match_confidences
```

Sources: [README.md:113-117]()

## Required Model Files

OmniGlue requires three pre-trained models to function properly:

| Model | Path | Description |
|-------|------|-------------|
| SuperPoint | `./models/sp_v6` | Keypoint detector model |
| DINOv2 | `./models/dinov2_vitb14_pretrain.pth` | Foundation model for feature extraction (ViT-B/14 backbone) |
| OmniGlue | `./models/og_export` | Feature matching model |

```mermaid
graph TD
    OmniGlueClass["OmniGlue Class"] --> sp_model["sp_model (SuperPoint)"]
    OmniGlueClass --> dino_model["dino_model (DINOv2)"]
    OmniGlueClass --> og_model["og_model (OmniGlue Matcher)"]
    
    sp_model --> sp_path["models/sp_v6/*"]
    dino_model --> dino_path["models/dinov2_vitb14_pretrain.pth"]
    og_model --> og_path["models/og_export/*"]
```

Sources: [README.md:70-88]()

## Complete Example

The following example demonstrates a complete workflow using the OmniGlue API, from initialization to processing results:

```python
import omniglue
import numpy as np
from PIL import Image

# Load images
image0 = np.array(Image.open('path/to/image1.jpg'))
image1 = np.array(Image.open('path/to/image2.jpg'))

# Initialize OmniGlue
og = omniglue.OmniGlue(
  og_export='./models/og_export',
  sp_export='./models/sp_v6',
  dino_export='./models/dinov2_vitb14_pretrain.pth',
)

# Find matches
match_kp0s, match_kp1s, match_confidences = og.FindMatches(image0, image1)

# Process the results
print(f"Found {len(match_confidences)} matches.")
print(f"Average confidence: {np.mean(match_confidences)}")

# Filter matches by confidence threshold
high_confidence_mask = match_confidences > 0.8
high_conf_kp0s = match_kp0s[high_confidence_mask]
high_conf_kp1s = match_kp1s[high_confidence_mask]
print(f"Found {len(high_conf_kp0s)} high-confidence matches.")
```

Sources: [README.md:107-117]()

For visualization examples and a walkthrough of the demo application, please refer to the [Demo Walkthrough](#4).

---

