<!-- source: DeepWiki mcp.deepwiki.com · repo lutzroeder/netron · page 2 Core Architecture · fetched 2026-11-19 -->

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

