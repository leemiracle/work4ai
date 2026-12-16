<!-- source: DeepWiki mcp.deepwiki.com · repo astral-sh/uv · page 5 Installation System · fetched 2026-11-19 -->

# Installation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/uv-distribution-types/src/cached.rs](crates/uv-distribution-types/src/cached.rs)
- [crates/uv-distribution-types/src/id.rs](crates/uv-distribution-types/src/id.rs)
- [crates/uv-distribution-types/src/requested.rs](crates/uv-distribution-types/src/requested.rs)
- [crates/uv-distribution/src/index/built_wheel_index.rs](crates/uv-distribution/src/index/built_wheel_index.rs)
- [crates/uv-distribution/src/index/cached_wheel.rs](crates/uv-distribution/src/index/cached_wheel.rs)
- [crates/uv-distribution/src/index/registry_wheel_index.rs](crates/uv-distribution/src/index/registry_wheel_index.rs)
- [crates/uv-installer/src/plan.rs](crates/uv-installer/src/plan.rs)
- [crates/uv-installer/src/site_packages.rs](crates/uv-installer/src/site_packages.rs)

</details>



The Installation System in `uv` manages the end-to-end package installation pipeline following dependency resolution. Its role is to synchronize the target Python environment's `site-packages` directory with the resolved dependency graph, handling package planning, preparation, installation, and validation.

Sources: [crates/uv-installer/src/site_packages.rs:37-49](), [crates/uv-distribution-types/src/cached.rs:13-21]()

---

## Overview

The core installation process executes as a pipeline consisting of planning, preparation, installation, and validation phases:

1. **Planning**: The `Planner` (`[crates/uv-installer/src/plan.rs:1-49]()`) examines the target environment's installed packages (`SitePackages`), resolved packages, and cached wheel indexes to determine required actions.
2. **Preparation**: Required distributions are fetched, downloaded, or built into wheels (`CachedDist`, `[crates/uv-distribution-types/src/cached.rs:13-21]()`).
3. **Installation**: The installer unpacks wheels into site-packages, generates entry-point scripts and trampolines, updates `RECORD` files, compiles bytecode, and executes link modes.
4. **Validation**: The system verifies requirement satisfaction and checks for conflicts.

### Core Installation Flow Architecture

```mermaid
graph TD
    Resolution["Resolution"]
    SitePackages["uv_installer::site_packages::SitePackages"]
    RegistryWheelIndex["uv_distribution::RegistryWheelIndex"]
    BuiltWheelIndex["uv_distribution::BuiltWheelIndex"]
    Planner["uv_installer::plan::Planner"]
    Plan["Plan"]
    CachedDist["uv_distribution_types::CachedDist"]
    Installer["Installer"]
    TargetEnv["PythonEnvironment"]

    Resolution --> Planner
    SitePackages --> Planner
    RegistryWheelIndex --> Planner
    BuiltWheelIndex --> Planner
    Planner --> Plan
    Plan --> CachedDist
    CachedDist --> Installer
    Installer --> TargetEnv
```

Sources: [crates/uv-installer/src/site_packages.rs:37-49](), [crates/uv-distribution/src/index/registry_wheel_index.rs:78-88](), [crates/uv-distribution/src/index/built_wheel_index.rs:23-32](), [crates/uv-distribution-types/src/cached.rs:13-21]()

---

## 5.1. Installation Planning and Site Packages

The `Planner` (`[crates/uv-installer/src/plan.rs:1-49]()`) determines what actions are required to achieve the target state from resolved dependencies:

- It introspects installed packages via `SitePackages`, which scans `site-packages` directories and indexes distributions by name and URL (`[crates/uv-installer/src/site_packages.rs:37-156]()`).
- It consults `RegistryWheelIndex` (`[crates/uv-distribution/src/index/registry_wheel_index.rs:78-88]`) and `BuiltWheelIndex` (`[crates/uv-distribution/src/index/built_wheel_index.rs:23-32]`) to reuse cached builds.

For details, see [Installation Planning and Site Packages](#5.1).

### Mapping: Planning Components to Code Space

```mermaid
graph TD
    SitePackagesStruct["uv_installer::site_packages::SitePackages"]
    PlannerStruct["uv_installer::plan::Planner"]
    RegistryWheelIndexStruct["uv_distribution::RegistryWheelIndex"]
    BuiltWheelIndexStruct["uv_distribution::BuiltWheelIndex"]
    PlanStruct["uv_installer::plan::Plan"]

    SitePackagesStruct --> PlannerStruct
    RegistryWheelIndexStruct --> PlannerStruct
    BuiltWheelIndexStruct --> PlannerStruct
    PlannerStruct --> PlanStruct
```

Sources: [crates/uv-installer/src/site_packages.rs:37-156](), [crates/uv-distribution/src/index/registry_wheel_index.rs:78-88](), [crates/uv-distribution/src/index/built_wheel_index.rs:23-32](), [crates/uv-installer/src/plan.rs:1-49]()

---

## 5.2. Wheel Installation and Linking

Once the planning and preparation phases locate or build suitable wheel distributions (represented as `CachedWheel` objects, `[crates/uv-distribution/src/index/cached_wheel.rs:36-50]()`), the installer deploys them into the environment:

- **Wheel extraction**: Unpacking archives into site-packages.
- **Script generation**: Creating command-line entry points and trampoline loaders.
- **RECORD updates**: Tracking installed files for uninstallation and verification.
- **Bytecode compilation**: Compiling `.py` files to `.pyc`.
- **Link modes**: Utilizing reflink, hardlink, symlink, or copy operations.

For implementation details, see [Wheel Installation and Linking](#5.2).

Sources: [crates/uv-distribution/src/index/cached_wheel.rs:36-50]()

---

## Integrity and Security

The installation system enforces environment correctness and package integrity through several safeguards:

- **Hash Validation**: Verifies downloaded and cached distributions against hash strategies (`[crates/uv-installer/src/plan.rs:1-49]()`).
- **Platform Compatibility**: Validates interpreter tags, Python version, and ABI requirements (`[crates/uv-installer/src/plan.rs:1-49]()`).
- **Cache Freshness**: Uses cache pointers and metadata validation to check local paths and distributions (`[crates/uv-distribution/src/index/cached_wheel.rs:75-131]()`).

Sources: [crates/uv-installer/src/plan.rs:1-49](), [crates/uv-distribution/src/index/cached_wheel.rs:75-131]()

---

# Summary

The installation system links dependency resolution outputs to actual environment states through planning (`Planner`), preparation, installation, and verification.

For comprehensive details, navigate to the child pages:
- [Installation Planning and Site Packages](#5.1)
- [Wheel Installation and Linking](#5.2)

---

