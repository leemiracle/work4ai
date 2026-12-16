<!-- source: DeepWiki mcp.deepwiki.com · repo pypy/pypy · extra page Numeric Types and Arbitrary Precision Arithmetic · fetched 2026-11-17 -->

# Numeric Types and Arbitrary Precision Arithmetic

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pypy/objspace/std/complexobject.py](pypy/objspace/std/complexobject.py)
- [pypy/objspace/std/floatobject.py](pypy/objspace/std/floatobject.py)
- [pypy/objspace/std/frame.py](pypy/objspace/std/frame.py)
- [pypy/objspace/std/intobject.py](pypy/objspace/std/intobject.py)
- [pypy/objspace/std/longobject.py](pypy/objspace/std/longobject.py)
- [pypy/objspace/std/smalllongobject.py](pypy/objspace/std/smalllongobject.py)
- [pypy/objspace/std/test/apptest_complexobject.py](pypy/objspace/std/test/apptest_complexobject.py)
- [pypy/objspace/std/test/test_complexobject.py](pypy/objspace/std/test/test_complexobject.py)
- [pypy/objspace/std/test/test_floatobject.py](pypy/objspace/std/test/test_floatobject.py)
- [pypy/objspace/std/test/test_intobject.py](pypy/objspace/std/test/test_intobject.py)
- [pypy/objspace/std/test/test_longobject.py](pypy/objspace/std/test/test_longobject.py)
- [rpython/rlib/rarithmetic.py](rpython/rlib/rarithmetic.py)
- [rpython/rlib/rbigint.py](rpython/rlib/rbigint.py)
- [rpython/rlib/rstring.py](rpython/rlib/rstring.py)
- [rpython/rlib/test/test_rarithmetic.py](rpython/rlib/test/test_rarithmetic.py)
- [rpython/rlib/test/test_rbigint.py](rpython/rlib/test/test_rbigint.py)
- [rpython/rlib/test/test_rstring.py](rpython/rlib/test/test_rstring.py)
- [rpython/rlib/test/test_z3.py](rpython/rlib/test/test_z3.py)

</details>



## Purpose and Scope

