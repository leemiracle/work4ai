<!-- source: DeepWiki mcp.deepwiki.com · repo extremecoders-re/re-list · page 7 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope
This section defines domain-specific terminology used across the `re-list` catalog and binary analysis literature. It bridges high-level reverse engineering concepts (such as concolic execution, abstract interpretation, and lifting) to concrete tool implementations documented in the repository [README.md:1-62]().

---

## 7.1. Execution and Runtime Analysis Terms

* **DBI (Dynamic Binary Instrumentation)**: A runtime code manipulation technique that injects custom analysis or instrumentation code into a target binary while it executes, without requiring source code [README.md:35-36](). Example tooling includes DynamoRIO [README.md:35-36]() and Cannoli [README.md:23-24]().
* **DSE / Concolic (Dynamic Symbolic Execution)**: An automated software testing and analysis technique that combines concrete execution on actual inputs with symbolic execution to systematically explore execution paths and generate test cases or exploit payloads [README.md:7-8]() [README.md:21-22](). Implemented in frameworks like Angr [README.md:7-8]() and BitBlaze [README.md:21-22]().
* **VMI (Virtual Machine Introspection)**: A monitoring technique where an external entity (hypervisor, library, or host process) inspects the memory, registers, and hardware events of a running guest virtual machine without interacting with the guest OS kernel [README.md:53-54]() [README.md:61-62](). Key implementations include IceBox [README.md:53-54]() and libvmi [README.md:61-62]().
* **Record-and-Replay**: A technique that captures nondeterministic events (e.g., system calls, hardware interrupts, thread interleavings) during a live execution session so that the exact execution path can be deterministically reproduced for debugging and forensic analysis [README.md:23-24]().
* **QEMU TCG (Tiny Code Generator)**: QEMU’s internal dynamic binary translator component that translates guest architecture instructions into a compiler-independent intermediate representation before emitting host machine code [README.md:23-24]() [README.md:31-32]().

```mermaid
graph TD
    RuntimeAnalysis["Runtime Analysis Domain"] --> DBI["DBI: DynamoRIO"]
    RuntimeAnalysis --> Concolic["DSE/Concolic: Angr"]
    RuntimeAnalysis --> VMI["VMI: IceBox & libvmi"]
    RuntimeAnalysis --> Emulation["QEMU TCG: Cannoli & DECAF"]
    
    DBI --> CodeDynamoRIO["README.md:35-36"]
    Concolic --> CodeAngr["README.md:7-8"]
    VMI --> CodeIceBox["README.md:53-54"]
    Emulation --> CodeCannoli["README.md:23-24"]
```
*Sources: [README.md:7-8](), [README.md:23-24](), [README.md:31-32](), [README.md:35-36](), [README.md:53-54](), [README.md:61-62]()*

---

## 7.2. Transformation, IR, and Lifters

* **Lifting**: The process of translating low-level, architecture-dependent machine code instructions (e.g., x86, ARM) into a higher-level intermediate representation or compiler IR (e.g., LLVM bitcode) [README.md:9-10]() [README.md:13-14](). Exemplified by ANVILL [README.md:9-10]() and BARF [README.md:13-14]().
* **IR (Intermediate Representation)**: A platform-agnostic data structure or language designed to represent program semantics uniformly, enabling language- and architecture-independent analysis [README.md:47-48]() [README.md:49-50](). Exemplified by GTIRB [README.md:47-48]() and Haybale [README.md:49-50]().
* **LLVM Bitcode / IR**: A static single assignment (SSA) based intermediate representation used by the LLVM compiler infrastructure, which serves as a foundation for advanced program optimization and decompilation [README.md:9-10]() [README.md:49-50]().
* **MLIR (Multi-Level Intermediate Representation)**: An extensible compiler infrastructure subproject that facilitates the design and integration of multiple hierarchical IR levels within a single compiler toolchain.
* **ESIL (Evaluation Simulation Intermediate Language)**: Radare2’s register-transfer language used to emulate CPU instruction semantics for symbolic execution and emulation [README.md:41-42](). Used by esilsolve [README.md:41-42]().
* **RREIL / REIL (Reduced Register Transfer Language)**: Low-level intermediate representations that break complex machine instructions down into a small set of primitive operations (e.g., load, store, arithmetic, jumps) [README.md:13-14]() [README.md:19-20](). Utilized by Bindead [README.md:19-20]() and BARF [README.md:13-14]().
* **Sleigh**: Ghidra’s domain-specific specification language used to describe processor architectures, instruction decoding, and semantics.
* **Static Rewriting**: The process of modifying compiled binaries directly (adding, removing, or altering instructions and data sections) without executing them [README.md:47-48](). Facilitated by GTIRB [README.md:47-48]().

