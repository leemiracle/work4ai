<!-- source: DeepWiki mcp.deepwiki.com · repo airbus-cert/minusone · extra page Function Calls, eval and Sub-programs · fetched 2026-11-16 -->

# Function Calls, eval and Sub-programs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/js/functions/fncall.rs](core/src/js/functions/fncall.rs)
- [core/src/js/functions/function.rs](core/src/js/functions/function.rs)
- [core/src/js/subprogram.rs](core/src/js/subprogram.rs)
- [core/src/js/tests/fncall_tests.rs](core/src/js/tests/fncall_tests.rs)
- [core/src/js/tests/function_tests.rs](core/src/js/tests/function_tests.rs)
- [samples/jsfuck_payload.obf.js](samples/jsfuck_payload.obf.js)
- [samples/jsfuck_payload.src.js](samples/jsfuck_payload.src.js)

</details>



This page documents section 3.5.2 of the `minusone` JavaScript deobfuscation subsystem: function call resolution tiers, function representation via `FunctionShape`, scoping and environment seeding via the `SEED` channel, depth guards to prevent infinite recursion, and the `build_and_reduce` sub-program execution pipeline.

---

## 1. Overview and Scope

Function call resolution in `minusone` aims to statically evaluate user-defined functions, object-bound methods, and self-redefining functions (such as IIFE-based string decoding arrays common in obfuscated scripts). 

The engine uses a combination of AST pattern matching, single-return value analysis, parameter substitution, and a nested sub-program sandbox (`build_and_reduce`) controlled by thread-local depth guards (`DepthCounter`) and state injection (`SEED`).

Sources:
- `core/src/js/functions/fncall.rs` [core/src/js/functions/fncall.rs:1-50]()
- `core/src/js/subprogram.rs` [core/src/js/subprogram.rs:1-90]()

---

## 2. FnCall Resolution Tiers and Data Structures

The `FnCall` rule struct [core/src/js/functions/fncall.rs:39-49]() tracks declared functions, variable values, object fields, and function shapes.

```
+---------------------------------------------------------------+
|                      FnCall Struct                            |
+---------------------------------------------------------------+
| functions: HashMap<String, JavaScript>                        |
| vars: HashMap<String, JavaScript>                             |
| object_fields: HashMap<(String, String), JavaScript>          |
| var_shapes: HashMap<String, FunctionShape>                    |
| object_field_shapes: HashMap<(String, String), FunctionShape> |
| shapes_by_source: HashMap<String, FunctionShape>              |
| fn_decls: Vec<(String, String)>                               |
+---------------------------------------------------------------+
```

### FunctionShape Representation
Functions that cannot be reduced immediately to a constant literal due to parameter dependencies or complex bodies are stored as a `FunctionShape`:

```rust
#[derive(Clone)]
struct FunctionShape {
    params: Vec<String>,
    body_inner: String,
}
```
* `params`: Ordered list of parameter identifier names [core/src/js/functions/fncall.rs:53]().
* `body_inner`: Raw string source of the function body [core/src/js/functions/fncall.rs:54]().

Sources:
- `core/src/js/functions/fncall.rs` [core/src/js/functions/fncall.rs:39-56]()

---

## 3. Sub-Program Pipeline: `build_and_reduce`

When a function call needs to be evaluated with specific arguments or when an `eval`-like construct is encountered, `minusone` spins up an isolated AST sub-tree using `build_and_reduce` [core/src/js/subprogram.rs:91-99]():

```rust
pub fn build_and_reduce(src: &str) -> Option<Tree<'_, HashMapStorage<JavaScript>>> {
    let mut tree = build_javascript_tree(src).ok()?;
    tree.apply_mut_with_strategy(
        &mut JavaScriptRuleSet::new(RuleSetBuilderType::WithoutRules(vec![])),
        JavaScriptStrategy,
    )
    .ok()?;
    Some(tree)
}
```

### Sub-Program Pipeline Data Flow
```
+----------------------------------+
| Raw Source String / Expression   |
+----------------------------------+
                 |
                 v  build_javascript_tree(src)
+----------------------------------+
| Unreduced AST Tree               |
+----------------------------------+
                 |
                 v  apply_mut_with_strategy(JavaScriptRuleSet, JavaScriptStrategy)
+----------------------------------+
| Reduced Sub-Tree (HashMapStorage)|
+----------------------------------+
```

