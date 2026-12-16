<!-- source: DeepWiki mcp.deepwiki.com · repo PaddlePaddle/Paddle · extra page Python Tensor API · fetched 2026-11-19 -->

# Python Tensor API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [paddle/fluid/pybind/eager_math_op_patch.cc](paddle/fluid/pybind/eager_math_op_patch.cc)
- [paddle/fluid/pybind/exception.h](paddle/fluid/pybind/exception.h)
- [python/CMakeLists.txt](python/CMakeLists.txt)
- [python/paddle/__init__.py](python/paddle/__init__.py)
- [python/paddle/base/dygraph/math_op_patch.py](python/paddle/base/dygraph/math_op_patch.py)
- [python/paddle/base/dygraph/tensor_patch_methods.py](python/paddle/base/dygraph/tensor_patch_methods.py)
- [python/paddle/base/layers/math_op_patch.py](python/paddle/base/layers/math_op_patch.py)
- [python/paddle/linalg.py](python/paddle/linalg.py)
- [python/paddle/pir/math_op_patch.py](python/paddle/pir/math_op_patch.py)
- [python/paddle/tensor/__init__.py](python/paddle/tensor/__init__.py)
- [python/paddle/tensor/creation.py](python/paddle/tensor/creation.py)
- [python/paddle/tensor/linalg.py](python/paddle/tensor/linalg.py)
- [python/paddle/tensor/logic.py](python/paddle/tensor/logic.py)
- [python/paddle/tensor/manipulation.py](python/paddle/tensor/manipulation.py)
- [python/paddle/tensor/math.py](python/paddle/tensor/math.py)
- [python/paddle/tensor/random.py](python/paddle/tensor/random.py)
- [python/paddle/tensor/search.py](python/paddle/tensor/search.py)
- [python/paddle/tensor/tensor.prototype.pyi](python/paddle/tensor/tensor.prototype.pyi)
- [python/paddle/tensor/to_string.py](python/paddle/tensor/to_string.py)
- [python/paddle/utils/decorator_utils.py](python/paddle/utils/decorator_utils.py)
- [test/dygraph_to_static/test_tensor_attr_consistency.py](test/dygraph_to_static/test_tensor_attr_consistency.py)
- [test/legacy_test/test_eager_tensor.py](test/legacy_test/test_eager_tensor.py)
- [test/legacy_test/test_math_op_patch.py](test/legacy_test/test_math_op_patch.py)
- [test/legacy_test/test_math_op_patch_pir.py](test/legacy_test/test_math_op_patch_pir.py)
- [test/legacy_test/test_math_op_patch_var_base.py](test/legacy_test/test_math_op_patch_var_base.py)
- [test/legacy_test/test_tensor_requires_grad.py](test/legacy_test/test_tensor_requires_grad.py)
- [tools/gen_tensor_stub.py](tools/gen_tensor_stub.py)

</details>



## Purpose and Scope

This document describes the Python Tensor API in PaddlePaddle, which provides the user-facing interface for creating, manipulating, and performing operations on tensors. The Tensor API is the primary way users interact with numerical data in PaddlePaddle for both training and inference.

