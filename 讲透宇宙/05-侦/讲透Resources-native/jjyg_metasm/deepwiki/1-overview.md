<!-- source: DeepWiki mcp.deepwiki.com · repo jjyg/metasm · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CREDITS](CREDITS)
- [LICENCE](LICENCE)
- [README](README)
- [doc/core/index.txt](doc/core/index.txt)
- [doc/feature_list.txt](doc/feature_list.txt)
- [doc/install_notes.txt](doc/install_notes.txt)
- [doc/usage/debugger.txt](doc/usage/debugger.txt)
- [doc/usage/index.txt](doc/usage/index.txt)
- [doc/use_cases.txt](doc/use_cases.txt)
- [metasm.rb](metasm.rb)
- [metasm/exe_format/autoexe.rb](metasm/exe_format/autoexe.rb)
- [metasm/exe_format/macho.rb](metasm/exe_format/macho.rb)

</details>



Metasm is a pure-Ruby assembly manipulation suite providing cross-architecture assembly, disassembly, compilation, linking, and debugging capabilities [README:1, doc/feature_list.txt:4]. Written entirely in Ruby, the codebase requires no external native compilation extensions for its core engine, making it portable across platforms and easy to embed within security tools and custom analysis scripts [doc/install_notes.txt:4-5].

For details on setting up the environment, see [Getting Started & Installation](#1.1). For details on the directory layout and documentation compilation tools, see [Code Organisation & Documentation](#1.2).

## High-Level Architecture

The Metasm architecture is organized into modular subsystems built on top of shared core primitives. Raw binary data and symbolic expressions are handled uniformly across executable format parsers, CPU instruction encoders, static analysis components, and live debugging hooks [README:32-148].

```mermaid
graph TD
    CorePrims["Metasm (metasm.rb)"] --> ExeFmt["Metasm::ExeFormat (metasm/exe_format/main.rb)"]
    CorePrims --> CPU["Metasm::CPU (metasm/cpu/)"]
    CorePrims --> Dasm["Metasm::Disassembler (metasm/disassemble.rb)"]
    CorePrims --> CParser["Metasm::C::Parser (metasm/parse_c.rb)"]
    CorePrims --> Debug["Metasm::Debugger (metasm/debug.rb)"]
    CorePrims --> Gui["Metasm::Gui (metasm/gui.rb)"]
    
    ExeFmt --> AutoExe["Metasm::AutoExe (metasm/exe_format/autoexe.rb)"]
    ExeFmt --> PE["Metasm::PE (metasm/exe_format/pe.rb)"]
    ExeFmt --> ELF["Metasm::ELF (metasm/exe_format/elf.rb)"]
    ExeFmt --> MachO["Metasm::MachO (metasm/exe_format/macho.rb)"]
    
    CPU --> Ia32["Metasm::Ia32 (metasm/cpu/ia32.rb)"]
    CPU --> X64["Metasm::X86_64 (metasm/cpu/x86_64.rb)"]
    CPU --> MIPS["Metasm::MIPS (metasm/cpu/mips.rb)"]
```
*Sources: [metasm.rb:1-77](), [metasm/exe_format/autoexe.rb:1-84](), [README:10-148]*

The core architectural layers consist of:
- **Core Primitives**: Symbolic expressions (`Metasm::Expression`), binary buffers (`Metasm::EncodedData`), and declarative binary structures (`Metasm::SerialStruct`) [README:52-104].
- **CPU Backends**: Instruction decoders, encoders, parsers, renderers, and disassembler integration for hardware architectures (such as `Metasm::Ia32` and `Metasm::X86_64`) and virtual machine targets [metasm.rb:36-41, doc/feature_list.txt:8-21].
- **Executable Formats (`ExeFormat`)**: Parsers, generators, and memory-mapped loaders for binary formats including `Metasm::PE`, `Metasm::ELF`, `Metasm::MachO`, and `Metasm::Shellcode` [metasm.rb:43-54, README:12-18].
- **Disassembly Engine**: Advanced control-flow graph builders, backtracking engines (`Metasm::Disassembler`), and dataflow analyzers [metasm.rb:63, README:106-147].
- **C Language Support**: A C preprocessor, parser (`Metasm::C::Parser`), struct layout engine, and experimental compiler/decompiler backends [metasm.rb:42,64, doc/feature_list.txt:50-52].
- **Debugging & OS Integration**: Live process inspection abstractions (`Metasm::Debugger`), operating system backends (`Metasm::LinOS`, `Metasm::WinOS`), and remote GDB client stubs [metasm.rb:58-61, doc/usage/debugger.txt:12-58].
- **Graphical User Interface**: Portable widget abstractions (`Metasm::Gui`) supporting GTK and native backends for interactive disassembly and debugging [metasm.rb:55, doc/install_notes.txt:128-164].

## Repository Layout

The codebase is organized into modular directories under the root folder, using Ruby's `Module.autoload` mechanism to load subsystems on demand [metasm.rb:68-71].

```mermaid
graph TD
    RepoRoot["metasm/"] --> CoreFiles["Core Files (main.rb, encode.rb, decode.rb)"]
    RepoRoot --> CpuDir["cpu/ (Architecture-specific backends)"]
    RepoRoot --> ExeDir["exe_format/ (PE, ELF, MachO, etc.)"]
    RepoRoot --> OsDir["os/ (Linux ptrace, Windows API, GDB)"]
    RepoRoot --> GuiDir["gui/ (Portable widgets & views)"]
    RepoRoot --> SamplesDir["samples/ (Utility scripts & examples)"]
    RepoRoot --> TestsDir["tests/ (Test suite runner)"]
    RepoRoot --> DocDir["doc/ (Documentation text files)"]
```
*Sources: [metasm.rb:1-82](), [doc/install_notes.txt:70-73]*

| Directory | Primary Role | Key Components |
| --- | --- | --- |
| `metasm/` | Framework core | `main.rb`, `encode.rb`, `decode.rb`, `preprocessor.rb` [metasm.rb:79-82] |
| `metasm/cpu/` | Instruction sets | `ia32.rb`, `x86_64.rb`, `mips.rb`, `arm.rb` [metasm.rb:36-41] |
| `metasm/exe_format/` | Binary formats | `pe.rb`, `elf.rb`, `macho.rb`, `autoexe.rb` [metasm.rb:43-54] |
| `metasm/os/` | OS and debugging | `linux.rb`, `windows.rb`, `gdbremote.rb`, `emulator.rb` [metasm.rb:59-61] |
| `metasm/gui/` | UI layer | `gui.rb`, backend bindings, widget views [metasm.rb:55] |
| `samples/` | User tools | Binary encoders, disassembler plugins, debug scripts [README:4] |
| `tests/` | Test coverage | Unit and integration test suites [doc/install_notes.txt:118-126] |

*Sources: [metasm.rb:36-66](), [README:4]()*

## Related Documentation & Sub-Pages

For further details on specific areas of the framework, refer to the following child pages:
- [Getting Started & Installation](#1.1) — Installation procedures, library paths, environment configuration (`METASM_GUI`), and smoke tests.
- [Code Organisation & Documentation](#1.2) — Documentation mapping (`doc/`), lazy loading via `const_missing`, and the `txt2html` generator.

*Sources: [README:20-26](), [doc/install_notes.txt:1-165]*

---

