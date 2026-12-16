<!-- source: DeepWiki mcp.deepwiki.com · repo 0xeb/libghidra · page 6 Build, CI and Release Engineering · fetched 2026-11-16 -->

# Build, CI and Release Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [VERSION](VERSION)
- [python/src/libghidra/known_languages.py](python/src/libghidra/known_languages.py)

</details>



## Purpose and Scope

This page provides a high-level overview of the build systems, continuous integration (CI) pipelines, versioning strategies, and artifact publishing mechanisms used across the `libghidra` repository. `libghidra` integrates multi-language components (C++ core SDK, Python bindings/wheels, Rust crates, and a Java Ghidra extension) requiring automated verification, cross-platform compilation, and rigorous version alignment.

For deep technical details on individual workflow steps, see [CI Workflow Jobs](#6.1). For details on version propagation and artifact structures, see [Versioning and Release Artifacts](#6.2).

Sources: `[.github/workflows/ci.yml]()`, `[VERSION]()`

---

## Continuous Integration Pipeline

The `libghidra` continuous integration (CI) suite is orchestrated via GitHub Actions in `[.github/workflows/ci.yml]()`. It validates code freshness, compiles the C++ SDK across operating systems, tests Python and Rust language clients, and generates release artifacts.

```mermaid
graph TD
    sub:Trigger["Trigger Source"] --> job:Proto["proto-freshness[.github/workflows/ci.yml:40-95]"]
    sub:Trigger --> job:SDK["build-sdk[.github/workflows/ci.yml:96-160]"]
    sub:Trigger --> job:Py["package-python[.github/workflows/ci.yml:161-189]"]
    
    job:Proto --> step:Regen["proto/tools/regen.py"]
    job:SDK --> step:CMake["CMake Build Matrix"]
    job:Py --> step:Wheel["Python Build/Test"]

    classDef default font-family:sans-serif;
```
*Figure 1: High-level CI Workflow Topologies and Job Dispatch.*

For a comprehensive breakdown of pipeline stages, including `proto-freshness`, the `build-sdk` matrix, native wheels, and draft release publishing, see [CI Workflow Jobs](#6.1).

Sources: `[.github/workflows/ci.yml:1-189]()`

---

## Versioning and Artifact Management

`libghidra` maintains strict version synchronization across its root version definition, Python packaging configurations, Java extension declarations, and Rust crate manifests. 

```mermaid
graph LR
    vRoot["VERSION file[VERSION:1-2]"] --> vJava["LibGhidraVersion.java"]
    vRoot --> vPython["python/VERSION"]
    vRoot --> vRust["rust/Cargo.toml"]
    
    vPython --> artWheel["Python Wheels"]
    vRust --> artCrate["Rust Crates"]
    vRoot --> artSDK["Prebuilt C++ SDK Bundles"]

    classDef default font-family:sans-serif;
```
*Figure 2: Version propagation and artifact publishing pipeline.*

Releases bundle compiled C++ binaries, platform-specific Python wheels with repaired ABIs, and prebuilt SDK distributions. For details on version alignment rules, version file locations, and artifact packaging mechanics, see [Versioning and Release Artifacts](#6.2).

Sources: `[VERSION:1-2]`, `[.github/workflows/ci.yml]()`

---

## Child Pages

- [CI Workflow Jobs](#6.1)
- [Versioning and Release Artifacts](#6.2)

---

