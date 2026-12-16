<!-- source: DeepWiki mcp.deepwiki.com · repo HyperDbg/HyperDbg · page 6 Script Engine · fetched 2026-11-16 -->

# Script Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [hwdbg/src/main/scala/hwdbg/script/script_definitions.scala](hwdbg/src/main/scala/hwdbg/script/script_definitions.scala)
- [hyperdbg/include/SDK/headers/Constants.h](hyperdbg/include/SDK/headers/Constants.h)
- [hyperdbg/include/SDK/headers/ScriptEngineCommonDefinitions.h](hyperdbg/include/SDK/headers/ScriptEngineCommonDefinitions.h)
- [hyperdbg/script-engine/code/common.c](hyperdbg/script-engine/code/common.c)
- [hyperdbg/script-engine/code/parse-table.c](hyperdbg/script-engine/code/parse-table.c)
- [hyperdbg/script-engine/code/scanner.c](hyperdbg/script-engine/code/scanner.c)
- [hyperdbg/script-engine/code/script-engine.c](hyperdbg/script-engine/code/script-engine.c)
- [hyperdbg/script-engine/header/common.h](hyperdbg/script-engine/header/common.h)
- [hyperdbg/script-engine/header/parse-table.h](hyperdbg/script-engine/header/parse-table.h)
- [hyperdbg/script-engine/header/scanner.h](hyperdbg/script-engine/header/scanner.h)
- [hyperdbg/script-engine/header/script-engine.h](hyperdbg/script-engine/header/script-engine.h)
- [hyperdbg/script-engine/header/type.h](hyperdbg/script-engine/header/type.h)
- [hyperdbg/script-engine/python/Boolean_Expression_Grammar.txt](hyperdbg/script-engine/python/Boolean_Expression_Grammar.txt)
- [hyperdbg/script-engine/python/Grammar.txt](hyperdbg/script-engine/python/Grammar.txt)
- [hyperdbg/script-engine/python/generator.py](hyperdbg/script-engine/python/generator.py)
- [hyperdbg/script-eval/code/Functions.c](hyperdbg/script-eval/code/Functions.c)
- [hyperdbg/script-eval/code/ScriptEngineEval.c](hyperdbg/script-eval/code/ScriptEngineEval.c)
- [hyperdbg/script-eval/header/ScriptEngineInternalHeader.h](hyperdbg/script-eval/header/ScriptEngineInternalHeader.h)

</details>



The Script Engine is a C-like scripting language interpreter that executes in both VMX-root mode (kernel) and user-mode contexts. It compiles scripts into an intermediate representation (`SYMBOL_BUFFER`) and interprets them via `ScriptEngineExecute()` function, enabling automated responses to hardware events without breaking execution.

The engine operates at two privilege levels: **VMI Mode** (non-breaking monitoring with scriptable actions) and **Debugger Mode** (traditional break/inspect with script evaluation). Scripts can access CPU registers, memory (virtual and physical), pseudo-registers (`$pid`, `$tid`, `$core`), and 100+ built-in functions.

