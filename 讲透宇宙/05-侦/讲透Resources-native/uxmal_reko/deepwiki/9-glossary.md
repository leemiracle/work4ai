<!-- source: DeepWiki mcp.deepwiki.com · repo uxmal/reko · page 9 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Arch/Loongson/LoongArchRewriter.Alu.cs](src/Arch/Loongson/LoongArchRewriter.Alu.cs)
- [src/Arch/Loongson/LoongArchRewriter.Fpu.cs](src/Arch/Loongson/LoongArchRewriter.Fpu.cs)
- [src/Arch/Mips/MipsProcessorState.cs](src/Arch/Mips/MipsProcessorState.cs)
- [src/Arch/Mos6502/Mos6502ProcessorState.cs](src/Arch/Mos6502/Mos6502ProcessorState.cs)
- [src/Arch/PowerPC/PowerPcState.cs](src/Arch/PowerPC/PowerPcState.cs)
- [src/Arch/Sparc/SparcProcessorState.cs](src/Arch/Sparc/SparcProcessorState.cs)
- [src/Arch/X86/ProcessorMode.cs](src/Arch/X86/ProcessorMode.cs)
- [src/Arch/X86/Registers.cs](src/Arch/X86/Registers.cs)
- [src/Arch/X86/X86ProcessorArchitecture.cs](src/Arch/X86/X86ProcessorArchitecture.cs)
- [src/Arch/X86/X86State.cs](src/Arch/X86/X86State.cs)
- [src/Core/Collections/EnumerableEx.cs](src/Core/Collections/EnumerableEx.cs)
- [src/Core/EvaluationContext.cs](src/Core/EvaluationContext.cs)
- [src/Core/Expressions/ExpressionReplacer.cs](src/Core/Expressions/ExpressionReplacer.cs)
- [src/Core/IProcessorArchitecture.cs](src/Core/IProcessorArchitecture.cs)
- [src/Core/Output/MockGenerator.cs](src/Core/Output/MockGenerator.cs)
- [src/Core/Output/TypeFormatter.cs](src/Core/Output/TypeFormatter.cs)
- [src/Core/Output/TypeReferenceFormatter.cs](src/Core/Output/TypeReferenceFormatter.cs)
- [src/Core/Platform.cs](src/Core/Platform.cs)
- [src/Core/ProcessorState.cs](src/Core/ProcessorState.cs)
- [src/Core/Rtl/RtlAssignment.cs](src/Core/Rtl/RtlAssignment.cs)
- [src/Core/Rtl/RtlBranch.cs](src/Core/Rtl/RtlBranch.cs)
- [src/Core/Rtl/RtlCall.cs](src/Core/Rtl/RtlCall.cs)
- [src/Core/Rtl/RtlEmitter.cs](src/Core/Rtl/RtlEmitter.cs)
- [src/Core/Rtl/RtlGoto.cs](src/Core/Rtl/RtlGoto.cs)
- [src/Core/Rtl/RtlIf.cs](src/Core/Rtl/RtlIf.cs)
- [src/Core/Rtl/RtlInstruction.cs](src/Core/Rtl/RtlInstruction.cs)
- [src/Core/Rtl/RtlInstructionMatcher.cs](src/Core/Rtl/RtlInstructionMatcher.cs)
- [src/Core/Rtl/RtlInstructionVisitor.cs](src/Core/Rtl/RtlInstructionVisitor.cs)
- [src/Core/Rtl/RtlInvalid.cs](src/Core/Rtl/RtlInvalid.cs)
- [src/Core/Rtl/RtlLocation.cs](src/Core/Rtl/RtlLocation.cs)
- [src/Core/Rtl/RtlMicroGoto.cs](src/Core/Rtl/RtlMicroGoto.cs)
- [src/Core/Rtl/RtlNop.cs](src/Core/Rtl/RtlNop.cs)
- [src/Core/Rtl/RtlReturn.cs](src/Core/Rtl/RtlReturn.cs)
- [src/Core/Rtl/RtlSideEffect.cs](src/Core/Rtl/RtlSideEffect.cs)
- [src/Core/Rtl/RtlSwitch.cs](src/Core/Rtl/RtlSwitch.cs)
- [src/Core/Serialization/DataTypeSerializer.cs](src/Core/Serialization/DataTypeSerializer.cs)
- [src/Core/Storage.cs](src/Core/Storage.cs)
- [src/Core/Types/ArrayType.cs](src/Core/Types/ArrayType.cs)
- [src/Core/Types/ClassType.cs](src/Core/Types/ClassType.cs)
- [src/Core/Types/CompositeType.cs](src/Core/Types/CompositeType.cs)
- [src/Core/Types/DataType.cs](src/Core/Types/DataType.cs)
- [src/Core/Types/DataTypeComparer.cs](src/Core/Types/DataTypeComparer.cs)
- [src/Core/Types/DataTypeTransformer.cs](src/Core/Types/DataTypeTransformer.cs)
- [src/Core/Types/Domain.cs](src/Core/Types/Domain.cs)
- [src/Core/Types/MemberPointer.cs](src/Core/Types/MemberPointer.cs)
- [src/Core/Types/PrimitiveType.cs](src/Core/Types/PrimitiveType.cs)
- [src/Core/Types/ReferenceTo.cs](src/Core/Types/ReferenceTo.cs)
- [src/Core/Types/StructureField.cs](src/Core/Types/StructureField.cs)
- [src/Core/Types/StructureType.cs](src/Core/Types/StructureType.cs)
- [src/Core/Types/TypeFactory.cs](src/Core/Types/TypeFactory.cs)
- [src/Core/Types/TypeGraphWriter.cs](src/Core/Types/TypeGraphWriter.cs)
- [src/Core/Types/TypeStore.cs](src/Core/Types/TypeStore.cs)
- [src/Core/Types/TypeVariable.cs](src/Core/Types/TypeVariable.cs)
- [src/Core/Types/Unifier.cs](src/Core/Types/Unifier.cs)
- [src/Core/Types/UnionType.cs](src/Core/Types/UnionType.cs)
- [src/Core/Types/UnknownType.cs](src/Core/Types/UnknownType.cs)
- [src/Decompiler/Analysis/CallApplicationBuilder.cs](src/Decompiler/Analysis/CallApplicationBuilder.cs)
- [src/Decompiler/Analysis/CallRewriter.cs](src/Decompiler/Analysis/CallRewriter.cs)
- [src/Decompiler/Analysis/ConditionCodeEliminator.cs](src/Decompiler/Analysis/ConditionCodeEliminator.cs)
- [src/Decompiler/Analysis/DataFlow.cs](src/Decompiler/Analysis/DataFlow.cs)
- [src/Decompiler/Analysis/DataFlowAnalysis.cs](src/Decompiler/Analysis/DataFlowAnalysis.cs)
- [src/Decompiler/Analysis/EscapedFrameIntervalsFinder.cs](src/Decompiler/Analysis/EscapedFrameIntervalsFinder.cs)
- [src/Decompiler/Analysis/LongAddRewriter.cs](src/Decompiler/Analysis/LongAddRewriter.cs)
- [src/Decompiler/Analysis/ProcedureFlow.cs](src/Decompiler/Analysis/ProcedureFlow.cs)
- [src/Decompiler/Analysis/ProjectionPropagator.cs](src/Decompiler/Analysis/ProjectionPropagator.cs)
- [src/Decompiler/Analysis/SparseValuePropagation.cs](src/Decompiler/Analysis/SparseValuePropagation.cs)
- [src/Decompiler/Analysis/SsaEvaluationContext.cs](src/Decompiler/Analysis/SsaEvaluationContext.cs)
- [src/Decompiler/Analysis/SsaTransform.IdentifierTransformer.cs](src/Decompiler/Analysis/SsaTransform.IdentifierTransformer.cs)
- [src/Decompiler/Analysis/SsaTransform.cs](src/Decompiler/Analysis/SsaTransform.cs)
- [src/Decompiler/Analysis/TrashedRegisterFinder.cs](src/Decompiler/Analysis/TrashedRegisterFinder.cs)
- [src/Decompiler/Analysis/UnusedOutValuesRemover.cs](src/Decompiler/Analysis/UnusedOutValuesRemover.cs)
- [src/Decompiler/Analysis/UsedRegisterFinder.cs](src/Decompiler/Analysis/UsedRegisterFinder.cs)
- [src/Decompiler/Analysis/ValuePropagator.cs](src/Decompiler/Analysis/ValuePropagator.cs)
- [src/Decompiler/Evaluation/ExpressionSimplifier.cs](src/Decompiler/Evaluation/ExpressionSimplifier.cs)
- [src/Decompiler/Scanning/Backwalker.cs](src/Decompiler/Scanning/Backwalker.cs)
- [src/Decompiler/Scanning/BackwardSlicer.cs](src/Decompiler/Scanning/BackwardSlicer.cs)
- [src/Decompiler/Scanning/BackwardSlicerHost.cs](src/Decompiler/Scanning/BackwardSlicerHost.cs)
- [src/Decompiler/Scanning/BlockConstantPropagator.cs](src/Decompiler/Scanning/BlockConstantPropagator.cs)
- [src/Decompiler/Scanning/BlockWorkitem.cs](src/Decompiler/Scanning/BlockWorkitem.cs)
- [src/Decompiler/Scanning/HeuristicDisassembler.cs](src/Decompiler/Scanning/HeuristicDisassembler.cs)
- [src/Decompiler/Scanning/HeuristicScanner.cs](src/Decompiler/Scanning/HeuristicScanner.cs)
- [src/Decompiler/Scanning/ProcedureDetector.cs](src/Decompiler/Scanning/ProcedureDetector.cs)
- [src/Decompiler/Scanning/RtlBlock.cs](src/Decompiler/Scanning/RtlBlock.cs)
- [src/Decompiler/Scanning/ScanResults.cs](src/Decompiler/Scanning/ScanResults.cs)
- [src/Decompiler/Scanning/Scanner.cs](src/Decompiler/Scanning/Scanner.cs)
- [src/Decompiler/Scanning/ScannerInLinq.cs](src/Decompiler/Scanning/ScannerInLinq.cs)
- [src/Decompiler/Scanning/ShingledScanner.cs](src/Decompiler/Scanning/ShingledScanner.cs)
- [src/Decompiler/Scanning/ValueSet.cs](src/Decompiler/Scanning/ValueSet.cs)
- [src/Decompiler/Scanning/ValueSetEvaluator.cs](src/Decompiler/Scanning/ValueSetEvaluator.cs)
- [src/Decompiler/Scanning/VectorBuilder.cs](src/Decompiler/Scanning/VectorBuilder.cs)
- [src/Decompiler/Typing/ComplexExpressionBuilder.cs](src/Decompiler/Typing/ComplexExpressionBuilder.cs)
- [src/Decompiler/Typing/ComplexTypeNamer.cs](src/Decompiler/Typing/ComplexTypeNamer.cs)
- [src/Decompiler/Typing/DataTypeBuilder.cs](src/Decompiler/Typing/DataTypeBuilder.cs)
- [src/Decompiler/Typing/EquivalenceClassBuilder.cs](src/Decompiler/Typing/EquivalenceClassBuilder.cs)
- [src/Decompiler/Typing/PtrPrimitiveReplacer.cs](src/Decompiler/Typing/PtrPrimitiveReplacer.cs)
- [src/Decompiler/Typing/TraitCollector.cs](src/Decompiler/Typing/TraitCollector.cs)
- [src/Decompiler/Typing/TypeAnalyzer.cs](src/Decompiler/Typing/TypeAnalyzer.cs)
- [src/Decompiler/Typing/TypeCollector.cs](src/Decompiler/Typing/TypeCollector.cs)
- [src/Decompiler/Typing/TypeTransformer.cs](src/Decompiler/Typing/TypeTransformer.cs)
- [src/Decompiler/Typing/TypedConstantRewriter.cs](src/Decompiler/Typing/TypedConstantRewriter.cs)
- [src/Decompiler/Typing/TypedExpressionRewriter.cs](src/Decompiler/Typing/TypedExpressionRewriter.cs)
- [src/Environments/AmigaOS/AmigaOSPlatform.cs](src/Environments/AmigaOS/AmigaOSPlatform.cs)
- [src/Environments/C64/C64Platform.cs](src/Environments/C64/C64Platform.cs)
- [src/Environments/Cpm/CpmPlatform.cs](src/Environments/Cpm/CpmPlatform.cs)
- [src/Environments/Msdos/MsdosPlatform.cs](src/Environments/Msdos/MsdosPlatform.cs)
- [src/Environments/Ps3/Ps3Platform.cs](src/Environments/Ps3/Ps3Platform.cs)
- [src/Environments/RiscOS/RiscOSPlatform.cs](src/Environments/RiscOS/RiscOSPlatform.cs)
- [src/Environments/SysV/ArchSpecific/ArchSpecificFactory.cs](src/Environments/SysV/ArchSpecific/ArchSpecificFactory.cs)
- [src/Environments/SysV/ArchSpecific/TrampolineFinder.cs](src/Environments/SysV/ArchSpecific/TrampolineFinder.cs)
- [src/Environments/SysV/SysVPlatform.cs](src/Environments/SysV/SysVPlatform.cs)
- [src/Environments/Windows/Win16Platform.cs](src/Environments/Windows/Win16Platform.cs)
- [src/Environments/Windows/Win32MipsPlatform.cs](src/Environments/Windows/Win32MipsPlatform.cs)
- [src/Environments/Windows/Win32Platform.cs](src/Environments/Windows/Win32Platform.cs)
- [src/Environments/Windows/Win32ThumbPlatform.cs](src/Environments/Windows/Win32ThumbPlatform.cs)
- [src/Environments/Windows/Win_x86_64_Platform.cs](src/Environments/Windows/Win_x86_64_Platform.cs)
- [src/Environments/ZX81/ZX81Environment.cs](src/Environments/ZX81/ZX81Environment.cs)
- [src/ImageLoaders/Elf/Elf.csproj](src/ImageLoaders/Elf/Elf.csproj)
- [src/ImageLoaders/Elf/Elf32_EHdr.cs](src/ImageLoaders/Elf/Elf32_EHdr.cs)
- [src/ImageLoaders/Elf/Elf32_PHdr.cs](src/ImageLoaders/Elf/Elf32_PHdr.cs)
- [src/ImageLoaders/Elf/Elf32_Sym.cs](src/ImageLoaders/Elf/Elf32_Sym.cs)
- [src/ImageLoaders/Elf/ElfImageLoader.cs](src/ImageLoaders/Elf/ElfImageLoader.cs)
- [src/ImageLoaders/Elf/ElfLoader.cs](src/ImageLoaders/Elf/ElfLoader.cs)
- [src/ImageLoaders/Elf/ElfLoader32.cs](src/ImageLoaders/Elf/ElfLoader32.cs)
- [src/ImageLoaders/Elf/ElfLoader64.cs](src/ImageLoaders/Elf/ElfLoader64.cs)
- [src/ImageLoaders/Elf/ElfMachine.cs](src/ImageLoaders/Elf/ElfMachine.cs)
- [src/ImageLoaders/Elf/ElfObjectLinker.cs](src/ImageLoaders/Elf/ElfObjectLinker.cs)
- [src/ImageLoaders/Elf/ElfSymbol.cs](src/ImageLoaders/Elf/ElfSymbol.cs)
- [src/ImageLoaders/Elf/RelocationContext.cs](src/ImageLoaders/Elf/RelocationContext.cs)
- [src/ImageLoaders/Elf/Relocators/ArmRelocator.cs](src/ImageLoaders/Elf/Relocators/ArmRelocator.cs)
- [src/ImageLoaders/Elf/Relocators/ElfRelocator.cs](src/ImageLoaders/Elf/Relocators/ElfRelocator.cs)
- [src/ImageLoaders/Elf/Relocators/M68kRelocator.cs](src/ImageLoaders/Elf/Relocators/M68kRelocator.cs)
- [src/ImageLoaders/Elf/Relocators/MipsRelocator.cs](src/ImageLoaders/Elf/Relocators/MipsRelocator.cs)
- [src/ImageLoaders/Elf/Relocators/PpcRelocator.cs](src/ImageLoaders/Elf/Relocators/PpcRelocator.cs)
- [src/ImageLoaders/Elf/Relocators/RiscVRelocator.cs](src/ImageLoaders/Elf/Relocators/RiscVRelocator.cs)
- [src/ImageLoaders/Elf/Relocators/Sparc64Relocator.cs](src/ImageLoaders/Elf/Relocators/Sparc64Relocator.cs)
- [src/ImageLoaders/Elf/Relocators/SparcRelocator.cs](src/ImageLoaders/Elf/Relocators/SparcRelocator.cs)
- [src/ImageLoaders/Elf/Relocators/XtensaRelocator.cs](src/ImageLoaders/Elf/Relocators/XtensaRelocator.cs)
- [src/ImageLoaders/Elf/Relocators/x86Relocator.cs](src/ImageLoaders/Elf/Relocators/x86Relocator.cs)
- [src/ImageLoaders/Elf/Relocators/x86_64Relocator.cs](src/ImageLoaders/Elf/Relocators/x86_64Relocator.cs)
- [src/ImageLoaders/Elf/Relocators/zSeriesRelocator.cs](src/ImageLoaders/Elf/Relocators/zSeriesRelocator.cs)
- [src/ImageLoaders/Llvm/LLVMPlatform.cs](src/ImageLoaders/Llvm/LLVMPlatform.cs)
- [src/UnitTests/Arch/Loongson/LoongArchRewriterTests.cs](src/UnitTests/Arch/Loongson/LoongArchRewriterTests.cs)
- [src/UnitTests/Core/Output/MockGeneratorTests.cs](src/UnitTests/Core/Output/MockGeneratorTests.cs)
- [src/UnitTests/Core/ProcedureStateTests.cs](src/UnitTests/Core/ProcedureStateTests.cs)
- [src/UnitTests/Core/StorageTests.cs](src/UnitTests/Core/StorageTests.cs)
- [src/UnitTests/Decompiler/Analysis/ConditionCodeEliminatorTests.cs](src/UnitTests/Decompiler/Analysis/ConditionCodeEliminatorTests.cs)
- [src/UnitTests/Decompiler/Analysis/LongAddRewriterTests.cs](src/UnitTests/Decompiler/Analysis/LongAddRewriterTests.cs)
- [src/UnitTests/Decompiler/Analysis/SparseValuePropagationTests.cs](src/UnitTests/Decompiler/Analysis/SparseValuePropagationTests.cs)
- [src/UnitTests/Decompiler/Scanning/BackwardSlicerTests.cs](src/UnitTests/Decompiler/Scanning/BackwardSlicerTests.cs)
- [src/UnitTests/Decompiler/Scanning/ScannerInLinqTests.cs](src/UnitTests/Decompiler/Scanning/ScannerInLinqTests.cs)
- [src/UnitTests/Decompiler/Scanning/ShingledScannerTests.cs](src/UnitTests/Decompiler/Scanning/ShingledScannerTests.cs)
- [src/UnitTests/ImageLoaders/Elf/ElfImageLoaderTests.cs](src/UnitTests/ImageLoaders/Elf/ElfImageLoaderTests.cs)
- [src/UnitTests/ImageLoaders/Elf/ElfLoader32Tests.cs](src/UnitTests/ImageLoaders/Elf/ElfLoader32Tests.cs)
- [src/UnitTests/ImageLoaders/Elf/ElfLoader64Tests.cs](src/UnitTests/ImageLoaders/Elf/ElfLoader64Tests.cs)
- [src/UnitTests/ImageLoaders/Elf/ElfObjectLinkerTests.cs](src/UnitTests/ImageLoaders/Elf/ElfObjectLinkerTests.cs)
- [src/UnitTests/ImageLoaders/Elf/Relocators/MipsRelocatorTests.cs](src/UnitTests/ImageLoaders/Elf/Relocators/MipsRelocatorTests.cs)
- [src/UnitTests/Mocks/FakeArchitecture.cs](src/UnitTests/Mocks/FakeArchitecture.cs)
- [src/UnitTests/Mocks/FakePlatform.cs](src/UnitTests/Mocks/FakePlatform.cs)
- [subjects/Elf/AVR32/ls.reko/ls.h](subjects/Elf/AVR32/ls.reko/ls.h)
- [subjects/Elf/AVR32/ls.reko/ls_seg00001000_0000.c](subjects/Elf/AVR32/ls.reko/ls_seg00001000_0000.c)
- [subjects/Elf/AVR32/ls.reko/ls_seg00001000_0000.dis](subjects/Elf/AVR32/ls.reko/ls_seg00001000_0000.dis)
- [subjects/Elf/RiscV/ipcalc/ipcalc_plt.dis](subjects/Elf/RiscV/ipcalc/ipcalc_plt.dis)
- [subjects/Elf/x86-64/ls/ls.reko/ls.h](subjects/Elf/x86-64/ls/ls.reko/ls.h)
- [subjects/Elf/x86-64/ls/ls.reko/ls_text.c](subjects/Elf/x86-64/ls/ls.reko/ls_text.c)
- [subjects/Elf/x86-64/ls/ls.reko/ls_text.dis](subjects/Elf/x86-64/ls/ls.reko/ls_text.dis)
- [subjects/MZ-x86/BENCHFN.h](subjects/MZ-x86/BENCHFN.h)
- [subjects/MZ-x86/BENCHFN_0800.c](subjects/MZ-x86/BENCHFN_0800.c)
- [subjects/MZ-x86/BENCHFN_0800.dis](subjects/MZ-x86/BENCHFN_0800.dis)
- [subjects/regression.log](subjects/regression.log)
- [subjects/regressions/reko-90/PP.reko/PP.h](subjects/regressions/reko-90/PP.reko/PP.h)
- [subjects/regressions/reko-90/PP.reko/PP_0800.c](subjects/regressions/reko-90/PP.reko/PP_0800.c)
- [subjects/regressions/reko-90/PP.reko/PP_0800.dis](subjects/regressions/reko-90/PP.reko/PP_0800.dis)
- [subjects/regressions/reko-90/PP.reko/PP_1483.c](subjects/regressions/reko-90/PP.reko/PP_1483.c)
- [subjects/regressions/reko-90/PP.reko/PP_1483.dis](subjects/regressions/reko-90/PP.reko/PP_1483.dis)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used within the Reko decompiler. It serves as a reference for onboarding engineers to understand the internal nomenclature and the associated implementation details.

