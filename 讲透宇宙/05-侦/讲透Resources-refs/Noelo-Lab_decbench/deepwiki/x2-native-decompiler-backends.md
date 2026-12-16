<!-- source: DeepWiki mcp.deepwiki.com · repo Noelo-Lab/decbench · extra page Native Decompiler Backends · fetched 2026-11-16 -->

# Native Decompiler Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decbench/decompilers/dockerized.py](decbench/decompilers/dockerized.py)
- [decbench/decompilers/raw/__init__.py](decbench/decompilers/raw/__init__.py)
- [decbench/decompilers/raw/angr_raw.py](decbench/decompilers/raw/angr_raw.py)
- [decbench/decompilers/raw/binja_raw.py](decbench/decompilers/raw/binja_raw.py)
- [decbench/decompilers/raw/common.py](decbench/decompilers/raw/common.py)
- [decbench/decompilers/raw/ghidra_raw.py](decbench/decompilers/raw/ghidra_raw.py)
- [decbench/decompilers/raw/glaurung_raw.py](decbench/decompilers/raw/glaurung_raw.py)
- [decbench/decompilers/raw/ida_raw.py](decbench/decompilers/raw/ida_raw.py)
- [decbench/decompilers/raw/kuna_raw.py](decbench/decompilers/raw/kuna_raw.py)
- [decbench/decompilers/raw/manifold_raw.py](decbench/decompilers/raw/manifold_raw.py)
- [decbench/rendering/content/decompilers.toml](decbench/rendering/content/decompilers.toml)
- [decbench/rendering/content/site.toml](decbench/rendering/content/site.toml)
- [docker/README.md](docker/README.md)
- [docker/glaurung.Dockerfile](docker/glaurung.Dockerfile)
- [docker/manifold.Dockerfile](docker/manifold.Dockerfile)
- [docker/r2dec-decompile.py](docker/r2dec-decompile.py)
- [docs/decompilers.md](docs/decompilers.md)
- [tests/test_glaurung_decompilers.py](tests/test_glaurung_decompilers.py)
- [tests/test_manifold_backend.py](tests/test_manifold_backend.py)
- [tests/test_raw_line_provenance.py](tests/test_raw_line_provenance.py)
- [tests/test_text_filter.py](tests/test_text_filter.py)

</details>



The purpose of this page is to document the raw adapters, direct API drivers, CLI wrappers, and containerized execution layers used by DecBench to invoke native binary decompilers (`angr`, `ghidra`, `binja`, `ida`, `kuna`, `r2dec`, `reko`, `dewolf`, `glaurung`, and `manifold`). These backends translate binaries into normalized `DecompilationResult` structures containing address-mapped pseudocode, local/stack variables, and line-to-instruction provenance.

Sources: `docs/decompilers.md:1-25`(), `decbench/decompilers/raw/__init__.py:1-12()`

---

## 1. Decompiler Architecture & Registry Mapping

All native and raw decompiler backends inherit from the abstract base class `Decompiler` defined in `decbench/decompilers/base.py` and register themselves into the global registry via the `@register_decompiler` decorator (`decbench/decompilers/registry.py`). Common ELF bookkeeping tasks—such as resolving minimum virtual addresses (`elf_min_vaddr`), determining `.text` segment ranges, skipping PLT/CRT thunks, filtering target functions, and managing atomic progress checkpoints (`dump_progress`)—are centralized in `decbench/decompilers/raw/common.py`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_ANGR["angr Backend"]
        NL_GHIDRA["Ghidra Backend"]
        NL_IDA["IDA Pro Backend"]
        NL_BINJA["Binary Ninja Backend"]
        NL_KUNA["Kuna Backend"]
        NL_GLAURUNG["Glaurung Backend"]
    end
    subgraph "Code Entity Space"
        CE_ANGR["RawAngrDecompiler\ndecbench/decompilers/raw/angr_raw.py"]
        CE_GHIDRA["RawGhidraDecompiler\ndecbench/decompilers/raw/ghidra_raw.py"]
        CE_IDA["RawIDADecompiler\ndecbench/decompilers/raw/ida_raw.py"]
        CE_BINJA["RawBinjaDecompiler\ndecbench/decompilers/raw/binja_raw.py"]
        CE_KUNA["RawKunaDecompiler\ndecbench/decompilers/raw/kuna_raw.py"]
        CE_GLAURUNG["RawGlaurungDecompiler\ndecbench/decompilers/raw/glaurung_raw.py"]
    end
    NL_ANGR --> CE_ANGR
    NL_GHIDRA --> CE_GHIDRA
    NL_IDA --> CE_IDA
    NL_BINJA --> CE_BINJA
    NL_KUNA --> CE_KUNA
    NL_GLAURUNG --> CE_GLAURUNG
