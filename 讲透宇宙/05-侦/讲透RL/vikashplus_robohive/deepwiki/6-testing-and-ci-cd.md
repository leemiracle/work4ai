<!-- source: DeepWiki mcp.deepwiki.com · repo vikashplus/robohive · page 6 Testing and CI/CD · fetched 2026-11-13 -->

# Testing and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-app.yml](.github/workflows/python-app.yml)
- [robohive/__init__.py](robohive/__init__.py)
- [robohive/envs/arms/__init__.py](robohive/envs/arms/__init__.py)
- [robohive/envs/claws/__init__.py](robohive/envs/claws/__init__.py)
- [robohive/tests/test_envs.py](robohive/tests/test_envs.py)
- [robohive/utils/import_utils.py](robohive/utils/import_utils.py)

</details>



RoboHive employs a robust testing infrastructure designed to ensure the stability of its diverse environment suites and the integrity of its hardware abstraction layers. The system utilizes **GitHub Actions** for continuous integration, executing a comprehensive test suite that covers environment registration, physics consistency, and state serialization.

### Testing Infrastructure Overview

The testing framework is built upon `unittest` and provides specialized base classes to validate the high-dimensional observation and reward spaces characteristic of RoboHive environments.

*   **Core Validation**: Tests ensure that environments can be initialized, stepped, and reset without error, while maintaining consistency across seeds [robohive/tests/test_envs.py:38-52]().
*   **Serialization**: A critical component of the test suite is verifying that environments can be pickled and unpickled (serialized/deserialized) without losing state or configuration [robohive/tests/test_envs.py:72-84]().
*   **Headless Rendering**: CI environments utilize `xvfb` to simulate a display buffer, allowing MuJoCo's rendering pipeline to be tested in automated, non-interactive environments [.github/workflows/python-app.yml:40-41]().

#### Code Entity Mapping: Test Lifecycle
The following diagram maps the logical test phases to the internal methods and external dependencies used during a CI run.

```mermaid
graph TD
    subgraph "CI_Environment"
        "GitHub_Actions" --> "apt_get_dependencies"
        "apt_get_dependencies" --> "Xvfb_Virtual_Display"
    end

    subgraph "Test_Execution_Space"
        "test_all.py" --> "TestEnvs_Class"
        "TestEnvs_Class" --> "check_env_method"
        
        subgraph "check_env_Logic" [robohive/tests/test_envs.py]
            "check_env_method" --> "gym_make"
            "gym_make" --> "env_seed"
            "env_seed" --> "env_reset"
            "env_reset" --> "env_step"
            "env_step" --> "pickle_roundtrip"
        end
    end

    "Xvfb_Virtual_Display" -.-> "env_step"
    "env_step" --> "assert_close"
```
**Sources:** [.github/workflows/python-app.yml:16-41](), [robohive/tests/test_envs.py:28-100]()

---

### [Test Suite Structure](#6.1)

The test suite is organized into modular files corresponding to the major environment suites. This allows developers to run targeted tests for specific domains like MyoSuite or Franka arms.

*   **Base Class**: `TestEnvs` in `robohive/tests/test_envs.py` provides the `check_env` logic which validates `action_space`, `observation_space`, and reward consistency [robohive/tests/test_envs.py:28-30]().
*   **Suite Coverage**: Individual test scripts (e.g., `test_arms`, `test_hands`, `test_myo`) iterate through the registered environments in their respective suites [robohive/__init__.py:40-96]().
*   **Lite Testing**: To optimize CI time, the `ROBOHIVE_TEST=LITE` environment variable can be used to skip computationally expensive tests, such as those requiring visual encoder downloads (R3M/VC1) [robohive/tests/test_envs.py:41-44]().

For details, see [Test Suite Structure](#6.1).

---

### [CI/CD Pipeline and Version Management](#6.2)

RoboHive uses GitHub Actions to automate the verification of every push and pull request. The pipeline handles complex system dependencies and ensures that the simulation assets (SimHive) are synchronized with the codebase version.

*   **System Dependencies**: The workflow installs `libgl1-mesa-dev`, `libosmesa6-dev`, and `patchelf` to support MuJoCo rendering and dynamic library patching [.github/workflows/python-app.yml:30-38]().
*   **Version Synchronization**: The `simhive_isavailable` utility checks that the local `simhive-version` file matches the `robohive.__version__` to prevent physics/asset mismatches [robohive/utils/import_utils.py:84-105]().
*   **Encoder Setup**: The pipeline automatically installs specialized vision encoders like `r3m` and `vc_models` from their respective repositories to test visual-servoing environments [.github/workflows/python-app.yml:53-54]().

#### Version and Dependency Flow
This diagram illustrates how the CI pipeline bridges the gap between Python package versions and the external SimHive assets.

```mermaid
graph LR
    subgraph "Version_Management"
        "robohive/__init__.py" -- "__version__" --> "simhive_isavailable"
        "SimHive_Assets" -- "simhive-version_file" --> "simhive_isavailable"
    end

    subgraph "CI_Installation_Flow" [.github/workflows/python-app.yml]
        "pip_install_e" --> "robohive_init_module"
        "robohive_init_module" --> "fetch_git_utility"
        "fetch_git_utility" --> "SimHive_Assets"
    end

    "simhive_isavailable" -- "Validation" --> "test_all.py"
```
**Sources:** [robohive/__init__.py:9-16](), [robohive/utils/import_utils.py:84-105](), [.github/workflows/python-app.yml:63-67]()

For details, see [CI/CD Pipeline and Version Management](#6.2).

---

### Summary of Testing Tools

| Tool / File | Purpose | Reference |
| :--- | :--- | :--- |
| `test_all.py` | Entry point for running the entire test suite. | [.github/workflows/python-app.yml:67]() |
| `robohive_init` | Initializes SimHive assets before testing. | [robohive/utils/import_utils.py:90]() |
| `assert_close` | Utility for comparing high-dimensional dicts/arrays. | [robohive/tests/test_envs.py:17-26]() |
| `ROBOHIVE_TEST` | Env var to toggle between `LITE` and full test suites. | [robohive/tests/test_envs.py:41-42]() |

**Sources:** [robohive/tests/test_envs.py:1-138](), [.github/workflows/python-app.yml:1-68](), [robohive/utils/import_utils.py:1-145]()

---

