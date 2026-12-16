<!-- source: DeepWiki mcp.deepwiki.com · repo seedds/nxnative · page 7 Testing, Debugging and Third Party · fetched 2026-11-16 -->

# Testing, Debugging and Third Party

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [dm/games/0100CD801CE5E000/README.md](dm/games/0100CD801CE5E000/README.md)
- [dm/games/0100CE4010AAC000/README.md](dm/games/0100CE4010AAC000/README.md)
- [dm/third_party/ryujinx/README.md](dm/third_party/ryujinx/README.md)
- [dm/third_party/ryujinx/src/Ryujinx.Graphics.Shader/CodeGen/Spirv/Instructions.cs](dm/third_party/ryujinx/src/Ryujinx.Graphics.Shader/CodeGen/Spirv/Instructions.cs)
- [dm/third_party/ryujinx/src/Ryujinx.Graphics.Shader/StructuredIr/ShaderProperties.cs](dm/third_party/ryujinx/src/Ryujinx.Graphics.Shader/StructuredIr/ShaderProperties.cs)
- [dm/third_party/ryujinx/src/Ryujinx.Graphics.Shader/Translation/ResourceManager.cs](dm/third_party/ryujinx/src/Ryujinx.Graphics.Shader/Translation/ResourceManager.cs)
- [dm/third_party/ryujinx/src/Ryujinx.Graphics.Shader/Translation/TranslationFlags.cs](dm/third_party/ryujinx/src/Ryujinx.Graphics.Shader/Translation/TranslationFlags.cs)
- [dm/tools/tests/test_docs.py](dm/tools/tests/test_docs.py)
- [dm/tools/tests/test_regress.py](dm/tools/tests/test_regress.py)
- [docs/agents/06-dev-loop.md](docs/agents/06-dev-loop.md)
- [scripts/regress.py](scripts/regress.py)

</details>



## Purpose and Scope

This page provides a high-level overview of the validation frameworks, regression automation, runtime debugging aids, fuzzing harnesses, and third-party dependencies that support the `nxnative` host runtime and translation pipeline on Apple Silicon. Ensuring stability across custom Horizon OS system service replacements and native Metal rendering requires comprehensive test suites, automated regression checks, and carefully curated third-party libraries.

For details, see [Host Test Suite](#7.1), [Runtime Debugging Tools](#7.2), [Third-Party Dependencies](#7.3), [Regression Harness, Benchmarks and CI](#7.4), and [Fuzzing and Parser Robustness](#7.5).

---

## 7.1 Host Test Suite

The host layer includes an automated testing framework managed via the `dm/host/tests` Makefile [dm/host/tests/Makefile:1-134](). These tests validate individual host subsystems—such as filesystem operations, case-sensitivity mapping, audio rendering, operational environment modes, and thread leak detection—in an isolated environment without needing a complete game module [docs/agents/06-dev-loop.md:1-48]().

To verify robustness under failure conditions, the test harness supports fault injection via environment variables like `DM_TEST_FS_FAILAT`, which simulates I/O errors at specific filesystem operation counts.

For details, see [Host Test Suite](#7.1).

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Host Unit Tests"] --> B["Fault Injection"]
    end
    subgraph "Code Entity Space"
        A --> C["dm/host/tests/Makefile"]
        B --> D["dm/host/hle_fs.c"]
    end
```
*Figure 7.1: Mapping host test concepts to underlying code entities.*

Sources: `dm/host/tests/Makefile:1-134`, `docs/agents/06-dev-loop.md:1-48`

---

## 7.2 Runtime Debugging Tools

When diagnosing issues directly inside guest modules or the host runtime, `nxnative` provides zero-debugger and debugger-backed instrumentation tools. Light-weight trace points are handled by `DM_PROBE` via `probe.c`, while fatal exceptions generate detailed register dumps and backtraces via `crash.c` [CONTRIBUTING.md:1-46](). 

For advanced script-driven input and regression testing, `DM_KEYS` processes timed button macros directly in `hle_hid.c` [dm/host/hle_hid.c:1-77](). Additionally, automated diagnostics gathering is supported via `scripts/bug_report.py` [CONTRIBUTING.md:1-46]().

For details, see [Runtime Debugging Tools](#7.2).

Sources: `CONTRIBUTING.md:1-47`, `dm/host/hle_hid.c:1-77`

---

## 7.3 Third-Party Dependencies

To handle tasks like video decoding, compression, texture block decompression, and shader translation, the repository includes several vendored third-party components under `dm/third_party/`, such as the Ryujinx shader translator subset [dm/third_party/ryujinx/README.md:1-21](), libvpx, dav1d, flip, stb_vorbis, and vulkan-headers. Each component retains its original licensing terms and minimal integration patches.

For details, see [Third-Party Dependencies](#7.3).

Sources: `dm/third_party/ryujinx/README.md:1-22`, `CONTRIBUTING.md:1-47`

---

## 7.4 Regression Harness, Benchmarks and CI

Regression validation across revisions is managed by `scripts/regress.py`, which compares baseline and candidate builds across static shader checks (`smoke.tsv`, `validated.tsv`), smoke runs, and frame replays [scripts/regress.py:1-48](). Performance tracking is handled by `scripts/bench.py`, and continuous integration runs via GitHub Actions workflows [docs/agents/06-dev-loop.md:1-48]().

For details, see [Regression Harness, Benchmarks and CI](#7.4).

```mermaid
graph TD
    subgraph "Natural Language Space"
        E["Regression Harness"] --> F["Benchmarking Tool"]
    end
    subgraph "Code Entity Space"
        E --> G["scripts/regress.py"]
        F --> H["scripts/bench.py"]
    end
```
*Figure 7.2: Mapping regression and benchmarking concepts to runner scripts.*

Sources: `scripts/regress.py:1-48`, `docs/agents/06-dev-loop.md:1-48`

---

## 7.5 Fuzzing and Parser Robustness

Container parsers and data deserializers under `dm/tools/fuzz` include dedicated fuzzing corpora and harnesses (such as for `nacp`, `shader_split`, and `uepak`) to harden the codebase against malformed input files and invalid NSO/NCA metadata [CONTRIBUTING.md:1-46]().

For details, see [Fuzzing and Parser Robustness](#7.5).

Sources: `CONTRIBUTING.md:1-47`

---

