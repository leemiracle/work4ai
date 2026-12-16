<!-- source: DeepWiki mcp.deepwiki.com · repo mefistotelis/ida-pro-loadmap · page 4 Build System and CI · fetched 2026-11-16 -->

# Build System and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.project](.project)
- [Makefile](Makefile)
- [loadmap.sln](loadmap.sln)

</details>



## Purpose and Scope

The build system and continuous integration (CI) infrastructure for `ida-pro-loadmap` provide multiple pathways to compile the plugin across different development environments and automate multi-SDK validation. The repository supports traditional command-line compilation via IDA SDK makefiles (`Makefile`), integrated development environments via Visual Studio (`loadmap.sln`) [loadmap.sln:4] and Eclipse CDT (`.project`) [.project:3], and automated matrix builds via GitHub Actions workflows.

---

## 4.1 Makefile and IDA SDK Build

The command-line build path integrates directly with the standard IDA SDK build infrastructure. The root `Makefile` defines the plugin name (`PROC=loadmap`) [Makefile:1], lists source module components (`O1=MAPReader`, `O2=stdafx`) [Makefile:2-3], links required system libraries (`STDLIBS += User32.lib`) [Makefile:5-6], and includes the core SDK build script (`include ../plugin.mak`) [Makefile:8]. It also implements custom pattern rules to compile sources located within the `src/` directory [Makefile:25-26].

```mermaid
graph TD
    subcode["Code Entity Space"]
    MF[""Makefile""] -->|"defines PROC"| PROC[""loadmap""]
    MF -->|"includes"| PMK[""plugin.mak""]
    MF -->|"compiles"| SRC[""src/loadmap.cpp""]
    MF -->|"compiles"| MAP[""src/MAPReader.cpp""]
    MF -->|"compiles"| STF[""src/stdafx.cpp""]
    MF -->|"links"| U32[""User32.lib""]
```
*Diagram 1: Makefile to Code Entity Mapping*
Sources: [Makefile:1-26]()

For details, see [Makefile and IDA SDK Build](#4.1).

---

## 4.2 Visual Studio and Eclipse Projects

For IDE-driven development, the repository supplies pre-configured project files targeting both Windows and cross-platform Eclipse environments. Visual Studio support is centered around `loadmap.sln` [loadmap.sln:4], which orchestrates project configurations across Debug, Release, Win32, and x64 platforms. Similarly, Eclipse CDT integration is defined via `.project` [.project:3] and `.cproject` files, utilizing managed builder targets (`org.eclipse.cdt.managedbuilder.core.genmakebuilder`) [.project:9] to execute standard `make` commands[.project:30].

```mermaid
graph TD
    subcode["Code Entity Space"]
    SLN[""loadmap.sln""] -->|"references"| VCX[""loadmap.vcxproj""]
    PRJ["" .project "__] -->|"configures"| MGB[""org.eclipse.cdt.managedbuilder.core.genmakebuilder""]
    MGB -->|"invokes"| MK[""make""]
```
*Diagram 2: IDE Project Configuration Mapping*
Sources: [loadmap.sln:4](), [.project:9-31]()

For details, see [Visual Studio and Eclipse Projects](#4.2).

---

## 4.3 GitHub Actions Workflows

Automated continuous integration is handled by workflows (such as `build-sdk75.yml` and `build-sdk9.yml`) running on GitHub Actions runners. These pipelines provision a Cygwin environment, retrieve the necessary IDA SDK dependencies, patch SDK configuration files like `allmake.mak`, and execute parallel 32-bit and 64-bit compilation targets before packaging the resulting binaries into release artifacts.

For details, see [GitHub Actions Workflows](#4.3).

---

