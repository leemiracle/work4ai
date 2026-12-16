<!-- source: DeepWiki mcp.deepwiki.com · repo i12bp8/decomp.wtf · page 3 ROM Analysis and Platform Support · fetched 2026-11-16 -->

# ROM Analysis and Platform Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/decompnet/rom/chd.py](src/decompnet/rom/chd.py)
- [src/decompnet/rom/detect.py](src/decompnet/rom/detect.py)
- [src/decompnet/rom/gba.py](src/decompnet/rom/gba.py)
- [src/decompnet/rom/n64code.py](src/decompnet/rom/n64code.py)
- [src/decompnet/rom/psx.py](src/decompnet/rom/psx.py)
- [src/decompnet/rom/split.py](src/decompnet/rom/split.py)
- [tests/test_chd.py](tests/test_chd.py)
- [tests/test_n64code.py](tests/test_n64code.py)

</details>



This page serves as a high-level overview of binary ingestion, platform detection, splitting, disassembly, target matching, and rebuildable export across supported platforms: Nintendo 64 (N64), PlayStation 1 (PSX), PlayStation 2 (PS2), Game Boy Advance (GBA), Nintendo DS (DS), GameCube (GC), and Wii [src/decompnet/rom/detect.py:1-15](). 

As a parent page, this document outlines the orchestration layers; for deep technical specifications, consult the child pages linked throughout.

```mermaid
Title: "BinaryIngestionPipeline"
graph TD
    A["RawBinaryInput"] --> B["detect.identify"]
    B --> C{"PlatformRegistry"}
    C -->|N64| D["n64.read_info"]
    C -->|PSX/PS2| E["psx.from_disc"]
    C -->|GBA| F["gba.read_info"]
    D --> G["split.split_function"]
    E --> H["overlays.find"]
    F --> I["gba.find_functions"]
```
Sources: [src/decompnet/rom/detect.py:1-69](), [src/decompnet/rom/split.py:37-60]()

---

## 3.1. ROM Detection and Splitting

Binary ingestion begins with `detect.identify()`, which inspects headers, magic bytes, or container formats to classify raw files, disc images (.iso, .bin), or compressed archives ([chd.py]()) into structured platform targets [src/decompnet/rom/detect.py:42-69](). 

Once identified, splitting extracts individual code segments, data symbols, and subroutines. For N64, `split.py` coordinates splat-driven segmentation [src/decompnet/rom/split.py:1-6](), while `n64code.py` discovers unreferenced overlay segments and packed routines [src/decompnet/rom/n64code.py:1-20](). For GBA binaries, `gba.py` drives the `luvdis` disassembler alongside prologue-hunting heuristics to map control flow graphs [src/decompnet/rom/gba.py:1-8].

For details, see [ROM Detection and Splitting](#3.1).

Sources: [src/decompnet/rom/detect.py:42-69](), [src/decompnet/rom/split.py:1-60](), [src/decompnet/rom/n64code.py:1-20](), [src/decompnet/rom/gba.py:1-8]()

---

## 3.2. Target Matching and Symbols

Matching functions against original ROM binaries requires rigorous instruction-level comparison and relocation normalization. Modules like `rom/match.py` and `match_arm.py` evaluate compiled object files against target slices, accounting for instruction reordering, register allocation differences, and address relocations. Symbol tables managed via `symbols.py` ensure consistent naming across attempts and fork verification tests.

For details, see [Target Matching and Symbols](#3.2).

Sources: [src/decompnet/rom/gba.py:131-150]()

---

## 3.3. Rebuildable Export

Decompilation projects must ultimately compile back into byte-for-byte identical binaries. The export pipeline handled by `export.py` and `export_build.py` serializes function states, linker scripts, and assets into standard, self-contained decompilation project directory trees. Pre-configured demo project templates reside under the `projects/` directory for validation.

For details, see [Rebuildable Export](#3.3).

Sources: [src/decompnet/rom/detect.py:1-85]()

---

## 3.4. Toolchains and Compilers

Building target binaries requires exact compiler versions (such as `mwcc`, `agbcc`, and target-specific `gcc` builds). The `toolchains.toml` registry and `toolchains.py` installer manage automated fetching, verification, and local setup [gba.py:47-48](). Compilation tasks are dispatched via `compiler.py`, supporting WSL bridging and containerized execution where host architectures differ.

```mermaid
Title: "CompilationAndToolchainDispatch"
graph TD
    A["RomFunction"] --> B["compiler.py"]
    B --> C["toolchains.toml"]
    C --> D["toolchains.ensure"]
    D --> E["export.py"]
    E --> F["export_build.py"]
    F --> G["RebuildableProjectTree"]
```
Sources: [src/decompnet/rom/split.py:37-50](), [src/decompnet/rom/gba.py:47-49]()

For details, see [Toolchains and Compilers](#3.4).

Sources: [src/decompnet/rom/gba.py:47-49]()

---

