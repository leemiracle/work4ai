<!-- source: DeepWiki mcp.deepwiki.com · repo deepfakes/faceswap · page 4 Plugin System · fetched 2026-11-19 -->

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/full/plugins/convert.rst](docs/full/plugins/convert.rst)
- [lib/align/aligned_face.py](lib/align/aligned_face.py)
- [plugins/convert/writer/_base.py](plugins/convert/writer/_base.py)
- [plugins/convert/writer/ffmpeg.py](plugins/convert/writer/ffmpeg.py)
- [plugins/convert/writer/gif.py](plugins/convert/writer/gif.py)
- [plugins/convert/writer/opencv.py](plugins/convert/writer/opencv.py)
- [plugins/convert/writer/patch.py](plugins/convert/writer/patch.py)
- [plugins/convert/writer/pillow.py](plugins/convert/writer/pillow.py)
- [plugins/extract/_base.py](plugins/extract/_base.py)
- [plugins/extract/align/cv2_dnn.py](plugins/extract/align/cv2_dnn.py)
- [plugins/extract/align/fan.py](plugins/extract/align/fan.py)
- [plugins/extract/detect/_base.py](plugins/extract/detect/_base.py)
- [plugins/extract/detect/cv2_dnn.py](plugins/extract/detect/cv2_dnn.py)
- [plugins/extract/detect/mtcnn.py](plugins/extract/detect/mtcnn.py)
- [plugins/extract/detect/s3fd.py](plugins/extract/detect/s3fd.py)
- [plugins/extract/mask/_base.py](plugins/extract/mask/_base.py)
- [plugins/extract/pipeline.py](plugins/extract/pipeline.py)
- [plugins/train/_config.py](plugins/train/_config.py)
- [plugins/train/model/_base/io.py](plugins/train/model/_base/io.py)
- [plugins/train/model/_base/model.py](plugins/train/model/_base/model.py)
- [plugins/train/model/_base/settings.py](plugins/train/model/_base/settings.py)

</details>



