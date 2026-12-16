<!-- source: DeepWiki mcp.deepwiki.com · repo CheckPointSW/Karta · page 4 Source Analysis & Config Compilation · fetched 2026-11-16 -->

# Source Analysis & Config Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/Compiling a configuration.md](docs/Compiling a configuration.md)
- [docs/Supporting a new library.md](docs/Supporting a new library.md)
- [src/karta_analyze_src.py](src/karta_analyze_src.py)

</details>



## Purpose & Scope

The **Source Analysis & Config Compilation** subsystem is responsible for translating compiled open-source libraries into structured, version-specific JSON configuration files used by Karta's matching engine [docs/Compiling a configuration.md:21-24](). Because Karta is a source-code assisted matching framework, it requires precise structural definitions of libraries—including function call graphs, file boundaries, and anchors—derived directly from compiled artifacts (`.o`, `.obj`, `.a`, or `.lib` files) [docs/Compiling a configuration.md:8-11]().

This parent page provides a high-level overview of the compilation pipeline, per-file analysis, archive parsing, and the resulting configuration storage format. For in-depth technical mechanics, refer to the child sections linked below:
- [karta_analyze_src Pipeline](#4.1) — Covers the CLI orchestrator script, archive and object file scanning, anchor selection, and final JSON output generation.
- [Per-File Analysis and Archive Parsing](#4.2) — Covers `analyze_src_file.py` state file generation and `ar_parser.py` static library parsing.
- [Configs and Compilation Guidelines](#4.3) — Covers the `configs/*.json` schema structure and `compilations/*.txt` build flag instructions.

```mermaid
graph TD
    sub-title["Compilation Pipeline Overview"]
    SourceArtifacts["StaticLibraryAndObjectFiles"] -->|locateFiles| Orchestrator["karta_analyze_src.py"]
    Orchestrator -->|getArchiveFiles| ArchiveParser["ar_parser.py"]
    Orchestrator -->|createDatabaseAndExecute| Disassembler["ida_cmd_api.IdaCMD"]
    Disassembler -->|emitState| StateFiles["StateJSONFiles"]
    StateFiles -->|parseFileStatsAndResolve| FunctionContexts["function_context.py"]
    FunctionContexts --> OutputConfig["JSONConfigs_configs_json"]
```
Sources: [src/karta_analyze_src.py:1-155](), [docs/Compiling a configuration.md:8-52]()

---

## 4.1. karta_analyze_src Pipeline

The pipeline is coordinated by `src/karta_analyze_src.py`, which acts as the primary command-line interface for compiling library configurations [docs/Compiling a configuration.md:16-24](). It accepts a target library name, version string, and a set of directories or static library archives [docs/Compiling a configuration.md:26-31](). 

The script iterates through archive members or directory listings using `locateFiles()`, invokes the disassembler backend to analyze individual object files, collects per-file metrics, resolves unknown cross-file references via `resolveUnknowns()`, and compiles the aggregate data into a versioned JSON config [src/karta_analyze_src.py:28-154]().

For details, see [karta_analyze_src Pipeline](#4.1).

Sources: [src/karta_analyze_src.py:28-154](), [docs/Compiling a configuration.md:16-38]()

---

## 4.2. Per-File Analysis and Archive Parsing

To process compiled libraries accurately, Karta must inspect individual translation units and unpack static archives [docs/Compiling a configuration.md:8-11](). Archive parsing is handled by `ar_parser.py` to extract member file lists from Unix static archives (`.a`) or compatible formats [src/karta_analyze_src.py:3](). 

Each object file is loaded into a disassembler database where helper scripts analyze functions, calculate metrics, and serialize intermediate state data [src/karta_analyze_src.py:48-56](). These state files are then read back by `karta_analyze_src.py` to construct unified function contexts [src/karta_analyze_src.py:129-144]().

For details, see [Per-File Analysis and Archive Parsing](#4.2).

Sources: [src/karta_analyze_src.py:3](), [src/karta_analyze_src.py:48-144]()

---

## 4.3. Configs and Compilation Guidelines

The ultimate output of the analysis pipeline is a structured JSON configuration file stored under the `configs/` directory, named according to the library and version [docs/Compiling a configuration.md:50-52](). These configurations supply the knowledge base required by Karta's matcher at runtime.

Additionally, because reproducible builds are critical for accurate anchor generation, developers maintain build documentation under `compilations/*.txt` specifying exact compiler flags, environment setups, and configuration options [docs/Supporting a new library.md:7]().

For details, see [Configs and Compilation Guidelines](#4.3).

```mermaid
graph TD
    sub-title["Analysis Subsystem Architecture"]
    CLI["karta_analyze_src.py"] --> ArchiveParser["ar_parser.py"]
    CLI --> DisasCmd["ida_cmd_api.IdaCMD"]
    DisasCmd --> StateFile["StateJSONFile"]
    StateFile --> ParseStats["parseFileStats"]
    ParseStats --> Resolve["resolveUnknowns"]
    Resolve --> OutputConfig["configs_json_files"]
```
Sources: [src/karta_analyze_src.py:28-154](), [docs/Compiling a configuration.md:50-52](), [docs/Supporting a new library.md:7]()

---

