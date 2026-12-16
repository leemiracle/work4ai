<!-- source: DeepWiki mcp.deepwiki.com · repo nim-lang/Nim · extra page Virtual Machine · fetched 2026-11-17 -->

# Virtual Machine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/jsgen.nim](compiler/jsgen.nim)
- [compiler/semfold.nim](compiler/semfold.nim)
- [compiler/vm.nim](compiler/vm.nim)
- [compiler/vmdef.nim](compiler/vmdef.nim)
- [compiler/vmgen.nim](compiler/vmgen.nim)
- [lib/core/macros.nim](lib/core/macros.nim)
- [lib/system/jssys.nim](lib/system/jssys.nim)
- [tests/generics/taliashijack.nim](tests/generics/taliashijack.nim)
- [tests/pragmas/tcustom_pragma.nim](tests/pragmas/tcustom_pragma.nim)
- [tests/vm/ttypedesc.nim](tests/vm/ttypedesc.nim)
- [tests/vm/tvmmisc.nim](tests/vm/tvmmisc.nim)

</details>



## Overview

The Nim VM is a register-based virtual machine that executes Nim code at compile time. It enables compile-time function evaluation (`static` blocks), macro execution, and constant folding. The VM operates on a transformed AST and generates bytecode that is interpreted during compilation rather than producing native machine code or JavaScript.

