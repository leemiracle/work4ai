<!-- source: DeepWiki mcp.deepwiki.com · repo commaai/opendbc · page 7 Testing Framework · fetched 2026-11-16 -->

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/car_diff.yml](.github/workflows/car_diff.yml)
- [opendbc/car/fingerprints.py](opendbc/car/fingerprints.py)
- [opendbc/car/ford/tests/test_ford.py](opendbc/car/ford/tests/test_ford.py)
- [opendbc/car/gm/tests/test_gm.py](opendbc/car/gm/tests/test_gm.py)
- [opendbc/car/honda/fingerprints.py](opendbc/car/honda/fingerprints.py)
- [opendbc/car/logreader.py](opendbc/car/logreader.py)
- [opendbc/car/rlog.capnp](opendbc/car/rlog.capnp)
- [opendbc/car/tests/car_diff.py](opendbc/car/tests/car_diff.py)
- [opendbc/car/tests/routes.py](opendbc/car/tests/routes.py)
- [opendbc/car/tests/test_models.py](opendbc/car/tests/test_models.py)
- [opendbc/car/torque_data/override.toml](opendbc/car/torque_data/override.toml)
- [opendbc/car/torque_data/substitute.toml](opendbc/car/torque_data/substitute.toml)
- [opendbc/safety/tests/misra/test_mutation.py](opendbc/safety/tests/misra/test_mutation.py)
- [opendbc/testing.py](opendbc/testing.py)

</details>



## Purpose and Scope

