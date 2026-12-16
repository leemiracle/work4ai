<!-- source: DeepWiki mcp.deepwiki.com · repo jjyg/metasm · page 11 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/core/DynLdr.txt](doc/core/DynLdr.txt)
- [doc/core/Expression.txt](doc/core/Expression.txt)
- [doc/core/Ia32.txt](doc/core/Ia32.txt)
- [doc/core/VirtualString.txt](doc/core/VirtualString.txt)
- [doc/core_classes.txt](doc/core_classes.txt)
- [metasm/cpu/ia32/render.rb](metasm/cpu/ia32/render.rb)
- [metasm/decode.rb](metasm/decode.rb)
- [metasm/decompile.rb](metasm/decompile.rb)
- [metasm/disassemble.rb](metasm/disassemble.rb)
- [metasm/disassemble_api.rb](metasm/disassemble_api.rb)
- [metasm/encode.rb](metasm/encode.rb)
- [metasm/exe_format/coff.rb](metasm/exe_format/coff.rb)
- [metasm/exe_format/coff_decode.rb](metasm/exe_format/coff_decode.rb)
- [metasm/exe_format/coff_encode.rb](metasm/exe_format/coff_encode.rb)
- [metasm/exe_format/mz.rb](metasm/exe_format/mz.rb)
- [metasm/exe_format/pe.rb](metasm/exe_format/pe.rb)
- [metasm/gui/debug.rb](metasm/gui/debug.rb)
- [metasm/main.rb](metasm/main.rb)
- [metasm/os/gdbremote.rb](metasm/os/gdbremote.rb)
- [metasm/os/linux.rb](metasm/os/linux.rb)
- [metasm/os/main.rb](metasm/os/main.rb)
- [metasm/os/windows.rb](metasm/os/windows.rb)
- [metasm/parse.rb](metasm/parse.rb)
- [metasm/parse_c.rb](metasm/parse_c.rb)
- [metasm/render.rb](metasm/render.rb)
- [samples/dasm-plugins/deobfuscate.rb](samples/dasm-plugins/deobfuscate.rb)
- [samples/dasm-plugins/gui_hide_nops.rb](samples/dasm-plugins/gui_hide_nops.rb)
- [samples/dasm-plugins/selfmodify.rb](samples/dasm-plugins/selfmodify.rb)
- [tests/parse_c.rb](tests/parse_c.rb)

</details>



## Purpose and Scope
This wiki page provides technical definitions, architectural roles, and codebase pointers for key terms and abbreviations specific to the Metasm assembly manipulation suite. It acts as a reference guide mapping high-level concepts to their underlying Ruby classes, modules, and execution pipelines.

Sources: `[metasm/main.rb:1-253]()`, `[metasm/decode.rb:1-182]()`

---

## Core Primitives and Symbolic Engines

### Expression
`Expression` is Metasm's symbolic math and algebra engine. It represents constants, register names, labels, and operations (addition, subtraction, bitwise shifts) as a binary expression tree (`@lexpr`, `op`, `@rexpr`). It is used extensively during instruction parsing, constant folding, relocation fixups, and address calculation.
- **Code Pointer**: `[metasm/decode.rb:96-123]()`, `[doc/core/Expression.txt:1-50]()`

### Indirection
`Indirection` subclasses `ExpressionType` (`[metasm/decode.rb:14-94]()`) and represents a symbolic memory dereference (e.g., `[eax + 4]`). It wraps a target `Expression`, a length in bytes (`@len`, mapping to byte, word, dword, qword), and an optional instruction origin (`@origin`). Indirections participate in symbolic execution and dataflow backtracing.
- **Code Pointer**: `[metasm/decode.rb:14-94]()`

### EncodedData
`EncodedData` manages flat binary buffers combined with fixups, exports, and relocations. It tracks byte streams, virtual sizes (`@virtsize`), raw sizes, and relocation dictionaries (`@reloc`). It acts as the underlying container for assembled machine code, section bodies, and raw payloads before they are written to disk or injected into memory.
- **Code Pointer**: `[metasm/decode.rb:125-182]`, `[metasm/encode.rb:1-100]()`

