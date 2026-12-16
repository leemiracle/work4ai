<!-- source: DeepWiki mcp.deepwiki.com · repo matt-kempster/m2c · extra page Arithmetic and Operations Tests · fetched 2026-11-16 -->

# Arithmetic and Operations Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/end_to_end/andor_assignment/irix-g-out.c](tests/end_to_end/andor_assignment/irix-g-out.c)
- [tests/end_to_end/andor_assignment/irix-g.s](tests/end_to_end/andor_assignment/irix-g.s)
- [tests/end_to_end/andor_assignment/irix-o2-out.c](tests/end_to_end/andor_assignment/irix-o2-out.c)
- [tests/end_to_end/andor_assignment/irix-o2.s](tests/end_to_end/andor_assignment/irix-o2.s)
- [tests/end_to_end/andor_assignment/orig.c](tests/end_to_end/andor_assignment/orig.c)
- [tests/end_to_end/gcc-division/gcc-o2-flags.txt](tests/end_to_end/gcc-division/gcc-o2-flags.txt)
- [tests/end_to_end/gcc-division/gcc-o2-out.c](tests/end_to_end/gcc-division/gcc-o2-out.c)
- [tests/end_to_end/gcc-division/gcc-o2.s](tests/end_to_end/gcc-division/gcc-o2.s)
- [tests/end_to_end/gcc-division/irix-g-flags.txt](tests/end_to_end/gcc-division/irix-g-flags.txt)
- [tests/end_to_end/gcc-division/irix-g-out.c](tests/end_to_end/gcc-division/irix-g-out.c)
- [tests/end_to_end/gcc-division/irix-g.s](tests/end_to_end/gcc-division/irix-g.s)
- [tests/end_to_end/gcc-division/irix-o2-flags.txt](tests/end_to_end/gcc-division/irix-o2-flags.txt)
- [tests/end_to_end/gcc-division/irix-o2-out.c](tests/end_to_end/gcc-division/irix-o2-out.c)
- [tests/end_to_end/gcc-division/irix-o2.s](tests/end_to_end/gcc-division/irix-o2.s)
- [tests/end_to_end/gcc-division/mwcc-o4p.s](tests/end_to_end/gcc-division/mwcc-o4p.s)
- [tests/end_to_end/gcc-division/orig.c](tests/end_to_end/gcc-division/orig.c)

</details>



This document describes the end-to-end tests that validate m2c's ability to decompile arithmetic operations and bitwise/logical operations. These tests focus on compiler optimizations for division, modulo, and complex boolean expressions with side effects.

