# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [package-lock.json](package-lock.json)
- [package.js](package.js)
- [package.json](package.json)

</details>



This document provides a high-level architectural overview of Netron, a universal visualizer for neural network, deep learning, and machine learning models. Netron enables interactive exploration of model graphs across 20+ different ML frameworks through multiple deployment interfaces including desktop applications, web browsers, and programmatic APIs.

The scope of this overview covers the main system architecture, core components, and deployment patterns. For detailed information about specific model format support, see [Framework Support and Metadata System](#4). For build system implementation details, see [Build and Deployment System](#6).

## System Architecture

Netron follows a multi-interface architecture that provides the same core visualization capabilities across desktop, web, and programmatic environments. The system is built around a central model processing pipeline that handles format detection, parsing, and graph rendering.

### High-Level Component Architecture

```mermaid
graph TB
    subgraph "User Interfaces"
        ELECTRON["Electron Desktop App<br/>source/app.js"]
        WEB["Web Browser Interface<br/>source/view.js"]
        PYTHON["Python API<br/>source/server.py"]
    end

    subgraph "Core Processing Engine"
        VIEW["view.View<br/>Main Controller"]
        MFS["ModelFactoryService<br/>Format Dispatcher"]
        WORKER["worker.js<br/>Background Processing"]
    end

    subgraph "Model Format Support"
        PYTORCH["pytorch.js<br/>PyTorch Models"]
        ONNX["onnx.js<br/>ONNX Models"]
        TF["tf.js<br/>TensorFlow Models"]
        KERAS["keras.js<br/>Keras Models"]
        OTHER["20+ Other Formats<br/>Various Factories"]
    end

    subgraph "Visualization System"
        GRAPHER["grapher.js<br/>Graph Layout"]
        SIDEBAR["view-sidebar.js<br/>Property Display"]
        RENDERING["SVG Rendering<br/>Interactive Display"]
    end

    subgraph "Build & Distribution"
        PACKAGE["package.js<br/>Build Orchestration"]
        CI["GitHub Actions<br/>CI/CD Pipeline"]
        DIST["Multi-Platform<br/>Distribution"]
    end

    ELECTRON --> VIEW
    WEB --> VIEW
    PYTHON --> VIEW

    VIEW --> MFS
    VIEW --> GRAPHER
    VIEW --> SIDEBAR
    VIEW --> WORKER

    MFS --> PYTORCH
    MFS --> ONNX
    MFS --> TF
    MFS --> KERAS
    MFS --> OTHER

    VIEW --> RENDERING
    GRAPHER --> RENDERING
    SIDEBAR --> RENDERING

    PACKAGE --> CI
    CI --> DIST
    DIST --> ELECTRON
    DIST --> WEB
    DIST --> PYTHON
```

**Sources:** [package.json:15](), [README.md:6-10](), [package.js:247-311]()

### Model Processing Pipeline

The core model processing follows a consistent pattern across all supported formats, utilizing a factory pattern for format-specific parsing while maintaining a unified internal representation.

```mermaid
sequenceDiagram
    participant User
    participant View as "view.View"
    participant MFS as "ModelFactoryService"
    participant Factory as "ModelFactory<br/>(format-specific)"
    participant Worker as "worker.js"

    User->>View: "Load Model File"
    View->>MFS: "open(context)"
    
    loop "Format Detection"
        MFS->>Factory: "match(context)"
        Factory-->>MFS: "confidence score"
    end
    
    MFS->>Factory: "open(context) [best match]"
    
    alt "Complex Model Processing"
        Factory->>Worker: "Background parsing"
        Worker-->>Factory: "Parsed model data"
    end
    
    Factory->>Factory: "Construct Model object"
    Factory-->>MFS: "Parsed Model"
    MFS-->>View: "Model ready"
    
    View->>View: "Render interactive graph"
    View->>User: "Display visualization"
```

**Sources:** [package.js:94-101](), [README.md:28-36]()

## Core Components

### Application Entry Points

Netron provides three primary interfaces to the same underlying visualization engine:

| Interface | Entry Point | Description |
|-----------|-------------|-------------|
| Desktop | `source/app.js` | Electron-based desktop application |
| Web | `source/view.js` | Browser-based interface |
| Python | `source/server.py` | HTTP server and Python API |

The desktop application is the primary interface, providing full functionality including file system access and native OS integration. The web interface offers the same visualization capabilities through a browser, while the Python interface enables programmatic access and integration into data science workflows.

**Sources:** [package.json:15](), [README.md:22-24]()

### Model Format Architecture

Netron supports over 20 different ML model formats through a unified factory pattern. Each format implements a consistent interface while handling format-specific parsing logic:

```mermaid
graph LR
    subgraph "Primary Formats"
        PYTORCH_FACTORY["pytorch.js<br/>TorchScript, torch.export"]
        ONNX_FACTORY["onnx.js<br/>ONNX ModelProto"]
        TF_FACTORY["tf.js<br/>SavedModel, GraphDef"]
        KERAS_FACTORY["keras.js<br/>HDF5, JSON"]
    end

    subgraph "Mobile/Embedded"
        TFLITE_FACTORY["tflite.js<br/>FlatBuffers"]
        COREML_FACTORY["coreml.js<br/>Apple Protobuf"]
        NCNN_FACTORY["ncnn.js<br/>Param/Bin Files"]
    end

    subgraph "Hardware Vendor"
        OPENVINO_FACTORY["openvino.js<br/>Intel IR"]
        ARMNN_FACTORY["armnn.js<br/>FlatBuffers"]
    end

    subgraph "Common Interface"
        MODEL_FACTORY["ModelFactory<br/>Base Class"]
        MATCH["match(context)"]
        OPEN["open(context)"]
    end

    PYTORCH_FACTORY --> MODEL_FACTORY
    ONNX_FACTORY --> MODEL_FACTORY
    TF_FACTORY --> MODEL_FACTORY
    KERAS_FACTORY --> MODEL_FACTORY
    TFLITE_FACTORY --> MODEL_FACTORY
    COREML_FACTORY --> MODEL_FACTORY
    NCNN_FACTORY --> MODEL_FACTORY
    OPENVINO_FACTORY --> MODEL_FACTORY
    ARMNN_FACTORY --> MODEL_FACTORY

    MODEL_FACTORY --> MATCH
    MODEL_FACTORY --> OPEN
```

**Sources:** [README.md:8-10]()

### Build and Distribution System

The build system is orchestrated through `package.js`, which provides a comprehensive set of build targets and deployment options:

```mermaid
graph TD
    subgraph "Build Targets"
        WEB_BUILD["build('web')<br/>Static Files"]
        ELECTRON_BUILD["build('electron')<br/>Desktop Apps"]
        PYTHON_BUILD["build('python')<br/>PyPI Package"]
    end

    subgraph "Distribution Channels"
        GH_PAGES["GitHub Pages<br/>netron.app"]
        ELECTRON_DIST["Electron Releases<br/>macOS, Windows, Linux"]
        PYPI["PyPI<br/>pip install netron"]
        BREW["Homebrew<br/>brew install --cask netron"]
        WINGET["Windows Package Manager<br/>winget install netron"]
        SNAP["Snap Store<br/>snap install netron"]
    end

    subgraph "Build Orchestration"
        PACKAGE_JS["package.js<br/>Main Build Script"]
        PACKAGE_JSON["package.json<br/>Scripts & Dependencies"]
        CI_CD["GitHub Actions<br/>Automated Publishing"]
    end

    PACKAGE_JS --> WEB_BUILD
    PACKAGE_JS --> ELECTRON_BUILD
    PACKAGE_JS --> PYTHON_BUILD

    WEB_BUILD --> GH_PAGES
    ELECTRON_BUILD --> ELECTRON_DIST
    PYTHON_BUILD --> PYPI

    CI_CD --> BREW
    CI_CD --> WINGET
    CI_CD --> SNAP

    PACKAGE_JSON --> PACKAGE_JS
    PACKAGE_JSON --> CI_CD
```

**Sources:** [package.js:247-311](), [package.js:314-504]()

## Installation and Deployment Options

Netron supports multiple installation methods to accommodate different user workflows and environments:

### Desktop Applications
- **macOS**: DMG installer or Homebrew (`brew install --cask netron`)
- **Windows**: EXE installer or Windows Package Manager (`winget install netron`)
- **Linux**: AppImage or Snap (`snap install netron`)

### Web Interface
- **Browser**: Direct access at `netron.app` with no installation required
- **Local hosting**: Python package can serve web interface locally

### Programmatic Access
- **Python Package**: `pip install netron` for integration into data science workflows
- **API**: HTTP server mode for programmatic model analysis

**Sources:** [README.md:14-24](), [package.js:314-504]()

## Development Architecture

The development environment uses a Node.js-based toolchain with comprehensive automation for building, testing, and publishing across multiple platforms. Key development components include:

- **Dependency Management**: NPM with exact version pinning
- **Code Quality**: ESLint for JavaScript, Ruff for Python
- **Testing**: Playwright for UI testing, custom model validation
- **Documentation**: Automated schema generation and metadata updates

The build system in `package.js` provides unified commands for all development tasks, from local development (`start`) to full release publishing (`publish`).

**Sources:** [package.js:507-513](), [package.js:515-544](), [package.json:16-31]()

---

# Page: Key Features and Supported Formats

# Key Features and Supported Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [source/circle.js](source/circle.js)
- [source/coreml.js](source/coreml.js)
- [source/dlc.js](source/dlc.js)
- [source/keras.js](source/keras.js)
- [source/mnn.js](source/mnn.js)
- [source/mslite.js](source/mslite.js)
- [source/mxnet.js](source/mxnet.js)
- [source/onnx.js](source/onnx.js)
- [source/openvino.js](source/openvino.js)
- [source/paddle.js](source/paddle.js)
- [source/tf.js](source/tf.js)
- [source/tflite.js](source/tflite.js)

</details>



This page provides an overview of the neural network and machine learning model formats supported by Netron, as well as the key features available to users for visualizing and exploring these models. For information about installation options, see [Installation Options](#1.2).

## Supported Model Formats

Netron provides comprehensive support for machine learning models across major frameworks, enabling universal model inspection and visualization. The support matrix includes both mainstream formats and specialized deployment targets.

### Primary Framework Support

| Framework | ModelFactory | Extensions | Description |
|-----------|-------------|------------|-------------|
| **ONNX** | `onnx.ModelFactory` | `.onnx`, `.pb`, `.pbtxt` | Open Neural Network Exchange, cross-platform ML format with protocol buffer serialization |
| **PyTorch** | `pytorch.ModelFactory` | `.pt`, `.pth`, `.pkl` | TorchScript, torch.export, and native PyTorch models with Python execution support |
| **TensorFlow** | `tf.ModelFactory` | `.pb`, `.pbtxt`, `.json`, `.meta` | GraphDef, SavedModel, MetaGraph with TensorBundle weights |
| **Keras** | `keras.ModelFactory` | `.h5`, `.json`, `.keras` | High-level API models with HDF5 weights and JSON configuration |
| **TensorFlow Lite** | `tflite.ModelFactory` | `.tflite` | Mobile/embedded optimized models with FlatBuffers serialization |
| **Core ML** | `coreml.ModelFactory` | `.mlmodel`, `.mlpackage` | Apple's machine learning format with Protocol Buffer schema |

Sources: [source/onnx.js:6-46](), [source/tf.js:10-246](), [source/keras.js:8-77](), [source/tflite.js:8-29](), [source/coreml.js:6-82]()

### Mobile and Edge Deployment Formats

| Format | ModelFactory | Target Platform | Key Features |
|--------|-------------|----------------|--------------|
| **Circle** | `circle.ModelFactory` | Samsung ONE | TensorFlow Lite variant with CIR0 identifier |
| **MNN** | `mnn.ModelFactory` | Mobile/Embedded | Alibaba's cross-platform inference framework |
| **MindSpore Lite** | `mslite.ModelFactory` | Huawei Devices | MSL2 format with FlatBuffer serialization |
| **OpenVINO IR** | `openvino.ModelFactory` | Intel Hardware | XML model definition with binary weights |
| **DLC** | `dlc.ModelFactory` | Qualcomm | Deep Learning Container for Snapdragon NPU |

Sources: [source/circle.js:8-21](), [source/mnn.js:4-16](), [source/mslite.js:4-16](), [source/openvino.js:4-101](), [source/dlc.js:7-24]()

### Research and Regional Frameworks

| Framework | ModelFactory | Region/Origin | Specialization |
|-----------|-------------|---------------|----------------|
| **PaddlePaddle** | `paddle.ModelFactory` | Baidu (China) | Industrial AI applications with protobuf and pickle formats |
| **MXNet** | `mxnet.ModelFactory` | Apache | Symbol/params architecture with ndarray serialization |

Sources: [source/paddle.js:9-57](), [source/mxnet.js:6-29]()

### Format Detection and Loading Architecture

Format Support Architecture:

```mermaid
graph TD
    subgraph "Format Detection Pipeline"
        File["Model File"] --> MFS["ModelFactoryService"]
        MFS --> Loop["Iterate ModelFactories"]
        
        Loop --> ONNX["onnx.ModelFactory.match()"]
        Loop --> PyTorch["pytorch.ModelFactory.match()"]
        Loop --> TF["tf.ModelFactory.match()"]
        Loop --> Keras["keras.ModelFactory.match()"]
        Loop --> TFLite["tflite.ModelFactory.match()"]
        Loop --> CoreML["coreml.ModelFactory.match()"]
        
        ONNX -->|"Match: TFL3/pb"| ONNXOpen["onnx.ModelFactory.open()"]
        PyTorch -->|"Match: torch magic"| PyTorchOpen["pytorch.ModelFactory.open()"]
        TF -->|"Match: pb tags"| TFOpen["tf.ModelFactory.open()"]
        Keras -->|"Match: h5/json"| KerasOpen["keras.ModelFactory.open()"]
        TFLite -->|"Match: TFL3"| TFLiteOpen["tflite.ModelFactory.open()"]
        CoreML -->|"Match: pb signature"| CoreMLOpen["coreml.ModelFactory.open()"]
        
        ONNXOpen --> Model["Unified Model Object"]
        PyTorchOpen --> Model
        TFOpen --> Model
        KerasOpen --> Model
        TFLiteOpen --> Model
        CoreMLOpen --> Model
    end
    
    Model --> View["view.View Controller"]
```

Sources: [source/onnx.js:6-46](), [source/pytorch.js:11-49](), [source/tf.js:10-246](), [source/keras.js:8-77](), [source/tflite.js:8-29](), [source/coreml.js:6-82]()

## Universal Model Loading System

Netron's architecture abstracts away format-specific complexities through a unified loading pipeline that handles diverse serialization methods and provides consistent model representation.

### Core Loading Pipeline

Model Loading Flow with Python Execution:

```mermaid
graph TD
    subgraph "ModelFactoryService Dispatch"
        FileInput["Model File Input"] --> ContextCreation["Context Creation"]
        ContextCreation --> FactoryIteration["ModelFactory Iteration"]
        
        FactoryIteration --> ONNXMatch["onnx.ModelFactory.match()"]
        FactoryIteration --> PyTorchMatch["pytorch.ModelFactory.match()"]
        FactoryIteration --> TFMatch["tf.ModelFactory.match()"]
        FactoryIteration --> KerasMatch["keras.ModelFactory.match()"]
        
        ONNXMatch -->|"protobuf signature"| ONNXLoad["onnx.ModelFactory.open()"]
        PyTorchMatch -->|"torch magic bytes"| PyTorchLoad["pytorch.ModelFactory.open()"]
        TFMatch -->|"pb tag analysis"| TFLoad["tf.ModelFactory.open()"]
        KerasMatch -->|"hdf5/json detection"| KerasLoad["keras.ModelFactory.open()"]
    end
    
    subgraph "Python Execution Environment"
        PyTorchLoad --> PythonExec["python.Execution"]
        PythonExec --> TorchParse["Parse torch objects"]
        TorchParse --> ModelObject["Structured Model"]
    end
    
    subgraph "Unified Representation"
        ONNXLoad --> ModelStandard["onnx.Model"]
        ModelObject --> PyTorchStandard["pytorch.Model"]
        TFLoad --> TFStandard["tf.Model"]
        KerasLoad --> KerasStandard["keras.Model"]
        
        ModelStandard --> ViewController["view.View"]
        PyTorchStandard --> ViewController
        TFStandard --> ViewController
        KerasStandard --> ViewController
    end
```

Sources: [source/onnx.js:6-46](), [source/tf.js:246-306](), [source/keras.js:79-282]()

### Format-Specific Detection Logic

Each `ModelFactory` implements sophisticated format detection:

| Format | Detection Method | Implementation |
|--------|------------------|----------------|
| **ONNX** | Protocol buffer tags, file extensions | `match()` checks pb tags, handles `.onnx`, `.pb`, `.pbtxt` variants |
| **PyTorch** | Magic bytes, pickle headers | Detects torch serialization, TorchScript, torch.export formats |
| **TensorFlow** | Protobuf schema validation | Validates GraphDef, SavedModel, MetaGraphDef structures |
| **Keras** | HDF5 attributes, JSON schema | Checks for `model_config`, `keras_version` attributes |
| **TensorFlow Lite** | FlatBuffer identifier | Validates `TFL3` identifier and version |
| **Core ML** | Protobuf signature analysis | Checks specification version and model structure |

Sources: [source/onnx.js:8-34](), [source/tf.js:12-184](), [source/keras.js:10-63](), [source/tflite.js:10-28](), [source/coreml.js:8-74]()

### Specialized Loading Capabilities

Python Execution for PyTorch Models:

```mermaid
graph LR
    subgraph "PyTorch Processing"
        PTFile["PyTorch .pt/.pth"] --> PTFactory["pytorch.ModelFactory"]
        PTFactory --> PythonEnv["python.Execution Environment"]
        
        PythonEnv --> TorchImport["torch module registration"]
        TorchImport --> PickleLoad["pickle.load() execution"]
        PickleLoad --> ObjectGraph["Python object graph"]
        ObjectGraph --> ModelStruct["pytorch.Model structure"]
    end
    
    subgraph "Other Format Processing"
        ONNXFile["ONNX .onnx"] --> ONNXFactory["onnx.ModelFactory"]
        ONNXFactory --> ProtoRead["protobuf.BinaryReader"]
        ProtoRead --> ONNXStruct["onnx.Model structure"]
        
        TFFile["TensorFlow .pb"] --> TFFactory["tf.ModelFactory"]
        TFFactory --> TFProto["tf.proto.tensorflow"]
        TFProto --> TFStruct["tf.Model structure"]
    end
```

Sources: [source/tf.js:246-306](), [source/onnx.js:36-46]()

## Key Features Making Netron Universal

Netron's design principles enable comprehensive model inspection across diverse ML frameworks through unified interfaces and specialized processing capabilities.

### Universal Format Compatibility

Cross-Framework Model Support:

```mermaid
graph TD
    subgraph "Serialization Format Support"
        ProtoBuf["Protocol Buffers"] --> ONNX["ONNX Models"]
        ProtoBuf --> TensorFlow["TensorFlow GraphDef"]
        ProtoBuf --> CoreML["Core ML Models"]
        
        FlatBuffers["FlatBuffers"] --> TFLite["TensorFlow Lite"]
        FlatBuffers --> Circle["Circle Models"]
        FlatBuffers --> MNN["MNN Models"]
        FlatBuffers --> MSLite["MindSpore Lite"]
        
        HDF5["HDF5"] --> Keras["Keras Models"]
        Pickle["Python Pickle"] --> PyTorch["PyTorch Models"]
        Pickle --> PaddlePaddle["PaddlePaddle Models"]
        
        JSON["JSON"] --> TensorFlowJS["TensorFlow.js"]
        JSON --> MXNet["MXNet Symbols"]
        
        XML["XML"] --> OpenVINO["OpenVINO IR"]
    end
    
    subgraph "Unified Processing"
        ONNX --> ModelObject["Standardized Model Object"]
        TensorFlow --> ModelObject
        CoreML --> ModelObject
        TFLite --> ModelObject
        Keras --> ModelObject
        PyTorch --> ModelObject
        
        ModelObject --> ViewSystem["view.View System"]
    end
```

Sources: [source/onnx.js:1-46](), [source/tflite.js:1-29](), [source/keras.js:1-77](), [source/openvino.js:91-143]()

### Interactive Graph Visualization

Graph Rendering and Interaction Pipeline:

```mermaid
graph TD
    subgraph "Core Visualization System"
        ViewModel["view.View Controller"] --> GraphRenderer["Graph Rendering Engine"]
        ViewModel --> SidebarController["view-sidebar.js"]
        ViewModel --> DisplayControls["Display Options"]
        
        GraphRenderer --> DagreLayout["Dagre Graph Layout"]
        GraphRenderer --> SVGGeneration["SVG Generation"]
        GraphRenderer --> InteractionLayer["Mouse/Keyboard Interaction"]
        
        SidebarController --> NodeInspector["Node Property Inspector"]
        SidebarController --> TensorViewer["Tensor Data Viewer"]
        SidebarController --> DocumentationPanel["Operation Documentation"]
        
        DisplayControls --> AttributeToggle["Show/Hide Attributes"]
        DisplayControls --> WeightToggle["Show/Hide Weights"]
        DisplayControls --> NameToggle["Show/Hide Names"]
        DisplayControls --> OrientationToggle["Vertical/Horizontal Layout"]
    end
    
    subgraph "User Interaction Features"
        SearchFunction["Search Functionality"] --> NodeHighlighting["Node Highlighting"]
        NavigationControls["Zoom/Pan Controls"] --> ViewportManagement["Viewport Management"]
        SelectionSystem["Node Selection"] --> PropertyDisplay["Property Display"]
        
        InteractionLayer --> SearchFunction
        InteractionLayer --> NavigationControls
        InteractionLayer --> SelectionSystem
    end
```

Sources: [source/view.js:10-324](), [source/view.js:361-568]()

### Advanced Model Processing Capabilities

| Capability | Implementation | Supported Formats |
|------------|----------------|-------------------|
| **Python Code Execution** | `python.Execution` with torch module loading | PyTorch, TorchScript, torch.export |
| **Multi-format Archive Support** | ZIP, TAR, HDF5 container parsing | Keras .h5, Core ML .mlpackage |
| **External Weight Loading** | Separate parameter file handling | TensorFlow SavedModel, Keras weights |
| **Metadata Integration** | Operation schema and documentation loading | All formats with metadata JSON files |
| **Tensor Data Visualization** | Binary data decoding and display | All formats with embedded weights |

Sources: [source/keras.js:194-218](), [source/tf.js:280-306]()

### Cross-Platform Deployment Architecture

Platform-Specific Integration:

```mermaid
graph TD
    subgraph "Application Variants"
        ElectronApp["Desktop Application\nElectron + view.js"] --> CoreEngine["Core Visualization Engine"]
        WebApp["Browser Application\nStandalone view.js"] --> CoreEngine
        PythonPkg["Python Package\nserver.py + CLI"] --> CoreEngine
    end
    
    subgraph "Core Engine Components"
        CoreEngine --> ModelFactories["ModelFactory System"]
        CoreEngine --> ViewSystem["view.View Controller"]
        CoreEngine --> GraphRenderer["Graph Visualization"]
        CoreEngine --> PythonRuntime["python.Execution Runtime"]
    end
    
    subgraph "Platform Distribution"
        ElectronApp --> DesktopTargets["macOS .dmg\nWindows .exe\nLinux .AppImage"]
        WebApp --> BrowserDeploy["Static Web Hosting\nnetron.app"]
        PythonPkg --> PyPIDistribution["pip install netron\nPython CLI"]
    end
```

Sources: [README.md:14-24]()

### Unified Model Representation

Internal Model Data Structure:

```mermaid
graph TD
    subgraph "Model Hierarchy"
        ModelObj["Model Object"] --> FormatInfo["format, producer, version"]
        ModelObj --> ModulesArray["modules[]"]
        
        ModulesArray --> GraphObj["Graph Object"]
        GraphObj --> GraphName["name, description"]
        GraphObj --> GraphInputs["inputs[]"]
        GraphObj --> GraphOutputs["outputs[]"]
        GraphObj --> GraphNodes["nodes[]"]
        
        GraphNodes --> NodeObj["Node Object"]
        NodeObj --> NodeType["type (operation)"]
        NodeObj --> NodeInputs["inputs[]"]
        NodeObj --> NodeOutputs["outputs[]"]
        NodeObj --> NodeAttributes["attributes[]"]
        
        NodeInputs --> ArgumentObj["Argument Object"]
        NodeOutputs --> ArgumentObj
        ArgumentObj --> ValueArray["value[]"]
        
        ValueArray --> ValueObj["Value Object"]
        ValueObj --> ValueName["name"]
        ValueObj --> ValueType["type"]
        ValueObj --> ValueInitializer["initializer (Tensor)"]
    end
    
    subgraph "Tensor Representation"
        ValueInitializer --> TensorObj["Tensor Object"]
        TensorObj --> TensorType["type (TensorType)"]
        TensorObj --> TensorData["values (binary data)"]
        TensorObj --> TensorEncoding["encoding ('<', '>', '|')"]
        
        TensorType --> DataType["dataType (float32, int64, etc.)"]
        TensorType --> TensorShape["shape (TensorShape)"]
        TensorShape --> Dimensions["dimensions[]"]
    end
```

Sources: [source/onnx.js:168-245](), [source/onnx.js:448-645]()

## User Interface Features

Netron's interface is designed for efficient exploration of complex neural network models.

### Display Customization

Users can customize the display through several toggle options:

| Option | Default | Description |
|--------|---------|-------------|
| Show/Hide Attributes | Off | Toggle display of node attributes |
| Show/Hide Weights | On | Toggle display of weight values |
| Show/Hide Names | Off | Toggle display of detailed names |
| Vertical/Horizontal | Vertical | Change the direction of the graph layout |
| Mousewheel Behavior | Scroll | Switch between scrolling and zooming with mousewheel |

These options can be accessed through the View menu or keyboard shortcuts.

Sources: [source/view.js:294-324]()

### Navigation and Search

Netron provides powerful navigation features:

- **Zoom Controls**: Zoom in/out with buttons or mousewheel
- **Panning**: Navigate large graphs by dragging
- **Search**: Find nodes by name, type, or attributes
- **Selection**: Click nodes to view their properties
- **Path Navigation**: Navigate through model hierarchy

The search functionality allows users to quickly locate specific parts of complex models.

Sources: [source/view.js:361-568](), [source/view.js:263-286]()

### Property Inspection

When a node is selected, the sidebar displays:

- Node type and name
- Input and output connections
- Attributes and parameters
- Tensor shapes and data types
- Weight values (if applicable)
- Documentation about the operation type

This allows for detailed inspection of model internals.

Sources: [source/view.js:25-85]()

## Cross-Platform Support

Netron is available on multiple platforms:

- **Desktop Application** (macOS, Windows, Linux)
- **Web Browser** version
- **Python Package** for programmatic usage

Each platform provides the same core visualization capabilities with platform-specific integrations.

Sources: [README.md:14-24]()

---

# Page: Installation Options

# Installation Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [package-lock.json](package-lock.json)
- [package.js](package.js)
- [package.json](package.json)

</details>



This document covers the various methods available for installing and running Netron across different platforms and environments. It details desktop applications, web deployment, Python package installation, package manager distribution, and development setup procedures.

For information about the overall system architecture and core components, see [Core Architecture](#2). For details about the build and deployment processes, see [Build and Deployment System](#6).

## Installation Method Overview

Netron supports multiple installation approaches to accommodate different user preferences and deployment scenarios. The installation options are managed through a comprehensive build system that generates platform-specific packages from a single codebase.

```mermaid
graph TD
    subgraph "User Installation Options"
        DESKTOP_DOWNLOAD["Desktop Download<br/>Direct .dmg/.exe/.AppImage"]
        PKG_MGR["Package Managers<br/>brew, winget, snap"]
        WEB_BROWSER["Web Browser<br/>netron.app"]
        PYTHON_PIP["Python Package<br/>pip install netron"]
    end

    subgraph "Build System (package.js)"
        BUILD_ELECTRON["build('electron')<br/>Electron Builder"]
        BUILD_WEB["build('web')<br/>Static Files"]
        BUILD_PYTHON["build('python')<br/>Python Wheel"]
        PUBLISH_PKG["publish() functions<br/>Package Manager Automation"]
    end

    subgraph "Source Code (source/)"
        APP_JS["app.js<br/>Electron Main Process"]
        VIEW_HTML["index.html<br/>Web Application"]
        SERVER_PY["server.py<br/>Python HTTP Server"]
    end

    BUILD_ELECTRON --> DESKTOP_DOWNLOAD
    BUILD_ELECTRON --> PKG_MGR
    BUILD_WEB --> WEB_BROWSER
    BUILD_PYTHON --> PYTHON_PIP
    
    PUBLISH_PKG --> PKG_MGR

    APP_JS --> BUILD_ELECTRON
    VIEW_HTML --> BUILD_WEB
    SERVER_PY --> BUILD_PYTHON
```

**Sources:** [package.js:247-312](), [package.json:15-32](), [README.md:14-24]()

## Desktop Applications

Netron provides native desktop applications built with Electron for macOS, Windows, and Linux platforms. These applications offer full offline functionality and native OS integration.

### Platform-Specific Downloads

The desktop applications are distributed as platform-specific installers and packages:

| Platform | Format | Installation Method |
|----------|--------|-------------------|
| **macOS** | `.dmg` | Direct download or `brew install --cask netron` |
| **Windows** | `.exe` | Direct download or `winget install netron` |
| **Linux** | `.AppImage` | Direct download (portable) |
| **Linux** | `snap` | `snap install netron` |

### Electron Build Configuration

The desktop applications are built using `electron-builder` with configuration extending from `publish/electron-builder.json`. The build process supports multiple architectures and signing for distribution.

```mermaid
graph LR
    subgraph "Electron Build Process"
        SOURCE["source/app.js<br/>Main Process"]
        CONFIG["publish/electron-builder.json<br/>Build Configuration"]
        BUILDER["npx electron-builder<br/>Platform Builder"]
    end

    subgraph "Platform Outputs"
        MAC_UNIVERSAL["macOS Universal<br/>.dmg + .app"]
        WIN_MULTI["Windows x64/ARM64<br/>.exe installer"]
        LINUX_APPIMAGE["Linux x64<br/>.AppImage"]
        LINUX_SNAP["Linux x64<br/>.snap"]
    end

    SOURCE --> BUILDER
    CONFIG --> BUILDER
    
    BUILDER --> MAC_UNIVERSAL
    BUILDER --> WIN_MULTI
    BUILDER --> LINUX_APPIMAGE
    BUILDER --> LINUX_SNAP
```

The build commands for each platform are defined in the `build()` function:

- **macOS**: `npx electron-builder --mac --universal --publish never -c.mac.identity=null`
- **Windows**: `npx electron-builder --win --x64 --arm64 --publish never`
- **Linux AppImage**: `npx electron-builder --linux appimage --x64 --publish never`
- **Linux Snap**: `npx electron-builder --linux snap --x64 --publish never`

**Sources:** [package.js:272-291](), [package.json:44](), [README.md:16-20]()

## Web Application

The web version of Netron runs entirely in the browser without requiring any local installation. It provides the same model viewing capabilities as the desktop applications but with some limitations for local file access.

### Web Build Process

The web application is built by copying source files and removing Electron-specific components:

```mermaid
graph TD
    subgraph "Source Files (source/)"
        HTML["index.html"]
        CSS["*.css files"]
        JS["*.js files"]
        JSON["*.json metadata"]
        ASSETS["*.ico, *.png assets"]
    end

    subgraph "Build Process (package.js:249-270)"
        COPY["copy() function<br/>Filter by extensions"]
        REMOVE["Remove Electron files<br/>app.js, node.js, desktop.mjs"]
        UPDATE["Update version/date<br/>in index.html"]
    end

    subgraph "Output (dist/web/)"
        WEB_APP["Static Web Application<br/>Deployable to CDN"]
    end

    HTML --> COPY
    CSS --> COPY
    JS --> COPY
    JSON --> COPY
    ASSETS --> COPY

    COPY --> REMOVE
    REMOVE --> UPDATE
    UPDATE --> WEB_APP
```

The web build process filters files by extension, keeping only: `html`, `css`, `js`, `json`, `ico`, `png`. It removes Electron-specific files and updates version metadata in the HTML.

**Sources:** [package.js:249-270](), [README.md:22]()

## Python Package

Netron is available as a Python package on PyPI, providing both a command-line interface and programmatic API for model viewing.

### Installation and Usage

```bash
pip install netron
```

The Python package provides two main usage patterns:
- **CLI**: `netron [FILE]` - Opens the specified model file
- **API**: `netron.start('[FILE]')` - Programmatic interface

### Python Build Architecture

```mermaid
graph TD
    subgraph "Python Package Structure"
        SETUP["setup.py<br/>Package Configuration"]
        SERVER["server.py<br/>HTTP Server"]
        INIT["__init__.py<br/>API Interface"]
    end

    subgraph "Build Process (package.py + package.js)"
        VERSION["package.py build version<br/>Update Version Info"]
        WHEEL["python -m build --wheel<br/>Create Distribution"]
        INSTALL["pip install --force-reinstall<br/>Local Installation"]
    end

    subgraph "Distribution"
        PYPI["PyPI Repository<br/>python -m twine upload"]
        LOCAL["Local Installation<br/>dist/pypi/*.whl"]
    end

    SERVER --> VERSION
    INIT --> VERSION
    VERSION --> WHEEL
    WHEEL --> INSTALL
    WHEEL --> PYPI
    INSTALL --> LOCAL
```

The Python build process involves:
1. `python package.py build version` - Updates version information
2. `python -m build --wheel --outdir dist/pypi dist/pypi` - Creates wheel distribution  
3. Optional local installation with `pip install --force-reinstall dist/pypi/*.whl`

**Sources:** [package.js:292-301](), [package.json:18](), [README.md:24]()

## Package Manager Distribution

Netron integrates with platform-specific package managers through automated publishing workflows that update package manifests and submit pull requests to upstream repositories.

### Package Manager Support

| Platform | Package Manager | Command | Auto-Update |
|----------|----------------|---------|-------------|
| **macOS** | Homebrew Cask | `brew install --cask netron` | ✓ |
| **Windows** | winget | `winget install netron` | ✓ |
| **Linux** | Snap Store | `snap install netron` | ✓ |

### Automated Publishing Workflow

```mermaid
sequenceDiagram
    participant Build as "package.js"
    participant GitHub as "GitHub API"
    participant Homebrew as "homebrew-cask"
    participant Winget as "winget-pkgs"

    Build->>GitHub: "fork() - Create fork"
    Build->>GitHub: "Download release assets"
    Build->>Build: "hash() - Calculate SHA256"
    
    alt Homebrew Cask
        Build->>Homebrew: "Generate netron.rb manifest"
        Build->>GitHub: "pullrequest() - Submit PR"
    end
    
    alt Windows Package Manager
        Build->>Winget: "Generate .yaml manifests"
        Build->>GitHub: "pullrequest() - Submit PR"
    end
```

The package manager publishing process:

1. **Fork repositories** using GitHub API with authenticated tokens
2. **Calculate checksums** of release binaries for package verification
3. **Generate manifests** with updated version and hash information
4. **Submit pull requests** with automated commit messages

For Homebrew Cask, the process generates a Ruby manifest (`netron.rb`) with package metadata. For winget, it creates YAML manifests including installer, locale, and version information.

**Sources:** [package.js:351-492](), [package.js:160-194]()

## Development Installation

For developers working on Netron, the installation process includes additional tooling and dependencies for building, testing, and contributing to the codebase.

### Development Setup Process

```mermaid
graph TD
    subgraph "Development Dependencies"
        NODE["Node.js + npm<br/>JavaScript Runtime"]
        PYTHON_DEV["Python + pip<br/>setuptools, ruff"]
        PLAYWRIGHT["Playwright<br/>Browser Testing"]
    end

    subgraph "Installation Commands (package.js:203-233)"
        NPM_INSTALL["npm install<br/>Install Node Dependencies"]
        PYTHON_SETUP["python -m pip install<br/>setuptools ruff"]
        VALIDATION["Dependency Validation<br/>Check package versions"]
    end

    subgraph "Development Scripts (package.json:16-32)"
        START["npm start<br/>Launch Electron App"]
        BUILD["npm run build<br/>Build All Targets"]
        TEST["npm test<br/>Run Test Suite"]
        LINT["npm run lint<br/>Code Quality Checks"]
    end

    NODE --> NPM_INSTALL
    PYTHON_DEV --> PYTHON_SETUP
    NPM_INSTALL --> VALIDATION
    PYTHON_SETUP --> VALIDATION

    VALIDATION --> START
    VALIDATION --> BUILD
    VALIDATION --> TEST
    VALIDATION --> LINT
```

### Dependency Management

The `install()` function in `package.js` performs intelligent dependency management:

1. **Version Validation**: Compares installed package versions against `package.json` requirements
2. **Selective Reinstallation**: Only reinstalls if dependencies are outdated or missing
3. **Python Tooling**: Attempts to install Python development tools (`setuptools`, `ruff`)
4. **Cleanup on Mismatch**: Removes `node_modules` if version conflicts are detected

The development environment supports multiple npm scripts:
- `npm start` - Launches the Electron application for development
- `npm run server` - Starts the Python HTTP server  
- `npm run build` - Builds all distribution targets
- `npm run test` - Runs the comprehensive test suite
- `npm run lint` - Performs code quality validation

**Sources:** [package.js:203-233](), [package.json:16-32](), [package.js:235-238]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/app.js](source/app.js)
- [source/base.js](source/base.js)
- [source/browser.js](source/browser.js)
- [source/index.html](source/index.html)
- [source/index.js](source/index.js)
- [source/mlir.js](source/mlir.js)
- [source/python.js](source/python.js)
- [source/pytorch-metadata.json](source/pytorch-metadata.json)
- [source/pytorch.js](source/pytorch.js)
- [source/view.js](source/view.js)
- [test/models.js](test/models.js)
- [test/models.json](test/models.json)
- [test/worker.js](test/worker.js)
- [tools/pytorch_script.py](tools/pytorch_script.py)

</details>



This document explains the high-level architecture of Netron, a universal neural network model viewer. It covers the main application components, their relationships, and the core systems that enable Netron to load, parse, and visualize various machine learning model formats.

For information about specific model loading mechanisms, see [Model Loading System](#3). For details on the visualization system, see [Graph Visualization System](#5).

## Overview

Netron is built with a modular architecture that separates concerns between user interface, model loading, and visualization. The application can run in multiple environments:

1. As a desktop application (using Electron)
2. As a web application (in browsers)
3. As a Python server with API access

The core architecture follows a Model-View pattern where the view components handle user interaction and rendering, while model factories handle the parsing and representation of machine learning models.

```mermaid
flowchart TB
    subgraph "Application Environments"
        ELECTRON["Electron App"]
        BROWSER["Web Browser"]
        PYTHON["Python Server"]
    end

    subgraph "Core Components"
        VIEW["view.View
        Main Controller"]
        MODEL_FACTORY["ModelFactoryService
        Format Detection & Loading"]
        GRAPH["Graph Visualization"]
        SIDEBAR["Property Sidebar"]
    end

    subgraph "Model Processing"
        PYTHON_EXEC["Python Execution
        Environment"]
        MODEL_PARSERS["Format-Specific
        Model Parsers"]
        METADATA["Metadata System"]
    end

    ELECTRON --> VIEW
    BROWSER --> VIEW
    PYTHON --> VIEW

    VIEW --> MODEL_FACTORY
    VIEW --> GRAPH
    VIEW --> SIDEBAR

    MODEL_FACTORY --> MODEL_PARSERS
    MODEL_PARSERS --> PYTHON_EXEC
    MODEL_PARSERS --> METADATA
```

Sources: [source/view.js:10-631](source/view.js:10-631), [source/index.js:112-120](source/index.js:112-120), [source/app.js:13-125](source/app.js:13-125)

## Main Application Controller

The central component of Netron is the `view.View` class, which serves as the main controller for the application. It coordinates all aspects of the user interface and model loading process.

```mermaid
classDiagram
    class View {
        -host
        -model
        -path[]
        -selection[]
        -sidebar
        -modelFactoryService
        -worker
        +start()
        +show(page)
        +open(context)
        +render(target, signature)
        +toggle(name)
        +find()
        +error(error, name, screen)
    }

    class ModelFactoryService {
        +accept(file, size)
        +open(context)
        +import()
    }

    class Host {
        +window
        +document
        +environment(name)
        +request(file, encoding)
        +openURL(url)
        +export(file, blob)
    }

    View --> ModelFactoryService : uses
    View --> Host : communicates with
```

The `view.View` class:

1. Initializes the application environment
2. Handles user interface events
3. Manages model loading through the `ModelFactoryService`
4. Controls the rendering of model graphs
5. Manages navigation between different parts of a model
6. Handles error conditions and user notifications

Sources: [source/view.js:10-631](source/view.js:10-631), [source/browser.js:6-144](source/browser.js:6-144)

## Host Environments

Netron supports multiple host environments through an abstraction layer that provides platform-specific functionality:

```mermaid
flowchart TB
    subgraph "Host Implementations"
        BROWSER_HOST["browser.Host
        Web Browser Environment"]
        ELECTRON_HOST["app.Application
        Electron Environment"]
        TEST_HOST["TestHost
        Testing Environment"]
    end

    subgraph "Common Interface"
        HOST_INTERFACE["Host Interface
        - window
        - document
        - environment()
        - request()
        - openURL()
        - export()"]
    end

    BROWSER_HOST --> HOST_INTERFACE
    ELECTRON_HOST --> HOST_INTERFACE
    TEST_HOST --> HOST_INTERFACE

    HOST_INTERFACE --> VIEW["view.View"]
```

Each host implementation provides:

1. Access to the DOM (document, window)
2. Environment information (platform, version)
3. File system access or network requests
4. UI capabilities (dialogs, notifications)
5. Export functionality

Sources: [source/browser.js:6-144](source/browser.js:6-144), [source/app.js:13-125](source/app.js:13-125), [test/worker.js:47-124](test/worker.js:47-124)

## Model Loading Pipeline

The model loading pipeline is responsible for detecting, parsing, and constructing internal representations of machine learning models.

```mermaid
sequenceDiagram
    participant User
    participant View as view.View
    participant MFS as ModelFactoryService
    participant Factory as ModelFactory
    participant Parser as Format Parser
    participant PythonExec as Python Execution

    User->>View: Load file
    View->>MFS: open(context)
    
    MFS->>MFS: Detect format
    
    MFS->>Factory: open(context)
    
    alt PyTorch Model
        Factory->>PythonExec: Execute Python code
        PythonExec->>Factory: Return structured data
    else Other Format
        Factory->>Parser: Parse binary/text format
        Parser->>Factory: Return structured data
    end
    
    Factory->>View: Return Model object
    View->>View: render(model)
    View->>User: Display visualization
```

Key components:

1. **ModelFactoryService**: Coordinates model format detection and dispatches to appropriate model factories
2. **Format-specific ModelFactories**: Handle parsing of specific model formats (ONNX, TensorFlow, PyTorch, etc.)
3. **Python Execution Environment**: Provides Python runtime capabilities for formats like PyTorch that require Python code execution

Sources: [source/view.js:420-452](source/view.js:420-452), [source/pytorch.js:11-49](source/pytorch.js:11-49)

## Python Execution Environment

For certain model formats like PyTorch, Netron includes an experimental Python execution environment that can interpret Python code to extract model structure.

```mermaid
classDiagram
    class PythonExecution {
        -sources
        -modules
        -registry
        -events
        +constructor(sources)
        +register(name)
        +registerType(name, type)
        +registerFunction(name, func)
        +import(name)
    }

    class AST {
        +parse(source)
        +Module
        +FunctionDef
        +Call
        +Name
    }

    PythonExecution --> AST : uses for parsing
```

The Python execution environment:

1. Provides a JavaScript implementation of Python's core types and modules
2. Parses Python code using an AST (Abstract Syntax Tree) parser
3. Executes the parsed code to extract model structure
4. Handles Python imports and module registration
5. Supports PyTorch-specific operations and tensor handling

Sources: [source/python.js:6-643](source/python.js:6-643), [source/pytorch.js:92-213](source/pytorch.js:92-213)

## Model Representation

Netron uses a common internal representation for all model formats, consisting of a hierarchy of objects:

```mermaid
classDiagram
    class Model {
        +format
        +producer
        +modules[]
    }

    class Graph {
        +name
        +type
        +nodes[]
        +inputs[]
        +outputs[]
    }

    class Node {
        +name
        +type
        +attributes[]
        +inputs[]
        +outputs[]
    }

    class Value {
        +name
        +type
        +initializer
    }

    class Tensor {
        +name
        +type
        +data
    }

    Model "1" --> "*" Graph : contains
    Graph "1" --> "*" Node : contains
    Node "1" --> "*" Value : inputs/outputs
    Value "0..1" --> "0..1" Tensor : initializer
```

This representation allows Netron to handle diverse model formats with a unified visualization approach.

Sources: [source/pytorch.js:51-69](source/pytorch.js:51-69), [source/pytorch.js:71-320](source/pytorch.js:71-320), [source/pytorch.js:333-344](source/pytorch.js:333-344)

## Metadata System

Netron uses a metadata system to provide additional information about operations, attributes, and types across different frameworks:

```mermaid
flowchart TB
    subgraph "Metadata Sources"
        JSON_FILES["Framework-specific
        Metadata JSON Files"]
        SCHEMA_GEN["Schema Generation
        Tools"]
    end

    subgraph "Metadata Usage"
        METADATA["Metadata Service"]
        MODEL_FACTORY["Model Factories"]
        VISUALIZATION["Visualization
        Components"]
    end

    JSON_FILES --> METADATA
    SCHEMA_GEN --> JSON_FILES
    METADATA --> MODEL_FACTORY
    METADATA --> VISUALIZATION
```

The metadata system:

1. Provides operation definitions, attribute descriptions, and type information
2. Enhances visualization with framework-specific details
3. Supports categorization of operations (e.g., "Layer", "Activation", "Normalization")
4. Is extensible for new frameworks and operations

Sources: [source/pytorch-metadata.json:1-100](source/pytorch-metadata.json:1-100), [tools/pytorch_script.py:1-47](tools/pytorch_script.py:1-47)

## User Interface Components

The user interface of Netron consists of several key components:

```mermaid
flowchart TB
    subgraph "Main UI Components"
        VIEW["view.View
        Main Controller"]
        GRAPH["Graph Visualization"]
        SIDEBAR["Property Sidebar"]
        TOOLBAR["Navigation Toolbar"]
        MENU["Application Menu"]
    end

    subgraph "UI States"
        WELCOME["Welcome Screen"]
        MODEL_VIEW["Model Visualization"]
        ERROR["Error Display"]
        ABOUT["About Screen"]
    end

    VIEW --> GRAPH : renders
    VIEW --> SIDEBAR : opens
    VIEW --> TOOLBAR : updates
    VIEW --> MENU : configures
    
    VIEW --> WELCOME : shows
    VIEW --> MODEL_VIEW : shows
    VIEW --> ERROR : shows
    VIEW --> ABOUT : shows
```

Key UI components:

1. **Graph Visualization**: Renders the model graph with nodes and connections
2. **Property Sidebar**: Displays detailed information about selected nodes
3. **Navigation Toolbar**: Provides navigation through model hierarchy
4. **Application Menu**: Offers access to application functions

Sources: [source/view.js:230-257](source/view.js:230-257), [source/index.html:18-169](source/index.html:18-169)

## Testing System

Netron includes a comprehensive testing system to validate model loading and visualization across different formats:

```mermaid
flowchart TB
    subgraph "Testing Components"
        TEST_RUNNER["Test Runner
        models.js"]
        WORKER["Test Worker
        worker.js"]
        TEST_HOST["Test Host
        Environment"]
    end

    subgraph "Test Resources"
        MODEL_CATALOG["Model Catalog
        models.json"]
        TEST_MODELS["Test Model
        Files"]
    end

    TEST_RUNNER --> WORKER : spawns
    WORKER --> TEST_HOST : uses
    TEST_HOST --> VIEW["view.View"] : loads
    MODEL_CATALOG --> TEST_RUNNER : configures
    TEST_MODELS --> WORKER : loads
```

The testing system:

1. Maintains a catalog of test models across formats
2. Validates model loading and parsing
3. Tests visualization rendering
4. Supports parallel testing for efficiency
5. Provides performance measurements

Sources: [test/models.js:47-357](test/models.js:47-357), [test/worker.js:45-124](test/worker.js:45-124), [test/models.json:1-217](test/models.json:1-217)

## Cross-Platform Support

Netron is designed to run on multiple platforms through different packaging mechanisms:

```mermaid
flowchart TB
    subgraph "Source Code"
        CORE["Core JavaScript
        Components"]
        HTML["HTML/CSS
        UI Components"]
        PYTHON_SERVER["Python
        Server Code"]
    end

    subgraph "Build System"
        PACKAGE_JS["package.js
        Build Orchestration"]
        ELECTRON_BUILDER["Electron
        Builder"]
        WEB_PACKAGER["Web
        Packager"]
        PYTHON_PACKAGER["Python
        Packager"]
    end

    subgraph "Distribution"
        DESKTOP["Desktop Apps
        Windows/macOS/Linux"]
        WEB["Web Application"]
        PYTHON_PKG["Python Package"]
    end

    CORE --> PACKAGE_JS
    HTML --> PACKAGE_JS
    PYTHON_SERVER --> PACKAGE_JS
    
    PACKAGE_JS --> ELECTRON_BUILDER
    PACKAGE_JS --> WEB_PACKAGER
    PACKAGE_JS --> PYTHON_PACKAGER
    
    ELECTRON_BUILDER --> DESKTOP
    WEB_PACKAGER --> WEB
    PYTHON_PACKAGER --> PYTHON_PKG
```

Cross-platform support includes:

1. **Desktop Applications**: Windows, macOS, and Linux via Electron
2. **Web Application**: Browser-based version with full functionality
3. **Python Package**: Command-line and programmatic API access

Sources: [source/app.js:13-125](source/app.js:13-125), [source/index.js:1-121](source/index.js:1-121)

## Summary

Netron's core architecture is built around a flexible, modular design that enables it to support a wide range of machine learning model formats across multiple platforms. The separation between the view layer, model loading system, and format-specific parsers allows for extensibility and maintainability.

The key strengths of the architecture include:

1. **Format Agnosticism**: Common internal representation for diverse model formats
2. **Cross-Platform Support**: Desktop, web, and Python interfaces
3. **Extensibility**: Easy addition of new model formats
4. **Interactive Visualization**: Rich, interactive graph visualization
5. **Metadata Integration**: Enhanced display with framework-specific details

This architecture enables Netron to serve as a universal tool for visualizing and exploring neural network models regardless of their origin or format.

---

# Page: Main Application and View Controller

# Main Application and View Controller

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/mlir.js](source/mlir.js)
- [source/python.js](source/python.js)
- [source/pytorch-metadata.json](source/pytorch-metadata.json)
- [source/pytorch.js](source/pytorch.js)
- [source/view.js](source/view.js)
- [test/models.json](test/models.json)
- [tools/pytorch_script.py](tools/pytorch_script.py)

</details>



This document details the core application controller and UI orchestration system in Netron, centered around the `view.View` class. This covers model loading workflows, rendering pipelines, and user interface coordination. For information about specific model format loaders, see [Framework-Specific Loaders](#3.3). For details about the graph visualization algorithms, see [Graph Layout Algorithm](#5.1).

## Core Architecture

The main application is built around the `view.View` class, which serves as the central controller coordinating all major subsystems. It manages the complete lifecycle from model loading through interactive visualization.

### View Controller Structure

```mermaid
classDiagram
    class View {
        -_host: Host
        -_model: Model
        -_path: Array
        -_sidebar: Sidebar  
        -_modelFactoryService: ModelFactoryService
        -_worker: Worker
        -_target: Graph
        +start()
        +open(context)
        +render(target, signature)
        +show(page)
        +toggle(name)
    }
    
    class ModelFactoryService {
        +accept(file, size)
        +open(context)
        +import()
    }
    
    class Sidebar {
        +open(sidebar, title)
        +close()
    }
    
    class Worker {
        +postMessage(message)
    }
    
    class Host {
        +view(view)
        +document
        +environment(name)
    }
    
    View --> ModelFactoryService : "_modelFactoryService"
    View --> Sidebar : "_sidebar"
    View --> Worker : "_worker"
    View --> Host : "_host"
```

The `view.View` class initializes with default options for display preferences and establishes connections to core services during construction [source/view.js:12-30]().

Sources: [source/view.js:10-30]()

### Application Startup Flow

```mermaid
sequenceDiagram
    participant Host
    participant View as "view.View"
    participant MFS as "ModelFactoryService"
    participant UI as "UI Elements"
    participant Menu as "view.Menu"
    
    Host->>View: new View(host)
    View->>MFS: new ModelFactoryService(host)
    View->>UI: new Sidebar(host)
    
    Host->>View: start()
    View->>MFS: import()
    View->>Host: view(this)
    View->>UI: addEventListener() setup
    View->>Menu: new Menu(host)
    View->>Menu: add() accelerators
    View->>Host: start()
```

The startup sequence establishes the complete application environment, including model factory registration, UI event binding, and menu system initialization [source/view.js:32-224]().

Sources: [source/view.js:32-224]()

## Model Loading Pipeline

The View controller orchestrates a sophisticated model loading pipeline that handles format detection, parsing, and preparation for visualization.

### Model Loading Architecture

```mermaid
flowchart TD
    User["User Input"] --> Accept["accept(file, size)"]
    Accept --> MFS["ModelFactoryService"]
    MFS --> Factory["ModelFactory.match()"]
    Factory --> Context["Context Creation"]
    Context --> Open["open(context)"]
    Open --> Parse["Model Parsing"]
    Parse --> UpdateTarget["_updateTarget()"]
    UpdateTarget --> Render["render()"]
    Render --> Display["Graph Display"]
    
    Parse --> Error["Error Handling"]
    Error --> ErrorDisplay["error() method"]
    
    MFS --> Python["python.Execution"]
    Python --> PyTorch["PyTorch Processing"]
```

The loading process begins with file acceptance validation, progresses through format-specific parsing, and culminates in graph rendering [source/view.js:416-452]().

Sources: [source/view.js:416-452](), [source/view.js:420-424]()

### Model Factory Integration

The View controller delegates model format detection and parsing to the `ModelFactoryService`, which coordinates multiple format-specific factories:

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `ModelFactoryService` | Format dispatch and coordination | `accept()`, `open()` |
| `pytorch.ModelFactory` | PyTorch model processing | `match()`, `open()` |
| `python.Execution` | Python runtime environment | Runtime execution for PyTorch |
| `Context` | File and metadata container | Model data encapsulation |

The service maintains a registry of format-specific factories and routes incoming models to the appropriate handler based on file signatures and content analysis [source/view.js:27-28]().

Sources: [source/view.js:27-28](), [source/pytorch.js:11-49]()

## Rendering and Display System

The View controller manages a multi-stage rendering pipeline that transforms loaded models into interactive visualizations.

### Rendering Pipeline

```mermaid
flowchart LR
    Model["Model Object"] --> Target["Active Target"]
    Target --> Graph["view.Graph"]
    Graph --> Document["DOM Document"]
    Document --> Measure["measure()"]
    Measure --> Layout["layout(worker)"]
    Layout --> Update["update()"]
    Update --> Register["register()"]
    Register --> Display["Interactive Display"]
    
    Layout --> LayoutError["Layout Error"]
    LayoutError --> StatusReturn["Return Error Status"]
```

The rendering process creates a `view.Graph` instance, builds DOM elements, performs measurements, calculates layout using background workers, and registers for user interactions [source/view.js:598-631]().

Sources: [source/view.js:598-631]()

### Target Management

The View controller maintains a navigation stack of "targets" representing different views within a model:

```mermaid
stateDiagram-v2
    [*] --> ModelLoaded
    ModelLoaded --> GraphTarget : Initial graph
    GraphTarget --> SubGraphTarget : pushTarget()
    SubGraphTarget --> GraphTarget : popTarget()
    GraphTarget --> Properties : showTargetProperties()
    Properties --> GraphTarget : Close properties
    
    note right of SubGraphTarget
        _path array maintains
        navigation history
    end note
```

The `_path` array maintains the navigation state, enabling users to drill down into subgraphs and return to parent views [source/view.js:577-596]().

Sources: [source/view.js:465-596]()

## User Interface Orchestration

The View controller coordinates multiple UI components and manages application state transitions.

### UI Component Integration

```mermaid
graph TB
    subgraph "View Controller"
        View["view.View"]
    end
    
    subgraph "UI Components"  
        Sidebar["view.Sidebar"]
        Menu["view.Menu"]
        Find["view.FindSidebar"]
        Target["view.Graph (active)"]
    end
    
    subgraph "Display Options"
        Options["_options"]
        Toggle["toggle()"]
    end
    
    subgraph "Navigation"
        Path["_path[]"]
        Push["pushTarget()"]
        Pop["popTarget()"]
    end
    
    View --> Sidebar
    View --> Menu  
    View --> Find
    View --> Target
    View --> Options
    View --> Path
    
    Options --> Toggle
    Path --> Push
    Path --> Pop
```

The controller maintains display preferences, handles menu interactions, manages sidebar content, and coordinates navigation between model components [source/view.js:302-331]().

Sources: [source/view.js:25](), [source/view.js:302-331](), [source/view.js:265-288]()

### Event Handling System

The View controller establishes comprehensive event handling for user interactions:

| Event Type | Handler Method | Purpose |
|------------|----------------|---------|
| Model Properties | `showModelProperties()` | Display model metadata |
| Target Properties | `showTargetProperties()` | Show node/graph details |
| Zoom Controls | `zoomIn()`, `zoomOut()`, `resetZoom()` | View scaling |
| Navigation | `popTarget()` | Breadcrumb navigation |
| Search | `find()` | Node search functionality |
| Options Toggle | `toggle(name)` | Display preference changes |

Event handlers are registered during startup and provide the primary interface for user interactions with the visualization [source/view.js:41-84]().

Sources: [source/view.js:41-84](), [source/view.js:368-378](), [source/view.js:265-288]()

### State Management

The View controller manages application state through several key properties:

- `_model`: Currently loaded model object
- `_path`: Navigation stack for nested views  
- `_options`: Display preferences (weights, attributes, names, direction)
- `_target`: Active graph visualization instance
- `_sidebar`: Current sidebar content

State transitions are coordinated through methods like `_updateTarget()` and `show()` to maintain consistency across the application [source/view.js:493-514]().

Sources: [source/view.js:21-29](), [source/view.js:493-514](), [source/view.js:230-257]()

---

# Page: User Interface Components

# User Interface Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/app.js](source/app.js)
- [source/base.js](source/base.js)
- [source/browser.js](source/browser.js)
- [source/index.html](source/index.html)
- [source/index.js](source/index.js)
- [test/models.js](test/models.js)
- [test/worker.js](test/worker.js)

</details>



This document describes the user interface architecture of Netron, including the Electron desktop application, web browser interface, and the common UI component system. It covers the HTML structure, CSS styling system, and JavaScript classes that manage the user interface across both desktop and web platforms.

For information about the core view controller and model loading workflows, see [Main Application and View Controller](#2.1). For details about the Python-based HTTP server interface, see [Python Server and API](#2.3).

## Application Architecture Overview

Netron provides two primary interface modes: a desktop Electron application and a web browser application, both sharing a common UI component foundation built around `view.View`.

**Desktop Application Architecture**

```mermaid
graph TB
    subgraph "Electron Main Process"
        APP["app.Application"]
        VIEWS["app.ViewCollection"]
        MENU["app.MenuService"]
        CONFIG["app.ConfigurationService"]
    end
    
    subgraph "Renderer Processes"
        VIEW1["app.View (Window 1)"]
        VIEW2["app.View (Window 2)"]
        WEBCONTENTS1["webContents"]
        WEBCONTENTS2["webContents"]
    end
    
    subgraph "Shared UI Layer"
        VIEWJS["view.View"]
        INDEXHTML["index.html"]
        BROWSERJS["browser.Host (desktop mode)"]
    end
    
    APP --> VIEWS
    APP --> MENU
    APP --> CONFIG
    VIEWS --> VIEW1
    VIEWS --> VIEW2
    VIEW1 --> WEBCONTENTS1
    VIEW2 --> WEBCONTENTS2
    WEBCONTENTS1 --> VIEWJS
    WEBCONTENTS2 --> VIEWJS
    VIEWJS --> INDEXHTML
    VIEWJS --> BROWSERJS
    
    VIEW1 -.->|"IPC"| APP
    VIEW2 -.->|"IPC"| APP
```

**Web Application Architecture**

```mermaid
graph TB
    subgraph "Browser Environment"
        WINDOW["window"]
        DOCUMENT["document"]
        INDEXJS["index.js"]
    end
    
    subgraph "Host Layer"
        BROWSERHOST["browser.Host"]
        CONTEXT["browser.Context"]
        FILECONTEXT["browser.BrowserFileContext"]
    end
    
    subgraph "Shared UI Layer"
        VIEWJS["view.View"]
        INDEXHTML["index.html"]
        MODULES["Module System"]
    end
    
    WINDOW --> INDEXJS
    INDEXJS --> MODULES
    MODULES --> VIEWJS
    INDEXJS --> BROWSERHOST
    BROWSERHOST --> CONTEXT
    BROWSERHOST --> FILECONTEXT
    VIEWJS --> INDEXHTML
    BROWSERHOST --> VIEWJS
```

Sources: [source/app.js:13-49](), [source/browser.js:6-37](), [source/index.js:9-43]()

## Desktop Application Structure

The Electron desktop application is managed by three main classes in `app.js`:

### Application Management

The `app.Application` class orchestrates the entire desktop application lifecycle:

- **Window Management**: Creates and manages multiple model viewer windows
- **Menu System**: Builds native application menus with keyboard shortcuts  
- **File Operations**: Handles file opening via dialog, drag-and-drop, and command line
- **Configuration**: Persists user settings and recent files
- **Auto-updater**: Manages application updates in packaged builds

### View Windows

Each model viewer window is represented by an `app.View` instance:

```mermaid
graph LR
    subgraph "app.View"
        WINDOW["BrowserWindow"]
        WEBCONTENTS["webContents"]
        EVENTS["Event System"]
        PROPERTIES["Property Storage"]
    end
    
    subgraph "Renderer Process"
        DESKTOP["desktop.mjs (preload)"]
        INDEXHTML["index.html"]
        VIEWJS["view.View"]
    end
    
    WINDOW --> WEBCONTENTS
    WEBCONTENTS --> DESKTOP
    DESKTOP --> INDEXHTML
    INDEXHTML --> VIEWJS
    EVENTS -.->|"IPC"| VIEWJS
    PROPERTIES -.->|"state sync"| VIEWJS
```

Key responsibilities:
- **Window Configuration**: Sets up Electron BrowserWindow with appropriate options
- **Content Loading**: Loads the main HTML template with security policies
- **State Management**: Tracks window state (minimized, maximized, fullscreen)
- **IPC Communication**: Handles messages between main and renderer processes

### View Collection

The `app.ViewCollection` class manages multiple view windows:

- **View Lifecycle**: Creates, tracks, and destroys view instances
- **Active View Tracking**: Maintains reference to currently focused window
- **Event Coordination**: Broadcasts view state changes to menu system
- **IPC Routing**: Routes renderer process messages to appropriate view instances

Sources: [source/app.js:13-849](), [source/app.js:645-849](), [source/app.js:851-976]()

## Web Application Interface

The browser-based interface provides equivalent functionality through web APIs:

### Browser Host

The `browser.Host` class implements the host interface for web environments:

```mermaid
graph TB
    subgraph "browser.Host"
        INIT["Initialization"]
        TELEMETRY["Telemetry & Analytics"]
        CONSENT["Privacy Consent"]
        CAPABILITIES["Feature Detection"]
    end
    
    subgraph "File Handling"
        FILEPICKER["File Picker Dialog"]
        DRAGDROP["Drag & Drop"]
        URLPARAMS["URL Parameters"]
        GIST["GitHub Gist Loading"]
    end
    
    subgraph "Context Creation"
        BROWSERCTX["browser.Context"]
        FILECTX["browser.BrowserFileContext"]
        FILESTREAM["browser.FileStream"]
    end
    
    INIT --> TELEMETRY
    INIT --> CONSENT
    INIT --> CAPABILITIES
    FILEPICKER --> FILECTX
    DRAGDROP --> FILECTX
    URLPARAMS --> BROWSERCTX
    GIST --> BROWSERCTX
    FILECTX --> FILESTREAM
```

Key features:
- **Progressive Loading**: Chunks large files to avoid memory limits
- **Multiple Sources**: Supports local files, URLs, and GitHub Gists
- **Analytics Integration**: Google Analytics 4 with privacy controls
- **Responsive Design**: Adapts to mobile and desktop viewports

### Context Classes

File access is abstracted through context classes:

- **`browser.Context`**: Remote URL-based model loading
- **`browser.BrowserFileContext`**: Local file system access via File API  
- **`browser.FileStream`**: Chunked reading of large local files

Sources: [source/browser.js:6-600](), [source/browser.js:602-695](), [source/browser.js:697-802](), [source/browser.js:804-842]()

## UI Component Structure

The HTML template in `index.html` defines the core UI structure shared by both desktop and web interfaces:

### Main Layout

```mermaid
graph TB
    subgraph "Document Body"
        TARGET["#target (main canvas area)"]
        SIDEBAR["#sidebar (properties panel)"]
        TOOLBAR["#toolbar (controls)"]
        LOGO["#logo (welcome screen)"]
        MENU["#menu (navigation drawer)"]
        TITLEBAR["titlebar (desktop only)"]
    end
    
    subgraph "CSS State Classes"
        WELCOME[".welcome"]
        DEFAULT[".default"]  
        SPINNER[".spinner"]
        NOTIFICATION[".notification"]
        ALERT[".alert"]
        ABOUT[".about"]
    end
    
    TARGET --> DEFAULT
    SIDEBAR --> DEFAULT
    TOOLBAR --> DEFAULT
    LOGO --> WELCOME
    MENU --> WELCOME
    
    WELCOME -.-> SPINNER
    DEFAULT -.-> NOTIFICATION
    DEFAULT -.-> ALERT
    DEFAULT -.-> ABOUT
```

### Component Details

**Main Canvas (`#target`)**
- Houses the SVG-based graph visualization
- Supports pan, zoom, and selection interactions
- Flexible container that adapts to content size

**Sidebar (`#sidebar`)**  
- Displays model, node, and tensor properties
- Includes documentation viewer and search functionality
- Collapsible with smooth CSS transitions

**Toolbar (`#toolbar`)**
- Zoom controls (in/out buttons)
- Model properties and target selection buttons
- Navigation breadcrumb for nested graphs
- Contextual path display

**Welcome Screen (`#logo`)**
- Application branding and file picker
- Recent files list (desktop only)
- Loading progress indicator

Sources: [source/index.html:304-403](), [source/index.html:307-333](), [source/index.html:334-403](), [source/index.html:404-502]()

## Styling and Theming

The CSS system provides comprehensive theming with dark mode support:

### Theme Architecture

```mermaid
graph LR
    subgraph "Base Styles"
        RESET["CSS Reset"]
        LAYOUT["Layout System"]
        TYPOGRAPHY["Typography"]
    end
    
    subgraph "Component Styles"
        TOOLBAR_CSS["Toolbar Styles"]
        SIDEBAR_CSS["Sidebar Styles"]  
        LOGO_CSS["Logo/Welcome Styles"]
        MENU_CSS["Menu Styles"]
    end
    
    subgraph "Theme Variants"
        LIGHT["Light Theme"]
        DARK["Dark Theme (@media)"]
        MOBILE["Mobile (@media)"]
        REDUCED_MOTION["Reduced Motion (@media)"]
    end
    
    RESET --> TOOLBAR_CSS
    LAYOUT --> SIDEBAR_CSS
    TYPOGRAPHY --> LOGO_CSS
    TOOLBAR_CSS --> LIGHT
    SIDEBAR_CSS --> DARK
    LOGO_CSS --> MOBILE
    MENU_CSS --> REDUCED_MOTION
```

### Key Style Features

**Responsive Design**
- Mobile-first approach with adaptive layouts
- Viewport-based sizing for touch interfaces
- Simplified navigation on small screens

**Dark Mode Support**
- Automatic detection via `@media (prefers-color-scheme: dark)`
- Consistent color palette across all components  
- High contrast ratios for accessibility

**Animation System**
- Smooth transitions for state changes
- Loading spinners and progress indicators
- Respect for user's motion preferences

**Component States**
- Visual feedback for interactive elements
- Hover, focus, and active states
- Loading and error state styling

Sources: [source/index.html:18-302](), [source/index.html:140-185](), [source/index.html:186-198](), [source/index.html:268-301]()

## User Interaction Handling

User interactions are managed through event handling systems in both desktop and web environments:

### Desktop Event Flow

```mermaid
sequenceDiagram
    participant USER as "User"
    participant MAIN as "Main Process"
    participant RENDERER as "Renderer Process"
    participant VIEW as "view.View"
    
    USER->>MAIN: Menu click / File drop
    MAIN->>MAIN: app.Application.execute()
    MAIN->>RENDERER: Send IPC message
    RENDERER->>VIEW: Handle command
    VIEW->>USER: Update UI
    
    USER->>RENDERER: Canvas interaction
    RENDERER->>VIEW: Direct event handling
    VIEW->>MAIN: Update via IPC (if needed)
    MAIN->>MAIN: Update menu state
```

### Web Event Flow

```mermaid
sequenceDiagram
    participant USER as "User"
    participant BROWSER as "Browser"
    participant HOST as "browser.Host"
    participant VIEW as "view.View"
    
    USER->>BROWSER: File drop / Click
    BROWSER->>HOST: DOM event
    HOST->>HOST: Create context
    HOST->>VIEW: Pass model data
    VIEW->>USER: Update UI
    
    USER->>BROWSER: Canvas interaction
    BROWSER->>VIEW: Direct event
    VIEW->>VIEW: Update state
    VIEW->>USER: Visual feedback
```

### Interaction Types

**File Operations**
- Drag-and-drop file loading
- File picker dialog activation  
- URL parameter parsing for remote models

**Navigation**
- Zoom controls (mouse wheel, buttons, keyboard)
- Pan and scroll within large graphs
- Node selection and property inspection

**View Management**
- Sidebar toggle and resize
- Theme switching
- Menu navigation (desktop)

**Keyboard Shortcuts**
- Standard shortcuts (Ctrl+O, Ctrl+F, etc.)
- Platform-specific accelerators
- Accessibility support

Sources: [source/browser.js:180-218](), [source/browser.js:447-512](), [source/app.js:268-285](), [source/index.js:93-121]()

---

# Page: Python Server and API

# Python Server and API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.py](package.py)
- [pyproject.toml](pyproject.toml)
- [source/__init__.py](source/__init__.py)
- [source/message.js](source/message.js)
- [source/onnx.py](source/onnx.py)
- [source/pytorch.py](source/pytorch.py)
- [source/server.py](source/server.py)
- [test/backend.py](test/backend.py)
- [test/measures.py](test/measures.py)

</details>



This page documents the Python server implementation and API of Netron, which allows users to programmatically serve and interact with neural network models. The Python server provides both a command-line interface and a programmable API that can be used within Python applications, Jupyter notebooks, and other environments.

## Overview

The Python implementation enables Netron to be used as a Python package, serving models through a local HTTP server. This functionality complements the desktop and web versions described in [Installation Options](#1.2) and provides an integration point for Python workflows, data science pipelines, and machine learning development environments.

## System Architecture Overview

```mermaid
flowchart TD
    subgraph "Public API Functions"
        start["start(file, address, browse)"]
        serve["serve(file, data, address, browse)"]
        stop["stop(address)"]
        status["status(address)"]
        wait["wait()"]
        widget["widget(address, height)"]
    end

    subgraph "Core Server Classes"
        HTTPServerThread["_HTTPServerThread"]
        ThreadedHTTPServer["_ThreadedHTTPServer"]
        HTTPRequestHandler["_HTTPRequestHandler"]
        ContentProvider["_ContentProvider"]
    end

    subgraph "Model Object Processing"
        openFunc["_open(data)"]
        registry["Model Type Registry"]
        pytorchFactory["pytorch.ModelFactory"]
        onnxFactory["onnx.ModelFactory"] 
        modelToJson["model.to_json()"]
    end

    start --> HTTPServerThread
    serve --> ContentProvider
    serve --> HTTPServerThread
    ContentProvider --> HTTPRequestHandler
    HTTPServerThread --> ThreadedHTTPServer
    ThreadedHTTPServer --> HTTPRequestHandler
    stop --> HTTPServerThread
    widget --> HTTPServerThread
    
    ContentProvider --> openFunc
    openFunc --> registry
    registry --> pytorchFactory
    registry --> onnxFactory
    pytorchFactory --> modelToJson
    onnxFactory --> modelToJson
    modelToJson --> ContentProvider
```

Sources: [source/server.py:235-332](), [source/__init__.py:8-10](), [source/server.py:162-181]()

## Installation and Basic Usage

The Python package can be installed using pip:

```
pip install netron
```

After installation, Netron can be used in several ways:

### Command Line Usage

```bash
# Start Netron with a model file
netron my_model.onnx

# Specify a port
netron my_model.onnx --port 8080

# Verbose output
netron my_model.onnx --verbosity debug
```

### Programmatic Usage

```python
import netron

# Start a server with a model file (opens browser by default)
netron.start('my_model.onnx')

# Serve model without opening browser
netron.start('my_model.onnx', browse=False)

# Specify address and port
netron.start('my_model.onnx', address=('localhost', 8080))

# Wait for user to stop the server (e.g., in scripts)
netron.wait()

# Stop the server programmatically
netron.stop()
```

Sources: [source/server.py:246-332](), [source/__init__.py:1-40](), [README.md:24-25]()

## Server Architecture

The Python server is implemented as a multi-threaded HTTP server that serves both the Netron web interface and the model data. The server architecture follows a modular design pattern with several key components.

## Core Server Classes

```mermaid
classDiagram
    class "_ContentProvider" {
        +data: bytearray
        +base_dir: str
        +base: str
        +identifier: str
        +name: str
        +dir: str
        +__init__(data, path, file, name)
        +read(path): bytes
    }
    
    class "_HTTPRequestHandler" {
        +content: _ContentProvider
        +mime_types: dict
        +do_HEAD()
        +do_GET()
        +log_message(format, *args)
        +_write(status_code, content_type, content)
    }
    
    class "_ThreadedHTTPServer" {
        <<socketserver.ThreadingMixIn>>
        <<http.server.HTTPServer>>
    }
    
    class "_HTTPServerThread" {
        +address: tuple
        +url: str
        +server: _ThreadedHTTPServer
        +terminate_event: threading.Event
        +stop_event: threading.Event
        +daemon: bool
        +run()
        +stop()
        +alive(): bool
    }
    
    "_HTTPServerThread" --> "_ThreadedHTTPServer" : manages
    "_ThreadedHTTPServer" --> "_HTTPRequestHandler" : uses
    "_HTTPRequestHandler" --> "_ContentProvider" : reads from
```

Sources: [source/server.py:23-44](), [source/server.py:46-123](), [source/server.py:124-125](), [source/server.py:127-161]()

### Content Provider

The `_ContentProvider` class manages the model data, handling both file and in-memory sources. It maintains references to the model data and provides a `read` method that serves content to the HTTP request handler.

Key capabilities:
- Serves model data as binary content
- Handles both direct file access and in-memory data
- Maintains model metadata like name and identifier

Sources: [source/server.py:20-42]()

### HTTP Server Implementation

The server uses Python's built-in HTTP server components with threading support:

1. `_HTTPRequestHandler`: Extends `http.server.BaseHTTPRequestHandler` to handle GET and HEAD requests
2. `_ThreadedHTTPServer`: Combines `socketserver.ThreadingMixIn` with `http.server.HTTPServer` for multi-threaded support
3. `_HTTPServerThread`: Manages the server lifecycle in a separate thread

The request handler serves both the Netron web UI files (HTML, JavaScript, CSS) and model data through specific URL routes.

Sources: [source/server.py:44-124](), [source/server.py:126-166]()

## Request Handling Flow

## HTTP Request Processing Flow

```mermaid
sequenceDiagram
    participant Browser
    participant HTTPServerThread as "_HTTPServerThread"
    participant RequestHandler as "_HTTPRequestHandler"
    participant ContentProvider as "_ContentProvider"
    participant FileSystem as "File System"
    
    Browser->>HTTPServerThread: "HTTP GET /index.html"
    HTTPServerThread->>RequestHandler: "handle_request()"
    RequestHandler->>RequestHandler: "do_GET()"
    
    alt "Static Web UI Files (/, *.html, *.js, *.css)"
        RequestHandler->>FileSystem: "read static file"
        FileSystem-->>RequestHandler: "file content"
        Note over RequestHandler: "Inject model metadata into index.html"
        RequestHandler->>RequestHandler: "_write(200, content_type, content)"
    else "Model Data (/data/*)"
        RequestHandler->>ContentProvider: "read(path)"
        ContentProvider->>ContentProvider: "security check & path resolution"
        ContentProvider-->>RequestHandler: "model binary data"
        RequestHandler->>RequestHandler: "_write(200, 'application/octet-stream', data)"
    else "404 Not Found"
        RequestHandler->>RequestHandler: "_write(404, None, None)"
    end
    
    RequestHandler-->>Browser: "HTTP Response"
```

Sources: [source/server.py:67-109](), [source/server.py:35-44]()

## API Functions

The Python API exposes several key functions for controlling the server:

| Function | Description | Parameters |
|----------|-------------|------------|
| `start(file, address, browse, verbosity)` | Start a server for a model file | `file`: Model file path<br>`address`: Host and port tuple<br>`browse`: Open browser<br>`verbosity`: Log level |
| `serve(file, data, address, browse, verbosity)` | Serve a model from file or data | `file`: Model file path<br>`data`: Model binary data<br>`address`: Host and port tuple<br>`browse`: Open browser<br>`verbosity`: Log level |
| `stop(address)` | Stop a running server | `address`: Server address |
| `status(address)` | Check if a server is running | `address`: Server address |
| `wait()` | Wait for all servers to stop | None |
| `widget(address, height)` | Create a Jupyter notebook widget | `address`: Server address<br>`height`: Widget height |

Sources: [source/server.py:246-347](), [source/__init__.py:1-9]()

## In-Memory Model Support

One of the powerful features of the Python API is the ability to serve in-memory model objects directly. The server can handle Python objects like PyTorch models through experimental support:

```mermaid
flowchart LR
    subgraph "In-Memory Model Flow"
        PyTorchModel["PyTorch Model Object"]
        Open["_open()"]
        ModelFactory["ModelFactory.open()"]
        JSON["JSON Representation"]
        Server["HTTP Server"]
        Browser["Browser Visualization"]
        
        PyTorchModel --> Open
        Open --> ModelFactory
        ModelFactory --> JSON
        JSON --> Server
        Server --> Browser
    end
```

When an in-memory model object is provided to `serve()`, the server:
1. Attempts to identify the model type by inspecting the Python object
2. Uses the appropriate model factory to convert the model to a JSON representation
3. Serves this JSON representation to the web UI

Sources: [source/server.py:168-187](), [source/server.py:274-301](), [source/pytorch.py:1-42](), [source/onnx.py:1-43]()

### Model Object Processing System

When an in-memory Python object is passed to `serve()`, the `_open()` function processes it:

```mermaid
flowchart TD
    subgraph "Model Type Detection"
        openFunc["_open(data)"]
        registry["registry = {...}"]
        queue["queue = [data.__class__]"]
        classCheck["Check class hierarchy"]
    end
    
    subgraph "Supported Model Types"
        torchScriptModule["torch.jit._script.ScriptModule → .pytorch"]
        torchGraph["torch.Graph → .pytorch"]
        torchCGraph["torch._C.Graph → .pytorch"] 
        torchModule["torch.nn.modules.module.Module → .pytorch"]
        onnxModel["onnx.onnx_ml_pb2.ModelProto → .onnx"]
    end
    
    subgraph "Model Factory Processing" 
        importModule["importlib.import_module(module_name)"]
        createFactory["module.ModelFactory()"]
        factoryOpen["model_factory.open(data)"]
        modelToJson["model.to_json()"]
    end
    
    openFunc --> registry
    registry --> queue
    queue --> classCheck
    classCheck --> torchScriptModule
    classCheck --> torchGraph
    classCheck --> torchCGraph
    classCheck --> torchModule
    classCheck --> onnxModel
    
    torchScriptModule --> importModule
    onnxModel --> importModule
    importModule --> createFactory
    createFactory --> factoryOpen
    factoryOpen --> modelToJson
```

Sources: [source/server.py:162-181](), [source/pytorch.py:7-23](), [source/onnx.py:9-12]()

## Jupyter Notebook Integration

The Python API includes a special `widget()` function for integrating with Jupyter notebooks:

```python
import netron
import torch

# Start a server with a model
address = netron.start('model.onnx', browse=False)

# Display the model in a notebook
netron.widget(address, height=800)
```

This creates an iframe in the notebook that displays the Netron visualization interface.

Sources: [source/server.py:334-347]()

## Command Line Interface

The Python package also provides a command-line interface through the `__init__.py` file, which parses arguments and starts the appropriate server:

```
usage: netron [-h] [-b] [-p PORT] [--host ADDR] [--verbosity LEVEL] [--version] [MODEL_FILE]

Viewer for neural network, deep learning and machine learning models.

positional arguments:
  MODEL_FILE            model file to serve

optional arguments:
  -h, --help            show this help message and exit
  -b, --browse          launch web browser
  -p, --port PORT       port to serve
  --host ADDR           host to serve
  --verbosity LEVEL     output verbosity (quiet, default, debug)
  --version             print version
```

Sources: [source/__init__.py:11-39]()

## Implementation Details

### Address and Port Management

The `_make_port()` function implements sophisticated port selection logic:

| Priority | Port Selection Strategy | Implementation |
|----------|------------------------|----------------|
| 1 | Try port 8080 | `ports.append(8080)` |
| 2 | Try port 8081 | `ports.append(8081)` |  
| 3 | Try 4 random ports | `rnd.randrange(15000, 25000)` |
| 4 | Let OS assign any port | `ports.append(0)` |

Each port attempt uses `socket.bind()` to test availability before assignment. The `_make_address()` function normalizes address formats to `(host, port)` tuples.

Sources: [source/server.py:206-233](), [source/server.py:195-204]()

### Threading Model

The server uses a `_HTTPServerThread` class to manage each server instance:

| Component | Implementation | Purpose |
|-----------|----------------|---------|
| `daemon = True` | Thread exits with main program | Clean shutdown |
| `terminate_event` | `threading.Event()` | Track thread state |
| `stop_event` | `threading.Event()` | Signal thread to stop |
| `server.timeout = 0.25` | Non-blocking request handling | Responsive shutdown |

The `_threads()` function tracks active server threads, and `wait()` blocks until all threads terminate, with `KeyboardInterrupt` handling for clean Ctrl+C shutdown.

Sources: [source/server.py:127-161](), [source/server.py:183-193](), [source/server.py:254-260]()

### Security Considerations

The server implements path traversal protection in both `_ContentProvider.read()` and `_HTTPRequestHandler.do_GET()`:

```python
# Path traversal protection in _ContentProvider
base_dir = os.path.realpath(self.dir)
filename = os.path.normpath(os.path.realpath(base_dir + "/" + path))
if os.path.commonprefix([base_dir, filename]) == base_dir:
    # Safe to access file
```

Additional security measures:
- MIME type validation through `mime_types` dictionary
- File existence and directory checks 
- URL path sanitization with `urllib.parse.urlparse()`
- Error response handling for invalid requests

Sources: [source/server.py:38-44](), [source/server.py:80-88](), [source/server.py:48-63]()

## Conclusion

The Python Server and API provide a flexible and programmatic way to use Netron's model visualization capabilities within Python workflows. It enables both interactive use and automated integration with machine learning pipelines, offering users multiple options for accessing Netron's functionality.

---

# Page: Python Execution Environment

# Python Execution Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/mlir.js](source/mlir.js)
- [source/python.js](source/python.js)
- [source/pytorch-metadata.json](source/pytorch-metadata.json)
- [source/pytorch.js](source/pytorch.js)
- [source/view.js](source/view.js)
- [test/models.json](test/models.json)
- [tools/pytorch_script.py](tools/pytorch_script.py)

</details>



## Purpose and Scope

The Python Execution Environment is an experimental JavaScript-based Python interpreter that enables Netron to process PyTorch models containing embedded Python code. This system allows the parsing and execution of Python constructs found in serialized PyTorch models, particularly TorchScript models and torch.export formatted models.

For information about the broader PyTorch model loading system, see [Framework-Specific Loaders](#3.3). For details about the HTTP server that serves models, see [Python Server and API](#2.3).

## Architecture Overview

The Python Execution Environment implements a subset of the Python language runtime entirely in JavaScript. It provides Python object model emulation, module registration, and code execution capabilities specifically designed to handle the Python code embedded within PyTorch model files.

### System Components

```mermaid
graph TD
    subgraph "PyTorch Model Loading"
        PyTorchFactory["pytorch.ModelFactory"]
        PyTorchModel["pytorch.Model"]
        PyTorchGraph["pytorch.Graph"]
    end
    
    subgraph "Python Execution Environment"
        PythonExecution["python.Execution"]
        ModuleRegistry["Module Registry"]
        TypeRegistry["Type Registry"]
        AST["AST Parser"]
        Evaluator["Expression Evaluator"]
    end
    
    subgraph "Python Runtime Simulation"
        Builtins["builtins module"]
        TorchModule["torch module"]
        TypingModule["typing module"]
        Collections["collections module"]
        AST_Module["ast module"]
    end
    
    PyTorchFactory --> PythonExecution
    PythonExecution --> ModuleRegistry
    PythonExecution --> TypeRegistry
    PythonExecution --> AST
    PythonExecution --> Evaluator
    
    ModuleRegistry --> Builtins
    ModuleRegistry --> TorchModule
    ModuleRegistry --> TypingModule
    ModuleRegistry --> Collections
    ModuleRegistry --> AST_Module
    
    PythonExecution --> PyTorchModel
    PyTorchModel --> PyTorchGraph
```

**Sources:** [source/python.js:1-50](), [source/pytorch.js:1-50]()

## Core Implementation

### python.Execution Class

The `python.Execution` class serves as the main entry point for Python code execution within Netron. It maintains module and type registries, implements a Python-like object model, and provides execution capabilities for embedded Python constructs.

```mermaid
classDiagram
    class python_Execution {
        +Map _sources
        +Map _events
        +TextDecoder _utf8Decoder
        +Map _unresolved
        +Map _modules
        +Map _registry
        +Object builtins
        +Object typing
        +Object torch
        +Object ast
        +constructor(sources)
        +register(name, module)
        +registerType(name, constructor)
        +registerFunction(name, func)
        +import(name)
        +invoke(name, args)
        +call(target, args)
        +expression(expr, context)
    }
    
    class dict {
        +constructor(items)
        +__contains__(key)
        +__setitem__(key, value)
        +__getitem__(key)
        +__delitem__(key)
        +get(key, defaultValue)
        +setdefault(key, defaultValue)
        +pop(key)
        +items()
        +update(other)
    }
    
    class module {
        +String __name__
        +constructor(name)
    }
    
    python_Execution --> dict : "creates"
    python_Execution --> module : "creates"
```

The execution environment implements custom Python data structures including a `dict` class that extends JavaScript's `Map` with Python dictionary semantics and a `module` class for representing Python modules.

**Sources:** [source/python.js:6-85]()

### Module Registration System

The execution environment pre-registers essential Python modules needed for PyTorch model processing:

```mermaid
graph LR
    subgraph "Core Python Modules"
        Builtins["builtins"]
        Typing["typing"]
        Collections["collections"]
        Copy["copy"]
        AST["ast"]
    end
    
    subgraph "Machine Learning Modules"
        Torch["torch"]
        TorchVision["torchvision"]
        TorchAO["torchao"]
        NumPy["numpy"]
        Pandas["pandas"]
    end
    
    subgraph "Scientific Computing"
        Math["math"]
        Sympy["sympy"]
        SciKit["sklearn"]
    end
    
    subgraph "Utility Modules"
        Pickle["pickle"]
        JobLib["joblib"]
        DateTime["datetime"]
        IO["io"]
    end
    
    PythonExecution --> Builtins
    PythonExecution --> Typing
    PythonExecution --> Collections
    PythonExecution --> Torch
    PythonExecution --> NumPy
    PythonExecution --> Math
```

**Sources:** [source/python.js:124-185]()

### Abstract Syntax Tree Support

The environment includes comprehensive AST node type registration for Python language constructs:

| AST Node Category | Example Types | Purpose |
|-------------------|---------------|----------|
| Expressions | `ast.Name`, `ast.Constant`, `ast.BinOp` | Variable references, literals, operations |
| Statements | `ast.Assign`, `ast.If`, `ast.For` | Assignment, control flow |
| Function/Class | `ast.FunctionDef`, `ast.ClassDef` | Function and class definitions |
| Comprehensions | `ast.ListComp`, `ast.DictComp` | List and dictionary comprehensions |
| Operators | `ast.Add`, `ast.Sub`, `ast.Mult` | Arithmetic and logical operators |

**Sources:** [source/python.js:186-642]()

## Integration with PyTorch Processing

### Model Factory Integration

The Python execution environment integrates with PyTorch model loading through the `pytorch.ModelFactory`:

```mermaid
sequenceDiagram
    participant ModelFactory as "pytorch.ModelFactory"
    participant Container as "pytorch.Container"
    participant PythonExec as "python.Execution"
    participant Model as "pytorch.Model"
    participant Graph as "pytorch.Graph"
    
    ModelFactory->>Container: open(context)
    Container->>PythonExec: create execution environment
    Note over PythonExec: Register modules and types
    Container->>PythonExec: read(metadata)
    PythonExec->>PythonExec: Execute embedded Python code
    Container->>Model: new pytorch.Model(metadata, target)
    Model->>Graph: new pytorch.Graph(execution, metadata, ...)
    Graph->>PythonExec: Access torch objects and values
```

**Sources:** [source/pytorch.js:37-48](), [source/pytorch.js:73-91]()

### TorchScript Processing

For TorchScript models (`torch.jit._script.RecursiveScriptModule`), the environment processes:

- Graph nodes and their operations
- Constant mappings and tensor references  
- Parameter attribute access via `prim::GetAttr` operations
- Value propagation and constant folding

```mermaid
graph TD
    ScriptModule["torch.jit._script.RecursiveScriptModule"]
    Graph["TorchScript Graph"]
    Constants["code_with_constants"]
    ParamNode["param_node()"]
    
    ScriptModule --> Graph
    ScriptModule --> Constants
    Graph --> ParamNode
    
    subgraph "Python Execution Processing"
        GetAttr["prim::GetAttr operations"]
        ValueProp["Value propagation"]
        TensorRef["Tensor references"]
    end
    
    ParamNode --> GetAttr
    GetAttr --> ValueProp
    Constants --> TensorRef
```

**Sources:** [source/pytorch.js:92-212]()

### Torch Export Processing  

For `torch.export.ExportedProgram` models, the environment handles:

- Graph signature mappings (`inputs_to_parameters`, `inputs_to_buffers`)
- State dictionary access for parameters and constants
- Placeholder node processing
- Function call operations

**Sources:** [source/pytorch.js:213-299]()

## Expression Evaluation System

### Core Evaluation Engine

The execution environment implements a Python expression evaluator that handles common Python constructs found in serialized models:

```mermaid
flowchart TD
    Expression["Python Expression"]
    
    Expression --> Literal["Literal Values"]
    Expression --> BinOp["Binary Operations"]  
    Expression --> UnaryOp["Unary Operations"]
    Expression --> Call["Function Calls"]
    Expression --> Attribute["Attribute Access"]
    Expression --> Subscript["Subscript Operations"]
    
    Literal --> Numbers["Numbers"]
    Literal --> Strings["Strings"] 
    Literal --> Booleans["Booleans"]
    Literal --> Lists["Lists"]
    Literal --> Dicts["Dictionaries"]
    
    BinOp --> Arithmetic["+ - * / // %"]
    BinOp --> Comparison["< > <= >= == !="]
    BinOp --> Logical["and or"]
    
    Call --> BuiltinFunc["Builtin Functions"]
    Call --> ModuleFunc["Module Functions"]
    Call --> TypeConst["Type Constructors"]
```

**Sources:** [source/python.js:2000-3000]() (approximate range for expression evaluation logic)

### Error Handling and Limitations

The execution environment includes error handling for unsupported constructs and maintains awareness of its experimental status:

- Unresolved type names trigger error callbacks to the containing context
- Complex Python constructs may fall back to simplified representations
- Dynamic imports and advanced metaprogramming are not supported

**Sources:** [source/pytorch.js:40-42]()

## Experimental Status and Limitations

The Python Execution Environment is marked as experimental and has several important limitations:

| Limitation | Impact | Workaround |
|------------|---------|------------|
| Subset implementation | Not all Python features supported | Focus on common PyTorch patterns |
| No dynamic imports | Cannot load arbitrary modules | Pre-register required modules |
| Limited metaprogramming | Advanced Python features unavailable | Use simplified representations |
| JavaScript host constraints | Memory and performance limitations | Optimize for model loading use cases |

The system is specifically designed for the constrained use case of processing serialized PyTorch models rather than general Python code execution.

**Sources:** [source/python.js:2-3](), [source/pytorch.js:44-46]()

---

# Page: Model Loading System

# Model Loading System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/coreml.js](source/coreml.js)
- [source/keras.js](source/keras.js)
- [source/mlir.js](source/mlir.js)
- [source/mxnet.js](source/mxnet.js)
- [source/onnx.js](source/onnx.js)
- [source/openvino.js](source/openvino.js)
- [source/paddle.js](source/paddle.js)
- [source/python.js](source/python.js)
- [source/pytorch-metadata.json](source/pytorch-metadata.json)
- [source/pytorch.js](source/pytorch.js)
- [source/tf.js](source/tf.js)
- [source/view.js](source/view.js)
- [test/models.json](test/models.json)
- [tools/pytorch_script.py](tools/pytorch_script.py)

</details>



The Model Loading System is responsible for identifying, loading, and parsing machine learning model files across different frameworks and formats. It provides a unified interface for handling over 20 different ML model formats including PyTorch, ONNX, TensorFlow, Keras, and many others.

For information about the core data structures used to represent loaded models, see [Core Data Structures](#3.2). For details about framework-specific implementations, see [Framework-Specific Loaders](#3.3).

## Architecture Overview

The Model Loading System follows a factory pattern where each supported format has its own `ModelFactory` implementation. The system uses a two-phase approach: format identification (`match`) followed by model loading (`open`).

```mermaid
graph TB
    subgraph "Model Loading Flow"
        User[User] --> |"file"| View[view.View]
        View --> |"context"| MFS[view.ModelFactoryService]
        MFS --> |"match()"| Factories[ModelFactory instances]
        Factories --> |"format match"| MFS
        MFS --> |"open()"| Factory[Selected ModelFactory]
        Factory --> |"Model"| View
        View --> |"Graph"| Renderer[Graph Renderer]
    end
    
    subgraph "ModelFactory Implementations"
        PytorchFactory[pytorch.ModelFactory]
        OnnxFactory[onnx.ModelFactory]
        TfFactory[tf.ModelFactory]
        KerasFactory[keras.ModelFactory]
        Other[15+ Other Factories]
    end
    
    Factories -.-> PytorchFactory
    Factories -.-> OnnxFactory
    Factories -.-> TfFactory
    Factories -.-> KerasFactory
    Factories -.-> Other
```

Sources: [source/view.js:27-28](), [source/view.js:417](), [source/view.js:424](), [source/pytorch.js:11-49](), [source/onnx.js:6-46](), [source/tf.js:10-234]()

## ModelFactoryService

The `view.ModelFactoryService` acts as the central coordinator for all model loading operations. It maintains a registry of format-specific factories and orchestrates the format detection and loading process.

### Format Detection Process

```mermaid
sequenceDiagram
    participant User
    participant View as view.View
    participant MFS as ModelFactoryService
    participant Factory1 as pytorch.ModelFactory
    participant Factory2 as onnx.ModelFactory
    participant FactoryN as Other Factories
    
    User->>View: "open(file)"
    View->>MFS: "accept(file, size)"
    
    loop For each registered factory
        MFS->>Factory1: "match(context)"
        Factory1-->>MFS: "match result / null"
        MFS->>Factory2: "match(context)"
        Factory2-->>MFS: "match result / null"
        MFS->>FactoryN: "match(context)"
        FactoryN-->>MFS: "match result / null"
    end
    
    MFS-->>View: "format supported / unsupported"
    
    Note over User,FactoryN: If format supported, proceed to loading
    
    View->>MFS: "open(context)"
    MFS->>Factory1: "open(context)"
    Factory1->>Factory1: "parse model"
    Factory1-->>MFS: "Model instance"
    MFS-->>View: "Model instance"
```

Sources: [source/view.js:417](), [source/view.js:420-452]()

### Context Object

The loading system uses a `context` object to encapsulate file information and provide utilities for format detection:

| Property | Type | Purpose |
|----------|------|---------|
| `identifier` | string | File name/path |
| `stream` | Stream | File content stream |
| `type` | string | Detected format type |
| `value` | any | Format-specific parsed data |

Sources: [source/pytorch.js:13-19](), [source/onnx.js:8-34]()

## Format Matching Strategies

Different model formats use various strategies for identification:

### File Extension Based
```javascript
// OpenVINO XML format detection
const tags = await context.tags('xml');
if (tags.has('net')) {
    return context.set('openvino.xml');
}
```

### Binary Signature Based  
```javascript
// Core ML binary signature detection
const signature = [0x12, 0x01, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00];
if (stream.peek(signature.length).every((value, index) => value === signature[index])) {
    return context.set('coreml.pb');
}
```

### Content Structure Based
```javascript
// PyTorch container detection
const container = await pytorch.Container.open(context);
if (container) {
    return context.set(container.type, container);
}
```

Sources: [source/openvino.js:91-95](), [source/coreml.js:13-22](), [source/pytorch.js:14-18]()

## Model Factory Interface

Each format implements a consistent `ModelFactory` interface:

```mermaid
classDiagram
    class ModelFactory {
        <<interface>>
        +match(context) Promise~Context~
        +open(context) Promise~Model~
        +filter(context, match) boolean
    }
    
    class PytorchModelFactory {
        +match(context) Promise~Context~
        +open(context) Promise~Model~
        +filter(context, match) boolean
    }
    
    class OnnxModelFactory {
        +match(context) Promise~Context~  
        +open(context) Promise~Model~
        +filter(context, match) boolean
    }
    
    class TensorFlowModelFactory {
        +match(context) Promise~Context~
        +open(context) Promise~Model~
        +filter(context, match) boolean
    }
    
    ModelFactory <|-- PytorchModelFactory
    ModelFactory <|-- OnnxModelFactory  
    ModelFactory <|-- TensorFlowModelFactory
```

### Key Methods

- **`match(context)`**: Determines if the factory can handle the given file format
- **`open(context)`**: Creates a Model instance from the parsed content
- **`filter(context, match)`**: Resolves conflicts when multiple formats match

Sources: [source/pytorch.js:11-49](), [source/onnx.js:6-46](), [source/tf.js:10-244]()

## Container Format Support

The system supports various container and archive formats that may contain models:

### Archive Types
- **ZIP archives**: Extracted and contents analyzed
- **TAR archives**: Both compressed and uncompressed  
- **HDF5 files**: Hierarchical data format (Keras weights)
- **Protocol Buffers**: Binary and text formats

### Multi-file Models
Many formats consist of multiple files that must be loaded together:

```mermaid
graph LR
    subgraph "TensorFlow SavedModel"
        SM[saved_model.pb]
        V[variables/]
        A[assets/]
    end
    
    subgraph "PyTorch Model"  
        PT[model.pt]
        CODE[code/]
        DATA[data/]
    end
    
    subgraph "OpenVINO Model"
        XML[model.xml]
        BIN[model.bin]
    end
    
    subgraph "Keras Model"
        JSON[model.json] 
        H5[weights.h5]
    end
```

Sources: [source/tf.js:252-264](), [source/pytorch.js:44-48](), [source/openvino.js:102-131](), [source/keras.js:66-77]()

## Error Handling and Validation

The loading system includes comprehensive error handling:

### Format Validation
```javascript
try {
    const reader = await context.read('protobuf.binary');
    model = coreml.proto.Model.decode(reader);
} catch (error) {
    const message = error && error.message ? error.message : error.toString();
    throw new coreml.Error(`File format is not coreml.Model (${message.replace(/\.$/, '')}).`);
}
```

### Error Recovery
The system attempts graceful degradation when encountering issues:
- Partial model loading when some components are missing
- Fallback format detection when primary methods fail
- Warning generation for non-critical parsing errors

Sources: [source/coreml.js:90-96](), [source/view.js:380-414]()

## Test Model Coverage

The system maintains an extensive test suite covering format variations:

```mermaid
pie title "Test Model Distribution"
    "PyTorch" : 150
    "ONNX" : 100  
    "TensorFlow" : 80
    "Keras" : 60
    "Caffe" : 90
    "Other Formats" : 120
```

The test models include various scenarios:
- Valid models for format verification
- Invalid/corrupted files for error handling
- Edge cases and format variations
- Quantized and specialized model types

Sources: [test/models.json:1-10]()

---

# Page: Model Factory Architecture

# Model Factory Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/coreml.js](source/coreml.js)
- [source/keras.js](source/keras.js)
- [source/mxnet.js](source/mxnet.js)
- [source/onnx.js](source/onnx.js)
- [source/openvino.js](source/openvino.js)
- [source/paddle.js](source/paddle.js)
- [source/tf.js](source/tf.js)

</details>



This document explains the architecture of the Model Factory system in Netron, which is responsible for detecting, loading, and parsing various neural network model formats. This architecture enables Netron to support a wide range of model formats with a pluggable, extensible design.

For information about how specific model data structures are represented after loading, see [Core Data Structures](#3.2).

## Overview

Netron uses a ModelFactory pattern to handle the detection and loading of various neural network model formats. Each supported format has its own `ModelFactory` class that implements a consistent interface for format recognition and parsing. This design enables Netron to support 20+ model formats through a unified architecture.

The ModelFactory pattern provides format-agnostic model loading through three core methods:
- `match(context)` - Format detection and identification
- `open(context)` - Model parsing and loading  
- `filter(context, match)` - Optional match filtering

**ModelFactory Architecture Overview**
```mermaid
graph TD
    subgraph "Core ModelFactory Pattern"
        Context["context"] --> match["match(context)"]
        match -->|"format detected"| open["open(context)"]
        open --> Model["Model instance"]
        
        subgraph "Concrete ModelFactory Classes"
            onnxModelFactory["onnx.ModelFactory"]
            tfModelFactory["tf.ModelFactory"] 
            kerasModelFactory["keras.ModelFactory"]
            openvinoModelFactory["openvino.ModelFactory"]
            coremlModelFactory["coreml.ModelFactory"]
            paddleModelFactory["paddle.ModelFactory"]
            mxnetModelFactory["mxnet.ModelFactory"]
        end
        
        match --> onnxModelFactory
        match --> tfModelFactory
        match --> kerasModelFactory
        match --> openvinoModelFactory
        match --> coremlModelFactory
        match --> paddleModelFactory
        match --> mxnetModelFactory
    end
```

Sources: [source/onnx.js:6-46](), [source/tf.js:10-244](), [source/keras.js:8-77](), [source/openvino.js:4-101](), [source/coreml.js:6-82](), [source/paddle.js:9-57](), [source/mxnet.js:6-27]().

## Key Components

### ModelFactory Interface

Each model format implements a ModelFactory class with three standard methods:

1. **`async match(context)`**: Examines the file to determine if it matches the expected format. Returns a `context` object with the detected type, or `null` if no match.

2. **`async open(context)`**: Loads and parses the file into a model representation. Returns a Model instance with the parsed content.

3. **`filter(context, match)`**: (Optional) Determines if this factory should handle a specific match when multiple formats might apply to the same file.

**ModelFactory Method Signatures**
```mermaid
classDiagram
    class ModelFactory {
        +match(context) Promise~Context|null~
        +open(context) Promise~Model~
        +filter(context, match) boolean
    }
    
    class Context {
        +identifier string
        +type string  
        +stream Stream
        +set(type, value) Context
        +peek(format) Promise~any~
        +tags(format) Promise~Map~
        +read(format) Promise~Reader~
        +fetch(path) Promise~Context~
    }
    
    class Model {
        +format string
        +modules Graph[]
        +metadata Argument[]
    }
    
    ModelFactory --> Context : uses
    ModelFactory --> Model : creates
```

### Context Object

The Context object acts as a mediator between the model file and the ModelFactory implementations. It provides methods for:

- Accessing file content and metadata
- Examining the file without loading the entire content
- Setting the detected type when a match is found
- Fetching related files (like weights files for a model definition)

### Common Model Representation

After loading, all formats are converted to a common internal representation with consistent interfaces for:

- Models
- Graphs
- Nodes
- Tensors
- Types

This uniform representation allows the visualization system to work consistently across formats.

```mermaid
classDiagram
    class ModelFactory {
        +match(context): Promise<Context>
        +open(context): Promise<Model>
        +filter(context, type): boolean
    }
    
    class Context {
        +identifier: string
        +type: string
        +stream: Stream
        +set(type, value): Context
        +read(type): Promise<Reader>
        +peek(type): Promise<any>
        +metadata(name): Promise<Map>
        +require(path): Promise<any>
        +fetch(identifier): Promise<Context>
    }
    
    class Model {
        +format: string
        +producer: string
        +graphs: Graph[]
        +metadata: Argument[]
    }
    
    class Graph {
        +name: string
        +nodes: Node[]
        +inputs: Argument[]
        +outputs: Argument[]
    }
    
    ModelFactory --> Context: uses
    ModelFactory --> Model: creates
    Model *-- Graph: contains
```

Sources: [source/onnx.js:6-41](), [source/tf.js:10-244](), [source/keras.js:8-77](), [source/openvino.js:4-101](), [source/coreml.js:6-82]().

## ModelFactory Workflow Implementation

The ModelFactory system follows a standardized workflow implemented across all format loaders:

### Detection Phase
1. **Context Creation**: File stream and metadata are wrapped in a `context` object
2. **Factory Iteration**: Each ModelFactory's `match(context)` method is called sequentially  
3. **Format Identification**: First successful match claims the format via `context.set(type, reader)`
4. **Match Filtering**: Optional `filter(context, match)` prevents duplicate processing

### Loading Phase  
1. **Factory Selection**: Matched factory's `open(context)` method is invoked
2. **Content Reading**: Factory reads format-specific content via `context.read()` or `context.peek()`
3. **Model Construction**: Factory creates Model instance with parsed data
4. **Metadata Integration**: Format metadata is loaded via `context.metadata()`

**ModelFactory Workflow Sequence**
```mermaid
sequenceDiagram
    participant ModelFactoryService
    participant onnxModelFactory as "onnx.ModelFactory"
    participant tfModelFactory as "tf.ModelFactory" 
    participant context
    participant onnxModel as "onnx.Model"
    
    ModelFactoryService->>onnxModelFactory: match(context)
    onnxModelFactory->>context: peek('pb')
    context-->>onnxModelFactory: protobuf tags
    onnxModelFactory->>context: set('onnx.pb', reader)
    onnxModelFactory-->>ModelFactoryService: context with match
    
    alt Match Found
        ModelFactoryService->>onnxModelFactory: open(context)
        onnxModelFactory->>context: read('protobuf.binary') 
        context-->>onnxModelFactory: binary reader
        onnxModelFactory->>onnxModel: new onnx.Model(metadata, target)
        onnxModel-->>onnxModelFactory: model instance
        onnxModelFactory-->>ModelFactoryService: onnx.Model
    else No Match - Try Next
        ModelFactoryService->>tfModelFactory: match(context)
        tfModelFactory->>context: tags('pb')
        Note over tfModelFactory: Check TF signatures...
    end
```

Sources: [source/onnx.js:36-41](), [source/tf.js:246-607](), [source/keras.js:79-511](), [source/openvino.js:102-226]().

## Format-Specific Detection Logic

Each ModelFactory implementation uses distinct detection strategies in their `match()` method:

### ONNX ModelFactory Detection
The `onnx.ModelFactory.match()` method uses a multi-stage detection approach:
- Excludes specific extensions first (saved_model.pb, predict_net.pb)
- Tries multiple readers: `onnx.OrtReader`, `onnx.ProtoReader`, `onnx.TextReader`, `onnx.JsonReader`, `onnx.PickleReader`, `onnx.DataReader`, `onnx.MetaReader`
- Each reader validates format-specific signatures

### TensorFlow ModelFactory Detection  
The `tf.ModelFactory.match()` method handles multiple TensorFlow variants:
- Protobuf tag analysis for SavedModel, GraphDef, MetaGraphDef detection
- Complex signature matching using nested protobuf field validation
- JSON format detection for TensorFlow.js models
- Bundle and checkpoint file detection via magic signatures

### Keras ModelFactory Detection
The `keras.ModelFactory.match()` method supports diverse Keras formats:
- HDF5 format detection via `context.peek('hdf5')` 
- JSON configuration validation with `model_config` or `class_name` fields
- TensorFlow.js container detection via `tfjs.Container.open()`
- NumPy archive format detection with layer structure patterns

### OpenVINO ModelFactory Detection
The `openvino.ModelFactory.match()` method uses binary analysis:
- Binary file validation with exclusion patterns for other formats
- Float32/Float16/Int32 array validation for weight files
- XML tag detection for `<net>` elements in IR files

**Format Detection Decision Tree**
```mermaid
graph TD
    match["match(context)"] --> identifier["context.identifier"]
    match --> stream["context.stream"]
    
    identifier --> extensionCheck["Extension Check"]
    stream --> signatureCheck["Signature Check"] 
    stream --> contentPeek["Content Peek"]
    
    extensionCheck --> onnxExt[".onnx, .pb, .pbtxt"]
    extensionCheck --> tfExt[".pb, .meta, .json"]  
    extensionCheck --> kerasExt[".h5, .json"]
    extensionCheck --> openvinoExt[".bin, .xml"]
    
    signatureCheck --> protoSig["Protobuf Tags"]
    signatureCheck --> fbSig["FlatBuffer Magic"]
    signatureCheck --> hdf5Sig["HDF5 Signature"]
    
    contentPeek --> contextTags["context.tags()"]
    contentPeek --> contextPeek["context.peek()"]
    
    contextTags --> protoTags["pb/pbtxt tags"]
    contextPeek --> jsonObj["JSON object structure"]
    contextPeek --> hdf5Group["HDF5 group structure"]
    
    onnxExt --> onnxReaders["onnx.OrtReader, onnx.ProtoReader, etc."]
    tfExt --> tfSignatures["SavedModel/GraphDef/MetaGraphDef signatures"]
    kerasExt --> kerasValidation["model_config/class_name validation"]
    openvinoExt --> openvinoValidation["Binary weight validation"]
```

Sources: [source/onnx.js:8-34](), [source/tf.js:12-233](), [source/keras.js:10-64](), [source/openvino.js:6-95](), [source/coreml.js:8-74]().

## Filter Method Implementation

The `filter(context, match)` method prevents duplicate processing when multiple files belong to the same model or when format signatures overlap:

### ONNX Filter Logic
```javascript
filter(context, match) {
    return context.type !== 'onnx.proto' || 
           (match.type !== 'onnx.data' && 
            match.type !== 'onnx.meta' && 
            match.type !== 'dot');
}
```

### TensorFlow Filter Logic  
```javascript
filter(context, match) {
    if (context.type === 'tf.bundle' && match.type === 'tf.data') {
        return false;
    }
    if ((context.type === 'tf.json' || context.type === 'tf.json.gz') && 
        match.type === 'tf.tfjs.weights') {
        return false;
    }
    return true;
}
```

### Keras Filter Logic
```javascript
filter(context, match) {
    if (context.type === 'keras.metadata.json' && 
        (match.type === 'keras.config.json' || 
         match.type === 'keras.model.weights.h5' || 
         match.type === 'keras.model.weights.npz')) {
        return false;
    }
    if (context.type === 'keras.config.json' && 
        (match.type === 'keras.model.weights.h5' || 
         match.type === 'keras.model.weights.npz')) {
        return false;
    }
    return true;
}
```

The filter method is critical for handling multi-file model formats where:
- Model definition and weights are in separate files  
- Multiple format variants might match the same content
- Primary format files should take precedence over auxiliary files

Sources: [source/onnx.js:43-45](), [source/tf.js:236-244](), [source/keras.js:66-77](), [source/openvino.js:98-100](), [source/coreml.js:77-82]().

## Implementing New ModelFactory Classes

The ModelFactory architecture enables straightforward addition of new format support through a standardized implementation pattern.

### ModelFactory Template Structure

A new format implementation follows this structure:
```javascript
const newformat = {};

newformat.ModelFactory = class {
    async match(context) {
        // Format detection logic
        const identifier = context.identifier;
        const extension = identifier.split('.').pop().toLowerCase();
        
        if (extension === 'newext') {
            const tags = await context.tags('format-type');
            if (tags.has('expected-tag')) {
                return context.set('newformat.type');
            }
        }
        return null;
    }

    async open(context) {
        // Load format-specific protobuf/schema
        newformat.proto = await context.require('./newformat-proto');
        
        // Load metadata
        const metadata = await context.metadata('newformat-metadata.json');
        
        // Parse content  
        const reader = await context.read('format-reader-type');
        const parsed_content = newformat.proto.Model.decode(reader);
        
        // Create model instance
        return new newformat.Model(metadata, parsed_content);
    }
    
    filter(context, match) {
        // Optional filtering logic
        return context.type !== 'newformat.main' || match.type !== 'newformat.auxiliary';
    }
};
```

### Required Implementation Components

**Core Classes to Implement**
```mermaid
classDiagram
    class newformatModelFactory {
        +match(context) Promise~Context~
        +open(context) Promise~newformatModel~
        +filter(context, match) boolean
    }
    
    class newformatModel {
        +format string
        +modules newformatGraph[]
        +metadata Argument[]
    }
    
    class newformatGraph {
        +name string
        +nodes newformatNode[]
        +inputs Argument[]
        +outputs Argument[]
    }
    
    class newformatNode {
        +type Object
        +name string
        +inputs Argument[]
        +outputs Argument[]
        +attributes Argument[]
    }
    
    class newformatTensor {
        +type newformatTensorType
        +values any
        +encoding string
    }
    
    newformatModelFactory --> newformatModel : creates
    newformatModel *-- newformatGraph : contains
    newformatGraph *-- newformatNode : contains
    newformatNode --> newformatTensor : references
```

### Integration Requirements

**Required Files for New Format**
```mermaid
graph TD
    sourceFiles["Source Files"] --> modelFactory["newformat.js<br/>ModelFactory implementation"]
    sourceFiles --> protoSchema["newformat-proto.js<br/>Protobuf/schema definitions"]
    sourceFiles --> metadata["newformat-metadata.json<br/>Operation definitions"]
    
    testFiles["Test Files"] --> testModels["test/models/newformat/<br/>Sample model files"]
    testFiles --> testSpecs["test/newformat.js<br/>Test specifications"]
    
    modelFactory --> matchMethod["match() - Format detection"]
    modelFactory --> openMethod["open() - Model loading"]
    modelFactory --> filterMethod["filter() - Optional filtering"]
    
    protoSchema --> messageClasses["Protobuf message classes"]
    protoSchema --> enumDefinitions["Enum definitions"]
    
    metadata --> operatorDefs["Operator definitions"]
    metadata --> attributeDefs["Attribute definitions"]
    metadata --> typeDefs["Type definitions"]
```

The implementation pattern ensures consistency across all format loaders while allowing format-specific optimizations and features.

Sources: All ModelFactory implementations demonstrate this pattern: [source/onnx.js:6-41](), [source/tf.js:10-244](), [source/keras.js:8-77](), [source/openvino.js:4-101](), [source/coreml.js:6-82](), [source/paddle.js:9-57](), [source/mxnet.js:6-28]().

## Multi-File Model Loading

Many formats split model architecture and weights across multiple files. ModelFactory implementations handle this through `context.fetch()` calls and format-specific loading logic:

### TensorFlow SavedModel Loading
The `tf.ModelFactory.open()` method handles complex multi-file structures:
```javascript
// In openSavedModel function
const identifier = 'variables/variables.index';
const content = await context.fetch(identifier);
const bundle = await tf.TensorBundle.open(stream, identifier, context);
```

### Keras Multi-File Loading  
The `keras.ModelFactory.open()` method coordinates config and weights:
```javascript
// Request weights from multiple sources
const formats = [
    ['model.weights.h5', 'hdf5', read_weights_hdf5],
    ['model.weights.npz', 'npz', read_weights_numpy],
];
for (const [name, type, callback] of formats) {
    const content = await context.fetch(name);
    const obj = await content.peek(type);
}
```

### PaddlePaddle Parameter Loading
The `paddle.ModelFactory.open()` method handles separate param files:
```javascript  
// For .pdmodel files, load corresponding .pdiparams
const name = `${base}.pdiparams`;
const content = await context.fetch(name);
const params = loadParams(content.stream);
```

### OpenVINO IR Loading
The `openvino.ModelFactory.open()` method loads .xml and .bin pairs:
```javascript
// Load weights file for XML model
const file = `${base}.bin`;
const content = await context.fetch(file);
bin = content.stream.peek();
```

**Multi-File Loading Pattern**
```mermaid
graph TD
    openMethod["factory.open(context)"] --> checkFormat["Check Format Type"]
    
    checkFormat --> singleFile["Single File Format"]
    checkFormat --> multiFile["Multi-File Format"]
    
    singleFile --> parseContent["Parse Content Directly"]
    
    multiFile --> identifyFiles["Identify Related Files"]
    identifyFiles --> fetchFiles["context.fetch() Related Files"]
    fetchFiles --> loadDefinition["Load Model Definition"]
    fetchFiles --> loadWeights["Load Weight Files"]
    
    loadDefinition --> combineContent["Combine Definition + Weights"]
    loadWeights --> combineContent
    
    parseContent --> createModel["new Format.Model()"]
    combineContent --> createModel
    
    subgraph "File Patterns"
        tfPattern["TF: saved_model.pb + variables/*"]
        kerasPattern["Keras: config.json + model.weights.h5"]
        paddlePattern["PaddlePaddle: model.pdmodel + model.pdiparams"] 
        openvinoPattern["OpenVINO: model.xml + model.bin"]
    end
```

Sources: [source/tf.js:246-607](), [source/keras.js:194-217](), [source/paddle.js:225-259](), [source/openvino.js:108-126]().

## ModelFactory Implementation Comparison

Each ModelFactory implements the standard interface but uses format-specific detection and loading strategies:

| Format | ModelFactory Class | Detection Strategy | Format Variants | Multi-File Pattern |
|--------|-------------------|-------------------|-----------------|-------------------|
| ONNX | `onnx.ModelFactory` | Multiple readers + protobuf tags | `.onnx`, `.pb`, `.pbtxt` | Model + external data |
| TensorFlow | `tf.ModelFactory` | Protobuf signature analysis | SavedModel, GraphDef, MetaGraphDef | `.pb` + `variables/` |
| Keras | `keras.ModelFactory` | HDF5/JSON structure validation | `.h5`, `.json`, `.npz` | Config + weights files |
| OpenVINO | `openvino.ModelFactory` | XML tags + binary validation | `.xml` + `.bin` | IR definition + weights |
| CoreML | `coreml.ModelFactory` | Protobuf tags + package detection | `.pb`, `.mlmodel` | Model + weight blobs |
| PaddlePaddle | `paddle.ModelFactory` | Protobuf + pickle detection | `.pdmodel`, `.pdiparams` | Model + param files |
| MXNet | `mxnet.ModelFactory` | JSON structure + binary signature | `.json`, `.params` | Symbol + parameter files |

### Detection Method Analysis

**Signature-Based Detection**
```mermaid
graph LR
    contextStream["context.stream"] --> peek["stream.peek()"]
    peek --> signature["Binary Signature Check"]
    
    signature --> onnxSig["ONNX: Multiple reader validation"]
    signature --> tfSig["TF: Protobuf tag analysis"] 
    signature --> mxnetSig["MXNet: 0x12010000... signature"]
    signature --> openvinoSig["OpenVINO: Float validation"]
    
    contextPeek["context.peek()"] --> jsonCheck["JSON Structure"]
    contextPeek --> hdf5Check["HDF5 Group Structure"] 
    contextPeek --> protoCheck["Protobuf Content"]
    
    jsonCheck --> kerasJSON["Keras: model_config validation"]
    jsonCheck --> tfJSON["TF: modelTopology validation"]
    hdf5Check --> kerasHDF5["Keras: HDF5 attributes"]
    protoCheck --> coremlProto["CoreML: specification validation"]
```

### Loading Method Analysis  

**Common Loading Patterns**
```mermaid
graph TD
    openContext["open(context)"] --> metadata["await context.metadata()"]
    openContext --> reader["await context.read()"]
    openContext --> proto["await context.require('./format-proto')"]
    
    metadata --> formatMetadata["format-metadata.json"]
    reader --> binaryReader["protobuf.binary"]
    reader --> textReader["protobuf.text"] 
    reader --> jsonReader["json"]
    proto --> protoClasses["Protobuf message classes"]
    
    formatMetadata --> modelConstruction["new Format.Model()"]
    binaryReader --> modelConstruction
    textReader --> modelConstruction
    jsonReader --> modelConstruction
    protoClasses --> modelConstruction
    
    modelConstruction --> onnxModel["onnx.Model(metadata, target)"]
    modelConstruction --> tfModel["tf.Model(metadata, saved_model, format, producer)"]
    modelConstruction --> kerasModel["keras.Model(metadata, format, producer, backend, config, weights)"]
```

Each ModelFactory follows this pattern but adapts the specific loading logic to handle format-specific serialization (protobuf, FlatBuffers, HDF5, JSON, pickle).

Sources: [source/onnx.js:6-41](), [source/tf.js:10-244](), [source/keras.js:8-77](), [source/openvino.js:4-101](), [source/coreml.js:6-82](), [source/paddle.js:9-57](), [source/mxnet.js:6-28]().

## System Integration and Extension Points

The ModelFactory system integrates with the broader Netron application through several extension points:

1. **Format Metadata**: JSON files define the operations, attributes, and documentation for each format
2. **Custom Type Systems**: Each format can define custom type handling
3. **Format-Specific Visualization**: Special handling for format-specific node attributes

These extension points make the system highly adaptable to new and evolving model formats.

```mermaid
graph TD
    subgraph "Netron System Integration"
        ModelFactory["ModelFactory System"] --> FormatDetection["Format Detection"]
        ModelFactory --> ModelLoading["Model Loading"]
        
        FormatDetection --> CommonModel["Common Model Representation"]
        ModelLoading --> CommonModel
        
        CommonModel --> Visualization["Visualization System"]
        
        Metadata["Format Metadata JSON"] --> ModelLoading
        TypeSystems["Format-Specific Type Systems"] --> ModelLoading
        CustomVisualization["Format-Specific Visualization"] --> Visualization
    end
```

Sources: Integration points visible across [source/onnx.js](). [source/tf.js](). [source/keras.js](). [source/tflite.js](). [source/coreml.js]() and metadata files like [source/ncnn-metadata.json](). [source/om-metadata.json](). [source/mnn-metadata.json]().

## Conclusion

The ModelFactory architecture in Netron demonstrates a flexible, extensible approach to supporting diverse ML model formats. Key strengths include:

1. **Pluggable design** for easy addition of new formats
2. **Early detection** to efficiently identify formats without loading the entire model
3. **Unified representation** that standardizes diverse formats for visualization
4. **Multi-file support** for formats that separate model definitions and weights
5. **Format-specific optimizations** while maintaining a consistent interface

This architecture has enabled Netron to support dozens of model formats while maintaining a consistent visualization experience, making it a valuable tool for the machine learning community.

---

# Page: Core Data Structures

# Core Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/circle.js](source/circle.js)
- [source/coreml.js](source/coreml.js)
- [source/dlc.js](source/dlc.js)
- [source/keras.js](source/keras.js)
- [source/mnn.js](source/mnn.js)
- [source/mslite.js](source/mslite.js)
- [source/mxnet.js](source/mxnet.js)
- [source/onnx.js](source/onnx.js)
- [source/openvino.js](source/openvino.js)
- [source/paddle.js](source/paddle.js)
- [source/tf.js](source/tf.js)
- [source/tflite.js](source/tflite.js)

</details>



This document describes the common internal representation used by Netron to represent neural network models across all supported ML frameworks. These data structures form the unified abstraction layer that enables consistent visualization and inspection regardless of the original model format.

For information about how models are loaded and converted to these structures, see [Model Factory Architecture](#3.1). For details on framework-specific parsing, see [Framework-Specific Loaders](#3.3).

## Common Internal Representation

Netron converts all supported model formats into a consistent set of core data structures. This unified representation enables the same visualization engine to work with models from PyTorch, TensorFlow, ONNX, Keras, and dozens of other frameworks.

### Class Hierarchy Overview

```mermaid
classDiagram
    class Model {
        +string format
        +string producer
        +string version
        +string description
        +Array~Graph~ modules
        +Array~Argument~ metadata
    }
    
    class Graph {
        +string name
        +string description
        +Array~Node~ nodes
        +Array~Argument~ inputs
        +Array~Argument~ outputs
    }
    
    class Node {
        +Object type
        +string name
        +Array~Argument~ inputs
        +Array~Argument~ outputs
        +Array~Argument~ attributes
    }
    
    class Argument {
        +string name
        +Array~Value~ value
        +string type
        +string description
        +boolean visible
    }
    
    class Value {
        +string name
        +TensorType type
        +Tensor initializer
        +string description
        +Object quantization
    }
    
    class Tensor {
        +string name
        +TensorType type
        +string category
        +string encoding
        +any values
    }
    
    class TensorType {
        +string dataType
        +TensorShape shape
        +string layout
    }
    
    class TensorShape {
        +Array~number~ dimensions
    }
    
    Model ||--o{ Graph : contains
    Graph ||--o{ Node : contains
    Graph ||--o{ Argument : "inputs/outputs"
    Node ||--o{ Argument : "inputs/outputs/attributes"
    Argument ||--o{ Value : contains
    Value ||--o| Tensor : "initializer"
    Value ||--|| TensorType : "type"
    Tensor ||--|| TensorType : "type"
    TensorType ||--|| TensorShape : "shape"
```

Sources: [source/onnx.js:48-693](), [source/tf.js:1-100](), [source/keras.js:514-530]()

## Core Data Classes

### Model Class
The `Model` class serves as the top-level container for an entire neural network model. Every framework implements this interface consistently:

| Property | Type | Purpose |
|----------|------|---------|
| `format` | string | Display format (e.g., "ONNX v1.12.0", "TensorFlow v2.8.0") |
| `producer` | string | Tool that created the model |
| `modules` | Array<Graph> | Computational graphs (subgraphs for complex models) |
| `metadata` | Array<Argument> | Model-level metadata and properties |

### Graph Class  
The `Graph` class represents a computational graph containing nodes and their connections:

| Property | Type | Purpose |
|----------|------|---------|
| `name` | string | Graph identifier |
| `nodes` | Array<Node> | Operations/layers in the graph |
| `inputs` | Array<Argument> | Graph input parameters |
| `outputs` | Array<Argument> | Graph output values |

### Node Class
The `Node` class represents individual operations or layers within the computational graph:

| Property | Type | Purpose |
|----------|------|---------|
| `type` | Object | Operation metadata (name, domain, version) |
| `name` | string | Node identifier |
| `inputs` | Array<Argument> | Input connections |
| `outputs` | Array<Argument> | Output connections |
| `attributes` | Array<Argument> | Operation parameters |

Sources: [source/onnx.js:297-376](), [source/tflite.js:280-400](), [source/coreml.js:293-350]()

## Data Flow Architecture

### Value and Tensor System

```mermaid
flowchart TD
    RawModel["Raw Model File<br/>(ONNX, TensorFlow, etc)"] --> Factory["ModelFactory.open()"]
    Factory --> Model["Model Instance"]
    
    Model --> Graph["Graph.nodes[]"]
    Graph --> Node["Node Instance"]
    
    Node --> InputArgs["inputs: Array&lt;Argument&gt;"]
    Node --> OutputArgs["outputs: Array&lt;Argument&gt;"]
    Node --> AttrArgs["attributes: Array&lt;Argument&gt;"]
    
    InputArgs --> Values["value: Array&lt;Value&gt;"]
    OutputArgs --> Values
    
    Values --> TensorType["type: TensorType"]
    Values --> Initializer["initializer: Tensor"]
    
    TensorType --> DataType["dataType: string"]
    TensorType --> Shape["shape: TensorShape"]
    
    Initializer --> TensorData["values: TypedArray"]
    
    Shape --> Dimensions["dimensions: number[]"]
```

Sources: [source/onnx.js:263-295](), [source/onnx.js:448-645](), [source/paddle.js:282-380]()

### Argument-Value Relationship

The `Argument` class acts as a named container that can hold multiple `Value` instances. This design accommodates operations that may have variadic inputs or outputs:

```mermaid
flowchart LR
    Arg1["Argument: 'input'"] --> Val1["Value: 'x'"]
    Arg1 --> Val2["Value: 'y'"]
    
    Arg2["Argument: 'weight'"] --> Val3["Value: 'conv.weight'"]
    
    Val1 --> Type1["TensorType<br/>float32[1,3,224,224]"]
    Val2 --> Type2["TensorType<br/>float32[1,3,224,224]"]
    Val3 --> Type3["TensorType<br/>float32[64,3,7,7]"]
    Val3 --> Init3["Tensor<br/>weight data"]
```

Sources: [source/onnx.js:252-261](), [source/circle.js:269-277]()

## Type System

### TensorType and Shape Representation

The type system provides detailed information about tensor dimensions and data types across all frameworks:

| Data Type | Frameworks | Internal Representation |
|-----------|------------|-------------------------|
| `float32` | ONNX, TensorFlow, PyTorch | IEEE 754 32-bit float |
| `float16` | ONNX, TensorFlow Lite | IEEE 754-2008 16-bit float |
| `int8` | TensorFlow Lite, OpenVINO | 8-bit signed integer |
| `bool` | Most frameworks | Boolean values |
| `string` | TensorFlow, ONNX | UTF-8 encoded strings |

### Shape Handling

```mermaid
flowchart TD
    TensorType --> DataType["dataType: 'float32'"]
    TensorType --> TensorShape
    TensorType --> Layout["layout: 'sparse'|null"]
    
    TensorShape --> Dims["dimensions: [1, 3, 224, 224]"]
    
    Dims --> Batch["Batch Size: 1"]
    Dims --> Channels["Channels: 3"]
    Dims --> Height["Height: 224"]
    Dims --> Width["Width: 224"]
```

Sources: [source/onnx.js:647-693](), [source/tflite.js:500-600](), [source/mnn.js:290-323]()

## Metadata and Quantization

### Quantization Information

Many frameworks support quantized models with specialized data representations:

```javascript
// Example quantization structure
{
    type: 'linear',
    scale: [0.1, 0.2, 0.15],
    offset: [128, 127, 130]
}
```

### Model Metadata

Model-level metadata is stored as `Argument` instances containing framework-specific information:

| Metadata Key | Purpose | Common Frameworks |
|--------------|---------|-------------------|
| `author` | Model creator | Keras, Core ML |
| `license` | Usage licensing | TensorFlow, ONNX |
| `version` | Model version | Most frameworks |
| `description` | Human-readable description | Most frameworks |

Sources: [source/keras.js:219-282](), [source/coreml.js:210-224](), [source/mslite.js:179-198]()

## Framework Consistency

Despite different underlying formats, all frameworks implement the same core interface pattern:

```mermaid
flowchart LR
    subgraph "ONNX Implementation"
        ONNX_Model["onnx.Model"]
        ONNX_Graph["onnx.Graph"] 
        ONNX_Node["onnx.Node"]
    end
    
    subgraph "TensorFlow Implementation"
        TF_Model["tf.Model"]
        TF_Graph["tf.Graph"]
        TF_Node["tf.Node"]
    end
    
    subgraph "PyTorch Implementation"
        PT_Model["pytorch.Model"]
        PT_Graph["pytorch.Graph"]
        PT_Node["pytorch.Node"]
    end
    
    subgraph "Common Interface"
        Interface["Model/Graph/Node<br/>Interface Contract"]
    end
    
    ONNX_Model --> Interface
    TF_Model --> Interface
    PT_Model --> Interface
    
    ONNX_Graph --> Interface
    TF_Graph --> Interface
    PT_Graph --> Interface
    
    ONNX_Node --> Interface
    TF_Node --> Interface
    PT_Node --> Interface
```

This consistency enables the visualization system to work uniformly across all supported model formats without framework-specific rendering logic.

Sources: [source/onnx.js:1-50](), [source/tf.js:245-290](), [source/keras.js:514-530](), [source/paddle.js:282-289]()

---

# Page: Framework-Specific Loaders

# Framework-Specific Loaders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/acuity-metadata.json](source/acuity-metadata.json)
- [source/armnn.js](source/armnn.js)
- [source/barracuda.js](source/barracuda.js)
- [source/caffe.js](source/caffe.js)
- [source/caffe2.js](source/caffe2.js)
- [source/circle.js](source/circle.js)
- [source/cntk.js](source/cntk.js)
- [source/dlc.js](source/dlc.js)
- [source/dnn.js](source/dnn.js)
- [source/lasagne.js](source/lasagne.js)
- [source/lightgbm.js](source/lightgbm.js)
- [source/mlnet.js](source/mlnet.js)
- [source/mnn-metadata.json](source/mnn-metadata.json)
- [source/mnn.js](source/mnn.js)
- [source/mslite.js](source/mslite.js)
- [source/ncnn-metadata.json](source/ncnn-metadata.json)
- [source/ncnn.js](source/ncnn.js)
- [source/numpy.js](source/numpy.js)
- [source/om-metadata.json](source/om-metadata.json)
- [source/pickle.js](source/pickle.js)
- [source/sklearn.js](source/sklearn.js)
- [source/tflite.js](source/tflite.js)
- [source/tnn-metadata.json](source/tnn-metadata.json)
- [source/torch.js](source/torch.js)
- [source/uff.js](source/uff.js)

</details>



This section details the implementation of framework-specific model loaders in Netron. These loaders are responsible for detecting, parsing, and converting machine learning models from various frameworks into Netron's internal representation for visualization. For information about the core model architecture and data structures that these loaders populate, see [Core Data Structures](#3.2). For details about the factory pattern that orchestrates these loaders, see [Model Factory Architecture](#3.1).

## Common Architecture Pattern

All framework-specific loaders in Netron follow a consistent architectural pattern built around the `ModelFactory` class. Each loader implements format detection, model parsing, and conversion to Netron's internal representation.

### ModelFactory Interface

```mermaid
classDiagram
    class ModelFactory {
        +match(context) Promise~Context~
        +open(context) Promise~Model~
    }
    class Context {
        +identifier string
        +stream Stream
        +type string
        +peek(format) Promise
        +read(format) Promise
        +metadata(file) Promise
        +require(module) Promise
    }
    class Model {
        +format string
        +modules Graph[]
        +metadata Argument[]
    }
    class Graph {
        +name string
        +nodes Node[]
        +inputs Argument[]
        +outputs Argument[]
    }
    
    ModelFactory --> Context : uses
    ModelFactory --> Model : creates
    Model --> Graph : contains
```

Sources: [source/tflite.js:8-75](), [source/sklearn.js:6-45](), [source/ncnn.js:11-188]()

## Format Detection and Matching

The `match()` method implements format-specific detection logic, examining file signatures, extensions, and content structure to identify compatible models.

### Detection Strategies

```mermaid
graph TD
    A["Context"] --> B["File Extension"]
    A --> C["Binary Signature"]
    A --> D["Content Structure"]
    A --> E["Magic Bytes"]
    
    B --> F["match() Decision"]
    C --> F
    D --> F
    E --> F
    
    F -->|"Positive"| G["context.set(type, data)"]
    F -->|"Negative"| H["return null"]
    
    G --> I["ModelFactoryService"]
    H --> I
```

**Binary Signature Detection**
- TensorFlow Lite: Checks for `TFL3` identifier in FlatBuffers header
- Circle: Looks for `CIR0` identifier 
- MNN: Validates FlatBuffers structure
- NCNN: Detects `0x007685dd` signature for binary models

**Content-Based Detection**  
- JSON formats: Validates specific schema properties like `subgraphs` and `operator_codes` for TFLite
- Protocol Buffer: Uses tag analysis to identify format families
- Pickle: Inspects class module names like `sklearn.`, `torch.`, etc.

Sources: [source/tflite.js:10-28](), [source/circle.js:10-20](), [source/sklearn.js:8-39](), [source/ncnn.js:13-100]()

## Model Parsing and Construction

Once a format is detected, the `open()` method loads the required schema, parses the model data, and constructs Netron's internal representation.

### Parsing Pipeline

```mermaid
sequenceDiagram
    participant MF as "ModelFactory"
    participant Ctx as "Context"
    participant Schema as "Schema Loader"
    participant Parser as "Format Parser"
    participant Meta as "Metadata"
    
    MF->>Ctx: "open(context)"
    MF->>Schema: "require('./schema')"
    Schema-->>MF: "schema objects"
    MF->>Ctx: "read('binary'|'text')"
    Ctx-->>MF: "parsed content"
    MF->>Meta: "metadata('meta.json')"
    Meta-->>MF: "operation metadata"
    MF->>Parser: "construct model"
    Parser-->>MF: "Model instance"
```

### Schema Integration

Most loaders integrate with format-specific schemas:

| Framework | Schema Type | Schema Module |
|-----------|-------------|---------------|
| TensorFlow Lite | FlatBuffers | `./tflite-schema` |
| Circle | FlatBuffers | `./circle-schema` |
| MNN | FlatBuffers | `./mnn-schema` |
| ONNX | Protocol Buffers | `./onnx-proto` |
| Caffe | Protocol Buffers | `./caffe-proto` |
| NCNN | Custom Text | Built-in parser |

Sources: [source/tflite.js:31-32](), [source/circle.js:23-24](), [source/mnn.js:19-20]()

## Metadata Integration

Loaders integrate operation metadata to provide rich visualization information including parameter schemas, input/output definitions, and categorization.

```mermaid
graph LR
    A["Framework Loader"] --> B["context.metadata()"]
    B --> C["*-metadata.json"]
    C --> D["Operation Schemas"]
    D --> E["Node Construction"]
    
    F["metadata.type()"] --> G["Type Definition"]
    F --> H["Input/Output Schema"]
    F --> I["Attribute Schema"]
    
    G --> E
    H --> E
    I --> E
```

**Metadata Structure**
- Operation definitions with input/output schemas
- Attribute type information and default values  
- Category classifications for UI organization
- Visibility controls for advanced parameters

Sources: [source/tflite.js:72](), [source/ncnn.js:111](), [source/ncnn-metadata.json:1-100]()

## Specific Loader Examples

### TensorFlow Lite Loader

The TensorFlow Lite loader demonstrates handling of both binary FlatBuffers and JSON text formats with embedded metadata support.

```mermaid
graph TB
    subgraph "TFLite Detection"
        A["Binary: TFL3 identifier"] 
        B["JSON: subgraphs + operator_codes"]
        C["Extension: .tflite"]
    end
    
    subgraph "TFLite Parsing"
        D["FlatBuffers Schema"]
        E["Model.create()"]
        F["Operator Code Mapping"]
        G["Subgraph Processing"]
    end
    
    subgraph "TFLite Construction"
        H["tflite.Model"]
        I["tflite.Graph[]"]
        J["tflite.Node[]"]
        K["Quantization Info"]
    end
    
    A --> E
    B --> E
    C --> E
    
    E --> D
    D --> F
    F --> G
    G --> H
    
    H --> I
    I --> J
    I --> K
```

**Key Features:**
- Built-in operator code to name mapping
- Quantization parameter extraction
- Metadata buffer parsing (min_runtime_version, TFLITE_METADATA)
- Signature definition support

Sources: [source/tflite.js:77-171](), [source/tflite.js:238-261]()

### NCNN Loader  

The NCNN loader showcases complex parameter file parsing and weight management across multiple file formats.

```mermaid
graph TB
    subgraph "NCNN Format Support"
        A[".param - Text Parameters"]
        B[".param.bin - Binary Parameters"] 
        C[".bin - Weights"]
        D[".pnnx.bin - PNNX Weights"]
    end
    
    subgraph "NCNN Processing"
        E["Parameter Parsing"]
        F["Blob Reader"]
        G["Layer-Specific Logic"]
        H["Weight Loading"]
    end
    
    subgraph "Layer Types"
        I["Convolution"]
        J["BatchNorm"]
        K["InnerProduct"]
        L["Custom Layers"]
    end
    
    A --> E
    B --> E
    E --> G
    F --> H
    
    G --> I
    G --> J  
    G --> K
    G --> L
    
    C --> F
    D --> F
```

**Advanced Features:**
- Paired parameter and weight file handling
- Layer-specific weight tensor construction  
- Activation function chaining
- Quantization scale management
- Custom parameter parsing for 100+ layer types

Sources: [source/ncnn.js:285-649](), [source/ncnn.js:345-354]()

## Framework Coverage

Netron supports over 30 machine learning frameworks through dedicated loaders:

### Production Frameworks
- **TensorFlow**: TensorFlow Lite, TensorFlow.js, SavedModel
- **PyTorch**: TorchScript, ONNX exports  
- **ONNX**: Cross-platform model exchange
- **Hardware Vendors**: Core ML (Apple), OpenVINO (Intel), TensorRT (NVIDIA)

### Mobile/Edge Frameworks  
- **Quantized Formats**: TensorFlow Lite, MindSpore Lite, NCNN
- **Deployment**: Arm NN, MNN, TNN
- **Gaming**: Unity Barracuda

### Research/Legacy
- **Academic**: Caffe, Caffe2, CNTK, Torch v7
- **Python ML**: scikit-learn, Lasagne, LightGBM
- **Enterprise**: ML.NET, SnapML

Sources: [source/tflite.js:8](), [source/sklearn.js:6](), [source/ncnn.js:11](), [source/caffe.js:4](), [source/armnn.js:4]()

---

# Page: Archive and File Format Support

# Archive and File Format Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/hdf5.js](source/hdf5.js)
- [source/tar.js](source/tar.js)
- [source/zip.js](source/zip.js)

</details>



This document covers Netron's support for compressed archives and structured container file formats. These systems enable loading machine learning models that are distributed within ZIP archives, TAR files, or stored in HDF5 format. The archive support layer sits between the raw file input and the model format detection system, extracting and providing access to individual files within container formats.

For information about how extracted files are processed by specific model loaders, see [Framework-Specific Loaders](#3.3). For details on the overall model loading architecture, see [Model Loading System](#3).

## Archive Format Detection and Opening

Netron supports automatic detection and opening of three primary archive/container formats through a unified interface pattern. Each format implements a static `open()` method that attempts to identify the format from file signatures and returns an archive instance or `null`.

```mermaid
flowchart TD
    Input["File Input<br/>(Uint8Array or Stream)"] --> Detection["Format Detection"]
    
    Detection --> ZipCheck["zip.Archive.open()"]
    Detection --> HDF5Check["hdf5.File.open()"]  
    Detection --> TarCheck["tar.Archive.open()"]
    
    ZipCheck --> ZipSig{"ZIP Signature<br/>PK\\x01\\x02"}
    ZipCheck --> GzipSig{"Gzip Signature<br/>\\x1f\\x8b"}
    ZipCheck --> ZlibSig{"Zlib Signature<br/>\\x78 + checksum"}
    
    HDF5Check --> HDF5Sig{"HDF5 Signature<br/>\\x89HDF\\r\\n\\x1A\\n"}
    
    TarCheck --> TarCheck2{"TAR Checksum<br/>Validation"}
    
    ZipSig --> ZipArchive["zip.Archive"]
    GzipSig --> GzipArchive["gzip.Archive"] 
    ZlibSig --> ZlibArchive["zlib.Archive"]
    HDF5Sig --> HDF5File["hdf5.File"]
    TarCheck2 --> TarArchive["tar.Archive"]
    
    ZipArchive --> Entries["entries Map<br/>filename -> stream"]
    GzipArchive --> Entries
    ZlibArchive --> Entries
    HDF5File --> Groups["Hierarchical Groups<br/>and Datasets"]
    TarArchive --> Entries
```

Sources: [source/zip.js:14-137](), [source/hdf5.js:10-19](), [source/tar.js:6-17]()

## ZIP Archive Support

The ZIP archive system provides comprehensive support for ZIP files, gzip compression, and zlib deflate through the `zip.Archive` class hierarchy. This includes support for ZIP64 extensions, multiple compression methods, and encrypted archives (with appropriate error handling).

### ZIP Format Detection and Parsing

```mermaid
classDiagram
    class Archive {
        +static open(data, format) Archive
        +entries Map~string,stream~
        -_entries Map
        +constructor(stream, offset)
    }
    
    class Entry {
        +name string
        +stream stream
        +constructor(stream, header, offset)
    }
    
    class Inflater {
        +inflateRaw(data, length, size) Uint8Array
        -_copyUncompressedBlock(reader, writer)
        -_decodeTrees(reader)
        -_inflateBlock(reader, writer)
    }
    
    class InflaterStream {
        +position number
        +length number
        +seek(position)
        +read(length) Uint8Array
        +peek(length) Uint8Array
        -_inflate(position, length)
    }
    
    class BinaryReader {
        +position number
        +length number
        +seek(position)
        +read(length) Uint8Array
        +uint16() number
        +uint32() number
    }
    
    Archive --> Entry : creates
    Entry --> InflaterStream : compression
    InflaterStream --> Inflater : decompression
    Archive --> BinaryReader : uses
```

The ZIP archive parser handles:
- **Central Directory Parsing**: Reads ZIP central directory to enumerate files [source/zip.js:139-220]()
- **Compression Methods**: Supports stored (method 0) and deflate (method 8) [source/zip.js:241-253]()
- **ZIP64 Extensions**: Handles large files and archives [source/zip.js:176-198]()
- **Multi-format Detection**: Distinguishes ZIP from TAR when both have similar signatures [source/zip.js:18-25]()

### Compression and Decompression

The `zip.Inflater` class implements RFC 1951 DEFLATE decompression with:
- **Block Types**: Uncompressed, fixed Huffman, and dynamic Huffman trees [source/zip.js:284-306]()
- **Huffman Decoding**: Custom Huffman tree implementation optimized for speed [source/zip.js:407-467]()
- **Streaming Support**: `zip.InflaterStream` provides random access to compressed data [source/zip.js:589-662]()

Sources: [source/zip.js:6-933]()

## HDF5 File Format Support

HDF5 (Hierarchical Data Format 5) support enables reading complex scientific data files commonly used for storing large neural network models and datasets. The implementation provides read-only access to HDF5 files with support for groups, datasets, and attributes.

### HDF5 Architecture

```mermaid
classDiagram
    class File {
        +static open(data) File
        +read() Group
        -_rootGroup Group
        -_globalHeap GlobalHeap
    }
    
    class Group {
        +name string
        +path string
        +group(path) Group
        +groups Map
        +attributes Map
        +value Variable
        -_decodeGroups()
        -_decodeDataObject()
    }
    
    class Variable {
        +type string
        +shape number[]
        +value any
        +data Uint8Array
        +littleEndian boolean
    }
    
    class DataObjectHeader {
        +attributes Attribute[]
        +links Link[]
        +datatype Datatype
        +dataspace Dataspace
        +dataLayout DataLayout
    }
    
    class Reader {
        <<abstract>>
        +initialize()
        +seek(position)
        +read(length) Uint8Array
        +string(size, encoding) string
    }
    
    class BinaryReader {
        +take(offset) number
        +stream(length) BinaryReader
    }
    
    class StreamReader {
        +take(length) number
        -_view DataView
        -_window number
    }
    
    File --> Group : creates
    Group --> Variable : contains
    Group --> DataObjectHeader : uses
    Variable --> Reader : reads data
    Reader <|-- BinaryReader
    Reader <|-- StreamReader
```

### HDF5 Data Access Patterns

The HDF5 system supports two primary data access patterns:
- **Hierarchical Navigation**: Groups contain other groups and datasets, accessible by path [source/hdf5.js:100-113]()
- **Dataset Reading**: Variables provide typed access to multidimensional arrays [source/hdf5.js:185-301]()

Key HDF5 features:
- **Superblock Versions**: Supports HDF5 format versions 0-3 [source/hdf5.js:34-74]()
- **Data Layouts**: Contiguous and chunked dataset storage [source/hdf5.js:218-295]()
- **Compression**: Built-in deflate and LZF decompression [source/hdf5.js:1379-1446]()
- **Datatypes**: Fixed-point, floating-point, string, enumerated, and variable-length types [source/hdf5.js:992-1181]()

Sources: [source/hdf5.js:1-1757]()

## TAR Archive Support

TAR archive support provides access to UNIX tape archive files, commonly used for distributing collections of files. The implementation supports both traditional TAR and USTAR formats with proper checksum validation.

### TAR Format Processing

```mermaid
sequenceDiagram
    participant Input as "File Input"
    participant Archive as "tar.Archive"
    participant Entry as "tar.Entry"
    participant Reader as "tar.BinaryReader"
    
    Input->>Archive: open(data)
    Archive->>Archive: "validate checksum"
    
    loop "Each 512-byte block"
        Archive->>Entry: new tar.Entry(stream)
        Entry->>Reader: read(512)
        Entry->>Entry: "parse header fields"
        Entry->>Entry: "validate checksum"
        Entry->>Archive: "return entry info"
        
        alt "Regular file (type 0,1,2)"
            Archive->>Archive: "add to entries map"
        end
        
        Archive->>Archive: "skip to next 512-byte boundary"
    end
    
    Archive-->>Input: "entries Map"
```

TAR format specifics:
- **Header Structure**: 512-byte headers with filename, size, permissions, and checksum [source/tar.js:42-73]()
- **File Types**: Regular files (0), hard links (1), and symbolic links (2) [source/tar.js:24-26]()
- **USTAR Extension**: Extended filename support up to 255 characters [source/tar.js:63-70]()
- **Size Encoding**: Supports both octal and binary size encodings [source/tar.js:156-171]()

Sources: [source/tar.js:1-182]()

## Integration with Model Loading System

Archive and file format support integrates with Netron's model loading pipeline by providing a transparent file access layer. Model factories can work with files extracted from archives without knowledge of the underlying container format.

### Archive-to-ModelFactory Bridge

```mermaid
flowchart LR
    subgraph "Archive Layer"
        ZipA["zip.Archive"]
        HDF5A["hdf5.File"] 
        TarA["tar.Archive"]
    end
    
    subgraph "File Access Interface"
        Entries["entries Map<br/>filename -> stream"]
        Groups["HDF5 Groups<br/>hierarchical access"]
    end
    
    subgraph "Model Loading System"
        MFS["ModelFactoryService"]
        Context["Context object<br/>with file streams"]
        Factory["ModelFactory.open()"]
    end
    
    ZipA --> Entries
    TarA --> Entries
    HDF5A --> Groups
    
    Entries --> Context
    Groups --> Context
    
    Context --> MFS
    MFS --> Factory
```

Key integration points:
- **Stream Compatibility**: All archive formats provide streams compatible with model loaders
- **File Enumeration**: Archives expose file listings for model format detection
- **Memory Efficiency**: Lazy decompression and streaming access for large files
- **Error Handling**: Consistent error propagation from archive parsing to model loading

The archive system enables Netron to handle complex model distributions, such as:
- PyTorch models in ZIP files with multiple `.pt` files
- TensorFlow SavedModel directories compressed as TAR archives  
- Large models stored in HDF5 format with hierarchical organization
- Compressed ONNX models distributed as gzip files

Sources: [source/zip.js:14-137](), [source/hdf5.js:8-78](), [source/tar.js:4-37]()

---

# Page: Framework Support and Metadata System

# Framework Support and Metadata System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/armnn-metadata.json](source/armnn-metadata.json)
- [source/caffe2-metadata.json](source/caffe2-metadata.json)
- [source/dagre.js](source/dagre.js)
- [source/dl4j-metadata.json](source/dl4j-metadata.json)
- [source/grapher.css](source/grapher.css)
- [source/grapher.js](source/grapher.js)
- [source/keras-metadata.json](source/keras-metadata.json)
- [source/onnx-metadata.json](source/onnx-metadata.json)
- [source/tf-metadata.json](source/tf-metadata.json)
- [source/torch-metadata.json](source/torch-metadata.json)
- [source/worker.js](source/worker.js)

</details>



## Overview

The Framework Support and Metadata System provides detailed operation definitions and type information for machine learning frameworks supported by Netron. The metadata system consists of comprehensive JSON files that define operations, their parameters, types, and usage examples for each supported framework.

This system enables Netron to:
- Display human-readable operation names and descriptions
- Show parameter types and constraints
- Provide contextual help and documentation
- Validate operation usage and compatibility
- Support framework-specific visualization features

For information about how these metadata files are consumed by the model loading process, see [Model Loading System](#3).

**Framework Metadata Architecture**

```mermaid
flowchart TD
    subgraph "Framework Metadata System"
        ModelFactory["ModelFactoryService"] --> MetadataLoader["Metadata Loader"]
        
        MetadataLoader --> ONNXMeta["onnx-metadata.json"]
        MetadataLoader --> TFMeta["tf-metadata.json"] 
        MetadataLoader --> KerasMeta["keras-metadata.json"]
        MetadataLoader --> Caffe2Meta["caffe2-metadata.json"]
        MetadataLoader --> ArmNNMeta["armnn-metadata.json"]
        MetadataLoader --> TorchMeta["torch-metadata.json"]
        MetadataLoader --> DL4JMeta["dl4j-metadata.json"]
        
        ONNXMeta --> EnrichedModel["Enriched Model"]
        TFMeta --> EnrichedModel
        KerasMeta --> EnrichedModel
        Caffe2Meta --> EnrichedModel
        ArmNNMeta --> EnrichedModel
        TorchMeta --> EnrichedModel
        DL4JMeta --> EnrichedModel
        
        EnrichedModel --> GraphRenderer["grapher.Graph"]
        GraphRenderer --> DagreLayout["dagre.layout"]
        DagreLayout --> Visualization["SVG Visualization"]
    end
```

Sources: [source/onnx-metadata.json](), [source/tf-metadata.json](), [source/keras-metadata.json](), [source/caffe2-metadata.json](), [source/armnn-metadata.json](), [source/torch-metadata.json](), [source/dl4j-metadata.json](), [source/grapher.js](), [source/dagre.js]()

## Supported Frameworks

Netron supports multiple ML frameworks through dedicated metadata files that define operations and their properties:

| Framework | Metadata File | Operations Count | Key Features |
|-----------|---------------|-----------------|--------------|
| ONNX | onnx-metadata.json | 400+ | Versioned operators, type constraints, examples |
| TensorFlow | tf-metadata.json | 1000+ | Comprehensive attribute definitions, tensor shapes |
| Keras | keras-metadata.json | 100+ | Layer-focused, categorical organization |
| Caffe2 | caffe2-metadata.json | 300+ | Operator descriptions with examples |
| Arm NN | armnn-metadata.json | 50+ | Hardware-optimized layer definitions |
| Torch (Legacy) | torch-metadata.json | 50+ | Legacy Torch/cuDNN operations |
| DeepLearning4J | dl4j-metadata.json | 20+ | Java-based framework support |

Each framework uses a specific metadata schema optimized for that framework's operation model and parameter structure.

Sources: [source/onnx-metadata.json](), [source/tf-metadata.json](), [source/keras-metadata.json](), [source/caffe2-metadata.json](), [source/armnn-metadata.json](), [source/torch-metadata.json](), [source/dl4j-metadata.json]()

## Metadata System

### Metadata Structure Variations

Different frameworks use varying metadata schemas optimized for their specific needs. The core metadata provides operation definitions, parameter specifications, and usage documentation.

**ONNX Metadata Schema**

```mermaid
classDiagram
    class ONNXOperator {
        +string name
        +string module
        +int version
        +string description
        +Attribute[] attributes
        +Input[] inputs
        +Output[] outputs
        +TypeConstraint[] type_constraints
        +Example[] examples
        +int min_input
        +int max_input
        +int min_output
        +int max_output
    }
    
    class ONNXAttribute {
        +string name
        +string type
        +string description
        +any default
        +boolean required
    }
    
    class TypeConstraint {
        +string type_param_str
        +string[] allowed_type_strs
        +string description
    }
    
    ONNXOperator "1" -- "many" ONNXAttribute
    ONNXOperator "1" -- "many" TypeConstraint
```

**TensorFlow Metadata Schema**

```mermaid
classDiagram
    class TensorFlowOperator {
        +string name
        +string summary
        +string description
        +TFAttribute[] attributes
        +TFInput[] inputs
        +TFOutput[] outputs
    }
    
    class TFAttribute {
        +string name
        +string type
        +string description
        +any default
        +int minimum
    }
    
    class TFInput {
        +string name
        +string description
        +string typeAttr
        +string numberAttr
        +boolean isRef
        +int type
    }
    
    TensorFlowOperator "1" -- "many" TFAttribute
    TensorFlowOperator "1" -- "many" TFInput
```

Sources: [source/onnx-metadata.json:1-150](), [source/tf-metadata.json:1-150]()

### Framework-Specific Metadata Examples

Each framework uses a metadata structure tailored to its operation model:

**ONNX `Abs` Operation Example**

```json
{
  "name": "Abs",
  "module": "ai.onnx",
  "version": 13,
  "description": "Absolute takes one input data (Tensor<T>) and produces one output data (Tensor<T>) where absolute value, y = abs(x), is applied to the tensor elementwise.",
  "inputs": [
    {
      "name": "X",
      "type": "T",
      "description": "Input tensor"
    }
  ],
  "min_input": 1,
  "max_input": 1,
  "outputs": [
    {
      "name": "Y", 
      "type": "T",
      "description": "Output tensor"
    }
  ],
  "min_output": 1,
  "max_output": 1,
  "type_constraints": [
    {
      "description": "Constrain input and output types to all numeric tensors.",
      "type_param_str": "T",
      "allowed_type_strs": [
        "tensor(uint8)", "tensor(uint16)", "tensor(uint32)", "tensor(uint64)",
        "tensor(int8)", "tensor(int16)", "tensor(int32)", "tensor(int64)",
        "tensor(float16)", "tensor(float)", "tensor(double)", "tensor(bfloat16)"
      ]
    }
  ]
}
```

**TensorFlow `Add` Operation Example**

```json
{
  "name": "Add",
  "summary": "Returns x + y element-wise.",
  "description": "*NOTE*: `Add` supports broadcasting. `AddN` does not...",
  "attributes": [
    {
      "name": "T",
      "type": "type",
      "description": "Must be one of the following: `bfloat16`, `float16`, `float32`, `float64`, `uint8`, `int8`, `int16`, `int32`, `int64`, `complex64`, `complex128`, `string`."
    }
  ],
  "inputs": [
    {
      "name": "x",
      "typeAttr": "T"
    },
    {
      "name": "y", 
      "typeAttr": "T"
    }
  ],
  "outputs": [
    {
      "name": "z",
      "typeAttr": "T"
    }
  ]
}
```

**Keras `LayerNormalization` Example**

```json
{
  "name": "LayerNormalization",
  "module": "keras.layers",
  "category": "Normalization",
  "description": "Layer normalization layer (Ba et al., 2016)...",
  "attributes": [
    {
      "name": "axis",
      "description": "Integer or List/Tuple. The axis or axes to normalize across..."
    },
    {
      "name": "epsilon", 
      "description": "Small float added to variance to avoid dividing by zero."
    }
  ],
  "inputs": [
    {"name": "input"},
    {"name": "gamma"},
    {"name": "beta"}
  ]
}
```

Sources: [source/onnx-metadata.json:100-150](), [source/tf-metadata.json:228-254](), [source/keras-metadata.json:319-394]()

## Graph Visualization Integration

The metadata system integrates with Netron's graph visualization components to provide rich interactive displays:

**Visualization Pipeline**

```mermaid
flowchart TD
    MetadataJSON["Framework Metadata JSON"] --> OperationInfo["Operation Information"]
    OperationInfo --> GrapherNode["grapher.Node"]
    
    GrapherNode --> NodeHeader["grapher.Node.Header"]
    GrapherNode --> ArgumentList["grapher.ArgumentList"] 
    GrapherNode --> NodeCanvas["grapher.Node.Canvas"]
    
    NodeHeader --> NodeRendering["SVG Node Rendering"]
    ArgumentList --> NodeRendering
    NodeCanvas --> NodeRendering
    
    subgraph "Layout System"
        GrapherGraph["grapher.Graph"] --> DagreLayout["dagre.layout"]
        DagreLayout --> WorkerJS["worker.js"]
        WorkerJS --> PositionedNodes["Positioned Nodes"]
    end
    
    NodeRendering --> GrapherGraph
    PositionedNodes --> FinalVisualization["Interactive SVG Graph"]
```

**Node Type Classification from Metadata**

```mermaid
flowchart LR
    subgraph "Metadata Categories"
        LayerOps["Layer Operations<br>(Conv, Dense, etc.)"]
        ActivationOps["Activation Operations<br>(ReLU, Sigmoid, etc.)"]
        PoolOps["Pooling Operations<br>(MaxPool, AvgPool, etc.)"]
        NormOps["Normalization Operations<br>(BatchNorm, LayerNorm, etc.)"]
        TensorOps["Tensor Operations<br>(Reshape, Concat, etc.)"]
    end
    
    LayerOps --> NodeTypeLayer["node-item-type-layer"]
    ActivationOps --> NodeTypeActivation["node-item-type-activation"]
    PoolOps --> NodeTypePool["node-item-type-pool"]
    NormOps --> NodeTypeNorm["node-item-type-normalization"]
    TensorOps --> NodeTypeTensor["node-item-type-tensor"]
    
    subgraph "CSS Styling"
        NodeTypeLayer --> LayerCSS["rgb(51, 85, 136)"]
        NodeTypeActivation --> ActivationCSS["rgb(112, 41, 33)"]
        NodeTypePool --> PoolCSS["rgb(51, 85, 51)"]
        NodeTypeNorm --> NormCSS["rgb(51, 85, 68)"]
        NodeTypeTensor --> TensorCSS["rgb(89, 66, 59)"]
    end
```

Sources: [source/grapher.js:326-424](), [source/grapher.css:27-37](), [source/dagre.js:8-324](), [source/worker.js:14-24]()

## Metadata Loading and Usage Flow

The metadata system integrates with model factories to enrich parsed models with operation definitions:

**Metadata Integration Sequence**

```mermaid
sequenceDiagram
    participant ModelFile as "Model File"
    participant ModelFactory as "ModelFactory"
    participant MetadataSystem as "Metadata System"
    participant GrapherSystem as "grapher.Graph"
    participant DagreLayout as "dagre.layout"
    
    ModelFile->>ModelFactory: "Load model"
    ModelFactory->>ModelFactory: "Parse binary format"
    ModelFactory->>MetadataSystem: "Load framework metadata JSON"
    MetadataSystem->>ModelFactory: "Return operation definitions"
    ModelFactory->>ModelFactory: "Enrich nodes with metadata"
    ModelFactory->>GrapherSystem: "Create graph nodes"
    GrapherSystem->>GrapherSystem: "Build SVG elements"
    GrapherSystem->>DagreLayout: "Calculate layout"
    DagreLayout->>GrapherSystem: "Return positioned nodes"
    GrapherSystem->>GrapherSystem: "Render interactive visualization"
```

This process enables:

1. **Operation Identification**: Match binary operation codes to human-readable names
2. **Parameter Validation**: Use type constraints and attribute definitions to validate model structure
3. **Documentation Display**: Show operation descriptions, input/output specifications, and examples
4. **Visual Categorization**: Apply category-based styling and organization to graph nodes
5. **Interactive Features**: Enable detailed property inspection and operation help

Sources: [source/grapher.js:106-324](), [source/dagre.js:8-58](), [source/worker.js:11-30]()

## Framework-Specific Metadata Features

Each framework's metadata is structured to support its unique operation model and parameter conventions:

### ONNX Metadata Features

- **Versioned Operations**: Multiple versions of the same operation with different capabilities
- **Type Constraints**: Detailed tensor type validation using `type_constraints` arrays
- **Comprehensive Examples**: Code examples with expected inputs and outputs
- **Module Organization**: Operations grouped by module (`ai.onnx`, `ai.onnx.ml`, etc.)

### TensorFlow Metadata Features  

- **Attribute Type System**: Rich type annotations (`type`, `shape`, `int64`, etc.)
- **Reference Parameters**: Support for reference inputs with `isRef` flag
- **Numeric Attributes**: Min/max constraints for numeric parameters
- **Comprehensive Summaries**: Brief summaries plus detailed descriptions

### Keras Metadata Features

- **Layer-Centric**: Focused on layer definitions rather than low-level operations
- **Categorical Organization**: Clear categorization (Normalization, Pool, Activation, etc.)
- **Usage Examples**: Practical code examples showing layer usage patterns
- **Flexible Attributes**: Support for complex attribute specifications

### Hardware-Specific Metadata

**Arm NN**: Optimized for ARM processors with hardware-specific attributes like `DataLayout`
**Caffe2**: Focus on operator descriptions with detailed examples and use cases
**Legacy Torch**: Support for older Torch and cuDNN operations with compatibility attributes

Sources: [source/onnx-metadata.json:1-50](), [source/tf-metadata.json:1-100](), [source/keras-metadata.json:1-50](), [source/armnn-metadata.json:1-50](), [source/caffe2-metadata.json:1-100](), [source/torch-metadata.json:1-50]()

## Metadata Maintenance and Updates

The metadata files are comprehensive resources containing hundreds to thousands of operation definitions:

**Metadata File Statistics**

| Framework | Approximate Size | Key Characteristics |
|-----------|------------------|-------------------|
| TensorFlow | ~2.7MB | Most comprehensive, 1000+ operations |
| ONNX | ~800KB | Versioned operations, detailed type constraints |
| Caffe2 | ~1MB | Extensive examples and documentation |
| Keras | ~250KB | Layer-focused, well-organized categories |
| Arm NN | ~6KB | Hardware-optimized, concise definitions |
| Torch Legacy | ~5KB | Compatibility operations for older models |
| DeepLearning4J | ~2KB | Java framework essentials |

**Metadata Update Process**

```mermaid
flowchart TD
    FrameworkUpdates["Framework Updates"] --> MetadataRefresh["Metadata Refresh Process"]
    
    MetadataRefresh --> ONNXUpdate["ONNX: Extract from operator schemas"]
    MetadataRefresh --> TFUpdate["TensorFlow: Parse operation definitions"]  
    MetadataRefresh --> KerasUpdate["Keras: Extract layer documentation"]
    
    ONNXUpdate --> ValidationProcess["Validation & Testing"]
    TFUpdate --> ValidationProcess
    KerasUpdate --> ValidationProcess
    
    ValidationProcess --> MetadataJSON["Updated Metadata JSON Files"]
    MetadataJSON --> NetronIntegration["Netron Integration Testing"]
```

This maintenance ensures Netron remains compatible with evolving ML frameworks while providing accurate operation documentation and type information.

Sources: [source/onnx-metadata.json](), [source/tf-metadata.json](), [source/keras-metadata.json](), [source/caffe2-metadata.json](), [source/armnn-metadata.json](), [source/torch-metadata.json](), [source/dl4j-metadata.json]()

## Conclusion

The Framework Support and Metadata System is a critical component of Netron that enables it to support a wide range of machine learning frameworks. By separating the schema (binary structure) from the metadata (descriptive information), Netron can efficiently:

1. Parse models from different frameworks
2. Provide rich, human-readable information about operations
3. Maintain support for new framework versions
4. Create a consistent user experience across different model types

This architecture allows Netron to act as a universal model viewer for the machine learning ecosystem.

For information on adding support for new frameworks, see [Adding Support for New Formats](#8.1).

---

# Page: Metadata Definition System

# Metadata Definition System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/armnn-metadata.json](source/armnn-metadata.json)
- [source/caffe2-metadata.json](source/caffe2-metadata.json)
- [source/dagre.js](source/dagre.js)
- [source/dl4j-metadata.json](source/dl4j-metadata.json)
- [source/grapher.css](source/grapher.css)
- [source/grapher.js](source/grapher.js)
- [source/keras-metadata.json](source/keras-metadata.json)
- [source/onnx-metadata.json](source/onnx-metadata.json)
- [source/sklearn-metadata.json](source/sklearn-metadata.json)
- [source/tf-metadata.json](source/tf-metadata.json)
- [source/torch-metadata.json](source/torch-metadata.json)
- [source/worker.js](source/worker.js)

</details>



This document describes Netron's metadata definition system, which provides structured information about operations, layers, and attributes across different machine learning frameworks. The metadata enables proper visualization, validation, and user interface display of neural network components.

For information about how metadata is generated and updated from upstream ML frameworks, see [Schema Generation and Management](#4.2). For details on how the visualization system uses this metadata, see [Graph Visualization System](#5).

## Overview and Structure

The metadata definition system consists of JSON files that define operations, attributes, inputs, and outputs for each supported ML framework. These files serve as the canonical reference for how Netron interprets and displays model components.

```mermaid
graph TD
    subgraph "Metadata Files"
        ONNX["onnx-metadata.json<br/>~5000 operations"]
        TF["tf-metadata.json<br/>~2700 operations"] 
        KERAS["keras-metadata.json<br/>~200 layers"]
        SKLEARN["sklearn-metadata.json<br/>~150 estimators"]
        CAFFE2["caffe2-metadata.json<br/>~400 operations"]
        ARMNN["armnn-metadata.json<br/>~60 layers"]
        TORCH["torch-metadata.json<br/>~80 layers"]
        DL4J["dl4j-metadata.json<br/>~15 layers"]
    end
    
    subgraph "Model Factories"
        ONNX_FACTORY["onnx.js ModelFactory"]
        TF_FACTORY["tf.js ModelFactory"] 
        KERAS_FACTORY["keras.js ModelFactory"]
        SKLEARN_FACTORY["sklearn.js ModelFactory"]
        CAFFE2_FACTORY["caffe2.js ModelFactory"]
        ARMNN_FACTORY["armnn.js ModelFactory"]
        TORCH_FACTORY["torch.js ModelFactory"]
        DL4J_FACTORY["dl4j.js ModelFactory"]
    end
    
    subgraph "Visualization System"
        VIEW["view.View"]
        SIDEBAR["view-sidebar.js"]
        GRAPHER["grapher.js"]
    end
    
    ONNX --> ONNX_FACTORY
    TF --> TF_FACTORY
    KERAS --> KERAS_FACTORY
    SKLEARN --> SKLEARN_FACTORY
    CAFFE2 --> CAFFE2_FACTORY
    ARMNN --> ARMNN_FACTORY
    TORCH --> TORCH_FACTORY
    DL4J --> DL4J_FACTORY
    
    ONNX_FACTORY --> VIEW
    TF_FACTORY --> VIEW
    KERAS_FACTORY --> VIEW
    SKLEARN_FACTORY --> VIEW
    CAFFE2_FACTORY --> VIEW
    ARMNN_FACTORY --> VIEW
    TORCH_FACTORY --> VIEW
    DL4J_FACTORY --> VIEW
    
    VIEW --> SIDEBAR
    VIEW --> GRAPHER
```

Sources: [source/onnx-metadata.json:1-50](), [source/tf-metadata.json:1-50](), [source/keras-metadata.json:1-50](), [source/sklearn-metadata.json:1-50]()

## Metadata Entry Structure

Each metadata file contains an array of operation definitions. The structure varies by framework but follows common patterns for describing operations, their attributes, inputs, and outputs.

### Core Metadata Schema

```mermaid
graph TD
    subgraph "Metadata Entry"
        NAME["name: string<br/>Operation identifier"]
        MODULE["module: string<br/>Framework module"]
        CATEGORY["category: string<br/>Visualization grouping"]
        DESCRIPTION["description: string<br/>Human-readable docs"]
        
        subgraph "Attributes Array"
            ATTR_NAME["name: string"]
            ATTR_TYPE["type: string"] 
            ATTR_DEFAULT["default: any"]
            ATTR_DESC["description: string"]
            ATTR_REQUIRED["required: boolean"]
        end
        
        subgraph "Inputs Array"
            INPUT_NAME["name: string"]
            INPUT_TYPE["type/typeAttr: string"]
            INPUT_DESC["description: string"]
            INPUT_LIST["list: boolean"]
        end
        
        subgraph "Outputs Array"
            OUTPUT_NAME["name: string"] 
            OUTPUT_TYPE["type/typeAttr: string"]
            OUTPUT_DESC["description: string"]
        end
        
        subgraph "Examples Array"
            EXAMPLE_CODE["code: string"]
            EXAMPLE_SUMMARY["summary: string"]
        end
    end
    
    NAME --- ATTR_NAME
    NAME --- INPUT_NAME
    NAME --- OUTPUT_NAME
    NAME --- EXAMPLE_CODE
```

Sources: [source/onnx-metadata.json:1-149](), [source/tf-metadata.json:1-78](), [source/keras-metadata.json:1-85]()

### Framework-Specific Variations

Different frameworks use slightly different metadata schemas based on their architectural patterns:

| Framework | Key Characteristics | Example Fields |
|-----------|-------------------|---------------|
| ONNX | Version-aware, type constraints | `version`, `type_constraints`, `min_input/max_input` |
| TensorFlow | Type attributes, shape inference | `typeAttr`, `numberAttr`, `shapeAttr` |
| Keras | Layer-based, configuration objects | `class_name`, `config`, `build_config` |
| Scikit-learn | Estimator parameters | `fit_params`, `predict_params` |
| PyTorch | Module hierarchy | `torch.nn.*`, `torch.functional.*` |

Sources: [source/onnx-metadata.json:7-43](), [source/tf-metadata.json:24-42](), [source/keras-metadata.json:396-465]()

## Framework Coverage

### Primary Frameworks

The metadata system provides comprehensive coverage for major ML frameworks, with ONNX and TensorFlow having the most extensive operation definitions.

```mermaid
graph LR
    subgraph "High Coverage Frameworks"
        ONNX_OPS["ONNX<br/>~5000 operations<br/>Multiple versions"]
        TF_OPS["TensorFlow<br/>~2700 operations<br/>Complete TF ops"]
    end
    
    subgraph "Medium Coverage Frameworks" 
        KERAS_OPS["Keras<br/>~200 layers<br/>High-level API"]
        SKLEARN_OPS["Scikit-learn<br/>~150 estimators<br/>Classical ML"]
        CAFFE2_OPS["Caffe2<br/>~400 operations<br/>Research framework"]
    end
    
    subgraph "Specialized Frameworks"
        ARMNN_OPS["ARM NN<br/>~60 layers<br/>Mobile inference"]
        TORCH_OPS["Torch<br/>~80 layers<br/>Lua framework"]
        DL4J_OPS["DL4J<br/>~15 layers<br/>Java ecosystem"]
    end
```

Sources: [source/onnx-metadata.json:1-5000000](), [source/tf-metadata.json:1-2700000](), [source/keras-metadata.json:1-245000]()

### Operation Categories

Metadata entries include category information used for visualization grouping and color coding:

| Category | Description | Frameworks |
|----------|-------------|------------|
| Layer | Core neural network layers | TensorFlow, Keras, ARM NN |
| Activation | Activation functions | ONNX, TensorFlow, Caffe2 |
| Pool | Pooling operations | All frameworks |
| Normalization | Batch norm, layer norm, etc. | All frameworks |
| Tensor | Tensor manipulation ops | ONNX, TensorFlow |
| Shape | Reshape, transpose, etc. | Most frameworks |
| Quantization | Quantization/dequantization | ONNX, ARM NN |
| Attention | Attention mechanisms | Keras, TensorFlow |

Sources: [source/onnx-metadata.json:5](), [source/tf-metadata.json:4](), [source/keras-metadata.json:5](), [source/armnn-metadata.json:4]()

## Metadata Usage in Codebase

### Loading and Access Patterns

Model factories load their respective metadata files and use them during model parsing and node creation:

```mermaid
sequenceDiagram
    participant Factory as "ModelFactory"
    participant Metadata as "metadata.json"
    participant Node as "Node Creation"
    participant View as "view.View"
    participant Sidebar as "view-sidebar.js"
    
    Factory->>Metadata: "Load framework metadata"
    Metadata-->>Factory: "Operation definitions"
    Factory->>Node: "Create node with metadata"
    Node->>Node: "Lookup operation definition"
    Node-->>Factory: "Enriched node object"
    Factory-->>View: "Model with metadata"
    View->>Sidebar: "Display node properties"
    Sidebar->>Sidebar: "Use metadata for formatting"
```

Sources: [source/onnx-metadata.json:1-50](), [source/grapher.js:170-210]()

### Visualization Integration

The metadata system integrates with Netron's visualization components through several key interfaces:

```mermaid
graph TD
    subgraph "Metadata Consumption"
        NODE_CREATION["Node Creation<br/>grapher.js:326-411"]
        PROPERTY_DISPLAY["Property Display<br/>view-sidebar.js"]
        CATEGORY_STYLING["Category-based CSS<br/>grapher.css:27-37"]
        VALIDATION["Input/Output Validation"]
    end
    
    subgraph "Metadata Properties Used"
        NAME_DISPLAY["name → Node labels"]
        CATEGORY_COLOR["category → CSS classes"] 
        DESCRIPTION_TOOLTIP["description → Tooltips"]
        ATTRIBUTES_PANEL["attributes → Properties panel"]
        INPUTS_VALIDATION["inputs → Connection validation"]
        OUTPUTS_VALIDATION["outputs → Connection validation"]
    end
    
    NODE_CREATION --> NAME_DISPLAY
    NODE_CREATION --> CATEGORY_COLOR
    PROPERTY_DISPLAY --> DESCRIPTION_TOOLTIP
    PROPERTY_DISPLAY --> ATTRIBUTES_PANEL
    VALIDATION --> INPUTS_VALIDATION
    VALIDATION --> OUTPUTS_VALIDATION
    CATEGORY_STYLING --> CATEGORY_COLOR
```

Sources: [source/grapher.js:326-411](), [source/grapher.css:27-37]()

### Type System Integration

The metadata system provides type information used for tensor type display and validation:

| Framework | Type System | Metadata Fields |
|-----------|-------------|----------------|
| ONNX | `type_constraints` with allowed types | `allowed_type_strs`: `["tensor(float16)", "tensor(float)", "tensor(double)"]` |
| TensorFlow | `typeAttr` references | `typeAttr`: `"T"` with type attribute definitions |
| Keras | Configuration-based typing | `type`: Built-in Python types and NumPy dtypes |
| PyTorch | Python type hints | Inferred from function signatures |

Sources: [source/onnx-metadata.json:33-42](), [source/tf-metadata.json:26-28](), [source/keras-metadata.json:137-142]()

## Framework-Specific Implementations

### ONNX Metadata Structure

ONNX metadata includes version tracking and detailed type constraints:

```json
{
  "name": "Abs",
  "module": "ai.onnx", 
  "version": 13,
  "description": "Absolute takes one input data...",
  "inputs": [{"name": "X", "type": "T"}],
  "outputs": [{"name": "Y", "type": "T"}],
  "type_constraints": [{
    "type_param_str": "T",
    "allowed_type_strs": ["tensor(float16)", "tensor(float)", "tensor(double)"]
  }]
}
```

Sources: [source/onnx-metadata.json:100-149]()

### TensorFlow Metadata Structure

TensorFlow metadata uses attribute-based type references:

```json
{
  "name": "Add",
  "summary": "Returns x + y element-wise.",
  "attributes": [{"name": "T", "type": "type"}],
  "inputs": [
    {"name": "x", "typeAttr": "T"},
    {"name": "y", "typeAttr": "T"}
  ],
  "outputs": [{"name": "z", "typeAttr": "T"}]
}
```

Sources: [source/tf-metadata.json:228-254]()

### Keras Metadata Structure

Keras metadata focuses on layer configuration and examples:

```json
{
  "name": "Dense", 
  "module": "keras.layers",
  "category": "Layer",
  "attributes": [
    {"name": "units", "description": "Positive integer, dimensionality of output space"},
    {"name": "activation", "default": null}
  ],
  "examples": [{"code": ">>> layer = keras.layers.Dense(32)"}]
}
```

Sources: [source/keras-metadata.json:1-50]()

## Extension and Maintenance

The metadata definition system is designed to be extensible for new frameworks and maintainable as existing frameworks evolve. New frameworks can be added by creating a corresponding metadata JSON file following the established schema patterns.

Each framework's metadata file serves as the authoritative source for operation definitions, enabling consistent visualization and user experience across different model formats in Netron.

Sources: [source/onnx-metadata.json:1-5000000](), [source/tf-metadata.json:1-2700000](), [source/keras-metadata.json:1-245000](), [source/sklearn-metadata.json:1-155000]()

---

# Page: Schema Generation and Management

# Schema Generation and Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/armnn](tools/armnn)
- [tools/bigdl](tools/bigdl)
- [tools/caffe](tools/caffe)
- [tools/cntk](tools/cntk)
- [tools/coreml](tools/coreml)
- [tools/keras](tools/keras)
- [tools/mnn](tools/mnn)
- [tools/onnx](tools/onnx)
- [tools/paddle](tools/paddle)
- [tools/pytorch](tools/pytorch)
- [tools/sklearn](tools/sklearn)
- [tools/tf](tools/tf)

</details>



This document covers the automated tools and processes that Netron uses to generate JavaScript schema definitions and metadata from upstream machine learning framework repositories. The system enables Netron to support new versions of ML frameworks by automatically pulling schema definitions and generating the necessary parsing code.

For information about how the generated metadata is structured and used, see [Metadata Definition System](#4.1). For details about the Protocol Buffer and FlatBuffer serialization formats themselves, see [Protocol Buffer and FlatBuffer Support](#4.3).

## Overview

Netron supports over 15 different machine learning frameworks, each with their own schema definitions for model serialization. Rather than manually maintaining these schemas, Netron uses an automated system that:

1. Downloads source code from upstream framework repositories
2. Extracts schema definition files (`.proto`, `.fbs`)
3. Compiles them into JavaScript modules using specialized tools
4. Generates framework-specific metadata from the installed frameworks

This system ensures Netron stays synchronized with the latest format definitions from each supported framework.

```mermaid
graph TD
    subgraph "Upstream Repositories"
        PYTORCH_REPO["pytorch/pytorch<br/>GitHub Repository"]
        ONNX_REPO["onnx/onnx<br/>GitHub Repository"] 
        TF_REPO["tensorflow/tensorflow<br/>GitHub Repository"]
        OTHER_REPOS["15+ Other Framework<br/>Repositories"]
    end

    subgraph "Framework Scripts"
        PYTORCH_SCRIPT["tools/pytorch<br/>Shell Script"]
        ONNX_SCRIPT["tools/onnx<br/>Shell Script"]
        TF_SCRIPT["tools/tf<br/>Shell Script"]
        OTHER_SCRIPTS["tools/{framework}<br/>Shell Scripts"]
    end

    subgraph "Schema Compilation"
        PROTOC["tools/protoc.js<br/>Protocol Buffer Compiler"]
        FLATC["tools/flatc.js<br/>FlatBuffer Compiler"]
        FRAMEWORK_SCRIPTS["tools/{framework}_script.py<br/>Metadata Extractors"]
    end

    subgraph "Generated Assets"
        PROTO_JS["source/*-proto.js<br/>Protocol Buffer Classes"]
        SCHEMA_JS["source/*-schema.js<br/>FlatBuffer Classes"]
        METADATA_JSON["source/*-metadata.json<br/>Operation Metadata"]
    end

    PYTORCH_REPO --> PYTORCH_SCRIPT
    ONNX_REPO --> ONNX_SCRIPT
    TF_REPO --> TF_SCRIPT
    OTHER_REPOS --> OTHER_SCRIPTS

    PYTORCH_SCRIPT --> PROTOC
    PYTORCH_SCRIPT --> FLATC
    PYTORCH_SCRIPT --> FRAMEWORK_SCRIPTS
    ONNX_SCRIPT --> PROTOC
    ONNX_SCRIPT --> FLATC
    TF_SCRIPT --> PROTOC
    TF_SCRIPT --> FLATC
    OTHER_SCRIPTS --> PROTOC
    OTHER_SCRIPTS --> FLATC

    PROTOC --> PROTO_JS
    FLATC --> SCHEMA_JS
    FRAMEWORK_SCRIPTS --> METADATA_JSON
```

Sources: [tools/pytorch:1-85](), [tools/onnx:1-135](), [tools/tf:1-97]()

## Framework-Specific Scripts

Each supported ML framework has a dedicated shell script in the `tools/` directory that manages the schema generation process for that framework. These scripts follow a consistent pattern with standard functions:

| Function | Purpose | Example Usage |
|----------|---------|---------------|
| `clean()` | Remove downloaded source and virtual environments | `./tools/pytorch clean` |
| `sync()` | Download/update source code from upstream repository | `./tools/pytorch sync` |
| `install()` | Set up Python virtual environment and install dependencies | `./tools/pytorch install` |
| `schema()` | Generate JavaScript schema files from `.proto`/`.fbs` definitions | `./tools/pytorch schema` |
| `metadata()` | Generate JSON metadata by introspecting installed framework | `./tools/pytorch metadata` |

### Major Framework Scripts

The most complex framework scripts handle multiple schema types and metadata generation:

**PyTorch** ([tools/pytorch:1-85]())
- Downloads PyTorch source and Caffe2 proto files
- Generates `caffe2-proto.js`, `pytorch-proto.js`, and `pytorch-schema.js`
- Creates metadata by introspecting installed PyTorch operations

**ONNX** ([tools/onnx:1-135]())
- Downloads ONNX repository and ONNXRuntime schema files
- Handles Protocol Buffer compilation with platform-specific protoc installation
- Generates `onnx-proto.js` and `onnx-schema.js`
- Creates comprehensive operator metadata

**TensorFlow** ([tools/tf:1-97]())
- Downloads TensorFlow source and TFLite Support files
- Generates multiple schema files: `tf-proto.js`, `tflite-schema.js`, `keras-proto.js`
- Creates metadata for both TensorFlow and TensorFlow Lite operations

### Specialized Framework Scripts

Simpler frameworks typically only generate schema files without metadata:

```mermaid
graph LR
    subgraph "Schema-Only Frameworks"
        MNN_SCRIPT["tools/mnn"]
        ARMNN_SCRIPT["tools/armnn"] 
        CAFFE_SCRIPT["tools/caffe"]
        COREML_SCRIPT["tools/coreml"]
        PADDLE_SCRIPT["tools/paddle"]
        CNTK_SCRIPT["tools/cntk"]
        BIGDL_SCRIPT["tools/bigdl"]
    end

    subgraph "Generated Schema Files"
        MNN_SCHEMA["source/mnn-schema.js"]
        ARMNN_SCHEMA["source/armnn-schema.js"]
        CAFFE_PROTO["source/caffe-proto.js"]
        COREML_PROTO["source/coreml-proto.js"]
        PADDLE_PROTO["source/paddle-proto.js"]
        CNTK_PROTO["source/cntk-proto.js"]
        BIGDL_PROTO["source/bigdl-proto.js"]
    end

    MNN_SCRIPT --> MNN_SCHEMA
    ARMNN_SCRIPT --> ARMNN_SCHEMA
    CAFFE_SCRIPT --> CAFFE_PROTO
    COREML_SCRIPT --> COREML_PROTO
    PADDLE_SCRIPT --> PADDLE_PROTO
    CNTK_SCRIPT --> CNTK_PROTO
    BIGDL_SCRIPT --> BIGDL_PROTO
```

Sources: [tools/mnn:1-40](), [tools/armnn:1-33](), [tools/caffe:1-37](), [tools/coreml:1-49](), [tools/paddle:1-38](), [tools/cntk:1-33](), [tools/bigdl:1-33]()

## Schema Compilation Process

The schema compilation process transforms `.proto` and `.fbs` definition files into JavaScript modules that Netron can use for parsing model files.

### Protocol Buffer Compilation

Protocol Buffer schemas are compiled using `tools/protoc.js`, which wraps the protoc compiler:

```mermaid
graph TD
    subgraph "Protocol Buffer Workflow"
        PROTO_FILES[".proto Schema Files<br/>caffe2.proto, onnx-ml.proto, etc."]
        PROTOC_JS["tools/protoc.js<br/>--binary --text --json"]
        PROTO_JS_FILES["*-proto.js<br/>JavaScript Classes"]
    end

    PROTO_FILES --> PROTOC_JS
    PROTOC_JS --> PROTO_JS_FILES

    subgraph "Generated JavaScript"
        CLASSES["Protocol Buffer Classes<br/>Message constructors<br/>Encoding/decoding methods"]
        ENUMS["Enumeration definitions"]
        BINARY["Binary parsing support"]
        TEXT["Text format support"] 
        JSON_SUPPORT["JSON serialization support"]
    end

    PROTO_JS_FILES --> CLASSES
    PROTO_JS_FILES --> ENUMS
    PROTO_JS_FILES --> BINARY
    PROTO_JS_FILES --> TEXT
    PROTO_JS_FILES --> JSON_SUPPORT
```

Example compilation command from [tools/onnx:103]():
```bash
node ./tools/protoc.js --binary --text --json --root onnx --out ./source/onnx-proto.js --path ./third_party/source/onnx onnx/onnx-ml.proto onnx/onnx-operators-ml.proto
```

### FlatBuffer Compilation

FlatBuffer schemas use `tools/flatc.js` for compilation:

```mermaid
graph TD
    subgraph "FlatBuffer Workflow"
        FBS_FILES[".fbs Schema Files<br/>schema.fbs, ArmnnSchema.fbs, etc."]
        FLATC_JS["tools/flatc.js<br/>--text --root --out"]
        SCHEMA_JS_FILES["*-schema.js<br/>JavaScript Classes"]
    end

    FBS_FILES --> FLATC_JS
    FLATC_JS --> SCHEMA_JS_FILES

    subgraph "Generated JavaScript"
        TABLES["Table classes<br/>with typed accessors"]
        VECTORS["Vector access methods"]
        BUILDERS["Object construction utilities"]
        OFFSETS["Offset-based navigation"]
    end

    SCHEMA_JS_FILES --> TABLES
    SCHEMA_JS_FILES --> VECTORS
    SCHEMA_JS_FILES --> BUILDERS
    SCHEMA_JS_FILES --> OFFSETS
```

Example compilation command from [tools/armnn:20]():
```bash
node ./tools/flatc.js --text --root armnn --out ./source/armnn-schema.js ./third_party/source/armnn/src/armnnSerializer/ArmnnSchema.fbs
```

Sources: [tools/onnx:103](), [tools/armnn:20](), [tools/tf:55]()

## Metadata Generation Process

For frameworks that support runtime introspection, Netron generates detailed metadata about available operations and their parameters. This process requires installing the actual framework and using Python scripts to extract operation definitions.

### Python Virtual Environment Management

Each framework script manages its own isolated Python environment:

```mermaid
graph TD
    subgraph "Virtual Environment Setup"
        VENV_FUNC["venv() function<br/>in framework script"]
        ENV_DIR["./third_party/env/{framework}<br/>Isolated environment"]
        PIP_INSTALL["pip install framework<br/>and dependencies"]
    end

    subgraph "Framework Installation Examples"
        PYTORCH_INSTALL["pytorch: torch torchvision<br/>--pre --index-url nightly/cpu"]
        ONNX_INSTALL["onnx: onnx onnxruntime<br/>--pre --extra-index ORT-Nightly"]
        TF_INSTALL["tensorflow: tf-nightly<br/>standard pip install"]
        SKLEARN_INSTALL["sklearn: scikit-learn<br/>--pre --extra-index scipy-wheels"]
    end

    VENV_FUNC --> ENV_DIR
    ENV_DIR --> PIP_INSTALL
    PIP_INSTALL --> PYTORCH_INSTALL
    PIP_INSTALL --> ONNX_INSTALL
    PIP_INSTALL --> TF_INSTALL
    PIP_INSTALL --> SKLEARN_INSTALL
```

### Metadata Extraction Scripts

Python scripts introspect installed frameworks to generate comprehensive metadata:

| Framework | Script | Generated File | Extraction Method |
|-----------|--------|----------------|-------------------|
| PyTorch | `tools/pytorch_script.py` | `pytorch-metadata.json` | Inspect `torch.ops` registry |
| ONNX | `tools/onnx_script.py` | `onnx-metadata.json` | Parse ONNX operator schemas |
| TensorFlow | `tools/tf_script.py` | `tf-metadata.json` | Extract from TensorFlow ops |
| Keras | `tools/keras_script.py` | `keras-metadata.json` | Introspect Keras layers |
| Scikit-learn | `tools/sklearn_script.py` | `sklearn-metadata.json` | Analyze sklearn estimators |

Example metadata generation from [tools/pytorch:69]():
```bash
venv
${python} ./tools/pytorch_script.py
deactivate
```

Sources: [tools/pytorch:65-74](), [tools/onnx:114-124](), [tools/tf:75-85](), [tools/keras:43-52](), [tools/sklearn:45-55]()

## Build Integration and Cross-Platform Support

The schema generation system integrates with Netron's main build process and handles cross-platform compatibility issues.

### Platform-Specific Handling

The scripts detect the operating system and adjust behavior accordingly:

```mermaid
graph TD
    subgraph "Platform Detection"
        OSTYPE_CHECK["${OSTYPE} environment variable"]
        MSYS_PATH["msys*: Windows/MSYS2"]
        LINUX_PATH["linux*: Linux systems"]
        DARWIN_PATH["darwin*: macOS systems"]
    end

    subgraph "Platform-Specific Adjustments"
        PYTHON_CMD["Python command<br/>msys*: 'winpty python'<br/>other: 'python'"]
        VENV_ACTIVATE["Virtual env activation<br/>msys*: Scripts/activate<br/>other: bin/activate"]
        PROTOC_SETUP["Protocol Buffer compiler<br/>Windows: Visual Studio build<br/>Others: system package"]
    end

    OSTYPE_CHECK --> MSYS_PATH
    OSTYPE_CHECK --> LINUX_PATH  
    OSTYPE_CHECK --> DARWIN_PATH
    MSYS_PATH --> PYTHON_CMD
    LINUX_PATH --> PYTHON_CMD
    DARWIN_PATH --> PYTHON_CMD
    PYTHON_CMD --> VENV_ACTIVATE
    PYTHON_CMD --> PROTOC_SETUP
```

### Line Ending Management

The scripts handle Windows/Unix line ending differences using conditional CRLF conversion:

```bash
# Check for existing CRLF line endings
[[ $(grep -U $'\x0D' ./source/onnx-proto.js) ]] && crlf=1

# Convert to CRLF if needed
if [[ -n ${crlf} ]]; then
    unix2dos --quiet --newfile ./source/onnx-proto.js ./source/onnx-proto.js
fi
```

Sources: [tools/onnx:6-8](), [tools/onnx:102-106](), [tools/pytorch:6-8](), [tools/tf:6-8]()

## Command Usage and Workflow

The framework scripts are typically invoked as part of the main build process managed by `package.js`, but can also be run individually:

### Individual Script Usage
```bash
# Full workflow for a framework
./tools/pytorch clean    # Remove existing files
./tools/pytorch sync     # Download source code
./tools/pytorch install  # Set up Python environment
./tools/pytorch schema   # Generate JavaScript schemas
./tools/pytorch metadata # Generate operation metadata
```

### Build System Integration
The scripts integrate with the main build orchestration system, allowing batch operations across all frameworks. The generated files (`*-proto.js`, `*-schema.js`, `*-metadata.json`) are then consumed by the corresponding ModelFactory implementations in Netron's model loading system.

Sources: [tools/pytorch:76-85](), [tools/onnx:126-135](), [tools/tf:88-97]()

---

# Page: Protocol Buffer and FlatBuffer Support

# Protocol Buffer and FlatBuffer Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/armnn-schema.js](source/armnn-schema.js)
- [source/circle-metadata.json](source/circle-metadata.json)
- [source/circle-schema.js](source/circle-schema.js)
- [source/flatbuffers.js](source/flatbuffers.js)
- [source/mnn-schema.js](source/mnn-schema.js)
- [source/mslite-metadata.json](source/mslite-metadata.json)
- [source/mslite-schema.js](source/mslite-schema.js)
- [source/onnx-proto.js](source/onnx-proto.js)
- [source/onnx-schema.js](source/onnx-schema.js)
- [source/paddle-schema.js](source/paddle-schema.js)
- [source/protobuf.js](source/protobuf.js)
- [source/pytorch-proto.js](source/pytorch-proto.js)
- [source/pytorch-schema.js](source/pytorch-schema.js)
- [source/tf-proto.js](source/tf-proto.js)
- [source/tflite-metadata.json](source/tflite-metadata.json)
- [source/tflite-schema.js](source/tflite-schema.js)
- [tools/flatc.js](tools/flatc.js)
- [tools/protoc.js](tools/protoc.js)

</details>



This page documents how Netron implements support for Protocol Buffer and FlatBuffer serialization formats, which are the foundation for parsing many machine learning model formats. For information about the overall model loading system, see [Model Loading System](#3).

## Overview

Protocol Buffers (protobuf) and FlatBuffers are binary serialization formats used by many machine learning frameworks to store model definitions. Netron implements custom parsers for these formats to efficiently decode model structures without requiring the original protobuf or flatbuffer compiler dependencies.

### Serialization Format Architecture

```mermaid
flowchart TD
    subgraph "Model Files"
        TF["TensorFlow .pb"] 
        ONNX["ONNX .onnx"]
        TFLite["TensorFlow Lite .tflite"]
        MNN["MNN .mnn"]
        MSLite["MindSpore Lite .ms"]
        PyTorch["PyTorch .pt"]
        Other["Other formats"]
    end

    subgraph "Binary Format Parsers"
        Protobuf["protobuf.BinaryReader"]
        Flatbuffers["flatbuffers.BinaryReader"]
    end

    subgraph "Schema Definitions"
        ProtobufSchemas["Framework-specific Proto\n- tensorflow (tf-proto.js)\n- onnx (onnx-proto.js)\n- torch (pytorch-proto.js)"]
        FlatbufferSchemas["Framework-specific Schema\n- tflite (tflite-schema.js)\n- mindspore.schema (mslite-schema.js)\n- MNN (mnn-schema.js)"]
    end

    subgraph "Model Factories"
        TFFactory["tf.ModelFactory"]
        ONNXFactory["onnx.ModelFactory"]
        TFLiteFactory["tflite.ModelFactory"]
        MNNFactory["mnn.ModelFactory"]
        MSLiteFactory["mslite.ModelFactory"]
        PyTorchFactory["pytorch.ModelFactory"]
    end

    TF --> Protobuf
    ONNX --> Protobuf
    PyTorch --> Protobuf
    TFLite --> Flatbuffers
    MNN --> Flatbuffers
    MSLite --> Flatbuffers
    Other --> Protobuf
    Other --> Flatbuffers

    Protobuf --> ProtobufSchemas
    Flatbuffers --> FlatbufferSchemas

    ProtobufSchemas --> TFFactory
    ProtobufSchemas --> ONNXFactory
    ProtobufSchemas --> PyTorchFactory
    FlatbufferSchemas --> TFLiteFactory
    FlatbufferSchemas --> MNNFactory
    FlatbufferSchemas --> MSLiteFactory
```

Sources: [source/protobuf.js](), [source/flatbuffers.js](), [source/tf-proto.js](), [source/onnx-proto.js](), [source/tflite-schema.js](), [source/mnn-schema.js](), [source/mslite-schema.js]()

## Protobuf Implementation

### Core Components

Netron implements a custom Protocol Buffer parser in `protobuf.js` that handles binary protobuf data without requiring the original protobuf compiler. The implementation focuses on performance and minimal dependencies.

```mermaid
classDiagram
    class BinaryReader {
        +length
        +position
        +signature()
        +decode()
        +uint32()
        +int32()
        +sint32()
        +int64()
        +uint64()
        +sint64()
        +bool()
        +string()
        +bytes()
        +float()
        +double()
        +array(obj, item, tag)
        +floats(obj, tag)
        +doubles(obj, tag)
        +skipType(type)
    }
    
    class BufferReader {
        -_buffer
        -_length
        -_position
        -_utf8Decoder
        +byte()
        +uint16()
        +uint32()
        +float32()
        +float64()
        +read(offset, length)
        +varint()
    }
    
    class StreamReader {
        -_stream
        -_length
        -_position
        -_utf8Decoder
        +byte()
        +uint16()
        +uint32()
        +float32()
        +float64()
        +read(offset, length)
        +varint()
    }
    
    BinaryReader <|-- BufferReader
    BinaryReader <|-- StreamReader
```

Sources: [source/protobuf.js:6-813]()

The `BinaryReader` class provides key methods for decoding different data types from a binary buffer according to Protocol Buffer encoding rules. The implementation supports two reader types:

1. `BufferReader`: Operates directly on Uint8Array buffers in memory
2. `StreamReader`: Designed for streaming large files from disk with minimal memory footprint

Key protobuf decoding methods include:

- `signature()`: Analyzes the binary data to identify protobuf structure
- `decode()`: Recursively decodes messages and their fields
- Variable-length integer decoding (varint) via `uint32()`, `int64()`, etc.
- String and bytes decoding with UTF-8 support
- Fixed-width numeric types (int32, float32, etc.)
- Repeated field handling with `array()`, `floats()`, and `doubles()`
- Message skipping for selective parsing via `skipType()`

### Framework-Specific Protobuf Schemas

Netron contains framework-specific JavaScript classes that mirror the original protobuf definitions for each ML framework. These schema files define how binary protobuf data should be interpreted for particular model formats.

```mermaid
classDiagram
    class tensorflow {
        +SavedModel
        +MetaGraphDef
        +GraphDef
        +NodeDef
        +TensorShapeProto
        +TensorProto
        +AttributeProto
        +OpDef
        +SignatureDef
        +TensorInfo
    }
    
    class onnx {
        +ModelProto
        +GraphProto
        +NodeProto
        +AttributeProto
        +TensorProto
        +TypeProto
        +ValueInfoProto
        +TensorShapeProto
    }
    
    class torch {
        +RecordRef
        +TensorDef
        +AttributeDef
        +ParameterDef
        +ModuleDef
    }
    
    tensorflow --> "tf-proto.js"
    onnx --> "onnx-proto.js"
    torch --> "pytorch-proto.js"
```

For example, `tf-proto.js` contains JavaScript class definitions for TensorFlow's protobuf messages:

```javascript
tensorflow.SavedModel = class SavedModel {
    constructor() {
        this.meta_graphs = [];
    }
    
    static decode(reader, length) {
        const message = new tensorflow.SavedModel();
        const end = length === undefined ? reader.length : reader.position + length;
        while (reader.position < end) {
            const tag = reader.uint32();
            switch (tag >>> 3) {
                case 1:
                    message.saved_model_schema_version = reader.int64();
                    break;
                case 2:
                    message.meta_graphs.push(tensorflow.MetaGraphDef.decode(reader, reader.uint32()));
                    break;
                default:
                    reader.skipType(tag & 7);
                    break;
            }
        }
        return message;
    }
    
    static decodeText(reader) {
        // Text format decoding
    }
    
    static decodeJson(obj) {
        // JSON format decoding
    }
}
```

Sources: [source/tf-proto.js:5-63](), [source/onnx-proto.js:19-167](), [source/pytorch-proto.js:5-84]()

Each model format has corresponding schema classes with three key decoding methods:
- `decode()`: Interprets binary protobuf data
- `decodeText()`: Handles text format protobuf (for debugging)
- `decodeJson()`: Processes JSON representations

The implementation uses a tag-based approach to recognize fields, mirroring how protocol buffers work internally. Field numbers are encoded in the binary format as tags, and the schema classes map these to the appropriate property names and types.

## FlatBuffer Implementation

### Core Components

Netron's FlatBuffer implementation in `flatbuffers.js` provides a custom parser for the FlatBuffer binary format. Similar to the protobuf implementation, it avoids dependencies on the original FlatBuffer compiler.

```mermaid
classDiagram
    class BinaryReader {
        +static open(data, offset)
        +root
        +identifier
        +length
        +position
        +bool(offset)
        +bool_(position, offset, defaultValue)
        +int8(offset)
        +int8_(position, offset, defaultValue)
        +int16(offset)
        +int16_(position, offset, defaultValue)
        +int32(offset)
        +int32_(position, offset, defaultValue)
        +int64(offset)
        +int64_(position, offset, defaultValue)
        +uint8(offset)
        +uint8_(position, offset, defaultValue)
        +uint16(offset)
        +uint16_(position, offset, defaultValue)
        +uint32(offset)
        +uint32_(position, offset, defaultValue)
        +float32(offset)
        +float32_(position, offset, defaultValue)
        +float64(offset)
        +float64_(position, offset, defaultValue)
        +string(offset, encoding)
        +string_(position, offset, defaultValue)
        +array(position, offset, constructor)
        +table(position, offset, decode)
        +tables(position, offset, decode)
        +union(position, offset, decode)
        +__offset(position, offset)
    }
    
    class BufferReader {
        -_buffer
        -_length
        -_view
        +read(position, length)
        +int8(position)
        +uint8(position)
        +int16(position)
        +uint16(position)
        +int32(position)
        +uint32(position)
        +int64(position)
        +uint64(position)
        +float32(position)
        +float64(position)
    }
    
    class StreamReader {
        -_stream
        -_length
        -_position
        +read(position, length)
        +int8(position)
        +uint8(position)
        +int16(position)
        +uint16(position)
        +int32(position)
        +uint32(position)
        +int64(position)
        +uint64(position)
        +float32(position)
        +float64(position)
    }
    
    BinaryReader <|-- BufferReader
    BinaryReader <|-- StreamReader
```

Sources: [source/flatbuffers.js:4-140]()

The key difference in FlatBuffer implementation compared to protobuf is the memory layout approach:

- FlatBuffers use fixed offsets and in-place access
- Fields are accessed via offset calculations from table positions
- The implementation supports indirection via vtables for efficient memory layout
- Helper methods with underscore suffix (e.g., `int32_()`) handle optional fields with default values
- The `table()`, `tables()`, and `union()` methods handle complex nested structures

### Framework-Specific FlatBuffer Schemas

Netron includes JavaScript schema files for each FlatBuffer-based model format, which define how to interpret the binary data. These schema files contain classes with static `decode` methods to create JavaScript objects from binary data.

```mermaid
classDiagram
    class tflite {
        +TensorType
        +BuiltinOperator
        +BuiltinOptions
        +Tensor
        +QuantizationParameters
        +Model
        +SubGraph
        +Operator
        +OperatorCode
    }
    
    class mindspore.schema {
        +ResizeMethod
        +CoordinateTransformMode
        +Format
        +ActivationType
        +ReduceMode
        +PoolMode
        +PadMode
        +PrimitiveType
        +Tensor
        +Attribute
    }
    
    class MNN {
        +NetSource
        +DataType
        +MNN_DATA_FORMAT
        +Blob
        +Attribute
        +Convolution2DCommon
        +Pool
        +Tensor
    }
    
    tflite --> "tflite-schema.js"
    mindspore.schema --> "mslite-schema.js"
    MNN --> "mnn-schema.js"
```

For example, in `tflite-schema.js`:

```javascript
tflite.TensorType = {
    FLOAT32: 0,
    FLOAT16: 1,
    INT32: 2,
    UINT8: 3,
    INT64: 4,
    STRING: 5,
    BOOL: 6,
    INT16: 7,
    COMPLEX64: 8,
    INT8: 9,
    // ...other types
};

tflite.Tensor = class Tensor {
    static decode(reader, position) {
        const $ = new tflite.Tensor();
        $.shape = reader.array(position, 4, Int32Array);
        $.type = reader.int8_(position, 6, 0);
        $.buffer = reader.uint32_(position, 8, 0);
        $.name = reader.string_(position, 10, null);
        $.quantization = reader.table(position, 12, tflite.QuantizationParameters);
        $.is_variable = reader.bool_(position, 14, false);
        $.sparsity = reader.table(position, 16, tflite.SparsityParameters);
        $.shape_signature = reader.array(position, 18, Int32Array);
        $.has_rank = reader.bool_(position, 20, false);
        $.variant_tensors = reader.tables(position, 22, tflite.VariantSubType);
        return $;
    }
    
    static decodeText(reader, json) {
        const $ = new tflite.Tensor();
        $.shape = reader.array(json.shape, Int32Array);
        $.type = tflite.TensorType[json.type];
        $.buffer = reader.value(json.buffer, 0);
        $.name = reader.value(json.name, null);
        $.quantization = reader.object(json.quantization, tflite.QuantizationParameters);
        $.is_variable = reader.value(json.is_variable, false);
        $.sparsity = reader.object(json.sparsity, tflite.SparsityParameters);
        $.shape_signature = reader.array(json.shape_signature, Int32Array);
        $.has_rank = reader.value(json.has_rank, false);
        $.variant_tensors = reader.objects(json.variant_tensors, tflite.VariantSubType);
        return $;
    }
}
```

Sources: [source/tflite-schema.js:234-265](), [source/mnn-schema.js:44-76](), [source/mslite-schema.js:128-173]()

Each schema file defines:
- Enumeration types (like `TensorType`, `BuiltinOperator`)
- Class definitions for each table type in the FlatBuffer schema
- `decode()` methods that map binary data to JavaScript objects
- `decodeText()` methods for text-based representations (debugging)

## Parsing Process

The following diagram illustrates how model data flows through the parsing process:

```mermaid
flowchart TD
    subgraph "Input"
        ModelFile["Model File"]
    end
    
    subgraph "ModelFactoryService"
        Identify["Identify Format\nvia signature()"]
        Open["Open File\nvia ModelFactory.open()"]
    end
    
    subgraph "Binary Parsing"
        Reader["Create Binary Reader\nprotobuf.BinaryReader or\nflatbuffers.BinaryReader"]
        Schema["Apply Schema Definition\n(tensorflow, tflite, mindspore.schema)"]
        Decode["Decode Messages/Tables\nvia static decode() methods"]
    end
    
    subgraph "Model Construction"
        Map["Map to Internal Representation\nModel, Graph, Node, Parameter"]
        Metadata["Apply Metadata\n(tf-metadata.json, tflite-metadata.json, etc)"]
        Create["Create Model Object"]
    end
    
    ModelFile --> Open
    Open --> Identify
    Identify --> Reader
    Reader --> Schema
    Schema --> Decode
    Decode --> Map
    Map --> Metadata
    Metadata --> Create
```

Sources: [source/protobuf.js:6-177](), [source/flatbuffers.js:4-45](), [source/tf-proto.js:11-106](), [source/tflite-schema.js:234-265]()

The parsing process follows these steps:

1. **Format Identification**: The `ModelFactoryService` identifies the model format using signature detection
2. **Reader Creation**: A binary reader is created based on the format (Protocol Buffer or FlatBuffer)
3. **Schema Application**: The appropriate schema is applied to interpret the binary data
4. **Decoding**: The binary data is decoded into JavaScript objects using the schema's `decode()` methods
5. **Mapping**: The decoded objects are mapped to Netron's internal representation (Model, Graph, Node)
6. **Metadata Application**: Framework-specific metadata is applied to enhance the model representation
7. **Model Creation**: A complete model object is created for visualization

## Schema Generation

Netron maintains framework-specific schema files that mirror the original protobuf/flatbuffer definitions. These schemas are generated and updated using custom tools.

### Protocol Buffer Schema Generation

The Protocol Buffer schemas are generated using the `protoc.js` tool, which parses `.proto` files and generates JavaScript classes with corresponding decode methods.

```mermaid
flowchart TD
    subgraph "External Sources"
        TFProto[".proto files from TensorFlow\n- saved_model.proto\n- graph.proto\n- tensor.proto"]
        ONNXProto[".proto files from ONNX\n- onnx.proto\n- onnx-ml.proto"]
        PyTorchProto[".proto files from PyTorch\n- torch.proto\n- caffe2.proto"]
    end
    
    subgraph "Tools"
        ProtocJS["tools/protoc.js\nprotoc.Root\nprotoc.Parser\nprotoc.Type"]
    end
    
    subgraph "Generated Schemas"
        TFJS["source/tf-proto.js\ntensorflow namespace"]
        ONNXJS["source/onnx-proto.js\nonnx namespace"]
        PyTorchJS["source/pytorch-proto.js\ntorch namespace"]
    end
    
    TFProto --> ProtocJS
    ONNXProto --> ProtocJS
    PyTorchProto --> ProtocJS
    
    ProtocJS --> TFJS
    ProtocJS --> ONNXJS
    ProtocJS --> PyTorchJS
```

Sources: [tools/protoc.js:7-1942](), [tools/protoc.js:142-254]()

The `protoc.js` tool implements a custom Protocol Buffer compiler that:
1. Parses `.proto` files using `protoc.Parser`
2. Builds a type system with `protoc.Root`, `protoc.Namespace`, and `protoc.Type`
3. Generates JavaScript classes with `decode()`, `decodeText()`, and `decodeJson()` methods
4. Handles message nesting, enumerations, and field types

### FlatBuffer Schema Generation

FlatBuffer schemas are generated using the `flatc.js` tool, which parses `.fbs` files and creates JavaScript schema files:

```mermaid
flowchart TD
    subgraph "External Sources"
        TFLiteFBS[".fbs files from TFLite\n- schema.fbs"]
        MNNFBS[".fbs files from MNN\n- MNN.fbs"]
        MSLiteFBS[".fbs files from MindSpore\n- schema.fbs"]
    end
    
    subgraph "Tools"
        FlatcJS["tools/flatc.js\nflatc.Parser\nflatc.Root\nflatc.Type"]
        MNNTool["tools/mnn\nDownloads latest schema"]
        MSLiteTool["tools/mslite\nDownloads latest schema"]
    end
    
    subgraph "Generated Schemas"
        TFLiteJS["source/tflite-schema.js\ntflite namespace"]
        MNNJS["source/mnn-schema.js\nMNN namespace"]
        MSLiteJS["source/mslite-schema.js\nmindspore.schema namespace"]
    end
    
    TFLiteFBS --> FlatcJS
    MNNFBS --> MNNTool
    MSLiteFBS --> MSLiteTool
    
    MNNTool --> FlatcJS
    MSLiteTool --> FlatcJS
    
    FlatcJS --> TFLiteJS
    FlatcJS --> MNNJS
    FlatcJS --> MSLiteJS
```

Sources: [tools/flatc.js:7-1942](), [tools/mnn](), [tools/mslite]()

The `flatc.js` tool implements a custom FlatBuffer compiler that:
1. Parses `.fbs` schema files using `flatc.Parser`
2. Builds a type system with `flatc.Root`, `flatc.Namespace`, and `flatc.Type`
3. Generates JavaScript classes with `decode()` and `decodeText()` methods
4. Handles tables, structs, unions, and enumerations

Framework-specific tools like `tools/mnn` and `tools/mslite` fetch the latest schema definitions from source repositories to keep Netron's parsers up-to-date with the latest framework versions.

## Framework Support through Metadata

In addition to schema files for binary parsing, Netron provides metadata files (like `tflite-metadata.json` and `mslite-metadata.json`) that contain human-readable information about operators, attributes, and other model components.

```mermaid
flowchart TD
    subgraph "Binary Schema Files"
        TFProto["tf-proto.js\ntensorflow namespace"]
        ONNXProto["onnx-proto.js\nonnx namespace"]
        PyTorchProto["pytorch-proto.js\ntorch namespace"]
        TFLiteSchema["tflite-schema.js\ntflite namespace"]
        MNNSchema["mnn-schema.js\nMNN namespace"]
        MSLiteSchema["mslite-schema.js\nmindspore.schema namespace"]
    end
    
    subgraph "Metadata Files"
        TFMeta["tf-metadata.json\nOperator definitions"]
        ONNXMeta["onnx-metadata.json\nOperator definitions"]
        PyTorchMeta["pytorch-metadata.json\nOperator definitions"]
        TFLiteMeta["tflite-metadata.json\nOperator definitions"]
        MNNMeta["mnn-metadata.json\nOperator definitions"]
        MSLiteMeta["mslite-metadata.json\nOperator definitions"]
    end
    
    subgraph "Model Factories"
        TFFactory["tf.ModelFactory"]
        ONNXFactory["onnx.ModelFactory"]
        PyTorchFactory["pytorch.ModelFactory"]
        TFLiteFactory["tflite.ModelFactory"]
        MNNFactory["mnn.ModelFactory"]
        MSLiteFactory["mslite.ModelFactory"]
    end
    
    TFProto --> TFFactory
    ONNXProto --> ONNXFactory
    PyTorchProto --> PyTorchFactory
    TFLiteSchema --> TFLiteFactory
    MNNSchema --> MNNFactory
    MSLiteSchema --> MSLiteFactory
    
    TFMeta --> TFFactory
    ONNXMeta --> ONNXFactory
    PyTorchMeta --> PyTorchFactory
    TFLiteMeta --> TFLiteFactory
    MNNMeta --> MNNFactory
    MSLiteMeta --> MSLiteFactory
```

These metadata files complement the binary parsing by providing:

- Operator descriptions and categories
- Parameter names and descriptions
- Default values for attributes
- Type information for inputs and outputs
- Documentation links

Example metadata entry from `mslite-metadata.json`:

```json
{
  "name": "Conv2DFusion",
  "category": "Layer",
  "attributes": [
    { "name": "format", "type": "Format", "default": "NCHW" },
    { "name": "kernel_size", "type": "int64[]", "default": 0 },
    { "name": "stride", "type": "int64[]", "default": 0 },
    { "name": "dilation", "type": "int64[]", "default": 0 },
    { "name": "pad_mode", "type": "PadMode", "default": "PAD" },
    { "name": "pad_list", "type": "int64[]", "default": 0 },
    { "name": "mode", "type": "int64", "default": 0 },
    { "name": "group", "type": "int64", "default": 0 },
    { "name": "in_channel", "type": "int64", "default": 0 },
    { "name": "out_channel", "type": "int64", "default": 0 },
    { "name": "activation_type", "type": "ActivationType", "default": "NO_ACTIVATION" }
  ]
}
```

Table of frameworks and their serialization format support:

| Framework | Serialization Format | Schema File | Metadata File |
|-----------|----------------------|-------------|---------------|
| TensorFlow | Protocol Buffer | tf-proto.js | tf-metadata.json |
| ONNX | Protocol Buffer | onnx-proto.js | onnx-metadata.json |
| PyTorch | Protocol Buffer | pytorch-proto.js | pytorch-metadata.json |
| TensorFlow Lite | FlatBuffer | tflite-schema.js | tflite-metadata.json |
| MNN | FlatBuffer | mnn-schema.js | mnn-metadata.json |
| MindSpore Lite | FlatBuffer | mslite-schema.js | mslite-metadata.json |

Sources: [source/tflite-metadata.json:1-610](), [source/mslite-metadata.json:1-618]()

## Integration with Model Loading System

The Protocol Buffer and FlatBuffer parsers serve as the foundation for model loading in Netron. When a model file is loaded, the appropriate ModelFactory identifies the format, selects the appropriate parser, and uses the framework-specific schema files to decode the binary data.

This integration enables Netron to support a wide range of model formats with minimal dependencies, making it suitable for web-based and desktop deployments.

For more information about how these parsers fit into the overall model loading system, see [Model Loading System](#3) and [Framework-Specific Loaders](#3.3).

Sources: [source/protobuf.js](), [source/flatbuffers.js]()

---

# Page: Graph Visualization System

# Graph Visualization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/armnn-metadata.json](source/armnn-metadata.json)
- [source/caffe2-metadata.json](source/caffe2-metadata.json)
- [source/dagre.js](source/dagre.js)
- [source/dl4j-metadata.json](source/dl4j-metadata.json)
- [source/grapher.css](source/grapher.css)
- [source/grapher.js](source/grapher.js)
- [source/keras-metadata.json](source/keras-metadata.json)
- [source/torch-metadata.json](source/torch-metadata.json)
- [source/worker.js](source/worker.js)

</details>



The Graph Visualization System in Netron is responsible for rendering neural network models as interactive graphs. It converts abstract model representations into visual diagrams that users can explore and analyze. This system handles graph layout, rendering, and user interaction, enabling effective visualization of complex network architectures.

## Architecture Overview

The graph visualization system is built around several key components that work together to transform model representations into interactive diagrams.

```mermaid
flowchart TB
    subgraph "Input"
        ModelGraph["Model Graph Structure"]
    end

    subgraph "Graph Visualization System"
        GrapherJS["grapher.Graph Class"]
        DagreJS["dagre.layout Algorithm"]
        Worker["worker.js Background Worker"]
        SVGRenderer["SVG DOM Elements"]
        
        GrapherJS --> DagreJS
        DagreJS -.-> Worker
        GrapherJS --> SVGRenderer
    end

    subgraph "Output"
        SVG["Interactive SVG Graph"]
        Interaction["User Interaction\n(zoom, pan, select)"]
        
        SVG --> Interaction
        Interaction --> SVG
    end

    ModelGraph --> GrapherJS
```

Sources:
- [source/grapher.js:4-324]()
- [source/dagre.js:2-705]()
- [source/worker.js:1-32]()

## Core Components

### Graph Data Structure

The graph is represented by a custom data structure in the `grapher.Graph` class. This structure maintains collections of nodes and edges and supports compound graphs (graphs where nodes can contain other nodes).

```mermaid
classDiagram
    class "grapher.Graph" {
        -_nodes: Map
        -_edges: Map
        -_focusable: Map
        -_focused: null
        -_children: Map
        -_parent: Map
        +setNode(node)
        +setEdge(edge)
        +setParent(node, parent)
        +nodes()
        +edges()
        +hasNode(key)
        +node(key)
        +edge(v, w)
        +parent(key)
        +children(key)
        +build(document)
        +measure()
        +layout(worker)
        +update()
    }
```

The graph structure supports:
- Nodes with associated labels and attributes
- Edges connecting nodes
- Parent-child relationships for hierarchical graphs
- Focus and interaction states
- Event handling for interactive elements

Sources:
- [source/grapher.js:4-104]()
- [source/grapher.js:106-210]() - Build method
- [source/grapher.js:212-300]() - Layout method
- [source/grapher.js:302-324]() - Update method

### Layout System

The layout system uses the Dagre algorithm to position nodes and edges in a way that effectively visualizes the network structure. Dagre is a JavaScript implementation of a directed graph layout algorithm that produces hierarchical layouts.

```mermaid
flowchart TD
    Input["Input Graph\n(Nodes & Edges)"]
    
    subgraph "Dagre Layout Process"
        Acyclic["acyclic_run\nRemove Cycles"]
        Rank["rank\nAssign Ranks"]
        NestingGraph["nestingGraph_run\nHandle Compound Graphs"]
        RemoveEmptyRanks["removeEmptyRanks"]
        Normalize["normalize\nBreak Long Edges"]
        Position["position\nPosition Nodes"]
        RouteEdges["routeEdges\nRoute Edge Paths"]
        Cleanup["nestingGraph_cleanup\nCleanup"]
    end
    
    Output["Positioned Graph"]
    
    Input --> Acyclic
    Acyclic --> Rank
    Rank --> NestingGraph
    NestingGraph --> RemoveEmptyRanks
    RemoveEmptyRanks --> Normalize
    Normalize --> Position
    Position --> RouteEdges
    RouteEdges --> Cleanup
    Cleanup --> Output
```

The layout algorithm:
1. Removes cycles in the graph (temporarily reverses some edges)
2. Assigns ranks (vertical positions) to nodes using network simplex algorithm
3. Handles compound graphs (clusters) with nesting
4. Removes empty ranks and normalizes the graph
5. Positions nodes within their ranks
6. Routes edges with proper paths and coordinates
7. Restores the original edge directions

For large graphs, the layout process can be offloaded to a background worker thread to maintain UI responsiveness.

Sources:
- [source/dagre.js:8-32]() - Main layout function
- [source/dagre.js:116-159]() - Acyclic processing
- [source/dagre.js:179-517]() - Rank assignment
- [source/dagre.js:591-652]() - Nesting graph handling
- [source/dagre.js:705-1000]() - Position calculation
- [source/worker.js:1-32]() - Worker thread implementation

### Rendering System

The rendering system converts the laid-out graph into SVG elements for display. Different SVG groups are created for various parts of the graph:

```mermaid
flowchart TD
    Origin["SVG #origin Element"]
    Origin --> Clusters["clusters Group"]
    Origin --> EdgePaths["edge-paths Group"]
    Origin --> EdgePathsHitTest["edge-paths-hit-test Group"]
    Origin --> EdgeLabels["edge-labels Group"]
    Origin --> Nodes["nodes Group"]
    
    subgraph "Edge Elements"
        EdgePaths --> EdgePathsDefs["defs Element"]
        EdgePathsDefs --> Markers["Arrow Markers\n(arrowhead, arrowhead-select, arrowhead-hover)"]
        EdgePaths --> Paths["SVG Path Elements\nwith marker-end"]
        EdgeLabels --> Labels["Edge Label Elements"]
    end
    
    subgraph "Node Elements"
        Nodes --> NodeElements["Node Elements"]
        NodeElements --> NodeBorders["Border Paths"]
        NodeElements --> Headers["Node Headers"]
        NodeElements --> ArgumentLists["Argument Lists"]
        Headers --> HeaderEntries["Header Entries\n(type, name, etc.)"]
        ArgumentLists --> Arguments["Arguments\n(inputs, attributes)"]
    end
```

The rendering process:
1. Creates appropriate SVG groups for different graph elements
2. Renders nodes with their headers, borders, and argument lists
3. Renders edges with proper arrow markers and paths
4. Adds hitboxes for user interaction (edge-paths-hit-test)
5. Sets up event handlers for interactive elements
6. Applies CSS styles for different node types and states

Sources:
- [source/grapher.js:106-210]() - Build method
- [source/grapher.js:326-424]() - Node class
- [source/grapher.js:425-575]() - Node.Header class
- [source/grapher.js:577-672]() - ArgumentList class
- [source/grapher.css:1-145]() - Styling for graph elements

### Worker-based Layout

For large graphs, layout calculations can be performance-intensive. The system uses a web worker to perform these calculations in a background thread, preventing UI freezes.

```mermaid
sequenceDiagram
    participant Graph as "grapher.Graph"
    participant Worker as "worker.js"
    participant Dagre as "dagre.layout"
    
    Graph->>Worker: worker.request({type: 'dagre.layout', nodes, edges, layout, state})
    Note right of Worker: Shows progress dialog for large graphs
    Worker->>Dagre: import('./dagre.js')
    Worker->>Dagre: dagre.layout(nodes, edges, layout, state)
    Note over Dagre: Performs layout algorithm in background thread
    Dagre->>Worker: Return positioned nodes and edges
    Worker->>Graph: postMessage with positioned elements
    Graph->>Graph: Update node and edge positions
    Graph->>Graph: Call update() to refresh SVG
```

The worker implementation:
1. Receives graph structure and layout configuration via message
2. Dynamically imports the dagre.js module
3. Performs the layout algorithm in a separate thread
4. Returns the positioned nodes and edges to the main thread
5. Shows a progress dialog for very large graphs (>3000 nodes)

Sources:
- [source/worker.js:1-32]() - Worker implementation
- [source/grapher.js:222-291]() - Layout method with worker handling

## Interaction Model

The graph visualization system includes robust support for user interactions:

### Selection and Focus

Users can select nodes or edges to highlight them and view their properties. The system maintains focus states and provides visual feedback for the selected elements.

```mermaid
stateDiagram-v2
    [*] --> Normal
    Normal --> Hover: pointerover
    Hover --> Selected: click
    Hover --> Normal: pointerleave
    Selected --> Normal: deselect
```

Sources:
- [source/grapher.js:138-163]()
- [source/view.js:264-283]()

### Navigation Controls

The system includes controls for:
- Zooming in and out of the graph
- Panning by dragging
- Automatic scrolling to selected elements

```mermaid
flowchart LR
    subgraph "Zoom Controls"
        ZoomIn["Zoom In Function"]
        ZoomOut["Zoom Out Function"]
        ResetZoom["Reset Zoom Function"]
        MouseWheel["Mouse Wheel Handler"]
        Pinch["Pinch Gesture Handler"]
    end
    
    subgraph "Pan Controls"
        PointerDown["Pointer Down Handler"]
        PointerMove["Pointer Move Handler"]
        PointerUp["Pointer Up Handler"]
    end
    
    subgraph "Navigation"
        ScrollTo["Scroll To Function"]
    end
```

The system supports multiple input methods:
- Mouse wheel for zooming or scrolling (configurable)
- Touch gestures for mobile devices
- Pointer events for dragging/panning

Sources:
- [source/view.js:361-372]()
- [source/view.js:405-426]() - Zoom handling
- [source/view.js:428-485]() - Pointer event handling
- [source/view.js:487-522]() - Touch event handling
- [source/view.js:555-568]() - Mouse wheel handler
- [source/view.js:571-642]() - ScrollTo function

## Styling System

The visualization system uses CSS for styling graph elements, with specialized styles for different node types and states.

```mermaid
flowchart TD
    subgraph "Node Type Styling"
        Function["node-item-function"]
        Type["node-item-type"]
        Layer["node-item-type-layer"]
        Activation["node-item-type-activation"]
        Pool["node-item-type-pool"]
        Normalization["node-item-type-normalization"]
        Dropout["node-item-type-dropout"]
        Shape["node-item-type-shape"]
        Tensor["node-item-type-tensor"]
        Transform["node-item-type-transform"]
        Data["node-item-type-data"]
        Quantization["node-item-type-quantization"]
        Attention["node-item-type-attention"]
    end
    
    subgraph "Element Styling"
        Node["node"]
        NodeItem["node-item"]
        NodeBorder["node-border"]
        NodeArgument["node-argument"]
        NodeArgumentList["node-argument-list"]
        EdgePath["edge-path"]
        EdgeLabel["edge-label"]
        Cluster["cluster"]
    end
    
    subgraph "State Styling"
        Select["select"]
        Hover[":hover"]
        EdgePathControl["edge-path-control-dependency"]
    end
    
    subgraph "Dark Mode Support"
        DarkMode["@media (prefers-color-scheme: dark)"]
    end
```

The styling system includes:

1. **Node Type Styling**:
   - Different colors and styles for various node types (layer, activation, pool, etc.)
   - Special styling for function nodes, input nodes, and constant nodes

2. **Element Styling**:
   - Base styles for nodes, edges, borders, and text elements
   - Argument list and argument styling
   - Edge paths and arrow markers

3. **State Styling**:
   - Selected elements (highlighted with red border)
   - Hover states for interactive elements
   - Special styling for control dependency edges (dashed lines)

4. **Dark Mode Support**:
   - Complete dark mode theme with adjusted colors
   - Maintains readability in both light and dark modes

Sources:
- [source/grapher.css:1-145]()

## Graph Layout Configuration

The layout algorithm can be configured with various parameters to control how the graph is arranged:

| Parameter | Description | Default in Netron |
|-----------|-------------|-------------------|
| `rankdir` | Direction of layout (TB, BT, LR, RL) | `LR` for horizontal layout |
| `ranker` | Ranking algorithm (network-simplex, tight-tree, longest-path) | `network-simplex` (or `longest-path` for large graphs) |
| `nodesep` | Horizontal separation between nodes | 20 pixels |
| `ranksep` | Vertical separation between ranks | 20 pixels |
| `align` | Node alignment within ranks | Not explicitly set |
| `edgesep` | Minimum separation between edges | Not explicitly set |
| `marginx` | Horizontal margin | Not explicitly set |
| `marginy` | Vertical margin | Not explicitly set |

The layout direction is determined by the `direction` option in the graph, with a special case for graphs with no edges:

```javascript
// Determine if the graph should be rotated
const direction = this.options.direction;
const rotate = edges.length === 0 ? direction === 'vertical' : direction !== 'vertical';
if (rotate) {
    layout.rankdir = 'LR';
}
```

For very large graphs (>3000 nodes), Netron automatically switches to the faster `longest-path` ranker:

```javascript
if (nodes.length > 3000) {
    layout.ranker = 'longest-path';
}
```

Sources:
- [source/dagre.js:505-516]() - Ranker selection
- [source/grapher.js:244-257]() - Layout configuration

## Node Structure and Customization

The graph visualization system provides a flexible node structure that can be customized for different types of neural network components.

```mermaid
classDiagram
    class "grapher.Node" {
        -_blocks: Array
        +header()
        +list()
        +canvas()
        +build(document, parent)
        +measure()
        +layout()
        +update()
        +select()
        +deselect()
    }
    
    class "grapher.Node.Header" {
        -_entries: Array
        +add(id, classList, content, tooltip, handler)
        +build(document, parent)
        +measure()
        +layout()
        +update()
    }
    
    class "grapher.Node.Header.Entry" {
        +id: string
        +classList: Array
        +content: string
        +tooltip: string
        +handler: function
        +on(event, callback)
        +emit(event, data)
        +build(document, parent)
        +measure()
        +layout()
    }
    
    class "grapher.ArgumentList" {
        -_items: Array
        +argument(name, value)
        +add(value)
        +on(event, callback)
        +emit(event, data)
        +build(document, parent)
        +measure()
        +layout()
        +update()
    }
    
    class "grapher.Argument" {
        +name: string
        +content: any
        +tooltip: string
        +separator: string
        +type: string
        +build(document, parent)
        +measure()
        +layout()
        +update()
    }
    
    grapher.Node --> grapher.Node.Header : contains
    grapher.Node --> grapher.ArgumentList : contains
    grapher.Node.Header --> grapher.Node.Header.Entry : contains
    grapher.ArgumentList --> grapher.Argument : contains
```

A typical node consists of:

1. **Header**: Contains entries for node type, name, and other key information
   - Each entry can have custom styling, tooltips, and event handlers
   - Headers can be styled differently based on node type

2. **Argument List**: Contains inputs, outputs, and attributes
   - Arguments can be simple values or nested nodes
   - Support for arrays of arguments
   - Custom tooltips and event handlers

3. **Border**: Surrounds the node with rounded corners
   - Styling changes for selection state

This structure allows for consistent visualization of different types of neural network components while maintaining flexibility for specialized node types.

Sources:
- [source/grapher.js:326-424]() - Node class
- [source/grapher.js:425-575]() - Node.Header class
- [source/grapher.js:577-672]() - ArgumentList class
- [source/grapher.js:674-750]() - Argument class

## Edge Representation and Styling

The graph visualization system provides a comprehensive way to represent and style edges between nodes.

```mermaid
flowchart LR
    subgraph "Edge Components"
        Path["edge-path\nSVG Path Element"]
        HitTest["edge-paths-hit-test\nWider Path for Interaction"]
        Label["edge-label\nOptional Text Label"]
        Marker["arrowhead\nSVG Marker Element"]
    end
    
    subgraph "Edge States"
        Normal["Normal State"]
        Selected["Selected State\n.select Class"]
        Hover["Hover State\narrowhead-hover"]
    end
    
    subgraph "Edge Types"
        Standard["Standard Edge"]
        Control["Control Dependency\nedge-path-control-dependency"]
    end
    
    Path --> Marker
    Path --> Normal
    Path --> Selected
    HitTest --> Hover
    Standard --> Path
    Control --> Path
```

Key features of edge representation:

1. **Path Rendering**:
   - SVG path elements with marker-end for arrowheads
   - Path calculation based on Dagre layout algorithm
   - Support for self-edges (loops)

2. **Interaction Support**:
   - Separate hit-test layer with wider paths for easier selection
   - Event handlers for hover and click events
   - Visual feedback for hover and selection states

3. **Edge Labels**:
   - Optional labels positioned along the edge
   - Label positioning based on edge direction and layout

4. **Edge Types**:
   - Standard edges with solid lines
   - Control dependency edges with dashed lines
   - Custom styling for different edge types

5. **Edge States**:
   - Normal state with default styling
   - Selected state with highlighted path and arrowhead
   - Hover state with highlighted path and arrowhead

Sources:
- [source/grapher.js:123-169]() - Edge path and hit test creation
- [source/grapher.css:65-79]() - Edge styling

## Dark Mode Support

The graph visualization system includes comprehensive support for dark mode, ensuring readability in both light and dark environments.

```mermaid
flowchart TD
    subgraph "Light Mode"
        LightNode["Node\nBackground: white\nBorder: #333"]
        LightEdge["Edge\nStroke: #000"]
        LightText["Text\nColor: #000"]
        LightSelect["Selection\nColor: rgba(220, 0, 0, 0.9)"]
    end
    
    subgraph "Dark Mode"
        DarkNode["Node\nBackground: #404040\nBorder: #1d1d1d"]
        DarkEdge["Edge\nStroke: #888"]
        DarkText["Text\nColor: #dfdfdf"]
        DarkSelect["Selection\nColor: rgba(192, 0, 0, 0.8)"]
    end
    
    CSS["@media (prefers-color-scheme: dark)"]
    CSS --> DarkNode
    CSS --> DarkEdge
    CSS --> DarkText
    CSS --> DarkSelect
```

The dark mode implementation:

1. **Media Query Detection**:
   - Uses `@media (prefers-color-scheme: dark)` to detect system preference
   - Automatically switches between light and dark themes

2. **Color Adjustments**:
   - Darker backgrounds for nodes and elements
   - Lighter text colors for readability
   - Adjusted opacity for node type colors
   - Modified selection and hover colors

3. **Consistent Visual Hierarchy**:
   - Maintains the same visual structure in both modes
   - Preserves the distinction between different node types
   - Ensures interactive elements remain discoverable

4. **Edge and Arrow Styling**:
   - Lighter edge colors in dark mode
   - Adjusted arrow markers for visibility
   - Consistent selection highlighting

The dark mode styling ensures that the graph visualization remains effective and readable regardless of the user's system preferences or lighting conditions.

Sources:
- [source/grapher.css:84-145]() - Dark mode styling

## Example Graph Rendering Process

The complete process from model to visualization follows these steps:

```mermaid
sequenceDiagram
    participant Model as "Model Object"
    participant View as "View Controller"
    participant Graph as "grapher.Graph"
    participant Dagre as "dagre.layout"
    participant SVG as "SVG Element"
    
    Model->>View: Load model
    View->>Graph: Create graph from model
    Graph->>Graph: Create nodes and edges
    Graph->>Graph: Measure node dimensions
    Graph->>Dagre: Request layout
    Dagre->>Graph: Return positioned elements
    Graph->>SVG: Render elements
    View->>View: Set up interaction handlers
```

Sources:
- [source/view.js:340-348]()
- [source/grapher.js:219-311]()

---

# Page: Graph Layout Algorithm

# Graph Layout Algorithm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/armnn-metadata.json](source/armnn-metadata.json)
- [source/caffe2-metadata.json](source/caffe2-metadata.json)
- [source/dagre.js](source/dagre.js)
- [source/dl4j-metadata.json](source/dl4j-metadata.json)
- [source/grapher.css](source/grapher.css)
- [source/grapher.js](source/grapher.js)
- [source/keras-metadata.json](source/keras-metadata.json)
- [source/torch-metadata.json](source/torch-metadata.json)
- [source/worker.js](source/worker.js)

</details>



This document explains the graph layout algorithm used in Netron to visualize neural network models as directed graphs. The algorithm is responsible for positioning nodes (layers, operations) and routing edges (tensor connections) to create a clear and understandable representation of model structure.

For information about the graph visualization system itself, see [Graph Visualization System](#5).

## Overview

Netron uses a customized implementation of the Dagre algorithm for laying out directed graphs. This algorithm produces hierarchical layouts that are well-suited for neural network models with their typical flow from inputs to outputs. The layout engine positions nodes in discrete ranks (layers) while minimizing edge crossings and maintaining a compact representation.

### Layout Algorithm Process Flow

```mermaid
flowchart TD
    subgraph "Input"
        A["Graph Structure"] --> B["Nodes with dimensions"]
        A --> C["Edges with metadata"]
    end
    
    subgraph "Layout Process"
        D["Cycle Removal"] --> E["Rank Assignment"]
        E --> F["Node Ordering"]
        F --> G["Coordinate Assignment"]
        G --> H["Edge Routing"]
        H --> I["Cycle Restoration"]
    end
    
    subgraph "Output"
        J["Positioned Nodes"]
        K["Path Points for Edges"]
    end
    
    B --> D
    C --> D
    I --> J
    I --> K
```

Sources: [source/dagre.js:8-520](), [source/grapher.js:219-297]()

## Core Components

The layout system in Netron consists of several key components that work together to position nodes and route edges.

```mermaid
flowchart LR
    subgraph "View Layer"
        ViewGrapher["view-grapher.js"]
    end
    
    subgraph "Graph Layer"
        Grapher["grapher.Graph"]
        GrapherLayout["Graph.layout()"]
    end
    
    subgraph "Layout Engine"
        DagreLayout["dagre.layout()"]
        Worker["worker.js\n(background thread)"]
    end
    
    ViewGrapher --> Grapher
    Grapher --> GrapherLayout
    GrapherLayout -->|"Direct call\n(small graphs)"| DagreLayout
    GrapherLayout -->|"Async call\n(large graphs)"| Worker
    Worker --> DagreLayout
    DagreLayout -->|"node positions\nand edge points"| GrapherLayout
```

Sources: [source/dagre.js:8-17](), [source/grapher.js:219-229](), [source/worker.js:1-32]()

## Layout Algorithm in Detail

The Dagre layout algorithm follows a series of well-defined steps to transform a logical graph representation into a visual layout with specific coordinates.

### 1. Graph Preparation and Cycle Handling

Neural network models are typically directed acyclic graphs (DAGs), but some advanced architectures may contain cycles (recurrent connections). The layout algorithm first identifies and temporarily removes cycles by reversing selected edges.

```mermaid
flowchart TD
    subgraph "Cycle Handling"
        A["Identify cycles"] --> B["Reverse selected edges"]
        B --> C["Process graph as DAG"]
        C --> D["Restore original edge directions"]
    end
```

The implementation of cycle handling is found in the `acyclic_run` and `acyclic_undo` functions:

Sources: [source/dagre.js:116-159]()

### 2. Rank Assignment

The algorithm assigns each node to a rank (horizontal or vertical layer), determining the primary axis positioning:

```mermaid
flowchart TD
    subgraph "Rank Assignment Methods"
        A["Network Simplex\n(default)"] 
        B["Tight-Tree\n(medium complexity)"]
        C["Longest-Path\n(fastest, large graphs)"]
    end
    
    D["Input Graph"] --> E["ranker selection"]
    E --> A
    E --> B
    E --> C
    A --> F["Nodes with rank values"]
    B --> F
    C --> F
```

The algorithm supports three ranking methods:
- **Network Simplex**: Default method that optimizes node positioning using network flow techniques
- **Tight-Tree**: Creates a spanning tree with "tight" edges (length equals minimum length)
- **Longest-Path**: Simple algorithm that assigns ranks based on the longest path from a source node (used for large graphs)

For graphs with more than 3000 nodes, Netron automatically switches to the faster 'longest-path' algorithm.

Sources: [source/dagre.js:179-516](), [source/grapher.js:252-255]()

### 3. Node Ordering and Coordinate Assignment

Once ranks are assigned, nodes within each rank are ordered to minimize edge crossings. Final x and y coordinates are determined based on rank, node dimensions, and spacing parameters.

```mermaid
flowchart LR
    subgraph "Example Graph Layout (LR direction)"
        subgraph "Rank 0"
            A["Node A"]
        end
        
        subgraph "Rank 1"
            B["Node B"]
            C["Node C"]
        end
        
        subgraph "Rank 2"
            D["Node D"]
        end
        
        A --> B
        A --> C
        B --> D
        C --> D
    end
```

### 4. Edge Routing

The final step routes edges between nodes, adding bend points where necessary to create a clean visualization. For edges that span multiple ranks, the algorithm creates "dummy" nodes to ensure proper routing.

Sources: [source/dagre.js:522-705]()

## Integration with Netron

The layout algorithm is integrated into Netron through the `layout` method of the `grapher.Graph` class:

### Graph Layout Request Process

```mermaid
sequenceDiagram
    participant View as Graph View
    participant Graph as grapher.Graph
    participant Worker as Worker Thread
    participant Dagre as dagre.layout
    
    View->>Graph: Request layout
    Graph->>Graph: Prepare node data
    Graph->>Graph: Prepare edge data
    Graph->>Graph: Configure layout params
    
    alt Large Graph
        Graph->>Worker: Send layout request
        Worker->>Dagre: Process layout
        Dagre->>Worker: Return positions
        Worker->>Graph: Return result
    else Small Graph
        Graph->>Dagre: Direct layout call
        Dagre->>Graph: Return positions
    end
    
    Graph->>Graph: Apply positions to nodes
    Graph->>Graph: Apply points to edges
    Graph->>View: Layout complete
```

The layout process begins by collecting node and edge information and setting layout parameters:

1. Node information includes dimensions and parent-child relationships
2. Edge information includes connection points and properties like minimum length
3. Layout parameters include node separation, rank separation, and direction

Sources: [source/grapher.js:219-297]()

### Layout Configuration

The layout can be configured with several parameters:

- **rankdir**: Direction of layout ('TB' for top-to-bottom, 'LR' for left-to-right)
- **nodesep**: Horizontal separation between nodes in the same rank (defaults to 20px)
- **ranksep**: Vertical separation between ranks (defaults to 20px)
- **ranker**: Algorithm used for rank assignment ('network-simplex', 'tight-tree', 'longest-path')

Sources: [source/grapher.js:241-255]()

## Worker Thread Implementation

For large graphs, the layout computation can be significant. To prevent UI freezing, Netron can offload the layout calculation to a background thread:

```javascript
// Using worker for layout
const message = await worker.request(
    { 
        type: 'dagre.layout', 
        nodes, 
        edges, 
        layout, 
        state 
    }, 
    2500, 
    'This large graph layout might take a very long time to complete.'
);
```

The worker thread implementation provides a non-blocking interface for the layout algorithm, allowing the UI to remain responsive while processing large models.

Sources: [source/worker.js:1-32](), [source/grapher.js:256-266]()

## Performance Considerations

Layout performance is crucial for a responsive user experience. Netron implements several strategies to improve performance:

1. **Worker Thread Offloading**: Using background threads for layout calculations
2. **Algorithm Selection**: Automatically switching to faster algorithms for large graphs
3. **Incremental Layout**: Only recalculating what's necessary when the graph changes
4. **Timeout Handling**: Providing cancelation option for very large graphs

For graphs with more than 3000 nodes, Netron switches to the faster 'longest-path' ranker algorithm, which sacrifices some layout quality for speed.

Sources: [source/grapher.js:252-255](), [source/worker.js:10-30]()

## Example Layout Result

After layout completion, each node has assigned x,y coordinates and each edge has an array of path points:

```mermaid
flowchart TD
    subgraph "Final Layout Data Structure"
        A["Node: {x: 100, y: 50, width: 120, height: 80}"]
        B["Edge: {points: [{x: 100, y: 90}, {x: 100, y: 150}, {x: 200, y: 150}]}"]
    end
```

The layout algorithm ensures that:
- Nodes within the same rank are properly aligned
- Edges have appropriate routing with minimal crossings
- The overall graph is compact while maintaining readability
- Hierarchical relationships are clearly visualized

Sources: [source/grapher.js:272-288]()

## Relationship with Visualization Components

The layout algorithm produces positioning data that is consumed by the rendering system:

```mermaid
flowchart LR
    subgraph "Layout System"
        A["Graph Data"] --> B["dagre.layout()"]
        B --> C["Position Data"]
    end
    
    subgraph "Rendering System"
        C --> D["Node Positioning"]
        C --> E["Edge Routing"]
        D --> F["SVG Rendering"]
        E --> F
    end
```

This separation of concerns allows the layout algorithm to focus solely on optimal positioning while the rendering system handles the visual representation.

Sources: [source/grapher.js:299-320]()

---

# Page: Interaction and Navigation

# Interaction and Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/mlir.js](source/mlir.js)
- [source/python.js](source/python.js)
- [source/pytorch-metadata.json](source/pytorch-metadata.json)
- [source/pytorch.js](source/pytorch.js)
- [source/view.js](source/view.js)
- [test/models.json](test/models.json)
- [tools/pytorch_script.py](tools/pytorch_script.py)

</details>



This document covers the user interface components and navigation mechanisms that enable interactive exploration of neural network models in Netron. This includes zoom and pan controls, graph navigation, node selection, property inspection, and search functionality. For information about the underlying graph rendering algorithms, see [Graph Layout Algorithm](#5.1).

## Core Interaction Architecture

The interaction system is built around the `view.View` class, which serves as the central controller coordinating user input, visual feedback, and navigation state management.

```mermaid
graph TB
    User["User Input"] --> ViewMain["view.View<br/>Main Controller"]
    
    ViewMain --> ZoomControls["Zoom Controls<br/>zoomIn(), zoomOut(), resetZoom()"]
    ViewMain --> NavControls["Navigation<br/>pushTarget(), popTarget()"]
    ViewMain --> SearchSystem["Search System<br/>find()"]
    ViewMain --> Selection["Selection<br/>_updateActiveTarget()"]
    
    ViewMain --> Target["_target<br/>Current Graph Target"]
    ViewMain --> Sidebar["_sidebar<br/>Property Display"]
    ViewMain --> Path["_path<br/>Navigation Stack"]
    
    Target --> GraphRender["Graph Rendering<br/>grapher.js"]
    Sidebar --> PropDisplay["Property Inspection<br/>showTargetProperties()"]
    Path --> Breadcrumbs["Toolbar Breadcrumbs<br/>toolbar-path"]
    
    GraphRender --> Canvas["SVG Canvas<br/>Interactive Display"]
```

**Sources:** [source/view.js:10-31](), [source/view.js:226-257]()

## Zoom and Pan Controls

The zoom system provides multiple interaction modes for navigating large graph structures. Users can control zoom through dedicated buttons, keyboard shortcuts, and mouse wheel interactions.

### Zoom Implementation

The zoom controls operate directly on the graph target's zoom property:

```mermaid
graph LR
    ZoomIn["zoom-in-button<br/>click"] --> ZoomInMethod["zoomIn()<br/>_target.zoom *= 1.1"]
    ZoomOut["zoom-out-button<br/>click"] --> ZoomOutMethod["zoomOut()<br/>_target.zoom *= 0.9"]
    ResetZoom["Shift+Backspace"] --> ResetMethod["resetZoom()<br/>_target.zoom = 1"]
    
    MouseWheel["Mouse Wheel"] --> MouseMode{"options.mousewheel"}
    MouseMode -->|"scroll"| ScrollAction["Pan/Scroll"]
    MouseMode -->|"zoom"| ZoomAction["Zoom In/Out"]
    
    ZoomInMethod --> TargetUpdate["_target zoom update"]
    ZoomOutMethod --> TargetUpdate
    ResetMethod --> TargetUpdate
    ZoomAction --> TargetUpdate
```

**Sources:** [source/view.js:47-52](), [source/view.js:368-378](), [source/view.js:314-316]()

### Mouse Wheel Mode Toggle

Users can switch between scroll and zoom modes for mouse wheel interaction:

| Mode | Behavior | Toggle |
|------|----------|--------|
| `scroll` | Mouse wheel scrolls/pans the graph | `Ctrl+M` |
| `zoom` | Mouse wheel zooms in/out | `Ctrl+M` |

**Sources:** [source/view.js:159-162](), [source/view.js:314-316]()

## Navigation System

The navigation system manages hierarchical exploration of complex models through a stack-based approach, enabling users to drill down into subgraphs and return to previous contexts.

### Navigation Stack Management

```mermaid
graph TD
    ActiveTarget["activeTarget<br/>Current Graph/Function"]
    Path["_path[]<br/>Navigation Stack"]
    
    PushTarget["pushTarget(graph, context)"] --> AddToStack["Add to _path[0]"]
    AddToStack --> UpdateUI["Update UI Breadcrumbs"]
    
    PopTarget["popTarget()"] --> RemoveFromStack["Remove from _path"]
    RemoveFromStack --> RestoreContext["Restore Previous Context"]
    
    Path --> Breadcrumbs["toolbar-path-name-button<br/>Clickable Breadcrumbs"]
    Path --> BackButton["toolbar-path-back-button<br/>Navigation Back"]
    
    Breadcrumbs --> JumpToLevel["Jump to Specific Level"]
    BackButton --> PopTarget
    
    UpdateUI --> TargetSelector["_select.update()<br/>Target Dropdown"]
```

**Sources:** [source/view.js:577-596](), [source/view.js:515-575]()

### Breadcrumb Navigation

The toolbar displays a navigable path showing the current location within nested model structures:

```mermaid
graph LR
    PathElements["Path Elements"] --> LastTwo["Show Last 2 Levels"]
    LastTwo --> Ellipsis["... (if more levels)"]
    Ellipsis --> CurrentLevel["Current Target Name"]
    
    ClickBreadcrumb["Click Breadcrumb"] --> CheckLevel{"Level > 0?"}
    CheckLevel -->|Yes| UpdatePath["Update _path, Navigate"]
    CheckLevel -->|No| ShowProps["showTargetProperties()"]
    
    PathLength["_path.length"] --> BackOpacity{"Show Back Button?"}
    BackOpacity -->|"> 1"| ShowBack["opacity: 1"]
    BackOpacity -->|"<= 1"| HideBack["opacity: 0"]
```

**Sources:** [source/view.js:537-562]()

## Selection and Property Inspection

The selection system enables users to inspect individual nodes, view their properties, and understand model structure through detailed information panels.

### Node Selection Flow

```mermaid
graph TB
    NodeClick["Node Click/Selection"] --> TargetSelect["_target.select()"]
    TargetSelect --> UpdateSelection["Update _selection[]"]
    
    SidebarButton["sidebar-target-button"] --> ShowTargetProps["showTargetProperties()"]
    ModelButton["sidebar-model-button"] --> ShowModelProps["showModelProperties()"]
    
    ShowTargetProps --> SidebarOpen["_sidebar.open()"]
    ShowModelProps --> SidebarOpen
    
    SidebarOpen --> PropertyDisplay["Property/Metadata Display"]
    SidebarOpen --> NodeDetails["Node Type, Attributes, Connections"]
    
    ContextMenu["Right Click"] --> NodeProperties["Node-specific Properties"]
    DoubleClick["Double Click"] --> NavigateInto["Navigate into Subgraph<br/>pushTarget()"]
```

**Sources:** [source/view.js:41-46](), [source/view.js:730-795]()

### Sidebar Property System

The sidebar provides contextual information based on the current selection:

| Button | Target | Content |
|--------|--------|---------|
| `sidebar-model-button` | Model-level | Format, producer, metadata |
| `sidebar-target-button` | Current graph/node | Type, attributes, connections |

**Sources:** [source/view.js:730-795](), [source/view.js:565-574]()

## Search Functionality

The search system allows users to quickly locate specific nodes, operations, or values within large model graphs.

### Find System Architecture

```mermaid
graph TB
    FindTrigger["Ctrl+F or Menu"] --> FindMethod["find()"]
    FindMethod --> CheckTarget{"_target exists?"}
    CheckTarget -->|Yes| CreateSidebar["new view.FindSidebar()"]
    CheckTarget -->|No| NoAction["No Action"]
    
    CreateSidebar --> FindState["_find state"]
    CreateSidebar --> EventHandlers["Event Handlers"]
    
    EventHandlers --> StateChanged["state-changed<br/>Update _find"]
    EventHandlers --> SelectEvent["select<br/>_target.scrollTo()"]
    EventHandlers --> FocusEvent["focus<br/>_target.focus()"]
    EventHandlers --> BlurEvent["blur<br/>_target.blur()"]
    EventHandlers --> ActivateEvent["activate<br/>Close sidebar, navigate"]
    
    SelectEvent --> ScrollToNode["Scroll to Matching Node"]
    ActivateEvent --> NavigateToResult["Navigate to Search Result"]
```

**Sources:** [source/view.js:266-288](), [source/view.js:127-132]()

## Keyboard and Mouse Controls

The interface provides comprehensive keyboard shortcuts and mouse interactions for efficient model exploration.

### Keyboard Shortcuts

| Shortcut | Action | Method |
|----------|--------|--------|
| `Ctrl+F` | Open search | `find()` |
| `Ctrl+D` | Toggle attributes | `toggle('attributes')` |
| `Ctrl+I` | Toggle weights | `toggle('weights')` |
| `Ctrl+U` | Toggle names | `toggle('names')` |
| `Ctrl+K` | Toggle orientation | `toggle('direction')` |
| `Ctrl+M` | Toggle mouse mode | `toggle('mousewheel')` |
| `Shift+Up` | Zoom in | `zoomIn()` |
| `Shift+Down` | Zoom out | `zoomOut()` |
| `Shift+Backspace` | Reset zoom | `resetZoom()` |
| `Backspace` | Navigate back | `popTarget()` |
| `Ctrl+Enter` | Show properties | `showTargetProperties()` |
| `F11` | Toggle fullscreen | Platform-specific |

**Sources:** [source/view.js:76-198]()

### Mouse Interaction Modes

```mermaid
graph TB
    MouseInput["Mouse Input"] --> WheelCheck{"Mouse Wheel?"}
    WheelCheck -->|Yes| WheelMode{"options.mousewheel"}
    WheelCheck -->|No| ClickAction["Click/Drag Actions"]
    
    WheelMode -->|"scroll"| ScrollGraph["Pan/Scroll Graph"]
    WheelMode -->|"zoom"| ZoomGraph["Zoom In/Out"]
    
    ClickAction --> NodeClick["Node Selection"]
    ClickAction --> BackgroundClick["Clear Selection"]
    ClickAction --> DragPan["Pan Gesture"]
    
    ModifierKeys["Shift/Ctrl Keys"] --> PreventDefault["Prevent Default<br/>e.preventDefault()"]
    
    SidebarWheel["Sidebar Mouse Wheel"] --> SidebarPrevent["Prevent if Shift/Ctrl<br/>Allow normal scroll otherwise"]
```

**Sources:** [source/view.js:56-60](), [source/view.js:314-316]()

### Menu System Integration

The menu system provides organized access to all interaction features:

```mermaid
graph LR
    MenuGroups["Menu Groups"] --> File["File<br/>Open, Export, Close"]
    MenuGroups --> Edit["Edit<br/>Find"]
    MenuGroups --> View["View<br/>Zoom, Toggle Options"]
    MenuGroups --> Help["Help<br/>About, Issues"]
    
    View --> ZoomMenu["Zoom In/Out/Reset<br/>zoomIn(), zoomOut(), resetZoom()"]
    View --> ToggleMenu["Toggle Options<br/>toggle(option)"]
    View --> PropsMenu["Properties<br/>showTargetProperties()"]
    
    File --> ExportMenu["Export PNG/SVG<br/>export(filename)"]
    Edit --> FindMenu["Find<br/>find()"]
```

**Sources:** [source/view.js:84-216]()

---

# Page: Build and Deployment System

# Build and Deployment System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [package-lock.json](package-lock.json)
- [package.js](package.js)
- [package.json](package.json)

</details>



This document describes Netron's comprehensive build and deployment infrastructure, which orchestrates multi-platform builds, automated testing, and publication across various distribution channels. The system handles desktop applications (Electron), web deployments, Python packages, and integration with package managers like Homebrew and Windows Package Manager.

For information about testing frameworks and validation processes, see [Testing System](#7).

## Build Orchestration Architecture

Netron's build system is centered around a custom Node.js orchestration script that coordinates all build, test, and deployment activities. The system supports multiple target platforms and deployment channels through a unified interface.

```mermaid
graph TB
    subgraph "Entry Points"
        PACKAGE_JSON["package.json<br/>NPM Scripts"]
        PACKAGE_JS["package.js<br/>Main Orchestrator"]
        MAKEFILE["Makefile<br/>Build Targets"]
    end
    
    subgraph "Build Targets"
        BUILD_WEB["build('web')<br/>Static Web App"]
        BUILD_ELECTRON["build('electron')<br/>Desktop Apps"]
        BUILD_PYTHON["build('python')<br/>PyPI Package"]
    end
    
    subgraph "Publishing Channels"
        PUB_WEB["publish('web')<br/>GitHub Pages"]
        PUB_ELECTRON["publish('electron')<br/>App Stores"]
        PUB_PYTHON["publish('python')<br/>PyPI"]
        PUB_CASK["publish('cask')<br/>Homebrew"]
        PUB_WINGET["publish('winget')<br/>Windows Package Manager"]
    end
    
    subgraph "Development Tools"
        LINT["lint()<br/>ESLint + Ruff"]
        TEST["test()<br/>Playwright + Models"]
        UPDATE["update()<br/>Dependencies + Schemas"]
        ANALYZE["analyze()<br/>CodeQL Security"]
    end
    
    PACKAGE_JSON --> PACKAGE_JS
    PACKAGE_JS --> BUILD_WEB
    PACKAGE_JS --> BUILD_ELECTRON
    PACKAGE_JS --> BUILD_PYTHON
    
    PACKAGE_JS --> PUB_WEB
    PACKAGE_JS --> PUB_ELECTRON
    PACKAGE_JS --> PUB_PYTHON
    PACKAGE_JS --> PUB_CASK
    PACKAGE_JS --> PUB_WINGET
    
    PACKAGE_JS --> LINT
    PACKAGE_JS --> TEST
    PACKAGE_JS --> UPDATE
    PACKAGE_JS --> ANALYZE
```

Sources: [package.json:16-32](), [package.js:247-312](), [package.js:314-505]()

## Build Process Components

The build system implements distinct build processes for each deployment target, with specialized handling for web applications, desktop applications, and Python packages.

### Web Application Build

The web build process creates a static application suitable for deployment to GitHub Pages or other web hosting services.

```mermaid
flowchart TD
    START["build('web')"] --> CLEAN["rm('dist/web')"]
    CLEAN --> MKDIR["mkdir('dist/web')"]
    MKDIR --> COPY["copy(source, dist/web)<br/>Filter: html,css,js,json,ico,png"]
    COPY --> REMOVE["Remove: app.js, node.js, desktop.mjs"]
    REMOVE --> UPDATE_HTML["Update index.html<br/>version + date metadata"]
    UPDATE_HTML --> COMPLETE["Web Build Complete"]
```

Sources: [package.js:249-270]()

### Desktop Application Build  

The desktop build leverages Electron Builder to create native applications for multiple platforms and architectures.

```mermaid
flowchart TD
    START["build('electron')"] --> INSTALL_DEPS["npx electron-builder install-app-deps"]
    INSTALL_DEPS --> PLATFORM_DECISION{"Platform Target?"}
    
    PLATFORM_DECISION -->|mac| MAC["npx electron-builder --mac --universal<br/>--publish never -c.mac.identity=null"]
    PLATFORM_DECISION -->|windows| WIN["npx electron-builder --win --x64 --arm64<br/>--publish never"]
    PLATFORM_DECISION -->|linux appimage| LINUX_APP["npx electron-builder --linux appimage --x64<br/>--publish never"]
    PLATFORM_DECISION -->|linux snap| LINUX_SNAP["npx electron-builder --linux snap --x64<br/>--publish never"]
    PLATFORM_DECISION -->|all| ALL_PLATFORMS["Execute all platform builds sequentially"]
    
    MAC --> COMPLETE["Electron Build Complete"]
    WIN --> COMPLETE
    LINUX_APP --> COMPLETE
    LINUX_SNAP --> COMPLETE
    ALL_PLATFORMS --> COMPLETE
```

Sources: [package.js:272-291]()

### Python Package Build

The Python build process creates wheel packages for PyPI distribution, with optional local installation.

```mermaid
flowchart TD
    START["build('python')"] --> PYTHON_BUILD["python package.py build version"]
    PYTHON_BUILD --> INSTALL_TOOLS["python -m pip install build wheel"]
    INSTALL_TOOLS --> BUILD_WHEEL["python -m build --wheel<br/>--outdir dist/pypi dist/pypi"]
    BUILD_WHEEL --> CHECK_INSTALL{"install flag?"}
    CHECK_INSTALL -->|yes| LOCAL_INSTALL["python -m pip install<br/>--force-reinstall dist/pypi/*.whl"]
    CHECK_INSTALL -->|no| COMPLETE["Python Build Complete"]
    LOCAL_INSTALL --> COMPLETE
```

Sources: [package.js:292-301]()

## Publishing and Distribution

The publishing system automates deployment to multiple distribution channels, each with specialized workflows for their respective platforms.

### Distribution Channel Matrix

| Target | Command | Destination | Authentication |
|--------|---------|-------------|----------------|
| Web | `publish('web')` | GitHub Pages | `GITHUB_TOKEN` |
| Desktop | `publish('electron')` | App Stores | Electron Builder Config |
| Python | `publish('python')` | PyPI | Twine Config |
| Homebrew | `publish('cask')` | homebrew-cask | `GITHUB_TOKEN` |
| Windows | `publish('winget')` | winget-pkgs | `WINGET_TOKEN` |

Sources: [package.js:314-505]()

### Package Manager Integration Flow

The system includes sophisticated integration with external package managers through automated pull request workflows.

```mermaid
sequenceDiagram
    participant PJS as "package.js"
    participant GH as "GitHub API"
    participant FORK as "Forked Repository"
    participant UPSTREAM as "Upstream Repository"
    
    Note over PJS,UPSTREAM: Homebrew Cask Example
    
    PJS->>GH: fork('Homebrew', 'homebrew-cask')
    GH->>FORK: Create fork repository
    PJS->>FORK: git clone forked repo
    PJS->>PJS: hash(release_url, 'sha256')
    PJS->>FORK: Generate netron.rb manifest
    PJS->>FORK: git commit + push changes
    PJS->>GH: pullrequest() to upstream
    GH->>UPSTREAM: Create pull request
    PJS->>PJS: rm('dist/homebrew-cask')
```

Sources: [package.js:351-393](), [package.js:394-492](), [package.js:160-194]()

## Development Workflow Integration

The build system provides comprehensive development tools including linting, testing, dependency management, and security analysis.

### Quality Assurance Pipeline

```mermaid
graph TB
    subgraph "Code Quality"
        ESLINT["npx eslint --cache"]
        RUFF["python -m ruff check"]
    end
    
    subgraph "Testing"
        PLAYWRIGHT_DESKTOP["playwright test --project=desktop"]
        PLAYWRIGHT_BROWSER["playwright test --project=browser"]
        MODEL_VALIDATION["node test/models.js"]
    end
    
    subgraph "Security Analysis"
        CODEQL_DB["codeql database create"]
        CODEQL_ANALYZE["codeql database analyze"]
    end
    
    subgraph "Dependency Management"
        NPM_UPDATE["npm install package@latest"]
        SCHEMA_UPDATE["tools/*/schema"]
        METADATA_UPDATE["tools/*/metadata"]
    end
    
    LINT_CMD["lint()"] --> ESLINT
    LINT_CMD --> RUFF
    
    TEST_CMD["test()"] --> PLAYWRIGHT_DESKTOP
    TEST_CMD --> PLAYWRIGHT_BROWSER
    TEST_CMD --> MODEL_VALIDATION
    
    ANALYZE_CMD["analyze()"] --> CODEQL_DB
    CODEQL_DB --> CODEQL_ANALYZE
    
    UPDATE_CMD["update()"] --> NPM_UPDATE
    UPDATE_CMD --> SCHEMA_UPDATE
    UPDATE_CMD --> METADATA_UPDATE
```

Sources: [package.js:507-513](), [package.js:515-544](), [package.js:672-683](), [package.js:557-605]()

## Script Interface and Commands

The build system exposes its functionality through both npm scripts and direct invocation patterns.

### NPM Script Mappings

The `package.json` defines standardized npm scripts that delegate to the main orchestrator:

```mermaid
graph LR
    subgraph "NPM Scripts (package.json)"
        NPM_START["npm start"]
        NPM_BUILD["npm run build"]
        NPM_TEST["npm test"]
        NPM_LINT["npm run lint"]
    end
    
    subgraph "Package.js Commands"
        PKG_START["node package.js start"]
        PKG_BUILD["node package.js build"]
        PKG_TEST["node package.js test"]
        PKG_LINT["node package.js lint"]
    end
    
    NPM_START --> PKG_START
    NPM_BUILD --> PKG_BUILD
    NPM_TEST --> PKG_TEST
    NPM_LINT --> PKG_LINT
```

### Command Execution Flow

The main orchestrator implements a command dispatcher pattern that handles task execution with error handling and environment setup:

```mermaid
flowchart TD
    MAIN["main()"] --> LOAD["load()<br/>Parse package.json"]
    LOAD --> READ_TASK["read()<br/>Get command argument"]
    READ_TASK --> DISPATCH{"Task Dispatcher"}
    
    DISPATCH -->|start| TASK_START["start()"]
    DISPATCH -->|build| TASK_BUILD["build()"]
    DISPATCH -->|publish| TASK_PUBLISH["publish()"]
    DISPATCH -->|test| TASK_TEST["test()"]
    DISPATCH -->|lint| TASK_LINT["lint()"]
    DISPATCH -->|update| TASK_UPDATE["update()"]
    
    TASK_START --> INSTALL["install()"]
    INSTALL --> ELECTRON_START["npx electron ."]
    
    DISPATCH -->|unknown| ERROR["throw Error"]
    ERROR --> EXIT["process.exit(1)"]
```

Sources: [package.js:708-738](), [package.js:26-30](), [package.js:11-16]()

## Build Configuration and Dependencies

The system manages complex dependency relationships and build configurations across multiple platforms and environments.

### Key Dependencies and Tools

| Category | Tools | Purpose |
|----------|--------|---------|
| Build | `electron-builder`, `electron` | Desktop app packaging |
| Testing | `@playwright/test` | UI and integration testing |
| Code Quality | `eslint`, `ruff` | JavaScript and Python linting |
| Security | `@electron/notarize` | macOS app notarization |
| Packaging | `electron-updater` | Auto-update functionality |

Sources: [package.json:33-42]()

The build system represents a sophisticated multi-target build and deployment infrastructure that automates the entire software delivery lifecycle for Netron across web, desktop, and Python package distributions.

---

# Page: Build Process and Scripts

# Build Process and Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [package-lock.json](package-lock.json)
- [package.js](package.js)
- [package.json](package.json)

</details>



This page documents the comprehensive build and automation system that orchestrates all aspects of Netron's development, testing, and distribution workflow. The system is centered around a unified build orchestration script that handles multiple deployment targets and development tasks.

For information about the continuous integration workflows, see [Continuous Integration and Deployment](#6.2). For details about the testing framework, see [Automated Testing Framework](#7.2).

## Build System Architecture

The build system uses a centralized orchestration approach where all build tasks are routed through a single entry point. The `package.json` scripts delegate all commands to the main build orchestrator, which then dispatches to specialized build functions.

```mermaid
graph TB
    subgraph "Entry Points"
        NPM_SCRIPTS["npm run <script>"]
        DIRECT_CALL["node package.js <task>"]
    end

    subgraph "Build Orchestration"
        MAIN["main()"]
        TASK_DISPATCHER["Task Dispatcher<br/>switch(task)"]
    end

    subgraph "Core Build Functions"
        CLEAN["clean()"]
        INSTALL["install()"]
        BUILD["build(target)"]
        PUBLISH["publish(target)"]
        TEST["test(target)"]
        LINT["lint()"]
    end

    subgraph "Target-Specific Builds"
        WEB_BUILD["build('web')"]
        ELECTRON_BUILD["build('electron')"]
        PYTHON_BUILD["build('python')"]
    end

    subgraph "Publishing Targets"
        WEB_PUB["publish('web')"]
        ELECTRON_PUB["publish('electron')"]
        PYTHON_PUB["publish('python')"]
        CASK_PUB["publish('cask')"]
        WINGET_PUB["publish('winget')"]
    end

    NPM_SCRIPTS --> MAIN
    DIRECT_CALL --> MAIN
    MAIN --> TASK_DISPATCHER
    
    TASK_DISPATCHER --> CLEAN
    TASK_DISPATCHER --> INSTALL
    TASK_DISPATCHER --> BUILD
    TASK_DISPATCHER --> PUBLISH
    TASK_DISPATCHER --> TEST
    TASK_DISPATCHER --> LINT
    
    BUILD --> WEB_BUILD
    BUILD --> ELECTRON_BUILD
    BUILD --> PYTHON_BUILD
    
    PUBLISH --> WEB_PUB
    PUBLISH --> ELECTRON_PUB
    PUBLISH --> PYTHON_PUB
    PUBLISH --> CASK_PUB
    PUBLISH --> WINGET_PUB
```

Sources: [package.json:16-32](), [package.js:708-736]()

## Script Entry Points and Task Routing

All build operations flow through npm scripts that delegate to the main orchestration script. The system supports both npm-based and direct invocation patterns.

| npm Script | Direct Command | Function Called | Purpose |
|------------|----------------|-----------------|---------|
| `npm start` | `node package.js start` | `start()` | Launch development environment |
| `npm run build` | `node package.js build` | `build()` | Build all distribution targets |
| `npm run publish` | `node package.js publish` | `publish()` | Publish to all platforms |
| `npm test` | `node package.js test` | `test()` | Run test suites |
| `npm run lint` | `node package.js lint` | `lint()` | Code quality checks |
| `npm run clean` | `node package.js clean` | `clean()` | Clean build artifacts |

The main dispatcher function handles task routing:

```mermaid
graph TD
    MAIN_FUNC["main()"]
    LOAD_CONFIG["load()"]
    READ_TASK["read()"]
    TASK_SWITCH["switch(task)"]
    
    START_TASK["start()"]
    BUILD_TASK["build()"]
    PUBLISH_TASK["publish()"]
    TEST_TASK["test()"]
    LINT_TASK["lint()"]
    OTHER_TASKS["validate(), update(), pull(), etc."]
    
    MAIN_FUNC --> LOAD_CONFIG
    LOAD_CONFIG --> READ_TASK
    READ_TASK --> TASK_SWITCH
    
    TASK_SWITCH --> START_TASK
    TASK_SWITCH --> BUILD_TASK
    TASK_SWITCH --> PUBLISH_TASK
    TASK_SWITCH --> TEST_TASK
    TASK_SWITCH --> LINT_TASK
    TASK_SWITCH --> OTHER_TASKS
```

Sources: [package.js:708-736](), [package.json:16-32]()

## Core Build Functions

The build system provides several fundamental operations that form the foundation for all development and distribution workflows.

### Dependency Management

The `install()` function handles intelligent dependency installation with change detection:

```mermaid
graph TD
    INSTALL_START["install()"]
    CHECK_NODE_MODULES["Check node_modules exists"]
    VALIDATE_DEPS["Validate dependency versions"]
    CLEAN_IF_MISMATCH["clean() if versions mismatch"]
    NPM_INSTALL["exec('npm install')"]
    PYTHON_SETUP["Setup Python environment"]
    
    INSTALL_START --> CHECK_NODE_MODULES
    CHECK_NODE_MODULES -->|exists| VALIDATE_DEPS
    CHECK_NODE_MODULES -->|missing| NPM_INSTALL
    VALIDATE_DEPS -->|mismatch| CLEAN_IF_MISMATCH
    VALIDATE_DEPS -->|valid| PYTHON_SETUP
    CLEAN_IF_MISMATCH --> NPM_INSTALL
    NPM_INSTALL --> PYTHON_SETUP
```

Sources: [package.js:203-233]()

### Build Target Orchestration

The `build()` function coordinates multiple build targets:

```mermaid
graph LR
    BUILD_ENTRY["build(target)"]
    TARGET_SWITCH["switch(target)"]
    
    WEB_TARGET["build('web')"]
    ELECTRON_TARGET["build('electron')"]
    PYTHON_TARGET["build('python')"]
    DEFAULT_ALL["Build all targets"]
    
    BUILD_ENTRY --> TARGET_SWITCH
    TARGET_SWITCH --> WEB_TARGET
    TARGET_SWITCH --> ELECTRON_TARGET
    TARGET_SWITCH --> PYTHON_TARGET
    TARGET_SWITCH --> DEFAULT_ALL
    
    DEFAULT_ALL --> WEB_TARGET
    DEFAULT_ALL --> ELECTRON_TARGET
    DEFAULT_ALL --> PYTHON_TARGET
```

Sources: [package.js:247-312]()

## Target-Specific Build Processes

Each build target has specialized build logic optimized for its deployment environment.

### Web Application Build

The web build process creates a static web application:

```mermaid
graph TD
    WEB_BUILD_START["build('web')"]
    CLEAN_DIST["rm('dist', 'web')"]
    CREATE_DIST["mkdir('dist', 'web')"]
    COPY_SOURCE["copy(source_dir, dist_dir)"]
    FILTER_EXT["Filter .html, .css, .js, .json, .ico, .png"]
    REMOVE_NODE["Remove app.js, node.js, desktop.mjs"]
    UPDATE_VERSION["Update version in index.html"]
    UPDATE_DATE["Update date in index.html"]
    
    WEB_BUILD_START --> CLEAN_DIST
    CLEAN_DIST --> CREATE_DIST
    CREATE_DIST --> COPY_SOURCE
    COPY_SOURCE --> FILTER_EXT
    FILTER_EXT --> REMOVE_NODE
    REMOVE_NODE --> UPDATE_VERSION
    UPDATE_VERSION --> UPDATE_DATE
```

Sources: [package.js:249-271]()

### Electron Application Build

The Electron build supports multiple platforms and architectures:

```mermaid
graph TD
    ELECTRON_BUILD["build('electron')"]
    INSTALL_DEPS["exec('npx electron-builder install-app-deps')"]
    BUILD_TABLE["Build Target Table"]
    
    MAC_BUILD["Mac Universal"]
    WINDOWS_BUILD["Windows x64 + ARM64"]
    LINUX_APPIMAGE["Linux AppImage x64"]
    LINUX_SNAP["Linux Snap x64"]
    
    ELECTRON_BUILD --> INSTALL_DEPS
    INSTALL_DEPS --> BUILD_TABLE
    BUILD_TABLE --> MAC_BUILD
    BUILD_TABLE --> WINDOWS_BUILD
    BUILD_TABLE --> LINUX_APPIMAGE
    BUILD_TABLE --> LINUX_SNAP
```

The build commands are defined in a lookup table:

| Platform | Command |
|----------|---------|
| mac | `npx electron-builder --mac --universal --publish never -c.mac.identity=null` |
| windows | `npx electron-builder --win --x64 --arm64 --publish never` |
| linux appimage | `npx electron-builder --linux appimage --x64 --publish never` |
| linux snap | `npx electron-builder --linux snap --x64 --publish never` |

Sources: [package.js:272-291]()

### Python Package Build

The Python build creates distributable wheels:

```mermaid
graph TD
    PYTHON_BUILD["build('python')"]
    VERSION_UPDATE["exec('python package.py build version')"]
    INSTALL_TOOLS["Install build and wheel tools"]
    BUILD_WHEEL["exec('python -m build --wheel')"]
    OPTIONAL_INSTALL["Optional: install built wheel"]
    
    PYTHON_BUILD --> VERSION_UPDATE
    VERSION_UPDATE --> INSTALL_TOOLS
    INSTALL_TOOLS --> BUILD_WHEEL
    BUILD_WHEEL --> OPTIONAL_INSTALL
```

Sources: [package.js:292-301]()

## Publishing and Distribution System

The publishing system automates deployment to multiple distribution channels and package managers.

### Multi-Platform Publishing Workflow

```mermaid
graph TD
    PUBLISH_ENTRY["publish(target)"]
    TARGET_ROUTER["Target Router"]
    
    WEB_PUBLISH["Web to GitHub Pages"]
    ELECTRON_PUBLISH["Electron to GitHub Releases"]
    PYTHON_PUBLISH["Python to PyPI"]
    CASK_PUBLISH["Homebrew Cask"]
    WINGET_PUBLISH["Windows Package Manager"]
    
    PUBLISH_ENTRY --> TARGET_ROUTER
    TARGET_ROUTER --> WEB_PUBLISH
    TARGET_ROUTER --> ELECTRON_PUBLISH
    TARGET_ROUTER --> PYTHON_PUBLISH
    TARGET_ROUTER --> CASK_PUBLISH
    TARGET_ROUTER --> WINGET_PUBLISH
```

Sources: [package.js:314-505]()

### GitHub Pages Web Publishing

The web publishing process deploys to GitHub Pages:

```mermaid
graph LR
    WEB_PUB_START["publish('web')"]
    BUILD_WEB["build('web')"]
    CLONE_GHPAGES["Clone gh-pages branch"]
    COPY_FILES["Copy dist/web to gh-pages"]
    GIT_COMMIT["Git commit and push"]
    
    WEB_PUB_START --> BUILD_WEB
    BUILD_WEB --> CLONE_GHPAGES
    CLONE_GHPAGES --> COPY_FILES
    COPY_FILES --> GIT_COMMIT
```

Sources: [package.js:318-333]()

### Package Manager Integration

The system includes automated submission to package managers:

```mermaid
graph TD
    PKG_MANAGERS["Package Manager Integration"]
    
    HOMEBREW["Homebrew Cask"]
    WINGET["Windows Package Manager"]
    
    FORK_REPO["fork() - Fork upstream repo"]
    UPDATE_MANIFEST["Update package manifest"]
    CREATE_PR["pullrequest() - Create pull request"]
    
    PKG_MANAGERS --> HOMEBREW
    PKG_MANAGERS --> WINGET
    
    HOMEBREW --> FORK_REPO
    WINGET --> FORK_REPO
    FORK_REPO --> UPDATE_MANIFEST
    UPDATE_MANIFEST --> CREATE_PR
```

Sources: [package.js:351-492]()

## Development and Maintenance Workflows

### Framework Update System

The `update()` function synchronizes with upstream ML frameworks:

```mermaid
graph TD
    UPDATE_START["update()"]
    UPDATE_DEPS["Update npm dependencies"]
    TARGET_FILTER["Filter update targets"]
    
    TARGETS["Framework Targets"]
    PYTORCH["pytorch"]
    ONNX["onnx"]
    TENSORFLOW["tf"]
    OTHERS["armnn, caffe, keras, etc."]
    
    COMMANDS["Update Commands"]
    SYNC["sync"]
    INSTALL_CMD["install"]
    SCHEMA["schema"]
    METADATA["metadata"]
    
    UPDATE_START --> UPDATE_DEPS
    UPDATE_DEPS --> TARGET_FILTER
    TARGET_FILTER --> TARGETS
    
    TARGETS --> PYTORCH
    TARGETS --> ONNX
    TARGETS --> TENSORFLOW
    TARGETS --> OTHERS
    
    PYTORCH --> COMMANDS
    ONNX --> COMMANDS
    TENSORFLOW --> COMMANDS
    OTHERS --> COMMANDS
    
    COMMANDS --> SYNC
    COMMANDS --> INSTALL_CMD
    COMMANDS --> SCHEMA
    COMMANDS --> METADATA
```

The update system processes these framework targets with specific commands executed via `tools/${target} ${commands}`.

Sources: [package.js:557-605]()

### Quality Assurance Functions

The system includes comprehensive quality assurance tools:

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `lint()` | Code quality checks | ESLint + Ruff (Python) |
| `test()` | Run test suites | Playwright + model validation |
| `validate()` | Full validation | Combines lint, test desktop, test browser |
| `coverage()` | Code coverage | NYC instrumentation |
| `analyze()` | Security analysis | CodeQL static analysis |

Sources: [package.js:507-513](), [package.js:515-544](), [package.js:546-555](), [package.js:626-633](), [package.js:672-683]()

### Version Management

The `version()` function automates release preparation:

```mermaid
graph LR
    VERSION_START["version()"]
    PULL_CHANGES["pull()"]
    UPDATE_VERSION["Increment version in package.json"]
    UPDATE_DATE["Update date in package.json"]
    UPDATE_LOCKFILE["npm install --package-lock-only"]
    GIT_COMMIT["Git commit and tag"]
    GIT_PUSH["Push changes and tags"]
    
    VERSION_START --> PULL_CHANGES
    PULL_CHANGES --> UPDATE_VERSION
    UPDATE_VERSION --> UPDATE_DATE
    UPDATE_DATE --> UPDATE_LOCKFILE
    UPDATE_LOCKFILE --> GIT_COMMIT
    GIT_COMMIT --> GIT_PUSH
```

Sources: [package.js:685-706]()

## Utility Functions and File Operations

The build system includes comprehensive utility functions for file operations, Git operations, and external service integration:

### File System Operations

| Function | Purpose | Usage |
|----------|---------|--------|
| `rm()` | Remove files/directories | `rm('dist', 'web')` |
| `mkdir()` | Create directories | `mkdir('dist', 'web')` |
| `copy()` | Copy files with filtering | `copy(source_dir, target_dir, filter)` |
| `access()` | Check file existence | `access(file_path)` |

### External Integration

| Function | Purpose | Usage |
|----------|---------|--------|
| `exec()` | Execute shell commands | `exec('npm install')` |
| `download()` | Download files | `download(url)` |
| `hash()` | Calculate file hashes | `hash(url, 'sha256')` |
| `fork()` | Fork GitHub repositories | `fork('organization', 'repo')` |
| `pullrequest()` | Create pull requests | `pullrequest(org, repo, token, body)` |

Sources: [package.js:48-194]()

---

# Page: Continuous Integration and Deployment

# Continuous Integration and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [publish/forge.config.js](publish/forge.config.js)

</details>



This document covers Netron's automated build, test, and deployment pipeline implemented through GitHub Actions. The CI/CD system handles multi-platform builds, automated testing, security analysis, and distribution across multiple channels including desktop applications, web deployment, Python packages, and various package managers.

For information about the underlying build orchestration system, see [Build Process and Scripts](#6.1). For details about the automated testing framework, see [Automated Testing Framework](#7.2).

## Overview

Netron's CI/CD pipeline is built around two primary GitHub Actions workflows that handle different stages of the software lifecycle:

- **Continuous Integration**: Automated building and validation on every code change
- **Continuous Deployment**: Multi-platform publishing triggered by version tags

The system supports deployment to multiple distribution channels simultaneously, with platform-specific optimizations for macOS, Linux, and Windows environments.

## CI/CD Pipeline Architecture

```mermaid
flowchart TD
    subgraph "Triggers"
        PushCommit["Push to Branch"]
        PullRequest["Pull Request"]
        TagRelease["Version Tag (v**)"]
    end

    subgraph "Build Workflow (.github/workflows/build.yml)"
        BuildMatrix["Multi-Platform Build Matrix"]
        InstallDeps["Install Dependencies"]
        Validate["npm run validate"]
        BuildPython["Build Python Server"]
        BuildElectron["Build Electron Apps"]
        CodeQLAnalysis["CodeQL Security Analysis"]
    end

    subgraph "Publish Workflow (.github/workflows/publish.yml)"
        PublishMatrix["Multi-Platform Publish Matrix"]
        ElectronPublish["Electron Builder Publish"]
        PythonPublish["Python Package to PyPI"]
        WebPublish["Web Build to GitHub Pages"]
        PackageManagers["Package Manager Updates"]
    end

    subgraph "Distribution Targets"
        ElectronApps["Desktop Applications<br/>macOS, Linux, Windows"]
        PyPIPackage["Python Package<br/>netron on PyPI"]
        WebApp["Web Application<br/>netron.app"]
        SnapStore["Snap Store"]
        WinGet["Windows Package Manager"]
        AppImage["Linux AppImage"]
    end

    PushCommit --> BuildMatrix
    PullRequest --> BuildMatrix
    TagRelease --> PublishMatrix

    BuildMatrix --> InstallDeps
    InstallDeps --> Validate
    Validate --> BuildPython
    BuildPython --> BuildElectron
    BuildMatrix --> CodeQLAnalysis

    PublishMatrix --> ElectronPublish
    PublishMatrix --> PythonPublish
    PublishMatrix --> WebPublish
    PublishMatrix --> PackageManagers

    ElectronPublish --> ElectronApps
    PythonPublish --> PyPIPackage
    WebPublish --> WebApp
    PackageManagers --> SnapStore
    PackageManagers --> WinGet
    ElectronPublish --> AppImage
```

Sources: [.github/workflows/build.yml:1-86](), [.github/workflows/publish.yml:1-101]()

## Build Workflow Implementation

The continuous integration workflow runs on every push and pull request, providing automated validation across multiple platforms.

### Build Matrix Configuration

```mermaid
graph LR
    subgraph "Platform Matrix"
        macOSLatest["macos-latest"]
        UbuntuLatest["ubuntu-latest"] 
        WindowsLatest["windows-latest"]
    end

    subgraph "Build Steps"
        CheckoutRepo["actions/checkout@v4"]
        SetupNode["actions/setup-node@v4<br/>latest"]
        SetupPython["actions/setup-python@v5<br/>3.x"]
        InstallPackages["npm run install"]
        RunValidate["npm run validate"]
        BuildPythonServer["npm run build python"]
        BuildElectronApps["npx electron-builder"]
    end

    subgraph "Platform-Specific Targets"
        macOSBuild["Universal Binary<br/>--mac --universal"]
        LinuxBuild["AppImage + Snap<br/>--linux appimage --x64<br/>--linux snap --x64"]
        WindowsBuild["Multi-Arch<br/>--win --x64 --arm64"]
    end

    macOSLatest --> CheckoutRepo
    UbuntuLatest --> CheckoutRepo
    WindowsLatest --> CheckoutRepo

    CheckoutRepo --> SetupNode
    SetupNode --> SetupPython
    SetupPython --> InstallPackages
    InstallPackages --> RunValidate
    RunValidate --> BuildPythonServer
    BuildPythonServer --> BuildElectronApps

    BuildElectronApps --> macOSBuild
    BuildElectronApps --> LinuxBuild
    BuildElectronApps --> WindowsBuild
```

The build workflow validates every code change with `npm run validate` before proceeding to platform-specific builds. Each platform uses `npx electron-builder` with different target configurations to produce appropriate distribution formats.

Sources: [.github/workflows/build.yml:10-58]()

### Security Analysis Integration

The workflow includes automated security analysis through GitHub's CodeQL system:

| Analysis Type | Languages | Purpose |
|---------------|-----------|---------|
| CodeQL Static Analysis | JavaScript, Python | Identify security vulnerabilities and code quality issues |
| Dependency Scanning | npm packages | Check for known vulnerabilities in dependencies |

The analysis runs independently of the build matrix on `ubuntu-latest` with permissions for `security-events: write`.

Sources: [.github/workflows/build.yml:60-86]()

## Publishing Workflow Architecture

The publishing workflow activates on version tags (`v**`) and orchestrates multi-platform releases with code signing and distribution.

### Publishing Matrix and Secrets Management

```mermaid
graph TB
    subgraph "Publishing Secrets"
        GitHubTokens["PUBLISH_GITHUB_TOKEN<br/>PUBLISH_GITHUB_USER"]
        AppleCredentials["APPLE_API_KEY<br/>APPLE_API_KEY_ID<br/>APPLE_API_ISSUER"]
        CodeSigning["CSC_LINK<br/>CSC_KEY_PASSWORD<br/>WIN_CSC_LINK<br/>WIN_CSC_KEY_PASSWORD"]
        PackageCredentials["TWINE_PASSWORD<br/>WINGET_TOKEN<br/>SNAPCRAFT_STORE_CREDENTIALS"]
    end

    subgraph "Platform-Specific Publishing"
        macOSPublish["macOS Publisher<br/>--mac --universal --publish always<br/>Apple Notarization"]
        LinuxPublish["Linux Publisher<br/>--linux appimage --x64<br/>--linux snap --x64<br/>Snap Store Upload"]
        WindowsPublish["Windows Publisher<br/>--win --x64 --arm64<br/>WinGet Package Update"]
    end

    subgraph "Cross-Platform Publishing"
        PythonPublish["Python Package<br/>PyPI Upload via Twine<br/>Ubuntu Runner Only"]
        WebPublish["Web Deployment<br/>GitHub Pages via Release Branch<br/>Ubuntu Runner Only"]
    end

    GitHubTokens --> macOSPublish
    AppleCredentials --> macOSPublish
    CodeSigning --> macOSPublish
    CodeSigning --> WindowsPublish
    PackageCredentials --> LinuxPublish
    PackageCredentials --> WindowsPublish
    PackageCredentials --> PythonPublish

    LinuxPublish --> WebPublish
```

The publishing system uses GitHub Secrets for secure credential management across different distribution channels. Each platform has specific signing and publishing requirements managed through environment variables.

Sources: [.github/workflows/publish.yml:40-101]()

### Distribution Channel Implementation

The publishing workflow targets multiple distribution channels with platform-specific optimizations:

| Platform | Distribution Format | Publisher | Additional Processing |
|----------|-------------------|-----------|----------------------|
| macOS | Universal Binary, DMG | GitHub Releases | Apple notarization via App Store Connect API |
| Linux | AppImage, Snap | GitHub Releases, Snap Store | Snapcraft CLI integration |
| Windows | x64/ARM64 Executables | GitHub Releases, WinGet | Package manager manifest updates |
| Python | Wheel/Source Distribution | PyPI | Twine upload with API token |
| Web | Static Files | GitHub Pages | Release branch deployment |

Each distribution channel has specific build configurations defined in the electron-builder commands and environment setup.

Sources: [.github/workflows/publish.yml:41-101]()

## Electron Builder Configuration

The desktop application packaging is handled through electron-builder with platform-specific configurations:

```mermaid
graph LR
    subgraph "Build Commands"
        ElectronBuilderInstall["npx electron-builder install-app-deps"]
        macOSCommand["npx electron-builder --mac --universal --publish always"]
        LinuxCommand["npx electron-builder --linux appimage/snap --x64 --publish always"]
        WindowsCommand["npx electron-builder --win --x64 --arm64 --publish always"]
    end

    subgraph "Platform Outputs"
        macOSOutput["Universal .app Bundle<br/>DMG Installer<br/>Notarized"]
        LinuxOutput["AppImage Binary<br/>Snap Package<br/>Auto-published"]
        WindowsOutput["Setup.exe<br/>x64 + ARM64<br/>Unsigned"]
    end

    ElectronBuilderInstall --> macOSCommand
    ElectronBuilderInstall --> LinuxCommand  
    ElectronBuilderInstall --> WindowsCommand

    macOSCommand --> macOSOutput
    LinuxCommand --> LinuxOutput
    WindowsCommand --> WindowsOutput
```

The system uses conditional logic based on `matrix.os` to execute platform-appropriate build commands. Windows builds explicitly unset code signing variables to build unsigned executables, while macOS builds include Apple notarization.

Sources: [.github/workflows/publish.yml:54-71]()

## Package Manager Integration

Netron integrates with multiple package managers for streamlined installation across different ecosystems:

### Active Package Managers

- **Snap Store**: Automated publishing via `SNAPCRAFT_STORE_CREDENTIALS` on Linux builds
- **WinGet**: Manifest updates via `WINGET_TOKEN` and GitHub API integration on Windows builds  
- **PyPI**: Python package distribution via `TWINE_PASSWORD` token authentication

### Disabled Package Managers

The Homebrew Cask integration is currently disabled via conditional logic `if: false` but retains the infrastructure for future activation.

Sources: [.github/workflows/publish.yml:87-100]()

## Validation and Quality Assurance

The CI/CD pipeline includes multiple validation stages to ensure code quality and functionality:

1. **Dependency Installation**: `npm run install` ensures all required packages are available
2. **Code Validation**: `npm run validate` runs linting, type checking, and format validation
3. **Build Verification**: Each platform builds successfully before publishing
4. **Security Analysis**: CodeQL scans for vulnerabilities in JavaScript and Python code

The validation stage acts as a gate, preventing publication of code that doesn't meet quality standards.

Sources: [.github/workflows/build.yml:35-41](), [.github/workflows/publish.yml:38-39]()

---

# Page: Testing System

# Testing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [package-lock.json](package-lock.json)
- [package.js](package.js)
- [package.json](package.json)
- [source/mlir.js](source/mlir.js)
- [source/python.js](source/python.js)
- [source/pytorch-metadata.json](source/pytorch-metadata.json)
- [source/pytorch.js](source/pytorch.js)
- [source/view.js](source/view.js)
- [test/models.json](test/models.json)
- [tools/pytorch_script.py](tools/pytorch_script.py)

</details>



The Netron testing system validates model loading, rendering, and error handling across a comprehensive range of ML framework formats. The system includes a large test model catalog, automated test execution via Playwright, and integration with the build pipeline to ensure model compatibility and proper error handling.

## Overview

Netron's testing infrastructure consists of multiple components: a comprehensive test model catalog, Playwright-based UI testing, package build scripts, and integration with the core model loading system. The system tests both positive cases (models that should load successfully) and negative cases (models that should fail with specific error messages).

```mermaid
graph TD
    subgraph "Test Catalog"
        ModelsJSON["test/models.json<br/>~3000+ Test Cases"]
        PositiveTests["Positive Tests<br/>Valid Models"]
        NegativeTests["Negative Tests<br/>Error Validation"]
    end

    subgraph "Test Execution"
        PackageJS["package.js<br/>Build Scripts"]
        PlaywrightTests["Playwright Tests<br/>UI Testing"]
        TestScript["npm test"]
        ValidateScript["npm validate"]
    end

    subgraph "Core Integration"
        ViewSystem["view.View<br/>Main Controller"]
        ModelFactoryService["ModelFactoryService<br/>Format Dispatcher"]
        PytorchJS["pytorch.js<br/>Model Loaders"]
    end

    ModelsJSON --> PositiveTests
    ModelsJSON --> NegativeTests
    PackageJS --> PlaywrightTests
    TestScript --> ViewSystem
    ValidateScript --> ModelFactoryService
    ViewSystem --> ModelFactoryService
    ModelFactoryService --> PytorchJS
```

Sources: [test/models.json:1-50](), [package.json:26-28](), [source/view.js:10-30]()

## Test Model Catalog

The testing system uses a comprehensive JSON configuration file (`test/models.json`) containing over 3000 test cases covering various ML frameworks. This catalog serves as the authoritative source for model validation testing.

### Test Case Structure

Each test entry contains the following properties:

| Property | Description | Required |
|----------|-------------|----------|
| `type` | Framework identifier or "_" for invalid files | Yes |
| `target` | Model filename(s), comma-separated for multi-file models | Yes |
| `source` | URL or GitHub file reference for model download | Yes |
| `format` | Expected format string (e.g., "PyTorch v1.7") | For valid models |
| `error` | Expected error message for invalid models | For error cases |
| `tags` | Categorization tags (e.g., "quantization", "skip-render") | Optional |
| `link` | Reference to model source repository or documentation | Optional |

### Test Case Types

#### Test Case Categories
```mermaid
graph LR
    subgraph "Valid Models"
        PytorchModels["pytorch<br/>PyTorch Models<br/>~200 cases"]
        CaffeModels["caffe<br/>Caffe Models<br/>~150 cases"]
        ONNXModels["onnx<br/>ONNX Models<br/>~100 cases"]
        TFModels["tensorflow<br/>TensorFlow Models<br/>~80 cases"]
        OtherModels["15+ Other<br/>Formats<br/>~300 cases"]
    end
    
    subgraph "Error Validation"
        InvalidFiles["type: '_'<br/>Invalid Files<br/>~50 cases"]
        CorruptedModels["Corrupted Models<br/>Format Errors"]
        UnsupportedFormats["Unsupported<br/>File Types"]
    end
```

#### Sample Valid Model Test Case
```json
{
  "type": "pytorch",
  "target": "mobilenet_v2.pth", 
  "source": "https://download.pytorch.org/models/mobilenet_v2-b0353104.pth",
  "format": "PyTorch v1.7",
  "link": "https://pytorch.org/vision/models.html"
}
```

#### Sample Error Validation Test Case  
```json
{
  "type": "_",
  "target": "keras2onnx.onnx",
  "source": "https://github.com/lutzroeder/netron/files/5738366/keras2onnx.onnx.zip[keras2onnx.onnx]",
  "error": "File format is not onnx.ModelProto (Unexpected end of file).",
  "link": "https://github.com/lutzroeder/netron/issues/6"
}
```

Sources: [test/models.json:1-50](), [test/models.json:67-71](), [test/models.json:219-237]()

## Test Execution Framework

The testing system is built around multiple execution modes coordinated by the build system and integrated with Playwright for comprehensive UI testing.

### Build System Integration

The `package.js` build orchestrator provides several testing commands:

```mermaid
graph TD
    subgraph "package.json Scripts"
        TestScript["npm test<br/>node package.js test"]
        ValidateScript["npm validate<br/>node package.js validate"]
        CoverageScript["npm coverage<br/>node package.js coverage"]
    end
    
    subgraph "package.js Implementation"
        PackageJS["package.js<br/>Build Orchestrator"]
        TestFunction["test() function"]
        ValidateFunction["validate() function"]
        CoverageFunction["coverage() function"]
    end
    
    subgraph "Playwright Testing"
        PlaywrightConfig["@playwright/test<br/>v1.55.0"]
        UITests["UI Test Suite"]
        BrowserTesting["Cross-browser Testing"]
    end
    
    TestScript --> PackageJS
    ValidateScript --> PackageJS
    CoverageScript --> PackageJS
    PackageJS --> PlaywrightConfig
    PlaywrightConfig --> UITests
    UITests --> BrowserTesting
```

### Test Execution Flow

The testing framework integrates with Netron's core model loading system:

```mermaid
sequenceDiagram
    participant TestRunner as "Test Runner"
    participant ViewSystem as "view.View"
    participant ModelFactory as "ModelFactoryService" 
    participant PytorchLoader as "pytorch.ModelFactory"
    participant PythonExec as "python.Execution"
    
    TestRunner->>ViewSystem: open(context)
    ViewSystem->>ModelFactory: open(context)
    ModelFactory->>PytorchLoader: match(context)
    PytorchLoader->>PythonExec: Execute Python parsing
    PythonExec-->>PytorchLoader: Parsed model data
    PytorchLoader-->>ModelFactory: pytorch.Model
    ModelFactory-->>ViewSystem: Model ready
    ViewSystem->>ViewSystem: render(target, signature)
    ViewSystem-->>TestRunner: Success or Error
```

Sources: [package.json:26-28](), [package.json:37-38](), [source/view.js:420-452]()

## Model Loading Integration

The testing system directly leverages Netron's core model loading infrastructure, ensuring tests use the same code paths as the production application.

### Core Integration Points

```mermaid
graph TD
    subgraph "Test Layer"
        TestCases["test/models.json<br/>Test Catalog"]
        PlaywrightTests["Playwright UI Tests"]
    end
    
    subgraph "Application Layer"
        ViewController["view.View<br/>Main Controller"]
        ViewOpen["view.open(context)"]
        ViewRender["view.render(target)"]
    end
    
    subgraph "Model Loading Layer"  
        ModelFactoryService["ModelFactoryService<br/>Format Dispatcher"]
        PytorchFactory["pytorch.ModelFactory"]
        ONNXFactory["onnx.ModelFactory"]
        CaffeFactory["caffe.ModelFactory"]
    end
    
    subgraph "Execution Layer"
        PythonExecution["python.Execution<br/>PyTorch Processing"]
        WebWorker["worker.js<br/>Background Processing"]
    end
    
    TestCases --> ViewOpen
    PlaywrightTests --> ViewController
    ViewOpen --> ModelFactoryService
    ViewRender --> ViewController
    ModelFactoryService --> PytorchFactory
    ModelFactoryService --> ONNXFactory  
    ModelFactoryService --> CaffeFactory
    PytorchFactory --> PythonExecution
    ViewController --> WebWorker
```

### Test Execution Pipeline

The system validates models through a multi-stage pipeline:

1. **Context Creation**: Test runner creates model context from `models.json` entries
2. **Model Loading**: `view.View.open()` processes the model using `ModelFactoryService`
3. **Format Dispatch**: Service routes to appropriate `ModelFactory` (e.g., `pytorch.ModelFactory`)
4. **Model Parsing**: Factory creates model objects using framework-specific logic
5. **Visualization**: `view.View.render()` creates graph visualization
6. **Error Handling**: System captures and validates expected error messages

Sources: [source/view.js:420-452](), [source/view.js:598-631](), [source/pytorch.js:37-48]()

## Performance Monitoring

The testing system includes performance measurement capabilities integrated with the build pipeline. When enabled, the system collects metrics on model loading and rendering performance.

### Measurement Integration

The `view.View` class supports performance measurement through the host environment:

```javascript
// Performance measurement is enabled via host environment
const worker = this._host.environment('measure') ? null : new view.Worker(this._host);
```

Performance data collection points include:
- Model download time
- Parsing and loading duration  
- Graph layout computation time
- Rendering completion time

Sources: [source/view.js:29-30](), [package.json:28]()

## Playwright UI Testing

The testing system uses Playwright for comprehensive browser-based UI testing, ensuring model visualization works correctly across different browsers and scenarios.

### Playwright Configuration

Netron uses Playwright v1.55.0 for automated UI testing:

```mermaid
graph LR
    subgraph "Test Environment"
        PlaywrightConfig["@playwright/test v1.55.0"]
        CrossBrowser["Multi-browser Support"]
        UIAutomation["UI Automation"]
    end
    
    subgraph "Test Scenarios"
        ModelLoading["Model Loading Tests"]
        Visualization["Graph Visualization"]
        UserInteraction["User Interactions"]
        ErrorHandling["Error Dialog Testing"]
    end
    
    subgraph "Test Targets"
        ElectronApp["Electron Application"]
        WebBrowser["Web Browser Version"]
        ResponsiveUI["Responsive UI Testing"]
    end
    
    PlaywrightConfig --> CrossBrowser
    CrossBrowser --> ModelLoading
    UIAutomation --> UserInteraction
    ModelLoading --> ElectronApp
    Visualization --> WebBrowser
    ErrorHandling --> ResponsiveUI
```

### Test Command Interface

The build system provides several test execution commands:

| Command | Function | Description |
|---------|----------|-------------|
| `npm test` | `node package.js test` | Run full test suite including Playwright tests |
| `npm validate` | `node package.js validate` | Validate model loading without UI testing |
| `npm coverage` | `node package.js coverage` | Generate test coverage reports |

### Test Integration with Core Systems

```mermaid
sequenceDiagram
    participant Playwright as "Playwright Test"
    participant ElectronApp as "Electron App"
    participant ViewSystem as "view.View"
    participant ModelFactory as "ModelFactoryService"
    
    Playwright->>ElectronApp: Launch application
    Playwright->>ElectronApp: Load test model
    ElectronApp->>ViewSystem: open(context)
    ViewSystem->>ModelFactory: Process model
    ModelFactory-->>ViewSystem: Return model/error
    ViewSystem-->>ElectronApp: Update UI
    ElectronApp-->>Playwright: UI state change
    Playwright->>Playwright: Assert expected behavior
```

Sources: [package.json:37-38](), [package.json:26-28](), [source/view.js:32-36]()

## Error Handling Validation

The system validates error handling by testing models that are expected to fail with specific error messages:

```javascript
// Expected error case in models.json
{
  "type": "_",
  "target": "keras2onnx.onnx",
  "source": "https://github.com/...[keras2onnx.onnx]",
  "error": "File format is not onnx.ModelProto (Unexpected end of file)."
}
```

This ensures that Netron produces appropriate error messages when encountering malformed or unsupported models.

Sources: [test/models.json:67-71]()

## Test Result Reporting

The system provides real-time status updates during test execution and summarizes results upon completion:

```
mobilenet_v2.pth
  100% -----------*--------------

download: 45.32
load: 78.56
validate: 12.34
render: 34.56
total: 125.46
```

When running with performance measurements, a CSV file is generated with detailed metrics for each model.

Sources: [test/models.js:53-114](), [test/models.js:324-341]()

## Related Pages

For more information about related systems:

- [Model Loading System](#3) for details on how models are loaded and parsed
- [Framework Support and Metadata System](#4) for information on supported model formats
- [Build and Deployment System](#6) for how the testing system fits into the CI/CD workflow

---

# Page: Test Models and Configuration

# Test Models and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/mlir.js](source/mlir.js)
- [source/python.js](source/python.js)
- [source/pytorch-metadata.json](source/pytorch-metadata.json)
- [source/pytorch.js](source/pytorch.js)
- [source/view.js](source/view.js)
- [test/models.json](test/models.json)
- [tools/pytorch_script.py](tools/pytorch_script.py)

</details>



This page explains the test model catalog and how models are validated across different formats in Netron. The test catalog in `test/models.json` contains over 2,000 model definitions spanning 20+ machine learning frameworks, serving as a comprehensive validation suite for format compatibility and error handling.

## Test Model Catalog Overview

Netron's test model catalog is a comprehensive collection that validates support for machine learning frameworks through:

1. **Format Coverage**: Models from 20+ frameworks including PyTorch, ONNX, TensorFlow, Caffe, and specialized formats
2. **Validation Models**: Known-good models that should load successfully
3. **Error Test Cases**: Intentionally invalid models that test error handling
4. **Edge Cases**: Models with unusual characteristics like quantization, large sizes, or complex structures
5. **Regression Prevention**: Historical models that previously caused issues

The catalog ensures that Netron maintains compatibility across its supported formats while properly handling invalid or corrupted model files.

**Test Model Catalog Architecture**

```mermaid
graph TD
    subgraph "Test Model Catalog"
        ModelsJSON["test/models.json<br/>2000+ Model Definitions"]
        InvalidModels["Invalid Models<br/>type: '_'"]
        ValidModels["Valid Models<br/>20+ Framework Types"]
    end

    subgraph "Test Execution Pipeline"
        ModelsJS["test/models.js<br/>Test Runner"]
        Queue["Queue Class<br/>Model Target Queue"]
        WorkerThreads["Worker Threads<br/>Parallel Processing"]
    end

    subgraph "Model Validation"
        TestHost["TestHost<br/>Isolated Environment"]
        ModelFactoryService["view.ModelFactoryService<br/>Format Dispatcher"]
        FrameworkFactories["pytorch.ModelFactory<br/>onnx.ModelFactory<br/>caffe.ModelFactory<br/>etc."]
    end

    subgraph "Result Collection"
        Logger["Logger Class<br/>Progress Tracking"]
        Table["Table Class<br/>Metrics Collection"]
        MeasuresCSV["measures.csv<br/>Performance Data"]
    end

    ModelsJSON --> ModelsJS
    InvalidModels --> ModelsJS
    ValidModels --> ModelsJS
    ModelsJS --> Queue
    Queue --> WorkerThreads
    WorkerThreads --> TestHost
    TestHost --> ModelFactoryService
    ModelFactoryService --> FrameworkFactories
    WorkerThreads --> Logger
    WorkerThreads --> Table
    Table --> MeasuresCSV
```

Sources: [test/models.json:1-2863](), [source/view.js:27-28](), [source/pytorch.js:11-49]()

## Test Model Catalog Structure

The test catalog is defined in `test/models.json`, containing model definitions that validate Netron's format support. Each model entry follows a consistent schema:

| Field | Description | Example Values |
|-------|-------------|----------------|
| type | Framework identifier or "_" for invalid models | "pytorch", "onnx", "caffe", "tensorflow", "_" |
| target | Model filename or path | "mobilenet_v2.pth", "resnet50.onnx" |
| source | Download URL or archive path | GitHub raw URLs, model repositories |
| format | Optional format version | "PyTorch v1.6", "ONNX v1.8", "Caffe v2" |
| error | Expected error message for invalid models | "File format is not onnx.ModelProto" |
| tags | Optional categorization | "quantization", "skip-render", "validation" |
| link | Reference documentation | GitHub repository, paper, or issue link |

### Framework Coverage by Type

The catalog covers these major framework categories:

- **Deep Learning**: pytorch, onnx, tensorflow, caffe, caffe2, keras
- **Mobile/Edge**: tflite, coreml, ncnn, mnn, armnn  
- **Classical ML**: sklearn, xgboost, lightgbm
- **Specialized**: mlir, barracuda, acuity, bigdl
- **Invalid Cases**: type "_" for error handling validation

**Model Catalog Schema and Framework Distribution**

```mermaid
classDiagram
    class ModelDefinition {
        string type
        string target  
        string source
        string format
        string error
        string tags
        string link
        +isValid() bool
        +getFramework() string
    }
    
    class ValidModel {
        type: "pytorch|onnx|caffe|..."
        format: "PyTorch v1.6"
        +shouldLoad() true
    }
    
    class InvalidModel {
        type: "_"
        error: "Expected error message"
        +shouldFail() true
    }
    
    class FrameworkTypes {
        pytorch: "pytorch.ModelFactory"
        onnx: "onnx.ModelFactory" 
        caffe: "caffe.ModelFactory"
        tensorflow: "tensorflow.ModelFactory"
        sklearn: "sklearn.ModelFactory"
        coreml: "coreml.ModelFactory"
        tflite: "tflite.ModelFactory"
    }
    
    ModelDefinition <|-- ValidModel
    ModelDefinition <|-- InvalidModel
    ValidModel --> FrameworkTypes
```

Sources: [test/models.json:1-2863](), [source/pytorch.js:11-49]()

### Model Validation Categories

The catalog contains three primary validation categories:

#### Valid Models
Models expected to load successfully, verifying format compatibility:

```json
{
  "type": "pytorch",
  "target": "mobilenet_v2.pth",
  "source": "https://download.pytorch.org/models/mobilenet_v2-b0353104.pth",
  "format": "PyTorch v1.6",
  "link": "https://github.com/pytorch/vision"
}
```

#### Invalid Models
Intentionally malformed models testing error handling (type `"_"`):

```json
{
  "type": "_",
  "target": "keras2onnx.onnx", 
  "source": "https://github.com/lutzroeder/netron/files/5738366/keras2onnx.onnx.zip[keras2onnx.onnx]",
  "error": "File format is not onnx.ModelProto (Unexpected end of file).",
  "link": "https://github.com/lutzroeder/netron/issues/6"
}
```

#### Specialized Test Cases
Models with specific characteristics for edge case validation:

```json
{
  "type": "caffe2",
  "target": "FBNet-A-int8/model.pbtxt,FBNet-A-int8/model_init.pb",
  "source": "https://dl.fbaipublicfiles.com/fbnet/models/FBNet_caffe2.zip",
  "format": "Caffe2",
  "tags": "quantization",
  "link": "https://github.com/facebookresearch/mobile-vision"
}
```

Sources: [test/models.json:2-70](), [test/models.json:792-799]()

## Model Validation Process

The validation process validates models across different formats through a systematic pipeline:

1. **Catalog Loading**: Parse `test/models.json` into model definitions
2. **Format Identification**: Map model types to appropriate `ModelFactory` implementations  
3. **Target Creation**: Generate test targets with download and validation steps
4. **Parallel Processing**: Execute validations across worker threads
5. **Result Validation**: Verify successful loads or expected error messages

**Model Validation Flow Across Formats**

```mermaid
sequenceDiagram
    participant TestRunner as "test/models.js"
    participant Queue as "Queue Class"
    participant Worker as "Worker Thread"
    participant Target as "Target Class"
    participant MFS as "view.ModelFactoryService"
    participant Factory as "Framework ModelFactory"
    participant PythonExec as "python.Execution"

    TestRunner->>+Queue: Load test/models.json catalog
    TestRunner->>+Worker: spawn worker threads
    Worker->>+Queue: dequeue next model
    Queue-->>-Worker: ModelDefinition
    Worker->>+Target: create test target
    Target->>Target: download model file
    Target->>+MFS: attempt model load
    MFS->>MFS: identify format type
    
    alt PyTorch Model
        MFS->>+Factory: pytorch.ModelFactory.open()
        Factory->>+PythonExec: execute Python parsing
        PythonExec-->>-Factory: parsed model structure
        Factory-->>-MFS: pytorch.Model
    else ONNX Model  
        MFS->>+Factory: onnx.ModelFactory.open()
        Factory-->>-MFS: onnx.Model
    else Invalid Model
        MFS->>+Factory: attempt format parsing
        Factory-->>-MFS: throw expected error
    end
    
    MFS-->>-Target: Model or Error
    Target->>Target: validate result matches expectation
    
    alt Valid Model Expected
        Target->>Target: verify successful load
        Target->>Target: attempt graph rendering
    else Error Expected
        Target->>Target: verify error message matches
    end
    
    Target-->>-Worker: validation result
    Worker->>Queue: request next model
```

Sources: [source/view.js:27-28](), [source/pytorch.js:11-49](), [source/python.js:6-13]()

## Test Queue Management

The `Queue` class manages test model targets and supports filtering based on:

- Pattern matching: Test only models matching specific patterns
- Tag filtering: Test only models with specific tags (e.g., "quantization", "validation")

```javascript
// Example patterns:
// "onnx*" - All ONNX models
// "tag:quantization" - All models with quantization tag
```

The queue ensures efficient parallel processing by distributing work across multiple worker threads.

Sources: [test/models.js:116-152]()

## Performance Measurement

The testing system can measure performance metrics when run with the `measure` option:

```bash
node test/models.js measure
```

This collects timing data for each stage of model processing:

| Metric | Description |
|--------|-------------|
| download | Time to download the model file |
| load | Time to parse and load the model structure |
| validate | Time to validate the model's internal representation |
| render | Time to layout and render the model graph |

Results are saved to a CSV file for further analysis.

Sources: [test/models.js:153-192](), [test/models.js:325-341]()

## Worker Threading Model

For efficient testing, the system uses worker threads to process models in parallel:

```mermaid
graph TD
    subgraph "Main Thread"
        MainProcess["Main Process"]
        Queue["Test Queue"]
        Logger["Status Logger"]
    end

    subgraph "Worker Threads"
        Worker1["Worker 1"]
        Worker2["Worker 2"]
        Worker3["Worker 3"]
        Worker4["Worker 4"]
    end

    MainProcess --> Queue
    Queue --> Worker1
    Queue --> Worker2
    Queue --> Worker3
    Queue --> Worker4
    Worker1 --> Logger
    Worker2 --> Logger
    Worker3 --> Logger
    Worker4 --> Logger
```

The number of worker threads is automatically calculated based on available CPU cores, with a maximum of 10 workers.

When running in `measure` mode, tests run in a single thread to ensure accurate timing measurements.

Sources: [test/models.js:193-264](), [test/models.js:318-323]()

## Test Status Reporting

The `Logger` class provides real-time status updates during test execution:

- Current model being processed
- Download progress
- Decompression status
- Write status

For parallel execution, the logger consolidates status from multiple workers into a single display.

Sources: [test/models.js:53-114]()

## Integration with Core Model Loading System

The test validation system directly uses Netron's production model loading pipeline, ensuring test results reflect real application behavior:

**Test-to-Production Integration**

```mermaid
graph TD
    subgraph "Test Catalog System"
        TestModelsJSON["test/models.json<br/>Model Definitions"]
        TestRunner["test/models.js<br/>Test Orchestrator"]
        TargetClass["Target Class<br/>Test Execution"]
    end
    
    subgraph "Production Model Loading"
        ViewModelFactoryService["view.ModelFactoryService<br/>Format Dispatcher"]
        PythonExecution["python.Execution<br/>Python Runtime"]
        PytorchModelFactory["pytorch.ModelFactory<br/>PyTorch Loader"]
        OnnxModelFactory["onnx.ModelFactory<br/>ONNX Loader"] 
        CaffeModelFactory["caffe.ModelFactory<br/>Caffe Loader"]
    end
    
    subgraph "Model Representation"
        PytorchModel["pytorch.Model"]
        PytorchGraph["pytorch.Graph"]
        PytorchNode["pytorch.Node"]
        GraphVisualization["Graph Rendering"]
    end
    
    TestModelsJSON --> TestRunner
    TestRunner --> TargetClass
    TargetClass --> ViewModelFactoryService
    ViewModelFactoryService --> PytorchModelFactory
    ViewModelFactoryService --> OnnxModelFactory
    ViewModelFactoryService --> CaffeModelFactory
    
    PytorchModelFactory --> PythonExecution
    PytorchModelFactory --> PytorchModel
    PytorchModel --> PytorchGraph
    PytorchGraph --> PytorchNode
    PytorchNode --> GraphVisualization
```

This architecture ensures that format-specific model factories tested in the catalog (`pytorch.ModelFactory`, `onnx.ModelFactory`, etc.) are identical to those used in the main Netron application.

Sources: [source/view.js:27-28](), [source/pytorch.js:11-69](), [source/python.js:6-13]()

## Command Line Interface

The test system can be invoked with the following options:

```
node test/models.js [patterns] [measure] [profile]
```

- **patterns**: Optional patterns to filter which models to test (e.g., "onnx*", "pytorch*")
- **measure**: Enable performance measurement mode
- **profile**: Enable CPU profiling (creates a profile.cpuprofile file)

In `measure` mode, performance metrics are collected and saved to a CSV file.

In `profile` mode, CPU profiling data is collected for performance analysis.

Sources: [test/models.js:266-354]()

## Handling Specific Framework Issues

The test configuration includes specific test cases for challenging model formats and corner cases, such as:

- Malformed protocol buffer files
- Corrupt ZIP archives
- Invalid file headers
- Files with unexpected content types
- Truncated model files
- Models with unusual quantization parameters

These targeted test cases help maintain robust error handling across the application.

Sources: [test/models.json:33-223]()

---

# Page: Automated Testing Framework

# Automated Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [package-lock.json](package-lock.json)
- [package.js](package.js)
- [package.json](package.json)

</details>



## Purpose and Scope

This document covers Netron's comprehensive automated testing framework, which validates model loading, UI functionality, and code quality across multiple platforms and browsers. The framework combines Playwright-based UI testing, model validation testing, and static analysis to ensure reliability across Netron's diverse model format support and deployment targets.

For information about the test model catalog and validation configurations, see [Test Models and Configuration](#7.1). For details about the CI/CD integration of these tests, see [Continuous Integration and Deployment](#6.2).

## Test Execution Architecture

The testing framework is orchestrated through the main build system and provides multiple execution modes for different validation scenarios.

### Test Orchestration Flow

```mermaid
flowchart TD
    CLI["npm test / node package.js test"]
    TEST_FUNC["test() function"]
    
    CLI --> TEST_FUNC
    
    TEST_FUNC --> DESKTOP_CHECK{{"target === 'desktop'?"}}
    TEST_FUNC --> BROWSER_CHECK{{"target === 'browser'?"}}
    TEST_FUNC --> MODEL_CHECK{{"models === true?"}}
    
    DESKTOP_CHECK -->|Yes| PLAYWRIGHT_INSTALL["npx playwright install --with-deps"]
    PLAYWRIGHT_INSTALL --> XVFB_CHECK{{"Linux CI environment?"}}
    XVFB_CHECK -->|Yes| XVFB_RUN["xvfb-run -a npx playwright test --project=desktop"]
    XVFB_CHECK -->|No| PLAYWRIGHT_DESKTOP["npx playwright test --project=desktop"]
    
    BROWSER_CHECK -->|Yes| PLATFORM_CHECK{{"process.platform !== 'win32'?"}}
    PLATFORM_CHECK -->|Yes| PLAYWRIGHT_BROWSER_INSTALL["npx playwright install --with-deps"]
    PLAYWRIGHT_BROWSER_INSTALL --> HEADED_CHECK{{"CI environment?"}}
    HEADED_CHECK -->|Yes| PLAYWRIGHT_BROWSER_HEADLESS["npx playwright test --project=browser"]
    HEADED_CHECK -->|No| PLAYWRIGHT_BROWSER_HEADED["npx playwright test --project=browser --headed"]
    
    MODEL_CHECK -->|Yes| MODELS_JS["node test/models.js"]
    
    XVFB_RUN --> CONTINUE["Continue loop"]
    PLAYWRIGHT_DESKTOP --> CONTINUE
    PLAYWRIGHT_BROWSER_HEADLESS --> CONTINUE
    PLAYWRIGHT_BROWSER_HEADED --> CONTINUE
    MODELS_JS --> END_TEST["Test completion"]
    CONTINUE --> TEST_FUNC
```

**Sources:** [package.js:515-544]()

### Validation Pipeline

```mermaid
flowchart TD
    VALIDATE_CMD["npm run validate / node package.js validate"]
    
    VALIDATE_CMD --> LINT["lint()"]
    LINT --> TEST_VALIDATION["test('tag:validation')"]
    TEST_VALIDATION --> TEST_DESKTOP["test('desktop')"]
    TEST_DESKTOP --> TEST_BROWSER["test('browser')"]
    
    LINT --> ESLINT["npx eslint --cache"]
    LINT --> RUFF["python -m ruff check"]
    
    TEST_VALIDATION --> MODELS_VALIDATION["node test/models.js tag:validation"]
    TEST_DESKTOP --> PLAYWRIGHT_DESKTOP_VAL["Playwright desktop tests"]
    TEST_BROWSER --> PLAYWRIGHT_BROWSER_VAL["Playwright browser tests"]
    
    ESLINT --> VALIDATION_COMPLETE["Validation complete"]
    RUFF --> VALIDATION_COMPLETE
    MODELS_VALIDATION --> VALIDATION_COMPLETE
    PLAYWRIGHT_DESKTOP_VAL --> VALIDATION_COMPLETE
    PLAYWRIGHT_BROWSER_VAL --> VALIDATION_COMPLETE
```

**Sources:** [package.js:546-555](), [package.js:507-513]()

## Playwright-Based UI Testing

The framework uses Playwright for automated UI testing across desktop (Electron) and browser environments, ensuring consistent functionality across deployment targets.

### Test Environment Configuration

| Test Type | Environment | Platform Support | Execution Mode |
|-----------|-------------|------------------|----------------|
| Desktop | Electron app | All platforms | Headless (CI) / Visual (local) |
| Browser | Web application | Non-Windows | Headless (CI) / Headed (local) |

### Platform-Specific Execution

The framework adapts execution based on the runtime environment:

- **Linux CI environments**: Uses `xvfb-run -a` for virtual display management
- **Local development**: Supports headed mode for visual debugging
- **Windows**: Desktop tests only (browser tests skipped due to platform limitations)

```mermaid
graph LR
    PLAYWRIGHT_CONFIG["test/playwright.config.js"]
    
    PLAYWRIGHT_CONFIG --> DESKTOP_PROJECT["--project=desktop"]
    PLAYWRIGHT_CONFIG --> BROWSER_PROJECT["--project=browser"]
    
    DESKTOP_PROJECT --> ELECTRON_TARGET["Electron Application"]
    BROWSER_PROJECT --> WEB_TARGET["Web Application"]
    
    ELECTRON_TARGET --> ALL_PLATFORMS["Windows, macOS, Linux"]
    WEB_TARGET --> UNIX_PLATFORMS["macOS, Linux only"]
    
    subgraph "CI Environment Detection"
        GITHUB_ACTIONS["process.env.GITHUB_ACTIONS"]
        CI_VAR["process.env.CI"]
        LINUX_PLATFORM["process.platform === 'linux'"]
        
        GITHUB_ACTIONS --> XVFB["xvfb-run -a"]
        CI_VAR --> XVFB
        LINUX_PLATFORM --> XVFB
    end
```

**Sources:** [package.js:519-534]()

## Model Validation Testing

The framework includes comprehensive model validation through the `test/models.js` system, which tests model loading and parsing across Netron's extensive format support.

### Model Test Execution

```mermaid
flowchart TD
    MODELS_JS["node test/models.js"]
    TARGET_ARGS["Command line arguments"]
    
    MODELS_JS --> TARGET_FILTER{"target filter provided?"}
    TARGET_ARGS --> TARGET_FILTER
    
    TARGET_FILTER -->|Yes| FILTERED_MODELS["Test specific model formats"]
    TARGET_FILTER -->|No| ALL_MODELS["Test all model formats"]
    
    FILTERED_MODELS --> MODEL_VALIDATION["Model loading validation"]
    ALL_MODELS --> MODEL_VALIDATION
    
    MODEL_VALIDATION --> FORMAT_PYTORCH["PyTorch models"]
    MODEL_VALIDATION --> FORMAT_ONNX["ONNX models"] 
    MODEL_VALIDATION --> FORMAT_TF["TensorFlow models"]
    MODEL_VALIDATION --> FORMAT_OTHER["Other format models"]
    
    FORMAT_PYTORCH --> VALIDATION_COMPLETE["Validation results"]
    FORMAT_ONNX --> VALIDATION_COMPLETE
    FORMAT_TF --> VALIDATION_COMPLETE
    FORMAT_OTHER --> VALIDATION_COMPLETE
```

### Tag-Based Test Organization

The model validation system supports tag-based filtering for targeted testing:

- `tag:validation`: Runs core validation tests for CI pipeline
- Format-specific filters: Target specific model formats
- Custom filters: Support arbitrary test selection criteria

**Sources:** [package.js:540-543]()

## Code Quality Assurance

The testing framework integrates static analysis and linting to maintain code quality across JavaScript and Python components.

### Multi-Language Linting Pipeline

```mermaid
graph TD
    LINT_FUNCTION["lint()"]
    
    LINT_FUNCTION --> INSTALL_DEPS["install()"]
    INSTALL_DEPS --> ESLINT_EXEC["npx eslint --cache --cache-location ./dist/lint/.eslintcache"]
    ESLINT_EXEC --> RUFF_EXEC["python -m ruff check . --quiet"]
    
    subgraph "JavaScript Analysis"
        ESLINT["ESLint 9.34.0"]
        ESLINT_CACHE["Cache: ./dist/lint/.eslintcache"]
        ESLINT --> ESLINT_CACHE
    end
    
    subgraph "Python Analysis"
        RUFF["Ruff linter"]
        RUFF_QUIET["--quiet mode"]
        RUFF --> RUFF_QUIET
    end
    
    ESLINT_EXEC --> ESLINT
    RUFF_EXEC --> RUFF
    
    ESLINT_CACHE --> QUALITY_RESULTS["Code quality results"]
    RUFF_QUIET --> QUALITY_RESULTS
```

The linting system maintains separate configurations for:
- **JavaScript/TypeScript**: ESLint with caching for performance
- **Python**: Ruff for fast Python code analysis

**Sources:** [package.js:507-513](), [package.json:36-42]()

## Coverage Reporting

The framework provides code coverage analysis through NYC (Istanbul) integration, instrumenting the source code for coverage measurement during test execution.

### Coverage Instrumentation Process

```mermaid
flowchart TD
    COVERAGE_CMD["npm run coverage / node package.js coverage"]
    
    COVERAGE_CMD --> CLEAN_NYC["rm dist/nyc"]
    CLEAN_NYC --> MKDIR_NYC["mkdir dist/nyc"]
    MKDIR_NYC --> COPY_PKG["cp package.json dist/nyc"]
    COPY_PKG --> COPY_SOURCE["cp -R source dist/nyc"]
    COPY_SOURCE --> INSTRUMENT["nyc instrument --compact false source dist/nyc/source"]
    INSTRUMENT --> RUN_ELECTRON["nyc --instrument npx electron ./dist/nyc"]
    
    subgraph "NYC Configuration"
        NYC_CONFIG["package.json.nyc"]
        REPORTER["reporter: 'json'"]
        REPORT_DIR["report-dir: 'dist/nyc/report'"]
        TEMP_DIR["temp-dir: 'dist/nyc/.nyc_output'"]
        
        NYC_CONFIG --> REPORTER
        NYC_CONFIG --> REPORT_DIR
        NYC_CONFIG --> TEMP_DIR
    end
    
    RUN_ELECTRON --> COVERAGE_REPORT["Coverage analysis"]
```

### Coverage Configuration

The coverage system uses the following NYC configuration:

| Setting | Value | Purpose |
|---------|--------|---------|
| `reporter` | `"json"` | Generate JSON coverage reports |
| `report-dir` | `"dist/nyc/report"` | Output directory for reports |
| `temp-dir` | `"dist/nyc/.nyc_output"` | Temporary coverage data |

**Sources:** [package.js:626-633](), [package.json:49-53]()

## Integration with Build System

The testing framework integrates seamlessly with Netron's build and CI/CD systems through standardized npm scripts and build targets.

### Script Integration

```mermaid
graph LR
    subgraph "package.json scripts"
        TEST_SCRIPT["test: 'node package.js test'"]
        VALIDATE_SCRIPT["validate: 'node package.js validate'"] 
        COVERAGE_SCRIPT["coverage: 'node package.js coverage'"]
        LINT_SCRIPT["lint: 'node package.js lint'"]
    end
    
    subgraph "package.js functions"
        TEST_FUNC["test()"]
        VALIDATE_FUNC["validate()"]
        COVERAGE_FUNC["coverage()"]
        LINT_FUNC["lint()"]
    end
    
    TEST_SCRIPT --> TEST_FUNC
    VALIDATE_SCRIPT --> VALIDATE_FUNC
    COVERAGE_SCRIPT --> COVERAGE_FUNC
    LINT_SCRIPT --> LINT_FUNC
    
    subgraph "CI/CD Integration"
        GITHUB_ACTIONS["GitHub Actions"]
        PLAYWRIGHT_CI["Playwright Tests"]
        MODEL_VALIDATION["Model Validation"]
    end
    
    VALIDATE_FUNC --> GITHUB_ACTIONS
    TEST_FUNC --> PLAYWRIGHT_CI
    TEST_FUNC --> MODEL_VALIDATION
```

The framework provides multiple entry points for different testing scenarios:
- `npm test`: Interactive testing with model validation
- `npm run validate`: Full validation pipeline for CI/CD
- `npm run coverage`: Coverage analysis for quality metrics
- `npm run lint`: Static analysis only

**Sources:** [package.json:16-31](), [package.js:515-555]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/coreml.js](source/coreml.js)
- [source/keras.js](source/keras.js)
- [source/mxnet.js](source/mxnet.js)
- [source/onnx.js](source/onnx.js)
- [source/openvino.js](source/openvino.js)
- [source/paddle.js](source/paddle.js)
- [source/tf.js](source/tf.js)
- [tools/caffe](tools/caffe)
- [tools/cntk](tools/cntk)
- [tools/coreml](tools/coreml)
- [tools/keras](tools/keras)
- [tools/onnx](tools/onnx)
- [tools/paddle](tools/paddle)
- [tools/pytorch](tools/pytorch)
- [tools/sklearn](tools/sklearn)
- [tools/tf](tools/tf)

</details>



This guide provides technical guidance for developers who want to contribute to, extend, or customize Netron. It covers development environment setup, codebase architecture, key workflows, and best practices for adding new features or model format support.

For information about adding support for specific new model formats, see [Adding Support for New Formats](#8.1). For details about the overall system architecture, see [Core Architecture](#2).

## Development Environment Setup

### Prerequisites and Dependencies

Netron requires Node.js for the main development environment and Python for framework-specific tooling. The build system supports multiple platforms through shell scripts and cross-platform Node.js tooling.

```mermaid
graph TD
    subgraph "Development Environment"
        NODE["Node.js Runtime<br/>Core JavaScript execution"]
        PYTHON["Python Environment<br/>ML framework integration"]
        GIT["Git<br/>Source control"]
    end
    
    subgraph "Build Tools"
        PACKAGE["package.js<br/>Build orchestration"]
        TOOLS["tools/* scripts<br/>Framework-specific builds"]
        MAKEFILE["Makefile<br/>Build targets"]
    end
    
    subgraph "Framework Toolchains"
        PROTOC["protoc<br/>Protocol Buffer compiler"]
        FLATC["flatc<br/>FlatBuffer compiler"]
        PYTHON_DEPS["Python packages<br/>tensorflow, torch, onnx, etc."]
    end
    
    NODE --> PACKAGE
    PYTHON --> TOOLS
    TOOLS --> PROTOC
    TOOLS --> FLATC
    TOOLS --> PYTHON_DEPS
```

The development environment relies on framework-specific virtual environments managed by individual tool scripts. Each supported ML framework has its own build script in the `tools/` directory that handles dependency management and schema generation.

**Sources:** [tools/onnx:11-19](), [tools/tf:11-19](), [tools/pytorch:11-19](), [tools/sklearn:11-19](), [package.js]()

### Framework Build Scripts

Each major ML framework has a dedicated build script that manages its development lifecycle:

| Script | Purpose | Key Operations |
|--------|---------|----------------|
| `tools/onnx` | ONNX format support | Virtual environment, protobuf compilation, metadata generation |
| `tools/tf` | TensorFlow/Keras/TFLite | Schema compilation, metadata extraction |
| `tools/pytorch` | PyTorch format support | Protobuf/FlatBuffer schema generation |
| `tools/coreml` | Core ML support | Protocol buffer compilation |
| `tools/paddle` | PaddlePaddle support | Schema and metadata generation |

Each script provides standard commands: `clean`, `sync`, `install`, `schema`, and `metadata`. The `sync` command pulls upstream framework sources, `schema` generates JavaScript binding files, and `metadata` extracts operation definitions.

**Sources:** [tools/onnx:126-135](), [tools/tf:88-97](), [tools/pytorch:76-85](), [tools/coreml:42-49]()

## Codebase Architecture Overview

### Model Factory Pattern

Netron uses a consistent `ModelFactory` pattern across all supported formats. Each format implements the same interface for model detection and loading:

```mermaid
graph TB
    subgraph "ModelFactory Interface"
        MATCH["match(context)<br/>Format detection"]
        OPEN["open(context)<br/>Model loading"]
        FILTER["filter(context, match)<br/>Priority filtering"]
    end
    
    subgraph "Format Implementations"
        ONNX_FACTORY["onnx.ModelFactory"]
        TF_FACTORY["tf.ModelFactory"]
        KERAS_FACTORY["keras.ModelFactory"]
        PYTORCH_FACTORY["pytorch.ModelFactory"]
        COREML_FACTORY["coreml.ModelFactory"]
        PADDLE_FACTORY["paddle.ModelFactory"]
    end
    
    subgraph "Core Data Structures"
        MODEL["Model<br/>Top-level container"]
        GRAPH["Graph<br/>Computation graph"]
        NODE["Node<br/>Operation node"]
        TENSOR["Tensor<br/>Weight data"]
    end
    
    ONNX_FACTORY --> MATCH
    TF_FACTORY --> MATCH
    KERAS_FACTORY --> MATCH
    PYTORCH_FACTORY --> MATCH
    COREML_FACTORY --> MATCH
    PADDLE_FACTORY --> MATCH
    
    MATCH --> MODEL
    OPEN --> MODEL
    MODEL --> GRAPH
    GRAPH --> NODE
    GRAPH --> TENSOR
```

The `match` method performs format detection using file extensions, magic bytes, or content analysis. The `open` method constructs the internal model representation. The `filter` method resolves conflicts when multiple formats match the same file.

**Sources:** [source/onnx.js:6-46](), [source/tf.js:10-234](), [source/keras.js:8-64](), [source/paddle.js:9-47]()

### Metadata System Architecture

Operation metadata is managed through a centralized system that maps framework operations to their parameters and types:

```mermaid
graph LR
    subgraph "Metadata Generation"
        UPSTREAM["Upstream Frameworks<br/>github.com/onnx/*<br/>github.com/tensorflow/*"]
        SCRIPTS["Python Scripts<br/>*_script.py"]
        METADATA_JSON["Metadata Files<br/>*-metadata.json"]
    end
    
    subgraph "Schema Generation"
        PROTO_FILES["Protocol Buffers<br/>*.proto"]
        FBS_FILES["FlatBuffers<br/>*.fbs"]
        GENERATED_JS["Generated JavaScript<br/>*-proto.js, *-schema.js"]
    end
    
    subgraph "Runtime Usage"
        MODEL_LOADERS["Model Loaders<br/>*.js"]
        METADATA_SYSTEM["Metadata System<br/>Type information"]
        UI_RENDERING["UI Rendering<br/>Property display"]
    end
    
    UPSTREAM --> SCRIPTS
    UPSTREAM --> PROTO_FILES
    UPSTREAM --> FBS_FILES
    SCRIPTS --> METADATA_JSON
    PROTO_FILES --> GENERATED_JS
    FBS_FILES --> GENERATED_JS
    
    MODEL_LOADERS --> METADATA_SYSTEM
    GENERATED_JS --> MODEL_LOADERS
    METADATA_JSON --> METADATA_SYSTEM
    METADATA_SYSTEM --> UI_RENDERING
```

The metadata system separates schema definition (structural format) from semantic metadata (operation descriptions, parameter types, default values). This separation allows the UI to provide rich information about model operations without hardcoding framework-specific knowledge.

**Sources:** [tools/onnx:114-124](), [tools/tf:67-86](), [tools/pytorch:65-74]()

## Key Development Workflows

### Adding New Model Format Support

When adding support for a new ML framework, follow this established pattern:

1. **Create ModelFactory Class**: Implement `match()`, `open()`, and `filter()` methods
2. **Add Build Tooling**: Create a script in `tools/` directory for schema generation
3. **Generate Schemas**: Set up protobuf/flatbuffer compilation if needed
4. **Extract Metadata**: Create operation metadata extraction script
5. **Add Tests**: Include test models in the validation pipeline

```mermaid
flowchart TD
    START["New Format Request"] --> RESEARCH["Research Format<br/>File structure, schemas"]
    RESEARCH --> FACTORY["Create ModelFactory<br/>source/newformat.js"]
    FACTORY --> TOOL_SCRIPT["Create Tool Script<br/>tools/newformat"]
    TOOL_SCRIPT --> SCHEMA["Generate Schemas<br/>*-proto.js, *-schema.js"]
    SCHEMA --> METADATA["Extract Metadata<br/>*-metadata.json"]
    METADATA --> TESTS["Add Test Cases<br/>test/models/"]
    TESTS --> INTEGRATION["Integration Testing"]
    INTEGRATION --> DOCUMENTATION["Update Documentation"]
```

The `match` method typically uses file extensions, magic bytes, or content parsing to identify the format. The `open` method handles deserialization and converts to Netron's internal representation.

**Sources:** [source/onnx.js:8-34](), [source/tf.js:12-234](), [source/keras.js:10-64]()

### Schema and Metadata Generation

Framework-specific schemas are generated from upstream sources using automated scripts:

```mermaid
graph TB
    subgraph "Schema Generation Process"
        SYNC["tools/{framework} sync<br/>Download upstream sources"]
        INSTALL["tools/{framework} install<br/>Setup Python environment"]
        SCHEMA_GEN["tools/{framework} schema<br/>Compile protobuf/flatbuffer"]
        METADATA_GEN["tools/{framework} metadata<br/>Extract operation metadata"]
    end
    
    subgraph "Generated Artifacts"
        PROTO_JS["*-proto.js<br/>Protocol buffer classes"]
        SCHEMA_JS["*-schema.js<br/>FlatBuffer classes"]
        METADATA_JSON["*-metadata.json<br/>Operation definitions"]
    end
    
    subgraph "Build Integration"
        PACKAGE_JS["package.js<br/>Build orchestration"]
        CI_PIPELINE["GitHub Actions<br/>Automated builds"]
    end
    
    SYNC --> INSTALL
    INSTALL --> SCHEMA_GEN
    SCHEMA_GEN --> METADATA_GEN
    
    SCHEMA_GEN --> PROTO_JS
    SCHEMA_GEN --> SCHEMA_JS
    METADATA_GEN --> METADATA_JSON
    
    PACKAGE_JS --> SYNC
    CI_PIPELINE --> PACKAGE_JS
```

Schema generation typically requires the upstream framework's Python package to introspect operation definitions and extract type information. This is why each tool script manages its own Python virtual environment.

**Sources:** [tools/onnx:100-124](), [tools/tf:44-86](), [tools/pytorch:46-74]()

## Testing and Quality Assurance

### Model Validation Pipeline

Netron includes a comprehensive test suite that validates model loading across different formats:

```mermaid
graph LR
    subgraph "Test Models"
        TEST_CATALOG["test/models/<br/>Format-specific samples"]
        ONLINE_MODELS["External Model URLs<br/>Downloaded on demand"]
    end
    
    subgraph "Validation Process"
        MODEL_LOADING["Model Loading Tests<br/>Format detection & parsing"]
        RENDERING_TESTS["Rendering Tests<br/>Graph visualization"]
        PLAYWRIGHT["Playwright Tests<br/>End-to-end UI testing"]
    end
    
    subgraph "Quality Gates"
        CI_VALIDATION["GitHub Actions<br/>Automated validation"]
        CODEQL["CodeQL Analysis<br/>Security scanning"]
        COVERAGE["Test Coverage<br/>Metrics reporting"]
    end
    
    TEST_CATALOG --> MODEL_LOADING
    ONLINE_MODELS --> MODEL_LOADING
    MODEL_LOADING --> RENDERING_TESTS
    RENDERING_TESTS --> PLAYWRIGHT
    
    PLAYWRIGHT --> CI_VALIDATION
    CI_VALIDATION --> CODEQL
    CI_VALIDATION --> COVERAGE
```

The test system validates that models can be loaded without errors and that the generated graph structures are well-formed. Playwright tests ensure the UI correctly displays model information and handles user interactions.

**Sources:** [test/models/](), [.github/workflows/]()

## Build System Overview

### Multi-Target Build Architecture

Netron's build system supports multiple distribution targets through a centralized orchestration script:

```mermaid
graph TD
    subgraph "Build Orchestration"
        PACKAGE_JS["package.js<br/>Main build coordinator"]
        NPM_SCRIPTS["package.json scripts<br/>Build target definitions"]
        MAKEFILE["Makefile<br/>Platform-specific targets"]
    end
    
    subgraph "Distribution Targets"
        ELECTRON["Electron Applications<br/>macOS, Windows, Linux"]
        WEB_DIST["Web Application<br/>Static file distribution"]
        PYTHON_PKG["Python Package<br/>PyPI distribution"]
        PKG_MANAGERS["Package Managers<br/>npm, snap, brew, winget"]
    end
    
    subgraph "Build Dependencies"
        FRAMEWORK_SCHEMAS["Framework Schemas<br/>Generated JavaScript"]
        METADATA_FILES["Metadata Files<br/>Operation definitions"]
        ASSET_PROCESSING["Asset Processing<br/>Icons, styles, templates"]
    end
    
    PACKAGE_JS --> ELECTRON
    PACKAGE_JS --> WEB_DIST
    PACKAGE_JS --> PYTHON_PKG
    PACKAGE_JS --> PKG_MANAGERS
    
    FRAMEWORK_SCHEMAS --> PACKAGE_JS
    METADATA_FILES --> PACKAGE_JS
    ASSET_PROCESSING --> PACKAGE_JS
```

The build system is designed to be cross-platform and handles the complexity of packaging the same core functionality for multiple deployment targets. Each target has specific requirements for bundling, dependency management, and distribution.

**Sources:** [package.js](), [package.json](), [Makefile]()

### Continuous Integration Pipeline

Automated builds and deployments are managed through GitHub Actions workflows:

```mermaid
graph LR
    subgraph "Trigger Events"
        PUSH["Code Push<br/>main branch"]
        PR["Pull Request<br/>Validation"]
        SCHEDULE["Scheduled Build<br/>Nightly updates"]
    end
    
    subgraph "Build Matrix"
        UBUNTU["Ubuntu<br/>Linux builds"]
        MACOS["macOS<br/>Darwin builds"]
        WINDOWS["Windows<br/>Win32 builds"]
    end
    
    subgraph "Build Steps"
        DEPS["Install Dependencies<br/>Node.js, Python, tools"]
        SCHEMAS["Generate Schemas<br/>Framework bindings"]
        BUILD["Build Artifacts<br/>Multiple targets"]
        TEST["Run Tests<br/>Validation pipeline"]
    end
    
    subgraph "Distribution"
        RELEASES["GitHub Releases<br/>Tagged versions"]
        PACKAGES["Package Registries<br/>npm, PyPI, etc."]
        STORES["App Stores<br/>Platform-specific"]
    end
    
    PUSH --> UBUNTU
    PR --> UBUNTU
    SCHEDULE --> UBUNTU
    PUSH --> MACOS
    PUSH --> WINDOWS
    
    UBUNTU --> DEPS
    MACOS --> DEPS
    WINDOWS --> DEPS
    
    DEPS --> SCHEMAS
    SCHEMAS --> BUILD
    BUILD --> TEST
    
    TEST --> RELEASES
    RELEASES --> PACKAGES
    RELEASES --> STORES
```

The CI pipeline ensures that all supported platforms can build successfully and that changes don't break existing functionality. It also automates the complex process of publishing to multiple distribution channels.

**Sources:** [.github/workflows/]()

## Contributing Guidelines

### Code Organization Principles

The codebase follows consistent organizational patterns that new contributors should understand:

- **Format Loaders**: Each ML framework has a dedicated JavaScript file in `source/` (e.g., `pytorch.js`, `onnx.js`)
- **Build Tools**: Framework-specific build scripts in `tools/` directory handle schema generation and metadata extraction
- **Generated Files**: Schema bindings (`*-proto.js`, `*-schema.js`) and metadata files (`*-metadata.json`) are generated, not hand-edited
- **Test Data**: Test models organized by format in `test/models/` with corresponding validation scripts

When contributing new features, follow the established patterns for consistency and maintainability. Use the existing ModelFactory implementations as templates for new format support.

**Sources:** [source/onnx.js:1-50](), [tools/onnx:1-50](), [test/models/]()

---

# Page: Adding Support for New Formats

# Adding Support for New Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/coreml.js](source/coreml.js)
- [source/keras.js](source/keras.js)
- [source/mxnet.js](source/mxnet.js)
- [source/onnx.js](source/onnx.js)
- [source/openvino.js](source/openvino.js)
- [source/paddle.js](source/paddle.js)
- [source/tf.js](source/tf.js)
- [tools/caffe](tools/caffe)
- [tools/cntk](tools/cntk)
- [tools/coreml](tools/coreml)
- [tools/keras](tools/keras)
- [tools/onnx](tools/onnx)
- [tools/paddle](tools/paddle)
- [tools/pytorch](tools/pytorch)
- [tools/sklearn](tools/sklearn)
- [tools/tf](tools/tf)

</details>



This document provides a comprehensive guide for implementing support for new machine learning model formats in Netron. It covers the architectural patterns, implementation steps, and integration processes required to extend Netron's format support capabilities.

For information about the overall model loading system architecture, see [Model Loading System](#3). For details about the build and deployment processes, see [Build and Deployment System](#6).

## Architecture Overview

Netron uses a modular architecture where each supported format is implemented through a dedicated `ModelFactory` class that follows a standardized interface pattern. The system employs a format dispatch mechanism through `ModelFactoryService` to identify and route model files to the appropriate format handler.

### Format Detection and Loading Flow

```mermaid
sequenceDiagram
    participant User
    participant MFS as "ModelFactoryService"
    participant Factory as "FormatModelFactory"
    participant Metadata as "Metadata System"
    participant Model as "Model Instance"
    
    User->>MFS: "Load model file"
    
    loop "For each registered format"
        MFS->>Factory: "match(context)"
        Factory-->>MFS: "Match result/confidence"
    end
    
    MFS->>Factory: "open(context)" 
    Factory->>Metadata: "Load format metadata"
    Metadata-->>Factory: "Operation definitions"
    Factory->>Factory: "Parse model data"
    Factory->>Model: "Create model instance"
    Model-->>Factory: "Model object"
    Factory-->>MFS: "Loaded model"
    MFS-->>User: "Display model"
```

Sources: [source/view.js:2000-2100](), [source/onnx.js:6-46](), [source/tf.js:10-246]()

### ModelFactory Interface Pattern

Every format implementation follows a consistent interface pattern with two primary methods:

```mermaid
classDiagram
    class ModelFactory {
        +match(context) Promise~Object~
        +open(context) Promise~Model~
        +filter(context, match) Boolean
    }
    
    class ONNXModelFactory {
        +match(context) Promise~Object~
        +open(context) Promise~ONNXModel~
        +filter(context, match) Boolean
    }
    
    class TensorFlowModelFactory {
        +match(context) Promise~Object~
        +open(context) Promise~TFModel~
        +filter(context, match) Boolean
    }
    
    class KerasModelFactory {
        +match(context) Promise~Object~
        +open(context) Promise~KerasModel~
        +filter(context, match) Boolean
    }
    
    ModelFactory <|-- ONNXModelFactory
    ModelFactory <|-- TensorFlowModelFactory  
    ModelFactory <|-- KerasModelFactory
```

Sources: [source/onnx.js:6-46](), [source/tf.js:10-246](), [source/keras.js:8-78]()

## Implementation Steps

### Step 1: Create Format Module Structure

Create a new JavaScript file in the `source/` directory following the naming convention `{format}.js`. The basic structure should include:

```mermaid
graph TD
    FormatJS["format.js"] --> ModelFactory["format.ModelFactory"]
    ModelFactory --> MatchMethod["match(context)"]
    ModelFactory --> OpenMethod["open(context)"]
    ModelFactory --> FilterMethod["filter(context, match)"]
    
    FormatJS --> ModelClass["format.Model"]
    FormatJS --> GraphClass["format.Graph"] 
    FormatJS --> NodeClass["format.Node"]
    FormatJS --> TensorClass["format.Tensor"]
    
    ModelClass --> ModulesProperty["modules[]"]
    GraphClass --> NodesProperty["nodes[]"]
    GraphClass --> InputsProperty["inputs[]"]
    GraphClass --> OutputsProperty["outputs[]"]
```

Sources: [source/onnx.js:1-10](), [source/tf.js:1-10](), [source/keras.js:1-10]()

### Step 2: Implement Format Detection

The `match()` method is responsible for identifying whether a given file belongs to your format. Implement file signature detection, extension checking, and content validation:

#### Common Detection Patterns

| Detection Method | Example Usage | Implementation Location |
|------------------|---------------|------------------------|
| File Extension | `.onnx`, `.pb`, `.h5` | [source/onnx.js:10-14]() |
| Binary Signature | Magic bytes at file start | [source/tf.js:198-206]() |
| Content Tags | Protobuf/XML tag analysis | [source/openvino.js:91-95]() |
| JSON Structure | Specific JSON schema patterns | [source/keras.js:23-34]() |

```mermaid
flowchart TD
    FileInput["File Input"] --> ExtCheck["Check File Extension"]
    ExtCheck -->|"Known extension"| SigCheck["Check Binary Signature"]
    ExtCheck -->|"Generic extension"| ContentCheck["Analyze File Content"]
    
    SigCheck -->|"Valid signature"| FormatMatch["Return Format Match"]
    SigCheck -->|"Invalid signature"| Reject["Return null"]
    
    ContentCheck --> TagAnalysis["Parse Tags/Structure"]
    TagAnalysis -->|"Valid format"| FormatMatch
    TagAnalysis -->|"Invalid format"| Reject
    
    FormatMatch --> SetContext["context.set(format_name)"]
```

Sources: [source/onnx.js:8-34](), [source/tf.js:12-234](), [source/coreml.js:8-75]()

### Step 3: Implement Model Loading

The `open()` method handles the actual parsing and loading of the model data. This typically involves:

#### Loading Architecture

```mermaid
graph TB
    OpenMethod["open(context)"] --> LoadProto["Load Protocol Definitions"]
    LoadProto --> LoadMetadata["Load Format Metadata"] 
    LoadMetadata --> ParseModel["Parse Model Structure"]
    
    ParseModel --> CreateGraph["Create Graph Representation"]
    CreateGraph --> ProcessNodes["Process Operation Nodes"]
    ProcessNodes --> ProcessTensors["Process Weight Tensors"]
    ProcessTensors --> CreateModel["Create Model Instance"]
    
    CreateModel --> ReturnModel["Return format.Model"]
```

Sources: [source/onnx.js:36-41](), [source/tf.js:246-279](), [source/paddle.js:59-79]()

### Step 4: Create Schema and Metadata Generation Tools

Create a tool script in the `tools/` directory to handle schema generation and metadata extraction from the upstream framework:

#### Tool Script Structure

```mermaid
graph LR
    ToolScript["tools/format"] --> CleanCmd["clean command"]
    ToolScript --> SyncCmd["sync command"] 
    ToolScript --> InstallCmd["install command"]
    ToolScript --> SchemaCmd["schema command"]
    ToolScript --> MetadataCmd["metadata command"]
    
    SyncCmd --> CloneRepo["Clone upstream repository"]
    InstallCmd --> SetupEnv["Setup Python environment"]
    SchemaCmd --> GenProtoSchema["Generate protocol schemas"]
    MetadataCmd --> ExtractOpMetadata["Extract operation metadata"]
```

Sources: [tools/onnx:1-136](), [tools/tf:1-98](), [tools/pytorch:1-86]()

#### Common Tool Commands

| Command | Purpose | Example Implementation |
|---------|---------|----------------------|
| `clean` | Remove generated files | [tools/onnx:21-26]() |
| `sync` | Update upstream sources | [tools/onnx:28-38]() | 
| `install` | Setup dependencies | [tools/onnx:40-98]() |
| `schema` | Generate schemas | [tools/onnx:100-112]() |
| `metadata` | Extract metadata | [tools/onnx:114-124]() |

### Step 5: Define Core Data Structures

Implement the core classes that represent your format's model structure:

```mermaid
classDiagram
    class FormatModel {
        +String format
        +String producer  
        +String version
        +Array modules
        +Array metadata
    }
    
    class FormatGraph {
        +String name
        +Array nodes
        +Array inputs
        +Array outputs
    }
    
    class FormatNode {
        +Object type
        +String name
        +Array inputs
        +Array outputs
        +Array attributes
    }
    
    class FormatTensor {
        +Object type
        +String name
        +String category
        +Object values
    }
    
    FormatModel --> FormatGraph
    FormatGraph --> FormatNode
    FormatGraph --> FormatTensor
```

Sources: [source/onnx.js:48-166](), [source/tf.js:1000-1100](), [source/keras.js:514-523]()

## Metadata Integration

### Operation Metadata Structure

Create metadata JSON files that define operation schemas, attributes, and documentation:

```mermaid
graph TD
    MetadataJSON["format-metadata.json"] --> OperatorDefs["Operator Definitions"]
    OperatorDefs --> OpName["Operation Name"]
    OperatorDefs --> OpInputs["Input Specifications"]
    OperatorDefs --> OpOutputs["Output Specifications"] 
    OperatorDefs --> OpAttributes["Attribute Definitions"]
    
    OpAttributes --> AttrName["Attribute Name"]
    OpAttributes --> AttrType["Attribute Type"]
    OpAttributes --> AttrDefault["Default Value"]
    OpAttributes --> AttrVisible["Visibility Flag"]
```

Sources: [source/onnx-metadata.json:1-10](), [source/tf-metadata.json:1-10](), [source/keras-metadata.json:1-10]()

## Testing and Validation

### Test Model Integration

Add test models to validate your format implementation:

```mermaid
flowchart TD
    TestModels["test/models/"] --> FormatDir["format/"]
    FormatDir --> BasicModel["basic_model.format"]
    FormatDir --> ComplexModel["complex_model.format"]
    FormatDir --> EdgeCases["edge_case_models.format"]
    
    TestFramework["test/test.js"] --> LoadTests["Model Loading Tests"]
    LoadTests --> ParseValidation["Parse Validation"]
    LoadTests --> StructureValidation["Structure Validation"]
    LoadTests --> MetadataValidation["Metadata Validation"]
```

Sources: [test/models/:1-50](), [test/test.js:100-200]()

## Build System Integration

### Package.js Integration

Add your format to the build orchestration system:

#### Build Target Integration

```mermaid
graph LR
    PackageJS["package.js"] --> SchemaBuild["Schema Build Targets"]
    PackageJS --> MetadataBuild["Metadata Build Targets"] 
    PackageJS --> TestBuild["Test Build Targets"]
    
    SchemaBuild --> FormatSchema["format-schema.js"]
    MetadataBuild --> FormatMetadata["format-metadata.json"]
    TestBuild --> FormatTests["format test validation"]
    
    FormatSchema --> SourceOutput["source/ output"]
    FormatMetadata --> SourceOutput
```

Sources: [package.js:100-200](), [tools/package.js:1-50]()

### CI/CD Pipeline Updates

Update GitHub Actions workflows to include your format in automated testing:

| Workflow Stage | Integration Point | Configuration Location |
|----------------|-------------------|----------------------|
| Schema Generation | Add format tool commands | [.github/workflows/:10-20]() |
| Metadata Extraction | Include format metadata | [.github/workflows/:30-40]() |
| Model Testing | Add format test models | [.github/workflows/:50-60]() |

## Advanced Implementation Patterns

### Multi-File Format Support

For formats that consist of multiple files (model + weights), implement file association logic:

```mermaid
sequenceDiagram
    participant Factory as "FormatModelFactory"
    participant Context as "Context"
    participant Files as "Associated Files"
    
    Factory->>Context: "match(main_file)"
    Context-->>Factory: "Format identified"
    
    Factory->>Context: "open(main_file)"  
    Factory->>Files: "fetch(weights_file)"
    Files-->>Factory: "Weight data"
    Factory->>Factory: "Combine model + weights"
    Factory-->>Context: "Complete model"
```

Sources: [source/tf.js:280-306](), [source/keras.js:194-218](), [source/paddle.js:185-276]()

### Protocol Buffer Integration

For formats using Protocol Buffers, integrate with the schema generation system:

```mermaid
graph TD
    ProtoFiles["upstream.proto"] --> ProtocTool["tools/protoc.js"]
    ProtocTool --> GeneratedSchema["format-proto.js"]
    GeneratedSchema --> FormatJS["format.js imports"]
    FormatJS --> ProtoUsage["Use proto definitions"]
```

Sources: [tools/onnx:100-112](), [tools/tf:44-65](), [source/onnx.js:2]()

This comprehensive guide provides the foundation for implementing new format support in Netron. Follow these patterns and integrate with the existing build system to ensure your format implementation is robust, maintainable, and consistent with the overall architecture.

Sources: [source/onnx.js:1-1500](), [source/tf.js:1-800](), [source/keras.js:1-600](), [tools/onnx:1-136](), [tools/tf:1-98](), [package.js:1-100]()