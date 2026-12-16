<!-- source: DeepWiki mcp.deepwiki.com · repo tmcdos/IDR · page 6 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Decompiler.pas](Decompiler.pas)
- [Def_main.pas](Def_main.pas)
- [Disasm.pas](Disasm.pas)
- [Misc.pas](Misc.pas)

</details>



This page provides definitions for key terms and concepts used within the IDR (Interactive Delphi Reconstructor) codebase, along with relevant code pointers to aid understanding of their implementation and usage.

### BJL (Branch-Jump-Loop)
BJL refers to the analysis and reconstruction of control flow structures, specifically branches, jumps, and loops, within the decompilation process. The `TDecompileEnv` class contains methods dedicated to this analysis, such as `GetBJLRange`, `CreateBJLSequence`, `UpdateBJLList`, and `BJLAnalyze` [Decompiler.pas:84-88](). These methods are crucial for transforming low-level assembly jumps into high-level structured programming constructs like `if/else`, `for`, `while`, and `repeat` loops.

**Diagram: BJL Control Flow Reconstruction**
```mermaid
graph TD
    A[Start Decompilation] --> B{Instruction at current address?};
    B -- Yes --> C[Analyze Instruction];
    C --> D{Is it a Jump/Branch?};
    D -- Yes --> E[Identify Jump Target];
    E --> F[Determine Branch Type (Conditional/Unconditional)];
    F --> G[Call TDecompileEnv.GetBJLRange];
    G --> H[Call TDecompileEnv.CreateBJLSequence];
    H --> I[Call TDecompileEnv.UpdateBJLList];
    I --> J[Call TDecompileEnv.BJLAnalyze];
    J --> K{Pattern Matched?};
    K -- Yes --> L[Reconstruct High-Level Control Flow (e.g., IF, LOOP)];
    K -- No --> M[Handle as unstructured jump];
    L --> N[Continue Decompilation];
    M --> N;
    B -- No --> N;
    N --> O[End Decompilation];
```
Sources:
* [Decompiler.pas:84-88]()

### BPL (Borland Package Library)
BPL files are dynamically loadable packages used by Delphi applications, similar to DLLs. IDR can detect and analyze BPL exports as part of its heuristic pattern matching [Decompiler.pas:1-168]().

Sources:
* [Decompiler.pas:1-168]()

### cfSkip
`cfSkip` is a flag within the `TCFlags` enumeration [Def_main.pas:110]() used to mark instructions that should be skipped during certain analysis passes, particularly in the decompiler. This flag helps in optimizing the decompilation process by avoiding redundant analysis of already processed or irrelevant instructions.

Sources:
* [Def_main.pas:110]()

### DCU (Delphi Compiled Unit)
DCU files are compiled Delphi unit files. While IDR primarily works with compiled executables, understanding the structure of DCU files is fundamental to Delphi reverse engineering, as they contain compiled Pascal code and metadata. IDR's analysis engines implicitly deal with the concepts derived from DCU compilation, such as RTTI and VMTs.

Sources:
* [Def_main.pas:1-221]()

### DisType
`DisType` is an enumeration [Disasm.pas:8-22]() that defines the various processor architectures supported by the disassembler, such as `distX86` (Intel x86 32-bit mode), `distMips`, `distArm`, etc. This allows the disassembler to correctly interpret machine code for different CPU types.

Sources:
* [Disasm.pas:8-22]()

### EurekaLog
EurekaLog is a popular exception tracer and bug reporting tool for Delphi applications. Its presence in the build configuration (`Idr.dof`) suggests that IDR itself uses EurekaLog for error reporting and debugging during its development and operation.

Sources:
* [Decompiler.pas:1-168]()

### FStack
`FStack` refers to the floating-point register stack, specifically within the context of the decompiler's simulation of CPU state. The `TDecompileEnv` class has a `FStack` member [Decompiler.pas:61]() of type `Regs` to track the state of floating-point registers during decompilation. The `TDecompiler` class also has methods like `FPush`, `FPop`, `FGet`, `FSet`, and `FXch` [Decompiler.pas:123-127]() to manipulate this stack, and `SimulateFloatInstruction` [Decompiler.pas:152]() to handle floating-point operations.

