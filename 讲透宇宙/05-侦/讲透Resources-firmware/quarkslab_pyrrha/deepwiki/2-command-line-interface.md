<!-- source: DeepWiki mcp.deepwiki.com · repo quarkslab/pyrrha · page 2 Command-Line Interface · fetched 2026-11-16 -->

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [src/pyrrha_mapper/__init__.py](src/pyrrha_mapper/__init__.py)
- [src/pyrrha_mapper/__main__.py](src/pyrrha_mapper/__main__.py)
- [src/pyrrha_mapper/types.py](src/pyrrha_mapper/types.py)

</details>



This page provides a high-level overview of the `pyrrha` command-line interface (CLI) subsystem, covering the main `click` group structure, shared option decorators, the database and logging lifecycle, and an introduction to the available subcommands. 

For deep technical details on parameter injection, setup helpers, and specific subcommand behaviors, see the child pages:
- [CLI Options, MapperCommand and Setup Helpers](#2.1)
- [Commands: fs, fs-cg, decomp](#2.2)

---

## The `pyrrha` Click Group and Entry Point

The `pyrrha` CLI is built using `rich-click` [src/pyrrha_mapper/__main__.py:25]() and is registered as a console script entry point in project metadata [pyproject.toml:60-61](). It groups firmware analysis workflows into discrete mapper commands that interact with disassembler backends and output `numbat` databases [src/pyrrha_mapper/__main__.py:27-38]().

```mermaid
graph TD
    User["User CLI Invocation"] --> Entry["pyrrha (:pyrrha)"]
    Entry --> Group["click.Group"]
    Group --> CmdMapper["MapperCommand"]
    CmdMapper --> SubFs["fs subcommand"]
    CmdMapper --> SubFSCG["fs-cg subcommand"]
    CmdMapper --> SubDecomp["decomp subcommand"]

    style User fill:none,stroke:#333,stroke-width:2px
    style Entry fill:none,stroke:#333,stroke-width:2px
    style Group fill:none,stroke:#333,stroke-width:2px
    style CmdMapper fill:none,stroke:#333,stroke-width:2px
```
*Figure 1: CLI execution and command group architecture mapping user input to `MapperCommand` and subcommands.*

Sources: `src/pyrrha_mapper/__main__.py:25-38`, `pyproject.toml:60-61`

---

## Shared Option Decorators and Configuration Lifecycle

To maintain consistency across all firmware mapping tools, `pyrrha` implements a set of reusable decorators and a custom `click.RichCommand` subclass named `MapperCommand` [src/pyrrha_mapper/__main__.py:45-198](). These inject standard parameters such as database paths (`--db`), parallel execution limits (`--jobs`), backend selection (`--backend`), and conflict resolution strategies [src/pyrrha_mapper/__main__.py:45-145, 198-222]().

```mermaid
graph LR
    Opts["Shared Decorators"] --> Dec1["jobs_option"]
    Opts --> Dec2["backend_option"]
    Opts --> Dec3["resolve_duplicates_options"]
    Opts --> Dec4["option_panels"]
    
    Dec1 --> MC["MapperCommand"]
    Dec2 --> MC
    Dec3 --> MC
    Dec4 --> MC
    
    MC --> Env["Environment Resolution (IDADIR / GHIDRA_INSTALL_DIR)"]

    style Opts fill:none,stroke:#333,stroke-width:2px
    style MC fill:none,stroke:#333,stroke-width:2px
```
*Figure 2: Option decorator composition flow into `MapperCommand` and environment resolution.*

For detailed information on how `MapperCommand` injects parameters, how `resolve_backend` handles environment variables like `IDADIR` and `GHIDRA_INSTALL_DIR`, and how logging and database initialization helpers operate, see [CLI Options, MapperCommand and Setup Helpers](#2.1).

Sources: `src/pyrrha_mapper/__main__.py:45-145`, `src/pyrrha_mapper/__main__.py:198-222`

---

## Subcommands Overview

The `pyrrha` CLI exposes three core mapping subcommands corresponding to distinct firmware analysis phases [src/pyrrha_mapper/__main__.py:30-38]():

| Subcommand | Description | Primary Mapper Class |
| :--- | :--- | :--- |
| `fs` | Parses filesystem structures, imports, and symlinks. | `FileSystemImportsMapper` [src/pyrrha_mapper/__main__.py:32]() |
| `fs-cg` | Resolves cross-binary call graphs across filesystem images. | `InterImageCGMapper` [src/pyrrha_mapper/__main__.py:35]() |
| `decomp` | Indexes disassembler functions, call graphs, and decompilation. | `IdaDecompilMapper` / `GhidraDecompilMapper` [src/pyrrha_mapper/__main__.py:33-34]() |

For comprehensive documentation on each subcommand's specific argument requirements, execution behavior, output formats, and underlying mapper classes, see [Commands: fs, fs-cg, decomp](#2.2).

Sources: `src/pyrrha_mapper/__main__.py:30-38`

---

