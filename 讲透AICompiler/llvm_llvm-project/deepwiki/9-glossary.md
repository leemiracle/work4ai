<!-- source: DeepWiki mcp.deepwiki.com · repo llvm/llvm-project · page 9 Glossary · fetched 2026-11-17 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clang/include/clang/CIR/Dialect/IR/CIRAttrs.td](clang/include/clang/CIR/Dialect/IR/CIRAttrs.td)
- [clang/include/clang/CIR/Dialect/IR/CIRCUDAAttrs.td](clang/include/clang/CIR/Dialect/IR/CIRCUDAAttrs.td)
- [clang/include/clang/CIR/Dialect/IR/CIRDialect.td](clang/include/clang/CIR/Dialect/IR/CIRDialect.td)
- [clang/include/clang/CIR/Dialect/IR/CIREnumAttr.td](clang/include/clang/CIR/Dialect/IR/CIREnumAttr.td)
- [clang/include/clang/CIR/Dialect/IR/CIROps.td](clang/include/clang/CIR/Dialect/IR/CIROps.td)
- [clang/include/clang/CIR/MissingFeatures.h](clang/include/clang/CIR/MissingFeatures.h)
- [clang/lib/CIR/CodeGen/CIRGenAtomic.cpp](clang/lib/CIR/CodeGen/CIRGenAtomic.cpp)
- [clang/lib/CIR/CodeGen/CIRGenBuilder.h](clang/lib/CIR/CodeGen/CIRGenBuilder.h)
- [clang/lib/CIR/CodeGen/CIRGenBuiltin.cpp](clang/lib/CIR/CodeGen/CIRGenBuiltin.cpp)
- [clang/lib/CIR/CodeGen/CIRGenCUDANV.cpp](clang/lib/CIR/CodeGen/CIRGenCUDANV.cpp)
- [clang/lib/CIR/CodeGen/CIRGenCall.cpp](clang/lib/CIR/CodeGen/CIRGenCall.cpp)
- [clang/lib/CIR/CodeGen/CIRGenCoroutine.cpp](clang/lib/CIR/CodeGen/CIRGenCoroutine.cpp)
- [clang/lib/CIR/CodeGen/CIRGenExpr.cpp](clang/lib/CIR/CodeGen/CIRGenExpr.cpp)
- [clang/lib/CIR/CodeGen/CIRGenExprAggregate.cpp](clang/lib/CIR/CodeGen/CIRGenExprAggregate.cpp)
- [clang/lib/CIR/CodeGen/CIRGenExprScalar.cpp](clang/lib/CIR/CodeGen/CIRGenExprScalar.cpp)
- [clang/lib/CIR/CodeGen/CIRGenFunction.cpp](clang/lib/CIR/CodeGen/CIRGenFunction.cpp)
- [clang/lib/CIR/CodeGen/CIRGenFunction.h](clang/lib/CIR/CodeGen/CIRGenFunction.h)
- [clang/lib/CIR/CodeGen/CIRGenModule.cpp](clang/lib/CIR/CodeGen/CIRGenModule.cpp)
- [clang/lib/CIR/CodeGen/CIRGenModule.h](clang/lib/CIR/CodeGen/CIRGenModule.h)
- [clang/lib/CIR/CodeGen/Targets/NVPTX.cpp](clang/lib/CIR/CodeGen/Targets/NVPTX.cpp)
- [clang/lib/CIR/Dialect/IR/CIRAttrs.cpp](clang/lib/CIR/Dialect/IR/CIRAttrs.cpp)
- [clang/lib/CIR/Dialect/IR/CIRDialect.cpp](clang/lib/CIR/Dialect/IR/CIRDialect.cpp)
- [clang/lib/CIR/Dialect/IR/CIRMemorySlot.cpp](clang/lib/CIR/Dialect/IR/CIRMemorySlot.cpp)
- [clang/lib/CIR/Dialect/Transforms/CIRCanonicalize.cpp](clang/lib/CIR/Dialect/Transforms/CIRCanonicalize.cpp)
- [clang/lib/CIR/Dialect/Transforms/CIRSimplify.cpp](clang/lib/CIR/Dialect/Transforms/CIRSimplify.cpp)
- [clang/lib/CIR/Dialect/Transforms/LoweringPrepare.cpp](clang/lib/CIR/Dialect/Transforms/LoweringPrepare.cpp)
- [clang/lib/CIR/Dialect/Transforms/TargetLowering/Targets/AMDGPU.cpp](clang/lib/CIR/Dialect/Transforms/TargetLowering/Targets/AMDGPU.cpp)
- [clang/lib/CIR/Lowering/DirectToLLVM/LowerToLLVM.cpp](clang/lib/CIR/Lowering/DirectToLLVM/LowerToLLVM.cpp)
- [clang/lib/CIR/Lowering/DirectToLLVM/LowerToLLVMIR.cpp](clang/lib/CIR/Lowering/DirectToLLVM/LowerToLLVMIR.cpp)
- [clang/test/CIR/CodeGen/assign-operator.cpp](clang/test/CIR/CodeGen/assign-operator.cpp)
- [clang/test/CIR/CodeGen/atomic-libcall.c](clang/test/CIR/CodeGen/atomic-libcall.c)
- [clang/test/CIR/CodeGen/atomic-padded-in-if.c](clang/test/CIR/CodeGen/atomic-padded-in-if.c)
- [clang/test/CIR/CodeGen/atomic-scoped.c](clang/test/CIR/CodeGen/atomic-scoped.c)
- [clang/test/CIR/CodeGen/atomic.c](clang/test/CIR/CodeGen/atomic.c)
- [clang/test/CIR/CodeGen/matrix-add.c](clang/test/CIR/CodeGen/matrix-add.c)
- [clang/test/CIR/CodeGen/matrix-sub.c](clang/test/CIR/CodeGen/matrix-sub.c)
- [clang/test/CIR/CodeGen/matrix.cpp](clang/test/CIR/CodeGen/matrix.cpp)
- [clang/test/CIR/CodeGen/pack-indexing.cpp](clang/test/CIR/CodeGen/pack-indexing.cpp)
- [clang/test/CIR/CodeGen/union-copy-move-assignment.cpp](clang/test/CIR/CodeGen/union-copy-move-assignment.cpp)
- [clang/test/CIR/CodeGenBuiltins/X86/avx512-reduceIntrin.c](clang/test/CIR/CodeGenBuiltins/X86/avx512-reduceIntrin.c)
- [clang/test/CIR/CodeGenBuiltins/X86/avx512-reduceMinMaxIntrin.c](clang/test/CIR/CodeGenBuiltins/X86/avx512-reduceMinMaxIntrin.c)
- [clang/test/CIR/CodeGenBuiltins/X86/avx512fp16-builtins.c](clang/test/CIR/CodeGenBuiltins/X86/avx512fp16-builtins.c)
- [clang/test/CIR/CodeGenBuiltins/X86/avx512vlfp16-builtins.c](clang/test/CIR/CodeGenBuiltins/X86/avx512vlfp16-builtins.c)
- [clang/test/CIR/CodeGenBuiltins/builtin-fpclassify.c](clang/test/CIR/CodeGenBuiltins/builtin-fpclassify.c)
- [clang/test/CIR/CodeGenBuiltins/builtin-isfpclass.c](clang/test/CIR/CodeGenBuiltins/builtin-isfpclass.c)
- [clang/test/CIR/CodeGenBuiltins/builtin-isinf-sign.c](clang/test/CIR/CodeGenBuiltins/builtin-isinf-sign.c)
- [clang/test/CIR/CodeGenBuiltins/builtin-reduce-arithmetic-sve.c](clang/test/CIR/CodeGenBuiltins/builtin-reduce-arithmetic-sve.c)
- [clang/test/CIR/CodeGenBuiltins/builtin-reduce-arithmetic.c](clang/test/CIR/CodeGenBuiltins/builtin-reduce-arithmetic.c)
- [clang/test/CIR/CodeGenBuiltins/builtin-undef-rvalue.cpp](clang/test/CIR/CodeGenBuiltins/builtin-undef-rvalue.cpp)
- [clang/test/CIR/CodeGenCUDA/device-stub.cu](clang/test/CIR/CodeGenCUDA/device-stub.cu)
- [clang/test/CIR/CodeGenCUDA/kernel-call.cu](clang/test/CIR/CodeGenCUDA/kernel-call.cu)
- [clang/test/CIR/CodeGenCUDA/kernel-declaration.cu](clang/test/CIR/CodeGenCUDA/kernel-declaration.cu)
- [clang/test/CIR/CodeGenCUDA/missing-gpubinary.cu](clang/test/CIR/CodeGenCUDA/missing-gpubinary.cu)
- [clang/test/CIR/CodeGenCUDA/surface.cu](clang/test/CIR/CodeGenCUDA/surface.cu)
- [clang/test/CIR/CodeGenCUDA/template-class-static-member.cu](clang/test/CIR/CodeGenCUDA/template-class-static-member.cu)
- [clang/test/CIR/CodeGenCoroutines/Inputs/coroutine.h](clang/test/CIR/CodeGenCoroutines/Inputs/coroutine.h)
- [clang/test/CIR/CodeGenCoroutines/coro-agg.cpp](clang/test/CIR/CodeGenCoroutines/coro-agg.cpp)
- [clang/test/CIR/CodeGenCoroutines/coro-await-suspend-bool.cpp](clang/test/CIR/CodeGenCoroutines/coro-await-suspend-bool.cpp)
- [clang/test/CIR/CodeGenCoroutines/coro-builtins.cpp](clang/test/CIR/CodeGenCoroutines/coro-builtins.cpp)
- [clang/test/CIR/CodeGenCoroutines/coro-exceptions.cpp](clang/test/CIR/CodeGenCoroutines/coro-exceptions.cpp)
- [clang/test/CIR/CodeGenCoroutines/coro-fallthrough.cpp](clang/test/CIR/CodeGenCoroutines/coro-fallthrough.cpp)
- [clang/test/CIR/CodeGenHIP/atomic-options.hip](clang/test/CIR/CodeGenHIP/atomic-options.hip)
- [clang/test/CIR/CodeGenHIP/kernel-handle-linkage.hip](clang/test/CIR/CodeGenHIP/kernel-handle-linkage.hip)
- [clang/test/CIR/CodeGenHIP/managed-var.hip](clang/test/CIR/CodeGenHIP/managed-var.hip)
- [clang/test/CIR/CodeGenSYCL/kernel-caller-entry-point.cpp](clang/test/CIR/CodeGenSYCL/kernel-caller-entry-point.cpp)
- [clang/test/CIR/Diagnostics/mlir-error-routing.cpp](clang/test/CIR/Diagnostics/mlir-error-routing.cpp)
- [clang/test/CIR/IR/await.cir](clang/test/CIR/IR/await.cir)
- [clang/test/CIR/IR/cleanup-scope.cir](clang/test/CIR/IR/cleanup-scope.cir)
- [clang/test/CIR/IR/co-return.cir](clang/test/CIR/IR/co-return.cir)
- [clang/test/CIR/IR/coro-align.cir](clang/test/CIR/IR/coro-align.cir)
- [clang/test/CIR/IR/coro-noop.cir](clang/test/CIR/IR/coro-noop.cir)
- [clang/test/CIR/IR/coro-suspend.cir](clang/test/CIR/IR/coro-suspend.cir)
- [clang/test/CIR/IR/coroutine.cir](clang/test/CIR/IR/coroutine.cir)
- [clang/test/CIR/IR/enum-attrs.cir](clang/test/CIR/IR/enum-attrs.cir)
- [clang/test/CIR/IR/invalid-cuda-device-binary.cir](clang/test/CIR/IR/invalid-cuda-device-binary.cir)
- [clang/test/CIR/IR/invalid-lang-attr.cir](clang/test/CIR/IR/invalid-lang-attr.cir)
- [clang/test/CIR/IR/invalid-loop-cleanup.cir](clang/test/CIR/IR/invalid-loop-cleanup.cir)
- [clang/test/CIR/IR/invalid-matrix.cir](clang/test/CIR/IR/invalid-matrix.cir)
- [clang/test/CIR/IR/matrix.cir](clang/test/CIR/IR/matrix.cir)
- [clang/test/CIR/Lowering/call-llvm-intrinsic.cir](clang/test/CIR/Lowering/call-llvm-intrinsic.cir)
- [clang/test/CIR/Lowering/coro-align.cir](clang/test/CIR/Lowering/coro-align.cir)
- [clang/test/CIR/Lowering/coro-noop.cir](clang/test/CIR/Lowering/coro-noop.cir)
- [clang/test/CIR/Lowering/matrix-add.cir](clang/test/CIR/Lowering/matrix-add.cir)
- [clang/test/CIR/Lowering/matrix-sub.cir](clang/test/CIR/Lowering/matrix-sub.cir)
- [clang/test/CIR/Transforms/flatten-coroutine.cir](clang/test/CIR/Transforms/flatten-coroutine.cir)
- [clang/test/CIR/Transforms/switch-fold.cir](clang/test/CIR/Transforms/switch-fold.cir)
- [flang/include/flang/Lower/OpenACC.h](flang/include/flang/Lower/OpenACC.h)
- [flang/include/flang/Optimizer/Dialect/CUF/CUFOps.h](flang/include/flang/Optimizer/Dialect/CUF/CUFOps.h)
- [flang/include/flang/Optimizer/Dialect/CUF/CUFOps.td](flang/include/flang/Optimizer/Dialect/CUF/CUFOps.td)
- [flang/lib/Lower/Bridge.cpp](flang/lib/Lower/Bridge.cpp)
- [flang/lib/Optimizer/Builder/CMakeLists.txt](flang/lib/Optimizer/Builder/CMakeLists.txt)
- [flang/lib/Optimizer/Dialect/CUF/CUFOps.cpp](flang/lib/Optimizer/Dialect/CUF/CUFOps.cpp)
- [flang/lib/Optimizer/HLFIR/Transforms/ConvertToFIR.cpp](flang/lib/Optimizer/HLFIR/Transforms/ConvertToFIR.cpp)
- [flang/lib/Optimizer/Transforms/CUDA/CUFOpConversion.cpp](flang/lib/Optimizer/Transforms/CUDA/CUFOpConversion.cpp)
- [flang/lib/Optimizer/Transforms/CUDA/CUFOpConversionLate.cpp](flang/lib/Optimizer/Transforms/CUDA/CUFOpConversionLate.cpp)
- [flang/test/Fir/CUDA/cuda-data-transfer-char-len.fir](flang/test/Fir/CUDA/cuda-data-transfer-char-len.fir)
- [flang/test/Fir/CUDA/cuda-data-transfer.fir](flang/test/Fir/CUDA/cuda-data-transfer.fir)
- [flang/test/Fir/CUDA/cuda-device-is-active.mlir](flang/test/Fir/CUDA/cuda-device-is-active.mlir)
- [flang/test/Fir/CUDA/cuda-global-addr.mlir](flang/test/Fir/CUDA/cuda-global-addr.mlir)
- [flang/test/Fir/cuf.mlir](flang/test/Fir/cuf.mlir)
- [flang/test/HLFIR/declare-codegen-loc.fir](flang/test/HLFIR/declare-codegen-loc.fir)
- [flang/test/Integration/debug-prologue-end.f90](flang/test/Integration/debug-prologue-end.f90)
- [flang/test/Lower/CUDA/cuda-return01.cuf](flang/test/Lower/CUDA/cuda-return01.cuf)
- [flang/test/Lower/CUDA/cuda-return02.cuf](flang/test/Lower/CUDA/cuda-return02.cuf)
- [flang/test/Lower/OpenACC/acc-loop-collapse-directive-between-loops.f90](flang/test/Lower/OpenACC/acc-loop-collapse-directive-between-loops.f90)
- [flang/test/Lower/if-loc.f90](flang/test/Lower/if-loc.f90)
- [flang/test/Lower/main_location.f90](flang/test/Lower/main_location.f90)
- [flang/test/Lower/specification-part-loc.f90](flang/test/Lower/specification-part-loc.f90)
- [llvm/docs/LangRef.md](llvm/docs/LangRef.md)
- [llvm/include/llvm/AsmParser/LLToken.h](llvm/include/llvm/AsmParser/LLToken.h)
- [llvm/include/llvm/Bitcode/LLVMBitCodes.h](llvm/include/llvm/Bitcode/LLVMBitCodes.h)
- [llvm/include/llvm/IR/Instructions.h](llvm/include/llvm/IR/Instructions.h)
- [llvm/include/llvm/IR/ModuleSummaryIndex.h](llvm/include/llvm/IR/ModuleSummaryIndex.h)
- [llvm/include/llvm/IR/Verifier.h](llvm/include/llvm/IR/Verifier.h)
- [llvm/include/llvm/Transforms/IPO/MemProfContextDisambiguation.h](llvm/include/llvm/Transforms/IPO/MemProfContextDisambiguation.h)
- [llvm/include/llvm/Transforms/Vectorize/LoopVectorize.h](llvm/include/llvm/Transforms/Vectorize/LoopVectorize.h)
- [llvm/lib/Analysis/InlineCost.cpp](llvm/lib/Analysis/InlineCost.cpp)
- [llvm/lib/Analysis/ModuleSummaryAnalysis.cpp](llvm/lib/Analysis/ModuleSummaryAnalysis.cpp)
- [llvm/lib/Analysis/TypeBasedAliasAnalysis.cpp](llvm/lib/Analysis/TypeBasedAliasAnalysis.cpp)
- [llvm/lib/AsmParser/LLLexer.cpp](llvm/lib/AsmParser/LLLexer.cpp)
- [llvm/lib/AsmParser/LLParser.cpp](llvm/lib/AsmParser/LLParser.cpp)
- [llvm/lib/Bitcode/Reader/BitcodeReader.cpp](llvm/lib/Bitcode/Reader/BitcodeReader.cpp)
- [llvm/lib/Bitcode/Writer/BitcodeWriter.cpp](llvm/lib/Bitcode/Writer/BitcodeWriter.cpp)
- [llvm/lib/IR/AsmWriter.cpp](llvm/lib/IR/AsmWriter.cpp)
- [llvm/lib/IR/Verifier.cpp](llvm/lib/IR/Verifier.cpp)
- [llvm/lib/Target/AMDGPU/AMDGPUAsmPrinter.cpp](llvm/lib/Target/AMDGPU/AMDGPUAsmPrinter.cpp)
- [llvm/lib/Target/AMDGPU/AMDGPUISelDAGToDAG.cpp](llvm/lib/Target/AMDGPU/AMDGPUISelDAGToDAG.cpp)
- [llvm/lib/Target/AMDGPU/AMDGPUISelDAGToDAG.h](llvm/lib/Target/AMDGPU/AMDGPUISelDAGToDAG.h)
- [llvm/lib/Target/AMDGPU/AMDGPUISelLowering.cpp](llvm/lib/Target/AMDGPU/AMDGPUISelLowering.cpp)
- [llvm/lib/Target/AMDGPU/AMDGPUInstructionSelector.cpp](llvm/lib/Target/AMDGPU/AMDGPUInstructionSelector.cpp)
- [llvm/lib/Target/AMDGPU/AMDGPUSchedModels.td](llvm/lib/Target/AMDGPU/AMDGPUSchedModels.td)
- [llvm/lib/Target/AMDGPU/AsmParser/AMDGPUAsmParser.cpp](llvm/lib/Target/AMDGPU/AsmParser/AMDGPUAsmParser.cpp)
- [llvm/lib/Target/AMDGPU/Disassembler/AMDGPUDisassembler.cpp](llvm/lib/Target/AMDGPU/Disassembler/AMDGPUDisassembler.cpp)
- [llvm/lib/Target/AMDGPU/GCNDPPCombine.cpp](llvm/lib/Target/AMDGPU/GCNDPPCombine.cpp)
- [llvm/lib/Target/AMDGPU/GCNHazardRecognizer.cpp](llvm/lib/Target/AMDGPU/GCNHazardRecognizer.cpp)
- [llvm/lib/Target/AMDGPU/GCNHazardRecognizer.h](llvm/lib/Target/AMDGPU/GCNHazardRecognizer.h)
- [llvm/lib/Target/AMDGPU/GCNSubtarget.h](llvm/lib/Target/AMDGPU/GCNSubtarget.h)
- [llvm/lib/Target/AMDGPU/MCTargetDesc/AMDGPUInstPrinter.cpp](llvm/lib/Target/AMDGPU/MCTargetDesc/AMDGPUInstPrinter.cpp)
- [llvm/lib/Target/AMDGPU/MCTargetDesc/AMDGPUMCCodeEmitter.cpp](llvm/lib/Target/AMDGPU/MCTargetDesc/AMDGPUMCCodeEmitter.cpp)
- [llvm/lib/Target/AMDGPU/MCTargetDesc/AMDGPUTargetStreamer.h](llvm/lib/Target/AMDGPU/MCTargetDesc/AMDGPUTargetStreamer.h)
- [llvm/lib/Target/AMDGPU/SIISelLowering.cpp](llvm/lib/Target/AMDGPU/SIISelLowering.cpp)
- [llvm/lib/Target/AMDGPU/SIISelLowering.h](llvm/lib/Target/AMDGPU/SIISelLowering.h)
- [llvm/lib/Target/AMDGPU/SIInstrInfo.cpp](llvm/lib/Target/AMDGPU/SIInstrInfo.cpp)
- [llvm/lib/Target/AMDGPU/SIInstrInfo.h](llvm/lib/Target/AMDGPU/SIInstrInfo.h)
- [llvm/lib/Target/AMDGPU/SISchedule.td](llvm/lib/Target/AMDGPU/SISchedule.td)
- [llvm/lib/Target/AMDGPU/SMInstructions.td](llvm/lib/Target/AMDGPU/SMInstructions.td)
- [llvm/lib/Target/AMDGPU/Utils/AMDGPUBaseInfo.cpp](llvm/lib/Target/AMDGPU/Utils/AMDGPUBaseInfo.cpp)
- [llvm/lib/Target/AMDGPU/Utils/AMDGPUBaseInfo.h](llvm/lib/Target/AMDGPU/Utils/AMDGPUBaseInfo.h)
- [llvm/lib/Transforms/IPO/FunctionImport.cpp](llvm/lib/Transforms/IPO/FunctionImport.cpp)
- [llvm/lib/Transforms/IPO/MemProfContextDisambiguation.cpp](llvm/lib/Transforms/IPO/MemProfContextDisambiguation.cpp)
- [llvm/lib/Transforms/IPO/SCCP.cpp](llvm/lib/Transforms/IPO/SCCP.cpp)
- [llvm/lib/Transforms/Vectorize/LoopVectorizationPlanner.h](llvm/lib/Transforms/Vectorize/LoopVectorizationPlanner.h)
- [llvm/lib/Transforms/Vectorize/LoopVectorize.cpp](llvm/lib/Transforms/Vectorize/LoopVectorize.cpp)
- [llvm/lib/Transforms/Vectorize/VPlan.cpp](llvm/lib/Transforms/Vectorize/VPlan.cpp)
- [llvm/lib/Transforms/Vectorize/VPlan.h](llvm/lib/Transforms/Vectorize/VPlan.h)
- [llvm/lib/Transforms/Vectorize/VPlanConstruction.cpp](llvm/lib/Transforms/Vectorize/VPlanConstruction.cpp)
- [llvm/lib/Transforms/Vectorize/VPlanEVLTailFolding.cpp](llvm/lib/Transforms/Vectorize/VPlanEVLTailFolding.cpp)
- [llvm/lib/Transforms/Vectorize/VPlanHelpers.h](llvm/lib/Transforms/Vectorize/VPlanHelpers.h)
- [llvm/lib/Transforms/Vectorize/VPlanLowering.cpp](llvm/lib/Transforms/Vectorize/VPlanLowering.cpp)
- [llvm/lib/Transforms/Vectorize/VPlanRecipes.cpp](llvm/lib/Transforms/Vectorize/VPlanRecipes.cpp)
- [llvm/lib/Transforms/Vectorize/VPlanTransforms.cpp](llvm/lib/Transforms/Vectorize/VPlanTransforms.cpp)
- [llvm/lib/Transforms/Vectorize/VPlanTransforms.h](llvm/lib/Transforms/Vectorize/VPlanTransforms.h)
- [llvm/lib/Transforms/Vectorize/VPlanUnroll.cpp](llvm/lib/Transforms/Vectorize/VPlanUnroll.cpp)
- [llvm/lib/Transforms/Vectorize/VPlanUtils.cpp](llvm/lib/Transforms/Vectorize/VPlanUtils.cpp)
- [llvm/lib/Transforms/Vectorize/VPlanUtils.h](llvm/lib/Transforms/Vectorize/VPlanUtils.h)
- [llvm/lib/Transforms/Vectorize/VPlanValue.h](llvm/lib/Transforms/Vectorize/VPlanValue.h)
- [llvm/test/Analysis/TypeBasedAliasAnalysis/merge-immutable.ll](llvm/test/Analysis/TypeBasedAliasAnalysis/merge-immutable.ll)
- [llvm/test/Assembler/flags.ll](llvm/test/Assembler/flags.ll)
- [llvm/test/Assembler/thinlto-summary.ll](llvm/test/Assembler/thinlto-summary.ll)
- [llvm/test/Bitcode/compatibility.ll](llvm/test/Bitcode/compatibility.ll)
- [llvm/test/Bitcode/flags.ll](llvm/test/Bitcode/flags.ll)
- [llvm/test/Bitcode/thinlto-func-summary-vtableref-pgo.ll](llvm/test/Bitcode/thinlto-func-summary-vtableref-pgo.ll)
- [llvm/test/Bitcode/thinlto-function-summary-callgraph-indirect.ll](llvm/test/Bitcode/thinlto-function-summary-callgraph-indirect.ll)
- [llvm/test/CodeGen/AMDGPU/dpp_combine.mir](llvm/test/CodeGen/AMDGPU/dpp_combine.mir)
- [llvm/test/CodeGen/AMDGPU/dpp_combine_gfx11.mir](llvm/test/CodeGen/AMDGPU/dpp_combine_gfx11.mir)
- [llvm/test/CodeGen/AMDGPU/dpp_combine_rev_opcode.ll](llvm/test/CodeGen/AMDGPU/dpp_combine_rev_opcode.ll)
- [llvm/test/CodeGen/AMDGPU/dpp_combine_rev_opcode.mir](llvm/test/CodeGen/AMDGPU/dpp_combine_rev_opcode.mir)
- [llvm/test/CodeGen/AMDGPU/fcanonicalize.bf16.ll](llvm/test/CodeGen/AMDGPU/fcanonicalize.bf16.ll)
- [llvm/test/CodeGen/AMDGPU/gfx950-pk-f32-invalid-op-sel.ll](llvm/test/CodeGen/AMDGPU/gfx950-pk-f32-invalid-op-sel.ll)
- [llvm/test/CodeGen/AMDGPU/itofp-odd-width-load.ll](llvm/test/CodeGen/AMDGPU/itofp-odd-width-load.ll)
- [llvm/test/CodeGen/AMDGPU/llvm.amdgcn.rcp.f16.ll](llvm/test/CodeGen/AMDGPU/llvm.amdgcn.rcp.f16.ll)
- [llvm/test/CodeGen/AMDGPU/load-constant-i1.ll](llvm/test/CodeGen/AMDGPU/load-constant-i1.ll)
- [llvm/test/CodeGen/AMDGPU/load-constant-i16.ll](llvm/test/CodeGen/AMDGPU/load-constant-i16.ll)
- [llvm/test/CodeGen/AMDGPU/load-constant-i8.ll](llvm/test/CodeGen/AMDGPU/load-constant-i8.ll)
- [llvm/test/CodeGen/AMDGPU/mai-hazards-gfx90a.mir](llvm/test/CodeGen/AMDGPU/mai-hazards-gfx90a.mir)
- [llvm/test/CodeGen/AMDGPU/mai-hazards-gfx942.mir](llvm/test/CodeGen/AMDGPU/mai-hazards-gfx942.mir)
- [llvm/test/CodeGen/AMDGPU/min.ll](llvm/test/CodeGen/AMDGPU/min.ll)
- [llvm/test/CodeGen/AMDGPU/wmma-coexecution-valu-hazards.mir](llvm/test/CodeGen/AMDGPU/wmma-coexecution-valu-hazards.mir)
- [llvm/test/CodeGen/AMDGPU/wmma-hazards-gfx1250-w32.mir](llvm/test/CodeGen/AMDGPU/wmma-hazards-gfx1250-w32.mir)
- [llvm/test/MC/AMDGPU/gfx1250_asm_vopd_errs.s](llvm/test/MC/AMDGPU/gfx1250_asm_vopd_errs.s)
- [llvm/test/MC/AMDGPU/gfx950_err.s](llvm/test/MC/AMDGPU/gfx950_err.s)
- [llvm/test/MC/AMDGPU/misaligned-vgpr-tuples-err.s](llvm/test/MC/AMDGPU/misaligned-vgpr-tuples-err.s)
- [llvm/test/MC/AMDGPU/out-of-range-registers.s](llvm/test/MC/AMDGPU/out-of-range-registers.s)
- [llvm/test/ThinLTO/X86/distributed_indexes.ll](llvm/test/ThinLTO/X86/distributed_indexes.ll)
- [llvm/test/ThinLTO/X86/import-declaration-indirect-export.ll](llvm/test/ThinLTO/X86/import-declaration-indirect-export.ll)
- [llvm/test/ThinLTO/X86/import_callee_declaration.ll](llvm/test/ThinLTO/X86/import_callee_declaration.ll)
- [llvm/test/ThinLTO/X86/local_name_conflict_var.ll](llvm/test/ThinLTO/X86/local_name_conflict_var.ll)
- [llvm/test/ThinLTO/X86/memprof-icp-import-imported-caller.ll](llvm/test/ThinLTO/X86/memprof-icp-import-imported-caller.ll)
- [llvm/test/ThinLTO/X86/memprof-icp-import.ll](llvm/test/ThinLTO/X86/memprof-icp-import.ll)
- [llvm/test/ThinLTO/X86/memprof-icp-local.ll](llvm/test/ThinLTO/X86/memprof-icp-local.ll)
- [llvm/test/ThinLTO/X86/memprof-tailcall-indirect-local.ll](llvm/test/ThinLTO/X86/memprof-tailcall-indirect-local.ll)
- [llvm/test/ThinLTO/X86/memprof-tailcall-indirect.ll](llvm/test/ThinLTO/X86/memprof-tailcall-indirect.ll)
- [llvm/test/Transforms/AtomicExpand/AMDGPU/expand-atomic-i16.ll](llvm/test/Transforms/AtomicExpand/AMDGPU/expand-atomic-i16.ll)
- [llvm/test/Transforms/InstCombine/struct-assign-tbaa.ll](llvm/test/Transforms/InstCombine/struct-assign-tbaa.ll)
- [llvm/test/Transforms/LoopVectorize/AArch64/alias-mask-uniforms.ll](llvm/test/Transforms/LoopVectorize/AArch64/alias-mask-uniforms.ll)
- [llvm/test/Transforms/LoopVectorize/AArch64/select-index.ll](llvm/test/Transforms/LoopVectorize/AArch64/select-index.ll)
- [llvm/test/Transforms/LoopVectorize/VPlan/PowerPC/vplan-force-tail-with-evl.ll](llvm/test/Transforms/LoopVectorize/VPlan/PowerPC/vplan-force-tail-with-evl.ll)
- [llvm/test/Transforms/LoopVectorize/VPlan/X86/vplan-vp-intrinsics.ll](llvm/test/Transforms/LoopVectorize/VPlan/X86/vplan-vp-intrinsics.ll)
- [llvm/test/Transforms/LoopVectorize/VPlan/conditional-scalar-assignment-vplan.ll](llvm/test/Transforms/LoopVectorize/VPlan/conditional-scalar-assignment-vplan.ll)
- [llvm/test/Transforms/LoopVectorize/VPlan/epilogue-vectorization-printing.ll](llvm/test/Transforms/LoopVectorize/VPlan/epilogue-vectorization-printing.ll)
- [llvm/test/Transforms/LoopVectorize/VPlan/first-order-recurrence-sink-replicate-region.ll](llvm/test/Transforms/LoopVectorize/VPlan/first-order-recurrence-sink-replicate-region.ll)
- [llvm/test/Transforms/LoopVectorize/VPlan/vplan-print-before-after-all.ll](llvm/test/Transforms/LoopVectorize/VPlan/vplan-print-before-after-all.ll)
- [llvm/test/Transforms/LoopVectorize/VPlan/vplan-printing-alias-mask.ll](llvm/test/Transforms/LoopVectorize/VPlan/vplan-printing-alias-mask.ll)
- [llvm/test/Transforms/LoopVectorize/VPlan/vplan-sink-scalars-and-merge.ll](llvm/test/Transforms/LoopVectorize/VPlan/vplan-sink-scalars-and-merge.ll)
- [llvm/test/Transforms/LoopVectorize/alias-mask-interleave-groups.ll](llvm/test/Transforms/LoopVectorize/alias-mask-interleave-groups.ll)
- [llvm/test/Transforms/LoopVectorize/alias-mask.ll](llvm/test/Transforms/LoopVectorize/alias-mask.ll)
- [llvm/test/Transforms/LoopVectorize/epilog-iv-select-cmp.ll](llvm/test/Transforms/LoopVectorize/epilog-iv-select-cmp.ll)
- [llvm/test/Transforms/LoopVectorize/epilog-vectorization-function-entry-count.ll](llvm/test/Transforms/LoopVectorize/epilog-vectorization-function-entry-count.ll)
- [llvm/test/Transforms/LoopVectorize/epilog-vectorization-reductions.ll](llvm/test/Transforms/LoopVectorize/epilog-vectorization-reductions.ll)
- [llvm/test/Transforms/LoopVectorize/select-min-max-last-index-epilogue.ll](llvm/test/Transforms/LoopVectorize/select-min-max-last-index-epilogue.ll)
- [llvm/test/Transforms/MemProfContextDisambiguation/matching-calls.ll](llvm/test/Transforms/MemProfContextDisambiguation/matching-calls.ll)
- [llvm/test/Transforms/MemProfContextDisambiguation/mergenodes-matching-calls.ll](llvm/test/Transforms/MemProfContextDisambiguation/mergenodes-matching-calls.ll)
- [llvm/test/Transforms/SCCP/assume-equality-pointers.ll](llvm/test/Transforms/SCCP/assume-equality-pointers.ll)
- [llvm/test/Verifier/tbaa-cyclic-access-type.ll](llvm/test/Verifier/tbaa-cyclic-access-type.ll)
- [llvm/test/Verifier/tbaa-struct.ll](llvm/test/Verifier/tbaa-struct.ll)
- [llvm/test/Verifier/va_arg-aggregate.ll](llvm/test/Verifier/va_arg-aggregate.ll)
- [llvm/test/tools/llvm-mca/AMDGPU/gfx1250-strict-wmma-cycles.s](llvm/test/tools/llvm-mca/AMDGPU/gfx1250-strict-wmma-cycles.s)
- [llvm/test/tools/llvm-mca/AMDGPU/gfx1250-wmma-cycles.s](llvm/test/tools/llvm-mca/AMDGPU/gfx1250-wmma-cycles.s)
- [llvm/unittests/Bitcode/BitReaderTest.cpp](llvm/unittests/Bitcode/BitReaderTest.cpp)
- [mlir/include/mlir/Target/LLVMIR/ModuleImport.h](mlir/include/mlir/Target/LLVMIR/ModuleImport.h)
- [mlir/test/Target/LLVMIR/Import/function-metadata.ll](mlir/test/Target/LLVMIR/Import/function-metadata.ll)
- [mlir/test/Target/LLVMIR/Import/global-variables.ll](mlir/test/Target/LLVMIR/Import/global-variables.ll)
- [mlir/test/Target/LLVMIR/Import/import-failure.ll](mlir/test/Target/LLVMIR/Import/import-failure.ll)

