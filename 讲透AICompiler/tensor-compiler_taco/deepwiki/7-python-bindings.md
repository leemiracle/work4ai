<!-- source: DeepWiki mcp.deepwiki.com · repo tensor-compiler/taco · page 7 Python Bindings · fetched 2026-11-17 -->

# Python Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python_bindings/CMakeLists.txt](python_bindings/CMakeLists.txt)
- [python_bindings/pytaco/pytensor/taco_tensor.py](python_bindings/pytaco/pytensor/taco_tensor.py)
- [python_bindings/src/pyDatatypes.cpp](python_bindings/src/pyDatatypes.cpp)
- [python_bindings/src/pyFormat.cpp](python_bindings/src/pyFormat.cpp)
- [python_bindings/src/pyIndexNotation.cpp](python_bindings/src/pyIndexNotation.cpp)
- [python_bindings/src/pyTensor.cpp](python_bindings/src/pyTensor.cpp)
- [python_bindings/src/pytaco.cpp](python_bindings/src/pytaco.cpp)
- [python_bindings/unit_tests.py](python_bindings/unit_tests.py)

</details>



This document describes the Python interface to TACO (Tensor Algebra Compiler), providing access to TACO's tensor algebra capabilities through a package called `pytaco`. The Python bindings allow users to define, manipulate, and compute tensor expressions using TACO's efficient sparse tensor algebra compilation system from Python.

## Architecture Overview

The pytaco module bridges the Python language with TACO's C++ core. This bridge is implemented using pybind11, which generates Python bindings for C++ code.

### Diagram: Python Bindings Architecture

```mermaid
graph TD
    subgraph "Python Layer"
        PT["Python User Code"] --> TensorClass["tensor class<br>(taco_tensor.py)"]
        TensorClass --> IndexNotation["Index Expression API"]
        IndexNotation --> CorePython["pytaco.core (core_modules)"]
    end
    
    subgraph "C++ Binding Layer"
        CorePython --> PyTensor["pyTensor.cpp<br>Tensor bindings"]
        CorePython --> PyFormat["pyFormat.cpp<br>Format bindings"]
        CorePython --> PyDataTypes["pyDatatypes.cpp<br>DataType bindings"]
        CorePython --> PyIndexNotation["pyIndexNotation.cpp<br>Index Notation bindings"]
    end
    
    subgraph "TACO Core C++"
        PyTensor --> TacoTensor["TACO Tensor<T>"]
        PyFormat --> TacoFormat["TACO Format"]
        PyDataTypes --> TacoDatatype["TACO Datatype"]
        PyIndexNotation --> TacoIndexNotation["TACO Index Notation"]
    end
```

Sources: [python_bindings/src/pytaco.cpp:1-163](), [python_bindings/CMakeLists.txt:1-35]()

## Module Structure

The pytaco package consists of a Python layer that provides a user-friendly API and a C++ binding layer that interfaces with the TACO core library.

### Diagram: pytaco Module Structure

```mermaid
graph TD
    subgraph "pytaco Module"
        PyTacoPkg["pytaco Package"]
        PyTensor["pytaco.tensor"]
        PyCore["pytaco.core<br>(core_modules)"]
        PythonFuncs["Tensor Functions<br>- from_array<br>- to_array<br>- from_sp_csr<br>- to_sp_csr"]
        
        PyTacoPkg --> PyTensor
        PyTacoPkg --> PyCore
        PyTacoPkg --> PythonFuncs
    end
    
    subgraph "C++ Binding Implementation"
        PyCore --> PyTensorImpl["Tensor Bindings<br>(pyTensor.cpp)"]
        PyCore --> PyFormatImpl["Format Bindings<br>(pyFormat.cpp)"]
        PyCore --> PyDatatypesImpl["Datatype Bindings<br>(pyDatatypes.cpp)"]
        PyCore --> PyIndexImpl["Index Notation Bindings<br>(pyIndexNotation.cpp)"]
    end
    
    subgraph "External Libraries"
        NumPy["NumPy"]
        SciPy["SciPy Sparse"]
        PythonFuncs --> NumPy
        PythonFuncs --> SciPy
    end
```

Sources: [python_bindings/CMakeLists.txt:1-35](), [python_bindings/src/pytaco.cpp:1-163]()

## The Tensor Class

The central class in the pytaco interface is the `tensor` class, which provides a high-level Python interface to TACO tensors.

### Key Features of the Tensor Class

