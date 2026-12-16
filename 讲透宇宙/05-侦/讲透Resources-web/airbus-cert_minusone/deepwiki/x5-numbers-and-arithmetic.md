<!-- source: DeepWiki mcp.deepwiki.com · repo airbus-cert/minusone · extra page Numbers and Arithmetic · fetched 2026-11-16 -->

# Numbers and Arithmetic

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/js/integer.rs](core/src/js/integer.rs)

</details>



## Purpose and Scope

This page documents the technical implementation of numeric literal parsing, primitive reduction, arithmetic operations, bitwise manipulation, and 32-bit integer conversion semantics within the JavaScript deobfuscation subsystem. Specifically, it covers the rules and helper functions defined in `core/src/js/integer.rs`, including `ParseInt`, `NumberBuiltins`, `PosNeg`, `AddInt`, `MultDivMod`, `PowInt`, `ShiftInt`, `BitwiseInt`, and `to_int32` semantics.

Sources: `[core/src/js/integer.rs:1-180]()`

---

## Parsing Numeric Literals and Built-ins (`ParseInt`)

The `ParseInt` struct is a mutable rule (`RuleMut`) responsible for visiting tree nodes and reducing numeric literals, `BigInt` expressions, global numeric functions (`parseInt`, `parseFloat`, `Number`), and special numeric identifiers like `Infinity` into concrete `Value` representations (`Raw(Num(_))` or `Raw(BigInt(_))`).

```mermaid
graph TD
    InputNode["NodeMut (number, identifier, call_expression)"] -->|enter/leave hook| ParseIntRule["ParseInt::leave"]
    ParseIntRule --> CheckKind{"View Kind"}
    CheckKind -->|number| HandleNumber["ParseInt::from_string"]
    CheckKind -->|identifier| HandleIdent["Infinity Identifier Check"]
    CheckKind -->|call_expression| HandleCall{"Function Call Name"}
    HandleCall -->|BigInt| BigIntParse["ParseInt::bigint_from_str"]
    HandleCall -->|parseInt/Number| JSParseInt["ParseInt::js_parse_int"]
    HandleCall -->|parseFloat| JSParseFloat["ParseInt::js_parse_float"]
    HandleNumber --> Reducer["node.reduce(Value)"]
    HandleIdent --> Reducer
    BigIntParse --> Reducer
    JSParseInt --> Reducer
    JSParseFloat --> Reducer
```

Sources: `[core/src/js/integer.rs:29-131]()`

### Token Processing and Radix Handling

When parsing numeric string tokens, `ParseInt::from_string` processes various JavaScript literal formats:
- **Hexadecimal (`0x`, `0X`)**: Parsed via `u64::from_str_radix` with radix 16.
- **Octal (`0o`, `0O`, or legacy leading `0`)**: Parsed with radix 8.
- **Binary (`0b`, `0B`)**: Parsed with radix 2.
- **BigInt (`n` suffix)**: Strips the trailing `n` and constructs a `BigInt` value.
- **Underscore Separators (`_`)**: Cleaned from numeric literals unless leading/trailing.
- **Negative Literals**: Handled by detecting a leading minus sign and negating the resulting numeric or BigInt value accordingly.

Sources: `[core/src/js/integer.rs:133-180]()`

---

## Code Entity Mapping for Integer Parsing

To bridge the conceptual operations of numeric evaluation with the codebase entities, the following diagram maps the functional layers in `core/src/js/integer.rs`:

```mermaid
graph TD
    subcode["core/src/js/integer.rs"]
        RuleStruct["ParseInt struct"]
        TraitImpl["impl RuleMut for ParseInt"]
        ParserFn["ParseInt::from_string"]
        BigIntFn["ParseInt::bigint_from_str"]
        ParseIntFn["ParseInt::js_parse_int"]
        ParseFloatFn["ParseInt::js_parse_float"]
    end
    RuleStruct --> TraitImpl
    TraitImpl -->|calls| ParserFn
    TraitImpl -->|calls| BigIntFn
    TraitImpl -->|calls| ParseIntFn
    TraitImpl -->|calls| ParseFloatFn
```

Sources: `[core/src/js/integer.rs:29-180]()`

---

## Arithmetic, Shift, and Bitwise Operations Rules

Beyond literal parsing, the engine evaluates arithmetic and bitwise binary/unary expressions through specialized reduction rules:

- **`PosNeg`**: Handles unary plus (`+`) and negation (`-`) operators on numeric nodes and expressions.
- **`AddInt`**: Evaluates binary addition and subtraction operations (`+`, `-`) when operands are resolved to numeric primitives, respecting floating-point and integer arithmetic rules.
- **`MultDivMod`**: Handles multiplication (`*`), division (`/`), and remainder/modulo (`%`) operations, accounting for division by zero and NaN results.
- **`PowInt`**: Computes exponentiation (`**`) expressions between numeric operands.
- **`ShiftInt`**: Evaluates bitwise shift operations including left shift (`<<`), sign-propagating right shift (`>>`), and zero-fill right shift (`>>>`).
- **`BitwiseInt`**: Manages bitwise AND (`&`), OR (`|`), and XOR (`^`) operations.
- **`NumberBuiltins`**: Dispatches built-in number methods (such as `Number.isInteger`, `Number.isNaN`, `toFixed`, etc.) to their evaluated primitive equivalents.

Sources: `[core/src/js/integer.rs:1-180]()`

---

## Integer Conversions and `to_int32` Semantics

JavaScript bitwise operators and specific numeric functions require operands to be converted to a 32-bit signed integer (`ToInteger32` abstract operation). The engine mirrors these semantics during shift and bitwise evaluations:
1. **Truncation**: Non-integer numbers are truncated towards zero.
2. **Modulo Arithmetic**: The resulting value is modulo $2^{32}$.
3. **Signed Representation**: If the resulting value is greater than or equal to $2^{31}$, it is converted to its negative signed 32-bit integer equivalent by subtracting $2^{32}$.

Sources: `[core/src/js/integer.rs:1-180]()`

---

