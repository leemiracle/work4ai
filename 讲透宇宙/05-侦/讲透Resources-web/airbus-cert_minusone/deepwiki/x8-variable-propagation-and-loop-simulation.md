<!-- source: DeepWiki mcp.deepwiki.com · repo airbus-cert/minusone · extra page Variable Propagation and Loop Simulation · fetched 2026-11-16 -->

# Variable Propagation and Loop Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/js/loop.rs](core/src/js/loop.rs)
- [core/src/js/strategy.rs](core/src/js/strategy.rs)
- [core/src/js/tests/loop_tests.rs](core/src/js/tests/loop_tests.rs)
- [core/src/js/tests/var_tests.rs](core/src/js/tests/var_tests.rs)
- [core/src/js/var.rs](core/src/js/var.rs)
- [core/src/scope.rs](core/src/scope.rs)

</details>



## Purpose and Scope

This page details section 3.5.1 of the `minusone` engine, covering variable state tracking, scope lifecycle management, branch predictability analysis, and the simulation of loops and higher-order array methods (`Array.prototype.map` and `Array.prototype.filter`). The subsystem bridges syntactic tree nodes with evaluated semantic values, allowing the engine to unroll obfuscated loops and resolve variable lookups across control flow boundaries.

Sources: [core/src/js/var.rs:16-50](), [core/src/scope.rs:3-125](), [core/src/js/strategy.rs:10-14](), [core/src/js/loop.rs:49-75]()

---

## 1. Variable Management and the `Var` Rule (`Var`)

The `Var` struct acts as the primary variable manager for JavaScript deobfuscation [core/src/js/var.rs:48-50](). It implements the `RuleMut` trait [core/src/js/var.rs:166-173]() to intercept node traversals and track static variable assignments, supporting standard JavaScript scoping rules (`var`, `let`, `const`) [core/src/js/var.rs:16-25]().

During AST traversal, `Var::enter` handles node-specific initialization:
- **`program` nodes**: Resets the `ScopeManager`, injects global JavaScript objects via `inject_js_globals`, clears loop simulation results, and seeds external variables [core/src/js/var.rs:176-187]().
- **Variable Declarations & Assignments**: Identifies write targets through `is_assignment_write_target` [core/src/js/var.rs:71-86]() and updates scope bindings accordingly. When assignments occur in unpredictable branches, variables are forgotten or marked unresolvable to prevent incorrect data flow propagation [core/src/js/var.rs:88-116]().

```mermaid
graph TD
    Start["Var::enter"] --> CheckKind{"node.kind()"}
    CheckKind -->|program| ResetScope["ScopeManager::reset & inject_js_globals"]
    CheckKind -->|variable_declarator| BindVar["ScopeManager::current_mut().assign()"]
    CheckKind -->|assignment_expression| TrackWrite["forget_assigned_var & update scope"]
    CheckKind -->|identifier| PropagateVal["Retrieve value from scope"]

    Sources: [core/src/js/var.rs:48-187]()
```

Sources: [core/src/js/var.rs:16-187]()

---

## 2. Scope Entry/Exit and Transaction Semantics

Scope handling is governed by `ScopeManager<T>`, `Scope<T>`, and `Variable<T>` located in `core/src/scope.rs`. 

- **`Variable<T>`**: Encapsulates an `inferred_type` (e.g., `JavaScript` value), a usage flag (`used`), and a locality flag (`local`) [core/src/scope.rs:3-18]().
- **`Scope<T>`**: Maintains two collections of variables: `vars` (committed variables) and `pending` (variables modified during an ongoing transaction or speculative branch) [core/src/scope.rs:20-33]().
- **Transactions & Branching**: When a speculative or transactional block is active (`ongoing_transaction`), writes target `pending` instead of `vars` [core/src/scope.rs:47-65](). 
- **Scope Exit (`leave` vs `leave_function`)**:
  - `ScopeManager::leave()` pops the current scope and merges non-local `pending` and `vars` updates back into the parent scope [core/src/scope.rs:136-165]().
  - `ScopeManager::leave_function()` pops the scope entirely without merging any inner bindings back into the parent, enforcing function boundary isolation [core/src/scope.rs:167-171]().