</details>



This glossary defines codebase-specific terms, abbreviations, and domain concepts used across the LLVM project. It provides technical details on implementation and data flow, along with pointers to relevant code entities for onboarding engineers.

## Core Infrastructure Terms

### SelectionDAG (Directed Acyclic Graph)
The SelectionDAG is an intermediate representation used during the instruction selection phase of the LLVM backend. It represents code as a graph where nodes (`SDNode`) are operations and edges represent data flow or control dependencies (chains) [llvm/lib/CodeGen/SelectionDAG/SelectionDAG.cpp:13-118]().

*   **Implementation**: The `SelectionDAG` class manages the lifecycle of `SDNode` objects and provides utilities for DAG combining and legalization.
*   **Legalization**: The process of converting types or operations not supported by the target into supported ones (e.g., breaking a 64-bit integer addition into two 32-bit additions on a 32-bit target). Target-specific lowering is configured in the constructor of `TargetLowering` subclasses [llvm/lib/Target/AMDGPU/SIISelLowering.cpp:98-100]().
*   **SDValue**: A wrapper around an `SDNode` and a result index, representing a specific output of an operation [llvm/lib/CodeGen/SelectionDAG/SelectionDAG.cpp:117-118]().
*   **DAGCombiner**: A pass that combines DAG nodes to form fewer, simpler nodes, primarily intended to handle simplifications exposed by codegen lowering phases [llvm/lib/CodeGen/SelectionDAG/DAGCombiner.cpp:9-16]().

