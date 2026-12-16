<!-- source: DeepWiki mcp.deepwiki.com · repo Zagitta/gpu-unlock · page 5 CI and Testing Infrastructure · fetched 2026-11-19 -->

# CI and Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [tests/docker.sh](tests/docker.sh)

</details>



This page provides an overview of how the `gpu-unlock` project is validated and tested across multiple Linux distributions. The continuous integration and testing infrastructure ensures that kernel modules build cleanly with `-Werror`, native distribution packages compile correctly, and install/remove smoke tests succeed. 

Sources: [.github/workflows/ci.yml:1-100](), [tests/docker.sh:1-56]()

```mermaid
graph TD
    subWorkflow["GitHub Actions CI Pipeline"] --> inputsJob["inputs Job [.github/workflows/ci.yml:19-32]"]
    subWorkflow --> moduleJob["module Job [.github/workflows/ci.yml:33-63]"]
    subWorkflow --> packageJob["package Job [.github/workflows/ci.yml:64-101]"]
    
    inputsJob --> cacheKey["Cache Keyed on fetch_artifacts.py [.github/workflows/ci.yml:27]"]
    moduleJob --> modScript[".github/ci/module.sh"]
    packageJob --> pkgScript[".github/ci/package.sh"]
    packageJob --> installTest["tests/packaging/install.sh [.github/workflows/ci.yml:100]"]
```
*Diagram: CI Workflow Architecture bridging workflow definitions to build scripts.*

Sources: [.github/workflows/ci.yml:1-100]()

## 5.1 GitHub Actions Workflows

The primary automation is defined in `.github/workflows/ci.yml` [.github/workflows/ci.yml:1-101], which executes under strict concurrency controls and read-only permissions [.github/workflows/ci.yml:9-15]. The pipeline begins with an `inputs` job that caches pinned NVIDIA artifacts keyed on `firmware/fetch_artifacts.py` [.github/workflows/ci.yml:19-32]. Subsequent matrix jobs evaluate module builds and native package creation across Debian, Ubuntu, Fedora, and Arch Linux containers [.github/workflows/ci.yml:33-89].

For details, see [GitHub Actions Workflows](#5.1).

Sources: [.github/workflows/ci.yml:1-100]()

## 5.2 Module Build Verification

Module build validation is driven by `.github/ci/module.sh`. This script handles distribution-specific kernel header provisioning, header directory discovery and deduplication, and compiling `gpu_unlock.ko` with `-Werror` against every installed kernel version in the container environment.

For details, see [Module Build Verification](#5.2).

Sources: [.github/workflows/ci.yml:62]()

## 5.3 Packaging and Install Tests

Package validation uses `.github/ci/package.sh` to generate native packages per distribution, followed by `tests/packaging/install.sh` to verify installation and removal invariants [.github/workflows/ci.yml:99-100]. Developers can reproduce these exact CI jobs locally using `tests/docker.sh`, which mounts inputs and runs containerized build scripts across target distributions [tests/docker.sh:1-57].

```mermaid
graph TD
    localRun["tests/docker.sh [tests/docker.sh:1-57]"] --> parseArgs["Parse Job & Image Arguments [tests/docker.sh:9-19]"]
    parseArgs --> dockerExec["docker run [--rm -v] [tests/docker.sh:52-53]"]
    dockerExec --> containerScript["Container Setup Script [tests/docker.sh:23-46]"]
    containerScript --> runModule[".github/ci/module.sh [tests/docker.sh:40]"]
    containerScript --> runPackage[".github/ci/package.sh [tests/docker.sh:43]"]
    containerScript --> runInstall["tests/packaging/install.sh [tests/docker.sh:44]"]
```
*Diagram: Local Container Testing Pipeline bridging orchestration scripts to verification scripts.*

Sources: [.github/workflows/ci.yml:99-100](), [tests/docker.sh:1-56]()

For details, see [Packaging and Install Tests](#5.3).

Sources: [.github/workflows/ci.yml:99-100](), [tests/docker.sh:1-56]()

---

