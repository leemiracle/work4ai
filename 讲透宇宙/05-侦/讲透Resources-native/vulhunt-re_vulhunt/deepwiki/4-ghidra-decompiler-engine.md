<!-- source: DeepWiki mcp.deepwiki.com · repo vulhunt-re/vulhunt · page 4 Ghidra Decompiler Engine · fetched 2026-11-16 -->

# Ghidra Decompiler Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bias-core/cxx/decompiler/ghidra/decompile/emulate.cc](bias-core/cxx/decompiler/ghidra/decompile/emulate.cc)
- [bias-core/cxx/decompiler/ghidra/decompile/emulate.hh](bias-core/cxx/decompiler/ghidra/decompile/emulate.hh)
- [bias-core/cxx/decompiler/ghidra/decompile/flow.cc](bias-core/cxx/decompiler/ghidra/decompile/flow.cc)
- [bias-core/cxx/decompiler/ghidra/decompile/funcdata_block.cc](bias-core/cxx/decompiler/ghidra/decompile/funcdata_block.cc)
- [bias-core/cxx/decompiler/ghidra/decompile/funcdata_op.cc](bias-core/cxx/decompiler/ghidra/decompile/funcdata_op.cc)
- [bias-core/cxx/decompiler/ghidra/decompile/funcdata_varnode.cc](bias-core/cxx/decompiler/ghidra/decompile/funcdata_varnode.cc)
- [bias-core/cxx/decompiler/ghidra/decompile/graph.cc](bias-core/cxx/decompiler/ghidra/decompile/graph.cc)
- [bias-core/cxx/decompiler/ghidra/decompile/options.cc](bias-core/cxx/decompiler/ghidra/decompile/options.cc)
- [bias-core/cxx/decompiler/ghidra/decompile/printjava.cc](bias-core/cxx/decompiler/ghidra/decompile/printjava.cc)
- [bias-core/cxx/decompiler/ghidra/decompile/printlanguage.cc](bias-core/cxx/decompiler/ghidra/decompile/printlanguage.cc)
- [bias-core/cxx/decompiler/ghidra/decompile/slghsymbol.cc](bias-core/cxx/decompiler/ghidra/decompile/slghsymbol.cc)
- [bias-core/cxx/decompiler/ghidra/decompile/translate.cc](bias-core/cxx/decompiler/ghidra/decompile/translate.cc)

</details>



## Purpose and Scope