Sources: [llvm/lib/CodeGen/SelectionDAG/SelectionDAG.cpp:13-118](), [llvm/lib/Target/AMDGPU/SIISelLowering.cpp:98-100](), [llvm/lib/CodeGen/SelectionDAG/DAGCombiner.cpp:9-16]()

---

### VPlan
VPlan is the infrastructure used by the Loop Vectorizer to model and optimize vectorized loops. It allows the vectorizer to represent multiple vectorization candidates and perform transformations on them before generating LLVM IR [llvm/lib/Transforms/Vectorize/VPlan.h:9-20]().

*   **Recipe**: A high-level descriptor of how to generate vector code for a set of original scalar instructions. Examples include `VPWidenRecipe`, `VPWidenLoadRecipe`, and `VPWidenIntrinsicRecipe` [llvm/lib/Transforms/Vectorize/VPlanTransforms.cpp:112-123](). `VPRecipeBase` is the base class for all recipes [llvm/lib/Transforms/Vectorize/VPlanRecipes.cpp:63-66]().
*   **VPBlockBase**: The building block of the Hierarchical Control-Flow Graph (H-CFG). A `VPBlockBase` can be either a `VPBasicBlock` or a `VPRegionBlock` [llvm/lib/Transforms/Vectorize/VPlan.h:91-93]().
*   **Transformation**: Utility functions in `VPlanTransforms` convert high-level `VPInstruction` objects into concrete recipes based on cost modeling and legality [llvm/lib/Transforms/Vectorize/VPlanTransforms.cpp:70-73]().

