<!-- source: DeepWiki mcp.deepwiki.com · repo ocaml/ocaml · extra page Flambda Optimization Pipeline · fetched 2026-11-17 -->

# Flambda Optimization Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [asmcomp/afl_instrument.ml](asmcomp/afl_instrument.ml)
- [asmcomp/cmm_helpers.ml](asmcomp/cmm_helpers.ml)
- [asmcomp/cmm_helpers.mli](asmcomp/cmm_helpers.mli)
- [asmcomp/strmatch.ml](asmcomp/strmatch.ml)
- [asmcomp/strmatch.mli](asmcomp/strmatch.mli)
- [file_formats/cmo_format.mli](file_formats/cmo_format.mli)
- [file_formats/cmx_format.mli](file_formats/cmx_format.mli)
- [file_formats/cmxs_format.mli](file_formats/cmxs_format.mli)
- [lambda/lambda.ml](lambda/lambda.ml)
- [lambda/lambda.mli](lambda/lambda.mli)
- [lambda/matching.ml](lambda/matching.ml)
- [lambda/printlambda.ml](lambda/printlambda.ml)
- [lambda/simplif.ml](lambda/simplif.ml)
- [lambda/tmc.ml](lambda/tmc.ml)
- [lambda/translclass.ml](lambda/translclass.ml)
- [lambda/translcore.ml](lambda/translcore.ml)
- [lambda/translprim.ml](lambda/translprim.ml)
- [lambda/value_rec_compiler.ml](lambda/value_rec_compiler.ml)
- [middle_end/clambda_primitives.ml](middle_end/clambda_primitives.ml)
- [middle_end/clambda_primitives.mli](middle_end/clambda_primitives.mli)
- [middle_end/closure/closure.ml](middle_end/closure/closure.ml)
- [middle_end/compilenv.ml](middle_end/compilenv.ml)
- [middle_end/compilenv.mli](middle_end/compilenv.mli)
- [middle_end/convert_primitives.ml](middle_end/convert_primitives.ml)
- [middle_end/flambda/closure_conversion.ml](middle_end/flambda/closure_conversion.ml)
- [middle_end/internal_variable_names.ml](middle_end/internal_variable_names.ml)
- [middle_end/printclambda_primitives.ml](middle_end/printclambda_primitives.ml)
- [runtime/caml/gc_stats.h](runtime/caml/gc_stats.h)
- [runtime/caml/globroots.h](runtime/caml/globroots.h)
- [runtime/dynlink_nat.c](runtime/dynlink_nat.c)
- [runtime/gc_stats.c](runtime/gc_stats.c)
- [runtime/globroots.c](runtime/globroots.c)
- [typing/parmatch.ml](typing/parmatch.ml)
- [typing/parmatch.mli](typing/parmatch.mli)
- [typing/patterns.ml](typing/patterns.ml)
- [typing/patterns.mli](typing/patterns.mli)

</details>



The Flambda middle-end is a sophisticated optimization framework within the OCaml compiler that operates on the Flambda intermediate representation (IR). It performs aggressive optimizations such as inlining, unboxing, closure conversion, and specialized analyses to produce efficient native code. The aim is to make costs of functional abstractions explicit and to enable cross-module optimizations and code transformations that are difficult in the base Lambda IR.

---

## Pipeline Overview

The Flambda optimization pipeline replaces the traditional `simplif.ml` and `closure.ml` phases when the `-flambda` flag is enabled in the native-code compiler (`ocamlopt`). It transforms the program from the Lambda IR to Clambda IR via Flambda:

1. **Lambda to Flambda conversion**: The unoptimized Lambda AST is converted to the Flambda IR.
2. **Optimization passes on Flambda IR**:
   - Inlining of functions and specialization based on argument values.
   - Unboxing of floating-point and integer values, avoiding unnecessary heap allocation.
   - Constant propagation and folding.
   - Dead code elimination.
3. **Closure conversion**: Functions are transformed into closures with explicit captured environments.
4. **Flambda to Clambda lowering**: The optimized Flambda IR is translated into Clambda IR, where closures and calls are fully explicit.
5. **Backend passes generate native code**.

### Summary diagram of the pipeline flow