Sources:
- `core/src/js/subprogram.rs` [core/src/js/subprogram.rs:91-99]()

---

## 4. The SEED Channel

To evaluate functions or sub-programs that rely on outer-scope variables or closure bindings, `minusone` implements a thread-local variable injection channel known as `SEED` [core/src/js/subprogram.rs:101-149]().

```rust
thread_local! {
    static SEED: RefCell<Option<HashMap<String, JavaScript>>> = const { RefCell::new(None) };
    static RESULT: RefCell<Option<HashMap<String, JavaScript>>> = const { RefCell::new(None) };
}
```

* `with_seed`: Sets up the thread-local `SEED` map before running an evaluation closure [core/src/js/subprogram.rs:107-114]().
* `inject_seed`: Called by `Var` when entering a `program` node to populate local scope variables from the seed [core/src/js/subprogram.rs:126-134]().
* `capture_seed_result`: Extracts modified or defined variables back out of the scope when leaving the program node [core/src/js/subprogram.rs:136-149]().

Sources:
- `core/src/js/subprogram.rs` [core/src/js/subprogram.rs:101-149]()

---

## 5. Depth Guards

To prevent runaway recursion or exponential blowup during nested function call resolution, array filtering, or loop simulations, `minusone` uses thread-local `DepthCounter` instances paired with RAII `DepthGuard` objects [core/src/js/subprogram.rs:9-52]().

### Active Depth Constants and Counters

| Name | Constant | Max Depth | Source File & Line Range |
| :--- | :--- | :--- | :--- |
| `FnCall` | `MAX_FNCALL_DEPTH` | `2` | [core/src/js/subprogram.rs:55-68]() |
| `ArrayMapFilter` | `MAX_MAP_FILTER_DEPTH` | `4` | [core/src/js/subprogram.rs:57-73]() |
| `ForLoop` | `MAX_FOR_DEPTH` | `3` | [core/src/js/subprogram.rs:59-76]() |

When `enter_fncall()` is invoked, it checks the current recursion depth against `MAX_FNCALL_DEPTH`. If the cap is reached, `None` is returned and recursive resolution is aborted safely [core/src/js/subprogram.rs:20-33, 79-81]().

Sources:
- `core/src/js/subprogram.rs` [core/src/js/subprogram.rs:9-90]()

---

## 6. Code-to-Entity Mapping

```
+---------------------------------------------------------------------------------+
|                       Natural Language / Architecture                           |
+---------------------------------------------------------------------------------+
          |                                               |
          v                                               v
+-----------------------------+               +-------------------------------+
| FnCall Resolution Tiers     |               | Sub-Program Sandbox           |
+-----------------------------+               +-------------------------------+
| - FnCall struct             |               | - build_and_reduce            |
| - FunctionShape             |               | - SEED / capture_seed_result  |
| - find_single_return_value  |               | - DepthCounter / DepthGuard   |
+-----------------------------+               +-------------------------------+
          |                                               |
          v                                               v
+---------------------------------------------------------------------------------+
|                                Code Entities                                    |
+---------------------------------------------------------------------------------+
| - core/src/js/functions/fncall.rs:39 (pub struct FnCall)                        |
| - core/src/js/functions/fncall.rs:51 (struct FunctionShape)                     |
| - core/src/js/functions/fncall.rs:82 (fn find_single_return_value)              |
| - core/src/js/subprogram.rs:91 (fn build_and_reduce)                            |
| - core/src/js/subprogram.rs:107 (fn with_seed)                                  |
| - core/src/js/subprogram.rs:9 (pub struct DepthCounter)                         |
| - core/src/js/subprogram.rs:44 (pub struct DepthGuard)                          |
+---------------------------------------------------------------------------------+
```

Sources:
- `core/src/js/functions/fncall.rs` [core/src/js/functions/fncall.rs:39-89]()
- `core/src/js/subprogram.rs` [core/src/js/subprogram.rs:9-114]()

---

