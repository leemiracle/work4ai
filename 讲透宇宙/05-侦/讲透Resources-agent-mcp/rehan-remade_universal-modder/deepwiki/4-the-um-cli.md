<!-- source: DeepWiki mcp.deepwiki.com · repo rehan-remade/universal-modder · page 4 The `um` CLI · fetched 2026-11-16 -->

# The `um` CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/mod-any-game/references/engines/zengin.md](.agents/skills/mod-any-game/references/engines/zengin.md)
- [.claude/skills/mod-any-game/references/engines/zengin.md](.claude/skills/mod-any-game/references/engines/zengin.md)
- [skills/mod-any-game/references/engines/zengin.md](skills/mod-any-game/references/engines/zengin.md)
- [tests/test_kb_search_hits.py](tests/test_kb_search_hits.py)
- [tests/test_um.py](tests/test_um.py)
- [um/cli.py](um/cli.py)
- [um/kb.py](um/kb.py)
- [um/publish.py](um/publish.py)
- [um/scan.py](um/scan.py)

</details>



The `um` CLI is the central command-line interface for the universal-modder project, implemented as a Python package located in the `um/` directory [um/cli.py:1-36](). It orchestrates various command groups using Python's `argparse` for subcommand dispatching, and provides shared helper utilities to support modding workflows across scanning, asset pipeline, video production, publishing, and knowledge base interaction.

## Purpose and Scope

The `um` CLI serves as the principal entry point that unifies the diverse tooling and workflows in universal-modder. It enables operations ranging from game engine fingerprinting and backup snapshotting, through asset generation and rendering, to video editing, publishing validations, and knowledge base management. 

To maintain clarity and modularity, this page provides a high-level overview of the architecture and command group organization of the `um` CLI. Detailed explanations of the core command groups and their commands are available in child pages:

- For scan, backup, and Windows control tools, see [Scan, Backup and Windows Control](#4.1).
- For fal generation, sprite operations, and 3D asset pipelines, see [fal Generation and Asset Pipeline Commands](#4.2).
- For video production, publishing checks, and knowledge-base workflows, see [Video, Publish and Knowledge-Base Commands](#4.3).

---

## CLI Architecture and Group Dispatch

The CLI entry point `um/cli.py` initializes an `argparse.ArgumentParser`, reconfigures standard output streams for robust UTF-8 handling, and dynamically imports command group modules to register their respective subcommands [um/cli.py:13-32](). 

The registered command groups defined in `um/cli.py` are `scan`, `fal`, `comfy`, `sprite`, `render3d`, `video`, `win`, `backup`, `publish`, and `kb` [um/cli.py:10]().

### Diagram: CLI Architecture and Command Group Dispatch

```mermaid
graph TD
  cli_entry[""um.cli.main()""] --> arg_parser[""argparse.ArgumentParser""]
  arg_parser --> dynamic_import[""importlib.import_module(um.{g})""]
  dynamic_import --> scan_mod[""um.scan (Scan & Win)""]
  dynamic_import --> fal_mod[""um.fal & um.comfy (Assets)""]
  dynamic_import --> kb_mod[""um.kb & um.publish (Publish & KB)""]
```

Sources: `um/cli.py:1-37`()

---

## Command Groups Overview

The `um` CLI organizes functionality into 10 core command groups:

- **`scan` & `win` & `backup`:** Fingerprint engines, store/anti-cheat detection, save game backup snapshots, and Windows system/PowerShell controls. For details, see [Scan, Backup and Windows Control](#4.1).
- **`fal` & `comfy` & `sprite` & `render3d`:** fal REST wrapper, model catalog, local ComfyUI fallbacks, image operations, and Blender GLB-to-sprite rendering. For details, see [fal Generation and Asset Pipeline Commands](#4.2).
- **`video` & `publish` & `kb`:** Contact sheets, EDL compilation, muxing, publish guardrails linting, and knowledge base synchronization/searching. For details, see [Video, Publish and Knowledge-Base Commands](#4.3).

Sources: `um/cli.py:10-25`(), `um/scan.py:1-10`(), `um/kb.py:1-15`(), `um/publish.py:1-13`()

---

## Diagram: Natural Language Space to Code Entity Space

This diagram bridges user-facing command groups to their underlying Python implementation modules within the `um/` package.

```mermaid
graph LR
  subgraph "Natural Language Space"
    NL_Scan[""Scan & Recon Commands""]
    NL_KB[""Knowledge Base Commands""]
    NL_Pub[""Publish Check Guardrails""]
  end

  subgraph "Code Entity Space"
    Code_Cli[""um/cli.py""]
    Code_Scan[""um/scan.py""]
    Code_Kb[""um/kb.py""]
    Code_Pub[""um/publish.py""]
  end

  NL_Scan --> Code_Scan
  NL_KB --> Code_Kb
  NL_Pub --> Code_Pub
  Code_Cli --> Code_Scan
  Code_Cli --> Code_Kb
  Code_Cli --> Code_Pub

  classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Sources: `um/cli.py:10-25`(), `um/scan.py:1-10`(), `um/kb.py:1-15`(), `um/publish.py:1-13`()

---

## See Also: Child Pages for Command Group Details

- [Scan, Backup and Windows Control](#4.1)
- [fal Generation and Asset Pipeline Commands](#4.2)
- [Video, Publish and Knowledge-Base Commands](#4.3)

---

Sources:  
`um/cli.py:1-37`, `um/scan.py:1-10`, `um/kb.py:1-15`, `um/publish.py:1-13`

---