The Ghidra Decompiler Engine is a C++ implementation providing binary-to-source translation capabilities within the VulHunt analysis system. This engine translates machine instructions into P-code intermediate representation (IR), performs control-flow and data-flow analysis, and generates decompiled source code. The engine is embedded within the `bias-core` Rust framework (see [Project and ICFG Construction](#5.1)) and interfaces with higher-level analysis components.

This page covers the core decompilation engine implementation in C++. For information about the Rust analysis framework that uses this engine, see [Rust Analysis Framework](#5). For P-code IR semantics and transformations, see [P-code IR and Semantics](#4.1).

## Architecture Overview

The Ghidra decompiler implements a multi-stage pipeline that transforms binary instructions into structured high-level code:

```mermaid
graph TB
    subgraph Input["Input Layer"]
        Binary["Binary Instructions<br/>(Machine Code)"]
        Sleigh["Sleigh Specifications<br/>(.slaspec files)"]
    end
    
    subgraph Translation["Translation Layer"]
        Translate["Translate Class<br/>oneInstruction()"]
        Emitter["PcodeEmit<br/>IR Generation"]
    end
    
    subgraph IR["P-code IR Layer"]
        PcodeOpBank["PcodeOpBank<br/>Operation Storage"]
        VarnodeBank["VarnodeBank<br/>Variable Storage"]
        Funcdata["Funcdata<br/>Function Container"]
    end
    
    subgraph Analysis["Analysis Layer"]
        FlowInfo["FlowInfo<br/>Control Flow Tracing"]
        BlockGraph["BlockGraph<br/>CFG Structure"]
        Heritage["Heritage<br/>SSA Construction"]
    end
    
    subgraph Output["Output Layer"]
        PrintLanguage["PrintLanguage<br/>Code Formatting"]
        EmitPrettyPrint["EmitPrettyPrint<br/>Token Emission"]
        Decompiled["Decompiled Code"]
    end
    
    Binary --> Translate
    Sleigh --> Translate
    Translate --> Emitter
    Emitter --> PcodeOpBank
    Emitter --> VarnodeBank
    PcodeOpBank --> Funcdata
    VarnodeBank --> Funcdata
    Funcdata --> FlowInfo
    FlowInfo --> BlockGraph
    BlockGraph --> Heritage
    Heritage --> PrintLanguage
    PrintLanguage --> EmitPrettyPrint
    EmitPrettyPrint --> Decompiled
```

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/translate.cc:407-425](), [bias-core/cxx/decompiler/ghidra/decompile/flow.cc:20-76](), [bias-core/cxx/decompiler/ghidra/decompile/funcdata_op.cc:1-50]()

## Core Data Structures

### Funcdata Container

The `Funcdata` class is the central container for all decompilation data for a single function. It owns and coordinates all analysis components:

```mermaid
graph TB
    Funcdata["Funcdata<br/>Main Function Container"]
    
    subgraph Storage["Storage Banks"]
        VarnodeBank["VarnodeBank<br/>vbank member"]
        PcodeOpBank["PcodeOpBank<br/>obank member"]
    end
    
    subgraph CFG["Control Flow"]
        BlockGraph["BlockGraph<br/>bblocks member"]
        JumpTables["vector&lt;JumpTable*&gt;<br/>jumpvec member"]
    end
    
    subgraph Symbols["Symbol Management"]
        ScopeLocal["ScopeLocal<br/>localmap member"]
        HighVariables["HighVariable Objects"]
    end
    
    subgraph Analysis["Analysis State"]
        Heritage["Heritage<br/>heritage member"]
        FuncCallSpecs["vector&lt;FuncCallSpecs*&gt;<br/>qlst member"]
    end
    
    Funcdata --> VarnodeBank
    Funcdata --> PcodeOpBank
    Funcdata --> BlockGraph
    Funcdata --> JumpTables
    Funcdata --> ScopeLocal
    Funcdata --> Heritage
    Funcdata --> FuncCallSpecs
    VarnodeBank --> HighVariables
```

**Key Methods:**

| Method | Purpose | File Reference |
|--------|---------|----------------|
| `newVarnode()` | Allocate new Varnode | [funcdata_varnode.cc:148-169]() |
| `newOp()` | Allocate new PcodeOp | [funcdata_op.cc:297-301]() |
| `opSetOpcode()` | Set operation type | [funcdata_op.cc:25-33]() |
| `opSetInput()` | Connect Varnode to PcodeOp | [funcdata_op.cc:104-125]() |
| `opSetOutput()` | Set PcodeOp output | [funcdata_op.cc:70-87]() |

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/funcdata_varnode.cc:16-100](), [bias-core/cxx/decompiler/ghidra/decompile/funcdata_op.cc:20-100]()

### Varnode and PcodeOp

Varnodes represent SSA-form variables while PcodeOps represent operations on them:

```mermaid
graph LR
    subgraph VarnodeProperties["Varnode Properties"]
        Address["Address<br/>(space, offset)"]
        Size["size: int4"]
        Flags["flags: uint4<br/>input, written, etc."]
        Type["Datatype*"]
        Cover["Cover*<br/>liveness info"]
    end
    
    subgraph VarnodeLinks["Varnode Connections"]
        Def["def: PcodeOp*<br/>defining operation"]
        Descend["descend: list&lt;PcodeOp*&gt;<br/>uses of this varnode"]
        High["high: HighVariable*"]
    end
    
    subgraph PcodeOpProperties["PcodeOp Properties"]
        OpCode["opcode: OpCode<br/>CPUI_* operation"]
        SeqNum["start: SeqNum<br/>address + time"]
        Inputs["inrefs: vector&lt;Varnode*&gt;"]
        Output["output: Varnode*"]
        Parent["parent: BlockBasic*"]
    end
    
    Def --> PcodeOpProperties
    Descend --> PcodeOpProperties
    Output --> VarnodeProperties
    Inputs --> VarnodeProperties
```

**Varnode Creation Pattern:**

```
Funcdata::newVarnode(size, address, datatype)
  → VarnodeBank::create()
  → assignHigh() [if high-level analysis enabled]
  → queryProperties() [check for symbol mapping]
```

**PcodeOp Lifecycle:**

```
Funcdata::newOp(inputs, address)
  → PcodeOpBank::create()
  → opSetOpcode(op, CPUI_*)
  → opSetInput(op, vn, slot) [for each input]
  → opSetOutput(op, outvn)
  → opInsert(op, basicblock, position)
```

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/funcdata_varnode.cc:25-169](), [bias-core/cxx/decompiler/ghidra/decompile/funcdata_op.cc:25-142]()

