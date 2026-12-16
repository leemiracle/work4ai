<!-- source: DeepWiki mcp.deepwiki.com · repo verus-lang/verus · page 9 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/air/src/ast.rs](source/air/src/ast.rs)
- [source/air/src/ast_util.rs](source/air/src/ast_util.rs)
- [source/air/src/block_to_assert.rs](source/air/src/block_to_assert.rs)
- [source/air/src/closure.rs](source/air/src/closure.rs)
- [source/air/src/context.rs](source/air/src/context.rs)
- [source/air/src/main.rs](source/air/src/main.rs)
- [source/air/src/model.rs](source/air/src/model.rs)
- [source/air/src/parser.rs](source/air/src/parser.rs)
- [source/air/src/printer.rs](source/air/src/printer.rs)
- [source/air/src/smt_verify.rs](source/air/src/smt_verify.rs)
- [source/air/src/tests.rs](source/air/src/tests.rs)
- [source/air/src/typecheck.rs](source/air/src/typecheck.rs)
- [source/air/src/var_to_const.rs](source/air/src/var_to_const.rs)
- [source/air/src/visitor.rs](source/air/src/visitor.rs)
- [source/rust_verify/src/rust_to_vir_expr.rs](source/rust_verify/src/rust_to_vir_expr.rs)
- [source/vir/src/ast.rs](source/vir/src/ast.rs)
- [source/vir/src/ast_simplify.rs](source/vir/src/ast_simplify.rs)
- [source/vir/src/ast_to_sst.rs](source/vir/src/ast_to_sst.rs)
- [source/vir/src/ast_util.rs](source/vir/src/ast_util.rs)
- [source/vir/src/ast_visitor.rs](source/vir/src/ast_visitor.rs)
- [source/vir/src/context.rs](source/vir/src/context.rs)
- [source/vir/src/datatype_to_air.rs](source/vir/src/datatype_to_air.rs)
- [source/vir/src/def.rs](source/vir/src/def.rs)
- [source/vir/src/lib.rs](source/vir/src/lib.rs)
- [source/vir/src/modes.rs](source/vir/src/modes.rs)
- [source/vir/src/poly.rs](source/vir/src/poly.rs)
- [source/vir/src/prelude.rs](source/vir/src/prelude.rs)
- [source/vir/src/recursion.rs](source/vir/src/recursion.rs)
- [source/vir/src/sst.rs](source/vir/src/sst.rs)
- [source/vir/src/sst_to_air.rs](source/vir/src/sst_to_air.rs)
- [source/vir/src/sst_vars.rs](source/vir/src/sst_vars.rs)
- [source/vir/src/sst_visitor.rs](source/vir/src/sst_visitor.rs)
- [source/vir/src/well_formed.rs](source/vir/src/well_formed.rs)

</details>



## Purpose and Scope

This wiki page defines codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the Verus verification infrastructure. It serves as a technical reference linking high-level architectural concepts to their concrete implementations and data structures within the codebase (e.g., in `rust_verify`, `vir`, and `air`).

---

## 1. Architectural Representation Layers

Verus transforms Rust programs through several intermediate representations before querying an SMT solver (such as Z3 or CVC5). 

```mermaid
graph TD
    subclass["Code Entity Space"]
    RustSrc["source/rust_verify/src/rust_to_vir_expr.rs (HIR/THIR)"]
    VIR["source/vir/src/ast.rs (VIR-AST)"]
    SST["source/vir/src/ast_to_sst.rs (SST)"]
    AIR["source/air/src/sst_to_air.rs (AIR)"]
    
    RustSrc -->|rust_to_vir_expr| VIR
    VIR -->|ast_to_sst| SST
    SST -->|sst_to_air| AIR
```
*Title: Architectural Translation Pipeline*
*Sources: [source/rust_verify/src/rust_to_vir_expr.rs:1-54](), [source/vir/src/ast.rs:1-8](), [source/vir/src/ast_to_sst.rs:1-30](), [source/vir/src/sst_to_air.rs:1-45]()*

* **VIR (Verus Intermediate Representation):** An expression-oriented AST that abstracts over Rust's HIR and THIR while stripping away language complexities not needed for formal verification [source/vir/src/ast.rs:1-8](). Defined primarily in `vir::ast`.
* **SST (Statement Syntax Tree):** A statement-oriented intermediate representation resulting from lowering VIR [source/vir/src/ast_to_sst.rs:1-40](). SST introduces explicit control-flow sequencing, local variable declarations, and state updates, bridging functional expressions to imperative verification conditions.
* **AIR (Agnostic Intermediate Representation):** The lowest intermediate verification language managed by the `air` crate [source/vir/src/sst_to_air.rs:1-45](). AIR provides first-order logic constructs, basic blocks, variable bindings, triggers, and quantifiers, which are subsequently translated into SMT-LIB format.

