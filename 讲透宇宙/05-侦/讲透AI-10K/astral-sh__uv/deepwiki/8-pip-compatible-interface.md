<!-- source: DeepWiki mcp.deepwiki.com · repo astral-sh/uv · page 8 Pip-Compatible Interface · fetched 2026-11-19 -->

# Pip-Compatible Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [STYLE.md](STYLE.md)
- [crates/uv/tests/build/build.rs](crates/uv/tests/build/build.rs)
- [crates/uv/tests/lock/lock.rs](crates/uv/tests/lock/lock.rs)
- [crates/uv/tests/lock_scenarios/lock_conflict.rs](crates/uv/tests/lock_scenarios/lock_conflict.rs)
- [crates/uv/tests/pip/pip_sync.rs](crates/uv/tests/pip/pip_sync.rs)
- [crates/uv/tests/pip_compile/pip_compile.rs](crates/uv/tests/pip_compile/pip_compile.rs)
- [crates/uv/tests/pip_install/pip_install.rs](crates/uv/tests/pip_install/pip_install.rs)
- [crates/uv/tests/project/edit.rs](crates/uv/tests/project/edit.rs)
- [crates/uv/tests/project/run.rs](crates/uv/tests/project/run.rs)
- [crates/uv/tests/sync/sync.rs](crates/uv/tests/sync/sync.rs)
- [crates/uv/tests/tool/tool_install.rs](crates/uv/tests/tool/tool_install.rs)
- [crates/uv/tests/tool/tool_run.rs](crates/uv/tests/tool/tool_run.rs)
- [docs/concepts/projects/build.md](docs/concepts/projects/build.md)
- [docs/concepts/projects/config.md](docs/concepts/projects/config.md)
- [docs/concepts/projects/dependencies.md](docs/concepts/projects/dependencies.md)
- [docs/concepts/resolution.md](docs/concepts/resolution.md)
- [docs/guides/package.md](docs/guides/package.md)
- [docs/pip/compatibility.md](docs/pip/compatibility.md)
- [docs/pip/compile.md](docs/pip/compile.md)
- [docs/pip/dependencies.md](docs/pip/dependencies.md)
- [docs/pip/environments.md](docs/pip/environments.md)

</details>



## Purpose and Scope

The pip-compatible interface in `uv` provides drop-in replacements for standard Python package management workflows involving `pip`, `pip-tools`, and `virtualenv`. This interface is designed to offer a seamless migration path for users and CI/CD systems that depend on pip-like commands, while introducing enhanced features such as universal dependency resolution, cross-platform lockfiles, and hash verification for improved security and reproducibility.