## Translation Pipeline

### Sleigh Processor Specification

The Sleigh language defines processor semantics through `.slaspec` files, which are parsed into symbol tables and semantic templates:

```mermaid
graph TB
    subgraph Input["Sleigh Input"]
        SlaSpec[".slaspec Files<br/>Processor Definitions"]
        XMLConfig["XML Configuration<br/>Architecture Specs"]
    end
    
    subgraph Parsing["Parsing Layer"]
        SleighBase["SleighBase<br/>Base Translation"]
        SymbolTable["SymbolTable<br/>Symbol Management"]
        TokenPattern["TokenPattern<br/>Instruction Matching"]
    end
    
    subgraph Symbols["Symbol Types"]
        VarnodeSymbol["VarnodeSymbol<br/>Register Definitions"]
        OperandSymbol["OperandSymbol<br/>Instruction Operands"]
        SubtableSymbol["SubtableSymbol<br/>Instruction Tables"]
        ValueSymbol["ValueSymbol<br/>Computed Values"]
    end
    
    subgraph Semantics["Semantic Templates"]
        ConstructTpl["ConstructTpl<br/>Constructor Templates"]
        OpTpl["OpTpl<br/>Operation Templates"]
        VarnodeTpl["VarnodeTpl<br/>Varnode Templates"]
    end
    
    SlaSpec --> SleighBase
    XMLConfig --> SleighBase
    SleighBase --> SymbolTable
    SymbolTable --> VarnodeSymbol
    SymbolTable --> OperandSymbol
    SymbolTable --> SubtableSymbol
    SymbolTable --> ValueSymbol
    SubtableSymbol --> ConstructTpl
    ConstructTpl --> OpTpl
    OpTpl --> VarnodeTpl
```

**Key Symbol Classes:**

| Symbol Type | Purpose | File Reference |
|-------------|---------|----------------|
| `VarnodeSymbol` | Defines registers and memory locations | [slghsymbol.cc:1020-1100]() |
| `OperandSymbol` | Defines instruction operands | [slghsymbol.cc:1102-1200]() |
| `SubtableSymbol` | Groups instruction variants | [slghsymbol.cc:1300-1400]() |
| `ValueSymbol` | Computed pattern values | [slghsymbol.cc:481-539]() |

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/slghsymbol.cc:24-630]()

### Instruction Translation Process

The `Translate` class and its derivatives convert machine instructions to P-code:

```mermaid
graph TB
    subgraph InstructionFlow["Translation Flow"]
        Start["oneInstruction(emit, addr)"]
        Decode["Decode Instruction Bytes"]
        Match["Match Constructor Pattern"]
        BuildPcode["Build P-code Template"]
        EmitOps["Emit P-code Operations"]
    end
    
    subgraph Emitters["PcodeEmit Types"]
        PcodeEmitCache["PcodeEmitCache<br/>Cache ops for emulation"]
        PcodeEmitFd["PcodeEmitFd<br/>Emit to Funcdata"]
    end
    
    subgraph Output["Generated P-code"]
        VarnodeData["VarnodeData<br/>(space, offset, size)"]
        PcodeOpRaw["PcodeOpRaw<br/>Operation + inputs"]
    end
    
    Start --> Decode
    Decode --> Match
    Match --> BuildPcode
    BuildPcode --> EmitOps
    EmitOps --> PcodeEmitCache
    EmitOps --> PcodeEmitFd
    PcodeEmitCache --> VarnodeData
    PcodeEmitCache --> PcodeOpRaw
    PcodeEmitFd --> VarnodeData
    PcodeEmitFd --> PcodeOpRaw
```

**Translation Methods:**

```
Translate::oneInstruction(emitter, address)
  1. Read instruction bytes from LoadImage
  2. Decode using Sleigh patterns
  3. Instantiate ConstructTpl with operand values
  4. Generate OpTpl list
  5. Call emitter.dump() for each operation
  → Returns instruction length
```

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/translate.cc:1-300]()

## Control Flow Analysis

### FlowInfo - Instruction Tracing

The `FlowInfo` class traces control flow through instructions to build the initial function structure:

```mermaid
graph TB
    subgraph FlowState["FlowInfo State"]
        AddressList["addrlist: list&lt;Address&gt;<br/>Addresses to process"]
        Visited["visited: map&lt;Address,VisitStat&gt;<br/>Already processed"]
        TableList["tablelist: vector&lt;PcodeOp*&gt;<br/>BRANCHIND ops"]
        InjectList["injectlist: vector&lt;PcodeOp*&gt;<br/>CALLOTHER injections"]
    end
    
    subgraph Processing["Flow Processing"]
        Fallthru["fallthru()<br/>Follow sequential flow"]
        ProcessInsn["processInstruction()<br/>Translate and analyze"]
        XrefControl["xrefControlFlow()<br/>Handle branches/calls"]
    end
    
    subgraph BranchTypes["Branch Handling"]
        BRANCH["CPUI_BRANCH<br/>Direct branch"]
        CBRANCH["CPUI_CBRANCH<br/>Conditional branch"]
        BRANCHIND["CPUI_BRANCHIND<br/>Indirect branch (switch)"]
        CALL["CPUI_CALL<br/>Function call"]
        RETURN["CPUI_RETURN<br/>Return from function"]
    end
    
    AddressList --> Fallthru
    Fallthru --> ProcessInsn
    ProcessInsn --> XrefControl
    XrefControl --> BRANCH
    XrefControl --> CBRANCH
    XrefControl --> BRANCHIND
    XrefControl --> CALL
    XrefControl --> RETURN
    BRANCH --> AddressList
    CBRANCH --> AddressList
    BRANCHIND --> TableList
```

**Flow Tracing Algorithm:**

```
FlowInfo::generateOps()
  while !addrlist.empty():
    1. Pop address from addrlist
    2. Check if already visited
    3. Find fallthru boundary
    4. Loop: processInstruction()
       - Translate instruction
       - xrefControlFlow() examines opcodes
       - BRANCH/CBRANCH → add target to addrlist
       - CALL → setupCallSpecs()
       - BRANCHIND → add to tablelist for later
    5. Continue until no fallthru or boundary hit
```

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/flow.cc:84-582]()

### BlockGraph - CFG Construction

After control flow is traced, the `BlockGraph` organizes PcodeOps into basic blocks:

