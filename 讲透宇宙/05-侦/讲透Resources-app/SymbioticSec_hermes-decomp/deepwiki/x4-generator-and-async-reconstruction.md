<!-- source: DeepWiki mcp.deepwiki.com · repo SymbioticSec/hermes-decomp · extra page Generator and Async Reconstruction · fetched 2026-11-16 -->

# Generator and Async Reconstruction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/hbc-decomp/src/file/parser/parsing.rs](crates/hbc-decomp/src/file/parser/parsing.rs)
- [crates/hbc-decomp/src/ir/builder/generator_cfg.rs](crates/hbc-decomp/src/ir/builder/generator_cfg.rs)
- [crates/hbc-decomp/src/ir/builder/opcodes_generator.rs](crates/hbc-decomp/src/ir/builder/opcodes_generator.rs)
- [crates/hbc-decomp/src/pipeline/context/async_detection.rs](crates/hbc-decomp/src/pipeline/context/async_detection.rs)
- [crates/hbc-decomp/src/transforms/generator/state_machine_v98.rs](crates/hbc-decomp/src/transforms/generator/state_machine_v98.rs)

</details>



In Hermes bytecode, `async` functions and generators are not first-class entities with high-level opcodes. Instead, they are lowered into state machines that manage suspension and resumption. For bytecode versions prior to v97, this was handled via dedicated opcodes like `StartGenerator` and `SaveGenerator`. From v98 onwards, the Hermes frontend desugars these constructs into plain-opcode state machines involving switches over environment slots.

The `hermes-decomp` pipeline reconstructs these into idiomatic JavaScript `async function` and `function*` declarations through a multi-stage process involving CFG transformation, state machine pattern matching, and wrapper collapsing.

## Overview of Reconstruction Pipeline

The reconstruction of generators and async functions happens across three distinct layers of the decompiler:

1.  **IR Builder (v97 and below)**: Converts dedicated generator opcodes into `__yield_point__` comments and `Yield` expressions at the CFG level.
2.  **State Machine Recovery (v98+)**: Recognizes the switch-based pattern in the recovered IR and flattens it back into a sequential body.
3.  **Async Unwrapping**: Detects Babel-style and Hermes-native async wrappers to collapse the "wrapper function + generator body" pair into a single `async` function.

### System Mapping: Code to Concept

The following diagram maps the logical reconstruction steps to the specific code entities responsible for them.

| Logical Step | Code Entity | Role |
| :--- | :--- | :--- |
| **Opcode Handling** | `handle_save_generator` | Emits `__yield_point__` markers [crates/hbc-decomp/src/ir/builder/opcodes_generator.rs:85-100](). |
| **CFG Lifting** | `transform_generator_cfg` | Converts return-based suspension into `Yield` expressions [crates/hbc-decomp/src/ir/builder/generator_cfg.rs:20-169](). |
| **Pattern Match** | `reconstruct_generator_v98` | Identifies and flattens v98+ environment-slot state machines [crates/hbc-decomp/src/transforms/generator/state_machine_v98.rs:37-39](). |
| **Wrapper Removal** | `unwrap_async_wrappers` | Collapses async-to-generator patterns into `async` functions [crates/hbc-decomp/src/pipeline/context/async_detection.rs:143-176](). |

Sources: [crates/hbc-decomp/src/ir/builder/opcodes_generator.rs:1-101](), [crates/hbc-decomp/src/ir/builder/generator_cfg.rs:1-172](), [crates/hbc-decomp/src/transforms/generator/state_machine_v98.rs:1-33](), [crates/hbc-decomp/src/pipeline/context/async_detection.rs:1-176]().

## Legacy Generator Reconstruction (HBC < 97)

In older versions of Hermes, generators used explicit opcodes. The `IRBuilder` processes these as follows:

1.  `StartGenerator`: Emitted as a comment to signal the function type [crates/hbc-decomp/src/ir/builder/opcodes_generator.rs:8-12]().
2.  `SaveGenerator`: Records the resume address as a `__yield_point__` comment [crates/hbc-decomp/src/ir/builder/opcodes_generator.rs:97-99]().
3.  `ResumeGenerator`: Lifted into a call to `gen.resume()` [crates/hbc-decomp/src/ir/builder/opcodes_generator.rs:19-29]().

