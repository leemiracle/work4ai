<!-- source: DeepWiki mcp.deepwiki.com · repo marcosd4h/DeepExtractIDA · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ida-plugin.json](ida-plugin.json)

</details>



DeepExtract is an IDA Pro 9.x plugin designed to extract comprehensive structural context from compiled Portable Executable (PE) binaries into structured SQLite databases and AI-ready C++ and assembly artifacts [README.md:1-9, ida-plugin.json:3-16]. By translating binary analysis into formats consumable by AI coding agents (such as Claude Code, Codex, and Cursor) and automated pipelines, DeepExtract bridges the gap between compiled code and modern developer tooling [README.md:1-10, ida-plugin.json:16-54].

The plugin is defined by its manifest metadata [ida-plugin.json:1-12] and operates via an automated extraction pipeline that parses binary headers, disassembles code, invokes the Hex-Rays decompiler, and extracts advanced metrics like cross-references, control flow structures, loops, vtables, and dangerous API calls [README.md:13-42, README.md:81-103].

## High-Level Architecture

The DeepExtract architecture coordinates binary loading, extraction, and artifact generation across interactive GUI sessions and automated headless pipelines [README.md:7-42].

```mermaid
graph TD
    PEBinary["PE Binary (.exe/.dll/.sys)"] --> IDACore["IDA Pro 9.x Analysis Engine"]
    IDACore --> PluginEntry["main.py (PLUGIN_ENTRY)"]
    PluginEntry --> Pipeline["pe_context_extractor.py"]
    Pipeline --> StorageLayer["SQLite Database"]
    Pipeline --> Artifacts["cpp_generator.py & asm_generator.py"]
```
Sources: `README.md:13-28`, `ida-plugin.json:3-6`

## Core Subsystems and Child Pages

DeepExtract's functionality is organized into modular subsystems. As a parent overview, this page introduces the primary modules and points to their respective child pages for detailed specifications:

- **[Getting Started & Installation](#1.1)**: Covers IDA Pro version requirements (v9.0–v9.3), plugin installation via `ida-plugin.json`, bundled dependencies such as `pefile`, and plugin menu integration [ida-plugin.json:7-15, ida-plugin.json:55-55].
- **[Execution Modes: GUI vs Headless](#1.2)**: Details the entry point arbitration in `main.py`, handling interactive dialogs inside the IDA GUI versus automated command-line execution using `-S` flags [README.md:52-58, ida-plugin.json:5-5].
- **[Configuration and CLI Flags](#1.3)**: Explains the analysis configuration data structures, argument parsing, feature toggles, and logging utilities used to control pipeline behavior.

## System-to-Code Mapping

To assist with code navigation, the following diagram maps conceptual system boundaries to their corresponding implementation files:

```mermaid
graph LR
    ConceptManifest["Plugin Manifest & Metadata"] --> CodeManifest["ida-plugin.json"]
    ConceptEntry["Plugin Entry Point"] --> CodeEntry["main.py"]
    ConceptPipeline["Extraction Orchestrator"] --> CodePipeline["pe_context_extractor.py"]
    ConceptCodeOutput["C++ & ASM Generation"] --> CodeGen["cpp_generator.py & asm_generator.py"]
```
Sources: `README.md:1-42`, `ida-plugin.json:1-65`

For further details on specific pipeline phases, database schemas, output generators, and batch automation workflows, consult the respective child pages and reference sections.

---