```mermaid
graph TB
    subgraph BlockTypes["Block Types"]
        BlockBasic["BlockBasic<br/>Sequential ops"]
        BlockCopy["BlockCopy<br/>Entry/exit blocks"]
        BlockGoto["BlockGoto<br/>Unstructured jumps"]
        BlockList["BlockList<br/>Sequential composition"]
        BlockCondition["BlockCondition<br/>If-then-else"]
    end
    
    subgraph BlockStructure["Block Structure"]
        InEdges["intothis: vector&lt;FlowBlock*&gt;<br/>Incoming edges"]
        OutEdges["outofthis: vector&lt;FlowBlock*&gt;<br/>Outgoing edges"]
        OpList["list&lt;PcodeOp*&gt; op<br/>(BlockBasic only)"]
    end
    
    subgraph Analysis["CFG Analysis"]
        CalcDom["calcForwardDominator()<br/>Dominance tree"]
        StructLoops["structureLoops()<br/>Loop detection"]
        BuildCopy["buildCopy()<br/>Structured hierarchy"]
    end
    
    BlockBasic --> InEdges
    BlockBasic --> OutEdges
    BlockBasic --> OpList
    InEdges --> CalcDom
    OutEdges --> CalcDom
    CalcDom --> StructLoops
    StructLoops --> BuildCopy
```

**Block Creation Process:**

```
Funcdata::blockRemoveInternal() / opInsert() flow:
  1. PcodeOps marked with startbasic flag during flow tracing
  2. BlockGraph::buildCopy() creates BlockBasic for each run
  3. Edges added based on branch targets
  4. structureLoops() identifies loop structures
  5. calcForwardDominator() builds dominance tree
```

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/funcdata_block.cc:21-400]()

## Emulation Framework

The decompiler includes a P-code emulation engine for concrete execution:

```mermaid
graph TB
    subgraph EmulateBase["Emulate Base Classes"]
        Emulate["Emulate Interface<br/>executeCurrentOp()"]
        EmulateMemory["EmulateMemory<br/>Memory-based execution"]
        EmulatePcodeCache["EmulatePcodeCache<br/>Cached instruction execution"]
    end
    
    subgraph MemoryState["Memory State"]
        MemoryBank["MemoryBank<br/>Address space storage"]
        MemoryPageOverlay["MemoryPageOverlay<br/>Page-based storage"]
        LoadImage["LoadImage<br/>Read binary data"]
    end
    
    subgraph Execution["Execution Flow"]
        SetExecAddr["setExecuteAddress(addr)"]
        CreateInsn["createInstruction()<br/>Translate to p-code"]
        ExecuteOp["executeCurrentOp()<br/>Execute single op"]
        Fallthru["fallthruOp()<br/>Advance to next op"]
    end
    
    subgraph OpTypes["Operation Handlers"]
        ExecuteUnary["executeUnary()"]
        ExecuteBinary["executeBinary()"]
        ExecuteLoad["executeLoad()"]
        ExecuteStore["executeStore()"]
        ExecuteBranch["executeBranch()"]
    end
    
    Emulate --> EmulateMemory
    EmulateMemory --> EmulatePcodeCache
    EmulatePcodeCache --> MemoryState
    MemoryState --> MemoryBank
    MemoryState --> LoadImage
    
    SetExecAddr --> CreateInsn
    CreateInsn --> ExecuteOp
    ExecuteOp --> ExecuteUnary
    ExecuteOp --> ExecuteBinary
    ExecuteOp --> ExecuteLoad
    ExecuteOp --> ExecuteStore
    ExecuteOp --> ExecuteBranch
    ExecuteOp --> Fallthru
```

**Emulation Execution Loop:**

```
EmulatePcodeCache::executeInstruction()
  1. Check address breakpoints
  2. Loop until instruction complete:
     - executeCurrentOp() dispatches by opcode
     - For CPUI_BRANCH: executeBranch() updates PC
     - For CPUI_LOAD: executeLoad() reads memory
     - For CPUI_INT_ADD: executeBinary() performs add
     - fallthruOp() advances to next op
  3. Repeat for next instruction
```

**BreakTable Integration:**

| Component | Purpose | File Reference |
|-----------|---------|----------------|
| `BreakTable` | Base class for breakpoint management | [emulate.hh:39-67]() |
| `BreakTableCallBack` | Concrete breakpoint implementation | [emulate.hh:139-161]() |
| `BreakCallBack` | Individual breakpoint handler | [emulate.hh:79-88]() |
| `registerPcodeCallback()` | Register op-based breakpoint | [emulate.cc:25-38]() |
| `registerAddressCallback()` | Register address-based breakpoint | [emulate.cc:45-50]() |

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/emulate.cc:1-460](), [bias-core/cxx/decompiler/ghidra/decompile/emulate.hh:1-270]()

