<!-- source: DeepWiki mcp.deepwiki.com · repo taichi-dev/taichi · page 2 Core Language Features · fetched 2026-11-17 -->

# Core Language Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/taichi/__init__.py](python/taichi/__init__.py)
- [python/taichi/examples/simulation/mandelbrot_zoom.py](python/taichi/examples/simulation/mandelbrot_zoom.py)
- [python/taichi/lang/__init__.py](python/taichi/lang/__init__.py)
- [python/taichi/lang/ast/ast_transformer.py](python/taichi/lang/ast/ast_transformer.py)
- [python/taichi/lang/common_ops.py](python/taichi/lang/common_ops.py)
- [python/taichi/lang/expr.py](python/taichi/lang/expr.py)
- [python/taichi/lang/impl.py](python/taichi/lang/impl.py)
- [python/taichi/lang/kernel_arguments.py](python/taichi/lang/kernel_arguments.py)
- [python/taichi/lang/kernel_impl.py](python/taichi/lang/kernel_impl.py)
- [python/taichi/lang/matrix.py](python/taichi/lang/matrix.py)
- [python/taichi/lang/misc.py](python/taichi/lang/misc.py)
- [python/taichi/lang/ops.py](python/taichi/lang/ops.py)
- [python/taichi/lang/snode.py](python/taichi/lang/snode.py)
- [python/taichi/lang/struct.py](python/taichi/lang/struct.py)
- [python/taichi/lang/util.py](python/taichi/lang/util.py)
- [python/taichi/math/__init__.py](python/taichi/math/__init__.py)
- [python/taichi/math/_complex.py](python/taichi/math/_complex.py)
- [python/taichi/math/mathimpl.py](python/taichi/math/mathimpl.py)
- [taichi/inc/unary_op.inc.h](taichi/inc/unary_op.inc.h)
- [taichi/ir/expression_ops.h](taichi/ir/expression_ops.h)
- [tests/python/test_api.py](tests/python/test_api.py)
- [tests/python/test_basics.py](tests/python/test_basics.py)
- [tests/python/test_custom_struct.py](tests/python/test_custom_struct.py)
- [tests/python/test_element_wise.py](tests/python/test_element_wise.py)
- [tests/python/test_linalg.py](tests/python/test_linalg.py)
- [tests/python/test_math_module.py](tests/python/test_math_module.py)
- [tests/python/test_scalar_op.py](tests/python/test_scalar_op.py)
- [tests/python/test_ssa.py](tests/python/test_ssa.py)
- [tests/python/test_struct.py](tests/python/test_struct.py)
- [tests/python/test_unary_ops.py](tests/python/test_unary_ops.py)
- [tests/python/test_vector_swizzle.py](tests/python/test_vector_swizzle.py)

</details>



This document provides comprehensive coverage of Taichi's user-facing programming constructs and data types. It explains the fundamental language elements that developers use to write Taichi programs, including data types, expressions, mathematical operations, and control flow constructs.

## Programming Model Overview

Taichi uses a hybrid Python-embedded approach where users write Python code with special decorators to define computations that are compiled and executed efficiently on various hardware targets.

**Core Language Elements Overview**

```mermaid
flowchart TD
    subgraph "Data Types"
        PrimitiveTypes["Primitive Types<br/>i32, f32, u64, etc."]
        CompoundTypes["Compound Types<br/>Matrix, Vector, Struct"]
        FieldTypes["Storage Types<br/>Field, Ndarray"]
    end
    
    subgraph "Programming Constructs"
        Kernels["@ti.kernel<br/>Entry Points"]
        Functions["@ti.func<br/>Reusable Functions"]
        ControlFlow["Control Flow<br/>for, while, if"]
    end
    
    subgraph "Operations"
        Expressions["Expr<br/>Expression System"]
        MathOps["Mathematical Ops<br/>ti.math, ti.linalg"]
        TaichiOps["TaichiOperations<br/>Operator Overloading"]
    end
    
    subgraph "Execution Model"
        PythonScope["Python Scope<br/>Host Code"]
        TaichiScope["Taichi Scope<br/>Device Code"]
    end
    
    PrimitiveTypes --> Expressions
    CompoundTypes --> Expressions
    Expressions --> TaichiOps
    TaichiOps --> MathOps
    
    Kernels --> TaichiScope
    Functions --> TaichiScope
    ControlFlow --> TaichiScope
    
    PythonScope --> Kernels
    TaichiScope --> PythonScope
```

