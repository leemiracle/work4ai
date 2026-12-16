<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/fastText · page 6 Language Interfaces · fetched 2026-11-19 -->

# Language Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [Makefile](Makefile)
- [python/fasttext_module/fasttext/FastText.py](python/fasttext_module/fasttext/FastText.py)
- [python/fasttext_module/fasttext/pybind/fasttext_pybind.cc](python/fasttext_module/fasttext/pybind/fasttext_pybind.cc)
- [src/autotune.cc](src/autotune.cc)
- [src/autotune.h](src/autotune.h)
- [src/densematrix.cc](src/densematrix.cc)

</details>



This page documents the different programming interfaces available for interacting with the fastText library. FastText provides multiple ways to access its functionality, allowing integration into various applications and workflows. For information about the core functionality that these interfaces expose, see [Core Components](#2).

## Overview of Interfaces

FastText provides three primary interfaces for users to access its functionality:

1. **Command Line Interface (CLI)** - For direct usage from terminal
2. **Python Interface** - For integration with Python applications
3. **WebAssembly Interface** - For browser-based applications

The interfaces share the same underlying C++ implementation but provide different access patterns optimized for their respective environments.

```mermaid
graph TD
    subgraph "User Access Methods"
        CLI["Command Line Interface"]
        PY["Python API"]
        WASM["WebAssembly/JavaScript"]
    end
    
    subgraph "Core Implementation"
        CORE["FastText C++ Core"]
        MODEL["Model Implementation"]
        DICT["Dictionary"]
        MATRIX["Matrix Operations"]
    end
    
    CLI --> CORE
    PY --> CORE
    WASM --> CORE
    
    CORE --> MODEL
    CORE --> DICT
    CORE --> MATRIX
```

Sources: [python/fasttext_module/fasttext/FastText.py:79-393](), [Makefile:23-27]()

## Command Line Interface

While the command line interface is covered in detail in [Command Line Interface](#2.4), it's worth noting that it provides the foundation for the other interfaces. The CLI exposes the core functionality through commands such as:

- `train` - For supervised and unsupervised model training
- `test` - For evaluating model performance
- `predict` - For classifying new text
- `print-vectors` - For retrieving word vectors
- `quantize` - For model compression

All other interfaces provide similar functionality but with programming language-specific idioms.

## Python Interface

The Python interface allows direct integration of fastText into Python applications and workflows. It's implemented using pybind11 to create a bridge between Python and the C++ implementation.

### Installation

The Python interface can be installed via pip:

```
pip install fasttext
```

### Architecture

The Python interface consists of two main components:

1. The Pybind11 binding layer (`fasttext_pybind`) that provides low-level access to C++ functionality
2. The Python wrapper (`FastText.py`) that provides a more Pythonic API

```mermaid
graph TD
    subgraph "Python Application"
        PYAPP["User Code"]
    end
    
    subgraph "Python Interface"
        PY["fasttext Module"]
        FTCLS["_FastText Class"]
        PYBIND["fasttext_pybind"]
    end
    
    subgraph "C++ Implementation"
        CPP["FastText C++"]
        MODEL["Model"]
        DICT["Dictionary"]
    end
    
    PYAPP --> PY
    PY --> FTCLS
    FTCLS --> PYBIND
    PYBIND --> CPP
    CPP --> MODEL
    CPP --> DICT
```

Sources: [python/fasttext_module/fasttext/FastText.py:12-13](), [python/fasttext_module/fasttext/FastText.py:79-89](), [python/fasttext_module/fasttext/pybind/fasttext_pybind.cc:88-528]()

### Key Classes and Methods

The Python interface exposes the following key components:

#### Main Functions

- `train_supervised()` - Train a supervised text classification model
- `train_unsupervised()` - Train word embeddings using CBOW or skipgram models
- `load_model()` - Load a pre-trained model
- `tokenize()` - Split text into tokens using fastText's tokenization

#### _FastText Class

The `_FastText` class (returned by the training and loading functions) provides methods for:

- Model inspection (`get_words()`, `get_labels()`, `get_dimension()`)
- Prediction (`predict()`)
- Vector operations (`get_word_vector()`, `get_sentence_vector()`)
- Model persistence (`save_model()`)
- Evaluation (`test()`)
- Model compression (`quantize()`)

```mermaid
classDiagram
    class FastTextModule {
        +load_model()
        +train_supervised()
        +train_unsupervised()
        +tokenize()
    }
    
    class _FastText {
        -f: fasttext_pybind.fasttext
        +predict()
        +get_word_vector()
        +get_sentence_vector()
        +get_nearest_neighbors()
        +save_model()
        +test()
        +quantize()
    }
    
    FastTextModule --> _FastText : creates
```

Sources: [python/fasttext_module/fasttext/FastText.py:79-393](), [python/fasttext_module/fasttext/FastText.py:443-446](), [python/fasttext_module/fasttext/FastText.py:505-518](), [python/fasttext_module/fasttext/FastText.py:564-607]()

### Example Usage

```python
# Train a supervised classifier
model = fasttext.train_supervised('training_data.txt')

# Predict labels for new text
labels, probabilities = model.predict('example text')

# Get word vectors
word_vector = model.get_word_vector('example')

# Save the model
model.save_model('model.bin')
```

## WebAssembly Interface

The WebAssembly interface enables the use of fastText in web browsers and other JavaScript environments. It compiles the C++ code to WebAssembly, allowing near-native performance in web applications.

### Compilation Process

FastText includes WebAssembly compilation targets in its Makefile, using Emscripten (em++) to generate the WebAssembly module:

```mermaid
graph LR
    CPP["C++ Source Files"] --> EMCC["Emscripten Compiler"]
    EMCC --> WASM["fasttext_wasm.wasm"]
    EMCC --> JS["fasttext_wasm.js"]
    JS --> MODULE["ES6 Module"]
    
    subgraph "Web Application"
        MODULE --> IMPORT["import FastTextModule"]
        IMPORT --> LOAD["Load model"]
        LOAD --> USE["Use FastText"]
    end
```

Sources: [Makefile:23-27](), [Makefile:74-123]()

### Features and Usage

The WebAssembly interface exposes similar functionality to the other interfaces but with JavaScript-specific API patterns:

- Loading models in the browser
- Text prediction and classification
- Word vector operations
- File system simulation for model loading

The WebAssembly interface supports both synchronous and asynchronous operations and includes special handling for UTF-8 encoding.

### WebAssembly-Specific Considerations

- **Memory Management**: The WebAssembly interface uses a simulated filesystem to load models
- **Performance**: While fast, there's some overhead compared to native implementations
- **Size Constraints**: Quantization is particularly important for web applications to reduce model size

## Interface Implementation Architecture

Under the hood, all interfaces share the same core C++ implementation, with interface-specific binding layers:

```mermaid
graph TD
    subgraph "Interfaces"
        CLI["Command Line Interface"]
        PYMAIN["Python Module"]
        WASM["WebAssembly Module"]
    end
    
    subgraph "Binding Layers"
        MAIN["main.cc"]
        PYBIND["fasttext_pybind.cc"]
        WASMWRAP["fasttext_wasm.cc"]
    end
    
    subgraph "Core Implementation"
        FASTTEXT["FastText Class"]
        MODEL["Model"]
        DICT["Dictionary"]
        MATRIX["Matrix Operations"]
        AUTOTUNE["Autotune"]
    end
    
    CLI --> MAIN
    PYMAIN --> PYBIND
    WASM --> WASMWRAP
    
    MAIN --> FASTTEXT
    PYBIND --> FASTTEXT
    WASMWRAP --> FASTTEXT
    
    FASTTEXT --> MODEL
    FASTTEXT --> DICT
    FASTTEXT --> MATRIX
    FASTTEXT --> AUTOTUNE
```

Sources: [python/fasttext_module/fasttext/pybind/fasttext_pybind.cc:88-528](), [Makefile:65-123](), [src/autotune.h:42-87]()

### Common API Patterns

All interfaces follow similar API patterns:

1. **Initialization** - Creating or loading a model
2. **Training** - Training a new model with specific parameters
3. **Prediction** - Using the model for classification or vector retrieval
4. **Persistence** - Saving and loading models
5. **Evaluation** - Testing model performance

### API Method Mapping

The following table shows how key operations map across interfaces:

| Operation | CLI Command | Python Method | WebAssembly Method |
|-----------|-------------|---------------|-------------------|
| Train supervised | `train` | `train_supervised()` | `train()` |
| Train word vectors | `train` | `train_unsupervised()` | `train()` |
| Predict | `predict` | `predict()` | `predict()` |
| Get word vector | `print-vectors` | `get_word_vector()` | `getWordVector()` |
| Save model | N/A (output param) | `save_model()` | `saveModel()` |
| Load model | N/A (input param) | `load_model()` | `loadModel()` |
| Quantize | `quantize` | `quantize()` | `quantize()` |

## Performance Considerations

The different interfaces have varying performance characteristics:

- **CLI**: Fastest execution with lowest overhead
- **Python**: Small overhead due to binding layer, but convenient for data science workflows
- **WebAssembly**: Some performance penalty due to browser environment, but enables client-side execution

Model quantization is available in all interfaces and is particularly important for the WebAssembly interface to reduce download size and memory usage in browser environments.

Sources: [src/autotune.cc:298-375](), [python/fasttext_module/fasttext/FastText.py:333-365]()

## Interface Evolution

The interfaces have evolved over time, with some legacy functions being deprecated in favor of new patterns:

- In Python, the legacy functions `cbow()`, `skipgram()`, and `supervised()` have been replaced with `train_unsupervised()` and `train_supervised()`
- The WebAssembly interface has evolved to support modern ES6 module patterns

Sources: [python/fasttext_module/fasttext/FastText.py:609-624]()

---

