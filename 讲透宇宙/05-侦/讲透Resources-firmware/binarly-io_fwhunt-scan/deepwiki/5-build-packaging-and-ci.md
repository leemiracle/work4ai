<!-- source: DeepWiki mcp.deepwiki.com · repo binarly-io/fwhunt-scan · page 5 Build, Packaging and CI · fetched 2026-11-16 -->

# Build, Packaging and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/docker-release.yml](.github/workflows/docker-release.yml)
- [MANIFEST.in](MANIFEST.in)
- [setup.py](setup.py)

</details>



This section provides an overview of the build tooling, distribution packaging, containerization, and continuous integration (CI) pipelines used across the codebase. For detailed deep-dives into individual components, consult the child pages:
- [Packaging and Type Checking](#5.1)
- [Docker Image and Release Workflows](#5.2)
- [Testing](#5.3)

---

## 5.1 Packaging and Type Checking

The package is structured as a standard setuptools distribution defined in `setup.py` [setup.py:9-46] with runtime dependencies tracked in `requirements.txt` [setup.py:3-4]. Distribution bundles include static typing support via `py.typed` markers and `.pyi` stub files explicitly declared under `package_data` [setup.py:30-44], ensuring robust static analysis consumers using tools like mypy under strict settings.

For full details on the `setup.py` configuration, `MANIFEST.in` inclusion rules [MANIFEST.in:1-2], type stubs, and static checking configurations, see [Packaging and Type Checking](#5.1).

```mermaid
graph TD
    A["setup.py"] -->|"reads requirements"| B["requirements.txt"]
    A -->|"includes package data"| C["py.typed"]
    A -->|"bundles stubs"| D["uefi_analyzer.pyi"]
    A -->|"declares scripts"| E["fwhunt_scan_analyzer.py"]
```
*Figure 1: Packaging configuration and bundle inclusions.*

Sources: [setup.py:1-46](), [MANIFEST.in:1]()

---

## 5.2 Docker Image and Release Workflows

Containerization and deployment pipelines are managed via GitHub Actions workflows and a multi-stage Docker build process. The `docker-release.yml` workflow automates building and publishing container images to the GitHub Container Registry (`ghcr.io`) upon pushing to release branches [.github/workflows/docker-release.yml:1-43]. Inside the container, components such as `rizin` are built from source within a secure, non-root user environment.

For detailed instructions on the container build stages, security constraints, and release automation triggers, see [Docker Image and Release Workflows](#5.2).

```mermaid
graph TD
    A["push:release"] -->|"triggers"| B["docker-release.yml"]
    B --> C["docker/login-action"]
    B --> D["docker/metadata-action"]
    B --> E["docker/build-push-action"]
    E --> F["ghcr.io/binarly-io/fwhunt-scan"]
```
*Figure 2: Docker image release pipeline execution flow.*

Sources: [.github/workflows/docker-release.yml:1-42]()

---

## 5.3 Testing

Automated testing is executed via GitHub Actions within the `ci.yml` pipeline [.github/workflows/ci.yml:1-36]. The test suite matrix spans multiple Python versions (`3.9` through `3.13`), enforcing syntax checking via `flake8` and executing unit tests via `pytest` [.github/workflows/ci.yml:16-35]. 

For instructions on executing tests locally, writing internal test modules, and analyzing code coverage, see [Testing](#5.3).

```mermaid
graph TD
    A["push:master"] -->|"triggers matrix build"| B["ci.yml"]
    B --> C["actions/setup-python"]
    C --> D["flake8"]
    C --> E["pytest"]
```
*Figure 3: CI validation pipeline sequence.*

Sources: [.github/workflows/ci.yml:1-35]()

---