---

## 2. Verification Engine Concepts and Jargon

Verus relies on several specialized rewriting passes, type system extensions, and SMT strategies to encode Rust semantics into first-order logic.

```mermaid
graph TD
    subclass["Code Entity Space"]
    Modes["source/vir/src/ast.rs (Mode: Spec/Proof/Exec)"]
    ModeCheck["source/vir/src/modes.rs (mode_le / mode_join)"]
    Poly["source/vir/src/poly.rs (MonoTyp / Box / Unbox)"]
    Fuel["source/vir/src/def.rs (Fuel / Succ / Zero)"]
    
    Modes --> ModeCheck
    Modes --> Poly
    Modes --> Fuel
```
*Title: Verification Control and Typing Mechanics*
*Sources: [source/vir/src/ast.rs:126-136](), [source/vir/src/modes.rs:21-40](), [source/vir/src/poly.rs:1-85](), [source/vir/src/def.rs:128-173]()*

* **Poly:** The universal SMT sort (`Poly`) used to encode polymorphism and generics [source/vir/src/poly.rs:1-15](). Because SMT solvers lack native polymorphism, Verus coerces expressions between native sorts (like `int`, `bool`) and `Poly` using explicit `Box` and `Unbox` operators [source/vir/src/poly.rs:55-80]().
* **Fuel:** An integer-based resource parameter used to control the unfolding depth of recursive functions and quantifier instantiations within the SMT solver [source/vir/src/sst_to_air.rs:13-21](). Fuel parameters [source/vir/src/def.rs:133]() and constructors (`zero` [source/vir/src/def.rs:131](), `succ` [source/vir/src/def.rs:132]()) are injected into function encodings to prevent non-terminating SMT matching loops.
* **Triggers:** Quantifier instantiation annotations (`#[trigger]`) that guide Z3 on when to instantiate quantified axioms [source/vir/src/poly.rs:71-85](). If terms matching a trigger appear in the SMT e-graph, the solver instantiates the corresponding quantified formula.
* **Modes (`Spec`, `Proof`, `Exec`):** Verus's three-mode system governing code execution and erasure [source/vir/src/ast.rs:126-136](). `Exec` code compiles to native Rust execution; `Proof` code contains ghost verification proofs that are erased at compile time; `Spec` code defines mathematical functions and specifications usable exclusively within assertions and specifications [source/vir/src/ast.rs:129-135](). Mode checking enforces that `Exec` code cannot depend on `Proof` or `Spec` state outside ghost blocks [source/vir/src/modes.rs:21-29]().
* **Ghost / Tracked:** Wrapper types distinguishing pure mathematical ghost data (`Ghost<T>`) from resource-carrying ghost data (`Tracked<T>`). `Tracked` values obey affine linear-type restrictions (must be used exactly once) to model concurrency tokens, permissions, and ownership.
* **Prophecy:** A mechanism enabling prophetic reasoning, where values or variables can depend on future states or unconstrained future resolutions [source/vir/src/modes.rs:53-85](). Prophetic values are heavily restricted by mode and usage checks (`Proph::check`) to prevent unsoundness in termination and execution logic [source/vir/src/modes.rs:141-185]().

---

## 3. Execution, Build Infrastructure, and Domain Terms

* **rlimit:** The resource limit (time/node limit) passed to the SMT solver (Z3/CVC5) to bound solver effort per verification query.
* **Bucket:** A logical unit of verification work used for parallel execution [source/rust_verify/]. Verus partitions verification tasks into buckets to enable concurrent processing across multiple CPU cores.
* **vstd:** The Verus Standard Library (`vstd`), containing verified collections (`Seq`, `Set`, `Map`), concurrency primitives (`PCell`, invariants), and mathematical theories.
* **vargo:** The custom build tool and cargo wrapper used in the Verus repository to manage toolchain dependencies, configure rustc forks, and build `vstd` [source/argo].
* **Decoration (`TypDecoration`):** Meta-information attached to types [source/vir/src/ast.rs:170-188]() (such as smart pointers, allocators, or boxes like `Box<T>`) that share the exact same underlying SMT sort as their base type but preserve structural distinctness for trait resolution [source/vir/src/ast.rs:175-188]().
* **ext_eq (Extensional Equality):** A trait and associated method in `vstd` providing extensional equality for maps, sets, sequences, and higher-order functions (stating that two functions or collections are equal if they yield identical outputs for all valid inputs).