Sources: [llvm/lib/Transforms/Vectorize/VPlan.h:9-93](), [llvm/lib/Transforms/Vectorize/VPlanTransforms.cpp:70-123](), [llvm/lib/Transforms/Vectorize/VPlanRecipes.cpp:63-66]()

---

### KnownBits & FoldingSet
*   **KnownBits**: An analysis framework used to track which bits of a value are known to be zero or one. This is critical for optimizations like `InstCombine` and target-specific DAG combining [llvm/lib/Transforms/Vectorize/LoopVectorize.cpp:87-87]().
*   **FoldingSet**: A uniquing hash set used across LLVM to remove duplication of nodes in a graph (such as `SelectionDAG` nodes or `SCEV` expressions) via open-addressing and content profiling.

Sources: [llvm/lib/Transforms/Vectorize/LoopVectorize.cpp:87-87]()

---

## Clang Intermediate Representation (CIR)

CIR is an MLIR-based dialect system that sits between the Clang AST and LLVM IR, providing a higher-level representation for C/C++ specific optimizations and analysis [clang/lib/CIR/Dialect/IR/CIRDialect.cpp:9-10]().

*   **CIRGenModule**: The internal per-translation-unit state used for CIR generation from the Clang AST [clang/lib/CIR/CodeGen/CIRGenModule.cpp:9-10](). It caches common types like `voidTy`, `sInt32Ty`, and `floatTy` [clang/lib/CIR/CodeGen/CIRGenModule.cpp:96-114]().
*   **CIRGenFunction**: Handles the generation of CIR for individual functions, including expression emission via builders [clang/lib/CIR/CodeGen/CIRGenFunction.h:100-100]().
*   **Lowering**: CIR operations (defined in `CIROps.td`) can be automatically lowered to LLVM IR dialects using `LLVMLoweringInfo` [clang/include/clang/CIR/Dialect/IR/CIROps.td:87-90](). The `LowerToLLVM.cpp` file implements the lowering of CIR operations to LLVM IR [clang/lib/CIR/Lowering/DirectToLLVM/LowerToLLVM.cpp:9-10]().