### Relocation
`Relocation` (or fixup) represents an unresolved symbolic reference within an `EncodedData` buffer where the absolute or relative address is determined post-assembly or post-linking. Relocations store target expressions, bit lengths, and endianness specifications.
- **Code Pointer**: `[metasm/decode.rb:156-166]()`, `[metasm/encode.rb:1-100]()`

### VirtualString
`VirtualString` provides an object that behaves like a standard Ruby `String` but dynamically fetches, caches, or generates its content on demand (e.g., reading from remote process memory or large disk-backed binaries). It implements page-level caching (`@pagecache`) and immutable length semantics.
- **Code Pointer**: `[metasm/os/main.rb:71-251]`, `[doc/core/VirtualString.txt:1-40]()`

```mermaid
graph TD
  A["Expression"] -->|Wraps binary op| B["Indirection"]
  B -->|References memory at addr| C["EncodedData"]
  C -->|Paged via| D["VirtualString"]
  C -->|Resolved by| E["Relocation"]
  
  classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Diagram 1: Core Primitives Data Flow*  
Sources: `[metasm/decode.rb:14-123]()`, `[metasm/os/main.rb:71-251]()`

---

## Disassembly and Control Flow Analysis

### DecodedInstruction
`DecodedInstruction` (`di`) wraps a disassembled CPU instruction (`Instruction`), its binary opcode structure (`Opcode`), memory address (`@address`), binary length (`@bin_length`), comments, and backtrace bindings (`@backtrace_binding`). It serves as the primary atomic unit in the disassembler engine.
- **Code Pointer**: `[metasm/disassemble.rb:12-88]()`

### InstructionBlock
`InstructionBlock` (`IBlock`) represents a basic block containing a contiguous sequence of `DecodedInstruction` objects (`@list`). It tracks control flow edges via `@from_normal`, `@to_normal`, `@from_subfuncret`, `@to_subfuncret`, and indirect control flow lists.
- **Code Pointer**: `[metasm/disassemble.rb:149-192]()`

### BacktraceTrace
`BacktraceTrace` (`btt`) holds information for expressions backtracked across basic block boundaries during dataflow analysis (`@backtracked_for`). It records the expression, origin address, access type (`:r`, `:w`, `:x`), and length, enabling recursive resolution of register values and memory pointers.
- **Code Pointer**: `[metasm/disassemble.rb:91-125]()`

### Xref
`Xref` (Cross-Reference) tracks memory read, write, or execute accesses (`@type` in `[:r, :w, :x]`) performed by instructions at specific code origins (`@origin`). Xrefs link data references to code instructions.
- **Code Pointer**: `[metasm/disassemble.rb:128-145]()`

### backtrace_binding
`backtrace_binding` is a cached instruction evaluation context (`DecodedInstruction#backtrace_binding`) used by the backtracker to symbolically emulate register and stack modifications produced by a single instruction step.
- **Code Pointer**: `[metasm/disassemble.rb:26]`, `[metasm/disassemble.rb:208-210]()`

Sources: `[metasm/disassemble.rb:12-192]()`

---

## Executable Formats, Serialization, and Binary Layouts

### ExeFormat
`ExeFormat` is the abstract base class for all executable container handlers in Metasm (e.g., PE, ELF, Mach-O, COFF, MZ, shellcode). It provides symmetric encoding and decoding pipelines, section management, symbol tables, and memory layout generation.
- **Code Pointer**: `[metasm/main.rb:1-100]()`, `[metasm/exe_format/coff.rb:1-50]()`

### SerialStruct
`SerialStruct` is Metasm's declarative binary structure DSL. It allows developers to define binary file headers and structures using a clean Ruby DSL that automatically handles serialization, deserialization, field widths, endianness, and structural layout.
- **Code Pointer**: `[metasm/exe_format/main.rb]`

### RVA/VA
- **VA (Virtual Address)**: The absolute memory address where a section or symbol is loaded in virtual memory.
- **RVA (Relative Virtual Address)**: An offset relative to the image base address (`ImageBase`) where the executable is mapped. RVAs are converted to VAs by adding the image base.
- **Code Pointer**: `[metasm/exe_format/coff_decode.rb:1-40]()`, `[metasm/exe_format/coff_encode.rb:1-35]()`

