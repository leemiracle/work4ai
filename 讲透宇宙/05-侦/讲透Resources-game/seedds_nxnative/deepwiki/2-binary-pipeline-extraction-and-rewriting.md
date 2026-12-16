<!-- source: DeepWiki mcp.deepwiki.com · repo seedds/nxnative · page 2 Binary Pipeline: Extraction and Rewriting · fetched 2026-11-16 -->

# Binary Pipeline: Extraction and Rewriting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dm/games/0100A00019DE0000/README.md](dm/games/0100A00019DE0000/README.md)
- [dm/games/0100A00019DE0000/game.tsv](dm/games/0100A00019DE0000/game.tsv)
- [dm/games/0100A00019DE0000/patches.py](dm/games/0100A00019DE0000/patches.py)
- [dm/games/0100BA4026E94000/README.md](dm/games/0100BA4026E94000/README.md)
- [dm/ios/tests/test_cpu_target.py](dm/ios/tests/test_cpu_target.py)
- [dm/ios/tools/compile_check.py](dm/ios/tools/compile_check.py)
- [dm/tools/docs_patches.py](dm/tools/docs_patches.py)
- [dm/tools/nso_match.py](dm/tools/nso_match.py)
- [dm/tools/nx_extract/Program.cs](dm/tools/nx_extract/Program.cs)
- [dm/tools/patch_nso.py](dm/tools/patch_nso.py)
- [dm/tools/romfs_image.py](dm/tools/romfs_image.py)
- [dm/tools/sdk_patches.py](dm/tools/sdk_patches.py)
- [dm/tools/tests/test_jump_copies.py](dm/tools/tests/test_jump_copies.py)
- [dm/tools/tests/test_nso_match.py](dm/tools/tests/test_nso_match.py)
- [dm/tools/tests/test_nsp_dump.py](dm/tools/tests/test_nsp_dump.py)
- [dm/tools/tests/test_nsp_external_drive.py](dm/tools/tests/test_nsp_external_drive.py)
- [dm/tools/tests/test_nsp_nsz.py](dm/tools/tests/test_nsp_nsz.py)
- [dm/tools/tests/test_nsp_nup.py](dm/tools/tests/test_nsp_nup.py)
- [dm/tools/tests/test_nsp_scan.py](dm/tools/tests/test_nsp_scan.py)
- [dm/tools/tests/test_patches.py](dm/tools/tests/test_patches.py)
- [dm/tools/tests/test_romfs_image.py](dm/tools/tests/test_romfs_image.py)
- [docs/agents/game-patches.md](docs/agents/game-patches.md)
- [docs/reference/memory.md](docs/reference/memory.md)
- [docs/reference/packing.md](docs/reference/packing.md)
- [docs/reference/rewriter.md](docs/reference/rewriter.md)
- [scripts/pack_dump.py](scripts/pack_dump.py)
- [scripts/pack_nup.py](scripts/pack_nup.py)
- [scripts/push_romfs.sh](scripts/push_romfs.sh)

</details>



## Purpose and Scope

The binary pipeline is the foundational ingestion and transformation mechanism of `nxnative`. It bridges the gap between commercial Nintendo Switch distribution formats (NSP containers, NCA archives, and compressed NSO ELF modules) and a native execution environment on Apple Silicon (macOS and iOS). Because Nintendo Switch titles target Horizon OS and ARM64-v8a with specific system register assumptions, SVC conventions, and memory layouts, raw binaries cannot execute directly on Apple platforms. 

The binary pipeline solves this through a three-stage process:
1. **Extraction & Survey**: Unpacking cryptographic containers via `nx_extract`, extracting code and data, and performing static analyses to profile imports and instruction profiles [dm/tools/nx_extract/Program.cs:1-15]().
2. **Rewriting (`patch_nso.py`)**: Transforming guest instruction streams to replace Horizon-specific traps, system registers, and SVCs with host-compatible alternatives [dm/tools/patch_nso.py:1-15]().
3. **Loading & Relocation (`loader.c`)**: Managing virtual memory layout, resolving ELF relocations (such as `DT_RELR`), and establishing the guest-host boundary.

