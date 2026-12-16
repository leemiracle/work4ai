<!-- source: DeepWiki mcp.deepwiki.com · repo sjkim1127/Reversecore_MCP · page 8 Dependency Management and Build System · fetched 2026-11-16 -->

# Dependency Management and Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [requirements-core.txt](requirements-core.txt)
- [requirements-dev.txt](requirements-dev.txt)
- [requirements-runtime.in](requirements-runtime.in)
- [requirements-runtime.txt](requirements-runtime.txt)
- [requirements.txt](requirements.txt)
- [scripts/compile-requirements.sh](scripts/compile-requirements.sh)

</details>



## Purpose and Scope
This page provides a high-level overview of the dependency management and build system used by the Reversecore MCP project. The project relies on standard modern Python packaging standards defined in `pyproject.toml` [pyproject.toml:1-247]() and a deterministic `uv`-driven pipeline implemented in `scripts/compile-requirements.sh` [scripts/compile-requirements.sh:1-57]() to guarantee repeatable, secure, and cross-platform installation of binary reverse engineering toolchains.

For granular technical details on project metadata, CLI entrypoints, and the individual optional dependency groups, see [Package Structure and Optional Extras](#8.1). For details on the universal lockfile compilation workflow, artifact hashes, and static analysis configurations (`ruff`, `mypy`, `bandit`), see [Lockfile Compilation and Tooling Configuration](#8.2).

```mermaid
graph TD
    PT["pyproject.toml"] -->| "--all-extras --universal" | CC["scripts/compile-requirements.sh"]
    CC --> RT["requirements.txt"]
    CC --> RR["requirements-runtime.txt"]
    CC --> RC["requirements-core.txt"]
    CC --> TC["requirements-toolchain.txt"]
    
    sub: "Code Entity Space"
    classDef file fill:#fff,stroke:#333,stroke-width:1px;
    class PT,CC,RT,RR,RC,TC file;
```
*Figure 8.1: High-level dependency compilation and artifact generation pipeline.*

Sources: [pyproject.toml:1-247](), [scripts/compile-requirements.sh:1-57](), [requirements.txt:1-118](), [requirements-runtime.in:1-78]()

---

## 8.1. Package Structure and Optional Extras
The project package structure is rooted in `pyproject.toml` [pyproject.toml:1-247](), utilizing the `setuptools` build backend (`setuptools.build_meta`) [pyproject.toml:1-3](). It exposes primary command-line executables through `[project.scripts]` (such as `reversecore-mcp` mapped to `reversecore_mcp.server:main` and `reversecore-setup` mapped to `reversecore_mcp.setup:main`) [pyproject.toml:83-86](). 

To accommodate diverse deployment profiles—ranging from lightweight container runtimes to full local forensic workstations—the project defines 8 distinct optional dependency extras: `analysis`, `viz`, `cli`, `magic`, `http`, `emulation`, `forensics`, `full`, alongside a development group `dev` [pyproject.toml:87-167](). 

For full technical specifications, package breakdowns, and environment-specific constraints (such as Python version gating for `angr` or OS-specific bindings for `keystone-engine`), see [Package Structure and Optional Extras](#8.1).

```mermaid
graph TD
    PY["pyproject.toml"] --> AN["analysis extra"]
    PY --> VI["viz extra"]
    PY --> CL["cli extra"]
    PY --> MG["magic extra"]
    PY --> HT["http extra"]
    PY --> EM["emulation extra"]
    PY --> FO["forensics extra"]
    PY --> FU["full extra"]
    PY --> DV["dev extra"]

    AN -->|"pefile, lief, capstone, yara-python, flare-capa"| TO["TargetBinaries"]
    FO -->|"volatility3, scapy"| FO_SYS["ForensicArtifacts"]

    classDef code fill:#fff,stroke:#333,stroke-width:1px;
    class PY,AN,VI,CL,MG,HT,EM,FO,FU,DV,TO,FO_SYS code;
```
*Figure 8.2: Mapping of pyproject.toml optional extras to target modules.*

Sources: [pyproject.toml:1-247]()

---

## 8.2. Lockfile Compilation and Tooling Configuration
Lockfile generation and dependency hardening are managed through `scripts/compile-requirements.sh` [scripts/compile-requirements.sh:1-57](). Using `uv pip compile` with flags like `--generate-hashes`, `--universal`, and `--python-version 3.10`, the pipeline generates fully pinned, platform-agnostic artifact constraints [scripts/compile-requirements.sh:26-28](). These outputs include the master all-extras lock (`requirements.txt`) [pyproject.txt:1-118](), runtime-only constraints (`requirements-runtime.txt`) [requirements-runtime.in:1-78](), core package locks (`requirements-core.txt`) [requirements-core.txt:1-136](), and container toolchain manifests (`requirements-toolchain.txt`) [scripts/compile-requirements.sh:49-51]().

In addition to dependency pinning, `pyproject.toml` hosts the declarative static analysis and test configurations for `ruff` [pyproject.toml:179-208](), `mypy` [pyproject.toml:209-219](), `bandit` [pyproject.toml:221-224](), and `pytest` [pyproject.toml:225-235](). 

For comprehensive instructions on running the compilation script, handling cross-platform hashes, and integrating pre-commit linting gates, see [Lockfile Compilation and Tooling Configuration](#8.2).

```mermaid
graph TD
    SR["scripts/compile-requirements.sh"] -->|"uv pip compile"| RF["requirements.txt"]
    SR -->|"constraints filter"| RC["requirements-core.txt"]
    RF --> RF_VAL["ArtifactHashesAndPins"]
    RC --> RUN["ProductionRuntimeContainer"]

    classDef tools fill:#fff,stroke:#333,stroke-width:1px;
    class SR,RF,RC,RF_VAL,RUN tools;
```
*Figure 8.3: Script execution workflow producing verified lockfiles.*

Sources: [scripts/compile-requirements.sh:1-57](), [requirements.txt:1-118](), [requirements-core.txt:1-136](), [requirements-runtime.in:1-78]()

---