### IAT / ILT / PLT / GOT
- **IAT (Import Address Table)** and **ILT (Import Lookup Table)**: PE/COFF structures containing pointers to imported functions resolved by the OS loader.
- **PLT (Procedure Linkage Table)** and **GOT (Global Offset Table)**: ELF structures used for position-independent dynamic function linking.
- **Code Pointer**: `[metasm/exe_format/coff_decode.rb:128-177]()`, `[metasm/exe_format/elf.rb:1-100]()`

### FatELF
`FatELF` is a container format implementation supporting universal binaries containing multiple architectures within a single executable file.
- **Code Pointer**: `[metasm/exe_format/elf.rb]`

### imphash / pehash
Algorithms and helper methods for generating cryptographic hashes of PE import tables (`imphash`) or structural features of Portable Executables (`pehash`) used for malware classification and similarity matching.
- **Code Pointer**: `[metasm/exe_format/pe.rb]`

### AutoExe
`AutoExe` is Metasm's automatic executable format detector and dispatcher. It inspects raw binary headers or strings to automatically instantiate the correct `ExeFormat` subclass (PE, ELF, Mach-O, Shellcode, etc.).
- **Code Pointer**: `[metasm/exe_format/autoexe.rb]`

### shellcode
The `Shellcode` executable format container represents raw, unformatted binary instruction streams lacking headers or section tables, allowing assembly and disassembly of position-independent payloads.
- **Code Pointer**: `[metasm/exe_format/shellcode.rb]`

Sources: `[metasm/exe_format/coff_decode.rb:73-177]()`, `[metasm/exe_format/coff_encode.rb:71-189]()`

---

## Operating System Integration, Debugging, and Dynamic Loading

### PTrace
`PTrace` is Metasm's OS-level process debugging and inspection wrapper around Linux `ptrace` system calls (`PTRACE_PEEKTEXT`, `PTRACE_GETREGS`, `PTRACE_CONT`, etc.). It manages child process creation, attachment, register context manipulation, and memory reading/writing.
- **Code Pointer**: `[metasm/os/linux.rb:11-255]()`

### DynLdr
`DynLdr` (Dynamic Loader) allows runtime native interop, function compilation, and bootstrapping of binary modules directly inside the running Ruby process. It supports invoking raw machine code (`new_func_asm`) and dynamic C API binding (`new_api_c`).
- **Code Pointer**: `[metasm/dynldr.rb:1-100]`, `[metasm/os/windows.rb:11-50]()`

### AllocCStruct
`AllocCStruct` is a helper module/method integrating C parser types (`C::Struct`) directly with memory allocation and read/write accessors, mapping C structure layouts onto raw memory buffers or process address spaces.
- **Code Pointer**: `[metasm/parse_c.rb:1-60]()`

```mermaid
graph TD
  A["DynLdr"] -->|Invokes raw machine code| B["PTrace"]
  B -->|Inspects Linux process memory| C["VirtualString"]
  D["AllocCStruct"] -->|Maps C layout to| C
  
  classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Diagram 2: OS Integration & Native Interop Code Entities*  
Sources: `[metasm/os/linux.rb:11-197]()`, `[metasm/dynldr.rb:1-50]()`, `[metasm/parse_c.rb:1-60]()`

---

## Graphical User Interface

### DasmWidget
`DasmWidget` is the primary interactive disassembly view widget in Metasm's portable GUI layer. It renders instruction listings, memory hexdumps, control flow graphs, and decompiled C output across backends (GTK, Win32, Qt).
- **Code Pointer**: `[metasm/gui/dasm.rb]`

### Box / Group
The `Box` and `Group` classes form the layout engine primitives used by the disassembler graph view to compute node dimensions, hierarchical grouping, and edge routing for control flow graph visualization.
- **Code Pointer**: `[metasm/gui/graph.rb]`

Sources: `[metasm/gui/dasm.rb]`, `[metasm/gui/graph.rb]`