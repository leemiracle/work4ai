<!-- source: DeepWiki mcp.deepwiki.com · repo Werni2A/OpenOrCadParser · page 6 Testing & Tooling · fetched 2026-11-16 -->

# Testing & Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/tests.md](doc/tests.md)
- [run_tests.py](run_tests.py)
- [test/py/requirements.txt](test/py/requirements.txt)

</details>



## Overview

Testing a parser for an undocumented, proprietary binary format like OrCAD presents unique challenges. Hardcoded unit tests are insufficient because expected outputs for complex schematics and symbol libraries are rarely known a priori. Instead, OpenOrCadParser employs a black-box regression testing pipeline that tracks parse error counts across hundreds of real-world open-source designs. 

This parent page provides a high-level overview of the regression test harness, CI workflows, code formatting scripts, and auxiliary Rust utilities. For deep technical details, refer to the child pages:
- Test Harness & Generated Tests: See [Test Harness & Generated Tests](#6.1)
- CI Pipelines: See [CI Pipelines](#6.2)
- Code Style & Dev Tooling: See [Code Style & Dev Tooling](#6.3)
- cfb_utils (Rust CFBF Pack/Unpack): See [cfb_utils (Rust CFBF Pack/Unpack)](#6.4)

Sources: `[doc/tests.md:1-8]()`

---

## Regression Testing & Test Harness

The regression suite treats external open-source design repositories as black boxes. Instead of asserting exact structural layouts, the test harness parses large collections of `.DSN`, `.OLB`, and related files, measuring the aggregate number of parsing errors and comparing them against established thresholds stored in inventory files. Multi-threaded sharding accelerates execution, while file-locking mechanisms prevent race conditions during parallel error-count logging.

```mermaid
graph TD
  A["run_tests.py"] -->|SpawnsShards| B["TestThread"]
  B -->|ExecutesBinary| C["build/test/test (Catch2)"]
  C -->|ValidatesAgainst| D["repos.yaml"]
  C -->|SynchronizesVia| E["test_err_cnt.log.lock"]
```

For details on test generation scripts, the database schema, and error-count assertions, see [Test Harness & Generated Tests](#6.1).

Sources: `[run_tests.py:37-98]`, `[doc/tests.md:5-8]()`

---

## Continuous Integration Pipelines

Automated validation across multiple operating systems ensures that parser changes do not introduce platform-specific compilation issues or regressions. The Continuous Integration pipeline leverages GitHub Actions to bootstrap dependencies via `vcpkg`, download test design suites, and execute the complete build and test matrix on Ubuntu, macOS, and Windows environments.

For details on workflow steps, job configurations, and environment bootstrapping, see [CI Pipelines](#6.2).

Sources: `[run_tests.py:1-111]`

---

## Code Style & Development Tooling

To maintain a consistent codebase across contributions, OpenOrCadParser relies on automated formatting and static analysis rules. Code style is enforced using `clang-format` and `clang-tidy`, driven by wrapper scripts such as `format.sh`. Additionally, repository hygiene is maintained through standardized `.editorconfig` and `.gitignore` configurations.

For details on style rules, configuration files, and formatting scripts, see [Code Style & Dev Tooling](#6.3).

Sources: `[run_tests.py:1-111]`

---

## Auxiliary Tools (cfb_utils)

Inspecting and debugging low-level Compound File Binary Format (CFBF) streams often requires dedicated container-level tooling. The repository includes `cfb_utils`, a companion Rust crate providing command-line utilities (`cfb_pack` and `cfb_unpack`) to unpack OrCAD containers into directory trees for inspection or rebuild them from modified stream files.

```mermaid
graph TD
  A["testing.py"] -->|DownloadsRepos| B["OpenSourceDesigns"]
  C["format.sh"] -->|InvokesClangFormat| D["SourceFiles"]
  E["cfb_utils"] -->|PacksUnpacks| F["CFBFContainers"]
  G["run_tests.py"] -->|ExecutesSuite| H["Catch2Suite"]
```

For details on the Rust implementation, binary usage, and container manipulation workflows, see [cfb_utils (Rust CFBF Pack/Unpack)](#6.4).

Sources: `[doc/tests.md:1-21]()`

---

