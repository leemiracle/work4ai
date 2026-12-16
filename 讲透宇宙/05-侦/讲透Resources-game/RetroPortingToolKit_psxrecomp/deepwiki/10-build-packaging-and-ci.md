<!-- source: DeepWiki mcp.deepwiki.com · repo RetroPortingToolKit/psxrecomp · page 10 Build, Packaging and CI · fetched 2026-11-16 -->

# Build, Packaging and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RELEASE_NOTES.md](RELEASE_NOTES.md)
- [recompiler/CMakeLists.txt](recompiler/CMakeLists.txt)
- [runtime/CMakeLists.txt](runtime/CMakeLists.txt)
- [runtime/include/gpu_gl_renderer.h](runtime/include/gpu_gl_renderer.h)
- [runtime/include/mod_plugins.h](runtime/include/mod_plugins.h)
- [runtime/runtime.cmake](runtime/runtime.cmake)
- [runtime/src/debug_server.c](runtime/src/debug_server.c)
- [runtime/src/gpu_gl_renderer.c](runtime/src/gpu_gl_renderer.c)
- [tools/new_project_layout/project_studio/buildops.py](tools/new_project_layout/project_studio/buildops.py)
- [tools/new_project_layout/project_studio/bulkops.py](tools/new_project_layout/project_studio/bulkops.py)
- [tools/new_project_layout/project_studio/cli.py](tools/new_project_layout/project_studio/cli.py)
- [tools/new_project_layout/project_studio/gitops.py](tools/new_project_layout/project_studio/gitops.py)
- [tools/new_project_layout/project_studio/gui.py](tools/new_project_layout/project_studio/gui.py)
- [tools/new_project_layout/templates/CMakeLists.txt.in](tools/new_project_layout/templates/CMakeLists.txt.in)
- [tools/package_release.ps1](tools/package_release.ps1)
- [tools/package_release_macos.sh](tools/package_release_macos.sh)
- [tools/package_setup_host.sh](tools/package_setup_host.sh)

</details>



## Purpose and Scope

This page provides a high-level overview of the build orchestration, release packaging pipelines, and continuous integration workflows for the `psxrecomp` codebase. The build system coordinates the static MIPS-to-C recompiler tools (`recompiler/CMakeLists.txt`), the native emulation runtime (`runtime/runtime.cmake`), external dependency acquisition, and cross-platform binary packaging scripts. 

For deep technical details on CMake targets, compiler caches, static linking options, and dependency wiring, see [CMake Build Orchestration](#10.1). For details on release staging, script automation, and workflows, see [Release Packaging and CI Workflows](#10.2).

---

## CMake Build Orchestration

The build infrastructure relies on CMake to orchestrate two primary component trees: the offline recompiler command-line utilities and the native execution runtime. The root orchestration configures compiler optimizations, compiler caching (`ccache`), and target-specific linkage options [runtime/runtime.cmake:1-72]().

The recompiler targets—such as `psxrecomp-game` and `psxrecomp-toml`—are built using C++20 and link against vendored decoding libraries like Rabbitizer and formatting libraries like fmt [recompiler/CMakeLists.txt:1-147](). The runtime environment configures execution targets via `psxrecomp_add_runtime_target` and `psxrecomp_add_game_runtime`, managing platform backends (such as SDL3/SDL2), OpenXR, SPU audio, and netplay modules [runtime/CMakeLists.txt:1-18](), [tools/new_project_layout/templates/CMakeLists.txt.in:34-50]().

### Build Configuration Architecture

Title: "Build Configuration and Target Orchestration"

```mermaid
graph TD
    RootCMake["runtime/runtime.cmake"] --> Ccache["Compiler Cache (ccache)"]
    RootCMake --> RuntimeOpts["Static Runtime & Debug Options"]
    RuntimeCMake["runtime/CMakeLists.txt"] --> RuntimeTarget["psxrecomp_add_runtime_target()"]
    RecompCMake["recompiler/CMakeLists.txt"] --> RecompGame["psxrecomp-game"]
    RecompCMake --> RecompToml["psxrecomp-toml"]
    TemplateCMake["tools/new_project_layout/templates/CMakeLists.txt.in"] --> GameRuntime["psxrecomp_add_game_runtime()"]
    
    subD1[Sources: runtime/runtime.cmake, runtime/CMakeLists.txt, recompiler/CMakeLists.txt]
```

Sources: `runtime/runtime.cmake:1-131]`, `runtime/CMakeLists.txt:1-19]`, `recompiler/CMakeLists.txt:1-147]`, `tools/new_project_layout/templates/CMakeLists.txt.in:1-64`

For full details on compiler launcher integration, static runtime linking choices, hash sources, and dependency wiring, see [CMake Build Orchestration](#10.1).

---

## Release Packaging and CI Workflows

Distribution packages and continuous integration are driven by automated packaging scripts and workflow templates. Windows release binaries are bundled using PowerShell automation (`tools/package_release.ps1`), which compiles the runtime, verifies DLL self-containment via `objdump`, strips unauthorized local state files like `state.toml`, and enforces mod catalog requirements [tools/package_release.ps1:1-134]().

Universal setup hosts and development packages are coordinated by shell scripts such as `tools/package_setup_host.sh`, which filter developer-channel mods under CI and package necessary assets [tools/package_setup_host.sh:1-150](). Project Studio templates (`tools/new_project_layout/templates/CMakeLists.txt.in`) standardize individual game repository structures for automated building.

### Packaging Pipeline Architecture

Title: "Release Packaging and Distribution Pipeline"

```mermaid
graph TD
    WinScript["tools/package_release.ps1"] --> CheckSelfContained["Verify System DLL Imports"]
    WinScript --> CheckBios["Validate BIOS Path Independence"]
    WinScript --> FilterMods["Filter Developer-Channel Mods"]
    
    HostScript["tools/package_setup_host.sh"] --> StageRuntime["Stage Executable & Assets"]
    HostScript --> BundleCatalog["Bundle Preloaded Mod Catalog"]
    
    Template["tools/new_project_layout/templates/CMakeLists.txt.in"] --> GameProject["Configure Game Target"]
    
    subD2[Sources: tools/package_release.ps1, tools/package_setup_host.sh, tools/new_project_layout/templates/CMakeLists.txt.in]
```

Sources: `tools/package_release.ps1:1-134]`, `tools/package_setup_host.sh:1-150]`, `tools/new_project_layout/templates/CMakeLists.txt.in:1-64`

For full details on staging caches, version normalization, GitHub Actions composite workflows, and package layout rules, see [Release Packaging and CI Workflows](#10.2).

---

