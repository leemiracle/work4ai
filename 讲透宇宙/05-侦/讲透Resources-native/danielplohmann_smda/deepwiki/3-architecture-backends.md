<!-- source: DeepWiki mcp.deepwiki.com · repo danielplohmann/smda · page 3 Architecture Backends · fetched 2026-11-16 -->

# Architecture Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/smda/common/arch/ArchBackend.py](src/smda/common/arch/ArchBackend.py)

</details>



This page provides an overview of the `ArchBackend` interface [src/smda/common/arch/ArchBackend.py:29-38]() and the supported architecture backends in SMDA: Intel x86/x64, AArch64, CIL/.NET, Dalvik (Android DEX), and ARM (32-bit). As a parent reference page, it maintains a high-level focus and links to child pages for detailed technical deep-dives.

---

## The ArchBackend Interface and Engine Delegation

The `RecursiveDisassembler` serves as the architecture-agnostic control-flow recovery engine [src/smda/common/arch/ArchBackend.py:1-7](). To support multiple instruction sets without coupling the core engine to any specific architecture, SMDA relies on the `ArchBackend` abstract base class [src/smda/common/arch/ArchBackend.py:29-38](). Concrete backends implement architecture-specific collaborator factories and analysis routines [src/smda/common/arch/ArchBackend.py:35-87]().

Title: Engine Delegation and Backend Architecture
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        RD["RecursiveDisassembler"]
        FCM_Base["FunctionCandidateManager"]
    end

    subgraph "CodeEntitySpace"
        AB["ArchBackend"]
        
        subgraph "IntelBackend"
            X86B["X86Backend"]
            X86FCM["FunctionCandidateManager"]
        end

        subgraph "AArch64Backend"
            A64B["AArch64Backend"]
            A64FCM["AArch64FunctionCandidateManager"]
        end
    end

    RD -- "delegates to" --> AB
    AB <|-- X86B
    AB <|-- A64B
    FCM_Base <|-- X86FCM
    FCM_Base <|-- A64FCM
```
Sources: [src/smda/common/arch/ArchBackend.py:1-38](), [src/smda/common/FunctionCandidate.py:1-23]()

The interface defines hooks for Capstone instantiation (`createCapstone`), TF-IDF scoring models (`createTfIdf`), function candidate management (`createCandidateManager`), per-function analysis states (`createAnalysisState`), indirect branch analyzers (`createJumpTableAnalyzer`, `createIndirectCallAnalyzer`), and instruction-level control-flow analysis (`analyzeInstruction`) [src/smda/common/arch/ArchBackend.py:36-87]().

Sources: [src/smda/common/arch/ArchBackend.py:29-87]()

---

## Supported Architecture Backends

### Intel x86/x64 Backend <a id="3.1"></a>
The Intel backend (`X86Backend`) supports 32-bit and 64-bit x86 architectures [src/smda/intel/X86Backend.py:161-164](). It manages instruction classification and drives sophisticated heuristics such as `JumpTableAnalyzer` [src/smda/intel/X86Backend.py:28]() and `IndirectCallAnalyzer` [src/smda/intel/X86Backend.py:27](). Function candidates are seeded using extensive prologue signatures, exception records (`.pdata`), and gap scanning.

For details, see [Intel x86/x64 Backend](#3.1).

### AArch64 Backend <a id="3.2"></a>
Tailored for ARM 64-bit binaries across ELF, Mach-O, and PE formats, the AArch64 backend handles fixed-width instruction decoding, Pointer Authentication Codes (PAC), and Branch Target Identification (BTI) landing pads. It includes constant propagation to resolve `adrp`/`add` sequences for data references and Global Offset Table (GOT) thunks.

For details, see [AArch64 Backend](#3.2).

### CIL (.NET) Backend <a id="3.3"></a>
The CIL backend operates on managed .NET bytecode rather than native machine code. It interacts with `dnfile` and `dncil` to parse metadata tables (such as `MethodDef`), handle exception handler ranges, resolve metadata tokens for API calls, and maintain report determinism despite malformed inputs.

For details, see [CIL (.NET) Backend](#3.3).

### Dalvik (Android DEX) Backend <a id="3.4"></a>
The Dalvik backend processes Android DEX bytecode. It implements `DalvikOpcodeDecoder` for LEB128 parsing and instruction decoding, manages control-flow edges for `packed-switch` and `sparse-switch` constructs, tracks exception handling blocks (`try_blocks`), and applies heuristics for string references.

For details, see [Dalvik (Android DEX) Backend](#3.4).

### ARM (32-bit) Backend <a id="3.5"></a>
The ARM (32-bit) backend handles 32-bit ARM and Thumb instruction sets. It provides its own `ArmDisassembler`, `ArmBackend`, and `ArmInstructionEscaper`. This backend includes definitions for instruction classification, a `FunctionCandidateManager` for discovering function starts, and dataflow analysis specific to ARM, supporting both Thumb and ARM modes.

For details, see [ARM (32-bit) Backend](#3.5).

Sources: [src/smda/common/arch/ArchBackend.py:29-117](), [src/smda/intel/X86Backend.py:161-191]()

---

## Instruction Set Probing and Candidate Scoring

When analyzing unmapped raw buffers or memory dumps without format headers, SMDA invokes instruction set probes and candidate management logic [src/smda/Disassembler.py:1-20](). Furthermore, all discovered function starts are evaluated by architecture-neutral and architecture-specific scoring routines within `FunctionCandidate` [src/smda/common/FunctionCandidate.py:14-23]().

Title: Probing and Candidate Scoring Architecture
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        BufferInput["RawBufferInput"]
        ScoreEval["CandidateScoring"]
        UnsupportedIS["UnsupportedInstructionSetDetection"]
    end

    subgraph "CodeEntitySpace"
        FC["FunctionCandidate"]
        FC_Mgr["FunctionCandidateManager"]
        CalcScore["calculateScore"]
        GetScore["getFunctionStartScore"]
        DetectIS["detectUnsupportedInstructionSet"]
        ReturnSignatures["RETURN_SIGNATURES"]
    end

    BufferInput --> FC_Mgr
    FC_Mgr --> FC
    FC --> CalcScore
    CalcScore --> GetScore
    CalcScore --> ScoreEval
    BufferInput --> DetectIS
    DetectIS --> ReturnSignatures
    DetectIS --> UnsupportedIS
```
Sources: [src/smda/Disassembler.py:1-20](), [src/smda/common/FunctionCandidate.py:14-23](), [src/smda/common/instruction_set_probe.py:41-53]()

The `calculateScore` method combines symbol presence, exception handlers, stub flags, language specifics, and architecture prologue matching scores (`getFunctionStartScore`) to order the priority queue of functions to explore [src/smda/common/FunctionCandidate.py:87-166](). For raw buffers without headers, SMDA employs heuristics to detect unsupported instruction sets like MIPS, PowerPC, SPARC, Nios II, OpenRISC, SH4, M68K, and Xtensa [src/smda/common/instruction_set_probe.py:41-53](). This detection relies on identifying dense runs of architecture-specific function return patterns within a sliding window, while also filtering out patterns that appear to be UTF-16 text [src/smda/common/instruction_set_probe.py:40-69]().

Sources: [src/smda/common/FunctionCandidate.py:87-166](), [tests/testFunctionCandidateBelowBase.py:8-13](), [src/smda/common/instruction_set_probe.py:1-132](), [tests/testUnsupportedInstructionSetProbe.py:75-78]()

---

