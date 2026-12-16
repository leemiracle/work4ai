<!-- source: DeepWiki mcp.deepwiki.com · repo sp00nznet/360tools · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config/README.md](config/README.md)
- [requirements.txt](requirements.txt)

</details>



360tools is a technical toolkit and playbook designed for statically recompiling Xbox 360 games into native x86-64 C++ executables using the **ReXGlue v0.8.0 SDK** [README.md:1-5](). Instead of relying on traditional hardware emulation, dynamic binary translation (JIT), or interpretation, the project maps PowerPC machine code directly to native x86-64 code, allowing titles to execute natively with high performance [README.md:1-5](). 

The toolkit serves as both a manual for runtime integration and a suite of batch automation harnesses, guiding developers through extraction, code generation, stub writing, linking, and runtime debugging [README.md:23-43].

Sources: `README.md:1-21`

---

## Repository Layout

The repository is structured into focused subdirectories separating standalone utilities, project templates, documentation, configuration models, and historical archives [README.md:32-72]:

| Directory | Role and Contents |
| :--- | :--- |
| `tools/` | Standalone Python triage utilities (`extract_stfs.py`, `extract_iso.py`, `xex_info.py`) and the batch-processing harness (`tools/harness/recomp_harness.py`) [README.md:34-58]. |
| `templates/` | The v0.8.0 project overlay providing drop-in kernel/XAM stubs (`stubs.cpp`), lifecycle hooks (`game_app.reference.h`), and manifest overrides [README.md:59-64]. |
| `config/` | Reference configurations and manifest models used by ReXGlue v0.8.0 (`config/README.md:1-10`) [config/README.md:1-10](). |
| `docs/` | Comprehensive workflows, crash diagnostics, speed fixes, and library-wide triage findings (`docs/xbla-triage-findings.md`) [README.md:66-70]. |
| `legacy/` | The archived pre-v0.8.0 XenonRecomp pipeline, retained strictly for historical reference and pattern migration [README.md:66-72]. |

Sources: `README.md:32-72`, `config/README.md:1-10`

---

## End-to-End Recompilation Pipeline

The recompilation workflow flows from a packed Xbox 360 title container (such as an STFS package or XDVDFS ISO image) through binary parsing, target initialization, static translation, native compilation, and runtime execution [README.md:7-21]. 

Title: End-to-End Recompilation Pipeline Architecture
```mermaid
graph TD
    subgraph Input ["Package & Extraction"]
        A["PackageContainer"] -->|"tools/extract_stfs.py or rexglue"| B["XexImage (default.xex)"]
    end

    subgraph Scaffolding ["Initialization & Manifest"]
        B -->|"rexglue init"| C["ProjectManifest (_manifest.toml)"]
    end

    subgraph Translation ["Static Translation"]
        C -->|"rexglue codegen"| D["PowerPCtoCpp (Generated Sources)"]
        D -->|"tools/harness/recomp_harness.py"| E["UnresolvedCall Auto-Resolve"]
    end

    subgraph Build ["Native Build & Link"]
        E -->|"CMake / Ninja"| F["Static Stubs (stubs.cpp)"]
        F -->|"Link Against ReXGlue Runtime"| G["NativeExecutable (mygame.exe)"]
    end

    subgraph Execution ["Runtime & Integration"]
        G -->|"SDL3 + D3D12/Vulkan"| H["NativeExecution"]
    end
```

For a detailed conceptual breakdown of the underlying five-phase pipeline (extraction, scaffolding, codegen, build/link, runtime) and the tiered execution model, see [Recompilation Pipeline Concepts](#1.2).

Sources: `README.md:7-21`, `README.md:74-94`

---

## Getting Started & Pipeline Concepts

To help developers quickly navigate the repository, set up their environment, and understand the core architectural patterns, the documentation is divided into two primary child guides:

- **Getting Started ([#1.1]())**: Covers system prerequisites (Clang 20+, Ninja, CMake, 7-Zip, Python dependencies via `requirements.txt`), repository cloning setup, and the complete end-to-end execution of a first title from extraction to boot [README.md:74-94, requirements.txt:1-2].
- **Recompilation Pipeline Concepts ([#1.2]())**: Provides a conceptual walkthrough of the five extraction and execution phases alongside the toolkit's tier model [README.md:7-21].

Sources: `README.md:7-21`, `README.md:74-94`, `requirements.txt:1-2`

---