### CIR Type System
The CIR dialect defines its own type system, which closely mirrors C/C++ types.

*   **`cir.int`**: Represents integer types, including `_BitInt` types. It can specify width and signedness [clang/lib/CIR/CodeGen/CIRGenModule.cpp:98-109]().
*   **`cir.ptr`**: Represents pointer types, optionally with an address space [clang/lib/CIR/CodeGen/CIRGenModule.cpp:97-97]().
*   **`cir.void`**: Represents the void type [clang/lib/CIR/CodeGen/CIRGenModule.cpp:96-96]().
*   **`cir.float` / `cir.double` / `cir.fp16` / `cir.bf16` / `cir.fp80` / `cir.fp128`**: Represent various floating-point types [clang/lib/CIR/CodeGen/CIRGenModule.cpp:110-114]().
*   **`cir.record`**: Represents C/C++ struct/class types [clang/lib/CIR/Dialect/IR/CIRDialect.cpp:48-55]().

### CIR Builtins
CIR provides operations for C/C++ built-in functions, such as bit manipulation intrinsics.

*   **`cir.bit.clz` / `cir.bit.ctz`**: Count leading/trailing zeros. These can have an optional `poisonZero` argument to specify behavior when the input is zero [clang/lib/CIR/CodeGen/CIRGenBuiltin.cpp:92-99]().
*   **`cir.bit.popcount`**: Count set bits.
*   **`cir.bit.ceil`**: Computes the smallest power of two greater than or equal to the input [clang/lib/CIR/CodeGen/CIRGenBuiltin.cpp:161-177]().
*   **`cir.bit.firstbit`**: Finds the position of the first set bit [clang/lib/CIR/CodeGen/CIRGenBuiltin.cpp:134-159]().

