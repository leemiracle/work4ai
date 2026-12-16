<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/dex-lang · page 4 Automatic Differentiation · fetched 2026-11-24 -->

# Automatic Differentiation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/brownian_motion.dx](examples/brownian_motion.dx)
- [examples/mandelbrot.dx](examples/mandelbrot.dx)
- [examples/pi.dx](examples/pi.dx)
- [examples/regression.dx](examples/regression.dx)
- [examples/rejection-sampler.dx](examples/rejection-sampler.dx)
- [examples/sierpinski.dx](examples/sierpinski.dx)
- [src/lib/Builder.hs](src/lib/Builder.hs)
- [src/lib/CheapReduction.hs](src/lib/CheapReduction.hs)
- [src/lib/CheckType.hs](src/lib/CheckType.hs)
- [src/lib/Core.hs](src/lib/Core.hs)
- [src/lib/Linearize.hs](src/lib/Linearize.hs)
- [src/lib/Name.hs](src/lib/Name.hs)
- [src/lib/QueryType.hs](src/lib/QueryType.hs)
- [src/lib/Serialize.hs](src/lib/Serialize.hs)
- [src/lib/Transpose.hs](src/lib/Transpose.hs)
- [src/lib/Types/Core.hs](src/lib/Types/Core.hs)

</details>