The Plugin System is the core architectural pattern that makes Faceswap extensible and modular. It provides a framework for integrating various components like face detection, alignment, masking, training models, and conversion output methods without changing the core application code. This page documents the design and functionality of this system. For information on specific plugins or how to train models, see other wiki pages in sections [3](#3) or [9](#9).

## Overview

Faceswap's plugin system separates the face swapping process into distinct stages, each handled by specialized plugins:

1. **Detection** - Finding faces in source images
2. **Alignment** - Extracting facial landmarks
3. **Masking** - Creating masks for face areas
4. **Model** - Defining neural network architectures for training
5. **Writer** - Outputting converted results in various formats

Each plugin type follows a base class interface that enforces consistency while allowing for different implementation strategies.

```mermaid
graph TD
    subgraph "Plugin System Architecture"
        PluginLoader["PluginLoader"]
        PluginLoader -->|loads| Detector["Detector Plugins"]
        PluginLoader -->|loads| Aligner["Aligner Plugins"]
        PluginLoader -->|loads| Masker["Masker Plugins"]
        PluginLoader -->|loads| Model["Model Plugins"]
        PluginLoader -->|loads| Writer["Writer Plugins"]
        
        Detector -->|implementations| D1["MTCNN"]
        Detector -->|implementations| D2["S3FD"]
        Detector -->|implementations| D3["CV2-DNN"]
        
        Aligner -->|implementations| A1["FAN"]
        Aligner -->|implementations| A2["CV2-DNN"]
        
        Masker -->|implementations| M1["Components"]
        Masker -->|implementations| M2["Extended"]
        Masker -->|implementations| M3["VGG-Clear"]
        
        Model -->|implementations| MO1["Original"]
        Model -->|implementations| MO2["DFL-SAE"]
        
        Writer -->|implementations| W1["FFMPEG"]
        Writer -->|implementations| W2["OpenCV"]
        Writer -->|implementations| W3["Pillow"]
    end
```

Sources: [plugins/plugin_loader.py](), [plugins/extract/pipeline.py:22-37](), [plugins/extract/_base.py:102-120]()

## Plugin Loader

The `PluginLoader` is the central component responsible for dynamically discovering and loading available plugins within the application.

```mermaid
classDiagram
    class PluginLoader {
        +get_detector(plugin_name)
        +get_aligner(plugin_name)
        +get_masker(plugin_name)
        +get_model(plugin_name)
        +get_available_extractors()
        +get_available_models()
    }
```

The PluginLoader allows:
- **Dynamic discovery** of plugins in the appropriate directories
- **Lazy loading** of plugins only when required
- **Plugin validation** against their base class interfaces
- **Access to available plugins** for the GUI and CLI systems

Sources: [plugins/plugin_loader.py](), [plugins/train/_config.py:9-10]()

## Base Plugin Classes

Each plugin type has a base class that defines the interface and common functionality that plugins must implement. These base classes provide a consistent structure while allowing for specialized implementations.

### Extractor Base Class

The `Extractor` class is the parent for detector, aligner, and masker plugins used in the extraction process:

```mermaid
classDiagram
    class Extractor {
        +name: str
        +input_size: int
        +color_format: str
        +vram: int
        +batchsize: int
        +init_model()
        +process_input()
        +predict()
        +process_output()
        +get_batch()
        +finalize()
    }
    
    Extractor <|-- Detector
    Extractor <|-- Aligner
    Extractor <|-- Masker
    
    class Detector {
        +detect_faces()
        +_to_detected_face()
        +_rotate_batch()
    }
    
    class Aligner {
        +align_faces()
        +get_pts_from_predict()
    }
    
    class Masker {
        +create_mask()
        +build_mask()
    }
```

Extractors handle:
- **Model initialization** for their specific tasks
- **Batch processing** of input data
- **Prediction** using their underlying models
- **Output formatting** for the next stage in the pipeline

Sources: [plugins/extract/_base.py:102-224](), [plugins/extract/detect/_base.py:75-129](), [plugins/extract/align/_base.py](), [plugins/extract/mask/_base.py:56-88]()

### Model Base Class

The `ModelBase` class provides the foundation for model plugins used in training:

```mermaid
classDiagram
    class ModelBase {
        +input_shape: tuple
        +trainer: str
        +color_order: str
        +config: dict
        +model: Keras.Model
        +build()
        +build_model()
        +_compile_model()
        +add_history()
    }
    
    class Loss {
        +names: list
        +functions: dict
        +configure()
    }
    
    class Optimizer {
        +optimizer: Keras.Optimizer
    }
    
    class IO {
        +model_exists: bool
        +load()
        +save()
        +history: list
    }
    
    ModelBase *-- Loss
    ModelBase *-- Optimizer
    ModelBase *-- IO
    ModelBase *-- State
    
    class State {
        +iterations: int
        +save()
        +save_metadata()
    }
```

The ModelBase class provides:
- **Model lifecycle management** (building, compiling, saving)
- **Loss function configuration**
- **Optimizer setup**
- **Training state tracking**
- **Configuration management**

Sources: [plugins/train/model/_base/model.py:39-135](), [plugins/train/model/_base/io.py:58-110](), [plugins/train/model/_base/settings.py:62-152]()

### Writer Base Class

The `Output` class is the base for writer plugins used in conversion:

```mermaid
classDiagram
    class Output {
        +config: dict
        +output_folder: str
        +write()
        +output_filename()
        +cache_frame()
        +pre_encode()
    }
    
    Output <|-- FFMPEG
    Output <|-- OpenCV
    Output <|-- Pillow
    Output <|-- GIF
    Output <|-- Patch
```

Writer plugins handle:
- **Output format configuration**
- **Frame caching** to ensure correct order
- **Image conversion and encoding**
- **Output path management**

Sources: [plugins/convert/writer/_base.py:35-155](), [plugins/convert/writer/ffmpeg.py:20-54](), [plugins/convert/writer/opencv.py:11-21]()

## Extract Pipeline

The Extract Pipeline orchestrates the execution of detector, aligner, and masker plugins, managing data flow between them.

```mermaid
graph TD
    subgraph "Extract Pipeline Architecture"
        Input["Input Media"] --> Pipeline["Extractor Pipeline"]
        
        Pipeline -->|Phase 1| Detector["Detector Plugin"]
        Detector -->|Detected Faces| AlignQueue["Alignment Queue"]
        
        AlignQueue --> Aligner["Aligner Plugin"]
        Aligner -->|Landmarks| MaskQueue["Mask Queue"]
        
        MaskQueue --> Masker["Masker Plugin"]
        Masker -->|Masks| Output["Extraction Output"]
        
        VRAM["VRAM Calculator"] --> Parallel["Parallelization Decision"]
        Parallel -->|Determines phases| Pipeline
        
        QueueManager["Queue Manager"] -->|Creates| AlignQueue
        QueueManager -->|Creates| MaskQueue
    end
```

The pipeline provides:
- **Resource management** - Calculating available VRAM and optimizing plugin execution
- **Multi-processing** - Running plugins in parallel when resources allow
- **Queue management** - Facilitating data transfer between plugins
- **Phase management** - Breaking the extraction process into optimized phases

Sources: [plugins/extract/pipeline.py:46-303](), [plugins/extract/pipeline.py:384-646]()

## Plugin Flow

The typical execution flow for plugins illustrates the standardized pattern:

```mermaid
sequenceDiagram
    participant Queue as Input Queue
    participant Plugin as Plugin Instance
    participant NextQueue as Output Queue
    
    Queue->>Plugin: get_batch()
    
    Plugin->>Plugin: process_input(batch)
    Note right of Plugin: Prepares data for model
    
    Plugin->>Plugin: predict(batch.feed)
    Note right of Plugin: Runs model inference
    
    Plugin->>Plugin: process_output(batch)
    Note right of Plugin: Post-processes results
    
    Plugin->>Plugin: finalize(batch)
    Note right of Plugin: Creates output objects
    
    Plugin->>NextQueue: yield output items
```

This standardized flow allows for:
- **Pipeline integration** - Plugins fit seamlessly into the extraction pipeline
- **Batch processing** - Efficient handling of multiple inputs
- **Multithreaded execution** - Each step can run in its own thread
- **GPU utilization** - Prediction can be isolated to maximize GPU usage

Sources: [plugins/extract/_base.py:224-255](), [plugins/extract/_base.py:462-567]()

## Plugin Configuration

Plugins load configuration from the application's configuration system, allowing user customization:

```mermaid
graph TD
    ConfigFile["extract.ini/train.ini/convert.ini"] --> Config["FaceswapConfig"]
    
    Config --> PluginConfig["Plugin-specific Config"]
    PluginConfig --> Plugin["Plugin Instance"]
    
    Config --> GlobalConfig["Global Settings"]
    GlobalConfig --> Plugin
```

Configuration includes:
- **Global settings** that apply to all plugins of a type
- **Plugin-specific settings** for individual implementations
- **Default values** that can be overridden
- **Validation** to ensure settings are within allowed ranges

Sources: [plugins/train/_config.py:102-149](), [plugins/extract/_base.py:34-51](), [plugins/convert/writer/_base.py:16-32]()

## Plugin Implementation Pattern

Creating a new plugin follows a consistent pattern:

1. **Inherit from the appropriate base class**
2. **Implement required methods**:
   - `init_model()` - Initialize the underlying model
   - `process_input()` - Prepare data for the model
   - `predict()` - Run the model on the prepared data
   - `process_output()` - Format the model output
3. **Set required attributes**:
   - `name` - The plugin name
   - `input_size` - The input dimensions for the model
   - `color_format` - Color channel ordering (RGB/BGR)
   - `vram` - Estimated VRAM usage

This consistent structure makes it straightforward to add new implementations for any plugin type.

## Data Flow Between Plugins

The data flow between plugins in the extraction pipeline shows how standardized data objects move through the system:

```mermaid
graph TD
    subgraph "Data Flow"
        Input["ExtractMedia"] --> Detector["Detector"]
        Detector -->|"DetectorBatch<br>(detected_faces)"| Aligner["Aligner"]
        Aligner -->|"AlignerBatch<br>(landmarks)"| Masker["Masker"]
        Masker -->|"MaskerBatch<br>(mask)"| Output["ExtractMedia<br>(with all data)"]
    end
```

Standardized data containers:
- **ExtractMedia** - Primary container for frame data and detected faces
- **ExtractorBatch** - Base batch class for all extractor plugins
- **DetectorBatch/AlignerBatch/MaskerBatch** - Specialized batch classes for each plugin type

Sources: [plugins/extract/_base.py:57-99](), [plugins/extract/detect/_base.py:42-64](), [plugins/extract/mask/_base.py:40-54]()

## Adding New Plugins

Developers can extend Faceswap by creating new plugins:

1. **Create a new Python file** in the appropriate plugin directory:
   - `plugins/extract/detect/` for detectors
   - `plugins/extract/align/` for aligners
   - `plugins/extract/mask/` for maskers
   - `plugins/train/model/` for models
   - `plugins/convert/writer/` for writers

2. **Implement the required class** inheriting from the base class

3. **Override required methods and attributes**

The plugin will be automatically discovered by the PluginLoader and made available within the application.

## Summary

The Plugin System is a foundational component of Faceswap's architecture, providing:

- **Modularity** - Components can be swapped without changing core code
- **Extensibility** - New implementations can be added easily
- **Standardization** - Consistent interfaces create predictable behavior
- **Resource optimization** - Intelligent management of computational resources
- **Configuration** - User-customizable settings for each component

This architecture enables Faceswap to evolve with new techniques while maintaining backward compatibility and a consistent user experience.

Sources: [plugins/plugin_loader.py](), [plugins/extract/pipeline.py](), [plugins/extract/_base.py](), [plugins/train/model/_base/model.py]()

---

