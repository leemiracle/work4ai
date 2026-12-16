<!-- source: DeepWiki mcp.deepwiki.com · repo OpenNMT/CTranslate2 · page 7 Python Interface · fetched 2026-11-17 -->

# Python Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/ctranslate2/generation.h](include/ctranslate2/generation.h)
- [include/ctranslate2/translation.h](include/ctranslate2/translation.h)
- [python/cpp/generator.cc](python/cpp/generator.cc)
- [python/cpp/storage_view.cc](python/cpp/storage_view.cc)
- [python/cpp/translator.cc](python/cpp/translator.cc)
- [python/ctranslate2/__init__.py](python/ctranslate2/__init__.py)
- [python/install_requirements.txt](python/install_requirements.txt)
- [python/tests/test_spec.py](python/tests/test_spec.py)
- [python/tests/test_storage_view.py](python/tests/test_storage_view.py)
- [python/tests/test_translator.py](python/tests/test_translator.py)
- [python/tests/test_utils.py](python/tests/test_utils.py)
- [src/models/language_model.cc](src/models/language_model.cc)

</details>



This page documents the Python bindings for CTranslate2, which provide access to the core C++ functionality through a high-level, Pythonic API. This interface enables direct usage of CTranslate2's optimized model inference in Python applications, with seamless integration into the Python ecosystem.

For information about the internal binding logic, threading, and the `ReplicaPool` helper, see [Python Bindings Architecture](#7.1). For details on defining model specifications in Python for conversion, see [Model Specifications](#7.2).

## Architecture Overview

The Python interface is implemented as a Python extension module (`_ext`) that wraps the C++ library using **pybind11**. This architecture allows Python code to benefit from the performance optimizations in the C++ implementation while maintaining a user-friendly interface.

### System to Code Mapping
The following diagram bridges the high-level Python concepts to the underlying C++ entities defined in the bindings.

```mermaid
graph TD
    subgraph "Python User Space"
        User["Python Script"]
        PyModule["ctranslate2 module"]
    end
    
    subgraph "pybind11 Glue Layer (python/cpp/)"
        Wrapper["ReplicaPoolHelper&lt;T&gt;"]
        TransWrap["TranslatorWrapper"]
        GenWrap["GeneratorWrapper"]
    end
    
    subgraph "C++ Core Space (src/)"
        Pool["ReplicaPool"]
        CppTrans["ctranslate2::Translator"]
        CppGen["ctranslate2::Generator"]
    end

    User --> PyModule
    PyModule --> TransWrap
    PyModule --> GenWrap
    TransWrap --> Wrapper
    GenWrap --> Wrapper
    Wrapper --> Pool
    Pool --> CppTrans
    Pool --> CppGen
```
Sources: [python/ctranslate2/__init__.py:24-45](), [python/cpp/translator.cc:24-27](), [python/cpp/generator.cc:10-12]()

## Core Components

The Python interface exposes several high-level classes for different model types and inference needs. Most of these classes inherit from `ReplicaPoolHelper` to manage concurrent execution across multiple engine replicas.

```mermaid
classDiagram
    class Translator {
        +translate_batch()
        +translate_iterable()
        +score_batch()
        +translate_file()
        +generate_tokens()
    }
    
    class Generator {
        +generate_batch()
        +generate_iterable()
        +score_batch()
        +forward_batch()
    }
    
    class StorageView {
        +dtype
        +device
        +shape
        +from_array()
        +to_device()
    }
    
    class ReplicaPoolHelper~T~ {
        #_pool: unique_ptr~ReplicaPool~
        #_mutex: shared_mutex
        +num_replicas()
    }

    Translator --|> ReplicaPoolHelper
    Generator --|> ReplicaPoolHelper
    Translator ..> StorageView : uses
    Generator ..> StorageView : uses
```
Sources: [python/cpp/translator.cc:24-25](), [python/cpp/generator.cc:10-11](), [python/cpp/storage_view.cc:114-141]()

### Main Interface Classes

| Class | Purpose | Key File |
| --- | --- | --- |
| `Translator` | Sequence-to-sequence tasks (NMT, etc.) | [python/cpp/translator.cc:152-190]() |
| `Generator` | Causal language modeling (GPT, Llama) | [python/cpp/generator.cc:14-42]() |
| `StorageView` | Tensor abstraction for zero-copy data exchange | [python/cpp/storage_view.cc:114-141]() |
| `Encoder` | Encoder-only feature extraction | [python/ctranslate2/__init__.py:30-30]() |

### StorageView
The `StorageView` class offers a view of an N-dimensional array. It implements the `__array_interface__` and `__cuda_array_interface__`, enabling zero-copy operations with NumPy and PyTorch [python/cpp/storage_view.cc:175-187]().

## Data Flow and Execution

When a user calls a method like `translate_batch`, the Python interface handles the conversion of Python lists (tokens) into C++ structures, releases the Global Interpreter Lock (GIL), and dispatches the work to the C++ `ReplicaPool`.

```mermaid
sequenceDiagram
    participant App as "Python Application"
    participant Wrap as "GeneratorWrapper"
    participant Pool as "ReplicaPool"
    participant Cpp as "Generator Replica"
    
    App->>Wrap: generate_batch(tokens, async=True)
    Note over Wrap: Convert tokens to BatchTokens
    Wrap->>Pool: generate_batch_async(tokens, options)
    Pool-->>Wrap: return std::future
    Wrap-->>App: return AsyncGenerationResult
    
    Note over Cpp: C++ Execution (No GIL)
    Cpp-->>Pool: computation finished
    
    App->>App: result.result()
    Note over App: Blocks until future is ready
```
Sources: [python/cpp/generator.cc:74-78](), [python/cpp/translator.cc:152-160]()

## Device and Type Management

CTranslate2 supports fine-grained control over hardware utilization directly from the Python constructors:

*   **Device Selection**: Supports `cpu`, `cuda`, and `auto` [python/cpp/generator.cc:154-155]().
*   **Compute Types**: Supports various precisions including `int8`, `int16`, `float16`, and `bfloat16` [python/cpp/storage_view.cc:100-107]().
*   **Parallelism**: Controlled via `inter_threads` (number of replicas) and `intra_threads` (OpenMP threads per replica) [python/cpp/generator.cc:143-144]().

## Integration with Ecosystem

The `StorageView` class is the primary bridge for interoperability:

```python
import numpy as np
import ctranslate2

# Zero-copy from NumPy
x = np.ones((2, 4), dtype=np.int32)
view = ctranslate2.StorageView.from_array(x)

# Zero-copy back to NumPy
y = np.array(view)
```
Sources: [python/cpp/storage_view.cc:58-85](), [python/tests/test_storage_view.py:26-35]()

## Utility Functions

The module provides several global utilities for environment inspection and control:
*   `get_cuda_device_count()`: Returns number of detected GPUs [python/ctranslate2/__init__.py:42-42]().
*   `get_supported_compute_types(device)`: Queries backend capabilities [python/ctranslate2/__init__.py:43-43]().
*   `contains_model(path)`: Validates a model directory [python/ctranslate2/__init__.py:41-41]().
*   `set_random_seed(seed)`: Ensures deterministic sampling [python/ctranslate2/__init__.py:44-44]().

For further details, see the child pages:
*   [Python Bindings Architecture](#7.1) — Deep dive into `pybind11` and the threading model.
*   [Model Specifications](#7.2) — How to define model structures for the conversion pipeline.

---