Automatic Differentiation (AD) is a core feature of Dex, enabling the computation of derivatives of arbitrary functions. This page explains how Dex implements automatic differentiation through linearization (forward mode) and transposition (reverse mode). For specific applications of AD in neural networks, see [Neural Networks](#10.1).

## Core Concepts

Automatic differentiation in Dex consists of two complementary approaches:

1. **Forward-mode AD** (linearization): Computes derivatives alongside values, efficient for functions with few inputs and many outputs
2. **Reverse-mode AD** (transposition): Computes derivatives backward, efficient for functions with many inputs and few outputs

```mermaid
graph TD
    subgraph "Automatic Differentiation"
        Forward["Forward Mode (Linearize)"]
        Reverse["Reverse Mode (Transpose)"]
        
        Forward -->|"Useful for"| FewParams["Functions with Few Parameters"]
        Reverse -->|"Useful for"| ManyParams["Functions with Many Parameters"]
    end
    
    subgraph "Implementation"
        LinearizeHS["Linearize.hs"]
        TransposeHS["Transpose.hs"]
        
        LinearizeHS --- Forward
        TransposeHS --- Reverse
    end
    
    subgraph "Applications"
        Grad["Gradients for Optimization"]
        ML["Machine Learning Models"]
        Sensitivity["Sensitivity Analysis"]
    end
    
    Forward --> Grad
    Reverse --> ML
    Forward --> Sensitivity
    Reverse --> Sensitivity
```

Sources: [src/lib/Linearize.hs:7-13](), [src/lib/Transpose.hs:7-13]()

## Architecture

The automatic differentiation system integrates tightly with Dex's IR (Intermediate Representation) and type system:

```mermaid
flowchart TD
    subgraph "AD System"
        Linearize["Linearize System"]
        Transpose["Transpose System"]
    end
    
    subgraph "IR System"
        SimpIR["Simplified IR (SimpIR)"]
        SAtom["SAtom (Simplified Atom)"]
        SExpr["SExpr (Simplified Expression)"]
    end
    
    subgraph "Helper Systems"
        Builder["Builder System"]
        QueryType["QueryType System"]
        TangentType["Tangent Type Computation"]
    end
    
    CoreIR["Core IR"] --> SimpIR
    
    Linearize -->|"transforms"| SimpIR
    Transpose -->|"transforms"| SimpIR
    
    Builder <-->|"used by"| Linearize
    Builder <-->|"used by"| Transpose
    
    QueryType <-->|"used by"| Linearize 
    QueryType <-->|"used by"| Transpose
    
    TangentType -->|"computes"| SAtom
    
    Transpose -->|"consulted by"| Linearize
    
    User["User Code"] -->|"applies"| Linearize
    User -->|"applies"| Transpose
```

Sources: [src/lib/Linearize.hs:25-43](), [src/lib/Transpose.hs:25-38](), [src/lib/Builder.hs:825-875]()

## Forward Mode (Linearization)

Forward mode AD, implemented in `Linearize.hs`, computes derivatives by tracking changes through each operation.

### Key Components

1. **PrimalM Monad**: Tracks primal computations with active variables
2. **TangentM Monad**: Computes tangent (derivative) values
3. **WithTangent**: Pairs primal values with tangent computations

```mermaid
flowchart TD
    subgraph "Linearization Process"
        linearize["linearize function"] -->|"calls"| linearizeLambdaApp
        linearizeLambdaApp -->|"processes"| linearizeExpr
        linearizeExpr -->|"calls"| linearizeAtom
        linearizeExpr -->|"calls"| linearizeOp
        linearizeExpr -->|"calls"| linearizeWithDecls
    end
    
    subgraph "Monads and Types"
        PrimalM["PrimalM (Primal computation)"]
        TangentM["TangentM (Tangent computation)"]
        WithTangent["WithTangent (Result type)"]
        
        PrimalM --->|"produces"| WithTangent
        WithTangent --->|"contains"| TangentM
    end
    
    subgraph "Data Structures"
        ActivePrimals["ActivePrimals (Tracked variables)"]
        TangentArgs["TangentArgs (Tangent variables)"]
        
        PrimalM -->|"uses"| ActivePrimals
        TangentM -->|"uses"| TangentArgs
    end
    
    linearize -->|"uses"| PrimalM
    linearize -->|"uses"| TangentM
```

Sources: [src/lib/Linearize.hs:35-97](), [src/lib/Linearize.hs:269-319]()

### Linearization Process

The linearization process walks through the program's IR, transforming each operation to also compute its derivative:

1. **Entry point**: The `linearize` function takes a lambda and an input value
2. **Transformation**: Each operation is transformed to compute both its value and its derivative
3. **Result**: Returns the original result and a function computing the derivative

```
linearize f x → (f(x), f'(x))
```

Sources: [src/lib/Linearize.hs:279-281](), [src/lib/Linearize.hs:310-317]()

### Tangent Type System

Dex computes appropriate tangent types for each value type in the program:

- **Scalar types**: Same type (e.g., Float → Float)
- **Products**: Products of tangent types
- **Tables**: Tables of tangent types
- **Functions**: Specially handled through linearization

The system includes zero elements and addition operations for each tangent space.

Sources: [src/lib/Builder.hs:834-854](), [src/lib/Builder.hs:883-894]()

## Reverse Mode (Transposition)

Reverse mode AD, implemented in `Transpose.hs`, computes derivatives by propagating gradients backward through the computation.

### Key Components

1. **TransposeM Monad**: Tracks and accumulates gradients
2. **TransposeSubstVal**: Represents linear variables and accumulators
3. **Accumulator management**: Central to the transpose algorithm

```mermaid
flowchart TD
    subgraph "Transposition Process"
        transpose["transpose function"] -->|"calls"| runTransposeM
        runTransposeM -->|"processes"| transposeExpr
        transposeExpr -->|"calls"| transposeAtom
        transposeExpr -->|"calls"| transposeOp
        transposeExpr -->|"calls"| transposeWithDecls
    end
    
    subgraph "Monad and Types"
        TransposeM["TransposeM (Transpose computation)"]
        TransposeSubstVal["TransposeSubstVal (Variable representation)"]
        
        TransposeM -->|"uses"| TransposeSubstVal
    end
    
    subgraph "Key Operations"
        withAccumulator["withAccumulator (Create gradient accumulator)"]
        emitCTToRef["emitCTToRef (Add to accumulator)"]
        
        transposeExpr -->|"uses"| withAccumulator
        transposeExpr -->|"uses"| emitCTToRef
    end
    
    transpose -->|"uses"| TransposeM
```

Sources: [src/lib/Transpose.hs:27-80](), [src/lib/Transpose.hs:89-114]()

### Transposition Process

The transposition process walks backward through the program's IR, computing contributions to the gradient:

1. **Entry point**: The `transpose` function takes a lambda and a cotangent (output gradient)
2. **Accumulation**: Gradients are accumulated in reverse order of the original computation
3. **Result**: Returns the gradient with respect to the input

```
transpose f ct → ∇x(ct • f(x))
```

Where `•` represents the dot product and `∇x` is the gradient with respect to x.

Sources: [src/lib/Transpose.hs:27-35](), [src/lib/Transpose.hs:115-146]()

## Integration with the Dex Compiler

Automatic differentiation is integrated into Dex's compiler pipeline:

```mermaid
flowchart LR
    subgraph "Frontend"
        DexSource["Dex Source Code"]
        Parser["Parser"]
        CoreIR["CoreIR"]
    end
    
    subgraph "Middle"
        Simplify["Simplification"]
        SimpIR["SimpIR"]
        Linearize["Linearize.hs"]
        Transpose["Transpose.hs"]
    end
    
    subgraph "Backend"
        Lower["Lowering"]
        ImpIR["ImpIR"]
        LLVM["LLVM Code Generation"]
        Execute["Execution"]
    end
    
    DexSource --> Parser
    Parser --> CoreIR
    CoreIR --> Simplify
    Simplify --> SimpIR
    
    SimpIR --> Linearize
    SimpIR --> Transpose
    Linearize --> SimpIR
    Transpose --> SimpIR
    
    SimpIR --> Lower
    Lower --> ImpIR
    ImpIR --> LLVM
    LLVM --> Execute
```

### Core Components

1. **Linearize.hs**: Implements forward-mode AD
2. **Transpose.hs**: Implements reverse-mode AD
3. **Builder.hs**: Provides utilities for constructing IR during differentiation
4. **QueryType.hs**: Used to query types during differentiation

### Compiler Hooks

AD is integrated into the compiler pipeline at the SimpIR level, allowing differentiation to happen after simplification but before lowering to imperative code.

Sources: [src/lib/Linearize.hs:25-34](), [src/lib/Transpose.hs:25-38]()

## Usage Examples

### Example 1: Basic Differentiation

In this example from regression.dx, we compute the gradient of a function using automatic differentiation:

```
def regress(featurize: (Float) -> d=>Float, xRaw:n=>Float, y:n=>Float) -> d=>Float given (d|Ix, n|Ix) =
  x = map featurize xRaw
  xT = transpose x
  solve (xT ** x) (xT **. y)
```

Here, the `transpose` operation uses AD to compute the transpose of the matrix.

Sources: [examples/regression.dx:45-48]()

### Example 2: Optimization

In the Mandelbrot set example, automatic differentiation is used implicitly to compute derivatives for the update function:

```
def update(c:Complex, z:Complex) -> Complex = c + (z * z)
```

AD enables the computation of derivatives of complex-valued functions without manual implementation.

Sources: [examples/mandelbrot.dx:8-8]()

### Example 3: Monte Carlo Methods

In the Monte Carlo Pi estimation example, differentiation is used to compute sensitivities:

```
def estimatePiAvgVal(key:Key) -> Float =
  x = rand key
  4.0 * sqrt (1.0 - sq x)
```

Sources: [examples/pi.dx:22-24]()

## Advanced Features

### Symbolic Tangents

Dex supports symbolic tangents for types that require custom linearization:

```
symbolicTangentTy :: (EnvReader m, Fallible1 m) => CType n -> m n (CType n)
symbolicTangentZero :: EnvReader m => SType n -> m n (SAtom n)
symbolicTangentNonZero :: EnvReader m => SAtom n -> m n (SAtom n)
```

Sources: [src/lib/Builder.hs:897-913]()

### Caching and Memoization

The transposition system uses caching to avoid recomputing transposed functions:

```
queryTranspositionCache :: EnvReader m => TopFunName n -> m n (Maybe (TopFunName n))
extendTranspositionCache :: (Mut n, TopBuilder m) => TopFunName n -> TopFunName n -> m n ()
```

This is particularly important for efficient AD in larger programs.

Sources: [src/lib/Transpose.hs:150-153](), [src/lib/Builder.hs:280-282]()

---

