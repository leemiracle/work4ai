<!-- source: DeepWiki mcp.deepwiki.com · repo exaloop/codon · page 9 Standard Library · fetched 2026-11-17 -->

# Standard Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [stdlib/bz2.codon](stdlib/bz2.codon)
- [stdlib/cmath.codon](stdlib/cmath.codon)
- [stdlib/internal/__init_test__.codon](stdlib/internal/__init_test__.codon)
- [stdlib/internal/builtin.codon](stdlib/internal/builtin.codon)
- [stdlib/internal/c_stubs.codon](stdlib/internal/c_stubs.codon)
- [stdlib/internal/file.codon](stdlib/internal/file.codon)
- [stdlib/internal/python.codon](stdlib/internal/python.codon)
- [stdlib/internal/types/array.codon](stdlib/internal/types/array.codon)
- [stdlib/internal/types/byte.codon](stdlib/internal/types/byte.codon)
- [stdlib/internal/types/complex.codon](stdlib/internal/types/complex.codon)
- [stdlib/internal/types/float.codon](stdlib/internal/types/float.codon)
- [stdlib/internal/types/int.codon](stdlib/internal/types/int.codon)
- [stdlib/internal/types/intn.codon](stdlib/internal/types/intn.codon)
- [stdlib/internal/types/ptr.codon](stdlib/internal/types/ptr.codon)
- [test/core/arithmetic.codon](test/core/arithmetic.codon)
- [test/core/bltin.codon](test/core/bltin.codon)
- [test/stdlib/cmath_test.codon](test/stdlib/cmath_test.codon)
- [test/stdlib/cmath_testcases.txt](test/stdlib/cmath_testcases.txt)

</details>



The Codon Standard Library provides a comprehensive set of built-in types, functions, and modules that form the core foundation of any Codon program. This document covers the fundamental components of the standard library, including built-in types (numeric, container, etc.), built-in functions, and utility modules.

