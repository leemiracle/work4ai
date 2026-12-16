<!-- source: DeepWiki mcp.deepwiki.com · repo SymbioticSec/hermes-decomp · extra page Code Generation (Codegen) · fetched 2026-11-16 -->

# Code Generation (Codegen)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/hbc-decomp/src/analysis/closure/mod.rs](crates/hbc-decomp/src/analysis/closure/mod.rs)
- [crates/hbc-decomp/src/ir/expr/display.rs](crates/hbc-decomp/src/ir/expr/display.rs)
- [crates/hbc-decomp/src/ir/stmt/display.rs](crates/hbc-decomp/src/ir/stmt/display.rs)
- [crates/hbc-decomp/src/transforms/codegen/control_flow.rs](crates/hbc-decomp/src/transforms/codegen/control_flow.rs)
- [crates/hbc-decomp/src/transforms/codegen/esm_gen.rs](crates/hbc-decomp/src/transforms/codegen/esm_gen.rs)
- [crates/hbc-decomp/src/transforms/codegen/expr_gen.rs](crates/hbc-decomp/src/transforms/codegen/expr_gen.rs)
- [crates/hbc-decomp/src/transforms/codegen/format.rs](crates/hbc-decomp/src/transforms/codegen/format.rs)
- [crates/hbc-decomp/src/transforms/codegen/mod.rs](crates/hbc-decomp/src/transforms/codegen/mod.rs)
- [crates/hbc-decomp/src/transforms/codegen/stmt_gen.rs](crates/hbc-decomp/src/transforms/codegen/stmt_gen.rs)
- [crates/hbc-decomp/src/transforms/exports/mod.rs](crates/hbc-decomp/src/transforms/exports/mod.rs)

</details>



The Code Generation (Codegen) engine is the final stage of the `hbc-decomp` pipeline. It converts the transformed Intermediate Representation (IR) into a formatted JavaScript string. This engine handles expression rendering with operator precedence, control flow reconstruction, ESM module transformation, and simplification of Hermes-specific built-ins.

## Codegen Engine Architecture

The core of the system is the `Codegen` struct, which maintains the state necessary for rendering, including indentation levels, module dependency maps, and pre-rendered inline function bodies.

### System Overview Diagram

```mermaid
graph TD
    subgraph "Codegen Entry Points"
        "PipelineContext" --> |"generate_function_body"| "Codegen::generate_statements"
        "PipelineContext" --> |"generate_esm_module"| "Codegen::generate_esm_module"
    end

    subgraph "Rendering Logic [crates/hbc-decomp/src/transforms/codegen/]"
        "Codegen::generate_statements" --> "stmt_gen.rs"
        "Codegen::generate_expr" --> "expr_gen.rs"
        "Codegen::generate_esm_module" --> "esm_gen.rs"
        "Codegen" --> "format.rs"
        "Codegen" --> "control_flow.rs"
    end

    subgraph "Simplification Rules"
        "expr_gen.rs" --> |"strip_interop"| "Interop Removal"
        "expr_gen.rs" --> |"is_builtin_global"| "Builtin Simplification"
        "stmt_gen.rs" --> |"is_global_alias_def"| "Alias Removal"
    end

    "Codegen::generate_expr" --> |"precedence"| "Parentheses Logic"
    "esm_gen.rs" --> |"DescriptorInfo"| "Object.defineProperty Reconstruction"
```
**Sources:** [crates/hbc-decomp/src/transforms/codegen/mod.rs:192-202](), [crates/hbc-decomp/src/transforms/codegen/expr_gen.rs:6-9](), [crates/hbc-decomp/src/transforms/codegen/stmt_gen.rs:5-7]()

## Expression Rendering and Precedence

Expression generation is handled by `generate_expr`, which recursively traverses the IR tree. To ensure correct JavaScript syntax without excessive parentheses, the engine uses a precedence-based thresholding system.

### Precedence Handling
The engine calculates whether parentheses are needed by comparing the operator precedence of the current expression against its parent [crates/hbc-decomp/src/transforms/codegen/expr_gen.rs:11-22]().
*   **Associativity:** Special logic handles right-associative operators like Exponentiation (`**`), where the left operand requires a higher threshold for parentheses [crates/hbc-decomp/src/transforms/codegen/expr_gen.rs:13-19]().
*   **Unary Negation:** The engine optimizes `!comparison` patterns (e.g., `!(x < y)`) into negated comparisons (e.g., `x >= y`) [crates/hbc-decomp/src/transforms/codegen/expr_gen.rs:25-44]().

### Builtin and Interop Simplification
The Codegen engine performs several "last-mile" simplifications to remove Hermes artifacts:
*   **Interop Wrappers:** Simplifies `_interopDefault(X).default` to just `X` [crates/hbc-decomp/src/transforms/codegen/expr_gen.rs:70-91]().
*   **Global Builtins:** Simplifies `globalThis.Array` or `global.Promise` to `Array` and `Promise` using `is_builtin_global` checks [crates/hbc-decomp/src/transforms/codegen/expr_gen.rs:92-104]().
*   **Async Wrappers:** Detects and simplifies `X.apply(this, arguments)` patterns used in Babel/Hermes async-to-generator lowering [crates/hbc-decomp/src/transforms/codegen/expr_gen.rs:126-128]().

**Sources:** [crates/hbc-decomp/src/transforms/codegen/expr_gen.rs:6-128](), [crates/hbc-decomp/src/ir/expr/display.rs:172-180]()