- Creation of tensors with different data types and formats
- Overloaded operators for tensor operations (+, -, *, /, etc.)
- Conversion to/from NumPy arrays and SciPy sparse matrices
- Index notation for expressing tensor algebra operations
- Methods for inserting values, removing zeros, and other tensor manipulations

### Diagram: Tensor Class Structure

```mermaid
classDiagram
    class tensor {
        +_tensor: TensorBase
        +order: int
        +name: str
        +shape: list
        +dtype: Datatype
        +format: Format
        +T: tensor
        +insert(coords, val)
        +pack()
        +compile()
        +assemble()
        +compute()
        +evaluate()
        +to_dense()
        +to_array()
        +to_sp_csr()
        +to_sp_csc()
        +copy()
        +remove_explicit_zeros()
        +transpose(new_ordering, new_format, name)
    }
    
    class TensorBase {
        +get_name(): str
        +set_name(name: str)
        +order(): int
        +get_dimensions(): list
        +dtype(): Datatype
        +format(): Format
    }
    
    tensor --> TensorBase : wraps
```

Sources: [python_bindings/pytaco/pytensor/taco_tensor.py:23-474](), [python_bindings/src/pyTensor.cpp:323-492]()

## Creating Tensors

There are multiple ways to create tensors in pytaco:

1. **Direct construction with shape and format**:
   ```python
   t = pt.tensor([2, 3], pt.csr)  # 2x3 tensor in CSR format
   ```

2. **From NumPy arrays**:
   ```python
   array = np.array([[1, 0], [0, 2]])
   t = pt.from_array(array)
   ```

3. **From SciPy sparse matrices**:
   ```python
   csr_matrix = scipy.sparse.csr_matrix([[1, 0], [0, 2]])
   t = pt.from_sp_csr(csr_matrix)
   ```

4. **Scalar tensors**:
   ```python
   s = pt.tensor(42)  # Scalar tensor with value 42
   ```

Sources: [python_bindings/pytaco/pytensor/taco_tensor.py:130-153](), [python_bindings/pytaco/pytensor/taco_tensor.py:583-823]()

## Data Types and Formats

### Data Types

pytaco supports the following data types:

| Datatype | Description |
|----------|-------------|
| `pt.bool` | Boolean values |
| `pt.int8`, `pt.int16`, `pt.int32`, `pt.int64` | Signed integers of different sizes |
| `pt.uint8`, `pt.uint16`, `pt.uint32`, `pt.uint64` | Unsigned integers of different sizes |
| `pt.float32`, `pt.float` | 32-bit floating point |
| `pt.float64`, `pt.double` | 64-bit floating point |

### Formats

Tensor formats define how tensors are stored in memory. pytaco supports:

| Format | Description |
|--------|-------------|
| `pt.dense` | Dense storage (all elements stored) |
| `pt.compressed` | Compressed/sparse storage (only non-zeros stored) |
| `pt.csr` | Compressed Sparse Row (for matrices) |
| `pt.csc` | Compressed Sparse Column (for matrices) |
| Custom formats | Created using `pt.format([mode_formats], [mode_ordering])` |

Sources: [python_bindings/src/pyDatatypes.cpp:148-164](), [python_bindings/src/pyFormat.cpp:301-305]()

## Tensor Operations

pytaco supports various tensor operations through operator overloading and index notation.

### Element-wise Operations

```python
# Element-wise addition
c = a + b

# Element-wise multiplication
c = a * b

# Element-wise subtraction
c = a - b

# Element-wise division
c = a / b
```

### Index Notation

Index notation allows for more complex operations like tensor contractions:

```python
# Matrix-vector multiplication
i, j = pt.get_index_vars(2)
c[i] = A[i, j] * b[j]

# Matrix multiplication
i, j, k = pt.get_index_vars(3)
C[i, j] = A[i, k] * B[k, j]
```

Sources: [python_bindings/pytaco/pytensor/taco_tensor.py:324-374](), [python_bindings/src/pyIndexNotation.cpp:389-427]()

## Conversion Between Formats

pytaco provides functions for converting between different tensor representations:

### Diagram: Tensor Conversion Flow

```mermaid
graph LR
    NumPy["NumPy Array"] -- "from_array()" --> TacoTensor["TACO Tensor"]
    TacoTensor -- "to_array()" --> NumPy
    
    CSR["SciPy CSR Matrix"] -- "from_sp_csr()" --> TacoTensor
    TacoTensor -- "to_sp_csr()" --> CSR
    
    CSC["SciPy CSC Matrix"] -- "from_sp_csc()" --> TacoTensor
    TacoTensor -- "to_sp_csc()" --> CSC
    
    TacoTensor -- "to_dense()" --> DenseTensor["Dense TACO Tensor"]
```

