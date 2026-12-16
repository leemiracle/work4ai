<!-- source: DeepWiki mcp.deepwiki.com · repo learnsyslab/gym-pybullet-drones · page 7 Testing and CI · fetched 2026-12-07 -->

# Testing and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [pyproject.toml](pyproject.toml)
- [tests/test_build.py](tests/test_build.py)
- [tests/test_examples.py](tests/test_examples.py)

</details>



This page documents the quality assurance infrastructure for `gym-pybullet-drones`, including the automated test suite, continuous integration (CI) workflows via GitHub Actions, and dependency management.

## Overview of Testing Strategy

The repository employs a functional testing strategy that validates both the package structure and the operational integrity of the simulation environments. The test suite is designed to ensure that changes to the core physics engine or control logic do not break the primary example workflows.

### Test Components

| Component | File | Purpose |
| :--- | :--- | :--- |
| **Build Validation** | `tests/test_build.py` | Verifies that all sub-packages are discoverable and importable. |
| **Integration Tests** | `tests/test_examples.py` | Runs headless versions of major example scripts to verify end-to-end execution. |
| **CI Workflow** | `.github/workflows/test.yml` | Automates test execution on every push to the main branch. |
| **Dependency Bot** | `.github/dependabot.yml` | Monitors and updates Python package dependencies. |

**Sources:**
- [.github/workflows/test.yml:1-32]()
- [tests/test_build.py:1-6]()
- [tests/test_examples.py:1-15]()

---

## Unit and Build Tests

The build tests perform basic sanity checks to ensure the Python environment is correctly configured and all modules within the `gym_pybullet_drones` namespace are accessible.

### Module Import Validation
The `test_imports()` function in `tests/test_build.py` attempts to import the core sub-packages. This prevents regressions where refactoring or file movement might break the package structure.

**Build Dependency Diagram**
```mermaid
graph TD
    subgraph "tests/test_build.py"
        A["test_imports()"] --> B["import gym_pybullet_drones"]
        B --> C["import gym_pybullet_drones.control"]
        B --> D["import gym_pybullet_drones.envs"]
        B --> E["import gym_pybullet_drones.examples"]
        B --> F["import gym_pybullet_drones.utils"]
    end
```

**Sources:**
- [tests/test_build.py:1-6]()

---

## Integration Tests (Example Validation)

The integration tests located in `tests/test_examples.py` wrap the `run()` functions of the main example scripts. These tests execute the simulation logic but suppress GUI rendering and plotting to allow for fast, headless execution in CI environments.

### Key Test Functions
*   **`test_pid()`**: Invokes `gym_pybullet_drones.examples.pid.run()` with `gui=False` and `plot=False` [tests/test_examples.py:1-3]().
*   **`test_pid_velocity()`**: Invokes `gym_pybullet_drones.examples.pid_velocity.run()` to validate velocity-based control [tests/test_examples.py:5-7]().
*   **`test_downwash()`**: Invokes `gym_pybullet_drones.examples.downwash.run()` to verify aerodynamic interaction models [tests/test_examples.py:9-11]().
*   **`test_learn()`**: Invokes `gym_pybullet_drones.examples.learn.run()` to ensure the Reinforcement Learning pipeline (using Stable Baselines3) initializes and steps correctly [tests/test_examples.py:13-15]().

### Data Flow in Integration Tests

**Example Execution Flow**
```mermaid
graph LR
    subgraph "tests/test_examples.py"
        T1["test_pid()"]
        T2["test_learn()"]
    end

    subgraph "gym_pybullet_drones/examples/"
        E1["pid.py: run()"]
        E2["learn.py: run()"]
    end

    subgraph "Simulation Outputs"
        O1["tmp/ (CSV/NPZ logs)"]
    end

    T1 -->|calls with gui=False| E1
    T2 -->|calls with local=False| E2
    E1 --> O1
    E2 --> O1
```

**Sources:**
- [tests/test_examples.py:1-15]()

---

## Continuous Integration (CI)

The project uses GitHub Actions to automate testing. The workflow is defined in `.github/workflows/test.yml`.

### Workflow Triggers
The CI pipeline is triggered by:
1.  **Push**: Any push to the `main` branch [.github/workflows/test.yml:4-5]().
2.  **Schedule**: A weekly "cron" job every Saturday at 03:00 UTC [.github/workflows/test.yml:6-7]().
3.  **Manual**: Manual execution via the `workflow_dispatch` event [.github/workflows/test.yml:8]().

### Job Execution Steps
The `run_tests` job executes on an `ubuntu-latest` runner using Python 3.12 [.github/workflows/test.yml:14-21]().

1.  **Environment Setup**: Installs `pytest` and upgrades `pip` [.github/workflows/test.yml:24-25]().
2.  **Package Installation**: Installs the current repository in editable mode (`pip install -e .`) to resolve internal dependencies [.github/workflows/test.yml:28]().
3.  **Test Execution**: Runs `python -m pytest tests/` and subsequently cleans up the `tmp/` directory created by simulation logs [.github/workflows/test.yml:31-32]().

**Sources:**
- [.github/workflows/test.yml:1-32]()
- [pyproject.toml:14-14]()

---

## Dependency Management

The repository utilizes **Dependabot** to maintain up-to-date dependencies. The configuration in `.github/dependabot.yml` targets the `pip` ecosystem and checks for updates to package manifests (like `pyproject.toml`) on a weekly interval [.github/dependabot.yml:4-9]().

The project dependencies are managed via `pyproject.toml`, which specifies core requirements including `pybullet`, `gymnasium`, `stable-baselines3`, and `torch` [pyproject.toml:13-26]().

**Sources:**
- [.github/dependabot.yml:1-9]()
- [pyproject.toml:1-30]()

---

## Running Tests Locally

To run the test suite locally, ensure you have installed the development dependencies and then execute `pytest` from the root of the repository:

```bash
# Install the package and pytest
pip install -e .
pip install pytest

# Execute all tests
python -m pytest tests/

# Clean up temporary test artifacts
rm -rf tmp/
```

**Sources:**
- [.github/workflows/test.yml:23-32]()
- [tests/test_examples.py:3]()

---

