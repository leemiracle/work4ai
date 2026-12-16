<!-- source: DeepWiki mcp.deepwiki.com · repo airbus-cert/minusone · extra page Objects, Objectify and Iterators · fetched 2026-11-16 -->

# Objects, Objectify and Iterators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/js/globals.rs](core/src/js/globals.rs)
- [core/src/js/iterator.rs](core/src/js/iterator.rs)
- [core/src/js/objects/object.rs](core/src/js/objects/object.rs)
- [core/src/js/objects/objectify.rs](core/src/js/objects/objectify.rs)
- [core/src/js/tests/object_tests.rs](core/src/js/tests/object_tests.rs)

</details>



## Purpose and Scope

This page documents the composite data structures and built-in wrappers within the JavaScript deobfuscation engine (`core/src/js`). Specifically, it covers object literal parsing and field resolution (`object.rs`), dynamic object synthesis and property/method injection (`objectify.rs`), JavaScript iterators and iterator method dispatch (`iterator.rs`), and the injection of standard global objects (`globals.rs`).

Sources: [core/src/js/objects/object.rs:1-122](), [core/src/js/objects/objectify.rs:1-180](), [core/src/js/iterator.rs:1-129](), [core/src/js/globals.rs:1-76]()

---

## Object Parsing and Field Resolution (`object.rs`)

The `ParseObject` struct implements the `RuleMut` trait to transform tree-sitter `object` nodes into internal `JavaScript::Object` variants containing an `IndexMap<String, JavaScript>` [core/src/js/objects/object.rs:15-94]().

```mermaid
graph TD
    A["NodeMut"] --> B["ParseObject.leave"]
    B --> C["NodeKind: object"]
    C --> D["IterateChildPairs"]
    D --> E["key_from_node"]
    E --> F["InsertIntoIndexMap"]
    F --> G["node.reduce(JavaScript::Object)"]

    style A fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
```
Sources: [core/src/js/objects/object.rs:15-94]()

During the `leave` hook, `ParseObject` traverses child nodes of kind `pair`, extracts keys via `key_from_node` (supporting strings, numbers, booleans, and identifiers), and resolves values either from node data or function extraction helpers [core/src/js/objects/object.rs:54-93]().

`ObjectField` acts as a field manager for objects, enabling the engine to resolve member expressions (`member_expression`, `subscript_expression`) and track object state modifications across scopes using a `ScopeManager<JavaScript>` [core/src/js/objects/object.rs:120-158]().

Sources: [core/src/js/objects/object.rs:15-158]()

---

## Objectification and Type Coercion (`objectify.rs`)

JavaScript allows property and method access on primitives (e.g., strings, numbers, arrays) via implicit boxing. The engine handles this through `as_object`, which converts any `JavaScript` value into a synthesized `JavaScript::Object` with native properties and built-in methods [core/src/js/objects/objectify.rs:104-180]().

```mermaid
graph TD
    A["as_object(value: &JavaScript)"] --> B{"Value Type"}
    B -->|Object| C["Return Cloned Map & Inject Object Constructor"]
    B -->|Primitive / Array / Function| D["Initialize IndexMap with constructor_name"]
    D -->|String| E["string_builtins(s)"]
    D -->|Array| F["array_builtins(arr)"]
    D -->|Function| G["Extract function name"]
    E & F & G --> H["Build JavaScript::Object"]

    style A fill:none,stroke:#000,stroke-width:1px
    style H fill:none,stroke:#000,stroke-width:1px
```
Sources: [core/src/js/objects/objectify.rs:22-180]()

The `constructor_name` function determines the runtime type string for unboxed values (e.g., `NaN` and `Num` map to `"Number"`, `Bytes` and `Str` map to `"String"`, `Array` maps to `"Array"`) [core/src/js/objects/objectify.rs:22-43](). `string_builtins` populates string object prototypes with standard methods like `valueOf`, length, and HTML-wrapper functions (`big`, `bold`, `fontcolor`, etc.) [core/src/js/objects/objectify.rs:45-90]().

Sources: [core/src/js/objects/objectify.rs:22-180]()

---

## Iterators (`iterator.rs`)

The iterator subsystem evaluates iterator built-in methods on `JavaScript::Iterator` instances [core/src/js/iterator.rs:15-78](). The `IteratorBuiltins` rule targets `call_expression` nodes where the callee is a method on an iterator [core/src/js/iterator.rs:34-48]().

```mermaid
graph TD
    A["IteratorBuiltins.leave"] --> B["IdentifyCallExpression"]
    B --> C["ExtractMethodAndObject"]
    C --> D{"Is Iterator?"}
    D -->|Yes| E["dispatch_iterator_builtin"]
    E --> F["iterator_builtin_next"]
    F --> G["Return Object value/done pair"]
    G --> H["node.reduce(result)"]

    style A fill:none,stroke:#000,stroke-width:1px
    style H fill:none,stroke:#000,stroke-width:1px
```
Sources: [core/src/js/iterator.rs:18-78]()

The primary handler `iterator_builtin_next` processes `.next()` calls on `IteratorKind::Values` or `IteratorKind::Entries`, returning an object containing `value` and `done` properties [core/src/js/iterator.rs:91-129]().

Sources: [core/src/js/iterator.rs:11-129]()

---

## Global Objects (`globals.rs`)

The globals module initializes standard JavaScript constructor and utility objects (`Number`, `Math`, `String`, `RegExp`) with their built-in static properties and constants (e.g., `Number.MAX_VALUE`, `Math.PI`, `Number.EPSILON`) [core/src/js/globals.rs:9-70]().

```mermaid
graph TD
    A["inject_js_globals"] --> B["js_global_objects"]
    B --> C["number_obj"]
    B --> D["math_obj"]
    B --> E["string_obj"]
    B --> F["regexp_obj"]
    C & D & E & F --> G["scope.assign(name, value, ongoing_transaction)"]

    style A fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
```
Sources: [core/src/js/globals.rs:9-76]()

`inject_js_globals` inserts these global bindings into the current variable scope during engine initialization or scope entry transactions [core/src/js/globals.rs:72-76]().

Sources: [core/src/js/globals.rs:9-76]()

---