Title: CIR Generation Data Flow
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        AST["Clang AST Nodes"] --> CG["CIR Generation"]
        CG --> Dialect["CIR Dialect Operations"]
        Dialect --> LLVM["LLVM IR Generation"]
    end

    subgraph CodeEntitySpace
        AST_E["clang::Stmt / clang::Expr"] --> CG_E["clang::CIRGen::CIRGenFunction::emitStmt"]
        CG_E --> Dialect_E["mlir::cir::AllocaOp / mlir::cir::LoadOp"]
        Dialect_E --> LLVM_E["clang::CIR::CIRFooOpLowering"]
    end

    AST -.-> AST_E
    CG -.-> CG_E
    Dialect -.-> Dialect_E
    LLVM -.-> LLVM_E
```
Sources: [clang/lib/CIR/CodeGen/CIRGenModule.cpp:9-10](), [clang/lib/CIR/CodeGen/CIRGenModule.cpp:96-114](), [clang/lib/CIR/CodeGen/CIRGenFunction.h:100-100](), [clang/include/clang/CIR/Dialect/IR/CIROps.td:87-90](), [clang/lib/CIR/Lowering/DirectToLLVM/LowerToLLVM.cpp:9-10](), [clang/lib/CIR/Dialect/IR/CIRDialect.cpp:9-10](), [clang/lib/CIR/Dialect/IR/CIRDialect.cpp:48-55](), [clang/lib/CIR/CodeGen/CIRGenBuiltin.cpp:92-99](), [clang/lib/CIR/CodeGen/CIRGenBuiltin.cpp:161-177](), [clang/lib/CIR/CodeGen/CIRGenBuiltin.cpp:134-159]()

---

## Vectorization Concepts

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **VF (Vectorization Factor)** | The number of scalar iterations combined into a single vector iteration. | [llvm/lib/Transforms/Vectorize/LoopVectorize.cpp:17-17]() |
| **Epilogue Vectorization** | The process of vectorizing the remaining iterations of a loop that are fewer than the main VF. | [llvm/lib/Transforms/Vectorize/LoopVectorize.cpp:173-173]() |
| **Widen Recipe** | A VPlan recipe that generates a vector instruction from a scalar instruction. For example, `VPWidenLoadRecipe` [llvm/lib/Transforms/Vectorize/VPlanTransforms.cpp:103-107]() or `VPWidenStoreRecipe` [llvm/lib/Transforms/Vectorize/VPlanTransforms.cpp:108-113](). | [llvm/lib/Transforms/Vectorize/VPlanTransforms.cpp:103-113]() |
| **VPInstruction** | A concrete Recipe and VPUser modeling a single planned instruction within VPlan [llvm/lib/Transforms/Vectorize/VPlan.h:17-18](). | [llvm/lib/Transforms/Vectorize/VPlan.h:17-18]() |
| **`VPExpandSCEVRecipe`** | A VPlan recipe used to expand a Scalar Evolution (SCEV) expression into a sequence of VPlan operations. This is particularly useful for handling complex induction variables or memory access patterns [llvm/lib/Transforms/Vectorize/VPlanUtils.cpp:60-66](). | [llvm/lib/Transforms/Vectorize/VPlanUtils.cpp:60-66]() |
| **`poisonGuaranteesUB`** | A utility function that checks if a `VPValue` being poison is guaranteed to trigger Undefined Behavior (UB) because it propagates to the address of a memory recipe (e.g., load/store) [llvm/lib/Transforms/Vectorize/VPlanUtils.cpp:70-115](). | [llvm/lib/Transforms/Vectorize/VPlanUtils.cpp:70-115]() |

Title: VPlan Transformation Pipeline
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        A["Analyze Scalar Loop"] --> B["Create Initial VPlan"]
        B --> C["Transform to Recipes"]
        C --> D["Optimize VPlan"]
    end

    subgraph CodeEntitySpace
        A1["LoopVectorizationPlanner::plan"] --> B1["VPlan::getVectorLoopRegion"]
        B1 --> C1["VPlanTransforms::tryToConvertVPInstructionsToVPRecipes"]
        C1 --> D1["VPlanTransforms::optimizeInductions"]
    end

    A -.-> A1
    B -.-> B1
    C -.-> C1
    D -.-> D1
```
Sources: [llvm/lib/Transforms/Vectorize/VPlanTransforms.cpp:70-73](), [llvm/lib/Transforms/Vectorize/LoopVectorize.cpp:17-17](), [llvm/lib/Transforms/Vectorize/LoopVectorize.cpp:173-173](), [llvm/lib/Transforms/Vectorize/VPlanTransforms.cpp:103-113](), [llvm/lib/Transforms/Vectorize/VPlan.h:17-18](), [llvm/lib/Transforms/Vectorize/VPlanUtils.cpp:60-66](), [llvm/lib/Transforms/Vectorize/VPlanUtils.cpp:70-115]()

