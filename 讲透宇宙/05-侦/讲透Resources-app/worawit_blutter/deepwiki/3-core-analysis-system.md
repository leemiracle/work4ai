<!-- source: DeepWiki mcp.deepwiki.com · repo worawit/blutter · page 3 Core Analysis System · fetched 2026-11-16 -->

# Core Analysis System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blutter/src/CodeAnalyzer.cpp](blutter/src/CodeAnalyzer.cpp)
- [blutter/src/CodeAnalyzer.h](blutter/src/CodeAnalyzer.h)
- [blutter/src/CodeAnalyzer_arm64.cpp](blutter/src/CodeAnalyzer_arm64.cpp)
- [blutter/src/main.cpp](blutter/src/main.cpp)

</details>



This page describes the code analysis pipeline: how Blutter takes raw machine bytes from a `DartFunction`, runs them through the Capstone disassembler, applies ARM64-specific pattern matching, and stores the result as an annotated IL representation attached to each function.

For the disassembler and register abstraction layer beneath this pipeline, see [ARM64 Code Analysis](#3.1). For the IL instruction hierarchy that this system produces, see [Intermediate Language](#3.2). For the disassembler wrapper itself, see [Disassembler](#3.3). For how `DartFunction` and `DartApp` are constructed prior to analysis, see [Dart Application Model](#4.3).

---

## Role in the Overall Pipeline

The analysis system sits between loading and output. `DartApp::LoadInfo()` builds the object model; `CodeAnalyzer::AnalyzeAll()` then iterates every non-internal function and enriches it with structured data. Downstream, `DartDumper` and `FridaWriter` consume that enriched data to produce output files.

**Diagram: Analysis System Context**

```mermaid
flowchart LR
    LOAD["DartApp::LoadInfo()"]
    CA["CodeAnalyzer::AnalyzeAll()"]
    FN["DartFunction::SetAnalyzedData()"]
    DD["DartDumper"]
    FW["FridaWriter"]

    LOAD -->|"populates DartFunction[]"| CA
    CA -->|"AnalyzedFnData"| FN
    FN -->|"per-function IL + AsmTexts"| DD
    FN --> FW
```

Sources: [blutter/src/main.cpp:38-53](), [blutter/src/CodeAnalyzer.cpp:12-34]()

---

## Entry Point: `CodeAnalyzer::AnalyzeAll()`

`CodeAnalyzer` is instantiated in `main.cpp` with a reference to `DartApp` and has a single public method: `AnalyzeAll()`.

[blutter/src/CodeAnalyzer.cpp:12-34]()

The loop structure is:

```
for each lib (skip isInternal):
  for each class:
    for each DartFunction (skip Size() == 0):
      asm_insns = Disassembler::Disasm(...)
      dartFn->SetAnalyzedData(new AnalyzedFnData(..., convertAsm(asm_insns)))
      asm2il(dartFn, asm_insns)
```

- **`Disassembler::Disasm()`** — produces a `AsmInstructions` array (Capstone `cs_insn` wrappers).
- **`convertAsm()`** — converts the raw instruction array into `AsmTexts`, a structure of pre-formatted text strings indexed by address.
- **`AnalyzedFnData`** — allocated per function and immediately attached via `SetAnalyzedData()`.
- **`asm2il()`** — delegates to the architecture-specific `FunctionAnalyzer::asm2il()`.

The `NO_CODE_ANALYSIS` preprocessor gate wraps the entire body; when set, `AnalyzeAll()` is a no-op and the tool still produces stub-level output.

Sources: [blutter/src/CodeAnalyzer.cpp:1-36](), [blutter/src/CodeAnalyzer.h:205-219](), [blutter/src/main.cpp:38-42]()

---

## Per-Function Data: `AnalyzedFnData`

`AnalyzedFnData` is the central accumulator for everything the analyzer learns about one function. It is stored on the `DartFunction` and read by output components.

[blutter/src/CodeAnalyzer.h:157-203]()

| Field | Type | Purpose |
|---|---|---|
| `dartFn` | `DartFunction&` | Back-reference to the owning function |
| `asmTexts` | `AsmTexts` | Annotated, pre-formatted instruction text |
| `il_insns` | `vector<unique_ptr<ILInstr>>` | Ordered sequence of lifted IL |
| `params` | `FnParams` | Recovered parameter list |
| `stackSize` | `uint32_t` | Bytes allocated by the prologue |
| `useFramePointer` | `bool` | Whether FP is set up |
| `firstCheckStackOverflowAddr` | `uint64_t` | Address of first stack-limit check |
| `returnType` | `DartType*` | Inferred return type |
| `closureContextReg` / `closureContextLocalOffset` | `A64::Register` / `int32_t` | Closure context location |
| `typeArgumentReg` / `typeArgumentLocalOffset` | `A64::Register` / `int32_t` | Type argument location |

Methods `AddIL()`, `LastIL()`, and `RemoveLastIL()` manage the `il_insns` vector. `InitState()` / `DestroyState()` and `InitVars()` / `DestroyVars()` create and discard the transient `AnalyzingState` and `AnalyzingVars` objects that exist only during prologue analysis.

Sources: [blutter/src/CodeAnalyzer.h:157-203]()

---

## Annotated Assembly: `AsmTexts` and `AsmText`

`AsmTexts` wraps a `vector<AsmText>` and provides address-indexed lookup.

[blutter/src/CodeAnalyzer.h:10-60]()

Each `AsmText` record holds:

| Field | Type | Meaning |
|---|---|---|
| `addr` | `uint64_t` | Instruction address |
| `text[71]` | `char[]` | Pre-formatted mnemonic + operands |
| `dataType` | `DataType` enum | Annotation kind |
| (union) `threadOffset` | `uint64_t` | Thread-register access offset |
| (union) `poolOffset` | `uint64_t` | Object pool entry offset |
| (union) `boolVal` | `bool` | Inline boolean constant |
| (union) `callAddress` | `uint64_t` | Call target |

The `DataType` enum values are `None`, `ThreadOffset`, `PoolOffset`, `Boolean`, and `Call`. During pattern matching, `FunctionAnalyzer` calls private helpers (`setAsmTextDataPool`, `setAsmTextDataBoolean`, `setAsmTextDataCall`) to stamp annotations onto specific addresses. `DartDumper` later reads these annotations when generating assembly listings.

Sources: [blutter/src/CodeAnalyzer.h:10-60]()

---

## Pattern Matching Engine: `FunctionAnalyzer`

`FunctionAnalyzer` is an internal class defined in `CodeAnalyzer_arm64.cpp`. One instance is created per function inside `asm2il()`.

[blutter/src/CodeAnalyzer_arm64.cpp:212-295]()

**Diagram: FunctionAnalyzer Internal Wiring**

```mermaid
flowchart TD
    CTOR["FunctionAnalyzer(AnalyzedFnData*, DartFunction*, AsmInstructions&, DartApp&)"]
    ASM2IL["asm2il()"]
    PROLOGUE["handlePrologue(insn, endPrologueAddr)"]
    LOOP["matcher dispatch loop"]
    MATCHERS["matcherFns[] array\n(24 entries)"]
    ADDIL["fnInfo->AddIL(il)"]

    CTOR --> ASM2IL
    ASM2IL --> PROLOGUE
    PROLOGUE -->|"EnterFrame + AllocateStack + CheckStackOverflow"| ADDIL
    ASM2IL --> LOOP
    LOOP -->|"try each matcherFn"| MATCHERS
    MATCHERS -->|"non-null result"| ADDIL
    MATCHERS -->|"null = no match, advance insn"| LOOP
```

Sources: [blutter/src/CodeAnalyzer_arm64.cpp:212-324]()

### Rollback Mechanism: `InsnMarker` and `InsnException`

[blutter/src/CodeAnalyzer_arm64.cpp:11-49]()

Pattern matching must be non-destructive when a pattern does not match. Two mechanisms enforce this:

- **`InsnMarker`** — RAII guard around an `AsmIterator`. On construction it saves the current position; on destruction it restores it unless `Take()` was called (which commits the advance and returns the saved address).
- **`InsnException`** — thrown by the `INSN_ASSERT(cond)` macro. It captures the failed condition string, the current instruction pointer, and the source location. `FunctionAnalyzer` catches it, prints a diagnostic, and continues.

```
INSN_ASSERT(insn.id() == ARM64_INS_LDR);
// if false → throws InsnException, InsnMarker destructor rewinds insn
```

### The `matcherFns` Dispatch Table

[blutter/src/CodeAnalyzer_arm64.cpp:297-324]()

The dispatch table is a static array of 24 member-function pointers, each with signature `unique_ptr<ILInstr>(FunctionAnalyzer::*)(AsmIterator&)`. The main loop tries each in order for every instruction position. The first non-null return wins.

| Index | Method | IL Kind Produced |
|---|---|---|
| 0 | `processEnterFrameInstr` | `EnterFrame` |
| 1 | `processLeaveFrameInstr` | `LeaveFrame` |
| 2 | `processAllocateStackInstr` | `AllocateStack` |
| 3 | `processCheckStackOverflowInstr` | `CheckStackOverflow` |
| 4 | `processCallLeafRuntime` | `CallLeafRuntime` |
| 5 | `processObjectPoolInstr` | pool load/store |
| 6 | `processLoadValueNoObjectPoolInstr` | `LoadValue` |
| 7 | `processDecompressPointerInstr` | `DecompressPointer` |
| 8 | `processClosureCallInstr` | `ClosureCall` |
| 9 | `processSaveRegisterInstr` | `SaveRegister` |
| 10 | `processLoadSavedRegisterInstr` | `RestoreRegister` |
| 11 | `processInitAsyncInstr` | `InitAsync` |
| 12 | `processCallInstr` | `Call` |
| 13 | `processGdtCallInstr` | `GdtCall` |
| 14 | `processReturnInstr` | `Return` |
| 15 | `processInstanceofNoTypeArgumentInstr` | `TestType` |
| 16 | `processBranchIfSmiInstr` | `BranchIfSmi` |
| 17 | `processLoadClassIdInstr` | `LoadClassId` |
| 18 | `processBoxInt64Instr` | `BoxInt64` |
| 19 | `processLoadInt32FromBoxOrSmiInstr` | `LoadInt32` |
| 20 | `processLoadTaggedClassIdMayBeSmiInstr` | `LoadTaggedClassIdMayBeSmi` |
| 21 | `processLoadFieldTableInstr` | field table load |
| 22 | `processTryAllocateObject` | `AllocateObject` |
| 23 | `processWriteBarrierInstr` | `WriteBarrier` |
| 24 | `processLoadStore` | generic load/store |

Sources: [blutter/src/CodeAnalyzer_arm64.cpp:297-324]()

### Prologue Handling

`handlePrologue()` is called before the main dispatch loop. It processes the standardized Dart function preamble in order:

[blutter/src/CodeAnalyzer_arm64.cpp:777-833]()

1. **`processEnterFrameInstr`** — matches `STP FP, LR, [SP, #-n]!` + `MOV FP, SP`. Sets `fnInfo->useFramePointer = true`.
2. **`processAllocateStackInstr`** — matches `SUB SP, SP, #size`. Sets `fnInfo->stackSize`.
3. **`processPrologueParametersInstr`** (conditional on `HAS_INIT_ASYNC`) — parses fixed, optional positional, and optional named parameter loading sequences.
4. **`processCheckStackOverflowInstr`** — matches the `LDR TMP, [THR, #stack_limit_offset]` / `CMP SP, TMP` / `B.LS` sequence.

If `processEnterFrameInstr` returns null (leaf function), prologue handling exits early.

### Object Pool Instruction Resolution

`getObjectPoolInstruction()` is the most complex helper. It handles all ARM64 addressing modes for reading or writing the object pool register (`PP` / `x27`):

[blutter/src/CodeAnalyzer_arm64.cpp:326-437]()

| Encoding | Instructions Matched |
|---|---|
| 12-bit offset | `LDR Xd, [PP, #offset]` |
| Large offset (ADD+LDR) | `ADD Xtmp, PP, #hi<<12` + `LDR/LDP/STR Xd, [Xtmp, #lo]` |
| Very large offset (MOV+MOVK+LDR) | `MOV Xtmp, #lo` + `MOVK Xtmp, #hi, LSL#16` + `LDR Xd, [PP, Xtmp]` |
| Boolean shortcut | `ADD Xd, NULL_REG, #offset` (loads `true`/`false`) |

After determining the offset, `getPoolObject()` is called to resolve it to a typed `VarValue` by inspecting the live Dart VM object pool.

Sources: [blutter/src/CodeAnalyzer_arm64.cpp:51-183](), [blutter/src/CodeAnalyzer_arm64.cpp:326-437]()

---

## State Tracking During Analysis

Two auxiliary classes exist only for the duration of prologue analysis:

**Diagram: State Tracking Class Relationships**

```mermaid
classDiagram
    class AnalyzedFnData {
        +InitState()
        +DestroyState()
        +State() AnalyzingState*
        +InitVars()
        +DestroyVars()
        +Vars() AnalyzingVars*
        +params FnParams
    }

    class AnalyzingState {
        +regs array~VarValue*~
        +local_vars vector~VarValue*~
        +callee_args vector~VarValue*~
        +SetRegister(reg, val)
        +GetValue(reg) VarValue*
        +MoveRegister(dst, src) VarValue*
        +SetLocal(offset, val)
        +GetLocal(offset) VarValue*
    }

    class AnalyzingVars {
        +ValParam(idx) VarValue*
        +ValArgsDesc() VarValue*
        +ValCurrNumNameParam() VarValue*
        +pending_ils vector
    }

    class FnParams {
        +numFixedParam uint8_t
        +isNamedParam bool
        +params vector~FnParamInfo~
        +add(FnParamInfo)
        +ToString() string
    }

    class FnParamInfo {
        +paramReg A64Register
        +valReg A64Register
        +localOffset int32_t
        +type DartType*
        +name string
        +val unique_ptr~VarValue~
    }

    AnalyzedFnData --> AnalyzingState
    AnalyzedFnData --> AnalyzingVars
    AnalyzedFnData --> FnParams
    FnParams --> FnParamInfo
```

- **`AnalyzingState`** — models the machine state during sequential instruction analysis. Tracks which `VarValue*` is held in each ARM64 register (`regs[A64::Register::kNumberOfRegisters]`) and each local stack slot (`local_vars`). `MoveRegister` clears the source register following Dart's conventions.
- **`AnalyzingVars`** — owns the canonical `VarValue` instances for parameters, the arguments descriptor, and the current named-parameter counter. Also holds `pending_ils` for IL that must be emitted after prologue processing completes.

Both are allocated by `fnInfo->InitState()` / `fnInfo->InitVars()` at the start of `processPrologueParametersInstr` and released immediately after.

Sources: [blutter/src/CodeAnalyzer.h:102-155](), [blutter/src/CodeAnalyzer_arm64.cpp:777-833]()

---

## Data Flow Summary

**Diagram: Per-Function Analysis Data Flow**

```mermaid
flowchart TD
    RAW["raw bytes\nDartFunction::MemAddress()"]
    DISASM["Disassembler::Disasm()\nreturns AsmInstructions (cs_insn[])"]
    CONV["CodeAnalyzer::convertAsm()\nreturns AsmTexts"]
    AFND["AnalyzedFnData\n(created, attached to DartFunction)"]
    FA["FunctionAnalyzer::asm2il()\n(ARM64-specific)"]
    PROL["handlePrologue()\nEnterFrame, AllocateStack,\nCheckStackOverflow ILs"]
    MATCH["matcherFns[] loop\nprocessCallInstr,\nprocessObjectPoolInstr, etc."]
    IL["il_insns vector\n(ILInstr subclasses)"]
    ANNOTATED["asmTexts\n(PoolOffset, Call, ThreadOffset\nannotations)"]

    RAW --> DISASM
    DISASM --> CONV
    CONV --> AFND
    DISASM --> FA
    AFND --> FA
    FA --> PROL
    PROL --> IL
    FA --> MATCH
    MATCH --> IL
    MATCH --> ANNOTATED
    IL --> AFND
    ANNOTATED --> AFND
```

Sources: [blutter/src/CodeAnalyzer.cpp:12-34](), [blutter/src/CodeAnalyzer.h:157-219](), [blutter/src/CodeAnalyzer_arm64.cpp:212-324]()

---

