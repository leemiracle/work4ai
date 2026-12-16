<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/inksight · page 6 Core Utilities · fetched 2026-11-24 -->

# Core Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils/__init__.py](utils/__init__.py)
- [utils/ink.py](utils/ink.py)
- [utils/io.py](utils/io.py)
- [utils/visualize.py](utils/visualize.py)

</details>



The Core Utilities module is the foundation of the InkSight system, providing essential data structures and helper functions that support the conversion of offline handwriting to digital ink. This page gives an overview of the utilities package and its components. For detailed information about specific components, see the child pages: [Ink Data Structure](#6.1), [I/O Utilities](#6.2), and [Visualization Tools](#6.3).

## Module Structure

The utilities module is organized into three main components, each handling a specific aspect of the InkSight workflow:

```mermaid
graph TD
    subgraph "utils Package"
        Utils["utils/__init__.py"]
        Ink["utils/ink.py"]
        IO["utils/io.py"]
        Visualize["utils/visualize.py"]
    end

    Utils -->|"exports"| InkClasses["Stroke, Ink classes"]
    Utils -->|"exports"| IOFunctions["inkml_to_ink, parse_inkml_annotations, load_and_pad_img_dir"]
    Utils -->|"exports"| VisualizeFunctions["plot_ink, plot_ink_to_gif"]

    Ink -->|"defines"| InkClasses
    IO -->|"defines"| IOFunctions
    Visualize -->|"defines"| VisualizeFunctions

    InkClasses -->|"used by"| IOFunctions
    InkClasses -->|"used by"| VisualizeFunctions
```

Sources: [utils/__init__.py:1-13]()

## Key Components

### Data Structures

The module provides two primary data structures to represent handwritten content:

- `Stroke`: Represents a single continuous stroke with x,y coordinates
- `Ink`: Container class that holds multiple strokes comprising handwritten content

```mermaid
classDiagram
    class Stroke {
        +x: List[float]
        +y: List[float]
        +__init__(list_of_coordinates)
        +__len__()
        +__getitem__(index)
    }
    
    class Ink {
        +strokes: List[Stroke]
        +__init__(list_of_strokes)
        +__len__()
        +__getitem__(index)
    }
    
    Ink "1" o-- "*" Stroke : contains
```

Sources: [utils/ink.py:1-42]()

### I/O Functions

The I/O utilities handle the loading, parsing, and conversion of various file formats:

- `inkml_to_ink`: Converts InkML files to the `Ink` data structure
- `parse_inkml_annotations`: Extracts annotation metadata from InkML files
- `load_and_pad_img_dir`: Loads and pads images to a consistent size while maintaining aspect ratio

Sources: [utils/io.py:1-72]()

### Visualization Tools

The visualization utilities enable both static and animated rendering of ink data:

- `plot_ink`: Creates a static visualization of ink strokes with rainbow coloring
- `plot_ink_to_gif`: Generates an animated GIF showing the stroke sequence over time

Sources: [utils/visualize.py:1-108]()

## Utility Workflow and Data Flow

The following diagram illustrates how the various utilities work together in a typical InkSight workflow:

```mermaid
flowchart LR
    subgraph "Input"
        InkML["InkML File"]
        Image["Handwritten Image"]
    end

    subgraph "Processing"
        inkml_to_ink["inkml_to_ink()"]
        parse_inkml_annotations["parse_inkml_annotations()"]
        load_and_pad_img_dir["load_and_pad_img_dir()"]
    end

    subgraph "Data Structures"
        Stroke["Stroke Class"]
        Ink["Ink Class"]
    end

    subgraph "Visualization"
        plot_ink["plot_ink()"]
        plot_ink_to_gif["plot_ink_to_gif()"]
    end

    subgraph "Output"
        Static["Static Visualization"]
        Animated["Animated GIF"]
    end

    InkML --> inkml_to_ink
    InkML --> parse_inkml_annotations
    Image --> load_and_pad_img_dir

    inkml_to_ink --> Ink
    Ink --> plot_ink
    Ink --> plot_ink_to_gif
    load_and_pad_img_dir --> plot_ink
    load_and_pad_img_dir --> plot_ink_to_gif

    plot_ink --> Static
    plot_ink_to_gif --> Animated
```

Sources: [utils/__init__.py:1-13](), [utils/ink.py:1-42](), [utils/io.py:1-72](), [utils/visualize.py:1-108]()

## Integration with the InkSight System

The Core Utilities serve as the foundation for manipulating and visualizing digital ink in the InkSight system. Here's how they integrate with the broader system architecture:

```mermaid
flowchart TD
    subgraph "InkSight System"
        TextDetection["Text Detection"]
        InkSightModel["InkSight Model"]
        DigitalInk["Digital Ink"]
    end

    subgraph "utils.io"
        load_and_pad_img_dir["load_and_pad_img_dir()"]
        inkml_to_ink["inkml_to_ink()"]
        parse_annotations["parse_inkml_annotations()"]
    end

    subgraph "utils.ink"
        Stroke["Stroke Class"]
        Ink["Ink Class"]
    end

    subgraph "utils.visualize"
        plot_ink["plot_ink()"]
        plot_ink_to_gif["plot_ink_to_gif()"]
    end

    TextDetection --> InkSightModel
    InkSightModel --> DigitalInk

    load_and_pad_img_dir -.->|"Preprocesses"| TextDetection
    DigitalInk -.->|"Represented by"| Ink
    Ink -.->|"Contains"| Stroke
    Ink -->|"Visualized by"| plot_ink
    Ink -->|"Animated by"| plot_ink_to_gif
    inkml_to_ink -.->|"Loads"| DigitalInk
    parse_annotations -.->|"Extracts metadata"| DigitalInk
```

Sources: [utils/__init__.py:1-13](), [utils/ink.py:1-42](), [utils/io.py:1-72](), [utils/visualize.py:1-108]()

## Usage Example

Here's a simplified example of how these utilities work together in practice:

```python
from utils import inkml_to_ink, load_and_pad_img_dir, plot_ink, plot_ink_to_gif

# Load ink data from InkML file
ink = inkml_to_ink('path/to/file.inkml')

# Load and preprocess the corresponding image
image = load_and_pad_img_dir('path/to/image.jpg')

# Create static visualization
import matplotlib.pyplot as plt
fig, ax = plt.subplots(figsize=(4, 4))
plot_ink(ink, ax, input_image=image)
plt.savefig('static_visualization.png')

# Create animated visualization
plot_ink_to_gif(ink, 'animation.gif', input_image=image)
```

## Core Utility Functions and Parameters

The following table summarizes the key functions provided by the utilities module:

| Function | Purpose | Key Parameters |
|----------|---------|----------------|
| `inkml_to_ink(inkml_file)` | Convert InkML file to Ink object | `inkml_file`: Path to InkML file |
| `parse_inkml_annotations(inkml_file)` | Extract annotations from InkML file | `inkml_file`: Path to InkML file |
| `load_and_pad_img_dir(file_dir, im_size)` | Load and pad image to square format | `file_dir`: Path to image, `im_size`: Target size (default: 224) |
| `plot_ink(ink, ax, lw, input_image, with_path, path_color, N)` | Render ink strokes | `ink`: Ink object, `ax`: Matplotlib axis, `input_image`: Optional background |
| `plot_ink_to_gif(ink, output_filename, lw, input_image, path_color, fps, N)` | Create animated GIF of strokes | `ink`: Ink object, `output_filename`: Output path, `fps`: Frames per second |

Sources: [utils/__init__.py:1-13](), [utils/io.py:1-72](), [utils/visualize.py:1-108]()

## Summary

The Core Utilities module provides the essential building blocks for the InkSight system:

1. **Data Structures** (`utils.ink`): Classes for representing digital ink
2. **I/O Functions** (`utils.io`): Tools for loading and converting between formats
3. **Visualization Tools** (`utils.visualize`): Functions for static and animated visualization

These utilities work together to support the various components of the InkSight system, from data loading to visualization, forming the foundation upon which the higher-level functionality is built.

For more detailed information about each component, refer to the dedicated pages on [Ink Data Structure](#6.1), [I/O Utilities](#6.2), and [Visualization Tools](#6.3).

---