## Output Generation

### PrintLanguage Framework

The decompiler generates source code through a multi-stage printing pipeline:

```mermaid
graph TB
    subgraph PrintLanguage["PrintLanguage Base"]
        RPN["RPN Stack<br/>revpol: vector&lt;ReversePolish&gt;"]
        NodePending["nodepend: vector&lt;NodePending&gt;<br/>Varnodes to process"]
        OpTokens["OpToken definitions<br/>Operator precedence"]
    end
    
    subgraph Languages["Language Implementations"]
        PrintC["PrintC<br/>C language output"]
        PrintJava["PrintJava<br/>Java language output"]
    end
    
    subgraph EmitLayer["Emission Layer"]
        EmitPrettyPrint["EmitPrettyPrint<br/>Token formatting"]
        EmitMarkup["EmitMarkup<br/>Syntax highlighting"]
    end
    
    subgraph Methods["Key Methods"]
        PushOp["pushOp(token, op)"]
        PushVn["pushVn(varnode, op, mods)"]
        PushAtom["pushAtom(atom)"]
        Recurse["recurse()<br/>Process pending nodes"]
    end
    
    PrintLanguage --> PrintC
    PrintLanguage --> PrintJava
    PrintC --> EmitPrettyPrint
    PrintJava --> EmitPrettyPrint
    EmitPrettyPrint --> EmitMarkup
    
    PushOp --> RPN
    PushVn --> NodePending
    PushAtom --> RPN
    Recurse --> RPN
```

**RPN Printing Algorithm:**

```
PrintLanguage expression printing:
  1. pushVn(output_varnode) → adds to nodepend
  2. recurse() processes nodepend FIFO:
     - If varnode.isImplied():
       a. Get defining op
       b. pushOp(op.token) → adds to revpol stack
       c. For each input: pushVn(input)
     - Else:
       pushAtom(varnode_name)
  3. As atoms pushed, revpol stack unwinds
  4. emitOp() / emitAtom() send to EmitPrettyPrint
  5. EmitPrettyPrint handles:
     - Line breaking at maxLineWidth
     - Indentation
     - Parenthesis matching (id tracking)
```

**Token Precedence and Association:**

| OpToken Type | Usage | Example |
|--------------|-------|---------|
| `binary` | Infix operators | `+`, `-`, `*`, `/` |
| `unary_prefix` | Prefix operators | `!`, `~`, `-` |
| `postsurround` | Postfix with delimiter | `[]`, `()` (function call) |
| `presurround` | Prefix with delimiter | `(type)` (cast) |

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/printlanguage.cc:21-600](), [bias-core/cxx/decompiler/ghidra/decompile/printjava.cc:1-350]()

## Integration with Rust Framework

The C++ decompiler engine is embedded within the Rust `bias-core` framework through FFI bindings:

```mermaid
graph TB
    subgraph RustLayer["Rust Layer (bias-core)"]
        Project["Project<br/>High-level analysis"]
        Lifter["Lifter<br/>Binary → IR translation"]
        ICFGBuilder["ICFGBuilder<br/>Graph construction"]
    end
    
    subgraph CXXBridge["C++ Bridge"]
        GhidraFFI["ghidra_ffi module<br/>Rust bindings"]
        CXXBindings["cxx crate<br/>Safe FFI"]
    end
    
    subgraph GhidraEngine["Ghidra C++ Engine"]
        Funcdata_CXX["Funcdata<br/>Function analysis"]
        Translate_CXX["Translate<br/>Instruction decode"]
        Architecture_CXX["Architecture<br/>Processor config"]
    end
    
    subgraph DataFlow["Data Flow"]
        BinaryBytes["Binary Bytes"]
        PcodeIR["P-code IR"]
        DecompiledC["Decompiled C Code"]
    end
    
    Project --> Lifter
    Lifter --> GhidraFFI
    GhidraFFI --> CXXBindings
    CXXBindings --> Funcdata_CXX
    CXXBindings --> Translate_CXX
    CXXBindings --> Architecture_CXX
    
    BinaryBytes --> Translate_CXX
    Translate_CXX --> PcodeIR
    Funcdata_CXX --> DecompiledC
    
    PcodeIR --> ICFGBuilder
```

