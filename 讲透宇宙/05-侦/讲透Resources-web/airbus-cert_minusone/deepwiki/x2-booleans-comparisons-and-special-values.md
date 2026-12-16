<!-- source: DeepWiki mcp.deepwiki.com · repo airbus-cert/minusone · extra page Booleans, Comparisons and Special Values · fetched 2026-11-16 -->

# Booleans, Comparisons and Special Values

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/js/b64.rs](core/src/js/b64.rs)
- [core/src/js/bool.rs](core/src/js/bool.rs)
- [core/src/js/comparator.rs](core/src/js/comparator.rs)
- [core/src/js/forward.rs](core/src/js/forward.rs)
- [core/src/js/specials.rs](core/src/js/specials.rs)
- [core/src/js/ternary.rs](core/src/js/ternary.rs)

</details>



## Purpose and Scope

This section documents the sub-rules and engines responsible for handling boolean logic, equality comparisons, special JavaScript values (`undefined`, `NaN`, `null`), expression forwarding, and ternary conditional resolution within the `minusone` JavaScript deobfuscation engine. These rules are implemented across `bool.rs`, `comparator.rs`, `specials.rs`, `forward.rs`, and `ternary.rs` under `core/src/js/`.

Sources: [core/src/js/bool.rs:1-15](), [core/src/js/comparator.rs:1-20](), [core/src/js/specials.rs:1-15](), [core/src/js/forward.rs:1-10](), [core/src/js/ternary.rs:1-10]()

---

## Boolean Evaluation (`bool.rs`)

The boolean subsystem provides rule implementations that parse boolean literals, compute logical unary/binary expressions, and handle arithmetic conversions involving boolean types.

* **`ParseBool`**: Identifies tree nodes matching `"true"` or `"false"` and reduces them to `Raw(Bool(bool))` [core/src/js/bool.rs:13-41]().
* **`NotBool`**: Evaluates unary `!` expressions when the operand contains a known JavaScript data value, negating its boolean representation [core/src/js/bool.rs:43-95]().
* **`BoolAlgebra`**: Computes logical short-circuiting operations for `&&` and `||` binary expressions [core/src/js/bool.rs:97-155]().
* **`AddBool`**: Handles mixed arithmetic operations (`+`) involving booleans, numbers, and arrays, coercing booleans to integers (`true` = 1, `false` = 0) [core/src/js/bool.rs:157-215]().

```mermaid
graph TD
    subcode["Tree Node Evaluation Space"]
    Node[""binary_expression / unary_expression""] --> ParseBool[""core/src/js/bool.rs: ParseBool""]
    Node --> NotBool[""core/src/js/bool.rs: NotBool""]
    Node --> BoolAlgebra[""core/src/js/bool.rs: BoolAlgebra""]
    Node --> AddBool[""core/src/js/bool.rs: AddBool""]
    ParseBool --> RedBool[""JavaScript::Raw(Value::Bool)""]
    NotBool --> RedBool
    BoolAlgebra --> RedBool
    AddBool --> RedNum[""JavaScript::Raw(Value::Num)""]
```

Sources: [core/src/js/bool.rs:1-240]()

---

## Comparison and Equality (`comparator.rs`)

Comparison rules resolve strict and loose equality operators, enforcing JavaScript type coercion rules when required.

* **`StrictEq`**: Evaluates `===` and `!==` binary expressions without type coercion. Distinct types immediately yield `false` for `===` [core/src/js/comparator.rs:13-76]().
* **`LooseEq`**: Evaluates `==` and `!=` binary expressions by delegating to the `loose_eq` helper function [core/src/js/comparator.rs:78-148]().
* **`loose_eq`**: Implements JavaScript Abstract Equality Comparison rules [core/src/js/comparator.rs:150-203]():
  * Same-type comparisons return direct equality.
  * `Null` and `Undefined` compare equal to each other.
  * `NaN` compared to anything returns `false`.
  * Booleans are coerced to numbers (`true` -> `1.0`, `false` -> `0.0`).
  * Arrays are flattened to strings via `flatten_array` before comparison.

| Left Operand Type | Right Operand Type | Coercion / Resolution Rule |
| :--- | :--- | :--- |
| `Raw(Bool(_))` | `other` | Coerced to `Raw(Num(_))` (1.0 or 0.0) and retried [core/src/js/comparator.rs:167-174]() |
| `Raw(Str(_))` | `Raw(Num(_))` | String parsed via `js_str_to_num` and compared numerically [core/src/js/comparator.rs:177-178]() |
| `Array(_)` | `other` | Array flattened via `flatten_array` into a string and retried [core/src/js/comparator.rs:189-196]() |
| `NaN` | `any` | Returns `Some(false)` [core/src/js/comparator.rs:164-164]() |
| `Undefined` | `Null` | Returns `Some(true)` [core/src/js/comparator.rs:159-161]() |

Sources: [core/src/js/comparator.rs:1-440]()

---

## Special Values and Coercions (`specials.rs`)

Special JavaScript primitives such as `undefined`, `NaN`, and `null` are parsed and manipulated through specialized rules.

* **`ParseSpecials`**: Recognizes `undefined`, `NaN`, and `null` keywords or identifiers with no bound data, reducing them to their respective `JavaScript` storage variants [core/src/js/specials.rs:11-65]().
* **`AddSubSpecials`**: Evaluates binary `+` expressions where operands include empty or populated arrays combined with `Undefined` or `NaN` (frequently observed in JSFuck deobfuscation patterns) [core/src/js/specials.rs:67-188]().

```mermaid
graph TD
    subcode["Special Value Pipeline"]
    AST[""Tree AST Node""] --> ParseSpecials[""core/src/js/specials.rs: ParseSpecials""]
    ParseSpecials --> Variants[""Undefined, NaN, Null Variants""]
    Variants --> AddSubSpecials[""core/src/js/specials.rs: AddSubSpecials""]
    AddSubSpecials --> Flatten[""flatten_array / Raw(Str)""]
```

Sources: [core/src/js/specials.rs:1-233]()

---

## Forward Propagation (`forward.rs`)

The `Forward` rule propagates inferred types through transparent wrapper structures such as parentheses and sequence expressions.

* **Parenthesized Expressions**: Extracts inner data from `parenthesized_expression` nodes when present and promotes it to the parent node [core/src/js/forward.rs:39-43]().
* **Sequence Expressions**: Evaluates comma-separated expressions (`sequence_expression`), verifying that leading expressions satisfy `Forward::is_safe_to_discard` (e.g., literals, `Undefined`, `Null`, `NaN`), and forwards the final expression's data [core/src/js/forward.rs:44-55]().

Sources: [core/src/js/forward.rs:1-64]()

---

## Ternary Conditional Expressions (`ternary.rs`)

Conditional ternary expressions are reduced when the test condition can be statically evaluated.

* **`Ternary`**: Inspects `ternary_expression` nodes containing a condition, `?`, consequence, `:`, and alternative [core/src/js/ternary.rs:26-89]().
* Evaluates `condition.as_bool()` to select either the consequence or alternative branch, reducing the AST node to the resolved branch's data [core/src/js/ternary.rs:70-83]().

Sources: [core/src/js/ternary.rs:1-90]()

---

