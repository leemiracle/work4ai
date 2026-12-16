<!-- source: DeepWiki mcp.deepwiki.com · repo astral-sh/uv · page 3 Dependency Resolution · fetched 2026-11-19 -->

# Dependency Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [STYLE.md](STYLE.md)
- [crates/uv-resolver/Cargo.toml](crates/uv-resolver/Cargo.toml)
- [crates/uv-resolver/src/dependency_provider.rs](crates/uv-resolver/src/dependency_provider.rs)
- [crates/uv-resolver/src/error.rs](crates/uv-resolver/src/error.rs)
- [crates/uv-resolver/src/lib.rs](crates/uv-resolver/src/lib.rs)
- [crates/uv-resolver/src/pubgrub/dependencies.rs](crates/uv-resolver/src/pubgrub/dependencies.rs)
- [crates/uv-resolver/src/pubgrub/mod.rs](crates/uv-resolver/src/pubgrub/mod.rs)
- [crates/uv-resolver/src/pubgrub/package.rs](crates/uv-resolver/src/pubgrub/package.rs)
- [crates/uv-resolver/src/pubgrub/priority.rs](crates/uv-resolver/src/pubgrub/priority.rs)
- [crates/uv-resolver/src/pubgrub/report.rs](crates/uv-resolver/src/pubgrub/report.rs)
- [crates/uv-resolver/src/resolver/availability.rs](crates/uv-resolver/src/resolver/availability.rs)
- [crates/uv-resolver/src/resolver/batch_prefetch.rs](crates/uv-resolver/src/resolver/batch_prefetch.rs)
- [crates/uv-resolver/src/resolver/mod.rs](crates/uv-resolver/src/resolver/mod.rs)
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



This page provides a high-level overview of uv's dependency resolution subsystem. Dependency resolution takes a list of user-specified requirements and translates them into a set of compatible package versions suitable for the target environment(s). This process involves parsing requirements and sources, applying SAT-solving strategies, forking dependency graphs for environment markers, and producing structured output resolutions.

## Scoping and Child Pages

