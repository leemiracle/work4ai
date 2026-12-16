<!-- source: DeepWiki mcp.deepwiki.com · repo JaidedAI/EasyOCR · page 3 Basic Usage · fetched 2026-11-19 -->

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [easyocr/__init__.py](easyocr/__init__.py)
- [easyocr/cli.py](easyocr/cli.py)
- [easyocr/craft_utils.py](easyocr/craft_utils.py)
- [easyocr/detection.py](easyocr/detection.py)
- [easyocr/easyocr.py](easyocr/easyocr.py)
- [easyocr/utils.py](easyocr/utils.py)
- [releasenotes.md](releasenotes.md)
- [setup.py](setup.py)

</details>



This document provides a comprehensive guide on how to use EasyOCR's core functionality through both its Python API and command-line interface. It covers basic initialization, text recognition, understanding output formats, and common parameters. For advanced customization options, see [Advanced Usage](#8).

## Python API

EasyOCR is designed to be simple to use while providing powerful OCR capabilities. The typical workflow consists of initializing a `Reader` instance with your desired languages and then using the `readtext` method to process images.

### Initializing the Reader

The first step is to import the library and create a `Reader` instance:

```python
import easyocr
reader = easyocr.Reader(['en'])  # English only
```

You can specify multiple languages:

```python
reader = easyocr.Reader(['en', 'fr'])  # English and French
```

The first time you create a `Reader` with a new language, EasyOCR will download the necessary model files automatically.

```mermaid
sequenceDiagram
    participant "User Code" as U
    participant "Reader Class" as R
    participant "Config System" as C
    participant "Model Storage" as M
    
    U->>R: Initialize(languages=['en'])
    R->>C: Get model paths and configurations
    C->>R: Return model info
    
    alt Models not available locally
        R->>M: Download required models
    end
    
    R->>R: Load detection model
    R->>R: Load recognition models
    R->>U: Return initialized Reader
```

**Important initialization parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `lang_list` | list | *required* | List of language codes (ISO 639) |
| `gpu` | bool | `True` | Enable GPU support if available |
| `model_storage_directory` | str | `None` | Custom path for model storage |
| `detect_network` | str | `'craft'` | Detection network (`'craft'` or `'dbnet18'`) |
| `recog_network` | str | `'standard'` | Recognition network type |
| `download_enabled` | bool | `True` | Enable automatic model downloading |
| `quantize` | bool | `True` | Enable model quantization for CPU optimization |

Sources: [easyocr/easyocr.py:32-91](), [README.md:54-101]()

### Reading Text from Images

Once the `Reader` is initialized, you can use the `readtext` method to perform OCR on images:

```python
# Path to an image file
result = reader.readtext('image.jpg')

# URL to an image
result = reader.readtext('https://example.com/image.jpg')

# OpenCV/NumPy image
import cv2
image = cv2.imread('image.jpg')
result = reader.readtext(image)
```

```mermaid
flowchart TD
    A["Input Image"] --> B["Reader.readtext()"]
    
    subgraph "EasyOCR Processing Pipeline"
        B --> C["Image Preprocessing"]
        C --> D["Text Detection\n(CRAFT/DBNet)"]
        D --> E["Extract Text Regions"]
        E --> F["Text Recognition\n(CNN+RNN+CTC)"]
        F --> G["Post-processing"]
    end
    
    G --> H["Output Results"]
```

Sources: [easyocr/easyocr.py:440-474](), [README.md:54-101]()

### Understanding the Output

By default, `readtext` returns a list where each element contains:
1. Bounding box coordinates (4 points)
2. Detected text
3. Confidence score

```python
# Default output format (detail=1)
[
    ([[73, 44], [488, 44], [488, 87], [73, 87]], 'Hello World', 0.89),
    ([[71, 102], [492, 102], [492, 145], [71, 145]], 'EasyOCR Demo', 0.75)
]
```

For a simpler output with just the text:

```python
result = reader.readtext('image.jpg', detail=0)
# Output: ['Hello World', 'EasyOCR Demo']
```

You can also get the output in dictionary or JSON format:

```python
result = reader.readtext('image.jpg', output_format='dict')
# Output: [{'boxes': [[73, 44], [488, 44], [488, 87], [73, 87]], 'text': 'Hello World', 'confident': 0.89}, ...]
```

```mermaid
classDiagram
    class "Standard Output Format" {
        List~Tuple~
        +boxes: List~List~int~~
        +text: String
        +confidence: Float
    }
    
    class "Simple Output Format" {
        List~String~
        +text values only
    }
    
    class "Dictionary Output Format" {
        List~Dict~
        +boxes: List~List~int~~
        +text: String
        +confident: Float
    }
    
    class "JSON Output Format" {
        List~String~
        +JSON-serialized dictionaries
    }
    
    "Standard Output Format" <|-- "Simple Output Format" : detail=0
    "Standard Output Format" <|-- "Dictionary Output Format" : output_format='dict'
    "Standard Output Format" <|-- "JSON Output Format" : output_format='json'
```

Sources: [easyocr/easyocr.py:425-438](), [README.md:62-90]()

### Common Parameters

