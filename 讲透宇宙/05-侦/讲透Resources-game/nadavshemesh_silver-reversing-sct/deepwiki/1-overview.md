<!-- source: DeepWiki mcp.deepwiki.com · repo nadavshemesh/silver-reversing-sct · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd.txt](cmd.txt)
- [docs/catalog/sound.md](docs/catalog/sound.md)
- [docs/img/silver_alpha.png](docs/img/silver_alpha.png)
- [docs/img/silver_logo.png](docs/img/silver_logo.png)
- [docs/index.md](docs/index.md)
- [readme.md](readme.md)
- [sct/convert/convert.c](sct/convert/convert.c)
- [sct/sct.c](sct/sct.c)
- [sct/structure/object.c](sct/structure/object.c)
- [sct/structure/object.h](sct/structure/object.h)

</details>



`silver-reversing-sct` is a C toolchain designed to read, decompile, modify, and compile internal binary scripts (`.sct`) of the 1999 action-RPG *Silver* (developed by Spiral House and published by Infogrames) to and from a human-readable scripting dialect known as `.tsct` ("Translated SCT") [readme.md:3-17](). 

The toolchain consists of three core components:
1. **Binary Reverse Engineering** — Parsing the proprietary five-section binary layout of `.sct` files, including header fields, script tables, code streams, data objects, and link tables [readme.md:15-18]().
2. **Decompiler (`disasm_file`)** — Translates binary `.sct` streams into structured `.tsct` scripts backed by catalog lookups for game functions and variables [sct/convert/convert.c:82-107]().
3. **Compiler (`asm_file`)** — Tokenizes and parses `.tsct` text files back into valid binary `.sct` files ready to be loaded by the game engine [sct/convert/convert.c:109-171]().

```mermaid
graph TD
    A[".sct Binary File"] --> B["disasm_file (sct/convert/convert.c)"]
    B --> C["sct_f Structure & Object Model"]
    C --> D[".tsct Human-Readable Script"]
    D --> E["asm_file (sct/convert/convert.c)"]
    E --> F[".sct Compiled Binary File"]

    sub:Sources["Sources: sct/convert/convert.c:82-171"]
```

Sources: [readme.md:3-17](), [sct/convert/convert.c:82-171]()

---

## Toolchain Architecture & Workflow

The core architecture revolves around the `sct_f` file structure, which maintains pointers to script tables, code sections, data sections, and reference link tables [sct/convert/convert.c:82-171](). When executing operations, `main` dispatches to either `disasm_file` or `asm_file`, utilizing pattern matching engines and object structures (`code_obj`, `data_obj`, `expression`, `expr_obj`) to represent instructions and data [sct/convert/convert.c:82-171](), [sct/structure/object.h:9-62]().

```mermaid
graph TD
    Sub["sct.c Main Dispatch"] --> Dis["disasm_file (sctbin.c)"]
    Sub --> Asm["asm_file (sctasm.c)"]
    
    Dis --> SF["sct_f File Object"]
    Asm --> SF
    
    SF --> CO["code_obj (object.h)"]
    SF --> DO["data_obj (object.h)"]
    SF --> EX["expression (object.h)"]

    sub:Sources["Sources: sct/convert/convert.c:82-171, sct/structure/object.h:9-62"]
```

Sources: [sct/convert/convert.c:82-171](), [sct/structure/object.h:9-62]()

---

## Getting Started: Building and Running sct.exe

For details on building the executable via `gcc`, configuring `cmd.txt`, using command-line flags, and managing output file conventions, see [Getting Started: Building and Running sct.exe](#1.1).

To build the toolchain from source using `gcc`, run the compilation command linking all necessary parser, game, utility, and printing modules [readme.md:61-67]():

```bash
gcc -I .\ .\utils.c .\sct\sct.c .\sct\structure\object.c .\sct\structure\pattern.c .\sct\print\asm\console.c .\sct\game\gamefunc.c .\sct\convert\convert.c .\sct\convert\asm\sctasm.c .\sct\convert\bin\sctbin.c .\sct\catalog.c .\file\fileutils.c .\sct\print\bin\console.c .\sct\game\gamevar.c .\sct\print\bin\file.c .\sct\print\asm\file.c -o .\sct.exe
```

The compiled binary `sct.exe` accepts an operation mode and a target file path [readme.md:41-48]():
```
Usage: ./sct.exe [operation] [full_path_to_sct/tsct file]
```

Sources: [readme.md:41-67]()

---

## Repository Map

For a comprehensive tour of top-level directories (`sct/`, `file/`, `eng/`, `docs/`, `out/`) and their specific code modules, see [Repository Map](#1.2).

The repository is organized into distinct functional directories separating binary conversion logic, file utilities, documentation catalogs, dialogue tools, and decompiled script corpora.

Sources: [readme.md:22-39](), [docs/index.md:1-27]()

---

