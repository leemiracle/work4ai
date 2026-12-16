<!-- source: DeepWiki mcp.deepwiki.com · repo trailofbits/fickling · page 4 Specialized Features · fetched 2026-11-16 -->

# Specialized Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/README.md](example/README.md)
- [example/identify_pytorch_file.py](example/identify_pytorch_file.py)
- [test/test_polyglot.py](test/test_polyglot.py)
- [test/test_pytorch.py](test/test_pytorch.py)

</details>



This document covers fickling's advanced capabilities for handling specific file formats and use cases beyond basic pickle analysis. These specialized features enable deep analysis of machine learning models, multi-format file detection, and sophisticated code injection techniques.

For general pickle analysis and security scanning, see [Security Analysis System](#2.2). For basic Python API usage, see [Python API](#3.1). For command-line usage of these features, see [Command Line Interface](#3.2).

## PyTorch Model Integration

Fickling provides specialized support for PyTorch models through the `PyTorchModelWrapper` class, which handles the complex ZIP-based file structure used by modern PyTorch serialization formats.

### PyTorch Format Detection

The polyglot module can identify multiple PyTorch file format versions within a single file:

```mermaid
graph TD
    subgraph "PyTorch Format Detection Pipeline"
        INPUT["File Input"]
        IDENTIFY["polyglot.identify_pytorch_file_format()"]
        PROPERTIES["polyglot.find_file_properties()"]
        
        subgraph "Detected Formats"
            V13["PyTorch v1.3<br/>(ZIP-based)"]
            V0110["PyTorch v0.1.10<br/>(Legacy Pickle)"]
            V011["PyTorch v0.1.1<br/>(TAR-based)"]
            TS14["TorchScript v1.4"]
            TS13["TorchScript v1.3"]
        end
        
        subgraph "File Properties"
            IS_TORCH_ZIP["is_torch_zip"]
            HAS_DATA_PKL["has_data_pkl"]
            HAS_CONSTANTS_PKL["has_constants_pkl"]
            HAS_VERSION["has_version"]
            IS_TAR["is_tar"]
        end
    end
    
    INPUT --> IDENTIFY
    INPUT --> PROPERTIES
    IDENTIFY --> V13
    IDENTIFY --> V0110
    IDENTIFY --> V011
    IDENTIFY --> TS14
    IDENTIFY --> TS13
    PROPERTIES --> IS_TORCH_ZIP
    PROPERTIES --> HAS_DATA_PKL
    PROPERTIES --> HAS_CONSTANTS_PKL
    PROPERTIES --> HAS_VERSION
    PROPERTIES --> IS_TAR
```

Sources: [test/test_polyglot.py:119-134](), [example/identify_pytorch_file.py:10-14]()

### PyTorchModelWrapper Architecture

The `PyTorchModelWrapper` class provides a high-level interface for analyzing and manipulating PyTorch models:

```mermaid
graph TB
    subgraph "PyTorchModelWrapper Class"
        WRAPPER["PyTorchModelWrapper"]
        PICKLED_PROP[".pickled property<br/>Returns Pickled object"]
        INJECT_METHOD[".inject_payload()<br/>injection parameter"]
        
        subgraph "Injection Types"
            INSERTION["insertion<br/>Add code to existing pickle"]
            COMBINATION["combination<br/>Combine with new pickle"]
        end
        
        subgraph "Supported Formats"
            PYTORCH_V13["PyTorch v1.3 models"]
            TORCHSCRIPT["TorchScript models"]
        end
    end
    
    subgraph "Integration with Core"
        FICKLE_PICKLED["Pickled class<br/>from fickling.fickle"]
        ANALYSIS["Security Analysis<br/>from fickling.analysis"]
    end
    
    WRAPPER --> PICKLED_PROP
    WRAPPER --> INJECT_METHOD
    INJECT_METHOD --> INSERTION
    INJECT_METHOD --> COMBINATION
    WRAPPER --> PYTORCH_V13
    WRAPPER --> TORCHSCRIPT
    PICKLED_PROP --> FICKLE_PICKLED
    FICKLE_PICKLED --> ANALYSIS
```

Sources: [test/test_pytorch.py:26-66](), [fickling/pytorch.py]()

## Multi-Format File Detection

Fickling's polyglot capabilities enable detection of multiple file formats within a single file, particularly useful for analyzing complex archive structures and embedded pickle files.

### File Properties Detection

The polyglot system analyzes file structure through comprehensive property detection:

| Property | Description | File Types |
|----------|-------------|------------|
| `is_torch_zip` | PyTorch ZIP format detection | `.pth`, `.pt` files |
| `is_tar` | TAR archive detection | Legacy PyTorch, archives |
| `is_valid_pickle` | Standard pickle validation | `.pkl`, embedded pickles |
| `is_numpy` | NumPy array format | `.npy` files |
| `is_numpy_pickle` | NumPy with pickle protocol | `.npy` with objects |
| `is_standard_zip` | Standard ZIP format | General archives |
| `has_data_pkl` | Contains data.pkl | PyTorch models |
| `has_constants_pkl` | Contains constants.pkl | TorchScript models |
| `has_version` | Contains version info | Modern PyTorch |

Sources: [test/test_polyglot.py:208-242](), [test/test_polyglot.py:244-296]()

### Recursive Analysis Pipeline

For complex nested structures, fickling provides recursive analysis:

```mermaid
graph TD
    subgraph "Recursive Analysis Workflow"
        INPUT_FILE["Input File"]
        RECURSIVE_PROPS["polyglot.find_file_properties_recursively()"]
        
        subgraph "Archive Types"
            TAR_ARCHIVE["TAR Archive"]
            ZIP_ARCHIVE["ZIP Archive"]
        end
        
        subgraph "Child Analysis"
            CHILD_FILES["Extract Child Files"]
            CHILD_PROPS["Analyze Each Child"]
            NUMPY_CHILD["NumPy Files"]
            PICKLE_CHILD["Pickle Files"]
        end
        
        subgraph "Result Structure"
            PARENT_PROPS["Parent Properties"]
            CHILDREN_DICT["children: {}<br/>Dictionary of child properties"]
        end
    end
    
    INPUT_FILE --> RECURSIVE_PROPS
    RECURSIVE_PROPS --> TAR_ARCHIVE
    RECURSIVE_PROPS --> ZIP_ARCHIVE
    TAR_ARCHIVE --> CHILD_FILES
    ZIP_ARCHIVE --> CHILD_FILES
    CHILD_FILES --> CHILD_PROPS
    CHILD_PROPS --> NUMPY_CHILD
    CHILD_PROPS --> PICKLE_CHILD
    RECURSIVE_PROPS --> PARENT_PROPS
    RECURSIVE_PROPS --> CHILDREN_DICT
```

Sources: [test/test_polyglot.py:140-172](), [test/test_polyglot.py:174-206]()

## Polyglot File Creation

Fickling can create polyglot files that appear as multiple valid formats simultaneously:

```mermaid
graph LR
    subgraph "Polyglot Creation Process"
        INPUT1["PyTorch Model 1<br/>(.pth file)"]
        INPUT2["TorchScript Model<br/>(.pt file)"]
        CREATE_FUNC["polyglot.create_polyglot()"]
        OUTPUT["Polyglot File<br/>Valid as both formats"]
        
        subgraph "Validation"
            IDENTIFY_RESULT["identify_pytorch_file_format()<br/>Returns multiple formats"]
            FORMATS["['PyTorch v1.3', 'TorchScript v1.4']"]
        end
    end
    
    INPUT1 --> CREATE_FUNC
    INPUT2 --> CREATE_FUNC
    CREATE_FUNC --> OUTPUT
    OUTPUT --> IDENTIFY_RESULT
    IDENTIFY_RESULT --> FORMATS
```

Sources: [test/test_polyglot.py:316-324]()

## Code Injection Capabilities

The PyTorchModelWrapper provides sophisticated code injection capabilities for security research and testing:

### Injection Methods

| Injection Type | Method | Description |
|----------------|--------|-------------|
| `insertion` | `.inject_payload(code, filename, injection="insertion")` | Adds code to existing pickle structure |
| `combination` | `.inject_payload(code, filename, injection="combination")` | Combines original with new pickle containing code |

### Injection Workflow

```mermaid
graph TB
    subgraph "Code Injection Pipeline"
        PYTORCH_MODEL["PyTorch Model File"]
        WRAPPER_INIT["PyTorchModelWrapper(filename)"]
        PAYLOAD_CODE["Python Code Payload"]
        
        subgraph "Injection Process"
            INJECT_CALL[".inject_payload(code, output_file, injection_type)"]
            INSERTION_PATH["insertion method<br/>Modify existing structure"]
            COMBINATION_PATH["combination method<br/>Create hybrid structure"]
        end
        
        subgraph "Output"
            MODIFIED_MODEL["Modified PyTorch Model<br/>Contains injected code"]
            EXECUTABLE["Executes payload on load"]
        end
    end
    
    PYTORCH_MODEL --> WRAPPER_INIT
    PAYLOAD_CODE --> INJECT_CALL
    WRAPPER_INIT --> INJECT_CALL
    INJECT_CALL --> INSERTION_PATH
    INJECT_CALL --> COMBINATION_PATH
    INSERTION_PATH --> MODIFIED_MODEL
    COMBINATION_PATH --> MODIFIED_MODEL
    MODIFIED_MODEL --> EXECUTABLE
```

Sources: [test/test_pytorch.py:48-66](), [example/inject_pytorch.py]()

## NumPy Integration

Fickling supports analysis of NumPy files, distinguishing between standard NumPy arrays and NumPy files that contain pickled objects:

### NumPy File Classification

```mermaid
graph TD
    subgraph "NumPy File Analysis"
        NPY_FILE["NumPy .npy File"]
        PROPERTIES["find_file_properties()"]
        
        subgraph "Classification Results"
            NUMPY_SIMPLE["is_numpy: True<br/>is_numpy_pickle: False<br/>Standard NumPy array"]
            NUMPY_PICKLE["is_numpy: True<br/>is_numpy_pickle: True<br/>Contains pickled objects"]
        end
        
        subgraph "Security Implications"
            SAFE["Safe NumPy data<br/>No executable code"]
            UNSAFE["Potential pickle injection<br/>Executable code possible"]
        end
    end
    
    NPY_FILE --> PROPERTIES
    PROPERTIES --> NUMPY_SIMPLE
    PROPERTIES --> NUMPY_PICKLE
    NUMPY_SIMPLE --> SAFE
    NUMPY_PICKLE --> UNSAFE
```

Sources: [test/test_polyglot.py:208-242](), [example/numpy_poc.py]()

## Integration with Core Systems

These specialized features integrate seamlessly with fickling's core security analysis:

- **PyTorchModelWrapper.pickled** returns a `Pickled` object for full analysis capabilities
- **Polyglot detection** feeds into the standard security analysis pipeline  
- **Code injection** results can be analyzed using `fickling.analysis` functions
- **Multi-format files** are recursively analyzed for security threats

Sources: [test/test_pytorch.py:38-46](), [example/README.md:1-10]()

---

