<!-- source: DeepWiki mcp.deepwiki.com · repo lutzroeder/netron · page 8 Development Guide · fetched 2026-11-19 -->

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

