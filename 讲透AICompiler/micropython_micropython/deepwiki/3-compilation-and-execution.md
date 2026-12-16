<!-- source: DeepWiki mcp.deepwiki.com · repo micropython/micropython · page 3 Compilation and Execution · fetched 2026-11-17 -->

# Compilation and Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [py/bc.c](py/bc.c)
- [py/bc.h](py/bc.h)
- [py/bc0.h](py/bc0.h)
- [py/compile.c](py/compile.c)
- [py/emit.h](py/emit.h)
- [py/emitbc.c](py/emitbc.c)
- [py/emitnative.c](py/emitnative.c)
- [py/grammar.h](py/grammar.h)
- [py/objfun.c](py/objfun.c)
- [py/objfun.h](py/objfun.h)
- [py/objgenerator.c](py/objgenerator.c)
- [py/parse.c](py/parse.c)
- [py/parse.h](py/parse.h)
- [py/showbc.c](py/showbc.c)
- [py/vm.c](py/vm.c)
- [py/vmentrytable.h](py/vmentrytable.h)
- [tests/basics/int_constfolding.py](tests/basics/int_constfolding.py)
- [tests/cmdline/cmd_parsetree.py.exp](tests/cmdline/cmd_parsetree.py.exp)
- [tests/cmdline/cmd_showbc.py.exp](tests/cmdline/cmd_showbc.py.exp)
- [tests/cmdline/cmd_verbose.py.exp](tests/cmdline/cmd_verbose.py.exp)
- [tests/float/float_parse_doubleprec.py](tests/float/float_parse_doubleprec.py)
- [tests/micropython/const_error.py](tests/micropython/const_error.py)
- [tests/micropython/const_error.py.exp](tests/micropython/const_error.py.exp)
- [tests/micropython/const_float.py](tests/micropython/const_float.py)
- [tests/micropython/const_float.py.exp](tests/micropython/const_float.py.exp)
- [tests/micropython/const_math.py](tests/micropython/const_math.py)

</details>



This document describes how MicroPython transforms Python source code into executable form and how that code is subsequently executed. It provides a high-level overview of the compilation pipeline, virtual machine execution, and persistent code formats.

For deep technical details, see the following child pages:
- [Compiler and Code Generation](#3.1) — The compilation pipeline from Python source to bytecode and native code, including lexer, parser and assemblers
- [Virtual Machine and Bytecode](#3.2) — Bytecode execution, VM operation, and the execution loop
- [MPY Format and Persistent Code](#3.3) — The .mpy file format, persistent code storage, and native module loading

For information about the memory model and garbage collection, see [Memory Management](#2.2). For details on the build system and how to configure compilation options, see [Build System](#5).

Sources: [py/compile.c:227-238](py/compile.c:227-238), [py/emit.h:32-47](py/emit.h:32-47)

---

## Compiler and Code Generation

The compilation pipeline in MicroPython transforms Python source text into executable instructions via lexical analysis, parsing, scope analysis, and code emission (`py/compile.c`, `py/emitbc.c`, `py/emitnative.c`).

```mermaid
flowchart TD
    src["Python Source Code"] --> lexer["mp_lexer_new"]
    lexer --> parser["mp_parse"]
    parser --> ast["Abstract Syntax Tree"]
    ast --> scope["mp_parse_node_compile"]
    scope --> compiler["compiler_t"]
    
    compiler -->|Bytecode| bytecode["emit_bc\n(emitbc.c)"]
    bytecode --> bc_obj["mp_raw_code_t"]
    
    compiler -->|Native| native["emit_native\n(emitnative.c)"]
    native --> nat_obj["Native Code Object"]
```
*Figure 1: Compilation Pipeline Code Entities*

For comprehensive details on the compilation passes, lexer, parser, and code generation backends, see [Compiler and Code Generation](#3.1).

Sources: [py/compile.c:46-60](py/compile.c:46-60), [py/emitbc.c:78-82](py/emitbc.c:78-82), [py/emitnative.c:64-89](py/emitnative.c:64-89)

---

## Virtual Machine and Bytecode

MicroPython executes compiled bytecode through a compact stack-based virtual machine (`py/vm.c`). The VM fetches instructions, decodes operands, and manipulates the execution stack and local variable states.

```mermaid
flowchart TD
    start["fun_bc_call"] --> setup["mp_setup_code_state"]
    setup --> loop["mp_execute_bytecode"]
    
    subgraph "VM Execution Loop"
        fetch["Fetch Instruction\nip++"] --> decode["Decode Opcode"]
        decode --> execute["Execute Operation"]
        execute --> update["Update Stack\nsp++/sp--"]
    end
    
    loop --> fetch
    loop --> exit["Return Value / Exception"]
```
*Figure 2: VM Execution Flow Entities*

For deep technical details on bytecode instructions, VM operation, exception handling, and the execution loop, see [Virtual Machine and Bytecode](#3.2).

Sources: [py/vm.c:204-353](py/vm.c:204-353), [py/objfun.c:255-353](py/objfun.c:255-353)

---

## MPY Format and Persistent Code

MicroPython supports cross-compilation via `mpy-cross` to produce `.mpy` persistent bytecode and native files (`tools/mpy-tool.py`, `py/persistentcode.c`). These files contain headers, QSTR tables, constant object tables, and compiled raw codes that can be efficiently loaded directly into target memory.

```mermaid
flowchart LR
    source["Python Source (.py)"] --> mpy_cross["mpy-cross Compiler"]
    mpy_cross --> mpy_file[".mpy File"]
    mpy_file --> load["mp_raw_code_load"]
    load --> execute["Execution Engine"]
```
*Figure 3: MPY Loading Pipeline*

For details on the `.mpy` binary layout, versioning, header structures, and native module loading, see [MPY Format and Persistent Code](#3.3).

Sources: [tools/mpy-tool.py:67-134](tools/mpy-tool.py:67-134), [py/persistentcode.c:458-556](py/persistentcode.c:458-556)

---