Sources: [python/taichi/lang/__init__.py:1-49](), [python/taichi/__init__.py:1-36](), [python/taichi/lang/impl.py:321-502]()

## Data Types

Taichi provides a comprehensive type system supporting both primitive and compound types, designed for high-performance numerical computation.

### Primitive Types

Taichi supports several categories of primitive data types, all available directly from the top-level `taichi` module:

| Category | Types | Description | Aliases |
|----------|-------|-------------|---------|
| Signed integers | `i8`, `i16`, `i32`, `i64` | 8, 16, 32, and 64-bit signed integers | `int8`, `int16`, `int32`, `int64` |
| Unsigned integers | `u1`, `u8`, `u16`, `u32`, `u64` | 1, 8, 16, 32, and 64-bit unsigned integers | `uint1`, `uint8`, `uint16`, `uint32`, `uint64` |
| Floating-point | `f16`, `f32`, `f64` | 16, 32, and 64-bit floating-point numbers | `float16`, `float32`, `float64` |

**Default Type Configuration**

The runtime maintains default types for integers and floating-point numbers, configured via `ti.init()`:

```python
ti.init(default_fp=ti.f32, default_ip=ti.i32)
```

The `PyTaichi` runtime class manages these defaults:

```python
# From PyTaichi.__init__()
self.default_fp = f32
self.default_ip = i32  
self.default_up = u32
```

Sources: [python/taichi/__init__.py:10-11](), [python/taichi/lang/impl.py:333-384](), [python/taichi/types/primitive_types.py]()

### Matrix and Vector Types

The `Matrix` class provides 2D rectangular arrays with scalar entries, while `Vector` is a specialized single-column matrix:

**Matrix Class Structure**

```mermaid
classDiagram
    class Matrix {
        +n: int
        +m: int
        +ndim: int
        +entries: ndarray
        +__init__(arr, dt)
        +cast(dtype)
        +transpose()
        +inverse()
        +determinant()
        +norm()
        +normalized()
    }
    
    class Vector {
        +cross(other)
        +dot(other)
        +normalized()
    }
    
    class TaichiOperations {
        +__add__(other)
        +__mul__(other)
        +__matmul__(other)
        +__getitem__(key)
    }
    
    Matrix --|> TaichiOperations
    Vector --|> Matrix
```

**Key Matrix Operations:**
- Element access: `matrix[i, j]` or `vector[i]`
- Matrix multiplication: `A @ B` 
- Element-wise operations: `A + B`, `A * B`
- Linear algebra: `A.transpose()`, `A.inverse()`, `A.determinant()`
- Vector operations: `v.norm()`, `v.normalized()`, `v.cross(w)`

**Static Construction Methods:**
- `ti.Matrix.zero(dt, n, m)` - Zero-filled matrix
- `ti.Matrix.one(dt, n, m)` - One-filled matrix  
- `ti.Matrix.identity(dt, n)` - Identity matrix
- `ti.Matrix.unit(n, i, dt)` - Unit vector

Sources: [python/taichi/lang/matrix.py:204-797](), [python/taichi/lang/common_ops.py:7-227]()

### Struct Types

The `Struct` class provides dictionary-like data structures for organizing related data:

**Struct Features:**
- Dictionary-like member access: `struct.member` or `struct['member']`
- Support for nested structures and methods
- Conversion to/from Python dictionaries
- Field creation for arrays of structs

**Basic Usage:**
```python
# Creating a struct
point = ti.Struct(x=1.0, y=2.0, z=3.0)

# Accessing members  
pos_x = point.x
point['y'] = 4.0

# Nested structs
sphere = ti.Struct(center=point, radius=1.0)
```

**Struct Implementation:**