## Core Domain Concepts

### RTL (Register Transfer Language)
RTL is Reko's low-level intermediate representation (IR). It represents machine instructions as a sequence of side-effect-carrying operations (assignments, transfers, etc.).
*   **Implementation**: Defined in `Reko.Core.Rtl`.
*   **Data Flow**: The `IProcessorArchitecture` rewriter emits `RtlInstructionCluster` objects [src/Decompiler/Scanning/BlockWorkitem.cs:125-130]().
*   **Key Classes**: `RtlInstruction` [src/Decompiler/Scanning/BlockWorkitem.cs:49](), `RtlInstructionCluster` [src/Decompiler/Scanning/BlockWorkitem.cs:58](), and `RtlTransfer` [src/Decompiler/Scanning/BackwardSlicer.cs:134]().

### SSA (Static Single Assignment)
A form of IR where every variable is assigned exactly once. Reko uses a "dominator-free" SSA construction algorithm.
*   **Implementation**: Managed by the `SsaTransform` class [src/Decompiler/Analysis/SsaTransform.cs:55-56]().
*   **Algorithm**: Based on the work by Braun et al. [src/Decompiler/Analysis/SsaTransform.cs:47-49]().
*   **Key Classes**: `SsaState` [src/Decompiler/Analysis/SsaTransform.cs:64](), `SsaIdentifier` [src/Decompiler/Analysis/SsaTransform.cs:66](), and `SsaBlockState` [src/Decompiler/Analysis/SsaTransform.cs:63]().

