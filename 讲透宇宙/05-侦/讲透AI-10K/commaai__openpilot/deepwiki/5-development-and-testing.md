<!-- source: DeepWiki mcp.deepwiki.com · repo commaai/openpilot · page 5 Development and Testing · fetched 2026-11-19 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RELEASES.md](RELEASES.md)
- [SConstruct](SConstruct)
- [docs/CARS.md](docs/CARS.md)
- [openpilot/common/fuzzy.py](openpilot/common/fuzzy.py)
- [openpilot/common/test.py](openpilot/common/test.py)
- [openpilot/selfdrive/car/tests/test_car_interfaces.py](openpilot/selfdrive/car/tests/test_car_interfaces.py)
- [openpilot/selfdrive/pandad/__init__.py](openpilot/selfdrive/pandad/__init__.py)
- [openpilot/selfdrive/test/process_replay/test_fuzzy.py](openpilot/selfdrive/test/process_replay/test_fuzzy.py)
- [openpilot/system/athena/tests/helpers.py](openpilot/system/athena/tests/helpers.py)
- [openpilot/tools/lib/tests/test_logreader.py](openpilot/tools/lib/tests/test_logreader.py)
- [openpilot/tools/sim/tests/test_sim_bridge.py](openpilot/tools/sim/tests/test_sim_bridge.py)
- [pyproject.toml](pyproject.toml)
- [scripts/post-commit](scripts/post-commit)
- [tools/op.sh](tools/op.sh)
- [tools/release/check-dirty.sh](tools/release/check-dirty.sh)
- [tools/release/check-submodules.sh](tools/release/check-submodules.sh)
- [tools/scripts/adb_ssh.sh](tools/scripts/adb_ssh.sh)
- [tools/setup.sh](tools/setup.sh)
- [tools/setup_dependencies.sh](tools/setup_dependencies.sh)
- [tools/test_runner.py](tools/test_runner.py)
- [uv.lock](uv.lock)

</details>



This page provides an architectural overview of openpilot's development and testing infrastructure. It covers the build system, testing frameworks, multi-layered validation frameworks (unit tests, process replay, model validation, hardware testing), CI/CD pipelines, release packaging, simulation tools, and documentation.

