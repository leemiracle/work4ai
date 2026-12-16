<!-- source: DeepWiki mcp.deepwiki.com · repo modular/modular · extra page IR Dialects & Middle-End Passes (LIT, KGEN, POP, CO, HLCF) · fetched 2026-11-19 -->

# IR Dialects & Middle-End Passes (LIT, KGEN, POP, CO, HLCF)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Mojo/include/Mojo/HLCFDialect/HLCFDialect.td](Mojo/include/Mojo/HLCFDialect/HLCFDialect.td)
- [Mojo/include/Mojo/HLCFDialect/HLCFOps.td](Mojo/include/Mojo/HLCFDialect/HLCFOps.td)
- [Mojo/include/Mojo/KGENDialect/CompilerCaches.h](Mojo/include/Mojo/KGENDialect/CompilerCaches.h)
- [Mojo/include/Mojo/KGENDialect/KGENAttrs.h](Mojo/include/Mojo/KGENDialect/KGENAttrs.h)
- [Mojo/include/Mojo/KGENDialect/KGENParameters.h](Mojo/include/Mojo/KGENDialect/KGENParameters.h)
- [Mojo/include/Mojo/KGENDialect/KGENTypes.h](Mojo/include/Mojo/KGENDialect/KGENTypes.h)
- [Mojo/include/Mojo/KGENDialect/ParameterEvaluator.h](Mojo/include/Mojo/KGENDialect/ParameterEvaluator.h)
- [Mojo/include/Mojo/ToolCommon/ElaborationStats.h](Mojo/include/Mojo/ToolCommon/ElaborationStats.h)
- [Mojo/lib/Compiler/Pipeline/Pipeline.cpp](Mojo/lib/Compiler/Pipeline/Pipeline.cpp)
- [Mojo/lib/Elaborator/ElaborationStats.cpp](Mojo/lib/Elaborator/ElaborationStats.cpp)
- [Mojo/lib/Elaborator/Elaborator.cpp](Mojo/lib/Elaborator/Elaborator.cpp)
- [Mojo/lib/Elaborator/Elaborator.h](Mojo/lib/Elaborator/Elaborator.h)
- [Mojo/lib/Elaborator/ElaboratorHelper.cpp](Mojo/lib/Elaborator/ElaboratorHelper.cpp)
- [Mojo/lib/Elaborator/ElaboratorHelper.h](Mojo/lib/Elaborator/ElaboratorHelper.h)
- [Mojo/lib/Elaborator/IREvaluator.cpp](Mojo/lib/Elaborator/IREvaluator.cpp)
- [Mojo/lib/Elaborator/IREvaluatorContext.cpp](Mojo/lib/Elaborator/IREvaluatorContext.cpp)
- [Mojo/lib/Elaborator/IREvaluatorContext.h](Mojo/lib/Elaborator/IREvaluatorContext.h)
- [Mojo/lib/Elaborator/ParametricElaborator.cpp](Mojo/lib/Elaborator/ParametricElaborator.cpp)
- [Mojo/lib/Elaborator/ParametricIREvaluator.cpp](Mojo/lib/Elaborator/ParametricIREvaluator.cpp)
- [Mojo/lib/HLCFDialect/HLCFOps.cpp](Mojo/lib/HLCFDialect/HLCFOps.cpp)
- [Mojo/lib/HLCFDialect/HLCFOpsCanonicalizers.cpp](Mojo/lib/HLCFDialect/HLCFOpsCanonicalizers.cpp)
- [Mojo/lib/KGENDialect/KGENAttrs.cpp](Mojo/lib/KGENDialect/KGENAttrs.cpp)
- [Mojo/lib/KGENDialect/KGENParameters.cpp](Mojo/lib/KGENDialect/KGENParameters.cpp)
- [Mojo/lib/KGENDialect/ParameterEvaluator.cpp](Mojo/lib/KGENDialect/ParameterEvaluator.cpp)
- [Mojo/lib/LITDialect/OriginTrackable.cpp](Mojo/lib/LITDialect/OriginTrackable.cpp)
- [Mojo/lib/LowerLIT/CheckLifetimes.cpp](Mojo/lib/LowerLIT/CheckLifetimes.cpp)
- [Mojo/lib/LowerLIT/LowerSemanticCF.cpp](Mojo/lib/LowerLIT/LowerSemanticCF.cpp)
- [Mojo/lib/MojoParser/InferenceState.cpp](Mojo/lib/MojoParser/InferenceState.cpp)
- [Mojo/lib/MojoParser/InferenceState.h](Mojo/lib/MojoParser/InferenceState.h)
- [Mojo/lib/MojoParser/ParamInf.h](Mojo/lib/MojoParser/ParamInf.h)
- [Mojo/lib/MojoParser/SpecializeInf.cpp](Mojo/lib/MojoParser/SpecializeInf.cpp)
- [Mojo/lib/MojoParser/Traits.h](Mojo/lib/MojoParser/Traits.h)
- [Mojo/lib/Transforms/LowerClosures.cpp](Mojo/lib/Transforms/LowerClosures.cpp)
- [Mojo/lib/Transforms/RemoveUnusedParams.cpp](Mojo/lib/Transforms/RemoveUnusedParams.cpp)
- [Mojo/test/kgen/hlcf-ir/hlcf-canonicalize.mlir](Mojo/test/kgen/hlcf-ir/hlcf-canonicalize.mlir)
- [Mojo/test/kgen/hlcf-ir/hlcf-errors.mlir](Mojo/test/kgen/hlcf-ir/hlcf-errors.mlir)
- [Mojo/test/kgen/hlcf-ir/hlcf-ops.mlir](Mojo/test/kgen/hlcf-ir/hlcf-ops.mlir)
- [Mojo/test/kgen/kgen-dialect/kgen-param-exprs.mlir](Mojo/test/kgen/kgen-dialect/kgen-param-exprs.mlir)
- [Mojo/test/kgen/kgen-dialect/kgen-verify-errors.mlir](Mojo/test/kgen/kgen-dialect/kgen-verify-errors.mlir)
- [Mojo/test/kgen/kgen-dialect/verify-parameters.mlir](Mojo/test/kgen/kgen-dialect/verify-parameters.mlir)
- [Mojo/test/kgen/kgen-elaborate/elaborate-deferred.mlir](Mojo/test/kgen/kgen-elaborate/elaborate-deferred.mlir)
- [Mojo/test/kgen/kgen-elaborate/elaborate-extension.mlir](Mojo/test/kgen/kgen-elaborate/elaborate-extension.mlir)
- [Mojo/test/kgen/kgen-elaborate/elaborate-stats.mlir](Mojo/test/kgen/kgen-elaborate/elaborate-stats.mlir)
- [Mojo/test/kgen/kgen-elaborate/elaborate.mlir](Mojo/test/kgen/kgen-elaborate/elaborate.mlir)
- [Mojo/test/kgen/kgen-elaborate/issue1144.mlir](Mojo/test/kgen/kgen-elaborate/issue1144.mlir)
- [Mojo/test/kgen/lower-lit/lower-semantic-cf-errors.mlir](Mojo/test/kgen/lower-lit/lower-semantic-cf-errors.mlir)
- [Mojo/test/kgen/lower-lit/lower-semantic-cf.mlir](Mojo/test/kgen/lower-lit/lower-semantic-cf.mlir)
- [Mojo/test/kgen/pop-to-llvm/constants.mlir](Mojo/test/kgen/pop-to-llvm/constants.mlir)
- [Mojo/test/kgen/transforms/mem-2-reg.mlir](Mojo/test/kgen/transforms/mem-2-reg.mlir)
- [Mojo/test/kgen/transforms/parametric-inline.mlir](Mojo/test/kgen/transforms/parametric-inline.mlir)
- [Mojo/test/kgen/transforms/reorder-param-decls.mlir](Mojo/test/kgen/transforms/reorder-param-decls.mlir)
- [Mojo/test/mojo-integration/closure_imm_arg_to_var_param_field.mojo](Mojo/test/mojo-integration/closure_imm_arg_to_var_param_field.mojo)
- [Mojo/test/mojo-integration/name-mangling/elaborate.mlir](Mojo/test/mojo-integration/name-mangling/elaborate.mlir)
- [Mojo/test/mojo-integration/variadic_pack_concat.mojo](Mojo/test/mojo-integration/variadic_pack_concat.mojo)
- [Mojo/test/mojo-parser/decls/fn_def_decls.mojo](Mojo/test/mojo-parser/decls/fn_def_decls.mojo)
- [Mojo/test/mojo-parser/decls/pack_errors.mojo](Mojo/test/mojo-parser/decls/pack_errors.mojo)
- [Mojo/test/mojo-parser/decls/pack_forward_local.mojo](Mojo/test/mojo-parser/decls/pack_forward_local.mojo)
- [Mojo/test/mojo-parser/decls/where_integer_equality.mojo](Mojo/test/mojo-parser/decls/where_integer_equality.mojo)
- [Mojo/test/mojo-parser/exprs/generator_type.mojo](Mojo/test/mojo-parser/exprs/generator_type.mojo)
- [Mojo/test/mojo-parser/exprs/ternary_type_refinement.mojo](Mojo/test/mojo-parser/exprs/ternary_type_refinement.mojo)
- [Mojo/test/mojo-parser/marking_defaulted_trait_methods.mojo](Mojo/test/mojo-parser/marking_defaulted_trait_methods.mojo)
- [Mojo/test/mojo-parser/ownership/ownership_cf.mojo](Mojo/test/mojo-parser/ownership/ownership_cf.mojo)
- [Mojo/test/mojo-parser/param_uses_shared_type_dag.mojo](Mojo/test/mojo-parser/param_uses_shared_type_dag.mojo)
- [Mojo/test/mojo-parser/resolved_full_signature.mojo](Mojo/test/mojo-parser/resolved_full_signature.mojo)
- [Mojo/test/mojo-parser/statements/comptime_if.mojo](Mojo/test/mojo-parser/statements/comptime_if.mojo)
- [Mojo/test/mojo-tool/build/elaboration_stats.mojo](Mojo/test/mojo-tool/build/elaboration_stats.mojo)
- [Mojo/test/mojo-tool/build/functions_in_module_escaped_name.mojo](Mojo/test/mojo-tool/build/functions_in_module_escaped_name.mojo)
- [Mojo/unittests/kgen-dialect/CompilerCachesTest.cpp](Mojo/unittests/kgen-dialect/CompilerCachesTest.cpp)

