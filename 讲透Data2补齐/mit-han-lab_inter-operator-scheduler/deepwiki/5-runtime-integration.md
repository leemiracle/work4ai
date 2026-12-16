<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/inter-operator-scheduler · page 5 Runtime Integration · fetched 2026-11-22 -->

# Runtime Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/ios/contrib/ctypes_utils.py](python/ios/contrib/ctypes_utils.py)
- [python/ios/contrib/ios_runtime.py](python/ios/contrib/ios_runtime.py)
- [python/ios/contrib/trt_runtime.py](python/ios/contrib/trt_runtime.py)

</details>



This document explains the overall architecture for how the Python frontend of the IOS system communicates with C++ runtime libraries and external frameworks. It covers the high-level integration patterns, library loading mechanisms, and data serialization strategies used to bridge Python and native code execution.

For detailed information about the ctypes-based Python-C++ bridge implementation, see [Python-C++ Bridge](#5.1). For specific external framework integrations like TVM, TASO, and TensorRT, see [External Framework Support](#5.2).

## Runtime Integration Architecture

The IOS system employs a layered architecture where the Python frontend coordinates with multiple C++ runtime backends through a standardized interface. This design allows seamless switching between different execution engines while maintaining a consistent Python API.

### System Integration Overview

```mermaid
graph TB
    subgraph "Python Frontend Layer"
        A[ios.ir.Graph] --> B["Graph.export_config()"]
        C[ios.optimize] --> D["Optimization Results"]
        E["User API Functions"] --> F["graph_latency(), graph_inference()"]
    end
    
    subgraph "Runtime Integration Layer"
        G["contrib/ios_runtime.py"] --> H["load_ios_library()"]
        I["contrib/trt_runtime.py"] --> J["load_trt_library()"]
        K["contrib/ctypes_utils.py"] --> L["c_string(), c_ndarray_list()"]
    end
    
    subgraph "Native Library Discovery"
        M["Library Search Paths"] --> N["libios_runtime.so"]
        M --> O["libtrt_runtime.so"]
        P["Dynamic Loading"] --> Q["ctypes.cdll.LoadLibrary()"]
    end
    
    subgraph "C++ Runtime Backends"
        R["IOS CUDA Runtime"] --> S["Graph Execution"]
        T["TensorRT Runtime"] --> U["Optimized Inference"]
        V["External Frameworks"] --> W["TVM, TASO Integration"]
    end
    
    B --> G
    B --> I
    D --> G
    F --> G
    F --> I
    G --> H
    I --> J
    H --> P
    J --> P
    L --> G
    L --> I
    N --> R
    O --> T
    Q --> R
    Q --> T
    R --> S
    T --> U
```

Sources: [python/ios/contrib/ios_runtime.py:1-25](), [python/ios/contrib/trt_runtime.py:1-25]()

### Runtime Backend Selection

The system supports multiple execution backends through a unified interface pattern. Each runtime module follows the same structure for library loading and function invocation:

```mermaid
graph LR
    subgraph "Runtime Modules"
        A["ios_runtime.py"] --> B["IOS Backend"]
        C["trt_runtime.py"] --> D["TensorRT Backend"]
        E["External Modules"] --> F["TVM/TASO Backends"]
    end
    
    subgraph "Common Interface"
        G["graph_latency()"] --> H["Latency Measurement"]
        I["graph_inference()"] --> J["Inference Execution"]
        K["Library Loading"] --> L["Dynamic Library Discovery"]
    end
    
    subgraph "Native Libraries"
        M["libios_runtime.so"] --> N["CUDA Operations"]
        O["libtrt_runtime.so"] --> P["TensorRT Engine"]
        Q["External Libraries"] --> R["Framework-Specific Code"]
    end
    
    A --> G
    A --> I
    A --> K
    C --> G
    C --> I
    C --> K
    E --> G
    E --> I
    E --> K
    K --> M
    K --> O
    K --> Q
```

Sources: [python/ios/contrib/ios_runtime.py:26-51](), [python/ios/contrib/trt_runtime.py:26-41]()

## C++ Library Interface

The runtime integration relies on a standardized C function interface that each backend library implements. This allows the Python frontend to call the same functions across different execution engines.

### Library Loading Mechanism

Each runtime module implements a robust library discovery system that searches multiple potential paths for the required shared libraries:

| Runtime | Library Name | Search Paths |
|---------|--------------|--------------|
| IOS Backend | `libios_runtime.so` | Current dir, parent dirs, build dirs |
| TensorRT Backend | `libtrt_runtime.so` | Current dir, parent dirs, build dirs |

The loading process follows this pattern in [python/ios/contrib/ios_runtime.py:18-24]():

```mermaid
graph TD
    A["load_ios_library()"] --> B{"Try Library Paths"}
    B -->|"libios_runtime.so"| C["Load from current dir"]
    B -->|"../libios_runtime.so"| D["Load from parent dir"]
    B -->|"../../build/libios_runtime.so"| E["Load from build dir"]
    C -->|"Success"| F["Return Library Handle"]
    D -->|"Success"| F
    E -->|"Success"| F
    C -->|"OSError"| G["Try Next Path"]
    D -->|"OSError"| G
    E -->|"OSError"| G
    G --> H["FileNotFoundError"]
```

Sources: [python/ios/contrib/ios_runtime.py:8-24](), [python/ios/contrib/trt_runtime.py:8-24]()

### Function Call Interface

Both runtime backends implement the same core functions with consistent signatures:

```mermaid
graph TB
    subgraph "Python Function Calls"
        A["graph_latency(graph, batch_size, ...)"] --> B["JSON Config Export"]
        C["graph_inference(graph, batch_size, input)"] --> D["Input/Output Handling"]
    end
    
    subgraph "Data Marshalling"
        B --> E["c_string(json.dumps())"]
        D --> F["c_ndarray_list(), c_string_list()"]
        G["ctypes Conversions"] --> H["c_int(), c_void_p()"]
    end
    
    subgraph "C++ Library Calls"
        E --> I["lib.graph_latency()"]
        F --> J["lib.graph_inference()"]
        H --> I
        H --> J
    end
    
    subgraph "Result Processing"
        I --> K["ctypes.c_float array"]
        J --> L["numpy.ndarray output"]
        K --> M["Python float list"]
        L --> N["Return numpy array"]
    end
```

Sources: [python/ios/contrib/ios_runtime.py:26-51](), [python/ios/contrib/ios_runtime.py:114-135]()

## Data Serialization and Communication

The runtime integration requires converting Python objects to C-compatible data structures. This is handled through a comprehensive serialization system.

### Graph Configuration Export

The IOS IR system exports computation graphs as JSON configurations that can be consumed by C++ backends:

```mermaid
graph LR
    subgraph "Python Objects"
        A["Graph"] --> B["graph.export_config()"]
        C["Block"] --> D["block.export_config()"] 
        E["Node"] --> F["node.export_config()"]
    end
    
    subgraph "JSON Serialization"
        B --> G["Graph JSON Config"]
        D --> H["Block JSON Config"]
        F --> I["Node JSON Config"]
    end
    
    subgraph "C++ Data Structures"
        G --> J["c_string(json.dumps())"]
        H --> J
        I --> J
        J --> K["char* for C++ parsing"]
    end
    
    K --> L["C++ Runtime Processing"]
```

Sources: [python/ios/contrib/ios_runtime.py:38-46](), [python/ios/contrib/trt_runtime.py:33-39]()

### Tensor Data Conversion

Neural network weights and activations are converted using specialized ctypes utilities:

| Python Type | C Type | Converter Function |
|-------------|--------|--------------------|
| `str` | `char*` | `c_string()` |
| `List[str]` | `char**` | `c_string_list()` |
| `List[np.ndarray]` | `void**` | `c_ndarray_list()` |
| `np.ndarray` | `void*` | `c_ndarray()` |
| `int` | `c_int` | `c_int()` |

### Memory Management Pattern

The system uses ctypes to manage memory pointers between Python and C++:

```mermaid
graph TD
    subgraph "Python Memory"
        A["numpy.ndarray"] --> B["input.ctypes.data_as(c_void_p)"]
        C["Conv weights/bias"] --> D["c_ndarray_list([node.weight, node.bias])"]
    end
    
    subgraph "C++ Memory Interface"
        B --> E["Input tensor pointer"]
        D --> F["Weight/bias pointer array"]
        G["Output buffer allocation"] --> H["np.empty()"]
        H --> I["output.ctypes.data_as(c_void_p)"]
    end
    
    subgraph "Runtime Execution"
        E --> J["C++ Function Call"]
        F --> J
        I --> J
        J --> K["Direct memory writes"]
        K --> L["Python numpy array updated"]
    end
```

Sources: [python/ios/contrib/ctypes_utils.py:14-41](), [python/ios/contrib/ios_runtime.py:114-135]()

## Runtime Selection and Loading

The runtime integration supports dynamic selection between different execution backends based on user requirements and system capabilities.

### Global Library State Management

Each runtime module maintains global state for loaded libraries to avoid repeated loading:

```mermaid
stateDiagram-v2
    [*] --> Unloaded
    Unloaded --> LibrarySearch: "First function call"
    LibrarySearch --> Loaded: "Library found"
    LibrarySearch --> Error: "Library not found"
    Loaded --> FunctionCall: "Subsequent calls"
    FunctionCall --> Loaded: "Return to cached state"
    Error --> [*]: "FileNotFoundError raised"
```

The pattern in [python/ios/contrib/ios_runtime.py:27-29]() shows:
- Global `lib` variable initialized to `None`
- Lazy loading on first function call
- Library handle cached for subsequent calls

### Performance Measurement Integration

All runtime backends support consistent performance measurement interfaces:

| Parameter | Purpose | Type |
|-----------|---------|------|
| `batch_size` | Input batch dimension | `int` |
| `warmup` | GPU warmup iterations | `int` |
| `number` | Measurement iterations | `int` |
| `repeat` | Repeat measurements | `int` |
| `profile_stage` | Stage-level profiling | `bool` |

Sources: [python/ios/contrib/ios_runtime.py:26-51](), [python/ios/contrib/ios_runtime.py:53-77](), [python/ios/contrib/trt_runtime.py:26-41]()

---