**Scope**: This page covers the Python-level tensor operations exposed through `paddle.tensor.*` modules and methods on the `paddle.Tensor` class. For information about the underlying C++ tensor implementation and eager execution system, see [2.2.2](#2.2.2). For information about PIR (Program Intermediate Representation), see [2.3](#2.3).

---

## API Organization

The Python Tensor API is organized into several functional modules under `paddle.tensor`:

```mermaid
graph TB
    TensorAPI["paddle.Tensor API"]
    
    subgraph "Function Modules"
        Creation["paddle.tensor.creation<br/>zeros, ones, arange, linspace"]
        Manipulation["paddle.tensor.manipulation<br/>cast, reshape, transpose, slice"]
        Math["paddle.tensor.math<br/>add, multiply, pow, log"]
        Linalg["paddle.tensor.linalg<br/>matmul, dot, transpose"]
        Logic["paddle.tensor.logic<br/>equal, greater_than, logical_and"]
        Search["paddle.tensor.search<br/>argsort, argmax, topk"]
        Random["paddle.tensor.random<br/>rand, randn, randint"]
        Stat["paddle.tensor.stat<br/>mean, median, std"]
    end
    
    subgraph "Tensor Methods"
        TensorMethods["Patched Methods<br/>x.reshape(), x.T, x.numpy()"]
        MagicMethods["Operator Overloads<br/>__add__, __mul__, __getitem__"]
    end
    
    subgraph "C++ Backend"
        COps["_C_ops module<br/>C++ operator bindings"]
        EagerTensor["core.eager.Tensor<br/>C++ tensor implementation"]
    end
    
    TensorAPI --> Creation
    TensorAPI --> Manipulation
    TensorAPI --> Math
    TensorAPI --> Linalg
    TensorAPI --> Logic
    TensorAPI --> Search
    TensorAPI --> Random
    TensorAPI --> Stat
    
    TensorAPI --> TensorMethods
    TensorAPI --> MagicMethods
    
    Creation --> COps
    Manipulation --> COps
    Math --> COps
    TensorMethods --> COps
    MagicMethods --> COps
    
    COps --> EagerTensor
```

**Sources**: [python/paddle/tensor/__init__.py:1-800](), [python/paddle/__init__.py:176-221]()

---

## Tensor Creation API

The creation API provides functions to construct new tensors with various initialization patterns. These are implemented in `paddle.tensor.creation`.

### Core Creation Functions

| Function | Description | Key Parameters |
|----------|-------------|----------------|
| `zeros()` | Create tensor filled with zeros | shape, dtype, device |
| `ones()` | Create tensor filled with ones | shape, dtype, device |
| `empty()` | Create uninitialized tensor | shape, dtype, device |
| `full()` | Create tensor filled with value | shape, fill_value, dtype |
| `arange()` | Create range of values | start, end, step, dtype |
| `linspace()` | Create linearly spaced values | start, stop, num, dtype |
| `eye()` | Create identity matrix | num_rows, num_columns, dtype |
| `to_tensor()` | Convert data to tensor | data, dtype, place, stop_gradient |

```mermaid
graph LR
    subgraph "User Input"
        Data["numpy array<br/>list<br/>scalar"]
        Params["shape, dtype<br/>device, requires_grad"]
    end
    
    subgraph "Creation Functions"
        ToTensor["to_tensor()"]
        Zeros["zeros()"]
        Ones["ones()"]
        Arange["arange()"]
        Linspace["linspace()"]
        Full["full()"]
    end
    
    subgraph "Internal Processing"
        ConvertDtype["convert_np_dtype_to_dtype_()"]
        GetPlace["_get_paddle_place()"]
        FillConstant["fill_constant()<br/>C++ operator"]
    end
    
    subgraph "Output"
        Tensor["paddle.Tensor"]
    end
    
    Data --> ToTensor
    Params --> Zeros
    Params --> Ones
    Params --> Arange
    Params --> Linspace
    Params --> Full
    
    ToTensor --> ConvertDtype
    Zeros --> FillConstant
    Ones --> FillConstant
    Arange --> FillConstant
    Linspace --> ConvertDtype
    Full --> FillConstant
    
    ConvertDtype --> GetPlace
    GetPlace --> Tensor
    FillConstant --> Tensor
```

### Implementation Example: linspace

The `linspace()` function demonstrates parameter handling and device placement:

[python/paddle/tensor/creation.py:323-543]()

Key features:
- **Parameter aliasing**: `stop` can be `end`, `num` can be `steps` via `@param_two_alias` decorator
- **Device handling**: Supports `device` parameter for placement on CPU/GPU
- **Dynamic/Static dispatch**: Different code paths for `in_dynamic_mode()` vs `in_pir_mode()`
- **Type conversion**: Uses `convert_np_dtype_to_dtype_()` for dtype handling
- **Gradient control**: `requires_grad` parameter to enable/disable gradient computation

**Sources**: [python/paddle/tensor/creation.py:323-543](), [python/paddle/utils/decorator_utils.py:207-224]()

---

## Tensor Manipulation API

The manipulation API provides functions to change tensor shape, layout, and data organization without modifying values.

### Key Manipulation Operations

| Operation | Function | Description |
|-----------|----------|-------------|
| Shape | `reshape()`, `flatten()`, `squeeze()`, `unsqueeze()` | Change tensor dimensions |
| Ordering | `transpose()`, `permute()`, `moveaxis()` | Reorder dimensions |
| Slicing | `slice()`, `narrow()`, `split()`, `chunk()` | Extract subtensors |
| Joining | `concat()`, `stack()`, `tile()` | Combine tensors |
| Indexing | `gather()`, `scatter()`, `index_select()` | Advanced indexing |
| Type | `cast()`, `as_complex()`, `as_real()` | Type conversions |

```mermaid
graph TB
    subgraph "Shape Operations"
        Reshape["reshape(x, shape)"]
        Flatten["flatten(x, start_axis, stop_axis)"]
        Squeeze["squeeze(x, axis)"]
        Unsqueeze["unsqueeze(x, axis)"]
    end
    
    subgraph "Ordering Operations"
        Transpose["transpose(x, perm)"]
        Permute["permute(x, dims)"]
        Flip["flip(x, axis)"]
    end
    
    subgraph "Slicing Operations"
        Slice["slice(x, axes, starts, ends)"]
        Narrow["narrow(x, dim, start, length)"]
        Split["split(x, num_or_sections)"]
    end
    
    subgraph "Joining Operations"
        Concat["concat(tensors, axis)"]
        Stack["stack(tensors, axis)"]
        Tile["tile(x, repeat_times)"]
    end
    
    subgraph "C++ Operators"
        COpsReshape["_C_ops.reshape()"]
        COpsTranspose["_C_ops.transpose()"]
        COpsSlice["_C_ops.slice()"]
        COpsConcat["_C_ops.concat()"]
    end
    
    Reshape --> COpsReshape
    Transpose --> COpsTranspose
    Slice --> COpsSlice
    Concat --> COpsConcat
```

### Implementation: cast

Type conversion is a fundamental operation:

[python/paddle/tensor/manipulation.py:217-301]()

The `cast()` function:
1. Converts dtype using `convert_np_dtype_to_dtype_()`
2. In dynamic mode, calls `_C_ops.cast(x, dtype)`
3. In static mode, creates LayerHelper and appends cast op
4. Validates input dtype against supported types
5. Preserves `stop_gradient` attribute

### Implementation: slice

The `slice()` operation extracts subtensors along specified axes:

[python/paddle/tensor/manipulation.py:316-536]()

Key features:
- **Multi-axis slicing**: Takes `axes`, `starts`, `ends` lists
- **Tensor indices**: Supports `starts`/`ends` as Tensor or list
- **Negative indexing**: Handles negative indices for reverse indexing
- **Infer flags**: Tracks which dimensions have static vs dynamic sizes

**Sources**: [python/paddle/tensor/manipulation.py:217-536]()

---

## Mathematical Operations API

The math API provides element-wise and reduction operations on tensors.

### Operation Categories

```mermaid
graph TB
    MathOps["Mathematical Operations"]
    
    subgraph "Element-wise Binary"
        Add["add(x, y)<br/>+"]
        Subtract["subtract(x, y)<br/>-"]
        Multiply["multiply(x, y)<br/>*"]
        Divide["divide(x, y)<br/>/"]
        Pow["pow(x, y)<br/>**"]
    end
    
    subgraph "Element-wise Unary"
        Exp["exp(x)"]
        Log["log(x)"]
        Sqrt["sqrt(x)"]
        Sin["sin(x)"]
        Abs["abs(x)"]
    end
    
    subgraph "Reduction Operations"
        Sum["sum(x, axis, keepdim)"]
        Mean["mean(x, axis, keepdim)"]
        Max["max(x, axis, keepdim)"]
        Min["min(x, axis, keepdim)"]
    end
    
    subgraph "Comparison Operations"
        Equal["equal(x, y)"]
        GreaterThan["greater_than(x, y)"]
        LessThan["less_than(x, y)"]
    end
    
    MathOps --> Add
    MathOps --> Subtract
    MathOps --> Multiply
    MathOps --> Divide
    MathOps --> Exp
    MathOps --> Log
    MathOps --> Sum
    MathOps --> Equal
```

### Binary Operations with Broadcasting

Binary operations like `add()` support broadcasting and parameter aliasing:

[python/paddle/tensor/math.py:686-781]()

Key features:
- **Parameter aliases**: `x` can be `input`, `y` can be `other` via `@param_two_alias`
- **Broadcasting**: Automatically broadcasts shapes
- **Alpha scaling**: Supports `alpha` parameter for scaled addition: `x + alpha * y`
- **Output tensor**: Optional `out` parameter for in-place result
- **Dynamic dispatch**: Uses `_C_ops.add()` in dynamic mode

### Reduction Operations

Reduction operations aggregate values along specified dimensions:

[python/paddle/tensor/math.py:149-182]()

The `_get_reduce_axis()` helper:
- Normalizes axis parameter (int, list, tuple, range)
- Determines if reducing all dimensions (`reduce_all=True`)
- Returns normalized axis list and reduce_all flag

**Sources**: [python/paddle/tensor/math.py:149-781]()

---

## Linear Algebra API

The linalg API provides matrix operations and decompositions.

### Core Linear Algebra Operations

| Category | Functions |
|----------|-----------|
| Matrix Products | `matmul()`, `mm()`, `bmm()`, `dot()`, `mv()` |
| Decompositions | `svd()`, `qr()`, `eig()`, `cholesky()` |
| Norms | `norm()`, `vector_norm()` |
| Solvers | `solve()`, `lstsq()`, `pinv()` |
| Utilities | `transpose()`, `diagonal()`, `trace()` |

```mermaid
graph TB
    subgraph "Matrix Products"
        Matmul["matmul(x, y)<br/>General matrix multiplication"]
        BMM["bmm(x, y)<br/>Batch matrix multiplication"]
        Dot["dot(x, y)<br/>Dot product"]
        MV["mv(mat, vec)<br/>Matrix-vector product"]
    end
    
    subgraph "Transformations"
        Transpose["transpose(x, perm)<br/>Permute dimensions"]
        MatrixTranspose["matrix_transpose(x)<br/>Transpose last 2 dims"]
        Permute["permute(x, dims)<br/>Reorder dimensions"]
    end
    
    subgraph "Norms and Distances"
        Norm["norm(x, p, axis)<br/>Matrix/vector norm"]
        VectorNorm["vector_norm(x, p, axis)<br/>p-norm"]
        Dist["dist(x, y, p)<br/>Distance between tensors"]
    end
    
    subgraph "C++ Implementation"
        COpsMatmul["_C_ops.matmul()"]
        COpsBMM["_C_ops.bmm()"]
        COpsDot["_C_ops.dot()"]
        COpsTranspose["_C_ops.transpose()"]
    end
    
    Matmul --> COpsMatmul
    BMM --> COpsBMM
    Dot --> COpsDot
    Transpose --> COpsTranspose
```

### Implementation: transpose

The transpose operation is fundamental for rearranging dimensions:

[python/paddle/tensor/linalg.py:66-192]()

Features:
- **Decorator support**: `@transpose_decorator()` handles parameter aliasing
- **Dimension validation**: Checks that perm length matches input dimensions
- **PIR/Legacy dispatch**: Different code paths for new PIR and legacy IR
- **Type checking**: Validates input dtypes (float16, float32, float64, int32, int64, complex64, complex128)

### Implementation: vector_norm

The `vector_norm()` function computes p-norms:

[python/paddle/tensor/linalg.py:368-429]()

Special cases:
- **p=0**: Count non-zero elements via `zero_norm()`
- **p=inf/-inf**: Maximum/minimum absolute value via `inf_norm()`
- **p=other**: General p-norm computation
- **Dtype parameter**: Optional dtype for higher precision computation
- **Output tensor**: Optional `out` parameter

**Sources**: [python/paddle/tensor/linalg.py:66-429]()

---

## Tensor Method Patching System

PaddlePaddle adds methods to the `Tensor` class dynamically through "monkey patching". This allows users to call operations both as functions (`paddle.add(x, y)`) and as methods (`x.add(y)`).

```mermaid
graph TB
    subgraph "Tensor Class"
        TensorClass["paddle.Tensor<br/>(core.eager.Tensor)"]
    end
    
    subgraph "Patching Functions"
        MonkeyPatchVar["monkey_patch_variable()"]
        MonkeyPatchMath["monkey_patch_math_tensor()"]
        MonkeyPatchValue["monkey_patch_value()"]
        MonkeyPatchGenerated["monkey_patch_generated_methods_for_tensor()"]
    end
    
    subgraph "Method Categories"
        Properties["Properties<br/>.shape, .dtype, .place"]
        MagicMethods["Magic Methods<br/>__add__, __mul__, __getitem__"]
        UtilMethods["Utility Methods<br/>.numpy(), .cpu(), .cuda()"]
        TensorOps["Tensor Operations<br/>.reshape(), .transpose()"]
    end
    
    subgraph "Sources"
        TensorFuncs["paddle.tensor.*<br/>Function implementations"]
        PatchFiles["tensor_patch_methods.py<br/>math_op_patch.py"]
    end
    
    MonkeyPatchVar --> TensorClass
    MonkeyPatchMath --> TensorClass
    MonkeyPatchValue --> TensorClass
    MonkeyPatchGenerated --> TensorClass
    
    TensorClass --> Properties
    TensorClass --> MagicMethods
    TensorClass --> UtilMethods
    TensorClass --> TensorOps
    
    TensorFuncs --> MonkeyPatchGenerated
    PatchFiles --> MonkeyPatchMath
```

### Patching Process

The patching happens at module initialization:

[python/paddle/__init__.py:44-68]()

The initialization sequence:
1. `monkey_patch_variable()` - Patches legacy Variable class
2. `monkey_patch_math_tensor()` - Adds mathematical operators
3. `monkey_patch_value()` - Patches PIR Value class
4. `monkey_patch_program()` - Patches Program class
5. `monkey_patch_generated_methods_for_value()` - Adds generated methods

### Math Operator Patching

Mathematical operators are added in [python/paddle/base/dygraph/math_op_patch.py:106-874]():

```python
def monkey_patch_math_tensor():
    # Adds __add__, __radd__, __iadd__, etc.
    # Adds __mul__, __rmul__, __imul__, etc.
    # Adds __matmul__, __rmatmul__, __imatmul__, etc.
    # Adds comparison operators: __eq__, __ne__, __lt__, __le__, __gt__, __ge__
    # Adds unary operators: __neg__, __abs__, __invert__
    # Adds indexing: __getitem__, __setitem__
```

Key aspects:
- **Operator overloading**: Maps Python operators to paddle operations
- **Reverse operators**: Implements `__radd__`, `__rmul__` for commutativity
- **In-place operators**: Implements `__iadd__`, `__imul__` for efficiency
- **Type promotion**: Handles mixed-type operations (int + float, real + complex)

**Sources**: [python/paddle/__init__.py:44-68](), [python/paddle/base/dygraph/math_op_patch.py:106-874]()

---

## Parameter Aliasing System

PaddlePaddle supports PyTorch-style parameter names through decorators that map aliases to canonical names.

### Aliasing Decorators

```mermaid
graph LR
    subgraph "Decorator Classes"
        ParamAliasDecorator["ParamAliasDecorator<br/>General multi-param aliasing"]
        SetDefaultParaAliasDecorator["SetDefaultParaAliasDecorator<br/>With default param injection"]
    end
    
    subgraph "Convenience Decorators"
        ParamOneAlias["@param_one_alias<br/>Single parameter"]
        ParamTwoAlias["@param_two_alias<br/>Two parameters"]
        SoftmaxAlias["@softmax_param_alias<br/>Softmax-specific"]
    end
    
    subgraph "Processing"
        AliasMapping["alias_mapping dict<br/>{alias: original}"]
        KwargsProcessing["Process kwargs<br/>Replace aliases"]
    end
    
    ParamAliasDecorator --> AliasMapping
    SetDefaultParaAliasDecorator --> AliasMapping
    ParamOneAlias --> AliasMapping
    ParamTwoAlias --> AliasMapping
    
    AliasMapping --> KwargsProcessing
```

### Implementation

The base decorator class:

[python/paddle/utils/decorator_utils.py:74-113]()

Key features:
- **Dictionary mapping**: Maps alias names to original names
- **Validation**: Raises error if both original and alias are specified
- **Efficient**: Only modifies kwargs if aliases are present
- **Type checking**: Validates mapping is dictionary with iterable values

### Usage Examples

Binary operations with aliasing:

[python/paddle/tensor/math.py:686-694]()

```python
@param_two_alias(["x", "input"], ["y", "other"])
def add(x, y, name=None, *, alpha=1, out=None):
    # x can be specified as x= or input=
    # y can be specified as y= or other=
    ...
```

Linear algebra with aliasing:

[python/paddle/tensor/linalg.py:368-378]()

```python
@ParamAliasDecorator({"p": ["ord"], "axis": ["dim"]})
def vector_norm(x, p=2.0, axis=None, keepdim=False, name=None, *, dtype=None, out=None):
    # p can be specified as p= or ord=
    # axis can be specified as axis= or dim=
    ...
```

**Sources**: [python/paddle/utils/decorator_utils.py:74-224](), [python/paddle/tensor/math.py:686-694]()

---

## Search and Sorting API

The search API provides operations for finding elements and sorting tensors.

### Key Search Operations

| Function | Description | Return Type |
|----------|-------------|-------------|
| `argsort()` | Indices that would sort tensor | int64 indices |
| `argmax()` | Index of maximum value | int64 indices |
| `argmin()` | Index of minimum value | int64 indices |
| `topk()` | Top-k values and indices | values + indices |
| `sort()` | Sorted values and indices | values + indices |
| `where()` | Select elements by condition | selected tensor |
| `masked_select()` | Select by boolean mask | 1D tensor |
| `index_select()` | Select by index tensor | selected tensor |

### Implementation: argsort

[python/paddle/tensor/search.py:56-153]()

Features:
- **Parameter aliasing**: `x` can be `input`, `axis` can be `dim`
- **Descending order**: `descending=True` for reverse sort
- **Stable sorting**: `stable=True` preserves order of equal elements
- **Multiple modes**: Different backends for dynamic vs PIR mode

### Implementation: topk

The `topk()` function returns both values and indices:

[python/paddle/tensor/search.py:711-836]()

Key aspects:
- **Named tuple return**: Returns `paddle.return_types.topk` with `.values` and `.indices`
- **Sorted output**: `sorted=True` ensures values are in sorted order
- **Largest/smallest**: `largest=True/False` controls direction
- **Output tensors**: Optional `out` parameter for pre-allocated results

**Sources**: [python/paddle/tensor/search.py:56-836]()

---

## Random Tensor Generation

The random API provides functions to generate tensors with random values from various distributions.

### Random Generation Functions

```mermaid
graph TB
    subgraph "Uniform Distribution"
        Rand["rand(shape, dtype)<br/>Uniform [0, 1)"]
        RandLike["rand_like(x)<br/>Like input shape"]
        Uniform["uniform(shape, min, max)<br/>Uniform [min, max)"]
    end
    
    subgraph "Normal Distribution"
        Randn["randn(shape, dtype)<br/>Normal (0, 1)"]
        RandnLike["randn_like(x)<br/>Like input shape"]
        Normal["normal(mean, std, shape)<br/>Normal (mean, std)"]
    end
    
    subgraph "Integer Distribution"
        Randint["randint(low, high, shape)<br/>Uniform integer [low, high)"]
        RandintLike["randint_like(x, low, high)<br/>Like input shape"]
        Randperm["randperm(n)<br/>Random permutation"]
    end
    
    subgraph "Other Distributions"
        Bernoulli["bernoulli(x, p)<br/>Bernoulli distribution"]
        Poisson["poisson(x)<br/>Poisson distribution"]
        Multinomial["multinomial(x, num_samples)<br/>Multinomial sampling"]
    end
    
    subgraph "C++ RNG"
        CPUGenerator["CPU Generator"]
        CUDAGenerator["CUDA Generator"]
    end
    
    Rand --> CPUGenerator
    Randn --> CUDAGenerator
    Randint --> CPUGenerator
```

### Implementation: rand

[python/paddle/tensor/random.py:610-723]()

The `rand()` function:
- **Shape handling**: Accepts `*size` variadic args or explicit `shape` parameter via `@size_args_decorator`
- **Device placement**: Supports `device` parameter for CPU/GPU placement
- **Requires grad**: `requires_grad` parameter for gradient computation
- **Backend dispatch**: Calls `_C_ops.uniform()` with min=0, max=1

### Implementation: randn

[python/paddle/tensor/random.py:726-841]()

Features:
- **Normal distribution**: Samples from N(0, 1)
- **Generator support**: Optional `Generator` object for reproducible randomness
- **Device handling**: Uses `_get_paddle_place()` for device conversion
- **Gradient control**: Sets `stop_gradient` based on `requires_grad`

**Sources**: [python/paddle/tensor/random.py:610-841]()

---

## Type System and Conversions

PaddlePaddle supports multiple data types with automatic conversions and type promotion.

### Supported Data Types

| Category | Types |
|----------|-------|
| Float | `float16`, `bfloat16`, `float32`, `float64` |
| Integer | `int8`, `int16`, `int32`, `int64`, `uint8`, `uint16` |
| Boolean | `bool` |
| Complex | `complex64`, `complex128` |
| Special | `float8_e4m3fn`, `float8_e5m2` (FP8 formats) |

### Type Conversion Functions

```mermaid
graph LR
    subgraph "Conversion Functions"
        Cast["cast(x, dtype)<br/>Convert data type"]
        AsComplex["as_complex(x)<br/>Real to complex"]
        AsReal["as_real(x)<br/>Complex to real"]
        ConvertDtype["convert_np_dtype_to_dtype_()<br/>NumPy to Paddle dtype"]
    end
    
    subgraph "Type Checking"
        IsComplex["is_complex(x)<br/>Check if complex"]
        IsFloating["is_floating_point(x)<br/>Check if float"]
        IsInteger["is_integer(x)<br/>Check if integer"]
    end
    
    subgraph "Type Promotion"
        PromotionRules["Type Promotion Rules<br/>int + float → float<br/>real + complex → complex"]
    end
    
    Cast --> ConvertDtype
    AsComplex --> IsComplex
    AsReal --> IsComplex
    
    ConvertDtype --> PromotionRules
```

### Type Promotion

Type promotion is supported for certain operations:

[python/paddle/base/dygraph/math_op_patch.py:54-71]()

Supported promotion operations:
- `__add__`, `__radd__`, `__sub__`, `__rsub__`
- `__mul__`, `__rmul__`, `__div__`, `__rdiv__`
- `__truediv__`, `__rtruediv__`, `__matmul__`

Complex type promotion rules:
- `float32` + `complex64` → `complex64`
- `float64` + `complex128` → `complex128`

### Dtype Aliases

[python/paddle/base/dygraph/math_op_patch.py:76-103]()

Supported aliases:
- Float: `half` → `float16`, `float` → `float32`, `double` → `float64`
- Integer: `char` → `int8`, `short` → `int16`, `int` → `int32`, `long` → `int64`
- Complex: `cfloat` → `complex64`, `cdouble` → `complex128`

**Sources**: [python/paddle/base/dygraph/math_op_patch.py:54-103](), [python/paddle/tensor/manipulation.py:217-301]()

---

## Dynamic vs Static Execution Modes

The Tensor API operates differently in dynamic (eager) and static (PIR) modes.

```mermaid
graph TB
    subgraph "API Call"
        UserCall["user calls paddle.add(x, y)"]
    end
    
    subgraph "Mode Detection"
        InDynamicMode["in_dynamic_mode()"]
        InPIRMode["in_pir_mode()"]
    end
    
    subgraph "Dynamic Path"
        EagerDispatch["Direct C++ call"]
        COpsCall["_C_ops.add(x, y)"]
        EagerExecution["Immediate execution"]
        ResultDynamic["Return result Tensor"]
    end
    
    subgraph "Static Path"
        LayerHelper["LayerHelper('add')"]
        CreateVar["create_variable_for_type_inference()"]
        AppendOp["append_op(type='elementwise_add')"]
        ResultStatic["Return Variable"]
    end
    
    UserCall --> InDynamicMode
    UserCall --> InPIRMode
    
    InDynamicMode -->|True| EagerDispatch
    EagerDispatch --> COpsCall
    COpsCall --> EagerExecution
    EagerExecution --> ResultDynamic
    
    InPIRMode -->|False| LayerHelper
    LayerHelper --> CreateVar
    CreateVar --> AppendOp
    AppendOp --> ResultStatic
```

### Dynamic Mode Implementation

Most functions check execution mode first:

```python
def add(x, y, name=None, *, alpha=1, out=None):
    if in_dynamic_or_pir_mode():
        scaled_y = y * alpha if alpha != 1 else y
        return _C_ops.add(x, scaled_y, out=out)
    else:
        # Static graph mode - build program
        helper = LayerHelper('elementwise_add', **locals())
        ...
```

Key differences:
- **Dynamic mode**: Direct C++ operator calls, immediate execution, no program building
- **Static mode**: Build program graph with Variables and Operators, deferred execution
- **PIR mode**: New intermediate representation, similar to static but with different IR

### C++ Bindings

The `_C_ops` module provides direct bindings to C++ operators:

[paddle/fluid/pybind/eager_math_op_patch.cc:1-100]()

C++ operators are registered and exposed to Python through PyBind11, allowing efficient calls from Python to optimized C++ kernels.

**Sources**: [python/paddle/tensor/math.py:686-781](), [paddle/fluid/pybind/eager_math_op_patch.cc:1-100]()

---

## Tensor Properties and Attributes

Tensors expose various properties for introspection and manipulation.

### Core Properties

| Property | Description | Type |
|----------|-------------|------|
| `shape` | Dimensions of tensor | `Size` (tuple-like) |
| `dtype` | Data type | `paddle.dtype` |
| `place` | Device location | `Place` object |
| `stop_gradient` | Gradient tracking flag | `bool` |
| `name` | Tensor identifier | `str` |
| `ndim` | Number of dimensions | `int` |
| `size` | Total number of elements | `int` |

### Special Properties

```mermaid
graph TB
    subgraph "Shape and Size"
        Shape[".shape<br/>Tuple of dimensions"]
        Ndim[".ndim<br/>Number of dimensions"]
        Size[".size<br/>Total elements"]
        Itemsize[".itemsize<br/>Bytes per element"]
    end
    
    subgraph "Data Type"
        Dtype[".dtype<br/>Data type"]
        IsCuda[".is_cuda<br/>On CUDA device"]
        IsComplex[".is_complex()<br/>Complex dtype"]
    end
    
    subgraph "Gradient"
        StopGradient[".stop_gradient<br/>Gradient enabled"]
        Grad[".grad<br/>Gradient tensor"]
        GradFn[".grad_fn<br/>Backward function"]
    end
    
    subgraph "Distribution"
        Placements[".placements<br/>Distributed layout"]
        ProcessMesh[".process_mesh<br/>Device topology"]
        IsDist[".is_dist()<br/>Distributed tensor"]
    end
```

### Property Implementation

Properties are added through patching:

[python/paddle/base/dygraph/tensor_patch_methods.py:183-243]()

Example implementations:
- `set_value()`: Sets tensor data with validation
- `shape`: Returns dimensions as tuple
- `dtype`: Returns data type enum
- `place`: Returns device location

### Gradient Properties

[python/paddle/base/dygraph/tensor_patch_methods.py:59-86]()

Gradient hook mechanism:
- `_register_grad_hook()`: Register gradient hook
- `_remove_grad_hook()`: Remove hook by ID
- `TensorHookRemoveHelper`: Helper for hook management
- Hooks are called during backward propagation

**Sources**: [python/paddle/base/dygraph/tensor_patch_methods.py:59-243](), [python/paddle/tensor/tensor.prototype.pyi:1-100]()

---

## Integration with C++ Backend

The Python Tensor API is tightly integrated with the C++ backend for performance.

```mermaid
graph TB
    subgraph "Python Layer"
        UserCode["User Python Code<br/>x = paddle.add(a, b)"]
        TensorAPI["Tensor API Functions<br/>paddle.tensor.math.add()"]
        COpsModule["_C_ops module<br/>Python extension"]
    end
    
    subgraph "PyBind11 Bindings"
        EagerMathPatch["eager_math_op_patch.cc<br/>Operator bindings"]
        TensorMethods["Tensor method bindings<br/>numpy(), reshape()"]
    end
    
    subgraph "C++ Core"
        EagerTensor["core.eager.Tensor<br/>C++ tensor class"]
        Operators["phi::kernels<br/>Optimized kernels"]
        Autograd["GradNode<br/>Backward graph"]
    end
    
    subgraph "Hardware"
        CPU["CPU Kernels<br/>Eigen, OneDNN"]
        GPU["GPU Kernels<br/>CUDA, cuDNN"]
        XPU["XPU Kernels<br/>Kunlun XDNN"]
    end
    
    UserCode --> TensorAPI
    TensorAPI --> COpsModule
    COpsModule --> EagerMathPatch
    EagerMathPatch --> EagerTensor
    EagerTensor --> Operators
    EagerMathPatch --> Autograd
    
    Operators --> CPU
    Operators --> GPU
    Operators --> XPU
```

### C++ Operator Registration

Operators are registered in C++ and exposed to Python:

[paddle/fluid/pybind/eager_math_op_patch.cc:1-100]()

The registration process:
1. Define operator in C++ with forward and backward implementations
2. Register operator metadata (name, inputs, outputs, attributes)
3. Bind to Python using PyBind11 in `_C_ops` module
4. Python functions call C++ operators through bindings

### Memory Management

- **Eager mode**: Tensors are reference-counted C++ objects
- **Data sharing**: `numpy()` method can share memory (zero-copy) or copy
- **Device memory**: Automatic allocation on specified device (CPU/GPU/XPU)
- **Gradient memory**: Separate storage for gradient tensors

**Sources**: [paddle/fluid/pybind/eager_math_op_patch.cc:1-100](), [python/paddle/base/dygraph/tensor_patch_methods.py:244-450]()

---

## Testing and Validation

The Tensor API is extensively tested to ensure correctness across different modes and devices.

### Test Coverage

Test files:
- [test/legacy_test/test_eager_tensor.py:1-1000]() - Eager tensor functionality
- [test/legacy_test/test_math_op_patch.py:1-1000]() - Math operator overloading
- [test/legacy_test/test_math_op_patch_pir.py:1-1000]() - PIR mode math ops
- [test/legacy_test/test_math_op_patch_var_base.py:1-1000]() - Variable base math ops

### Test Categories

```mermaid
graph TB
    subgraph "Functional Tests"
        Creation["Tensor Creation<br/>zeros, ones, arange"]
        Manipulation["Tensor Manipulation<br/>reshape, transpose, slice"]
        Math["Math Operations<br/>add, multiply, matmul"]
        Comparison["Comparisons<br/>equal, greater_than"]
    end
    
    subgraph "Mode Tests"
        DynamicMode["Dynamic/Eager Mode<br/>Immediate execution"]
        StaticMode["Static Graph Mode<br/>Program building"]
        PIRMode["PIR Mode<br/>New IR system"]
    end
    
    subgraph "Device Tests"
        CPUTests["CPU Execution"]
        GPUTests["GPU Execution"]
        XPUTests["XPU Execution"]
    end
    
    subgraph "Integration Tests"
        Gradient["Gradient Computation<br/>backward()"]
        TypePromotion["Type Promotion<br/>Mixed dtypes"]
        Broadcasting["Broadcasting<br/>Shape compatibility"]
    end
```

### Example Test Pattern

[test/legacy_test/test_eager_tensor.py:31-93]()

Common test patterns:
1. Create tensors with known values
2. Perform operations
3. Validate results against expected values using `np.testing.assert_array_equal()`
4. Test different dtypes, shapes, and devices
5. Verify gradient computation

**Sources**: [test/legacy_test/test_eager_tensor.py:31-1000](), [test/legacy_test/test_math_op_patch.py:1-1000]()

---

## Summary

The Python Tensor API provides a comprehensive interface for tensor operations in PaddlePaddle:

**Key Components**:
- **Function modules**: Organized by operation type (creation, manipulation, math, linalg)
- **Tensor methods**: Operations callable on tensor objects via patching
- **Parameter aliasing**: PyTorch-compatible parameter names via decorators
- **Multi-mode support**: Works in dynamic, static, and PIR execution modes
- **C++ integration**: Efficient bindings to optimized C++ kernels

**Design Principles**:
- **User-friendly**: High-level Python API with intuitive names
- **Performance**: Direct C++ operator calls in eager mode
- **Flexibility**: Support for both imperative and declarative programming
- **Compatibility**: Parameter aliasing for PyTorch-style APIs
- **Extensibility**: Decorator-based system for adding functionality

The API serves as the primary interface for users to interact with PaddlePaddle's tensor system, bridging high-level Python code with low-level optimized implementations.

---