```mermaid
classDiagram
    class Struct {
        -__entries: dict
        -__methods: dict
        +keys: list
        +items: dict_items
        +__init__(*args, **kwargs)
        +__getitem__(key)
        +__setitem__(key, value)
        +to_dict()
    }
    
    class StructType {
        +members: dict
        +methods: dict
        +field(shape, layout)
        +from_taichi_object(obj)
    }
    
    Struct --> StructType : "creates type"
```

Sources: [python/taichi/lang/struct.py:22-228](), [python/taichi/lang/struct.py:229-500]()

### Template and Reference Types

Taichi provides special type annotations for advanced use cases:

**Template Types:**
- `ti.template()` - For generic programming, allows any type to be passed
- Used for kernel parameters that can accept different types
- Enables compile-time specialization

**Reference Types:**
- `ti.types.RefType` - Creates references to memory locations
- Enables pass-by-reference semantics in functions
- Useful for functions that modify their arguments

Sources: [python/taichi/lang/kernel_impl.py:216-217](), [python/taichi/types/primitive_types.py]()

## Expressions and Operations

### Expression System

The `Expr` class represents all expressions in Taichi, serving as a wrapper around C++ expression objects with automatic type checking:

**Expression Class Architecture**

```mermaid
classDiagram
    class Expr {
        +ptr: C++Expr
        +dbg_info: DebugInfo
        +ptr_type_checked: bool
        +__init__(args, dbg_info, dtype)
        +is_tensor(): bool
        +is_struct(): bool
        +get_shape(): tuple
    }
    
    class TaichiOperations {
        +__add__(other)
        +__sub__(other)
        +__mul__(other)
        +__truediv__(other)
        +__eq__(other)
        +__lt__(other)
        +__and__(other)
    }
    
    class make_constant_expr {
        +make_constant_expr(val, dtype)
        +_check_in_range(npty, val)
        +_clamp_unsigned_to_range(npty, val)
    }
    
    Expr --|> TaichiOperations
    Expr --> make_constant_expr : "uses for constants"
```

**Expression Construction:**
- Constants: `Expr(42)`, `Expr(3.14)`
- From variables: `Expr(field[i, j])`
- From operations: `Expr(a + b)` 
- Matrix expressions: `Expr(matrix.to_list())`

Sources: [python/taichi/lang/expr.py:12-83](), [python/taichi/lang/expr.py:102-131]()

### Operator System

Taichi implements a comprehensive operator system through the `TaichiOperations` base class and specific operation functions:

**Operator Categories**

| Category | Operators | Implementation |
|----------|-----------|----------------|
| Arithmetic | `+`, `-`, `*`, `/`, `//`, `%`, `**` | `ops.add`, `ops.sub`, `ops.mul`, etc. |
| Comparison | `==`, `!=`, `<`, `>`, `<=`, `>=` | `ops.cmp_eq`, `ops.cmp_lt`, etc. |
| Bitwise | `&`, `\|`, `^`, `<<`, `>>`, `~` | `ops.bit_and`, `ops.bit_or`, etc. |
| Assignment | `+=`, `-=`, `*=`, `/=` | `ops.atomic_add`, writeback operations |

**Operation Implementation Pattern:**

```mermaid
flowchart LR
    UserCode["a + b"]
    TaichiOps["TaichiOperations.__add__"]
    OpFunction["ops.add(a, b)"]
    BinaryOp["_binary_operation"]
    CppExpr["C++ expression creation"]
    
    UserCode --> TaichiOps
    TaichiOps --> OpFunction  
    OpFunction --> BinaryOp
    BinaryOp --> CppExpr
```

**Special Operations:**
- `ti.cast(obj, dtype)` - Explicit type conversion
- `ti.bit_cast(obj, dtype)` - Bitwise reinterpretation
- Atomic operations: `ti.atomic_add`, `ti.atomic_max`, etc.
- Mathematical functions: `ti.sin`, `ti.cos`, `ti.sqrt`, etc.

Sources: [python/taichi/lang/common_ops.py:7-227](), [python/taichi/lang/ops.py:48-1050]()

### Mathematical Operations

Taichi provides extensive mathematical operations through the `ti.math` module and built-in functions:

**Core Math Functions:**