---

## Fortran IR (FIR)

FIR is an MLIR dialect for Fortran, providing a high-level representation that captures Fortran-specific semantics before lowering to more generic MLIR dialects or LLVM IR.

*   **`PFTBuilder`**: A component responsible for building the Program Fortran Tree (PFT), which is then used to generate FIR [flang/lib/Lower/PFTBuilder.cpp]().
*   **`ConvertExprToHLFIR`**: This function is part of the lowering process from the Fortran AST to High-Level FIR (HLFIR), converting Fortran expressions into HLFIR operations [flang/lib/Lower/ConvertExprToHLFIR.cpp]().
*   **`Allocatable`**: Refers to the handling of Fortran allocatable arrays and variables, including their allocation, deallocation, and associated metadata [flang/lib/Lower/Allocatable.h]().
*   **`Bridge.cpp`**: This file acts as the main bridge for lowering Fortran constructs from the AST to MLIR, orchestrating the use of `PFTBuilder`, `ConvertExprToHLFIR`, and handling allocatables, among other things [flang/lib/Lower/Bridge.cpp:13-35]().

Sources: [flang/lib/Lower/PFTBuilder.cpp](), [flang/lib/Lower/ConvertExprToHLFIR.cpp](), [flang/lib/Lower/Allocatable.h](), [flang/lib/Lower/Bridge.cpp:13-35]()