### Storage
An abstraction of a physical location where data is kept, such as a CPU register, a memory address, or a stack slot.
*   **Implementation**: The base class is `Storage` [src/Core/Storage.cs:37]().
*   **Key Subclasses**: `RegisterStorage` [src/Core/Platform.cs:126]().
*   **Aliasing**: The system handles overlapping storages (e.g., x86 `EAX` vs `AL`) via the `OverlapsWith` and `Covers` methods [src/Core/Storage.cs:118-128]().

### Platform
An abstraction of the operating environment (e.g., MS-DOS, Win32, SysV) that provides context like calling conventions and memory maps.
*   **Implementation**: `IPlatform` interface [src/Core/Platform.cs:49]() and `Platform` base class.
*   **Key Properties**: `Architecture` [src/Core/Platform.cs:59](), `CallingConventions` [src/Core/Platform.cs:64](), and `TrashedRegisters` [src/Core/Platform.cs:126]().

---

## Analysis and Scanning Terms

### Shingle Scanning
A heuristic scanning technique that disassembles every possible byte offset in an executable segment to find valid instruction sequences, even if they aren't reachable via direct control flow.
*   **Implementation**: `ShingledScanner` [src/Decompiler/Scanning/ShingledScanner.cs:46]().
*   **Process**: It classifies bytes as `MaybeCode` or `Data` [src/Decompiler/Scanning/ShingledScanner.cs:48-49]() and builds an Interprocedural Control Flow Graph (ICFG).