**FFI Interaction Pattern:**

```
Rust Analysis Flow:
  1. Project::build_icfg() creates ICFG graph
  2. For each function:
     a. Lifter::lift_function() calls C++ via FFI
     b. C++ Translate::oneInstruction() generates p-code
     c. P-code operations returned to Rust
     d. ICFGBuilder builds Rust graph from p-code
  3. Rust analyses operate on graph:
     - ReachingStackDefs (see [Dataflow Analyses](#5.2))
     - TableRecovery for switch statements
```

**Key Configuration Classes:**

| Class | Purpose | Usage |
|-------|---------|-------|
| `Architecture` | Processor configuration | Loaded from `.sla` spec files |
| `ContextDatabase` | Processor context | Tracks register contexts |
| `LoadImage` | Binary data access | Reads instruction bytes |
| `OptionDatabase` | Analysis options | Configures decompiler behavior |

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/options.cc:1-250](), [bias-core/cxx/decompiler/ghidra/decompile/translate.cc:200-550]()

## Address Space Management

The decompiler manages multiple address spaces for different types of storage:

```mermaid
graph TB
    subgraph AddrSpaceManager["AddrSpaceManager"]
        SpaceList["baselist: vector&lt;AddrSpace*&gt;"]
        NameIndex["name_tree: map"]
        ShortcutIndex["shortcut_tree: map"]
    end
    
    subgraph SpaceTypes["Address Space Types"]
        ProcessorSpace["IPTR_PROCESSOR<br/>RAM, ROM"]
        ConstantSpace["IPTR_CONSTANT<br/>Immediate values"]
        UniqueSpace["IPTR_UNIQUE<br/>Temporaries"]
        SpacebaseSpace["IPTR_SPACEBASE<br/>Stack, virtual"]
        JoinSpace["IPTR_JOIN<br/>Register pairs"]
        FspecSpace["IPTR_FSPEC<br/>Call specs"]
        IopSpace["IPTR_IOP<br/>PcodeOp refs"]
    end
    
    subgraph SpecialSpaces["Specialized Spaces"]
        StackSpace["Stack Space<br/>hasbaseregister=true"]
        OverlaySpace["OverlaySpace<br/>Alternate view"]
        OtherSpace["OtherSpace<br/>External"]
    end
    
    AddrSpaceManager --> SpaceList
    SpaceList --> ProcessorSpace
    SpaceList --> ConstantSpace
    SpaceList --> UniqueSpace
    SpaceList --> SpacebaseSpace
    SpaceList --> JoinSpace
    SpaceList --> FspecSpace
    SpaceList --> IopSpace
    
    SpacebaseSpace --> StackSpace
    ProcessorSpace --> OverlaySpace
    ProcessorSpace --> OtherSpace
```

**Space Characteristics:**

| Space Type | Addressable | Word Size | Truncation |
|------------|-------------|-----------|------------|
| Processor (RAM) | Yes | 1-8 bytes | Configurable |
| Constant | No | 1 byte | None |
| Unique | No | 1 byte | None |
| Spacebase (Stack) | Virtual | Matches base | Matches register |
| Join | No | 1 byte | None |

**Stack Space Configuration:**

```
SpacebaseSpace setup:
  1. Defined in .sla or .cspec as <space_base>
  2. setBaseRegister(register_data, truncSize, stackGrowth)
     - register_data: location of stack pointer
     - truncSize: effective address bits
     - stackGrowth: true if grows negatively
  3. Offsets relative to stack pointer value
```

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/translate.cc:47-260]()

---