```mermaid
graph TD
    Lifters["Lifters: ANVILL & BARF"] --> IRTransform["IR Conversion"]
    IRTransform --> LLVMIR["LLVM Bitcode: haybale"]
    IRTransform --> BinaryIR["GTIRB IR Format"]
    IRTransform --> LowIR["RREIL/REIL: Bindead"]
    
    Lifters --> CodeANVILL["README.md:9-10"]
    LLVMIR --> CodeHaybale["README.md:49-50"]
    BinaryIR --> CodeGTIRB["README.md:47-48"]
    LowIR --> CodeBindead["README.md:19-20"]
```
*Sources: [README.md:9-10](), [README.md:13-14](), [README.md:19-20](), [README.md:47-48](), [README.md:49-50]()*

---

## 7.3. Static Analysis and Verification Concepts

* **Taint Analysis**: A static or dynamic analysis technique that tracks the flow of untrusted or "tainted" input data through program variables, memory regions, and registers to identify security vulnerabilities [README.md:17-18](). Implemented in BinCAT [README.md:17-18]().
* **Abstract Interpretation**: A sound theory of semantic approximation of computer programs, enabling static analysis tools to deduce program properties (such as value ranges and invariants) without executing the program [README.md:19-20]() [README.md:57-58](). Used in Bindead [README.md:19-20]() and Jakstab [README.md:57-58]().
* **SMT Solver (Satisfiability Modulo Theories)**: Automated mathematical reasoning engines used to determine whether a system of logical formulas is satisfiable over various background theories (e.g., linear arithmetic, bit-vectors) [README.md:13-14]() [README.md:43-44](). Integrated into BARF [README.md:13-14]() and Falcon [README.md:43-44]().
* **Symbolic Constraints**: Mathematical conditions placed on symbolic variables during symbolic execution to represent branching conditions or program boundaries [README.md:43-44]().
* **CFG (Control Flow Graph)**: A directed graph representation of all paths that might be traversed through a program during its execution, essential for basic block analysis and decompilation [README.md:57-58](). Recovered reliably by Jakstab [README.md:57-58]().

```mermaid
graph TD
    StaticAnalysis["Static Analysis Domain"] --> Taint["Taint Analysis: BinCAT"]
    StaticAnalysis --> AbsInt["Abstract Interpretation: Bindead & Jakstab"]
    StaticAnalysis --> SMT["SMT Solvers: BARF & Falcon"]
    StaticAnalysis --> CFG["CFG Recovery: Jakstab"]
    
    Taint --> CodeBinCAT["README.md:17-18"]
    AbsInt --> CodeJakstab["README.md:57-58"]
    SMT --> CodeFalcon["README.md:43-44"]
    CFG --> CodeJakstabCFG["README.md:57-58"]
```
*Sources: [README.md:13-14](), [README.md:17-18](), [README.md:19-20](), [README.md:43-44](), [README.md:57-58]()*

---

## 7.4. Ecosystem Interfaces and Extensions

* **Ghidra**: A popular open-source reverse engineering suite developed by the NSA, featuring a rich GUI, decompilers, and architecture plugins written using Sleigh.
* **Radare2**: A portable, modular reverse engineering framework featuring a command-line interface, hex editor, disassembler, and emulation engine via ESIL [README.md:41-42](). Extended by Cutter [README.md:27-28]() and esilsolve [README.md:41-42]().
* **IDA Plugin**: External software modules integrated into IDA Pro to extend its native disassembly, type reconstruction, and static analysis capabilities [README.md:17-18](). Exemplified by BinCAT [README.md:17-18]().

```mermaid
graph TD
    Ecosystem["Ecosystem & GUI Tools"] --> Radare2["Radare2 Core Engine"]
    Radare2 --> CutterGUI["Cutter Qt/C++ GUI"]
    Radare2 --> EsilSolveLib["esilsolve Framework"]
    Ecosystem --> IDAPlugin["IDA Pro Integration"]
    IDAPlugin --> BinCATPlugin["BinCAT Toolkit"]
    
    Radare2 --> CodeRadare["README.md:41-42"]
    CutterGUI --> CodeCutter["README.md:27-28"]
    EsilSolveLib --> CodeEsilsolve["README.md:41-42"]
    BinCATPlugin --> CodeBinCAT["README.md:17-18"]
```
*Sources: [README.md:17-18](), [README.md:27-28](), [README.md:41-42]()*