The `transform_generator_cfg` pass then scans the CFG for these patterns. It identifies blocks ending in a `Return` preceded by a `__yield_point__` and transforms them into a `Statement::Assign` where the value is an `Expression::Yield` [crates/hbc-decomp/src/ir/builder/generator_cfg.rs:89-100](). It then redirects the block's terminator to the resume block, effectively "stitching" the state machine back into a linear flow [crates/hbc-decomp/src/ir/builder/generator_cfg.rs:107-107]().

Sources: [crates/hbc-decomp/src/ir/builder/opcodes_generator.rs:7-101](), [crates/hbc-decomp/src/ir/builder/generator_cfg.rs:32-138]().

## Modern State Machine Reconstruction (v98+)

For HBC v98 and later, the generator logic is a complex nested structure of `if/else` or `switch` statements checking two environment slots: a `status` (executing, suspended, completed) and a `label` (the resume point) [crates/hbc-decomp/src/transforms/generator/state_machine_v98.rs:5-22]().

### v98 Reconstruction Logic

The `reconstruct_generator_v98` pass performs the following:

1.  **State Variable Identification**: Uses a `Visitor` to find variables compared against integer literals (the status/label slots) [crates/hbc-decomp/src/transforms/generator/state_machine_v98.rs:109-131]().
2.  **Case Parsing**: Extracts each "label" block. Each case contains "pre-code" (logic before a yield) and the "yield value" (the object `{value: V, done: false}`) [crates/hbc-decomp/src/transforms/generator/state_machine_v98.rs:44-49]().
3.  **Thread Resume Protocol**: Iterates through parsed cases. If case $i$ suspends with value $V$, it emits `yield V`. If case $i+1$ begins by binding the resume parameter, it assigns the result of that `yield` to the binding [crates/hbc-decomp/src/transforms/generator/state_machine_v98.rs:78-94]().

### Data Flow: v98 State Machine to Flattened IR

```mermaid
graph TD
    subgraph "Raw IR (v98 Pattern)"
        A["if (slot_0 === 2) throw"] --> B["if (slot_1 === 0) { Case 0 }"]
        B --> C["else if (slot_1 === 1) { Case 1 }"]
        C --> D["else { Done }"]
        
        subgraph "Case Body"
            C1["x = resume_param"]
            C2["pre_logic()"]
            C3["slot_1 = 2; return {value: V, done: false}"]
        end
    end

    subgraph "Reconstruction Process"
        P1["find_label_dispatch()"] --> P2["collect_label_cases()"]
        P2 --> P3["parse_case()"]
        P3 --> P4["strip_arg_protocol()"]
    end

    subgraph "Flattened Output"
        F1["pre_logic()"]
        F2["x = yield V"]
    end

    B -.-> P1
    C1 -.-> P3
    C3 -.-> P3
    P4 --> F1
    P4 --> F2
```

Sources: [crates/hbc-decomp/src/transforms/generator/state_machine_v98.rs:51-105](), [crates/hbc-decomp/src/transforms/generator/state_machine_v98.rs:134-151]().

## Async Function Unwrapping

Hermes (and Babel) often implement `async` functions by wrapping a generator function in a helper like `_asyncToGenerator`. The decompiler identifies these wrappers to restore the `async` keyword and remove the boilerplate.

### Detection Patterns
The `detect_async_generator_wrappers` function searches for `Expression::Call` where the first argument is a generator function [crates/hbc-decomp/src/pipeline/context/async_detection.rs:68-74](). It specifically looks for:
1.  `asyncGeneratorStep.default(function*() { ... })`
2.  `_asyncToGenerator(function*() { ... })`

### Unwrapping Process
1.  **Wrapper Identification**: `detect_async_wrapper_pattern` finds functions that do nothing but return the result of an async-to-generator call [crates/hbc-decomp/src/pipeline/context/async_detection.rs:154-159]().
2.  **Body Migration**: The IR of the inner generator body is moved into the outer wrapper function [crates/hbc-decomp/src/pipeline/context/async_detection.rs:168-170]().
3.  **Metadata Update**: The wrapper function is marked as `async` in the `ClosureContext` [crates/hbc-decomp/src/pipeline/context/async_detection.rs:173]().
4.  **Yield-to-Await**: A subsequent transformation pass converts all `yield` expressions within functions marked as `async` into `await` expressions.

Sources: [crates/hbc-decomp/src/pipeline/context/async_detection.rs:11-24](), [crates/hbc-decomp/src/pipeline/context/async_detection.rs:143-176]().

---

