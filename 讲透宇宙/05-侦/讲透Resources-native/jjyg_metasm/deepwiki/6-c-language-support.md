<!-- source: DeepWiki mcp.deepwiki.com · repo jjyg/metasm · page 6 C Language Support · fetched 2026-11-16 -->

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

