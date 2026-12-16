<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/dex-lang · page 9 Standard Library · fetched 2026-11-24 -->

# Standard Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/diagram.dx](lib/diagram.dx)
- [lib/fft.dx](lib/fft.dx)
- [lib/linalg.dx](lib/linalg.dx)
- [lib/netpbm.dx](lib/netpbm.dx)
- [lib/parser.dx](lib/parser.dx)
- [lib/plot.dx](lib/plot.dx)
- [lib/png.dx](lib/png.dx)
- [lib/prelude.dx](lib/prelude.dx)
- [lib/set.dx](lib/set.dx)
- [tests/adt-tests.dx](tests/adt-tests.dx)
- [tests/eval-tests.dx](tests/eval-tests.dx)
- [tests/linalg-tests.dx](tests/linalg-tests.dx)
- [tests/parser-combinator-tests.dx](tests/parser-combinator-tests.dx)
- [tests/trig-tests.dx](tests/trig-tests.dx)
- [tests/type-tests.dx](tests/type-tests.dx)
- [tests/uexpr-tests.dx](tests/uexpr-tests.dx)

</details>



The Dex Standard Library provides the fundamental building blocks and utilities for programming in Dex. It consists of the Prelude, which is automatically loaded with every Dex program, and a collection of domain-specific libraries for tasks like linear algebra, visualization, parsing, and more. This document provides an overview of these libraries and their capabilities.