```mermaid
mindmap
  root)Math Operations(
    Basic
      sin, cos, tan
      asin, acos, atan2
      exp, log, sqrt
      abs, floor, ceil, round
    Advanced
      pow, rsqrt, frexp
      degrees, radians
      clamp, mix, step
    Vector/Matrix
      cross, dot
      normalize, length
      determinant, inverse
      transpose, trace
    Constants
      pi, e, inf, nan
```

**Vector and Matrix Operations:**
- Vector creation: `ti.math.vec2`, `ti.math.vec3`, `ti.math.vec4`
- Matrix creation: `ti.math.mat2`, `ti.math.mat3`, `ti.math.mat4`
- Cross product: `v1.cross(v2)`  
- Dot product: `v1.dot(v2)`
- Matrix multiplication: `A @ B` or `ti.math.matmul(A, B)`

**Type-Generic Operations:**
Many operations work element-wise on both scalars and compound types:
```python
# Works with scalars
result = ti.sin(0.5)

# Works with vectors/matrices  
vec_result = ti.sin(ti.math.vec3(0.1, 0.2, 0.3))
```

Sources: [python/taichi/math/mathimpl.py:1-635](), [python/taichi/lang/ops.py:175-1050]()

## Programming Constructs

### Kernels and Functions

Taichi provides three types of callable constructs for organizing code:

**Function Types and Their Uses**

```mermaid
flowchart TD
    subgraph "Callable Types"
        Kernel["@ti.kernel<br/>Entry Points"]
        Function["@ti.func<br/>Inlined Functions"] 
        RealFunction["@ti.real_func<br/>Compiled Functions"]
        PyFunction["@ti.pyfunc<br/>Hybrid Functions"]
    end
    
    subgraph "Execution Context"
        PythonScope["Python Scope<br/>Host execution"]
        TaichiScope["Taichi Scope<br/>Device execution"]
    end
    
    subgraph "Compilation"
        JITCompile["JIT Compilation"]
        Inline["Function Inlining"]
        Template["Template Instantiation"]
    end
    
    PythonScope --> Kernel
    Kernel --> TaichiScope
    TaichiScope --> Function
    TaichiScope --> RealFunction
    
    Kernel --> JITCompile
    Function --> Inline
    RealFunction --> JITCompile
    PyFunction --> Template
```

**@ti.kernel - Entry Points:**
- Called from Python scope
- Can have arguments and return values
- JIT compiled per argument signature
- Cannot be called from other kernels

**@ti.func - Inlined Functions:**
- Only callable within Taichi scope
- Always inlined at call site
- No function call overhead
- Support template parameters

**@ti.real_func - Compiled Functions:**
- Generate actual function calls
- Support recursion and function pointers
- Higher compilation overhead
- Cannot be used in gradient computation

**@ti.pyfunc - Hybrid Functions:**
- Can be called from both Python and Taichi scope
- Executes as Python when called from Python
- Gets compiled when called from Taichi scope

Sources: [python/taichi/lang/kernel_impl.py:54-93](), [python/taichi/lang/kernel_impl.py:200-374]()

### Kernel and Function Implementation

**Kernel Class Structure:**

```mermaid
classDiagram
    class Kernel {
        +func: function
        +kernel_counter: int
        +autodiff_mode: AutodiffMode
        +arguments: list
        +template_slot_locations: list
        +compiled_kernels: dict
        +__call__(*args, **kwargs)
        +extract_arguments()
    }
    
    class Func {
        +func: function
        +func_id: int
        +compiled: dict
        +is_real_function: bool
        +arguments: list
        +taichi_functions: dict
        +__call__(*args, **kwargs)
        +do_compile(key, args, arg_features)
    }
    
    class TaichiCallableTemplateMapper {
        +arguments: list
        +template_slot_locations: list
        +mapping: dict
        +lookup(args)
        +extract_arg(arg, anno, arg_name)
    }
    
    Kernel --> TaichiCallableTemplateMapper : "uses for templating"
    Func --> TaichiCallableTemplateMapper : "uses for templating"
```

**Argument Processing:**
Both kernels and functions support typed arguments with template specialization:

```python
# Template arguments use ti.template()
@ti.kernel
def process_field(field: ti.template(), multiplier: ti.f32):
    for I in ti.grouped(field):
        field[I] *= multiplier

# Typed arguments  
@ti.kernel  
def compute(n: ti.i32, dt: ti.f32) -> ti.f32:
    result = 0.0
    for i in range(n):
        result += dt * i
    return result
```

