<!-- source: DeepWiki mcp.deepwiki.com · repo opensetlabs/openset-llm · page 6 CI, Packaging and Deployment · fetched 2026-12-07 -->

# CI, Packaging and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)

</details>



This page outlines the continuous integration, release packaging, and containerized deployment infrastructure for `openset-llm`. It describes how the codebase ensures correctness through automated testing, builds portable release bundles for distribution, and provides containerized environments for server deployments [.github/workflows/ci.yml:1-26]().

For detailed technical breakdowns, see the child pages:
- [CI Pipeline and Test Suite](#6.1)
- [Portable Release Packaging](#6.2)
- [Docker and Deployment](#6.3)

---

```mermaid
graph TD
    A["GitHubPushOrPR"] --> B["ci.yml"]
    B --> C["ShellScriptCheck"]
    B --> D["PythonCompile"]
    B --> E["UnitTestsDiscovery"]
    E --> F["tests/"]
    E --> G["bench/"]
    B --> H["READMEValidation"]

    sub-graph "Code Entities"
    C -.-> I["install.sh"]
    C -.-> J["serve"]
    C -.-> K["start"]
    D -.-> L["scripts/graft_mtp.py"]
    end
```
*Figure 1: High-level overview of the CI pipeline mapping workflow steps to validation targets [.github/workflows/ci.yml:1-26]().*

Sources: `.github/workflows/ci.yml:1-27`

---

## 6.1. CI Pipeline and Test Suite

The continuous integration pipeline is defined in `.github/workflows/ci.yml` and triggers on pushes and pull requests to the `main` branch [.github/workflows/ci.yml:1-5](). The workflow executes syntax checks across core shell scripts (such as `install.sh`, `serve`, `start`, and packaging scripts), compiles Python modules like `scripts/graft_mtp.py`, and runs full unit test suites using Python's `unittest` framework across both the `tests/` and `bench/` directories [.github/workflows/ci.yml:11-19](). Additionally, it validates that all relative file links in `README.md` resolve correctly [.github/workflows/ci.yml:20-26]().

For comprehensive documentation on test discovery, dependency bootstrapping, and test writing conventions, see [CI Pipeline and Test Suite](#6.1).

Sources: `.github/workflows/ci.yml:1-27`

---

## 6.2. Portable Release Packaging

To facilitate offline and cross-platform usage, `openset-llm` packages its compiled engines, scripts, and model graft recipes into portable archives. Packaging logic is driven by automation workflows and helper scripts like `scripts/package.sh`, generating checksums (`SHA256SUMS`) and stamping builds with unique `.engine-id` markers. Cross-compilation support (such as for `aarch64` targets) ensures the runtime can be shipped to diverse edge and server hardware.

For detailed instructions on release generation, script execution, and prebuilt verification, see [Portable Release Packaging](#6.2).

Sources: `.github/workflows/ci.yml:12`, `.github/workflows/ci.yml:17`

---

## 6.3. Docker and Deployment

For containerized environments, `openset-llm` provides a production-ready `Dockerfile`, orchestration configs via `docker-compose`, and container initialization scripts such as `docker/entrypoint.sh`. These components manage container startup, runtime flag passing, volume mounting for persistent model caches, and server hardening as documented in `docs/deployment.md`.

For container build workflows, server tuning, and deployment guides, see [Docker and Deployment](#6.3).

Sources: `.github/workflows/ci.yml:12`

---