For tests covering control flow constructs, see [Control Flow Tests](#5.2.1). For type-related tests, see [Type and Memory Tests](#5.2.2).

## Purpose and Scope

Arithmetic and operations tests verify that m2c correctly recognizes and decompiles:
- **Compiler-optimized division and modulo operations**: Compilers replace division by constants with multiplication by reciprocals, shifts, and adjustments. m2c must recognize these patterns and emit readable division/modulo expressions.
- **Short-circuit boolean evaluation**: Tests verify correct decompilation of `&&` and `||` operators with side effects.
- **Bitwise operations**: Tests cover bit manipulation patterns used in arithmetic optimization.

These tests are critical because arithmetic operations are rarely implemented as direct hardware instructions when optimization is enabled. The decompiler must reverse-engineer the optimization patterns to produce readable C code.

## Division and Modulo Optimization Patterns

### Test Structure

The `gcc-division` test suite validates division and modulo decompilation across multiple data types and compilers. The test is organized into separate functions for each combination of operation and data type.

```mermaid
graph TB
    test["test()"]
    test --> test_s8["test_s8()<br/>Signed 8-bit division/modulo"]
    test --> test_s16["test_s16()<br/>Signed 16-bit division/modulo"]
    test --> test_s32_div["test_s32_div()<br/>Signed 32-bit division"]
    test --> test_s32_mod["test_s32_mod()<br/>Signed 32-bit modulo"]
    test --> test_u32_div["test_u32_div()<br/>Unsigned 32-bit division"]
    test --> test_u32_mod["test_u32_mod()<br/>Unsigned 32-bit modulo"]
    
    test_s8 --> patterns_s["Signed division patterns:<br/>reciprocal multiplication<br/>sign adjustment<br/>shift operations"]
    test_u32_div --> patterns_u["Unsigned division patterns:<br/>reciprocal multiplication<br/>right shift for powers of 2<br/>MULTU_HI intrinsic"]
    test_s32_mod --> patterns_mod["Modulo patterns:<br/>division result multiplication<br/>subtraction from dividend<br/>bitwise AND for powers of 2"]
```

Sources: [tests/end_to_end/gcc-division/orig.c:1-287]()

### Signed Division Patterns

Compilers optimize signed division by constants using a combination of multiplication by a magic constant, shifts, and sign adjustments. The test validates m2c's recognition of these patterns for various divisors.

| Divisor Type | Optimization Pattern | Test Coverage |
|-------------|---------------------|---------------|
| Power of 2 (2, 4, 8, 16, 32) | Add bias for negative, right shift | [tests/end_to_end/gcc-division/irix-g-out.c:52-100]() |
| Small constants (3, 5, 7, 10) | Multiply by reciprocal, adjust sign | [tests/end_to_end/gcc-division/irix-g-out.c:53-60]() |
| Large constants (100, 1000, etc.) | Complex reciprocal multiplication | [tests/end_to_end/gcc-division/irix-g-out.c:84-92]() |
| Negative divisors (-2, -3, -5, etc.) | Negate result of positive division | [tests/end_to_end/gcc-division/irix-g-out.c:107-113]() |

**Key code patterns recognized:**

For division by 2 (signed):
```c
// Assembly pattern: bgez, addu, addiu, sra
// Decompiled output:
var_a0 = arg0;
if ((s32) var_a0 < 0) {
    var_a0 += 1;
}
foo((u32) ((s32) var_a0 >> 1));
```

For division by 3 (signed):
```c
// Assembly uses multiplication by 0x55555556 (magic constant)
// Decompiled output:
foo((u32) (arg0 / 3));
```

Sources: [tests/end_to_end/gcc-division/irix-g-out.c:48-114](), [tests/end_to_end/gcc-division/gcc-o2-out.c:55-146]()

### Unsigned Division Patterns

Unsigned division is simpler than signed division because no sign adjustment is needed. For powers of 2, compilers use right shifts directly. For other constants, they use unsigned multiplication with the high word of the result.

```mermaid
graph LR
    input["unsigned int u"]
    
    subgraph "Power of 2 Divisor"
        pow2["u / 2^n"]
        shift["u >> n"]
        pow2 --> shift
    end
    
    subgraph "General Divisor"
        gen["u / d"]
        mulhi["MULTU_HI(u, magic)"]
        adjust["Adjust and shift"]
        gen --> mulhi --> adjust
    end
    
    input --> pow2
    input --> gen
```

The test includes special cases for large divisors near `INT_MAX`:
- Division by `0x7FFFFFFF` (2147483647)
- Division by `0x80000000` (2147483648) - reduces to `u >> 31`
- Division by `0xFFFFFFFF` (4294967295) - handled specially

Sources: [tests/end_to_end/gcc-division/irix-g-out.c:178-229](), [tests/end_to_end/gcc-division/gcc-o2-out.c:241-305]()

### Modulo Operation Patterns

Modulo operations are typically implemented as `dividend - (quotient * divisor)`. For powers of 2, compilers optimize unsigned modulo to bitwise AND.

**Unsigned modulo optimization:**
```c
// u % 2 becomes:
foo(u & 1);

// u % 16 becomes:
foo(u & 0xF);

// u % 0x40000000 becomes:
foo(u & 0x3FFFFFFF);
```

**Signed modulo pattern:**
```c
// For non-power-of-2:
var_a0 = arg0;
if (arg0 < 0) {
    var_a0 = arg0 + 3;
}
foo(arg0 - ((var_a0 >> 2) * 4));  // arg0 % 4
```

Sources: [tests/end_to_end/gcc-division/irix-g-out.c:231-282](), [tests/end_to_end/gcc-division/gcc-o2-out.c:148-239]()

## Boolean Operations with Side Effects

The `andor_assignment` test validates m2c's handling of short-circuit evaluation and assignments within boolean expressions. This is particularly challenging because the assembly involves conditional branches that must be reconstructed into logical operators.

### Test Function Structure

```mermaid
graph TB
    test["test(a, b, c, d)"]
    
    subgraph "Variable Initialization"
        init["var1 = a + b<br/>var2 = b + c<br/>ret = 0"]
    end
    
    subgraph "Complex OR with Side Effects"
        or1["if (var1 ∣∣ var2 ∣∣<br/>(var2 = foo(var2)) ∣∣<br/>(var1 = 2, d))"]
        then1["ret = 1"]
        elif["else if (a)"]
        then2["ret = -1"]
        else1["else"]
        then3["ret = -2"]
    end
    
    subgraph "Complex AND with Side Effects"
        and1["if (var1 && var2 &&<br/>((var1 += var2), (var2 = foo(var1))) &&<br/>d)"]
        loop1["while (ret < 5)<br/>ret = (ret + 1) * 2<br/>ret += 5"]
    end
    
    subgraph "Final Complex Condition"
        and2["Similar AND pattern<br/>with different branches"]
    end
    
    test --> init --> or1
    or1 --> then1
    or1 --> elif --> then2
    or1 --> else1 --> then3
    init --> and1 --> loop1
    init --> and2
```

Sources: [tests/end_to_end/andor_assignment/orig.c:1-43]()

### Short-Circuit Evaluation Patterns

The test demonstrates several critical patterns:

**OR with function call side effect:**
```c
if (var1 || var2 || (var2 = foo(var2)) || (var1 = 2, d))
```

This assembly pattern uses multiple conditional branches:
1. `bnez $t2` - if var1 is non-zero, skip to then-block
2. `bnez $t3` - if var2 is non-zero, skip to then-block  
3. `jal func_00400090` - call foo(var2)
4. `bnez $t4` - if function result is non-zero, skip to then-block
5. Only if all fail, check remaining condition

**AND with comma operator side effects:**
```c
if (var1 && var2 && ((var1 += var2), (var2 = foo(var1))) && d)
```

The comma operator allows multiple expressions with side effects. The decompiler must recognize:
- The compound assignment `var1 += var2`
- The function call with assignment `var2 = foo(var1)`
- The proper ordering of these operations

Sources: [tests/end_to_end/andor_assignment/irix-o2-out.c:1-58](), [tests/end_to_end/andor_assignment/irix-g-out.c:1-48]()

### Conditional Branch Reconstruction

The assembly uses a series of conditional branches that must be reconstructed into C boolean expressions:

```mermaid
graph TD
    start["var1 && var2"]
    
    check1["beqz $t2"]
    check2["beqz $t3"]
    
    compound["var1 += var2<br/>var2 = foo(var1)"]
    
    check3["beqz $v0"]
    check4["beqz $t4"]
    
    success["Execute then-block"]
    fail["Skip to else-block"]
    
    start --> check1
    check1 -->|zero| fail
    check1 -->|non-zero| check2
    check2 -->|zero| fail
    check2 -->|non-zero| compound
    compound --> check3
    check3 -->|zero| fail
    check3 -->|non-zero| check4
    check4 -->|zero| fail
    check4 -->|non-zero| success
```

Sources: [tests/end_to_end/andor_assignment/irix-g.s:67-103]()

## Compiler-Specific Test Variants

Each test includes multiple compiler variants to ensure m2c handles different optimization strategies:

| Compiler | Test Files | Key Differences |
|----------|-----------|-----------------|
| IRIX GCC (-g) | `irix-g.s`, `irix-g-out.c` | Minimal optimization, direct division instructions for small divisors |
| IRIX GCC (-O2) | `irix-o2.s`, `irix-o2-out.c` | Full optimization, reciprocal multiplication patterns |
| GCC (-O2) | `gcc-o2.s`, `gcc-o2-out.c` | Similar to IRIX O2 but different magic constants |
| MWCC (-O4p) | `mwcc-o4p.s` | PowerPC-specific patterns, different instruction set |

The test flags specify which functions to decompile and context information:
```
--context orig.c --function test_s8 --function test_s16 --function test_s32_div --function test_s32_mod --function test_u32_div --function test_u32_mod
```

Sources: [tests/end_to_end/gcc-division/irix-g-flags.txt:1-2](), [tests/end_to_end/gcc-division/irix-o2-flags.txt:1-2](), [tests/end_to_end/gcc-division/gcc-o2-flags.txt:1-2]()

## Pattern Recognition Implementation

m2c recognizes these arithmetic patterns through architecture-specific pattern matchers. The key components are:

```mermaid
graph TB
    subgraph "Pattern Matching Pipeline"
        asm["Assembly Instructions"]
        norm["Normalize to IR<br/>(translate.py)"]
        pattern["Pattern Recognition<br/>(asm_pattern.py)"]
        simplify["Simplify and Fold<br/>(evaluate.py)"]
        output["C Expression"]
        
        asm --> norm --> pattern --> simplify --> output
    end
    
    subgraph "Division Patterns"
        div_pow2["DivByPowerOf2Pattern:<br/>sra with bias adjustment"]
        div_const["DivByConstPattern:<br/>mult + mfhi + adjustments"]
        mod_pow2["ModByPowerOf2Pattern:<br/>bitwise AND"]
    end
    
    subgraph "Boolean Patterns"
        shortcircuit["ShortCircuitPattern:<br/>branch chains → &&/∣∣"]
        sideeffect["SideEffectPattern:<br/>assignments in conditions"]
    end
    
    pattern --> div_pow2
    pattern --> div_const
    pattern --> mod_pow2
    pattern --> shortcircuit
    pattern --> sideeffect
```

The division patterns must handle:
- MIPS `div` instruction for simple cases
- `mult`/`multu` + `mfhi` for reciprocal multiplication
- `sra`/`srl` shifts with conditional bias addition
- Special intrinsics like `MULTU_HI` in the output

Sources: [tests/end_to_end/gcc-division/gcc-o2-out.c:242-305]() (showing MULTU_HI usage)

## Test Validation Strategy

Each test follows this validation pattern:

1. **Original C code** (`orig.c`) contains the reference implementation
2. **Assembly files** (`.s`) are produced by compiling with specific compilers and flags
3. **Expected output** (`*-out.c`) is the manually verified correct decompilation
4. **Test runner** compares m2c's output against expected output using `difflib.unified_diff`

The tests cover edge cases such as:
- Division/modulo by 1 (should be optimized away)
- Division by powers of 2 (should use shifts)
- Division by negative constants (should negate result)
- Unsigned division by values near `UINT_MAX`
- Nested boolean expressions with multiple side effects
- Variable reassignment within conditional expressions

Sources: [tests/end_to_end/gcc-division/orig.c:1-287](), [tests/end_to_end/andor_assignment/orig.c:1-43]()

---