Sources: [python/taichi/lang/kernel_impl.py:533-861](), [python/taichi/lang/kernel_impl.py:376-516]()

## Control Flow

Taichi supports standard control flow constructs with some specialized extensions for parallel programming.

### Conditional Statements

Standard Python if-elif-else statements work within Taichi kernels and functions:

```python
@ti.kernel
def conditional_example(x: ti.f32) -> ti.f32:
    if x > 0:
        result = ti.sqrt(x)
    elif x == 0:
        result = 0.0
    else:
        result = -ti.sqrt(-x)
    return result
```

**Static Conditionals:**
For compile-time branching, use `ti.static()`:

```python
@ti.kernel
def static_conditional():
    if ti.static(some_compile_time_constant):
        # This branch is eliminated at compile time if condition is False
        expensive_computation()
```

### Loop Constructs

Taichi provides several loop types optimized for different use cases:

**Loop Types and Usage**

```mermaid
flowchart TD
    subgraph "Loop Types"
        RangeFor["Range Loops<br/>for i in range(n)"]
        NdrangeFor["Ndrange Loops<br/>for i, j in ti.ndrange(n, m)"]
        FieldFor["Field Loops<br/>for i, j in field"]
        GroupedFor["Grouped Loops<br/>for I in ti.grouped(field)"]
        WhileLoop["While Loops<br/>while condition"]
    end
    
    subgraph "Execution Model"
        Serial["Serial Execution"]
        Parallel["Parallel Execution"]
        StructFor["Struct-for Optimization"]
    end
    
    subgraph "Iteration Pattern"
        Linear["Linear Iteration"]
        MultiDim["Multi-dimensional"]
        Sparse["Sparse Iteration"]
    end
    
    RangeFor --> Parallel
    NdrangeFor --> Parallel
    FieldFor --> StructFor
    GroupedFor --> StructFor
    WhileLoop --> Serial
    
    RangeFor --> Linear
    NdrangeFor --> MultiDim
    FieldFor --> Sparse
    GroupedFor --> Sparse
```

**1. Range Loops - Serial/Parallel Iteration:**
```python
# Serial execution
for i in range(n):
    # Sequential execution
    
# Parallel execution (automatic)
@ti.kernel
def parallel_range():
    for i in range(1000):  # Automatically parallelized
        result[i] = compute(i)
```

**2. Ndrange Loops - Multi-dimensional Parallel:**
```python
# 2D iteration
for i, j in ti.ndrange(width, height):
    image[i, j] = process_pixel(i, j)

# 3D iteration with different bounds  
for i, j, k in ti.ndrange((0, nx), (0, ny), (0, nz)):
    field[i, j, k] = compute_3d(i, j, k)
```

**3. Field Loops - Struct-for Optimization:**
```python
# Iterate over active elements in field
for i, j in field:
    field[i, j] += 1.0

# Grouped access for convenience
for I in ti.grouped(field):
    field[I] *= 2.0
```

**4. Loop Configuration:**
Advanced loops support configuration options:

```python
@ti.kernel
def configured_loop():
    for i in range(n):
        ti.loop_config(serialize=True)  # Force serial execution
        # Loop body
```

Sources: [python/taichi/lang/ast/ast_transformer.py:1047-1180](), [python/taichi/lang/_ndrange.py](), [python/taichi/lang/impl.py:121-137]()

### Advanced Control Flow

**Break and Continue:**
Supported within loops with some restrictions:

```python
@ti.kernel
def break_continue_example():
    for i in range(100):
        if i % 2 == 0:
            continue
        if i > 50:
            break
        process(i)
```

**Static Control Flow:**
For compile-time control flow using `ti.static()`:

```python
@ti.kernel  
def static_unroll():
    for i in ti.static(range(4)):  # Unrolled at compile time
        # Loop body duplicated 4 times
        process_component(i)
```

**Assertions:**
Runtime and compile-time assertions:

```python
@ti.kernel
def with_assertions(x: ti.f32):
    ti.static_assert(x > 0, "x must be positive")  # Compile-time
    assert x < 100, "x too large"  # Runtime
```

