<!-- source: DeepWiki mcp.deepwiki.com · repo UE4SS-RE/RE-UE4SS · page 9 CI/CD and Release Pipeline · fetched 2026-11-16 -->

# CI/CD and Release Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cmake-ci.yml](.github/workflows/cmake-ci.yml)
- [.github/workflows/cmake-experimental.yml](.github/workflows/cmake-experimental.yml)
- [.github/workflows/cmake-release.yml](.github/workflows/cmake-release.yml)
- [.github/workflows/cmake_build_ue4ss.yml](.github/workflows/cmake_build_ue4ss.yml)
- [.github/workflows/experimental.yml.disabled](.github/workflows/experimental.yml.disabled)
- [.github/workflows/msvc_build_ue4ss.yml.disabled](.github/workflows/msvc_build_ue4ss.yml.disabled)
- [.github/workflows/release.yml.disabled](.github/workflows/release.yml.disabled)
- [.github/workflows/ue4ss-ci.yml.disabled](.github/workflows/ue4ss-ci.yml.disabled)

</details>



## Purpose and Scope

This document provides an overview of the automated build, testing, release, and documentation deployment pipeline for UE4SS. The CI/CD infrastructure is implemented using GitHub Actions workflows and supporting Python scripts, ensuring consistent validation of pull requests, automated experimental builds from the `main` branch, production versioned releases, and documentation publishing.

For details on the shared build infrastructure and submodule workflows, see [Build Workflow Architecture](#9.1). For pull request validation, see [CI Validation Pipeline](#9.2). For experimental and stable release processes, see [Experimental and Stable Releases](#9.3). For documentation publishing, see [Documentation Deployment](#9.4).

Sources: [.github/workflows/cmake_build_ue4ss.yml:1-45](), [.github/workflows/cmake-ci.yml:1-30]()

---

## Workflow File Structure

The pipeline consists of several specialized workflows located in `.github/workflows/`:

| Workflow File | Trigger | Purpose |
|---------------|---------|---------|
| `cmake_build_ue4ss.yml` | Reusable call (`workflow_call`) | Shared build logic for CMake compilation, dependencies, and artifacts [.github/workflows/cmake_build_ue4ss.yml:1-45](). |
| `cmake-ci.yml` | `pull_request`, `workflow_dispatch` | Matrix validation builds across target modes and compilers [.github/workflows/cmake-ci.yml:1-30](). |
| `cmake-experimental.yml` | Push to `main`, `workflow_dispatch` | Change detection and experimental release publishing [.github/workflows/cmake-experimental.yml:1-25](). |
| `cmake-release.yml` | `workflow_dispatch` | Stable versioned releases, tagging, and packaging [.github/workflows/cmake-release.yml:1-15](). |
| `pushdocs.yml` | Push to `main`, `workflow_dispatch` | mdBook documentation building and GitHub Pages deployment [.github/workflows/pushdocs.yml:1-15](). |

Sources: [.github/workflows/cmake_build_ue4ss.yml:1-45](), [.github/workflows/cmake-ci.yml:1-30](), [.github/workflows/cmake-experimental.yml:1-25](), [.github/workflows/cmake-release.yml:1-15]()

---

## Pipeline Architecture Overview

The UE4SS CI/CD system centers around a reusable workflow (`cmake_build_ue4ss.yml`) that standardizes CMake configuration, dependency caching, and compilation across multiple triggers.

Pipeline Orchestration Workflow

```mermaid
graph TB
    subgraph "Trigger_Events"
        PREvent["on: pull_request"]
        PushEvent["on: push (main)"]
        DispatchEvent["on: workflow_dispatch"]
    end
    
    subgraph "cmake-ci.yml"
        GenMatrix["Job: calculate-matrix<br/>ProjectConfig.cmake"]
        BuildJob["Job: build"]
        ClangJob["Job: build-clang"]
    end
    
    subgraph "cmake-experimental.yml"
        DetectChanges["Job: check-changes"]
        ExpBuild["Job: build"]
    end
    
    subgraph "cmake-release.yml"
        PrepareRelease["Job: prepare-release<br/>release.py"]
        RelBuild["Job: build"]
    end
    
    subgraph "cmake_build_ue4ss.yml"
        BuildWorkflow["Reusable Workflow<br/>Inputs: build-mode, commit-sha"]
        CMakeConfig["cmake -S . -B build_dir"]
        NinjaBuild["ninja build targets"]
    end
    
    PREvent --> GenMatrix
    PushEvent --> DetectChanges
    DispatchEvent --> PrepareRelease
    
    GenMatrix --> BuildJob
    GenMatrix --> ClangJob
    DetectChanges --> ExpBuild
    PrepareRelease --> RelBuild
    
    BuildJob --> BuildWorkflow
    ClangJob --> BuildWorkflow
    ExpBuild --> BuildWorkflow
    RelBuild --> BuildWorkflow
    
    BuildWorkflow --> CMakeConfig
    CMakeConfig --> NinjaBuild
```

Sources: [.github/workflows/cmake_build_ue4ss.yml:1-49](), [.github/workflows/cmake-ci.yml:1-130](), [.github/workflows/cmake-experimental.yml:1-244](), [.github/workflows/cmake-release.yml:1-115]()

---

## Build Workflow Architecture
For details, see [Build Workflow Architecture](#9.1).

The reusable workflow `cmake_build_ue4ss.yml` provides the foundation for all compilation jobs in UE4SS. It encapsulates dependency caching (`actions/cache@v4`), compiler initialization (MSVC or Clang-CL), and build execution via CMake and Ninja.

Sources: [.github/workflows/cmake_build_ue4ss.yml:62-135]()

---

## CI Validation Pipeline
For details, see [CI Validation Pipeline](#9.2).

The `cmake-ci.yml` workflow dynamically builds matrix configurations derived from `cmake/modules/ProjectConfig.cmake` to ensure PRs do not break compilation across supported Unreal Engine targets and configurations.

Sources: [.github/workflows/cmake-ci.yml:45-71]()

---

## Experimental and Stable Releases
For details, see [Experimental and Stable Releases](#9.3).

UE4SS manages releases through two distinct workflows:
1. **Experimental Releases (`cmake-experimental.yml`)**: Automatically builds and pushes development versions on pushes to `main`, utilizing change detection (`git diff`) to reuse prior builds when only assets change [.github/workflows/cmake-experimental.yml:29-93]().
2. **Stable Releases (`cmake-release.yml`)**: Manual production releases coordinated via `tools/buildscripts/release.py` to bump versions, tag commits, package assets, and publish GitHub releases [.github/workflows/cmake-release.yml:36-96]().

Sources: [.github/workflows/cmake-experimental.yml:29-93](), [.github/workflows/cmake-release.yml:36-96]()

---

## Documentation Deployment
For details, see [Documentation Deployment](#9.4).

Documentation deployment is handled by `.github/workflows/pushdocs.yml`, which compiles the mdBook documentation structure and exports multi-versioned guides to GitHub Pages using Python helper scripts in `docs-export/` and `docs-repo-template/`.

Sources: [.github/workflows/pushdocs.yml:1-37](), [docs-export/export.py:63-80]()

---