This document explains PyPy's implementation of Python's numeric types: integers (both machine-sized and arbitrary precision), floating-point numbers, and complex numbers. The focus is on the object space representations (`W_IntObject`, `W_LongObject`, `W_FloatObject`, `W_ComplexObject`) and the underlying arbitrary-precision integer library (`rbigint`). For information about the overall object space architecture and type system, see [Object Space and Type System](#2.1). For execution and bytecode operations on these types, see [Execution Model and Bytecode Dispatch](#2.2).

## Overview of Numeric Type Hierarchy

PyPy's numeric types are organized in a hierarchy that balances performance with Python's semantic requirements:

```mermaid
graph TB
    W_Root["W_Root<br/>(base for all objects)"]
    
    W_AbstractIntObject["W_AbstractIntObject<br/>(abstract integer interface)"]
    W_IntObject["W_IntObject<br/>(machine int, sys.maxint)"]
    W_BoolObject["W_BoolObject<br/>(inherits from W_IntObject)"]
    
    W_AbstractLongObject["W_AbstractLongObject<br/>(arbitrary precision interface)"]
    W_LongObject["W_LongObject<br/>(wraps rbigint)"]
    W_SmallLongObject["W_SmallLongObject<br/>(r_longlong optimization)"]
    
    W_FloatObject["W_FloatObject<br/>(IEEE double)"]
    W_ComplexObject["W_ComplexObject<br/>(pair of floats)"]
    
    rbigint["rbigint<br/>(arbitrary precision<br/>digit array)"]
    
    W_Root --> W_AbstractIntObject
    W_Root --> W_AbstractLongObject
    W_Root --> W_FloatObject
    W_Root --> W_ComplexObject
    
    W_AbstractIntObject --> W_IntObject
    W_IntObject --> W_BoolObject
    W_AbstractLongObject --> W_LongObject
    W_AbstractLongObject --> W_SmallLongObject
    
    W_LongObject -.->|wraps| rbigint
    W_SmallLongObject -.->|converts to| rbigint
```

**Sources:** [pypy/objspace/std/intobject.py:33-106](), [pypy/objspace/std/longobject.py:33-211](), [pypy/objspace/std/floatobject.py:142-149](), [pypy/objspace/std/complexobject.py:202-208]()

## Machine Integer Type: W_IntObject

`W_IntObject` represents Python integers that fit within a machine word (up to `sys.maxint`). This type is optimized for performance with direct machine arithmetic operations.

### Storage and Representation

```mermaid
graph LR
    W_IntObject["W_IntObject"]
    intval["intval: int<br/>(machine native)"]
    
    W_IntObject --> intval
    
    ValidRange["Valid Range:<br/>-sys.maxint-1 to sys.maxint"]
    
    intval -.->|"constrained by"| ValidRange
```

The `intval` field stores a signed integer using the platform's native integer type. The valid range is enforced by `is_valid_int()` checks throughout the codebase.

**Sources:** [pypy/objspace/std/intobject.py:349-356](), [rpython/rlib/rarithmetic.py:164-169]()

### Overflow Handling

When integer operations would exceed `sys.maxint`, PyPy automatically promotes the result to `W_LongObject`:

```mermaid
graph TD
    Start["Integer Operation<br/>(e.g., add, mul, pow)"]
    Check{"Result fits<br/>in machine int?"}
    ReturnInt["Return W_IntObject"]
    Overflow["OverflowError caught"]
    Recover{"W_SmallLongObject<br/>available?"}
    SmallLong["Return W_SmallLongObject<br/>(r_longlong)"]
    BigLong["Convert to W_LongObject<br/>(rbigint)"]
    
    Start --> Check
    Check -->|Yes| ReturnInt
    Check -->|No| Overflow
    Overflow --> Recover
    Recover -->|Yes<br/>32-bit platform| SmallLong
    Recover -->|No| BigLong
```

The overflow handling is implemented using `ovfcheck()` from RPython's arithmetic library, which detects when operations overflow:

**Key functions:**
- `ovfcheck(x + y)`: Checks addition for overflow [rpython/rlib/rarithmetic.py:172-183]()
- `_make_ovf2long(opname)`: Factory for overflow handlers [pypy/objspace/std/intobject.py:321-346]()
- `_pow_ovf2long()`: Handles power overflow [pypy/objspace/std/intobject.py:303-318]()

**Sources:** [pypy/objspace/std/intobject.py:541-562](), [rpython/rlib/rarithmetic.py:172-183]()

### Arithmetic Operations

Integer arithmetic operations are implemented as descriptor methods that perform checked arithmetic:

| Operation | Method | Overflow Behavior |
|-----------|--------|-------------------|
| Addition | `descr_add` | Promotes to long |
| Subtraction | `descr_sub` | Promotes to long |
| Multiplication | `descr_mul` | Promotes to long |
| Division | `descr_floordiv`, `descr_truediv` | Float for truediv |
| Power | `descr_pow` | May promote to long |
| Bitwise | `descr_and`, `descr_or`, `descr_xor` | No overflow |
| Shifts | `descr_lshift`, `descr_rshift` | lshift promotes to long |

**Sources:** [pypy/objspace/std/intobject.py:541-681]()

## Arbitrary Precision Integer Type: W_LongObject

`W_LongObject` wraps the `rbigint` class to provide Python's unlimited-precision integer arithmetic.

### Structure

```mermaid
graph TB
    W_LongObject["W_LongObject<br/>(Python-level wrapper)"]
    num["num: rbigint<br/>(immutable)"]
    
    rbigint["rbigint<br/>(digit array)"]
    digits["_digits: list<br/>(digit storage)"]
    size["_size: int<br/>(signed length)"]
    
    W_LongObject --> num
    num --> rbigint
    rbigint --> digits
    rbigint --> size
    
    Sign["sign = intsign(_size)<br/>magnitude = abs(_size)"]
    size -.->|"encodes"| Sign
```

`W_LongObject` is an immutable wrapper around `rbigint`. All arithmetic operations create new instances rather than modifying existing ones.

**Sources:** [pypy/objspace/std/longobject.py:213-293](), [rpython/rlib/rbigint.py:154-166]()

### Operations

The `W_LongObject` class delegates most operations to `rbigint`:

**Key methods:**
- `asbigint()`: Returns the wrapped `rbigint` [pypy/objspace/std/longobject.py:289-290]()
- `descr_add()`, `descr_mul()`, etc.: Arithmetic operations [pypy/objspace/std/longobject.py:196-210]()
- `_truediv()`: Division returning float [pypy/objspace/std/longobject.py:82-91]()

**Sources:** [pypy/objspace/std/longobject.py:213-293]()

## The rbigint Implementation

`rbigint` is PyPy's core arbitrary-precision integer implementation, located in RPython's standard library. It is one of the most important components in the system (importance score: 234.54).

### Digit Representation

```mermaid
graph TB
    subgraph "Digit System"
        SHIFT["SHIFT<br/>(31 or 63 bits)"]
        MASK["MASK = (1 << SHIFT) - 1"]
        Support["SUPPORT_INT128<br/>(determines SHIFT)"]
    end
    
    subgraph "Storage Types"
        UDIGIT_TYPE["UDIGIT_TYPE<br/>(r_uint or r_ulonglong)"]
        STORE_TYPE["STORE_TYPE<br/>(Signed or LONGLONG)"]
        LONG_TYPE["LONG_TYPE<br/>(LONGLONG or __INT128_T)"]
    end
    
    subgraph "Digit Array"
        digits["_digits: list<br/>(base 2^SHIFT)"]
        digit0["digit[0]: least significant"]
        digit1["digit[1]"]
        digitN["digit[n]: most significant"]
        
        digits --> digit0
        digits --> digit1
        digits --> digitN
    end
    
    Support -.->|"determines"| SHIFT
    SHIFT -.->|"defines"| MASK
    SHIFT -.->|"selects"| UDIGIT_TYPE
    UDIGIT_TYPE -.->|"stored as"| STORE_TYPE
```

The representation is platform-dependent:
- **With `int128` support (64-bit):** `SHIFT=63`, digits are 63 bits [rpython/rlib/rbigint.py:23-37]()
- **Without `int128` support:** `SHIFT=31`, digits are 31 bits [rpython/rlib/rbigint.py:38-48]()

This allows PyPy to efficiently multiply two digits and store the result without overflow using wider types (`LONG_TYPE`).

**Sources:** [rpython/rlib/rbigint.py:18-51]()

### Digit Access Methods

The `rbigint` class provides several methods for accessing digits:

```mermaid
graph LR
    rbigint["rbigint instance"]
    
    digit["digit(x)<br/>(returns int)"]
    widedigit["widedigit(x)<br/>(returns LONG_TYPE)"]
    udigit["udigit(x)<br/>(returns unsigned)"]
    uwidedigit["uwidedigit(x)<br/>(returns ULONG_TYPE)"]
    setdigit["setdigit(x, val)<br/>(sets digit)"]
    numdigits["numdigits()<br/>(returns abs(size))"]
    
    rbigint --> digit
    rbigint --> widedigit
    rbigint --> udigit
    rbigint --> uwidedigit
    rbigint --> setdigit
    rbigint --> numdigits
```

These methods are all inlined (`_always_inline_`) for performance.

**Sources:** [rpython/rlib/rbigint.py:186-221]()

### Construction Methods

`rbigint` provides multiple static factory methods:

| Method | Purpose | Source |
|--------|---------|--------|
| `fromint(intval)` | From signed int | [rbigint.py:225-266]() |
| `frombool(b)` | From boolean | [rbigint.py:270-274]() |
| `fromfloat(dval)` | From float | [rbigint.py:283-312]() |
| `fromrarith_int(i)` | From rarithmetic int types | [rbigint.py:317-320]() |
| `fromdecimalstr(s)` | Parse decimal string | [rbigint.py:324-327]() |
| `fromstr(s, base)` | Parse with base | [rbigint.py:331-344]() |
| `frombytes(s, byteorder, signed)` | From byte string | [rbigint.py:352-389]() |

**Sources:** [rpython/rlib/rbigint.py:223-389]()

### Core Arithmetic Algorithms

#### Addition and Subtraction

Addition and subtraction are implemented by `_x_add()` and `_x_sub()` helper functions that operate on magnitudes:

```mermaid
graph TD
    add["add(other)"]
    check_signs{"Signs equal?"}
    x_add["_x_add()<br/>(digit-by-digit addition)"]
    x_sub["_x_sub()<br/>(digit-by-digit subtraction)"]
    result["Set sign<br/>Return rbigint"]
    
    add --> check_signs
    check_signs -->|Yes| x_add
    check_signs -->|No| x_sub
    x_add --> result
    x_sub --> result
```

The digit-by-digit algorithm with carry propagation:
1. Iterate through digits of both operands
2. Add/subtract digits with carry from previous position
3. Propagate carry to next position
4. Normalize result (remove leading zeros)

**Sources:** [rpython/rlib/rbigint.py:681-745]()

#### Multiplication

PyPy implements multiple multiplication algorithms based on operand size:

```mermaid
graph TD
    mul["mul(other)"]
    size_check{"Both operands<br/>small?"}
    single_digit{"One operand<br/>single digit?"}
    karatsuba_check{"Size ><br/>KARATSUBA_CUTOFF?"}
    
    x_mul_single["_x_mul(digit)<br/>(schoolbook * digit)"]
    x_mul["_x_mul()<br/>(schoolbook)"]
    k_mul["_k_mul()<br/>(Karatsuba O(n^1.585))"]
    
    mul --> size_check
    size_check -->|"Yes"| single_digit
    size_check -->|"No"| karatsuba_check
    single_digit -->|"Yes"| x_mul_single
    single_digit -->|"No"| karatsuba_check
    karatsuba_check -->|"< CUTOFF"| x_mul
    karatsuba_check -->|">= CUTOFF"| k_mul
```

Constants:
- `KARATSUBA_CUTOFF`: 38 (32-bit) or 19 (64-bit) [rpython/rlib/rbigint.py:85-90]()
- Karatsuba is O(n^1.585) vs O(n^2) for schoolbook multiplication

**Sources:** [rpython/rlib/rbigint.py:747-786]()

#### Division and Modulo

Division is the most complex operation, with multiple implementations:

```mermaid
graph TD
    divmod["divmod(other)"]
    check_size{"Operand ratio"}
    special_case{"other.numdigits() == 1?"}
    
    int_divmod["int_divmod()<br/>(optimized int divisor)"]
    divmod_small["_divmod_small()<br/>(_divrem())"]
    divmod_big["divmod_big()<br/>(recursive algorithm)"]
    
    divmod --> check_size
    check_size -->|"self > 1.2 * other"| divmod_big
    check_size -->|"otherwise"| special_case
    special_case -->|"Yes"| int_divmod
    special_case -->|"No"| divmod_small
```

**Key algorithms:**
- `_divrem()`: Standard long division [rpython/rlib/rbigint.py:990-999]()
- `_divrem1()`: Optimized single-digit divisor [rpython/rlib/rbigint.py:873-882]()
- `divmod_big()`: Recursive divide-and-conquer for large numbers [rpython/rlib/rbigint.py:982-990]()

**Sources:** [rpython/rlib/rbigint.py:954-1032]()

### Conversion Methods

`rbigint` provides conversions to native types with overflow checking:

| Method | Target Type | Overflow Behavior |
|--------|------------|-------------------|
| `toint()` | `int` | Raises `OverflowError` |
| `tolonglong()` | `r_longlong` | Raises `OverflowError` |
| `touint()` | `r_uint` | Raises `ValueError` (negative) or `OverflowError` |
| `tofloat()` | `float` | Raises `OverflowError` |
| `uintmask()` | `r_uint` | Truncates (no error) |
| `ulonglongmask()` | `r_ulonglong` | Truncates (no error) |

**Sources:** [rpython/rlib/rbigint.py:465-549]()

### String Formatting

`rbigint` supports conversion to strings in various bases:

```mermaid
graph LR
    rbigint["rbigint"]
    
    str_method["str(max_str_digits)<br/>(base 10)"]
    repr_method["repr()<br/>(base 10 + 'L')"]
    format_method["format(digits, prefix, suffix)<br/>(arbitrary base)"]
    
    _format["_format()<br/>(implements conversion)"]
    
    rbigint --> str_method
    rbigint --> repr_method
    rbigint --> format_method
    
    str_method --> _format
    repr_method --> _format
    format_method --> _format
```

The `format()` method accepts a `digits` string where each character represents the corresponding digit value in the target base.

**Sources:** [rpython/rlib/rbigint.py:552-571]()

## Small Long Optimization: W_SmallLongObject

On 32-bit platforms, `W_SmallLongObject` stores values that exceed `sys.maxint` but fit in a 64-bit `r_longlong`, avoiding the overhead of digit arrays.

```mermaid
graph TB
    subgraph "32-bit Platform"
        W_IntObject_32["W_IntObject<br/>(-2^31 to 2^31-1)"]
        W_SmallLongObject_32["W_SmallLongObject<br/>(-2^63 to 2^63-1)"]
        W_LongObject_32["W_LongObject<br/>(> 2^63)"]
    end
    
    subgraph "64-bit Platform"
        W_IntObject_64["W_IntObject<br/>(-2^63 to 2^63-1)"]
        W_LongObject_64["W_LongObject<br/>(> 2^63)"]
        NoSmallLong["W_SmallLongObject<br/>(not used)"]
    end
    
    W_IntObject_32 -.->|overflow| W_SmallLongObject_32
    W_SmallLongObject_32 -.->|overflow| W_LongObject_32
    W_IntObject_64 -.->|overflow| W_LongObject_64
```

The `W_SmallLongObject` class is only instantiated on 32-bit platforms where `LONG_BIT < 64`. The `_recover_with_smalllong()` helper function determines when to use it.

**Sources:** [pypy/objspace/std/smalllongobject.py:22-46](), [pypy/objspace/std/intobject.py:321-346]()

## Floating Point Type: W_FloatObject

`W_FloatObject` represents Python's `float` type using IEEE 754 double-precision floating point.

### Structure

```mermaid
graph LR
    W_FloatObject["W_FloatObject"]
    floatval["floatval: float<br/>(IEEE 754 double)"]
    
    W_FloatObject --> floatval
    
    Special["Special values:<br/>inf, -inf, nan"]
    floatval -.->|"may be"| Special
```

**Sources:** [pypy/objspace/std/floatobject.py:142-161]()

### Float-Integer Conversions

Converting floats to integers requires careful overflow checking:

```mermaid
graph TD
    float_to_int["Float to Integer"]
    check{"Is integer<br/>in range?"}
    isfinite{"isfinite(f)?"}
    
    use_int["Use W_IntObject<br/>(ovfcheck_float_to_int)"]
    use_long["Use W_LongObject<br/>(rbigint.fromfloat)"]
    error["Raise OverflowError<br/>(inf) or ValueError (nan)"]
    
    float_to_int --> isfinite
    isfinite -->|No| error
    isfinite -->|Yes| check
    check -->|"fits in int"| use_int
    check -->|"exceeds int"| use_long
```

**Key functions:**
- `ovfcheck_float_to_int()`: Checks if float fits in int [rpython/rlib/rarithmetic.py:201-209]()
- `rbigint.fromfloat()`: Converts float to arbitrary precision [rpython/rlib/rbigint.py:283-312]()
- `W_FloatObject.descr_trunc()`: Implements `__trunc__` [pypy/objspace/std/floatobject.py:427-433]()

**Sources:** [pypy/objspace/std/floatobject.py:427-433](), [rpython/rlib/rarithmetic.py:193-209]()

### Float-Float Comparisons with Integers

When comparing floats to integers, PyPy uses optimized comparison that avoids full conversions:

```mermaid
graph TD
    compare["Float vs Integer"]
    fits_48bit{"Int fits in<br/>48 bits?"}
    convert_to_float["Compare as floats<br/>(direct conversion)"]
    use_rbigint["Compare via rbigint<br/>(do_compare_bigint)"]
    
    compare --> fits_48bit
    fits_48bit -->|Yes| convert_to_float
    fits_48bit -->|No| use_rbigint
```

The 48-bit threshold ensures the integer can be exactly represented as a double without precision loss (since doubles have 53 bits of mantissa precision).

**Sources:** [pypy/objspace/std/floatobject.py:93-139]()

## Complex Number Type: W_ComplexObject

`W_ComplexObject` represents Python's `complex` type as a pair of IEEE 754 doubles.

```mermaid
graph LR
    W_ComplexObject["W_ComplexObject"]
    realval["realval: float"]
    imagval["imagval: float"]
    
    W_ComplexObject --> realval
    W_ComplexObject --> imagval
```

Complex arithmetic operations use helper functions from `rpython.rlib.rcomplex`:
- `rcomplex.c_div()`: Complex division [pypy/objspace/std/complexobject.py:228-230]()
- `rcomplex.c_pow()`: Complex power [pypy/objspace/std/complexobject.py:241-243]()

For integer powers, `W_ComplexObject` implements an optimized `pow_positive_int()` method that performs exponentiation by squaring.

**Sources:** [pypy/objspace/std/complexobject.py:202-262]()

## JIT Optimization of Arithmetic

PyPy's JIT compiler heavily optimizes numeric operations. The interpreter provides specialized fast paths for integer operations:

```mermaid
graph TD
    bytecode["Python Bytecode<br/>(BINARY_ADD, etc.)"]
    check_types{"Both W_IntObject?"}
    
    fast_path["int_BINARY_ADD()<br/>(direct machine add)"]
    overflow_check{"Overflow?"}
    inline_promote["Inline promotion<br/>to W_LongObject"]
    generic["Generic space.add()<br/>(handles all types)"]
    
    bytecode --> check_types
    check_types -->|Yes| fast_path
    check_types -->|No| generic
    fast_path --> overflow_check
    overflow_check -->|No| inline_promote
    overflow_check -->|Yes| inline_promote
```

The fast paths are implemented in `pypy/objspace/std/frame.py` and use `ovfcheck()` to detect overflow inline, converting to long only when necessary.

**Key optimizations:**
- `int_BINARY_ADD`: Optimized integer addition [pypy/objspace/std/frame.py:57]()
- `int_BINARY_SUBTRACT`: Optimized integer subtraction [pypy/objspace/std/frame.py:59]()
- Integer operations avoid method calls when both operands are `W_IntObject`

**Sources:** [pypy/objspace/std/frame.py:26-61]()

## Summary of Type Transitions

```mermaid
graph TD
    Int["W_IntObject<br/>(machine int)"]
    SmallLong["W_SmallLongObject<br/>(r_longlong, 32-bit only)"]
    Long["W_LongObject<br/>(rbigint)"]
    Float["W_FloatObject<br/>(double)"]
    Complex["W_ComplexObject<br/>(double pair)"]
    
    Int -->|"overflow<br/>(32-bit)"| SmallLong
    Int -->|"overflow<br/>(64-bit)"| Long
    SmallLong -->|overflow| Long
    
    Int -.->|"truediv"| Float
    Long -.->|"truediv"| Float
    Float -.->|"trunc"| Int
    Float -.->|"trunc<br/>(overflow)"| Long
    
    Int -.->|"complex(x)"| Complex
    Float -.->|"complex(x)"| Complex
    Long -.->|"complex(x)"| Complex
```

**Sources:** [pypy/objspace/std/intobject.py:154-346](), [pypy/objspace/std/longobject.py:82-91](), [pypy/objspace/std/floatobject.py:417-433]()

---