This page serves as a high-level overview of the pip-compatible interface layer within `uv`. It discusses design philosophy, command architecture, requirement processing, and how these components interrelate. For command-specific implementation details and usage instructions, refer to the child pages [pip install and pip sync](#8.1) and [pip compile](#8.2).

Sources: `[crates/uv/tests/pip_install/pip_install.rs:136-153]()`, `[crates/uv/tests/pip_compile/pip_compile.rs:60-85]()`, `[docs/pip/compatibility.md:3-15]()`

---

## Design Philosophy

### Drop-In Compatibility

`uv`’s pip-compatible subsystem aims to replicate the experience of standard pip and pip-tools commands as closely as possible. It accepts the same command-line arguments and flags to minimize migration effort for existing users and automation scripts. For example, commands such as `uv pip install`, `uv pip sync`, and `uv pip compile` are designed to behave like their well-known counterparts (`[docs/pip/compatibility.md:3-8]()`).

Despite this compatibility, `uv` intentionally omits support for legacy pip configuration files such as `pip.conf` or environment variables prefixed with `PIP_` to avoid surprises and preserve a clean and predictable configuration architecture (`[docs/pip/compatibility.md:17-21]()`). This separation allows `uv` to introduce modern dependency management concepts without the baggage of legacy behavior.

### Performance and Reliability

The pip-compatible interface is engineered for improved performance and robustness:

- **Parallel Downloads and Caching:** `uv` uses a global content-addressable cache and parallelized HTTP client operations to achieve faster package fetches and builds compared to traditional pip (`[crates/uv/tests/pip_install/pip_install.rs:136-153]()`).  
- **Smart Environment Validation:** Installation commands validate the existing site-packages layout and compute minimal modification plans to avoid unnecessary changes and speed up workflows (`[crates/uv/tests/sync/sync.rs:39-47]()`).  
- **Security:** When requirements specify hash digests (e.g., in `requirements.txt`), `uv` enforces strict hash checking modes by default to prevent supply chain attacks (`[crates/uv/tests/pip/pip_sync.rs:112-122]()`).
- **Universal Lockfiles:** The system supports universal lockfiles that describe multiple platforms and Python versions, enabling robust reproducible installs across diverse deployment targets (`[docs/concepts/resolution.md:106-128]()`).

Sources: `[docs/pip/compatibility.md:3-40]()`, `[crates/uv/tests/sync/sync.rs:39-47]()`, `[docs/concepts/resolution.md:106-128]()`

---

## Command Architecture

At the CLI layer, the pip-compatible interface routes commands such as `install`, `sync`, `list`, `tree`, and inspection utilities to specialized handlers under the `uv-pip-commands` crate. These handlers share common utilities for requirement parsing, environment detection, and resolution logic.

The core dependency resolution is delegated to the `uv_resolver` crate, while build orchestration and installation planning leverage `uv_installer`, `uv_distribution`, and `uv_python_discovery` subsystems.

### Pip Command Dispatch and Core Logic

Diagram: Pip Command Dispatch Architecture
```mermaid
graph TD
    subgraph "CLI_Layer"
        Install["\"pip_install()\""]
        Sync["\"pip_sync()\""]
        List["\"pip_list()\""]
        Tree["\"pip_tree()\""]
    end

    subgraph "Core_Engines"
        Resolver["\"uv_resolver::Resolver\""]
        Installer["\"uv_installer::Installer\""]
        SitePackages["\"uv_installer::SitePackages\""]
        EnvDiscovery["\"uv_python_discovery::find_environment\""]
    end

    Install --> Resolver
    Install --> Installer
    Sync --> Resolver
    Sync --> Installer
    List --> SitePackages
    Tree --> SitePackages
    List --> EnvDiscovery
    Tree --> EnvDiscovery
    
    Installer --> SitePackages
```

This architecture allows reuse of core resolution and installation logic across various pip-compatible commands while providing specialization for their semantic differences.

Sources: `[crates/uv/tests/pip_install/pip_install.rs:136-153]()`, `[crates/uv/tests/pip/pip_sync.rs:112-122]()`

---

## Requirements Processing and Pipeline

The interface establishes a structured pipeline that transforms user-supplied raw requirements into fully resolved and installable package sets.

1. **Input Requirements:** The system accepts multiple source types including requirements files, constraints, overrides, and excludes (`[crates/uv/tests/pip_compile/pip_compile.rs:60-85]()`).

2. **Parsing & Specification:** Inputs are parsed into a unified `RequirementsSpecification` structure that consolidates dependency definitions and associated metadata (`[crates/uv/tests/pip_compile/pip_compile.rs:60-111]()`).

3. **Dependency Resolution:** Using the resolver backend, the system produces a resolution graph with fully pinned versions and compatibility markers (`[docs/concepts/resolution.md:106-128]()`).

4. **Installation Planning:** The `uv_installer::Planner` examines existing site-packages, computes a minimal set of installation or removal operations, and coordinates package deployments (`[crates/uv/tests/sync/sync.rs:39-47]()`).

Diagram: Requirements Pipeline Flow
```mermaid
graph LR
    subgraph "Input_Sources"
        Sources["\"RequirementsSource\""]
    end
    
    subgraph "Processing_Entities"
        Spec["\"RequirementsSpecification\""]
        Resolution["\"uv_distribution_types::Resolution\""]
    end
    
    subgraph "Execution_Engine"
        Planner["\"uv_installer::Planner\""]
        Site["\"uv_installer::SitePackages\""]
    end
    
    Sources --> Spec
    Spec --> Resolution
    Resolution --> Planner
    Planner --> Site
```

This data flow ensures robust, accurate package management that respects project constraints, platform targets, and build isolation policies.

Sources: `[crates/uv/tests/pip_compile/pip_compile.rs:60-111]()`, `[docs/concepts/resolution.md:106-128]()`, `[crates/uv/tests/sync/sync.rs:39-47]()`

---

## Sub-Topics and Child Pages

### pip install and pip sync

These commands manage package installation and environment synchronization:

- **pip install:** Adds or upgrades packages in the current environment based on resolved requirements, handling editable packages, hash validation, and build options (`[crates/uv/tests/pip_install/pip_install.rs:136-153]()`). It preserves environment consistency by minimizing unnecessary modifications.

- **pip sync:** Synchronizes the entire environment to match a lockfile or requirements specification, removing packages not listed and guaranteeing strict reproducibility (`[crates/uv/tests/sync/sync.rs:39-47]()`).

This command set also includes inspection commands such as `list`, `tree`, `show`, `freeze`, `check`, and `uninstall`, along with support for hash-checking modes and experimental integrations (`[crates/uv/tests/pip/pip_sync.rs:112-122]()`).

Detailed information is covered on the child page: [pip install and pip sync](#8.1).

Sources: `[crates/uv/tests/pip_install/pip_install.rs:136-153]()`, `[crates/uv/tests/sync/sync.rs:39-47]`, `[crates/uv/tests/pip/pip_sync.rs:112-122]()`

---

### pip compile

This command transforms loose dependency specifications into fully pinned requirement files (`[crates/uv/tests/pip_compile/pip_compile.rs:60-85]()`). It supports various resolution modes including universal resolution for multi-environment builds and outputs formats compatible with `pip-tools`, such as requirements files with explicit hashes (`[docs/concepts/resolution.md:106-128]()`).

Key features include:

- Support for different output formats and filename validations (`[crates/uv/tests/pip_compile/pip_compile.rs:183-208]()`)  
- Advanced resolution options and fork strategies (`[docs/concepts/resolution.md:84-128]()`)  
- Inclusion of hashes and environment markers (`[crates/uv/tests/pip_compile/pip_compile.rs:60-85]()`)  
- Configuration options affecting index usage and build options (`[docs/pip/compatibility.md:68-112]()`)  

Refer to the detailed documentation on the child page: [pip compile](#8.2).

Sources: `[crates/uv/tests/pip_compile/pip_compile.rs:60-208]()`, `[docs/concepts/resolution.md:84-128]()`, `[docs/pip/compatibility.md:68-112]()`

---

## Migration Path

Users transitioning from `pip`, `pip-tools`, or `virtualenv` to `uv` can follow this recommended progression:

1. **Set up virtual environments** with `uv venv`, which integrates tightly with the dependency resolution engine and supports centralized environment layouts (`[crates/uv/tests/pip/pip_sync.rs:58-86]()`).

2. **Compile requirements** into reproducible lockfiles using `uv pip compile` to pin dependencies and generate consistent output files (`[crates/uv/tests/pip_compile/pip_compile.rs:60-85]()`). This step benefits from universal resolution to handle multiple platforms and Python versions seamlessly (`[docs/concepts/resolution.md:106-128]()`).

3. **Install and synchronize environments** with `uv pip install` or `uv pip sync` to enforce the resolved dependency state within the active environment (`[crates/uv/tests/pip_install/pip_install.rs:136-153]()`, `[crates/uv/tests/sync/sync.rs:39-47]()`).

This approach preserves existing workflows while unlocking higher performance, reliability, and security benefits from `uv`.

Sources: `[crates/uv/tests/pip/pip_sync.rs:58-86]()`, `[crates/uv/tests/pip_compile/pip_compile.rs:60-85]()`, `[docs/concepts/resolution.md:106-128]()`, `[crates/uv/tests/pip_install/pip_install.rs:136-153]()`, `[crates/uv/tests/sync/sync.rs:39-47]()`

---