### Backward Slicing
The process of starting at a specific instruction (like an indirect jump) and tracing backward through the control flow to find the definitions of registers used in that instruction.
*   **Implementation**: `BackwardSlicer` [src/Decompiler/Scanning/BackwardSlicer.cs:57]().
*   **Purpose**: Primarily used to resolve jump table extents [src/Decompiler/Scanning/BackwardSlicer.cs:134-140]().

### SCC (Strongly Connected Component)
A sub-graph where every vertex is reachable from every other vertex. Reko analyzes the call graph by finding SCCs to handle recursion correctly during data flow analysis.
*   **Usage**: The `DataFlowAnalysis` class processes procedures in SCC order [src/Decompiler/Analysis/DataFlowAnalysis.cs:117-123]().

---

## Technical Mapping Diagrams

### Architecture to RTL Data Flow
This diagram shows how architecture-specific code is transformed into the platform-independent RTL representation used by the scanner.

```mermaid
graph TD
    subgraph "Architecture Space"
        A["IProcessorArchitecture"] -- "GetRewriter()" --> B["Rewriter"]
    end

    subgraph "Scanning Space"
        C["BlockWorkitem"] -- "calls" --> B
        B -- "emits" --> D["RtlInstructionCluster"]
        D -- "contains" --> E["RtlInstruction"]
        C -- "Accepts" --> E
    end

    subgraph "Evaluation Space"
        E -- "visited by" --> F["ExpressionSimplifier"]
        F -- "uses" --> G["EvaluationContext"]
    end
```
**Sources**: [src/Decompiler/Scanning/BlockWorkitem.cs:49-153](), [src/Decompiler/Evaluation/ExpressionSimplifier.cs:36-108]().

