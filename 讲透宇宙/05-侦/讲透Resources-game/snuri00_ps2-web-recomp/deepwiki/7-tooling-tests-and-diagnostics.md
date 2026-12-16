<!-- source: DeepWiki mcp.deepwiki.com · repo snuri00/ps2-web-recomp · page 7 Tooling, Tests and Diagnostics · fetched 2026-11-16 -->

# Tooling, Tests and Diagnostics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/regress.sh](scripts/regress.sh)
- [tests/README.md](tests/README.md)
- [tests/codegen_fallthrough.py](tests/codegen_fallthrough.py)

</details>



The ps2-web-recomp project includes a suite of test scripts, automated regression frameworks, profiling utilities, and game-specific diagnostic tools. These tools ensure correctness across the recompiler pipeline, runtime environment, and graphics backends.

For details, see the child pages:
- [Test Suite](#7.1)
- [Profiling and Capture Tools](#7.2)
- [Game-Specific Notes and Docs](#7.3)

---

## Regression Testing and Verification

The repository contains automated regression tests targeting both the ahead-of-time recompiler (`eerecomp`) and native runtime execution (`ps2run`). Synthetic tests construct ELFs in-memory to verify compiler analyses, while integration scripts (`scripts/regress.sh`) run headless game instances to compare frame digests and cycle counts [scripts/regress.sh:1-44](), [tests/codegen_fallthrough.py:1-37]().

```mermaid
graph TD
    sub5["scripts/regress.sh"] -->|"replay"| sub6["ps2run"]
    sub6 -->|"output frames"| sub7["sha256sum"]
    sub7 -->|"compare"| sub8["games/game/regress.txt"]
    sub9["tests/codegen_fallthrough.py"] -->|"invokes"| sub10["eerecomp"]
    sub10 -->|"generates C++"| sub11["clang++ / g++"]
```
*Figure 1: Verification workflow mapping helper scripts to compiler and runtime components.*

Sources: `scripts/regress.sh`, `tests/codegen_fallthrough.py`, `tests/README.md`

---

## 7.1 Test Suite

The test suite covers static analysis passes, instruction decoding, code generation edge cases, and runtime subsystem behavior. Python scripts in `tests/` execute synthetic translation checks without requiring proprietary game assets [tests/README.md:1-16](). 

- **Recompiler Unit & Regression Tests**: Scripts like `tests/codegen_fallthrough.py`, `tests/analysis_tailcall.py`, and `tests/elf_bss.py` validate control flow analysis, ELF BSS section handling, and delay slot handling [tests/README.md:1-12]().
- **Integration Regressions**: `scripts/regress.sh` manages frame recording, state loading, and headless execution comparisons to detect divergences in the native runtime [scripts/regress.sh:1-96]().

For details, see [Test Suite](#7.1).

Sources: `scripts/regress.sh`, `tests/codegen_fallthrough.py`, `tests/README.md`

---

## 7.2 Profiling and Capture Tools

Performance analysis and debugging of graphics pipelines rely on dedicated profiling scripts and rendering capture diagnostics.

```mermaid
graph TD
    sub12["PS2_CAPTURE"] -->|"draw logs"| sub13["capture_view.py"]
    sub14["bench.sh"] -->|"measures performance"| sub15["ps2run"]
    sub16["profile_report.py"] -->|"analyzes hotspots"| sub15
```
*Figure 2: Profiling and diagnostic toolchain architecture.*

- **Capture Utilities**: Tools such as `capture_view.py` parse and display draw logs generated via `PS2_CAPTURE` flags.
- **Performance Harnesses**: Shell and Python utilities (`bench.sh`, `profile_report.py`, `gpu_profile.py`) collect cycle metrics and GPU workload distributions.

For details, see [Profiling and Capture Tools](#7.2).

Sources: `scripts/regress.sh`

---

## 7.3 Game-Specific Notes and Docs

Certain titles require unique workarounds, patch definitions, memory layouts, or specialized pipeline tooling. Documentation files within `docs/` and auxiliary Python scripts in the workspace encapsulate these title-specific parameters.

- **Documentation**: Includes titles like `docs/gt3.md` and `templates.md`.
- **Title Helpers**: Scripts such as `gt4_core.py` and MGS stage tooling handle specialized ELF structures and overlay loading schemes.

For details, see [Game-Specific Notes and Docs](#7.3).

Sources: `tests/README.md`

---

