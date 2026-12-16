<!-- source: DeepWiki mcp.deepwiki.com · repo llvm/llvm-project · page 3 LLVM Optimization Infrastructure · fetched 2026-11-17 -->

# LLVM Optimization Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clang/test/CodeGen/sanitize-metadata-nosanitize.c](clang/test/CodeGen/sanitize-metadata-nosanitize.c)
- [llvm/docs/LFI.md](llvm/docs/LFI.md)
- [llvm/include/llvm/Analysis/ConstraintSystem.h](llvm/include/llvm/Analysis/ConstraintSystem.h)
- [llvm/include/llvm/Analysis/LoopAccessAnalysis.h](llvm/include/llvm/Analysis/LoopAccessAnalysis.h)
- [llvm/include/llvm/Analysis/ScalarEvolution.h](llvm/include/llvm/Analysis/ScalarEvolution.h)
- [llvm/include/llvm/Analysis/ScalarEvolutionExpressions.h](llvm/include/llvm/Analysis/ScalarEvolutionExpressions.h)
- [llvm/include/llvm/Analysis/ScalarEvolutionPatternMatch.h](llvm/include/llvm/Analysis/ScalarEvolutionPatternMatch.h)
- [llvm/include/llvm/Analysis/TypeMetadataUtils.h](llvm/include/llvm/Analysis/TypeMetadataUtils.h)
- [llvm/include/llvm/Analysis/VectorUtils.h](llvm/include/llvm/Analysis/VectorUtils.h)
- [llvm/include/llvm/CodeGen/Passes.h](llvm/include/llvm/CodeGen/Passes.h)
- [llvm/include/llvm/IR/MDBuilder.h](llvm/include/llvm/IR/MDBuilder.h)
- [llvm/include/llvm/IR/ProfDataUtils.h](llvm/include/llvm/IR/ProfDataUtils.h)
- [llvm/include/llvm/InitializePasses.h](llvm/include/llvm/InitializePasses.h)
- [llvm/include/llvm/Passes/MachinePassRegistry.def](llvm/include/llvm/Passes/MachinePassRegistry.def)
- [llvm/include/llvm/Passes/PassBuilder.h](llvm/include/llvm/Passes/PassBuilder.h)
- [llvm/include/llvm/Transforms/IPO/LowerTypeTests.h](llvm/include/llvm/Transforms/IPO/LowerTypeTests.h)
- [llvm/include/llvm/Transforms/Scalar/GVN.h](llvm/include/llvm/Transforms/Scalar/GVN.h)
- [llvm/include/llvm/Transforms/Scalar/GVNHoist.h](llvm/include/llvm/Transforms/Scalar/GVNHoist.h)
- [llvm/include/llvm/Transforms/Scalar/GVNSink.h](llvm/include/llvm/Transforms/Scalar/GVNSink.h)
- [llvm/include/llvm/Transforms/Scalar/GVNValueTable.h](llvm/include/llvm/Transforms/Scalar/GVNValueTable.h)
- [llvm/include/llvm/Transforms/Utils/ScalarEvolutionExpander.h](llvm/include/llvm/Transforms/Utils/ScalarEvolutionExpander.h)
- [llvm/lib/Analysis/ConstraintSystem.cpp](llvm/lib/Analysis/ConstraintSystem.cpp)
- [llvm/lib/Analysis/LoopAccessAnalysis.cpp](llvm/lib/Analysis/LoopAccessAnalysis.cpp)
- [llvm/lib/Analysis/LoopCacheAnalysis.cpp](llvm/lib/Analysis/LoopCacheAnalysis.cpp)
- [llvm/lib/Analysis/ScalarEvolution.cpp](llvm/lib/Analysis/ScalarEvolution.cpp)
- [llvm/lib/Analysis/ScalarEvolutionDivision.cpp](llvm/lib/Analysis/ScalarEvolutionDivision.cpp)
- [llvm/lib/Analysis/VectorUtils.cpp](llvm/lib/Analysis/VectorUtils.cpp)
- [llvm/lib/CodeGen/CodeGen.cpp](llvm/lib/CodeGen/CodeGen.cpp)
- [llvm/lib/IR/CMakeLists.txt](llvm/lib/IR/CMakeLists.txt)
- [llvm/lib/IR/Function.cpp](llvm/lib/IR/Function.cpp)
- [llvm/lib/IR/IROptions.cpp](llvm/lib/IR/IROptions.cpp)
- [llvm/lib/IR/IROptions.h](llvm/lib/IR/IROptions.h)
- [llvm/lib/IR/Instruction.cpp](llvm/lib/IR/Instruction.cpp)
- [llvm/lib/IR/MDBuilder.cpp](llvm/lib/IR/MDBuilder.cpp)
- [llvm/lib/IR/ProfDataUtils.cpp](llvm/lib/IR/ProfDataUtils.cpp)
- [llvm/lib/Passes/PassBuilder.cpp](llvm/lib/Passes/PassBuilder.cpp)
- [llvm/lib/Passes/PassBuilderPipelines.cpp](llvm/lib/Passes/PassBuilderPipelines.cpp)
- [llvm/lib/Passes/PassesOptions.h](llvm/lib/Passes/PassesOptions.h)
- [llvm/lib/Passes/PassesOptions.td](llvm/lib/Passes/PassesOptions.td)
- [llvm/lib/Target/PowerPC/PPCLoopInstrFormPrep.cpp](llvm/lib/Target/PowerPC/PPCLoopInstrFormPrep.cpp)
- [llvm/lib/Target/X86/CMakeLists.txt](llvm/lib/Target/X86/CMakeLists.txt)
- [llvm/lib/Target/X86/MCTargetDesc/X86MCLFIRewriter.cpp](llvm/lib/Target/X86/MCTargetDesc/X86MCLFIRewriter.cpp)
- [llvm/lib/Target/X86/MCTargetDesc/X86MCLFIRewriter.h](llvm/lib/Target/X86/MCTargetDesc/X86MCLFIRewriter.h)
- [llvm/lib/Target/X86/X86.h](llvm/lib/Target/X86/X86.h)
- [llvm/lib/Target/X86/X86CodeGenPassBuilder.cpp](llvm/lib/Target/X86/X86CodeGenPassBuilder.cpp)
- [llvm/lib/Target/X86/X86LFIRewritePass.cpp](llvm/lib/Target/X86/X86LFIRewritePass.cpp)
- [llvm/lib/Target/X86/X86PadShortFunction.cpp](llvm/lib/Target/X86/X86PadShortFunction.cpp)
- [llvm/lib/Target/X86/X86PassRegistry.def](llvm/lib/Target/X86/X86PassRegistry.def)
- [llvm/lib/Target/X86/X86TargetMachine.cpp](llvm/lib/Target/X86/X86TargetMachine.cpp)
- [llvm/lib/Transforms/IPO/CrossDSOCFI.cpp](llvm/lib/Transforms/IPO/CrossDSOCFI.cpp)
- [llvm/lib/Transforms/IPO/FatLTOCleanup.cpp](llvm/lib/Transforms/IPO/FatLTOCleanup.cpp)
- [llvm/lib/Transforms/IPO/LowerTypeTests.cpp](llvm/lib/Transforms/IPO/LowerTypeTests.cpp)
- [llvm/lib/Transforms/IPO/ThinLTOBitcodeWriter.cpp](llvm/lib/Transforms/IPO/ThinLTOBitcodeWriter.cpp)
- [llvm/lib/Transforms/Scalar/ConstraintElimination.cpp](llvm/lib/Transforms/Scalar/ConstraintElimination.cpp)
- [llvm/lib/Transforms/Scalar/GVN.cpp](llvm/lib/Transforms/Scalar/GVN.cpp)
- [llvm/lib/Transforms/Scalar/GVNSink.cpp](llvm/lib/Transforms/Scalar/GVNSink.cpp)
- [llvm/lib/Transforms/Scalar/InductiveRangeCheckElimination.cpp](llvm/lib/Transforms/Scalar/InductiveRangeCheckElimination.cpp)
- [llvm/lib/Transforms/Scalar/LoopStrengthReduce.cpp](llvm/lib/Transforms/Scalar/LoopStrengthReduce.cpp)
- [llvm/lib/Transforms/Utils/FunctionComparator.cpp](llvm/lib/Transforms/Utils/FunctionComparator.cpp)
- [llvm/lib/Transforms/Utils/ScalarEvolutionExpander.cpp](llvm/lib/Transforms/Utils/ScalarEvolutionExpander.cpp)
- [llvm/lib/Transforms/Utils/SimplifyCFG.cpp](llvm/lib/Transforms/Utils/SimplifyCFG.cpp)
- [llvm/test/Analysis/LoopAccessAnalysis/bounded-access-pattern.ll](llvm/test/Analysis/LoopAccessAnalysis/bounded-access-pattern.ll)
- [llvm/test/Analysis/LoopAccessAnalysis/different-access-types-rt-checks.ll](llvm/test/Analysis/LoopAccessAnalysis/different-access-types-rt-checks.ll)
- [llvm/test/Analysis/LoopAccessAnalysis/forked-pointers.ll](llvm/test/Analysis/LoopAccessAnalysis/forked-pointers.ll)
- [llvm/test/Analysis/LoopAccessAnalysis/invariant-dep-same-ptr.ll](llvm/test/Analysis/LoopAccessAnalysis/invariant-dep-same-ptr.ll)
- [llvm/test/Analysis/LoopAccessAnalysis/is-safe-dep-distance-narrow-btc.ll](llvm/test/Analysis/LoopAccessAnalysis/is-safe-dep-distance-narrow-btc.ll)
- [llvm/test/Analysis/LoopAccessAnalysis/is-safe-dep-distance-partial-overlap.ll](llvm/test/Analysis/LoopAccessAnalysis/is-safe-dep-distance-partial-overlap.ll)
- [llvm/test/Analysis/LoopAccessAnalysis/mixed-access-sizes-rt-checks.ll](llvm/test/Analysis/LoopAccessAnalysis/mixed-access-sizes-rt-checks.ll)
- [llvm/test/Analysis/LoopAccessAnalysis/multiple-strides-rt-memory-checks.ll](llvm/test/Analysis/LoopAccessAnalysis/multiple-strides-rt-memory-checks.ll)
- [llvm/test/Analysis/LoopAccessAnalysis/non-affine-monotonic-bounds.ll](llvm/test/Analysis/LoopAccessAnalysis/non-affine-monotonic-bounds.ll)
- [llvm/test/Analysis/LoopAccessAnalysis/pointer-phis.ll](llvm/test/Analysis/LoopAccessAnalysis/pointer-phis.ll)
- [llvm/test/Analysis/LoopAccessAnalysis/retry-runtime-checks-after-dependence-analysis-forked-pointers.ll](llvm/test/Analysis/LoopAccessAnalysis/retry-runtime-checks-after-dependence-analysis-forked-pointers.ll)
- [llvm/test/Analysis/LoopAccessAnalysis/retry-runtime-checks-after-dependence-analysis.ll](llvm/test/Analysis/LoopAccessAnalysis/retry-runtime-checks-after-dependence-analysis.ll)
- [llvm/test/Analysis/LoopAccessAnalysis/retry-runtime-checks-incomplete-dependences.ll](llvm/test/Analysis/LoopAccessAnalysis/retry-runtime-checks-incomplete-dependences.ll)
- [llvm/test/Analysis/LoopAccessAnalysis/runtime-check-grouping-wrapping-bounds.ll](llvm/test/Analysis/LoopAccessAnalysis/runtime-check-grouping-wrapping-bounds.ll)
- [llvm/test/Analysis/LoopAccessAnalysis/runtime-checks-max-dependences.ll](llvm/test/Analysis/LoopAccessAnalysis/runtime-checks-max-dependences.ll)
- [llvm/test/Analysis/LoopAccessAnalysis/runtime-checks-may-not-return-call.ll](llvm/test/Analysis/LoopAccessAnalysis/runtime-checks-may-not-return-call.ll)
- [llvm/test/Analysis/LoopAccessAnalysis/runtime-checks-read-write-merge.ll](llvm/test/Analysis/LoopAccessAnalysis/runtime-checks-read-write-merge.ll)
- [llvm/test/Analysis/LoopAccessAnalysis/stencil-group-merging-unknown-deps.ll](llvm/test/Analysis/LoopAccessAnalysis/stencil-group-merging-unknown-deps.ll)
- [llvm/test/Analysis/LoopAccessAnalysis/unknown-dependence-retry-with-runtime-checks.ll](llvm/test/Analysis/LoopAccessAnalysis/unknown-dependence-retry-with-runtime-checks.ll)
- [llvm/test/Analysis/LoopCacheAnalysis/nestedloop-cost.ll](llvm/test/Analysis/LoopCacheAnalysis/nestedloop-cost.ll)
- [llvm/test/Analysis/ScalarEvolution/exit-count-greater-than.ll](llvm/test/Analysis/ScalarEvolution/exit-count-greater-than.ll)
- [llvm/test/Analysis/ScalarEvolution/exit-value-nowrap-flags.ll](llvm/test/Analysis/ScalarEvolution/exit-value-nowrap-flags.ll)
- [llvm/test/Analysis/ScalarEvolution/exit-value-use-flags-folds.ll](llvm/test/Analysis/ScalarEvolution/exit-value-use-flags-folds.ll)
- [llvm/test/Analysis/ScalarEvolution/max-backedge-taken-count-correlated-end.ll](llvm/test/Analysis/ScalarEvolution/max-backedge-taken-count-correlated-end.ll)
- [llvm/test/Analysis/ScalarEvolution/max-backedge-taken-count-guard-info-operand-order.ll](llvm/test/Analysis/ScalarEvolution/max-backedge-taken-count-guard-info-operand-order.ll)
- [llvm/test/Analysis/ScalarEvolution/max-backedge-taken-count-guard-info-rewrite-expressions.ll](llvm/test/Analysis/ScalarEvolution/max-backedge-taken-count-guard-info-rewrite-expressions.ll)
- [llvm/test/Analysis/ScalarEvolution/max-backedge-taken-count-guard-info.ll](llvm/test/Analysis/ScalarEvolution/max-backedge-taken-count-guard-info.ll)
- [llvm/test/Analysis/ScalarEvolution/nsw.ll](llvm/test/Analysis/ScalarEvolution/nsw.ll)
- [llvm/test/Analysis/ScalarEvolution/ranges.ll](llvm/test/Analysis/ScalarEvolution/ranges.ll)
- [llvm/test/Analysis/ScalarEvolution/trip-count-guarded-rhs-minmax.ll](llvm/test/Analysis/ScalarEvolution/trip-count-guarded-rhs-minmax.ll)
- [llvm/test/Analysis/ScalarEvolution/trip-count-lt-overflow-from-guard.ll](llvm/test/Analysis/ScalarEvolution/trip-count-lt-overflow-from-guard.ll)
- [llvm/test/Analysis/ScalarEvolution/trip-count13.ll](llvm/test/Analysis/ScalarEvolution/trip-count13.ll)
- [llvm/test/Analysis/ScalarEvolution/trip-multiple-guard-info.ll](llvm/test/Analysis/ScalarEvolution/trip-multiple-guard-info.ll)
- [llvm/test/CodeGen/Thumb2/LowOverheadLoops/arm_cmplx_dot_prod_f32.ll](llvm/test/CodeGen/Thumb2/LowOverheadLoops/arm_cmplx_dot_prod_f32.ll)
- [llvm/test/CodeGen/Thumb2/mve-pipelineloops.ll](llvm/test/CodeGen/Thumb2/mve-pipelineloops.ll)
- [llvm/test/CodeGen/X86/lfi-align-sjlj.ll](llvm/test/CodeGen/X86/lfi-align-sjlj.ll)
- [llvm/test/CodeGen/X86/lfi-align.ll](llvm/test/CodeGen/X86/lfi-align.ll)
- [llvm/test/CodeGen/X86/llc-pipeline-npm.ll](llvm/test/CodeGen/X86/llc-pipeline-npm.ll)
- [llvm/test/MC/X86/LFI/control-flow-errors.s](llvm/test/MC/X86/LFI/control-flow-errors.s)
- [llvm/test/Other/new-pm-defaults.ll](llvm/test/Other/new-pm-defaults.ll)
- [llvm/test/Other/new-pm-lto-defaults.ll](llvm/test/Other/new-pm-lto-defaults.ll)
- [llvm/test/Other/opt-pipeline-attributor-enable.ll](llvm/test/Other/opt-pipeline-attributor-enable.ll)
- [llvm/test/ThinLTO/X86/cfi-import-internal-coroutine.ll](llvm/test/ThinLTO/X86/cfi-import-internal-coroutine.ll)
- [llvm/test/Transforms/ConstraintElimination/abs.ll](llvm/test/Transforms/ConstraintElimination/abs.ll)
- [llvm/test/Transforms/ConstraintElimination/add-nsw.ll](llvm/test/Transforms/ConstraintElimination/add-nsw.ll)
- [llvm/test/Transforms/ConstraintElimination/and-implied-by-operands.ll](llvm/test/Transforms/ConstraintElimination/and-implied-by-operands.ll)
- [llvm/test/Transforms/ConstraintElimination/cond-used-in-phi.ll](llvm/test/Transforms/ConstraintElimination/cond-used-in-phi.ll)
- [llvm/test/Transforms/ConstraintElimination/decompose-at-use.ll](llvm/test/Transforms/ConstraintElimination/decompose-at-use.ll)
- [llvm/test/Transforms/ConstraintElimination/decompose-signed-preconditions.ll](llvm/test/Transforms/ConstraintElimination/decompose-signed-preconditions.ll)
- [llvm/test/Transforms/ConstraintElimination/decompose-unsigned-preconditions.ll](llvm/test/Transforms/ConstraintElimination/decompose-unsigned-preconditions.ll)
- [llvm/test/Transforms/ConstraintElimination/gep-arithmetic-add.ll](llvm/test/Transforms/ConstraintElimination/gep-arithmetic-add.ll)
- [llvm/test/Transforms/ConstraintElimination/gep-arithmetic-different-types.ll](llvm/test/Transforms/ConstraintElimination/gep-arithmetic-different-types.ll)
- [llvm/test/Transforms/ConstraintElimination/gep-arithmetic.ll](llvm/test/Transforms/ConstraintElimination/gep-arithmetic.ll)
- [llvm/test/Transforms/ConstraintElimination/gep-chains.ll](llvm/test/Transforms/ConstraintElimination/gep-chains.ll)
- [llvm/test/Transforms/ConstraintElimination/gep-sub.ll](llvm/test/Transforms/ConstraintElimination/gep-sub.ll)
- [llvm/test/Transforms/ConstraintElimination/geps-i32-pointer-indexes.ll](llvm/test/Transforms/ConstraintElimination/geps-i32-pointer-indexes.ll)
- [llvm/test/Transforms/ConstraintElimination/geps-unsigned-predicates.ll](llvm/test/Transforms/ConstraintElimination/geps-unsigned-predicates.ll)
- [llvm/test/Transforms/ConstraintElimination/header-induction-start-bounds.ll](llvm/test/Transforms/ConstraintElimination/header-induction-start-bounds.ll)
- [llvm/test/Transforms/ConstraintElimination/induction-condition-in-loop-exit-latch-counted.ll](llvm/test/Transforms/ConstraintElimination/induction-condition-in-loop-exit-latch-counted.ll)
- [llvm/test/Transforms/ConstraintElimination/induction-condition-in-loop-exit-postinc.ll](llvm/test/Transforms/ConstraintElimination/induction-condition-in-loop-exit-postinc.ll)
- [llvm/test/Transforms/ConstraintElimination/induction-condition-in-loop-exit.ll](llvm/test/Transforms/ConstraintElimination/induction-condition-in-loop-exit.ll)
- [llvm/test/Transforms/ConstraintElimination/induction-exit-condition-or-and.ll](llvm/test/Transforms/ConstraintElimination/induction-exit-condition-or-and.ll)
- [llvm/test/Transforms/ConstraintElimination/induction-nowrap-from-scev-not-ir.ll](llvm/test/Transforms/ConstraintElimination/induction-nowrap-from-scev-not-ir.ll)
- [llvm/test/Transforms/ConstraintElimination/induction-phi-compare-header-bound.ll](llvm/test/Transforms/ConstraintElimination/induction-phi-compare-header-bound.ll)
- [llvm/test/Transforms/ConstraintElimination/induction-relational-predicate-latch.ll](llvm/test/Transforms/ConstraintElimination/induction-relational-predicate-latch.ll)
- [llvm/test/Transforms/ConstraintElimination/induction-symbolic-start-postinc.ll](llvm/test/Transforms/ConstraintElimination/induction-symbolic-start-postinc.ll)
- [llvm/test/Transforms/ConstraintElimination/large-constant-ints.ll](llvm/test/Transforms/ConstraintElimination/large-constant-ints.ll)
- [llvm/test/Transforms/ConstraintElimination/loops-bottom-tested-base.ll](llvm/test/Transforms/ConstraintElimination/loops-bottom-tested-base.ll)
- [llvm/test/Transforms/ConstraintElimination/loops-bottom-tested-pointer-cmps.ll](llvm/test/Transforms/ConstraintElimination/loops-bottom-tested-pointer-cmps.ll)
- [llvm/test/Transforms/ConstraintElimination/loops-header-tested-base.ll](llvm/test/Transforms/ConstraintElimination/loops-header-tested-base.ll)
- [llvm/test/Transforms/ConstraintElimination/loops-header-tested-pointer-cmps.ll](llvm/test/Transforms/ConstraintElimination/loops-header-tested-pointer-cmps.ll)
- [llvm/test/Transforms/ConstraintElimination/loops.ll](llvm/test/Transforms/ConstraintElimination/loops.ll)
- [llvm/test/Transforms/ConstraintElimination/materialize-flags.ll](llvm/test/Transforms/ConstraintElimination/materialize-flags.ll)
- [llvm/test/Transforms/ConstraintElimination/max-row-limit.ll](llvm/test/Transforms/ConstraintElimination/max-row-limit.ll)
- [llvm/test/Transforms/ConstraintElimination/monotonic-int-phis-cfg.ll](llvm/test/Transforms/ConstraintElimination/monotonic-int-phis-cfg.ll)
- [llvm/test/Transforms/ConstraintElimination/monotonic-int-phis-decrement.ll](llvm/test/Transforms/ConstraintElimination/monotonic-int-phis-decrement.ll)
- [llvm/test/Transforms/ConstraintElimination/monotonic-int-phis-wrapping.ll](llvm/test/Transforms/ConstraintElimination/monotonic-int-phis-wrapping.ll)
- [llvm/test/Transforms/ConstraintElimination/monotonic-int-phis.ll](llvm/test/Transforms/ConstraintElimination/monotonic-int-phis.ll)
- [llvm/test/Transforms/ConstraintElimination/or-disjoint.ll](llvm/test/Transforms/ConstraintElimination/or-disjoint.ll)
- [llvm/test/Transforms/ConstraintElimination/or.ll](llvm/test/Transforms/ConstraintElimination/or.ll)
- [llvm/test/Transforms/ConstraintElimination/pr70510.ll](llvm/test/Transforms/ConstraintElimination/pr70510.ll)
- [llvm/test/Transforms/ConstraintElimination/shl.ll](llvm/test/Transforms/ConstraintElimination/shl.ll)
- [llvm/test/Transforms/ConstraintElimination/transfer-signed-facts-to-unsigned-is-known-non-negative.ll](llvm/test/Transforms/ConstraintElimination/transfer-signed-facts-to-unsigned-is-known-non-negative.ll)
- [llvm/test/Transforms/ConstraintElimination/wrapping-math.ll](llvm/test/Transforms/ConstraintElimination/wrapping-math.ll)
- [llvm/test/Transforms/CrossDSOCFI/basic.ll](llvm/test/Transforms/CrossDSOCFI/basic.ll)
- [llvm/test/Transforms/FatLTOCleanup/remove-type-checked-load.ll](llvm/test/Transforms/FatLTOCleanup/remove-type-checked-load.ll)
- [llvm/test/Transforms/FunctionAttrs/atomic.ll](llvm/test/Transforms/FunctionAttrs/atomic.ll)
- [llvm/test/Transforms/FunctionAttrs/nosync.ll](llvm/test/Transforms/FunctionAttrs/nosync.ll)
- [llvm/test/Transforms/GVN/PRE/pre-aliasning-path.ll](llvm/test/Transforms/GVN/PRE/pre-aliasning-path.ll)
- [llvm/test/Transforms/GVN/PRE/pre-loop-load.ll](llvm/test/Transforms/GVN/PRE/pre-loop-load.ll)
- [llvm/test/Transforms/GVN/condprop.ll](llvm/test/Transforms/GVN/condprop.ll)
- [llvm/test/Transforms/GVN/icmp-samesign.ll](llvm/test/Transforms/GVN/icmp-samesign.ll)
- [llvm/test/Transforms/GVN/inverse-cmp.ll](llvm/test/Transforms/GVN/inverse-cmp.ll)
- [llvm/test/Transforms/GVN/masked-load-store-no-mem-dep.ll](llvm/test/Transforms/GVN/masked-load-store-no-mem-dep.ll)
- [llvm/test/Transforms/GVN/masked-load-store.ll](llvm/test/Transforms/GVN/masked-load-store.ll)
- [llvm/test/Transforms/GVN/nonescaping.ll](llvm/test/Transforms/GVN/nonescaping.ll)
- [llvm/test/Transforms/GVN/rle-clobbering-store.ll](llvm/test/Transforms/GVN/rle-clobbering-store.ll)
- [llvm/test/Transforms/IndVarSimplify/exit-value-nowrap-flags.ll](llvm/test/Transforms/IndVarSimplify/exit-value-nowrap-flags.ll)
- [llvm/test/Transforms/IndVarSimplify/exit-value-use-flags-folds.ll](llvm/test/Transforms/IndVarSimplify/exit-value-use-flags-folds.ll)
- [llvm/test/Transforms/IndVarSimplify/implied-via-addition.ll](llvm/test/Transforms/IndVarSimplify/implied-via-addition.ll)
- [llvm/test/Transforms/IndVarSimplify/lftr-reuse-long-chain.ll](llvm/test/Transforms/IndVarSimplify/lftr-reuse-long-chain.ll)
- [llvm/test/Transforms/IndVarSimplify/loop-invariant-predicate-samesign.ll](llvm/test/Transforms/IndVarSimplify/loop-invariant-predicate-samesign.ll)
- [llvm/test/Transforms/InstCombine/phi.ll](llvm/test/Transforms/InstCombine/phi.ll)
- [llvm/test/Transforms/LoopLoadElim/versioning-poison-stride.ll](llvm/test/Transforms/LoopLoadElim/versioning-poison-stride.ll)
- [llvm/test/Transforms/LoopLoadElim/wrap-predicate-from-dependence-analysis.ll](llvm/test/Transforms/LoopLoadElim/wrap-predicate-from-dependence-analysis.ll)
- [llvm/test/Transforms/LoopSimplify/profile-info.ll](llvm/test/Transforms/LoopSimplify/profile-info.ll)
- [llvm/test/Transforms/LoopStrengthReduce/X86/lcssa-preservation-regression.ll](llvm/test/Transforms/LoopStrengthReduce/X86/lcssa-preservation-regression.ll)
- [llvm/test/Transforms/LoopStrengthReduce/pr226063.ll](llvm/test/Transforms/LoopStrengthReduce/pr226063.ll)
- [llvm/test/Transforms/LoopVectorize/AArch64/non-affine-monotonic-bounds.ll](llvm/test/Transforms/LoopVectorize/AArch64/non-affine-monotonic-bounds.ll)
- [llvm/test/Transforms/LoopVectorize/interleaved-accesses-retry-runtime-checks.ll](llvm/test/Transforms/LoopVectorize/interleaved-accesses-retry-runtime-checks.ll)
- [llvm/test/Transforms/LoopVectorize/intrinsic.ll](llvm/test/Transforms/LoopVectorize/intrinsic.ll)
- [llvm/test/Transforms/LoopVectorize/non-affine-monotonic-bounds.ll](llvm/test/Transforms/LoopVectorize/non-affine-monotonic-bounds.ll)
- [llvm/test/Transforms/LoopVectorize/version-stride-poison-stride.ll](llvm/test/Transforms/LoopVectorize/version-stride-poison-stride.ll)
- [llvm/test/Transforms/LoopVectorize/version-stride-trip-count-expansion.ll](llvm/test/Transforms/LoopVectorize/version-stride-trip-count-expansion.ll)
- [llvm/test/Transforms/LowerTypeTests/cfi-jumptable-hotness-summary.ll](llvm/test/Transforms/LowerTypeTests/cfi-jumptable-hotness-summary.ll)
- [llvm/test/Transforms/LowerTypeTests/cfi-jumptable-hotness.ll](llvm/test/Transforms/LowerTypeTests/cfi-jumptable-hotness.ll)
- [llvm/test/Transforms/LowerTypeTests/drop-type-checked-load-no-type-test.ll](llvm/test/Transforms/LowerTypeTests/drop-type-checked-load-no-type-test.ll)
- [llvm/test/Transforms/LowerTypeTests/drop-type-checked-load.ll](llvm/test/Transforms/LowerTypeTests/drop-type-checked-load.ll)
- [llvm/test/Transforms/LowerTypeTests/promoted-internal.ll](llvm/test/Transforms/LowerTypeTests/promoted-internal.ll)
- [llvm/test/Transforms/MergeFunc/atomic-align.ll](llvm/test/Transforms/MergeFunc/atomic-align.ll)
- [llvm/test/Transforms/MergeFunc/call-function-type.ll](llvm/test/Transforms/MergeFunc/call-function-type.ll)
- [llvm/test/Transforms/MergeFunc/landingpad-cleanup.ll](llvm/test/Transforms/MergeFunc/landingpad-cleanup.ll)
- [llvm/test/Transforms/PGOProfile/profcheck-integration-pipelines.ll](llvm/test/Transforms/PGOProfile/profcheck-integration-pipelines.ll)
- [llvm/test/Transforms/PhaseOrdering/X86/expand-memcmp-middle-end.ll](llvm/test/Transforms/PhaseOrdering/X86/expand-memcmp-middle-end.ll)
- [llvm/test/Transforms/PhaseOrdering/X86/pr38280.ll](llvm/test/Transforms/PhaseOrdering/X86/pr38280.ll)
- [llvm/test/Transforms/PhaseOrdering/X86/ptrtoaddr-ptrtoint.ll](llvm/test/Transforms/PhaseOrdering/X86/ptrtoaddr-ptrtoint.ll)
- [llvm/test/Transforms/PhaseOrdering/constraint-eliminiation-interactions.ll](llvm/test/Transforms/PhaseOrdering/constraint-eliminiation-interactions.ll)
- [llvm/test/Transforms/PhaseOrdering/lto-is-constant.ll](llvm/test/Transforms/PhaseOrdering/lto-is-constant.ll)
- [llvm/test/Transforms/PhaseOrdering/runtime-check-removal.ll](llvm/test/Transforms/PhaseOrdering/runtime-check-removal.ll)
- [llvm/test/Transforms/SimplifyCFG/X86/hoist-loads-stores-with-cf.ll](llvm/test/Transforms/SimplifyCFG/X86/hoist-loads-stores-with-cf.ll)
- [llvm/test/Transforms/SimplifyCFG/X86/switch-to-lookup-masked-profile.ll](llvm/test/Transforms/SimplifyCFG/X86/switch-to-lookup-masked-profile.ll)
- [llvm/test/Transforms/SimplifyCFG/common-dest-fold-profile.ll](llvm/test/Transforms/SimplifyCFG/common-dest-fold-profile.ll)
- [llvm/test/Transforms/SimplifyCFG/duplicate-landingpad.ll](llvm/test/Transforms/SimplifyCFG/duplicate-landingpad.ll)
- [llvm/test/Transforms/SimplifyCFG/hoist-cb-diff-attrs.ll](llvm/test/Transforms/SimplifyCFG/hoist-cb-diff-attrs.ll)
- [llvm/test/Transforms/SimplifyCFG/preserve-branchweights-switch-create.ll](llvm/test/Transforms/SimplifyCFG/preserve-branchweights-switch-create.ll)
- [llvm/test/Transforms/SimplifyCFG/profile-regression.ll](llvm/test/Transforms/SimplifyCFG/profile-regression.ll)
- [llvm/test/Transforms/SimplifyCFG/speculate-store-metadata.ll](llvm/test/Transforms/SimplifyCFG/speculate-store-metadata.ll)
- [llvm/test/Transforms/SimplifyCFG/switch-select-remap.ll](llvm/test/Transforms/SimplifyCFG/switch-select-remap.ll)
- [llvm/test/Transforms/ThinLTOBitcodeWriter/cfi-functions-hotness.ll](llvm/test/Transforms/ThinLTOBitcodeWriter/cfi-functions-hotness.ll)
- [llvm/test/Transforms/ThinLTOBitcodeWriter/cfi-icall-static-inline-asm.ll](llvm/test/Transforms/ThinLTOBitcodeWriter/cfi-icall-static-inline-asm.ll)
- [llvm/test/Transforms/ThinLTOBitcodeWriter/cfi-relative-vtable.ll](llvm/test/Transforms/ThinLTOBitcodeWriter/cfi-relative-vtable.ll)
- [llvm/test/Transforms/ThinLTOBitcodeWriter/cfi_dso_local_equivalent.ll](llvm/test/Transforms/ThinLTOBitcodeWriter/cfi_dso_local_equivalent.ll)
- [llvm/test/Transforms/ThinLTOBitcodeWriter/comdat.ll](llvm/test/Transforms/ThinLTOBitcodeWriter/comdat.ll)
- [llvm/test/Transforms/ThinLTOBitcodeWriter/split-internal-alias.ll](llvm/test/Transforms/ThinLTOBitcodeWriter/split-internal-alias.ll)
- [llvm/test/Transforms/ThinLTOBitcodeWriter/split-internal1.ll](llvm/test/Transforms/ThinLTOBitcodeWriter/split-internal1.ll)
- [llvm/test/Transforms/ThinLTOBitcodeWriter/split-internal2.ll](llvm/test/Transforms/ThinLTOBitcodeWriter/split-internal2.ll)
- [llvm/test/Transforms/ThinLTOBitcodeWriter/split-vfunc-internal.ll](llvm/test/Transforms/ThinLTOBitcodeWriter/split-vfunc-internal.ll)
- [llvm/test/tools/UpdateTestChecks/update_analyze_test_checks/Inputs/loop-access-analysis.ll.expected](llvm/test/tools/UpdateTestChecks/update_analyze_test_checks/Inputs/loop-access-analysis.ll.expected)
- [llvm/test/tools/UpdateTestChecks/update_analyze_test_checks/Inputs/loop-distribute.ll.expected](llvm/test/tools/UpdateTestChecks/update_analyze_test_checks/Inputs/loop-distribute.ll.expected)
- [llvm/unittests/Analysis/ConstraintSystemTest.cpp](llvm/unittests/Analysis/ConstraintSystemTest.cpp)
- [llvm/unittests/Analysis/ScalarEvolutionTest.cpp](llvm/unittests/Analysis/ScalarEvolutionTest.cpp)
- [llvm/unittests/Transforms/IPO/LowerTypeTests.cpp](llvm/unittests/Transforms/IPO/LowerTypeTests.cpp)
- [llvm/utils/gn/secondary/llvm/lib/IR/BUILD.gn](llvm/utils/gn/secondary/llvm/lib/IR/BUILD.gn)
- [polly/lib/Support/SCEVAffinator.cpp](polly/lib/Support/SCEVAffinator.cpp)

