<!-- source: DeepWiki mcp.deepwiki.com · repo snuri00/ps2-web-recomp · page 2 Static Recompiler (eerecomp / vurecomp) · fetched 2026-11-16 -->

# Static Recompiler (eerecomp / vurecomp)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recomp/codegen.cpp](recomp/codegen.cpp)
- [recomp/main.cpp](recomp/main.cpp)

</details>



The static recompiler subsystem (`eerecomp` and `vurecomp`) provides ahead-of-time translation of PlayStation 2 Emotion Engine (EE) R5900 machine code and Vector Unit (VU) microcode into high-performance C++ source files. These generated modules are compiled alongside the runtime engine (`ps2runtime`) to execute game logic natively or within WebAssembly targets without runtime dynamic recompilation overhead.

```mermaid
graph TD
    Input["ELF and Overlays recomp/main.cpp"] --> Parser["ELF Parser recomp/elf.cpp"]
    Parser --> Analysis["Program Analysis recomp/main.cpp"]
    Analysis --> Codegen["Code Generation recomp/codegen.cpp"]
    Codegen --> Output["Generated C++ Units & generated.hpp"]
    
    subclassDef default stroke:#000,stroke-width:1px;
```
Sources: `recomp/main.cpp:1-159`, `recomp/codegen.cpp:75-174`

---

## ELF Loading and Program Analysis

The recompiler begins by consuming PlayStation 2 ELF binaries, parsing section headers, segment tables, and symbol information. Through analysis passes implemented in `recomp/main.cpp` and related modules, the tool discovers valid instruction entry points, analyzes control-flow graphs, handles tail calls, and identifies code windows or runtime-swapped overlays. 

Dynamic jump targets and external references are cataloged so that indirect branches can be properly dispatched against compiled unit tables. Game-specific packaging scripts and overlay readers unpack binary segments into structured memory images before translation.

For details, see [ELF Loading and Program Analysis](#2.1).

Sources: `recomp/main.cpp:23-159`

---

## R5900 Code Generation

Once program regions and entry points are validated, the translation tooling invokes the `Generator` class defined in `recomp/codegen.cpp`. The code generator partitions the executable space into fixed-size units using the `Layout` helper, decoding R5900 instructions into equivalent C++ expressions.

```mermaid
graph TD
    LayoutObj["Layout Class recomp/codegen.cpp:40"] --> Gen["Generator Run recomp/codegen.cpp:75"]
    Gen --> AddEntries["add_required_entries recomp/codegen.cpp:136"]
    Gen --> AssignIDs["assign_ids recomp/codegen.cpp:152"]
    Gen --> WriteUnit["write_unit recomp/codegen.cpp:174"]
    WriteUnit --> OutRows["UnitRow Output recomp/codegen.cpp:88"]
```
Sources: `recomp/codegen.cpp:40-174`

The generator manages register mappings, immediate offsets, branch targets, and memory re-basing for relocatable modules. It outputs partitioned C++ translation units and exports a clean runtime contract via `generated.hpp`.

For details, see [R5900 Code Generation](#2.2).

Sources: `recomp/codegen.cpp:1-174`

---

## VU Microcode Recompilation

Vector Unit (`vurecomp`) microcode translation targets the VLIW (Very Long Instruction Word) architecture of VU0 and VU1. The pipeline decodes parallel upper (arithmetic) and lower (branch/load/store) instructions, tracks flag liveness across microcode instructions via `FlagPipe`, and emits optimized SIMD C++ code leveraging the `vu_ops` intrinsic library.

For details, see [VU Microcode Recompilation](#2.3).

Sources: `recomp/main.cpp:1-40`

---