## Statement Generation

The `generate_stmt` function converts `Statement` IR nodes into indented strings. It includes logic to prune redundant code produced during earlier analysis phases.

| Feature | Implementation Detail |
| :--- | :--- |
| **Identifier Sanitization** | Ensures variables start with valid characters; skips numeric or string-literal "variables" [crates/hbc-decomp/src/transforms/codegen/stmt_gen.rs:10-15](). |
| **Alias Pruning** | Skips global aliases like `const Object = globalThis.Object` [crates/hbc-decomp/src/transforms/codegen/stmt_gen.rs:17-19](). |
| **Self-Assignment Removal** | Prunes `x = x` or `const x = x` [crates/hbc-decomp/src/transforms/codegen/stmt_gen.rs:20-25](). |
| **Function Redundancy** | Converts `const name = function name(){}` into a standard function declaration [crates/hbc-decomp/src/transforms/codegen/stmt_gen.rs:32-37](). |
| **Metro Metadata Removal** | Prunes `module.exports.__esModule` assignments commonly found in React Native bundles [crates/hbc-decomp/src/transforms/codegen/stmt_gen.rs:72-85](). |

**Sources:** [crates/hbc-decomp/src/transforms/codegen/stmt_gen.rs:5-86]()

## ESM Module Reconstruction

For bundles identified as Metro/CommonJS modules, `generate_esm_module` attempts to reconstruct modern `import`/`export` syntax.

### Reconstruction Logic Flow

```mermaid
graph TD
    "Input IR Statements" --> "Pre-pass 0: Re-export Detection"
    "Pre-pass 0: Re-export Detection" --> |"Object.keys(src).forEach"| "export * from 'mod'"
    "Input IR Statements" --> "Pass 1 & 2: Descriptor Extraction"
    "Pass 1 & 2: Descriptor Extraction" --> |"Object.defineProperty"| "DescriptorInfo Map"
    "Input IR Statements" --> "Pass 3: Import Resolution"
    "Pass 3: Import Resolution" --> |"require(N)"| "import_var_to_module Map"
    
    "DescriptorInfo Map" --> "Final Generation"
    "import_var_to_module Map" --> "Final Generation"
    
    "Final Generation" --> |"Classification"| "EsmClassification::Import"
    "Final Generation" --> |"Classification"| "EsmClassification::Export"
    "Final Generation" --> |"Classification"| "EsmClassification::Body"
```

### Key ESM Transformations
*   **Re-exports:** Detects the `Object.keys(X).forEach(...)` pattern and replaces it with `export * from "module"` [crates/hbc-decomp/src/transforms/codegen/esm_gen.rs:62-134]().
*   **Property Descriptors:** Collapses `Object.defineProperty(exports, "key", { get: ... })` into named `export` statements by extracting getter return values [crates/hbc-decomp/src/transforms/codegen/esm_gen.rs:30-60]().
*   **Import Sanitization:** Converts module paths (e.g., `@babel/runtime/helpers/interop`) into valid camelCase JS identifiers (e.g., `interop`) for use in the decompiled code [crates/hbc-decomp/src/transforms/codegen/mod.rs:50-97]().

**Sources:** [crates/hbc-decomp/src/transforms/codegen/esm_gen.rs:8-150](), [crates/hbc-decomp/src/transforms/codegen/mod.rs:50-97]()

## Control Flow Formatting

The `control_flow.rs` module handles the indentation and structural formatting of recovered control flow blocks.

*   **Else-If Collapsing:** Automatically collapses `else { if (...) { ... } }` into `else if (...) { ... }` for readability [crates/hbc-decomp/src/transforms/codegen/control_flow.rs:27-37]().
*   **Loop Formatting:** Handles `while`, `do-while`, and `for` loops, including special logic to sanitize loop variables that might have been named after SSA registers (e.g., `r102` -> `i`) [crates/hbc-decomp/src/transforms/codegen/control_flow.rs:56-130]().
*   **Try-Catch-Finally:** Corrects variable naming in catch blocks where the catch parameter might conflict with internal decompiler register names [crates/hbc-decomp/src/transforms/codegen/control_flow.rs:132-169]().

**Sources:** [crates/hbc-decomp/src/transforms/codegen/control_flow.rs:5-169]()

## Property and Member Formatting

The engine utilizes shared formatting logic in `ir/expr/display.rs` and `format.rs` to handle JavaScript-specific property access rules.

*   **Dot vs. Bracket:** Property access uses dot notation (`obj.prop`) if the key is a valid identifier, otherwise it falls back to bracket notation (`obj["prop"]`) [crates/hbc-decomp/src/ir/expr/display.rs:33-41]().
*   **Shorthand Notation:** Reconstructs object shorthands `{ x }` instead of `{ x: x }` [crates/hbc-decomp/src/transforms/codegen/format.rs:17-24]().
*   **Method Shorthand:** Converts `{ foo: function foo() {} }` into the ES6 method shorthand `{ foo() {} }` [crates/hbc-decomp/src/transforms/codegen/format.rs:26-56]().
*   **Symbol Handling:** Detects Hermes internal symbol prefixes (e.g., `@@iterator`) and renders them as `[Symbol.iterator]` [crates/hbc-decomp/src/ir/expr/display.rs:46-48]().

**Sources:** [crates/hbc-decomp/src/transforms/codegen/format.rs:4-59](), [crates/hbc-decomp/src/ir/expr/display.rs:33-92]()

---