Sources: [python/taichi/lang/ast/ast_transformer.py:967-1046](), [python/taichi/lang/impl.py:520-553]()

## Scoping and Execution Model

Taichi operates with two distinct execution contexts, each with different capabilities and restrictions.

### Python Scope vs Taichi Scope

**Scope Distinction and Interactions**

```mermaid
flowchart TB
    subgraph "Python Scope - Host Execution"
        PythonCode["Python Code<br/>Regular Python"]
        LibraryImports["Library Imports<br/>numpy, matplotlib, etc."]
        FieldCreation["Field Creation<br/>ti.field(), ti.ndarray()"]
        KernelCall["Kernel Invocation<br/>kernel()"]
        DataVis["Data Visualization<br/>field.to_numpy()"]
    end
    
    subgraph "Taichi Scope - Device Execution"  
        KernelCode["@ti.kernel<br/>Entry Point"]
        FuncCode["@ti.func<br/>Helper Functions"]
        FieldAccess["Field Access<br/>field[i, j]"]
        ParallelLoops["Parallel Loops<br/>for i in range(n)"]
        MathOps["Math Operations<br/>ti.sin(), ti.cos()"]
    end
    
    subgraph "Runtime System"
        PyTaichiRuntime["PyTaichi Runtime<br/>impl.get_runtime()"]
        CompilationCache["Compilation Cache<br/>compiled_kernels"]
        TypeSystem["Type System<br/>expr_init(), type checking"]
    end
    
    PythonCode --> FieldCreation
    FieldCreation --> PyTaichiRuntime
    PythonCode --> KernelCall
    KernelCall --> KernelCode
    
    KernelCode --> FuncCode
    KernelCode --> FieldAccess
    KernelCode --> ParallelLoops
    KernelCode --> MathOps
    
    KernelCode --> CompilationCache
    FuncCode --> TypeSystem
    
    KernelCode --> DataVis
    DataVis --> PythonCode
```

**Python Scope Characteristics:**
- Full Python language support
- Library imports and standard Python operations
- Field and ndarray creation/initialization
- Kernel invocation and data visualization
- No performance optimization or compilation

**Taichi Scope Characteristics:**
- JIT compiled for target hardware
- Restricted Python subset
- Parallel execution by default
- Type checking and optimization
- No arbitrary Python function calls

**Scope Detection and Enforcement:**

The runtime tracks the current execution context:

```python
class PyTaichi:
    def __init__(self):
        self.inside_kernel = False
        self.compiling_callable = None
        # Other initialization...

def inside_kernel():
    return pytaichi.inside_kernel
```

Functions enforce scope restrictions:

```python
def __call__(self, *args, **kwargs):
    if not impl.inside_kernel():
        if not self.pyfunc:
            raise TaichiSyntaxError("Taichi functions cannot be called from Python-scope.")
        return self.func(*args)
    # Handle Taichi scope execution...
```

Sources: [python/taichi/lang/impl.py:321-556](), [python/taichi/lang/kernel_impl.py:222-251]()

### Variable Initialization and Expression Handling

**Expression Initialization System:**

The `expr_init()` function handles initialization of variables and expressions in Taichi scope:

```python
@taichi_scope  
def expr_init(rhs):
    if rhs is None:
        return Expr(get_runtime().compiling_callable.ast_builder()
                   .expr_alloca(_ti_core.DebugInfo(get_runtime().get_current_src_info())))
    if isinstance(rhs, Matrix) and (hasattr(rhs, "_DIM")):
        return Matrix(*rhs.to_list(), ndim=rhs.ndim)
    if isinstance(rhs, Matrix):
        return make_matrix(rhs.to_list())
    # Handle other types...
    return Expr(get_runtime().compiling_callable.ast_builder()
               .expr_var(Expr(rhs).ptr, _ti_core.DebugInfo(get_runtime().get_current_src_info())))
```

**Special Scope Functions:**
- `ti.static()` - Forces compile-time evaluation
- `ti.static_print()` - Compile-time printing  
- `ti.static_assert()` - Compile-time assertions

These functions enable metaprogramming within the Taichi scope:

