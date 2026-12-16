<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/faiss · page 4 Python Interface · fetched 2026-11-19 -->

# Python Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [faiss/impl/ProductAdditiveQuantizer.h](faiss/impl/ProductAdditiveQuantizer.h)
- [faiss/python/__init__.py](faiss/python/__init__.py)
- [faiss/python/class_wrappers.py](faiss/python/class_wrappers.py)
- [faiss/python/extra_wrappers.py](faiss/python/extra_wrappers.py)
- [faiss/python/python_callbacks.cpp](faiss/python/python_callbacks.cpp)
- [faiss/python/python_callbacks.h](faiss/python/python_callbacks.h)
- [faiss/utils/sorting.h](faiss/utils/sorting.h)
- [tests/test_graph_based.py](tests/test_graph_based.py)
- [tests/test_search_params.py](tests/test_search_params.py)

</details>



## Purpose and Scope

This document describes Faiss's Python interface, which provides a NumPy and PyTorch-compatible API for vector similarity search. The Python interface wraps the C++ core library using SWIG (Simplified Wrapper and Interface Generator), enabling zero-copy data sharing between Python and C++ while providing Pythonic APIs for index operations.

For information about the underlying C++ index implementations, see [Index Types](#5). For GPU-specific Python APIs, see [GPU Acceleration](#6).

## Architecture Overview

The Python interface consists of four major layers that bridge user code to the C++ core:

Title: Python Interface Architecture
```mermaid
graph TB
    subgraph "User Layer"
        USER["User Python Code"]
        NP["numpy.ndarray"]
        TORCH["torch.Tensor"]
    end
    
    subgraph "Python Wrapper Layer"
        INIT["faiss/__init__.py<br/>Module initialization"]
        CLASS_WRAP["class_wrappers.py<br/>NumPy-friendly methods"]
        TORCH_WRAP["torch_utils.py<br/>PyTorch tensor support"]
        FACTORY["index_factory()<br/>String-based creation"]
        CONTRIB["contrib/*.py<br/>High-level utilities"]
    end
    
    subgraph "SWIG Generated Layer"
        SWIGFAISS["_swigfaiss.so<br/>Generated C extension"]
        SWIG_PTR["swig_ptr()<br/>Pointer conversion"]
        REV_SWIG_PTR["rev_swig_ptr()<br/>Array from pointer"]
    end
    
    subgraph "C++ Core"
        INDEX_CPP["Index classes"]
        QUANTIZER_CPP["Quantizer classes"]
        VT_CPP["VectorTransform classes"]
        UTILS_CPP["Distance computations"]
    end
    
    USER --> NP
    USER --> TORCH
    USER --> FACTORY
    
    NP --> CLASS_WRAP
    TORCH --> TORCH_WRAP
    FACTORY --> INIT
    
    CLASS_WRAP --> SWIGFAISS
    TORCH_WRAP --> SWIG_PTR
    FACTORY --> SWIGFAISS
    CONTRIB --> CLASS_WRAP
    
    SWIGFAISS --> SWIG_PTR
    SWIGFAISS --> REV_SWIG_PTR
    SWIG_PTR --> INDEX_CPP
    SWIG_PTR --> QUANTIZER_CPP
    SWIG_PTR --> VT_CPP
    SWIG_PTR --> UTILS_CPP
    
    REV_SWIG_PTR --> INDEX_CPP
```

**Sources:** [faiss/python/__init__.py:1-88](), [faiss/python/class_wrappers.py:1-30](), [faiss/python/extra_wrappers.py:1-20]()

## SWIG Binding Layer

The SWIG interface defines how C++ classes and functions are exposed to Python. This layer handles type mapping, memory management, and exception translation. For details, see [SWIG Bindings Layer](#4.1).

### Exception Handling and GIL Management

Faiss uses a custom exception handler to ensure that C++ errors are properly propagated to Python while maintaining thread safety.

Title: C++ to Python Exception Propagation
```mermaid
graph LR
    PY_CALL["Python Call<br/>index.search(x, k)"]
    GIL_RELEASE["Py_BEGIN_ALLOW_THREADS<br/>Release GIL"]
    CPP_EXEC["C++ Execution<br/>index->search()"]
    EXCEPTION{"Exception?"}
    GIL_ACQUIRE["PyEval_RestoreThread<br/>Acquire GIL"]
    RAISE["PyErr_SetString()<br/>Raise Python exception"]
    RETURN["Return to Python"]
    
    PY_CALL --> GIL_RELEASE
    GIL_RELEASE --> CPP_EXEC
    CPP_EXEC --> EXCEPTION
    EXCEPTION -->|"faiss::FaissException"| GIL_ACQUIRE
    EXCEPTION -->|"std::bad_alloc"| GIL_ACQUIRE
    EXCEPTION -->|"Success"| RETURN
    GIL_ACQUIRE --> RAISE
    RAISE --> RETURN
```

The interface automatically releases the GIL during C++ execution, allowing other Python threads to run during long-running operations like training or searching.

**Sources:** [faiss/python/python_callbacks.cpp:13-23](), [faiss/python/python_callbacks.h:1-17]()

## NumPy Integration

The `class_wrappers.py` module replaces raw SWIG methods with NumPy-friendly versions. These wrappers handle shape inference, contiguous memory checks, and result allocation. For details, see [Python Wrappers](#4.2).

### Index Class Wrappers

For every `Index` subclass, the wrapper adds methods that accept NumPy arrays directly:

| Method | Original C++ Signature | Python Wrapper | Location |
|--------|------------------------|----------------|----------|
| `train` | `void train(idx_t n, const float* x)` | `train(x)` - shape inference | [faiss/python/class_wrappers.py:218-230]() |
| `add` | `void add(idx_t n, const float* x)` | `add(x)` - shape inference | [faiss/python/class_wrappers.py:232-243]() |
| `search` | `void search(idx_t n, const float* x, idx_t k, float* D, idx_t* I)` | `search(x, k)` - returns (D, I) | [faiss/python/class_wrappers.py:245-269]() |

**Sources:** [faiss/python/class_wrappers.py:218-269](), [faiss/python/__init__.py:62-88]()

## PyTorch Integration

Faiss provides seamless integration with PyTorch tensors. This allows users to perform searches directly on GPU tensors without copying data back to the CPU. For details, see [PyTorch Integration](#4.3).

### GPU Stream Synchronization

When using PyTorch GPU tensors, Faiss ensures that operations are synchronized with the current PyTorch CUDA stream to prevent race conditions.

Title: PyTorch and Faiss GPU Synchronization
```mermaid
graph TB
    subgraph "PyTorch Stream Context"
        TORCH_STREAM["torch.cuda.current_stream()"]
        GET_STREAM["stream.cuda_stream"]
        STREAM_INT["Integer stream pointer"]
    end
    
    subgraph "Faiss GPU Index"
        GPU_RES["GpuResources"]
        SET_STREAM["setDefaultStream(device, stream)"]
        GPU_OPS["GPU Operations<br/>add(), search()"]
        SYNC["syncDefaultStream(device)"]
    end
    
    subgraph "using_stream Context Manager"
        ENTER["__enter__()<br/>Save old stream<br/>Set PyTorch stream"]
        EXECUTE["Execute Faiss operation"]
        EXIT["__exit__()<br/>Sync stream<br/>Restore old stream"]
    end
    
    TORCH_STREAM --> GET_STREAM
    GET_STREAM --> STREAM_INT
    
    STREAM_INT --> ENTER
    ENTER --> SET_STREAM
    SET_STREAM --> GPU_RES
    GPU_RES --> GPU_OPS
    GPU_OPS --> EXECUTE
    EXECUTE --> EXIT
    EXIT --> SYNC
```

**Sources:** [faiss/python/__init__.py:21-28](), [faiss/python/class_wrappers.py:32-54]()

## Index Factory

The index factory is a domain-specific language (DSL) for creating complex index structures from strings. For details, see [Index Factory](#4.4).

| Factory String | Resulting Index Structure |
|----------------|---------------------------|
| `"Flat"` | `IndexFlatL2` |
| `"IVF1024,Flat"` | `IndexIVFFlat` with 1024 centroids |
| `"IVF4096,PQ8"` | `IndexIVFPQ` with 4096 centroids and 8-byte codes |
| `"PCA64,IVF1024,PQ8"` | `IndexPreTransform` (PCA) wrapping `IndexIVFPQ` |

**Sources:** [faiss/python/class_wrappers.py:18-19](), [faiss/python/extra_wrappers.py:25-58]()

## Memory Management

Python and C++ have different ownership models. Faiss's Python interface manages object lifetimes using a `referenced_objects` list to prevent C++ objects from being deleted while Python still needs them.

Title: Python-C++ Object Reference Tracking
```mermaid
graph TB
    subgraph "Python Objects"
        PY_INDEX["IndexIVF instance<br/>(Python wrapper)"]
        PY_QUANT["IndexFlat instance<br/>(Python wrapper)"]
        REF_LIST["referenced_objects = [quantizer]"]
    end
    
    subgraph "C++ Objects"
        CPP_INDEX["IndexIVF*"]
        CPP_QUANT["IndexFlat*<br/>(quantizer member)"]
    end
    
    PY_INDEX --> CPP_INDEX
    PY_QUANT --> CPP_QUANT
    CPP_INDEX --> CPP_QUANT
    PY_INDEX -- "keeps alive" --> PY_QUANT
    PY_INDEX --> REF_LIST
    REF_LIST --> PY_QUANT
```

**Sources:** [faiss/python/__init__.py:90-137](), [faiss/python/__init__.py:167-200]()

## Contrib Modules

The `contrib/` directory contains high-level utilities for benchmarking, evaluation, and advanced index manipulation. For details, see [Contrib Modules](#4.5).

Key utilities include:
* **Datasets**: Loaders for standard datasets like SIFT1M [faiss/python/extra_wrappers.py:122-125]().
* **Evaluation**: Functions to compute recall and intersection size [faiss/python/extra_wrappers.py:128-140]().
* **Clustering**: High-level wrappers for the `Kmeans` class [faiss/python/class_wrappers.py:72-128]().
* **Sorting**: Optimized bucket sort for large-scale ID management [faiss/python/extra_wrappers.py:147-212]().

**Sources:** [faiss/python/extra_wrappers.py:25-212](), [faiss/python/class_wrappers.py:72-128]()

---