For implementation details of the compiler, see [Compiler Pipeline](#2). For the type system, see [CoreIR and Type System](#3.1).

## Prelude

The Prelude is automatically loaded before every Dex program runs (unless explicitly overridden with `--prelude`). It defines the basic types, operations, interfaces, and utility functions that form the foundation of all Dex programs.

```mermaid
graph LR
    subgraph "Prelude Core Components"
        direction TB
        
        Types["Basic Types"]
        Interfaces["Type Classes/Interfaces"]
        Tables["Tables/Arrays"]
        Effects["Effects System"]
        Functions["Utility Functions"]
        
        Types --- Interfaces
        Types --- Tables
        Interfaces --- Functions
        Effects --- Functions
    end
    
    subgraph "Basic Types"
        PrimTypes["Primitive Types
        Int32, Float32, Word8, etc."]
        
        CompoundTypes["Compound Types
        Tuples, Maybe, Either"]
        
        SpecialTypes["Special Types
        Type, Heap, Effects"]
    end
    
    subgraph "Type Classes"
        Arithmetic["Arithmetic
        Add, Sub, Mul, 
        Integral, Fractional"]
        
        Comparison["Comparison
        Eq, Ord"]
        
        Container["Containers
        Ix, NonEmpty, Subset"]
        
        Algebra["Abstract Algebra
        Monoid, VSpace"]
        
        Math["Mathematics
        Floating"]
    end
```

Sources: [lib/prelude.dx:1-130](), [lib/prelude.dx:160-215](), [lib/prelude.dx:724-813]()

### Basic Types

The Prelude defines primitive types along with type aliases for convenience:

```mermaid
graph TB
    subgraph "Type Hierarchy"
        direction LR
        
        NumericTypes["Numeric Types"]
        OtherTypes["Other Types"]
        
        NumericTypes --> IntTypes["Integer Types"]
        NumericTypes --> FloatTypes["Floating Point"]
        
        IntTypes --> Int32["Int32 (alias: Int)"]
        IntTypes --> Int64["Int64"]
        IntTypes --> Word8["Word8 (alias: Byte, Char)"]
        IntTypes --> Word32["Word32"]
        IntTypes --> Word64["Word64"]
        IntTypes --> Nat["Nat (natural numbers)"]
        
        FloatTypes --> Float32["Float32 (alias: Float)"]
        FloatTypes --> Float64["Float64"]
        
        OtherTypes --> Bool["Bool (True/False)"]
        OtherTypes --> Unit["Unit (())"]
        OtherTypes --> RawPtr["RawPtr"]
        OtherTypes --> Meta["Meta Types
        Type, Heap, Effects"]
    end
```

Sources: [lib/prelude.dx:8-26](), [lib/prelude.dx:59-67](), [lib/prelude.dx:494-496]()

Key primitive types and aliases include:

| Type | Description | Alias |
|------|-------------|-------|
| Int32 | 32-bit signed integer | Int |
| Int64 | 64-bit signed integer | |
| Float32 | 32-bit floating point | Float |
| Float64 | 64-bit floating point | |
| Word8 | 8-bit unsigned integer | Byte, Char |
| Word32 | 32-bit unsigned integer | |
| Word64 | 64-bit unsigned integer | |
| Nat | Natural numbers | |
| Bool | Boolean values (True/False) | |
| () | Unit type (empty tuple) | |
| RawPtr | Raw memory pointer | |

Sources: [lib/prelude.dx:8-26](), [lib/prelude.dx:494-496]()

### Type Classes and Interfaces

Dex uses interfaces (similar to type classes in Haskell) to implement polymorphism. These interfaces define operations that types can implement:

#### Arithmetic Interfaces

```mermaid
graph TB
    Add["Add
    (+), zero"] --> Sub["Sub
    (-)"]
    
    Mul["Mul
    (*), one"]
    
    Add --> VSpace["VSpace
    (.*), (*.),
    neg, (/)"]
    
    Integral["Integral
    idiv, rem"]
    
    Fractional["Fractional
    divide"]
    
    Bits["Bits
    .<<., .>>., .|., .&., .^."]
```

Sources: [lib/prelude.dx:160-179](), [lib/prelude.dx:229-267](), [lib/prelude.dx:271-298](), [lib/prelude.dx:300-311](), [lib/prelude.dx:457-490](), [lib/prelude.dx:127-156]()

#### Comparison Interfaces

```mermaid
graph TB
    Eq["Eq
    (==), (/=)"] --> Ord["Ord
    (>), (<), (<=), (>=)"]
```

Sources: [lib/prelude.dx:724-742]()

#### Container and Indexing Interfaces

```mermaid
graph TB
    Ix["Ix
    size', ordinal,
    unsafe_from_ordinal"] --> NonEmpty["NonEmpty
    first_ix"]
    
    Subset["Subset
    inject', project',
    unsafe_project'"]
```

Sources: [lib/prelude.dx:315-324](), [lib/prelude.dx:874-891](), [lib/prelude.dx:953-1026]()

#### Mathematical and Functional Interfaces

```mermaid
graph TB
    Monoid["Monoid
    mempty, (<>)"]
    
    Floating["Floating
    exp, log, sin, cos,
    sqrt, etc."]
    
    Storable["Storable
    store, load,
    storage_size"]
```

Sources: [lib/prelude.dx:596-624](), [lib/prelude.dx:1032-1111](), [lib/prelude.dx:1120-1148]()

### Tables and Indexing

Tables (arrays) are central to Dex's programming model. They are indexed by values of types that implement the `Ix` interface:

```mermaid
graph TB
    subgraph "Index Sets (Ix)"
        Fin["Fin n
        (finite set of size n)"]
        
        Unit["Unit
        (singleton)"]
        
        Pair["(a, b)
        (Cartesian product)"]
        
        Range["Range... 
        (RangeFrom, RangeTo,
        RangeFromExc, RangeToExc)"]
        
        Bool["Bool
        (two values)"]
        
        Maybe["Maybe a
        (optional value)"]
        
        Either["Either a b
        (sum type)"]
    end
    
    subgraph "Table Types"
        TableSingle["n => a
        (single dimension)"]
        
        TableNested["n => m => a
        (multi-dimensional)"]
        
        TableDependent["(i:n) => (..i) => a
        (dependent/triangular)"]
    end
    
    Ix["Ix Interface
    size', ordinal,
    unsafe_from_ordinal"] --> Fin
    Ix --> Unit
    Ix --> Pair
    Ix --> Range
    Ix --> Bool
    Ix --> Maybe
    Ix --> Either
```

Sources: [lib/prelude.dx:315-373](), [lib/prelude.dx:430-455](), [lib/prelude.dx:857-893](), [lib/prelude.dx:940-949]()

Key indexing types and functions:

- **Fin n**: Finite set of size n, with elements 0, 1, ..., n-1
- **RangeFrom i**: Index set starting from i to the end
- **RangeTo i**: Index set from the beginning up to i (inclusive)
- **Range iteration syntax**: `..i` (up to i), `i..` (from i), `..<i` (up to i exclusive), `i<..` (from i exclusive)

Sources: [lib/prelude.dx:337-361](), [tests/eval-tests.dx:438-451]()

### Effects and State

Dex provides a pure functional interface to stateful operations through an effect system:

```mermaid
graph LR
    subgraph "Effect Types"
        State["State
        get, (:=)"]
        
        Read["Read
        ask"]
        
        Accum["Accum
        (+=)"]
        
        IO["IO"]
    end
    
    subgraph "Effect Handlers"
        run_state["run_state
        with_state
        yield_state"]
        
        run_reader["run_reader
        with_reader"]
        
        run_accum["run_accum
        yield_accum"]
        
        unsafe_io["unsafe_io"]
    end
    
    State --> run_state
    Read --> run_reader
    Accum --> run_accum
    IO --> unsafe_io
    
    run_state --> pure["Pure Result"]
    run_reader --> pure
    run_accum --> pure
    unsafe_io --> pure
```

Sources: [lib/prelude.dx:627-714]()

The effect system allows for:
- Mutable references (Ref) with get and set operations
- State threading for local mutable state
- Accumulation of values
- Reading from shared resources
- IO operations

Sources: [lib/prelude.dx:627-714]()

### Sum Types and Pattern Matching

The prelude defines standard sum types and utilities for working with them:

```mermaid
graph TB
    subgraph "Sum Types"
        Maybe["Maybe a
        Nothing | Just a"]
        
        Either["Either a b
        Left a | Right b"]
    end
    
    subgraph "Operations"
        MaybeOps["Maybe Operations
        is_nothing, is_just, maybe"]
        
        PatternMatch["Pattern Matching
        case ... of"]
    end
    
    Maybe --> MaybeOps
    Maybe --> PatternMatch
    Either --> PatternMatch
```

Sources: [lib/prelude.dx:545-592]()

### Utility Functions

The prelude provides numerous utility functions for common operations:

- **Conversions**: Functions like `f64_to_f`, `i_to_f`, `n_to_w8` for type conversion
- **Math**: Functions like `exp`, `log`, `sin`, `cos`, `sqrt` for mathematical operations
- **Control Flow**: `select` (conditional choice), `id` (identity)
- **Collections**: `fold`, `scan`, `filter`, `each`, `zip`, `unzip` for working with tables
- **Memory Management**: `malloc`, `free`, `with_alloc` for manual memory operations

Sources: [lib/prelude.dx:33-108](), [lib/prelude.dx:1032-1111](), [lib/prelude.dx:1149-1199]()

## Domain-Specific Libraries

Beyond the prelude, Dex provides specialized libraries for various domains:

```mermaid
flowchart LR
    subgraph "Dex Standard Library"
        Prelude["Prelude
        Core types & functions"]
        
        subgraph "Domain Libraries"
            linalg["Linear Algebra
            (linalg.dx)"]
            
            viz["Visualization
            (plot.dx, diagram.dx)"]
            
            parsing["Parsing
            (parser.dx)"]
            
            dataStructs["Data Structures
            (set.dx)"]
            
            signal["Signal Processing
            (fft.dx, complex.dx)"]
            
            imaging["Image Processing
            (png.dx, netpbm.dx)"]
        end
        
        Prelude --> linalg
        Prelude --> viz
        Prelude --> parsing
        Prelude --> dataStructs
        Prelude --> signal
        Prelude --> imaging
    end
```

### Linear Algebra

The linear algebra library provides operations for matrix and vector computations:

```mermaid
graph TD
    subgraph "linalg.dx"
        direction LR
        
        MatrixOps["Matrix Operations
        **. (matmul)
        invert
        trace
        determinant
        matrix_power"]
        
        Decomp["Matrix Decompositions
        chol (Cholesky)
        lu (LU Decomposition)"]
        
        TriMatrix["Triangular Matrices
        LowerTriMat
        UpperTriMat
        forward_substitute
        backward_substitute"]
        
        Solve["Linear System Solving
        solve"]
    end
```

Sources: [lib/linalg.dx:1-101](), [lib/linalg.dx:214-353]()

Key features include:
- Matrix multiplication and inversion
- LU and Cholesky decompositions
- Solving linear systems
- Working with triangular matrices
- Computing determinants and matrix powers

Sources: [lib/linalg.dx:322-347](), [tests/linalg-tests.dx:1-45]()

### Visualization and Plotting

Dex provides libraries for plotting data and creating diagrams:

```mermaid
graph TB
    subgraph "Visualization Libraries"
        Plot["plot.dx
        Data visualization"]
        
        Diagram["diagram.dx
        Vector graphics"]
        
        PNG["png.dx
        Image encoding"]
    end
    
    subgraph "Plot Types"
        xy_plot["xy_plot
        2D scatter plots"]
        
        xyc_plot["xyc_plot
        Colored scatter plots"]
        
        y_plot["y_plot
        1D plots"]
        
        matshow["matshow
        Heatmap visualization"]
    end
    
    subgraph "Diagram Elements"
        point["point_diagram"]
        circle["circle"]
        rect["rect"]
        line["line"]
        text["text"]
    end
    
    Plot --> xy_plot
    Plot --> xyc_plot
    Plot --> y_plot
    Plot --> matshow
    
    Diagram --> point
    Diagram --> circle
    Diagram --> rect
    Diagram --> line
    Diagram --> text
    
    PNG --> Plot
    PNG --> Diagram
```

Sources: [lib/plot.dx:1-117](), [lib/diagram.dx:1-276](), [lib/png.dx:1-144]()

Key features:
- Creating 2D plots with customizable scales
- Scatter plots with color mapping
- Vector graphics for creating diagrams
- Heatmap visualization
- PNG image generation

Sources: [lib/plot.dx:103-116](), [lib/diagram.dx:88-92](), [lib/diagram.dx:122-244]()

### Parsing and Text Processing

Dex includes a parser combinator library for text processing:

```mermaid
graph TB
    subgraph "Parser Combinators"
        Parser["Parser Type
        MkParser"]
        
        Primitives["Primitive Parsers
        p_char, parse_any,
        p_eof"]
        
        Combinators["Combinator Functions
        <|> (alternative)
        try, optional,
        parse_many, parse_some"]
        
        Derived["Derived Parsers
        parse_digit
        parse_int
        bracketed, parens"]
    end
    
    Primitives --> Combinators
    Combinators --> Derived
    Parser --> Primitives
```

Sources: [lib/parser.dx:22-42](), [lib/parser.dx:44-90](), [lib/parser.dx:93-151]()

Features:
- Primitive parsers for characters and tokens
- Parser combinators to build complex parsers
- Functions for parsing common structures like numbers
- Text splitting and manipulation

Sources: [lib/parser.dx:93-139](), [tests/parser-combinator-tests.dx:1-57]()

### Data Structures

Additional data structures beyond the prelude include sets and specialized collections:

```mermaid
graph LR
    subgraph "Data Structures"
        Set["Set
        Ordered collection with
        unique elements"]
        
        List["List
        Variable-length sequence"]
    end
    
    subgraph "Set Operations"
        to_set["to_set
        Create set from table"]
        
        set_union["set_union
        Union of two sets"]
        
        set_intersect["set_intersect
        Intersection of two sets"]
    end
    
    Set --> to_set
    Set --> set_union
    Set --> set_intersect
    
    List --> Set
```

Sources: [lib/set.dx:46-121](), [lib/prelude.dx:183-206](), [lib/parser.dx:11-21]()

### Signal Processing

Libraries for signal processing include complex numbers and Fast Fourier Transform (FFT):

```mermaid
graph TB
    subgraph "Signal Processing"
        complex["Complex
        Complex number type"]
        
        fft["fft
        Fast Fourier Transform"]
        
        ifft["ifft
        Inverse Fast Fourier Transform"]
        
        convolve["convolve
        Signal convolution"]
    end
    
    complex --> fft
    complex --> ifft
    fft --> convolve
```

Sources: [lib/fft.dx:1-133]()

The FFT library provides:
- Complex number arithmetic
- Fast Fourier Transform implementation
- Inverse FFT
- Signal convolution
- Power-of-2 and general-size FFT algorithms (Bluestein's algorithm)

Sources: [lib/fft.dx:43-127]()

### Image Processing

Support for working with images:

```mermaid
graph TB
    subgraph "Image Processing"
        png["png.dx
        PNG encoding/decoding"]
        
        netpbm["netpbm.dx
        PPM format support"]
        
        make_png["make_png
        Create PNG images"]
        
        imshow["imshow
        Display images in HTML"]
        
        base64["base64_encode
        Image data encoding"]
    end
    
    png --> make_png
    png --> imshow
    png --> base64
    
    netpbm --> parse_p6["parse_p6
    Load PPM images"]
```

Sources: [lib/png.dx:99-143](), [lib/netpbm.dx:1-34]()

## Using the Standard Library

The prelude is automatically loaded with every Dex program, so its functions and types are always available. Other libraries need to be explicitly imported:

```dex
import linalg
import plot
import parser
```

You can then use the functions and types provided by these libraries:

```dex
-- Linear algebra example
matrix = [[1.0, 2.0], [3.0, 4.0]]
inv_matrix = invert matrix

-- Plotting example
xs = for i:(Fin 100). n_to_f $ ordinal i / 100.0
ys = for i:(Fin 100). sin $ xs[i] * 2.0 * pi
plot = xy_plot xs ys
```

Sources: [tests/linalg-tests.dx:9-36](), [lib/plot.dx:103-116]()

---

