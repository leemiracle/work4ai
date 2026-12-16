<!-- source: DeepWiki mcp.deepwiki.com · repo airbus-cert/minusone · extra page Arrays · fetched 2026-11-16 -->

# Arrays

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/js/array.rs](core/src/js/array.rs)
- [core/src/js/tests/array_tests.rs](core/src/js/tests/array_tests.rs)

</details>



## Purpose and Scope

This section covers the composite data structure implementation for arrays within the JavaScript deobfuscation engine at `core/src/js/array.rs`. The subsystem is responsible for parsing array literals and constructor calls, executing array arithmetic and JSFuck coercions (`CombineArrays`, `ArrayPlusMinus`), performing indexed element lookups (`GetArrayElement`), and dispatching standard array prototype builtins (`ArrayBuiltins`). 

Sources: `core/src/js/array.rs:1-181`, `core/src/js/tests/array_tests.rs:1-77`

---

## Array Parsing and Representation (`ParseArray`)

The `ParseArray` rule inspects tree nodes matching `array`, `call_expression`, and `new_expression` constructs. When encountering an array literal or an explicit `Array(...)` invocation, it evaluates the elements and converts the syntax tree node into a structured `JavaScript::Array(Vec<JavaScript>)` value.

```mermaid
graph TD
    NodeMatch["NodeMatch: array / call_expression"] --> ParseRule["ParseArray::leave"]
    ParseRule --> CheckKind{"view.kind()"}
    CheckKind -->|array| ParseLiteral["Parse elements, insert Undefined for gaps"]
    CheckKind -->|call_expression| ParseCall["parse_array_call() for 'Array'"]
    ParseLiteral --> ReduceNode["node.reduce(JavaScript::Array(js))"]
    ParseCall --> ReduceNode
```
Sources: `core/src/js/array.rs:14-126`

For array literals, the parser iterates through child tokens. Comma separators without an intermediate value trigger the insertion of `JavaScript::Undefined` to correctly preserve sparse array semantics. For `new Array(...)` or `Array(...)` calls, argument expressions are extracted and converted into the internal vector representation.

Sources: `core/src/js/array.rs:14-62`, `core/src/js/tests/array_tests.rs:85-94`

---

## Array Arithmetic, Combination, and Coercion

Binary and unary operations involving arrays are handled by rule integrations such as `CombineArrays` and `ArrayPlusMinus`. These components implement JavaScript type coercions where arrays are converted to primitive strings or numbers during arithmetic operations.

```mermaid
graph TD
    Expr["Binary/Unary Expression Node"] --> CombineRule["CombineArrays / ArrayPlusMinus"]
    CombineRule --> Flatten["flatten_array(arr, sep)"]
    Flatten --> StrCoerce["JavaScript::Raw(Str(...))"]
    CombineRule --> NumCoerce["Numeric coercion (+ / -)"]
    NumCoerce --> ParseResult["JavaScript::Num(...)"]
```
Sources: `core/src/js/tests/array_tests.rs:50-72`

- `CombineArrays` handles additions involving arrays (e.g., `[0, 1, 7] + [3, [7, '2', [88]]]`), flattening nested structures into comma-separated strings or concatenated lists.
- `ArrayPlusMinus` evaluates unary plus or minus operators on arrays (e.g., `+[['455']]` or `[8] - 1`), converting them through intermediate string representations to numeric values or `NaN`.

Sources: `core/src/js/tests/array_tests.rs:50-72`

---

## Element Access and Lookup (`GetArrayElement`)

Element retrieval from arrays is managed by `GetArrayElement`, which resolves subscript and bracket expressions targeting array literals or variables holding arrays. This rule handles multi-dimensional lookups (e.g., `([1, [2, '3'], 4][1])[0]`) and sparse indexing where accessing out-of-bounds or empty slots yields `undefined`.

Sources: `core/src/js/tests/array_tests.rs:58-94`

---

## Array Builtins Dispatcher (`ArrayBuiltins`)

Method calls on arrays are resolved via `ARRAY_BUILTINS`, a centralized dispatch table mapping standard prototype method names to Rust handler functions (`ArrayBuiltinHandler`).

```mermaid
graph TD
    MethodCall["Method Call Node: member_expression"] --> ExtractMethod["property_name() & property_object()"]
    ExtractMethod --> Lookup{"is_array_builtin(method)"}
    Lookup -->|Yes| Dispatch["ARRAY_BUILTINS dispatch table"]
    Lookup -->|No| Fallback["Ignore / Unchanged"]
    Dispatch --> Handlers["array_builtin_at / concat / slice / toString / etc."]
    Handlers --> Reducer["node.reduce(...)"]
```
Sources: `core/src/js/array.rs:128-211`

Supported built-in methods include:
- Access and Mutation: `at`, `slice`, `concat`, `fill`, `copyWithin`, `flat`
- Searching and Verification: `includes`, `indexOf`, `lastIndexOf`
- Iteration and Conversion: `entries`, `values`, `toString`, `toReversed`, `toSorted`

Mutating methods such as `pop`, `push`, `shift`, `unshift`, `reverse`, and `sort` are recognized in the definition table but left unimplemented or restricted to avoid side-effect assumptions on variable bindings.

Sources: `core/src/js/array.rs:128-181`, `core/src/js/tests/array_tests.rs:102-205`

---

## JSFuck Array Coercions

The combination of `ParseArray`, `GetArrayElement`, and string/special evaluation rules enables the deobfuscation of JSFuck constructs. Expressions like `[][[]]+[]` construct empty arrays, perform implicit string conversion via array lookup on undefined indices, and extract individual characters (e.g., resulting in `'n'` for `([][[]]+[])[1]`).

Sources: `core/src/js/tests/array_tests.rs:75-77`

---

