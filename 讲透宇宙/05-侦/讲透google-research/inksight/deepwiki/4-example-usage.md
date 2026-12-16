<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/inksight · page 4 Example Usage · fetched 2026-11-24 -->

# Example Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [colab.ipynb](colab.ipynb)
- [test_inputs/page.jpg](test_inputs/page.jpg)
- [test_inputs/word.jpg](test_inputs/word.jpg)

</details>



This page provides practical examples for using InkSight to convert offline handwritten content (images) into digital ink format. It covers both word-level and full-page handwriting conversion workflows and explains the different inference modes available in the system.

For information about the overall system architecture, see [System Architecture](#3), and for details about different model variants, see [Model Variants](#3.1).

## Workflow Overview

Below is a diagram showing the typical workflow when using InkSight:

```mermaid
graph TD
    Input["Input Handwritten Image"] --> Preprocess["load_and_pad_img_dir()"]
    Preprocess --> SingleWord["Single Word?"]
    
    SingleWord -->|"Yes"| DirectInference["Direct Model Inference"]
    SingleWord -->|"No"| TextDetection["Text Detection"]
    
    TextDetection --> DocTR["docTR OCR Predictor"]
    TextDetection --> Tesseract["pytesseract.image_to_string()"]
    
    DocTR --> Regions["Detected Text Regions"]
    Tesseract --> OCRText["Extracted Text"]
    
    Regions --> ProcessRegions["Process Each Region"]
    ProcessRegions --> DirectInference
    
    DirectInference --> InferenceMode["Select Inference Mode"]
    
    InferenceMode -->|"inference_mode='vanilla'"| VanillaMode["Vanilla Mode"]
    InferenceMode -->|"text=ocr_text, inference_mode='d+t'"| DtMode["Derender with Text Mode"]
    InferenceMode -->|"inference_mode='r+d'"| RdMode["Recognize and Derender Mode"]
    
    VanillaMode --> ModelOutput["Model Output"]
    DtMode --> ModelOutput
    RdMode --> ModelOutput
    
    ModelOutput --> InkObject["ink = output['ink']"]
    RdMode --> RecognizedText["recognized_text = output['text']"]
    
    InkObject --> Visualization["Visualization"]
    
    Visualization --> PlotInk["plot_ink()"]
    Visualization --> PlotGif["plot_ink_to_gif()"]
```

Sources: [colab.ipynb:36-100](), [README.md:50-75]()

## Basic Model Usage

### Loading the Model

The InkSight model can be loaded using TensorFlow's saved_model API:

```python
import tensorflow as tf

# Load the Small-p model
model = tf.saved_model.load("path/to/small-p-model")
```

### Basic Inference Pipeline

The basic inference pipeline consists of:
1. Loading and preprocessing the input image
2. Running the model inference
3. Processing the output (digital ink)

```python
from utils.io import load_and_pad_img_dir

# Load and preprocess the image
img = load_and_pad_img_dir("path/to/image.jpg")

# Run inference
output = model(tf.convert_to_tensor([img]))
ink = output["ink"]
```

Sources: [colab.ipynb:118-137](), [colab.ipynb:320-347]()

## Word-Level vs. Full-Page Conversion

### Word-Level Conversion

For single words or short phrases, the model can be applied directly:

```python
# Process a single word image
word_img = load_and_pad_img_dir("test_inputs/word.jpg")
output = model(tf.convert_to_tensor([word_img]))
word_ink = output["ink"]
```

Sources: [colab.ipynb:320-347](), [test_inputs/word.jpg:1-52]()

### Full-Page Conversion

For full pages, you need to detect text regions first, then process each region:

```python
# Using docTR for text detection
from doctr.models import ocr_predictor

# Load the text detection model
detector = ocr_predictor(det_arch='db_resnet50', reco_arch='crnn_vgg16_bn', pretrained=True)

# Detect text regions in the full page
result = detector([full_page_img])
regions = result.result[0].regions

# Process each region
all_inks = []
for region in regions:
    box = region.bbox
    region_img = full_page_img.crop(box).resize((224, 224))
    output = model(tf.convert_to_tensor([region_img]))
    all_inks.append(output["ink"])
```

Sources: [colab.ipynb:36-100](), [README.md:76-76]()

## Core Data Structures

Understanding the core data structures is essential for working with InkSight:

```mermaid
classDiagram
    class Ink {
        +strokes: List[Stroke]
        +__init__(list_of_strokes=None)
        +__len__()
        +__getitem__(index)
    }
    
    class Stroke {
        +x: List[float]
        +y: List[float]
        +__init__(list_of_coordinates=None)
        +__len__()
        +__getitem__(index)
    }
    
    class inkml_to_ink {
        <<function>>
        +inkml_file: str
        +return: Ink
    }
    
    class plot_ink {
        <<function>>
        +ink: Ink
        +ax: matplotlib.axes
        +lw: float
        +input_image: PIL.Image
        +with_path: bool
        +path_color: str
    }
    
    class plot_ink_to_gif {
        <<function>>
        +ink: Ink
        +output_filename: str
        +lw: float
        +input_image: PIL.Image
        +path_color: str
        +fps: int
    }
    
    Ink "1" o-- "*" Stroke : contains
    inkml_to_ink ..> Ink : creates
    plot_ink ..> Ink : uses
    plot_ink_to_gif ..> Ink : uses
```

Sources: [colab.ipynb:300-316](), [colab.ipynb:507-533](), [colab.ipynb:193-229](), [colab.ipynb:452-503]()

## Using Different Inference Modes

InkSight supports three inference modes, each with different characteristics and use cases:

### Inference Mode Comparison

| Mode | Flag | Description | Use Case |
|------|------|-------------|----------|
| Vanilla | `inference_mode="vanilla"` | Direct conversion without text guidance | When stroke fidelity is more important than text accuracy |
| Derender with Text | `inference_mode="d+t"`, `text=ocr_text` | Uses OCR text for guidance | When reliable OCR text is available |
| Recognize and Derender | `inference_mode="r+d"` | Recognizes text internally, then uses it for guidance | Best balance of text accuracy and stroke fidelity |

Sources: [README.md:50-70](), [colab.ipynb:36-100]()

### Vanilla Mode Example

```python
# Vanilla mode (direct derendering)
output = model(tf.convert_to_tensor([img]), inference_mode="vanilla")
ink = output["ink"]
```

### Derender with Text Mode Example

```python
# Get text using OCR
import pytesseract
text = pytesseract.image_to_string(img)

# Derender with Text mode
output = model(
    tf.convert_to_tensor([img]),
    text=text,
    inference_mode="d+t"
)
ink = output["ink"]
```

### Recognize and Derender Mode Example

```python
# Recognize and Derender mode
output = model(tf.convert_to_tensor([img]), inference_mode="r+d")
ink = output["ink"]
recognized_text = output["text"]  # The text recognized by the model
```

Sources: [README.md:50-70](), [colab.ipynb:36-100]()

## Working with Digital Ink

### Accessing Ink Data

The `Ink` and `Stroke` classes provide an interface for working with digital ink:

```python
from utils.ink import Ink, Stroke

# Create a stroke manually
stroke = Stroke([(10, 20), (15, 25), (20, 30)])

# Create an ink with multiple strokes
ink = Ink([stroke, Stroke([(30, 40), (35, 45)])])

# Access stroke data
for i, stroke in enumerate(ink.strokes):
    print(f"Stroke {i} has {len(stroke)} points")
    for j in range(len(stroke)):
        x, y = stroke[j]
        print(f"Point {j}: ({x}, {y})")
```

Sources: [colab.ipynb:300-316](), [colab.ipynb:507-533]()

### Visualizing Ink

InkSight provides utilities for visualizing digital ink:

```python
from utils.visualize import plot_ink, plot_ink_to_gif
import matplotlib.pyplot as plt

# Static visualization
fig, ax = plt.subplots(figsize=(8, 8))
plot_ink(ink, ax, input_image=img)
plt.show()

# Animated visualization
plot_ink_to_gif(ink, "output.gif", input_image=img, fps=30)
```

Sources: [colab.ipynb:193-229](), [colab.ipynb:452-503]()

## I/O Operations

### Working with inkML Files

```python
from utils.io import inkml_to_ink, parse_inkml_annotations

# Load inkML file to Ink object
ink = inkml_to_ink("path/to/file.inkml")

# Parse annotations from inkML file
annotations = parse_inkml_annotations("path/to/file.inkml")
```

Sources: [colab.ipynb:329-347](), [colab.ipynb:535-567]()

### Image Preprocessing

```python
from utils.io import load_and_pad_img_dir

# Load and preprocess an image
img = load_and_pad_img_dir("path/to/image.jpg")
```

Sources: [colab.ipynb:171-190](), [colab.ipynb:401-420]()

## Text Detection Options

InkSight supports multiple text detection methods for full-page conversion:

### docTR

```python
from doctr.models import ocr_predictor

detector = ocr_predictor(det_arch='db_resnet50', reco_arch='crnn_vgg16_bn', pretrained=True)
result = detector([img])
regions = result.result[0].regions
```

### Tesseract OCR

```python
import pytesseract
from PIL import Image

img = Image.open("path/to/image.jpg")
text = pytesseract.image_to_string(img)
```

Sources: [README.md:76-76]()

## Complete Example Workflow

Here's a complete example demonstrating how to process a handwritten image using all three inference modes:

```python
# Import necessary libraries
import tensorflow as tf
from utils.ink import Ink, Stroke
from utils.io import load_and_pad_img_dir
from utils.visualize import plot_ink, plot_ink_to_gif
import matplotlib.pyplot as plt

# Load the model
model = tf.saved_model.load("path/to/small-p-model")

# Load and preprocess the image
img = load_and_pad_img_dir("test_inputs/word.jpg")

# 1. Vanilla mode
vanilla_output = model(tf.convert_to_tensor([img]), inference_mode="vanilla")
vanilla_ink = vanilla_output["ink"]

# 2. Derender with Text mode
import pytesseract
text = pytesseract.image_to_string(img)
d_t_output = model(tf.convert_to_tensor([img]), text=text, inference_mode="d+t")
d_t_ink = d_t_output["ink"]

# 3. Recognize and Derender mode
r_d_output = model(tf.convert_to_tensor([img]), inference_mode="r+d")
r_d_ink = r_d_output["ink"]
r_d_text = r_d_output["text"]

# Visualize the results
fig, axes = plt.subplots(1, 3, figsize=(18, 6))
plot_ink(vanilla_ink, axes[0], input_image=img)
axes[0].set_title("Vanilla Mode")

plot_ink(d_t_ink, axes[1], input_image=img)
axes[1].set_title("Derender with Text Mode")

plot_ink(r_d_ink, axes[2], input_image=img)
axes[2].set_title("Recognize and Derender Mode")

plt.tight_layout()
plt.show()

# Generate animated visualizations
plot_ink_to_gif(vanilla_ink, "vanilla_output.gif", input_image=img)
plot_ink_to_gif(d_t_ink, "d_t_output.gif", input_image=img)
plot_ink_to_gif(r_d_ink, "r_d_output.gif", input_image=img)
```

Sources: [colab.ipynb:1-100](), [test_inputs/word.jpg:1-52]()

## Working with the Dataset

InkSight includes a dataset with sample inputs and model outputs. The structure is:

```
├── IMGUR5k
│   └── images_sample
│       ├── 0rMi6_45.png
│       ├── 0wxvqTL_23.png
│       ├── ...
├── large-i_IMGUR5K_inkml
│   └── d+t
│   └── vanilla
│   └── r+d
├── small-i_IMGUR5K_inkml
│   └── d+t
│   └── vanilla
│   └── r+d
└── small-p_IMGUR5K_inkml
│   └── d+t
│   └── vanilla
│   └── r+d
```

To visualize outputs from the dataset:

```python
from utils.io import inkml_to_ink, load_and_pad_img_dir
from utils.visualize import plot_ink
import matplotlib.pyplot as plt

# Load an input image
img = load_and_pad_img_dir("IMGUR5k/images_sample/0rMi6_45.png")

# Load the inkML files for different inference modes
vanilla_ink = inkml_to_ink("small-p_IMGUR5K_inkml/vanilla/0rMi6_45.inkml")
d_t_ink = inkml_to_ink("small-p_IMGUR5K_inkml/d+t/0rMi6_45.inkml")
r_d_ink = inkml_to_ink("small-p_IMGUR5K_inkml/r+d/0rMi6_45.inkml")

# Visualize the results
fig, axes = plt.subplots(1, 4, figsize=(20, 5))
axes[0].imshow(img)
axes[0].set_title("Original Image")

plot_ink(vanilla_ink, axes[1], input_image=img)
axes[1].set_title("Vanilla Mode")

plot_ink(d_t_ink, axes[2], input_image=img)
axes[2].set_title("Derender with Text Mode")

plot_ink(r_d_ink, axes[3], input_image=img)
axes[3].set_title("Recognize and Derender Mode")

plt.tight_layout()
plt.show()
```

Sources: [colab.ipynb:76-107]()

---