</details>



## Purpose and Scope

The LLVM optimization infrastructure provides a modular and extensible framework for applying a wide range of transformations to LLVM IR at different granularities, such as modules, functions, and loops. This page offers a high-level overview of:

- The pass manager hierarchy that orchestrates pass execution efficiently.
- Core analysis infrastructure that forms the foundation for many optimizations, including alias analysis, scalar evolution, dominator trees, loop/cycle information, and dependence analysis.
- Key transformation passes such as Global Value Numbering (GVN), SimplifyCFG, ConstraintElimination, and loop idiom recognition.
- Links and pointers to detailed child pages covering vectorization, instruction combining, and loop transformations.

This parent page serves as an entry point to understanding how LLVM structures optimization passes, and provides links to specialized child pages for deeper technical details:

- [Loop Vectorization and VPlan](#3.1) — For details on vectorization, see [Loop Vectorization and VPlan](#3.1).
- [InstCombine and Demanded Analysis](#3.2) — For details on instruction combining and demanded analysis, see [InstCombine and Demanded Analysis](#3.2).
- [Loop Transforms, Unrolling, and TargetTransformInfo](#3.3) — For details on loop transformations and target-specific cost modeling, see [Loop Transforms, Unrolling, and TargetTransformInfo](#3.3).

Sources: [llvm/lib/Passes/PassBuilderPipelines.cpp:1-15](), [llvm/lib/Analysis/ScalarEvolution.cpp:9-17]()

---

## Pass Manager Infrastructure

LLVM implements a hierarchical pass manager system designed to execute optimization and analysis passes efficiently and in a well-structured manner. The pass managers handle dependency tracking, caching of analyses, and enforce execution order based on IR granularity.

### Pass Manager Hierarchy

Pass managers operate at different IR units, coordinating passes that work on these units:

| Pass Manager             | IR Scope       | Primary Use Cases                                   |
|-------------------------|----------------|---------------------------------------------------|
| `ModulePassManager`      | Whole Module   | Module-wide optimizations, IPO passes, inlining   |
| `CGSCCPassManager`       | Call Graph SCC | Interprocedural passes such as devirtualization    |
| `FunctionPassManager`    | Single Function| Most scalar and local function optimizations       |
| `LoopPassManager`        | Loop Nests    | Loop-specific optimizations (vectorization, LICM, unrolling) |

The `PassBuilder` (`llvm/lib/Passes/PassBuilderPipelines.cpp`) is the central class configuring these hierarchies into pipelines. It builds canonical pass pipelines that reflect LLVM’s optimization levels and strategies (`-O1`, `-O2`, `-O3`, or custom pipelines).

Sources: [llvm/lib/Passes/PassBuilderPipelines.cpp:1-42]()

---

## Analysis Infrastructure

LLVM relies heavily on a suite of core analyses that are prerequisites for most optimizations. These analyses expose semantic properties of the code, facilitating transformations without breaking correctness.

### Core Analysis Components

| Analysis Framework       | Description                                                                    | Key Class / Code Entity                                       |
|-------------------------|--------------------------------------------------------------------------------|---------------------------------------------------------------|
| **Alias Analysis (AA)** | Determines if two memory references may alias, enabling memory-related opt.     | `AAManager` ([llvm/lib/Passes/PassBuilderPipelines.cpp:19-28]()) |
| **Scalar Evolution (SCEV)** | Models scalar expressions, particularly loop induction variables and trip counts. | `ScalarEvolution` ([llvm/lib/Analysis/ScalarEvolution.cpp:9-17](), [llvm/include/llvm/Analysis/ScalarEvolution.h:60-65]()) |
| **Dominator Tree (DT)** | Computes dominance relations in CFG to assist SSA construction and optimizations. | `DominatorTree` ([llvm/lib/Analysis/ScalarEvolution.cpp:92-94]()) |
| **Loop / Cycle Info**    | Detects loop nests and irreducible cycles essential for loop optimizations.     | `LoopInfo` / `CycleInfo` ([llvm/lib/Transforms/Scalar/ConstraintElimination.cpp:21-25]()) |
| **Loop Access Analysis** | Analyzes memory dependence and runtime access conditions for loop vectorization. | `LoopAccessAnalysis` ([llvm/lib/Analysis/LoopAccessAnalysis.cpp:1-15]()) |

#### Scalar Evolution (`ScalarEvolution`)

Scalar Evolution analyzes how scalar values, mainly induction variables, evolve across loop iterations. It represents expressions as trees of `SCEV` nodes, including polynomial recurrences (`SCEVAddRecExpr`).

This analysis makes it possible to compute:
- Loop trip counts and backedge taken counts.
- Affine and non-affine scalar recurrences.
- No-wrap flags (`nuw`, `nsw`, `nw`) (`[llvm/include/llvm/Analysis/ScalarEvolution.h:73-120]()`).

Sources: [llvm/lib/Analysis/ScalarEvolution.cpp:1-33](), [llvm/include/llvm/Analysis/ScalarEvolution.h:60-120]()

---

## Key Transformation Passes

LLVM implements numerous transformation passes that leverage the analysis infrastructure to optimize IR effectively. Below are several foundational passes.

### Global Value Numbering (`GVN`)

`GVN` eliminates redundant computations and loads by recognizing equivalent values throughout the program. It performs global value numbering combined with simple dead load elimination and supports partial redundancy elimination (PRE) for scalars and loads. It maintains value tables and leader maps (`GVNLeaderMap`) to track equivalences across basic blocks (`[llvm/lib/Transforms/Scalar/GVN.cpp:1-15](), [llvm/lib/Transforms/Scalar/GVN.cpp:158-182]()`).

Sources: [llvm/lib/Transforms/Scalar/GVN.cpp:1-15](), [llvm/lib/Transforms/Scalar/GVN.cpp:158-182]()

---

### SimplifyCFG (`SimplifyCFGPass`)

`SimplifyCFG` performs peephole optimizations on the control flow graph (CFG). Its tasks include:
- Removing unreachable or duplicate basic blocks.
- Folding phi nodes and converting conditional branches into select instructions.
- Speculating cheap instructions to eliminate branches (`[llvm/lib/Transforms/Utils/SimplifyCFG.cpp:1-50]()`).
- Hoisting common instructions and sinking common trailing instructions.

Sources: [llvm/lib/Transforms/Utils/SimplifyCFG.cpp:1-50]()

---

### Constraint Elimination (`ConstraintEliminationPass`)

The `ConstraintElimination` pass simplifies conditional instructions by using symbolic constraints from dominating branch conditions and assumes. It collects inequality constraints using `ConstraintSystem` (`[llvm/lib/Transforms/Scalar/ConstraintElimination.cpp:20-25]()`) and evaluates them to prove conditions always true or false, thereby eliminating redundant conditions.

Sources: [llvm/lib/Transforms/Scalar/ConstraintElimination.cpp:1-30]()

---

### Loop Idiom Recognition (`LoopIdiomRecognize`)

`LoopIdiomRecognize` detects common loop idioms like zeroing loops, bit-manipulation patterns, and `memcpy`/`memset` constructs, replacing them with efficient intrinsics or runtime library calls.

Sources: [llvm/lib/Passes/PassBuilderPipelines.cpp:115-120]()

---

## Child Pages and Specialized Topics

For detailed exploration of the following important LLVM optimization subsystems, please see their dedicated child pages:

- **[Loop Vectorization and VPlan](#3.1)** — Covers the VPlan-based loop vectorization infrastructure, recipes, SLP vectorization, and loop access dependence analysis.
- **[InstCombine and Demanded Analysis](#3.2)** — Documents instruction combining, worklist algorithms, demanded bits/FP class analysis, and KnownBits propagation.
- **[Loop Transforms, Unrolling, and TargetTransformInfo](#3.3)** — Describes loop unrolling, LICM, loop fusion, loop rotation, and TargetTransformInfo cost modeling.

Sources: [llvm/lib/Passes/PassBuilderPipelines.cpp:35-45]()

---

## Bridge: Analysis Infrastructure to Code Entities

### Analysis Infrastructure Code Mapping

Title: "Analysis Infrastructure Mapping to Code Entities"

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        IndVar["Scalar Evolution"]
        MemAccess["Loop Memory Access"]
        Dominance["CFG Dominance"]
        LoopNest["Loop Hierarchy"]
    end

    subgraph "Code Entity Space"
        SCEV_C["class ScalarEvolution\nllvm/lib/Analysis/ScalarEvolution.cpp"]
        LAA_C["class LoopAccessAnalysis\nllvm/lib/Analysis/LoopAccessAnalysis.cpp"]
        DT_C["class DominatorTree\nllvm/include/llvm/IR/Dominators.h"]
        LI_C["class LoopInfo\nllvm/include/llvm/Analysis/LoopInfo.h"]
    end

    IndVar --> SCEV_C
    MemAccess --> LAA_C
    Dominance --> DT_C
    LoopNest --> LI_C
```

Sources: [llvm/lib/Analysis/ScalarEvolution.cpp:9-17](), [llvm/lib/Analysis/LoopAccessAnalysis.cpp:1-15]()

---

### Transformation Passes Code Mapping

Title: "Transformation Passes Mapping to Source Files"

```mermaid
graph TD
    subgraph "Optimization Passes"
        GVNOpt["Global Value Numbering"]
        CFGOpt["CFG Simplification"]
        ConstraintOpt["Constraint Elimination"]
        LoopIdiotOpt["Loop Idiom Recognition"]
    end

    subgraph "Implementation Files"
        GVN_CP["llvm/lib/Transforms/Scalar/GVN.cpp"]
        CFG_CP["llvm/lib/Transforms/Utils/SimplifyCFG.cpp"]
        Constraint_CP["llvm/lib/Transforms/Scalar/ConstraintElimination.cpp"]
        PassBuilder_CP["llvm/lib/Passes/PassBuilderPipelines.cpp"]
    end

    GVNOpt --> GVN_CP
    CFGOpt --> CFG_CP
    ConstraintOpt --> Constraint_CP
    LoopIdiotOpt --> PassBuilder_CP
```

Sources: [llvm/lib/Transforms/Scalar/GVN.cpp:1-15](), [llvm/lib/Transforms/Utils/SimplifyCFG.cpp:1-15](), [llvm/lib/Transforms/Scalar/ConstraintElimination.cpp:1-20](), [llvm/lib/Passes/PassBuilderPipelines.cpp:110-125]()

---

# Summary

LLVM's Optimization Infrastructure builds on a robust pass manager hierarchy and a rich analysis framework. Core analyses such as `ScalarEvolution`, `DominatorTree`, and `AliasAnalysis` enable complex transformations. Foundational passes like `GVN` and `SimplifyCFG` clean and optimize the IR’s scalar code and control flow, while constraint elimination and idiom recognition address specialized canonicalization opportunities.

This parent page sketches the landscape and how its pieces fit together, while child pages dive deeply into loop vectorization, instruction combining, and loop transformation passes.

---

