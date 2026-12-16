<!-- source: DeepWiki mcp.deepwiki.com · repo lutzroeder/netron · page 1 Overview · fetched 2026-11-19 -->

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