</details>



## Purpose and Scope

This page details the Mojo compiler’s MLIR dialects and middle-end infrastructure: KGEN type/attribute definitions and parameter evaluation, HLCF structured control flow and canonicalization, LIT semantic control flow lowering, value lifetime checking and destructor insertion, and middle-end optimization passes (including SROA, Mem2Reg, canonicalization, and CSE) invoked during elaboration [Mojo/lib/LowerLIT/LowerSemanticCF.cpp:14-30](), [Mojo/lib/LowerLIT/CheckLifetimes.cpp:14-17](), [Mojo/lib/Elaborator/Elaborator.cpp:88-100]().

Sources: [Mojo/lib/LowerLIT/LowerSemanticCF.cpp:14-30](), [Mojo/lib/LowerLIT/CheckLifetimes.cpp:14-17](), [Mojo/lib/Elaborator/Elaborator.cpp:88-100]()

---

## Dialect Hierarchy and Roles

The Mojo compiler dialect stack manages source-level abstractions down to structured intermediate representations before lowering to LLVM IR. The primary middle-end dialects include LIT (source semantics and statements), KGEN (parametric types, attributes, and generators), HLCF (high-level control flow), POP (primitive operations and builtin casts), and CO (closures/coroutines).

| Dialect | Role & Implementation Summary | Key Code References |
|---|---|---|
| **LIT** | Captures source-level operations, statements, loops, and try/except/finally blocks prior to semantic control-flow lowering. | [Mojo/lib/LowerLIT/LowerSemanticCF.cpp:48-83]() |
| **KGEN** | Manages parametric types (`SIMDType`, `StructType`, `PointerType`), attributes, parameter expressions, and generator instantiation. | [Mojo/lib/KGENDialect/KGENAttrs.cpp:72-99](), [Mojo/lib/KGENDialect/ParameterEvaluator.cpp:39-105]() |
| **HLCF** | High-level control flow (`hlcf.for`, `hlcf.if`, `hlcf.loop`) with canonicalization patterns, range checks, and structured loop/branch representations. | [Mojo/include/Mojo/HLCFDialect/HLCFOps.td:36-50](), [Mojo/lib/HLCFDialect/HLCFOpsCanonicalizers.cpp:31-61]() |
| **POP** | Handles primitive operator casts between builtin types and KGEN types (`pop.cast_from_builtin`, `pop.cast_to_builtin`). | [Mojo/test/kgen/kgen-elaborate/elaborate.mlir:136-159]() |
| **CO** | Manages closure outlining and coroutine/capture structures (referenced in middle-end lowering passes). | [Mojo/lib/LowerLIT/LowerSemanticCF.cpp:23-30]() |

