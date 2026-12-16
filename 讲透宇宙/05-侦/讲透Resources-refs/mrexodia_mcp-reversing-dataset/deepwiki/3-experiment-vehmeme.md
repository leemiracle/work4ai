<!-- source: DeepWiki mcp.deepwiki.com · repo mrexodia/mcp-reversing-dataset · page 3 Experiment: VEHMeme · fetched 2026-11-16 -->

# Experiment: VEHMeme

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VEHMeme/README.md](VEHMeme/README.md)

</details>



This page provides an overview of the **VEHMeme** experiment, a CTF challenge created by Brit and xenocidewiki (`[VEHMeme/README.md:1-3]()`). The challenge features a custom virtual machine implemented via Vectored Exception Handling (VEH) inside a Portable Executable (`VEHMeme.exe`) (`[VEHMeme/README.md:17-19]()`). 

The analysis workflow follows a strict methodology defined in the challenge prompt: analyzing all entry points, inspecting and annotating decompiled code, renaming variables and functions, refining data types, using `convert_number` instead of manual base conversion, and concluding with a comprehensive report (`[VEHMeme/README.md:5-16]`).

For detailed technical breakdowns, refer to the child pages:
- [VEHMeme.exe PE Structure](#3.1)
- [VEH Virtual Machine and Flag Validation](#3.2)
- [Task History and Tool Trace](#3.3)

Sources: `[VEHMeme/README.md:1-23]()`

---

## High-Level Architecture and Code Entity Mapping

The following diagram bridges the natural language description of the VEHMeme challenge setup and prompt rules to the actual binary input and analysis targets handled via the MCP server interface.

```mermaid
graph TD
    A["ChallengePrompt"] -->|DefinesStrategy| B["MCPAnalysisWorkflow"]
    B -->|EnumeratesEntryPoints| C["VEHMeme.exe"]
    C -->|ExposesPEStructure| D["VEHMeme.exe PE Structure"]
    C -->|ExecutesVEHVirtualMachine| E["VEH Virtual Machine and Flag Validation"]
    B -->|LogsSession| F["Task History and Tool Trace"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 3.1: Natural language prompt rules mapping to the VEHMeme analysis components.*

Sources: `[VEHMeme/README.md:1-23]()`

---

## 3.1. VEHMeme.exe PE Structure

The binary `VEHMeme.exe` utilizes standard Portable Executable structures along with specific Windows APIs to establish its Vectored Exception Handling mechanism (`[VEHMeme/README.md:17-19]()`). Key areas of interest in the PE structure include section layouts, import tables referencing exception handling and resource management, and embedded string artifacts including the PDB path.

For deep technical details on sections, imports (`AddVectoredExceptionHandler`, resource APIs, `VirtualAlloc`), strings, and debugging paths, see [VEHMeme.exe PE Structure](#3.1).

Sources: `[VEHMeme/README.md:1-23]()`

---

## 3.2. VEH Virtual Machine and Flag Validation

The core execution logic of `VEHMeme.exe` relies on a custom virtual machine driven by Vectored Exception Handling (`[VEHMeme/README.md:17-19]()`). Initialization occurs via TLS callbacks (`TlsCallback_0`), loading an encrypted resource payload that is decrypted using byte operations (such as `0x69` and `0xA`). Exception codes serve as custom opcodes for the virtual machine, which evaluates user input against a verification buffer before invoking exit routines (`print_result_and_exit`).

For comprehensive documentation on the VM architecture, opcode semantics, and verification routines, see [VEH Virtual Machine and Flag Validation](#3.2).

Sources: `[VEHMeme/README.md:1-23]()`

---

## 3.3. Task History and Tool Trace

Analysis of `VEHMeme.exe` was conducted iteratively using IDA Pro MCP tools under the direction of Claude 3.7 Sonnet (`[VEHMeme/README.md:5-23]()`). The task history documents chronological steps taken during function renaming, type adjustments, variable scope management, and exception handler tracing.

For the full chronological breakdown of tool calls, renames, and session notes, see [Task History and Tool Trace](#3.3).

Sources: `[VEHMeme/README.md:5-23]()`

---

