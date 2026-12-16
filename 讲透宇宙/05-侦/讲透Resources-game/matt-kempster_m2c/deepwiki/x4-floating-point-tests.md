<!-- source: DeepWiki mcp.deepwiki.com · repo matt-kempster/m2c · extra page Floating Point Tests · fetched 2026-11-16 -->

# Floating Point Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/end_to_end/doubles/irix-g-mips1-out.c](tests/end_to_end/doubles/irix-g-mips1-out.c)
- [tests/end_to_end/doubles/irix-g-out.c](tests/end_to_end/doubles/irix-g-out.c)
- [tests/end_to_end/doubles/irix-o2-mips1-out.c](tests/end_to_end/doubles/irix-o2-mips1-out.c)
- [tests/end_to_end/doubles/irix-o2-out.c](tests/end_to_end/doubles/irix-o2-out.c)
- [tests/end_to_end/int-float-doublelit/irix-g-out.c](tests/end_to_end/int-float-doublelit/irix-g-out.c)
- [tests/end_to_end/int-float/irix-g-out.c](tests/end_to_end/int-float/irix-g-out.c)
- [tests/end_to_end/sqrt/irix-g-out.c](tests/end_to_end/sqrt/irix-g-out.c)
- [tests/end_to_end/sqrt/irix-o2-out.c](tests/end_to_end/sqrt/irix-o2-out.c)

</details>



## Purpose and Scope

This page documents the end-to-end tests that validate m2c's handling of floating-point operations, type conversions, and compiler-specific floating-point representations. These tests ensure correct decompilation of single-precision (`f32`) and double-precision (`f64`) arithmetic, type punning operations, and architecture-specific floating-point handling.

