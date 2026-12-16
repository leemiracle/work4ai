<!-- source: DeepWiki mcp.deepwiki.com · repo NVlabs/alpagym · page 7 Testing Infrastructure · fetched 2026-12-07 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conftest.py](conftest.py)
- [packages/host/src/alpagym_host/tests/conftest.py](packages/host/src/alpagym_host/tests/conftest.py)

</details>



The AlpaGym testing infrastructure is designed to validate the two primary planes of the system: the **Host Control Plane** (`alpagym_host`) and the **Runtime Data Plane** (`alpagym_runtime`). The test suite is organized into package-specific test directories and is governed by a global CI gating strategy to manage execution in multi-project environments.

### CI Gating & Execution Strategy

AlpaGym utilizes a specific gating mechanism in its root `conftest.py` to prevent accidental execution of the full suite during generic CI runs unless explicitly requested. This is controlled via the `RUN_ALPAGYM_TESTS` environment variable and path-based filtering.

*   **Global Skip Logic**: The `pytest_ignore_collect` function [conftest.py:10-18]() checks if the `CI` environment variable is set. If so, it ignores files under `projects/alpagym` unless `RUN_ALPAGYM_TESTS` is set to `"1"`.
*   **Explicit Requests**: Tests will still run if a developer explicitly points `pytest` at an AlpaGym-specific path [conftest.py:21-30](), even if the environment variable is missing.
*   **Path Identification**: The system identifies AlpaGym-related code by checking if the file path contains the `projects/alpagym` hierarchy [conftest.py:33-39]().

### Test Suite Organization

The infrastructure is split across the two main packages, each containing a `tests/` directory with localized `conftest.py` helpers.

#### High-Level Test Mapping

| Category | Package | Key Focus Areas |
| :--- | :--- | :--- |
| **Host Tests** | `alpagym_host` | CLI, Hydra configuration, Slurm submission, and workspace orchestration. |
| **Runtime Tests** | `alpagym_runtime` | gRPC drivers, inference engines, reward computation, and transport round-trips. |

### System Integration & Code Mapping

The following diagram illustrates how the testing infrastructure interacts with the codebase entities to ensure environment consistency, such as pinning external simulator dependencies.

**Testing Dependency Resolution**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["CI Environment"]
        B["Workspace Config"]
        C["Dependency Pinning"]
    end

    subgraph "Code Entity Space"
        D["conftest.py"]
        E["pytest_ignore_collect()"]
        F["pinned_alpasim_repo_ref()"]
        G["pyproject.toml"]
    end

    A --> E
    D -- "governs" --> E
    B -- "contains" --> G
    F -- "parses" --> G
    C -- "verified by" --> F
```
Sources: [conftest.py:10-18](), [packages/host/src/alpagym_host/tests/conftest.py:10-15]()

### Component-Level Coverage

#### Host Package Tests
The host tests validate the management of the run lifecycle and the configuration system. This includes verifying that the `alpagym` CLI correctly interprets Hydra overrides and that Slurm job scripts are generated with the expected resource allocations. A critical helper in this suite is `pinned_alpasim_repo_ref`, which ensures that tests are running against the version of AlpaSim defined in the workspace `pyproject.toml` [packages/host/src/alpagym_host/tests/conftest.py:10-14]().

For details, see [Host Package Tests](#7.1).

#### Runtime Package Tests
The runtime tests focus on the high-frequency data loop. This includes unit tests for `tensor_utils`, integration tests for the `InferenceEngine` batching logic, and round-trip validation for both Disk and NCCL transport implementations. These tests ensure that observations from the simulator are correctly processed by the policy and that rewards are accurately calculated before being transmitted back to the trainer.

For details, see [Runtime Package Tests](#7.2).

### Workspace-to-Test Association

The testing infrastructure relies on the physical layout of the workspace to determine scope and resolve dependencies.

**Workspace Path Logic**
```mermaid
graph LR
    subgraph "Filesystem Hierarchy"
        ROOT["/"]
        PROJ["projects/"]
        AG["alpagym/"]
        HOST["packages/host/"]
        RUN["packages/runtime/"]
    end

    subgraph "Test Logic Entities"
        PATH["_path_points_to_alpagym()"]
        REF["pinned_alpasim_repo_ref()"]
    end

    AG -- "Matched by" --> PATH
    ROOT -- "Parent 5 of Host Tests" --> REF
```
Sources: [conftest.py:33-39](), [packages/host/src/alpagym_host/tests/conftest.py:12-14]()

---
**Sources:**
- [conftest.py:1-40]()
- [packages/host/src/alpagym_host/tests/conftest.py:1-15]()

---