For information about runtime code generation backends (C/C++ and JavaScript), see [Code Generation](#2.5). For information about macro expansion and compile-time metaprogramming APIs, see [Generic Instantiation](#2.3.3).

**Sources**: [compiler/vm.nim:1-12](), [compiler/vmdef.nim:1-11](), Diagram 1, Diagram 4

## Architecture Overview

```mermaid
graph TB
    subgraph "Input: Transformed AST"
        AST["Transformed AST<br/>PNode with types<br/>Destructors injected"]
    end
    
    subgraph "Bytecode Generation (vmgen.nim)"
        Gen["genProc<br/>Main entry point"]
        Emit["Instruction Emission<br/>gABC, gABx, gABI"]
        RegAlloc["Register Allocation<br/>getTemp, freeTemp<br/>getTempRange"]
        
        Gen --> Emit
        Gen --> RegAlloc
    end
    
    subgraph "Bytecode Structure"
        Code["c.code: seq[TInstr]<br/>1-3 int32s per instruction"]
        Debug["c.debug: seq[TLineInfo]<br/>Line info per instruction"]
        Constants["c.constants: PNode<br/>Constant pool"]
        Types["c.types: seq[PType]<br/>Type table"]
        
        Code -.references.-> Constants
        Code -.references.-> Types
        Debug -.parallel to.-> Code
    end
    
    subgraph "Bytecode Execution (vm.nim)"
        Execute["rawExecute<br/>Main interpreter loop"]
        Regs["regs: seq[TFullReg]<br/>Register file"]
        Stack["tos: PStackFrame<br/>Call stack"]
        
        Execute --> Regs
        Execute --> Stack
    end
    
    subgraph "Register Types (TFullReg)"
        RKInt["rkInt: BiggestInt"]
        RKFloat["rkFloat: BiggestFloat"]
        RKNode["rkNode: PNode"]
        RKAddr["rkRegisterAddr<br/>rkNodeAddr"]
    end
    
    AST --> Gen
    Emit --> Code
    Code --> Execute
    Constants --> Execute
    Types --> Execute
    
    Regs -.contains.-> RKInt
    Regs -.contains.-> RKFloat
    Regs -.contains.-> RKNode
    Regs -.contains.-> RKAddr
```

The VM uses a **register-based architecture** where each instruction operates on virtual registers rather than a stack. An instruction is encoded as 1-3 `int32` values in memory (`TInstr`), with the first `int32` containing the opcode and up to three register operands.

**Sources**: [compiler/vmdef.nim:17-50](), [compiler/vm.nim:553-589](), [compiler/vmgen.nim:1-11]()

## Instruction Format

```mermaid
graph LR
    subgraph "TInstr Encoding (64-bit)"
        Opcode["Opcode<br/>8 bits<br/>regOBits=8"]
        RegA["Register A<br/>16 bits<br/>regABits=16"]
        RegB["Register B<br/>16 bits<br/>regBBits=16"]
        RegC["Register C<br/>16 bits<br/>regCBits=16"]
    end
    
    subgraph "Alternative: ABx Format"
        OpcodeABx["Opcode<br/>8 bits"]
        RegAABx["Register A<br/>16 bits"]
        Bx["Extended Operand Bx<br/>24 bits<br/>regBxBits=24"]
    end
    
    Opcode --> RegA
    RegA --> RegB
    RegB --> RegC
    
    OpcodeABx --> RegAABx
    RegAABx --> Bx
```

Instructions use either **ABC format** (opcode + 3 register operands) or **ABx format** (opcode + register A + extended operand Bx). The Bx operand is used for larger immediates, jump offsets, and indices into the constants/types tables.

**Instruction encoding details**:
- `TInstrType` is a `uint64` that packs all fields
- Register indices are in range `[0..regAMask]` where `regAMask = 65535`
- Bx operands use excess-K encoding with `wordExcess = 1 shl 23` to represent negative offsets
- Jump instructions use `regBxMin = -8388607` to `regBxMax = 8388606`

**Sources**: [compiler/vmdef.nim:17-45](), [compiler/vmgen.nim:120-166]()

## Bytecode Generation (vmgen.nim)

### Main Entry Point

The `genProc` function is the primary entry point for converting a typed AST into VM bytecode:

```mermaid
graph TB
    GenProc["genProc(c: PCtx, s: PSym): int<br/>Returns starting PC"]
    
    Setup["Setup PProc context<br/>Initialize register info"]
    GenBody["gen(c, body, dest)<br/>Generate bytecode for body"]
    GenRet["gABC(opcRet)<br/>Emit return instruction"]
    
    GenProc --> Setup
    Setup --> GenBody
    GenBody --> GenRet
    
    subgraph "Register Management"
        GetTemp["getTemp(c: PCtx, typ: PType): TRegister<br/>Allocate temporary register"]
        FreeTemp["freeTemp(c: PCtx, r: TRegister)<br/>Mark register as free"]
        GetRange["getTempRange(c: PCtx, n: int): TRegister<br/>Allocate consecutive registers"]
    end
    
    GenBody --> GetTemp
    GenBody --> FreeTemp
    GenBody --> GetRange
```

**Sources**: [compiler/vmgen.nim:483-486](), [compiler/vmgen.nim:234-253](), [compiler/vmgen.nim:254-276]()

### Instruction Emission Helpers

Three key functions emit different instruction formats:

| Function | Format | Purpose | Example |
|----------|--------|---------|---------|
| `gABC(c, opc, a, b, c)` | ABC | Three-register operations | `opcAddInt ra, rb, rc` |
| `gABx(c, opc, a, bx)` | ABx | Load constants, jumps | `opcLdConst ra, constIdx` |
| `gABI(c, opc, a, b, imm)` | ABI | Immediate operations | `opcAddImmInt ra, rb, 5` |

The `gABx` function handles:
- **Jump instructions**: `opcJmp`, `opcFJmp`, `opcTJmp`, `opcJmpBack`
- **Constant loading**: `opcLdConst`, `opcAsgnConst`
- **Type operations**: `opcExcept`, `opcSetType`
- **Branch tables**: `opcBranch` for `case` statements

**Sources**: [compiler/vmgen.nim:120-166]()

### Register Allocation Strategy

The VM reuses registers aggressively to minimize memory usage:

```mermaid
graph TB
    AllocReq["Register Allocation Request<br/>getTemp(c, typ)"]
    
    SlotKind["Determine TSlotKind<br/>slotTempInt/Float/Str/Complex"]
    
    SearchFree["Search for free register<br/>of matching kind"]
    
    ReuseHigh{{"Register pressure<br/>>= HighRegisterPressure (40)?"}}
    
    SearchAny["Search for any<br/>free register"]
    
    Allocate["Allocate new register<br/>Extend regInfo array"]
    
    AllocReq --> SlotKind
    SlotKind --> SearchFree
    SearchFree --> ReuseHigh
    ReuseHigh -->|Yes| SearchAny
    ReuseHigh -->|No| Allocate
    SearchAny --> Allocate
    
    subgraph "TSlotKind Categories"
        Fixed["slotFixedVar/Let<br/>Named variables"]
        Temp["slotTempInt/Float/Str<br/>Temporary values"]
        Complex["slotTempComplex<br/>Complex types (node field)"]
    end
```

When register pressure is high (`>= 40` registers in use), the allocator becomes more aggressive and reuses any available slot regardless of type. This prevents exceeding the register limit of 65535.

**Sources**: [compiler/vmgen.nim:192-233](), [compiler/vmgen.nim:254-273]()

### Control Flow Generation

**While loops**:
```mermaid
graph TB
    Lab1["Label L1<br/>genLabel()"]
    Cond["Generate condition<br/>gen(n[0], tmp)"]
    FJmp["opcFJmp tmp, L2<br/>xjmp(opcFJmp, tmp)"]
    Body["Generate body<br/>gen(n[1])"]
    JmpBack["opcJmpBack L1<br/>jmpBack(n, lab1)"]
    Lab2["Label L2<br/>patch(lab2)"]
    
    Lab1 --> Cond
    Cond --> FJmp
    FJmp --> Body
    Body --> JmpBack
    JmpBack --> Lab1
    FJmp -.jump if false.-> Lab2
```

**Try-except-finally**:
```mermaid
graph TB
    Try["opcTry, jump to exception handler<br/>xjmp(n, opcTry, 0)"]
    Body["Generate try body<br/>gen(n[0], dest)"]
    JmpFin["opcJmp to finally<br/>xjmp(n, opcJmp, 0)"]
    
    ExceptChain["Exception handler chain"]
    Except1["opcExcept, end label<br/>xjmp(it, opcExcept, 0)"]
    TypeCheck["opcExcept for each type<br/>gABx(opcExcept, 0, typeIdx)"]
    Handler["Exception handler body"]
    
    Finally["opcFinally<br/>gABx(fin, opcFinally, 0, 0)"]
    FinBody["Finally body<br/>gen(fin[0])"]
    FinEnd["opcFinallyEnd<br/>gABx(fin, opcFinallyEnd, 0, 0)"]
    
    Try --> Body
    Body --> JmpFin
    Try -.on exception.-> ExceptChain
    ExceptChain --> Except1
    Except1 --> TypeCheck
    TypeCheck --> Handler
    JmpFin --> Finally
    Finally --> FinBody
    FinBody --> FinEnd
```

The `opcTry` instruction pushes a safepoint onto the stack. When an exception is raised, `findExceptionHandler` walks the safepoint chain to find matching `opcExcept` handlers or `opcFinally` blocks.

**Sources**: [compiler/vmgen.nim:326-352](), [compiler/vmgen.nim:552-596]()

## Bytecode Execution (vm.nim)

### The rawExecute Loop

The core interpreter is the `rawExecute` function, which implements a **fetch-decode-execute** cycle:

```mermaid
graph TB
    Entry["rawExecute(c: PCtx, start: int, tos: PStackFrame)"]
    
    Init["Initialize<br/>pc = start<br/>regs = tos.slots"]
    
    Loop["Main loop:<br/>while true"]
    
    Fetch["Fetch instruction<br/>instr = c.code[pc]<br/>ra = instr.regA"]
    
    Decode["Decode opcode<br/>case instr.opcode"]
    
    Execute["Execute operation<br/>Read rb, rc operands<br/>Perform operation<br/>Write to ra"]
    
    PC["Increment pc"]
    
    Special{{"Special opcodes?"}}
    
    Exit["Return or Exception"]
    
    Entry --> Init
    Init --> Loop
    Loop --> Fetch
    Fetch --> Decode
    Decode --> Execute
    Execute --> Special
    Special -->|Normal| PC
    Special -->|opcRet/opcEof| Exit
    Special -->|opcJmp*| Loop
    PC --> Loop
```

The loop continues until an `opcRet` or `opcEof` instruction is encountered. Jump instructions modify `pc` directly instead of incrementing.

**Sources**: [compiler/vm.nim:553-1616]()

### Register File (TFullReg)

Each register is a `TFullReg` discriminated union that can hold different value types:

```mermaid
graph TB
    TFullReg["TFullReg<br/>kind: TRegisterKind"]
    
    RkNone["rkNone<br/>Empty/uninitialized"]
    RkInt["rkInt<br/>intVal: BiggestInt<br/>Integers, bools, chars, enums"]
    RkFloat["rkFloat<br/>floatVal: BiggestFloat<br/>Floating point values"]
    RkNode["rkNode<br/>node: PNode<br/>Strings, seqs, objects, complex types"]
    RkRegAddr["rkRegisterAddr<br/>regAddr: ptr TFullReg<br/>Address of another register"]
    RkNodeAddr["rkNodeAddr<br/>nodeAddr: ptr PNode<br/>Address of AST node field"]
    
    TFullReg --> RkNone
    TFullReg --> RkInt
    TFullReg --> RkFloat
    TFullReg --> RkNode
    TFullReg --> RkRegAddr
    TFullReg --> RkNodeAddr
```

The VM uses **value semantics** for simple types (`rkInt`, `rkFloat`) and **reference semantics** for complex types (`rkNode`). The `rkRegisterAddr` and `rkNodeAddr` kinds support address-of operations for `var` parameters and pointer manipulation.

**Sources**: [compiler/vmdef.nim:221-232](), [compiler/vm.nim:93-128]()

### Key Operation Categories

**Arithmetic Operations** (`opcAddInt`, `opcSubInt`, `opcMulInt`, etc.):
```
opcAddInt ra, rb, rc  # regs[ra].intVal = regs[rb].intVal + regs[rc].intVal
opcAddFloat ra, rb, rc  # regs[ra].floatVal = regs[rb].floatVal + regs[rc].floatVal
```

**Load/Store Operations**:
```
opcLdArr ra, rb, rc    # regs[ra] = regs[rb].node[regs[rc].intVal]
opcWrArr ra, rb, rc    # regs[ra].node[regs[rb].intVal] = regs[rc]
opcLdObj ra, rb, field # regs[ra] = regs[rb].node.sons[field]
opcWrObj ra, field, rc # regs[ra].node.sons[field] = regs[rc]
```

**String/Sequence Operations**:
```
opcLenSeq ra, rb       # regs[ra].intVal = regs[rb].node.len
opcSetLenSeq ra, rb    # setLen(regs[ra].node, regs[rb].intVal)
opcConcatStr ra, rb, rc # regs[ra].node.strVal = regs[rb].strVal & regs[rc].strVal
```

**Control Flow**:
```
opcFJmp ra, offset     # if regs[ra].intVal == 0: pc += offset
opcJmp offset          # pc += offset
opcJmpBack offset      # pc += offset (with loop iteration check)
```

**Sources**: [compiler/vmdef.nim:52-186](), [compiler/vm.nim:613-1450]()

## Exception Handling

The VM implements exception handling using a **safepoint chain**:

```mermaid
graph TB
    subgraph "PStackFrame"
        Frame["tos: PStackFrame<br/>Current call frame"]
        SafePoints["safePoints: seq[int]<br/>Stack of exception handlers"]
    end
    
    subgraph "Exception Flow"
        Try["opcTry instruction<br/>pushSafePoint(f, pc)"]
        
        Raise["Exception raised<br/>opcRaise or VM error"]
        
        Find["findExceptionHandler(c, f, exc)<br/>Walk safepoint chain"]
        
        Match{{"Handler matches<br/>exception type?"}}
        
        Handler["Jump to exception handler<br/>ExceptionGotoHandler"]
        
        Finally["Execute finally block<br/>ExceptionGotoFinally"]
        
        Unhandled["Unhandled exception<br/>ExceptionGotoUnhandled<br/>bailOut()"]
    end
    
    Try --> SafePoints
    Raise --> Find
    Find --> Match
    Match -->|Yes| Handler
    Match -->|No, has finally| Finally
    Match -->|No, no finally| Unhandled
    Finally --> Unhandled
    
    Handler -.pops.-> SafePoints
    Finally -.pops.-> SafePoints
```

Exception handler structure in bytecode:
1. `opcTry` instruction marks the start and stores the handler offset
2. Exception handler chain consists of:
   - `opcExcept` with end-of-block offset
   - One or more `opcExcept` instructions with type indices
   - Handler body code
3. Optional `opcFinally` block executes regardless of exception
4. `opcFinallyEnd` marks completion

**Sources**: [compiler/vm.nim:283-382](), [compiler/vmgen.nim:552-596]()

## Macro Execution and Compile-Time Evaluation

### Static Block Evaluation

When the compiler encounters a `static` block or needs to evaluate a constant expression, it:

1. **Generates bytecode** for the expression via `vmgen.genProc`
2. **Executes** the bytecode via `vm.rawExecute`
3. **Extracts** the result from register 0 and converts back to AST

```mermaid
graph LR
    Static["static:<br/>  let x = 2 + 3"]
    
    AST["AST: nkStaticStmt<br/>nkLetSection"]
    
    VMGen["vmgen.genProc<br/>Generate bytecode"]
    
    Bytecode["Bytecode:<br/>opcLdImmInt r0, 2<br/>opcLdImmInt r1, 3<br/>opcAddInt r0, r0, r1<br/>opcRet"]
    
    Execute["vm.rawExecute<br/>Execute bytecode"]
    
    Result["Result: r0.intVal = 5<br/>Convert to nkIntLit"]
    
    Static --> AST
    AST --> VMGen
    VMGen --> Bytecode
    Bytecode --> Execute
    Execute --> Result
```

**Sources**: [compiler/vm.nim:1-12](), [compiler/semfold.nim:57-61]()

### Macro Execution

Macros receive their AST arguments as `NimNode` values (represented as `PNode` internally). The macro body executes in the VM with access to special **macro API opcodes**:

| Opcode Category | Examples | Purpose |
|----------------|----------|---------|
| AST construction | `opcNNewNimNode`, `opcNCopyNimNode` | Create new AST nodes |
| AST manipulation | `opcNAdd`, `opcNDel`, `opcNSetChild` | Modify AST structure |
| AST inspection | `opcNKind`, `opcNIntVal`, `opcNStrVal` | Read node properties |
| Symbol operations | `opcNBindSym`, `opcGenSym` | Symbol binding |
| Type operations | `opcNGetType`, `opcNGetSize` | Type introspection |
| Code generation | `opcParseExprToAst`, `opcParseStmtToAst` | Parse string to AST |

**Example macro execution flow**:
```mermaid
graph TB
    Call["Macro invocation<br/>myMacro(arg1, arg2)"]
    
    Setup["Setup VM context<br/>c.mode = emStaticExpr"]
    
    Args["Pass arguments as PNode<br/>Store in registers"]
    
    Execute["Execute macro body<br/>VM interprets bytecode"]
    
    MacroOps["Macro API operations<br/>opcNAdd, opcNNewNimNode, etc."]
    
    Result["Return result AST<br/>from register 0"]
    
    Insert["Insert result into<br/>calling code"]
    
    Call --> Setup
    Setup --> Args
    Args --> Execute
    Execute --> MacroOps
    MacroOps --> Execute
    Execute --> Result
    Result --> Insert
```

**Sources**: [compiler/vm.nim:1452-1616](), [lib/core/macros.nim:1-30](), [compiler/vmdef.nim:116-149]()

## VM Context and State

The `PCtx` object maintains all VM state during compilation:

```mermaid
graph TB
    PCtx["PCtx (VM Context)"]
    
    subgraph "Bytecode Storage"
        Code["code: seq[TInstr]<br/>Generated instructions"]
        Debug["debug: seq[TLineInfo]<br/>Source locations"]
        Constants["constants: PNode<br/>Constant pool"]
        Types["types: seq[PType]<br/>Type information"]
    end
    
    subgraph "Execution State"
        CallDepth["callDepth: int<br/>Recursion depth"]
        LoopIter["loopIterations: int<br/>Infinite loop detection"]
        Exception["currentExceptionA/B: PNode<br/>Active exception"]
        ExInstr["exceptionInstr: int<br/>Instruction that raised"]
    end
    
    subgraph "Compilation Context"
        Module["module: PSym<br/>Current module"]
        Proc["prc: PProc<br/>Current procedure context"]
        Mode["mode: TEvalMode<br/>emConst/emStaticExpr/etc"]
        Features["features: TSandboxFlags<br/>Allowed operations"]
    end
    
    subgraph "Global State"
        Globals["globals: PNode<br/>Global variables"]
        Callbacks["callbacks: seq[VmCallback]<br/>FFI callbacks"]
        ErrorFlag["errorFlag: string<br/>Error state"]
    end
    
    PCtx --> Code
    PCtx --> Debug
    PCtx --> Constants
    PCtx --> Types
    PCtx --> CallDepth
    PCtx --> LoopIter
    PCtx --> Exception
    PCtx --> ExInstr
    PCtx --> Module
    PCtx --> Proc
    PCtx --> Mode
    PCtx --> Features
    PCtx --> Globals
    PCtx --> Callbacks
    PCtx --> ErrorFlag
```

**TEvalMode** determines why the VM is evaluating code:
- `emRepl`: REPL mode evaluation
- `emConst`: Const expression evaluation (strict spec compliance)
- `emOptimize`: Optimization/constant folding
- `emStaticExpr`: Explicit `static` context
- `emStaticStmt`: `static` statement

**TSandboxFlags** control what operations are permitted:
- `allowCast`: Allow unsafe `cast` operations
- `allowInfiniteLoops`: Disable loop iteration limit
- `allowInfiniteRecursion`: Disable recursion depth limit

**Sources**: [compiler/vmdef.nim:245-278](), [compiler/vmdef.nim:192-205]()

## Performance Characteristics

### Register Allocation Overhead

The VM tracks register usage in `c.prc.regInfo`:
- Each entry is `tuple[inUse: bool, kind: TSlotKind]`
- Linear scan for free registers when pressure is low
- Aggressive reuse when `>= 40` registers allocated
- Maximum 65,535 registers per procedure

### Instruction Decoding

The VM uses a simple `case` statement for dispatch rather than computed goto. Each iteration:
1. Fetches instruction: `instr = c.code[pc]`
2. Extracts opcode: `instr.opcode`
3. Decodes operands: `ra = instr.regA`, `rb = instr.regB`, etc.
4. Executes operation
5. Increments `pc` (unless jump)

When `traceCode` is enabled, additional debugging output is generated per instruction.

### Stack Frame Allocation

Call frames (`PStackFrame`) are allocated per function call and contain:
- Register file: `slots: seq[TFullReg]`
- Safepoint chain: `safePoints: seq[int]`
- Return address: `comesFrom: int`
- Procedure symbol: `prc: PSym`

**Sources**: [compiler/vm.nim:553-589](), [compiler/vmgen.nim:212-233]()

## Integration with Compilation Pipeline

```mermaid
graph TB
    subgraph "Semantic Analysis"
        Typed["Typed AST<br/>Types resolved<br/>Overloads selected"]
    end
    
    subgraph "AST Transformation"
        Lambda["Lambda lifting<br/>Closure conversion"]
        Destruct["Destructor injection<br/>ARC/ORC operations"]
        Transformed["Fully transformed AST"]
    end
    
    subgraph "VM Bytecode Generation"
        VMCheck{{"Needs VM execution?"}}
        VMGen["vmgen.genProc<br/>Generate bytecode"]
        VMExec["vm.rawExecute<br/>Execute at compile-time"]
        Result["Result AST node"]
    end
    
    subgraph "Backend Code Generation"
        CGen["C backend<br/>cgen.nim"]
        JSGen["JavaScript backend<br/>jsgen.nim"]
    end
    
    Typed --> Lambda
    Lambda --> Destruct
    Destruct --> Transformed
    
    Transformed --> VMCheck
    VMCheck -->|static/const/macro| VMGen
    VMGen --> VMExec
    VMExec --> Result
    
    Result --> CGen
    Result --> JSGen
    Transformed --> CGen
    Transformed --> JSGen
```

The VM integrates at multiple points:
1. **Constant folding** during semantic analysis (`semfold.nim` calls `getConstExpr`)
2. **Static evaluation** after type checking but before backend code gen
3. **Macro expansion** during semantic analysis when macro calls are encountered

**Sources**: Diagram 1, Diagram 2, [compiler/semfold.nim:57-61](), [compiler/vm.nim:483-486]()

## Limitations and Constraints

### Resource Limits

- **Max call depth**: Configurable via `--maxCallDepthVM` (default varies)
- **Max loop iterations**: Configurable via `--maxLoopIterationsVM` (prevents infinite loops)
- **Max registers**: 65,535 per procedure (hardware limit from 16-bit register field)

### Unsupported Operations

The VM cannot execute:
- Direct memory allocation via `alloc`/`dealloc`
- Raw pointer arithmetic beyond basic `cast`
- Inline assembly
- Foreign function interface (FFI) calls (unless wrapped in callbacks)
- Platform-specific syscalls

### Error Handling

When limits are exceeded or unsupported operations are attempted:
- `errTooManyIterations`: Loop iteration limit exceeded
- `errCallDepthExceeded`: Recursion depth limit exceeded
- `errNilAccess`: Attempted to dereference nil
- `stackTrace`: Generates compile-time stack trace via `stackTraceAux`

**Sources**: [compiler/vm.nim:512-521](), [compiler/vm.nim:35-88](), [compiler/vmgen.nim:228-230]()

---