For tests covering other arithmetic operations like integer division and bitwise operations, see [Arithmetic and Operations Tests](#5.2.4). For type system tests involving structs and pointers, see [Type and Memory Tests](#5.2.2).

## Overview

The floating-point tests are located in `tests/end_to_end/` and validate several critical aspects:

- **Double-precision arithmetic**: Operations on 64-bit floating-point values
- **Type conversions**: Casting between integer and floating-point types
- **Type punning**: Bitwise reinterpretation of floating-point values as integers
- **MIPS1 double handling**: The `GLUE_F64()` macro for architectures without 64-bit FP registers
- **Compiler-specific representations**: Differences between IRIX compiler optimization levels

```mermaid
graph TB
    subgraph "Test Categories"
        Doubles["doubles/<br/>Double-precision tests"]
        IntFloat["int-float/<br/>Type conversion tests"]
        IntFloatDouble["int-float-doublelit/<br/>Double literal tests"]
        Sqrt["sqrt/<br/>Fast inverse sqrt"]
    end
    
    subgraph "Key Concepts Tested"
        TypePunning["Type Punning<br/>(bitwise f32/s32)"]
        Glue["GLUE_F64<br/>MIPS1 double handling"]
        Conversions["Type Conversions<br/>(f32)(f64)(s32)"]
        Literals["Floating Literals<br/>1.5f, 7.0, 5.0"]
    end
    
    subgraph "Compiler Variants"
        O2["irix-o2<br/>Optimized"]
        G["irix-g<br/>Debug"]
        O2Mips1["irix-o2-mips1<br/>MIPS1 target"]
        GMips1["irix-g-mips1<br/>MIPS1 debug"]
    end
    
    Doubles --> Glue
    Doubles --> Conversions
    Doubles --> Literals
    
    Sqrt --> TypePunning
    
    IntFloat --> Conversions
    IntFloatDouble --> Conversions
    IntFloatDouble --> Literals
    
    Doubles --> O2
    Doubles --> G
    Doubles --> O2Mips1
    Doubles --> GMips1
    
    Sqrt --> O2
    Sqrt --> G
    
    IntFloat --> G
    IntFloatDouble --> G
```

**Sources:** [tests/end_to_end/doubles/](), [tests/end_to_end/sqrt/](), [tests/end_to_end/int-float/](), [tests/end_to_end/int-float-doublelit/]()

## Test Categories

### Double-Precision Tests

The `doubles/` directory contains tests for 64-bit floating-point operations. These tests validate complex arithmetic expressions, comparisons, and compiler-specific double handling.

| Test File Pattern | Purpose |
|-------------------|---------|
| `irix-o2-out.c` | Standard MIPS with 64-bit FP registers |
| `irix-o2-mips1-out.c` | MIPS1 without 64-bit FP registers |
| `irix-g-out.c` | Debug mode with minimal optimization |
| `irix-g-mips1-out.c` | MIPS1 debug mode |

**Key Features Tested:**
- Double-precision arithmetic: `arg0 * arg0`, `arg0 / arg4`, `temp_f0 - 7.0`
- Integer-to-double conversion: `(f64) arg2 * arg0`
- Double comparisons: `temp_f0 < arg4`, `temp_f0 == arg4`, `temp_f0 > 9.0`
- Global double variables: `extern f64 D_410150`

**Sources:** [tests/end_to_end/doubles/irix-o2-out.c](), [tests/end_to_end/doubles/irix-o2-mips1-out.c](), [tests/end_to_end/doubles/irix-g-out.c](), [tests/end_to_end/doubles/irix-g-mips1-out.c]()

### Type Conversion Tests

The `int-float/` and `int-float-doublelit/` directories test conversions between integer and floating-point types.

```mermaid
graph LR
    subgraph "Type Conversion Patterns"
        IntToFloat["(f32) arg1<br/>Integer to float"]
        FloatToInt["(s32) arg0<br/>Float to integer"]
        FloatToDouble["(f64) arg2<br/>Float to double promotion"]
        DoubleToFloat["(f32) ((f64) arg2 + 5.0)<br/>Double literal arithmetic"]
        IntArithToFloat["(f32) (arg3 + 3)<br/>Integer arithmetic to float"]
    end
    
    IntToFloat --> FloatArith["Floating-point arithmetic"]
    FloatToInt --> IntStorage["Integer storage"]
    FloatToDouble --> DoubleArith["Double-precision ops"]
    DoubleToFloat --> FloatStorage["Float storage"]
    IntArithToFloat --> FloatArith
```

**Sources:** [tests/end_to_end/int-float/irix-g-out.c:1-9](), [tests/end_to_end/int-float-doublelit/irix-g-out.c:1-13]()

### Special Operations Tests

The `sqrt/` directory contains the famous fast inverse square root algorithm, which heavily uses type punning.

**Sources:** [tests/end_to_end/sqrt/irix-g-out.c](), [tests/end_to_end/sqrt/irix-o2-out.c]()

## Key Decompilation Concepts

### GLUE_F64 Macro

On MIPS1 architectures, which lack 64-bit floating-point registers, doubles are stored in pairs of 32-bit registers. m2c uses the `GLUE_F64()` macro to represent this:

```c
// MIPS1 representation
GLUE_F64(phi_f3, 0U)
```

This construct appears when:
1. A double value is being constructed from two 32-bit parts
2. Only the high word is computed (low word is often zero)
3. The compiler is optimizing double operations on MIPS1

**Example from doubles test:**
```c
// Standard MIPS (64-bit FP registers)
D_410150 = 5.0;  // [tests/end_to_end/doubles/irix-o2-out.c:13]()

// MIPS1 (32-bit FP registers)
D_410150 = GLUE_F64(phi_f3, 0U);  // [tests/end_to_end/doubles/irix-o2-mips1-out.c:13]()
```

The `phi_f3` variable holds the high 32 bits of the double's IEEE 754 representation:
- `0x40140000U` = 5.0 (high word)
- `0x40180000U` = 6.0 (high word)

**Sources:** [tests/end_to_end/doubles/irix-o2-mips1-out.c:13-14](), [tests/end_to_end/doubles/irix-g-mips1-out.c:10-16]()

### Type Punning with Bitwise Casts

Type punning is the reinterpretation of a value's bit pattern as a different type. m2c represents this with `(bitwise TYPE)` casts:

```mermaid
graph TB
    subgraph "Type Punning in Fast Inverse Sqrt"
        FloatBits["Float value: sp4"]
        IntReinterpret["(bitwise s32) sp4<br/>Reinterpret as integer"]
        BitShift[">> 1<br/>Right shift bits"]
        MagicConst["0x5F3759DF -<br/>Magic constant"]
        BackToFloat["(bitwise f32) spC<br/>Reinterpret as float"]
    end
    
    FloatBits --> IntReinterpret
    IntReinterpret --> BitShift
    BitShift --> MagicConst
    MagicConst --> BackToFloat
```

**Example from sqrt test:**
```c
spC = 0x5F3759DF - ((bitwise s32) spC >> 1);  // [tests/end_to_end/sqrt/irix-g-out.c:11]()
sp4 = (1.5f - (sp8 * (bitwise f32) sp4 * (bitwise f32) sp4)) * (bitwise f32) sp4;  // [tests/end_to_end/sqrt/irix-g-out.c:13]()
```

The `(bitwise s32)` cast allows bit-level operations on the float's IEEE 754 representation, while `(bitwise f32)` converts back for arithmetic operations.

**Sources:** [tests/end_to_end/sqrt/irix-g-out.c:11-13](), [tests/end_to_end/sqrt/irix-o2-out.c:7-9]()

### Floating-Point Literal Handling

m2c distinguishes between float and double literals based on the suffix:

| Literal | Type | Example Usage |
|---------|------|---------------|
| `1.5f` | `f32` (single-precision) | `sp0 = 1.5f;` |
| `5.0` | `f64` (double-precision) | `((f64) arg2 + 5.0)` |
| `0.0f` | `f32` zero | `arg2 += 0.0f;` |
| `0.0` | `f64` zero | `((f64) arg2 + 0.0)` |

The distinction matters for type conversions and compiler behavior:

```c
// Explicit double arithmetic, then cast to float
arg2 = (f32) ((f64) arg2 + 5.0);   // [tests/end_to_end/int-float-doublelit/irix-g-out.c:8]()

// Direct float arithmetic
arg2 += 0.0f;                       // [tests/end_to_end/int-float-doublelit/irix-g-out.c:10]()
```

**Sources:** [tests/end_to_end/int-float-doublelit/irix-g-out.c:8-11](), [tests/end_to_end/doubles/irix-o2-out.c:7]()

## Compiler-Specific Behaviors

### Debug vs. Optimized Code

Debug builds (`irix-g`) and optimized builds (`irix-o2`) produce different decompiled output:

**Debug Mode Characteristics:**
- More stack variables: `sp8`, `sp0` (compiler-managed)
- Explicit intermediate storage
- Comments indicating compiler management: `/* compiler-managed */`
- Less aggressive constant folding

**Optimized Mode Characteristics:**
- Fewer temporaries
- Direct constant usage
- More compact expressions

**Example comparison:**

```c
// irix-g (debug): Uses stack variable
sp0 = 1.5f;
sp4 = (sp0 - (sp8 * (bitwise f32) sp4 * (bitwise f32) sp4)) * (bitwise f32) sp4;
// [tests/end_to_end/sqrt/irix-g-out.c:7-13]()

// irix-o2 (optimized): Inline constant
sp4 = (1.5f - (arg0 * 0.5f * (bitwise f32) spC * (bitwise f32) spC)) * (bitwise f32) spC;
// [tests/end_to_end/sqrt/irix-o2-out.c:9]()
```

**Sources:** [tests/end_to_end/sqrt/irix-g-out.c:1-15](), [tests/end_to_end/sqrt/irix-o2-out.c:1-10]()

### MIPS1 vs. Standard MIPS

The key difference is how doubles are represented:

```mermaid
graph LR
    subgraph "Standard MIPS (mips2+)"
        Direct["Direct assignment<br/>D_410150 = 5.0"]
        Return["Direct return<br/>return 5.0"]
    end
    
    subgraph "MIPS1"
        Split["Split registers<br/>phi_f3 = high word"]
        Glue["GLUE_F64(phi_f3, 0U)"]
        Assignment["D_410150 = GLUE_F64(...)"]
        ReturnGlue["return GLUE_F64(...)"]
    end
    
    Direct -.equivalent.-> Assignment
    Return -.equivalent.-> ReturnGlue
```

**Standard MIPS:**
```c
D_410180 = sp0;
return sp0;  // [tests/end_to_end/doubles/irix-g-out.c:14-15]()
```

**MIPS1:**
```c
D_4101B0 = (f64) sp0;
return (bitwise f64) sp0;  // [tests/end_to_end/doubles/irix-g-mips1-out.c:15-16]()
```

The MIPS1 version may also show:
- Explicit casts: `(f64) sp0`
- Bitwise interpretation: `(bitwise f64) sp0`
- Undefined symbols: `unksp4 = 0.0f` (low word of double)

**Sources:** [tests/end_to_end/doubles/irix-g-out.c:14-15](), [tests/end_to_end/doubles/irix-g-mips1-out.c:10-16](), [tests/end_to_end/doubles/irix-o2-mips1-out.c:13-18]()

## Notable Test Cases

### Fast Inverse Square Root

The `sqrt/` test case implements the famous Quake III inverse square root algorithm, which demonstrates:

1. **Type punning**: Converting float to int for bit manipulation
2. **Magic constant**: `0x5F3759DF` for initial approximation
3. **Newton-Raphson iteration**: Single iteration for refinement
4. **Mixed arithmetic**: Bitwise operations and floating-point math

**Complete algorithm structure:**
```c
sp0 = 1.5f;                                           // Constant for iteration
sp8 = arg0 * 0.5f;                                    // x * 0.5
spC = 0x5F3759DF - ((bitwise s32) sp4 >> 1);         // Magic bit hack
sp4 = (sp0 - (sp8 * (bitwise f32) sp4 * (bitwise f32) sp4)) * (bitwise f32) sp4;  // Newton iteration
// [tests/end_to_end/sqrt/irix-g-out.c:7-13]()
```

**Sources:** [tests/end_to_end/sqrt/irix-g-out.c:1-15](), [tests/end_to_end/sqrt/irix-o2-out.c:1-10]()

### Complex Double Expression

The `doubles/` test demonstrates a complex expression with multiple operations:

```c
temp_f0 = (((f64) arg2 * arg0) + (arg0 / arg4)) - 7.0;
// [tests/end_to_end/doubles/irix-o2-out.c:7]()
```

This single line tests:
- Integer to double conversion: `(f64) arg2`
- Double multiplication: `arg2 * arg0`
- Double division: `arg0 / arg4`
- Double addition and subtraction
- Operator precedence

**Sources:** [tests/end_to_end/doubles/irix-o2-out.c:7](), [tests/end_to_end/doubles/irix-g-out.c:7-8]()

### Multiple Conversion Paths

The `int-float-doublelit/` test shows different paths for adding constants:

```c
arg2 = (f32) ((f64) arg2 + 5.0);    // Via double
arg2 = (f32) ((f64) arg2 + 0.0);    // Via double (zero)
arg2 += 0.0f;                        // Direct float
arg2 = (f32) ((f64) arg2 + D_400180);  // Via double (global)
// [tests/end_to_end/int-float-doublelit/irix-g-out.c:8-11]()
```

This tests m2c's ability to:
- Recognize when double precision is used for float arithmetic
- Distinguish between float and double literals
- Handle global floating-point variables
- Represent explicit type conversions

**Sources:** [tests/end_to_end/int-float-doublelit/irix-g-out.c:8-12]()

## Test Structure

Each floating-point test follows the standard end-to-end test format:

1. **Source assembly**: Original `.s` file (not shown in provided files)
2. **Expected output**: Multiple `.c` files for different compiler configurations
3. **Validation**: m2c's output is compared against expected output using `run_tests.py`

The test names encode the compiler configuration:
- `irix-o2`: IRIX compiler with `-O2` optimization
- `irix-g`: IRIX compiler with `-g` (debug symbols)
- `mips1`: Target MIPS1 architecture (no 64-bit FP registers)

For more information on how these tests are executed and validated, see [Test Orchestration](#5.1).

**Sources:** [tests/end_to_end/doubles/](), [tests/end_to_end/sqrt/](), [tests/end_to_end/int-float/](), [tests/end_to_end/int-float-doublelit/]()

---

