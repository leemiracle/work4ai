<!-- source: DeepWiki mcp.deepwiki.com · repo quickjs-zh/QuickJS · page 6 Mathematical Extensions · fetched 2026-11-17 -->

# Mathematical Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bench.md](bench.md)
- [doc/jsbignum.html](doc/jsbignum.html)
- [doc/jsbignum.pdf](doc/jsbignum.pdf)
- [libbf.c](libbf.c)
- [readme.txt](readme.txt)

</details>



The Mathematical Extensions in QuickJS provide powerful capabilities for arbitrary-precision arithmetic and mathematical operations. These extensions enhance JavaScript with advanced numeric types and operations while maintaining full backward compatibility. They are particularly useful for applications requiring high precision calculations, such as scientific computing, finance, and cryptography.

This page documents the mathematical extensions available in QuickJS, which include BigInt extensions, BigFloat, BigDecimal, operator overloading, and math mode. For information about the core JavaScript engine, see [QuickJS Overview](#1).

## Overview of Mathematical Extensions

QuickJS extends JavaScript's numerical capabilities through several integrated components:

```mermaid
graph TD
    subgraph "QuickJS Mathematical Extensions"
        A["Operator Overloading"] --> B["BigInt Extensions"]
        A --> C["BigFloat"]
        A --> D["BigDecimal"]
        B --> E["Math Mode"]
        C --> E
        D --> E
    end
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [README.md:72-73](). [README.md:92-93](). [README.md:294-301]().

The mathematical extensions in QuickJS are available in specialized versions of the interpreter and compiler:

- `qjsbn`: Interpreter with math extensions
- `qjscbn`: Compiler with math extensions
- `qjscalc`: Calculator application built on these extensions

Sources: [README.md:130-143]().

## BigInt Extensions

QuickJS extends the standard ECMAScript BigInt type with additional operations for more advanced mathematical applications.

### Extended Operations

These operations provide advanced integer arithmetic capabilities beyond the standard BigInt operations:

| Method | Description |
|--------|-------------|
| `BigInt.tdiv(a, b)` | Truncated division |
| `BigInt.fdiv(a, b)` | Floor division |
| `BigInt.cdiv(a, b)` | Ceiling division |
| `BigInt.ediv(a, b)` | Euclidian division |
| `BigInt.tdivrem(a, b)` | Truncated division with remainder |
| `BigInt.fdivrem(a, b)` | Floor division with remainder |
| `BigInt.cdivrem(a, b)` | Ceiling division with remainder |
| `BigInt.edivrem(a, b)` | Euclidian division with remainder |
| `BigInt.sqrt(a)` | Integer square root |
| `BigInt.sqrtrem(a)` | Integer square root with remainder |
| `BigInt.floorLog2(a)` | Floor of base-2 logarithm |
| `BigInt.ctz(a)` | Count trailing zeros |

Sources: [doc/jsbignum.html:140-188]().

## BigFloat

The BigFloat type represents arbitrary-precision binary floating-point numbers following IEEE 754 semantics.

### BigFloat Structure and Operations

```mermaid
graph TD
    subgraph "BigFloat System"
        BF["BigFloat Type"] --- BFE["BigFloatEnv"]
        BFE --- P["Precision Control"]
        BFE --- R["Rounding Modes"]
        BFE --- F["Status Flags"]
        
        BF --- Ops["Mathematical Operations"]
        BF --- Literals["BigFloat Literals (with 'l' suffix)"]
        
        P --- GP["Global Precision Setting"]
        P --- LP["Local Precision Setting"]
        
        R --- RM1["RNDN - Round to Nearest"]
        R --- RM2["RNDZ - Round to Zero"]
        R --- RM3["RNDD - Round Down"]
        R --- RM4["RNDU - Round Up"]
        R --- RM5["RNDA - Round Away from Zero"]
    end
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [doc/jsbignum.html:196-231](). [libbf.c:411-463]().

### Key Concepts

1. **Representation**: A BigFloat is represented as a sign, mantissa, and exponent, with special values like `NaN`, `+/-Infinity`, `+0`, and `-0`.

2. **Precision and Rounding**: Operations are performed with infinite precision and then rounded according to the specified environment.

3. **BigFloatEnv**: Controls the precision, rounding mode, and status flags.

4. **Global Environment**: Default parameters when no specific environment is provided:
   - Rounding mode: Always `RNDN` (round to nearest with ties to even)
   - Default precision: 113 bits (equivalent to IEEE 754 128-bit format)
   - Default exponent bits: 15

5. **Literals**: BigFloat literals end with an `l` suffix (e.g., `1.234l`).

Sources: [doc/jsbignum.html:196-231](). [doc/jsbignum.html:249-252]().

### Example Usage

```javascript
// Creating BigFloats
const a = 1.5l;              // BigFloat literal
const b = BigFloat(2);       // Conversion from Number
const c = BigFloat("3.25");  // From string

// Operations use the global floating point environment
const sum = a + b;           // 3.5l
const product = a * c;       // 4.875l

// Using a specific environment
const env = new BigFloatEnv(100); // 100 bits of precision
env.rounding = BigFloatEnv.RNDU;  // Round toward +∞
const result = env.add(a, b);     // Precise control of operation
```

Sources: [doc/jsbignum.html:250-300]().

## BigDecimal

BigDecimal provides arbitrary-precision decimal floating-point numbers, designed for applications where binary floating-point rounding is problematic, such as financial calculations.

### BigDecimal Structure

```mermaid
graph TD
    subgraph "BigDecimal System"
        BD["BigDecimal Type"] --- Ops2["Mathematical Operations"]
        BD --- Repr["Representation: Coefficient × 10^Exponent"]
        BD --- Lit["BigDecimal Literals (with 'm' suffix)"]
        
        BD --- RC["Rounding Context"]
        RC --- P2["Precision"]
        RC --- RM["Rounding Mode"]
        RC --- MR["Maximum Precision"]
        RC --- MX["Maximum Exponent"]
        RC --- MN["Minimum Exponent"]
    end
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [doc/jsbignum.html:1146-1148]().

### Key Features

1. **Representation**: Each BigDecimal is represented as coefficient × 10^exponent.

2. **Exact Decimal Representation**: Unlike binary floating-point, decimal values like 0.1 can be represented exactly.

3. **Literals**: BigDecimal literals use the `m` suffix (e.g., `1.23m`).

4. **Rounding**: Operations use a rounding context that specifies precision and rounding mode.

Sources: [doc/jsbignum.html:1146-1200]().

## Operator Overloading

QuickJS implements operator overloading inspired by the TC39 proposal, allowing mathematical types to define custom behavior for standard operators.

### Implementation

```mermaid
flowchart TD
    subgraph "Operator Overloading System"
        Op["Operation (e.g., a + b)"] --> DL["Dispatch Logic"]
        DL --> SO["Symbol.operatorSet Lookup"]
        SO --> OD["Operator Definition"]
        OD --> ER["Execution Result"]
    end
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [doc/jsbignum.html:113-126]().

### Key Differences from TC39 Proposal

1. No explicit `with operators from` syntax - operator overloading is always enabled
2. Dynamic lookup of `Symbol.operatorSet` property instead of static field
3. `Operators.create()` is used to create a new OperatorSet
4. Array indexing (`[]`) cannot be overloaded
5. In math mode, BigInt division and power operators can be overloaded

Sources: [doc/jsbignum.html:119-132]().

## Math Mode

Math mode integrates all the mathematical extensions into a cohesive environment for numerical computing.

### Features

```mermaid
graph TD
    subgraph "Math Mode"
        MM["Math Mode Directive: 'use math'"] --- D["Division Returns Fraction"]
        MM --- P["Power Operator Extensions"]
        MM --- M["Modulo is Euclidian Remainder"]
        MM --- C["Caret (^) as Power Operator"]
        MM --- X["Double Caret (^^) as XOR"]
        MM --- I["Integers Default to BigInt"]
        MM --- F["Floats Default to BigFloat"]
    end
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [doc/jsbignum.html:1836-1842](). [README.md:300-301]().

### Enabling Math Mode

Math mode is enabled by adding the directive `"use math"` at the beginning of a script or function. This changes several aspects of numerical computation:

1. Division of integers can return fractions rather than truncated results
2. Integers are BigInt by default
3. Floating point literals are BigFloat by default
4. `^` becomes an alias for the power operator (`**`)
5. `^^` is used for bitwise XOR

Sources: [README.md:296-301](). [doc/jsbignum.html:1836-1842]().

## Integration with QuickJS

The mathematical extensions are tightly integrated with the QuickJS engine but are optional. They add approximately 60 KB to the executable size.

```mermaid
graph TD
    subgraph "QuickJS with Math Extensions"
        Core["QuickJS Core"] --- Tools["Command-line Tools"]
        Tools --- QJS["qjs - Standard Interpreter"]
        Tools --- QJSBN["qjsbn - Math-enabled Interpreter"]
        Tools --- QJSC["qjsc - Standard Compiler"]
        Tools --- QJSCBN["qjscbn - Math-enabled Compiler"]
        Tools --- QJSCALC["qjscalc - Calculator Application"]
        
        Core --- MathLib["Mathematical Library"]
        MathLib --- LibBF["LibBF - Arbitrary Precision Library"]
        LibBF --- BFImpl["BigFloat Implementation"]
        LibBF --- BDImpl["BigDecimal Implementation"]
    end
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [README.md:130-143](). [README.md:746-747]().

### Implementation Details

The mathematical extensions are implemented using the `libbf` library, which provides arbitrary-precision IEEE 754 floating-point operations with exact rounding and transcendental functions. The library is about 60 KB in size (x86 code).

Sources: [README.md:746-747](). [libbf.c:1-50]().

## Examples and Usage

### Simple Calculator Example

```javascript
"use math"; // Enable math mode

function calculatePi(digits) {
    // Chudnovsky algorithm for computing pi
    const env = new BigFloatEnv(digits * 4); // Set precision
    let a = BigFloat(13591409);
    let b = BigFloat(545140134);
    let c = BigFloat(640320);
    let d = BigFloat(426880);
    let e = BigFloat(10005).sqrt();
    
    // Calculation using high-precision arithmetic
    // (Simplified for illustration)
    let sum = BigFloat(0);
    for (let k = 0; k < digits/14; k++) {
        // ...calculation...
    }
    
    // Return with digits of precision
    return (d * e / sum).toString(10, digits);
}

console.log(calculatePi(1000)); // Compute 1000 digits of pi
```

This example demonstrates how the mathematical extensions can be used to perform high-precision calculations, which would be impossible with standard JavaScript number types.

Sources: [README.md:133-137]().

### Advanced Example: Calculating e^π

```javascript
"use math";

function calculateE_pi() {
    const env = new BigFloatEnv(200); // 200 bits of precision
    const pi = BigFloat.PI(env);
    return BigFloat.exp(pi, env);
}

console.log(calculateE_pi().toString(10, 50)); // 50 decimal digits
```

This example shows how the mathematical extensions provide access to mathematical constants and functions with arbitrary precision.

Sources: [doc/jsbignum.html:500-600]().

## Conclusion

The mathematical extensions in QuickJS provide powerful capabilities for arbitrary-precision arithmetic that go beyond what's available in standard JavaScript. These extensions are particularly useful for scientific computing, financial applications, and other scenarios where precision is critical.

By combining BigInt extensions, BigFloat, BigDecimal, operator overloading, and math mode, QuickJS offers a comprehensive environment for mathematical programming that remains fully compatible with standard JavaScript.

---