For information about Python interoperability features, see [Python Interoperability](#8.4).

## Standard Library Organization

The following diagram illustrates the main components of the Codon Standard Library and their relationships:

```mermaid
graph TD
    StdLib["Standard Library"] --> BuiltinTypes["Built-in Types"]
    StdLib --> BuiltinFuncs["Built-in Functions"]
    StdLib --> Modules["Modules"]
    
    BuiltinTypes --> NumericTypes["Numeric Types"]
    BuiltinTypes --> ContainerTypes["Container Types"]
    BuiltinTypes --> StringType["String Type (str)"]
    BuiltinTypes --> ErrorTypes["Error Types"]
    
    NumericTypes --> Int["int"]
    NumericTypes --> Float["float/float32/float16/bfloat16"]
    NumericTypes --> Complex["complex/complex64"]
    NumericTypes --> Bool["bool"]
    NumericTypes --> Byte["byte"]
    
    ContainerTypes --> List["List[T]"]
    ContainerTypes --> Dict["Dict[K,V]"]
    ContainerTypes --> Set["Set[T]"]
    ContainerTypes --> Tuple["Tuple"]
    ContainerTypes --> Generator["Generator[T]"]
    ContainerTypes --> Optional["Optional[T]"]
    ContainerTypes --> Slice["Slice"]
    ContainerTypes --> Range["Range"]
    
    BuiltinFuncs --> IOFuncs["I/O Functions"]
    BuiltinFuncs --> MathFuncs["Math Functions"]
    BuiltinFuncs --> IterFuncs["Iterator Functions"]
    BuiltinFuncs --> ConvFuncs["Conversion Functions"]
    
    IOFuncs --> Print["print()"]
    IOFuncs --> Input["input()"]
    
    MathFuncs --> Min["min()"]
    MathFuncs --> Max["max()"]
    MathFuncs --> Sum["sum()"]
    MathFuncs --> Abs["abs()"]
    MathFuncs --> Pow["pow()"]
    MathFuncs --> Round["round()"]
    
    IterFuncs --> Map["map()"]
    IterFuncs --> Filter["filter()"]
    IterFuncs --> Zip["zip()"]
    IterFuncs --> Enumerate["enumerate()"]
    IterFuncs --> Reversed["reversed()"]
    
    ConvFuncs --> IntConv["int()"]
    ConvFuncs --> FloatConv["float()"]
    ConvFuncs --> StrConv["str()"]
    ConvFuncs --> ComplexConv["complex()"]
    ConvFuncs --> Repr["repr()"]
    
    Modules --> TimeModule["time"]
    Modules --> MathModule["math"]
    Modules --> CMathModule["cmath"]
```

Sources: [stdlib/internal/__init_test__.codon:1-15](), [stdlib/internal/builtin.codon:1-30]()

## Source Code Organization

The standard library source files are organized as follows:

```mermaid
graph TD
    stdlib["stdlib/"] --> internalDir["internal/"]
    stdlib --> timeModule["time.codon"]
    
    internalDir --> builtinFile["builtin.codon"]
    internalDir --> cStubsFile["c_stubs.codon"]
    internalDir --> typesDir["types/"]
    
    typesDir --> complexFile["complex.codon"]
    typesDir --> intFile["int.codon"]
    typesDir --> floatFile["float.codon"]
    typesDir --> strFile["str.codon"]
    typesDir --> collectionsDir["collections/"]
    
    collectionsDir --> listFile["list.codon"]
    collectionsDir --> dictFile["dict.codon"]
    collectionsDir --> setFile["set.codon"]
    
    builtinFile --> objectClass["object class"]
    builtinFile --> printFunc["print function"]
    builtinFile --> inputFunc["input function"]
    builtinFile --> minMaxFunc["min/max functions"]
    builtinFile --> sumFunc["sum function"]
    builtinFile --> mapFunc["map function"]
    builtinFile --> filterFunc["filter function"]
    
    complexFile --> complexClass["complex class"]
    complexFile --> complex64Class["complex64 class"]
    
    timeModule --> timeFunc["time function"]
    timeModule --> sleepFunc["sleep function"]
    timeModule --> structTimeClass["struct_time class"]
```

Sources: [stdlib/internal/__init_test__.codon:1-154]()

## Built-in Types

Codon's type system is hierarchical, with all types ultimately deriving from `object`. The following diagram shows the main built-in types:

```mermaid
graph TD
    Object["object"] --> NumericTypes["Numeric Types"]
    Object --> ContainerTypes["Container Types"]
    Object --> StringType["str"]
    Object --> ErrorTypes["Exception Types"]
    
    NumericTypes --> Int["int"]
    NumericTypes --> Float["float"]
    NumericTypes --> Complex["complex"]
    NumericTypes --> Bool["bool"]
    NumericTypes --> Byte["byte"]
    
    Float --> Float32["float32"]
    Float --> Float16["float16"]
    Float --> BFloat16["bfloat16"]
    
    Complex --> Complex64["complex64"]
    
    ContainerTypes --> List["List[T]"]
    ContainerTypes --> Dict["Dict[K,V]"]
    ContainerTypes --> Set["Set[T]"]
    ContainerTypes --> Tuple["Tuple"]
    ContainerTypes --> Generator["Generator[T]"]
    ContainerTypes --> Optional["Optional[T]"]
    ContainerTypes --> Slice["Slice"]
    ContainerTypes --> Range["Range"]
    
    ErrorTypes --> ValueError["ValueError"]
    ErrorTypes --> TypeError["TypeError"]
    ErrorTypes --> KeyError["KeyError"]
    ErrorTypes --> IndexError["IndexError"]
```

Sources: [stdlib/internal/__init_test__.codon:5-22]()

### Numeric Types

#### `int`

The `int` type represents integer values and supports arithmetic operations, bitwise operations, and comparisons. Methods are provided for string conversion with various bases.

Key features:
- Methods for conversion to/from strings with various bases (decimal, binary, octal, hex)
- Support for standard arithmetic and bitwise operations
- Automatic overflow checking

```python
# Converting strings to integers with different bases
int("42")      # 42 (decimal)
int("0b101", 2)  # 5 (binary)
int("0o77", 8)   # 63 (octal)
int("0xFF", 16)  # 255 (hexadecimal)
```

Sources: [stdlib/internal/builtin.codon:403-489]()

#### `float` and `float32`

The `float` type represents double-precision floating-point numbers, while `float32` represents single-precision floating-point numbers.

Key features:
- Methods for conversion to/from strings
- Support for mathematical operations
- Special values (infinity, NaN)

```python
# Converting strings to floats
float("3.14159")  # 3.14159
float("inf")      # infinity
float("-inf")     # negative infinity
float("nan")      # Not a Number
```

Sources: [stdlib/internal/builtin.codon:491-503]()

#### `complex` and `complex64`

The `complex` type represents complex numbers with real and imaginary parts. The `complex64` type is a 32-bit variant that uses `float32` for its components.

```python
@tuple
class complex:
    real: float
    imag: float
    
    # Methods for creating, manipulating, and converting complex numbers
```

Key features:
- Arithmetic operations: addition, subtraction, multiplication, division, exponentiation
- Special methods: `conjugate()`, polar form conversion
- String conversion and representation

```python
# Creating complex numbers
z1 = complex(3, 4)      # 3+4j
z2 = 2 + 3j             # 2+3j

# Arithmetic operations
z3 = z1 + z2            # 5+7j
z4 = z1 * z2            # -6+17j

# Getting properties
abs_z1 = abs(z1)        # 5.0
conjugate_z1 = z1.conjugate()  # 3-4j
```

Sources: [stdlib/internal/types/complex.codon:9-288](), [stdlib/internal/types/complex.codon:336-764]()

### Container Types

Codon provides various container types for storing and manipulating collections of objects:

- `List[T]`: A dynamic array that can store elements of type T
- `Dict[K, V]`: A key-value mapping where keys are of type K and values are of type V
- `Set[T]`: A collection of unique elements of type T
- `Tuple`: A fixed-size collection of heterogeneous elements
- `Generator[T]`: An iterator that yields values of type T
- `Optional[T]`: Represents a value that may be of type T or None
- `Slice`: Represents a slice of a sequence (start:stop:step)
- `Range`: Represents a range of integers

Sources: [stdlib/internal/__init_test__.codon:37-91]()

## Built-in Functions

### I/O Functions

#### `print()`

Prints objects to the text stream with options for separation, ending, and destination.

```python
def print(*args, sep: str = " ", end: str = "\n", file=_stdout, flush: bool = False):
    """Print args to the text stream file."""
    # Implementation details...
```

Sources: [stdlib/internal/builtin.codon:18-35]()

#### `input()`

Reads a line from the input stream, optionally displaying a prompt.

```python
def input(prompt: str = ""):
    # Implementation details...
```

Sources: [stdlib/internal/builtin.codon:37-57]()

### Mathematical Functions

#### `min()` and `max()`

Returns the minimum or maximum value from an iterable or multiple arguments.

```python
def min(*args, key=None, default=None):
    """Return the smallest item in an iterable or the smallest of multiple arguments."""
    # Implementation details...

def max(*args, key=None, default=None):
    """Return the largest item in an iterable or the largest of multiple arguments."""
    # Implementation details...
```

Sources: [stdlib/internal/builtin.codon:64-146]()

#### `sum()`

Returns the sum of elements of an iterable.

```python
def sum(x, start=0):
    """Return the sum of the items added together from x"""
    # Implementation details...
```

Sources: [stdlib/internal/builtin.codon:310-329]()

#### `abs()`

Returns the absolute value of a number.

```python
def abs(x):
    """Return the absolute value of x"""
    return x.__abs__()
```

Sources: [stdlib/internal/builtin.codon:160-164]()

#### `pow()`

Returns the power of a number.

```python
def pow(base: float, exp: float):
    """Return base raised to the power of exp."""
    return base ** exp

@overload
def pow(base: int, exp: int, mod: Optional[int] = None):
    """
    Return base raised to the power of exp, optionally modulo mod.
    If mod is present, return (base ** exp) % mod.
    """
    # Implementation details...
```

Sources: [stdlib/internal/builtin.codon:380-401]()

### Iterator Functions

#### `map()`

Applies a function to each item in an iterable or multiple iterables.

```python
def map(f, *args):
    """Applies a function on all elements in the iterables and returns a map object."""
    # Implementation details...
```

Sources: [stdlib/internal/builtin.codon:255-266]()

#### `filter()`

Filters elements from an iterable based on a function.

```python
def filter(f: Callable[[T], bool], x: Generator[T], T: type) -> Generator[T]:
    """Returns all elements from the iterable x that are filtered by f."""
    # Implementation details...
```

Sources: [stdlib/internal/builtin.codon:247-253]()

#### `zip()`

Aggregates elements from multiple iterables.

```python
def zip(*args):
    """
    Returns a zip object, which is an iterator of tuples
    that aggregates elements based on the iterables passed.
    """
    # Implementation details...
```

Sources: [stdlib/internal/builtin.codon:228-245]()

#### `enumerate()`

Returns an iterator of tuples containing indices and values.

```python
def enumerate(x, start: int = 0):
    """
    Creates a tuple containing a count (from start which defaults
    to 0) and the values obtained from iterating over x.
    """
    # Implementation details...
```

Sources: [stdlib/internal/builtin.codon:268-276]()

#### `reversed()`

Returns an iterator that accesses elements in reverse order.

```python
def reversed(x):
    """
    Return an iterator that accesses x in the reverse order.
    """
    # Implementation details...
```

Sources: [stdlib/internal/builtin.codon:290-300]()

### Conversion and Utility Functions

Codon provides various utility functions for type conversion and other common operations:

- `int()`: Converts a value to an integer
- `float()`: Converts a value to a float
- `str()`: Converts a value to a string
- `complex()`: Converts a value to a complex number
- `repr()`: Returns a string representation of an object
- `len()`: Returns the length of an object
- `hash()`: Returns the hash value of an object
- `id()`: Returns the identity of an object
- `type()`: Returns the type of an object

Sources: [stdlib/internal/builtin.codon:10-14](), [stdlib/internal/builtin.codon:148-170](), [stdlib/internal/builtin.codon:331-379]()

## Time Module

The `time` module provides functions for handling time-related operations.

```python
def time() -> float:
    """Returns the current time as a floating-point number of seconds since the epoch."""
    return _C.seq_time() / 1e9

def sleep(secs: float):
    """Suspends execution for the specified number of seconds."""
    if secs < 0:
        raise ValueError("sleep length must be non-negative")
    _C.seq_sleep(secs)

@tuple
class struct_time:
    """Represents a time as a named tuple with various components."""
    # Fields and methods...

def localtime(secs: int = -1) -> struct_time:
    """Converts a time expressed in seconds since the epoch to a struct_time in local time."""
    # Implementation details...

def gmtime(secs: int = -1) -> struct_time:
    """Converts a time expressed in seconds since the epoch to a struct_time in UTC."""
    # Implementation details...

def mktime(t) -> int:
    """Converts a struct_time to seconds since the epoch."""
    # Implementation details...
```

The module also includes utility classes like `TimeInterval` for measuring elapsed time:

```python
class TimeInterval:
    """
    Utility class for timing Codon code.
    Can be used as a context manager or manually.
    """
    # Implementation details...
```

Sources: [stdlib/time.codon:1-269]()

## Complex Number Support

Complex numbers deserve special mention as they are fully implemented with support for all mathematical operations. The standard library offers two complex number types:

1. `complex` - Uses 64-bit double-precision floats for real and imaginary parts
2. `complex64` - Uses 32-bit single-precision floats for real and imaginary parts

### Complex Number Operations

| Operation | Description | Example |
|-----------|-------------|---------|
| Creation | Create complex numbers | `z = complex(3, 4)` or `z = 3 + 4j` |
| Addition | Add complex numbers | `z1 + z2` |
| Subtraction | Subtract complex numbers | `z1 - z2` |
| Multiplication | Multiply complex numbers | `z1 * z2` |
| Division | Divide complex numbers | `z1 / z2` |
| Exponentiation | Raise complex to a power | `z ** 2` or `z ** z2` |
| Absolute Value | Get magnitude | `abs(z)` |
| Conjugate | Get complex conjugate | `z.conjugate()` |
| Boolean Conversion | Test if non-zero | `bool(z)` |

Complex numbers also support mixed operations with `int` and `float` types, and provide proper string representation.

Sources: [stdlib/internal/types/complex.codon:9-288](), [test/stdlib/cmath_test.codon:27-146]()

## Usage Examples

### Using Built-in Functions

```python
# Using min and max
values = [5, 2, 8, 1, 9]
min_value = min(values)  # 1
max_value = max(values)  # 9

# Using map and filter
squared = list(map(lambda x: x**2, values))  # [25, 4, 64, 1, 81]
even = list(filter(lambda x: x % 2 == 0, values))  # [2, 8]

# Using zip
names = ["Alice", "Bob", "Charlie"]
ages = [25, 30, 35]
for name, age in zip(names, ages):
    print(f"{name}: {age}")  # Alice: 25, Bob: 30, Charlie: 35
```

### Working with Complex Numbers

```python
# Creating complex numbers
z1 = complex(3, 4)  # 3+4j
z2 = 2 + 3j        # 2+3j

# Arithmetic operations
sum_z = z1 + z2    # 5+7j
prod_z = z1 * z2   # -6+17j

# Getting properties
abs_z1 = abs(z1)   # 5.0
conj_z1 = z1.conjugate()  # 3-4j
```

### Using the Time Module

```python
import time

# Get current time
current_time = time.time()

# Sleep for 2 seconds
time.sleep(2)

# Time measurement
start_time = time.time()
# Do something...
elapsed_time = time.time() - start_time
print(f"Elapsed time: {elapsed_time} seconds")

# Using TimeInterval as a context manager
with time.TimeInterval() as ti:
    # Do something...
    pass  # Will print elapsed time when exiting the context
```

Sources: [test/core/bltin.codon:3-405](), [test/stdlib/cmath_test.codon:79-367](), [stdlib/time.codon:26-69]()

---

