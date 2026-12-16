<!-- source: DeepWiki mcp.deepwiki.com · repo jjyg/metasm · page 5 Disassembly Engine · fetched 2026-11-16 -->

# Disassembly Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metasm/disassemble.rb](metasm/disassemble.rb)
- [metasm/disassemble_api.rb](metasm/disassemble_api.rb)
- [samples/dasm-plugins/deobfuscate.rb](samples/dasm-plugins/deobfuscate.rb)
- [samples/dasm-plugins/gui_hide_nops.rb](samples/dasm-plugins/gui_hide_nops.rb)
- [samples/dasm-plugins/selfmodify.rb](samples/dasm-plugins/selfmodify.rb)

</details>



The Metasm disassembly engine is a core static analysis subsystem that transforms raw binary data or executable containers into structured control flow graphs, decoded instructions, cross-references, and high-level function abstractions. It supports recursive-descent disassembly, symbolic back-tracing, and dataflow analysis across multiple CPU architectures.

For detailed information, refer to the child pages covering the disassembler core, dataflow, persistence, and plugins.

---

## 5.1 Disassembler Core and Data Model

The disassembler manages a hierarchical data model representing the parsed binary code space. Individual instructions are wrapped in `DecodedInstruction` structures containing opcode metadata and binary length [metasm/disassemble.rb:12-30](). These instructions are grouped into contiguous basic blocks called `InstructionBlock`, which track incoming and outgoing control flow edges (`from_normal`, `to_normal`, `from_subfuncret`, etc.) [metasm/disassemble.rb:147-196](). Higher-level routines are encapsulated by `DecodedFunction`, while memory references and backward slices are tracked via `Xref` and `BacktraceTrace` classes [metasm/disassemble.rb:91-145]().

The engine utilizes two primary disassembly loops: a comprehensive recursive descent parser (`disassemble`) that evaluates control flow and indirect jumps, and a high-speed linear or bounded sweep (`disassemble_fast`) for rapid code extraction.

For details, see [Disassembler Core and Data Model](#5.1).

```mermaid
graph TD
    Disassembler["Disassembler"] --> DecodedInstruction["DecodedInstruction"]
    Disassembler --> InstructionBlock["InstructionBlock"]
    Disassembler --> DecodedFunction["DecodedFunction"]
    InstructionBlock --> DecodedInstruction
    DecodedInstruction --> Xref["Xref"]
    InstructionBlock --> BacktraceTrace["BacktraceTrace"]
```
*Sources: `metasm/disassemble.rb:12-196`*

---

## 5.2 Backtracking and Dataflow Analysis

To resolve indirect control flow, table lookups, and stack-based variable accesses, the disassembly engine incorporates a symbolic backtracking subsystem. Driven by methods like `backtrace_walk`, it traces register and memory expressions backward through basic blocks to determine immediate values and memory pointers. This subsystem also handles self-modifying code (SMC) patterns by emulating write operations on a Copy-on-Write data layer (`CoWData`) and dynamically generating virtual code sections [samples/dasm-plugins/selfmodify.rb:15-155]().

For details, see [Backtracking and Dataflow Analysis](#5.2).

```mermaid
graph TD
    Target["TargetAddress"] --> BacktraceWalk["Disassembler#backtrace_walk"]
    BacktraceWalk --> ResolveIndirection["IndirectionResolution"]
    ResolveIndirection --> RegisterTracing["RegisterTracing"]
    RegisterTracing --> SMC["SMC::emu / CoWData"]
```
*Sources: `samples/dasm-plugins/selfmodify.rb:15-155`*

---

## 5.3 Disassembler API and Persistence

Metasm provides user-friendly APIs for scripting and manipulating disassembly sessions [metasm/disassemble_api.rb:6-235](). Developers can manage labels, inject comments (`add_comment`) [metasm/disassemble_api.rb:138-143](), query block and function boundaries (`block_at`, `function_at`) [metasm/disassemble_api.rb:158-168](), and integrate C header definitions and type structures to cast memory offsets. Sessions can be serialized and restored using file persistence methods like `save_file` and `load`.

For details, see [Disassembler API and Persistence](#5.3).

```mermaid
graph TD
    DasmAPI["Disassembler API"] --> LabelMgmt["LabelManagement"]
    DasmAPI --> CTypeInt["CHeaderTypeIntegration"]
    DasmAPI --> Persistence["save_file / load Serialization"]
```
*Sources: `metasm/disassemble_api.rb:6-235`*

---

## 5.4 Disassembler Plugins

The engine is extensible via modular plugins located in `samples/dasm-plugins/`. These extensions implement automated deobfuscation pattern matching [samples/dasm-plugins/deobfuscate.rb:43-176](), GUI enhancements such as hiding NOP instructions (`gui_hide_nops.rb`) [samples/dasm-plugins/gui_hide_nops.rb:8-20](), cross-reference scanners, binary patching helpers, and C++ symbol demangling.

For details, see [Disassembler Plugins](#5.4).

```mermaid
graph TD
    PluginDir["samples/dasm-plugins/"] --> Deobfuscate["deobfuscate.rb PatternEngine"]
    PluginDir --> SMCPlugin["selfmodify.rb SMCHandler"]
    PluginDir --> GUIPlugin["gui_hide_nops.rb ViewModifiers"]
```
*Sources: `samples/dasm-plugins/deobfuscate.rb:43-176`, `samples/dasm-plugins/gui_hide_nops.rb:1-20`*

---