---

## Target-Specific Jargon and Subsystems

### AMDGPU RegBankLegalize
The GlobalISel framework for AMDGPU uses a specific legalizer to handle register bank assignments (`SGPR` vs `VGPR`) and ensure instructions are valid for the chosen bank.

*   **Uniformity**: Decisions are based on whether a value is uniform (same for all threads in a wavefront) or divergent.
*   **Rules**: Implementation defines mapping rules for opcodes based on `LLT` (Low Level Type) and uniformity.

Sources: [llvm/lib/Target/AMDGPU/SIISelLowering.cpp:98-100]()

---

### RISC-V P-Extension (Packed SIMD)
The RISC-V P-extension provides DSP-like instructions that operate on GPRs (General Purpose Registers) as small vectors (e.g., two 16-bit values in a 32-bit register).

*   **Lowering**: Handled in `RISCVTargetLowering` by defining custom logic for `MVT::v2i16` or `MVT::v4i8` when the P-extension is present.
*   **Instruction Templates**: Defined in TableGen using classes like `RVPLoadImm_i` and `RVPWideningBase` to generate instructions like `pli.b` or widening binary ops.

Sources: [llvm/lib/IR/Verifier.cpp:103-104]()

---

### XeGPU Dialect
The XeGPU dialect in MLIR is designed for Intel GPU architectures, focusing on workgroup distribution and layout propagation.

*   **XeGPUWgToSgDistribute**: A pass that distributes workgroup-level operations to subgroup-level operations.
*   **Layout Propagation**: The `XeGPUPropagateLayout` pass handles the movement of data layout information across operations to ensure hardware-aligned access.

Sources: [clang/lib/CIR/Lowering/DirectToLLVM/LowerToLLVM.cpp:21-28]()