Sources: [python_bindings/pytaco/pytensor/taco_tensor.py:583-774]()

## C++ Binding Implementation

The Python bindings are implemented using pybind11, which creates Python wrappers for C++ classes and functions.

### Tensor Bindings

The core of the tensor binding is in `pyTensor.cpp`, which uses templated functions to create Python bindings for different data types:

```cpp
template<typename CType>
static void declareTensor(py::module &m, const std::string typestr) {
    // Create Python class for Tensor<CType>
    py::class_<typedTensor, TensorBase>(m, pyClassName.c_str(), py::buffer_protocol())
        .def(py::init<>())
        // ... methods and properties ...
}
```

The `declareTensor` function is called for each supported data type (bool, int8, int16, etc.) to create the corresponding Python class.

Sources: [python_bindings/src/pyTensor.cpp:304-492](), [python_bindings/src/pyTensor.cpp:495-516]()

### Format and DataType Bindings

Similar to tensors, the format and data type classes are bound to Python using pybind11:

```cpp
void defineModeFormats(py::module &m) {
    py::class_<taco::ModeFormat>(m, "mode_format", /* docstring */)
        // ... methods and properties ...
}

void defineFormat(py::module &m) {
    py::class_<taco::Format>(m, "format", /* docstring */)
        // ... methods and properties ...
}

void defineTacoTypes(py::module &m) {
    py::class_<taco::Datatype> dtype(m, "dtype", /* docstring */)
        // ... methods and properties ...
}
```

Sources: [python_bindings/src/pyFormat.cpp:55-305](), [python_bindings/src/pyDatatypes.cpp:24-165]()

## Index Notation System

The index notation system is a key part of TACO, allowing users to express tensor algebra operations in a mathematical notation.

### Diagram: Index Notation Components

```mermaid
classDiagram
    class index_var {
        +name: str
    }
    
    class index_expression {
        +datatype: dtype
    }
    
    class Access {
        +tensor_var(): TensorVar
        +index_vars(): list
    }
    
    class tensor {
        +__getitem__(index_var): Access
        +__setitem__(index_var, index_expression)
    }
    
    index_expression <|-- Access
    tensor --> Access : creates
    Access --> index_var : uses
```

Sources: [python_bindings/src/pyIndexNotation.cpp:29-111](), [python_bindings/src/pyIndexNotation.cpp:266-363](), [python_bindings/src/pyIndexNotation.cpp:378-385]()

## NumPy and SciPy Integration

pytaco includes functions for converting between TACO tensors and NumPy arrays or SciPy sparse matrices.

### NumPy Integration

```python
# Convert NumPy array to TACO tensor
array = np.array([[1, 0], [0, 2]])
t = pt.from_array(array)

# Convert TACO tensor to NumPy array
array = t.to_array()
```

### SciPy Integration

```python
# Convert SciPy CSR matrix to TACO tensor
csr = scipy.sparse.csr_matrix([[1, 0], [0, 2]])
t = pt.from_sp_csr(csr)

# Convert TACO tensor to SciPy CSR matrix
csr = t.to_sp_csr()
```

Sources: [python_bindings/pytaco/pytensor/taco_tensor.py:583-774](), [python_bindings/src/pyTensor.cpp:49-104](), [python_bindings/src/pyTensor.cpp:106-147](), [python_bindings/src/pyTensor.cpp:149-219]()

## Example Usage

Here's a simple example showing how to create tensors and perform operations:

```python
import pytaco as pt
import numpy as np

# Create tensors
A = pt.tensor([2, 3], pt.csr)
A.insert([0, 0], 1.0)
A.insert([1, 2], 2.0)

B = pt.tensor([3, 2], pt.csr)
B.insert([0, 1], 3.0)
B.insert([2, 0], 4.0)

# Define index variables
i, j, k = pt.get_index_vars(3)

# Perform matrix multiplication using index notation
C = pt.tensor([2, 2], pt.csr)
C[i, j] = A[i, k] * B[k, j]

# Convert result to NumPy array
C_array = C.to_array()
print(C_array)
```

Sources: [python_bindings/pytaco/pytensor/taco_tensor.py:110-126](), [python_bindings/unit_tests.py:241-263]()

## Conclusion

The Python bindings for TACO provide a flexible and powerful interface for working with dense and sparse tensors in Python. They combine the performance benefits of TACO's C++ implementation with the convenience of Python, making it easy to express and compute complex tensor algebra operations.

---