```mermaid
graph TD
    SM["ScopeManager"] -->|enter()| PushScope["Push cloned Scope with local=false"]
    SM -->|leave()| PopScope["Pop Scope and merge non-local pending/vars"]
    SM -->|leave_function()| DropScope["Pop Scope without merging bindings"]
    
    SubScope["Scope<T>"] --> Vars["vars: HashMap<String, Variable<T>>"]
    SubScope --> Pending["pending: HashMap<String, Variable<T>>"]

    Sources: [core/src/scope.rs:20-171]()
```

Sources: [core/src/scope.rs:3-171](), [core/src/js/var.rs:48-50]()

---

## 3. Predictable vs Unpredictable Branches

The engine uses `JavaScriptStrategy` implementing the `Strategy<JavaScript>` trait to control AST traversal based on branch predictability [core/src/js/strategy.rs:10-14]().

- **Predictable Branches**: If a conditional statement (such as an `if` statement) has a statically evaluated boolean condition (e.g., `true` or `false`), the strategy returns `Continue(Predictable)` for the taken branch and prunes the untaken branch using `Break` [core/src/js/strategy.rs:31-57]().
- **Unpredictable Branches**: If the condition cannot be statically resolved, both branches are traversed with `Continue(Unpredictable)`, causing variable propagation to treat assignments within these branches as potentially mutating or volatile [core/src/js/strategy.rs:37-43]().
- **Function Bodies**: Function declarations and arrow function bodies are treated as `Predictable` child blocks [core/src/js/strategy.rs:65-70]().

```mermaid
graph TD
    Strat["JavaScriptStrategy::control"] --> CheckNode{"Node Kind & Parent"}
    CheckNode -->|if_statement condition == true| Pred["Continue(Predictable)"]
    CheckNode -->|if_statement condition == false| Unpred["Break / Skip Branch"]
    CheckNode -->|unknown condition| UnpredictableFlow["Continue(Unpredictable)"]
    CheckNode -->|function body| FuncPred["Continue(Predictable)"]

    Sources: [core/src/js/strategy.rs:13-92]()
```

Sources: [core/src/js/strategy.rs:10-92]()

---

## 4. Loop and Higher-Order Function Simulation (`ArrayMapFilter`)

To deobfuscate compressed or obfuscated array transformations, `ArrayMapFilter` simulates `Array.prototype.map` and `Array.prototype.filter` calls on array literals [core/src/js/loop.rs:49-75]().

### Callback Resolution and Evaluation
`ArrayMapFilter` inspects the callback argument of `.map()` or `.filter()` calls:
1. Extracts callback parameters and body source (arrow functions or regular function expressions) [core/src/js/loop.rs:86-149]().
2. Collects free variable bindings referenced inside the closure from outer scopes [core/src/js/loop.rs:151-174]().
3. Dynamically builds a sub-program executing the closure for each element of the source array using `build_javascript_tree` [core/src/js/loop.rs:177-198]().
4. Native conversions (`Number`, `String`) are handled directly without sub-program execution [core/src/js/loop.rs:31-47]().

```mermaid
graph TD
    MapCall["ArrayMapFilter::evaluate"] --> ParseCb["Extract Callback Parameters & Body"]
    ParseCb --> CollectFree["Collect Free Variable Bindings"]
    CollectFree --> EvalLoop["Iterate over Array Elements"]
    EvalLoop --> SubProg["Build and Reduce Sub-Program per Element"]
    SubProg --> ResultArray["Produce Deobfuscated Array Literal"]

    Sources: [core/src/js/loop.rs:73-198]()
```

Sources: [core/src/js/loop.rs:1-198](), [core/src/js/tests/loop_tests.rs:15-221]()

---

