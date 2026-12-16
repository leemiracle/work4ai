<!-- source: DeepWiki mcp.deepwiki.com · repo GJDuck/e9patch · page 3 E9Tool Frontend · fetched 2026-11-16 -->

# E9Tool Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/e9tool-user-guide.md](doc/e9tool-user-guide.md)
- [src/e9tool/e9action.cpp](src/e9tool/e9action.cpp)
- [src/e9tool/e9action.h](src/e9tool/e9action.h)
- [src/e9tool/e9dwarf.cpp](src/e9tool/e9dwarf.cpp)
- [src/e9tool/e9elf.h](src/e9tool/e9elf.h)
- [src/e9tool/e9frontend.cpp](src/e9tool/e9frontend.cpp)
- [src/e9tool/e9metadata.cpp](src/e9tool/e9metadata.cpp)
- [src/e9tool/e9parser.cpp](src/e9tool/e9parser.cpp)
- [src/e9tool/e9parser.h](src/e9tool/e9parser.h)
- [src/e9tool/e9tool.cpp](src/e9tool/e9tool.cpp)
- [src/e9tool/e9tool.h](src/e9tool/e9tool.h)

</details>



The E9Tool Frontend is the primary user interface and processing component of the E9Patch binary rewriting system. It handles command-line input, binary disassembly, instruction matching, and coordinates with the E9Patch backend to perform the actual binary rewriting operations. This page describes the architecture, components, and workflow of the E9Tool Frontend.

