<!-- source: DeepWiki mcp.deepwiki.com · repo JaidedAI/EasyOCR · page 8 Advanced Usage · fetched 2026-11-19 -->

# Advanced Usage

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



This document covers advanced features and customization options available in EasyOCR, intended for users who need fine-grained control over the detection and recognition processes, custom models, or performance optimization.

For basic usage information, see [Basic Usage](#3). For information about training custom models, see [Custom Models](#8.1) and [Training](#8.2). For detailed performance optimization techniques, see [Performance Optimization](#8.3).

## Advanced Reader Configuration

When initializing the EasyOCR Reader, you can customize numerous aspects of its behavior through parameters. This section details the advanced initialization options that control model selection, hardware utilization, and module configuration.

### Reader Initialization Parameters

```mermaid
graph TD
    subgraph "Reader Initialization"
        Reader["Reader Class"] --> InitParams["Init Parameters"]
        
        InitParams --> ModelPaths["model_storage_directory<br/>user_network_directory"]
        InitParams --> DetChoice["detect_network<br/>(craft, dbnet18)"]
        InitParams --> RecogChoice["recog_network<br/>(standard, generation1, generation2, custom)"]
        InitParams --> DeviceChoice["gpu<br/>(True, False, cuda, mps)"]
        InitParams --> OptimChoice["quantize<br/>download_enabled<br/>cudnn_benchmark"]
    end

    subgraph "Detection Module"
        Reader --> |"Initializes"| Detector["Detector"]
        DetChoice --> |"Selects"| DetImpl["Detection Implementation"]
        DetImpl --> |"CRAFT"| CRAFTDetect["CRAFT Detector"]
        DetImpl --> |"DBNet"| DBNetDetect["DBNet Detector"]
    end
    
    subgraph "Recognition Module"
        Reader --> |"Initializes"| Recognizer["Recognizer"]
        RecogChoice --> |"Selects"| RecogImpl["Recognition Implementation"]
        RecogImpl --> |"Standard"| StandardRecog["Auto-selected Model"]
        RecogImpl --> |"Generation1"| Gen1Recog["Generation 1 Models"]
        RecogImpl --> |"Generation2"| Gen2Recog["Generation 2 Models"]
        RecogImpl --> |"Custom"| CustomRecog["User-defined Models"]
    end
```

Sources: [easyocr/easyocr.py:30-36]()

The EasyOCR Reader class accepts the following advanced initialization parameters:

| Parameter | Description | Default | Example Values |
|-----------|-------------|---------|---------------|
| `lang_list` | List of language codes | Required | `['en', 'ja']` |
| `gpu` | Enable GPU support | `True` | `True`, `False`, `'cuda'`, `'mps'` |
| `model_storage_directory` | Path to model storage | Default path | `/path/to/models` |
| `user_network_directory` | Path to custom networks | Default path | `/path/to/networks` |
| `detect_network` | Detection network to use | `'craft'` | `'craft'`, `'dbnet18'` |
| `recog_network` | Recognition network to use | `'standard'` | `'standard'`, `'generation1'`, `'generation2'`, custom name |
| `download_enabled` | Allow downloading models | `True` | `True`, `False` |
| `detector` | Initialize detector module | `True` | `True`, `False` |
| `recognizer` | Initialize recognizer module | `True` | `True`, `False` |
| `verbose` | Show detailed output | `True` | `True`, `False` |
| `quantize` | Use quantized models for CPU | `True` | `True`, `False` |
| `cudnn_benchmark` | Enable cudnn benchmark | `False` | `True`, `False` |

Sources: [easyocr/easyocr.py:32-36]()

### Model Directories and Custom Networks

By default, EasyOCR stores models in `~/.EasyOCR/model`. You can customize this location by setting the `model_storage_directory` parameter. Similarly, custom network definitions are stored in `~/.EasyOCR/user_network` by default, which can be changed with the `user_network_directory` parameter.

```python
reader = easyocr.Reader(
    ['en'], 
    model_storage_directory='/custom/path/to/models',
    user_network_directory='/custom/path/to/networks'
)
```

When using custom model directories, ensure that the models follow the expected naming conventions and are compatible with EasyOCR's architecture.

Sources: [easyocr/easyocr.py:57-66]()

### Detection Network Selection

EasyOCR offers two text detection algorithms:

1. **CRAFT** (Character Region Awareness For Text detection) - Default
2. **DBNet** (Differentiable Binarization Network) - Faster alternative

You can select the detection network when initializing the Reader:

```python
# Use DBNet for detection
reader = easyocr.Reader(['en'], detect_network='dbnet18')
```

You can also change the detection network after initialization:

```python
# Initialize with default CRAFT
reader = easyocr.Reader(['en'])

# Switch to DBNet later
reader.setDetector('dbnet18')
```

Sources: [easyocr/easyocr.py:235-280](), [easyocr/detection.py:74-92]()

### Recognition Network Selection

EasyOCR provides several options for text recognition models:

1. **Standard** (default): Automatically selects the appropriate model based on languages.
2. **Generation 1**: First-generation models, larger size but with good accuracy.
3. **Generation 2**: Newer, smaller, and faster models with similar accuracy.
4. **Custom models**: User-created recognition models.

You can specify which recognition model to use during initialization:

```python
# Use Generation 2 English model
reader = easyocr.Reader(['en'], recog_network='english_g2')

# Use Generation 1 Latin model for multiple languages
reader = easyocr.Reader(['en', 'fr', 'de', 'es'], recog_network='latin_g1')

# Use a custom model
reader = easyocr.Reader(['en'], recog_network='my_custom_model')
```

Sources: [easyocr/easyocr.py:94-207]()

### Hardware Acceleration

EasyOCR defaults to using GPU if available, but you can control hardware usage through the `gpu` parameter:

```python
# Force CPU usage
reader = easyocr.Reader(['en'], gpu=False)

# Explicitly specify CUDA
reader = easyocr.Reader(['en'], gpu='cuda')

# Use Apple Silicon (Metal Performance Shaders)
reader = easyocr.Reader(['en'], gpu='mps')
```

For CPU mode, enabling quantization (default) can significantly improve performance.

Sources: [easyocr/easyocr.py:68-82]()

## Advanced Text Detection

The text detection phase identifies regions in an image that contain text. EasyOCR provides fine-grained control over this process through numerous parameters.

### Detection Pipeline and Parameters

```mermaid
flowchart TD
    subgraph "Detection Pipeline"
        ReadText["readtext()"] --> Detect["detect()"]
        Detect --> |"Calls"| GetTextBox["get_textbox()"]
        GetTextBox --> TestNet["test_net()<br/>Generates probability maps"]
        TestNet --> Boxes["Text Bounding Boxes"]
        
        Detect --> |"Calls"| GroupTextBox["group_text_box()<br/>Groups boxes by orientation & position"]
        
        GroupTextBox --> Horizontal["Horizontal Text Boxes"]
        GroupTextBox --> Free["Free (Angled) Text Boxes"]
    end
    
    subgraph "Detection Parameters"
        DetParams["Detection Parameters"] --> TextThreshold["text_threshold<br/>(text confidence)"]
        DetParams --> LinkThreshold["link_threshold<br/>(text linkage)"]
        DetParams --> LowText["low_text<br/>(text score lower bound)"]
        DetParams --> CanvasSize["canvas_size<br/>(maximum image size)"]
        DetParams --> MagRatio["mag_ratio<br/>(image magnification)"]
        DetParams --> MinSize["min_size<br/>(minimum text box size)"]
        DetParams --> SlopeThreshold["slope_ths<br/>(horizontal text threshold)"]
        DetParams --> HeightThreshold["height_ths<br/>(text height variation)"]
        DetParams --> WidthThreshold["width_ths<br/>(text width variation)"]
        DetParams --> AddMargin["add_margin<br/>(box expansion ratio)"]
    end
    
    Detect --> DetParams
```

Sources: [easyocr/easyocr.py:311-351](), [easyocr/detection.py:92-110](), [easyocr/utils.py:450-555]()

### Detection Parameters Explained

Detection parameters control how text regions are identified and grouped:

| Parameter | Description | Default | Range | Effect |
|-----------|-------------|---------|-------|--------|
| `text_threshold` | Text confidence threshold | 0.7 | 0.0 - 1.0 | Higher = fewer false positives, may miss low-contrast text |
| `link_threshold` | Text linkage confidence threshold | 0.4 | 0.0 - 1.0 | Higher = separate letters, lower = merge characters |
| `low_text` | Minimum text score to consider | 0.4 | 0.0 - 1.0 | Lower = catch more text, higher = stricter filtering |
| `canvas_size` | Maximum processed image size | 2560 | 1000+ | Larger = better for small text, slower processing |
| `mag_ratio` | Image magnification ratio | 1.0 | 1.0 - 3.0 | Higher = better for small text, slower processing |
| `min_size` | Minimum text box size in pixels | 20 | 10+ | Lower = detect smaller text, more false positives |
| `slope_ths` | Maximum slope for horizontal text | 0.1 | 0.0 - 1.0 | Higher = more tolerant to slanted text in horizontal groups |
| `ycenter_ths` | Y-center alignment threshold | 0.5 | 0.0 - 1.0 | Lower = stricter line alignment |
| `height_ths` | Height variation threshold | 0.5 | 0.0 - 1.0 | Lower = stricter text size uniformity in a line |
| `width_ths` | Width tolerance for merging | 0.5 | 0.0 - 3.0 | Higher = more aggressive merging of adjacent boxes |
| `add_margin` | Margin around text boxes | 0.1 | 0.0 - 0.5 | Higher = larger boxes, useful for complex scripts |

You can adjust these parameters through the `readtext()` method:

```python
results = reader.readtext(
    'image.jpg',
    text_threshold=0.8,    # Higher confidence threshold
    low_text=0.3,          # More tolerant to low contrast
    min_size=10,           # Detect smaller text
    slope_ths=0.2,         # More tolerant to slanted text
    add_margin=0.15,       # Add larger margins
)
```

Sources: [easyocr/easyocr.py:440-474]()

### Comparing CRAFT and DBNet Detectors

| Feature | CRAFT | DBNet18 |
|---------|-------|---------|
| Architecture | Character-level detection | Segmentation-based detection |
| Advantages | More accurate for small/dense text | Faster processing speed |
| Best for | Complex layouts, mixed languages | Speed-critical applications |
| GPU Requirement | Optional | Recommended for best performance |
| Model Size | ~45MB | ~7MB |

Sources: [easyocr/easyocr.py:235-280](), [easyocr/detection.py]()

## Advanced Text Recognition

After detecting text regions, EasyOCR extracts and recognizes the text content. This phase offers several advanced customization options.

### Recognition Pipeline and Parameters

```mermaid
flowchart TD
    subgraph "Recognition Pipeline"
        ReadText["readtext()"] --> Recognize["recognize()"]
        Recognize --> GetImageList["get_image_list()<br/>Extract text regions"]
        Recognize --> GetText["get_text()<br/>Recognize text content"]
        
        GetText --> Decoder["Decoder Algorithms"]
        Decoder --> Greedy["greedy<br/>(fastest)"]
        Decoder --> BeamSearch["beamsearch<br/>(more accurate)"]
        Decoder --> WordBeamSearch["wordbeamsearch<br/>(with dictionary)"]
        
        Recognize --> ConditionalProcessing["Conditional Processing"]
        ConditionalProcessing --> Contrast["contrast_ths + adjust_contrast<br/>(handle low contrast)"]
        ConditionalProcessing --> Rotation["rotation_info<br/>(handle rotated text)"]
        
        Recognize --> PostProcessing["Post Processing"]
        PostProcessing --> CharacterFiltering["allowlist/blocklist<br/>(filter characters)"]
        PostProcessing --> ParagraphFormation["paragraph=True<br/>(group text lines)"]
        PostProcessing --> OutputFormat["output_format<br/>(control result format)"]
    end
```

Sources: [easyocr/easyocr.py:353-438](), [easyocr/utils.py:580-623](), [easyocr/utils.py:643-709]()

### Decoder Algorithms

EasyOCR offers three decoding algorithms for converting model predictions into text:

| Decoder | Description | Performance | Use Case |
|---------|-------------|-------------|----------|
| `greedy` | Takes highest probability character at each position | Fastest | Clear text, standard fonts |
| `beamsearch` | Evaluates multiple character sequences | Balanced | Slightly unclear text |
| `wordbeamsearch` | Incorporates dictionary lookup | Most accurate but slowest | Unclear text where context helps |

```python
# Use beam search with width of 10
results = reader.readtext('image.jpg', decoder='beamsearch', beamWidth=10)

# Use word beam search for difficult texts
results = reader.readtext('challenging.jpg', decoder='wordbeamsearch')
```

Note: Chinese, Traditional Chinese and Arabic script languages can only use the 'greedy' decoder algorithm.

Sources: [easyocr/easyocr.py:353-438](), [easyocr/utils.py:60-270]()

### Character Filtering

You can restrict recognition to specific characters using `allowlist` or exclude characters using `blocklist`:

```python
# Only recognize digits
results = reader.readtext('numbers.jpg', allowlist='0123456789')

# Exclude certain problematic characters
results = reader.readtext('text.jpg', blocklist='@#$%&*')
```

Sources: [easyocr/easyocr.py:363-368]()

### Handling Text Rotation

For text that might be oriented in different directions, you can use the `rotation_info` parameter:

```python
# Try all possible orientations (0°, 90°, 180°, 270°)
results = reader.readtext('rotated.jpg', rotation_info=[90, 180, 270])
```

EasyOCR will rotate each text box according to the specified angles and select the orientation with the highest confidence.

Sources: [easyocr/easyocr.py:400-412]()

### Low Contrast Text Enhancement

For low contrast text, EasyOCR can automatically adjust contrast:

```python
results = reader.readtext(
    'low_contrast.jpg',
    contrast_ths=0.05,      # More aggressive detection of low contrast
    adjust_contrast=0.7     # Higher contrast adjustment
)
```

Sources: [easyocr/easyocr.py:369-438]()

### Paragraph Formation

To group detected text into paragraphs based on spatial proximity:

```python
results = reader.readtext(
    'document.jpg',
    paragraph=True,
    y_ths=0.3,    # Vertical threshold for paragraph grouping
    x_ths=0.8     # Horizontal threshold for paragraph grouping
)
```

Sources: [easyocr/easyocr.py:422-423](), [easyocr/utils.py:643-709]()

### Output Format Options

EasyOCR supports multiple output formats:

| Format | Description | Example |
|--------|-------------|---------|
| `standard` (default) | List of tuples with coordinates, text, and confidence | `[([[x1,y1],[x2,y2],[x3,y3],[x4,y4]], 'text', 0.95)]` |
| `dict` | List of dictionaries | `[{'boxes': [...], 'text': 'text', 'confident': 0.95}]` |
| `json` | JSON-serialized output | `["{\"boxes\":[[...]], \"text\":\"text\", \"confident\":0.95}"]` |
| `free_merge` | Merged results with free-form (angled) text boxes | Custom format for merging horizontal and free text |

```python
# Get dictionary output
results = reader.readtext('image.jpg', output_format='dict')

# Get JSON output
results = reader.readtext('image.jpg', output_format='json')
```

Sources: [easyocr/easyocr.py:427-438]()

## Batch Processing

For processing multiple images efficiently, EasyOCR provides the `readtext_batched()` method:

```python
# Process a list of images with the same size
results = reader.readtext_batched([image1, image2, image3])

# Process images with resizing to a common size
results = reader.readtext_batched([image1, image2, image3], n_width=1000, n_height=800)
```

This method is especially efficient when using GPU acceleration, as it can process multiple images in parallel.

Sources: [easyocr/easyocr.py:538-578]()

## Performance Optimization Tips

Here are key strategies for optimizing EasyOCR performance:

```mermaid
flowchart TD
    subgraph "Performance Optimization"
        Optimization["Optimization Strategies"] --> Hardware["Hardware Acceleration"]
        Optimization --> Models["Model Selection"]
        Optimization --> Processing["Processing Strategies"]
        Optimization --> Parameters["Parameter Tuning"]
        
        Hardware --> GPU["Use GPU<br/>(CUDA or MPS)"]
        Hardware --> Quantization["Enable quantization<br/>for CPU"]
        
        Models --> Detector["Use DBNet detector<br/>for speed"]
        Models --> Recognition["Use Generation 2<br/>recognition models"]
        
        Processing --> BatchProcess["Batch processing<br/>for multiple images"]
        Processing --> ImageSize["Resize large images<br/>(canvas_size parameter)"]
        
        Parameters --> MinimalDetection["Higher thresholds<br/>to detect less text"]
        Parameters --> SimpleDecoder["Use greedy decoder<br/>instead of beam search"]
    end
```

Sources: [easyocr/easyocr.py:68-82](), [easyocr/easyocr.py:538-578]()

### Hardware Acceleration

- **GPU Usage**: Enable GPU for significantly faster processing. EasyOCR supports both CUDA (NVIDIA) and MPS (Apple Silicon).
- **CPU Quantization**: For CPU-only environments, keep quantization enabled (default) for better performance.

### Model Selection

- **Detection Model**: DBNet is generally faster than CRAFT, especially on GPU.
- **Recognition Model**: Generation 2 models are smaller and faster than Generation 1 models with similar accuracy.

### Processing Strategies

- **Batch Processing**: Use `readtext_batched()` for multiple images instead of processing them individually.
- **Image Resizing**: Large images can be downscaled using the `canvas_size` parameter.
- **Selective Processing**: Only initialize components you need with `detector=True/False` and `recognizer=True/False` parameters.

### Parameter Tuning

- **Detection Thresholds**: Higher thresholds (`text_threshold`, `link_threshold`) result in fewer detected regions to process.
- **Decoder Selection**: The `greedy` decoder is fastest, while `beamsearch` and `wordbeamsearch` are progressively slower but more accurate.
- **Minimal Text Size**: Set appropriate `min_size` to filter out small text regions you don't need to process.

## Command Line Interface

EasyOCR provides a command-line interface for advanced usage:

```bash
easyocr -l en -f image.jpg --text_threshold 0.8 --decoder beamsearch --beamWidth 10 --output_format json
```

All the advanced parameters available in the Python API are also accessible via the command line.

Sources: [easyocr/cli.py:5-282]()

## Summary

This page covered the advanced features and customization options available in EasyOCR. By leveraging these options, you can fine-tune the OCR process to achieve optimal results for your specific use case, whether you need higher accuracy, faster processing, or specialized text detection and recognition capabilities.

For more detailed information about creating and using custom models, see [Custom Models](#8.1), and for comprehensive performance optimization techniques, see [Performance Optimization](#8.3).

---

