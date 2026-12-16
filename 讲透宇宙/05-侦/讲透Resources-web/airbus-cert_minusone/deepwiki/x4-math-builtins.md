<!-- source: DeepWiki mcp.deepwiki.com · repo airbus-cert/minusone · extra page Math Builtins · fetched 2026-11-16 -->

# Math Builtins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/Cargo.toml](core/Cargo.toml)
- [core/src/js/math.rs](core/src/js/math.rs)
- [core/src/js/tests/maths_tests.rs](core/src/js/tests/maths_tests.rs)

</details>



## Purpose and Scope

The `MathBuiltins` module (`core/src/js/math.rs`) serves as the core static evaluation engine for built-in JavaScript `Math` object method calls within the `minusone` deobfuscation subsystem. It intercepts tree-sitter `call_expression` nodes, identifies invocations on the global `Math` namespace, looks up the requested method in a centralized handler table, computes the resulting value using Rust's mathematical primitives (including precise summation algorithms), and reduces the abstract syntax tree (AST) node directly into a resolved numerical constant.

Sources: `core/src/js/math.rs:1-155`

---

## 1. Architecture and Dispatcher Pattern

The math evaluation mechanism relies on the `MathBuiltins` rule struct implementing the `RuleMut` trait for the `JavaScript` language. When traversing the AST during the `leave` traversal phase, it detects calls targeting the `Math` object.

### The Handler Table (`MATH_BUILTINS`)

Rather than maintaining complex conditional branching, `minusone` uses a declarative handler table (`MATH_BUILTINS`) mapping string method identifiers to strongly-typed function pointers (`MathBuiltinHandler`).

```rust
type MathBuiltinHandler = fn(&[JavaScript]) -> Option<JavaScript>;
```

Sources: `core/src/js/math.rs:52-91`

The following diagram maps the conceptual math builtins dispatcher to its concrete code entities in the codebase:

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Math Method Call"]
        B["Argument Evaluation"]
        C["Precision Summation"]
    end

    subgraph "Code Entity Space"
        D["core/src/js/math.rs: MathBuiltins::leave"] --> E["core/src/js/math.rs: dispatch_math_builtin"]
        E --> F["core/src/js/math.rs: MATH_BUILTINS"]
        F --> G["core/src/js/math.rs: math_builtin_sum_precise"]
    end

    A --> D
    B --> E
    C --> G

    style D fill:#none,stroke:#333,stroke-width:2px
    style F fill:#none,stroke:#333,stroke-width:2px
```
Sources: `core/src/js/math.rs:52-162`

---

## 2. AST Traversal and Evaluation Flow

The `MathBuiltins` struct implements `RuleMut<'a>` to inspect and mutate tree nodes during AST deobfuscation passes.

```mermaid
graph TD
    Start["Node Leave Phase"] --> CheckKind["Check if node is call_expression"]
    CheckKind -->|Yes| ExtractCallee["Extract callee object & method name"]
    CheckKind -->|No| Skip["Return Ok(())"]
    ExtractCallee --> CheckNamespace["Verify object is identifier 'Math'"]
    CheckNamespace -->|Yes| ExtractArgs["Extract positional arguments"]
    CheckNamespace -->|No| Skip
    ExtractArgs --> Dispatch["dispatch_math_builtin(method, args)"]
    Dispatch --> CheckNaN["Normalize NaN results"]
    CheckNaN --> Reduce["node.reduce(result)"]
    Reduce --> End["Return Ok(())"]

    style Start fill:#none,stroke:#333,stroke-width:2px
    style Dispatch fill:#none,stroke:#333,stroke-width:2px
    style Reduce fill:#none,stroke:#333,stroke-width:2px
```
Sources: `core/src/js/math.rs:107-154`

### Key AST Extraction Steps in `leave`

1. **Kind Validation**: Confirms the current node's grammar kind is `"call_expression"`.
2. **Callee Resolution**: Retrieves the function callee and extracts its object qualifier and method name via `method_name(&callee)`.
3. **Namespace Check**: Ensures the object identifier matches `"Math"`.
4. **Argument Collection**: Gathers positional arguments and extracts their inner `JavaScript` values. If any argument lacks a concrete resolved value, evaluation is deferred.
5. **Dispatch & Reduction**: Calls `dispatch_math_builtin` and invokes `node.reduce(result)` with the computed value.

Sources: `core/src/js/math.rs:107-154`

---

## 3. Supported Builtins and Handlers

The `MATH_BUILTINS` static slice registers over 35 standard ECMAScript Math methods. These handlers fall into several functional categories:

* **Absolute & Sign Functions**: `abs`, `sign` (`math_builtin_abs`, etc.)
* **Trigonometric & Inverse Trigonometric**: `acos`, `acosh`, `asin`, `asinh`, `atan`, `atan2`, `atanh`, `cos`, `cosh`, `sin`, `sinh`, `tan`, `tanh`
* **Exponents & Logarithms**: `exp`, `expm1`, `log`, `log10`, `log1p`, `log2`, `pow`
* **Roots & Powers**: `cbrt`, `sqrt`, `hypot`
* **Rounding & Floating Point Conversions**: `ceil`, `floor`, `round`, `trunc`, `fround`, `f16round` (using the `half` crate for `f16` arithmetic)
* **Min/Max & Bitwise Utilities**: `max`, `min`, `clz32`, `imul`
* **Random Numbers**: `random` (mapped directly to `rand::random::<f64>()`)
* **Precise Arithmetic**: `sumPrecise`

Sources: `core/src/js/math.rs:53-91`, `core/src/js/math.rs:165-235`

---

## 4. Precise Summation (`sumPrecise` and `two_sum`)

For operations requiring high-precision floating-point addition (such as `Math.sumPrecise`), `minusone` implements error-free transformation techniques like `two_sum` to mitigate rounding errors inherent in standard IEEE 754 floating-ations.

```mermaid
graph TD
    A["Math.sumPrecise([x1, x2, ...])"] --> B["math_builtin_sum_precise"]
    B --> C["Iterate over argument array"]
    C --> D["Apply two_sum / Kahan-style accumulation"]
    D --> E["Produce accurate f64 sum"]
    E --> F["Return Raw(Num(sum))"]

    style A fill:#none,stroke:#333,stroke-width:2px
    style D fill:#none,stroke:#333,stroke-width:2px
    style F fill:#none,stroke:#333,stroke-width:2px
```
Sources: `core/src/js/math.rs:87`, `core/src/js/math.rs:157-162`

---

## 5. Testing and Verification

Math builtins are verified against standard ECMAScript behavior via dedicated test suites in `core/src/js/tests/maths_tests.rs`. These tests validate edge cases including empty arguments, `NaN` propagation, negative zero handling, and trigonometric boundaries.

Sources: `core/src/js/tests/maths_tests.rs:1-177`

---