**Diagram: Floating-Point Stack Simulation**
```mermaid
graph TD
    A[Decompiler] --> B[TDecompileEnv.FStack];
    B --> C[Regs (Floating-Point Registers)];
    C --> D[TDecompiler.FPush(item)];
    C --> E[TDecompiler.FPop(): PITEM];
    C --> F[TDecompiler.FGet(idx): PItem];
    C --> G[TDecompiler.FSet(idx, val)];
    C --> H[TDecompiler.FXch(idx1, idx2)];
    A --> I[SimulateFloatInstruction(curAdr)];
    I --> C;
```
Sources:
* [Decompiler.pas:61]()
* [Decompiler.pas:123-127]()
* [Decompiler.pas:152]()

### IDC (IDA Pro Script)
IDC refers to the scripting language used by IDA Pro, a widely used disassembler and debugger. IDR includes functionality to generate IDC scripts (`IDCGen.pas`) [Misc.pas:1-132](), allowing its analysis results to be imported and further processed within IDA Pro.

Sources:
* [Misc.pas:1-132]()

### IDP (IDR Project File)
IDP is the proprietary project file format used by IDR to save its analysis results, metadata, and user annotations. The `idp2txt` utility [Misc.pas:1-132]() is a standalone tool designed to convert these IDP project files into a human-readable text format.

Sources:
* [Misc.pas:1-132]()

### KB (Knowledge Base)
The Knowledge Base (`KnowledgeBase.pas`) is a central component of IDR that stores signatures, type definitions, and other recognized patterns. It's used for identifying known library functions, data structures, and compiler idioms. The `Def_know` unit [Misc.pas:5]() defines structures and constants related to the knowledge base.

Sources:
* [Misc.pas:5]()

### LKind
`LKind` is an enumeration [Def_main.pas:24-76]() defined in `Def_main.pas` that represents the various kinds of types recognized by IDR. This includes fundamental types like `ikInteger`, `ikChar`, `ikFloat`, and `ikString`, as well as Delphi-specific types such as `ikClass`, `ikMethod`, `ikLString`, `ikDynArray`, `ikVMT`, and `ikInterface`. It also includes internal IDR-specific classifications like `ikRefine` (for code that needs further analysis), `ikLoc` (local variable), `ikData`, and `ikFixup`. The `GetTypeKind` function [Misc.pas:79]() in `Misc.pas` can determine the `LKind` of a given type name.

**Table: Selected LKind Values and Descriptions**

| LKind Value | Description |
|---|---|
| `ikUnknown` | User-defined or unrecognized type |
| `ikInteger` | Integer type |
| `ikFloat` | Floating-point type |
| `ikString` | ShortString type |
| `ikClass` | Class type |
| `ikMethod` | Method type |
| `ikLString` | AnsiString type |
| `ikDynArray` | Dynamic array type |
| `ikUString` | UnicodeString type (Delphi 2009+) |
| `ikVMT` | Virtual Method Table |
| `ikProc` | Procedure |
| `ikFunc` | Function |
| `ikLoc` | Local variable |
| `ikData` | Data segment |
| `ikFixup` | Relocation/Fixup entry |

Sources:
* [Def_main.pas:24-76]()
* [Misc.pas:79]()

### MDisasm
`MDisasm` refers to the Microsoft Disassembler library (`dis.dll`) that IDR wraps to perform the actual instruction disassembly. The `Disasm.pas` unit [Disasm.pas:1-1154]() provides the interface and structures for interacting with this external library, including the `TDIS` class [Disasm.pas:170]() which represents the disassembler object.

Sources:
* [Disasm.pas:1-1154]()
* [Disasm.pas:170]()

