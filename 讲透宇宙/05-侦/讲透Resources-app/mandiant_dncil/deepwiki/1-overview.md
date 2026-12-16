<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/dncil · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE.txt](LICENSE.txt)
- [README.md](README.md)
- [dncil/__init__.py](dncil/__init__.py)

</details>



`dncil` is a pure-Python Common Intermediate Language (`CIL`) disassembly library designed to parse headers, instructions, and exception handlers of `.NET` managed methods [README.md:9](). By providing a Python-native alternative to C#-based libraries like `dnlib`, `dncil` enables developers to analyze `.NET` binaries programmatically without requiring a `C#` development environment or runtime [README.md:11-15](), while serving as a direct port of core CIL parsing routines inspired by `dnlib` [README.md:139]().

## Scope and Design Goals

The primary goal of `dncil` is to bridge the gap between `.NET` managed execution concepts and Python-based security research, static analysis, and tooling pipelines. It focuses exclusively on method body disassembly and structure representation rather than full PE file loading or high-level metadata editing. 

When analyzing real-world binaries, `dncil` is typically paired with PE metadata parsing libraries like `dnfile` to locate managed methods via Relative Virtual Addresses (RVAs) and resolve metadata tokens [README.md:19-35](). The library exposes an object-oriented API where managed method bodies are represented by `CilMethodBody` [README.md:50]() and individual instructions are represented by `Instruction` [README.md:71]().

```mermaid
graph TD
    DNFile["dnfile"] -->|ResolvesMethodRVA| MethodBytes["BytesStream"]
    MethodBytes -->|ParsedBy| MethodReader["CilMethodBodyReaderBase"]
    MethodReader -->|Instantiates| MethodBody["CilMethodBody"]
    MethodBody -->|Contains| InsnList["Instruction"]
    OpCodeTable["OpCodes"] -->|DecodesMnemonic| InsnList
```
Sources: [README.md:9-72](), [README.md:139]()

## Child Pages and Documentation Structure

Because `dncil` is structured around modular disassembly components, this wiki is divided into focused child pages:

- [Getting Started](#1.1) — Details installation via `pip`, Python version requirements, development extras installation, and a minimal usage example reading a method body directly from bytes.
- [Example Scripts](#1.2) — Provides a walkthrough of `scripts/print_cil_from_bytes.py` and `scripts/print_cil_from_dn_file.py`, detailing the `dnfile` adapter reader and metadata token resolution.

Sources: [README.md:1-139]()

---

