<!-- source: DeepWiki mcp.deepwiki.com · repo sp00nznet/360tools · page 7 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/xbla-triage-findings.md](docs/xbla-triage-findings.md)
- [templates/README.md](templates/README.md)
- [tools/harness/README.md](tools/harness/README.md)
- [tools/harness/recomp_harness.py](tools/harness/recomp_harness.py)

</details>



Purpose and Scope: This page provides definitions for domain-specific terminology, container formats, ReXGlue SDK components, compilation pipeline constructs, and runtime debugging mechanisms used across the `360tools` toolkit.

---

## 1. Container & Storage Formats

* **XEX2**: The Xbox Executable format version 2. It contains encrypted or compressed sections (utilizing AES and LZX), import tables, and security certificates. It is parsed internally by ReXGlue or inspected via triage utilities [README.md:54-55]().
* **STFS**: SecureSignedFileSystem (LIVE, PIRS, CON). The container format utilized for Xbox Live Arcade (XBLA) packages, downloadable content (DLC), and title updates, featuring internal file tables and cluster allocation maps [README.md:52]().
* **XDVDFS**: Xbox Disc Virtual File System. The file system layout used for Xbox and Xbox 360 disc images (ISO/XGD), featuring a B-tree directory structure [README.md:53]().
* **XGD1 / XGD2**: Xbox Game Disc formats (XGD1 for original Xbox, XGD2 for Xbox 360). Handled by disk extraction utilities such as `tools/extract_iso.py` [README.md:53]().
* **LZX**: A compression algorithm employed within XEX2 binaries and package containers, requiring decompression during binary extraction and PE reconstruction [README.md:55]().

```mermaid
title "ContainerFormatsToExtractionTools"
graph TD
  XEX2["XEX2"] --> Harness["recomp_harness.py"]
  STFS["STFS"] --> ExtractSTFS["extract_stfs.py"]
  XDVDFS["XDVDFS_XGD1_XGD2"] --> ExtractISO["extract_iso.py"]
  ExtractSTFS --> Harness
  ExtractISO --> Harness
```
Sources: `README.md`, `tools/harness/recomp_harness.py`

---

## 2. ReXGlue SDK & Tooling Architecture

* **ReXGlue**: The core static recompiler SDK v0.8.0 that translates PowerPC binaries into native x86-64 C++ code [README.md:3]().
* **rexruntime.dll**: The runtime library providing guest memory management, execution context, and hardware abstractions (D3D12/Vulkan, audio, input).
* **ReXApp**: The base application lifecycle class subclassed per project to handle initialization hooks (`OnPreSetup`, `OnPostLoadXexImage`, `OnPreLaunchModule`, `OnConfigurePaths`) [README.md:112-114]().
* **rexglue init / codegen**: Command-line utilities provided by the SDK to scaffold project structure, generate manifests, and execute PowerPC-to-C++ compilation [README.md:12-14]().
* **XenonRecomp**: The legacy pre-v0.8.0 recompilation pipeline retained in `legacy/` for archival reference [README.md:27-28]().
* **manifest**: A TOML-based configuration file governing recompiler parameters, entry points, and project metadata [README.md:12]().
* **Tiers**: The four incremental execution stages defined in the recompilation harness (`extract`, `codegen`, `build`, `boot`) [tools/harness/recomp_harness.py:9-14]().
* **Import Inventory**: The authoritative list of kernel imports harvested directly from ReXGlue's resolved `*_init.h` files (`__imp__NAME`) [tools/harness/README.md:24-26]().
* **High-Base Title**: Titles compiled with an elevated image base (e.g., `0x92000000` such as Aegis Wing or Hexic HD) requiring specialized base-address alignment in the runtime [docs/xbla-triage-findings.md:40-43]().

```mermaid
title "ReXGluePipelineToCodeEntities"
graph TD
  CLIInit["rexglue_init"] --> Manifest["manifest_toml"]
  CLICodegen["rexglue_codegen"] --> AppH["ReXApp"]
  Harness["recomp_harness.py"] --> CLIInit
  Harness --> CLICodegen
  Harness --> Report["REPORT.md"]
```
Sources: `README.md`, `tools/harness/recomp_harness.py`, `docs/xbla-triage-findings.md`

---

## 3. Codegen Analysis & Auto-Resolution

* **UnresolvedCall**: A codegen error triggered when a branch target is not identified as a valid function boundary by the static analysis scanner [tools/harness/README.md:17-18]().
* **Auto-Resolve**: A harness mechanism in `recomp_harness.py` that parses `UnresolvedCall` errors, injects `[entrypoint.functions]` entry hints into the manifest, and retries code generation [tools/harness/README.md:18-22]().
* **Divergence Guard**: A safety feature that halts auto-resolve iteration loops when hint generation diverges or spawns excessive cascading unresolved calls [docs/xbla-triage-findings.md:57-61]().

Sources: `tools/harness/README.md`, `docs/xbla-triage-findings.md`

---

## 4. Runtime, Execution & Debugging

* **PPCContext**: The guest CPU register context structure maintained across native x86-64 execution boundaries.
* **Guest Base 0x100000000**: The virtual memory address space base mapped for guest execution.
* **protect_zero**: A runtime configuration parameter controlling null-pointer dereference detection.
* **VEH**: Vectored Exception Handling utilized by crash diagnostics (`crash_diag.cpp`) to capture and classify access violations [templates/README.md:14]().
* **RelWithDebInfo**: A CMake build configuration required by `crash_diag.cpp` to correctly resolve symbols and generate symbolized stack walks [README.md:69]().
* **Furthest Stage**: The maximum lifecycle phase reached during automated batch boot testing (`extract` → `codegen` → `build` → `boot`) [tools/harness/README.md:14-15]().

Sources: `README.md`, `templates/README.md`, `tools/harness/README.md`

---

## 5. Dispatch & Interop

* **FunctionDispatcher**: The core execution engine managing guest function dispatch and indirect branch resolution.
* **Dispatch Tolerance**: A mechanism overriding strict validation to tolerate calls to null, invalid, or unregistered guest functions [templates/README.md:13-14]().
* **NoopTrap**: A logging mechanism triggered when dispatch tolerance encounters an unhandled or unregistered function invocation [templates/README.md:14]().
* **REX_EXPORT / REX_HOOK**: Macros utilized to export kernel stubs or hook existing SDK API implementations [templates/README.md:12-13]().
* **`/force:multiple`**: A linker flag required when overriding existing SDK symbols or merging custom stubs with runtime modules [templates/README.md:13-14]().
* **Kernel Stub**: Hand-written C++ implementation for unexported or missing kernel/XAM APIs residing in `stubs.cpp` [templates/README.md:12]().
* **XUsbcam**: The Xbox Vision Camera API stub bundle implemented in `templates/overlay/src/stubs.cpp`, resolving link errors for approximately 26% of XBLA titles [docs/xbla-triage-findings.md:24-31]().
* **XAM**: Xbox Application Module, providing system UI, achievements, user profiles, and storage services.

Sources: `templates/README.md`, `docs/xbla-triage-findings.md`