Sources: [Mojo/lib/LowerLIT/LowerSemanticCF.cpp:23-30](), [Mojo/lib/LowerLIT/LowerSemanticCF.cpp:48-83](), [Mojo/include/Mojo/HLCFDialect/HLCFOps.td:36-50](), [Mojo/lib/KGENDialect/KGENAttrs.cpp:72-99](), [Mojo/test/kgen/kgen-elaborate/elaborate.mlir:136-159]()

### Data Flow and Lowering Pipeline

The following diagram maps high-level compiler concepts to specific code entities in the dialect and middle-end layers.

**Compiler Concepts Mapped to Dialect Entities**
```mermaid
graph LR
    SourceSemantics["Source Semantics"] --> LitFunction["LIT::FnOp"]
    LitFunction --> LoweringPass["LowerSemanticCF"]
    LoweringPass --> StructuredCF["HLCF::IfOp / HLCF::ForOp"]
    StructuredCF --> Canonicalizers["HLCFOpsCanonicalizers"]
    ParametricTypes["KGEN Parametric Types"] --> TypeReg["KGENDialect::registerTypes"]
    ParametricAttrs["KGEN Attributes"] --> AttrReg["KGENDialect::registerAttributes"]
    LifetimeChecks["Lifetime / Destructors"] --> CheckLifetimes["CheckLifetimes.cpp"]
    Optimizations["Mid-End Optimization Passes"] --> PassMgr["PassManager (SROA, Mem2Reg, CSE)"]
```
Sources: [Mojo/lib/LowerLIT/LowerSemanticCF.cpp:48-83](), [Mojo/lib/HLCFDialect/HLCFOpsCanonicalizers.cpp:31-61](), [Mojo/lib/KGENDialect/KGENAttrs.cpp:72-99](), [Mojo/lib/LowerLIT/CheckLifetimes.cpp:14-17](), [Mojo/lib/Elaborator/Elaborator.cpp:88-100]()

