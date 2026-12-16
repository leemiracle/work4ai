<!-- source: DeepWiki mcp.deepwiki.com · repo nccgroup/ghidra-nanomips · page 2 Language Module Architecture · fetched 2026-11-16 -->

# Language Module Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/buildLanguage.xml](data/buildLanguage.xml)
- [data/languages/nanomips.ldefs](data/languages/nanomips.ldefs)
- [data/languages/nanomips.opinion](data/languages/nanomips.opinion)
- [data/sleighArgs.txt](data/sleighArgs.txt)

</details>



This page details how Ghidra language modules are assembled for the nanoMIPS architecture. Ghidra language definitions tie together processor specifications, compiler calling conventions, register and memory spaces, and SLEIGH instruction translation rules into a unified binary analysis target.

---

## Architecture Overview and Component Assembly

The language module relies on several configuration files, build scripts, and processor description files stored under the `data/` directory. These components dictate how Ghidra recognizes, decodes, and analyzes nanoMIPS binaries.

### Component Relationship Diagram

```mermaid
graph TD
    Def["nanomips.ldefs"] -->|Registers| SLA["nanomips.slaspec"]
    Def -->|ABI/Stack| CSC[nanomips.cspec]
    Def -->|PC/Context| PSC[nanomips.pspec]
    SLA -->|Compiles to| SLA_BIN["nanomips.sla"]
    Build["buildLanguage.xml"] -->|Invokes Sleigh Compiler| SLA_BIN
    Args["sleighArgs.txt"] -->|Compiler Flags| Build
    Opn["nanomips.opinion"] -->|ELF Mapping| GhidraLoader[Ghidra Importer]

    subgraph "Code Entity Space"
        Def
        SLA
        CSC
        PSC
        SLA_BIN
        Build
        Args
        Opn
    end
```
*Sources: [data/languages/nanomips.ldefs:1-19](), [data/buildLanguage.xml:1-50](), [data/sleighArgs.txt:1-7](), [data/languages/nanomips.opinion:1-1-13]()*

---

## 2.1 Processor & Compiler Specs

Processor specifications (`.pspec`) and compiler specifications (`.cspec`) define run-time environment parameters such as program counters, stack layout, register preservation rules, and function calling conventions. 

For full technical details on register contexts, default base addresses, stack pointers, and function parameter passing semantics, see [Processor & Compiler Specs](#2.1).

*Sources: [data/languages/nanomips.ldefs:13-16]()*

---

## 2.2 Register & Memory Model (slaspec)

The core translation engine uses SLEIGH source files (`.slaspec` and `.sinc`) to define address spaces, General Purpose Registers (GPRs), Coprocessor 0 (`CP0`) registers, bitranges, and execution context flags. 

For comprehensive breakdowns of address spaces, register definitions, and file inclusion hierarchies, see [Register & Memory Model (slaspec)](#2.2).

*Sources: [data/languages/nanomips.ldefs:12]() *

---

## 2.3 Language Registration and Loader Hints

Language modules are integrated into Ghidra using language definition files (`.ldefs`), importer mapping rules (`.opinion`), build scripts (`buildLanguage.xml`), and compiler argument templates (`sleighArgs.txt`).

### Language Definition Entries

The `nanomips.ldefs` file declares the processor identity, endianness, word size, and references to the compiled `.sla` file, processor specification, and compiler specification:

```xml
   <language processor="nanoMIPS"
            endian="little"
            size="32"
            variant="default"
            version="1.0"
            slafile="nanomips.sla"
            processorspec="nanomips.pspec"
            id="nanomips:LE:32:default">
    <description>nanoMIPS Language Module</description>
    <compiler name="default" spec="nanomips.cspec" id="default"/>
  </language> 
```
*Sources: [data/languages/nanomips.ldefs:7-17]()*

### Sleigh Compilation and Build Configuration

The translation of SLEIGH source code into binary `.sla` files is automated via Apache Ant using `buildLanguage.xml`. The compiler reads argument preferences from `sleighArgs.txt`:

```
# Add sleigh compiler options to this file (one per line)
-t
```
*Sources: [data/sleighArgs.txt:1-7](), [data/buildLanguage.xml:37-46]()*

### Loader Mapping (`.opinion`)

ELF binary loaders use opinion files to map machine identifiers (such as ELF e_machine or processor flags) to the correct Ghidra language ID (`nanomips:LE:32:default`). 

For full details on registration entries, ELF mapping constraints, and Ant compilation targets, see [Language Registration and Loader Hints](#2.3).

*Sources: [data/languages/nanomips.ldefs:1-19](), [data/languages/nanomips.opinion:1-12](), [data/buildLanguage.xml:1-50]()*

---