```python
@ti.kernel
def metaprogramming_example():
    ti.static_print("This prints at compile time")
    
    for i in ti.static(range(4)):  # Unrolled loop
        process_component(i)
        
    ti.static_assert(BUFFER_SIZE > 0, "Buffer size must be positive")
```

Sources: [python/taichi/lang/impl.py:74-118](), [python/taichi/lang/impl.py:520-553]()

## AST Transformation and Code Analysis

### AST Processing Pipeline

Taichi processes Python code through a sophisticated AST transformation system that converts Python syntax into Taichi's internal representation:

**AST Transformation Flow**

```mermaid
flowchart TD
    subgraph "Python AST Processing"
        PythonAST["Python AST<br/>ast.parse()"]
        ASTTransformer["ASTTransformer<br/>AST visitor pattern"]
        BuilderContext["BuilderContext<br/>Variable scoping"]
    end
    
    subgraph "Node Processing"
        BuildName["build_Name<br/>Variable resolution"]
        BuildCall["build_Call<br/>Function calls"] 
        BuildAssign["build_Assign<br/>Variable assignment"]
        BuildSubscript["build_Subscript<br/>Array indexing"]
        BuildFor["build_For<br/>Loop constructs"]
    end
    
    subgraph "Expression Generation"
        ExprCreation["Expr creation<br/>C++ expression objects"]
        TypeChecking["Type checking<br/>Runtime type validation"]
        IRGeneration["IR generation<br/>Frontend IR nodes"]
    end
    
    PythonAST --> ASTTransformer
    ASTTransformer --> BuilderContext
    
    ASTTransformer --> BuildName
    ASTTransformer --> BuildCall
    ASTTransformer --> BuildAssign
    ASTTransformer --> BuildSubscript
    ASTTransformer --> BuildFor
    
    BuildName --> ExprCreation
    BuildCall --> ExprCreation
    BuildAssign --> ExprCreation
    BuildSubscript --> IRGeneration
    BuildFor --> IRGeneration
    
    ExprCreation --> TypeChecking
    TypeChecking --> IRGeneration
```

**Key AST Node Handlers:**

The `ASTTransformer` class provides static methods for handling different AST node types:

```python
class ASTTransformer(Builder):
    @staticmethod  
    def build_Name(ctx, node):
        # Variable name resolution
        node.ptr = ctx.get_var_by_name(node.id)
        
    @staticmethod
    def build_Call(ctx, node):
        # Function call processing
        # Handles ti.func calls, built-ins, type conversions
        
    @staticmethod  
    def build_Assign(ctx, node):
        # Assignment statement processing
        # Supports tuple unpacking, static assignment
        
    @staticmethod
    def build_Subscript(ctx, node):
        # Array/field indexing
        # Handles field[i,j], matrix[i], slicing
```

**Variable Scoping and Context:**

The transformation process maintains variable scopes and context information:

```python
class ASTTransformerContext:
    def __init__(self, excluded_parameters=(), is_kernel=True, 
                 func=None, arg_features=None, global_vars=None):
        self.excluded_parameters = excluded_parameters
        self.is_kernel = is_kernel
        self.func = func
        self.global_vars = global_vars or {}
        # Scoping and variable management...
```

Sources: [python/taichi/lang/ast/ast_transformer.py:69-1300](), [python/taichi/lang/ast/ast_transformer_utils.py]()

## Summary

Taichi's core language features provide a powerful and flexible foundation for high-performance numerical computation. The language seamlessly integrates with Python while enabling efficient compilation to various hardware targets. Key features include:

1. A rich type system with primitive and compound types
2. Expression and operator system with static type checking
3. Kernels and functions for code organization and reuse
4. Control flow constructs like if statements and loops
5. A sophisticated compilation pipeline that transforms Python code to efficient machine code

These features enable Taichi to combine the ease of use of Python with the performance of low-level languages, making it suitable for a wide range of applications in computer graphics, scientific computing, and machine learning.

Sources: [python/taichi/lang/impl.py](), [python/taichi/lang/kernel_impl.py](), [taichi/ir/frontend_ir.h](), [taichi/transforms/compile_to_offloads.cpp]()

---