Sources: [Mojo/lib/LowerLIT/LowerSemanticCF.cpp:48-83](), [Mojo/lib/HLCFDialect/HLCFOpsCanonicalizers.cpp:31-61](), [Mojo/lib/KGENDialect/KGENAttrs.cpp:72-99](), [Mojo/lib/LowerLIT/CheckLifetimes.cpp:14-17](), [Mojo/lib/Elaborator/Elaborator.cpp:88-100]()

---

## KGEN Dialect & Parametric Meta-Programming

KGEN provides the core meta-programming infrastructure for Mojo. It defines parameter expressions, type generators, and compile-time evaluation mechanisms.

### Attribute and Type Registration

`KGENDialect::registerAttributes` registers compound parameter attributes—such as `ParamOperatorAttr`, `QuoteAttr`, and `ParamListAttr`—which enable deduplicated printing and parametric transformations [Mojo/lib/KGENDialect/KGENAttrs.cpp:76-99]().

```cpp
void KGENDialect::registerAttributes() {
  addAttributes<
#define GET_ATTRDEF_LIST
#include "Mojo/KGENDialect/KGENAttrs.cpp.inc"
      >();
  registerNonTrivialParamAttrs<
      ParamOperatorAttr, ParamIdenticalAttr, BindParamsAttr,
      CastFromBuiltinAttr, CastToBuiltinAttr, TypeConformsToTraitAttr,
      UpcastAttr, DowncastAttr, ExtensionAttr, QuoteAttr, GeneratorAttr,
      FuncPtrBitcastAttr, GetWitnessAttr, ParamListReduceAttr,
      ParamListTabulateAttr, ParamListSizeAttr, ParamListGetAttr,
      ParamListConcatAttr, GetTypeNameAttr, GetBaseTypeNameAttr, ...>();
}
```
*Cited from [Mojo/lib/KGENDialect/KGENAttrs.cpp:76-99]()*