This document covers the testing infrastructure used to validate opendbc functionality. The primary focus is the Python-level car testing layer: pytest configuration, the `CarTestRoute` route definitions in `routes.py`, the `car_diff` CI job and its reference snapshot workflow, and how `test_models.py` validates model behavior against real drive logs. The safety testing layer (C safety unit tests, mutation testing, and `libsafety_py` bindings) is documented in detail in [Safety Replay and Coverage](#7.2). For information about the build system, see [Build System and Dependencies](#2.1).

## Test Architecture Overview

The opendbc testing framework consists of multiple layers, from low-level safety C unit tests to high-level integration replays using real-world driving data.

**CI/CD Job Architecture**

```mermaid
graph TB
    CI[".github/workflows/tests.yml"]

    subgraph "tests_job"
        TESTSH["test.sh"]
        SCONS["scons -j8"]
        PYTEST["pytest opendbc/"]
    end

    subgraph "safety_tests_job"
        SAFETY_SH["opendbc/safety/tests/test.sh"]
        LIBSAFETY["libsafety_py.py"]
        SAFETYCOMMON["safety/tests/common.py"]
    end

    subgraph "mutation_job"
        TEST_MUTATION["opendbc/safety/tests/misra/test_mutation.py"]
    end

    subgraph "car_diff_job"
        CARDIFFPY["opendbc/car/tests/car_diff.py"]
        CIARTIFACTS["commaai/ci-artifacts (car_diff branch)"]
    end

    subgraph "test_models_job"
        TEST_MODELS["opendbc/car/tests/test_models.py"]
        ROUTESPY["opendbc/car/tests/routes.py"]
        LOGREADER["opendbc/car/logreader.py"]
    end

    CI --> TESTSH
    CI --> SAFETY_SH
    CI --> TEST_MUTATION
    CI --> CARDIFFPY
    CI --> TEST_MODELS

    TESTSH --> SCONS
    TESTSH --> PYTEST

    SAFETY_SH --> LIBSAFETY
    LIBSAFETY --> SAFETYCOMMON

    CARDIFFPY -->|"--update-refs on master"| CIARTIFACTS
    TEST_MODELS --> ROUTESPY
    TEST_MODELS --> LOGREADER
```

Sources: [.github/workflows/car_diff.yml:1-45](), [opendbc/car/tests/car_diff.py:1-32](), [opendbc/safety/tests/misra/test_mutation.py:49-71]()

## Python Testing Framework

### CarTestRoute and routes.py

`opendbc/car/tests/routes.py` serves as the database of ground-truth driving data for every supported vehicle. It maps `Platform` members (the `CAR` enum) to specific route segments.

*   **CarTestRoute Structure**: The `CarTestRoute` class is a `NamedTuple` that defines the data required to replay a vehicle's behavior: `route` (device_id/timestamp), `car_model` (the `Platform` enum member), and an optional `segment` index [opendbc/car/tests/routes.py:41-45]().
*   **Coverage**: The file maintains a list of `non_tested_cars` that currently lack suitable route data for full integration testing [opendbc/car/tests/routes.py:22-38]().

**Route Association Diagram**

```mermaid
graph LR
    subgraph "Code Entity Space (values.py)"
        HONDA_PLATFORM["HONDA.HONDA_ACCORD"]
        TOYOTA_PLATFORM["TOYOTA.TOYOTA_COROLLA"]
        FORD_PLATFORM["FORD.FORD_BRONCO_SPORT_MK1"]
    end

    subgraph "Data Entity Space (routes.py)"
        R_HONDA["CarTestRoute('08a3deb07573f157/2020-03-06--16-11-19', ...)"]
        R_TOYOTA["CarTestRoute('TOYOTA.TOYOTA_COROLLA', ...)"]
        R_FORD["CarTestRoute('54827bf84c38b14f/2023-01-25--14-14-11', ...)"]
    end

    HONDA_PLATFORM -- "defined in" --> R_HONDA
    TOYOTA_PLATFORM -- "defined in" --> R_TOYOTA
    FORD_PLATFORM -- "defined in" --> R_FORD
```

Sources: [opendbc/car/tests/routes.py:47-121](), [opendbc/car/tests/test_models.py:21-23]()

## car_diff CI Job

The `car_diff` job prevents unintended changes to vehicle parameters or state parsing logic. It works by replaying CAN messages from defined routes and comparing the resulting `CarParams` and `CarState` against a reference snapshot.

*   **Replay Mechanism**: `replay_segment` uses `can_fingerprint` to identify the car and then runs the `CarInterface.update()` loop for the entire segment [opendbc/car/tests/car_diff.py:61-80]().
*   **Comparison**: `dict_diff` compares the current `CarParams` (CP) and `CarState` (CS) against reference data, using a `TOLERANCE` of `1e-4` for floats and ignoring volatile fields like `cumLagMs` [opendbc/car/tests/car_diff.py:25-35]().
*   **Snapshot Workflow**: Reference snapshots are stored as compressed pickle files (`.zst`). The CI workflow downloads these from `ci-artifacts` and comments the diff on the Pull Request [opendbc/car/tests/car_diff.py:126-132](), [.github/workflows/car_diff.yml:38-45]().

Sources: [opendbc/car/tests/car_diff.py:1-109](), [.github/workflows/car_diff.yml:1-45]()

## Integration Testing (test_models.py)

The `test_models.py` script performs high-level validation by replaying segments and checking for safety violations or parsing errors.

*   **Log Processing**: It uses `LogReader` to parse `rlog.capnp` events, extracting `can` messages and `carParams` [opendbc/car/tests/test_models.py:108-147]().
*   **Safety Hook Validation**: The test instantiates `libsafety` and sets safety hooks based on the `CarParams` defined in the log [opendbc/car/tests/test_models.py:186-188]().
*   **Sharding**: To maintain performance, tests are sharded across multiple jobs using `NUM_JOBS` and `JOB_ID` environment variables [opendbc/car/tests/test_models.py:40-57]().

Sources: [opendbc/car/tests/test_models.py:1-188](), [opendbc/car/logreader.py:24-69](), [opendbc/car/rlog.capnp:34-121]()

## Sub-Pages

For detailed documentation on specific test suites, see the following child pages:

*   **[Car Interface Tests](#7.1)**: Details on `test_car_interfaces.py` (instantiation and parameter validation), `test_lateral_limits.py` (steering compliance), and `test_can_fingerprint.py`.
*   **[Safety Replay and Coverage](#7.2)**: Details on replaying drives through the safety layer, mutation testing (`test_mutation.py`), and the MISRA C coverage reports.

Sources: [opendbc/safety/tests/misra/test_mutation.py:49-71]()

---

