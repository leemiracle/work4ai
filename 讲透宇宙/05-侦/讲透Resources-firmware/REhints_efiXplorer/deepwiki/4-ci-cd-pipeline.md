<!-- source: DeepWiki mcp.deepwiki.com · repo REhints/efiXplorer · page 4 CI/CD Pipeline · fetched 2026-11-16 -->

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/analyse.yml](.github/workflows/analyse.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.gitmodules](.gitmodules)
- [loader/.clang-format](loader/.clang-format)

</details>



This page documents the two GitHub Actions workflows that automate building and static analysis for the efiXplorer repository. It covers trigger conditions, runner environments, build commands, uploaded artifacts, and the CodeQL analysis configuration.

For details on the CMake build system these workflows invoke, see [Build System](#2). For information on the Git submodules that are checked out as part of the pipeline, see [External Dependencies](#3).

---

## Overview

The repository contains two workflows under `.github/workflows/`:

| File | Name | Trigger | Purpose |
|---|---|---|---|
| `.github/workflows/build.yml` | `build` | Any push to any branch | Compile plugin and loader on all three platforms; upload artifacts |
| `.github/workflows/analyse.yml` | `analyse` | Push to `master` branch only | Run CodeQL static analysis on C++ sources |

---

## Build Workflow (`build.yml`)

**Trigger:** `on: push` — fires on every push, regardless of branch.

The workflow defines three independent jobs, one per platform. Each job runs the same two CMake commands but on a different runner, producing a different shared library extension.

[.github/workflows/build.yml:1-63]()

### Per-Job Structure

Every job follows identical steps:

1. **Checkout** — `actions/checkout` with `submodules: true`, which recursively initializes all entries in `.gitmodules`.
2. **Configure and build** — invokes CMake with the bundled IDA SDK submodule as both `IdaSdk_DIR` and `HexRaysSdk_ROOT_DIR`.
3. **Upload artifacts** — uploads both the plugin and the loader as separate named artifacts.

The CMake invocation used in all three jobs is:

```
cmake -S . -B build -DIdaSdk_DIR=third_party/idasdk/src -DHexRaysSdk_ROOT_DIR=third_party/idasdk/src
cmake --build build --config Release --parallel
```

[.github/workflows/build.yml:14-16]()

### Platform Matrix

**Figure 1 — Build Workflow: Jobs and Artifacts**

```mermaid
flowchart TD
    push["git push (any branch)"]
    push --> W["build.yml"]

    W --> J1["build-windows\nruns-on: windows-latest"]
    W --> J2["build-linux\nruns-on: ubuntu-latest"]
    W --> J3["build-macos\nruns-on: macos-latest"]

    J1 --> C1["cmake configure + build"]
    J2 --> C2["cmake configure + build"]
    J3 --> C3["cmake configure + build"]

    C1 --> A1a["efiXplorer64.dll\nbuild/plugin/Release/efiXplorer64.dll"]
    C1 --> A1b["efiXloader64.dll\nbuild/loader/Release/efiXloader64.dll"]

    C2 --> A2a["efiXplorer64.so\nbuild/plugin/efiXplorer64.so"]
    C2 --> A2b["efiXloader64.so\nbuild/loader/efiXloader64.so"]

    C3 --> A3a["efiXplorer64.dylib\nbuild/plugin/efiXplorer64.dylib"]
    C3 --> A3b["efiXloader64.dylib\nbuild/loader/efiXloader64.dylib"]
```

Sources: [.github/workflows/build.yml:6-62]()

### Artifact Reference Table

| Job | Runner | Plugin Artifact | Plugin Path | Loader Artifact | Loader Path |
|---|---|---|---|---|---|
| `build-windows` | `windows-latest` | `efiXplorer64.dll` | `build/plugin/Release/efiXplorer64.dll` | `efiXloader64.dll` | `build/loader/Release/efiXloader64.dll` |
| `build-linux` | `ubuntu-latest` | `efiXplorer64.so` | `build/plugin/efiXplorer64.so` | `efiXloader64.so` | `build/loader/efiXloader64.so` |
| `build-macos` | `macos-latest` | `efiXplorer64.dylib` | `build/plugin/efiXplorer64.dylib` | `efiXloader64.dylib` | `build/loader/efiXloader64.dylib` |

Note that Windows places build outputs under a `Release/` subdirectory (due to MSVC multi-config generator behavior), while Linux and macOS emit artifacts directly into the build directory.

[.github/workflows/build.yml:17-62]()

---

## Analyse Workflow (`analyse.yml`)

**Trigger:** `on: push` filtered to `branches: [master]` — fires only when commits land on `master`.

[.github/workflows/analyse.yml:1-5]()

This workflow contains a single job, `analyse-all`, running on `ubuntu-latest`. It uses a matrix with a single entry (`language: ["cpp"]`), which means CodeQL analyzes the C++ codebase.

### Permissions

The job requests elevated GitHub token scopes:

| Permission | Level |
|---|---|
| `actions` | `read` |
| `contents` | `read` |
| `security-events` | `write` |

The `security-events: write` permission is required for CodeQL to publish results to the GitHub Security tab.

[.github/workflows/analyse.yml:11-14]()

### Job Steps

**Figure 2 — Analyse Workflow: Step Sequence**

```mermaid
flowchart TD
    push_master["git push to master"]
    push_master --> AW["analyse.yml\njob: analyse-all\nruns-on: ubuntu-latest"]

    AW --> S1["checkout repository\nactions/checkout@08c6903"]
    S1 --> S2["initialise CodeQL\ngithub/codeql-action/init\nlanguages: cpp"]
    S2 --> S3["autobuild\ngit submodule update --init --recursive\ncmake -S . -B build ...\ncmake --build build --config Release --parallel"]
    S3 --> S4["analyse with CodeQL\ngithub/codeql-action/analyze"]
    S4 --> Result["Security findings\npublished to GitHub\nSecurity tab"]
```

Sources: [.github/workflows/analyse.yml:19-32]()

### Key Differences from the Build Workflow

The autobuild step in `analyse.yml` differs from the build workflow's checkout-based submodule initialization in one important way: it explicitly runs `git submodule update --init --recursive` in the shell rather than relying on the `submodules: true` parameter of `actions/checkout`. This is the pattern required by the CodeQL autobuild action.

[.github/workflows/analyse.yml:27-30]()

The CMake invocation is otherwise identical to the build workflow:

```
cmake -S . -B build -DIdaSdk_DIR=third_party/idasdk/src -DHexRaysSdk_ROOT_DIR=third_party/idasdk/src
cmake --build build --config Release --parallel
```

---

## Workflow Comparison

**Figure 3 — Trigger Conditions and Scope**

```mermaid
flowchart LR
    any_push["Push to any branch"]
    master_push["Push to master"]

    any_push --> BW["build.yml\nbuild-windows\nbuild-linux\nbuild-macos"]
    master_push --> AW["analyse.yml\nanalyse-all (cpp)"]

    BW --> artifacts["6 artifacts uploaded\n(.dll / .so / .dylib\nfor plugin and loader)"]
    AW --> codeql["CodeQL SARIF results\ngithub/codeql-action/analyze"]
```

Sources: [.github/workflows/build.yml:3-5](), [.github/workflows/analyse.yml:3-5]()

| Attribute | `build.yml` | `analyse.yml` |
|---|---|---|
| Trigger | Any push | Push to `master` only |
| Runners | Windows, Linux, macOS | Linux only |
| Submodule init | `submodules: true` in checkout | `git submodule update --init --recursive` |
| Build command | `cmake` configure + build | `cmake` configure + build (inside autobuild) |
| Outputs | Uploaded `.dll`/`.so`/`.dylib` artifacts | CodeQL security findings |
| `fail-fast` | N/A (no matrix) | `false` |

---

## Pinned Action Versions

All actions in both workflows reference pinned commit SHAs rather than mutable version tags. This is a supply-chain security practice that prevents unintended changes from upstream action updates.

| Action | Pinned SHA |
|---|---|
| `actions/checkout` | `08c6903cd8c0fde910a37f88322edcfb5dd907a8` |
| `actions/upload-artifact` | `ea165f8d65b6e75b540449e92b4886f43607fa02` |
| `github/codeql-action/init` | `d3678e237b9c32a6c9bffb3315c335f976f3549f` |
| `github/codeql-action/analyze` | `d3678e237b9c32a6c9bffb3315c335f976f3549f` |

Sources: [.github/workflows/build.yml:10-11](), [.github/workflows/build.yml:17-18](), [.github/workflows/analyse.yml:21-22](), [.github/workflows/analyse.yml:24-25](), [.github/workflows/analyse.yml:32]()