### Deferred Types and Parameter Evaluation

During elaboration, parameter expressions are evaluated via `ParameterEvaluationContext`. Deferred types (`!kgen.deferred_type`) are dynamically concretized by evaluating component attributes and re-parsing the resulting MLIR type string [Mojo/lib/KGENDialect/ParameterEvaluator.cpp:39-105]().

Sources: [Mojo/lib/KGENDialect/KGENAttrs.cpp:76-99](), [Mojo/lib/KGENDialect/ParameterEvaluator.cpp:39-105]()

---

## Middle-End Optimization Passes & Verification

### HLCF Dialect & Canonicalization

HLCF operations implement control flow with structured regions. `HLCFParentOp` declares control-flow and interpreter interfaces, while `HLCFTerminatorOp` defines terminators like `hlcf.yield`, `hlcf.break`, and `hlcf.continue` [Mojo/include/Mojo/HLCFDialect/HLCFOps.td:36-50]().

Canonicalization helpers (such as `replaceOpWithRegion`) inline single-block regions, wire `YieldOp` results to parent operations, or prune dead code following unconditional terminators [Mojo/lib/HLCFDialect/HLCFOpsCanonicalizers.cpp:31-61]().

```cpp
static void replaceOpWithRegion(PatternRewriter &rewriter, Operation *op,
                                Region &region, ValueRange blockArgs = {}) {
  Block *block = &region.front();
  Operation *terminator = block->getTerminator();
  rewriter.inlineBlockBefore(block, op, blockArgs);
  if (isa<YieldOp>(terminator)) {
    rewriter.replaceOp(op, terminator->getOperands());
    rewriter.eraseOp(terminator);
  } else {
    eraseOpsAfter(rewriter, op);
    rewriter.eraseOp(op);
  }
}
```
*Cited from [Mojo/lib/HLCFDialect/HLCFOpsCanonicalizers.cpp:42-59]()*

Sources: [Mojo/include/Mojo/HLCFDialect/HLCFOps.td:36-50](), [Mojo/lib/HLCFDialect/HLCFOpsCanonicalizers.cpp:31-61]()

### Semantic Control-Flow Lowering (`LowerSemanticCF`)

The `LowerSemanticCF` pass performs a depth-first traversal of the function region tree to convert source-level semantic control flow (such as `lit.break`) into structured HLCF terminators while diagnosing unreachable code and managing loop contexts [Mojo/lib/LowerLIT/LowerSemanticCF.cpp:48-83]().

Sources: [Mojo/lib/LowerLIT/LowerSemanticCF.cpp:48-83]()

### Lifetime Checking & Destructor Insertion

The lifetime check pass (`CheckLifetimes.cpp`) verifies value lifetime invariants—ensuring variables are defined before use—and automatically inserts destructors for implicitly destroyed values, utilizing data structures like `RaiseSetEntry` and `MatchSetEntry` to track control-flow exits across exceptions and matches [Mojo/lib/LowerLIT/CheckLifetimes.cpp:14-17](), [Mojo/lib/LowerLIT/CheckLifetimes.cpp:57-96]().

Sources: [Mojo/lib/LowerLIT/CheckLifetimes.cpp:14-17](), [Mojo/lib/LowerLIT/CheckLifetimes.cpp:57-96]()

### Optimization Pipeline During Elaboration

When compiling or elaborating functions (even under `-O0` modes), the compiler applies an initial sequence of middle-end optimization passes to clean up intermediate IR: canonicalization, SROA (Scalar Replacement of Aggregates), Mem2Reg, and Common Subexpression Elimination (CSE) [Mojo/lib/Elaborator/Elaborator.cpp:88-100]().

```cpp
    if (optimize) {
      clone = func.clone();
      func = *clone;
      mlir::PassManager mgr(clone->getContext());
      mgr.enableVerifier(false);
      mgr.addPass(createCanonicalizer());
      mgr.addPass(createSROA());
      mgr.addPass(createMem2Reg());
      mgr.addPass(createCanonicalizer());
      mgr.addPass(mlir::createCSEPass());
      (void)mgr.run(*clone);
    }
```
*Cited from [Mojo/lib/Elaborator/Elaborator.cpp:88-100]()*

Sources: [Mojo/lib/Elaborator/Elaborator.cpp:88-100]()

---

