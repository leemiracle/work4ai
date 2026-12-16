<!-- source: DeepWiki mcp.deepwiki.com · repo lelinhtinh/de4js · page 4 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [_layouts/default.html](_layouts/default.html)
- [lib/arraydecode.js](lib/arraydecode.js)
- [lib/cleansource.js](lib/cleansource.js)
- [lib/obfuscatorio.js](lib/obfuscatorio.js)
- [lib/utils.js](lib/utils.js)
- [main.js](main.js)
- [worker/decode.js](worker/decode.js)

</details>



This document provides a comprehensive overview of the de4js system architecture, detailing how the core components interact to provide JavaScript deobfuscation functionality. It covers the overall system design, key architectural patterns, and data flow through the application.

For specific implementation details of the web interface, see [Web Interface](#4.1). For detailed documentation of deobfuscation algorithms, see [Deobfuscation Engine](#4.2). For Progressive Web App features including service workers, see [Progressive Web App Features](#4.3).

## System Overview

The de4js architecture follows a layered design with clear separation between the user interface, application logic, and processing engines. The system is built as a client-side web application with background processing capabilities.

### System Layers

```mermaid
graph TB
    subgraph "Presentation Layer"
        HTML["default.html<br/>Main UI Template"]
        CSS["style.scss<br/>Styling System"]
        UI_Controls["UI Controls<br/>Tabs, Forms, Buttons"]
    end
    
    subgraph "Application Layer"
        MainJS["main.js<br/>Application Controller"]
        EventHandlers["Event Handlers<br/>Input Processing"]
        StateManager["State Management<br/>Options & Configuration"]
    end
    
    subgraph "Processing Layer"
        DecodeWorker["worker/decode.js<br/>Deobfuscation Worker"]
        FormatWorker["worker/format.js<br/>Formatting Worker"]
        AlgorithmRouter["Algorithm Router<br/>Method Selection"]
    end
    
    subgraph "Core Engine Layer"
        Utils["lib/utils.js<br/>Utility Functions"]
        ObfuscatorIO["lib/obfuscatorio.js<br/>Obfuscator.io Decoder"]
        ArrayDecode["lib/arraydecode.js<br/>Array Decoder"]
        CleanSource["lib/cleansource.js<br/>Code Cleaner"]
        ThirdParty["Third-party Decoders<br/>AAencode, JSFuck, etc."]
    end
    
    HTML --> MainJS
    CSS --> HTML
    UI_Controls --> MainJS
    MainJS --> EventHandlers
    MainJS --> StateManager
    MainJS --> DecodeWorker
    MainJS --> FormatWorker
    DecodeWorker --> AlgorithmRouter
    FormatWorker --> Utils
    AlgorithmRouter --> Utils
    AlgorithmRouter --> ObfuscatorIO
    AlgorithmRouter --> ArrayDecode
    AlgorithmRouter --> CleanSource
    AlgorithmRouter --> ThirdParty
```

**Sources:** [_layouts/default.html:1-185](), [main.js:1-473](), [worker/decode.js:1-93](), [lib/utils.js:1-61]()

### Core Application Controller

The `main.js` file serves as the central application controller, orchestrating all user interactions and system operations. Key controller functions include:

| Function | Purpose | Location |
|----------|---------|----------|
| `decode()` | Main deobfuscation orchestrator | [main.js:241-277]() |
| `format()` | Code formatting coordinator | [main.js:178-202]() |
| `detect()` | Automatic obfuscation detection | [main.js:203-240]() |
| `uploadFile()` | File input handler | [main.js:286-313]() |
| `startEffect()` / `stopEffect()` | UI state management | [main.js:109-129]() |

**Sources:** [main.js:14-473]()

## Data Flow Architecture

The system processes input through a well-defined pipeline that supports multiple input sources and produces formatted, highlighted output.

### Input to Output Flow

```mermaid
graph LR
    subgraph "Input Sources"
        TextInput["input.oninput<br/>Direct Text Entry"]
        FileUpload["file.onchange<br/>Local File Upload"]
        URLFetch["formRemove.onsubmit<br/>Remote URL Fetch"]
        DragDrop["document.ondrop<br/>Drag & Drop"]
    end
    
    subgraph "Processing Pipeline"
        MainController["main.js decode()<br/>Central Orchestrator"]
        AutoDetect["detect() function<br/>Pattern Recognition"]
        WorkerDispatch["Worker Dispatch<br/>Background Processing"]
    end
    
    subgraph "Worker Processing"
        DecodeWorker["worker/decode.js<br/>Algorithm Execution"]
        AlgorithmSelection["methods[packer]()<br/>Algorithm Router"]
        CoreAlgorithms["Core Deobfuscation<br/>ObfuscatorIO, ArrayDecode, etc."]
    end
    
    subgraph "Output Generation"
        FormatWorker["worker/format.js<br/>Code Formatting"]
        Highlighting["highlight.js<br/>Syntax Highlighting"]
        UIUpdate["DOM Updates<br/>view.innerHTML"]
    end
    
    TextInput --> MainController
    FileUpload --> MainController
    URLFetch --> MainController
    DragDrop --> MainController
    
    MainController --> AutoDetect
    MainController --> WorkerDispatch
    AutoDetect --> WorkerDispatch
    
    WorkerDispatch --> DecodeWorker
    DecodeWorker --> AlgorithmSelection
    AlgorithmSelection --> CoreAlgorithms
    
    CoreAlgorithms --> FormatWorker
    FormatWorker --> Highlighting
    Highlighting --> UIUpdate
```

**Sources:** [main.js:315-473](), [worker/decode.js:15-93](), [main.js:178-202]()

### Configuration and Options Flow

The system uses a configuration-driven approach for managing deobfuscation options and method selection:

```mermaid
graph TB
    subgraph "Configuration Sources"
        MethodsYML["_data/methods.yml<br/>Available Methods"]
        OptionsYML["_data/options.yml<br/>Processing Options"]
        FormInputs["HTML Form Inputs<br/>User Selections"]
    end
    
    subgraph "Configuration Processing"
        TemplateEngine["Jekyll Template Engine<br/>Static Generation"]
        OptionsArray["options Array<br/>Runtime Configuration"]
        MethodSelection["form.encode.value<br/>Method Selection"]
    end
    
    subgraph "Algorithm Application"
        WorkerMessage["postMessage()<br/>Worker Communication"]
        AlgorithmExecution["Algorithm Execution<br/>With Options"]
        ResultProcessing["Result Processing<br/>Applied Options"]
    end
    
    MethodsYML --> TemplateEngine
    OptionsYML --> TemplateEngine
    TemplateEngine --> FormInputs
    FormInputs --> OptionsArray
    FormInputs --> MethodSelection
    
    OptionsArray --> WorkerMessage
    MethodSelection --> WorkerMessage
    WorkerMessage --> AlgorithmExecution
    AlgorithmExecution --> ResultProcessing
```

**Sources:** [_layouts/default.html:87-103](), [main.js:116-119](), [worker/decode.js:20-22]()

## Core Component Interactions

### Web Worker Communication Pattern

The application uses Web Workers to prevent UI blocking during intensive deobfuscation operations:

```mermaid
graph LR
    subgraph "Main Thread"
        MainJS["main.js<br/>UI Controller"]
        UIState["UI State Management<br/>startEffect/stopEffect"]
        EventLoop["Event Loop<br/>User Interactions"]
    end
    
    subgraph "Decode Worker Thread"
        DecodeWorker["worker/decode.js<br/>Background Processing"]
        ImportScripts["importScripts()<br/>Dynamic Loading"]
        AlgorithmExec["Algorithm Execution<br/>CPU Intensive"]
    end
    
    subgraph "Format Worker Thread"
        FormatWorker["worker/format.js<br/>Background Formatting"]
        JSBeautify["js-beautify<br/>Code Formatting"]
        HighlightJS["highlight.js<br/>Syntax Highlighting"]
    end
    
    MainJS -->|"postMessage(source, packer, options)"| DecodeWorker
    DecodeWorker -->|"importScripts(libs)"| ImportScripts
    ImportScripts --> AlgorithmExec
    AlgorithmExec -->|"postMessage(result)"| MainJS
    
    MainJS -->|"postMessage(source, options)"| FormatWorker
    FormatWorker --> JSBeautify
    JSBeautify --> HighlightJS
    HighlightJS -->|"postMessage(formatted)"| MainJS
    
    MainJS --> UIState
    UIState --> EventLoop
```

**Sources:** [main.js:254-276](), [main.js:181-201](), [worker/decode.js:15-93]()

### Deobfuscation Algorithm Integration

The system integrates multiple deobfuscation algorithms through a unified interface:

```mermaid
graph TB
    subgraph "Algorithm Dispatcher"
        MethodsMap["methods Object<br/>Algorithm Registry"]
        DynamicImport["importScripts()<br/>On-demand Loading"]
        ErrorHandling["try/catch<br/>Error Management"]
    end
    
    subgraph "Core Algorithms"
        ObfuscatorIO["ObfuscatorIO()<br/>obfuscatorio.js"]
        ArrayDecode["ArrayDecode()<br/>arraydecode.js"]
        CleanSource["CleanSource()<br/>cleansource.js"]
        EvalDecode["EvalDecode()<br/>evaldecode.js"]
    end
    
    subgraph "Third-party Algorithms"
        AADecode["AADecode.decode()<br/>aadecode.js"]
        JJDecode["JJdecode.decode()<br/>jjdecode.js"]
        JSFuckDecode["JSFuckDecode()<br/>jsfuckdecode.js"]
        P_A_C_K_E_R["P_A_C_K_E_R.unpack()<br/>p_a_c_k_e_r_unpacker.js"]
    end
    
    subgraph "Utility Layer"
        Utils["utils Object<br/>Common Functions"]
        StringWrap["strWrap()<br/>Quote Selection"]
        EscapeRegExp["escapeRegExp()<br/>String Escaping"]
        CalcHex["calcHex()<br/>Hex Calculation"]
    end
    
    MethodsMap --> DynamicImport
    DynamicImport --> ObfuscatorIO
    DynamicImport --> ArrayDecode
    DynamicImport --> CleanSource
    DynamicImport --> EvalDecode
    DynamicImport --> AADecode
    DynamicImport --> JJDecode
    DynamicImport --> JSFuckDecode
    DynamicImport --> P_A_C_K_E_R
    
    ObfuscatorIO --> Utils
    ArrayDecode --> Utils
    CleanSource --> Utils
    Utils --> StringWrap
    Utils --> EscapeRegExp
    Utils --> CalcHex
    
    ErrorHandling --> MethodsMap
```

**Sources:** [worker/decode.js:23-84](), [lib/utils.js:3-60](), [lib/obfuscatorio.js:1-189](), [lib/arraydecode.js:1-30](), [lib/cleansource.js:1-23]()

## Key Architectural Patterns

### Event-Driven Architecture

The application uses an event-driven pattern for handling user interactions and system state changes:

| Event Type | Handler Location | Purpose |
|------------|------------------|---------|
| `input.oninput` | [main.js:315-318]() | Text input processing |
| `form.addEventListener('change')` | [main.js:320-321]() | Method selection |
| `file.onchange` | [main.js:384-386]() | File upload handling |
| `document.ondrop` | [main.js:396-403]() | Drag and drop processing |
| `worker.addEventListener('message')` | [main.js:183-193](), [main.js:256-267]() | Worker communication |

### Modular Algorithm Architecture

Each deobfuscation algorithm follows a consistent interface pattern:

```mermaid
graph LR
    subgraph "Algorithm Interface"
        FunctionSignature["Function(source, options)<br/>Standard Signature"]
        DetectionPattern["Detection Logic<br/>Pattern Matching"]
        ProcessingLogic["Core Processing<br/>Algorithm Implementation"]
        UtilityIntegration["Utils Integration<br/>Common Operations"]
    end
    
    subgraph "Algorithm Examples"
        ObfuscatorIOImpl["ObfuscatorIO(source, options)<br/>Function Definition"]
        ArrayDecodeImpl["ArrayDecode(source, options)<br/>Function Definition"]
        CleanSourceImpl["CleanSource(source, options)<br/>Function Definition"]
    end
    
    FunctionSignature --> ObfuscatorIOImpl
    FunctionSignature --> ArrayDecodeImpl
    FunctionSignature --> CleanSourceImpl
    
    DetectionPattern --> ProcessingLogic
    ProcessingLogic --> UtilityIntegration
```

**Sources:** [lib/obfuscatorio.js:3-28](), [lib/arraydecode.js:3-7](), [lib/cleansource.js:3-4]()

### Progressive Enhancement Pattern

The system is designed with progressive enhancement, where core functionality works in all environments with additional features available in supporting environments:

- **Base Functionality**: Direct text input and basic deobfuscation
- **Enhanced Features**: File upload, drag-and-drop, remote URL fetching
- **Offline Capabilities**: Service worker integration (covered in [Progressive Web App Features](#4.3))
- **Advanced Integration**: Browser extension support for jsnice.org

**Sources:** [main.js:62-72](), [_layouts/default.html:155-182]()

---

