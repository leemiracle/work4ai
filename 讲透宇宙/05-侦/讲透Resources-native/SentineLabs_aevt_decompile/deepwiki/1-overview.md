<!-- source: DeepWiki mcp.deepwiki.com · repo SentineLabs/aevt_decompile · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [aevt_decompile/main.m](aevt_decompile/main.m)

</details>



## Purpose and Scope

`aevt_decompile` is a command-line utility written in Objective-C designed to process and enrich the output of disassembled run-only AppleScript files (`aevt_decompile/main.m:11-13`, `README.md:5`). Because compiled or "run-only" AppleScript binaries conceal their source code and internal event structures, analysts rely on disassemblers to inspect bytecode execution. `aevt_decompile` bridges the gap between raw disassembler text and human-readable analysis by annotating Apple Event (`AEVT`) codes, decoding obfuscated strings, converting hard-coded hex numbers to decimals, and identifying targeted applications (`README.md:9-14`).

Sources: `aevt_decompile/main.m:11-15`, `README.md:5-14`

## Upstream Dependency and Malware Analysis Role

The tool serves as a secondary processing stage in macOS malware analysis workflows involving malicious AppleScripts (`aevt_decompile/main.m:11-13`, `README.md:7`). It does not parse binary AppleScripts directly; instead, it consumes text output produced by the upstream tool `applescript-disassembler` (`README.md:7`). 

```mermaid
graph TD
    A["RunOnlyAppleScript"] -->| "Disassembles via applescript-disassembler" | B["DisassemblerTextOutput"]
    B -->| "Parsed by main.m" | C["aevt_decompile"]
    C -->| "Outputs annotated script" | D["AnnotatedOutput"]

    classDef default stroke:#000,fill:#fff;
```
Sources: `aevt_decompile/main.m:11-21`, `README.md:5-8`

By mapping low-level tokens—such as `CNSTNT`, `FIXNUM`, `DESCRP`, and `PUSLIT`—to recognizable Apple Event terminology and readable ASCII strings, `aevt_decompile` assists security researchers in uncovering the intent of malicious run-only scripts (`aevt_decompile/main.m:58-70`, `README.md:9-14`).

Sources: `aevt_decompile/main.m:58-70`, `README.md:9-14`

## Child Pages

For further details on setup, execution, and analysis pipelines, refer to the following child pages:

- [Getting Started & Usage](#1.1) — Details on building the project with Xcode, CLI execution via `aevt_decompile <file>`, input file requirements, and output generation at `~/Desktop/<file>.out`.
- [Analysis Workflow](#1.2) — End-to-end instructions on disassembling run-only AppleScript samples, executing `aevt_decompile`, and interpreting the resulting annotations.

Sources: `aevt_decompile/main.m:17-22`, `README.md:9-20`

---