The `readtext` method accepts numerous parameters to customize the OCR process:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `decoder` | str | `'greedy'` | Decoding method (`'greedy'`, `'beamsearch'`, `'wordbeamsearch'`) |
| `beamWidth` | int | `5` | Beam width for beam search decoder |
| `batch_size` | int | `1` | Batch size for processing multiple text regions |
| `allowlist` | str | `None` | Characters to include in recognition |
| `blocklist` | str | `None` | Characters to exclude from recognition |
| `detail` | int | `1` | Level of detail in the output (0 or 1) |
| `paragraph` | bool | `False` | Combine results into paragraphs |
| `min_size` | int | `20` | Minimum text box size in pixels |
| `rotation_info` | list | `None` | Angles to try for rotated text (e.g., `[90, 180, 270]`) |
| `text_threshold` | float | `0.7` | Text confidence threshold |
| `link_threshold` | float | `0.4` | Link confidence threshold |
| `canvas_size` | int | `2560` | Maximum image size |
| `mag_ratio` | float | `1.0` | Image magnification ratio |
| `output_format` | str | `'standard'` | Output format (`'standard'`, `'dict'`, `'json'`, `'free_merge'`) |

Sources: [easyocr/easyocr.py:440-474](), [README.md:82-101]()

## Command Line Interface

EasyOCR can also be used from the command line:

```bash
easyocr -l en -f image.jpg --detail=1 --gpu=True
```

The command line interface supports the same parameters as the Python API:

```bash
easyocr -l en fr -f image.jpg --detail=1 --gpu=True --paragraph=True --min_size=10
```

```mermaid
flowchart LR
    A["Command Line Arguments"] --> B["EasyOCR CLI"]
    B --> C["Parse Arguments"]
    C --> D["Initialize Reader"]
    D --> E["Process Image"]
    E --> F["Print Results"]
```

Sources: [easyocr/cli.py:5-284](), [README.md:103-107]()

## Separate Detection and Recognition

You can also perform the detection and recognition steps separately:

```python
# Detection only
horizontal_list, free_list = reader.detect(image)

# Recognition only
result = reader.recognize(image, horizontal_list, free_list)
```

This separation is useful when you want to:
1. Apply custom filtering to detected boxes before recognition
2. Process detection results in parallel
3. Implement custom post-processing between detection and recognition

```mermaid
flowchart TD
    A["Input Image"] --> B["reader.detect()"]
    B --> C["horizontal_list, free_list"]
    C --> D["Custom Processing\n(Optional)"]
    D --> E["reader.recognize()"]
    E --> F["OCR Results"]
```

Sources: [easyocr/easyocr.py:311-351](), [easyocr/easyocr.py:353-438]()

## Processing Multiple Images

For batch processing multiple images with the same size, you can use `readtext_batched`:

```python
images = [image1, image2, image3]  # All images must have the same dimensions
results = reader.readtext_batched(images)
```

This method is more efficient than calling `readtext` on each image individually, especially when using GPU.

Sources: [easyocr/easyocr.py:538-579]()

## Performance Tips

1. **GPU Acceleration**: Use GPU for faster processing if available. EasyOCR automatically detects CUDA and MPS (Apple Silicon).

2. **Model Quantization**: For CPU usage, enable quantization (on by default) to improve speed.

3. **Batch Processing**: Use the `batch_size` parameter to process multiple text regions at once.

4. **Image Sizing**: Large images are automatically resized. Use `canvas_size` to control the maximum dimension.

5. **Memory Management**: The Reader initialization loads models into memory. Create the Reader once and reuse it for multiple images.

```mermaid
graph TD
    subgraph "Performance Optimization"
        A["Enable GPU\n(gpu=True)"] --> E["Improved Speed"]
        B["Use Quantization\n(quantize=True)"] --> E
        C["Batch Processing\n(batch_size>1)"] --> E
        D["Optimize Image Size\n(canvas_size)"] --> E
    end
```

Sources: [easyocr/easyocr.py:68-82](), [README.md:95-99]()

## Complete Example

Here's a complete example that demonstrates the typical usage of EasyOCR:

```python
import easyocr
import cv2
from matplotlib import pyplot as plt

# Initialize the reader with English
reader = easyocr.Reader(['en'], gpu=True)

# Read image
image = cv2.imread('image.jpg')
image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

# Perform OCR
results = reader.readtext(image)

# Visualize results
for (bbox, text, prob) in results:
    # Get the top-left and bottom-right coordinates
    (top_left, top_right, bottom_right, bottom_left) = bbox
    top_left = tuple(map(int, top_left))
    bottom_right = tuple(map(int, bottom_right))
    
    # Draw the bounding box
    cv2.rectangle(image, top_left, bottom_right, (0, 255, 0), 2)
    
    # Add the text
    cv2.putText(image, text, (top_left[0], top_left[1] - 10),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)

# Display the image
plt.figure(figsize=(10, 10))
plt.imshow(image)
plt.title('EasyOCR Result')
plt.axis('off')
plt.show()

# Print detected text
print("Detected Text:")
for (bbox, text, prob) in results:
    print(f"{text} ({prob:.2f})")
```

Sources: [README.md:54-101](), [easyocr/easyocr.py:440-474]()

---