```

Sources: `docs/decompilers.md:12-25()`, `decbench/decompilers/raw/__init__.py:1-38()`

---

## 2. In-Process Python API Backends

The core high-precision backends (`angr`, `ghidra`, `ida`, and `binja`) are integrated via native Python bindings. Each driver loads the target binary, runs analysis, extracts individual functions, and builds precise variable and line mapping data structures.

### `angr` (`RawAngrDecompiler`)
* **File:** `decbench/decompilers/raw/angr_raw.py`
* **Implementation:** Instantiates `angr.Project(path, auto_load_libs=False)`, executes `proj.analyses.CFGFast(normalize=True)` for control-flow discovery, and runs `proj.analyses.Decompiler(func, cfg=cfg.model)` per target function [decbench/decompilers/raw/angr_raw.py:3-7]().
* **Address Space:** Translates function addresses to ELF file space using loaded offsets and minimum PT_LOAD virtual addresses [decbench/decompilers/raw/angr_raw.py:11-15]().

### `Ghidra` (`RawGhidraDecompiler`)
* **File:** `decbench/decompilers/raw/ghidra_raw.py`
* **Implementation:** Manages JVM initialization via `pyghidra.start()` or version-specific launchers (`pyhidra` for older installs), configuring `GHIDRA_INSTALL_DIR` and `JAVA_HOME` from `decompilers.toml` [decbench/decompilers/raw/ghidra_raw.py:1-24](). Forces Java AWT headless mode (`-Djava.awt.headless=true`) and clears stale `DISPLAY` environment variables to prevent headless GUI crashes [decbench/decompilers/raw/ghidra_raw.py:131-167]().

### `IDA Pro` (`RawIDADecompiler`)
* **File:** `decbench/decompilers/raw/ida_raw.py`
* **Implementation:** Interfaces with IDA 9+ headless libraries via `idalib` and `idapro`. Opens databases with `idapro.open_database(path, run_auto_analysis=True)`, initializes Hex-Rays via `ida_hexrays.init_hexrays_plugin()`, and extracts local variables and parameters from `cfunc.lvars` and `cfunc.argidx` [decbench/decompilers/raw/ida_raw.py:1-18]().

### `Binary Ninja` (`RawBinjaDecompiler`)
* **File:** `decbench/decompilers/raw/binja_raw.py`
* **Implementation:** Opens binaries via `binaryninja.load(path)` and strictly invokes `bv.update_analysis_and_wait()` to ensure high-level IL (HLIL) structures are fully computed before pseudocode rendering [decbench/decompilers/raw/binja_raw.py:1-102]().

| Backend | Registration Name | Driver Type | Primary Entry Point / API |
| --- | --- | --- | --- |
| **angr** | `angr` | In-Process Python | `proj.analyses.Decompiler` |
| **Ghidra** | `ghidra` | In-Process JVM / `pyghidra` | `DecompInterface.decompileFunction` |
| **IDA Pro** | `ida` | In-Process `idalib` | `ida_hexrays.decompile` |
| **Binary Ninja** | `binja` | In-Process Headless | `func.hlil` & `BinaryView` |

Sources: `decbench/decompilers/raw/angr_raw.py:1-176()`, `decbench/decompilers/raw/ghidra_raw.py:1-167()`, `decbench/decompilers/raw/ida_raw.py:1-118()`, `decbench/decompilers/raw/binja_raw.py:1-102()`

---

## 3. Standalone CLI & Out-of-Process Backends

Some decompilers run as external binaries or isolated processes (`kuna`, `glaurung`, `manifold`, and `dewolf`), communicating via JSON serialization or parsed CLI output.

### `kuna` (`RawKunaDecompiler`)
* **File:** `decbench/decompilers/raw/kuna_raw.py`
* **Implementation:** Shells out to the Rust-based `kuna` CLI tool (a line-faithful Ghidra decompiler port) using its whole-binary JSON interface: `kuna decompile-all <binary> --json` [decbench/decompilers/raw/kuna_raw.py:1-36](). Parses the returned JSON stream containing block mappings, line numbers, and variable arrays [decbench/decompilers/raw/kuna_raw.py:13-27]().

### `Glaurung` (`RawGlaurungDecompiler`)
* **File:** `decbench/decompilers/raw/glaurung_raw.py`
* **Implementation:** Drives Glaurung's Rust LLIR decompiler pipeline via target-scoped CLI queries (`glaurung decompile <binary> --vas <va,...> --style decbench --format json`) or whole-binary fallbacks [decbench/decompilers/raw/glaurung_raw.py:1-48](). Automatically falls back to the pinned container image `decbench/glaurung:latest` if no native binary resolves on `$PATH` or via `$GLAURUNG_BIN` [decbench/decompilers/raw/glaurung_raw.py:34-47]().

Sources: `decbench/decompilers/raw/kuna_raw.py:1-115()`, `decbench/decompilers/raw/glaurung_raw.py:1-178()`

---

## 4. Dockerized Decompiler Wrappers

Tools lacking direct Python APIs or native multi-architecture support run inside isolated Docker containers via `DockerizedDecompiler` (`decbench/decompilers/dockerized.py`).

```mermaid
graph TD
    subgraph "Execution Pipeline"
        P1["Decompilation Driver\ndecbench/decompilers/dockerized.py"]
        P2["Docker Container Execution\nwith Resource Limits & Memory Caps"]
        P3["Whole-Program C Output\nsplit_c_functions()"]
        P4["DecompilationResult Mapping\nFunctionDecompilation"]
    end
    P1 --> P2
    P2 --> P3
    P3 --> P4
