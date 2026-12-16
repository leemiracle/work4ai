<!-- source: DeepWiki mcp.deepwiki.com · repo kernullist/windbg-decompile-ext · extra page Core Data Types · fetched 2026-11-16 -->

# Core Data Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/decomp/analyzer.h](include/decomp/analyzer.h)
- [include/decomp/types.h](include/decomp/types.h)

</details>



This page details the foundational data structures and enums defined in `include/decomp/types.h` and utilized throughout the `decomp_shared` analysis pipeline and extension module. These structures represent session contexts, disassembly artifacts, control-flow constructs, intermediate representation (IR) values, and recovered semantic facts used to feed the LLM prompt and verification engines.

---

## 1. Session Context and Configuration Structures

The analysis engine requires configuration flags, module layout boundaries, and session metadata to drive memory reads and symbol resolution.

*   `DebugSessionKind`: Distinguishes whether the target debugging context is live user-mode, live kernel-mode, or unknown (`[include/decomp/types.h:9-14]()`).
*   `AnalysisMode`: Specifies whether analysis operates on live memory or a static file image (`[include/decomp/types.h:16-20]()`).
*   `DecompOptions`: Comprehensive configuration structure housing output format flags (`JsonOutput`, `BriefOutput`, `ExplainOutput`, etc.), execution parameters (`TimeoutMs`, `MaxInstructions`), and string override vectors (`NoReturnOverrides`, `TypeOverrides`, `FieldOverrides`, `RenameOverrides`) (`[include/decomp/types.h:22-53]()`).
*   `ModuleInfo`: Captures PE header details including `ImageName`, `ModuleName`, base address (`Base`), image size (`Size`), and symbol types (`[include/decomp/types.h:61-69]()`).
*   `FunctionRegion`: Represents contiguous memory boundaries (`Start` and `End`) for a target function being analyzed (`[include/decomp/types.h:55-59]()`).

```
Sources: [include/decomp/types.h:9-69]()
```

---

## 2. Disassembly and Instruction Structures

Low-level instruction decoding relies on Zydis wrappers that populate instruction streams and basic block boundaries.

*   `DisassembledInstruction`: Encapsulates a decoded machine instruction including its address range (`Address`, `EndAddress`), raw text representations (`Text`, `Mnemonic`, `OperandText`), and instruction classification flags (`IsConditionalBranch`, `IsUnconditionalBranch`, `IsCall`, `IsReturn`, `IsIndirect`, `BranchTarget`) (`[include/decomp/types.h:90-105]()`).
*   `BasicBlock`: Defines a basic block node in the control-flow graph (CFG) via an identifier (`Id`), address range (`StartAddress`, `EndAddress`), contained instruction addresses (`InstructionAddresses`), successor block identifiers (`Successors`), and terminal status (`HasTerminal`) (`[include/decomp/types.h:107-115]()`).
*   `MemoryAccess`: Records memory operand attributes such as displacement, base/index registers, width bits, RIP-relative status, stack frame relativity, and stack pointer deltas (`[include/decomp/types.h:140-158]()`).

```cpp
struct DisassembledInstruction
{
    uint64_t Address = 0;
    uint64_t EndAddress = 0;
    std::string Text;
    std::string Mnemonic;
    std::string OperandText;
    bool IsConditionalBranch = false;
    bool IsUnconditionalBranch = false;
    bool IsCall = false;
    bool IsReturn = false;
    uint64_t BranchTarget = 0;
    bool HasBranchTarget = false;
};
```

```
Sources: [include/decomp/types.h:90-115](), [include/decomp/types.h:140-158]()
```

---

## 3. Intermediate Representation (IR) and Value States

The analyzer builds an SSA-lite intermediate representation to track variable lifetimes, reaching definitions, and expression merges across basic blocks.

*   `IrValue`: Represents an intermediate value assignment inside a block, capturing its definition site (`DefSite`), target register/variable, expression string, canonical form, and classification flags (`IsConstant`, `IsCopy`, `IsDead`) (`[include/decomp/types.h:217-231]()`).
*   `ReachingValue`: Tracks variables crossing block boundaries with their associated `ValueId`, canonical representation, and storage class (`[include/decomp/types.h:233-240]()`).
*   `BlockValueState`: Manages data flow facts for a basic block, including `LiveIn` and `LiveOut` reaching values, convergence status, and confidence scores (`[include/decomp/types.h:242-249]()`).
*   `ValueMerge`: Records phi-like value convergence points (`ValueMerge`) where multiple predecessor blocks feed incoming values into a common variable (`[include/decomp/types.h:208-215]()`).

```
Sources: [include/decomp/types.h:208-249]()
```

---

## 4. Semantic Facts and Control-Flow Constructs

High-level analysis extracts function signatures, stack usage, switch dispatchers, and obfuscation artifacts.

*   `CallSite` and `CallArgumentFact`: Detail function invocation points, target symbols, return status, argument ordinal positions, locations, and type hints (`[include/decomp/types.h:117-123]`, `[include/decomp/types.h:188-197]()`).
*   `SwitchInfo`: Captures switch-case table properties including `TableAddress`, `CaseCount`, `DefaultTarget`, range bounds, and resolved `CaseTargets` (`[include/decomp/types.h:125-138]()`).
*   `RecoveredArgument` and `RecoveredLocal`: Represent function parameters and local stack/register variables, storing names, storage locations, type hints, read/write counts, and confidence scores (`[include/decomp/types.h:160-186]()`).
*   `StackFrameFacts` and `StackPointerFact`: Track stack allocation size, saved non-volatile registers, cookie usage, frame pointer presence, and delta tracking per site (`[include/decomp/types.h:71-88]()`).
*   `ObfuscationDispatcher` and `RecoveredControlFlowEdge`: Support OLLVM and custom control-flow flattening deobfuscation by identifying header blocks, state variables, and recovered conditional edges (`[include/decomp/types.h:251-279]()`).

```
Sources: [include/decomp/types.h:71-138](), [include/decomp/types.h:160-197](), [include/decomp/types.h:251-279]()
```

---

## 5. Data Flow Architecture

The following diagram illustrates how raw inputs are parsed into core data structures within `decomp::BuildAnalysisFacts` (`[include/decomp/analyzer.h:11-20]()`) and subsequently consumed by the analysis pipeline.

```mermaid
graph TD
    A["RawInputBytes"] --> B["decomp::BuildAnalysisFacts"]
    C["DebugSessionKind"] --> B
    D["DecompOptions"] --> B
    E["ModuleInfo"] --> B

    B --> F["std::vector<DisassembledInstruction>"]
    B --> G["std::vector<BasicBlock>"]
    B --> H["std::vector<IrValue>"]
    B --> I["std::vector<RecoveredLocal>"]
    B --> J["SwitchInfo"]

    F --> K["decomp::RefreshDerivedAnalysisFacts"]
    G --> K
    H --> L["decomp::RefreshEvidenceGraph"]
    I --> L
    J --> M["decomp::ApplyRecoveredSwitchTargets"]

    K --> N["AnalysisFacts"]
    L --> N
    M --> N

    style B fill:#f9f,stroke:#333,stroke-width:2px
    style N fill:#bbf,stroke:#333,stroke-width:2px
```

```
Sources: [include/decomp/analyzer.h:11-25](), [include/decomp/types.h:22-138](), [include/decomp/types.h:217-249]()
```

---