As a parent page, this section covers high-level concepts and architecture. For deep technical details, please consult the child pages:
- [PubGrub Resolver](#3.1) — Explanation of the PubGrub SAT-solving algorithm, marker environment forking, conflict tracking, and priority system.
- [Requirements and Version Parsing](#3.2) — Parsing of dependency specifications, PEP 440 version handling, PEP 508 markers, and management of Python version requirements.
- [Package Indexes and Index Strategy](#3.3) — Package index configuration, index priority strategies including `FirstIndex` and `UnsafeBestMatch`, flat indexes, alternative indexes, and PyTorch index auto-selection.

---

## Architecture Overview

The primary entrypoint for dependency resolution is the `Resolver` struct [crates/uv-resolver/src/resolver/mod.rs:117-120](). It encapsulates the current state of resolution via `ResolverState` [crates/uv-resolver/src/resolver/mod.rs:124-158](), which tracks constraints, environment information, indexes, and installed packages, coordinating with a `ResolverProvider` for metadata access.

### Resolver Subsystem Components
```mermaid
graph TB
    subgraph "ResolverCore"
        Resolver["Resolver<Provider, InstalledPackages>"]
        ResolverState["ResolverState<InstalledPackages>"]
    end
    
    subgraph "PubGrubAlgorithm"
        PubGrubPackage["PubGrubPackage"]
        PubGrubDependency["PubGrubDependency"]
    end
    
    subgraph "ResolutionContext"
        Manifest["Manifest"]
        Preferences["Preferences"]
        Constraints["Constraints"]
        Urls["Urls"]
        Indexes["Indexes"]
    end
    
    Resolver --> ResolverState
    ResolverState --> Manifest
    
    PubGrubDependency --> PubGrubPackage
    
    Manifest --> Preferences
    Manifest --> Constraints
    Manifest --> Urls
```
Sources: [crates/uv-resolver/src/resolver/mod.rs:117-158]()

---

## Resolution Process Overview

Dependency resolution proceeds in an iterative loop managed by the resolver, handling both platform-specific resolutions and universal multi-environment resolutions. During cold-cache scenarios or deep resolution trees, uv utilizes a batch prefetcher [crates/uv-resolver/src/resolver/batch_prefetch.rs:36-49]() to fetch metadata efficiently across candidate versions.

### High-Level Resolution Flow
```mermaid
flowchart TD
    START["Resolver::solve"] --> CREATE["Initialize initial fork states"]
    CREATE --> FORK_LOOP["For each fork: loop"]
    PROPAGATE["pubgrub.unit_propagation"] --> CHECK_RESULT{"Is propagation successful?"}
    CHECK_RESULT -->|Err| ERR_HANDLE["convert_no_solution_err"]
    CHECK_RESULT -->|Ok| RECORD_CONFLICTS["Record conflicts"]
    RECORD_CONFLICTS --> PREFETCH["Batch prefetch metadata"]
    PREFETCH --> SELECT_PKG["Select next package priority"]
    SELECT_PKG --> CHOOSE_VERSION["Choose version via CandidateSelector"]
    CHOOSE_VERSION --> DEPS_GETTER["Fetch dependencies for chosen version"]
    DEPS_GETTER --> ADD_DEPS["Add dependencies to PubGrub state"]
    ADD_DEPS --> BACK_TO_PROP["Continue unit propagation"]
```
Sources: [crates/uv-resolver/src/resolver/mod.rs:117-158](), [crates/uv-resolver/src/resolver/batch_prefetch.rs:36-49]()

---

## PubGrub Solver and Package Modeling

uv implements the PubGrub dependency resolution algorithm, optimized for version constraints and efficient conflict-driven backtracking. Packages are modeled using the `PubGrubPackage` struct [crates/uv-resolver/src/pubgrub/package.rs:12-14](), which wraps `PubGrubPackageInner` to distinguish between root requirements, Python versions, system packages, regular packages, and virtual proxy packages (extras, groups, markers) [crates/uv-resolver/src/pubgrub/package.rs:42-93]().

For detailed mechanics of the SAT solver, priority systems, conflict tracking, and forking behavior, see [PubGrub Resolver](#3.1).

Sources: [crates/uv-resolver/src/pubgrub/package.rs:12-93]()

---

# Cross-Space Association Diagrams

## From Natural Language Concepts to Core Code Entities

```mermaid
graph LR
    NL_Resolution["Dependency Resolution"] -- "Implemented by" --> Resolver
    NL_PubGrub["PubGrub Algorithm"] -- "SAT Logic" --> PubGrubState["ResolverState"]
    NL_Manifest["Project Requirements"] -- "Inputs" --> Manifest
    NL_InMemoryIndex["Metadata Cache"] -- "Caching" --> InMemoryIndex
    NL_Forking["Universal Resolution"] -- "Multi-env" --> ForkMap
    NL_PythonReq["Python Version Constraints"] -- "Compatibility" --> PythonRequirement

    subgraph "NaturalLanguageSpace"
        NL_Resolution
        NL_PubGrub
        NL_Manifest
        NL_InMemoryIndex
        NL_Forking
        NL_PythonReq
    end
    
    subgraph "CodeEntitySpace"
        Resolver
        PubGrubState
        Manifest
        InMemoryIndex
        ForkMap
        PythonRequirement
    end
```
Sources: [crates/uv-resolver/src/resolver/mod.rs:117-158]()

## PubGrub Algorithm and Data Structures Mapping

```mermaid
graph TD
    SysPubGrub["PubGrub Algorithm"] -- "Manages" --> Code_PubGrubState["ResolverState"]
    Code_PubGrubState -- "Selects" --> Code_PubGrubPackage["PubGrubPackage"]
    Code_PubGrubState -- "Tracks" --> Code_Incompatibility["Conflicts"]
    Code_PubGrubDependency["PubGrubDependency"] -- "Defines" --> Code_PubGrubPackage
    Code_DerivationTree["DerivationTree"] -- "Formatted by" --> Code_PubGrubReportFormatter["PubGrubReportFormatter"]

    subgraph "AlgorithmConcepts"
        SysPubGrub
    end

    subgraph "ResolverCodeStructures"
        Code_PubGrubState
        Code_PubGrubPackage
        Code_PubGrubDependency
        Code_Incompatibility
        Code_DerivationTree
        Code_PubGrubReportFormatter
    end
```
Sources: [crates/uv-resolver/src/pubgrub/package.rs:12-93](), [crates/uv-resolver/src/pubgrub/dependencies.rs:77-103](), [crates/uv-resolver/src/pubgrub/report.rs:41-75]()

---

**Sources:**
- [crates/uv-resolver/src/resolver/mod.rs:117-158]()
- [crates/uv-resolver/src/pubgrub/package.rs:12-93]()
- [crates/uv-resolver/src/pubgrub/dependencies.rs:77-103]()
- [crates/uv-resolver/src/error.rs:41-140]()
- [crates/uv-resolver/src/pubgrub/report.rs:41-75]()
- [crates/uv-resolver/src/resolver/batch_prefetch.rs:36-49]()

---

