<!-- source: DeepWiki mcp.deepwiki.com · repo PrimeIntellect-ai/prime-agent · page 9 Infrastructure, CI, and Testing · fetched 2026-11-19 -->

# Infrastructure, CI, and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/dependency-audit/action.yml](.github/actions/dependency-audit/action.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/continuous.yml](.github/workflows/continuous.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [Makefile](Makefile)
- [crates/pa-models/tests/parity.rs](crates/pa-models/tests/parity.rs)
- [scripts/package_release.py](scripts/package_release.py)
- [scripts/release/assemble_artifacts.py](scripts/release/assemble_artifacts.py)
- [scripts/release/assemble_source.py](scripts/release/assemble_source.py)
- [scripts/release/bundle_catalog.py](scripts/release/bundle_catalog.py)
- [scripts/release/test_catalog_assets.py](scripts/release/test_catalog_assets.py)

</details>



## Purpose and scope

This page gives a high-level map of Prime Agent’s CI gates, continuous builds, release packaging, and testing approach. It connects the human-facing concepts to the workflow files and scripts that implement them; detailed workflow behavior, packaging procedures, and test categories are covered in the child pages. [`.github/workflows/ci.yml:1-15`]() [`.github/workflows/release.yml:1-21`]()

- For details on CI gates, test sharding, cross-target checks, and related workflows, see [CI Workflows](#9.1).
- For details on tag validation, artifact assembly, and release packaging, see [Release and Packaging](#9.2).
- For details on unit, integration, and other test suites, see [Testing Strategy](#9.3).

Sources: `.github/workflows/ci.yml:1-15`; `.github/workflows/release.yml:1-21`

## Continuous Integration Workflows

The main CI workflow runs on pushes to `main`, pull requests targeting `main`, and merge-queue candidates. It gates formatting, workspace compilation and linting, and tests; the test phase is distributed across shards. Pull requests can use a touched-crate selection, while pushes and merge-queue runs provide full-workspace test coverage. [`.github/workflows/ci.yml:6-15`]() [`.github/workflows/ci.yml:22-60`]() [`.github/workflows/ci.yml:93-112`]()

The continuous build workflow is separate from the test gate: it builds downloadable artifacts for `main` without creating tags or releases. It includes a dependency-audit gate and a staleness check so superseded pushes can skip expensive builds. The local `Makefile` exposes corresponding development gates, including `check`, `deny`, and Windows cross-check targets. For workflow-by-workflow detail, see [CI Workflows](#9.1). [`.github/workflows/continuous.yml:1-8`]() [`.github/workflows/continuous.yml:27-40`]() [`.github/workflows/continuous.yml:91-113`]() [`Makefile:1-37`]()

Sources: `.github/workflows/ci.yml:6-15,22-60,93-112`; `.github/workflows/continuous.yml:1-8,27-40,91-113`; `Makefile:1-37`

## Release and Packaging Automation

Release automation starts with a version-checked tag. Stable tags build release artifacts; beta tags reuse artifacts from the continuous build where available, while the Windows target is built on both routes. The workflow resolves one bundled catalog revision for the run, and the artifact assembly script stages the executable alongside the runtime, skills, documentation, and validated catalog assets. [`.github/workflows/release.yml:1-21`]() [`.github/workflows/release.yml:28-35`]() [`.github/workflows/release.yml:53-80`]() [`.github/workflows/release.yml:83-105`]() [`scripts/release/assemble_artifacts.py:2-23`]() [`scripts/release/assemble_artifacts.py:67-84`]()

The `Makefile` provides a local `release-dry-run` that builds, assembles, and verifies a host-target artifact. For the detailed release routes, platform packaging, and release verification, see [Release and Packaging](#9.2). [`Makefile:69-77`]() [`Makefile:116-126`]()

Sources: `.github/workflows/release.yml:1-21,28-35,53-80,83-105`; `scripts/release/assemble_artifacts.py:2-23,67-84`; `Makefile:69-77,116-126`

## Testing Strategy Overview

The CI test phase aims to preserve the coverage of a serial workspace test run while splitting test binaries into stable shards. Its summary audit checks that the shard assignments are disjoint and complete. The workflow also accounts for integration targets and compile-only targets in the shard run. [`.github/workflows/ci.yml:45-60`]()

Tests also validate specific data and packaging boundaries. For example, `crates/pa-models/tests/parity.rs` checks parsing and transport pinning against a catalog fixture, while `scripts/release/test_catalog_assets.py` describes offline, network-stub, and packaging checks for bundled catalog assets. See [Testing Strategy](#9.3) for the broader test landscape. [`crates/pa-models/tests/parity.rs:1-18`]() [`crates/pa-models/tests/parity.rs:29-75`]() [`scripts/release/test_catalog_assets.py:1-11`]() [`scripts/release/test_catalog_assets.py:63-107`]()

Sources: `.github/workflows/ci.yml:45-60`; `crates/pa-models/tests/parity.rs:1-18,29-75`; `scripts/release/test_catalog_assets.py:1-11,63-107`

## Infrastructure Development Mapping Diagrams

These diagrams link the concepts discussed on this page to workflow and script names that can be searched directly in the repository.

### CI concepts and workflow entities

```mermaid
graph TD
    subgraph "Natural language space"
        CI["CI gates"]
        FullTests["Workspace test coverage"]
        BranchBuild["Continuous branch artifacts"]
        Audit["Dependency audit"]
    end

    subgraph "Code entity space"
        ci[".github/workflows/ci.yml"]
        shard["SHARD_COUNT"]
        continuous[".github/workflows/continuous.yml"]
        deny["deny job"]
        action[".github/actions/dependency-audit/action.yml"]
        make["Makefile"]
    end

    CI --> ci
    FullTests --> ci
    FullTests --> shard
    BranchBuild --> continuous
    Audit --> deny
    deny --> action
    CI --> make
```

Sources: `.github/workflows/ci.yml:6-15,45-60,93-112`; `.github/workflows/continuous.yml:91-113`; `.github/actions/dependency-audit/action.yml:1-24`; `Makefile:1-37`

### Release concepts and packaging entities

```mermaid
graph TD
    subgraph "Natural language space"
        Tag["Versioned release tag"]
        Stable["Stable release build"]
        Beta["Beta artifact reuse"]
        Catalog["Bundled catalog assets"]
        Package["Release package"]
        Local["Local dry run"]
    end

    subgraph "Code entity space"
        release[".github/workflows/release.yml"]
        tagcheck["tag-check"]
        reuse["reuse-continuous"]
        bundle["scripts/release/bundle_catalog.py"]
        assembler["scripts/release/assemble_artifacts.py"]
        verify["scripts/release/verify_release.py"]
        make["Makefile release-dry-run"]
    end

    Tag --> release
    release --> tagcheck
    Stable --> release
    Beta --> reuse
    Catalog --> bundle
    Package --> assembler
    Local --> make
    make --> assembler
    make --> verify
```

Sources: `.github/workflows/release.yml:1-21,28-35,53-80,83-105`; `scripts/release/bundle_catalog.py:1-37`; `scripts/release/assemble_artifacts.py:2-23`; `Makefile:116-126`

## Summary

The infrastructure separates three related responsibilities: `ci.yml` checks code and tests, `continuous.yml` produces branch-build artifacts, and `release.yml` packages and promotes tagged releases. The `Makefile` provides local counterparts for core checks and release dry-runs, while tests cover workspace behavior and selected data and packaging contracts. For details, follow the child pages: [CI Workflows](#9.1), [Release and Packaging](#9.2), and [Testing Strategy](#9.3). [`.github/workflows/ci.yml:6-15`]() [`.github/workflows/continuous.yml:1-8`]() [`.github/workflows/release.yml:1-21`]() [`Makefile:1-6`]() [`Makefile:116-126`]()

Sources: `.github/workflows/ci.yml:6-15`; `.github/workflows/continuous.yml:1-8`; `.github/workflows/release.yml:1-21`; `Makefile:1-6,116-126`

---