For grammar details, see [Script Grammar and Syntax](#6.1). For compilation process, see [Parse Table Generation](#6.2). For execution details, see [Script Execution Engine](#6.3). For function reference, see [Built-in Functions](#6.4). For variable system, see [Registers, Pseudo-Registers, and Variables](#6.5).

---

## System Architecture

The Script Engine operates in two phases:

### Build-Time Phase

Python generators in `hyperdbg/script-engine/python/` process grammar files and generate parse tables:

```mermaid
graph LR
    subgraph Input["Input Grammar Files"]
        Grammar["Grammar.txt<br/>LL(1) for statements"]
        BoolGrammar["Boolean_Expression_Grammar.txt<br/>LALR(1) for expressions"]
    end
    
    subgraph Generators["Python Generators"]
        GenPy["generator.py<br/>Generator class"]
        LL1Py["ll1_parser.py<br/>LL1Parser class"]
        LALRPy["lalr1_parser.py<br/>LALR1Parser class"]
    end
    
    subgraph Output["Generated Code"]
        ParseTableC["parse-table.c<br/>Lhs[], Rhs[], ParseTable[]"]
        ParseTableH["parse-table.h<br/>RULES_COUNT, TERMINAL_COUNT"]
        CommonH["ScriptEngineCommonDefinitions.h<br/>SYMBOL_*, FUNC_* constants"]
    end
    
    Grammar --> GenPy
    BoolGrammar --> GenPy
    GenPy --> LL1Py
    GenPy --> LALRPy
    LL1Py --> ParseTableC
    LALRPy --> ParseTableC
    LL1Py --> ParseTableH
    LALRPy --> ParseTableH
    LL1Py --> CommonH
    LALRPy --> CommonH
```

**Sources:** [hyperdbg/script-engine/python/generator.py:20-51](), [hyperdbg/script-engine/python/Grammar.txt:1-56](), [hyperdbg/script-engine/python/Boolean_Expression_Grammar.txt:1-30]()

### Runtime Phase

Scripts are compiled via `ScriptEngineParse()` and executed via `ScriptEngineExecute()`:

```mermaid
graph TB
    subgraph Compilation["Script Compilation"]
        Input["char* Script Input"]
        Scan["Scan()<br/>scanner.c<br/>Tokenization"]
        Parse["LL(1) + LALR(1) Parsing<br/>script-engine.c"]
        CodeGen["CodeGen()<br/>script-engine.c<br/>Generate SYMBOL_BUFFER"]
    end
    
    subgraph Execution["Script Execution"]
        SymBuf["SYMBOL_BUFFER*<br/>CodeBuffer"]
        ExecLoop["ScriptEngineExecute()<br/>ScriptEngineEval.c"]
        GetVal["GetValue()<br/>Read variables/registers"]
        SetVal["SetValue()<br/>Write variables/registers"]
        BuiltIn["ScriptEngineFunction*()<br/>Functions.c<br/>100+ built-ins"]
    end
    
    Input --> Scan
    Scan --> Parse
    Parse --> CodeGen
    CodeGen --> SymBuf
    SymBuf --> ExecLoop
    ExecLoop --> GetVal
    ExecLoop --> SetVal
    ExecLoop --> BuiltIn
```

**Sources:** [hyperdbg/script-engine/code/script-engine.c:309-663](), [hyperdbg/script-eval/code/ScriptEngineEval.c:286-320](), [hyperdbg/script-eval/code/Functions.c:1-50]()

---

## Core Data Structures

### SYMBOL Structure

The fundamental unit representing all script entities:

```c
typedef struct SYMBOL {
    long long unsigned Type;   // SYMBOL_*_TYPE constant
    long long unsigned Len;    // Length (for strings)
    long long unsigned Value;  // Numeric value or pointer
} SYMBOL, *PSYMBOL;
```

Symbol types define entity classification:

| Type Constant | Value | Meaning |
|--------------|-------|---------|
| `SYMBOL_GLOBAL_ID_TYPE` | 1 | Global variable |
| `SYMBOL_LOCAL_ID_TYPE` | 2 | Local variable |
| `SYMBOL_NUM_TYPE` | 3 | Numeric literal |
| `SYMBOL_REGISTER_TYPE` | 4 | CPU register (rax, rbx, etc.) |
| `SYMBOL_PSEUDO_REG_TYPE` | 5 | Pseudo-register ($pid, $tid, etc.) |
| `SYMBOL_SEMANTIC_RULE_TYPE` | 6 | Operator/function (FUNC_ADD, FUNC_POI, etc.) |
| `SYMBOL_TEMP_TYPE` | 7 | Stack temporary |
| `SYMBOL_STRING_TYPE` | 8 | String literal |

**Sources:** [hyperdbg/include/SDK/Headers/ScriptEngineCommonDefinitions.h:5-89]()

### SYMBOL_BUFFER Structure

Compiled scripts are stored as arrays of SYMBOL structures:

```c
typedef struct SYMBOL_BUFFER {
    PSYMBOL Head;           // Array of SYMBOL structs
    unsigned int Pointer;   // Current write position
    unsigned int Size;      // Total allocated size
    char* Message;          // Error message (if any)
} SYMBOL_BUFFER, *PSYMBOL_BUFFER;
```

This is the intermediate representation (IR) that `ScriptEngineExecute()` interprets.

**Sources:** [hyperdbg/include/SDK/Headers/ScriptEngineCommonDefinitions.h:22-27]()

### SCRIPT_ENGINE_GENERAL_REGISTERS

Per-core execution state for script variables:

| Field | Type | Purpose |
|-------|------|---------|
| `GlobalVariablesList[]` | `UINT64[MAX_VAR_COUNT]` | Global variables (shared across events) |
| `StackBuffer[]` | `UINT64[MAX_STACK_BUFFER_COUNT]` | Local variables and temporaries |
| `StackIndx` | `UINT64` | Current stack pointer |
| `StackBaseIndx` | `UINT64` | Current function base pointer |
| `ReturnValue` | `UINT64` | Function return value |

Access functions:
- `GetValue(GuestRegs, ActionBuffer, ScriptGeneralRegisters, Symbol, ReturnReference)` - [hyperdbg/script-eval/code/ScriptEngineEval.c:91-173]()
- `SetValue(GuestRegs, ScriptGeneralRegisters, Symbol, Value)` - [hyperdbg/script-eval/code/ScriptEngineEval.c:184-223]()

**Sources:** [hyperdbg/script-eval/code/ScriptEngineEval.c:91-223]()


---

## Execution Model

### Interpreter Loop

`ScriptEngineExecute()` interprets the `SYMBOL_BUFFER` as a stream of operators and operands:

```mermaid
graph TB
    Execute["ScriptEngineExecute()<br/>ScriptEngineEval.c:296-320"]
    
    ReadOperator["Read SYMBOL at CodeBuffer->Head[*Indx]<br/>*Indx++"]
    
    CheckType{"Operator->Type ==<br/>SEMANTIC_RULE_TYPE?"}
    
    SwitchFunc{"switch(Operator->Value)"}
    
    FuncAdd["case FUNC_ADD:<br/>SrcVal0 = GetValue(Src0)<br/>SrcVal1 = GetValue(Src1)<br/>DesVal = SrcVal0 + SrcVal1<br/>SetValue(Des, DesVal)"]
    
    FuncPoi["case FUNC_POI:<br/>SrcVal0 = GetValue(Src0)<br/>DesVal = ScriptEngineKeywordPoi(SrcVal0)<br/>SetValue(Des, DesVal)"]
    
    FuncJz["case FUNC_JZ:<br/>SrcVal0 = GetValue(Src0)<br/>if SrcVal0 == 0:<br/>  *Indx = JumpTarget"]
    
    FuncPrint["case FUNC_PRINT:<br/>SrcVal0 = GetValue(Src0)<br/>ScriptEngineFunctionPrint(SrcVal0)"]
    
    OtherFuncs["150+ other FUNC_* cases"]
    
    NextOp["Continue to next operator"]
    
    Execute --> ReadOperator
    ReadOperator --> CheckType
    CheckType -->|Yes| SwitchFunc
    CheckType -->|No| Execute
    SwitchFunc --> FuncAdd
    SwitchFunc --> FuncPoi
    SwitchFunc --> FuncJz
    SwitchFunc --> FuncPrint
    SwitchFunc --> OtherFuncs
    FuncAdd --> NextOp
    FuncPoi --> NextOp
    FuncJz --> NextOp
    FuncPrint --> NextOp
    OtherFuncs --> NextOp
    NextOp --> ReadOperator
```

Each `FUNC_*` constant corresponds to an operator or built-in function. The switch statement in `ScriptEngineExecute()` contains 150+ cases handling arithmetic, memory access, control flow, and function calls.

**Sources:** [hyperdbg/script-eval/code/ScriptEngineEval.c:296-1540]()

### Dual-Mode Operation

Scripts execute in two contexts determined by preprocessor flags:

| Flag | Context | Memory Operations | Function Calls |
|------|---------|-------------------|----------------|
| `SCRIPT_ENGINE_USER_MODE` | User-mode debugger | Direct pointer access | Standard C library |
| `SCRIPT_ENGINE_KERNEL_MODE` | VMX-root mode | `MemoryMapperReadMemorySafeOnTargetProcess()`<br/>`MemoryMapperWriteMemorySafeOnTargetProcess()` | Kernel-safe implementations |

Physical memory functions like `ScriptEngineFunctionEqPa()` use:
- `MemoryMapperReadMemorySafeByPhysicalAddress()`
- `MemoryMapperWriteMemorySafeByPhysicalAddress()`

**Sources:** [hyperdbg/script-eval/code/Functions.c:18-23](), [hyperdbg/script-eval/code/Functions.c:52-193]()

---

## Built-in Function Categories

The engine provides 100+ built-in functions defined in `Grammar.txt` with type signatures. Functions are categorized by parameter count and return type:

| Category | Signature | Examples |
|----------|-----------|----------|
| `OneOpFunc1` | `(number) → number` | `poi`, `db`, `dd`, `dw`, `dq`, `neg`, `hi`, `low`, `not` |
| `TwoOpFunc1` | `(number, number) → number` | `ed`, `eb`, `eq`, `interlocked_exchange` |
| `ThreeOpFunc1` | `(number, number, number) → number` | `interlocked_compare_exchange` |
| `OneOpFunc2` | `(number) → void` | `print`, `event_enable`, `event_disable` |
| `TwoOpFunc2` | `(number, number) → void` | `spinlock_lock_custom_wait`, `event_inject` |
| `ThreeOpFunc2` | `(number, number, number) → void` | `event_inject_error_code`, `memcpy` |
| `ZeroOpFunc1` | `() → void` | `pause`, `flush`, `event_trace_step` |
| `ZeroOpFunc2` | `() → number` | `rdtsc`, `rdtscp` |

Each function maps to a C implementation in `Functions.c`:
- Memory access: `ScriptEngineFunction{Ed,Eb,Eq}()`, `ScriptEngineKeyword{Poi,Db,Dd,Dw,Dq}()`
- Physical memory: `ScriptEngineFunction{Ed,Eb,Eq}Pa()`, `ScriptEngineKeyword{Poi,Db,Dd,Dw,Dq}Pa()`
- Control flow: `ScriptEngineFunctionPrint()`, `ScriptEngineFunctionPause()`
- Event control: `ScriptEngineFunctionEventEnable()`, `ScriptEngineFunctionEventDisable()`
- Atomic operations: `ScriptEngineFunctionInterlocked{Exchange,Increment,Decrement,CompareExchange}()`

See [Built-in Functions](#6.4) for complete reference.

**Sources:** [hyperdbg/script-engine/python/Grammar.txt:1-44](), [hyperdbg/script-eval/code/Functions.c:39-1067]()

---

## Semantic Rules (FUNC_* Constants)

The Python generator creates constants for each semantic action:

```c
#define FUNC_UNDEFINED 0
#define FUNC_INC 1          // Increment operator (++)
#define FUNC_DEC 2          // Decrement operator (--)
#define FUNC_OR 4           // Bitwise OR (|)
#define FUNC_XOR 5          // Bitwise XOR (^)
#define FUNC_AND 6          // Bitwise AND (&)
#define FUNC_ADD 9          // Addition (+)
#define FUNC_SUB 10         // Subtraction (-)
#define FUNC_MUL 11         // Multiplication (*)
#define FUNC_DIV 12         // Division (/)
#define FUNC_MOD 13         // Modulo (%)
#define FUNC_JZ 20          // Jump if zero (conditional)
#define FUNC_JNZ 21         // Jump if not zero
#define FUNC_MOV 22         // Move/assignment
#define FUNC_PRINT 35       // print() function
#define FUNC_POI 51         // poi() - read QWORD
#define FUNC_DB 52          // db() - read BYTE
#define FUNC_ED 61          // ed() - write DWORD
// ... 150+ more constants
```

The parser generates `SYMBOL` structures with `Type = SYMBOL_SEMANTIC_RULE_TYPE` and `Value = FUNC_*` constant. The interpreter's switch statement dispatches based on these values.

Mapping table is defined in `SemanticRulesMapList[]` array generated by `ll1_parser.py`.

**Sources:** [hyperdbg/include/SDK/Headers/ScriptEngineCommonDefinitions.h:97-247](), [hyperdbg/script-eval/code/ScriptEngineEval.c:332-1540]()

---

## Variable Storage Model

Scripts access variables through `GetValue()` and `SetValue()` functions that resolve symbols to storage locations:

### Storage Hierarchy

```mermaid
graph TB
    subgraph GuestContext["Guest CPU Context"]
        GuestRegs["GUEST_REGS*<br/>RAX, RBX, RCX, RDX, etc.<br/>Passed from VM-exit"]
    end
    
    subgraph ScriptContext["Script Execution Context"]
        GlobalVars["GlobalVariablesList[MAX_VAR_COUNT]<br/>SYMBOL_GLOBAL_ID_TYPE<br/>Persistent across events"]
        StackBuf["StackBuffer[MAX_STACK_BUFFER_COUNT]<br/>SYMBOL_TEMP_TYPE<br/>SYMBOL_FUNCTION_PARAMETER_ID_TYPE<br/>Function locals and parameters"]
        StackIndx["StackIndx<br/>Current stack pointer"]
        StackBase["StackBaseIndx<br/>Current function base"]
        RetVal["ReturnValue<br/>Function return value"]
    end
    
    subgraph Symbols["Symbol Resolution"]
        GetVal["GetValue(Symbol)<br/>Returns UINT64"]
        SetVal["SetValue(Symbol, Value)<br/>Writes UINT64"]
    end
    
    GetVal -.->|SYMBOL_REGISTER_TYPE| GuestRegs
    SetVal -.->|SYMBOL_REGISTER_TYPE| GuestRegs
    GetVal -.->|SYMBOL_GLOBAL_ID_TYPE| GlobalVars
    SetVal -.->|SYMBOL_GLOBAL_ID_TYPE| GlobalVars
    GetVal -.->|SYMBOL_TEMP_TYPE| StackBuf
    SetVal -.->|SYMBOL_TEMP_TYPE| StackBuf
    GetVal -.->|SYMBOL_RETURN_VALUE_TYPE| RetVal
    SetVal -.->|SYMBOL_RETURN_VALUE_TYPE| RetVal
```

**Sources:** [hyperdbg/script-eval/code/ScriptEngineEval.c:91-223]()

### Variable Scoping

| Symbol Type | Scope | Storage Location | Example |
|------------|-------|------------------|---------|
| `SYMBOL_GLOBAL_ID_TYPE` | Global (event-persistent) | `GlobalVariablesList[Symbol->Value]` | `int g = 5;` |
| `SYMBOL_LOCAL_ID_TYPE` → `SYMBOL_TEMP_TYPE` | Function-local | `StackBuffer[StackBaseIndx + Symbol->Value]` | `int x = 10;` |
| `SYMBOL_FUNCTION_PARAMETER_ID_TYPE` | Function parameter | `StackBuffer[StackBaseIndx - 3 - Symbol->Value]` | `void f(int a, int b)` |
| `SYMBOL_REGISTER_TYPE` | CPU state | `GuestRegs->rax`, `GuestRegs->rbx`, etc. | `rax = 0x1000;` |
| `SYMBOL_PSEUDO_REG_TYPE` | Dynamic queries | Computed per access | `$pid`, `$tid`, `$core` |

See [Registers, Pseudo-Registers, and Variables](#6.5) for detailed variable system documentation.

**Sources:** [hyperdbg/script-eval/code/ScriptEngineEval.c:92-173]()

---

## Event System Integration

Scripts operate within the event system's `ACTION_BUFFER` context:

```c
typedef struct ACTION_BUFFER {
    long long unsigned Tag;                 // Event tag
    long long unsigned CurrentAction;       // Pointer to DEBUGGER_EVENT_ACTION
    char ImmediatelySendTheResults;         // Immediate vs buffered logging
    long long unsigned Context;             // User-defined context value
    char CallingStage;                      // VMM_CALLBACK_CALLING_STAGE_*
} ACTION_BUFFER, *PACTION_BUFFER;
```

### Condition vs Action Scripts

Events associate scripts with two execution points:

**Condition Scripts:**
- Parsed via `ScriptEngineBooleanExpresssionParse()` using LALR(1) grammar
- Must evaluate to boolean (`TRUE`/`FALSE`)
- Executed before event actions to determine if event should trigger
- Uses `BOOLEAN_EXPRESSION` non-terminal from [hyperdbg/script-engine/python/Boolean_Expression_Grammar.txt:30-132]()

**Action Scripts:**
- Parsed via `ScriptEngineParse()` using LL(1) grammar
- Can contain statements, function calls, control flow
- Executed after event triggers (if condition passes)
- Can call `event_sc(0)` to short-circuit remaining event actions

See [Event Architecture](#5.1) for event calling stages and script integration details.

**Sources:** [hyperdbg/include/SDK/Headers/ScriptEngineCommonDefinitions.h:35-41](), [hyperdbg/script-engine/code/script-engine.c:422-450](), [hyperdbg/script-engine/python/Boolean_Expression_Grammar.txt:30-60]()

---

## Hardware Debugger (hwdbg) Script Support

The script engine generates definitions for FPGA-based hardware debugging:

```scala
// Generated in script_definitions.scala
class HwdbgShortSymbol(scriptVariableLength: Int) extends Bundle {
    val Type = UInt(scriptVariableLength.W)
    val Value = UInt(scriptVariableLength.W)
}

object ScriptEvalFunc {
    object ScriptOperators extends ChiselEnum {
        val sFuncUndefined, sFuncInc, sFuncDec, ...
    }
}
```

This allows the same script semantics to execute on hardware for ultra-low-latency debugging.

**Sources:** [hyperdbg/script-engine/python/generator.py:53-103](), [hwdbg/src/main/scala/hwdbg/script/script_definitions.scala:1-50]()

---

