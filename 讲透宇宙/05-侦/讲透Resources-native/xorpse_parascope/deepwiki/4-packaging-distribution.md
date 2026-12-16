<!-- source: DeepWiki mcp.deepwiki.com · repo xorpse/parascope · page 4 Packaging & Distribution · fetched 2026-11-16 -->

# Packaging & Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [build.rs](build.rs)
- [dist/pypi/setup.py](dist/pypi/setup.py)

</details>



## Purpose & Scope

This page provides a high-level overview of how `parascope` is built, linked against the IDA SDK, packaged into a Python wheel, integrated into CI/CD pipelines, and deployed as an IDA plugin stub. 

For deep technical details, refer to the child pages:
- Build Script & IDA SDK Linkage: See [#4.1]()
- Python Wheel Package: See [#4.2]()
- CI/CD Workflow: See [#4.3]()
- IDA Plugin Stub: See [#4.4]()

---

## Packaging Architecture Overview

The packaging and distribution pipeline transforms the Rust core binary and Python launcher components into a redistributable Python wheel that bundles the compiled binary as `rparascope` and installs an IDA plugin stub.

```mermaid
graph TD
    A["CargoManifest"] -->|Invokes| B["build.rs"]
    B -->|Configures| C["idalib_build::configure_idasdk_linkage"]
    D["CIWorkflow"] -->|Executes| E[".github/workflows/build.yml"]
    E -->|Builds Skeleton| F["dist/pypi/setup.py"]
    F -->|Packages| G["PythonWheel"]
    
    sub5["Code Entities"]
    B -.->|"builds with stub"| C
    E -.->|"runs auditwheel/lipo"| G
    F -.->|"defines BinaryDistribution"| H["setup.py"]
```
Sources: `build.rs:1-26`, `.github/workflows/build.yml:1-183`, `dist/pypi/setup.py:1-29`

---

## Sub-Topics

### 4.1 Build Script & IDA SDK Linkage
The build process utilizes `build.rs` to configure linkage against the IDA SDK or `idalib`. When `IDALIB_FORCE_STUB_LINKAGE` is set, it triggers stub-based linkage and injects appropriate `-rpath` and `-l` flags for `libida.so` and `libidalib.so` on Linux environments [build.rs:1-25](). 
For details, see [#4.1]().

Sources: `build.rs:1-26`

### 4.2 Python Wheel Package
Located under `dist/pypi/`, the package configuration is defined in `pyproject.toml` and `setup.py`. The setup script uses a custom `BinaryDistribution` class and `bdist_wheel` override to ensure platform compatibility and bundle compiled binaries without pure-Python constraints [dist/pypi/setup.py:1-28]().
For details, see [#4.2]().

Sources: `dist/pypi/setup.py:1-29`

### 4.3 CI/CD Workflow
The GitHub Actions workflow defined in `.github/workflows/build.yml` orchestrates automated builds for Linux (via `quay.io/pypa/manylinux_2_28_x86_64`) and macOS [ât .github/workflows/build.yml:1-183](). It computes package versions dynamically using `cargo metadata` and `jq`, injects the compiled Rust binary as `rparascope`, and processes the wheel using `auditwheel` or `lipo` retagging.
For details, see [#4.3]().

Sources: `.github/workflows/build.yml:1-183`

### 4.4 IDA Plugin Stub
The `plugin/` directory contains the metadata (`ida-plugin.json`) and the launcher script (`ida_plugin_stub.py`). The `ParascopeStub` class issues a `PLUGIN_SKIP` warning, directing users to execute the CLI tool directly.
For details, see [#4.4]().

---

