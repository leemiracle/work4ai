# Page: Overview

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

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CREDITS](CREDITS)
- [Gemfile](Gemfile)
- [LICENCE](LICENCE)
- [README](README)
- [Rakefile](Rakefile)
- [doc/core/index.txt](doc/core/index.txt)
- [doc/feature_list.txt](doc/feature_list.txt)
- [doc/install_notes.txt](doc/install_notes.txt)
- [doc/usage/debugger.txt](doc/usage/debugger.txt)
- [doc/usage/index.txt](doc/usage/index.txt)
- [doc/use_cases.txt](doc/use_cases.txt)
- [metasm.gemspec](metasm.gemspec)

</details>



## Purpose and Scope

This page details the installation procedures, setup options, environment configuration variables, entry-point require paths, and introductory usage patterns for the Metasm suite. Metasm is a pure-Ruby assembly manipulation library supporting cross-architecture assembly, disassembly, linking, compilation, and debugging. 

Sources: `doc/install_notes.txt:1-10()`, `metasm.gemspec:1-24()`

---

## Installation Strategies

Metasm can be integrated into a Ruby environment via several mechanisms depending on workflow requirements: source control checkouts, Bundler integration (`Gemfile`), or manual `RUBYLIB` path configuration.

### Source Code Checkout & Git
The recommended path to stay synchronized with the latest cross-architecture updates is cloning the official repository via Git:

```bash
git clone https://github.com/jjyg/metasm/
cd metasm
```

Sources: `doc/install_notes.txt:10-34()`

### Bundler and Gem Integration
Metasm includes a standard `metasm.gemspec` and `Gemfile` enabling integration into bundler-managed projects:

```ruby
# Gemfile
source 'https://rubygems.org' do
  gemspec
end
```

To run test suites or package tasks defined in the `Rakefile`:
```bash
bundle install
bundle exec rake test
```

Sources: `metasm.gemspec:1-22()`, `Gemfile:1-4()`, `Rakefile:1-11()`

### Manual Local Installation via `RUBYLIB`
For user-space installations without system-wide gem installation, pointing the `RUBYLIB` environment variable to the directory containing `metasm.rb` allows Ruby to resolve the library:

```bash
export RUBYLIB='/home/user/metasm'
```

For Windows environments, the variable can be added via System Properties (`RUBYLIB=C:\path\to\metasm`).

Sources: `doc/install_notes.txt:64-105()`

```mermaid
graph TD
    A["User Environment"] -->|Sets Variable| B["RUBYLIB"]
    B -->|Points To| C["metasm/ directory"]
    C -->|Contains Entry| D["metasm.rb"]
    C -->|Contains Subtree| E["metasm/ core modules"]
    
    subgraph "Code Entity Space"
      D
      E
    end
    
    subgraph "Natural Language Space"
      A
      B
      C
    end
```
Sources: `doc/install_notes.txt:64-105()`

---

## Require Paths and Entry Points

Depending on the scope of the script, different entry points can be loaded:

* `require 'metasm'`: Loads the core orchestrator and base subsystems (`metasm.rb`).
* `require 'misc/metasm-all'`: Loads the core library alongside auxiliary utilities, advanced sample wrappers, and full format/CPU definitions.

### Verification Snippet
To verify the installation and print the loaded framework version:

```ruby
ruby -r metasm -e "p Metasm::VERSION"
```

Sources: `doc/install_notes.txt:118-126()`

---

## Environment Variables

Metasm respects several environment variables during runtime initialization and GUI backend binding:

| Variable Name | Description |
| :--- | :--- |
| `RUBYLIB` | Appends custom search paths for the Ruby interpreter to locate `metasm.rb`. |
| `METASM_GUI` | Forces or configures GUI rendering context preferences across backends (GTK2, Win32, Qt). |

Sources: `doc/install_notes.txt:64-106()`, `doc/install_notes.txt:128-166()`

---

## Basic Usage Snippets

Metasm allows scripting assembler and executable file generation directly through `ExeFormat` APIs.

### Assembling Shellcode
```ruby
require 'metasm'

# Create a raw shellcode container for x86
nc = Metasm::Shellcode.new(:ia32)
nc.parse("mov eax, 42\n ret")
encoded = nc.assemble

# Inspect the binary string
p encoded.data
```

Sources: `README:32-58()`

### Environment & Parsing Data Flow

```mermaid
graph TD
    A["Ruby Script Entry"] -->|Requires| B["metasm.rb"]
    B -->|Instantiates| C["ExeFormat / Shellcode"]
    C -->|Invokes Parser| D["AsmPreprocessor"]
    D -->|Tokenizes Source| E["CPU Architecture Backend"]
    E -->|Emits Binary Buffer| F["EncodedData"]

    subgraph "Code Entity Space"
      B
      C
      D
      E
      F
    end

    subgraph "Natural Language Space"
      A["User Script / Application"]
    end
```
Sources: `README:34-58()`

---

# Page: Code Organisation & Documentation

# Code Organisation & Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/code_organisation.txt](doc/code_organisation.txt)
- [doc/const_missing.txt](doc/const_missing.txt)
- [doc/core/DynLdr.txt](doc/core/DynLdr.txt)
- [doc/core/ExeFormat.txt](doc/core/ExeFormat.txt)
- [doc/core/Expression.txt](doc/core/Expression.txt)
- [doc/core/GNUExports.txt](doc/core/GNUExports.txt)
- [doc/core/Ia32.txt](doc/core/Ia32.txt)
- [doc/core/SerialStruct.txt](doc/core/SerialStruct.txt)
- [doc/core/VirtualString.txt](doc/core/VirtualString.txt)
- [doc/core/WindowsExports.txt](doc/core/WindowsExports.txt)
- [doc/core_classes.txt](doc/core_classes.txt)
- [doc/index.txt](doc/index.txt)
- [doc/style.css](doc/style.css)
- [metasm/os/gdbremote.rb](metasm/os/gdbremote.rb)
- [misc/txt2html.rb](misc/txt2html.rb)
- [samples/dasm-plugins/bindiff.rb](samples/dasm-plugins/bindiff.rb)
- [samples/dasm-plugins/findgadget.rb](samples/dasm-plugins/findgadget.rb)

</details>



## Purpose and Scope
This document details the internal repository layout of the Metasm framework, the mapping between documentation trees and source directories, the lazy-loading mechanisms utilizing Ruby's `const_missing` and `Module.autoload`, and the built-in documentation compilation engine (`misc/txt2html.rb`) used to generate XHTML manuals from plain text sources.

Sources: `doc/code_organisation.txt:1-25`, `doc/index.txt:1-29`

---

## Documentation Tree and Source Mapping

The `doc/` directory contains structured text files describing internal primitives, core subsystems, architectures, and executable formats. These files are processed into HTML or referenced as core classes.

| Document / Directory | Target Code Subsystem | Description |
| :--- | :--- | :--- |
| `doc/core/*.txt` | `metasm/` | Detailed API and subsystem specifications for expressions, CPU models, and disassemblers. |
| `doc/code_organisation.txt` | `metasm/` (global) | Maps structural directories to framework features (`metasm/`, `os/`, `cpu/`, `exe_format/`, `gui/`). |
| `doc/feature_list.txt` | Root components | High-level capabilities of the assembler, disassembler, compiler, and debugger suite. |
| `doc/core_classes.txt` | `metasm/` classes | Master index linking core classes, CPUs, executable formats, C parsers, debuggers, and GUI widgets. |

```mermaid
graph TD
  subgraph NaturalLanguage["Natural Language Space"]
    NL1["CodeOrganisationDoc"] --> NL2["DocCoreSubsystems"]
  end
  subgraph CodeSpace["Code Entity Space"]
    CE1["doc/code_organisation.txt"] --> CE2["metasm/"]
    CE3["doc/core/*.txt"] --> CE4["metasm/cpu/"]
    CE3 --> CE5["metasm/exe_format/"]
    CE3 --> CE6["metasm/os/"]
  end
  NL1 -.-> CE1
  NL2 -.-> CE3
```
Sources: `doc/code_organisation.txt:10-28`, `doc/index.txt:15-28`, `doc/core_classes.txt:1-76`

---

## Lazy Loading via `const_missing` and `Module.autoload`

To minimize memory overhead and interpreter startup time, Metasm avoids loading all sub-libraries unconditionally. The root file `metasm.rb` sets up a lazy-loading architecture using `Module.autoload` or `const_missing` hooks. When an undefined constant (such as `Metasm::MIPS` or `Metasm::ELF`) is referenced, the hook resolves the corresponding file path and loads it on demand.

Conversely, `misc/metasm-all.rb` bypasses lazy loading for environments requiring all subsystems pre-loaded, excluding mutually exclusive GUI modules (such as Win32 vs Gtk2 bindings).

```mermaid
graph TD
  subgraph NaturalLanguage["Natural Language Space"]
    NL_LL["LazyLoadingArchitecture"]
  end
  subgraph CodeSpace["Code Entity Space"]
    CE_M["metasm.rb"] --> CE_AM["Module.autoload"]
    CE_AM --> CE_CPU["metasm/cpu/"]
    CE_AM --> CE_EXE["metasm/exe_format/"]
    CE_AM --> CE_OS["metasm/os/"]
    CE_ALL["misc/metasm-all.rb"] --> CE_CPU
    CE_ALL --> CE_EXE
  end
  NL_LL -.-> CE_M
  NL_LL -.-> CE_ALL
```
Sources: `doc/const_missing.txt:1-16`, `doc/code_organisation.txt:24-30`

---

## Documentation Compilation Engine (`misc/txt2html.rb`)

The `misc/txt2html.rb` script acts as a lightweight document compiler inspired by ReStructuredText. It parses `.txt` files from the `doc/` tree and converts them into structured XHTML documents complete with stylesheets and anchor resolutions.

### Key Classes and Data Structures

* `Html::Elem`: Base class representing HTML nodes with tag names, attributes, and styles (`[misc/txt2html.rb:13-184]()`).
* `Html::Page`: Subclass of `Html::Elem` that encapsulates the document `head` and `body`, generating complete XML headers and XHTML 1.1 doctypes (`[misc/txt2html.rb:186-202]()`).
* `Txt2Html`: Orchestrates file parsing, path resolution (`@pathfix`), and rendering raw text into well-formed HTML streams (`[misc/txt2html.rb:265-289]()`).

```mermaid
graph TD
  subgraph NaturalLanguage["Natural Language Space"]
    NL_DOC["DocumentationCompilerPipeline"]
  end
  subgraph CodeSpace["Code Entity Space"]
    CE_SCR["misc/txt2html.rb"] --> CE_T2H["Txt2Html.initialize"]
    CE_T2H --> CE_CMP["Txt2Html.compile"]
    CE_CMP --> CE_PAG["Html::Page"]
    CE_PAG --> CE_ELM["Html::Elem"]
  end
  NL_DOC -.-> CE_SCR
```
Sources: `misc/txt2html.rb:12-289`

---

# Page: Core Framework

# Core Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metasm/cpu/ia32/render.rb](metasm/cpu/ia32/render.rb)
- [metasm/decode.rb](metasm/decode.rb)
- [metasm/encode.rb](metasm/encode.rb)
- [metasm/exe_format/main.rb](metasm/exe_format/main.rb)
- [metasm/exe_format/shellcode.rb](metasm/exe_format/shellcode.rb)
- [metasm/main.rb](metasm/main.rb)
- [metasm/parse.rb](metasm/parse.rb)
- [metasm/render.rb](metasm/render.rb)

</details>



The core framework of Metasm provides the foundational primitives and shared infrastructure upon which all subsystems—assemblers, disassemblers, compilers, debuggers, and binary format parsers—are built. It establishes standard abstractions for symbolic expressions, binary buffers, CPU instruction definitions, assembly parsing pipelines, and executable file wrappers.

Sources: `metasm/main.rb:20-95`, `metasm/exe_format/main.rb:15-38`

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Sym["SymbolicExpression"]
        BinBuf["BinaryDataBuffer"]
        Proc["ProcessorContext"]
        Exe["ExecutableContainer"]
    end

    subgraph "CodeEntitySpace"
        Expr["Metasm::Expression"]
        ED["Metasm::EncodedData"]
        CPUClass["Metasm::CPU"]
        EF["Metasm::ExeFormat"]
    end

    Sym --> Expr
    BinBuf --> ED
    Proc --> CPUClass
    Exe --> EF
```
Sources: `metasm/main.rb:20-38`, `metasm/decode.rb:14-123`, `metasm/exe_format/main.rb:15-23`

---

## 2.1. Expression, EncodedData and Relocations

Metasm relies heavily on symbolic computation to handle unresolved addresses, offsets, and relocations during assembly and disassembly. The `Expression` class implements a symbolic expression tree supporting arithmetic operations and constant reduction, while `Indirection` (`Metasm::Indirection`) models symbolic pointer dereferences with explicit memory access sizes (`byte`, `word`, `dword`, `qword`) [metasm/decode.rb:14-66]().

Binary manipulation is handled by `EncodedData`, which acts as a buffer combining raw byte strings, virtual sizes, alignment markers, export tables, and relocation records [metasm/decode.rb:125-182](). Relocations allow symbol references within `EncodedData` to be patched once final addresses are resolved during the encoding phase.

For details, see [Expression, EncodedData and Relocations](#2.1).

Sources: `metasm/decode.rb:14-94`, `metasm/decode.rb:125-182`

---

## 2.2. Assembly Parsing and Encoding

The assembly pipeline bridges textual source code and binary machine code. The `AsmPreprocessor` (`Metasm::AsmPreprocessor`) tokenizes source files, handles macros, local labels, and conditional blocks [metasm/parse.rb:102-187](). The `CPU` class provides architecture-specific instruction parsers via `CPU#parse_instruction`, mapping instruction mnemonics and operands to `Instruction` data structures [metasm/parse.rb:20-56]().

Encoding sequences of parsed elements (`Instruction`, `Data`, `Align`, `Label`) is orchestrated by `ExeFormat#assemble_sequence` and `ExeFormat#assemble_resolve` [metasm/encode.rb:14-51](). These methods handle size-optimal instruction selection, offset calculations, and relocation bindings before emitting a finalized `EncodedData` object.

For details, see [Assembly Parsing and Encoding](#2.2).

Sources: `metasm/parse.rb:20-100`, `metasm/encode.rb:14-44`

---

## 2.3. C Preprocessor

Metasm includes a robust C preprocessor framework integrated into its C parsing and compilation pipeline. Built on top of base preprocessing facilities, it provides full support for tokenization, macro definition and expansion, file inclusion (`#include`), conditional compilation (`#if`, `#ifdef`), and standard pragma handling.

This subsystem enables metasm to process raw C header files and inline C code snippets directly, automatically defining target-specific macros and type models corresponding to the active `CPU` architecture.

For details, see [C Preprocessor](#2.3).

Sources: `metasm/parse.rb:102-187`, `metasm/main.rb:45-68`

---

## 2.4. ExeFormat Base and SerialStruct

The `ExeFormat` class (`Metasm::ExeFormat`) serves as the abstract base for all executable and object file containers (such as PE, ELF, Mach-O, and raw shellcodes) [metasm/exe_format/main.rb:15-21](). It defines common APIs for decoding headers, managing sections, mapping file offsets to virtual addresses, assembling source sequences, and compiling embedded C source code [metasm/exe_format/main.rb:34-114]().

Complementing `ExeFormat`, `SerialStruct` provides a declarative binary structure DSL that simplifies parsing and serializing complex binary headers and file format structures without manual bit-shifting or packing boilerplate.

For details, see [ExeFormat Base and SerialStruct](#2.4).

Sources: `metasm/exe_format/main.rb:15-115`, `metasm/exe_format/shellcode.rb:11-21`

---

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Source["AssemblySource"]
        Parsed["InstructionObject"]
        Binary["EncodedBuffer"]
        Executable["FinalBinaryFile"]
    end

    subgraph "CodeEntitySpace"
        PP["Metasm::AsmPreprocessor"]
        CPUParse["Metasm::CPU#parse_instruction"]
        Seq["ExeFormat#assemble_sequence"]
        Enc["ExeFormat#encode_file"]
    end

    Source -->|tokenizes| PP
    PP -->|tokens| CPUParse
    CPUParse -->|produces| Parsed
    Parsed -->|processed by| Seq
    Seq -->|emits| Binary
    Binary -->|written via| Enc
```
Sources: `metasm/parse.rb:20-21`, `metasm/parse.rb:53-55`, `metasm/encode.rb:14-44`, `metasm/exe_format/main.rb:203-206`

---

# Page: Expression, EncodedData and Relocations

# Expression, EncodedData and Relocations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metasm/cpu/ia32/render.rb](metasm/cpu/ia32/render.rb)
- [metasm/decode.rb](metasm/decode.rb)
- [metasm/encode.rb](metasm/encode.rb)
- [metasm/main.rb](metasm/main.rb)
- [metasm/parse.rb](metasm/parse.rb)
- [metasm/render.rb](metasm/render.rb)
- [tests/encodeddata.rb](tests/encodeddata.rb)
- [tests/ia32.rb](tests/ia32.rb)
- [tests/mips.rb](tests/mips.rb)
- [tests/x86_64.rb](tests/x86_64.rb)

</details>



Purpose and Scope: This page details the core low-level primitives of Metasm: the symbolic expression evaluation engine (`Expression`), pointer indirection handling (`Indirection`), binary stream and buffer management (`EncodedData`), and the relocation/fixup pipeline used during assembly and linkage.

---

## 1. Symbolic Expression Engine (`Expression`)

The `Expression` class implements a symbolic algebra system used across Metasm for representing constants, register values, memory addresses, and arithmetic operations that cannot be immediately evaluated at parse time. Expressions are built as binary trees with a left expression (`@lexpr`), an operator (`@op`), and a right expression (`@rexpr`).

Key methods and modules:
- `Expression#reduce`: Simplifies the expression tree recursively, folding constant terms and resolving known bindings.
- `Expression#bind`: Substitutes symbolic variables using a provided hash mapping.
- `Renderable#render`: Converts expression trees back into human-readable assembly strings (e.g., handling operator precedence and integer-to-hex formatting).

Sources: `[metasm/decode.rb:96-123](), [metasm/render.rb:67-99]()`

```mermaid
graph TD
    ExpressionRoot["Expression.new(lexpr, op, rexpr)"] --> LeftChild["@lexpr (Numeric / String / Expression)"]
    ExpressionRoot --> Operator["@op (Symbol: :+, :-, :*, etc.)"]
    ExpressionRoot --> RightChild["@rexpr (Numeric / String / Expression)"]
    ExpressionRoot --> ReduceMethod["Expression#reduce"]
    ExpressionRoot --> BindMethod["Expression#bind(h)"]

    sub:Sources
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Diagram 1: Symbolic Expression Architecture bridging abstract algebraic evaluation to concrete Metasm classes.*

Sources: `[metasm/decode.rb:96-123](), [metasm/render.rb:67-99]()`

---

## 2. Pointer Indirections (`Indirection`)

The `Indirection` class inherits from `ExpressionType` and models memory dereferencing operations (e.g., `dword ptr [eax + 4]`). It encapsulates a pointer expression alongside a byte length and an optional origin address.

Attributes and methods:
- `target` / `pointer`: The inner `Expression` representing the memory address.
- `len`: Integer byte length of the referenced data (1 for byte, 2 for word, 4 for dword, 8 for qword).
- `origin`: The instruction address that generated the indirection.
- `Indirection#reduce_rec`: Recursively reduces the inner target expression.
- `Indirection#bind`: Binds variables inside the target expression.

Sources: `[metasm/decode.rb:14-94]()`

```mermaid
graph TD
    IndirectionObj["Indirection.new(target, len, origin)"] --> TargetExpr["@target (Expression)"]
    IndirectionObj --> LengthVal["@len (Integer byte size)"]
    IndirectionObj --> OriginAddr["@origin (Instruction address)"]
    IndirectionObj --> ReduceRec["Indirection#reduce_rec(cb)"]
    IndirectionObj --> RenderMethod["Indirection#render"]

    sub:Sources
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Diagram 2: Structure of an Indirection node.*

Sources: `[metasm/decode.rb:14-94]()`

---

## 3. Binary Buffers and Slicing (`EncodedData`)

`EncodedData` represents a contiguous or sparse binary buffer containing raw machine code or data, alongside tracking metadata for exports, relocations, and virtual sizing.

Core data structures and capabilities:
- `@data`: A binary string holding the assembled bytes.
- `@virtsize`: The virtual size of the buffer (handling uninitialized padding or space allocation).
- `@export`: A hash mapping export/label names to byte offsets within the buffer.
- `@reloc`: A hash mapping buffer offsets to relocation objects.

Key methods:
- `EncodedData#get_byte`: Reads a single byte, advances the internal pointer `@ptr`, and handles virtual sizing zeroes.
- `EncodedData#read`: Reads a specified number of bytes from the buffer.
- `EncodedData#decode_imm`: Decodes an immediate value or relocatable expression of a specific type and endianness.
- Slicing operators (e.g., `EncodedData#[start, length]`) allow extracting sub-buffers while preserving relevant export offsets and relocation tables.

Sources: `[metasm/decode.rb:125-182](), [tests/encodeddata.rb:17-63]()`

---

## 4. Exports, Relocations, and Fixups

During the assembly phase, source sequences consisting of labels, data definitions, alignments, and instructions are compiled into `EncodedData` blocks via `ExeFormat#assemble_sequence`. 

```mermaid
graph TD
    AsmSequence["Seq (Label / Data / Instruction)"] --> AssembleSeq["ExeFormat#assemble_sequence"]
    AssembleSeq --> InitEncodedData["EncodedData.new"]
    AssembleSeq --> ResolvePass["ExeFormat#assemble_resolve(ary, ext_binding)"]
    ResolvePass --> MinMaxBounds["Compute min/max bounds & linear expressions"]
    ResolvePass --> FixupCall["EncodedData#fixup(binding)"]
    FixupCall --> FinalBinary["Finalized EncodedData Buffer"]

    sub:Sources
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Diagram 3: Assembly pipeline mapping sequence inputs to resolved binary output.*

Sources: `[metasm/encode.rb:10-44](), [metasm/encode.rb:51-140]()`

---

## 5. Fixup and Pattern Scanning

Once symbolic addresses and section layouts are calculated, relocations must be "fixed up" into concrete numeric values.
- `EncodedData#fixup(binding)` evaluates relocations against a symbol binding hash. If an expression cannot be fully reduced, it remains in the relocation table; otherwise, it is written directly into the binary stream at the correct offset with proper endianness.
- `EncodeError` is raised if a fixup overflows its target field width or encounters an unbound external symbol.

Sources: `[tests/encodeddata.rb:104-132]()`

---

# Page: Assembly Parsing and Encoding

# Assembly Parsing and Encoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metasm/cpu/ia32/render.rb](metasm/cpu/ia32/render.rb)
- [metasm/decode.rb](metasm/decode.rb)
- [metasm/encode.rb](metasm/encode.rb)
- [metasm/main.rb](metasm/main.rb)
- [metasm/parse.rb](metasm/parse.rb)
- [metasm/render.rb](metasm/render.rb)
- [samples/asmsyntax.rb](samples/asmsyntax.rb)
- [samples/compilation-steps.rb](samples/compilation-steps.rb)
- [samples/dasm-backtrack.rb](samples/dasm-backtrack.rb)

</details>



## Purpose and Scope
This page details the assembly parsing and encoding pipeline within Metasm. It covers how raw assembly source text is transformed through tokenization, assembly preprocessing (`AsmPreprocessor`), directive and instruction parsing (`CPU#parse_instruction`), and subsequently encoded into binary buffers via sequence assembly (`ExeFormat#assemble_sequence` and `ExeFormat#assemble_resolve`).

---

## 1. Assembly Preprocessor (`AsmPreprocessor`)

The assembly preprocessor extends Metasm's general C-style preprocessor (`metasm/preprocessor.rb`) to handle assembly-specific conventions, macros (`macro` / `endm`), equates (`equ`), comments beginning with `;`, and numeric/local labels.

* `AsmPreprocessor` is instantiated via `CPU#new_asmprepro` [metasm/main.rb:63-68]() or directly (`AsmPreprocessor.new`) [metasm/parse.rb:182-187]().
* It intercepts `;` line comments and transforms them into end-of-line (`:eol`) token blocks [metasm/parse.rb:216-228]().
* It manages assembler macros through the nested `AsmPreprocessor::Macro` class, supporting parameter substitution and macro-local label generation [metasm/parse.rb:110-169]().

```mermaid
graph TD
    A["RawAssemblyText"] -->|feed!| B["AsmPreprocessor"]
    B -->|readtok| C{"Token Classification"}
    C -->|"; comment"| D["Convertto:eol"]
    C -->|NameEQUVal| E["RegisterEquate"]
    C -->|NameMacroArgs| F["DefineAsmMacro"]
    C -->|StandardToken| G["EmitTokenStream"]
    
    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
```
Sources: [metasm/parse.rb:102-232]()

---

## 2. Parsing Pipeline: Instructions, Data, Labels, and Alignment

Assembly sequences are parsed into core data model elements defined in `metasm/main.rb` and `metasm/parse.rb`. The parsing flow maps text tokens into structured objects:

* **`Instruction`**: Represents an operation mnemonic, prefixes, and an array of arguments [metasm/main.rb:175-200](). Parsed by `CPU#parse_instruction` [metasm/parse.rb:20-56]().
* **`Data`**: Represents data specifications such as `db`, `dw`, `dd`, `dq`, repeat counts (`dup`), and uninitialized data [metasm/main.rb:202-219]().
* **`Label`**: Represents target markers or locations in code/data [metasm/main.rb:221-230]().
* **`Align` & `Padding`**: Directives for byte alignment and padding buffers [metasm/main.rb:232-253]().

```mermaid
graph TD
    Sub["Lexer/AsmPreprocessor Token Stream"] -->|parse_instruction| Inst["Instruction Object"]
    Sub -->|parse_argument| Expr["Expression / ModRM / Reg"]
    Sub -->|DataSpec db/dw/dd/dq| Dat["Data Object"]
    Sub -->|LabelDefinition| Lab["Label Object"]
    Sub -->|Directive .align/.pad| Aln["Align / Padding Object"]

    style Sub fill:none,stroke:#000,stroke-width:2px
    style Inst fill:none,stroke:#000,stroke-width:2px
    style Expr fill:none,stroke:#000,stroke-width:2px
    style Dat fill:none,stroke:#000,stroke-width:2px
    style Lab fill:none,stroke:#000,stroke-width:2px
    style Aln fill:none,stroke:#000,stroke-width:2px
```
Sources: [metasm/main.rb:175-253](), [metasm/parse.rb:20-100]()

---

## 3. Sequence Assembly: `assemble_sequence` and `assemble_resolve`

The compilation of an array of parsed syntax elements into raw bytes is handled by `ExeFormat#assemble_sequence` [metasm/encode.rb:10-44](). 

1. Elements are iterated and converted into raw chunks (`EncodedData`), `Label` exports, `Align`, `Padding`, or ambiguous instruction encoding arrays [metasm/encode.rb:19-39]().
2. If multiple encoding lengths exist for instructions or directives, `assemble_resolve` calculates minimal and maximal bounds across symbolic bindings (`minbinding` / `maxbinding`) to resolve variable lengths and branch displacements [metasm/encode.rb:51-140]().
3. Final fixups are applied to the generated `EncodedData` buffer [metasm/encode.rb:42]().

```mermaid
graph TD
    Seq["Array of Parsed Elements (Label, Instruction, Data, Align)"] -->|assemble_sequence| Loop["Iterate Elements"]
    Loop -->|Label| Exp["Add Export to EncodedData"]
    Loop -->|Data| DatEnc["Encode Data Buffer"]
    Loop -->|Instruction| CpuEnc["CPU#encode_instruction"]
    CpuEnc -->|Single EncodedData| Add1["Append to Active Buffer"]
    CpuEnc -->|Multiple Candidates| Ambig["Add Array for Resolution"]
    Loop -->|Align/Padding| AlnEnc["Push Align/Padding Node"]
    
    Ambig --> Resolve["ExeFormat#assemble_resolve"]
    AlnEnc --> Resolve
    Add1 --> Resolve
    DatEnc --> Resolve
    
    Resolve --> MinMax["Compute minbinding / maxbinding bounds"]
    MinMax --> Fixup["edata.fixup(binding)"]
    Fixup --> Final["Return EncodedData"]

    style Seq fill:none,stroke:#000,stroke-width:2px
    style Loop fill:none,stroke:#000,stroke-width:2px
    style Exp fill:none,stroke:#000,stroke-width:2px
    style DatEnc fill:none,stroke:#000,stroke-width:2px
    style CpuEnc fill:none,stroke:#000,stroke-width:2px
    style Add1 fill:none,stroke:#000,stroke-width:2px
    style Ambig fill:none,stroke:#000,stroke-width:2px
    style AlnEnc fill:none,stroke:#000,stroke-width:2px
    style Resolve fill:none,stroke:#000,stroke-width:2px
    style MinMax fill:none,stroke:#000,stroke-width:2px
    style Fixup fill:none,stroke:#000,stroke-width:2px
    style Final fill:none,stroke:#000,stroke-width:2px
```
Sources: [metasm/encode.rb:10-185]()

---

## 4. Instruction Encoding

Instruction encoding translates a high-level `Instruction` structure containing an opcode name and arguments into concrete binary machine code (`EncodedData` or byte arrays). CPU-specific backends implement instruction encoding rules (such as ModRM generation, immediate packing, and prefix application for CISC or bit-field packing for RISC architectures).

When an instruction has multiple valid length encodings (e.g., short vs. near jumps on x86), `cpu.encode_instruction` returns an array of candidate `EncodedData` buffers [metasm/encode.rb:27-34](). `assemble_resolve` then selects the optimal encoding that satisfies all relocation constraints without generating branch out-of-range errors [metasm/encode.rb:51-185]().

Sources: [metasm/encode.rb:27-39](), [samples/asmsyntax.rb:10-67]()

---
Sources: [metasm/main.rb:20-103](), [metasm/parse.rb:20-232](), [metasm/encode.rb:10-185]()

---

# Page: C Preprocessor

# C Preprocessor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metasm/preprocessor.rb](metasm/preprocessor.rb)
- [samples/factorize-headers-elfimports.rb](samples/factorize-headers-elfimports.rb)
- [samples/factorize-headers-peimports.rb](samples/factorize-headers-peimports.rb)
- [samples/factorize-headers.rb](samples/factorize-headers.rb)
- [tests/preprocessor.rb](tests/preprocessor.rb)

</details>



## Purpose and Scope

The Metasm C preprocessor, implemented in `metasm/preprocessor.rb`, provides a fully-featured, C-compatible lexical analyzer, macro expansion engine, and directive handler. It bridges raw source files and downstream parsers (such as the C parser and assembly parser) by processing directives like `#define`, `#include`, `#if`, and `#pragma`, converting raw input streams into discrete tokens of type `:string`, `:punct`, `:space`, `:eol`, and `:quoted`.

Sources: `metasm/preprocessor.rb:10-23` [metasm/preprocessor.rb:10-23]()

---

## Tokenizer Architecture (`Metasm::Preprocessor`)

The core tokenization and streaming logic resides in `Metasm::Preprocessor` [metasm/preprocessor.rb:23](). It exposes primary scanning methods including `nexttok`, `readtok`, and `unreadtok` [metasm/preprocessor.rb:12](). 

Tokens are represented by instances of `Metasm::Preprocessor::Token` [metasm/preprocessor.rb:25](). Each token encapsulates its classification, raw text, interpreted value, and source backtrace context.

### Token Types

| Token Type | Description | Regex / Pattern |
| :--- | :--- | :--- |
| `:string` | Identifiers and alphanumeric words | `/[a-Z0-9$_]+/` [metasm/preprocessor.rb:14]() |
| `:punct` | Punctuation, operators, unhandled characters | `[.,:*+-]/` etc. [metasm/preprocessor.rb:15]() |
| `:space` | Spaces, horizontal tabs, C-style comments (`/*...*/`), carriage returns | [metasm/preprocessor.rb:16]() |
| `:eol` | Newlines (`\n`), including line-continuations (`\`) and line comments (`//...`) | [metasm/preprocessor.rb:17]() |
| `:quoted` | Single-line quoted strings with escape sequence interpretation | [metasm/preprocessor.rb:18]() |

Line continuation backslashes (`\`) at the end of a line discard the newline and merge physical lines [metasm/preprocessor.rb:20](). Preprocessor directives must start with a `#` punctuation token immediately following an `:eol` (allowing leading whitespace) [metasm/preprocessor.rb:21]().

```mermaid
graph TD
  SourceInput["Raw Source Text"] --> PreprocessorScanner["Metasm::Preprocessor"]
  PreprocessorScanner -->|Tokenize| TokenTypeCheck{Token Type?}
  TokenTypeCheck -->|Word| TokString["Token :string"]
  TokenTypeCheck -->|Punctuation| TokPunct["Token :punct"]
  TokenTypeCheck -->|Whitespace| TokSpace["Token :space"]
  TokenTypeCheck -->|Newline| TokEol["Token :eol"]
  TokenTypeCheck -->|StringLiteral| TokQuoted["Token :quoted"]
  
  subclass PreprocessorScanner Metasm::Preprocessor
  subclass TokString Metasm::Preprocessor::Token
  subclass TokPunct Metasm::Preprocessor::Token
  subclass TokSpace Metasm::Preprocessor::Token
  subclass TokEol Metasm::Preprocessor::Token
  subclass TokQuoted Metasm::Preprocessor::Token
```
*Figure 1: Tokenizer conversion pipeline mapping raw source text to `Metasm::Preprocessor::Token` objects.*

Sources: `metasm/preprocessor.rb:10-64` [metasm/preprocessor.rb:10-64](), `tests/preprocessor.rb:22-32` [tests/preprocessor.rb:22-32]()

---

## Macro Expansion Engine (`Metasm::Preprocessor::Macro`)

Macro management and expansion are handled by `Metasm::Preprocessor::Macro` [metasm/preprocessor.rb:67](). Macros track their formal arguments (`@args`), body tokens (`@body`), variadic status (`@varargs`), and defining name (`@name`) [metasm/preprocessor.rb:67-76]().

### Macro Invocation Flow

When an identifier matches a defined macro, `Macro#apply` [metasm/preprocessor.rb:135]() processes the invocation:
1. **Argument Parsing:** `Macro.parse_arglist` parses nested argument token lists, ignoring top-level commas [metasm/preprocessor.rb:86-128]().
2. **Argument Binding:** Formal arguments are mapped to actual argument token arrays in a local hash (`hargs`), with variadic arguments (`...`) captured under `__VA_ARGS__` [metasm/preprocessor.rb:138-151]().
3. **Body Expansion & Operators:**
   - **Token Merging (`##`):** Concatenates adjacent tokens or merges identifiers [metasm/preprocessor.rb:172-195]().
   - **Stringizing (`#`):** Converts macro arguments into string literals [metasm/preprocessor.rb:196]() (`metasm/preprocessor.rb`).

```mermaid
graph TD
  MacroInvocation["Identifier Match"] --> MacroApply["Metasm::Preprocessor::Macro#apply"]
  MacroApply --> ParseArgs["Metasm::Preprocessor::Macro.parse_arglist"]
  ParseArgs --> BindArgs["Bind Arguments & __VA_ARGS__"]
  BindArgs --> ProcessBody["Iterate Macro Body Tokens"]
  ProcessBody --> CheckOp{Operator Check}
  CheckOp -->|TokenConcat ##| MergeTokens["Merge Adjacent Tokens"]
  CheckOp -->|Stringize #| StringizeArg["Convert Arg to String Literal"]
  CheckOp -->|Standard Token| ExpandNested["Recursive Macro Expansion"]
  
  subclass MacroApply Metasm::Preprocessor::Macro
  subclass ParseArgs Metasm::Preprocessor::Macro
```
*Figure 2: Macro expansion and operator resolution workflow inside `Metasm::Preprocessor::Macro`.*

Sources: `metasm/preprocessor.rb:67-196` [metasm/preprocessor.rb:67-196](), `tests/preprocessor.rb:113-154` [tests/preprocessor.rb:113-154]()

---

## `#include` and Directive Handling

The preprocessor evaluates conditional compilation directives (`#if`, `#ifdef`, `#ifndef`, `#elif`, `#else`, `#endif`) and handles file inclusion [tests/preprocessor.rb:59-102](). 

- **Include Paths:** Search paths are managed via `#pragma include_path`, `#pragma include_dir`, or programmatically through `include_search_path` [samples/factorize-headers.rb:25-26](), [samples/factorize-headers-peimports.rb:89]().
- **Hooked Includes:** Virtual include files can be mapped directly using `hooked_include` hashes without touching disk [tests/preprocessor.rb:167-170]().
- **Definitions:** Symbols are manipulated using `#define`, `define`, `define_strong`, and `define_weak` methods on the preprocessor instance [tests/preprocessor.rb:171-183]().

Sources: `tests/preprocessor.rb:59-183` [tests/preprocessor.rb:59-183](), `samples/factorize-headers.rb:22-30` [samples/factorize-headers.rb:22-30]()

---

## Factorization Tooling (`factorize-headers` and `factorize`)

Metasm provides utility scripts and methods (`CParser#factorize` and `Preprocessor#factorize`) to analyze source files or compiled binaries against header files, extracting only the necessary macro definitions and type declarations required by the code while stripping away the bulk of standard header files [samples/factorize-headers.rb:7-12]().

- **`samples/factorize-headers.rb`:** Parses a C source file utilizing standard headers and outputs a minimal self-contained subset of definitions [samples/factorize-headers.rb:42]().
- **`samples/factorize-headers-peimports.rb` & `samples/factorize-headers-elfimports.rb`:** Inspect PE/ELF binaries to retrieve imported functions, scan Windows DDK/Platform SDK or GCC headers via `CParser`, and generate header-independent source stubs containing only referenced symbols [samples/factorize-headers-peimports.rb:43-108](), [samples/factorize-headers-elfimports.rb:30-80]().

Sources: `samples/factorize-headers.rb:1-44` [samples/factorize-headers.rb:1-43](), `samples/factorize-headers-peimports.rb:43-110` [samples/factorize-headers-peimports.rb:43-109](), `samples/factorize-headers-elfimports.rb:30-81` [samples/factorize-headers-elfimports.rb:30-80]()

---

# Page: ExeFormat Base and SerialStruct

# ExeFormat Base and SerialStruct

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metasm.rb](metasm.rb)
- [metasm/exe_format/autoexe.rb](metasm/exe_format/autoexe.rb)
- [metasm/exe_format/macho.rb](metasm/exe_format/macho.rb)
- [metasm/exe_format/main.rb](metasm/exe_format/main.rb)
- [metasm/exe_format/serialstruct.rb](metasm/exe_format/serialstruct.rb)
- [metasm/exe_format/shellcode.rb](metasm/exe_format/shellcode.rb)
- [metasm/exe_format/swf.rb](metasm/exe_format/swf.rb)

</details>



## Purpose and Scope

This section covers the foundational architecture for binary container handling in Metasm. It details the `Metasm::ExeFormat` base class abstraction (`metasm/exe_format/main.rb`), the declarative binary structure serialization DSL `Metasm::SerialStruct` (`metasm/exe_format/serialstruct.rb`), the `Metasm::Shellcode` container format (`metasm/exe_format/shellcode.rb`), and the signature-based file type dispatcher `Metasm::AutoExe` (`metasm/exe_format/autoexe.rb`).

---

## 1. ExeFormat Base Class (`Metasm::ExeFormat`)

`Metasm::ExeFormat` serves as the abstract base class for all executable and binary file representations in Metasm (such as PE, ELF, Mach-O, MZ, and Shellcode). It coordinates raw binary data buffers (`EncodedData`), disassembler integration, symbol resolution, and C compilation pipelines.

Key class methods and instance routines provided by `Metasm::ExeFormat` include:
- `Metasm::ExeFormat.load` and `Metasm::ExeFormat.load_file`: Initialize an instance wrapping raw strings or files via `VirtualFile` (`metasm/exe_format/main.rb:17-38`).
- `Metasm::ExeFormat.decode` and `Metasm::ExeFormat.decode_file`: Load and immediately invoke structural parsing (`metasm/exe_format/main.rb:40-58`).
- `Metasm::ExeFormat.assemble`: Parse assembly source text using a given CPU backend and generate machine code (`metasm/exe_format/main.rb:91-96`).
- `Metasm::ExeFormat.compile_c`: Parse C source code via `C::Parser`, compile it to assembly via `@cpu.new_ccompiler`, and assemble the output into the container format (`metasm/exe_format/main.rb:105-114`).
- `Metasm::ExeFormat#init_disassembler` and `Metasm::ExeFormat#disassemble`: Feed container sections into a new or existing `Disassembler` instance and trigger analysis from entrypoints (`metasm/exe_format/main.rb:152-186`).

### Diagram: ExeFormat Lifecycle and Subsystem Bridge

```mermaid
graph TD
    File["DiskFile / RawString"] -->|ExeFormat.load_file| ExeInstance["Metasm::ExeFormat"]
    ExeInstance -->|decode| Headers["Parsed Headers & Sections"]
    ExeInstance -->|init_disassembler| Disasm["Disassembler.new"]
    Headers -->|each_section| Disasm
    ExeInstance -->|compile_c| CParser["C::Parser"]
    CParser -->|compile| Compiler["CPU::CCompiler"]
    Compiler -->|assemble| ExeInstance
    
    subclass ExeInstance Metasm::ExeFormat
    subclass Disasm Metasm::Disassembler
    subclass CParser C::Parser
```
*Sources: `metasm/exe_format/main.rb:17-186`*

---

## 2. Declarative Binary Structure DSL (`Metasm::SerialStruct`)

`Metasm::SerialStruct` provides a domain-specific language (DSL) to declare, decode, encode, and inspect binary structures (such as file headers, section tables, and descriptors) without writing manual byte-offset parsing logic (`metasm/exe_format/serialstruct.rb:8-141`).

### Field Definitions and Introspection

Subclasses of `Metasm::SerialStruct` declare fields using class methods:
- `new_int_field`: Dynamically defines readers, writers, and sizing methods for primitive integer types (e.g., `byte`, `half`, `word`, `xword`) (`metasm/exe_format/serialstruct.rb:34-46`).
- `mem(name, len, defval)`: Reads/writes a fixed-size raw memory byte string (`metasm/exe_format/serialstruct.rb:58-60`).
- `str(name, len, defval)`: Reads/writes a fixed-size, null-padded ASCII string (`metasm/exe_format/serialstruct.rb:62-67`).
- `strz(name, defval)`: Reads/writes a null-terminated string (`metasm/exe_format/serialstruct.rb:69-77`).
- `bitfield(inttype, h)`: Extracts and packs multiple sub-fields within a single integer word using bit masks and shifts (`metasm/exe_format/serialstruct.rb:98-133`).
- `decode_hook`: Inserts custom procedural logic before or during the sequential decoding pass (`metasm/exe_format/serialstruct.rb:136-140`).
- `fld_enum` and `fld_bits`: Map numeric field values to symbolic hash constants or bit flags during initialization and encoding (`metasm/exe_format/serialstruct.rb:90-91`).

### Decoding and Encoding Data Flow

When `SerialStruct#decode(exe)` or `SerialStruct#encode(exe)` is invoked:
1. `struct_fields(exe)` retrieves the registered field descriptor array for the structure class (`metasm/exe_format/serialstruct.rb:160-165`).
2. During decoding, each field's decode lambda or reader method reads from the underlying `EncodedData` stream (`exe.curencoded`), resolves enums/bits, and sets instance variables (`metasm/exe_format/serialstruct.rb:167-181`).
3. During encoding, `set_default_values` populates uninitialized fields, and field encode lambdas pack values back into an `EncodedData` buffer (`metasm/exe_format/serialstruct.rb:184-209`).

### Diagram: SerialStruct Definition and Serialization Pipeline

```mermaid
graph TD
    DSL["SerialStruct DSL (word, mem, bitfield)"] -->|Defines| FieldRegistry["@@fields Hash"]
    FieldRegistry -->|struct_fields| StructInstance["Metasm::SerialStruct Instance"]
    StructInstance -->|decode| ByteStream["EncodedData Buffer"]
    ByteStream -->|read| StructInstance
    StructInstance -->|set_default_values| Defaults["Default Values & Enums"]
    Defaults -->|encode| PackedBytes["EncodedData Output"]
    
    subclass StructInstance Metasm::SerialStruct
    subclass ByteStream EncodedData
```
*Sources: `metasm/exe_format/serialstruct.rb:24-209`*

---

## 3. Shellcode Format (`Metasm::Shellcode`)

`Metasm::Shellcode` inherits from `Metasm::ExeFormat` and represents raw, unformatted instruction streams or position-independent shellcode (`metasm/exe_format/shellcode.rb:11-121`).

### Core Features

- **Source Buffer**: Maintains an array of parse elements in `@source` (`metasm/exe_format/shellcode.rb:13`).
- **Base Address**: Supports an optional base address (`@base_addr`) managed via constructor arguments or assembly directives like `.base`, `.baseaddr`, or `.base_addr` (`metasm/exe_format/shellcode.rb:17-38`).
- **Section Mapping**: Implements `each_section` and `get_section_at` to expose the underlying `EncodedData` buffer at the specified base address (`metasm/exe_format/shellcode.rb:41-53`).
- **Virtual Subclasses**: Provides `Metasm::Shellcode.withcpu(cpu)` to dynamically generate an anonymous subclass pre-bound to a specific target architecture (`metasm/exe_format/shellcode.rb:108-120`).

Sources: `metasm/exe_format/shellcode.rb:11-121`

---

## 4. AutoExe Signature Dispatcher (`Metasm::AutoExe`)

`Metasm::AutoExe` is a dispatcher class that inspects raw binary headers and dynamically determines the correct `ExeFormat` subclass to instantiate (`metasm/exe_format/autoexe.rb:11-76`).

### Signature Detection Flow

- `Metasm::AutoExe.load(str)` calls `execlass_from_signature(s)`, which iterates through registered signatures (`@signatures`) matching against literal strings or evaluation procs (`metasm/exe_format/autoexe.rb:15-29`).
- Default registered formats include:
  - ELF (`\x7fELF`) (`metasm/exe_format/autoexe.rb:54`)
  - PE (`MZ` header with offset pointer to `PE\0\0`) (`metasm/exe_format/autoexe.rb:55`)
  - Mach-O (Big/little endian magic numbers) (`metasm/exe_format/autoexe.rb:56`)
  - Universal Binary (`\xca\xfe\xba\xbe`) (`metasm/exe_format/autoexe.rb:57`)
  - DEX, DEY, FatELF, ZIP, and WASM (`\0asm`) (`metasm/exe_format/autoexe.rb:58-62`)
- `Metasm::LoadedAutoExe` provides a specialized variant for memory-mapped process dumps (`LoadedPE`, `LoadedELF`) (`metasm/exe_format/autoexe.rb:79-84`).
- `Metasm::AutoExe.orshellcode(cpu)` returns an anonymous subclass that falls back to a `Shellcode` container when no known executable header signature matches (`metasm/exe_format/autoexe.rb:66-75`).

Sources: `metasm/exe_format/autoexe.rb:11-84`

---

# Page: CPU Architectures

# CPU Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metasm/cpu/arm/debug.rb](metasm/cpu/arm/debug.rb)
- [metasm/cpu/arm/opcodes.rb](metasm/cpu/arm/opcodes.rb)
- [metasm/cpu/bpf.rb](metasm/cpu/bpf.rb)
- [metasm/cpu/bpf/opcodes.rb](metasm/cpu/bpf/opcodes.rb)
- [metasm/cpu/ia32/decode.rb](metasm/cpu/ia32/decode.rb)
- [metasm/cpu/ia32/encode.rb](metasm/cpu/ia32/encode.rb)
- [metasm/cpu/ia32/opcodes.rb](metasm/cpu/ia32/opcodes.rb)
- [metasm/cpu/x86_64/decode.rb](metasm/cpu/x86_64/decode.rb)
- [metasm/cpu/x86_64/encode.rb](metasm/cpu/x86_64/encode.rb)
- [metasm/cpu/x86_64/opcodes.rb](metasm/cpu/x86_64/opcodes.rb)

</details>



This page provides a high-level overview of how CPU backends are structured within Metasm and surveys the hardware and virtual architectures supported by the framework. In Metasm, a CPU backend encapsulates everything required to translate between human-readable assembly instructions and raw machine code bytes, alongside support for disassembly, emulation, debugging, and C compilation/decompilation.

For detailed information on specific architecture families, refer to the following child pages:
- [x86 / IA32 and x86_64](#3.1)
- [ARM, ARM64, MIPS, PPC and other RISC backends](#3.2)
- [Bytecode and VM Targets](#3.3)
- [Microcontroller and Retro CPUs](#3.4)

---

## CPU Backend Structure and Pipeline

Metasm CPU backends follow a modular directory structure under `metasm/cpu/`. Each architecture implements a shared set of capabilities through standardized classes and methods. A typical CPU backend consists of several discrete components handling instruction definition, decoding, encoding, parsing, rendering, debugging, and decompilation.

The core pipeline components and their respective responsibilities are organized as follows:

| Component File | Primary Role & Responsibilities | Key Classes & Methods |
| :--- | :--- | :--- |
| `main.rb` | Defines the CPU class, register sets, default word size, endianness, and architecture-specific constants. | `Metasm::Ia32`, `Metasm::X86_64`, `Metasm::ARM` |
| `opcodes.rb` | Registers the instruction set via definition DSL helpers, opcode masks, and properties. | `addop`, `Metasm::Opcode`, `init_cpu_constants` [metasm/cpu/ia32/opcodes.rb:11-33]() |
| `decode.rb` | Consumes `EncodedData` streams, resolves prefixes, decodes ModRM/SIB bytes, and produces `DecodedInstruction` objects. | `decode_findopcode`, `decode_instr_op`, `Metasm::Ia32::ModRM.decode` [metasm/cpu/ia32/decode.rb:13-70]() |
| `encode.rb` | Serializes assembly instructions and operands back into raw machine code bytes, managing prefixes and relocations. | `encode_instr_op`, `Metasm::X86_64::ModRM#encode` [metasm/cpu/x86_64/encode.rb:18-105]() |
| `parse.rb` / `render.rb` | Translates textual assembly syntax into internal instruction structures and formats instructions back into strings. | Parsing rules, formatting routines |
| `debug.rb` | Provides live debugging hooks, register lists, flag mapping, and single-step criteria. | `dbg_register_list`, `dbg_need_stepover` [metasm/cpu/arm/debug.rb:11-37]() |

### Diagram: CPU Backend Execution Pipeline

The following diagram illustrates how raw binary streams and textual assembly flow through the core CPU backend components during disassembly, assembly, and execution tracking:

```mermaid
graph TD
    subgraph "Natural Language Space"
        AsmText["Assembly Text"] --> Parser["cpu/parse.rb"]
        DisasmOutput["Rendered Instruction"] <-- Renderer["cpu/render.rb"]
    end

    subgraph "Code Entity Space"
        Parser --> OpcodeList["Metasm::Opcode (opcodes.rb)"]
        OpcodeList --> Encoder["encode.rb / encode_instr_op"]
        
        RawBytes["EncodedData Byte Stream"] --> Decoder["decode.rb / decode_findopcode"]
        Decoder --> ModRM["ModRM.decode (ia32/x86_64)"]
        ModRM --> DecIns["DecodedInstruction"]
        DecIns --> Renderer
        
        DecIns --> Debugger["debug.rb / dbg_register_list"]
    end

    Encoder --> BinOutput["Binary Machine Code"]
    RawBytes --> Decoder
```

Sources: [metasm/cpu/ia32/decode.rb:13-180](), [metasm/cpu/ia32/opcodes.rb:11-33](), [metasm/cpu/x86_64/encode.rb:18-110](), [metasm/cpu/arm/debug.rb:11-37]()

---

## Architecture Backend Mapping

Metasm bridges high-level architecture concepts to specific Ruby classes across hardware platforms and virtual machine targets. 

### Diagram: Architecture to Code Entity Mapping

```mermaid
graph TD
    subgraph "Architecture Concepts"
        IA32["IA32 / x86"] --> X86Class["Metasm::Ia32"]
        X64["x86_64"] --> X64Class["Metasm::X86_64"]
        ARM["ARM / ARM64"] --> ARMClass["Metasm::ARM"]
        VM["Bytecode / BPF"] --> BPFClass["Metasm::BPF"]
        Retro["Retro CPUs (Z80, MCS51)"] --> RetroClass["Metasm::MCS51"]
    end

    subgraph "Code Entity Space"
        X86Class --> Ia32Files["metasm/cpu/ia32/"]
        X64Class --> X64Files["metasm/cpu/x86_64/"]
        ARMClass --> ArmFiles["metasm/cpu/arm/"]
        BPFClass --> BpfFiles["metasm/cpu/bpf/opcodes.rb"]
        RetroClass --> RetroFiles["metasm/cpu/mcs51/"]
    end
```

Sources: [metasm/cpu/ia32/opcodes.rb:7-10](), [metasm/cpu/x86_64/opcodes.rb:7-11](), [metasm/cpu/arm/opcodes.rb:7-10](), [metasm/cpu/bpf/opcodes.rb:6-10]()

---

## Supported Architectures Overview

Metasm supports a wide variety of hardware architectures and virtual execution targets, ranging from mainstream desktop processors to specialized microcontrollers and JIT/bytecode interpreters.

### 3.1 x86 / IA32 and x86_64
The x86 and x86_64 backends are the most feature-complete in Metasm, supporting complex opcode decoding, ModRM and SIB byte parsing, REX/VEX prefix handling, full assembly parsing and rendering, as well as dedicated C compilation and decompilation backends.
* For details, see [x86 / IA32 and x86_64](#3.1).

### 3.2 ARM, ARM64, MIPS, PPC and other RISC backends
Supports major RISC architectures including ARM (v6/v7), ARM64 (AArch64), MIPS, PowerPC (PPC), SuperH (SH4), OpenRISC, ST20, and ARC. These backends provide instruction definitions, fixed-width decoders, and architecture-specific debugging support.
* For details, see [ARM, ARM64, MIPS, PPC and other RISC backends](#3.2).

### 3.3 Bytecode and VM Targets
Non-hardware execution targets designed for analysis, compilation, or emulation. This category includes WebAssembly (WASM), Dalvik (Android DEX), Python bytecode (`PYC`), BPF/eBPF packet filters, and DWARF expression virtual machines.
* For details, see [Bytecode and VM Targets](#3.3).

### 3.4 Microcontroller and Retro CPUs
Supports resource-constrained and vintage hardware architectures such as Intel MCS51 (8051), MSP430, Zilog Z80, Calendar/Compute CY16, and Microchip PIC16C, complete with test coverage in the test suite.
* For details, see [Microcontroller and Retro CPUs](#3.4).

Sources: [metasm/cpu/ia32/decode.rb:1-20](), [metasm/cpu/x86_64/opcodes.rb:1-15](), [metasm/cpu/arm/opcodes.rb:1-20](), [metasm/cpu/bpf/opcodes.rb:1-15]()

---

# Page: x86 / IA32 and x86_64

# x86 / IA32 and x86_64

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metasm/cpu/arm.rb](metasm/cpu/arm.rb)
- [metasm/cpu/dwarf/debug.rb](metasm/cpu/dwarf/debug.rb)
- [metasm/cpu/ia32.rb](metasm/cpu/ia32.rb)
- [metasm/cpu/ia32/debug.rb](metasm/cpu/ia32/debug.rb)
- [metasm/cpu/ia32/decode.rb](metasm/cpu/ia32/decode.rb)
- [metasm/cpu/ia32/decompile.rb](metasm/cpu/ia32/decompile.rb)
- [metasm/cpu/ia32/main.rb](metasm/cpu/ia32/main.rb)
- [metasm/cpu/ia32/opcodes.rb](metasm/cpu/ia32/opcodes.rb)
- [metasm/cpu/x86_64.rb](metasm/cpu/x86_64.rb)
- [metasm/cpu/x86_64/debug.rb](metasm/cpu/x86_64/debug.rb)
- [metasm/cpu/x86_64/decode.rb](metasm/cpu/x86_64/decode.rb)
- [metasm/cpu/x86_64/decompile.rb](metasm/cpu/x86_64/decompile.rb)
- [metasm/cpu/x86_64/encode.rb](metasm/cpu/x86_64/encode.rb)
- [metasm/cpu/x86_64/opcodes.rb](metasm/cpu/x86_64/opcodes.rb)
- [samples/emubios.rb](samples/emubios.rb)

</details>



## Purpose and Scope
This section details the implementation of the x86 architecture family within Metasm, covering both the 16/32-bit IA32 backend (`Metasm::Ia32`) and the 64-bit x86_64 extension (`Metasm::X86_64`). It outlines the class hierarchies for registers and memory operands (`ModRM`), binary decoding and lookaside optimization, instruction encoding pipelines, debugging hooks, and C compilation/decompilation support.

Sources: `metasm/cpu/ia32/main.rb:1-301`, `metasm/cpu/x86_64.rb:1-17`

---

## 1. Architecture & Core Argument Representations
The IA32 and x86_64 CPU engines rely on declarative argument abstractions subclassing `Metasm::Ia32::Argument`. These map numeric representations and string tokens to internal objects like general-purpose registers (`Reg`), SIMD registers (`SimdReg`), control/debug/test registers, and memory references (`ModRM`).

* **`Metasm::Ia32::Reg`**: Manages general-purpose registers across 8-bit, 16-bit, 32-bit, and (for x86_64) 64-bit widths (`[metasm/cpu/ia32/main.rb:121-149]()`). Provides bit-sharing analysis via `share?`.
* **`Metasm::Ia32::SimdReg`**: Handles MMX, XMM, and YMM registers with variable bit widths (`[metasm/cpu/ia32/main.rb:103-118]()`).
* **`Metasm::Ia32::ModRM`**: Represents x86 memory indirections with base, index, scale, and immediate displacement components (`[metasm/cpu/ia32/main.rb:169-218]()`).

Sources: `metasm/cpu/ia32/main.rb:16-218`

---

## 2. Opcode Tables and Lookaside
Instruction definitions are populated via helper methods like `addop`, `addop_macro1`, and `addop_macrotttn` within CPU feature sets (`[metasm/cpu/ia32/opcodes.rb:38-122]`, `[metasm/cpu/x86_64/opcodes.rb:17-68]()`). 

To accelerate instruction decoding, Metasm builds a byte lookaside table (`@bin_lookaside`) and computes bit masks for each opcode (`bin_mask`) based on field widths (`[metasm/cpu/ia32/decode.rb:81-106]()`).

```mermaid
graph TD
    A["cpu_opcode_definitions"] --> B["Metasm::Ia32#build_bin_lookaside"]
    B --> C["Metasm::Ia32#build_opcode_bin_mask"]
    C --> D["@bin_lookaside"]
    D --> E["Metasm::Ia32#decode_findopcode"]
    
    subD["Code Entities"]
    subD --- A
    subD --- B
    subD --- C
    subD --- D
    subD --- E
```
*Diagram 1: Opcode Lookaside Construction Pipeline.*

Sources: `metasm/cpu/ia32/opcodes.rb:38-122`, `metasm/cpu/ia32/decode.rb:81-106`, `metasm/cpu/x86_64/opcodes.rb:17-68`

---

## 3. Decoding and ModRM Engine
The decoding loop scans instruction streams by matching byte sequences against `@bin_lookaside`. Prefix bytes (such as operand size overrides `0x66`, address size overrides `0x67`, lock/rep prefixes, and segment overrides) are accumulated into `DecodedInstruction` prefixes (`[metasm/cpu/ia32/decode.rb:108-180]()`).

In x86_64, `decode_prefix` additionally recognizes REX prefix bytes (`0x40` through `0x4F`) to set up `rex_r`, `rex_x`, `rex_b`, and `rex_w` fields (`[metasm/cpu/x86_64/decode.rb:75-92]()`). `ModRM.decode` processes the ModRM byte, scaling bytes (SIB), and immediate displacements into symbolic `Indirection` expressions (`[metasm/cpu/ia32/decode.rb:12-70]`, `[metasm/cpu/x86_64/decode.rb:12-73]()`).

Sources: `metasm/cpu/ia32/decode.rb:12-180`, `metasm/cpu/x86_64/decode.rb:12-92`

---

## 4. Encoding Pipeline
Encoding translates an abstract instruction node back into raw binary bytes via `encode_instr_op` (`[metasm/cpu/x86_64/encode.rb:109-218]()`). 
* It determines operand sizes and computes REX prefixes (`rex_w`, `rex_r`, `rex_x`, `rex_b`) for 64-bit operations.
* `ModRM#encode` serializes memory operands, computing SIB bytes and optimizing integer displacement widths to `i8` or `i32` formats (`[metasm/cpu/x86_64/encode.rb:18-104]()`).

Sources: `metasm/cpu/x86_64/encode.rb:18-218`

---

## 5. Debugging Integration
The CPU backends provide hardware breakpoint manipulation, single-stepping, and stack unwinding utilities required by live debuggers or emulators (`[metasm/cpu/ia32/debug.rb:11-212]()`).
* **Breakpoints**: `dbg_enable_bpx` implements software breakpoints via `0xCC` patches (`[metasm/cpu/ia32/debug.rb:88-96]()`), while `dbg_enable_bphw` configures debug registers `DR0`-`DR3` and `DR7` for hardware breakpoints (`[metasm/cpu/ia32/debug.rb:111-123]()`).
* **Stack Tracing**: `dbg_stacktrace` walks frame pointers (`EBP`/`RBP`) to reconstruct stack backtraces (`[metasm/cpu/ia32/debug.rb:167-184]()`).

Sources: `metasm/cpu/ia32/debug.rb:11-212`, `metasm/cpu/dwarf/debug.rb:11-38`

---

## 6. C Compilation and Decompilation Backends
The decompiler extensions (`[metasm/cpu/ia32/decompile.rb]()`, `[metasm/cpu/x86_64/decompile.rb]()`) adapt generic decompilation passes to x86-specific calling conventions and stack management.

```mermaid
graph TD
    A["Metasm::Ia32#decompile_makestackvars"] --> B["Metasm::Ia32#decompile_get_func_args"]
    B --> C["Metasm::X86_64#func_abi"]
    C --> D["Metasm::X86_64#decompile_check_abi"]
    
    subD["Code Entities Space"]
    subD --- A
    subD --- B
    subD --- C
    subD --- D
```
*Diagram 2: Decompilation and Calling Convention Pipeline.*

* **Stack Variables**: `decompile_makestackvars` binds stack offsets relative to `:frameptr` using backtrace analysis (`[metasm/cpu/ia32/decompile.rb:13-58]()`).
* **Calling Conventions**: `X86_64#func_abi` selects argument registers based on target OS ABIs (e.g., Microsoft x64 vs. System V AMD64) (`[metasm/cpu/x86_64/decompile.rb:11-21]()`).

Sources: `metasm/cpu/ia32/decompile.rb:13-171`, `metasm/cpu/x86_64/decompile.rb:11-67`

---

# Page: ARM, ARM64, MIPS, PPC and other RISC backends

# ARM, ARM64, MIPS, PPC and other RISC backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metasm/cpu/arc.rb](metasm/cpu/arc.rb)
- [metasm/cpu/arc/decode.rb](metasm/cpu/arc/decode.rb)
- [metasm/cpu/arc/main.rb](metasm/cpu/arc/main.rb)
- [metasm/cpu/arc/opcodes.rb](metasm/cpu/arc/opcodes.rb)
- [metasm/cpu/arm/decode.rb](metasm/cpu/arm/decode.rb)
- [metasm/cpu/arm/encode.rb](metasm/cpu/arm/encode.rb)
- [metasm/cpu/arm/main.rb](metasm/cpu/arm/main.rb)
- [metasm/cpu/arm/parse.rb](metasm/cpu/arm/parse.rb)
- [metasm/cpu/arm/render.rb](metasm/cpu/arm/render.rb)
- [metasm/cpu/arm64.rb](metasm/cpu/arm64.rb)
- [metasm/cpu/arm64/debug.rb](metasm/cpu/arm64/debug.rb)
- [metasm/cpu/arm64/decode.rb](metasm/cpu/arm64/decode.rb)
- [metasm/cpu/arm64/encode.rb](metasm/cpu/arm64/encode.rb)
- [metasm/cpu/arm64/main.rb](metasm/cpu/arm64/main.rb)
- [metasm/cpu/arm64/opcodes.rb](metasm/cpu/arm64/opcodes.rb)
- [metasm/cpu/arm64/parse.rb](metasm/cpu/arm64/parse.rb)
- [metasm/cpu/arm64/render.rb](metasm/cpu/arm64/render.rb)
- [metasm/cpu/mips/decode.rb](metasm/cpu/mips/decode.rb)
- [metasm/cpu/mips/encode.rb](metasm/cpu/mips/encode.rb)
- [metasm/cpu/mips/main.rb](metasm/cpu/mips/main.rb)
- [metasm/cpu/mips/opcodes.rb](metasm/cpu/mips/opcodes.rb)
- [metasm/cpu/openrisc.rb](metasm/cpu/openrisc.rb)
- [metasm/cpu/openrisc/debug.rb](metasm/cpu/openrisc/debug.rb)
- [metasm/cpu/openrisc/decode.rb](metasm/cpu/openrisc/decode.rb)
- [metasm/cpu/openrisc/decompile.rb](metasm/cpu/openrisc/decompile.rb)
- [metasm/cpu/openrisc/main.rb](metasm/cpu/openrisc/main.rb)
- [metasm/cpu/openrisc/opcodes.rb](metasm/cpu/openrisc/opcodes.rb)
- [metasm/cpu/openrisc/render.rb](metasm/cpu/openrisc/render.rb)
- [metasm/cpu/ppc/decode.rb](metasm/cpu/ppc/decode.rb)
- [metasm/cpu/ppc/encode.rb](metasm/cpu/ppc/encode.rb)
- [metasm/cpu/ppc/main.rb](metasm/cpu/ppc/main.rb)
- [metasm/cpu/ppc/opcodes.rb](metasm/cpu/ppc/opcodes.rb)
- [metasm/cpu/ppc/parse.rb](metasm/cpu/ppc/parse.rb)
- [metasm/cpu/sh4/decode.rb](metasm/cpu/sh4/decode.rb)
- [metasm/cpu/sh4/main.rb](metasm/cpu/sh4/main.rb)
- [metasm/cpu/st20.rb](metasm/cpu/st20.rb)
- [metasm/cpu/st20/decode.rb](metasm/cpu/st20/decode.rb)
- [metasm/cpu/st20/decompile.rb](metasm/cpu/st20/decompile.rb)
- [metasm/cpu/st20/main.rb](metasm/cpu/st20/main.rb)
- [metasm/cpu/st20/opcodes.rb](metasm/cpu/st20/opcodes.rb)
- [misc/openrisc-parser.rb](misc/openrisc-parser.rb)

</details>



## Purpose and Scope

This page documents the implementation details of Metasm's Reduced Instruction Set Computer (RISC) CPU backends, covering **ARM**, **ARM64 (AArch64)**, **MIPS**, **PowerPC (PPC)**, **SuperH (SH4)**, **OpenRISC**, **ST20**, and **ARC**. These backends supply the instruction definitions, binary encoding/decoding logic, register and memory reference representations, disassembler interpretation hooks, and dataflow/backtrace bindings required to analyze, assemble, and decompile RISC binaries.

Sources: `[metasm/cpu/arm64/main.rb:1-104]()`, `[metasm/cpu/mips/main.rb:1-10]()`, `[metasm/cpu/openrisc/main.rb:1-70]()`

---

## 1. Common Architecture Pattern for RISC Backends

Every RISC backend in Metasm inherits from the base `CPU` class (`[metasm/main.rb]()`) and organizes its functionality into modular components per target architecture:
- `main.rb`: Defines register classes (`Reg`, `FpReg`), memory reference classes (`Memref`), endianness configuration, and architecture parameters.
- `opcodes.rb`: Defines the instruction set via helper methods (`addop`), field masks, shifts, and operand types.
- `decode.rb`: Implements binary lookaside tables (`build_bin_lookaside`), opcode matching (`decode_findopcode`), operand decoding (`decode_instr_op`), and relative address interpretation (`decode_instr_interpret`).
- `encode.rb`: Handles assembly parsing and binary emission.
- `render.rb`: Formats instruction components back into human-readable assembly text.
- `debug.rb` and `decompile.rb`: Provide debugging state hooks and high-level compiler/decompiler intermediate representations.

Sources: `[metasm/cpu/arm64/main.rb:10-103]`, `[metasm/cpu/openrisc/decode.rb:1-120]()`

---

## 2. ARM and ARM64 (AArch64) Backends

### ARM64 Implementation Details
The `ARM64` backend (`[metasm/cpu/arm64/main.rb]()`) targets 64-bit ARMv8 architectures. 

- **Register Representation (`ARM64::Reg`)**: Maps integer registers `x0`-`x30`, stack pointer `sp`, zero register `xzr`, and program counter `pc`, alongside their 32-bit counterparts (`w0`-`w30`, `wsp`, `wzr`) [metasm/cpu/arm64/main.rb:11-34]().
- **Memory References (`ARM64::Memref`)**: Supports base registers, scaled index registers, pre/post-increment modes (`:pre`, `:post`), and immediate offsets [metasm/cpu/arm64/main.rb:67-83]().
- **Decoding & Lookaside (`ARM64#build_bin_lookaside` & `ARM64#decode_findopcode`)**: Builds an 8-bit lookaside table using bits 24 to 31 of the 32-bit instruction word to accelerate opcode resolution [metasm/cpu/arm64/decode.rb:22-48]().
- **Operand Decoding (`ARM64#decode_instr_op`)**: Decodes shifted register operands (`ARM64::RegShift`), extended registers, bitmask immediates (logical immediate decoding algorithms matching ARM architecture specifications), and PC-relative page offsets (`:pcrel_page`) [metasm/cpu/arm64/decode.rb:50-154]().
- **Backtrace Bindings (`ARM64#init_backtrace_binding`)**: Maps instructions (`mov`, `add`, `ldr`, `stp`, logical operations) to symbolic expression updaters for dataflow analysis [metasm/cpu/arm64/decode.rb:167-194]().

```mermaid
graph TD
    A["Raw U32 Binary Word"] --> B["ARM64#decode_findopcode"]
    B --> C["Lookup in ARM64#build_bin_lookaside"]
    C --> D["DecodedInstruction di"]
    D --> E["ARM64#decode_instr_op"]
    E --> F["Parse Fields: rn, rt, bitmask_imm, Memref"]
    F --> G["ARM64#decode_instr_interpret"]
    G --> H["Resolve PC-relative / Page-relative targets"]

    subgraph "Code Entity Space"
        B
        C
        D
        E
        G
    end

    subgraph "Natural Language Space"
        A
        F
        H
    end
```
Sources: `[metasm/cpu/arm64/decode.rb:1-194]`, `[metasm/cpu/arm64/main.rb:1-104]`

---

## 3. MIPS Backend

The `MIPS` backend (`[metasm/cpu/mips/main.rb]()`, `[metasm/cpu/mips/decode.rb]()`) supports 32-bit and 64-bit MIPS instruction sets.

- **Lookaside & Decoding (`MIPS#build_bin_lookaside` & `MIPS#decode_findopcode`)**: Decodes 32-bit instructions (`:u32`), handling relocations embedded in expressions and matching bits [metasm/cpu/mips/decode.rb:21-59]().
- **Operand Extraction (`MIPS#decode_instr_op`)**: Extracts general-purpose registers (`rs`, `rt`, `rd`), coprocessor/floating-point registers (`ft`), immediate values (`i16`, `i20`, `i26`), and memory references (`rs_i16`) with sign/zero extension [metasm/cpu/mips/decode.rb:61-104]().
- **Branch Delay Slots & PC Interpretation (`MIPS#decode_instr_interpret`)**: Computes absolute branch destinations from relative offsets while accounting for MIPS delay slots [metasm/cpu/mips/decode.rb:110-128]().
- **Backtrace Bindings (`MIPS#init_backtrace_binding`)**: Implements semantics for arithmetic, shifts, loads/stores, hi/lo special registers (`:hi`, `:lo`), and multi/div operations [metasm/cpu/mips/decode.rb:130-183]().

```mermaid
graph TD
    M1["MIPS#decode_findopcode"] --> M2["MIPS#decode_instr_op"]
    M2 --> M3["Extract rs, rt, rd, i16, rs_i16"]
    M3 --> M4["MIPS#decode_instr_interpret"]
    M4 --> M5["Calculate Absolute Target from Delay Slot Offset"]
    M5 --> M6["MIPS#get_backtrace_binding"]

    subgraph "Code Entity Space"
        M1
        M2
        M4
        M6
    end

    subgraph "Natural Language Space"
        M3
        M5
    end
```
Sources: `[metasm/cpu/mips/decode.rb:1-183]`, `[metasm/cpu/mips/opcodes.rb:1-150]`

---

## 4. PowerPC (PPC), SuperH (SH4), OpenRISC, ST20 and ARC Backends

### OpenRISC Backend
The OpenRISC backend (`[metasm/cpu/openrisc.rb]()`) handles 32-bit OpenRISC (`or1k`) architectures.
- **Opcode Definitions (`OpenRisc#init_or1k`)**: Configures instruction masks, argument types (`:rA`, :`rB`, `:rD`, `:disp26`, `:rA_simm16`), and bitfields (`[metasm/cpu/openrisc/opcodes.rb:22-105]()`).
- **Decoding (`OpenRisc#decode_instr_op`)**: Maps instruction fields into `Reg`, `FpReg`, `Memref`, and signed immediates (`[metasm/cpu/openrisc/decode.rb:35-66]()`).
- **Dataflow (`OpenRisc#init_backtrace_binding`)**: Defines evaluation rules for flag setting (`sfeq`, `sfgts`), shift operations, loads/stores, and link register updates (`r9`) (`[metasm/cpu/openrisc/decode.rb:82-120]()`).

### SuperH (SH4) Backend
The `Sh4` backend (`[metasm/cpu/sh4/decode.rb]()`) handles 16-bit fixed-length RISC instructions for SuperH processors.
- **Transfer Size & Precision Modes**: Implements context-sensitive decoding via `transfer_size_mode` and `precision_mode` to resolve aliased floating-point instructions (`fmov.s` vs `fmov`) and register pairs (`FRn` vs `DRn`) (`[metasm/cpu/sh4/decode.rb:28-39]()`).
- **Operand Decoding (`Sh4#decode_instr_op`)**: Decodes general-purpose registers (`gpr`), bank registers, control registers (`vbr`, `gbr`, `sr`, `pr`), and complex PC-relative or indexed memory indirect modes (`[metasm/cpu/sh4/decode.rb:64-143]()`).

Sources: `[metasm/cpu/openrisc/decode.rb:1-173]`, `[metasm/cpu/openrisc/opcodes.rb:1-108]`, `[metasm/cpu/sh4/decode.rb:1-143]`

---

## Summary of RISC Decoder Subsystems

| Backend | Main Class File | Decoder File | Opcodes File | Key Addressing / Features |
| :--- | :--- | :--- | :--- | :--- |
| **ARM64** | `[metasm/cpu/arm64/main.rb]()` | `[metasm/cpu/arm64/decode.rb]()` | `[metasm/cpu/arm64/opcodes.rb]()` | Shifted/extended regs, bitmask immediates, page-relative PC |
| **MIPS** | `[metasm/cpu/mips/main.rb]()` | `[metasm/cpu/mips/decode.rb]()` | `[metasm/cpu/mips/opcodes.rb]()` | Delay slots, HI/LO registers, 26-bit absolute jumps |
| **OpenRISC** | `[metasm/cpu/openrisc/main.rb]()` | `[metasm/cpu/openrisc/decode.rb]()` | `[metasm/cpu/openrisc/opcodes.rb]()` | Flag-based branching (`bf`, `bnf`), 16-bit signed/unsigned immediates |
| **SuperH (SH4)** | `[metasm/cpu/sh4/main.rb]()` | `[metasm/cpu/sh4/decode.rb]()` | `[metasm/cpu/sh4/opcodes.rb]()` | 16-bit fixed length, precision mode flags, bank registers |

Sources: `[metasm/cpu/arm64/main.rb:1-104]`, `[metasm/cpu/mips/decode.rb:1-59]`, `[metasm/cpu/openrisc/main.rb:1-70]`, `[metasm/cpu/sh4/decode.rb:1-63]`

---

# Page: Bytecode and VM Targets

# Bytecode and VM Targets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metasm/cpu/arm64/decompile.rb](metasm/cpu/arm64/decompile.rb)
- [metasm/cpu/bpf/decode.rb](metasm/cpu/bpf/decode.rb)
- [metasm/cpu/bpf/main.rb](metasm/cpu/bpf/main.rb)
- [metasm/cpu/bpf/render.rb](metasm/cpu/bpf/render.rb)
- [metasm/cpu/dalvik.rb](metasm/cpu/dalvik.rb)
- [metasm/cpu/dalvik/decode.rb](metasm/cpu/dalvik/decode.rb)
- [metasm/cpu/dalvik/main.rb](metasm/cpu/dalvik/main.rb)
- [metasm/cpu/dalvik/opcodes.rb](metasm/cpu/dalvik/opcodes.rb)
- [metasm/cpu/dwarf.rb](metasm/cpu/dwarf.rb)
- [metasm/cpu/dwarf/decode.rb](metasm/cpu/dwarf/decode.rb)
- [metasm/cpu/dwarf/decompile.rb](metasm/cpu/dwarf/decompile.rb)
- [metasm/cpu/dwarf/encode.rb](metasm/cpu/dwarf/encode.rb)
- [metasm/cpu/dwarf/main.rb](metasm/cpu/dwarf/main.rb)
- [metasm/cpu/dwarf/opcodes.rb](metasm/cpu/dwarf/opcodes.rb)
- [metasm/cpu/ebpf.rb](metasm/cpu/ebpf.rb)
- [metasm/cpu/ebpf/debug.rb](metasm/cpu/ebpf/debug.rb)
- [metasm/cpu/ebpf/decode.rb](metasm/cpu/ebpf/decode.rb)
- [metasm/cpu/ebpf/main.rb](metasm/cpu/ebpf/main.rb)
- [metasm/cpu/ebpf/opcodes.rb](metasm/cpu/ebpf/opcodes.rb)
- [metasm/cpu/ebpf/render.rb](metasm/cpu/ebpf/render.rb)
- [metasm/cpu/python/decode.rb](metasm/cpu/python/decode.rb)
- [metasm/cpu/python/main.rb](metasm/cpu/python/main.rb)
- [metasm/cpu/python/opcodes.rb](metasm/cpu/python/opcodes.rb)
- [metasm/cpu/webasm.rb](metasm/cpu/webasm.rb)
- [metasm/cpu/webasm/debug.rb](metasm/cpu/webasm/debug.rb)
- [metasm/cpu/webasm/decode.rb](metasm/cpu/webasm/decode.rb)
- [metasm/cpu/webasm/decompile.rb](metasm/cpu/webasm/decompile.rb)
- [metasm/cpu/webasm/encode.rb](metasm/cpu/webasm/encode.rb)
- [metasm/cpu/webasm/main.rb](metasm/cpu/webasm/main.rb)
- [metasm/cpu/webasm/opcodes.rb](metasm/cpu/webasm/opcodes.rb)
- [metasm/exe_format/dex.rb](metasm/exe_format/dex.rb)
- [metasm/exe_format/pyc.rb](metasm/exe_format/pyc.rb)
- [metasm/exe_format/wasm.rb](metasm/exe_format/wasm.rb)

</details>



This page covers Metasm's non-hardware CPU backends and virtual machine targets. While Metasm provides robust support for physical CPU architectures (such as x86 and ARM), it also features specialized backends for stack/register-based software runtimes, sandboxed interpreters, and debugging/bytecode formats including **WebAssembly (Wasm)**, **Dalvik (Android)**, **Python bytecode**, **BPF/eBPF**, and **DWARF expression CPUs**.

---

## 1. WebAssembly (Wasm) Backend & ExeFormat

The WebAssembly target consists of a CPU instruction set architecture (`Metasm::WebAsm`) and an executable file format container (`Metasm::WasmFile`). 

### Decoding & Execution Context
WebAssembly features structured control flow (`block`, `loop`, `if`, `else`, `end`). When starting a disassembly pass, Metasm pre-decodes the control flow stack using `WebAsm#disassemble_init_context` to establish block boundaries, handle `br`/`br_if`/`br_table` branch targets, and resolve xrefs [metasm/cpu/webasm/decode.rb:32-90]().

The file format parser (`Metasm::WasmFile`) parses LEB128-encoded sections (`Type`, `Import`, `Function`, `Table`, `Memory`, `Global`, `Export`, `Element`, `Code`, `Data`) [metasm/exe_format/wasm.rb:18-22, 181-219]().

```mermaid
graph TD
    A["WasmFile Input Stream"] --> B["Header (0asm + version)"]
    B --> C["Module Parsers"]
    C --> D["Type Section"]
    C --> E["Import / Export Sections"]
    C --> F["Code Sections (Function Bodies)"]
    F --> G["WebAsm CPU Decoder"]
    G --> H["Control Flow Context (block/loop/if/end)"]
    H --> I["Decoded Instruction Stream"]

    style A fill:none,stroke:#000,stroke-width:2px
    style I fill:none,stroke:#000,stroke-width:2px
```
*Sources: [metasm/cpu/webasm/decode.rb:32-90](), [metasm/exe_format/wasm.rb:176-219]()*

### Decompilation Support
The WebAsm backend implements a decompiler integration (`Metasm::WebAsm#decompile_init` and `decompile_blocks`) that translates low-level WebAssembly stack manipulations and local/global variables into C code structures, managing the indirect call table and linear memory `mem` pointer [metasm/cpu/webasm/decompile.rb:25-116]().

---

## 2. BPF and eBPF Backends

Metasm implements support for both classical Berkeley Packet Filters (**BPF**) and Extended Berkeley Packet Filters (**eBPF**). 

- **Opcode Generation (`Metasm::EBPF`)**: The eBPF backend defines ALU operations (`add`, `sub`, `mul`, `div`, `or`, `and`, `shl`, `shr`, `mod`, `xor`, `mov`, `sar`), load/store operations (`lddw`, `ldabs`, `ldind`, `ldx`, `st`, `stx`, `xadd`), and jump/branch instructions (`jmp`, `jeq`, `jgt`, `jge`, `jset`, `jne`, `jsgt`, `jsge`, `call`, `tailcall`, `exit`) [metasm/cpu/ebpf/opcodes.rb:53-93]().
- **Addressing and Size Modifiers**: Instructions use size suffixes (`w` for word/32-bit, `h` for half-word/16-bit, `b` for byte/8-bit, `dw` for double-word/64-bit) as generated by helper methods like `addop_sz` and `addop_alu` [metasm/cpu/ebpf/opcodes.rb:21-42]().

```mermaid
graph TD
    A["eBPF Instruction Stream"] --> B["Opcode Lookup (bin_lookaside)"]
    B --> C["ALU Operations (add/sub/mov/div)"]
    B --> D["Memory Access (ldx/stx/ldabs)"]
    B --> E["Control Flow & Jumps (jeq/jne/tailcall/exit)"]
    C --> F["Symbolic Backtrace & Register Analysis"]
    D --> F
    E --> F

    style A fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
```
*Sources: [metasm/cpu/ebpf/opcodes.rb:12-93]()*

---

## 3. Dalvik Executable (DEX) & Python Bytecode (PYC)

Non-hardware targets also include virtual machine executable formats for high-level languages.

### Dalvik (`Metasm::DEX`)
The DEX format parser parses Android Dalvik archives (`classes.dex` / optimized DEX files `dey`). 
- It handles the file header structure (`Metasm::DEX::Header`), map lists (`Metasm::DEX::MapList`), string IDs, type IDs, field/method IDs, class definitions, and bytecode `CodeItem` blocks containing register allocations, instructions, and try/catch exception handlers (`Metasm::DEX::Try`, `Metasm::DEX::CatchHandler`) [metasm/exe_format/dex.rb:50-259]().

### Python Bytecode (`Metasm::PYC`)
The PYC loader (`Metasm::PYC`) supports deserialization across multiple Python runtime versions (Python 1.5 through Python 3.13) via `MAGICS` version identifiers [metasm/exe_format/pyc.rb:18-29]().
- **Marshal Decoding**: `PYC#decode_pymarshal` recursively parses marshalled Python code objects, tuples, lists, dictionaries, constants, names, and bytecode instructions [metasm/exe_format/pyc.rb:110-221]().

```mermaid
graph TD
    A["PYC / DEX File"] --> B{Format Type}
    B -->|DEX| C["DEX Header & MapList"]
    C --> D["StringId / TypeId / MethodId Tables"]
    D --> E["CodeItem & Try/Catch Exception Handlers"]
    
    B -->|PYC| F["PYC Header (Magic + Timestamp/Flags)"]
    F --> G["decode_pymarshal Parser"]
    G --> H["Python Code Objects & Bytecode Streams"]

    style A fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style H fill:none,stroke:#000,stroke-width:2px
```
*Sources: [metasm/exe_format/dex.rb:50-259](), [metasm/exe_format/pyc.rb:18-108, 110-221]()*

---

## 4. DWARF Expression CPU Target

Metasm includes a pseudo-CPU backend specifically designed to disassemble and evaluate **DWARF stack expressions** (`Metasm::Dwarf`), which are embedded inside debugging information to locate variables and compute dynamic frame offsets.

### Implementation and Backtrace Bindings
- **Decoding**: `Metasm::Dwarf` decodes stack operations (`addr`, `lit`, `dup`, `drop`, `over`, `pick`, `swap`, `rot`, `deref`, `add`, `sub`, `mul`, `div`, `and`, `or`, `xor`, `shl`, `shr`, `bra`) [metasm/cpu/dwarf/decode.rb:19-92]().
- **Stack Tracking**: `init_backtrace_binding` maps each DWARF expression opcode to symbolic stack operations modifying `:opstack`, permitting dataflow and decompilation of DWARF expressions into C expressions via `Metasm::Dwarf#decompile_blocks` [metasm/cpu/dwarf/decode.rb:55-95](), [metasm/cpu/dwarf/decompile.rb:52-188]().

```mermaid
graph TD
    A["DWARF Bytecode Expression"] --> B["Metasm::Dwarf Decoder"]
    B --> C["DecodedInstruction Stream"]
    C --> D["Backtrace Binding Engine (init_backtrace_binding)"]
    D --> E["Virtual Stack (:opstack manipulation)"]
    E --> F["Decompiler Output (C::CExpression / decompile_blocks)"]

    style A fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
```
*Sources: [metasm/cpu/dwarf/decode.rb:19-105](), [metasm/cpu/dwarf/decompile.rb:52-188]()*

---

Sources:
- [metasm/cpu/webasm/decode.rb:32-90]()
- [metasm/cpu/webasm/decompile.rb:25-116]()
- [metasm/cpu/webasm/opcodes.rb:30-211]()
- [metasm/cpu/webasm/main.rb:10-80]()
- [metasm/cpu/ebpf/opcodes.rb:12-93]()
- [metasm/cpu/dwarf/decode.rb:19-105]()
- [metasm/cpu/dwarf/decompile.rb:11-188]()
- [metasm/exe_format/wasm.rb:15-219]()
- [metasm/exe_format/dex.rb:14-259]()
- [metasm/exe_format/pyc.rb:14-221]()

---

# Page: Microcontroller and Retro CPUs

# Microcontroller and Retro CPUs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metasm/cpu/cy16.rb](metasm/cpu/cy16.rb)
- [metasm/cpu/cy16/decode.rb](metasm/cpu/cy16/decode.rb)
- [metasm/cpu/cy16/main.rb](metasm/cpu/cy16/main.rb)
- [metasm/cpu/cy16/opcodes.rb](metasm/cpu/cy16/opcodes.rb)
- [metasm/cpu/cy16/render.rb](metasm/cpu/cy16/render.rb)
- [metasm/cpu/mcs51.rb](metasm/cpu/mcs51.rb)
- [metasm/cpu/mcs51/decode.rb](metasm/cpu/mcs51/decode.rb)
- [metasm/cpu/mcs51/main.rb](metasm/cpu/mcs51/main.rb)
- [metasm/cpu/mcs51/opcodes.rb](metasm/cpu/mcs51/opcodes.rb)
- [metasm/cpu/msp430.rb](metasm/cpu/msp430.rb)
- [metasm/cpu/msp430/decode.rb](metasm/cpu/msp430/decode.rb)
- [metasm/cpu/msp430/main.rb](metasm/cpu/msp430/main.rb)
- [metasm/cpu/msp430/opcodes.rb](metasm/cpu/msp430/opcodes.rb)
- [metasm/cpu/z80/decode.rb](metasm/cpu/z80/decode.rb)
- [metasm/cpu/z80/opcodes.rb](metasm/cpu/z80/opcodes.rb)
- [tests/mcs51.rb](tests/mcs51.rb)

</details>



This page covers the implementation details, instruction decoding pipelines, architectural abstractions, and test coverage for the microcontroller and retro CPU backends hosted in Metasm, specifically `MCS51` (8051), `MSP430`, `Z80` (and GameBoy variants), and `CY16`.

---

## 1. MCS51 Backend (`Metasm::MCS51`)

The MCS51 backend models the Intel 8051 8-bit microcontroller architecture. It defines register mappings (`A`, `B`, `R0`-`R7`), memory indirect references, and decoding logic.

### Core Classes and Memory Model
The `Metasm::MCS51` class initializes a big-endian 8-bit architecture profile [metasm/cpu/mcs51/main.rb:75-79](). Register representations are mapped through `Metasm::MCS51::Reg`, which translates integer identifiers to symbolic register names (`A`, `B`, `R0`-`R7`) [metasm/cpu/mcs51/main.rb:12-43](). Memory accesses are handled via `Metasm::MCS51::Memref`, which converts direct or indirect references into `Indirection` objects during symbolic backtracing [metasm/cpu/mcs51/main.rb:59-73]().

```mermaid
graph TD
    A["MCS51 Main CPU class<br/>metasm/cpu/mcs51/main.rb:10"] --> B["Reg Class<br/>metasm/cpu/mcs51/main.rb:12"]
    A --> C["Memref Class<br/>metasm/cpu/mcs51/main.rb:59"]
    A --> D["Immediate Class<br/>metasm/cpu/mcs51/main.rb:45"]
    B -->|"Symbolic Mapping"| E["Expression Engine"]
    C -->|"Indirection"| E
```
*Sources: [metasm/cpu/mcs51/main.rb:10-85]()*

### Instruction Decoding & Opcodes
Instruction definitions are instantiated using `addop` inside `init_mcs51` [metasm/cpu/mcs51/opcodes.rb:11-118](). The decoding engine (`Metasm::MCS51#decode_findopcode`) builds a lookaside table (`@bin_lookaside`) mapping byte values to matching opcode lists based on instruction masks (`bin_mask`) [metasm/cpu/mcs51/decode.rb:21-44](). Operands such as `rel8`, `d8`, `m8`, and `rd` are parsed and converted into immediate or memory reference structures [metasm/cpu/mcs51/decode.rb:58-83]().

```mermaid
graph TD
    F["edata Stream<br/>metasm/cpu/mcs51/decode.rb:34"] --> G["decode_findopcode<br/>metasm/cpu/mcs51/decode.rb:36"]
    G -->|"Lookaside Lookup"| H["bin_lookaside Array<br/>metasm/cpu/mcs51/decode.rb:41"]
    H --> I["decode_instr_op<br/>metasm/cpu/mcs51/decode.rb:46"]
    I -->|"Parse Arguments"| J["Instruction Arguments<br/>metasm/cpu/mcs51/decode.rb:58"]
```
*Sources: [metasm/cpu/mcs51/decode.rb:13-88](), [metasm/cpu/mcs51/opcodes.rb:11-118]()*

### Test Coverage
The test suite for `MCS51` instantiates a shellcode disassembler stream containing sample byte sequences (including `inc`, `nop`, `dec`, and arithmetic operations) to verify that block decoding yields the expected instruction counts [tests/mcs51.rb:10-27]().
*Sources: [tests/mcs51.rb:10-27]*

---

## 2. MSP430 Backend (`Metasm::MSP430`)

The `MSP430` backend supports Texas Instruments' 16-bit ultra-low-power RISC architecture. It handles complex addressing modes (`as`, `ad`), register files, and macro-expanded instruction handlers.

### Opcode Macros and Field Shifts
Opcodes are defined using macro helpers (`addop_macro1`, `addop_macro2`, `addop_macro3`) which compute bit shifts and bit masks across register fields (`:rs`, `:rd`, `:as`, `:ad`) [metasm/cpu/msp430/opcodes.rb:10-100](). Addressing modes govern whether registers, indexed memory, symbolic memory, or absolute constants are generated [metasm/cpu/msp430/decode.rb:51-100]().

```mermaid
graph TD
    K["MSP430 Opcodes Definition<br/>metasm/cpu/msp430/opcodes.rb:22"] --> L["addop_macro1 / addop_macro3<br/>metasm/cpu/msp430/opcodes.rb:79"]
    L --> M["Opcode Object Creation<br/>metasm/cpu/msp430/opcodes.rb:10"]
    M --> N["decode_instr_op<br/>metasm/cpu/msp430/decode.rb:41"]
    N -->|"Evaluate Addressing Mode"| O["Addressing Mode Switch<br/>metasm/cpu/msp430/decode.rb:65"]
```
*Sources: [metasm/cpu/msp430/main.rb:1](), [metasm/cpu/msp430/decode.rb:11-115](), [metasm/cpu/msp430/opcodes.rb:10-100]()*

### Backtrace and Control Flow Interpretation
The backend implements `init_backtrace_binding` to register symbolic rules for arithmetic, stack operations (`push`, `pop`, `call`, `ret`), and conditional jumps (`^j`) [metasm/cpu/msp430/decode.rb:127-152](). Cross-reference extraction (`get_xrefs_x`) identifies branch targets and stack returns [metasm/cpu/msp430/decode.rb:177-195]().
*Sources: [metasm/cpu/msp430/decode.rb:127-195]()*

---

## 3. Z80 & GameBoy Architecture (`Metasm::Z80`)

The `Z80` backend models the Zilog Z80 8-bit CPU architecture, sharing common execution foundations with GameBoy CPU variants (`init_gb`) [metasm/cpu/z80/opcodes.rb:186-190]().

### Prefix Handling and Decoding
Instruction decoding requires parsing multibyte sequences and handling instruction prefixes (`0xDD`, `0xFD`, `0xCB`) [metasm/cpu/z80/decode.rb:37-84](). `decode_prefix` modifies instruction prefixes, and lookaside structures evaluate bitmasks across multiple bytes in the stream [metasm/cpu/z80/decode.rb:37-58]().

```mermaid
graph TD
    P["Z80 Byte Stream<br/>metasm/cpu/z80/decode.rb:48"] --> Q["decode_findopcode<br/>metasm/cpu/z80/decode.rb:48"]
    Q -->|"Check Prefix"| R["decode_prefix<br/>metasm/cpu/z80/decode.rb:37"]
    R --> S["Match Opcode / Mask<br/>metasm/cpu/z80/decode.rb:53"]
    S --> T["decode_instr_op<br/>metasm/cpu/z80/decode.rb:87"]
```
*Sources: [metasm/cpu/z80/decode.rb:12-84](), [metasm/cpu/z80/opcodes.rb:11-184]()*

### Backtrace Bindings
Symbolic evaluation tracks register assignments for accumulator loads (`ld`, `ldi`, `ldd`), stack manipulation, and bit-level mutations (`and`, `or`, `xor`) [metasm/cpu/z80/decode.rb:154-201]().
*Sources: [metasm/cpu/z80/decode.rb:154-201]()*

---

## 4. CY16 Architecture (`Metasm::CY16`)

The `CY16` backend provides a 16-bit CPU architecture implementation with flexible register and memory indexing modes [metasm/cpu/cy16/main.rb:10-61]().

### Architecture Components
* **Registers & Memory:** `Metasm::CY16::Reg` maps general-purpose registers `r0` through `r14` and the stack pointer `sp` (`r15`) [metasm/cpu/cy16/main.rb:11-30](). `Metasm::CY16::Memref` models base/offset references with optional auto-increment flags [metasm/cpu/cy16/main.rb:32-48]().
* **Rendering:** `Metasm::CY16::Memref` includes `Renderable` to format assembly text with width specifiers (`byte ptr`, `word ptr`) and auto-increment operators (`++`) [metasm/cpu/cy16/render.rb:11-28]().
* **Decoding & Emulation:** The decoder extracts bitfields using architectural masks (`build_opcode_bin_mask`) and populates `backtrace_binding` rules for arithmetic operations, conditional branches, and function calls [metasm/cpu/cy16/decode.rb:12-169]().

```mermaid
graph TD
    U["CY16 Stream<br/>metasm/cpu/cy16/decode.rb:36"] --> V["decode_findopcode<br/>metasm/cpu/cy16/decode.rb:36"]
    V --> W["decode_instr_op<br/>metasm/cpu/cy16/decode.rb:70"]
    W --> X["decode_instr_op_r<br/>metasm/cpu/cy16/decode.rb:47"]
    X --> Y["Memref / Reg Object<br/>metasm/cpu/cy16/main.rb:11"]
```
*Sources: [metasm/cpu/cy16/decode.rb:12-108](), [metasm/cpu/cy16/main.rb:10-61](), [metasm/cpu/cy16/opcodes.rb:11-78](), [metasm/cpu/cy16/render.rb:11-30]()*

---

# Page: Executable File Formats

# Executable File Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metasm.rb](metasm.rb)
- [metasm/exe_format/autoexe.rb](metasm/exe_format/autoexe.rb)
- [metasm/exe_format/macho.rb](metasm/exe_format/macho.rb)
- [metasm/exe_format/main.rb](metasm/exe_format/main.rb)
- [metasm/exe_format/shellcode.rb](metasm/exe_format/shellcode.rb)

</details>



The `exe_format/` directory in Metasm provides a unified framework for parsing, decoding, modifying, assembling, and serializing a wide variety of binary executable formats, object files, libraries, and container types. At the heart of this subsystem is the `Metasm::ExeFormat` base class [metasm/exe_format/main.rb:15-23](), which establishes complete decode/encode symmetry. Whether dealing with a raw flat binary blob or a complex multi-architecture container, Metasm treats executable files through consistent abstractions that integrate directly with the CPU architectures, disassembler, and C compiler backends.

For details on specific container implementations and compilation flows, refer to the child pages:
- [PE / COFF / MZ](#4.1)
- [ELF](#4.2)
- [Other Formats](#4.3)
- [Building Executables](#4.4)

---

## ExeFormat Architecture and Dispatch

The `ExeFormat` base class defines standard class methods for loading binary data from files or memory buffers, running decoding passes, compiling embedded or standalone C source code, and exporting finalized byte streams. Concrete subclasses implement specific file format specifications using declarative binary parsing tools like `SerialStruct`.

To facilitate automatic analysis of uncharacterized files, `Metasm::AutoExe` inspects magic bytes and headers via signature registration to dynamically instantiate the correct `ExeFormat` subclass [metasm/exe_format/autoexe.rb:9-36](). Similarly, `LoadedAutoExe` handles memory-mapped process dumps [metasm/exe_format/autoexe.rb:78-84]().

### Diagram: ExeFormat Inheritance and AutoExe Dispatch

```mermaid
graph TD
    AutoExe["AutoExe"] -->|inspects_signature| ExeclassFromSig["AutoExe.execlass_from_signature"]
    ExeclassFromSig -->|"\x7fELF"| ELF["ELF"]
    ExeclassFromSig -->|"MZ + PE"| PE["PE"]
    ExeclassFromSig -->|"feedface/etc"| MachO["MachO"]
    ExeclassFromSig -->|"fallback"| Shellcode["Shellcode"]
    
    ExeFormat["ExeFormat"] <|-- PE
    ExeFormat <|-- ELF
    ExeFormat <|-- MachO
    ExeFormat <|-- Shellcode
    ExeFormat <|-- AutoExe
```
Sources: [metasm/exe_format/main.rb:15-23](), [metasm/exe_format/autoexe.rb:9-84]()

---

## Decode and Encode Symmetry

Metasm treats file formats as bidirectional pipelines. Decoding a binary populates structured ruby objects and internal segment buffers, while encoding translates modified structures and relocated data back into raw binary buffers.

```mermaid
graph LR
    RawFile["VirtualFile.read"] -->|ExeFormat.load| Load["ExeFormat#load"]
    Load -->|decode| InternalStructs["Structured Objects & Sections"]
    InternalStructs -->|Modifications / Assembly| MutableState["Modified AST & Relocations"]
    MutableState -->|encode| EncodedBuffer["EncodedData"]
    EncodedBuffer -->|encode_string| FinalBinary["Binary Stream"]
```
Sources: [metasm/exe_format/main.rb:15-88](), [metasm/exe_format/main.rb:193-206]()

---

## PE / COFF / MZ

The Portable Executable (PE), Common Object File Format (COFF), and MS-DOS (MZ) stub implementations handle Windows binaries and object files. This includes parsing COFF file/section headers, PE optional headers, data directories (imports, exports, resources, thread local storage), relocation tables, and COFF archives (`COFFArchive`). It also provides support for memory-mapped process dumps (`LoadedPE`) and structural hashing (`imphash`/`pehash`).

For comprehensive coverage, see [PE / COFF / MZ](#4.1).

Sources: [metasm.rb:43-44](), [metasm/exe_format/main.rb:22-23]()

---

## ELF

The Executable and Linkable Format subsystem manages ELF headers, program segments, section headers, symbol tables, Global Offset Tables (GOT), Procedure Linkage Tables (PLT), dynamic linking tags, DWARF debug information, and exception frames (`eh_frame`). It also supports fat ELF binaries (`FatELF`) and memory-mapped ELF images (`LoadedELF`), alongside a full encoding and relocation pipeline.

For comprehensive coverage, see [ELF](#4.2).

Sources: [metasm.rb:22-23](), [metasm.rb:44]()

---

## Other Formats

Beyond PE and ELF, Metasm supports a wide spectrum of legacy, embedded, and alternative executable file formats, script bytecodes, and archive containers. This includes Mach-O, a.out, bFLT, XCOFF, Nintendo DS (NDS), GameBoy ROMs, GameCube/Wii DOLs, SWF binaries, ZIP archives, Java class files, Dalvik executables (DEX/DEY), Python compiled bytecode (PYC), WebAssembly (`WasmFile`), and the `AutoExe` format dispatcher.

For comprehensive coverage, see [Other Formats](#4.3).

Sources: [metasm.rb:45-53](), [metasm/exe_format/autoexe.rb:9-64]()

---

## Building Executables

Metasm can generate complete, runnable binary executables directly from assembly source files or standalone C source code. This involves utilizing format-specific assemblers, compilation drivers (`compile_c`), and operating system export tables (such as `WindowsExports` and `GNUExports`) to automatically handle symbol importing and entrypoint generation during auto-import routines.

For comprehensive coverage, see [Building Executables](#4.4).

Sources: [metasm.rb:56-57](), [metasm/exe_format/main.rb:91-128]()

---

# Page: PE / COFF / MZ

# PE / COFF / MZ

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metasm/exe_format/coff.rb](metasm/exe_format/coff.rb)
- [metasm/exe_format/coff_decode.rb](metasm/exe_format/coff_decode.rb)
- [metasm/exe_format/coff_encode.rb](metasm/exe_format/coff_encode.rb)
- [metasm/exe_format/mz.rb](metasm/exe_format/mz.rb)
- [metasm/exe_format/pe.rb](metasm/exe_format/pe.rb)
- [samples/pe-hook.rb](samples/pe-hook.rb)
- [samples/pe-ia32-cpuid.rb](samples/pe-ia32-cpuid.rb)
- [samples/pe-mips.rb](samples/pe-mips.rb)
- [samples/pe-testrelocs.rb](samples/pe-testrelocs.rb)
- [samples/pe-testrsrc.rb](samples/pe-testrsrc.rb)
- [samples/pe_listexports.rb](samples/pe_listexports.rb)
- [samples/peldr.rb](samples/peldr.rb)
- [samples/testpe.rb](samples/testpe.rb)

</details>



## Purpose and Scope
This page details Metasm's implementation of Microsoft Windows executable formats, covering the 16-bit DOS stub (`MZ`), Common Object File Format (`COFF`), and Portable Executable (`PE`/`PE+`) headers. It explains how Metasm parses, structures, and encodes headers, data directories (imports, exports, resources, TLS), relocation tables, and supports memory loading via `PeLdr`.

---

## 1. MZ Header and DOS Stub
The `MZ` executable format is handled by `Metasm::MZ` (`[metasm/exe_format/mz.rb:12-164]()`). It defines a DOS 2.0-compatible header structure using `SerialStruct` (`[metasm/exe_format/mz.rb:14-43]`) and maintains an array of relocation items alongside a binary body (`[metasm/exe_format/mz.rb:57-61]()`).

When a `PE` file is loaded, a default or parsed `MZ` instance is embedded inside it (`[metasm/exe_format/pe.rb:12-21]()`). The `PE` class checks the `lfanew` pointer located at offset `0x3c` in the file to locate the signature and COFF headers (`[metasm/exe_format/pe.rb:26-46]()`).

```mermaid
graph TD
    subcode ["Code Entities"]
    PE_Class["Metasm::PE"]
    MZ_Class["Metasm::MZ"]
    MZ_Header["Metasm::MZ::Header"]
    
    PE_Class -->|"allocates & shares namespace"| MZ_Class
    MZ_Class -->|"contains"| MZ_Header
    MZ_Header -->|"serializes fields (cblp, cp, crlc, ip, cs)"| MZ_Class
```
*Figure 1: MZ and PE container relationships.*

Sources: `[metasm/exe_format/mz.rb:12-43]`, `[metasm/exe_format/pe.rb:12-46]()`

---

## 2. COFF and PE Optional Headers
The base class `Metasm::COFF` (`[metasm/exe_format/coff.rb:12-156]()`) implements object and executable container logic. `Metasm::PE` inherits from `COFF` (`[metasm/exe_format/pe.rb:12-121]()`) and adds the PE magic signature (`"PE\0\0"`), Rich header product ID parsing (`[metasm/exe_format/pe.rb:48-60]()`), and default DOS stub generation (`[metasm/exe_format/pe.rb:64-105]()`).

The headers are defined declaratively using `SerialStruct`:
- `Metasm::COFF::Header`: Stores machine type (`MACHINE`), section counts, timestamps, and characteristic bitflags (`CHARACTERISTIC_BITS`) (`[metasm/exe_format/coff.rb:130-137]()`).
- `Metasm::COFF::OptionalHeader`: Manages image base, section and file alignments, entrypoints, subsystem types, and pointers to data directories (`[metasm/exe_format/coff.rb:140-156]()`). It distinguishes between 32-bit (`PE`) and 64-bit (`PE+`) formats via the `signature` field (`[metasm/exe_format/coff_decode.rb:13-15]()`).

```mermaid
graph TD
    subcode ["Code Entities"]
    PE["Metasm::PE"] --> COFF["Metasm::COFF"]
    COFF --> Header["Metasm::COFF::Header"]
    COFF --> OptionalHeader["Metasm::COFF::OptionalHeader"]
    OptionalHeader --> SerialStruct["Metasm::SerialStruct"]
    
    Header -->|"parses machine, num_sect, characteristics"| COFF
    OptionalHeader -->|"parses image_base, entrypoint, numrva"| COFF
```
*Figure 2: COFF and PE header architecture.*

Sources: `[metasm/exe_format/coff.rb:12-156]`, `[metasm/exe_format/pe.rb:12-121]`, `[metasm/exe_format/coff_decode.rb:13-40]()`

---

## 3. Directories, Imports, Exports, and Resources
Data directories are defined by the `DIRECTORIES` constant array (`[metasm/exe_format/coff.rb:93-95]()`), which maps indexes to table types such as `export_table`, `import_table`, `resource_table`, and `tls_table`.

### Export Directories
`Metasm::COFF::ExportDirectory` handles symbol export generation (`[metasm/exe_format/coff_encode.rb:71-139]()`) and parsing (`[metasm/exe_format/coff_decode.rb:73-125]()`). It resolves ordinals, function RVAs, name pointer tables, and forwarder strings (e.g., `ntdll.RtlAllocateHeap`) (`[metasm/exe_format/coff_decode.rb:94-98]()`).

### Import Directories
`Metasm::COFF::ImportDirectory` manages DLL import resolution and the Import Address Table (IAT) (`[metasm/exe_format/coff_decode.rb:128-178]`, `[metasm/exe_format/coff_encode.rb:141-189]()`). It iterates over import descriptor entries, reading the Import Lookup Table (ILT) and IAT pointers, resolving hints, names, or ordinals (`[metasm/exe_format/coff_decode.rb:142-168]()`).

### Resource Directories
`Metasm::COFF::ResourceDirectory` parses hierarchical resource trees (`[metasm/exe_format/coff_decode.rb:180-250]()`). Entries can point to subdirectories (nodes) or data entries (leaves containing raw resource data blobs, code pages, and sizes) (`[metasm/exe_format/coff_decode.rb:219-243]()`).

```mermaid
graph TD
    subcode ["Code Entities"]
    COFF["Metasm::COFF"] --> ExportDir["Metasm::COFF::ExportDirectory"]
    COFF --> ImportDir["Metasm::COFF::ImportDirectory"]
    COFF --> ResourceDir["Metasm::COFF::ResourceDirectory"]
    
    ExportDir -->|"decodes EAT, ordinals, forwarders"| COFF
    ImportDir -->|"decodes ILT, IAT, hint-name tables"| COFF
    ResourceDir -->|"decodes multi-level resource tree"| COFF
```
*Section Sources: `[metasm/exe_format/coff_decode.rb:73-250]`, `[metasm/exe_format/coff_encode.rb:71-189]`*

---

## 4. Relocation Tables and Fixups
COFF and PE files use base relocation blocks to support ASLR (Address Space Layout Randomization) and image rebasing.
- `Metasm::COFF::RelocObj` decodes object file relocations and links them to symbol table entries (`[metasm/exe_format/coff_decode.rb:66-71]()`).
- PE base relocations are grouped into pages. Types such as `ABSOLUTE`, `HIGH`, `LOW`, `HIGHLOW`, and `DIR64` are mapped via `BASE_RELOCATION_TYPE` (`[metasm/exe_format/coff.rb:56-58]()`).

Sources: `[metasm/exe_format/coff.rb:56-58]`, `[metasm/exe_format/coff_decode.rb:66-71]()`

---

## 5. Memory Loading and Emulation (LoadedPE / PeLdr)
Metasm provides utilities for loading and executing PE files in alternative environments (such as emulation or cross-platform loaders) via `PeLdr` (`[samples/peldr.rb:12-198]()`).

| Operation | Implementation Details | Code Pointer |
| :--- | :--- | :--- |
| **Section Mapping** | Allocates virtual memory via `DynLdr.memory_alloc` and writes section payloads. | `[samples/peldr.rb:25-32]()` |
| **Relocation Fixing** | Applies delta offsets to `HIGHLOW` relocation entries in loaded sections. | `[samples/peldr.rb:34-45]()` |
| **IAT Hooking** | Replaces import addresses in the IAT with custom callback stubs. | `[samples/peldr.rb:51-61]()` |
| **EAT Hooking** | Redirects export table function RVAs to emulation callbacks. | `[samples/peldr.rb:63-71]()` |

Sources: `[samples/peldr.rb:12-198]`

---

# Page: ELF

# ELF

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metasm/exe_format/elf.rb](metasm/exe_format/elf.rb)
- [metasm/exe_format/elf_decode.rb](metasm/exe_format/elf_decode.rb)
- [metasm/exe_format/elf_encode.rb](metasm/exe_format/elf_encode.rb)
- [samples/elf_list_needed.rb](samples/elf_list_needed.rb)
- [samples/scan_pt_gnu_stack.rb](samples/scan_pt_gnu_stack.rb)

</details>



This section covers the Executable and Linkable Format (ELF) support in Metasm, including parsing, decoding, structuring (`ELF`, `LoadedELF`, `FatELF`), symbol tables, program/section headers, Dynamic linking (GOT/PLT, dynamic tags), DWARF debug/eh_frame integration, and the binary encoding pipeline.

---

## 1. Core ELF Structures and Classes

Metasm models the ELF file format through the `Metasm::ELF` class, which inherits from `ExeFormat` `[metasm/exe_format/elf.rb:10]`. It defines comprehensive constant mappings for classes, data encodings, machine architectures, and dynamic tags `[metasm/exe_format/elf.rb:11-113]`.

The primary nested structural classes include:
- `ELF::Header`: Represents the ELF file header containing magic numbers, class (32/64-bit), endianness, entry point, program header offset (`phoff`), and section header offset (`shoff`).
- `ELF::Section`: Represents entries in the ELF section header table (`shdr`), tracking section names, types, flags, memory addresses (`addr`), file offsets (`offset`), and sizes.
- `ELF::Segment`: Represents entries in the program header table (`phdr`), mapping file ranges to memory segments with specific permissions and virtual sizes (`memsz`).
- `ELF::Symbol`: Represents symbol table entries (`symtab` / `dynsym`), tracking symbol names, bindings, types, and section indices.

```mermaid
graph TD
    A["ELF"] --> B["ELF::Header"]
    A --> C["ELF::Section"]
    A --> D["ELF::Segment"]
    A --> E["ELF::Symbol"]
    B --> F["decode_header"]
    C --> G["decode_section_header"]
    D --> H["decode_program_header"]
    E --> I["Symbol#decode"]

    subsch "Code Entity Space"
    end
```
*Diagram 1: Core ELF classes and their decoding entry points.*

Sources: `metasm/exe_format/elf.rb:10-113`, `metasm/exe_format/elf_decode.rb:11-149`

---

## 2. Decoding Pipeline and Address Translation

The ELF decoding pipeline is initiated via `decode_header`, which reads the ELF identification block, establishes architecture parameters via decode hooks, and optionally parses program and section headers `[metasm/exe_format/elf_decode.rb:106-116]`.

### Address Mapping and Translation Functions
Metasm provides helper methods to convert between virtual memory addresses and file offsets within mapped segments:
- `addr_to_off(addr)`: Converts a virtual address to a raw file offset using loaded `LOAD` segments `[metasm/exe_format/elf_decode.rb:59-63]`.
- `addr_to_fileoff(addr)`: Handles relocated `LoadedELF` instances by adjusting for the module base load address `[metasm/exe_format/elf_decode.rb:65-71]`.
- `fileoff_to_addr(foff)`: Translates a file offset back to its mapped virtual address `[metasm/exe_format/elf_decode.rb:75-81]`.
- `label_addr(name)`: Resolves label references against segment exports or file offsets `[metasm/exe_format/elf_decode.rb:84-92]`.

```mermaid
sequenceDiagram
    participant U as User / Caller
    participant E as ELF
    participant S as Segment (LOAD)

    U->>E: decode_header(off, decode_phdr, decode_shdr)
    E->>E: Header#decode
    Note over E: Triggers decode_hook(:type) <br/>sets bitsize & endianness
    E->>E: decode_program_header()
    E->>E: decode_section_header()
    U->>E: addr_to_off(addr)
    E->>S: find { LOAD segment enclosing addr }
    S-->>E: segment match
    E-->>U: addr - s.vaddr + s.offset
```
*Diagram 2: ELF decoding sequence and address translation flow.*

Sources: `metasm/exe_format/elf_decode.rb:15-34`, `metasm/exe_format/elf_decode.rb:59-81`, `metasm/exe_format/elf_decode.rb:106-116`

---

## 3. Dynamic Linking, Symbols, and Hash Tables

ELF dynamic objects rely on dynamic tags (`DT_*`), symbol hash tables (`.hash`, `.gnu.hash`), Global Offset Tables (GOT), and Procedure Linkage Tables (PLT).

### Symbol Hash Validation
Metasm implements symbol table verification routines to ensure global symbols are correctly indexed in dynamic hash structures:
- `check_symbols_hash(off)`: Decodes traditional ELF hash buckets and chains, validating symbol accessibility `[metasm/exe_format/elf_decode.rb:153-180]`.
- `check_symbols_gnu_hash(off)`: Parses GNU-style hash tables utilizing bloom filters and sorted symbol indices `[metasm/exe_format/elf_decode.rb:183-192]`.

Dependent shared libraries (`NEEDED`) and interpreters (`INTERP`) are extracted during program header and dynamic tag iteration, as demonstrated in utility scripts like `samples/elf_list_needed.rb` `[samples/elf_list_needed.rb:26-36]`.

Sources: `metasm/exe_format/elf.rb:86-113`, `metasm/exe_format/elf_decode.rb:153-192`, `samples/elf_list_needed.rb:26-36`

---

## 4. Encoding Pipeline

The ELF encoding pipeline serializes `ELF`, `Header`, `Section`, `Segment`, and `Symbol` instances back into binary streams.

### Default Value Resolution
Before serialization, components populate default attributes:
- `ELF::Header#set_default_values`: Calculates header sizes, program/section header counts, default magic bytes, and entry offsets `[metasm/exe_format/elf_encode.rb:13-30]`.
- `ELF::Section#set_default_values`: Automatically builds `.shstrtab` string table entries via `make_name_p` and assigns alignment and segment flags `[metasm/exe_format/elf_encode.rb:34-66]`.
- `ELF::Segment#set_default_values`: Derives file sizes (`filesz`) and memory sizes (`memsz`) from associated `EncodedData` buffers `[metasm/exe_format/elf_encode.rb:69-80]`.

Sections are ordered and inserted according to memory protection flags (`ALLOC`, `WRITE`, `EXECINSTR`) via `encode_add_section` `[metasm/exe_format/elf_encode.rb:133-147]`. Hashing tables (`.hash`, `.gnu.hash`) are re-encoded and bound to dynamic tags during the final assembly pass `[metasm/exe_format/elf_encode.rb:149-201]`.

Sources: `metasm/exe_format/elf_encode.rb:13-80`, `metasm/exe_format/elf_encode.rb:133-201`

---

## 5. LoadedELF and FatELF

Beyond static file generation and analysis, Metasm supports memory-resident and multi-architecture container formats:
- **LoadedELF**: Handles ELF binaries mapped directly into process memory (e.g., via debugging or remote process inspection), adjusting pointers and resolving symbols against live base addresses (`module_address`) `[metasm/exe_format/elf_decode.rb:53-71]`.
- **FatELF**: Encapsulates multiple architecture-specific ELF binaries into a single fat container, allowing unified loading across heterogeneous CPU targets.

Sources: `metasm/exe_format/elf_decode.rb:53-71`

---

# Page: Other Formats

# Other Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metasm.rb](metasm.rb)
- [metasm/exe_format/a_out.rb](metasm/exe_format/a_out.rb)
- [metasm/exe_format/autoexe.rb](metasm/exe_format/autoexe.rb)
- [metasm/exe_format/bflt.rb](metasm/exe_format/bflt.rb)
- [metasm/exe_format/dol.rb](metasm/exe_format/dol.rb)
- [metasm/exe_format/gb.rb](metasm/exe_format/gb.rb)
- [metasm/exe_format/javaclass.rb](metasm/exe_format/javaclass.rb)
- [metasm/exe_format/macho.rb](metasm/exe_format/macho.rb)
- [metasm/exe_format/nds.rb](metasm/exe_format/nds.rb)
- [metasm/exe_format/serialstruct.rb](metasm/exe_format/serialstruct.rb)
- [metasm/exe_format/swf.rb](metasm/exe_format/swf.rb)
- [metasm/exe_format/xcoff.rb](metasm/exe_format/xcoff.rb)
- [metasm/exe_format/zip.rb](metasm/exe_format/zip.rb)
- [samples/a.out.rb](samples/a.out.rb)

</details>



## Purpose and Scope

This section covers the specialized, legacy, embedded, and container executable file formats supported by Metasm outside of the primary PE/COFF and ELF families. These formats are implemented under `metasm/exe_format/` and inherit from the `ExeFormat` base class, leveraging the declarative `SerialStruct` binary structure DSL for serialization, decoding, and encoding [metasm/exe_format/serialstruct.rb:7-12]. The supported formats include Mach-O, a.out, bFLT, XCOFF, Nintendo DS (NDS), GameBoy ROM, DOL (GameCube), SWF (Flash), ZIP/APK/JAR, Java Class, DEX, PYC, and WebAssembly (`WasmFile`), along with the `AutoExe` signature-based dispatcher.

---

## The AutoExe Dispatcher

The `AutoExe` class provides automatic file format detection by inspecting raw file magic bytes and headers [metasm/exe_format/autoexe.rb:11-36]. When a binary blob is passed to `AutoExe.load`, `execlass_from_signature` evaluates registered string signatures and procs against the raw byte string to determine the concrete format subclass (such as `PE`, `ELF`, `MachO`, `DEX`, `ZIP`, or `WasmFile`) [metasm/exe_format/autoexe.rb:15-36]. Similarly, `LoadedAutoExe` dispatches memory-mapped dumps to `LoadedPE` or `LoadedELF` [metasm/exe_format/autoexe.rb:78-84].

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ELFFile[""ELF Binary""]
        PEFile[""PE Executable""]
        MachOFile[""Mach-O Binary""]
        ZipArchive[""ZIP / APK Container""]
        WasmModule[""Wasm Module""]
    end

    subgraph "CodeEntitySpace"
        AutoExeClass[""Metasm::AutoExe.load(str)""]
        SigMethod[""Metasm::AutoExe.execlass_from_signature(raw)""]
        ElfSub[""Metasm::ELF""]
        PeSub[""Metasm::PE""]
        MachOSub[""Metasm::MachO""]
        ZipSub[""Metasm::ZIP""]
        WasmSub[""Metasm::WasmFile""]
    end

    ELFFile --> AutoExeClass
    PEFile --> AutoExeClass
    MachOFile --> AutoExeClass
    ZipArchive --> AutoExeClass
    WasmModule --> AutoExeClass

    AutoExeClass --> SigMethod
    SigMethod -->|"\\x7fELF"| ElfSub
    SigMethod -->|"MZ + PE\\0\\0"| PeSub
    SigMethod -->|"feedface / cafebabe"| MachOSub
    SigMethod -->|"50 4b 03 04"| ZipSub
    SigMethod -->|"\\0asm"| WasmSub
```
*Figure 1: Dispatcher Mapping from Raw Binary Signatures to `ExeFormat` Subclasses.*

Sources: `[metasm/exe_format/autoexe.rb:11-84]()`

---

## Unix and System Executable Formats

Metasm implements several historical and alternative Unix/POSIX executable and object file formats:

### Mach-O (`MachO`)
The `MachO` class parses Apple Mach-O binaries for both 32-bit and 64-bit architectures [metasm/exe_format/macho.rb:12-12]. It inspects magic signatures (`0xfeedface`, `0xcefaedfe`, `0xfeedfacf`, `0xcffaedfe`) in `Header` to configure target endianness and address size [metasm/exe_format/macho.rb:13-16, 151-161]. It decodes load commands (`SEGMENT`, `SYMTAB`, `UNIXTHREAD`, etc.), CPU subtypes, section types, and relocation tables [metasm/exe_format/macho.rb:93-145].

### a.out (`AOut`)
The `AOut` format parser handles traditional Unix a.out executables and object files (such as `QMAGIC` and `ZMAGIC`) [metasm/exe_format/a_out.rb:11-14]. The `Header` uses a bitfield definition to extract magic numbers, machine types, and flags [metasm/exe_format/a_out.rb:31-37]. It manages text and data sections, symbols, and relocation records [metasm/exe_format/a_out.rb:29-30].

### XCOFF (`XCoff`)
The `XCoff` class implements the Extended Common Object File Format used on AIX and RS/6000 systems [metasm/exe_format/xcoff.rb:11-11]. It supports 32-bit and 64-bit variants by inspecting file signatures (`\1\xdf`, `\xdf\1`, `\1\xef`, `\xef\1`) in `Header` to configure integer sizes and endianness [metasm/exe_format/xcoff.rb:24-35], along with `OptHeader` and section descriptors [metasm/exe_format/xcoff.rb:59-93].

### bFLT (`Bflt`)
The `Bflt` class parses uClinux flat binaries (`bFLT`) [metasm/exe_format/bflt.rb:11-13]. It decodes the header, validates the `bFLT` magic, handles potential endianness mismatches, maps text and data segments starting at offset `0x40`, and interprets relocation pointer arrays [metasm/exe_format/bflt.rb:19-124].

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        FormatSubclass[""ExeFormat Subclass (MachO / AOut / XCoff / Bflt)""]
        HeaderStruct[""SerialStruct Header Definition""]
        DecodeHook[""decode_hook / Endianness Detection""]
        SectionParsing[""Segment and Relocation Parsing""]
    end

    FormatSubclass --> HeaderStruct
    HeaderStruct --> DecodeHook
    DecodeHook --> SectionParsing
```
*Figure 2: Unix Formats Serialization and Header Decoding Pipeline.*

Sources: `[metasm/exe_format/macho.rb:12-181]()`, `[metasm/exe_format/a_out.rb:11-56]()`, `[metasm/exe_format/xcoff.rb:11-93]`, `[metasm/exe_format/bflt.rb:13-56]()`

---

## Handheld and Console Formats

### Nintendo DS (`NDS`)
The `NDS` format parser processes Nintendo DS ROM images [metasm/exe_format/nds.rb:13-14]. The `Header` `SerialStruct` extracts ARM9 and ARM7 memory offsets, entry points, RAM load addresses, and file allocation table (`FAT`) parameters [metasm/exe_format/nds.rb:15-36]. The `Icon` structure decodes multilingual game titles and 32x32 bitmap tiles [metasm/exe_format/nds.rb:38-64]. `NDS#decode_fat` parses the embedded hierarchical file system tree [metasm/exe_format/nds.rb:105-160].

### GameBoy ROM (`GameBoyRom`)
The `GameBoyRom` class handles GameBoy and GameBoy Color cartridge ROMs [metasm/exe_format/gb.rb:13-14]. It parses the cartridge header starting at offset `0x104` (`Header`) [metasm/exe_format/gb.rb:15-29, 43-46], establishes an `entrypoint` export at `0x100`, and configures the disassembly target architecture to use the Z80 backend via `Z80.new('gb')` [metasm/exe_format/gb.rb:50-54].

Sources: `[metasm/exe_format/nds.rb:14-174]()`, `[metasm/exe_format/gb.rb:14-64]()`

---

## Archives, Bytecode, and Container Formats

### ZIP, APK, and JAR (`ZIP`)
The `ZIP` class provides lightweight parsing of ZIP archives, APKs, and JARs, supporting uncompressed or DEFLATE-compressed single-file entries [metasm/exe_format/zip.rb:14-22]. It decodes `LocalHeader`, `CentralHeader`, and `EndCentralDirectory` structures using `SerialStruct` [metasm/exe_format/zip.rb:42-208]. `CentralHeader#file_data` extracts and inflates compressed payloads using `Zlib::Inflate` [metasm/exe_format/zip.rb:128-144].

### SWF (`SWF`)
The `SWF` class parses Adobe Flash Shockwave Flash files [metasm/exe_format/swf.rb:15-15]. It supports uncompressed (`FWS`) and zlib-compressed (`CWS`) headers [metasm/exe_format/swf.rb:181-193], rectangle bounds (`Rectangle`) [metasm/exe_format/swf.rb:44-108], and sequential action script / asset tags (`Chunk`) [metasm/exe_format/swf.rb:134-155].

### Java Class (`JavaClass`)
The `JavaClass` parser handles compiled Java `.class` files [metasm/exe_format/javaclass.rb:12-12]. It parses the `Header` magic (`\xCA\xFE\xBA\xBE`), constant pool entries (`ConstantPool`, `ConstantPoolInfo`) with handling for 8-byte `Long` and `Double` phantom cells, access flags, interfaces, fields, methods, and attributes [metasm/exe_format/javaclass.rb:12-315].

Sources: `[metasm/exe_format/zip.rb:22-241]()`, `[metasm/exe_format/swf.rb:15-203]()`, `[metasm/exe_format/javaclass.rb:12-319]()`

---

# Page: Building Executables

# Building Executables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metasm/os/gnu_exports.rb](metasm/os/gnu_exports.rb)
- [metasm/os/windows_exports.rb](metasm/os/windows_exports.rb)
- [samples/elf_listexports.rb](samples/elf_listexports.rb)
- [samples/elfencode.rb](samples/elfencode.rb)
- [samples/exeencode.rb](samples/exeencode.rb)
- [samples/machoencode.rb](samples/machoencode.rb)
- [samples/peencode.rb](samples/peencode.rb)
- [samples/shellcode-dynlink.rb](samples/shellcode-dynlink.rb)
- [samples/shellcode64-dynlink.rb](samples/shellcode64-dynlink.rb)

</details>



The executable generation subsystem of Metasm transforms assembly or C source files into fully formed binary containers (such as PE, ELF, Mach-O) or raw position-independent shellcode. This subsystem bridges high-level source parsing, CPU-specific instruction encoding, and container layout serialization. 

---

## 1. The ExeEncode Orchestrator

The foundational workflow for compiling binaries from the command line or via integration scripts is centralized in `samples/exeencode.rb` [samples/exeencode.rb:8-14](). This script establishes a generalized command-line option parser that configures the target executable format class (`:execlass`), CPU architecture (`:cpu`), source type (`:srctype`), and output packaging.

```
+-----------------------------------+
| Natural Language: Command Line Args|
+-----------------------------------+
                  |
                  v
+-----------------------------------+
| OptionParser [samples/exeencode.rb:27]()|
+-----------------------------------+
                  |
        +---------+---------+
        |                   |
        v                   v
+-------------------+ +-------------------+
| C Source Parsing  | | ASM Source Parsing|
|   compile_c()     | |    assemble()     |
[samples/exeencode.rb:71]() [samples/exeencode.rb:73]()
        +---------+---------+
                  |
                  v
+-----------------------------------+
| Container Class (Metasm::PE, etc) |
+-----------------------------------+
                  |
        +---------+---------+
        |                   |
        v                   v
+-------------------+ +-------------------+
| String Output     | | File Serialization|
| encode_string()   | |  encode_file()    |
[samples/exeencode.rb:77]() [samples/exeencode.rb:107]()
+-------------------+ +-------------------+
```
*Figure 1: Data flow and execution path of the `exeencode.rb` compilation pipeline.*

Sources: `samples/exeencode.rb:8-110`

---

## 2. Platform Encoding Samples

Specific executable format wrappers instantiate `exeencode.rb` with pre-configured defaults for different operating systems and file formats:

* **PE / COFF Encoding (`samples/peencode.rb`)**: Configures `:execlass` to `Metasm::PE` and defaults source type data to C [samples/peencode.rb:9-9](), enabling inline compilation of `__stdcall` functions such as `MessageBox` and `ExitProcess` [samples/peencode.rb:13-18]().
* **ELF Encoding (`samples/elfencode.rb`)**: Sets `:execlass` to `Metasm::ELF` and `:exetype` to `:lib` [samples/elfencode.rb:9-9](), parsing architecture-specific blocks (`__i386__` or `__amd64__`) and section headers like `.pt_gnu_stack` [samples/elfencode.rb:13-36]().
* **Mach-O Encoding (`samples/machoencode.rb`)**: Establishes `:execlass` to `Metasm::MachO` [samples/machoencode.rb:9-9](), structuring assembly routines that execute system calls via `int 80h` [samples/machoencode.rb:25-25]().

Sources: `samples/peencode.rb:1-20`, `samples/elfencode.rb:1-41`, `samples/machoencode.rb:1-32`

---

## 3. OS Export Tables and Auto-Import

When compiling position-independent shellcode or resolving external symbols dynamically, Metasm leverages pre-scanned OS export tables. These tables map exported symbol names to their respective DLL or shared library names.

* **Windows Exports (`metasm/os/windows_exports.rb`)**: Defines `Metasm::WindowsExports::EXPORT`, mapping symbols from libraries like `ADVAPI32` [metasm/os/windows_exports.rb:8-14]() to support PE auto-imports and dynamic runtime symbol resolution [samples/shellcode-dynlink.rb:112-116]().
* **GNU/Linux Exports (`metasm/os/gnu_exports.rb`)**: Defines `Metasm::GNUExports::EXPORT` for ELF shared libraries (e.g., `libc.so.6`) [metasm/os/gnu_exports.rb:8-14]() to facilitate automatic symbol identification.
* **Export Generator (`samples/elf_listexports.rb`)**: Scans ELF files to extract global and weak function symbols, formatting them for consumption by ELF autoimport routines [samples/elf_listexports.rb:7-33]().

```
+------------------------------------+
| Natural Language: Symbol & Library |
+------------------------------------+
                   |
                   v
+------------------------------------+
| Metasm::WindowsExports::EXPORT     |
| [metasm/os/windows_exports.rb:11]  |
+------------------------------------+
                   |
                   v
+------------------------------------+
| Extracted Relocations              |
| sc.encoded.reloc_externals         |
| [samples/shellcode-dynlink.rb:28]  |
+------------------------------------+
                   |
                   v
+------------------------------------+
| Dynamic Resolution Stub Generation |
| hash_name() / resolve_proc         |
| [samples/shellcode-dynlink.rb:52]  |
+------------------------------------+
```
*Figure 2: Resolution pipeline bridging external symbol references to dynamic OS export tables.*

Sources: `metasm/os/windows_exports.rb:1-62`, `metasm/os/gnu_exports.rb:1-60`, `samples/elf_listexports.rb:1-33`, `samples/shellcode-dynlink.rb:27-128`

---

## 4. Shellcode Dynamic Linking

For payloads that cannot rely on static import address tables (IAT), Metasm provides dynamic linking shellcode generators for both 32-bit (`samples/shellcode-dynlink.rb`) and 64-bit (`samples/shellcode64-dynlink.rb`) environments.

These scripts inspect the compiled binary's external relocations via `sc.encoded.reloc_externals` [samples/shellcode-dynlink.rb:27-28](), generate hash-based symbol resolution stubs using Process Environment Block (PEB) traversal [samples/shellcode-dynlink.rb:32-50](), and inject assembly stubs that resolve function pointers at runtime before jumping to the target function [samples/shellcode-dynlink.rb:118-128]().

Sources: `samples/shellcode-dynlink.rb:6-135`, `samples/shellcode64-dynlink.rb:7-150`

---

# Page: Disassembly Engine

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

# Page: Disassembler Core and Data Model

# Disassembler Core and Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metasm/disassemble.rb](metasm/disassemble.rb)
- [metasm/disassemble_api.rb](metasm/disassemble_api.rb)
- [samples/dasm-plugins/deobfuscate.rb](samples/dasm-plugins/deobfuscate.rb)
- [samples/dasm-plugins/gui_hide_nops.rb](samples/dasm-plugins/gui_hide_nops.rb)
- [samples/dasm-plugins/selfmodify.rb](samples/dasm-plugins/selfmodify.rb)
- [tests/dasm.rb](tests/dasm.rb)

</details>



## Purpose and Scope

The Disassembler Core forms the structural backbone of Metasm's binary analysis engine (`metasm/disassemble.rb` and `metasm/disassemble_api.rb`). It transforms raw binary streams and executable containers into structured graph representations consisting of decoded instructions, basic blocks, cross-references, and function boundaries. This page details the primary data structures (`DecodedInstruction`, `InstructionBlock`, `DecodedFunction`, `Xref`, and `BacktraceTrace`) and contrasts the execution mechanics of recursive traversal (`disassemble`) versus linear/fast block building (`disassemble_fast`).

Sources: `metasm/disassemble.rb:1-197` [metasm/disassemble.rb:1-197](), `metasm/disassemble_api.rb:1-235` [metasm/disassemble_api.rb:1-235]()

---

## Data Model Entities

The Metasm disassembler relies on a rich, object-oriented data model where every disassembled artifact is encapsulated by specialized classes.

### DecodedInstruction

A `DecodedInstruction` wraps an individual machine instruction along with its memory address, binary length, decoding metadata, and execution artifacts.

*   `@address`: Memory address of the instruction's first byte [metasm/disassemble.rb:17-18]().
*   `@instruction`: The core `Instruction` object representing the mnemonic and operands [metasm/disassemble.rb:20]().
*   `@opcode`: The matched opcode structure from the CPU backend definition [metasm/disassemble.rb:20]().
*   `@bin_length`: Instruction length in bytes [metasm/disassemble.rb:21-22]().
*   `@block`: A pointer back to the containing `InstructionBlock` [metasm/disassemble.rb:13-14]().
*   `@backtrace_binding`: Cached register/memory bindings used by the backtracker [metasm/disassemble.rb:25-26]().

Sources: `metasm/disassemble.rb:12-88` [metasm/disassemble.rb:12-88]()

### InstructionBlock

An `InstructionBlock` represents a basic block: a contiguous list of `DecodedInstruction` instances executed in sequence without branching, except potentially at the final instruction.

*   `@address`: The entry address of the first instruction in the block [metasm/disassemble.rb:150-151]().
*   `@list`: An array holding the sequential `DecodedInstruction` objects [metasm/disassemble.rb:154-155]().
*   `@from_normal`, `@to_normal`: Control flow edges for normal jumps/falls [metasm/disassemble.rb:156-162]().
*   `@from_subfuncret`, `@to_subfuncret`: Control flow edges tracking subfunction calls and their return sites [metasm/disassemble.rb:163-166]().
*   `@from_indirect`, `@to_indirect`: Edges representing callbacks, structured exception handling (SEH), or jump tables [metasm/disassemble.rb:167-169]().
*   `@backtracked_for`: An array of `BacktraceTrace` items tracking deferred dataflow analysis needs [metasm/disassemble.rb:170-173]().

Sources: `metasm/disassemble.rb:149-197` [metasm/disassemble.rb:149-197]()

### DecodedFunction

Functions group one or more `InstructionBlock` structures under a common entry point and routine boundary, managed through the disassembler's function collection tables.

### Xref and BacktraceTrace

Cross-references (`Xref`) and backtrace records (`BacktraceTrace`) track memory accesses and symbolic value propagation across instructions.

*   `Xref`: Records read (`:r`), write (`:w`), or execute (`:x`) relationships, noting the instruction `@origin` address and access `@len` [metasm/disassemble.rb:128-145]().
*   `BacktraceTrace`: Captures symbolic expressions evaluated at block entry points during backtracking (`backtrace_walk`), including `@origin`, target `@expr`, access `@type`, and `@maxdepth` [metasm/disassemble.rb:91-125]().

Sources: `metasm/disassemble.rb:91-145` [metasm/disassemble.rb:91-145]()

```mermaid
graph TD
    subgraph "Code Entity Space"
      DI["DecodedInstruction"] -->|belongs to| IB["InstructionBlock"]
      IB -->|contains| DI
      IB -->|has outgoing edges| TN["to_normal / to_subfuncret"]
      IB -->|has incoming edges| FN["from_normal / from_subfuncret"]
      IB -->|triggers| BT["BacktraceTrace"]
      DI -->|generates| XR["Xref"]
      DF["DecodedFunction"] -->|groups| IB
    end
```
Sources: `metasm/disassemble.rb:12-145` [metasm/disassemble.rb:12-145]()

---

## Disassembler Navigation and API Helpers

The `Disassembler` and `InstructionBlock` classes expose convenience methods for querying instructions, blocks, comments, and control flow paths [metasm/disassemble_api.rb:9-235]().

| Method | Target Class | Description |
| :--- | :--- | :--- |
| `di_at(addr)` | `Disassembler` | Returns the `DecodedInstruction` starting exactly at `addr` [metasm/disassemble_api.rb:153-156]() |
| `block_at(addr)` | `Disassembler` | Returns the `InstructionBlock` starting at `addr` [metasm/disassemble_api.rb:158-162]() |
| `function_at(addr)` | `Disassembler` | Returns the `DecodedFunction` at `addr` [metasm/disassemble_api.rb:164-168]() |
| `di_including(addr)` | `Disassembler` | Returns the `DecodedInstruction` covering byte `addr` (handling overlaps) [metasm/disassemble_api.rb:170-178]() |
| `block_head?` | `DecodedInstruction` | Checks if the instruction is the first node of its block [metasm/disassemble_api.rb:127-131]() |
| `add_from(addr, type)` | `InstructionBlock` | Registers incoming control flow of `:normal`, `:subfuncret`, or `:indirect` [metasm/disassemble_api.rb:11-25]() |

Sources: `metasm/disassemble_api.rb:9-235` [metasm/disassemble_api.rb:9-235]()

---

## Disassembly Loops: `disassemble` vs `disassemble_fast`

Metasm implements distinct strategies for exploring executable code, balancing thoroughness against speed.

### `disassemble_fast`
The fast disassembly routine performs a linear sweep or basic block propagation pass without deep symbolic execution, backtracing, or complex indirection resolution. It quickly populates basic blocks from known entry points (often used in tests like `tests/dasm.rb:13-18` [tests/dasm.rb:13-18]()).

### `disassemble` (Recursive Traversal & Dataflow Analysis)
The full `disassemble` loop integrates control flow graph (CFG) construction with backtracing. When encountering indirect jumps, switch tables, or complex memory operands, it invokes backward dataflow analysis (`backtrace`) to resolve target addresses dynamically, discover new code paths, and split or merge `InstructionBlock` objects accordingly.

```mermaid
graph TD
    subgraph "Disassembly Execution Flow"
      Start["Start Address / Entrypoint"] --> CheckMode{{"Disassembly Mode"}}
      CheckMode -->|disassemble_fast| Fast["Linear Basic Block Sweep"]
      CheckMode -->|disassemble| Full["Recursive CFG Traversal"]
      
      Full --> Decode["Decode Instruction"]
      Decode --> AddBlock["Build InstructionBlock"]
      AddBlock --> CheckIndirect{{"Indirect Branch / Pointer?"}}
      
      CheckIndirect -->|Yes| Backtrace["Backtrace Expression & Resolve Target"]
      Backtrace --> Queue["Queue New Address"]
      CheckIndirect -->|No| StandardFlow["Follow Normal Flow / Calls"]
      StandardFlow --> Queue
      
      Queue --> More{{"More Addresses Todo?"}}
      More -->|Yes| Decode
      More -->|No| Finished["Disassembly Complete"]
    end
```
Sources: `tests/dasm.rb:13-18` [tests/dasm.rb:13-18](), `metasm/disassemble.rb:1-197` [metasm/disassemble.rb:1-197]()

---

# Page: Backtracking and Dataflow Analysis

# Backtracking and Dataflow Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metasm/disassemble.rb](metasm/disassemble.rb)
- [metasm/disassemble_api.rb](metasm/disassemble_api.rb)
- [samples/asmsyntax.rb](samples/asmsyntax.rb)
- [samples/dasm-backtrack.rb](samples/dasm-backtrack.rb)
- [samples/dasm-plugins/deobfuscate.rb](samples/dasm-plugins/deobfuscate.rb)
- [samples/dasm-plugins/gui_hide_nops.rb](samples/dasm-plugins/gui_hide_nops.rb)
- [samples/dasm-plugins/selfmodify.rb](samples/dasm-plugins/selfmodify.rb)

</details>



## Purpose and Scope

This page documents section 5.2 of the Metasm wiki, covering the disassembler's dataflow analysis and backtracking engine. Metasm's disassembler (`Metasm::Disassembler`) is not merely a linear instruction decoder; it features a symbolic backtracker that evaluates register values, stack offsets, memory indirections, cross-references (`Xref`), and handles self-modifying code (`SMC`) patterns. We will inspect `metasm/disassemble.rb` and related plugin architectures to explain how symbolic expressions are propagated backwards across basic blocks, how indirect jumps and function pointers are resolved, and how control flow graphs are constructed.

---

## 1. Backtracking Engine and Core Classes

The backtracking engine relies on backward symbolic evaluation starting from an instruction or an instruction block (`InstructionBlock`). It traces register and memory expressions through predecessors using binding tables (`backtrace_binding`) and tracks constraints using `BacktraceTrace` objects.

### Key Data Structures

- `Metasm::BacktraceTrace` [metasm/disassemble.rb:91-125](): Tracks expressions to be backtracked near the boundaries of instruction blocks (`backtracked_for`), storing origin, expression type (`:r`, `:w`, `:x`), length, and CPU context.
- `Metasm::Xref` [metasm/disassemble.rb:128-145](): Records read, write, or execute memory references (`type`, `len`, `origin`).
- `Metasm::InstructionBlock` [metasm/disassemble.rb:149-197](): Represents a contiguous sequence of instructions with control-flow edge annotations (`from_normal`, `to_normal`, `from_subfuncret`, `to_subfuncret`, `from_indirect`, `to_indirect`).

```
+-------------------------------------------------------------+
|                      Backtracking Engine                    |
+-------------------------------------------------------------+
                               |
       +-----------------------+-----------------------+
       v                                               v
+-----------------------------+         +-----------------------------+
|    Metasm::BacktraceTrace   |         |      Metasm::Xref           |
|-----------------------------|         |-----------------------------|
| + expr: Expression          |         | + type: Symbol (:r/:w/:x)   |
| + origin: Integer           |         | + len: Integer              |
| + type: Symbol              |         | + origin: Integer           |
+-----------------------------+         +-----------------------------+
       |                                               |
       +-----------------------+-----------------------+
                               v
               +-------------------------------+
               |    Metasm::InstructionBlock   |
               |-----------------------------|
               | + address: Integer          |
               | + list: [DecodedInstruction]|
               | + backtracked_for: [BTT]    |
               +-------------------------------+
```

Sources: `metasm/disassemble.rb:91-197`

---

## 2. Register Tracing and Indirection Resolution

Backtracking evaluates expressions backward through instruction boundaries by utilizing forward emulation bindings (`get_fwdemu_binding`) or register substitution. When an indirect call or jump (e.g., `call [ebx + 4]`) is encountered, the disassembler invokes the backtracker to resolve the memory pointer expression back to its concrete address or known symbols.

```
+------------------------+      Backtrace Walk      +------------------------+
|  Indirect Call/Jump    | -----------------------> | Register/Memory State  |
|  (e.g., call [eax+4])  |                          | (e.g., eax = base + 8) |
+------------------------+                          +------------------------+
                                                                |
                                                                v
                            +---------------------------------------------------+
                            |              Indirection Resolution               |
                            |  Reduce pointer expression -> concrete target VA  |
                            +---------------------------------------------------+
```

Sources: `metasm/disassemble.rb:208-210`, `samples/dasm-backtrack.rb:1-38`

---

## 3. Function Graphs and Control Flow Integration

Control flow edges between basic blocks are maintained via `add_from`, `add_to`, and specialized iterators (`each_from_samefunc`, `each_to_otherfunc`). The disassembler distinguishes between normal control flow (`:normal`), subfunction returns (`:subfuncret`), and indirect transfers (`:indirect`).

```
+-----------------------------------------------------------------+
|                  Disassembler Graph Topology                    |
+-----------------------------------------------------------------+

     +-----------------------+              +-----------------------+
     |   InstructionBlock    |              |   InstructionBlock    |
     |   @address = 0x401000 |              |   @address = 0x401020 |
     |-----------------------|              |-----------------------|
     | to_normal: [0x401020] | -----------> | from_normal: [0x401000|
     +-----------------------+              +-----------------------+
                 |
                 | (call sub_foo)
                 v
     +-----------------------+
     |   InstructionBlock    |
     |   @address = 0x401050 | (Returns via :subfuncret)
     +-----------------------+
```

Sources: `metasm/disassemble_api.rb:9-124`

---

## 4. Self-Modifying Code (SMC) Handling

Metasm implements self-modifying code analysis through plugins such as `samples/dasm-plugins/selfmodify.rb`. The SMC handler tracks memory writes (`:w` xrefs), detects loop structures enclosing the write operations, runs a copy-on-write virtual memory buffer (`SMC::CoWData`), emulates the loop mutations symbolically, creates a virtual decoded section for the resulting payload, and redirects code flow.

```
+-------------------------+
| Disassembler finds write|
| xref (:w) to code area  |
+-------------------------+
             |
             v
+-------------------------+
| SMC.find_loop           |
| Identify pre/loop/post  |
+-------------------------+
             |
             v
+-------------------------+
| SMC::CoWData emulation  |
| Simulate byte mutations |
+-------------------------+
             |
             v
+-------------------------+
| Add virtual section     |
| and redirect control    |
+-------------------------+
```

Sources: `samples/dasm-plugins/selfmodify.rb:12-185`

---

## 5. Code Entity Architecture Map

The following diagram bridges natural language concepts to concrete classes and methods within the Metasm codebase.

```
+-------------------------------------------------------------------+
|                  Code Entity Architecture Map                     |
+-------------------------------------------------------------------+

  Natural Concept             Metasm Code Entity / Module
  ---------------             ---------------------------
  
  [Disassembler Core] -------> Metasm::Disassembler (metasm/disassemble.rb)
                               Metasm::DecodedInstruction (metasm/disassemble.rb)
  
  [Basic Blocks] ------------> Metasm::InstructionBlock (metasm/disassemble.rb)
                               Metasm::InstructionBlock#add_from / add_to (metasm/disassemble_api.rb)
  
  [Backtracking] ------------> Metasm::BacktraceTrace (metasm/disassemble.rb)
                               Metasm::Xref (metasm/disassemble.rb)
  
  [SMC Analysis] ------------> SMC::CoWData (samples/dasm-plugins/selfmodify.rb)
                               SMC.emu / SMC.redirect (samples/dasm-plugins/selfmodify.rb)
```

Sources: `metasm/disassemble.rb:12-197`, `metasm/disassemble_api.rb:9-124`, `samples/dasm-plugins/selfmodify.rb:12-185`

---

# Page: Disassembler API and Persistence

# Disassembler API and Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metasm/disassemble.rb](metasm/disassemble.rb)
- [metasm/disassemble_api.rb](metasm/disassemble_api.rb)
- [metasm/gui.rb](metasm/gui.rb)
- [metasm/gui/qt.rb](metasm/gui/qt.rb)
- [samples/dasm-plugins/deobfuscate.rb](samples/dasm-plugins/deobfuscate.rb)
- [samples/dasm-plugins/gui_hide_nops.rb](samples/dasm-plugins/gui_hide_nops.rb)
- [samples/dasm-plugins/selfmodify.rb](samples/dasm-plugins/selfmodify.rb)
- [samples/disassemble-gui.rb](samples/disassemble-gui.rb)
- [samples/disassemble.rb](samples/disassemble.rb)
- [samples/emudbg.rb](samples/emudbg.rb)
- [samples/lindebug.rb](samples/lindebug.rb)

</details>



## Purpose and Scope

This section covers the user-facing and programmatic API extensions provided for Metasm's `Disassembler` engine. It details label and comment management, cross-reference navigation, integration of C headers and data types into the disassembly context, serialization mechanisms via `save_file` and session tracking, and how external scripts and samples (such as `samples/disassemble.rb`) automate and drive disassembly workflows.

Sources: `metasm/disassemble_api.rb:1-8`, `samples/disassemble.rb:1-42`

---

## 1. Label Management and Disassembler Queries

The core disassembler handles raw byte streams and control flow blocks, while `metasm/disassemble_api.rb` provides high-level convenience methods for querying instructions, blocks, functions, and manipulating labels, comments, and control flow edges (`from`/`to` relations).

Key helper methods on `Disassembler`, `InstructionBlock`, and `DecodedInstruction` include:
- `Disassembler#di_at(addr)`: Retrieves the `DecodedInstruction` starting at the specified address [metasm/disassemble_api.rb:153-156]().
- `Disassembler#block_at(addr)`: Returns the `InstructionBlock` containing the instruction at `addr` [metasm/disassemble_api.rb:158-162]().
- `Disassembler#function_at(addr)`: Returns the `DecodedFunction` starting at `addr` [metasm/disassemble_api.rb:164-168]().
- `Disassembler#di_including(addr)` / `block_including(addr)`: Locates instructions or blocks covering an arbitrary byte offset, handling overlapping instructions [metasm/disassemble_api.rb:170-185]().
- `InstructionBlock#add_from` / `add_to`: Manages normal, sub-function return (`subfuncret`), and indirect control flow edges [metasm/disassemble_api.rb:11-70]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["FindInstructionAtAddress"]
        B["QueryContainingBlock"]
        C["AddCommentOrLabel"]
    end
    subgraph "CodeEntitySpace"
        D["Disassembler.di_at"] --> E["DecodedInstruction"]
        F["Disassembler.block_at"] --> G["InstructionBlock"]
        H["Disassembler.add_comment"] --> I["@comment"]
    end
    A --> D
    B --> F
    C --> H

    style D stroke:#000,fill:#fff
    style F stroke:#000,fill:#fff
    style H stroke:#000,fill:#fff
    style E stroke:#000,fill:#fff
    style G stroke:#000,fill:#fff
    style I stroke:#000,fill:#fff
```
*Diagram 1: Bridging query concepts to core disassembler methods.*

Sources: `metasm/disassemble_api.rb:9-235`, `metasm/disassemble.rb:11-197`

---

## 2. C Header and Type Integration

Metasm allows augmenting the disassembler context with C header definitions (`.h` files or raw C strings) to provide type information for external library functions, global variables, and stack layouts.

When `Disassembler#parse_c_file` or `parse_c` is invoked (as seen in CLI driver samples), the C parser processes type definitions and function signatures, mapping symbols to addresses or calling conventions. This information is utilized during decompilation and when rendering cross-references and structure offsets.

| Integration Phase | Associated Method / Class | Description |
| :--- | :--- | :--- |
| **Parsing** | `Disassembler#parse_c_file` | Parses C headers to populate type definitions and function prototypes [samples/disassemble.rb:84]() |
| **Storage** | `Disassembler#c_parser` | Holds the internal C parser state, symbols, and composite types |
| **Decompilation** | `Disassembler#decompile` | Uses C type signatures to reconstruct high-level variables and types |

Sources: `samples/disassemble.rb:84`, `samples/disassemble-gui.rb:105-111`

---

## 3. Serialization: `save_file` and State Persistence

To avoid repeating expensive disassembly and backtracing passes on large binaries, Metasm supports state serialization. The `Disassembler#save_file` method serializes the internal state of the disassembler (including decoded instructions, blocks, functions, comments, and symbol tables) to disk [samples/disassemble.rb:108]().

Similarly, GUI sessions can be recorded and replayed via session files (`.metasm-session`), tracking user navigation history, bookmarks, and UI state [samples/disassemble-gui.rb:143-153]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["SaveDisassemblerState"]
        B["ReloadSavedBinaryState"]
        C["SessionRecording"]
    end
    subgraph "CodeEntitySpace"
        D["Disassembler.save_file"] --> E["MarshalDump"]
        F["ExeFormat.decode_file"] --> G["Disassembler"]
        H["GuiWidget.save_session"] --> I["SessionFile"]
    end
    A --> D
    B --> F
    C --> H

    style D stroke:#000,fill:#fff
    style E stroke:#000,fill:#fff
    style F stroke:#000,fill:#fff
    style G stroke:#000,fill:#fff
    style H stroke:#000,fill:#fff
    style I stroke:#000,fill:#fff
```
*Diagram 2: Serialization and persistence data flow.*

Sources: `samples/disassemble.rb:108-121`, `samples/disassemble-gui.rb:143-153`

---

## 4. Scripting the Disassembler from Samples

Command-line and GUI runner samples (`samples/disassemble.rb` and `samples/disassemble-gui.rb`) demonstrate how to script the disassembler programmatically. These entry points configure options such as:
- CPU and file format selection (`--cpu`, `--exe`) [samples/disassemble.rb:26-27]()
- Rebase addresses (`--rebase`) [samples/disassemble.rb:28]()
- Plugin loading (`--plugin`, `--post-plugin`) [samples/disassemble.rb:31-32]()
- Arbitrary Ruby hook evaluation (`--eval`) [samples/disassemble.rb:33]()

```ruby
# Example snippet configuring a disassembler programmatically from samples/disassemble.rb
exe = exefmt.decode_file(exename)
dasm = exe.disassembler
dasm.load_map opts[:map] if opts[:map]
dasm.parse_c_file opts[:cheader] if opts[:cheader]
dasm.load_plugin p for p in opts[:plugin]
dasm.save_file(opts[:savefile]) if opts[:savefile]
```

Sources: `samples/disassemble.rb:51-122`, `samples/disassemble-gui.rb:84-154`

---

# Page: Disassembler Plugins

# Disassembler Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/dasm-plugins/bookmark.rb](samples/dasm-plugins/bookmark.rb)
- [samples/dasm-plugins/c_constants.rb](samples/dasm-plugins/c_constants.rb)
- [samples/dasm-plugins/colortheme_solarized.rb](samples/dasm-plugins/colortheme_solarized.rb)
- [samples/dasm-plugins/cppobj_funcall.rb](samples/dasm-plugins/cppobj_funcall.rb)
- [samples/dasm-plugins/dasm_all.rb](samples/dasm-plugins/dasm_all.rb)
- [samples/dasm-plugins/demangle_cpp.rb](samples/dasm-plugins/demangle_cpp.rb)
- [samples/dasm-plugins/hl_opcode.rb](samples/dasm-plugins/hl_opcode.rb)
- [samples/dasm-plugins/imm2off.rb](samples/dasm-plugins/imm2off.rb)
- [samples/dasm-plugins/match_libsigs.rb](samples/dasm-plugins/match_libsigs.rb)
- [samples/dasm-plugins/patch_file.rb](samples/dasm-plugins/patch_file.rb)
- [samples/dasm-plugins/scanfuncstart.rb](samples/dasm-plugins/scanfuncstart.rb)
- [samples/dasm-plugins/scanxrefs.rb](samples/dasm-plugins/scanxrefs.rb)
- [samples/dasm-plugins/stringsxrefs.rb](samples/dasm-plugins/stringsxrefs.rb)
- [samples/generate_libsigs.rb](samples/generate_libsigs.rb)

</details>



The `samples/dasm-plugins/` directory provides a modular suite of extension scripts that augment Metasm's core disassembly engine and GUI frontends. These plugins perform specialized analysis tasks including live binary patching, raw reference scanning, automated signature matching, C++ symbol demangling, function start discovery, object method resolution, custom bookmarking, and color theme management.

---

## 1. Live Binary Patching and Instruction Injection

The patching plugin enables users to overwrite instructions or raw bytes directly from the disassembler GUI interface. When loaded, it hooks keyboard events (such as pressing `P`) to prompt for new assembly source code, compiles it via a shellcode builder, updates the underlying file or memory buffers, and repairs adjacent disassembly blocks.

```mermaid
graph TD
    User["User Input (GUI Key P)"] --> PatchInstrs["patch_instrs(addr, asmsrc)"]
    PatchInstrs --> Shellcode["Metasm::Shellcode.new(cpu, addr)"]
    Shellcode --> Assemble["sc.assemble_sequence(...)"]
    Assemble --> Fixup["sc.encoded.fixup!(prog_binding)"]
    Fixup --> PatchMem["patch_mem(addr, raw)"]
    PatchMem --> CheckVirt{"edata.data is VirtualFile?"}
    CheckVirt -- Yes --> VirtFile["s[0][s[0].ptr, raw.length] = raw"]
    CheckVirt -- No --> Reopen["reopen_rw / File.open(rb+)"]
    Reopen --> WriteDisk["fd.write(raw)"]
    PatchInstrs --> SplitBlock["split_block(addr)"]
    SplitBlock --> Redasm["disassemble_fast(addr)"]

    subgraph CodeEntitySpace
        PatchInstrs
        Shellcode
        Assemble
        Fixup
        PatchMem
        VirtualFile
    end
```
*Sources: [samples/dasm-plugins/patch_file.rb:1-104]()*

### Implementation Details

- **File Backup**: `backup_program_file` checks if a `.bak` file exists for `@program.filename`, copying the target binary buffer in 1MB chunks prior to modification [samples/dasm-plugins/patch_file.rb:11-22]().
- **RW Reopening**: `reopen_rw` forces section data buffers into `VirtualFile` instances opened in read-write mode (`rb+`) to permit seamless editing [samples/dasm-plugins/patch_file.rb:25-42]().
- **Patch Compilation**: `patch_instrs` instantiates a `Metasm::Shellcode` container, parses the target architecture assembly source string, resolves local disassembler labels through `prog_binding`, and generates raw machine code bytes [samples/dasm-plugins/patch_file.rb:64-74]().
- **Block Splitting & Redisassembly**: Overwritten memory ranges purge old decoded instructions (`@decoded.delete`), split existing control flow blocks, and trigger fast redisassembly (`disassemble_fast`) from the patch boundary [samples/dasm-plugins/patch_file.rb:76-92]().

---

## 2. Cross-Reference Scanning and Deep Disassembly

Disassembly suites often encounter unreferenced data sections or obfuscated control flow. Metasm provides plugins to exhaustively scan raw section memory for addresses, dereferenced strings, and orphan routines.

### Xref Scanning (`scanxrefs.rb`)
`scanxrefs` iterates through all binary sections, reading words sized according to the CPU architecture width (`cpu.size`). It checks raw integer values against a target address, handling both absolute values and PC-relative 32-bit offsets common on 64-bit architectures [samples/dasm-plugins/scanxrefs.rb:8-26](). Pressing `X` in the GUI displays a listing window populated with matching source locations [samples/dasm-plugins/scanxrefs.rb:28-34]().

### String Cross-Reference Builder (`stringsxrefs.rb`)
The `stringsxrefs` plugin walks all disassembled instructions containing expression arguments. It uses `decode_strz` to inspect referenced targets; if a valid printable ASCII C-string of length $\ge 4$ is found, it injects an instruction comment and registers an explicit read xref (`Xref.new(:r, di.address, 1)`) [samples/dasm-plugins/stringsxrefs.rb:12-23]().

### Exhaustive Sweeping (`dasm_all.rb`)
`dasm_all` iterates through specified section lengths, sequentially decoding instructions while skipping known NOP sleds, `lea` idioms, and alignment bytes (`int 3`). Unvisited code triggers deep fast disassembly (`disassemble_fast_deep`), and isolated code blocks are promoted to orphan functions (`DecodedFunction`) [samples/dasm-plugins/dasm_all.rb:9-61]().

---

## 3. Function Prologs and C++ Object Method Resolution

### Function Start Discovery (`scanfuncstart.rb`)
When analyzing stripped binaries, identifying function boundaries is critical. `scanfuncstart` scans backwards up to 1000 bytes from a given address searching for return opcodes (`\xc3`, `\xc2`) or INT3 padding (`\xcc`), helping recover control flow entry points [samples/dasm-plugins/scanfuncstart.rb:9-27]().

### Object Method Resolution (`cppobj_funcall.rb`)
C++ binaries heavily rely on virtual method tables (vtables) accessed via indirect calls (e.g., `call [ecx+40h]`). The `cppobj_funcall` plugin backtraces the base register (`ecx`) through execution paths to determine the underlying object structure [samples/dasm-plugins/cppobj_funcall.rb:20-47]().

```mermaid
graph TD
    FindCalls["@decoded.values.grep(DecodedInstruction)"] --> IsCall["di.opcode.props[:saveip]"]
    IsCall --> GetPtr["fptr = get_xrefs_x(di)"]
    GetPtr --> CheckIndir{"fptr is Indirection?"}
    CheckIndir -- Yes --> Backtrace["obj = backtrace(fptr.pointer.lexpr, di.address)"]
    Backtrace --> ResolveStruct["struct = @indirect_call_struct[obj]"]
    ResolveStruct --> MatchMember["struct.members.find { offset == fptr.pointer.rexpr }"]
    MatchMember --> AddComment["di.add_comment('#{struct.name}->#{fld.name}')"]

    subgraph CodeEntitySpace
        FindCalls
        IsCall
        GetPtr
        CheckIndir
        Backtrace
        ResolveStruct
        MatchMember
        AddComment
    end
```
*Sources: [samples/dasm-plugins/cppobj_funcall.rb:20-47]()*

---

## 4. Library Signatures and C++ Demangling

### Library Signature Matching (`match_libsigs.rb` & `generate_libsigs.rb`)
To identify standard library functions in stripped binaries, Metasm uses a signature generation and matching pipeline. 

```mermaid
graph TD
    GenSig["generate_libsigs.rb"] --> CreateSig["create_sig(exe)"]
    CreateSig --> UnpackRaw["edata.data.unpack('H*')"]
    UnpackRaw --> MaskReloc["edata.reloc -> replace with '..'"]
    MaskReloc --> OutputSig["Emit Symbol Name & Hex Pattern"]

    OutputSig --> LoadSig["LibSignature.new(file)"]
    LoadSig --> BuildRegex["Compile @giantregex via Regexp.new"]
    BuildRegex --> MatchChunk["match_chunk(str)"]
    MatchChunk --> FindSym["matched_findsym(str, off)"]
    FindSym --> SetLabel["set_label_at(b+off, sym)"]

    subgraph CodeEntitySpace
        CreateSig
        MaskReloc
        LoadSig
        BuildRegex
        MatchChunk
        FindSym
        SetLabel
    end
```
*Sources: [samples/generate_libsigs.rb:24-44](), [samples/dasm-plugins/match_libsigs.rb:9-89]()*

- **Signature Generation**: `generate_libsigs.rb` inspects ELF, COFF, and Archive (`.a`/`.lib`) symbols, extracting raw byte strings while masking relocation offsets with wildcard bytes (`..`) [samples/generate_libsigs.rb:24-44]().
- **Signature Loading & Matching**: `LibSignature` parses signature files into a hash table mapping symbol names to hex patterns, compiles them into a single high-performance binary regular expression (`@giantregex`), and yields matching offsets to automatically label functions (`set_label_at`) [samples/dasm-plugins/match_libsigs.rb:9-89]().

### C++ Symbol Demangling (`demangle_cpp.rb`)
`demangle_all_cppnames` iterates over `prog_binding`, strips standard mangling prefixes (`thunk_`), attempts demangling via `demangle_cppname`, and injects human-readable signatures into instruction comments and cross-reference records [samples/dasm-plugins/demangle_cpp.rb:10-26]().

---

## 5. Bookmarking, Opcode Highlighting, and Color Themes

### GUI Bookmarks and Colorization (`bookmark.rb`)
The bookmark plugin introduces persistent bookmark lists and custom block-level color highlighting. It defines a interactive `ColorWidget` and `ColorWindow` supporting a 256-color palette picker [samples/dasm-plugins/bookmark.rb:12-68](). Users can query bookmarked functions or assign background color annotations to specific address ranges via session persistence hooks (`bookmark_addrs`) [samples/dasm-plugins/bookmark.rb:92-132]().

### Opcode-Based Highlighting (`hl_opcode.rb`)
`hl_opcode` overrides `gui.bg_color_callback` to automatically colorize instruction lines based on opcode structural properties (`props[:saveip]`, `props[:stopexec]`, `props[:setip]`), visually distinguishing unconditional jumps (`:red_bg`), conditional branches (`:orange_bg`), and procedure calls (`:green_bg`) [samples/dasm-plugins/hl_opcode.rb:9-31]().

### Solarized Color Themes (`colortheme_solarized.rb`)
This plugin configures a complete Solarized dark/light color scheme across all GUI view components (`:listing`, `:opcodes`, `:decompile`, `:coverage`, `:graph`, `:hex`), mapping abstract interface roles to precise hex RGB values (`#002b36`, `#859900`, etc.) [samples/dasm-plugins/colortheme_solarized.rb:11-125]().

---

## Summary of Plugin Modules

| Plugin File | Core Class / Method | Primary Responsibility |
| :--- | :--- | :--- |
| `samples/dasm-plugins/patch_file.rb` | `patch_instrs`, `reopen_rw` | Interactive live binary patching and assembly injection |
| `samples/dasm-plugins/scanxrefs.rb` | `scanxrefs` | Memory scanner for absolute and PC-relative offsets |
| `samples/dasm-plugins/stringsxrefs.rb` | `stringsxrefs` | Extract printable C strings from instruction operand references |
| `samples/dasm-plugins/dasm_all.rb` | `dasm_all`, `dasm_all_section` | Exhaustive section sweeping and orphan function discovery |
| `samples/dasm-plugins/scanfuncstart.rb` | `scanfuncstart` | Heuristic backward scan for function prologues and returns |
| `samples/dasm-plugins/cppobj_funcall.rb` | `solve_indirect_calls` | Backtrace-driven C++ vtable method resolution |
| `samples/dasm-plugins/match_libsigs.rb` | `LibSignature`, `match_libsigs` | Regex-based signature matching for library function identification |
| `samples/dasm-plugins/demangle_cpp.rb` | `demangle_all_cppnames` | C++ symbol demangling and comment integration |
| `samples/dasm-plugins/bookmark.rb` | `ColorWidget`, `bookmark_addrs` | GUI bookmark management and block colorization |
| `samples/dasm-plugins/hl_opcode.rb` | `gui.bg_color_callback` | Dynamic instruction highlighting based on opcode properties |
| `samples/dasm-plugins/colortheme_solarized.rb` | `solarized` hash | Comprehensive Solarized color theme configuration for GUI views |

*Sources: [samples/dasm-plugins/patch_file.rb:1-104](), [samples/dasm-plugins/scanxrefs.rb:1-34](), [samples/dasm-plugins/bookmark.rb:1-133](), [samples/dasm-plugins/hl_opcode.rb:1-32](), [samples/dasm-plugins/dasm_all.rb:1-70](), [samples/dasm-plugins/colortheme_solarized.rb:1-125](), [samples/dasm-plugins/scanfuncstart.rb:1-36](), [samples/dasm-plugins/match_libsigs.rb:1-93](), [samples/dasm-plugins/demangle_cpp.rb:1-31](), [samples/dasm-plugins/stringsxrefs.rb:1-28](), [samples/dasm-plugins/cppobj_funcall.rb:1-60]()*

---

# Page: C Language Support

# C Language Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metasm/compile_c.rb](metasm/compile_c.rb)
- [metasm/cpu/ia32/compile_c.rb](metasm/cpu/ia32/compile_c.rb)
- [metasm/cpu/ia32/parse.rb](metasm/cpu/ia32/parse.rb)
- [metasm/cpu/x86_64/compile_c.rb](metasm/cpu/x86_64/compile_c.rb)
- [metasm/cpu/x86_64/parse.rb](metasm/cpu/x86_64/parse.rb)
- [metasm/decompile.rb](metasm/decompile.rb)
- [metasm/parse_c.rb](metasm/parse_c.rb)
- [samples/pe-shutdown.rb](samples/pe-shutdown.rb)
- [tests/parse_c.rb](tests/parse_c.rb)

</details>



Metasm features a complete C language frontend and backend suite residing within the `Metasm::C` module and related subsystems. This layer enables parsing C source code into an Abstract Syntax Tree (AST), compiling C programs directly into architecture-specific assembly instructions, and decompiling binary disassembler graphs back into readable C source representations.

```mermaid
graph TD
    subgraph "Subsystem Mapping"
        NL1["C Source Parser"] --> CE1["Metasm::C::Parser"]
        NL2["C Compilation Driver"] --> CE2["Metasm::C::Compiler"]
        NL3["Binary Decompiler"] --> CE3["Metasm::Decompiler"]
        NL4["CPU Compilation Backend"] --> CE4["Metasm::X86_64::CCompiler"]
    end
```
Sources: `[metasm/parse_c.rb:10-13]`, `[metasm/compile_c.rb:11-20]`, `[metasm/decompile.rb:16-29]`, `[metasm/cpu/x86_64/compile_c.rb:11-12]()`.

---

## 6.1. C Parser and AST

The C parser frontend parses standard C headers, declarations, types, and statements, building a structured AST in memory. It supports basic types, pointers, arrays, structures, unions, enumerations, bitfields, and GNU C extensions such as `__attribute__` qualifiers `[metasm/parse_c.rb:10-123]`. 

Additionally, the parser provides tools like `AllocCStruct` to map C struct definitions directly onto raw binary memory buffers for manipulation [tests/parse_c.rb:176-194].

For details, see [C Parser and AST](#6.1).

Sources: `[metasm/parse_c.rb:10-123]`, `[tests/parse_c.rb:176-194]()`.

---

## 6.2. C Compiler Backend

The C compiler engine translates parsed C ASTs into assembly code. The base class `Metasm::C::Compiler` orchestrates the flattening of high-level control constructs (`while`, `for`, `switch`, `if`) into basic conditional jumps and labels, while separating variables into `.text`, `.data`, `.rodata`, and `.bss` sections `[metasm/compile_c.rb:20-90]`.

Architecture-specific compiler subclasses (such as `Metasm::Ia32::CCompiler` and `Metasm::X86_64::CCompiler`) handle target calling conventions, stack frame management, register allocation, and variable caching `[metasm/cpu/ia32/compile_c.rb:12-53]`, `[metasm/cpu/x86_64/compile_c.rb:12-61]`.

For details, see [C Compiler Backend](#6.2).

Sources: `[metasm/compile_c.rb:20-90]`, `[metasm/cpu/ia32/compile_c.rb:12-53]`, `[metasm/cpu/x86_64/compile_c.rb:12-61]()`.

---

## 6.3. Decompiler

The `Metasm::Decompiler` class implements the reverse pipeline: taking control-flow graphs from the `Disassembler` and synthesizing structural C functions `[metasm/decompile.rb:16-29]`. 

The decompiler performs stack variable identification (`makestackvars`), register dependency analysis, variable unaliasing (`unalias_vars`), type inference, control-flow reconstruction, and variable renaming to output readable high-level code `[metasm/decompile.rb:96-166]`.

For details, see [Decompiler](#6.3).

Sources: `[metasm/decompile.rb:16-166]()`.

---

# Page: C Parser and AST

# C Parser and AST

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metasm/decompile.rb](metasm/decompile.rb)
- [metasm/parse_c.rb](metasm/parse_c.rb)
- [samples/cparser_makestackoffset.rb](samples/cparser_makestackoffset.rb)
- [samples/struct_offset.rb](samples/struct_offset.rb)
- [tests/parse_c.rb](tests/parse_c.rb)

</details>



The C language support subsystem in Metasm provides a full-featured C parser (`Metasm::C::Parser`), an Abstract Syntax Tree (AST) representation of C declarations, statements, and expressions, struct/union/enum layout engines, and dynamic memory-mapped structure wrappers (`AllocCStruct`). This subsystem is utilized by both the C compiler backend (`compile_c.rb`) and the binary decompiler (`decompile.rb`), as well as standalone tooling for header analysis and structure offset extraction.

---

## Parser Architecture and AST Scope Hierarchy

The entry point for parsing C source code is `Metasm::C::Parser` (initialized via CPU backends such as `Metasm::Ia32#new_cparser`), which cooperates with `Metasm::Preprocessor` to tokenize and preprocess input streams (`metasm/parse_c.rb:7-13`). 

The AST models scoping through `Metasm::C::Block`, which maintains symbol tables (`@symbol`), struct/union/enum definitions (`@struct`), and parent references (`@outer`) (`metasm/parse_c.rb:41-62`). Statements and declarations are stored in an ordered array (`@statements`) (`metasm/parse_c.rb:45`).

```mermaid
graph TD
    Parser["Metasm::C::Parser"] --> Toplevel["Metasm::C::Block (Toplevel)"]
    Toplevel -->|symbol hash| SymTable["Name -> Type/Variable/Enum"]
    Toplevel -->|struct hash| StructTable["Name -> Struct/Union/Enum"]
    Toplevel -->|statements array| Statements["Metasm::C::Statement / Declaration"]
    Statements --> InnerBlock["Metasm::C::Block (Function/Scope)"]
    InnerBlock -->|outer reference| Toplevel
```
*Sources: `metasm/parse_c.rb:41-62`*

---

## C Type System

Metasm represents C types as an object hierarchy rooted at `Metasm::C::Type` (`metasm/parse_c.rb:125`). Types carry qualifiers (`const`, `volatile`) (`metasm/parse_c.rb:128`) and attributes (`__attribute__`, `__declspec`) (`metasm/parse_c.rb:64-123`).

* **`Metasm::C::BaseType`**: Represents primitive types (`int`, `char`, `float`, `double`, `void`, `__int8` through `__int64`) and sign specifiers (`signed`, `unsigned`) (`metasm/parse_c.rb:156-184`).
* **`Metasm::C::TypeDef`**: Alias wrapper pointing to underlying types (`metasm/parse_c.rb:185-205`).
* **Struct, Union, and Enum**: Complex aggregate types supporting nested declarations, bitfields, and packed attributes (`tests/parse_c.rb:60-174`).
* **Pointer and Array**: Derived types representing memory references and fixed-size arrays.
* **Function**: Signatures specifying return types and parameter lists (e.g., used to identify calling conventions like `stdcall` or `cdecl`) (`samples/cparser_makestackoffset.rb:47`).

```mermaid
graph TD
    Type["Metasm::C::Type"] --> BaseType["Metasm::C::BaseType"]
    Type --> TypeDef["Metasm::C::TypeDef"]
    Type --> Aggregate["Struct / Union / Enum"]
    Type --> Derived["Pointer / Array / Function"]
    BaseType --> Primitive["int, char, void, __int64"]
    Aggregate --> StructField["Member Variables & Bitfields"]
```
*Sources: `metasm/parse_c.rb:125-205`, `tests/parse_c.rb:59-174`*

---

## CExpression and Evaluation

Expressions in C code are parsed into `Metasm::C::CExpression` nodes. These expressions support operator precedence, pointer arithmetic, sizeof calculations, and type checking. During parsing and initialization (such as struct member initializers), expressions are evaluated and reduced via `CExpression#reduce(parser)` against the active scope (`metasm/parse_c.rb:138-146`).

*Sources: `metasm/parse_c.rb:138-146`, `tests/parse_c.rb:31`*

---

## Struct Layout and Offset Calculation

Metasm computes structure layouts, member offsets, and padding dynamically based on target pointer sizes and architecture alignment rules. 

* **`Struct#offsetof(parser, member)`**: Computes the byte offset of a named member within a struct or union (`tests/parse_c.rb:94`).
* **`Struct#bitoffsetof(parser, member)`**: Computes bitfield offsets and widths for packed bitfield members (`tests/parse_c.rb:153`).
* **Packing**: Supports `__attribute__((packed))` or visual studio packing directives, disabling member padding (`tests/parse_c.rb:75-80`).

```mermaid
graph TD
    ParseStruct["Metasm::C::Parser#parse (Struct Definition)"] --> ComputeLayout["Struct Layout Engine"]
    ComputeLayout --> CheckPacking["Check __attribute__((packed))"]
    CheckPacking --> AlignMembers["Align Members & Insert Padding"]
    AlignMembers --> OffsetAPI["Struct#offsetof / Struct#bitoffsetof"]
    OffsetAPI --> SizeAPI["Parser#sizeof"]
```
*Sources: `tests/parse_c.rb:59-174`, `samples/struct_offset.rb:45-47`*

---

## AllocCStruct Memory Mapping

The `Metasm::C::Parser#alloc_c_struct` method bridges static C structure layouts with dynamic Ruby objects (`tests/parse_c.rb:186`). It instantiates an object wrapping a raw binary string buffer where reads and writes to C struct member names are dynamically translated to memory unpack/pack operations at calculated structure offsets.

```ruby
# Example from test suite
s = cp.alloc_c_struct('foo_outer', :i => :size)
s.j = 0x12345678
s.inner.k = 0x3333_3333
```

*Sources: `tests/parse_c.rb:176-194`, `samples/struct_offset.rb:45-47`*

---

## Header Factorization and Tooling

Metasm includes utility scripts that leverage the C parser to process header files, extract system definitions, compute stack sizes for calling conventions, or output structure layouts.

* **`samples/struct_offset.rb`**: Parses C headers and source files with customizable preprocessor definitions (`-D`), include paths (`-I`), and compiler compatibility modes (`--gcc`, `--visualstudio`) to output structure field offsets (`samples/struct_offset.rb:15-38`).
* **`samples/cparser_makestackoffset.rb`**: Parses Windows SDK or standard headers to automatically generate `Metasm::StackOffsets` hashes used by the disassembler and decompiler to resolve `stdcall` stack cleanup sizes (`samples/cparser_makestackoffset.rb:8-51`).

*Sources: `samples/struct_offset.rb:1-48`, `samples/cparser_makestackoffset.rb:1-55`*

---

# Page: C Compiler Backend

# C Compiler Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metasm/compile_c.rb](metasm/compile_c.rb)
- [metasm/cpu/ia32/compile_c.rb](metasm/cpu/ia32/compile_c.rb)
- [metasm/cpu/ia32/parse.rb](metasm/cpu/ia32/parse.rb)
- [metasm/cpu/x86_64/compile_c.rb](metasm/cpu/x86_64/compile_c.rb)
- [metasm/cpu/x86_64/parse.rb](metasm/cpu/x86_64/parse.rb)
- [samples/pe-shutdown.rb](samples/pe-shutdown.rb)

</details>



## Purpose and Scope

The C Compiler Backend provides infrastructure to compile standard C source code (parsed via `parse_c.rb`) directly into target-specific assembly instructions and binary executables. Centered around `Metasm::C::Compiler` [metasm/compile_c.rb:20]() and specialized per-CPU subclasses like `Metasm::Ia32::CCompiler` [metasm/cpu/ia32/compile_c.rb:12]() and `Metasm::X86_64::CCompiler` [metasm/cpu/x86_64/compile_c.rb:12](), this subsystem performs AST lowering, intermediate representation precompilation, register allocation, stack frame management, and target assembly emission.

Sources: [metasm/compile_c.rb:7-20](), [metasm/cpu/ia32/compile_c.rb:7-13](), [metasm/cpu/x86_64/compile_c.rb:7-13]()

---

## Generic Compiler Infrastructure (`compile_c.rb`)

The generic compiler pipeline begins when a C `Parser` triggers precompilation via `Metasm::C::Parser#precompile` [metasm/compile_c.rb:13](). The `Metasm::C::Compiler` instance takes the parsed abstract syntax tree (AST) and rewrites high-level C constructs into simplified lowering primitives:
- Converts typedefs, enums, and statements.
- Lowers complex expressions, ternary operations (`?:`), logical operators (`&&`, `||`), compound statements, and post-increments.
- Replaces structure member dereferences and array indexing with explicit pointer arithmetic (`*(ptr + offset)`) [metasm/compile_c.rb:63]().
- Flattens control flow structures (`while`, `for`, `do-while`, `switch`) into conditional and unconditional `goto` statements [metasm/compile_c.rb:74]().

Once precompilation completes, `Metasm::C::Compiler#compile` [metasm/compile_c.rb:91]() groups and sorts statements into traditional executable sections (`.text`, `.data`, `.rodata`, and `.bss`) [metasm/compile_c.rb:98-142]().

```mermaid
graph TD
  A["Metasm::C::Parser"] -->|"precompile"| B["Metasm::C::Compiler"]
  B -->|"Rewrite AST"| C["Lowered Statements"]
  C -->|"Sort Sections"| D[".text: Functions"]
  C -->|"Sort Sections"| E[".data / .rodata: Initialized Data"]
  C -->|"Sort Sections"| F[".bss: Uninitialized Data"]
  D --> G["Target Assembly Stream"]
  E --> G
  F --> G
```
Sources: [metasm/compile_c.rb:12-148]()

Functions are iterated and compiled individually via `Metasm::C::Compiler#c_function` [metasm/compile_c.rb:153](), which invokes prologue generation, block-level statement iteration through `Metasm::C::Compiler#c_block` [metasm/compile_c.rb:176](), and epilogue generation.

Sources: [metasm/compile_c.rb:150-192]()

---

## Per-CPU Compiler Backends (`ia32` and `x86_64`)

Architecture-specific compiler backends subclass `Metasm::C::Compiler` to provide register allocation, instruction emission shortcuts, and address resolution rules. 

### State Management and Register Allocation

Both `Ia32::CCompiler` and `X86_64::CCompiler` maintain function-local state using an inner `State` class (`Metasm::Ia32::CCompiler::State` [metasm/cpu/ia32/compile_c.rb:16]() and `Metasm::X86_64::CCompiler::State` [metasm/cpu/x86_64/compile_c.rb:15]()). The state tracks:
- Variable-to-stack-offset mappings (`@offset`) [metasm/cpu/ia32/compile_c.rb:17]().
- Active register caching (`@cache`) [metasm/cpu/ia32/compile_c.rb:21]().
- Tracking of dirty and used registers (`@dirty`, `@used`, `@inuse`) [metasm/cpu/ia32/compile_c.rb:24-28]().

The allocator method `findreg` [metasm/cpu/ia32/compile_c.rb:92]() scans available register pools, avoiding active cache collisions, and returns a `Reg` instance via `getreg` [metasm/cpu/ia32/compile_c.rb:102](), which automatically flushes dependent cache entries [metasm/cpu/ia32/compile_c.rb:109]().

```mermaid
graph TD
  A["findreg(sz)"] --> B["Inspect @state.used & @state.cache"]
  B --> C{"Free Register Found?"}
  C -->|Yes| D["getreg(regval, sz)"]
  C -->|No| E["Raise 'need more registers'"]
  D --> F["flushcachereg(regval)"]
  F --> G["Mark Dirty & Return Reg"]
```
Sources: [metasm/cpu/ia32/compile_c.rb:87-106](), [metasm/cpu/x86_64/compile_c.rb:89-103]()

### Variable Resolution and Addressing

Variables are located via `Metasm::Ia32::CCompiler#findvar` [metasm/cpu/ia32/compile_c.rb:154]() and `Metasm::X86_64::CCompiler#findvar` [metasm/cpu/x86_64/compile_c.rb:154](). This method determines whether a variable resides in a bound register, a stack offset relative to the frame pointer (`ebp`/`rbp`), or a global/PIC-relative address.

Sources: [metasm/cpu/ia32/compile_c.rb:154-224](), [metasm/cpu/x86_64/compile_c.rb:154-190]()

---

## Calling Conventions and Integration

The compiler backends emit architecture-native prologues and epilogues, manage stack frame alignment (e.g., 16-byte alignment requirements for modern calling conventions), and handle composite data structures (such as `Composite` types used on 32-bit IA32 for 64-bit values) [metasm/cpu/ia32/compile_c.rb:56]().

Real-world usage of the C compiler backend is demonstrated in payload generation and standalone binary compilation scripts, such as `samples/pe-shutdown.rb`, which compiles inline C code containing Win32 API calls directly into a PE executable container [samples/pe-shutdown.rb:13-28]().

Sources: [samples/pe-shutdown.rb:1-28](), [metasm/cpu/ia32/compile_c.rb:55-62]()

---

# Page: Decompiler

# Decompiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metasm/cpu/arm.rb](metasm/cpu/arm.rb)
- [metasm/cpu/arm64/decompile.rb](metasm/cpu/arm64/decompile.rb)
- [metasm/cpu/dwarf/decompile.rb](metasm/cpu/dwarf/decompile.rb)
- [metasm/cpu/ia32.rb](metasm/cpu/ia32.rb)
- [metasm/cpu/ia32/decompile.rb](metasm/cpu/ia32/decompile.rb)
- [metasm/cpu/x86_64.rb](metasm/cpu/x86_64.rb)
- [metasm/cpu/x86_64/decompile.rb](metasm/cpu/x86_64/decompile.rb)
- [metasm/decompile.rb](metasm/decompile.rb)
- [metasm/parse_c.rb](metasm/parse_c.rb)
- [tests/parse_c.rb](tests/parse_c.rb)

</details>



The decompiler subsystem in Metasm, implemented primarily in `metasm/decompile.rb` alongside architecture-specific modules, translates low-level disassembled instructions and control flow graphs into high-level C Abstract Syntax Trees (ASTs). The core driver is the `Decompiler` class, which interacts with the `Disassembler` (`dasm`) and the C parser (`C::Parser`) to reconstruct functions, identify stack and register variables, infer types, and simplify control flow structures into readable C code.

---

## 1. Decompiler Pipeline & Execution Flow

The decompiler operates on a function-by-function basis via `Decompiler#decompile` and `Decompiler#decompile_func` [metasm/decompile.rb:35-86](). When a function is targeted for decompilation, `Decompiler#do_decompile_func` executes a multi-stage pipeline [metasm/decompile.rb:96-166]() that converts raw instructions into structured C statements and runs successive optimization passes.

### Pipeline Stages

1. **Block Listing**: Lists basic blocks belonging to the function (`listblocks_func`).
2. **Stack Variable Generation**: Resolves stack references relative to the frame pointer (`makestackvars`) [metasm/decompile.rb:102]().
3. **Dependency Analysis**: Discovers register and data dependencies between blocks using CPU hooks (`decompile_func_finddeps`) [metasm/decompile.rb:105]().
4. **Block Translation**: Translates architecture-specific decoded instructions into C expressions and assignments (`decompile_blocks`) [metasm/decompile.rb:119]().
5. **Optimization & Cleanup Passes**: Simplifies gotos, names stack variables, unaliases expressions, infers C types, optimizes expressions, and cleans up variable declarations [metasm/decompile.rb:124-143]().

### Pipeline Architecture

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["EntryPointResolution"]
        B["ControlFlowReconstruction"]
    end
    subgraph "CodeEntitySpace"
        C["Metasm::Decompiler#decompile_func"] --> D["Metasm::Decompiler#do_decompile_func"]
        D --> E["Metasm::Decompiler#makestackvars"]
        D --> F["Metasm::CPU#decompile_blocks"]
        F --> G["Metasm::Decompiler#simplify_goto"]
        G --> H["Metasm::Decompiler#unalias_vars"]
        H --> I["Metasm::Decompiler#decompile_c_types"]
        I --> J["Metasm::Decompiler#optimize_code"]
    end
    A --> C
    B --> D

    classDef default stroke:#000,fill:#fff;
```
*Sources: [metasm/decompile.rb:35-144]()*

---

## 2. Stack Variables and Variable Unaliasing

Stack management is critical for translating raw stack offsets (such as `[esp+8]` or `[ebp-16]`) into distinct local C variables. 

### Stack Variable Discovery (`makestackvars`)
During `makestackvars`, CPU-specific backends hook into backtracing logic to bind stack pointers to `:frameptr`. For instance, the `Ia32` backend temporarily binds `esp` to `:frameptr` and pre-traces stack offsets across basic blocks [metasm/cpu/ia32/decompile.rb:13-58](). Similarly, `ARM64` binds `:sp` to `:frameptr` [metasm/cpu/arm64/decompile.rb:15-26](), and the DWARF CPU backend tracks expression evaluation stacks via `:opstack` [metasm/cpu/dwarf/decompile.rb:11-43]().

### Variable Unaliasing (`unalias_vars`)
After initial translation, variables often have redundant representations or overlapping aliases. The `unalias_vars` pass (`[metasm/decompile.rb]()`) traverses the C AST scope, consults `decompdata[:unalias_type]` and `decompdata[:unalias_name]` [metasm/decompile.rb:109](), and collapses synonymous variable references into canonical names.

### Variable Resolution and Backend Integration

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        S1["StackOffsetAnalysis"]
        S2["VariableUnaliasing"]
    end
    subgraph "CodeEntitySpace"
        CPUExt["CPU#decompile_makestackvars"] --> DCMP["Decompiler#makestackvars"]
        DCMP --> NAM["Decompiler#namestackvars"]
        NAM --> UNAL["Decompiler#unalias_vars"]
        UNAL --> SCOPE["C::Block (func.initializer)"]
    end
    S1 --> CPUExt
    S2 --> UNAL

    classDef default stroke:#000,fill:#fff;
```
*Sources: [metasm/decompile.rb:102-126](), [metasm/cpu/ia32/decompile.rb:13-58]()*

---

## 3. Type Inference and Pointer Arithmetic

Once local variables and expressions are established, the decompiler executes type inference and cleans up pointer expressions.

* **Type Decoupling (`decompile_c_types`)**: Iterates through statements to assign concrete C types (`C::BaseType`, `C::Pointer`, `C::Function`) based on usage context, operand sizes, and function prototypes [metasm/decompile.rb:127]().
* **Pointer Arithmetic**: Translates byte-level offsets into scaled C pointer arithmetic using type size information provided by the C parser (`C::Parser#sizeof`) [metasm/parse_c.rb:166]().
* **Second-pass Refinement (`decompile_c_types_again`)**: Runs after code optimization passes to refine types affected by statement coalescing (e.g., transforming `i = i + 1` into `i++`) [metasm/decompile.rb:132]().

*Sources: [metasm/decompile.rb:127-132](), [metasm/parse_c.rb:166-205]()*

---

## 4. Goto Simplification and Control Flow

Low-level assembly relies heavily on conditional and unconditional jumps (`goto`). The decompiler restructures these jumps into high-level C constructs (`if`, `while`, `for`) through several passes:

* **`simplify_goto(scope)`**: Eliminates redundant gotos, chains sequential jumps, and removes labels that are no longer targeted by any control flow instruction [metasm/decompile.rb:124]().
* **`decompile_controlseq(scope)`**: Reconstructs structured control flow (such as `if-else` blocks and loops) from flat basic block graphs when the recursion level permits (`@recurse > 0`) [metasm/decompile.rb:134-142]().
* **`optimize_ctrl(scope)`**: Simplifies conditional expressions within control structures [metasm/decompile.rb:138]().

*Sources: [metasm/decompile.rb:124-142]()*

---

## 5. Per-CPU Decompile Hooks

Different CPU architectures require specific translation rules for registers, calling conventions, and instruction semantics. The decompiler delegates these tasks to architecture-specific backend files (e.g., `metasm/cpu/ia32/decompile.rb`, `metasm/cpu/arm64/decompile.rb`, `metasm/cpu/dwarf/decompile.rb`).

| CPU Backend | Key Hook Methods | Purpose |
| :--- | :--- | :--- |
| **Ia32 / x86_64** | `decompile_makestackvars`, `decompile_get_func_args`, `decompile_special_instr`, `decompile_check_abi` | Manages `esp`/`ebp` stack frames, calling convention argument mapping (fastcall, cdecl, win64 vs sysv x86_64), and intrinsic handling (`mov cr0`, `lgdt`) [metasm/cpu/ia32/decompile.rb:13-171](), [metasm/cpu/x86_64/decompile.rb:11-66](). |
| **ARM64** | `decompile_makestackvars`, `decompile_blocks`, `decompile_check_abi` | Handles register-based parameter passing (`x0`-`x7`), branch-with-link (`bl`), and conditional branching (`cbz`, `cbnz`) [metasm/cpu/arm64/decompile.rb:15-140](). |
| **DWARF Expression CPU** | `decompile_makestackvars`, `decompile_blocks` | Manages stack machine evaluation buffers (`opstack`) for bytecode-like architectures [metasm/cpu/dwarf/decompile.rb:11-188](). |

*Sources: [metasm/cpu/ia32/decompile.rb:13-171](), [metasm/cpu/arm64/decompile.rb:15-140](), [metasm/cpu/dwarf/decompile.rb:11-188](), [metasm/cpu/x86_64/decompile.rb:11-66]*

---

# Page: Debugging and OS Integration

# Debugging and OS Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metasm/debug.rb](metasm/debug.rb)
- [metasm/gui/debug.rb](metasm/gui/debug.rb)
- [metasm/os/emulator.rb](metasm/os/emulator.rb)
- [metasm/os/linux.rb](metasm/os/linux.rb)
- [metasm/os/main.rb](metasm/os/main.rb)
- [metasm/os/windows.rb](metasm/os/windows.rb)

</details>



## Purpose and Scope

Metasm provides a robust, platform-agnostic debugging framework alongside native OS backends for live process inspection, emulation, and code tracing [metasm/debug.rb:7-8] [metasm/os/main.rb:9-12]. The debugging subsystem abstracts breakpoints, thread states, register manipulation, and memory access behind unified interfaces, allowing tools and graphical user interfaces to interact seamlessly with native Linux processes, Windows applications, or pure-Ruby emulated environments [metasm/debug.rb:8-1491] [metasm/os/emulator.rb:51-228]. 

This page serves as a high-level overview of the debugging and OS integration layer. For detailed discussions on specific backend implementations, virtual memory pagination, and plugins, refer to the child sections linked below.

---

## Architecture Overview

```mermaid
graph TD
    UserSpace["User & GUI Layer"] --> DbgWidget["Metasm::Gui::DbgWidget"]
    DbgWidget --> DebuggerClass["Metasm::Debugger"]
    
    DebuggerClass --> EmuDbg["Metasm::EmuDebugger"]
    DebuggerClass --> LinDbg["LinDebugger (ptrace)"]
    DebuggerClass --> WinDbg["WinDebugger (WinAPI)"]
    
    LinDbg --> PTrace["Metasm::PTrace"]
    WinDbg --> WinAPI["Metasm::WinAPI"]
    
    PTrace --> LinOS["Metasm::LinOS"]
    WinAPI --> WinOS["Metasm::WinOS"]
    
    LinOS --> VirtStr["Metasm::VirtualString"]
    WinOS --> VirtStr
    
    subgraph CodeEntitySpace
        DbgWidget
        EmuDbg
        PTrace
        WinAPI
        VirtStr
    end
```
*Figure 7.1: High-level relationship between UI components, the generic `Metasm::Debugger` class, platform-specific backends (`Metasm::PTrace`, `Metasm::WinAPI`), and virtual memory layers (`Metasm::VirtualString`).*

Sources: [metasm/debug.rb:8-1491] [metasm/os/linux.rb:11-255] [metasm/os/windows.rb:11-158] [metasm/os/main.rb:12-251] [metasm/gui/debug.rb:12-233]

---

## 7.1 Debugger Abstraction and Emulator

The core debugging abstraction is rooted in the `Metasm::Debugger` class [metasm/debug.rb:8], which defines unified methods for process attachment, stepping (`singlestep`, `stepover`), execution control (`continue`), and breakpoint management (`Breakpoint`) [metasm/debug.rb:9-117]. 

Built on top of this abstract model is `Metasm::EmuDebugger`, which executes CPU instructions natively within a virtualized disassembly environment rather than a live OS process [metasm/os/emulator.rb:51-228]. Additional emulation variants like `SymEmuDebugger` support symbolic execution, while remote targets can be inspected via `GdbRemoteDebugger`.

For full technical details, see [Debugger Abstraction and Emulator](#7.1).

Sources: [metasm/debug.rb:8-1491] [metasm/os/emulator.rb:51-228]

---

## 7.2 Linux Backend (`ptrace`)

The Linux OS integration relies heavily on the `Metasm::PTrace` wrapper class [metasm/os/linux.rb:11-255], which encapsulates Linux system calls (`ptrace`) for process creation, attachment, register inspection, and memory read/write primitives. 

Together with `LinOS`, the Linux backend handles process/thread enumeration, memory map parsing through `/proc`, and low-level context management (`PTraceContext`) to drive `LinDebugger`.

For full technical details, see [Linux Backend (ptrace)](#7.2).

Sources: [metasm/os/linux.rb:7-255]

---

## 7.3 Windows Backend (`WinAPI`)

For Windows environments, Metasm utilizes dynamic imports via `Metasm::WinAPI` [metasm/os/windows.rb:11-158] to interface directly with core OS APIs (`kernel32.dll`, `ntdll.dll`). 

The `WinOS` module manages process, module, and heap enumeration, while `WinDebugger` implements the native Windows debugging event loop, handling exception codes, breakpoint insertion, and memory protection manipulation.

For full technical details, see [Windows Backend (WinAPI)](#7.3).

Sources: [metasm/os/windows.rb:6-158]

---

## 7.4 VirtualString and Memory Access

Process memory and file contents are uniformly exposed through `Metasm::VirtualString` [metasm/os/main.rb:71-251] and its subclasses (such as `VirtualMemoryDasm` [metasm/os/emulator.rb:12-48]). 

`VirtualString` acts like a standard Ruby `String` of immutable length but dynamically fetches or caches memory pages on demand through `read_range` and `get_page` methods [metasm/os/main.rb:71-96,213-251]. This allows remote process spaces to be sliced, searched, and modified transparently.

For full technical details, see [VirtualString and Memory Access](#7.4).

Sources: [metasm/os/main.rb:11-251] [metasm/os/emulator.rb:12-48]

---

## 7.5 Debugger Plugins and Samples

Metasm includes a suite of terminal user interfaces (`lindebug`), advanced trace plugins (`dbg-plugins`), and specialized instrumentation scripts (`wintrace`, `r0trace`, `dump_upx`) [metasm/gui/debug.rb:12-233]. 

These tools leverage the debugger widget abstractions (`Metasm::Gui::DbgWidget`) [metasm/gui/debug.rb:12-48] to provide heap scanning, API call hooking, and graph-based memory analysis during live execution.

For full technical details, see [Debugger Plugins and Samples](#7.5).

Sources: [metasm/gui/debug.rb:6-233]

---

# Page: Debugger Abstraction and Emulator

# Debugger Abstraction and Emulator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/core/DynLdr.txt](doc/core/DynLdr.txt)
- [doc/core/Expression.txt](doc/core/Expression.txt)
- [doc/core/Ia32.txt](doc/core/Ia32.txt)
- [doc/core/VirtualString.txt](doc/core/VirtualString.txt)
- [doc/core_classes.txt](doc/core_classes.txt)
- [metasm/debug.rb](metasm/debug.rb)
- [metasm/os/emulator.rb](metasm/os/emulator.rb)
- [metasm/os/gdbremote.rb](metasm/os/gdbremote.rb)
- [metasm/os/physmem.rb](metasm/os/physmem.rb)

</details>



## Purpose and Scope
This page documents Metasm's debugging framework, virtual process execution, remote stub integration, and physical memory translation utilities located in `metasm/debug.rb` [metasm/debug.rb:1-162](), `metasm/os/emulator.rb` [metasm/os/emulator.rb:1-85](), `metasm/os/gdbremote.rb` [metasm/os/gdbremote.rb:12-112](), and `metasm/os/physmem.rb` [metasm/os/physmem.rb:10-30](). These components provide an abstract debugging interface, instruction emulation engines (`EmuDebugger` and `SymEmuDebugger`), a GDB remote protocol client (`GdbClient`), and page-table-aware memory translation (`PhysMemX64`).

Sources: `[metasm/debug.rb:1-162]`, `[metasm/os/emulator.rb:1-85]`, `[metasm/os/gdbremote.rb:12-112]`, `[metasm/os/physmem.rb:10-30]()`

---

## 1. Abstract Debugger API (`Metasm::Debugger` and `Breakpoint`)

The core debugging framework is anchored by the `Metasm::Debugger` base class in `metasm/debug.rb` [metasm/debug.rb:7-162](). It manages process and thread switching, state caches, and global event callbacks.

### Process and Thread Context Management
`Debugger` tracks execution state across processes (`pid`) and threads (`tid`). Switching between execution contexts triggers internal state swapping:
* `@pid_stuff` and `@pid_stuff_list`: Store process-specific caches including `:memory`, `:cpu`, `:disassembler`, `:symbols`, `:symbols_len`, `:modulemap`, `:breakpoint`, and `:breakpoint_memory` [metasm/debug.rb:120-154]().
* `@tid_stuff` and `@tid_stuff_list`: Store thread-specific execution state including `:state`, `:info`, `:breakpoint_thread`, `:singlestep_cb`, `:run_method`, and `:run_args` [metasm/debug.rb:123-156]().

### Breakpoint Implementation (`Metasm::Debugger::Breakpoint`)
Breakpoints are modeled by the nested `Metasm::Debugger::Breakpoint` class [metasm/debug.rb:9-117](). Each breakpoint tracks its target address, process/thread scope, type, condition, action, and emulation stub (`:emul_instr`) [metasm/debug.rb:10-30]().

Breakpoint types include:
* `:bpx`: Software breakpoints (patching instructions).
* `:hwbp`: Hardware debug registers.
* `:bpm`: Memory page protection breakpoints.

Breakpoints manage shared target bindings via hash owner/shared lists using `#add` and `#del` [metasm/debug.rb:39-86](). Memory breakpoints (`:bpm`) hook individual 4KB page boundaries across specified address ranges [metasm/debug.rb:55-75]().

```mermaid
graph TD
    A["Debugger"] --> B["Breakpoint"]
    B --> C["add()"]
    B --> D["del()"]
    C --> E["hash_owner"]
    C --> F["hash_shared"]
    E --> G[":bpx / :hwbp / :bpm"]
    F --> G
```
*Figure 1: Breakpoint Management Hierarchy*

Sources: `[metasm/debug.rb:7-117]`, `[metasm/debug.rb:119-162]()`

---

## 2. Instruction Emulator (`Metasm::EmuDebugger` & `SymEmuDebugger`)

Defined in `metasm/os/emulator.rb` [metasm/os/emulator.rb:51-266](), `EmuDebugger` subclasses `Debugger` to execute CPU instructions directly within Metasm's disassembler engine using forward emulation bindings (`get_fwdemu_binding`).

### Virtual Memory Mapping for Emulation (`Metasm::VirtualMemoryDasm`)
`VirtualMemoryDasm` subclasses `VirtualString` to back the emulator's address space with a disassembler instance [metasm/os/emulator.rb:11-48]().
* `read_range(addr, len)`: Delegates data reads to `@disassembler.read_raw_data(addr, len)` [metasm/os/emulator.rb:25-28]().
* `page_invalid?(addr)`: Checks whether a valid section exists at the given address via `@disassembler.get_section_at(addr)` [metasm/os/emulator.rb:30-32]().
* `rewrite_at(addr, data)`: Modifies section buffers in-place for non-persistent memory patching [metasm/os/emulator.rb:39-43]().

### Emulation Execution Flow
`EmuDebugger#do_singlestep` fetches or disassembles instructions at the program counter (`pc`), retrieves emulation bindings, and evaluates register/memory assignments [metasm/os/emulator.rb:159-188]().

```mermaid
graph TD
    A["EmuDebugger#do_singlestep"] --> B["Disassembler#di_at"]
    B -->|Instruction Found| C["Disassembler#get_fwdemu_binding"]
    B -->|Missing Instruction| D["Disassembler#disassemble_fast"]
    D --> C
    C --> E["EmuDebugger#do_singlestep_emu"]
    E --> F["Indirection Assignment"]
    E --> G["Symbol Register Update"]
```
*Figure 2: EmuDebugger Instruction Stepping Flow*

### Symbolic Emulation (`Metasm::SymEmuDebugger`)
`SymEmuDebugger` inherits from `EmuDebugger` to support symbolic execution [metasm/os/emulator.rb:230-266](). Registers default to symbolic expressions (e.g., `:init_eax`) via `get_default_reg_value`, allowing symbolic tracking of data flow during emulation [metasm/os/emulator.rb:243-259]().

Sources: `[metasm/os/emulator.rb:11-48]`, `[metasm/os/emulator.rb:50-188]`, `[metasm/os/emulator.rb:230-266]()`

---

## 3. GDB Remote Debugger (`Metasm::GdbClient`)

The `GdbClient` class in `metasm/os/gdbremote.rb` [metasm/os/gdbremote.rb:12-252]() implements a low-level client interface for the GDB remote serial protocol.

### Protocol Communication and Packet Framing
* `gdb_send(cmd, buf)`: Packages commands into `$cmd+buf#checksum` frames and transmits them to `@io`, awaiting positive (`+`) or negative (`-`) acknowledgments [metasm/os/gdbremote.rb:24-52]().
* `gdb_readresp(timeout)`: Parses incoming response packets, validating checksums and handling `O` (console output) and `E` (error) notifications [metasm/os/gdbremote.rb:65-132]().
* Run-length encoding (`rle`, `unrle`) compresses memory payloads for efficient transmission across serial or socket connections [metasm/os/gdbremote.rb:154-165]().

### Register and Memory Operations
* `read_regs()`: Sends the `g` packet, decodes hex-encoded register blocks, and maps them to target architecture register names (e.g., `GDBREGS_IA32`, `GDBREGS_X64`) [metasm/os/gdbremote.rb:14-15, 177-193]().
* `send_regs(r)`: Serializes and writes register state back using the `G` packet [metasm/os/gdbremote.rb:195-200]().
* `getmem(addr, len)` / `setmem(addr, data)`: Read and write remote memory regions via `m` and `M` packets [metasm/os/gdbremote.rb:203-215]().

```mermaid
graph TD
    A["GdbClient"] --> B["gdb_send()"]
    A --> C["gdb_readresp()"]
    B --> D["Packet Framing $...#cs"]
    C --> E["Checksum Verification"]
    A --> F["read_regs() / send_regs()"]
    A --> G["getmem() / setmem()"]
    G --> H["rle() Compression"]
```
*Figure 3: GDB Client Protocol Layer*

Sources: `[metasm/os/gdbremote.rb:12-112]`, `[metasm/os/gdbremote.rb:177-227]()`

---

## 4. Physical Memory Mapping (`Metasm::PhysMemX64`)

`PhysMemX64` in `metasm/os/physmem.rb` [metasm/os/physmem.rb:10-87]() implements a virtual memory mapper that resolves x86_64 long-mode page tables over a physical memory backing store (`VirtualString`).

### Page Table Walking (`get_page_aligned`)
Given a CR3 control register value and virtual address, `PhysMemX64#get_page_aligned` traverses hierarchical page table structures:
1. **PML5 / PML4**: Resolves top-level page map entry using bits 48–56 (PML5) or 39–47 (PML4) [metasm/os/physmem.rb:34-55]().
2. **PDPT**: Resolves Page Directory Pointer Table entry using bits 30–38 [metasm/os/physmem.rb:57-63]().
3. **PDT**: Resolves Page Directory Table entry using bits 21–29, supporting large page mappings [metasm/os/physmem.rb:65-71]().
4. **PT**: Resolves Page Table entry using bits 12–20 to locate the final 4KB physical frame base (`PAGE_ADDR_MASK`) [metasm/os/physmem.rb:73-77]().

```mermaid
graph TD
    A["Virtual Address"] --> B["CR3 Register"]
    B --> C["PML4 Entry"]
    C -->|Present & Valid| D["PDPT Entry"]
    D -->|Present & Valid| E["PDT Entry"]
    E -->|Large Page?| F["PT Entry"]
    F --> G["Physical Frame Base"]
    G --> H["Physmem Buffer Read"]
```
*Figure 4: x86_64 Page Table Translation Flow in PhysMemX64*

Sources: `[metasm/os/physmem.rb:10-87]()`

---

# Page: Linux Backend (ptrace)

# Linux Backend (ptrace)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metasm/gui/debug.rb](metasm/gui/debug.rb)
- [metasm/os/linux.rb](metasm/os/linux.rb)
- [metasm/os/main.rb](metasm/os/main.rb)
- [metasm/os/windows.rb](metasm/os/windows.rb)
- [samples/linux_injectsyscall.rb](samples/linux_injectsyscall.rb)

</details>



The purpose of this page is to document Metasm's Linux operating system backend, centering around the `PTrace` system call wrapper, OS-level process and memory mapping enumeration (`LinOS`), remote string abstraction (`LinuxRemoteString`), thread/register context management (`PTraceContext`), and live debugging capabilities (`LinDebugger`).

Sources: `[metasm/os/linux.rb:7-255]()`, `[metasm/os/main.rb:12-69]()`

## PTrace Wrapper (`Metasm::PTrace`)

The `PTrace` class encapsulates the Linux `ptrace` system call interface, providing a high-level Ruby abstraction for process creation, attachment, detachment, stepping, continuing, and low-level memory and register manipulation.

Key implementation details and data flow:
- Initialization & Attach Modes (`initialize`, `init_attach`, `init_create`): Manages target opening logic supporting `:create` (fork, traceme, exec), `:attach` (PID attachment), `:dup`, or raw numeric PIDs [metasm/os/linux.rb:36-77].
- Architecture Adaptation (`tweak_for_pid`, `setup_sys_ptrace`): Automatically inspects target architectures (`ia32` or `x64`), configuring packing directives (`@packint`, `@packuint`), integer sizes, and syscall numbers [metasm/os/linux.rb:89-126]. It compiles a dynamic system call trampoline using `DynLdr` to invoke raw `ptrace` kernel routines [metasm/os/linux.rb:128-163].
- Memory Access (`readmem`, `writemem`): Handles unaligned memory boundaries by fetching word-sized chunks via `peekdata` and `pokedata`, reconstructing contiguous byte strings [metasm/os/linux.rb:181-218].
- Command Mapping (`COMMAND`): Maps symbolic request names (`:TRACEME`, `:PEEKTEXT`, `:POKETEXT`, `:CONT`, `:SINGLESTEP`, `:ATTACH`, `:DETACH`, `:GETREGS`, `:SETREGS`, etc.) to integer command codes defined in `<sys/ptrace.h>` [metasm/os/linux.rb:221-241].

Diagram: PTrace Lifecycle and Architecture
```mermaid
graph TD
    A["PTrace.new / open"] --> B{"do_attach Mode"}
    B -->|":create"| C["init_create: fork & traceme & exec"]
    B -->|":attach"| D["init_attach: attach & wait"]
    B -->|":dup / false"| E["tweak_for_pid: parse ia32 or x64 target cpu"]
    C --> E
    D --> E
    E --> F["setup_sys_ptrace: build DynLdr syscall trampoline"]
    F --> G["Runtime Interface: readmem, writemem, peekusr, pokeusr, continue"]
```
Sources: `[metasm/os/linux.rb:11-241]()`

## Process, Thread, and Mapping Enumeration (`LinOS`)

`LinOS` (defined within `metasm/os/linux.rb` and extending `Metasm::OS`) interacts with the Linux `/proc` filesystem to retrieve runtime process states.
- Process Listing (`list_processes`): Scans `/proc` for active process identifiers, parsing command lines and process attributes.
- Memory Mapping Enumeration: Reads `/proc/[pid]/maps` to discover loaded segments, memory permissions (`rwx`), and file-backed module paths.
- Thread Discovery: Traverses `/proc/[pid]/task/` to enumerate active thread execution contexts.

Sources: `[metasm/os/main.rb:12-69]`, `[metasm/os/linux.rb:89-108]()`

## Remote Memory and String Handling (`LinuxRemoteString`)

`LinuxRemoteString` inherits from `VirtualString` (`[metasm/os/main.rb:71-251]()`) to provide a transparent, page-cached view of remote process memory accessed via `PTrace`.
- Page Cache Management (`cache_get_page`): Caches fixed-size memory blocks (typically 4096 bytes) to minimize expensive `ptrace` roundtrips when reading/writing contiguous ranges [metasm/os/main.rb:202-249].
- VirtualString API: Overrides standard string operators (`[]`, `[]=`, `index`, `rindex`) so that remote process memory can be queried dynamically on demand [metasm/os/main.rb:77-187].

Sources: `[metasm/os/main.rb:71-251]`, `[metasm/os/linux.rb:181-218]()`

## Context and Register Management (`PTraceContext`)

`PTraceContext` manages CPU register states for live processes and threads under `PTrace`.
- Register Offsets: Maps architectural register names (`EAX`, `EBX`, `ESP`, `EIP`, `ORIG_EAX` for ia32; `RAX`, `RBP`, `RSP`, `RIP` for x64) to kernel-defined register structure offsets (`REGS_I386`, `REGS_X86_64`) [metasm/os/linux.rb:93-120].
- Inspection & Modification: Leverages `PTrace#peekusr` and `PTrace#pokeusr` to read or update register values during single-stepping, breakpoint handling, or syscall interception [samples/linux_injectsyscall.rb:28-86].

Sources: `[metasm/os/linux.rb:89-120]`, `[samples/linux_injectsyscall.rb:18-91]()`

## Linux Debugger Integration (`LinDebugger`)

`LinDebugger` bridges `PTrace`, `LinOS`, `PTraceContext`, and Metasm's core disassembly/GUI framework (`Metasm::Gui::DbgWidget` / `Metasm::Disassembler`).
- Event Loop Integration: Synchronizes target execution states (`:running`, `:stopped`, `:dead`) with GUI idle callbacks and watchpoint checking [metasm/gui/debug.rb:109-132].
- Execution Control: Handles breakpoint installation, single-stepping (`:SINGLESTEP`), continuing execution (`:CONT`), and exception propagation [metasm/gui/debug.rb:76-93].

Diagram: Linux Debugger Entity Relationships (Code Entity Space)
```mermaid
graph TD
    subgraph "GUI Layer"
        DW["Metasm::Gui::DbgWidget\n[metasm/gui/debug.rb]"]
    end
    subgraph "Linux OS Backend"
        LD["LinDebugger\n[metasm/os/linux.rb]"]
        PT["Metasm::PTrace\n[metasm/os/linux.rb:11]"]
        LRS["LinuxRemoteString\n[metasm/os/main.rb:77]"]
        PTC["PTraceContext\n[metasm/os/linux.rb]"]
    end
    DW -->|drives execution loop| LD
    LD -->|wraps process handle| PT
    PT -->|reads/writes memory| LRS
    PT -->|inspects registers| PTC
```
Sources: `[metasm/os/linux.rb:11-241]`, `[metasm/gui/debug.rb:12-132]`, `[metasm/os/main.rb:71-251]()`

## Practical Example: Syscall Hooking (`SyscallHooker`)

The sample script `samples/linux_injectsyscall.rb` subclasses `PTrace` to intercept and hijack system calls in a running Linux/x86 process [samples/linux_injectsyscall.rb:18-91].
- Syscall Interception: Uses `syscall` (`PTRACE_SYSCALL`) to halt the target on system call entry and exit [samples/linux_injectsyscall.rb:23-26].
- Context Parsing: Inspects instruction pointers and registers (`EIP`, `ESP`, `ORIG_EAX`) to detect invocation conventions (`int 0x80`, `sysenter`, or `syscall`) [samples/linux_injectsyscall.rb:28-42].
- Payload Injection: Allocates temporary stack space (`writemem`), adjusts register arguments (`pokeusr`), executes the injected system call, and restores original register context to resume execution [samples/linux_injectsyscall.rb:50-87].

Sources: `[samples/linux_injectsyscall.rb:1-95]()`

---

# Page: Windows Backend (WinAPI)

# Windows Backend (WinAPI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metasm/gui/debug.rb](metasm/gui/debug.rb)
- [metasm/os/linux.rb](metasm/os/linux.rb)
- [metasm/os/main.rb](metasm/os/main.rb)
- [metasm/os/windows.rb](metasm/os/windows.rb)
- [samples/dbghelp.rb](samples/dbghelp.rb)
- [samples/win32hooker-advanced.rb](samples/win32hooker-advanced.rb)
- [samples/win32hooker.rb](samples/win32hooker.rb)
- [samples/win32livedasm.rb](samples/win32livedasm.rb)
- [samples/win32remotescan.rb](samples/win32remotescan.rb)
- [samples/wintrace.rb](samples/wintrace.rb)

</details>



## Purpose and Scope

This page documents Metasm's Windows operating system backend (`metasm/os/windows.rb`), which provides native Windows API bindings via dynamic imports, process/module/heap enumeration through `WinOS`, remote memory manipulation using `VirtualString`, and live debugging abstractions via the Windows Debug API (`WinDbgAPI`). It also covers practical code injection and function/IAT hooking patterns implemented in samples.

---

## 1. WinAPI Dynamic Imports and C Declarations

The `WinAPI` class inherits from `DynLdr` and establishes dynamic bindings to standard Windows DLLs (primarily `kernel32.dll`, `user32.dll`, and others) [metasm/os/windows.rb:11-16](). It parses a comprehensive embedded C header declaration block using Metasm's C parser to define Windows data types, calling conventions, structures, and system constants [metasm/os/windows.rb:17-158]().

### Type Mapping and Convention Macros
The embedded C definitions map standard Win32 types to Ruby-friendly signatures:
- Primitive types: `CHAR`, `BYTE`, `WORD`, `DWORD`, `BOOL`, `LONG`, `LONGLONG`, `DWORD64` [metasm/os/windows.rb:19-26]()
- Pointers and Handles: `HANDLE`, `HMODULE`, `LPVOID`, `LPCSTR`, `SIZE_T` [metasm/os/windows.rb:28-37]()
- Calling conventions and attributes: `#define WINAPI __stdcall`, `#define ZEROOK __attribute__((zero_not_fail))` [metasm/os/windows.rb:43-46]()

```mermaid
graph TD
  A["DynLdr"] -->|inherits| B["WinAPI"]
  B -->|parses embedded C definitions| C["kernel32.dll / user32.dll"]
  C -->|exports functions| D["virtualallocex"]
  C -->|exports functions| E["closehandle"]
  C -->|exports functions| F["createprocess"]
  
  subclass1["WinAPI"]:::noColor
  subclass2["DynLdr"]:::noColor

  classDef noColor fill:none,stroke:#000,stroke-width:1px;
```
*Sources: [metasm/os/windows.rb:11-158]()*

---

## 2. WinOS Process, Module, and Heap Enumeration

The `WinOS` module acts as the Windows-specific provider for the generic `OS` class hierarchy [metasm/os/main.rb:65](). It supplies methods for process discovery, privilege elevation, and snapshot-based enumeration.

### Key Enumeration Operations
- **Process Listing**: Utilizes `CreateToolhelp32Snapshot` with `TH32CS_SNAPPROCESS` to traverse running processes, extracting PIDs, executable paths, and base module mappings.
- **Module Walk**: Enumerate loaded DLLs within a target process address space using `TH32CS_SNAPMODULE`.
- **Privilege Elevation**: `WinOS.get_debug_privilege` enables `SeDebugPrivilege` via the Windows NT token APIs (`OpenProcessToken`, `LookupPrivilegeValue`, `AdjustTokenPrivileges`) to allow opening protected system processes.

```mermaid
graph TD
  A["OS.find_process"] -->|delegates to| B["WinOS.list_processes"]
  B -->|calls CreateToolhelp32Snapshot| C["TH32CS_SNAPPROCESS"]
  C -->|iterates PROCESSENTRY32| D["WinOS::Process"]
  D -->|populates modules via| E["TH32CS_SNAPMODULE"]
  
  sub1["WinOS"]:::noColor
  sub2["OS"]:::noColor

  classDef noColor fill:none,stroke:#000,stroke-width:1px;
```
*Sources: [metasm/os/windows.rb](), [metasm/os/main.rb:34-69]()*

---

## 3. WindowsRemoteString and Memory Access

Memory reads and writes across process boundaries are abstracted via `VirtualString` subclasses and memory accessor properties attached to `WinOS::Process` instances [metasm/os/main.rb:71-251]().

- **Remote Buffers**: `pr.memory[addr, len]` yields a page-cached `VirtualString` view that transparently fetches data from the remote process using `ReadProcessMemory` / `WriteProcessMemory`.
- **String Resolving**: Indirect string helpers (`read_str_indirect`) handle null-terminated ASCII or UTF-16 Unicode strings across process address boundaries.

```mermaid
graph TD
  A["VirtualString"] -->|subclasses/backed by| B["WinOS::Process.memory"]
  B -->|triggers page cache| C["cache_get_page"]
  C -->|invokes WinAPI| D["ReadProcessMemory"]
  D -->|fetches raw bytes from| E["RemoteProcessAddressSpace"]

  classDef noColor fill:none,stroke:#000,stroke-width:1px;
```
*Sources: [metasm/os/main.rb:71-251](), [metasm/os/windows.rb]()*

---

## 4. WinDebugger Event Loop (`WinDbgAPI`)

Metasm implements a live Windows debugging engine via `WinDbgAPI`, wrapping the native Windows Debugging API (`WaitForDebugEvent`, `ContinueDebugEvent`, `CreateProcessW`, etc.) [samples/wintrace.rb:16-82]().

### Event Handling Pipeline
When debugging a target, `WinDbgAPI#loop` processes debug events in an event dispatcher:
- `handler_newprocess(pid, tid, info)`: Triggered upon process creation [samples/wintrace.rb:25-28]().
- `handler_newthread(pid, tid, info)`: Triggered when new threads spawn [samples/wintrace.rb:30-33]().
- `handler_exception(pid, tid, info)`: Dispatches exceptions such as breakpoints (`STATUS_BREAKPOINT`), single steps (`STATUS_SINGLE_STEP`), or access violations [samples/wintrace.rb:35-42]().
- `handler_loaddll(pid, tid, info)`: Parses loaded PE headers and symbol exports dynamically when DLLs map into the address space [samples/wintrace.rb:44-58]().

```mermaid
graph TD
  A["WinDbgAPI.loop"] -->|calls WaitForDebugEvent| B["DEBUG_EVENT struct"]
  B -->|dwDebugEventCode == EXCEPTION_DEBUG_EVENT| C["handler_exception"]
  B -->|dwDebugEventCode == CREATE_PROCESS_DEBUG_EVENT| D["handler_newprocess"]
  B -->|dwDebugEventCode == LOAD_DLL_DEBUG_EVENT| E["handler_loaddll"]
  C -->|returns status code| F["ContinueDebugEvent"]
  D -->|returns status code| F
  E -->|returns status code| F

  classDef noColor fill:none,stroke:#000,stroke-width:1px;
```
*Sources: [samples/wintrace.rb:16-82]()*

---

## 5. Hooking Samples and Code Injection

Metasm's Windows backend is frequently used to script binary instrumentation, code injection, and API hooking [samples/win32hooker.rb](), [samples/win32hooker-advanced.rb]().

### IAT Hooking (`win32hooker.rb`)
- Locates the target PE header via `LoadedPE.load` [samples/win32hooker.rb:31-33]().
- Parses Import Address Table (IAT) entries to find specific functions (e.g., `WriteFile`, `MessageBoxW`) [samples/win32hooker.rb:40-50]().
- Allocates remote memory using `WinAPI.virtualallocex` with `PAGE_EXECUTE_READWRITE` [samples/win32hooker.rb:80]().
- Assembles a shellcode stub, resolves external references via `sc.encoded.fixup!`, and overwrites the target IAT pointer [samples/win32hooker.rb:54-93]().

```mermaid
graph TD
  A["win32hooker.rb"] -->|finds target process via| B["WinOS.find_process"]
  B -->|loads PE header via| C["LoadedPE.load"]
  C -->|decodes imports via| D["pe.decode_imports"]
  D -->|locates IAT slot for WriteFile| E["target_p"]
  E -->|allocates remote memory via| F["WinAPI.virtualallocex"]
  F -->|injects shellcode & patches IAT| G["Hooked IAT Slot"]

  classDef noColor fill:none,stroke:#000,stroke-width:1px;
```
*Sources: [samples/win32hooker.rb:21-96]()*

### Inline Function Hooking (`win32hooker-advanced.rb`)
- Enumerates exported functions in `user32.dll` [samples/win32hooker-advanced.rb:104-111]().
- Decodes function entrypoint instructions using `cpu.decode_instruction` to calculate instruction boundaries [samples/win32hooker-advanced.rb:72-85]().
- Overwrites the function prologue with a `jmp` instruction pointing to the injected hook stub [samples/win32hooker-advanced.rb:68-70]().
- Executes the backed-up overwritten instructions inside the hook stub before jumping back to the original function flow (`resumeaddr = target + sz`) [samples/win32hooker-advanced.rb:87-96]().

Sources: [samples/win32hooker-advanced.rb:1-169](), [samples/win32hooker.rb:1-96](), [samples/wintrace.rb:1-92](), [metasm/os/windows.rb:1-158](), [metasm/os/main.rb:1-69]()

---

# Page: VirtualString and Memory Access

# VirtualString and Memory Access

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/core/DynLdr.txt](doc/core/DynLdr.txt)
- [doc/core/Expression.txt](doc/core/Expression.txt)
- [doc/core/Ia32.txt](doc/core/Ia32.txt)
- [doc/core/VirtualString.txt](doc/core/VirtualString.txt)
- [doc/core_classes.txt](doc/core_classes.txt)
- [metasm/gui/debug.rb](metasm/gui/debug.rb)
- [metasm/os/gdbremote.rb](metasm/os/gdbremote.rb)
- [metasm/os/linux.rb](metasm/os/linux.rb)
- [metasm/os/main.rb](metasm/os/main.rb)
- [metasm/os/windows.rb](metasm/os/windows.rb)

</details>



## Purpose and Scope

This section details Metasm's OS abstraction layer and its virtual memory inspection mechanism. Specifically, it covers the `Metasm::OS` base class, process and module enumeration (`Metasm::OS::Process`), the core `Metasm::VirtualString` paging and caching engine, file-backed virtualization (`VirtualFile`), and process-memory remote access implementations (`LinuxRemoteString`, `WindowsRemoteString`, and `GdbRemoteString`) built on top of OS debug primitives like `PTrace`, `WinAPI`, and `GdbClient`.

---

## OS Base Class and Process Abstraction

The `Metasm::OS` class acts as a namespace and factory for operating system-specific introspection and control primitives [metasm/os/main.rb:9-69](). 

### Key Classes and Methods

- `Metasm::OS`: Defines platform detection routines and process management helpers [metasm/os/main.rb:12-69]().
  - `OS.shortname`: Inspects `RUBY_PLATFORM` to return `'winos'` or `'linos'` [metasm/os/main.rb:55-60]().
  - `OS.current`: Returns the platform-specific OS controller class (`WinOS` or `LinOS`) [metasm/os/main.rb:62-68]().
  - `OS.find_process(name)`: Resolves a process identifier given an integer PID, string path, or hexadecimal/decimal PID string [metasm/os/main.rb:34-43]().
  - `OS.create_process(path)`: Spawns a debuggee process wrapped by a debugger and binds its memory space (`dbg.memory`) [metasm/os/main.rb:45-52]().
- `Metasm::OS::Process`: Represents a running OS process instance, tracking its process ID (`pid`), executable binary path (`path`), and loaded memory regions (`modules`) [metasm/os/main.rb:14-31]().
  - `OS::Process::Module`: Sub-structure containing `path`, base load address (`addr`), and region size (`size`) [metasm/os/main.rb:16-18]().

```mermaid
graph TD
    OS["Metasm::OS"] --> Process["Metasm::OS::Process"]
    Process --> Module["Metasm::OS::Process::Module"]
    OS --> Current["OS.current"]
    Current --> LinOS["LinOS"]
    Current --> WinOS["WinOS"]
    OS --> FindProc["OS.find_process(name)"]
    OS --> CreateProc["OS.create_process(path)"]

    style OS fill:none,stroke:#000,stroke-width:2px
    style Process fill:none,stroke:#000,stroke-width:1px
    style Module fill:none,stroke:#000,stroke-width:1px
```

*Sources: [metasm/os/main.rb:9-69]()*

---

## VirtualString Paging and Caching Architecture

`Metasm::VirtualString` provides an abstract byte-array interface mimicking a standard Ruby `String` (ASCII-8BIT), but fetching data lazily on demand from underlying backends [metasm/os/main.rb:71-77](), [doc/core/VirtualString.txt:1-12](). Its length is strictly immutable [metasm/os/main.rb:73]().

### Core Semantics and Operations

- **Read and Write Indexing (`[]`, `[]=`)**:
  - `VirtualString#[]` handles range or offset/length lookups, delegating to `read_range` [metasm/os/main.rb:79-96](). If the requested range exceeds page size or spans multiple blocks, it utilizes underlying page retrieval [doc/core/VirtualString.txt:33-38]().
  - `VirtualString#[]=` allows overwriting subsets, raising an `IndexError` if the operation attempts to alter the total string length [metasm/os/main.rb:99-124]().
- **Real String Conversion**:
  - `VirtualString#realstring` iterates through the virtual range in `@pagelength` increments, assembling a contiguous raw Ruby string [metasm/os/main.rb:126-139]().
  - `VirtualString#to_str` aliases `realstring` for Duck-Typing compatibility with C++-style string checks [metasm/os/main.rb:149-151]().
- **Method Missing Fallback**:
  - Unhandled string methods are forwarded to `realstring.freeze` under `$DEBUG` inspection [metasm/os/main.rb:153-161]().
- **Optimized Searching**:
  - `index` and `rindex` bypass full `realstring` generation when possible by probing small initial windows or page alignments [metasm/os/main.rb:170-188]().

### Page Cache Implementation

`VirtualString` maintains a Least-Recently-Used (LRU) page cache to prevent redundant external reads [metasm/os/main.rb:74](), [metasm/os/main.rb:195-211]().

```mermaid
graph TD
    ClientRead["Client requests substring: self[from, len]"] --> CheckLen{len <= pagelength?}
    CheckLen -- Yes --> DirectFetch["cache_get_page(addr)"]
    CheckLen -- No --> SubView["Create VirtualString sub-view"]
    DirectFetch --> CacheLookup{Page in @pagecache?}
    CacheLookup -- Hit --> ReturnCached["Return cached page buffer"]
    CacheLookup -- Miss --> EvictCheck{cache.length >= @pagecache_len?}
    EvictCheck -- Yes --> PopLRU["Pop oldest page from @pagecache"]
    EvictCheck -- No --> InvokeGetPage["Call subclass get_page(addr)"]
    PopLRU --> InvokeGetPage
    InvokeGetPage --> StoreCache["Prepend to @pagecache (MRU)"]
    StoreCache --> ReturnCached

    style DirectFetch fill:none,stroke:#000,stroke-width:1px
    style InvokeGetPage fill:none,stroke:#000,stroke-width:1px
```

*Sources: [metasm/os/main.rb:71-251]*, [doc/core/VirtualString.txt:1-53]()*

---

## VirtualFile and Process VirtualString Subclasses

Metasm implements several standard subclasses of `VirtualString` to map file descriptors and remote process address spaces [doc/core/VirtualString.txt:91-145]().

### Subclass Overview

| Subclass | File Source | Underlying Primitive | Read/Write Mechanism |
| :--- | :--- | :--- | :--- |
| `VirtualFile` | `metasm/os/main.rb` | File descriptor / Path | File IO read streams [doc/core/VirtualString.txt:94-106]() |
| `LinuxRemoteString` | `metasm/os/linux.rb` | Linux `/proc/<pid>/mem` | `PTrace` (`PEEKDATA`/`POKEDATA`) [metasm/os/linux.rb:181-218](), [doc/core/VirtualString.txt:108-124]() |
| `WindowsRemoteString` | `metasm/os/windows.rb` | WinAPI Handle | `ReadProcessMemory` / `WriteProcessMemory` [doc/core/VirtualString.txt:126-138]() |
| `GdbRemoteString` | `metasm/os/gdbremote.rb` | `GdbClient` socket | `getmem` / `setmem` protocol commands [metasm/os/gdbremote.rb:203-215](), [doc/core/VirtualString.txt:139-145]() |

---

## Remote Memory Read/Write Semantics

Process memory access requires bridging high-level buffer operations to OS-specific debugging or system call layers [metasm/os/linux.rb:181-218](), [metasm/os/windows.rb:1-158](), [metasm/os/gdbremote.rb:203-215]().

### Linux (`PTrace` & `/proc/pid/mem`)
`LinuxRemoteString` relies on `Metasm::PTrace` to inspect process memory [metasm/os/linux.rb:11-255](). Because the Linux kernel restricts direct `/proc/pid/mem` access, target processes must be attached via `PTrace`.
- `PTrace#readmem(off, len)` accounts for host word-size alignment constraints, fetching memory blocks via word-sized `peekdata` loops and splicing unaligned head/tail bytes [metasm/os/linux.rb:181-197]().
- `PTrace#writemem(off, str)` aligns boundaries and issues `pokedata` system commands [metasm/os/linux.rb:199-218]().

### Windows (`WinAPI`)
`WindowsRemoteString` maps process memory using Dynamic Loader bindings (`Metasm::WinAPI`) to invoke Win32 kernel routines [metasm/os/windows.rb:11-158](), [doc/core/VirtualString.txt:126-138]().
- Uses `ReadProcessMemory` and `WriteProcessMemory` wrapped through handle access opened via `OpenProcess` [doc/core/VirtualString.txt:133-136]().

### GDB Remote (`GdbClient`)
`GdbRemoteString` interfaces with remote debuggers via `Metasm::GdbClient` [metasm/os/gdbremote.rb:13-252]().
- `GdbClient#getmem(addr, len)` formats the `m<addr>,<length>` GDB protocol packet and unhex/unrles the hexadecimal response [metasm/os/gdbremote.rb:203-208]().
- `GdbClient#setmem(addr, data)` packages writes using the `M<addr>,<length>:<data>` protocol command [metasm/os/gdbremote.rb:210-215]().

```mermaid
graph TD
    VS["VirtualString subclass"] -->|get_page| Linux["LinuxRemoteString"]
    VS -->|get_page| Windows["WindowsRemoteString"]
    VS -->|get_page| Gdb["GdbRemoteString"]

    Linux --> PTrace["Metasm::PTrace.readmem / peekdata"]
    Windows --> WinAPI["WinAPI.ReadProcessMemory"]
    Gdb --> GdbClient["Metasm::GdbClient.getmem"]

    style VS fill:none,stroke:#000,stroke-width:2px
    style Linux fill:none,stroke:#000,stroke-width:1px
    style Windows fill:none,stroke:#000,stroke-width:1px
    style Gdb fill:none,stroke:#000,stroke-width:1px
    style PTrace fill:none,stroke:#000,stroke-width:1px
    style WinAPI fill:none,stroke:#000,stroke-width:1px
    style GdbClient fill:none,stroke:#000,stroke-width:1px
```

*Sources: [metasm/os/linux.rb:181-218](), [metasm/os/windows.rb:11-158](), [metasm/os/gdbremote.rb:203-215](), [doc/core/VirtualString.txt:108-146]*

---

# Page: Debugger Plugins and Samples

# Debugger Plugins and Samples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metasm/gui.rb](metasm/gui.rb)
- [metasm/gui/qt.rb](metasm/gui/qt.rb)
- [samples/dbg-apihook.rb](samples/dbg-apihook.rb)
- [samples/dbg-plugins/heapscan.rb](samples/dbg-plugins/heapscan.rb)
- [samples/dbg-plugins/heapscan/compiled_heapscan_lin.c](samples/dbg-plugins/heapscan/compiled_heapscan_lin.c)
- [samples/dbg-plugins/heapscan/compiled_heapscan_win.c](samples/dbg-plugins/heapscan/compiled_heapscan_win.c)
- [samples/dbg-plugins/heapscan/graphheap.rb](samples/dbg-plugins/heapscan/graphheap.rb)
- [samples/dbg-plugins/heapscan/heapscan.rb](samples/dbg-plugins/heapscan/heapscan.rb)
- [samples/dbg-plugins/heapscan/winheap.h](samples/dbg-plugins/heapscan/winheap.h)
- [samples/dbg-plugins/heapscan/winheap7.h](samples/dbg-plugins/heapscan/winheap7.h)
- [samples/dbg-plugins/trace_func.rb](samples/dbg-plugins/trace_func.rb)
- [samples/disassemble-gui.rb](samples/disassemble-gui.rb)
- [samples/disassemble.rb](samples/disassemble.rb)
- [samples/dump_upx.rb](samples/dump_upx.rb)
- [samples/emudbg.rb](samples/emudbg.rb)
- [samples/lindebug.rb](samples/lindebug.rb)
- [samples/r0trace.rb](samples/r0trace.rb)
- [samples/scanpeexports.rb](samples/scanpeexports.rb)

</details>



This section details the extensible debugging plugins (`dbg-plugins`), terminal-based debugging interfaces (`lindebug.rb`), binary unpacking automation (`dump_upx.rb`), and API hooking utilities (`dbg-apihook.rb`) built on top of Metasm's core debugging and emulation abstractions (`Metasm::Debugger`, `Metasm::EmuDebugger`).

---

## 1. The `dbg-plugins` Extensibility Framework

Metasm supports dynamic plugin loading into active debugger or disassembler instances (`samples/dbg-plugins/`). These plugins augment live process inspection with advanced capabilities such as heap structure analysis (`heapscan`), function-level execution tracing (`trace_func`), and automated API interception (`apihook`).

### Heap Analysis (`heapscan`)
The heap scanner plugin (`samples/dbg-plugins/heapscan.rb`) analyzes process memory mappings to identify allocator chunks, heap metadata structures, and cross-references (xrefs) between dynamically allocated blocks. 

The core logic is implemented in the `Metasm::Heap` class (`samples/dbg-plugins/heapscan/heapscan.rb`), which coordinates memory paging caches, chunk boundary lookup algorithms, and graph structural analysis:

- **`Heap#initialize`**: Binds to the debugger context, registers `:heap` tracking, and initializes chunk hashes and pointer size constraints (`samples/dbg-plugins/heapscan/heapscan.rb:18-31`).
- **`Heap#find_chunk`**: Performs a dichotomous search (`find_elem`) over sorted chunk keys to determine which allocated block encompasses a given memory address (`samples/dbg-plugins/heapscan/heapscan.rb:56-81`).
- **`Heap#find_linkedlists` & `Heap#find_arrays`**: Scans chunk memory contents for recurring pointer patterns matching singly/doubly linked lists or homogeneous arrays (`samples/dbg-plugins/heapscan/heapscan.rb:198-251`).
- **`GraphHeapWidget`**: A GUI subclass of `GraphViewWidget` (`samples/dbg-plugins/heapscan/graphheap.rb`) that renders heap chunk dependency graphs, allowing interactive type redefinition (`t`), field editing (`e`), and pointer traversal (`_follow pointer`).

### Function Execution Tracing (`trace_func`)
The `trace_func` plugin (`samples/dbg-plugins/trace_func.rb`) logs basic block execution sequences inside a target function without stepping into external subfunctions:
- **`trace_func(addr, oneshot)`**: Sets a breakpoint at the target address. When hit, it generates a unique trace identifier based on the normalized address, hit counter, and return address, then initiates basic block tracing (`samples/dbg-plugins/trace_func.rb:13-28`).
- **`trace_func_block(id)`**: Discovers basic blocks using `trace_get_block`, logging block additions and setting temporary single-step or end-of-block breakpoints (`samples/dbg-plugins/trace_func.rb:41-57`).
- **`trace_func_linkdasm`**: Dynamically updates basic block control-flow edges (`add_to_normal`, `add_to_subfuncret`) inside Metasm's disassembler database as execution branches are discovered at runtime (`samples/dbg-plugins/trace_func.rb:102-123`).

### API Hooking (`dbg-apihook.rb`)
The `ApiHook` framework (`samples/dbg-apihook.rb`) provides an object-oriented DSL for intercepting function calls in a debugged process:
- **`ApiHook#initialize`**: Resolves the target process via `Metasm::OS.current.find_process`, initializes hooks defined by the subclass `#setup` method, and enters `run_forever` (`samples/dbg-apihook.rb:32-46`).
- **`ApiHook#setup_hook`**: Resolves target symbols, exports, or module RVAs, and sets up a breakpoint (`bpx`) with pre- and post-execution callbacks (`samples/dbg-apihook.rb:48-90`).
- **Argument & Return Manipulation**: Methods like `read_arglist`, `patch_arg`, `read_ret`, `patch_ret`, and `finish` allow scripts to inspect registers and stack arguments, modify values on the fly, or bypass function execution entirely (`samples/dbg-apihook.rb:93-175`).

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Heap Scanner"] --> B["Heap Chunk Analysis"]
        C["Function Tracer"] --> D["Basic Block Traversal"]
        E["API Hooker"] --> F["Parameter Interception"]
    end

    subgraph "Code Entity Space"
        B --> G["Metasm::Heap samples/dbg-plugins/heapscan/heapscan.rb:8"]
        G --> H["Metasm::Gui::GraphHeapWidget samples/dbg-plugins/heapscan/graphheap.rb:8"]
        D --> I["trace_func samples/dbg-plugins/trace_func.rb:13"]
        I --> J["trace_func_block samples/dbg-plugins/trace_func.rb:41"]
        F --> K["ApiHook samples/dbg-apihook.rb:19"]
        K --> L["ApiHook#setup_hook samples/dbg-apihook.rb:48"]
    end
```

*Sources: [samples/dbg-plugins/heapscan.rb:52-103](), [samples/dbg-plugins/heapscan/heapscan.rb:18-31](), [samples/dbg-plugins/heapscan/graphheap.rb:8-46](), [samples/dbg-plugins/trace_func.rb:13-28](), [samples/dbg-apihook.rb:19-46]()*.

---

## 2. Terminal User Interface (`lindebug.rb`)

`lindebug.rb` (`samples/lindebug.rb`) provides a standalone Linux/x86 terminal-based debugger UI complete with ANSI color rendering, window layout management, and an interactive command prompt.

### Architecture of `LinDebug`
- **`Ansi` Module**: Encapsulates terminal escape sequences for cursor positioning (`set_cursor_pos`), color manipulation (`Ansi.color`), hlines, and raw TTY configuration (`set_term_canon`, raw keyboard input via `Ansi.getkey`) (`samples/lindebug.rb:12-87`).
- **`LinDebug#initialize`**: Registers debugger logging callbacks, initializes prompt history buffers, sets up command handlers, and traps window resize (`WINCH`) signals (`samples/lindebug.rb:129-148`).
- **`LinDebug#main_loop`**: Manages the screen initialization lifecycle (`init_screen`, `init_rs`), enters the inner display/input loop, and handles target exit exceptions (`Errno::ESRCH`) (`samples/lindebug.rb:154-170`).
- **`LinDebug#display_screen` & `optimize_screen`**: Diffs previous frame buffers against current screen lines to minimize terminal I/O latency, writing optimized string updates directly to `$stdout` (`samples/lindebug.rb:175-201`).
- **`LinDebug#updateregs`, `updatecode`, `updatedata`**: Renders register states (highlighting modified registers in cyan), disassembly code windows, and memory hex dumps based on active pointers (`@codeptr`, `@dataptr`) (`samples/lindebug.rb:208-258`).

```mermaid
graph TD
    subgraph "Natural Language Space"
        M["Terminal Debugger UI"] --> N["ANSI Terminal Control"]
        M --> O["Screen Buffer Optimization"]
        M --> P["Command & Register Loop"]
    end

    subgraph "Code Entity Space"
        N --> Q["Ansi module samples/lindebug.rb:12"]
        N --> R["Ansi.get_terminal_size samples/lindebug.rb:45"]
        O --> S["LinDebug#optimize_screen samples/lindebug.rb:175"]
        O --> T["LinDebug#display_screen samples/lindebug.rb:181"]
        P --> U["LinDebug#initialize samples/lindebug.rb:129"]
        P --> V["LinDebug#main_loop samples/lindebug.rb:154"]
        P --> W["LinDebug#updateregs samples/lindebug.rb:208"]
    end
```

*Sources: [samples/lindebug.rb:12-87](), [samples/lindebug.rb:129-258]()*.

---

## 3. Binary Unpacking and Tracing Samples (`dump_upx.rb`)

Metasm includes specialized analysis scripts for unpacking packed binaries and tracing execution streams. A prime example is `samples/dump_upx.rb`, which automates the unpacking of UPX-packed Windows PE executables.

### Execution Flow of `UPXUnpacker`
1. **File Loading & Stub Disassembly**: 
   `UPXUnpacker#initialize` decodes the target PE file, extracts its image base, and invokes `find_oep` (`samples/dump_upx.rb:24-34`).
2. **Original Entrypoint (OEP) Detection**:
   `UPXUnpacker#find_oep` performs a deep fast disassembly (`PE#disassemble_fast_deep`) of the UPX loader stub, searching for cross-section branch instructions where control transfers from a packed stub section into an unpacked memory segment (`samples/dump_upx.rb:47-68`).
3. **Process Spawning & Breakpoint Setup**:
   Spawns the target process via `OS.current.create_process`, sets a hardware execution breakpoint (`hwbp`) at the resolved OEP, and runs the process (`samples/dump_upx.rb:41-43`, `70-75`).
4. **Memory Dumping & PE Reconstruction**:
   When the breakpoint hits, `UPXUnpacker#breakpoint_callback` constructs a genuine `LoadedPE` memory dump using `LoadedPE.memdump`, marks all sections writable, strips relocation requirements to opt-out of ASLR, and writes the unpacked binary to disk (`samples/dump_upx.rb:77-95`).

```mermaid
sequenceDiagram
    participant Script as "UPXUnpacker samples/dump_upx.rb:19"
    participant PE as "PE.decode_file samples/dump_upx.rb:29"
    participant Dasm as "Disassembler samples/dump_upx.rb:48"
    participant Dbg as "Debugger samples/dump_upx.rb:41"
    participant Dump as "LoadedPE.memdump samples/dump_upx.rb:82"

    Script->>PE: Decode packed PE binary
    PE->>Dasm: Disassemble UPX loader stub
    Dasm-->>Script: Locate OEP cross-section branch
    Script->>Dbg: Create process & set HW breakpoint at OEP
    Dbg->>Script: Breakpoint hit at OEP
    Script->>Dump: Capture memory image & rebuild PE
    Dump-->>Script: Save unpacked executable to disk
```

*Sources: [samples/dump_upx.rb:19-96]().*

---

# Page: Graphical User Interface

# Graphical User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metasm/gui/dasm_main.rb](metasm/gui/dasm_main.rb)
- [metasm/gui/gtk.rb](metasm/gui/gtk.rb)
- [metasm/gui/win32.rb](metasm/gui/win32.rb)

</details>



## Purpose and Scope

The Metasm graphical user interface (GUI) layer provides a portable, cross-platform visualization and interaction suite built on top of the core disassembler and debugger subsystems. It abstracts native windowing toolkits (such as GTK, Win32, Qt, and X11) into a common widget hierarchy, enabling rich interactive exploration of binaries, control-flow graphs, live disassembly, and active processes. 

This page provides a high-level overview of the portable widget model, the disassembler frontend views, and the debugger interface. For deep technical details, see the respective child pages:
- [GUI Backends (GTK, Win32, Qt, X11)](#8.1)
- [Disassembler Views](#8.2) (including [Graph Layout Engine](#8.2.1))
- [Debugger GUI](#8.3)

---

## Architecture Overview

The GUI layer is organized around modular backend bindings and specialized widget containers. The core classes establish a uniform event handling and painting model (`DrawableWidget`), layout containers (`ContainerChoiceWidget`, `ContainerVBoxWidget`), and frontends tailored for reverse engineering (`DisasmWidget`) [metasm/gui/gtk.rb:71-150](), [metasm/gui/dasm_main.rb:29-61]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["GUI Backend Selection"] --> B["Portable Widget Abstraction"]
        B --> C["Disassembler Frontend"]
        B --> D["Debugger Frontend"]
    end
    subgraph "CodeEntitySpace"
        E["Metasm::Gui::Win32Gui"] --> G["Metasm::Gui::DrawableWidget"]
        F["Gtk3 / Gtk::Notebook"] --> G
        G --> H["Metasm::Gui::DisasmWidget"]
        H --> I["Metasm::Gui::AsmListingWidget"]
        H --> J["Metasm::Gui::GraphViewWidget"]
        H --> K["Metasm::Gui::CdecompListingWidget"]
    end
    A -.-> E
    A -.-> F
    B -.-> G
    C -.-> H
    H -.-> I
    H -.-> J
    H -.-> K
```
*Sources: [metasm/gui/gtk.rb:7-150](), [metasm/gui/win32.rb:10-12](), [metasm/gui/dasm_main.rb:29-61]()*

---

## Portable Widget Abstraction and Backends

Metasm implements a custom widget abstraction layer in `metasm/gui/gtk.rb` and companion backend files to decouple application logic from window toolkit APIs. The base class `DrawableWidget` inherits from toolkit drawing areas (e.g., `Gtk::DrawingArea`) and manages input events, text cursors (`@caret_x`, `@caret_y`), word highlighting (`@hl_word`), and color themes (`ColorTheme`) [metasm/gui/gtk.rb:150-216](), [metasm/gui/dasm_main.rb:18-25]().

Containers like `ContainerChoiceWidget` subclass notebook widgets to manage multiple sub-views, showing only a single active pane while tracking focus and view indexes [metasm/gui/gtk.rb:71-111](). Backend selection scripts load the appropriate native bindings (such as Win32 API wrappers or GTK3) dynamically.

For details, see [GUI Backends (GTK, Win32, Qt, X11)](#8.1).

```mermaid
graph TD
    subgraph "WidgetHierarchy"
        CW["ContainerChoiceWidget"] --> DW["DrawableWidget"]
        VB["ContainerVBoxWidget"] --> DW
        DW --> LW["AsmListingWidget"]
        DW --> GW["GraphViewWidget"]
        DW --> HW["HexWidget"]
    end
    Sources: [metasm/gui/gtk.rb:71-150](), [metasm/gui/dasm_main.rb:53-58]()
```
*Sources: [metasm/gui/gtk.rb:71-150](), [metasm/gui/dasm_main.rb:53-58()*

---

Anita and developers interact with disassembly databases through `DisasmWidget`, which coordinates background disassembler execution loops and synchronizes views.

## Disassembler Views

The primary disassembler frontend is encapsulated in `DisasmWidget` (defined in `metasm/gui/dasm_main.rb`), which acts as a container choice widget holding multiple specialized sub-views [metasm/gui/dasm_main.rb:28-61](). These views include text listings, control-flow graphs, decompiled C-like output, raw opcodes, hex dumps, and structure layouts.

```mermaid
graph TD
    subgraph "DisassemblerFrontend"
        DW["DisasmWidget"] --> AL["AsmListingWidget"]
        DW --> GV["GraphViewWidget"]
        DW --> CV["CdecompListingWidget"]
        DW --> AO["AsmOpcodeWidget"]
        DW --> HW["HexWidget"]
        DW --> CO["CoverageWidget"]
        DW --> CS["CStructWidget"]
    end
    Sources: [metasm/gui/dasm_main.rb:29-60]()
```
*Sources: [metasm/gui/dasm_main.rb:29-60()*

Background disassembly runs asynchronously via idle callbacks (`start_disassemble_bg`), periodically updating the GUI state without blocking the event loop [metasm/gui/dasm_main.rb:80-100](). Navigation history (`@pos_history`, `@pos_history_redo`) tracks cross-references and address jumps [metasm/gui/dasm_main.rb:43-44]().

For details, see [Disassembler Views](#8.2) and [Graph Layout Engine](#8.2.1).

---

## Debugger GUI

The debugger interface provides live process visualization and control capabilities. Built around the emulator and OS debug backends (such as `PTrace` or Win32 debugging APIs), the debugger GUI displays registers, memory, call stacks, and disassembly synchronization during single-stepping and breakpoint execution.

Widgets in this layer handle interactive register modification, expression evaluation, and command console input, integrating live execution loops with the portable event system.

For details, see [Debugger GUI](#8.3).

---

# Page: GUI Backends (GTK, Win32, Qt, X11)

# GUI Backends (GTK, Win32, Qt, X11)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metasm/gui.rb](metasm/gui.rb)
- [metasm/gui/dasm_main.rb](metasm/gui/dasm_main.rb)
- [metasm/gui/gtk.rb](metasm/gui/gtk.rb)
- [metasm/gui/qt.rb](metasm/gui/qt.rb)
- [metasm/gui/win32.rb](metasm/gui/win32.rb)
- [metasm/gui/x11.rb](metasm/gui/x11.rb)
- [samples/disassemble-gui.rb](samples/disassemble-gui.rb)
- [samples/disassemble.rb](samples/disassemble.rb)
- [samples/emudbg.rb](samples/emudbg.rb)
- [samples/hotfix_gtk_dbg.rb](samples/hotfix_gtk_dbg.rb)
- [samples/lindebug.rb](samples/lindebug.rb)

</details>



This section details Metasm's graphical user interface (GUI) framework architecture (`metasm/gui.rb`). The GUI subsystem provides portable windowing, drawing, container abstractions, dialog boxes, event loops, and color themes, allowing the disassembler (`DisasmWidget`) and debugger frontends to run across GTK3, Win32, Qt4, and X11 backends [metasm/gui.rb:1-13](), [metasm/gui/dasm_main.rb:28-67]().

---

### 1. Backend Selection and Initialization

Metasm dynamically resolves the active GUI backend at runtime. The bootstrap logic inspects the `METASM_GUI` environment variable. If unset, it queries the host operating system platform to determine whether to default to Win32 bindings or GTK3 [metasm/gui.rb:1-13]().

```mermaid
graph TD
    A["User Script / CLI"] -->|"Sets ENV['METASM_GUI'] or defaults"| B["metasm/gui.rb"]
    B --> C{"Platform Check"}
    C -->|"Windows (mswin/mingw/cygwin)"| D["metasm/gui/win32.rb"]
    C -->|"Unix / Default"| E["require 'gtk3'"]
    E -->|"Success"| F["metasm/gui/gtk.rb"]
    E -->|"LoadError"| G["Raise LoadError"]
    
    subgraph "Code Entity Space"
        B
        D
        F
    end
    
    subgraph "Natural Language Space"
        A
        C
        E
        G
    end
```
*Diagram 1: Backend selection and initialization flow bridging configuration parameters to specific backend files.*

**Sources:** `metasm/gui.rb:1-14](), [samples/disassemble-gui.rb:44-44]()`

---

### 2. DrawableWidget and Container Abstractions

To bridge disparate GUI toolkits, `metasm/gui/gtk.rb` and `metasm/gui/qt.rb` define a uniform set of abstract container and widget classes. These classes wrap toolkit-specific components while exposing a consistent interface to Metasm widgets like `DisasmWidget` [metasm/gui/gtk.rb:70-252](), [metasm/gui/qt.rb:105-185](), [metasm/gui/dasm_main.rb:28-67]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        CW["ContainerChoiceWidget"]
        VB["ContainerVBoxWidget"]
        DW["DrawableWidget"]
        GTK_NB["Gtk::Notebook / Qt::StackedWidget"]
        GTK_VB["Gtk::VBox / Qt::VBoxLayout"]
        GTK_DA["Gtk::DrawingArea / Qt::Widget"]
        
        CW -->|"GTK/Qt Subclass"| GTK_NB
        VB -->|"GTK/Qt Subclass"| GTK_VB
        DW -->|"GTK/Qt Subclass"| GTK_DA
    end
```
*Diagram 2: Abstract widget hierarchy mapping Metasm base widget classes to their concrete toolkit implementations.*

* **`ContainerChoiceWidget`**: Acts as a view switcher holding multiple child widgets, displaying only one at a time. It maps to `Gtk::Notebook` (with hidden tabs/borders) in GTK and `Qt::StackedWidget` in Qt [metasm/gui/gtk.rb:70-111](), [metasm/gui/qt.rb:105-140]().
* **`ContainerVBoxWidget`**: Manages vertical box layouts, supporting child resizing and packing adjustments [metasm/gui/gtk.rb:113-148](), [metasm/gui/qt.rb:142-154]().
* **`DrawableWidget`**: The core rendering surface for text listings, memory hex views, and flow graphs. It tracks cursor positions (`@caret_x`, `@caret_y`), highlighted words (`@hl_word`), and translates keypress events via platform-specific translation tables (`Keyboard_trad`) [metasm/gui/gtk.rb:150-252](), [metasm/gui/qt.rb:156-185]().

**Sources:** `metasm/gui/gtk.rb:70-252](), [metasm/gui/qt.rb:105-185]()`

---

### 3. Event Loops and Asynchronous Tasks

GUIs must remain responsive while background tasks—such as recursive disassembler traversal or emulation steps—execute. 

* **Background Disassembly**: `DisasmWidget` initiates a background worker using idle callbacks (`Gui.idle_add` / `Gui.main_iter`) to execute increments of `@dasm.disassemble_mainiter` [metasm/gui/dasm_main.rb:80-100]().
* **Error Protection**: The `Protect` module wraps event handlers in `rescue` blocks to catch runtime exceptions, log them to `stdout`, and throttle error message boxes to prevent flood loops during rapid UI interaction [metasm/gui/gtk.rb:12-23](), [metasm/gui/qt.rb:12-23]().

```ruby
# Example of background disassembler idle loop scheduling in DisasmWidget
Gui.idle_add {
  if run or not @entrypoints.empty? or not @dasm.addrs_todo.empty?
    protect { run = @dasm.disassemble_mainiter(@entrypoints) }
    gui_update_counter += 1
    if gui_update_counter > @gui_update_counter_max
      gui_update_counter = 0
      gui_update
    end
    true
  else
    gui_update
    false
  end
}
```

**Sources:** `metasm/gui/gtk.rb:12-23](), [metasm/gui/qt.rb:12-23](), [metasm/gui/dasm_main.rb:80-100]()`

---

### 4. Dialogs and Messaging (`Msgbox`)

The `Msgbox` module is mixed into window and widget containers to provide standard modal and non-modal dialog wrappers across backends [metasm/gui/gtk.rb:25-64](), [metasm/gui/qt.rb:25-103]().

| Method | Role | GTK Implementation | Qt Implementation |
| :--- | :--- | :--- | :--- |
| `messagebox(*a)` | Displays a non-modal message popup | `MessageBox.new(toplevel, *a)` [metasm/gui/gtk.rb:38-40]() | `Qt::MessageBox.new` [metasm/gui/qt.rb:30-38]() |
| `inputbox(*a)` | Prompts for user string input | `InputBox.new(...)` [metasm/gui/gtk.rb:44-46]() | `Qt::InputDialog.new` [metasm/gui/qt.rb:42-50]() |
| `openfile(*a)` | File open selection dialog | `OpenFile.new(...)` [metasm/gui/gtk.rb:50-52]() | `Qt::FileDialog.get_open_file_name(...)` [metasm/gui/qt.rb:56-63]() |
| `savefile(*a)` | File save selection dialog | `SaveFile.new(...)` [metasm/gui/gtk.rb:55-57]() | `Qt::FileDialog.get_save_file_name(...)` [metasm/gui/qt.rb:66-73]() |
| `listwindow(*a)` | Tabular data selection popup | `ListWindow.new(...)` [metasm/gui/gtk.rb:61-63]() | `Qt::TreeWidget.new` [metasm/gui/qt.rb:80-102]() |

**Sources:** `metasm/gui/gtk.rb:25-64](), [metasm/gui/qt.rb:25-103]()`

---

### 5. Color Themes and Rendering

UI element colorization is centralized via `DrawableWidget::ColorTheme` [metasm/gui/dasm_main.rb:18-26](). The theme maps semantic syntactic categories to palette symbols (which resolve through `BasicColor` definitions) [metasm/gui/gtk.rb:197-204]().

* **Semantic Categories**: `:comment`, `:label`, `:text`, `:instruction`, `:address`, `:caret`, `:background`, `:cursorline_bg`, `:hl_word_bg`, and various highlight background colors (`:red_bg`, `:green_bg`, `:blue_bg`, etc.) [metasm/gui/dasm_main.rb:19-25]().
* **Customization**: Modifications to `default_color_association` or `ColorTheme` must occur before the widget is first rendered (prior to `Gui.main`) [metasm/gui/gtk.rb:154-156](), [metasm/gui/qt.rb:160-162]().

**Sources:** `metasm/gui/gtk.rb:197-204](), [metasm/gui/dasm_main.rb:18-26]()`

---

# Page: Disassembler Views

# Disassembler Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metasm/gui/cstruct.rb](metasm/gui/cstruct.rb)
- [metasm/gui/dasm_coverage.rb](metasm/gui/dasm_coverage.rb)
- [metasm/gui/dasm_decomp.rb](metasm/gui/dasm_decomp.rb)
- [metasm/gui/dasm_graph.rb](metasm/gui/dasm_graph.rb)
- [metasm/gui/dasm_hex.rb](metasm/gui/dasm_hex.rb)
- [metasm/gui/dasm_listing.rb](metasm/gui/dasm_listing.rb)
- [metasm/gui/dasm_main.rb](metasm/gui/dasm_main.rb)
- [metasm/gui/dasm_opcodes.rb](metasm/gui/dasm_opcodes.rb)
- [metasm/gui/gtk.rb](metasm/gui/gtk.rb)
- [metasm/gui/win32.rb](metasm/gui/win32.rb)
- [tests/graph_layout.rb](tests/graph_layout.rb)

</details>



## Purpose and Scope
This page covers the graphical user interface components of Metasm's disassembler suite, centered around `DisasmWidget` [metasm/gui/dasm_main.rb:29()]. `DisasmWidget` acts as a multi-view container (`ContainerChoiceWidget`) [metasm/gui/dasm_main.rb:29(), metasm/gui/gtk.rb:71()] managing specialized visualization and editing sub-views (listing, graph, decompile, opcodes, hex, coverage, and cstruct). It also handles asynchronous background disassembly [metasm/gui/dasm_main.rb:80()], navigation history tracking [metasm/gui/dasm_main.rb:43()], and periodic UI synchronization (`gui_update`) [metasm/gui/dasm_main.rb:92()].

For details on the graph layout algorithms, arrow routing, and box/group models, see [Graph Layout Engine](#8.2.1).

---

## 1. DisasmWidget and Sub-View Architecture

`DisasmWidget` inherits from `ContainerChoiceWidget` and populates its view registry during initialization [metasm/gui/dasm_main.rb:38-61]. Each sub-view inspects or mutates the shared `Disassembler` instance (`@dasm`) [metasm/gui/dasm_main.rb:39()] and responds to keyboard/mouse events, cursor movements, and window focus changes.

```mermaid
graph TD
    A["DisasmWidget"] --> B["AsmListingWidget"]
    A --> C["GraphViewWidget"]
    A --> D["CdecompListingWidget"]
    A --> E["AsmOpcodeWidget"]
    A --> F["HexWidget"]
    A --> G["CoverageWidget"]
    A --> H["FuncGraphViewWidget"]
    A --> I["CStructWidget"]
```
*Figure: Sub-views registered under `DisasmWidget`.*

Sources: `metasm/gui/dasm_main.rb:29-67`, `metasm/gui/gtk.rb:71-111`

---

## 2. Overview of Sub-Views

Metasm provides multiple perspectives over the decoded binary state:

| View Name | Class | Purpose / Description |
| :--- | :--- | :--- |
| `:listing` | `AsmListingWidget` | Traditional linear assembly listing with instruction flow arrows, operands, comments, and label bindings [metasm/gui/dasm_listing.rb:8()]. |
| `:graph` | `GraphViewWidget` | Control-flow graph representation showing basic blocks and directed edges [metasm/gui/dasm_main.rb:54()]. |
| `:decompile` | `CdecompListingWidget` | C-style pseudo-code view generated by the decompiler pipeline, supporting variable renaming and type redefinition [metasm/gui/dasm_decomp.rb:8()]. |
| `:opcodes` | `AsmOpcodeWidget` | Raw opcode inspection and instruction-by-instruction decoder view [metasm/gui/dasm_opcodes.rb:8()]. |
| `:hex` | `HexWidget` | Hexadecimal byte editor and viewer supporting customizable data widths, endianness, and pending writes [metasm/gui/dasm_hex.rb:8()]. |
| `:coverage` | `CoverageWidget` | Compact visual map showing code versus data regions across executable sections [metasm/gui/dasm_coverage.rb:8()]. |
| `:cstruct` | `CStructWidget` | Structured memory explorer displaying C structures mapped onto memory addresses [metasm/gui/cstruct.rb:8()]. |

Sources: `metasm/gui/dasm_main.rb:53-60`, `metasm/gui/dasm_listing.rb:8-33`, `metasm/gui/dasm_decomp.rb:8-25`, `metasm/gui/dasm_hex.rb:8-47`, `metasm/gui/dasm_coverage.rb:8-24`, `metasm/gui/cstruct.rb:8-27`

---

## 3. Navigation History and Address Resolution

`DisasmWidget` tracks cursor movement and view transitions using `pos_history` and `pos_history_redo` arrays [metasm/gui/dasm_main.rb:33()]. When navigating to a new target via `focus_addr`, Metasm normalizes address expressions (handling symbol resolution, hexadecimal strings like `42h` or `0x42`, and decimal fallback checks) [metasm/gui/dasm_main.rb:144-168] before attempting to display the address across available views [metasm/gui/dasm_main.rb:175-206].

```mermaid
sequenceDiagram
    participant User
    participant DW as "DisasmWidget"
    participant View as "DrawableWidget"
    User->>DW: "focus_addr(addr)"
    DW->>DW: "normalize(addr)"
    DW->>View: "focus_addr(addr)"
    View-->>DW: "Success / Failure"
    alt Success
        DW->>DW: "Push old position to pos_history"
        DW->>DW: "Show view"
    else Failure
        DW->>User: "Display messagebox if not quiet"
    end
```
*Sequence: Address focus and history recording workflow.*

Sources: `metasm/gui/dasm_main.rb:111-206`

---

## 4. Background Disassembly and GUI Updates

Because disassembly of large binaries or complex control flows can be time-consuming, `DisasmWidget` initiates an asynchronous background worker (`start_disassemble_bg`) using idle callbacks (`Gui.idle_add`) [metasm/gui/dasm_main.rb:80-100]. 

```mermaid
graph TD
    A["start_disassemble_bg"] --> B["Gui.idle_add"]
    B --> C["dasm.disassemble_mainiter"]
    C --> D{"Work remaining?"}
    D -- Yes --> E["Increment gui_update_counter"]
    E --> F{"Counter > max?"}
    F -- Yes --> G["gui_update() & reset counter"]
    F -- No --> B
    D -- No --> G["gui_update() & terminate idle"]
```
*Flowchart: Asynchronous background disassembly loop and UI refresh cycles.*

Sources: `metasm/gui/dasm_main.rb:80-100`

---

# Page: Graph Layout Engine

# Graph Layout Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metasm/gui/cstruct.rb](metasm/gui/cstruct.rb)
- [metasm/gui/dasm_coverage.rb](metasm/gui/dasm_coverage.rb)
- [metasm/gui/dasm_decomp.rb](metasm/gui/dasm_decomp.rb)
- [metasm/gui/dasm_graph.rb](metasm/gui/dasm_graph.rb)
- [metasm/gui/dasm_hex.rb](metasm/gui/dasm_hex.rb)
- [metasm/gui/dasm_listing.rb](metasm/gui/dasm_listing.rb)
- [metasm/gui/dasm_opcodes.rb](metasm/gui/dasm_opcodes.rb)
- [tests/graph_layout.rb](tests/graph_layout.rb)

</details>



## Purpose and Scope
The Graph Layout Engine provides automated box arrangement, hierarchical ordering (`order_graph`, `make_tree`), structural pattern recognition, and edge routing for control-flow graphs within Metasm's graphical user interface subsystems (such as the disassembler graph views). It operates on a graph-box-group abstraction, transforming abstract control-flow edges into cleanly formatted 2D coordinates with minimal edge crossings and non-overlapping arrow routing.

Sources: `metasm/gui/dasm_graph.rb:1-63`, `tests/graph_layout.rb:7-32`

---

## 1. Graph, Box, and Group Model

The layout engine is anchored around two primary classes defined in `Metasm::Gui`: `Graph` and its nested inner class `Box`. A `Graph` instance manages collections of nodes, root entry points (`@root_addrs`), and viewport scaling. Each `Box` encapsulates a layout entity—which can represent an individual basic block, an instruction set, or an aggregated sub-graph cluster.

```mermaid
graph TD
  MetasmGuiGraph[""Metasm::Gui::Graph""] --> BoxArray[""@box (Array of Box)""]
  MetasmGuiGraph --> BoxIdMap[""@box_id (Hash mapping ID to Box)""]
  BoxArray --> MetasmGuiGraphBox[""Metasm::Gui::Graph::Box""]
  MetasmGuiGraphBox --> Coords[""@x, @y, @w, @h (Dimensions)""]
  MetasmGuiGraphBox --> Edges[""@to, @from (Linked Box arrays)""]
  MetasmGuiGraphBox --> Content[""@content (Instructions / Sub-nodes)""]
```
Sources: `metasm/gui/dasm_graph.rb:8-63`

A `Box` tracks its spatial bounding box via attributes `@x`, `@y`, `@w`, and `@h`, alongside explicit adjacency lists (`@to` and `@from`). The `Graph#link_boxes` method establishes directed connections between boxes by ID, ensuring bidirectional synchronization of `@to` and `@from` arrays:

```ruby
# Example conceptual initialization and linking
g = Metasm::Gui::Graph.new(:cfg)
b1 = g.new_box(:block_a, content)
b2 = g.new_box(:block_b, content)
g.link_boxes(:block_a, :block_b)
```
Sources: `metasm/gui/dasm_graph.rb:25-54`

Sources: `metasm/gui/dasm_graph.rb:8-63`

---

## 2. Pattern Layout Passes

To organize complex control-flow graphs without relying on external layout tools like Graphviz, Metasm implements programmatic pattern-matching layout passes. These passes inspect local topological patterns among groups of boxes and apply geometric transformations.

```mermaid
graph TD
  PatternPasses[""Pattern Layout Engine""] --> ColPass[""Metasm::Gui::Graph#pattern_layout_col""]
  PatternPasses --> LinePass[""Metasm::Gui::Graph#pattern_layout_line""]
  ColPass --> MatchCol[""Identify linear chains a -> b -> c""]
  ColPass --> MergeCol[""Collapse into single composite Box""]
  LinePass --> MatchLine[""Identify parallel branches a -> [b, c, d] -> e""]
  LinePass --> Margin[""Metasm::Gui::Graph#group_remove_hz_margin""]
```
Sources: `metasm/gui/dasm_graph.rb:65-218`

### Column Layout Pass (`pattern_layout_col`)
The `pattern_layout_col` method searches for linear sequences of nodes where a node has a single outgoing edge to a node with a single incoming edge (`a -> b -> c -> d`). 
1. It identifies the head of the sequence.
2. It gathers the full linear array (`ar`).
3. It recenters intermediate child boxes relative to their targets by computing horizontal offsets (`dx1`, `dx2`).
4. It compresses the sequence into a unified replacement `Box`, updating incoming and outgoing xref references across the broader graph.

Sources: `metasm/gui/dasm_graph.rb:65-128`

### Line Layout Pass (`pattern_layout_line`)
The `pattern_layout_line` pass targets divergent parallel structures (`a -> [b, c, d] -> e`). 
1. It locates fork/join line patterns.
2. It invokes `group_remove_hz_margin` to strip unnecessary horizontal padding from individual group boxes.
3. It distributes sibling boxes horizontally while adjusting vertical alignment according to incoming/outgoing edge constraints.
4. It checks for overlapping vertical bounding boxes between adjacent elements and shifts them to prevent arrow collisions.

Sources: `metasm/gui/dasm_graph.rb:129-218`

Sources: `metasm/gui/dasm_graph.rb:65-218`

---

## 3. Arrow Routing and Rendering

Once boxes and groups are positioned via layout passes, edges (arrows) must be routed between them. While high-level graph views delegate detailed rendering to widget backends, edge routing relies on slot allocation strategies to prevent visual clutter.

Similar to the listing view's side-channel arrow allocator (`AsmListingWidget#paint_arrows`), graph and listing renderers divide routing channels into distinct coordinate slots.

```mermaid
graph TD
  ArrowRouting[""Arrow Routing Subsystem""] --> SlotAlloc[""Slot Allocation Map""]
  SlotAlloc --> FindFree[""Find non-overlapping vertical/horizontal offset slot""]
  SlotAlloc --> ColAssign[""Assign color (:arrow_dn, :arrow_up, :arrow_hl)""]
  ColAssign --> RenderEdges[""Draw routed paths avoiding box bodies""]
```
Sources: `metasm/gui/dasm_listing.rb:160-218`, `metasm/gui/dasm_graph.rb:1-63`

The slot allocator scans active vertical spans (`[y1, y2]`) and assigns an integer offset slot index (`off`), ensuring that overlapping jump targets (such as loops, conditional branches, and function returns) maintain distinct routing lanes. Highlighted arrows (`:arrow_hl`) are rendered last to ensure they appear on top of standard flow lines.

Sources: `metasm/gui/dasm_listing.rb:160-218`

---

# Page: Debugger GUI

# Debugger GUI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metasm/gui/dasm_main.rb](metasm/gui/dasm_main.rb)
- [metasm/gui/debug.rb](metasm/gui/debug.rb)
- [metasm/gui/gtk.rb](metasm/gui/gtk.rb)
- [metasm/gui/win32.rb](metasm/gui/win32.rb)
- [metasm/os/linux.rb](metasm/os/linux.rb)
- [metasm/os/main.rb](metasm/os/main.rb)
- [metasm/os/windows.rb](metasm/os/windows.rb)

</details>



## Purpose and Scope

The Debugger GUI subsystem (`metasm/gui/debug.rb`) provides an interactive graphical interface for live and emulated process debugging. It integrates a central debugger backend (`Metasm::Debugger`) with specialized widgets for register inspection and modification, disassembly listings, memory dumps, a command-line console, and asynchronous execution control loops driven by GUI event idle handlers.

Sources: `metasm/gui/debug.rb:1-54`()

---

## 1. DbgWidget Architecture and Component Layout

`DbgWidget` serves as the primary container for the debugging workspace. It inherits from `ContainerVBoxWidget` and manages a collection of child widgets tailored for low-level analysis.

When initialized with a debugger instance (`@dbg`), `DbgWidget` instantiates:
- A register viewer and editor: `DbgRegWidget` [metasm/gui/debug.rb:22]()
- A memory dump view: `DisasmWidget` configured for hexadecimal memory inspection [metasm/gui/debug.rb:23]()
- A code disassembly view: `DisasmWidget` configured for instruction analysis anchored at the program counter (`@dbg.pc`) [metasm/gui/debug.rb:24]()
- An interactive command console: `DbgConsoleWidget` [metasm/gui/debug.rb:25]()

```mermaid
title "DbgWidget Component Hierarchy"
graph TD
    DbgWidget["DbgWidget (ContainerVBoxWidget)"] --> DbgRegWidget["DbgRegWidget"]
    DbgWidget --> MemView["DisasmWidget (Memory / Hex)"]
    DbgWidget --> CodeView["DisasmWidget (Code / Disassembly)"]
    DbgWidget --> DbgConsoleWidget["DbgConsoleWidget"]
    
    DbgWidget -.-> DbgRef["Metasm::Debugger"]
    CodeView -.-> DasmRef["Metasm::Disassembler"]
```
Sources: `metasm/gui/debug.rb:12-53`()

`DbgWidget` establishes watchpoints (`@watchpoint`) mapping views to tracked expressions (such as `@dbg.register_pc` for the code view) [metasm/gui/debug.rb:47](). When thread contexts shift or execution halts, `swapin_tid` and `swapin_pid` synchronize child views by updating disassembler states and refocusing windows on updated expressions [metasm/gui/debug.rb:55-71]().

Sources: `metasm/gui/debug.rb:47-71`()

---

## 2. Register Editing via DbgRegWidget

`DbgRegWidget` inherits from `DrawableWidget` and is responsible for rendering processor register states retrieved from the `Debugger` backend [metasm/gui/debug.rb:238-240](). 

- **Display**: It queries the current thread register set from `@dbg` and formats register names and values.
- **Editing**: Users can select and modify register values interactively. Input changes are translated and committed directly to the target thread context via the underlying debugger API.
- **Context Synchronization**: `DbgRegWidget` responds to thread swapping (`swapin_tid`) to refresh displayed values when switching between threads in multithreaded debugging scenarios [metasm/gui/debug.rb:56]().

```mermaid
title "Register State Flow"
graph LR
    Debugger["Metasm::Debugger"] -->|get_regs| DbgRegWidget["DbgRegWidget"]
    DbgRegWidget -->|render| DrawableWidget["DrawableWidget (GUI)"]
    User["User Input"] -->|edit_value| DbgRegWidget
    DbgRegWidget -->|set_regs| Debugger
```
Sources: `metasm/gui/debug.rb:56-56`, `metasm/gui/debug.rb:238-240`()

Sources: `metasm/gui/debug.rb:56`, `metasm/gui/debug.rb:238-240`()

---

## 3. Command Language and Console Integration

`DbgConsoleWidget` provides a command-line interface embedded within the debugger GUI layout [metasm/gui/debug.rb:25](). 

- **Command Parsing**: It accepts expression strings, evaluates them using the debugger's context (`@console.parse_expr`), and executes debugging commands (such as breakpoint manipulation, memory inspection, and expression evaluation) [metasm/gui/debug.rb:202]().
- **Focus Integration**: Pressing the `.` key from the main debugger view shifts input focus directly to the console widget [metasm/gui/debug.rb:80]().
- **Logging**: Console output and execution logs are appended dynamically via methods like `add_log` [metasm/gui/debug.rb:211]().

Sources: `metasm/gui/debug.rb:25`, `metasm/gui/debug.rb:80`, `metasm/gui/debug.rb:202-211`()

---

## 4. Run/Step Execution Loop and Idle Integration

Execution control methods (`dbg_continue`, `dbg_singlestep`, `dbg_stepover`, `dbg_stepout`) wrap target execution primitives using the `wrap_run` helper method [metasm/gui/debug.rb:134-144]().

```mermaid
title "Debugger Execution and Idle Loop"
graph TD
    UserAction["User Keypress (F5/F10/F11)"] --> wrap_run["wrap_run"]
    wrap_run --> pre_dbg_run["pre_dbg_run"]
    wrap_run --> DbgAction["@dbg.continue / singlestep / stepover"]
    wrap_run --> post_dbg_run["post_dbg_run"]
    post_dbg_run --> IdleAdd["Gui.idle_add"]
    IdleAdd --> CheckTarget["@dbg.check_target"]
    CheckTarget -->|State == :running| Sleep["sleep 0.01 / Redraw"]
    CheckTarget -->|State == :stopped| Invalidate["@dbg.dasm_invalidate"]
    Invalidate --> UpdateViews["Refresh Views & Redraw"]
```
Sources: `metasm/gui/debug.rb:106-144`()

### Implementation Details of `post_dbg_run`
When an execution step or continue command is issued, `post_dbg_run` registers an idle callback via `Gui.idle_add` [metasm/gui/debug.rb:109](). 
1. It repeatedly invokes `@dbg.check_target` to poll the status of the debuggee process without blocking the GTK/GUI main event loop [metasm/gui/debug.rb:111]().
2. While the target remains `:running`, it performs lightweight throttling (`sleep 0.01`) and conditional rendering updates [metasm/gui/debug.rb:113-116]().
3. Once the target halts (hits a breakpoint, receives a signal, or finishes a step):
   - The idle loop terminates (`false` is returned) [metasm/gui/debug.rb:129]().
   - Disassembler caches are invalidated (`@dbg.dasm_invalidate`) [metasm/gui/debug.rb:119]().
   - Disassembly is ensured at the new program counter (`@dbg.pc`) [metasm/gui/debug.rb:122]().
   - Watchpoints and registers are updated, followed by a full widget redraw (`redraw`) [metasm/gui/debug.rb:123-128]().

Sources: `metasm/gui/debug.rb:106-132`()

---

# Page: Native Code Loading (DynLdr) and Ruby JIT

# Native Code Loading (DynLdr) and Ruby JIT

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metasm/dynldr.rb](metasm/dynldr.rb)
- [misc/objscan.rb](misc/objscan.rb)
- [samples/dynamic_ruby.rb](samples/dynamic_ruby.rb)
- [samples/metasm-shell.rb](samples/metasm-shell.rb)
- [tests/dynldr.rb](tests/dynldr.rb)

</details>



Metasm provides robust runtime native interop and dynamic Ruby compilation tools that allow Ruby scripts to interact directly with native libraries, compile C or assembly snippets on the fly, allocate executable memory, and inspect or modify the internal structures of the Ruby interpreter [metasm/dynldr.rb:6-8](), [samples/dynamic_ruby.rb:6-8](). 

This page serves as a high-level overview of these features. For comprehensive technical details, consult the following child pages:
- [DynLdr](#9.1)
- [Ruby AST Compilation (dynamic_ruby)](#9.2)

---

## 9.1 DynLdr Overview

`Metasm::DynLdr` is a pure-Ruby mechanism that bootstraps native interactions, allowing users to load shared libraries, resolve symbols via OS linkers or the Process Environment Block (PEB), invoke native functions using custom ABIs, register callbacks, and manage memory protection flags [metasm/dynldr.rb:10-11](), [tests/dynldr.rb:12-52](). 

`DynLdr` exposes helper methods such as `new_api_c` to bind external functions, `new_func_c` to compile inline C source code into executable stubs, and `new_func_asm` for inline assembly integration [tests/dynldr.rb:12-40](). It also handles memory allocation and permission manipulation (`memory_perm`) required for dynamic code execution [samples/dynamic_ruby.rb:57-57]().

```mermaid
graph TD
    sub5[""Natural Language Space""]
    sub6[""Code Entity Space""]
    
    NL_DynLdr[""Dynamic Native Loader""] --> Code_DynLdr[""Metasm::DynLdr""]
    NL_CBinding[""Bind External C API""] --> Code_NewApiC[""DynLdr.new_api_c""]
    NL_InlineC[""Compile Inline C Code""] --> Code_NewFuncC[""DynLdr.new_func_c""]
    NL_Callback[""Register Callback Stub""] --> Code_CbAlloc[""DynLdr.callback_alloc_c""]

    Code_DynLdr --> Code_NewApiC
    Code_DynLdr --> Code_NewFuncC
    Code_DynLdr --> Code_CbAlloc

    style sub5 fill:none,stroke:none
    style sub6 fill:none,stroke:none
```
Sources: `metasm/dynldr.rb:10-15](), [tests/dynldr.rb:12-52]()`

For deep technical details on binary module bootstrapping, raw invocation ABIs, and symbol resolution, see [DynLdr](#9.1).

Sources: `[metasm/dynldr.rb:10-15](), [tests/dynldr.rb:12-52]()`

---

## 9.2 Ruby AST Compilation (Dynamic Ruby)

The `Metasm::RubyHack` class (extending `DynLdr`) hooks directly into the Ruby interpreter to inspect its internal Abstract Syntax Tree (AST), extract method definitions, and dynamically replace or compile method implementations using raw machine code [samples/dynamic_ruby.rb:14-16](). 

By leveraging memory writing primitives and custom binary bindings (`set_method_binary`), `RubyHack` enables experimental Ruby-to-native JIT compilation where Ruby method bodies are replaced by optimized shellcodes or compiled C routines [samples/dynamic_ruby.rb:56-85](). Additionally, utilities like `objscan.rb` provide graph-walking capabilities to scan object attributes and locate nodes within complex object structures [misc/objscan.rb:9-40]().

```mermaid
graph TD
    sub7[""Natural Language Space""]
    sub8[""Code Entity Space""]

    NL_RubyHack[""Ruby Interpreter Hacking""] --> Code_RubyHack[""Metasm::RubyHack""]
    NL_AstInspect[""Read Method AST""] --> Code_ReadAst[""RubyHack.read_method_ast""]
    NL_JitMethod[""Compile and Bind Method""] --> Code_SetBin[""RubyHack.set_method_binary""]
    NL_ObjScan[""Object Graph Scanner""] --> Code_ObjScan[""Object#scan_for""]

    Code_RubyHack --> Code_ReadAst
    Code_RubyHack --> Code_SetBin
    Code_RubyHack --> Code_ObjScan

    style sub7 fill:none,stroke:none
    style sub8 fill:none,stroke:none
```
Sources: `[samples/dynamic_ruby.rb:14-95](), [misc/objscan.rb:9-40]()`

For deep technical details on RubyHack AST node structures, live compilation translation pipelines, and extension generation, see [Ruby AST Compilation (dynamic_ruby)](#9.2).

Sources: `[samples/dynamic_ruby.rb:14-95](), [misc/objscan.rb:9-40]()`

---

# Page: DynLdr

# DynLdr

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metasm/dynldr.rb](metasm/dynldr.rb)
- [misc/objscan.rb](misc/objscan.rb)
- [samples/dynamic_ruby.rb](samples/dynamic_ruby.rb)
- [samples/metasm-shell.rb](samples/metasm-shell.rb)
- [tests/dynldr.rb](tests/dynldr.rb)

</details>



## Purpose and Scope

`Metasm::DynLdr` provides runtime native code interop, binary module bootstrapping, and dynamic foreign function interface (FFI) capabilities without relying on external gems like `dl` or `ffi`. It enables the dynamic loading of shared libraries, runtime C source compilation, inline assembly injection, memory allocation/protection manipulation, symbol resolution (including PEB/OS symbol lookup), and callbacks from native code into Ruby blocks [metasm/dynldr.rb:6-12](), [tests/dynldr.rb:9-52]().

Sources: [metasm/dynldr.rb:1-12](), [tests/dynldr.rb:9-52]()

---

## Architecture and Ruby C Internals

`DynLdr` maintains compatibility across multiple Ruby interpreter versions (Ruby 1.8, 1.9, 2.x, 3.x) by defining internal Ruby C structures (`rb_string_t`, `rb_array_t`) and version-specific macros for type checking (`TYPE`), string pointer extraction (`STR_PTR`), string length (`STR_LEN`), and array access (`ARY_PTR`, `ARY_LEN`) [metasm/dynldr.rb:13-116]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["DynLdrModule"]
        B["OSLibraryLoader"]
        C["SymbolResolver"]
    end
    subgraph "CodeEntitySpace"
        D["Metasm::DynLdr" --> E["ruby_h"]]
        F["os_load_lib" --> G["LoadLibraryA"]]
        F --> H["dlopen"]
        I["os_load_sym" --> J["GetProcAddress"]]
        I --> K["dlsym"]
        L["sym_addr" --> I]
    end
    A --> D
    B --> F
    C --> I
```
Sources: [metasm/dynldr.rb:13-142](), [metasm/dynldr.rb:213-226]()

---

## API Binding and Code Compilation Methods (`new_api_c`, `new_func_c`, `new_func_asm`)

`DynLdr` provides high-level class methods to instantly compile and bind native functions into Ruby at runtime:

- `new_api_c`: Parses a C function prototype and binds an existing exported symbol from loaded libraries or system DLLs/shared objects directly as a singleton method on `DynLdr` [tests/dynldr.rb:12-17]().
- `new_func_c`: Takes C source code defining helper functions, global variables (`.data`), and string constants (`.rodata`), compiles them into executable machine code, and yields or executes them [tests/dynldr.rb:19-32]().
- `new_func_asm`: Assembles raw instruction sequences for target architectures (e.g., IA32/x86_64) into executable memory with custom calling conventions and executes them [tests/dynldr.rb:34-40]().

| Method | Purpose | Input Format | Code Reference |
| :--- | :--- | :--- | :--- |
| `new_api_c` | Bind external symbols | C Function Prototype (String) | [tests/dynldr.rb:12-17]() |
| `new_func_c` | Compile C snippets | C Source Code (String) | [tests/dynldr.rb:19-32]() |
| `new_func_asm` | Inject inline assembly | Assembly Source / Opcodes | [tests/dynldr.rb:34-40]() |

Sources: [tests/dynldr.rb:12-40]()

---

## Memory Management, Protection, and Raw ABIs

`DynLdr` provides low-level primitives to inspect, read, write, and change permissions on arbitrary memory addresses [metasm/dynldr.rb:158-192]().

- `memory_read(addr, len)`: Copies raw bytes from memory into a Ruby String [metasm/dynldr.rb:158-161]().
- `memory_read_int(addr)`: Reads a native-width integer (pointer size) from an address [metasm/dynldr.rb:163-166]().
- `memory_write(addr, val)`: Writes a Ruby String into target memory [metasm/dynldr.rb:168-179]().
- `memory_write_int(addr, val)`: Writes an integer value to a pointer address [metasm/dynldr.rb:181-185]().
- `memory_perm(addr, len, perm)`: Adjusts memory protection flags (e.g., `'rwx'`) [samples/dynamic_ruby.rb:56-59]().

Sources: [metasm/dynldr.rb:158-192](), [samples/dynamic_ruby.rb:56-59]()

---

## Callbacks

`DynLdr` supports callback allocation via `callback_alloc_c`, allowing native functions (invoked via `new_func_c` or imported APIs) to call back into Ruby blocks seamlessly [tests/dynldr.rb:43-52]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["RubyBlock"]
        B["NativeFunction"]
    end
    subgraph "CodeEntitySpace"
        C["callback_alloc_c" --> D["callback_handler"]]
        E["blop" --> F["fp_invocation"]]
        D --> E
    end
    A --> C
    B --> E
```
Sources: [metasm/dynldr.rb:144-146](), [tests/dynldr.rb:43-52]()

---

## Advanced Metaprogramming and Ruby Interpreter Hacks (`RubyHack`)

`samples/dynamic_ruby.rb` subclasses `DynLdr` into `RubyHack`, demonstrating deep runtime manipulation of the Ruby interpreter [samples/dynamic_ruby.rb:11-15](). It accesses internal parser AST nodes (`struct node`), reads method ASTs directly from memory pointers, and replaces method implementations with raw native binaries or shellcodes [samples/dynamic_ruby.rb:16-90]().

- `set_method_binary(klass, methodname, raw)`: Overrides a class method's implementation with raw machine code or an `EncodedData` buffer after resolving external relocations [samples/dynamic_ruby.rb:74-85]().
- `read_method_ast(klass, meth)`: Walks the Ruby interpreter's internal AST nodes (`NODETYPE` table) for a given method [samples/dynamic_ruby.rb:92-190]().

Sources: [samples/dynamic_ruby.rb:11-190]()

---

# Page: Ruby AST Compilation (dynamic_ruby)

# Ruby AST Compilation (dynamic_ruby)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metasm/dynldr.rb](metasm/dynldr.rb)
- [misc/objscan.rb](misc/objscan.rb)
- [samples/dynamic_ruby.rb](samples/dynamic_ruby.rb)
- [samples/metasm-shell.rb](samples/metasm-shell.rb)
- [tests/dynldr.rb](tests/dynldr.rb)

</details>



## Purpose and Scope
This page covers Metasm's runtime Ruby integration, AST introspection, and dynamic code generation subsystem. Built on top of the native dynamic loader (`metasm/dynldr.rb`) [metasm/dynldr.rb:1-12](), the `RubyHack` framework (`samples/dynamic_ruby.rb`) enables direct inspection of the Ruby interpreter's parser AST, raw memory manipulation, and the dynamic replacement of Ruby method implementations with compiled native machine code or shellcodes [samples/dynamic_ruby.rb:6-8](). Additionally, this page details the object graph scanning utility (`misc/objscan.rb`) [misc/objscan.rb:1-8] used to trace and locate ruby objects in memory.

---

## 1. Ruby Interpreter Introspection (`RubyHack`)

The `Metasm::RubyHack` class inherits from `Metasm::DynLdr` to gain low-level access to the running Ruby interpreter's memory space [samples/dynamic_ruby.rb:14-15](). It defines internal C structures corresponding to the interpreter's internal AST node representation across different Ruby versions (`struct node`) [samples/dynamic_ruby.rb:17-27]().

The parser nodes are mapped to a declarative list of symbol names via the `NODETYPE` array, which includes expression types, control flow structures, and assignments (`:method`, `:scope`, `:call`, `:if`, `:lasgn`, etc.) [samples/dynamic_ruby.rb:28-50]().

```mermaid
graph TD
  sub5[""Metasm::DynLdr""] --> |"inherits"| sub6[""Metasm::RubyHack""]
  sub6 --> |"defines"| sub1[""RUBY_INTERN_NODE""]
  sub6 --> |"maps"| sub2[""NODETYPE""]
  sub6 --> |"reads"| sub3[""read_node()""]
  sub6 --> |"modifies"| sub4[""set_method_binary()""]

  style sub5 fill:#fff,stroke:#000,stroke-width:2px
  style sub6 fill:#fff,stroke:#000,stroke-width:2px
  style sub1 fill:#fff,stroke:#000,stroke-width:2px
  style sub2 fill:#fff,stroke:#000,stroke-width:2px
  style sub3 fill:#fff,stroke:#000,stroke-width:2px
  style sub4 fill:#fff,stroke:#000,stroke-width:2px
```
*Sources: [metasm/dynldr.rb:10-12](), [samples/dynamic_ruby.rb:14-50]()*

Sources: [metasm/dynldr.rb:10-12](), [samples/dynamic_ruby.rb:14-50]()

---

## 2. AST Traversal and Code Injection

`RubyHack` reads AST nodes directly from interpreter pointers using `read_node(ptr, cur)` [samples/dynamic_ruby.rb:101-190](). It inspects node flags to extract the node type via `nd_type(n)` bit shifts [samples/dynamic_ruby.rb:25-27]() and reads child pointers (`v1`, `v2`, `v3`) corresponding to specific AST structures such as blocks, variable assignments, and binary calls [samples/dynamic_ruby.rb:105-137]().

To replace or inject native code into a Ruby class method, `set_method_binary` permits raw shellcodes or Metasm `EncodedData` buffers to be bound directly to a method slot [samples/dynamic_ruby.rb:74-85]().

```mermaid
graph TD
  sub1[""read_method_ast()""] --> |"fetches pointer"| sub2[""get_method_node_ptr()""]
  sub2 --> |"traverses memory"| sub3[""read_node()""]
  sub3 --> |"decodes type"| sub4[""NODETYPE""]
  sub5[""set_method_binary()""] --> |"handles relocations"| sub6[""EncodedData""]
  sub5 --> |"sets permissions"| sub7[""memory_perm()""]
  sub7 --> |"defines method"| sub8[""rb_define_method()""]

  style sub1 fill:#fff,stroke:#000,stroke-width:2px
  style sub2 fill:#fff,stroke:#000,stroke-width:2px
  style sub3 fill:#fff,stroke:#000,stroke-width:2px
  style sub4 fill:#fff,stroke:#000,stroke-width:2px
  style sub5 fill:#fff,stroke:#000,stroke-width:2px
  style sub6 fill:#fff,stroke:#000,stroke-width:2px
  style sub7 fill:#fff,stroke:#000,stroke-width:2px
  style sub8 fill:#fff,stroke:#000,stroke-width:2px
```
*Sources: [samples/dynamic_ruby.rb:56-85](), [samples/dynamic_ruby.rb:92-104]()

Sources: [samples/dynamic_ruby.rb:56-85](), [samples/dynamic_ruby.rb:92-104]()

---

## 3. Object Graph Scanning (`objscan.rb`)

The `misc/objscan.rb` utility script extends Ruby's core `Object` class to support recursive inspection and pattern-matching across object attributes, instance variables, arrays, and hashes [misc/objscan.rb:9-40]().

- `Object#scan_iter`: Yields child elements depending on whether the receiver is an `Array`, `Hash`, or general object with `instance_variables` [misc/objscan.rb:10-19]().
- `Object#scan_for`: Recursively traverses the object graph to locate specified target objects and prints the accessor path required to reach them [misc/objscan.rb:21-40]().

| Method | Receiver Type | Traversal Strategy |
| :--- | :--- | :--- |
| `scan_iter` | `Array` | Iterates over indices using `length.times` [misc/objscan.rb:12-13]() |
| `scan_iter` | `Hash` | Iterates over key-value pairs (`each`) [misc/objscan.rb:14-15]() |
| `scan_iter` | `Object` | Iterates over `instance_variables` via reflection [misc/objscan.rb:16-18]() |
| `scan_for` | `Object` | Tracks visited `object_id`s to prevent circular references while searching [misc/objscan.rb:22-38]() |

Sources: [misc/objscan.rb:9-40]()

---

# Page: Tooling, Samples and Tests

# Tooling, Samples and Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BUGS](BUGS)
- [INSTALL](INSTALL)
- [TODO](TODO)
- [samples/bindiff.rb](samples/bindiff.rb)
- [tests/all.rb](tests/all.rb)
- [tests/expression.rb](tests/expression.rb)

</details>



This page provides a high-level overview of the testing infrastructure, standalone utility scripts, IDA Pro integration, binary diffing capabilities, and interactive sample programs provided by Metasm under the `tests/`, `misc/`, and `samples/` directories. These components allow developers to validate core functionality, inspect binaries, bridge external debuggers and decompilers, and rapidly prototype assembly or analysis tasks.

---

## 10.1. Test Suite

The Metasm test suite is structured around automated unit tests located in the `tests/` directory, managed via a central runner script `tests/all.rb`. The test runner automatically requires and executes all test files matching `tests/*.rb` [tests/all.rb:7-9] covering disparate architectural backends, parsing logic, and core data structures.

Individual test files validate specific subsystems, such as symbolic expression manipulation [tests/expression.rb:10-57], architecture-specific code generation, serialization, and preprocessor parsing. 

For details and per-area test documentation, see [Test Suite](#10.1).

**Diagram: Test Suite Execution Flow**
```mermaid
graph TD
  A["tests/all.rb"] --> B["tests/expression.rb"]
  A --> C["tests/encodeddata.rb"]
  A --> D["tests/ia32.rb"]
  A --> E["tests/x86_64.rb"]
  A --> F["tests/dasm.rb"]
```
Sources: [tests/all.rb:7-8](), [tests/expression.rb:10-57]()

---

## 10.2. Utility Scripts (`misc/`)

The `misc/` directory houses a collection of standalone utility and diagnostic scripts designed for daily reverse engineering and development tasks. These scripts leverage Metasm's core disassembly, parsing, and data manipulation primitives to implement specialized tools without requiring full GUI environments.

Available tools include hex dump and diff utilities (`hexdump`, `hexdiff`), object file comparison (`objdiff`), pattern scanners (`objscan`), source linters (`lint`), bottleneck profiling, binary format parsers (`pdfparse`, `unpickle`, `tcp_proxy_hex`), OpenRISC parsing modules, and documentation generators (`txt2html`).

For details, see [Utility Scripts (misc/)](#10.2).

Sources: `TODO` [TODO:1-112]()

---

## 10.3. IDA Integration and Binary Diffing

Metasm provides interoperability bridges with external tools like IDA Pro and implements structural comparison algorithms. The `samples/ida/` directory contains client-server bridge scripts (`idaclient.rb` and `idaremote.py`) that permit remote scripting and database synchronization between Metasm and IDA Pro instances.

Additionally, tools such as `samples/bindiff.rb` implement structural binary diffing algorithms [samples/bindiff.rb:8-13]. `BinDiffWidget` [samples/bindiff.rb:21-257] builds control flow graph metrics and compares function statistics across two disassembled binaries [samples/bindiff.rb:194-232].

For details, see [IDA Integration and Binary Diffing](#10.3).

**Diagram: Binary Diffing Widget Architecture**
```mermaid
graph TD
  subgraph "BinDiff Subsystem"
    A["samples/bindiff.rb: BinDiffWidget"] --> B["create_funcs"]
    B --> C["create_funcs_stats"]
    C --> D["eliminate_one_loop"]
  end
```
Sources: [samples/bindiff.rb:8-257]()

---

## 10.4. Shell and Interactive Samples

For rapid prototyping, interactive debugging, and experimentation, Metasm includes various shell entrypoints and sample scripts. These include the interactive `metasm-shell`, disassembler navigation utilities (`dasmnavig`), compilation pipeline steps, and Portable Executable manipulation samples (`pe-*`).

These entrypoints expose the underlying assembly, compilation, and emulation pipelines directly to the developer via command-line loops or minimal script wrappers.

For details, see [Shell and Interactive Samples](#10.4).

Sources: `INSTALL` [INSTALL:57-61]()

---

# Page: Test Suite

# Test Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/all.rb](tests/all.rb)
- [tests/dasm.rb](tests/dasm.rb)
- [tests/encodeddata.rb](tests/encodeddata.rb)
- [tests/expression.rb](tests/expression.rb)
- [tests/ia32.rb](tests/ia32.rb)
- [tests/mips.rb](tests/mips.rb)
- [tests/x86_64.rb](tests/x86_64.rb)

</details>



## Purpose and Scope

The Metasm test suite provides automated regression testing and validation across core frameworks, CPU architectures, executable formats, the C compiler/preprocessor, and the disassembly engine. Built on top of Ruby's standard `test/unit` testing library, the test suite executes targeted assertions against code generation, encoding correctness, symbolic reduction, architectural instruction decoding, and dataflow analysis.

Sources: `[tests/all.rb:1-8]`, `[tests/ia32.rb:7-10]`, `[tests/expression.rb:7-10]()`

---

## Test Runner Architecture (`tests/all.rb`)

The test runner acts as the single entry point for executing all unit tests in the repository. It performs a glob lookup over all Ruby test scripts located in the `tests/` directory and requires them sequentially. Because each test file subclasses `Test::Unit::TestCase`, simply requiring them via `tests/all.rb` registers the test cases with the `Test::Unit` runner automatically.

```mermaid
graph TD
    A[""tests/all.rb""] --> B[""Dir.glob tests/*.rb""]
    B --> C[""tests/expression.rb""]
    B --> D[""tests/encodeddata.rb""]
    B --> E[""tests/ia32.rb""]
    B --> F[""tests/x86_64.rb""]
    B --> G[""tests/mips.rb""]
    B --> H[""tests/dasm.rb""]
    C --> I[""Test::Unit::TestCase""]
    D --> I
    E --> I
    F --> I
    G --> I
    H --> I
```
*Figure 1: Test discovery and execution flow mapping entry point files to `Test::Unit` execution.*

Sources: `[tests/all.rb:7-8]()`

---

## Core Framework Tests: Expression and EncodedData

Core framework testing validates Metasm's symbolic expression engine and binary buffer abstractions. 

### Expression Engine (`tests/expression.rb`)
The `TestExpression` class verifies symbolic manipulation, encoding, reduction, and pattern matching [tests/expression.rb:10-57]().
* **Encoding**: `test_encode` ensures expressions correctly serialize to binary formats using `Metasm::Expression#encode` [tests/expression.rb:12-14]().
* **Numeric Reduction**: `test_numeric` checks arithmetic reductions and lambda filters passed to `Metasm::Expression#reduce` [tests/expression.rb:16-20]().
* **Symbolic Reduction**: `test_reduce` tests complex algebraic simplifications, bitwise manipulations, bit-shifts, and boolean logic trees [tests/expression.rb:22-45]().
* **Pattern Matching**: `test_pattern` validates structural matching of expressions against templates [tests/expression.rb:47-56]().

### EncodedData Buffers (`tests/encodeddata.rb`)
The `TestEncodedData` class verifies binary buffer management, virtualization sizes, exports, relocations, slicing, and patching [tests/encodeddata.rb:10-132]().
* **Basic Properties**: `test_basic` compiles raw assembly snippets using `Metasm::Shellcode.assemble` and inspects export tables and relocations [tests/encodeddata.rb:11-27]().
* **Slicing and Alignment**: `test_slice` and `test_slice2` exercise range-based indexing, buffer slicing, `.pad` directives, `.offset` directives, and `EncodedData#fixup!` [tests/encodeddata.rb:29-131]().

Sources: `[tests/expression.rb:10-57]`, `[tests/encodeddata.rb:10-132]()`

---

## CPU Architecture Tests

CPU test suites ensure accurate instruction assembly, disassembler round-tripping, architecture-specific flags, and backtracing capabilities across various hardware targets.

```mermaid
graph TD
    A[""Test Input String / ASM""] --> B[""Metasm::Shellcode.assemble""]
    B --> C[""Metasm::EncodedData""]
    C --> D[""Metasm::Shellcode.disassemble""]
    D --> E[""Metasm::DecodedInstruction""]
    E --> F[""Assertions (assert_equal)""]
    
    sub:ia32[""tests/ia32.rb""] --> B
    sub:x64[""tests/x86_64.rb""] --> B
    sub:mips[""tests/mips.rb""] --> B
```
*Figure 2: Architectural assembly and disassembly verification pipeline used in CPU test cases.*

### IA32 Backend (`tests/ia32.rb`)
`TestIa32` instantiates 32-bit and 16-bit IA32 CPU backends (`Metasm::Ia32.new`) [tests/ia32.rb:10-12]() and tests:
* Basic instruction encoding (`nop`, `push eax`, `push 2`) [tests/ia32.rb:23-28]().
* Operand sizing (`dec eax`, `dec ax`, `dec al`) [tests/ia32.rb:30-35]().
* 16-bit mode execution and prefix handling (`code16`, `push.i16`) [tests/ia32.rb:37-44]().
* Control flow and jump resolutions (`jmp $`, `jmp.i32 $`) [tests/ia32.rb:46-49]().
* ModRM sizing, AVX instruction encoding/decoding (`vmpsadbw`, `vgatherdpd`), and backtrace expression tracking [tests/ia32.rb:62-130]().
* C compilation testing (`Metasm::Shellcode.compile_c`) [tests/ia32.rb:81-85]().

### X86_64 Backend (`tests/x86_64.rb`)
`TestX86_64` instantiates `Metasm::X86_64.new` [tests/x86_64.rb:10-11]() to validate 64-bit specific features:
* REX prefixes, 64-bit immediate loads (`mov rbx`), and `rip`-relative addressing (`lea eax, [rip+12]`) [tests/x86_64.rb:24-34]().
* Error handling for invalid operand combinations and overflow checks (`Metasm::ParseError`, `Metasm::EncodeError`) [tests/x86_64.rb:36-45]().
* Advanced instructions like `cmpxchg16b` and AVX register extensions [tests/x86_64.rb:70-92]().

### MIPS Backend (`tests/mips.rb`)
`TestMips` tests big-endian MIPS code generation (`Metasm::MIPS.new(:big)`) [tests/mips.rb:9-12]() by assembling a complex null-free XOR decoder shellcode [tests/mips.rb:12-102](), verifying exact binary output against expected byte arrays, and testing instruction disassembly counts [tests/mips.rb:108-114]().

Sources: `[tests/ia32.rb:10-131]`, `[tests/x86_64.rb:10-106]`, `[tests/mips.rb:9-115]()`

---

## Disassembler and Dataflow Analysis (`tests/dasm.rb`)

Disassembler tests validate control flow graph generation, fast disassembly loops, and backtrace binding compositions.

The `TestPreproc` class (acting as the disassembler test suite) defines helper methods like `asm_dasm` which compiles assembly strings via `Metasm::Shellcode.assemble` and decodes them using `Metasm::Shellcode.decode` [tests/dasm.rb:13-19](). 

`test_compose_bt_binding` evaluates block-level dataflow and register/stack mutations using `Metasm::Disassembler#compose_bt_binding`:
* Tracks register assignments (`mov eax, 1`, `mov ebx, 2`) [tests/dasm.rb:29]().
* Evaluates stack operations (`push eax`, `push 1`) and adjusts stack pointer expressions (`:esp`) and stack indirections (`Metasm::Indirection`) [tests/dasm.rb:30-36]().
* Resolves memory indirections and pointer offsets across sequential instructions [tests/dasm.rb:31-35]().

Sources: `[tests/dasm.rb:10-38]()`

---

# Page: Utility Scripts (misc/)

# Utility Scripts (misc/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/index.txt](doc/index.txt)
- [doc/style.css](doc/style.css)
- [misc/bottleneck.rb](misc/bottleneck.rb)
- [misc/hexdiff.rb](misc/hexdiff.rb)
- [misc/hexdump.rb](misc/hexdump.rb)
- [misc/lint.rb](misc/lint.rb)
- [misc/metasm-all.rb](misc/metasm-all.rb)
- [misc/objdiff.rb](misc/objdiff.rb)
- [misc/pdfparse.rb](misc/pdfparse.rb)
- [misc/ppc_pdf2oplist.rb](misc/ppc_pdf2oplist.rb)
- [misc/tcp_proxy_hex.rb](misc/tcp_proxy_hex.rb)
- [misc/txt2html.rb](misc/txt2html.rb)
- [misc/unpickle.rb](misc/unpickle.rb)
- [samples/dasm-plugins/findgadget.rb](samples/dasm-plugins/findgadget.rb)
- [samples/source.asm](samples/source.asm)
- [samples/testraw.rb](samples/testraw.rb)

</details>



The `misc/` directory contains standalone utility scripts, debugging helpers, protocol proxies, format parsers, and documentation generators designed to assist with binary analysis, Ruby code maintenance, and format conversion within the Metasm ecosystem.

---

## Hexdump and Hexdiff Utilities

The `misc/hexdump.rb` script extends Ruby's `IO` and `String` classes to provide flexible, formatted hexadecimal and ASCII memory dumps.

### Implementation and Formatting Options

The core dumping logic resides in `String#hexdump` [misc/hexdump.rb:21-45] and is wrapped for `IO` streams in `IO#hexdump` [misc/hexdump.rb:9-17]. It accepts a context hash (`ctx`) configuring the line length (`:linelen`), starting position (`:pos`), and formatting flags (`:fmt`).

Supported format specifiers include:
- `'c'`: Byte-level hexadecimal representation (16 bytes per line) [misc/hexdump.rb:29].
- `'w'`: 16-bit word hexadecimal representation [misc/hexdump.rb:30].
- `'d'`: 32-bit dword hexadecimal representation [misc/hexdump.rb:31].
- `'a'`: Printable ASCII character mapping, replacing non-printable bytes with `.` [misc/hexdump.rb:32].

Duplicate consecutive lines are compressed into a single `*` indicator, matching standard Unix `hexdump` behavior [misc/hexdump.rb:34-37].

Sources: `misc/hexdump.rb`

---

## Object Inspection and Diffing (`objdiff.rb`)

The `misc/objdiff.rb` script implements `Object.diff(o1, o2)` [misc/objdiff.rb:10-50], which performs deep recursive comparisons between two Ruby objects.

### Key Mechanisms

- **Collections:** Recursively inspects `Array` and `Hash` instances, comparing indices and keys respectively [misc/objdiff.rb:14-23].
- **Accessor Discovery:** For general objects, it scans public instance methods starting with lowercase letters that have corresponding `=` writers (`attr_accessor`-style properties) and active instance variables (`@...`) [misc/objdiff.rb:25-28].
- **Tree Simplification:** Flattens single-child hash nodes to produce concise delta reports [misc/objdiff.rb:38-44].

Sources: `misc/objdiff.rb`

---

## Code Quality and Profiling (`lint.rb` and `bottleneck.rb`)

### Ruby Linter (`lint.rb`)
The `misc/lint.rb` script automates static syntax and warning checks across Ruby source trees [misc/lint.rb:8-11]. It spawns a subprocess running `ruby -v -c` via `compile_warn` [misc/lint.rb:42-54] and maps parser warnings back to specific file line numbers in the target codebase [misc/lint.rb:27-40].

### Bottleneck Profiler (`bottleneck.rb`)
The `misc/bottleneck.rb` script helps identify runtime performance hot-spots by logging call stacks for frequently invoked methods [misc/bottleneck.rb:6-16]. 

```mermaid
graph TD
  Env["ENV[\"LOGCALLER\"]"] -->|Parses class/method| Injector[bottleneck.rb]
  Injector -->|Defines alias & wrapper| TargetMethod["Target Method (e.g. String#+ )"]
  TargetMethod -->|Records caller stack| CounterMap["$dec_meth_counter (Hash)"]
  CounterMap -->|at_exit hook| Summary["Printed Call Stack Summary"]

  sub-graph "Code Entity Space"
    Injector
    TargetMethod
    CounterMap
  end
  sub-graph "Natural Language Space"
    Env
    Summary
  end
```
*Sources: `misc/bottleneck.rb`, `misc/lint.rb`*

The `log_caller` function dynamically redefines target methods using `alias` and `eval`, recording stack traces via `caller` into global counters (`$#{dec_meth}_counter`) [misc/bottleneck.rb:20-37]. Upon exit, it outputs the top callers sorted by frequency [misc/bottleneck.rb:41-49].

Sources: `misc/bottleneck.rb`, `misc/lint.rb`

---

## Binary Format Parsers (`pdfparse.rb` and `unpickle.rb`)

### PDF Parser (`pdfparse.rb`)
The `misc/pdfparse.rb` script provides a lightweight parser for extracting streams and object trees from PDF documents (supporting tools like `ppc_pdf2oplist`) [misc/pdfparse.rb:6-7].
- **`VString`:** Implements an on-demand file-backed virtual string buffer providing indexed access and optimized substring search (`index`, `rindex`) over large files [misc/pdfparse.rb:14-60].
- **`PDF`:** Parses headers, trailers, and cross-reference tables (`readxrtable`), resolving indirect object references (`PDF::Ref`) and decompressing streams filtered with `FlateDecode` [misc/pdfparse.rb:63-253].

### Python Pickle Parser (`unpickle.rb`)
The `misc/unpickle.rb` script interprets Python pickle bytecodes (`pickle_parse`) [misc/unpickle.rb:1-238]. It maintains an evaluation stack (`stk`), a memoization table (`memo`), and mark positions (`markpos`), decoding serialization opcodes like `Binint`, `Binstring`, `Append`, `Setitem`, and `Reduce` into structured Ruby AST representations [misc/unpickle.rb:87-223].

```mermaid
graph TD
  RawInput["Raw Byte Stream (.pdf / .pickle)"] --> VString[VString.read / File.read]
  VString --> Parser{Parser Core}
  Parser -->|PDF cross-ref & streams| PDFObj["PDF Objects & Ref"]
  Parser -->|Pickle stack & opcodes| PickleObj["Python AST / Hash / Array"]

  sub-graph "Code Entity Space"
    VString["misc/pdfparse.rb:VString"]
    PDFObj["misc/pdfparse.rb:PDF"]
    PickleObj["misc/unpickle.rb:pickle_parse"]
  end
  sub-graph "Natural Language Space"
    RawInput
    Parser
  end
```
*Sources: `misc/pdfparse.rb`, `misc/unpickle.rb`*

Sources: `misc/pdfparse.rb`, `misc/unpickle.rb`

---

## Network Utilities (`tcp_proxy_hex.rb`)

The `misc/tcp_proxy_hex.rb` script acts as a transparent TCP proxy that intercepts, logs, and forwards traffic between a local client and a remote server [misc/tcp_proxy_hex.rb:8-9].

### Data Flow and Hex Dumping

The `bouncepkt` function uses `IO.select` to multiplex data streams between client and server sockets [misc/tcp_proxy_hex.rb:14-53]. Intercepted buffers are displayed on standard output with timestamps and character-mapped hexdumps (`hexdump(:fmt => ['c', 'a'])`) before being written to their destination [misc/tcp_proxy_hex.rb:39-48].

Sources: `misc/tcp_proxy_hex.rb`

---

## Documentation Engine (`txt2html.rb`)

The `misc/txt2html.rb` script compiles Metasm documentation files from reStructuredText-inspired `.txt` markup into structured XHTML pages [misc/txt2html.rb:8-9].

### Core Classes

- **`Html::Elem`:** Represents an HTML element managing tag names, attributes, inline styles, and child nodes [misc/txt2html.rb:13-184]. It implements automated line wrapping and indentation formatting during serialization (`to_s`) [misc/txt2html.rb:112-179].
- **`Html::Page`:** Subclasses `Html::Elem` to generate complete XHTML 1.1 documents complete with XML declarations and standard headers [misc/txt2html.rb:186-202].
- **`Txt2Html`:** Orchestrates file loading, path correction (`@pathfix`), and compilation of source text into `.html` output files [misc/txt2html.rb:265-279].

Sources: `misc/txt2html.rb`

---

# Page: IDA Integration and Binary Diffing

# IDA Integration and Binary Diffing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BUGS](BUGS)
- [INSTALL](INSTALL)
- [TODO](TODO)
- [doc/code_organisation.txt](doc/code_organisation.txt)
- [doc/const_missing.txt](doc/const_missing.txt)
- [doc/core/ExeFormat.txt](doc/core/ExeFormat.txt)
- [doc/core/SerialStruct.txt](doc/core/SerialStruct.txt)
- [samples/bindiff.rb](samples/bindiff.rb)
- [samples/dasm-plugins/bindiff.rb](samples/dasm-plugins/bindiff.rb)
- [samples/ida/README](samples/ida/README)
- [samples/ida/idaclient.rb](samples/ida/idaclient.rb)
- [samples/ida/idaremote.py](samples/ida/idaremote.py)
- [samples/ida/samples/backtrace_and_comment.rb](samples/ida/samples/backtrace_and_comment.rb)
- [samples/ida/samples/count_opcodes.rb](samples/ida/samples/count_opcodes.rb)
- [samples/ida/samples/move_cursor_nextlabel.rb](samples/ida/samples/move_cursor_nextlabel.rb)
- [samples/ida/samples/rename_fptr_prefix.rb](samples/ida/samples/rename_fptr_prefix.rb)
- [samples/ida/test.rb](samples/ida/test.rb)

</details>



## Purpose and Scope
This section details Metasm's interoperability tools with IDA Pro and its native binary diffing capabilities. It covers the Python/Ruby socket bridge (`samples/ida/idaremote.py` and `samples/ida/idaclient.rb`) which allows remote querying and manipulation of IDA databases (`.idb`/`.i64`), scriptable hybrid analysis combining IDA's annotation database with Metasm's disassembly and backtracking engines (`samples/ida/samples/backtrace_and_comment.rb`), and the structural binary diffing tool (`samples/bindiff.rb`).

---

## 1. Architecture of the IDA Bridge (`idaremote.py` & `idaclient.rb`)

The IDA integration relies on a lightweight text-based protocol running over TCP (default port `56789`). The server component runs inside IDA as a plugin, while the client component is implemented as a pure-Ruby library.

### `IdaRemote` Plugin (`samples/ida/idaremote.py`)
The Python server runs inside the IDA process space (`[samples/ida/idaremote.py:13-50]()`). Because modifying an IDA database (`IDB`) from a background worker thread can cause data corruption, `IdaRemote` registers a timer callback using `ida_kernwin.register_timer` to execute `main_iter()` on IDA's main GUI thread every 50ms (`[samples/ida/idaremote.py:27-31]()`). 

Requests are parsed via reflection in `handle_rq`, mapping command strings to internal methods prefixed with `cmd_` (`[samples/ida/idaremote.py:53-78]()`). For instance, `cmd_get_label` delegates directly to `idc.get_name` (`[samples/ida/idaremote.py:129-130]()`), and `cmd_get_bytes` invokes `idc.get_bytes` (`[samples/ida/idaremote.py:150-154]()`).

### `IdaClient` Ruby Library (`samples/ida/idaclient.rb`)
The Ruby client (`IdaClient`) uses metaprogramming via `.add_command` to define remote methods that serialize arguments and dispatch requests across a `TCPSocket` (`[samples/ida/idaclient.rb:6-95]`, `[samples/ida/idaclient.rb:100-154]()`). It supports request batching (`.batch`) and persistent connection bundling (`.multirq`) to avoid connection overhead during intensive query loops (`[samples/ida/idaclient.rb:24-29]`, `[samples/ida/idaclient.rb:157-173]()`).

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["IDA Pro GUI/Engine"]
        B["Ruby Script Client"]
    end
    subgraph "Code Entity Space"
        C["IdaRemote.main_iter()"]
        D["IdaRemote.handle_rq()"]
        E["IdaClient.rq()"]
        F["TCPSocket"]
    end
    A -->|"Triggers Timer"| C
    B -->|"Invokes Command"| E
    E -->|"Sends TCP Payload"| F
    F -->|"Accepts Connection"| C
    C -->|"Dispatches Request"| D
    D -->|"Calls idc/idautils"| A
```
*Diagram 1: IDA Bridge Control and Data Flow Architecture.*

Sources: `samples/ida/idaremote.py:13-78`, `samples/ida/idaclient.rb:6-95`

---

## 2. Scripting with IDA and Metasm (`backtrace_and_comment.rb`)

Combining Metasm with IDA allows analysts to leverage Metasm's static code analysis, such as symbolic expression backtracing, and push the resulting insights back into an existing IDA database.

The sample script `samples/ida/samples/backtrace_and_comment.rb` demonstrates this workflow:
1. Connects to the running IDA instance via `IdaClient` and queries the path of the currently loaded input binary (`[samples/ida/samples/backtrace_and_comment.rb:11-15]()`).
2. Decodes the binary independently in Metasm using `Metasm::AutoExe.decode_file` to construct a disassembler instance (`[samples/ida/samples/backtrace_and_comment.rb:16]()`).
3. Queries IDA for all cross-references (`xrefs`) to the function under the current cursor (`[samples/ida/samples/backtrace_and_comment.rb:24-42]()`).
4. Disassembles the referenced blocks within Metasm and invokes `dasm.backtrace` to trace register states (e.g., `:ebx` or `:rbx`) backward from each call site (`[samples/ida/samples/backtrace_and_comment.rb:46-62]()`).
5. Formats the resolved numeric values and writes them back as comments into the IDA database via `ida.set_comment` (`[samples/ida/samples/backtrace_and_comment.rb:63-76]()`).

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["IDA Database (.idb)"]
        B["Metasm Disassembler Engine"]
    end
    subgraph "Code Entity Space"
        C["IdaClient.get_xrefs_to()"]
        D["AutoExe.decode_file()"]
        E["Disassembler.backtrace()"]
        F["IdaClient.set_comment()"]
    end
    A -->|"Extracts Xrefs"| C
    C -->|"Feeds Call Sites"| E
    D -->|"Loads Target Binary"| B
    B -->|"Provides Instruction Graph"| E
    E -->|"Produces Register Values"| F
    F -->|"Updates Comments"| A
```
*Diagram 2: Hybrid IDA/Metasm Analysis Dataflow.*

Sources: `samples/ida/samples/backtrace_and_comment.rb:11-76`

---

## 3. Binary Diffing Engine (`bindiff.rb`)

The `samples/bindiff.rb` script (also wrapable as a disassembler plugin via `samples/dasm-plugins/bindiff.rb`) provides a structural binary diffing framework between two programs (`[samples/bindiff.rb:8-16]`, `[samples/dasm-plugins/bindiff.rb:9-14]()`).

### `BinDiffWidget` and Graph Statistics
The `BinDiffWidget` class subclasses `Gui::DrawableWidget` and maintains two disassembler instances (`@dasm1` and `@dasm2`) (`[samples/bindiff.rb:21-50]()`). It color-codes matched basic blocks and functions based on similarity metrics (`[samples/bindiff.rb:24]()`).

Function structures are analyzed by `create_func_stats`, which extracts control-flow graph metrics including:
* Total block count (`:blocks`) (`[samples/bindiff.rb:205]()`)
* Edge count (`:edges`) (`[samples/bindiff.rb:207]()`)
* Leaf node count (`:leaves`) (`[samples/bindiff.rb:208]()`)
* External calls (`:ext_calls`) (`[samples/bindiff.rb:209]()`)
* Loop count (`:loops`) (`[samples/bindiff.rb:210]()`)

### Trajan's Algorithm and Loop Elimination
To accurately compute loop metrics for function graphs without getting trapped in cycles, `create_func_stats` invokes `eliminate_one_loop` (`[samples/bindiff.rb:227]`). This helper implements Trajan's strongly connected components algorithm (`[samples/bindiff.rb:234-257]()`) to systematically identify back-edges and condense cycles in the control flow graph.

Sources: `samples/bindiff.rb:21-50`, `samples/bindiff.rb:203-257`

---

# Page: Shell and Interactive Samples

# Shell and Interactive Samples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metasm/dynldr.rb](metasm/dynldr.rb)
- [misc/objscan.rb](misc/objscan.rb)
- [samples/compilation-steps.rb](samples/compilation-steps.rb)
- [samples/dasmnavig.rb](samples/dasmnavig.rb)
- [samples/dynamic_ruby.rb](samples/dynamic_ruby.rb)
- [samples/metasm-shell.rb](samples/metasm-shell.rb)
- [samples/pe-hook.rb](samples/pe-hook.rb)
- [samples/pe-ia32-cpuid.rb](samples/pe-ia32-cpuid.rb)
- [samples/pe-mips.rb](samples/pe-mips.rb)
- [samples/pe-testrelocs.rb](samples/pe-testrelocs.rb)
- [samples/pe-testrsrc.rb](samples/pe-testrsrc.rb)
- [samples/testpe.rb](samples/testpe.rb)
- [tests/dynldr.rb](tests/dynldr.rb)

</details>



## Purpose and Scope
This page details the interactive entrypoints, command-line utilities, and specialized sample scripts provided in the `samples/` directory of the Metasm repository. These tools serve as quick diagnostic environments, live assembly evaluation loops, terminal-based disassembly navigators, and reference implementations for binary manipulation tasks such as PE section hooking, compilation phase inspection, and relocation testing.

---

## 1. Interactive Assembly Shell (`metasm-shell.rb`)

The interactive shell provides a REPL environment for evaluating assembly snippets directly in the terminal, as well as extending the Ruby core `String` class with assembly and disassembly methods [samples/metasm-shell.rb:7-62]().

### String Extensions
`String` is monkey-patched to support inline transformation between raw bytes, assembly source text, `EncodedData` buffers, and `Disassembler` instances:
- `String#asm_encode_edata`: Compiles the string content as a `Shellcode` against the configured CPU, returning an `EncodedData` object [samples/metasm-shell.rb:34-36]().
- `String#asm_encode`: Returns the assembled binary string, warning if unresolved relocations remain [samples/metasm-shell.rb:40-47]().
- `String#asm_decode_blocks`: Decodes binary string content into a `Disassembler` instance starting at a specified base address and instruction pointer [samples/metasm-shell.rb:51-55]().
- `String#asm_decode`: Returns the disassembled assembly source representation [samples/metasm-shell.rb:59-61]().

### Interactive REPL (`asm`)
The top-level `asm` method initializes a `Readline`-backed loop that reads assembly instructions separated by semicolons, compiles them into binary form, and prints them as escaped hexadecimal byte strings [samples/metasm-shell.rb:65-98]().

```mermaid
graph TD
    User["User Input"] -->|Readline.readline| Parse["asm method"]
    Parse -->|data.asm_encode| Shellcode["Shellcode.assemble"]
    Shellcode -->|encode| Encoded["EncodedData"]
    Encoded -->|unpack C*| HexOutput["Hex Escaped String Output"]

    sub5["Code Entity Space"]
    Parse -.-> samples_metasm_shell["samples/metasm-shell.rb:65-98"]
    Shellcode -.-> metasm_shellcode["lib/metasm/exe_format/shellcode.rb"]
    Encoded -.-> metasm_encodeddata["lib/metasm/encodeddata.rb"]
```
*Sources: [samples/metasm-shell.rb:65-98](), [lib/metasm/exe_format/shellcode.rb:1-50](), [lib/metasm/encodeddata.rb:1-50]()*

Sources: [samples/metasm-shell.rb:7-98]()

---

## 2. Terminal Disassembly Navigator (`dasmnavig.rb`)

`dasmnavig.rb` provides a terminal-based user interface for navigating disassembly text dumps or source listings [samples/dasmnavig.rb:7-111]().

### Architecture and Components
- **`Ansi` Module**: Manages terminal control sequences, color attributes (`:black`, `:red`, `:green`, `:yellow`, `:blue`, `:magenta`, `:cyan`, `:white`), and raw input parsing (`Ansi.getkey`) via `ioctl` terminal mode configuration (`TCGETS`, `TCSETS`, `TIOCGWINSZ`) [samples/dasmnavig.rb:11-84]().
- **`Viewer` Class**: Maintains buffer state (`@text`, `@pos`, `@x`, `@y`, `@posstack`) and handles keyboard events for navigation, scrolling, and pattern searching (`search_next`, `search_prev`, `view`) [samples/dasmnavig.rb:86-318]().

```mermaid
graph TD
    Stdin["$stdin.getc"] --> AnsiGetkey["Ansi.getkey"]
    AnsiGetkey --> HandleKey["Viewer#handle_key"]
    HandleKey -->|Navigation| ViewMove["Viewer#view"]
    HandleKey -->|Search| SearchMove["Viewer#search_next"]
    ViewMove --> Refresh["Viewer#refresh"]
    SearchMove --> Refresh
    Refresh --> TerminalOutput["Stdout Write ANSI Buffer"]

    sub6["Code Entity Space"]
    AnsiGetkey -.-> samples_dasmnavig_getkey["samples/dasmnavig.rb:68-83"]
    ViewerMove -.-> samples_dasmnavig_view["samples/dasmnavig.rb:198-213"]
    Refresh -.-> samples_dasmnavig_refresh["samples/dasmnavig.rb:127-134"]
```
*Sources: [samples/dasmnavig.rb:68-83](), [samples/dasmnavig.rb:127-134](), [samples/dasmnavig.rb:198-213]()*

Sources: [samples/dasmnavig.rb:11-318]()

---

## 3. Compilation Pipeline Inspector (`compilation-steps.rb`)

The `compilation-steps.rb` script exposes intermediate phases of Metasm's C compilation pipeline [samples/compilation-steps.rb:6-49]().

### Pipeline Flow
1. **Command-Line Parsing**: Accepts options for target CPU (`--cpu`), output executable type (`--exe`), PIC generation (`--pic`), preprocessor macros (`-D`), and input source files [samples/compilation-steps.rb:11-20]().
2. **Parsing & Precompilation**: Instantiates `Metasm::C::Parser`, parses macro definitions and C source text, and triggers `cp.precompile` to show macro expansion and structural simplification [samples/compilation-steps.rb:38-44]().
3. **Code Generation**: Instantiates a CPU-specific C compiler backend via `cpu.new_ccompiler(cp)` and outputs the generated assembly code [samples/compilation-steps.rb:46-49]().

```mermaid
graph TD
    CLI["Command Line Options"] --> ParserInit["Metasm::C::Parser.new"]
    ParserInit --> ParseSource["Parser#parse C Source"]
    ParseSource --> Precompile["Parser#precompile"]
    Precompile --> OutputSimplified["Output Simplified C AST"]
    ParserInit --> Compiler["cpu.new_ccompiler(cp)"]
    Compiler --> EmitAsm["CCompiler#compile"]

    sub7["Code Entity Space"]
    ParserInit -.-> samples_comp_parser["samples/compilation-steps.rb:38-40"]
    Precompile -.-> samples_comp_precompile["samples/compilation-steps.rb:43-43"]
    Compiler -.-> samples_comp_compiler["samples/compilation-steps.rb:49-49"]
```
*Sources: [samples/compilation-steps.rb:38-49]()*

Sources: [samples/compilation-steps.rb:6-49]()

---

## 4. PE Modification and Generation Samples (`pe-*`)

Metasm includes several samples demonstrating PE file creation, patching, export/import resolution, and relocation validation.

### PE Hooking (`pe-hook.rb`)
`pe-hook.rb` reads an existing PE executable, creates a copy using `pe.mini_copy`, appends a custom `.hook` section containing raw assembly shellcode, and patches the PE optional header entrypoint (`pe.optheader.entrypoint`) to divert execution flow to the hook before jumping to the original entrypoint [samples/pe-hook.rb:15-69]().

```mermaid
graph TD
    ReadPE["PE.decode_file"] --> MiniCopy["pe.mini_copy"]
    MiniCopy --> BuildShellcode["Shellcode.assemble newcode"]
    BuildShellcode --> CreateSection["PE::Section.new (.hook)"]
    CreateSection --> AppendSection["pe.sections << s"]
    AppendSection --> PatchEP["pe.optheader.entrypoint = hook_entrypoint"]
    PatchEP --> SavePE["pe.encode_file"]

    sub8["Code Entity Space"]
    ReadPE -.-> samples_pe_hook_read["samples/pe-hook.rb:17-18"]
    BuildShellcode -.-> samples_pe_hook_code["samples/pe-hook.rb:25-54"]
    AppendSection -.-> samples_pe_hook_sec["samples/pe-hook.rb:57-62"]
    PatchEP -.-> samples_pe_hook_ep["samples/pe-hook.rb:66-66"]
```
*Sources: [samples/pe-hook.rb:17-66]()*

### Additional PE Samples
- **`pe-ia32-cpuid.rb`**: Compiles an IA32 PE binary that executes `cpuid`, formats strings via `wsprintfA`, and displays results in a `MessageBoxA` window [samples/pe-ia32-cpuid.rb:15-95]().
- **`pe-testrelocs.rb`**: Compiles an executable PE and a DLL PE sharing the same base address to test whether the base relocation table is correctly generated [samples/pe-testrelocs.rb:16-51]().
- **`pe-mips.rb`**: Demonstrates the assembly of a dummy MIPS PE container using `Metasm::MIPS` [samples/pe-mips.rb:16-34]().

Sources: [samples/pe-hook.rb:1-69](), [samples/pe-ia32-cpuid.rb:1-95](), [samples/pe-testrelocs.rb:1-51](), [samples/pe-mips.rb:1-34]()

---

# Page: Glossary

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