For deep technical details, see the child pages:
- [NSP/NCA Extraction and Static Survey](#2.1)
- [The NSO Rewriter (patch_nso.py)](#2.2)
- [Module Loading and Memory Layout](#2.3)

Sources: [dm/tools/nx_extract/Program.cs:1-15](), [dm/tools/patch_nso.py:1-15]()

---

## Pipeline Architecture

The following diagram maps the natural language pipeline stages to the concrete code entities responsible for executing them:

Title: Binary Pipeline Execution Flow from NSP to Host Runtime

```mermaid
graph TD
  NSP[""NSP Container / Ticket""] -->|Extraction| Extractor[""Program.cs / nx_extract""]
  Extractor --> NCA[""Program NCA (ExeFS & RomFS)""]
  NCA --> Decompress[""nso.py / nso2elf.py""]
  Decompress --> NSO[""Raw NSO / ELF Modules""]
  NSO --> Census[""insn_census.py & nso_syms.py""]
  NSO --> Rewriter[""patch_nso.py""]
  Census --> Rewriter
  Rewriter --> Patched[""*.patched.bin & Fixup Tables""]
  Patched --> Loader[""loader.c (Memory & DT_RELR)""]
  Loader --> Host[""Native Host Runtime""]

  subgraph "Code Entity Space"
    Extractor
    Decompress
    Census
    Rewriter
    Loader
  end
```
Sources: [dm/tools/nx_extract/Program.cs:1-15](), [dm/tools/patch_nso.py:1-15]()

---

## 2.1. NSP/NCA Extraction and Static Survey

Before any code can be rewritten or executed, game archives must be safely decrypted and unpacked. Commercial Switch titles are distributed as Nintendo Submission Packages (NSP) containing Program NCAs, control data (NACP), tickets, and cryptographic certificates. The extraction pipeline uses custom C# utilities (`nx_extract` implemented in `Program.cs`) built on LibHac alongside underlying `hactool` flows to process encrypted contents using user-supplied keys (`prod.keys` and title keys) [dm/tools/nx_extract/Program.cs:1-48]().

Once extracted, static survey tools (`insn_census.py`, `nso_syms.py`, and `nso2elf.py`) inspect the decompressed NSO modules. They generate static surveys that catalog dynamic imports, count instructions requiring rewriting (such as `svc` calls or exclusive load/store monitors), and identify NVN graphics entry points via Global Offset Table (GOT) analysis. RomFS images can be packed or unpacked efficiently using `romfs_image.py` and queried through `romfs.py` [dm/tools/romfs.py:1-25]().

For detailed workflows, tools, and output descriptions, see [NSP/NCA Extraction and Static Survey](#2.1).

Sources: [dm/tools/nx_extract/Program.cs:1-48](), [dm/tools/romfs.py:1-25]()

---

## 2.2. The NSO Rewriter (`patch_nso.py`)

The core binary transformation step is performed by `dm/tools/patch_nso.py`. Horizon OS binaries make heavy use of platform-specific features that violate Apple Silicon's application binary interface (ABI) or lack host equivalents. The rewriter processes raw NSO sections and modifies instruction sequences in-place:
- **System Registers & Thread Slots**: Rewrites references to `x18`, `mrs tpidr_el0`, `mrs tpidrro_el0`, and timer reads (`cntpct_el0`) to route through thread-local storage key pages [dm/tools/patch_nso.py:3-10]().
- **SVC Interception**: Converts `svc #n` instructions into host gates that vector control into the `dmhost` runtime [dm/tools/patch_nso.py:7]().
- **Safety & Verification**: Applies strict build-ID-restricted instruction assertions ("cuts") and observation hooks ("obs") to patch out networking checks, adjust heap constraints, and enable host-native execution routines [dm/tools/patch_nso.py:8-13](). Update-resilient function matching is handled via `nso_match.py` [docs/reference/rewriter.md:16-27]().

Title: NSO Rewriter Pipeline Steps in patch_nso.py

```mermaid
graph TD
  RawNSO[""Raw NSO Image""] --> Parse[""Header & Segment Parsing""]
  Parse --> Scan[""Instruction Scanning (Capstone)""]
  Scan --> Rewrite[""Instruction Rewriting (x18, tpidr, svc)""]
  Rewrite --> Tables[""Generate Cuts / Gates / Sites / Obs Tables""]
  Tables --> Output[""*.patched.bin & Fixup TSVs""]

  subgraph "patch_nso.py Operations"
    Scan
    Rewrite
    Tables
  end
```
Sources: [dm/tools/patch_nso.py:1-44](), [docs/reference/rewriter.md:16-27]()

For complete documentation on instruction translation, branch range constraints, key page layouts, and helper modules, see [The NSO Rewriter (patch_nso.py)](#2.2).

Sources: [dm/tools/patch_nso.py:1-44](), [docs/reference/rewriter.md:1-27]()

---

## 2.3. Module Loading and Memory Layout

The output of the rewriter—consisting of patched code segments and metadata tables—is prepared for runtime execution by the loader (`loader.c`). The loader establishes the virtual memory topology required by the guest application on macOS and iOS, taking into account large static heaps (such as NSO BSS segments spanning gigabytes) and specialized address regions [dm/tools/patch_nso.py:36-39]().

Key responsibilities of the loader subsystem include:
- **Relocation Processing**: Handling modern ELF relocation formats, specifically `DT_RELR`, to efficiently rebase pointers within patched images.
- **Address Space Partitioning**: Reserving address space regions for code, data, alias mapping, and big-stack configurations.
- **Fault Reporting**: Integrating with host signal handlers to deliver detailed guest backtraces, register states, and stack scans during crashes.

For detailed memory maps, relocation logic, core data structures (`dm.h`), and crash handler integration, see [Module Loading and Memory Layout](#2.3).

Sources: [dm/tools/patch_nso.py:36-39]()

---

