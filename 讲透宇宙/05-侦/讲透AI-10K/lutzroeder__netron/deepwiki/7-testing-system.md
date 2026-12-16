<!-- source: DeepWiki mcp.deepwiki.com · repo lutzroeder/netron · page 7 Testing System · fetched 2026-11-19 -->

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

