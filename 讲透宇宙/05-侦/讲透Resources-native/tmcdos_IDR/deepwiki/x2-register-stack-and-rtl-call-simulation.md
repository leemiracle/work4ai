<!-- source: DeepWiki mcp.deepwiki.com · repo tmcdos/IDR · extra page Register, Stack and RTL Call Simulation · fetched 2026-11-16 -->

# Register, Stack and RTL Call Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Decompiler.pas](Decompiler.pas)
- [Def_main.pas](Def_main.pas)

</details>



## Purpose and Scope
This document details the internal mechanisms used by IDR (`Decompiler.pas` and `Def_main.pas`) to track CPU register states, manage the evaluation stack, simulate the x87 Floating Point Unit (FPU) stack, generate local variable names, and translate low-level Delphi RTL helper calls and system routines into high-level Pascal constructs.

---

## 1. Register and Stack Contexts
The decompiler tracks CPU register states across basic blocks using the `Regs` structure (alias of `RegList`) embedded in `TDecompileEnv` [Decompiler.pas:49-70] and manipulated by `TDecompiler` [Decompiler.pas:103-167].

Each register is tracked via the `RINFO` record [Def_main.pas:205-214], which stores:
- `result`: Byte flag indicating state ($0$ = nothing, $1$ = type set, $2$ = type mismatch).
- `source`: Char indicating origin (`'L'` = local variable, `'A'` = argument, `'M'` = memory, `'I'` = immediate).
- `value`: Integer immediate or offset value.
- `_type`: AnsiString representing the data type.

Evaluation stack operations are performed using `Push`, `Pop`, `FGet`, `FSet`, and `FXch` methods defined on `TDecompiler` [Decompiler.pas:123-127, 145-146]. These manage expression trees and intermediate values represented as `PItem` pointers.

Diagram: Natural Language to Code Entity Space for Register and Stack Tracking
```mermaid
graph TD
    A["ConceptualRegisterState"] -->|MappedTo| B["TDecompileEnv.RegInfo"]
    B -->|TypeDefinition| C["Regs"]
    C -->|ArrayElement| D["RINFO"]
    E["EvaluationStack"] -->|ManagedBy| F["TDecompiler.Push"]
    E -->|ManagedBy| G["TDecompiler.Pop"]
    F -->|OperatesOn| H["PItem"]
    G -->|OperatesOn| H
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
Sources: `Decompiler.pas:49-70`, `Decompiler.pas:103-167`, `Def_main.pas:205-214`

---

## 2. FPU Stack Simulation
Floating-point instructions operating on the x87 hardware stack (`ST(0)` through `ST(7)`) are simulated via a dedicated floating register stack (`FStack`) and top-of-stack pointer (`_TOP_`) housed within `TDecompileEnv` and `TDecompiler` [Decompiler.pas:64, 109].

The simulation logic processes x87 instruction opcodes through `SimulateFloatInstruction` [Decompiler.pas:152] and extracts floating-point items from memory or stack frames using `GetFloatItemFromStack` [Decompiler.pas:134].

```mermaid
graph TD
    X87["x87HardwareInstruction"] -->|ProcessedBy| SFI["TDecompiler.SimulateFloatInstruction"]
    SFI -->|Updates| FST["TDecompileEnv.FStack"]
    SFI -->|Modifies| TOP["TDecompiler._TOP_"]
    TOP -->|References| ITM["PItem"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
Sources: `Decompiler.pas:64`, `Decompiler.pas:109`, `Decompiler.pas:134`, `Decompiler.pas:152`

---

## 3. Local Variable Naming
Local variables and temporary allocations within a procedure stack frame are identified and named dynamically using the `TNamer` class and `GetLvarName` function [Decompiler.pas:38-45, 76].

- `TNamer` maintains a `MaxIdx` counter and a `Names` string list to ensure uniqueness among generated identifiers [Decompiler.pas:38-45].
- `MakeName(template)` generates sequential variable identifiers based on provided templates [Decompiler.pas:44].
- `GetLvarName(Ofs, _Type)` resolves stack offsets relative to the base pointer (`ebp`) into readable local variable names (e.g., `Loc_4`, `Arg_0`) linked with their inferred Delphi types [Decompiler.pas:76].

Sources: `Decompiler.pas:38-45`, `Decompiler.pas:76`

---

## 4. Translation of RTL Helper Calls and System Constructs
Delphi compiler idioms and runtime library (RTL) helper functions (such as string concatenations, dynamic array initializers, typecasts, and `Format` calls) are intercepted during instruction simulation and converted into equivalent Pascal syntax.

- `SimulateSysCall(name, procAdr, instrLen)` identifies known RTL/system procedures by name or address [Decompiler.pas:165].
- `GetSysCallAlias(AName)` maps internal RTL mangled helper names to clean Pascal equivalents [Decompiler.pas:140].
- `SimulateFormatCall` handles `SysUtils.Format` and related string-formatting routines by reconstructing argument arrays from stack pushes [Decompiler.pas:153].
- `SimulateCall` dispatches standard procedure and method calls, updating the register and stack context accordingly [Decompiler.pas:151].

Diagram: Natural Language to Code Entity Space for RTL Call Translation
```mermaid
graph TD
    RTL["RawRTLCallInstruction"] -->|InterceptedBy| SSC["TDecompiler.SimulateSysCall"]
    SSC -->|ResolvedVia| GSA["TDecompiler.GetSysCallAlias"]
    SSC -->|HandlesFormat| SFC["TDecompiler.SimulateFormatCall"]
    SSC -->|Dispatches| SC["TDecompiler.SimulateCall"]
    SC -->|Outputs| PAS["PascalConstructOutput"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
Sources: `Decompiler.pas:140`, `Decompiler.pas:151`, `Decompiler.pas:153`, `Decompiler.pas:165`

---

