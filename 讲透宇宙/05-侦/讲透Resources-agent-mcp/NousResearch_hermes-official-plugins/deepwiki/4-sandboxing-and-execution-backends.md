<!-- source: DeepWiki mcp.deepwiki.com · repo NousResearch/hermes-official-plugins · page 4 Sandboxing and Execution Backends · fetched 2026-11-16 -->

# Sandboxing and Execution Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/singularity.jpg](assets/singularity.jpg)
- [bubblewrap/README.md](bubblewrap/README.md)
- [bubblewrap/home.py](bubblewrap/home.py)
- [bubblewrap/tests/test_bubblewrap_home.py](bubblewrap/tests/test_bubblewrap_home.py)
- [bubblewrap/tests/test_bubblewrap_home_sandbox.py](bubblewrap/tests/test_bubblewrap_home_sandbox.py)
- [bubblewrap/tests/test_bubblewrap_secrets.py](bubblewrap/tests/test_bubblewrap_secrets.py)
- [singularity/.gitignore](singularity/.gitignore)
- [singularity/LICENSE](singularity/LICENSE)
- [singularity/README.md](singularity/README.md)
- [singularity/__init__.py](singularity/__init__.py)
- [singularity/plugin.yaml](singularity/plugin.yaml)
- [singularity/provider.py](singularity/provider.py)
- [singularity/pyproject.toml](singularity/pyproject.toml)
- [singularity/pytest.ini](singularity/pytest.ini)
- [singularity/singularity_env.py](singularity/singularity_env.py)

</details>



## Purpose and Scope

This page provides a high-level overview of the terminal execution backends in Hermes Agent: `bubblewrap` and `singularity`. These backends alter where and how Hermes runs terminal and code execution commands, balancing local performance with security isolation [bubblewrap/README.md:7-12](), [singularity/README.md:7-10](). 

For deep technical details, implementation specifics, and test suites, refer to the child pages:
- [Bubblewrap Backend](#4.1)
- [Singularity/Apptainer Backend](#4.2)

```mermaid
graph TD
    A["User Command Request"] --> B{"Selected Backend"}
    B -->|"terminal.backend: bubblewrap"| C["BubblewrapEnvironment\n bubblewrap/README.md:7"]
    B -->|"terminal.backend: singularity"| D["SingularityEnvironment\n singularity/singularity_env.py:1"]
    
    C --> E["Host Filesystem (Read-Only)\n + Private Namespaces\n bubblewrap/README.md:55-63"]
    D --> F["Apptainer/Singularity Container\n + Writable Overlays\n singularity/README.md:11-17"]

    sub-title["Backend Architecture Bridge"]
```
Sources: `bubblewrap/README.md:7-12`, `bubblewrap/README.md:55-63`, `singularity/README.md:7-17`, `singularity/singularity_env.py:1-9`

---

## 4.1 Bubblewrap Backend

The `bubblewrap` backend leverages the lightweight [bubblewrap](https://github.com/containers/bubblewrap) (`bwrap`) utility to execute commands inside unprivileged user namespaces on Linux systems [bubblewrap/README.md:7-16](). It provides strong isolation without requiring a container image or daemon, mounting the host filesystem read-only while masking sensitive home directory dot entries and credential stores [bubblewrap/README.md:9-12](), [bubblewrap/README.md:55-76]().

The backend uses pure configuration and argument builders located in `bubblewrap/home.py` and `bubblewrap/sandbox.py` to construct strict policies regarding allowed mounts, hidden token stores (`DENIED_HOME_PATHS`), and resource constraints (`prlimit`) [bubblewrap/home.py:1-43](), [bubblewrap/README.md:72-74](). If `bwrap` is missing or fails its runtime probe, the terminal tool gracefully enters a degraded mode [bubblewrap/README.md:30-36]().

For detailed coverage of sandbox argument construction, host bind policies (`binds.py`), home directory masking, secret hiding, profiles, and resource limits, see [Bubblewrap Backend](#4.1).

```mermaid
graph TD
    sub-title["Bubblewrap Policy Flow"]
    subgraph NaturalLanguage["Natural Language Space"]
        N1["Hide Sensitive Credentials"]
        N2["Allow Toolchains (.cargo, .nvm)"]
    end
    subgraph CodeSpace["Code Entity Space"]
        C1["DENIED_HOME_PATHS\nbubblewrap/home.py:24"]
        C2["ALLOWED_HOME_ENTRIES\nbubblewrap/home.py:147"]
        C3["resolve_allowlist()\nbubblewrap/home.py:92"]
        C1 --> C3
        C2 --> C3
    end
    N1 -.-> C1
    N2 -.-> C2
```
Sources: `bubblewrap/home.py:24-81`, `bubblewrap/home.py:91-116`, `bubblewrap/home.py:147-200`, `bubblewrap/README.md:82-118`

Sources: `bubblewrap/README.md:1-124`, `bubblewrap/home.py:1-208`

---

## 4.2 Singularity/Apptainer Backend

The `singularity` backend runs Hermes terminal, file, and code execution tools inside a [Singularity/Apptainer](https://apptainer.org) container [singularity/README.md:7-10](). Designed primarily for High-Performance Computing (HPC) clusters and shared multi-tenant environments where Docker daemons are unavailable, it operates entirely rootlessly using binaries like `apptainer` or `singularity` [singularity/README.md:9-13](), [singularity/provider.py:62-68]().

Managed via `SingularityProvider` and `SingularityEnvironment`, the backend applies hardening flags such as `--containall` and `--no-home`, manages SIF image caches, and supports persistent writable overlays per session (`terminal.container_persistent`) [singularity/provider.py:62-136](), [singularity/singularity_env.py:1-10](), [singularity/README.md:11-17]().

For comprehensive documentation on rootless execution, environment preflight checks, disk usage warnings, and HPC overlays, see [Singularity/Apptainer Backend](#4.2).

Sources: `singularity/provider.py:1-137`, `singularity/singularity_env.py:1-100`, `singularity/README.md:1-70`

---