### Decompilation Pipeline Logic
This diagram maps the natural language phases of decompilation to the primary classes responsible for those phases.

```mermaid
graph LR
    subgraph "Phase 1: Loading"
        L["ElfLoader / ImageLoader"] -- "creates" --> P["Program"]
    end

    subgraph "Phase 2: Scanning"
        S["Scanner"] -- "uses" --> BW["BlockWorkitem"]
        BW -- "lifts to" --> RTL["RtlBlock"]
        PD["ProcedureDetector"] -- "identifies" --> PROC["Procedure"]
    end

    subgraph "Phase 3: Data Flow"
        DFA["DataFlowAnalysis"] -- "triggers" --> SSA["SsaTransform"]
        SSA -- "simplifies via" --> ES["ExpressionSimplifier"]
    end

    P --> S
    S --> PD
    PD --> DFA
```
**Sources**: [src/Decompiler/Scanning/Scanner.cs:56-128](), [src/Decompiler/Analysis/DataFlowAnalysis.cs:49-187](), [src/Decompiler/Scanning/ProcedureDetector.cs:42-101]().

---

## Terminology Reference Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **ICFG** | Interprocedural Control Flow Graph; a graph representing the whole program's control flow. | `ScanResults.ICFG` [src/Decompiler/Scanning/ScanResults.cs]() |
| **ImageMap** | A mapping of binary file offsets to memory addresses. | `Program.ImageMap` [src/Decompiler/Scanning/Scanner.cs:73]() |
| **Rewriter** | Architecture-specific component that translates machine opcodes into RTL. | `IRewriterHost` [src/Decompiler/Scanning/Scanner.cs:56]() |
| **Trashed Register** | A register whose value is not guaranteed to be preserved across a function call according to an ABI. | `IPlatform.TrashedRegisters` [src/Core/Platform.cs:126]() |
| **Unifier** | A component used to solve type equations and perform type inference. | `Unifier` [src/Decompiler/Evaluation/ExpressionSimplifier.cs:70]() |
| **WorkItem** | A task in the scanner's priority queue, usually representing a block to be disassembled. | `WorkItem` [src/Decompiler/Scanning/BlockWorkitem.cs:49]() |

**Sources**: [src/Core/Platform.cs:1-185](), [src/Decompiler/Scanning/Scanner.cs:1-128](), [src/Decompiler/Analysis/SsaTransform.cs:1-170]().