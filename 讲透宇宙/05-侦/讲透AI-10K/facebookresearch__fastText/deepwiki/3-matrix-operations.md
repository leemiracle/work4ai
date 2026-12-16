<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/fastText · page 3 Matrix Operations · fetched 2026-11-19 -->

# Matrix Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/densematrix.h](src/densematrix.h)
- [src/matrix.cc](src/matrix.cc)
- [src/matrix.h](src/matrix.h)
- [src/quantmatrix.cc](src/quantmatrix.cc)
- [src/quantmatrix.h](src/quantmatrix.h)
- [src/vector.cc](src/vector.cc)
- [src/vector.h](src/vector.h)

</details>



## Purpose and Scope

This document covers the matrix and vector operations underpinning the fastText library. These operations form the computational foundation for word embeddings and text classification tasks in fastText. The document focuses on the abstract matrix interface, its implementations (dense and quantized), and vector operations. For specific details about model quantization techniques, see [Model Quantization](#5.1).

```mermaid
graph TD
    A["Matrix Operations Overview"]
    A --> B["Matrix Interface"]
    A --> C["Vector Operations"]
    A --> D["Matrix Implementations"]
    D --> E["DenseMatrix"]
    D --> F["QuantMatrix"]
    
    B -->|"defines interface for"| D
    C -->|"interacts with"| D
    F -->|"uses quantization for"| G["Model Compression"]
```

Sources: [src/matrix.h:1-46](), [src/densematrix.h:1-86](), [src/quantmatrix.h:1-62](), [src/vector.h:1-63]()

## Class Hierarchy

The matrix operations in fastText are built around a hierarchy of matrix classes with an abstract base class (`Matrix`) and concrete implementations (`DenseMatrix` and `QuantMatrix`). These work closely with the `Vector` class to perform numerical computations.

```mermaid
classDiagram
    class Matrix {
        <<abstract>>
        #int64_t m_
        #int64_t n_
        +size(int64_t dim) int64_t
        +dotRow(const Vector&, int64_t) real*
        +addVectorToRow(const Vector&, int64_t, real)*
        +addRowToVector(Vector&, int32_t)*
        +addRowToVector(Vector&, int32_t, real)*
        +averageRowsToVector(Vector&, std::vector<int32_t>)*
        +save(std::ostream&)*
        +load(std::istream&)*
        +dump(std::ostream&)*
    }
    
    class DenseMatrix {
        -intgemm::AlignedVector<real> data_
        +data() real*
        +at(int64_t i, int64_t j) real&
        +zero()
        +uniform(real, unsigned int, int32_t)
        +multiplyRow(const Vector&, int64_t, int64_t)
        +divideRow(const Vector&, int64_t, int64_t)
        +l2NormRow(int64_t) real
        +l2NormRow(Vector&)
    }
    
    class QuantMatrix {
        -std::unique_ptr<ProductQuantizer> pq_
        -std::unique_ptr<ProductQuantizer> npq_
        -std::vector<uint8_t> codes_
        -std::vector<uint8_t> norm_codes_
        -bool qnorm_
        -int32_t codesize_
        +quantizeNorm(const Vector&)
        +quantize(DenseMatrix&&)
    }
    
    class Vector {
        -intgemm::AlignedVector<real> data_
        +data() real*
        +operator[](int64_t i) real&
        +size() int64_t
        +zero()
        +mul(real)
        +norm() real
        +addVector(const Vector&)
        +addVector(const Vector&, real)
        +addRow(const Matrix&, int64_t)
        +addRow(const Matrix&, int64_t, real)
        +mul(const Matrix&, const Vector&)
        +argmax() int64_t
    }
    
    Matrix <|-- DenseMatrix
    Matrix <|-- QuantMatrix
    Vector --> Matrix : interacts with
```

Sources: [src/matrix.h:19-46](), [src/densematrix.h:26-84](), [src/quantmatrix.h:28-60](), [src/vector.h:22-58]()

## Matrix Interface

The `Matrix` abstract class defines the core interface for matrix operations in fastText. It establishes a common API for different matrix implementations while allowing specialized optimizations.

### Key Attributes

- `m_`: Number of rows
- `n_`: Number of columns

### Core Operations

The abstract `Matrix` class defines the following key operations that all implementations must provide:

| Method | Purpose | Signature |
|--------|---------|-----------|
| `dotRow` | Calculate dot product of vector with matrix row | `real dotRow(const Vector&, int64_t)` |
| `addVectorToRow` | Add vector to a row with scaling | `void addVectorToRow(const Vector&, int64_t, real)` |
| `addRowToVector` | Add row to vector (with optional scaling) | `void addRowToVector(Vector&, int32_t, [real])` |
| `averageRowsToVector` | Average multiple rows into a vector | `void averageRowsToVector(Vector&, const std::vector<int32_t>&)` |
| `save/load/dump` | Serialization operations | `void save/load/dump(std::ostream&/std::istream&)` |

Sources: [src/matrix.h:29-42]()

## Vector Operations

The `Vector` class provides fundamental vector operations needed for working with matrices. It's heavily utilized by both matrix implementations.

### Vector Construction and Access

Vectors are created with a specific size and provide array-like access to elements:

```
Vector v(dimension);
real value = v[i];  // Get element
v[i] = value;       // Set element
```

### Core Vector Operations

| Operation | Method | Description |
|-----------|--------|-------------|
| Zero initialization | `zero()` | Set all elements to zero |
| Scaling | `mul(real)` | Multiply all elements by a scalar |
| Norm calculation | `norm()` | Calculate L2 norm of vector |
| Vector addition | `addVector(const Vector&)` | Add another vector |
| Scaled vector addition | `addVector(const Vector&, real)` | Add scaled vector |
| Matrix row addition | `addRow(const Matrix&, int64_t)` | Add row from matrix |
| Matrix multiplication | `mul(const Matrix&, const Vector&)` | Multiply matrix by vector |
| Maximum element | `argmax()` | Find index of maximum element |

Sources: [src/vector.h:20-58](), [src/vector.cc:20-96]()

## DenseMatrix Implementation

The `DenseMatrix` class implements the `Matrix` interface using a contiguous block of memory to store elements in row-major order. It is the primary matrix implementation used during training.

### Memory Layout

```mermaid
graph TD
    subgraph "DenseMatrix Memory Layout"
        A["Row 0"] --> B["Element (0,0)"]
        A --> C["Element (0,1)"]
        A --> D["Element (0,2)"]
        A --> E["..."]
        A --> F["Element (0,n-1)"]
        
        G["Row 1"] --> H["Element (1,0)"]
        G --> I["Element (1,1)"]
        G --> J["..."]
        
        K["..."] --> L["..."]
        
        M["Row m-1"] --> N["Element (m-1,0)"]
        M --> O["..."]
        M --> P["Element (m-1,n-1)"]
    end
```

### Key Methods

Beyond the core `Matrix` interface, `DenseMatrix` provides additional operations:

| Method | Purpose |
|--------|---------|
| `zero()` | Initialize all elements to zero |
| `uniform(real, unsigned int, int32_t)` | Fill with uniform random values |
| `multiplyRow(const Vector&, int64_t, int64_t)` | Multiply rows by corresponding vector elements |
| `divideRow(const Vector&, int64_t, int64_t)` | Divide rows by corresponding vector elements |
| `l2NormRow(int64_t)` | Calculate L2 norm of a row |
| `l2NormRow(Vector&)` | Calculate L2 norms of all rows |

Sources: [src/densematrix.h:26-84]()

## QuantMatrix Implementation

The `QuantMatrix` class provides a memory-efficient implementation of the `Matrix` interface using product quantization techniques. It's primarily used after training to reduce model size.

### Quantization Process

```mermaid
flowchart LR
    A["DenseMatrix"] --> B["Compute Row Norms"]
    B --> C["Normalize Rows"]
    C --> D["Quantize Norms"]
    C --> E["Train ProductQuantizer"]
    E --> F["Compute Codes"]
    F --> G["QuantMatrix"]
    D --> G
```

### Key Components

- `pq_`: Product quantizer for matrix data
- `npq_`: Product quantizer for row norms (when using normalized quantization)
- `codes_`: Quantized codes representing matrix data
- `norm_codes_`: Quantized codes for row norms

### Operation Limitations

The `QuantMatrix` has some limitations compared to `DenseMatrix`:

- `addVectorToRow` is not supported (throws a runtime error)
- `dump` is not supported (throws a runtime error)
- Prioritizes memory efficiency over modification flexibility

Sources: [src/quantmatrix.h:28-60](), [src/quantmatrix.cc:17-125]()

## Matrix-Vector Interactions

The matrix and vector classes in fastText are designed to work together efficiently. Here are the key interaction patterns:

```mermaid
sequenceDiagram
    participant V as Vector
    participant M as Matrix
    
    Note over V,M: Dot Product
    V->>M: dotRow(Vector, rowIndex)
    M-->>V: dot product result
    
    Note over V,M: Add Row to Vector
    V->>M: addRowToVector(Vector, rowIndex)
    M-->>V: vector updated with added row
    
    Note over V,M: Add Vector to Row
    V->>M: addVectorToRow(Vector, rowIndex, scale)
    M-->>V: matrix updated with added vector
    
    Note over V,M: Matrix-Vector Multiplication
    V->>M: mul(Matrix, Vector)
    M-->>V: result of multiplication
```

Sources: [src/matrix.h:35-39](), [src/vector.h:52-56](), [src/vector.cc:54-74]()

## Usage in fastText

Matrix operations are central to fastText's functionality:

1. **Word Embeddings**: In skipgram and CBOW models, matrices store word vectors
2. **Text Classification**: Matrices hold model parameters for classification
3. **Performance Optimization**: Efficient matrix operations are critical for training speed
4. **Model Compression**: Quantized matrices reduce model size for deployment

When working with fastText's source code, most of the neural network computations are expressed through these matrix and vector operations.

Sources: [src/matrix.h:1-46](), [src/vector.h:1-63](), [src/densematrix.h:1-86](), [src/quantmatrix.h:1-62]()

---