```mermaid
graph TD
    subgraph Frontend
        T["Typedtree"] --> TL["translcore: Lambda IR"]
    end

    subgraph "Middle-End: Flambda Pipeline"
        TL --> FL["Flambda IR"]

        FL --> INL["Inlining & Specialization passes"]
        INL --> UNB["Unboxing & Constant Folding"]
        UNB --> CLO["Closure Conversion"]
        CLO --> CL["Clambda IR"]
    end

    subgraph Backend
        CL --> CMM["Cmm IR"]
        CMM --> ASM["Assembly"]
    end

    style FL stroke-width:3px
    style CLO stroke-width:3px
```

Sources:  
[lambda/translcore.ml:16-26](),  
[middle_end/closure/closure.ml:16-92](),  
[middle_end/flambda/closure_conversion.ml:1-20]()  

---

## Flambda Intermediate Representation

Flambda is an enriched form of the Lambda IR designed to enable fine-grained and aggressive optimizations. It distinguishes function calls, bindings, and expressions more explicitly and tracks usage and provenance information.

### Key Properties of Flambda IR

- **Explicit control over inlining**  
  Functions and calls are annotated with metadata guiding when and how inlining should happen.

- **Distinct representations for immediate values vs boxed values**  
  This allows the optimizer to remove unnecessary boxing/unboxing of floats and integers.

- **Environment tracking for closure conversion**  
  Identifies which values a closure captures and represents closure creation explicitly.

- **Annotations for transformations**  
  Flambda IR nodes carry information about which optimizations are enabled or disabled to control code evolution.

---

## Core Optimization Passes

### Inlining and Specialization

Flambda makes use of a sophisticated heuristic that:

- Measures function size and potential gain.
- Considers constant arguments at call sites for specialization.
- Prevents code explosion with thresholding strategies.

The decision logic is managed by modules like `Inlining_decision` and tracked with `Inlining_stats` during compilation.

### Unboxing and Constant Folding

OCaml's runtime typically boxes floats and large integers to uniform `value` heap objects. Flambda's unboxing pass statically determines whether values can be kept unboxed in registers or on the stack, eliminating the heap allocation and indirection costs.

- Uses the `Backend_var.With_provenance` abstraction to track where and how values originate.
- Optimizes primitives operating on floatfields (`Pfloatfield`) and set operations (`Psetfloatfield`) to avoid generating boxed intermediate values.

### Closure Conversion

Closure conversion makes the function's environment explicit by:

- Collecting free variables that need to be captured.
- Creating closure blocks containing those variables.
- Representing function calls as either direct calls to known function labels or generic apply calls requiring closure lookup.

In Flambda, closure conversion is implemented in `middle_end/closure/closure.ml`. The main transformation:

- Identifies direct calls (`Udirect_apply`).
- Converts function expressions into closure blocks (`Uclosure`).
- Represents calls that must be generic (unknown target) as `Ugeneric_apply`.

The entry point in closure conversion, e.g. `Closure_conversion.convert_entry`, processes Flambda IR to produce Clambda IR decorated with explicit closures.

Sources:  
[middle_end/closure/closure.ml:63-92](),  
[middle_end/closure/closure.ml:106-138](),  
[middle_end/flambda/closure_conversion.ml:1-20]()  

---

## Pattern Matching Compilation in the Pipeline

Although Flambda handles post-Lambda optimizations, pattern matching compilation (from Typedtree to Lambda) is performed by the `Matching` module.

- Implements Lefessant-Maranget efficient pattern matching compilation algorithm.
- Produces optimized decision trees represented as Lambda constructs such as `Lswitch` and `Lstaticcatch`.
- Decomposes pattern matrices, splits patterns by discriminating heads, and compiles nested matches recursively.

### Matching Module Workflow

```mermaid
graph LR
    subgraph Matching steps (lambda/matching.ml)
        split_and_precompile["split_and_precompile"] --> divide["divide by pattern head"]
        divide --> compile_match["compile_match (recursive)"]
        compile_match --> combine["combine_construct / combine_constant"]
        combine --> comp_match_handlers["comp_match_handlers (stitch catch blocks)"]
    end

    subgraph Data Flow
        Texp_match["Texp_match (Typedtree)"] -- Input --> split_and_precompile
        comp_match_handlers -- Output --> Lambda_match["Lambda (Lswitch, Lstaticcatch)"]
    end
```

