<!-- source: DeepWiki mcp.deepwiki.com · repo nmatt0/mithril · page 5 Testing, CI and Packaging · fetched 2026-11-16 -->

# Testing, CI and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [mithril.1](mithril.1)

</details>



## Purpose and Scope

This page provides a high-level overview of the quality assurance, continuous integration (CI), testing infrastructure, and packaging pipelines used in the `mithril` codebase. The quality and distribution framework ensures reliable cross-platform builds, regression-free analysis passes, robust fuzzing, and consistent versioning across releases.

For deep technical details, refer to the child pages:
- [Test Suites](#5.1) — Covers `mithril_unit` C++ tests, Python regression drivers, fixture generation, `tests/run.sh`, and CTest configuration.
- [Fuzzing and CI Workflows](#5.2) — Covers fuzz harnesses, build scripts, GitHub Actions pipelines (`ci.yml`, `release.yml`), and version consistency validations.
- [Packaging and Distribution](#5.3) — Covers Debian packaging structures, Nix flakes/derivations, the `VERSION` single source of truth file, and the man page (`mithril.1`).

---

## 5.1 Test Suites Overview

The testing framework combines C++ unit tests, Python integration/regression scripts, and fixture generation tools to validate engine primitives, rule matchers, and analysis passes. Test integration is managed through CMake's CTest framework [CMakeLists.txt:116-157]().

```mermaid
graph TD
    A["Test Execution Runner"] --> B["mithril_unit C++ Suite"]
    A --> C["Python Regression Drivers"]
    A --> D["Fixture & Corpus Tools"]
    B --> E["Engine Primitives & Secrets [CMakeLists.txt:71-108]"]
    C --> F["Per-Detector Validation [CMakeLists.txt:139-156]"]
    D --> G["Corpus Consistency [CMakeLists.txt:129-134]"]

    sub:Sources[Sources: CMakeLists.txt:71-156]
```

For details, see [Test Suites](#5.1).

---

## 5.2 Fuzzing and CI Workflows

Continuous integration pipelines automate building, sanitizer verification, and release preparation. Version consistency is strictly enforced between the central `VERSION` file, CMake configurations, and packaging manifests. Fuzz harnesses target parser and decoder boundaries to maintain memory safety.

```mermaid
graph TD
    A["CI Pipelines"] --> B["ci.yml Build & Test"]
    A --> C["release.yml Artifacts"]
    B --> D["Sanitizer Checks [CMakeLists.txt:17-22]"]
    C --> E["Version Verification [CMakeLists.txt:2-5]"]

    sub:Sources[Sources: CMakeLists.txt:2-22]
```

For details, see [Fuzzing and CI Workflows](#5.2).

---

## 5.3 Packaging and Distribution

Distribution infrastructure relies on a single source of truth (`VERSION`) [CMakeLists.txt:2-5]() referenced by build targets, Nix derivations, and installation scripts. Artifacts include the core executable, manual pages (`mithril.1`) [CMakeLists.txt:161](), Debian package definitions, and Nix flakes.

```mermaid
graph TD
    A["Single Source of Truth"] --> B["VERSION [CMakeLists.txt:2-5]"]
    B --> C["CMake Project Version [CMakeLists.txt:5]"]
    B --> D["Nix Derivation"]
    B --> E["Debian Changelog"]
    C --> F["Installation Targets [CMakeLists.txt:159-161]"]

    sub:Sources[Sources: CMakeLists.txt:2-161]
```

For details, see [Packaging and Distribution](#5.3).

---

