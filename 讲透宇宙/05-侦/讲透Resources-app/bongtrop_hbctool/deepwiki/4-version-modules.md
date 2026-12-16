<!-- source: DeepWiki mcp.deepwiki.com · repo bongtrop/hbctool · page 4 Version Modules · fetched 2026-11-16 -->

# Version Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hbctool/hbc/__init__.py](hbctool/hbc/__init__.py)
- [hbctool/hbc/hbc84/__init__.py](hbctool/hbc/hbc84/__init__.py)
- [hbctool/hbc/hbc84/parser.py](hbctool/hbc/hbc84/parser.py)
- [hbctool/hbc/hbc84/tool/opcode_generator.py](hbctool/hbc/hbc84/tool/opcode_generator.py)

</details>



The version modules package per-version handling logic for different Hermes Bytecode (HBC) formats (`hbc59`, `hbc62`, `hbc74`, `hbc76`, `hbc84`, and `hbc85`). The dispatcher defined in `hbctool/hbc/__init__.py` routes bytecode files to the appropriate version handler based on the magic number and version header `[hbctool/hbc/__init__.py:11-35](). Each version module follows a standardized template comprising a version handler class (`__init__.py`), a binary structure parser (`parser.py`), an instruction translator (`translator.py`), schema definitions (`data/`), raw definition files (`raw/`), and generation utilities (`tool/`).

```mermaid
graph TD
    A["HBCDispatcher"] -->| "load(f)" | B["HBCVersionMap"]
    B -->| "version 85" | C["HBC85"]
    B -->| "version 84" | D["HBC84"]
    B -->| "version 76" | E["HBC76"]
    B -->| "version 74" | F["HBC74"]
    B -->| "version 62" | G["HBC62"]
    B -->| "version 59" | H["HBC59"]
    
    C --> I["parser.py"]
    C --> J["translator.py"]
    C --> K["data/structure.json"]
    C --> L["data/opcode.json"]
```
Sources: `hbctool/hbc/__init__.py:11-35()`, `hbctool/hbc/hbc84/__init__.py:16-35()`

---

## 4.1 Parser and Exporter Pattern

Each version module includes a `parser.py` module that implements `parse(f)` and `export(obj, f)`. These functions rely on structural definitions stored in `data/structure.json` to sequentially read and write binary segments—such as `BytecodeFileHeader`, `FuncHeader`, `SmallFuncHeader`, string tables, and various literal buffers. They handle stream alignment (`BYTECODE_ALIGNMENT`), large function overflow headers, and byte-level offset calculations.

For deep technical details on segment iteration, pointer arithmetic, and overflow handling across different versions, see [Parser and Exporter Pattern](#4.1).

Sources: `hbctool/hbc/hbc84/parser.py:1-170()`

---

## 4.2 Translator: disassemble / assemble

The `translator.py` module in each version package translates raw bytecode byte arrays into human-readable HASM instruction strings and vice-versa. It uses version-specific opcode maps derived from Hermes C++ definitions via `opcode_generator.py` [hbctool/hbc/hbc84/tool/opcode_generator.py:1-93()](). It handles operand decoding/encoding, register mappings, and string reference flagging (`:S`).

For full details on instruction mapping tables, operand formatting, and assembly routines, see [Translator: disassemble / assemble](#4.2).

Sources: `hbctool/hbc/hbc84/tool/opcode_generator.py:1-93()`

---

## 4.3 HBC84 and HBC85 Modules

`HBC84` and `HBC85` represent the newest Hermes bytecode implementations supported by `hbctool`. These modules implement container classes (`HBC84`, `HBC85`) that provide accessors for functions (`getFunction`, `setFunction`), strings (`getString`, `setString`), and serialized literal pools (arrays, object keys, and object values). They incorporate support for `SmallFuncHeader` optimization blocks and variable-length string table overflow records.

```mermaid
graph TD
    sub5["HBC84"] -->| "getFunction(fid)" | sub6["FunctionHeader"]
    sub5 -->| "getString(sid)" | sub7["StringTableEntry"]
    sub5 -->| "getArray(aid)" | sub8["ArrayBuffer"]
    sub7 -->| "Overflow Check" | sub9["OverflowStringTableEntry"]
```
Sources: `hbctool/hbc/hbc84/__init__.py:16-200()`

For a granular breakdown of class methods, buffer decoding logic, and format updates in recent Hermes releases, see [HBC84 and HBC85 Modules](#4.3).

Sources: `hbctool/hbc/hbc84/__init__.py:16-234()`

---

## 4.4 Legacy Modules: HBC59, HBC62, HBC74, HBC76

Older version handlers (`HBC59`, `HBC62`, `HBC74`, `HBC76`) maintain compatibility with legacy React Native deployments. While they share the core `parse`/`export` and `disassemble`/`assemble` interfaces, their underlying binary structures, header layouts, and instruction sets differ significantly from modern versions.

For historical layout specifications, legacy opcode definitions, and migration nuances, see [Legacy Modules: HBC59, HBC62, HBC74, HBC76](#4.4).

Sources: `hbctool/hbc/__init__.py:5-8()`

---

## 4.5 Adding Support for a New Bytecode Version

Adding support for a newly released Hermes bytecode version requires introducing a new package directory under `hbctool/hbc/`. The implementation process involves:
1. Copying the raw Hermes header and definition files (`BytecodeList.def`) into `raw/`.
2. Executing `opcode_generator.py` to auto-generate `data/opcode.json` [hbctool/hbc/hbc84/tool/opcode_generator.py:1-93()]().
3. Authoring `data/structure.json` to define binary headers and tables.
4. Implementing `parser.py` and `translator.py`.
5. Registering the new version handler class in the central `HBC` version map inside `hbctool/hbc/__init__.py` [hbctool/hbc/__init__.py:18-25]().
6. Providing validation test suites and example fixtures.

For a step-by-step tutorial on implementing a new version module, see [Adding Support for a New Bytecode Version](#4.5).

Sources: `hbctool/hbc/__init__.py:18-25()`, `hbctool/hbc/hbc84/tool/opcode_generator.py:1-93()`

---