### RTTI (Run-Time Type Information)
RTTI is a Delphi feature that allows an application to query the type of an object at runtime. IDR extracts RTTI information (`cfRTTI` flag [Def_main.pas:86]()) to reconstruct class hierarchies, method tables, and property information, which is crucial for accurate decompilation and understanding object-oriented Delphi applications. The `GetRTTIRecordSize` function [Misc.pas:80]() in `Misc.pas` is used to determine the size of an RTTI record.

Sources:
* [Def_main.pas:86]()
* [Misc.pas:80]()

### TCFlags
`TCFlags` is a set of flags [Def_main.pas:78-112]() used throughout IDR to mark properties of code addresses or instructions. These flags provide detailed information about the nature of the code or data at a specific address, guiding various analysis passes. Examples include `cfCode` (marks code), `cfData` (marks data), `cfCall` (marks a call instruction), `cfProcStart` (marks the beginning of a procedure), `cfRTTI` (marks RTTI data), `cfLoop` (marks a loop), and `cfSkip` (marks an instruction to be skipped). Functions like `SetFlag`, `ClearFlag`, and `IsFlagSet` [Misc.pas:102-103]() are used to manage these flags.

**Diagram: TCFlags Usage in Analysis**
```mermaid
graph TD
    A[Binary Analysis Engine] --> B{Instruction Address?};
    B -- Yes --> C[Read TCFlags for Address];
    C --> D{Is cfCode Set?};
    D -- Yes --> E[Perform Code Analysis];
    D -- No --> F{Is cfData Set?};
    F -- Yes --> G[Perform Data Analysis];
    F -- No --> H{Is cfRTTI Set?};
    H -- Yes --> I[Extract RTTI Information];
    H -- No --> J{Is cfSkip Set?};
    J -- Yes --> K[Skip Instruction];
    J -- No --> L[Default Handling];
    E --> M[Update Flags (e.g., cfCall, cfProcStart)];
    G --> M;
    I --> M;
    K --> M;
    L --> M;
    M --> N[Continue Analysis];
```
Sources:
* [Def_main.pas:78-112]()
* [Misc.pas:102-103]()

### TDisInfo
`TDisInfo` is a record structure [Decompiler.pas:110]() (likely defined in `Def_disasm.pas` but not shown in the provided snippet) that holds the detailed information about a disassembled instruction. It's populated by the disassembler (`MDisasm`) and used by the decompiler (`TDecompiler`) to interpret the instruction's opcode, operands, and other attributes. The `TDecompiler` class has a `DisaInfo` member of this type [Decompiler.pas:110]().

Sources:
* [Decompiler.pas:110]()

### TRMTA (Termination Type)
`TRMTA` is an enumeration [Disasm.pas:25-44]() that describes the architecture-dependent termination type of a basic block of instructions. It indicates how a block of code ends, such as `trmtaFallThrough` (execution continues to the next instruction), `trmtaJmpNear` (a near jump), `trmtaRet` (a return instruction), or `trmtaCallNear32` (a 32-bit near call). This information is crucial for control flow analysis.

Sources:
* [Disasm.pas:25-44]()

### VMT (Virtual Method Table)
VMTs are a core component of Delphi's object-oriented programming model, used to implement polymorphism. A VMT is a table of pointers to the virtual methods of a class. IDR identifies and analyzes VMTs (`cfVTable` flag [Def_main.pas:109]()) to reconstruct class hierarchies and method dispatch mechanisms. The `VmtListRec` record [Def_main.pas:190]() stores information about identified VMTs, including their address and name. The `GetStopAt` function [Misc.pas:75]() might be related to VMT analysis.

Sources:
* [Def_main.pas:109]()
* [Def_main.pas:190]()
* [Misc.pas:75]()

### XRef (Cross-Reference)
XRef refers to cross-references, which are links between different parts of the code or data. For example, a call instruction to a function creates a cross-reference from the call site to the function's entry point. IDR tracks XRefs to understand code relationships. The `AddFieldXref` procedure [Misc.pas:19]() is used to add cross-references for fields.

Sources:
* [Misc.pas:19]()