For information about the backend system that performs the actual binary modifications, see [E9Patch Backend](#4).

## Architecture Overview

E9Tool serves as the frontend for the E9Patch binary rewriting system. It provides a high-level interface for users to specify which instructions to match in a binary and how to patch them. The frontend communicates with the E9Patch backend through a JSON-RPC interface to perform the actual binary modifications.

```mermaid
flowchart TD
    User["User"]-->|"Command-line\nArguments"|E9Tool["E9Tool Frontend"]
    E9Tool-->|"Binary Parsing\nDisassembly\nMatching"|InternalProcessing["Internal Processing"]
    E9Tool-->|"JSON-RPC\nMessages"|E9Patch["E9Patch Backend"]
    E9Patch-->OutputBinary["Patched Binary"]

    subgraph "Frontend Components"
        CLI["Command-line Parser"]
        BinaryParser["Binary Parser (ELF)"]
        MatchSystem["Instruction Matcher"]
        PatchSpec["Patch Specification"]
        BackendComm["Backend Communication"]
    end

    E9Tool---Frontend Components
```

Sources: [src/e9tool/e9tool.cpp:11-21](), [src/e9tool/e9frontend.cpp:22-42]()

## Core Components

The E9Tool Frontend consists of several key components that work together to process binaries, match instructions, and coordinate patching operations.

### Command Line Interface

E9Tool's command-line interface processes user options to specify what to patch and how to patch it. The primary options include:

- `-M/--match`: Specifies which instructions to match
- `-P/--patch`: Specifies how to patch matching instructions
- `--format`: Controls output format (binary, json, patch)
- `-O`: Sets optimization level (0-3 or s)
- `-c`: Sets compression level (0-9)
- Various control flags like `-CFR` (Control Flow Recovery) and `-100` (100% matching)

The command-line processing is primarily handled in the `main_2` function in `e9tool.cpp`.

```mermaid
flowchart TD
    CLI["Command-line Arguments"]-->OptionParsing["Option Parsing\n(getopt_long)"]
    OptionParsing-->|"Match Expressions"|MatchParsing["Match Parsing"]
    OptionParsing-->|"Patch Expressions"|PatchParsing["Patch Parsing"]
    OptionParsing-->|"General Options"|BackendOptions["Backend Options"]
    OptionParsing-->|"Output Options"|FormatOptions["Format Options"]
    
    MatchParsing-->|"Generates"|Actions["Action Objects"]
    PatchParsing-->|"Generates"|Patches["Patch Objects"]
    
    Actions-->|"Input to"|Workflow["E9Tool Workflow"]
    Patches-->|"Input to"|Workflow
    BackendOptions-->|"Configure"|BackendProcess["Backend Process"]
    FormatOptions-->|"Configure"|OutputGeneration["Output Generation"]
```

Sources: [src/e9tool/e9tool.cpp:693-971](), [src/e9tool/e9tool.cpp:52-66]()

### Binary Parsing

E9Tool parses the input binary (primarily ELF files) to extract information needed for instruction matching and patching. The binary parsing functionality is encapsulated in the `parseELF` function at [src/e9tool/e9frontend.cpp:885](), which builds an `ELF` structure containing all relevant information. The main entry point `parseBinary` at [src/e9tool/e9frontend.cpp:2152]() handles both ELF and PE formats.

**Key parsing components:**

| Component | Function | Description |
|-----------|----------|-------------|
| ELF Header | `parseELF` | Validates magic numbers, architecture (x86_64), binary type |
| Sections | `parseELF` | Extracts section headers, identifies executable sections |
| Symbols | `parseSymbols` | Parses symbol tables (`.symtab`, `.dynsym`) |
| GOT | `parseGOT` | Extracts Global Offset Table entries |
| PLT | `parsePLT` | Parses Procedure Linkage Table entries |

The `ELF` structure at [src/e9tool/e9elf.h:82-134]() serves as the central repository for parsed binary information:

```mermaid
flowchart TD
    InputBinary["Input Binary\n(ELF/PE)"]-->|"parseBinary()"|BinaryParser["Binary Format\nDetection"]
    BinaryParser-->|"ELF format"|ELFParser["parseELF()\n[e9frontend.cpp:885]"]
    BinaryParser-->|"PE format"|PEParser["parsePE()\n[e9frontend.cpp:1699]"]
    
    ELFParser-->|"Builds"|ELFStruct["ELF Structure\n[e9elf.h:82]"]
    PEParser-->|"Converts to"|ELFStruct
    
    subgraph "ELF Structure Contents"
        Data["data: uint8_t*\nsize: size_t\nbase: intptr_t"]
        Sections["sections:\nSectionInfo\n[e9tool.h:52]"]
        Symbols["dynsyms, syms:\nSymbolInfo\n[e9tool.h:53]"]
        Tables["got: GOTInfo\nplt: PLTInfo\n[e9tool.h:54-55]"]
        Metadata["type: BinaryType\nreloc: bool\ndynlink: bool"]
    end
    
    ELFStruct---ELF Structure Contents
    
    ELFStruct-->|"Input for"|Disassembly["Disassembly via Zydis"]
    Disassembly-->|"Generates"|Instructions["Instruction List:\nvector<Instr>"]
    Instructions-->|"Input for"|Matching["matchEval()\nInstruction Matching"]
```

Sources: [src/e9tool/e9frontend.cpp:885-1025](), [src/e9tool/e9frontend.cpp:2152-2241](), [src/e9tool/e9elf.h:82-134](), [src/e9tool/e9tool.h:52-55]()

### Disassembly Engine

E9Tool uses the **Zydis disassembler** for x86-64 instruction decoding. Zydis is integrated as a static library (`libZydis.a`) and provides comprehensive x86-64 instruction analysis. The disassembly process is handled by `disassemble` at [src/e9tool/e9frontend.cpp:1337]().

**Disassembly workflow:**

```mermaid
flowchart TD
    ExeSections["Executable Sections\n(from ELF.exes)"]-->|"For each section"|Disasm["disassemble()\n[e9frontend.cpp:1337]"]
    
    Disasm-->|"Zydis decoder"|Decode["ZydisDecoderDecodeInstruction()"]
    Decode-->|"Parse instruction"|Analyze["getInstrInfo()\n[e9x86_64.cpp:1647]"]
    
    Analyze-->|"Extract"|OpInfo["Operand Info:\ntype, access, size"]
    Analyze-->|"Extract"|RegInfo["Register Usage:\nreads, writes"]
    Analyze-->|"Extract"|MemInfo["Memory Operands:\nseg, base, index, scale"]
    
    OpInfo-->InstrInfo["InstrInfo Structure\n[e9x86_64.h:1217]"]
    RegInfo-->InstrInfo
    MemInfo-->InstrInfo
    
    InstrInfo-->InstrList["Instruction List:\nvector<Instr>\n[e9tool.cpp:1799]"]
    
    subgraph "InstrInfo Fields"
        Addr["address: intptr_t"]
        Mnem["mnemonic: Mnemonic"]
        Ops["op[]: OpInfo[MAX_OP]"]
        Regs["regs, reads, writes"]
        Bytes["bytes[]: uint8_t"]
    end
    
    InstrInfo---InstrInfo Fields
```

The disassembler can be overridden using the `--use-disasm` option at [src/e9tool/e9tool.cpp:921-922](), which allows integration with external disassemblers via CSV files.

Sources: [src/e9tool/e9frontend.cpp:1337-1408](), [src/e9tool/e9tool.cpp:921-922](), [src/e9tool/e9x86_64.cpp:1647]()

### Control Flow Recovery

E9Tool implements a conservative **Control Flow Recovery (CFR)** analysis to identify jump/call targets, basic blocks, and functions. This is enabled with the `-CFR` or `-X` option at [src/e9tool/e9tool.cpp:769-771]().

**CFR Components:**

| Component | Function | Description |
|-----------|----------|-------------|
| Targets | `buildTargets` | Identifies all jump/call target addresses |
| Basic Blocks | `buildBBs` | Constructs basic block boundaries |
| Functions | `buildFs` | Detects function entries using heuristics |

```mermaid
flowchart TD
    Instructions["Instruction List"]-->|"buildTargets()\n[e9cfg.cpp]"|Targets["Targets:\nset<intptr_t>"]
    
    Targets-->|"Direct jumps/calls"|DirectTargets["Direct Targets:\nstatic analysis"]
    Targets-->|"Indirect jumps/calls"|IndirectTargets["Indirect Targets:\nheuristics"]
    
    Targets-->|"buildBBs()"|BBAnalysis["Basic Block\nAnalysis"]
    
    BBAnalysis-->|"Split at"|BBBoundaries["BB Boundaries:\n- Function entries\n- Jump targets\n- After control flow"]
    
    BBBoundaries-->|"Creates"|BBs["Basic Blocks:\nmap<intptr_t, BB>"]
    
    Targets-->|"buildFs()"|FuncAnalysis["Function\nAnalysis"]
    
    FuncAnalysis-->|"Heuristics"|FuncDetection["Function Detection:\n- ENDBR64 instructions\n- Call targets\n- Symbol information\n- Prologue patterns"]
    
    FuncDetection-->|"Creates"|Funcs["Functions:\nmap<intptr_t, F>"]
    
    subgraph "BB Structure [e9types.h:135]"
        BBEntry["entry: bool"]
        BBExit["exit: bool"]
        BBAddr["addr: intptr_t"]
        BBLen["len: size_t"]
    end
    
    BBs---BB Structure [e9types.h:135]
    
    subgraph "F Structure [e9types.h:153]"
        FAddr["addr: intptr_t"]
        FSize["size: size_t"]
        FName["name: const char*"]
    end
    
    Funcs---F Structure [e9types.h:153]
```

The CFR information can be overridden using `--use-targets` at [src/e9tool/e9tool.cpp:924-925]() for integration with external analysis tools.

**CFR Heuristics:**
- **ENDBR64 detection**: Intel CET indirect branch tracking markers
- **Call target analysis**: Addresses targeted by `call` instructions
- **Prologue patterns**: Common function entry sequences
- **Symbol table**: Symbol information from `.symtab` section

Sources: [src/e9tool/e9tool.cpp:769-771](), [src/e9tool/e9tool.cpp:924-925](), [src/e9tool/e9types.h:135-154]()

### Matching System

The matching system implements a Domain Specific Language (DSL) that allows users to specify which instructions should be patched using Boolean expressions. The DSL is parsed at [src/e9tool/e9action.cpp:1412]() by `parseMatch()` and evaluated at [src/e9tool/e9action.cpp:329]() by `matchEval()`.

**Matching DSL Grammar:**

```
MATCH ::= EXPR
EXPR  ::= VALUE | VARIABLE | defined(EXPR) | (EXPR)
        | not EXPR | EXPR and EXPR | EXPR or EXPR
        | EXPR == EXPR | EXPR != EXPR | EXPR < EXPR | ...
        | EXPR + EXPR | EXPR - EXPR | EXPR * EXPR | ...
```

**Key Matching Components:**

| Component | Structure/Function | File | Description |
|-----------|-------------------|------|-------------|
| Parser | `Parser` class | [e9parser.h:157-186]() | Tokenizes and parses match expressions |
| Expression Tree | `MatchExpr` | [e9action.h:361-387]() | Represents parsed expression as AST |
| Evaluator | `matchEval()` | [e9action.cpp:329]() | Evaluates expression against instruction |
| Variables | `MatchVar` | [e9action.h:272-289]() | Represents instruction properties |
| Values | `MatchVal` | [e9action.h:88-167]() | Represents literal values |

```mermaid
flowchart TD
    MatchSpec["Match Specification:\n-M 'expression'"]-->|"parseMatch()\n[e9action.cpp:1412]"|Parser["Parser\n[e9parser.h:157]"]
    
    Parser-->|"getToken()"|Tokenizer["Tokenizer:\nTOKEN_* values"]
    Tokenizer-->|"Builds"|ExprTree["MatchExpr Tree\n[e9action.h:361]"]
    
    ExprTree-->|"Tree structure"|OpNode["MatchOp:\nMATCH_OP_AND/OR/NOT\nMATCH_OP_EQ/NEQ/LT\nMATCH_OP_ADD/SUB/MUL"]
    ExprTree-->|"Leaf nodes"|ArgNode["MatchArg:\nMatchVar or MatchVal"]
    
    subgraph "Match Variables [e9action.h:272]"
        VarKind["match: MatchKind\n(MATCH_MNEMONIC, etc)"]
        VarIdx["i, j: int\n(operand index)"]
        VarField["field: MatchField\n(type, size, access)"]
    end
    
    ArgNode---Match Variables [e9action.h:272]
    
    InstrInfo["InstrInfo\n[e9x86_64.h:1217]"]-->|"matchEval()\n[e9action.cpp:329]"|Evaluator["Match Evaluator"]
    ExprTree-->|"Evaluate"|Evaluator
    
    Evaluator-->|"getOperandValue()"|OpAccess["Operand Access:\ntype, size, reg, mem"]
    Evaluator-->|"getRegValue()"|RegAccess["Register Access:\nreads, writes"]
    Evaluator-->|"matchArg()"|ValueCompare["Value Comparison"]
    
    Evaluator-->|"true/false"|MatchResult["Match Result:\nboolean"]
    
    MatchResult-->|"Collected in"|MatchCache["Matching Cache:\nmap<Matching*, size_t>"]
```

**Example Match Expressions:**
- `jmp`: Matches all jump instructions (uses `MATCH_JUMP`)
- `mnemonic == "mov"`: Matches MOV instructions
- `op[0].type == reg`: Matches instructions with register operand
- `addr >= 0x400000 and addr < 0x500000`: Address range matching
- `asm =~ /.*%rax.*/`: Regular expression matching on assembly string

The matching system evaluates expressions lazily, caching results in `Matching` structures at [src/e9tool/e9tool.cpp:423-453]().

Sources: [src/e9tool/e9action.cpp:1412](), [src/e9tool/e9action.cpp:329-437](), [src/e9tool/e9parser.h:157-186](), [src/e9tool/e9action.h:361-387](), [src/e9tool/e9action.h:272-289](), [src/e9tool/e9tool.cpp:423-453]()

### Patching System

The patching system specifies how to modify matched instructions. Patch specifications are parsed by `parsePatch()` at [src/e9tool/e9action.cpp:1074]() and converted into `Patch` structures at [src/e9tool/e9action.h:407-455]().

**Patch Types:**

| Type | Constant | Description | Function |
|------|----------|-------------|----------|
| Empty | `PATCH_EMPTY` | No-op placeholder | - |
| Break | `PATCH_BREAK` | Control flow break | - |
| Trap | `PATCH_TRAP` | INT3 trap instruction | `sendTrapTrampolineMessage` |
| Print | `PATCH_PRINT` | Print instruction info | `sendPrintTrampolineMessage` |
| Exit | `PATCH_EXIT` | Terminate process | `sendExitTrampolineMessage` |
| Signal | `PATCH_SIGNAL` | Raise signal | `sendSignalTrampolineMessage` |
| Call | `PATCH_CALL` | Call instrumentation function | `sendMetadata` |
| Plugin | `PATCH_PLUGIN` | Custom plugin behavior | Plugin functions |

```mermaid
flowchart TD
    PatchSpec["Patch Specification:\n-P 'specification'"]-->|"parsePatch()\n[e9action.cpp:1074]"|Parser["Patch Parser"]
    
    Parser-->|"Parse patch kind"|PatchKind["Patch Kind Detection"]
    
    PatchKind-->|"print"|PrintPatch["PATCH_PRINT\nsendPrintTrampolineMessage()"]
    PatchKind-->|"trap"|TrapPatch["PATCH_TRAP\nsendTrapTrampolineMessage()"]
    PatchKind-->|"exit(N)"|ExitPatch["PATCH_EXIT\nsendExitTrampolineMessage()"]
    PatchKind-->|"signal(N)"|SignalPatch["PATCH_SIGNAL\nsendSignalTrampolineMessage()"]
    PatchKind-->|"call FUNC(...)"|CallPatch["PATCH_CALL\nparseCallPatch()"]
    PatchKind-->|"plugin(...)"|PluginPatch["PATCH_PLUGIN\nPlugin API"]
    
    CallPatch-->|"Parse arguments"|ArgParsing["Argument Parsing:\nparseArguments()\n[e9action.cpp:764]"]
    
    ArgParsing-->|"Creates"|Arguments["Argument Structures:\nvector<Argument>"]
    
    subgraph "Argument Types [e9types.h:237]"
        ArgReg["ARGUMENT_REG"]
        ArgImm["ARGUMENT_IMM"]
        ArgMem["ARGUMENT_MEM"]
        ArgAddr["ARGUMENT_ADDR"]
        ArgAsm["ARGUMENT_ASM"]
        ArgState["ARGUMENT_STATE"]
    end
    
    Arguments---Argument Types [e9types.h:237]
    
    CallPatch-->|"Creates"|CallInfo["Call Object:\nfilename, entry, ABI"]
    
    CallInfo-->|"sendMetadata()\n[e9metadata.cpp:1752]"|Metadata["Metadata Generation"]
    
    Metadata-->|"Generates"|Trampoline["Trampoline Template:\nregister saves\nargument setup\nfunction call\nregister restores"]
    
    PrintPatch-->|"JSON-RPC"|Backend["E9Patch Backend"]
    TrapPatch-->|"JSON-RPC"|Backend
    ExitPatch-->|"JSON-RPC"|Backend
    SignalPatch-->|"JSON-RPC"|Backend
    Trampoline-->|"JSON-RPC"|Backend
    PluginPatch-->|"JSON-RPC"|Backend
    
    Backend-->|"Applies"|PatchedBinary["Patched Binary"]
```

**Patch Position:**

Patches can be applied at three positions (defined in `PatchPos` at [src/e9tool/e9tool.h:72-78]()):
- `POS_BEFORE`: Before instruction execution
- `POS_REPLACE`: Replace instruction entirely
- `POS_AFTER`: After instruction execution

Sources: [src/e9tool/e9action.cpp:1074-1408](), [src/e9tool/e9action.h:407-455](), [src/e9tool/e9tool.h:72-78](), [src/e9tool/e9types.h:237](), [src/e9tool/e9metadata.cpp:1752]()

### Metadata Generation

For `PATCH_CALL` patches, E9Tool generates detailed metadata that describes how to set up the call trampoline. This is handled by `sendMetadata()` at [src/e9tool/e9metadata.cpp:1752]().

**Metadata Components:**

```mermaid
flowchart TD
    CallPatch["Call Patch:\ncall FUNC(args)"]-->|"sendMetadata()\n[e9metadata.cpp:1752]"|MetadataGen["Metadata Generator"]
    
    MetadataGen-->|"Analyze arguments"|ArgAnalysis["Argument Analysis"]
    
    ArgAnalysis-->|"For each arg"|ArgType["Determine Argument Type"]
    
    ArgType-->|"Register"|RegArg["ARGUMENT_REG:\nExtract register value"]
    ArgType-->|"Immediate"|ImmArg["ARGUMENT_IMM:\nExtract constant value"]
    ArgType-->|"Memory"|MemArg["ARGUMENT_MEM:\nCalculate effective address"]
    ArgType-->|"Address"|AddrArg["ARGUMENT_ADDR:\nInstruction address"]
    ArgType-->|"Assembly"|AsmArg["ARGUMENT_ASM:\nAssembly string"]
    ArgType-->|"State"|StateArg["ARGUMENT_STATE:\nCPU state pointer"]
    
    ArgAnalysis-->|"Creates"|CallInfo["CallInfo Structure:\nABI, register usage"]
    
    CallInfo-->|"sendPush()"|SaveRegs["Save Registers:\nPush used registers"]
    CallInfo-->|"sendLoadArg()"|LoadArgs["Load Arguments:\nSet up %rdi, %rsi, etc"]
    CallInfo-->|"sendCall()"|CallFunc["Call Function:\nGenerate call instruction"]
    CallInfo-->|"sendPop()"|RestoreRegs["Restore Registers:\nPop saved registers"]
    
    SaveRegs-->|"Generates"|TrampolineCode["Trampoline Code:\nByte sequences"]
    LoadArgs-->|"Generates"|TrampolineCode
    CallFunc-->|"Generates"|TrampolineCode
    RestoreRegs-->|"Generates"|TrampolineCode
    
    TrampolineCode-->|"sendDefinition()"|JSONOutput["JSON-RPC Output:\nTrampoline message"]
    
    subgraph "CallInfo [e9metadata.cpp:40]"
        RSave["rsave: int*\nCaller-save registers"]
        RegInfo["info: map<Register, RegInfo>\nRegister state tracking"]
        RPush["pushed: vector<Register>\nPush order"]
    end
    
    CallInfo---CallInfo [e9metadata.cpp:40]
```

**Register Management:**

The metadata generator tracks register usage to minimize overhead:
1. **Caller-save registers**: Automatically saved/restored based on ABI
2. **Clobbered registers**: Marked as modified by the call
3. **Used registers**: Marked as needed by arguments

The `CallInfo` class at [src/e9tool/e9metadata.cpp:40-357]() manages this state, implementing helper methods:
- `push()`: Emulate register save
- `pop()`: Emulate register restore
- `getScratch()`: Find available scratch register
- `isSaved()`, `isClobbered()`, `isUsed()`: Query register state

Sources: [src/e9tool/e9metadata.cpp:1752](), [src/e9tool/e9metadata.cpp:40-357](), [src/e9tool/e9types.h:237-283]()

### Backend Communication

E9Tool communicates with the E9Patch backend using a JSON-RPC protocol. This communication involves several message types:

- Binary message: Specifies the input binary
- Options message: Passes command-line options to the backend
- Trampoline message: Defines trampolines
- Instruction message: Identifies instructions to patch
- Emit message: Requests generation of the output binary

The communication is handled primarily through the `send*Message` functions in `e9frontend.cpp`.

```mermaid
flowchart LR
    E9Tool["E9Tool Frontend"]-->|"1. Binary Message"|Backend["E9Patch Backend"]
    E9Tool-->|"2. Options Message"|Backend
    E9Tool-->|"3. Trampoline Messages"|Backend
    E9Tool-->|"4. Instruction Messages"|Backend
    E9Tool-->|"5. Patch Messages"|Backend
    E9Tool-->|"6. Emit Message"|Backend
    
    Backend-->|"Patched Binary"|Output["Output File"]
    
    subgraph "Message Flow"
        direction TB
        Init["Initialization\n(Binary/Options)"]-->Templates["Trampoline Templates"]
        Templates-->Instructions["Instruction Specifications"]
        Instructions-->Patches["Patch Applications"]
        Patches-->Finalize["Finalization\n(Emit)"]
    end
```

Sources: [src/e9tool/e9frontend.cpp:132-357](), [src/e9tool/e9tool.cpp:100-161]()

## Plugin System

E9Tool includes a plugin system that allows extending its functionality. Plugins can provide custom matching and patching behavior through a defined API.

Key components of the plugin system include:

- Plugin loading and initialization
- Event notification for instruction processing
- Custom match and patch functions
- Plugin context management

```mermaid
flowchart TD
    PluginFile["Plugin .so File"]-->|"dlopen()"|Loader["Plugin Loader"]
    Loader-->|"Creates"|PluginObj["Plugin Object"]
    
    PluginObj-->|"Calls"|InitFunc["e9_plugin_init()"]
    InitFunc-->|"Creates"|Context["Plugin Context"]
    
    E9ToolMain["E9Tool Main Process"]-->|"For each instruction"|EventNotify["notifyPlugins()"]
    EventNotify-->|"Calls"|EventFunc["e9_plugin_event()"]
    
    E9ToolMain-->|"For matching"|MatchCall["matchPlugins()"]
    MatchCall-->|"Calls"|MatchFunc["e9_plugin_match()"]
    
    E9ToolMain-->|"For patching"|PatchFunc["e9_plugin_patch()"]
    
    E9ToolMain-->|"At end"|FiniFunc["e9_plugin_fini()"]
```

Sources: [src/e9tool/e9tool.cpp:165-222](), [src/e9tool/e9tool.cpp:227-271]()

## Workflow

The E9Tool Frontend follows a multi-stage workflow from command-line processing to backend communication. The main entry point is `main_2()` at [src/e9tool/e9tool.cpp:694]().

```mermaid
sequenceDiagram
    participant User
    participant main_2 as main_2()<br/>[e9tool.cpp:694]
    participant parseELF as parseELF()<br/>[e9frontend.cpp:885]
    participant disassemble as disassemble()<br/>[e9frontend.cpp:1337]
    participant matchEval as matchEval()<br/>[e9action.cpp:329]
    participant sendMetadata as sendMetadata()<br/>[e9metadata.cpp:1752]
    participant Backend as E9Patch Backend
    
    User->>main_2: ./e9tool -M 'expr' -P 'spec' binary
    
    Note over main_2: Stage 1: Parse Options
    main_2->>main_2: getopt_long_only()<br/>[e9tool.cpp:757]
    main_2->>main_2: parseMatch() for -M<br/>[e9tool.cpp:982]
    main_2->>main_2: parsePatch() for -P<br/>[e9tool.cpp:989]
    
    Note over main_2: Stage 2: Parse Binary
    main_2->>parseELF: Parse input binary
    parseELF-->>main_2: ELF structure
    
    Note over main_2: Stage 3: Initialize Backend
    main_2->>Backend: spawnBackend()<br/>[e9tool.cpp:101]
    main_2->>Backend: sendBinaryMessage()<br/>[e9frontend.cpp:288]
    main_2->>Backend: sendOptionsMessage()<br/>[e9frontend.cpp:307]
    
    Note over main_2: Stage 4: Initialize Plugins
    main_2->>main_2: initPlugins()<br/>[e9tool.cpp:261]
    
    Note over main_2: Stage 5: Disassemble Binary
    main_2->>disassemble: Disassemble executable sections
    disassemble->>disassemble: ZydisDecoderDecodeInstruction()
    disassemble->>disassemble: getInstrInfo()<br/>[e9x86_64.cpp:1647]
    disassemble-->>main_2: Instruction list (vector<Instr>)
    
    Note over main_2: Stage 6: Build CFR (if -CFR)
    opt CFR Mode
        main_2->>main_2: buildTargets()<br/>[e9tool.cpp:2157]
        main_2->>main_2: buildBBs()<br/>[e9tool.cpp:2175]
        main_2->>main_2: buildFs()<br/>[e9tool.cpp:2193]
    end
    
    Note over main_2: Stage 7: Send Trampolines
    main_2->>Backend: sendEmptyTrampolineMessage()
    main_2->>Backend: sendTrapTrampolineMessage()
    main_2->>Backend: sendPrintTrampolineMessage()
    opt Call Patches
        main_2->>sendMetadata: Generate call metadata
        sendMetadata-->>main_2: Trampoline code
        main_2->>Backend: sendTrampolineMessage()
    end
    
    Note over main_2: Stage 8: Match & Patch
    loop For each instruction
        main_2->>matchEval: Evaluate match expressions
        matchEval-->>main_2: Match result (bool)
        
        alt Instruction matches
            main_2->>Backend: sendInstructionMessage()<br/>[e9frontend.cpp:328]
        end
    end
    
    Note over main_2: Stage 9: Send Patches
    loop For matching instructions (reverse order)
        main_2->>Backend: sendPatchMessage()<br/>[e9tool.cpp:2335]
    end
    
    Note over main_2: Stage 10: Emit Output
    main_2->>Backend: sendEmitMessage()<br/>[e9frontend.cpp:347]
    main_2->>Backend: waitBackend()<br/>[e9tool.cpp:141]
    Backend-->>User: Patched binary file
```

**Key Workflow Stages:**

| Stage | Function | Line | Description |
|-------|----------|------|-------------|
| 1 | Option Parsing | [e9tool.cpp:754-935]() | Parse command-line arguments |
| 2 | Binary Parsing | [e9tool.cpp:963-967]() | Parse input binary (ELF/PE) |
| 3 | Backend Init | [e9tool.cpp:1043-1109]() | Spawn and initialize E9Patch |
| 4 | Plugin Init | [e9tool.cpp:261-271]() | Initialize loaded plugins |
| 5 | Disassembly | [e9tool.cpp:1799-2149]() | Disassemble executable sections |
| 6 | CFR Analysis | [e9tool.cpp:2157-2217]() | Build targets/BBs/functions |
| 7 | Trampolines | [e9tool.cpp:2227-2313]() | Send trampoline definitions |
| 8 | Matching | [e9tool.cpp:2314-2331]() | Match instructions |
| 9 | Patching | [e9tool.cpp:2332-2351]() | Send patch messages (reverse order) |
| 10 | Emission | [e9tool.cpp:2352-2356]() | Generate patched binary |

Sources: [src/e9tool/e9tool.cpp:694-2356](), [src/e9tool/e9frontend.cpp:885](), [src/e9tool/e9frontend.cpp:1337](), [src/e9tool/e9action.cpp:329](), [src/e9tool/e9metadata.cpp:1752]()

## Key Data Structures

The E9Tool Frontend uses several important data structures to represent and process information:

### Action Structure

Actions represent the combination of match expressions and patch specifications:

```mermaid
classDiagram
    class Action {
        MatchExpr* match
        vector~const Patch*~ patch
    }
    
    class MatchExpr {
        MatchOp op
        MatchExpr* lhs
        MatchExpr* rhs
        MatchArg arg
    }
    
    class Patch {
        const char* name
        PatchKind kind
        PatchPos pos
        union {
            int status
            int signal
        }
        const char* filename
        const char* entry
        CallABI abi
        CallJump jump
    }
    
    Action --> "1" MatchExpr: match
    Action --> "*" Patch: patch
```

Sources: [src/e9tool/e9action.h:988-1003](), [src/e9tool/e9action.h:358-388](), [src/e9tool/e9action.h:405-429]()

### ELF Structure

The `ELF` structure represents the parsed binary file and contains all the information needed for disassembly and matching:

```mermaid
classDiagram
    class ELF {
        const char* filename
        const uint8_t* data
        size_t size
        intptr_t base
        intptr_t end
        SectionInfo sections
        SymbolInfo dynsyms
        SymbolInfo syms
        GOTInfo got
        PLTInfo plt
        BinaryType type
        bool reloc
        bool dynlink
    }
    
    class SectionInfo {
        map~const char*, const Elf64_Shdr*~
    }
    
    class SymbolInfo {
        map~const char*, const Elf64_Sym*~
    }
    
    ELF --> "1" SectionInfo: sections
    ELF --> "1" SymbolInfo: dynsyms
    ELF --> "1" SymbolInfo: syms
```

Sources: [src/e9tool/e9elf.h:82-134]()

### Backend Structure

The `Backend` structure represents the connection to the E9Patch backend:

```mermaid
classDiagram
    class Backend {
        FILE* out
        pid_t pid
    }
```

Sources: [src/e9tool/e9tool.cpp:71-75]()

## Integration Points

E9Tool Frontend integrates with various components of the system:

1. **User Interface**: Through command-line options and arguments
2. **E9Patch Backend**: Via JSON-RPC communication for binary rewriting
3. **Plugin System**: Through the plugin API for custom matching and patching
4. **Binary Analysis Tools**: Through CSV file integration for disassembly and control flow information

```mermaid
flowchart TD
    User["User"]-->|"Command-line\nInterface"|E9Tool["E9Tool Frontend"]
    
    E9Tool-->|"JSON-RPC"|E9Patch["E9Patch Backend"]
    
    E9Tool-->|"Plugin API"|Plugins["Custom Plugins"]
    
    ExternalTools["External Binary\nAnalysis Tools"]-->|"CSV Files"|E9Tool
    
    E9Tool-->|"E9Compile"|Instrumentation["Instrumentation\nBinaries"]
    
    E9Patch-->PatchedBinary["Patched Binary"]
```

Sources: [src/e9tool/e9tool.cpp:693-735](), [src/e9tool/e9frontend.cpp:285-358](), [src/e9tool/e9tool.cpp:165-222]()

---