```

* **Whole-Program Splitting:** Tools like Reko and RetDec emit a single combined C translation unit. The base class uses `split_c_functions()` to parse brace depths and isolate snippets per function name [decbench/decompilers/dockerized.py:97-140]().
* **Resource Limiting:** Enforces timeout limits (`container_timeout`), memory constraints (`docker_memory_args`), and cleanup routines (`cleanup_docker_invocation`) to prevent runaway decompilation tasks [decbench/decompilers/dockerized.py:20-35]().

Sources: `decbench/decompilers/dockerized.py:1-193()`

---

## 5. Per-Tool Quirks, Addressing, and Variable Provenance

Each decompiler normalizes function entry points and variables differently:
* **Address Spaces:** Raw backends normalize tool-specific load bases (angr `0x400000`, Ghidra `0x100000`, IDA `0x0`) into ELF-file-space addresses (`lifted + min PT_LOAD vaddr`) to match DWARF ground truth [docs/decompilers.md:60-64]().
* **Variable Metadata:** `VariableInfo` objects capture argument positions (`arg_index` corresponding to ABI register/stack positions) and stack offsets. Full-dataset producers (`angr`, `binja`, `dewolf`, `ghidra`, `ida`, `kuna`, and `r2dec`) map pseudocode line numbers to native instruction addresses using `LineMapping` structures [docs/decompilers.md:65-74]().

Sources: `docs/decompilers.md:60-78()`, `tests/test_raw_line_provenance.py:1-149()`

---