Sources:  
[lambda/matching.ml:16-88](),  
[lambda/matching.ml:151-165]()  

### Core functions in Matching

| Function                | Description                                                    | Location                      |
|-------------------------|----------------------------------------------------------------|-------------------------------|
| `split_and_precompile`  | Splits initial pattern matching into simpler pattern matrices. | [lambda/matching.ml:30-33]()  |
| `divide`                | Groups rows by discriminating pattern head and strips columns. | [lambda/matching.ml:45-49]()  |
| `compile_match`          | Recursive compilation of pattern submatrices.                  | [lambda/matching.ml:51-55]()  |
| `comp_match_handlers`   | Chains compiled pattern matching cases with catch exceptions.  | [lambda/matching.ml:65-76]()  |

---

## Tail-Call Modulo Cons (TMC) Interaction

The Flambda pipeline integrates with the **Tail-recursion modulo cons (TMC)** optimization, which transforms non-tail recursive functions with constructor applications in tail position into truly tail-recursive forms.

### Key Concepts in TMC

- Uses a **destination-passing style (DPS)** where recursive calls write directly to a mutable placeholder in a heap block.
- `offset destination` represents the location within a heap block that will receive the tail call’s result.
- The `Tmc` module provides functions such as `assign_to_dst` to place the call result into that placeholder using the primitive `Psetfield_computed`.

This integration post-Flambda ensures optimized tail-recursion, minimizing allocations and improving runtime efficiency.

```mermaid
graph TD
    Lambda_IR --> Flambda_IR --> TMC_Optimization --> Closure_Conversion --> Clambda_IR
    TMC_Optimization -->|Destination passing style| Dest_Placeholder
    Dest_Placeholder["offset destination"] -.-> Psetfield_computed
```

Sources:  
[lambda/tmc.ml:43-59](),  
[lambda/tmc.ml:69-72]()  

---

## Flambda to Clambda Lowering and Backend Preparation

After Flambda optimizations, the IR is translated into Clambda IR:

- **Clambda** makes closure allocations explicit.
- Calls are represented either as direct (`Udirect_apply`) when the target is statically known or generic (`Ugeneric_apply`) otherwise.
- Global symbols (external functions, primitives) are accessed through `Pread_symbol`.

This lowering ensures that backend stages can safely assume explicit closures and calls, enabling efficient code generation and register allocation.

| Clambda IR Entity   | Role                                        | Defined in / Source         |
|---------------------|---------------------------------------------|----------------------------|
| `Uclosure`          | Closure creation, capturing environment vars| [middle_end/closure/closure.ml:69-69]()  |
| `Udirect_apply`     | Direct function call to a known label        | [middle_end/closure/closure.ml:67-67]()  |
| `Ugeneric_apply`    | Generic function call (closure lookup)       | [middle_end/closure/closure.ml:68-68]()  |
| `Pread_symbol`      | Accessing named global (e.g. C primitives)  | [middle_end/closure/closure.ml:58-59]()  |

Sources:  
[middle_end/closure/closure.ml:63-92]()  

---

# Summary

The Flambda optimization pipeline is a critical middle-end component in the OCaml native compiler, bridging the high-level typed AST and efficient assembly code. It comprises:

- Conversion from Lambda to an enriched Flambda IR.
- A sequence of optimization passes that inline, specialize, unbox, and optimize closures.
- Integration with tail-call optimizations like TMC.
- Lowering to Clambda IR for backend code generation.

This pipeline enables more aggressive and effective optimizations than traditional Lambda-based compilation, contributing to the performance improvements in OCaml programs compiled with the `-flambda` flag.

---

# References and Sources

- Pattern Matching Compilation: [lambda/matching.ml:16-88](), [lambda/matching.ml:151-165]()
- Lambda to Flambda and Frontend: [lambda/translcore.ml:16-26]()
- Closure Conversion and Flambda passes: [middle_end/closure/closure.ml:16-138](), [middle_end/flambda/closure_conversion.ml:1-20]()
- Tail-Call Modulo Cons (TMC) integration: [lambda/tmc.ml:43-72]()
- Clambda IR definitions: [middle_end/closure/closure.ml:63-92]()

---