For specific details on these topics, see the following child pages:
- [Build System and Environment Setup](#5.1) — Document the SCons build system (`SConstruct`), C++/Cython compilation, MPC solver generation with `acados`, platform configs (`comma_arm64`/PC/macOS), the `tools/op.sh` developer CLI, and setup scripts.
- [Testing Framework Overview](#5.2) — Explain the pytest-based framework, `tools/test_runner.py`, conftest fixtures, `OpenpilotPrefix` for IPC isolation, fuzzy helpers, and parallel test isolation.
- [Hardware Testing on Device](#5.3) — Detail `test_onroad.py` system integration testing, power draw measurement, CPU/memory budgets, camera sync, `sensord`/`pandad`/encoder device tests, and timing requirements on comma hardware.
- [Process Replay Testing](#5.4) — Explain the `process_replay` framework for deterministic testing, `ProcessConfig` definitions, `ReplayContext` message interception, log migration, and regression detection.
- [Model Testing and Validation](#5.5) — Document `model_replay` for ML validation, driver monitoring policy tests, comparison against reference outputs, execution timing validation, and CI report generation.
- [CI/CD Pipeline](#5.6) — Overview of continuous integration: GitHub Actions for lightweight tasks and Jenkins for hardware-in-the-loop testing, plus linting and PR automation.
- [Release Packaging and Translations](#5.7) — Document the release pipeline (`build_release.sh`, `build_stripped.sh`, `release_files.py`, LFS setup, file size checks) and the translation pipeline (`update_translations.py`, `.po` catalogs, `test_translations.py`).
- [Simulation and Car Porting Tools](#5.8) — Document the MetaDrive simulation bridge for testing without hardware, the car porting workflow (`auto_fingerprint.py`, `test_car_model.py`, example notebooks), and longitudinal/lateral maneuver testing.
- [Documentation Site and Contributing](#5.9) — Document the `docs/` tree (index, concepts, how-to guides, SAFETY.md, roadmap), the docs build/serve tooling, generated `CARS.md`, and contribution guidelines.

---

## 5.1 Build System and Environment Setup

The openpilot build system is driven by SCons configured via `SConstruct` [SConstruct:1-197](), managing C++ and Cython compilation across multiple target platforms including `comma_arm64` (comma devices running AGNOS), `x86_64` Linux, and ARM64 macOS (`Darwin`) [SConstruct:45-56](). It enforces strict vendored library whitelisting and compiles specialized solver dependencies such as `acados` for model predictive control [SConstruct:58-81]().

Developer environment provisioning and daily operations are coordinated through the `tools/op.sh` developer CLI [tools/op.sh:1-212]() and `tools/setup_dependencies.sh` [tools/setup_dependencies.sh:1-153](). These scripts handle git submodules, system packages, git LFS asset synchronization, and Python virtual environment creation using `uv sync` [tools/setup_dependencies.sh:107-128]().

For details, see [Build System and Environment Setup](#5.1).

### Build System and Environment Code Entities
```mermaid
graph TD
    OpSh["tools/op.sh:op_setup()"] --> SetupScript["tools/setup_dependencies.sh:install_python_deps()"]
    SetupScript --> UVSync["uv sync --frozen --all-extras"]
    UVSync --> SConsBuild["SConstruct:Environment()"]
    SConsBuild --> CythonModules["cython compilation"]
    SConsBuild --> AcadosSolver["acados MPC generation"]
```
Sources: [SConstruct:120-168](), [tools/op.sh:166-212](), [tools/setup_dependencies.sh:107-128]()

---

## 5.2 Testing Framework Overview

Testing in openpilot is centered around `pytest` and a custom test runner framework (`tools/test_runner.py`) [tools/test_runner.py:1-211]() that handles parallel test suite discovery, fixture scheduling, and output capture. Test cases inherit from `OpenpilotTestCase` defined in `openpilot/common/test.py` [openpilot/common/test.py:24-79]().

To guarantee test determinism and prevent inter-process state leakage, `OpenpilotTestCase` instantiates an isolated `OpenpilotPrefix` for every individual test case [openpilot/common/test.py:61-78](). Furthermore, fuzzy testing decorators (`openpilot/common/fuzzy.py`) are utilized in test suites such as `TestCarInterfaces` to validate robustness against random car frame inputs and capnproto serialization bounds [openpilot/selfdrive/car/tests/test_car_interfaces.py:26-37]().

For details, see [Testing Framework Overview](#5.2).

### Testing Framework Code Entities
```mermaid
graph TD
    TestRunner["tools/test_runner.py:collect()"] --> TestSuite["unittest.TestSuite"]
    TestSuite --> TestCase["openpilot.common.test.OpenpilotTestCase"]
    TestCase --> Prefix["openpilot.common.prefix.OpenpilotPrefix"]
    TestCase --> CarInterfaceTest["openpilot.selfdrive.car.tests.test_car_interfaces.TestCarInterfaces"]
    CarInterfaceTest --> Fuzzy["openpilot.common.fuzzy.fuzzy_test()"]
```
Sources: [tools/test_runner.py:137-178](), [openpilot/common/test.py:24-79](), [openpilot/selfdrive/car/tests/test_car_interfaces.py:24-37]()

---

## 5.3 Hardware Testing on Device

On-device hardware integration testing is driven by system integration scripts such as `test_onroad.py`, verifying power draw, CPU and memory budgets, camera synchronization, and communication daemons (`sensord`, `pandad`) on physical comma hardware (`COMMA_HARDWARE`) [openpilot/common/test.py:9-10](). 

These tests execute directly on target devices to ensure strict real-time timing constraints, encoder serialization performance, and thermal management rules are satisfied under live operating conditions.

For details, see [Hardware Testing on Device](#5.3).

Sources: [openpilot/common/test.py:9-10]()

---

## 5.4 Process Replay Testing

The `process_replay` framework provides deterministic regression testing by passing recorded log segments through individual daemons in isolation. It intercepts messages via `ReplayContext`, matches outputs against reference expectations defined in `ProcessConfig`, and flags regressions in control decisions or sensor processing.

For details, see [Process Replay Testing](#5.4).

Sources: [.github/workflows/tests.yaml:113-129]()

---

## 5.5 Model Testing and Validation

Machine learning validation is managed via `model_replay` and associated test harnesses, which test driving and driver monitoring neural network outputs against reference baselines. These suites validate execution timing, precision, and policy compliance across successive model iterations.

For details, see [Model Testing and Validation](#5.5).

Sources: [RELEASES.md:1-160]()

---

## 5.6 CI/CD Pipeline

Continuous integration combines GitHub Actions for software unit tests, linting, and PR automation with Jenkins for hardware-in-the-loop (HIL) testing on physical devices [.github/workflows/tests.yaml:1-176](). Static analysis and style rules are strictly enforced through `scripts/lint/lint.sh` and Ruff configurations specified in `pyproject.toml` [pyproject.toml:112-145]().

For details, see [CI/CD Pipeline](#5.6).

Sources: [.github/workflows/tests.yaml:1-176](), [pyproject.toml:112-145]()

---

## 5.7 Release Packaging and Translations

Release packaging scripts (`build_release.sh`, `build_stripped.sh`, `release_files.py`) bundle openpilot for OTA distribution, managing Git LFS assets and binary stripping. Translation pipelines utilize `update_translations.py` and `.po` catalogs to handle internationalization across the UI.

For details, see [Release Packaging and Translations](#5.7).

Sources: [SConstruct:23]()

---

## 5.8 Simulation and Car Porting Tools

Simulation tools such as the MetaDrive bridge [pyproject.toml:73]() enable end-to-end testing without physical hardware. Car porting utilities (`auto_fingerprint.py`, `test_car_model.py`) automate vehicle identification and interface validation across supported makes and models [openpilot/selfdrive/car/tests/test_car_interfaces.py:25-37]().

For details, see [Simulation and Car Porting Tools](#5.8).

Sources: [pyproject.toml:73](), [openpilot/selfdrive/car/tests/test_car_interfaces.py:25-37]()

---

## 5.9 Documentation Site and Contributing

The documentation ecosystem in `docs/` houses conceptual guides, architecture notes, safety policies (`SAFETY.md`), and automatically generated reference material like `docs/CARS.md` [docs/CARS.md:1-25](). Contribution guidelines govern PR workflows and coding standards.

For details, see [Documentation Site and Contributing](#5.9).

Sources: [docs/CARS.md:1-25]()

---

