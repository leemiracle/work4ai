<!-- source: DeepWiki mcp.deepwiki.com · repo HKUDS/AutoSwarm · page 6 Testing, Tooling, and CI · fetched 2026-11-19 -->

# Testing, Tooling, and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/check.py](scripts/check.py)
- [src/autoswarm/_winprocess.py](src/autoswarm/_winprocess.py)
- [tests/autoswarm_test_support.py](tests/autoswarm_test_support.py)
- [tests/test_runtime.py](tests/test_runtime.py)

</details>



AutoSwarm employs a multi-layered verification strategy to guarantee correctness, process isolation, and cross-platform compatibility. The testing and tooling architecture encompasses Python unit tests, fake provider harnesses, Node.js plugin tests, distribution checks, automated download statistics pipelines, and an aggregate gate (`scripts/check.py`) that coordinates execution both locally and via GitHub Actions [scripts/check.py:1-10, tests/test_runtime.py:31-50].

Sources: `scripts/check.py:1-10`, `tests/test_runtime.py:31-50`

---

## Verification Architecture Overview

The verification stack bridges local developer workflows with automated CI gates. Local checks run through an isolated virtual environment built by `scripts/check.py`, which validates wheel compilation, CLI entry points, Python unit tests, OpenCode Node.js tests, and distribution layout [scripts/check.py:89-124].

```mermaid
graph TD
    sub5["Local Developer / CI Trigger"] --> run_checks["scripts/check.py run_checks()"]
    run_checks --> build_wheel["pip wheel --no-deps ."]
    build_wheel --> install_wheel["pip install --no-index"]
    install_wheel --> py_tests["python -m unittest discover"]
    install_wheel --> node_tests["node --test tests/test_opencode_plugin.mjs"]
    install_wheel --> dist_check["check_distribution.py"]
    
    style run_checks fill:none,stroke:#000,stroke-width:2px
    style py_tests fill:none,stroke:#000,stroke-width:2px
    style node_tests fill:none,stroke:#000,stroke-width:2px
```
*Sources: [scripts/check.py:89-124]*

---

## 6.1 Python Test Suite and Fixtures

The Python test suite verifies core runtime behavior, engine lifecycles, provider integrations, approvals, and interaction flows under `tests/`. It relies on deterministic fake provider fixtures (`fixtures/provider.py`, `conversation.py`, `http_peer.py`, and desk-native jsonl streams) to simulate agent interactions without invoking remote LLM APIs [tests/test_runtime.py:28-69]. 

To handle resource release contention—particularly on Windows where process launchers can briefly lock `runner.log` files after workers exit—test support modules like `tests/autoswarm_test_support.py` supply robust cleanup loops with bounded timeouts [tests/autoswarm_test_support.py:1-19]. Platform-specific termination paths, such as `src/autoswarm/_winprocess.py`, ensure owned process trees are cleanly reaped using native Toolhelp snapshot APIs and process handles [src/autoswarm/_winprocess.py:49-136].

For complete details on test layouts, fake fixtures, and runtime suites, see [Python Test Suite and Fixtures](#6.1).

```mermaid
graph TD
    RuntimeTests["RuntimeTests (tests/test_runtime.py)"] --> start_call["engine.start_call()"]
    start_call --> fixture_py["fixtures/provider.py"]
    RuntimeTests --> cleanup["cleanup_temporary() (autoswarm_test_support.py)"]
    cleanup --> winprocess["stop_tree() (_winprocess.py)"]
    
    style RuntimeTests fill:none,stroke:#000,stroke-width:2px
    style fixture_py fill:none,stroke:#000,stroke-width:2px
    style winprocess fill:none,stroke:#000,stroke-width:2px
```
*Sources: [tests/test_runtime.py:28-52], [tests/autoswarm_test_support.py:1-19], [src/autoswarm/_winprocess.py:71-136]*

Sources: `tests/test_runtime.py:28-69`, `tests/autoswarm_test_support.py:1-19`, `src/autoswarm/_winprocess.py:49-136`

---

## 6.2 Build Checks and Distribution Validation

The package verification gate is encapsulated in `scripts/check.py`, which sets up an isolated temporary virtual environment, compiles a binary wheel, installs it locally, executes the CLI binary (`autoswarm`), runs `unittest` discovery, runs Node.js test scripts (`tests/test_opencode_plugin.mjs`), and invokes `scripts/check_distribution.py` to confirm entry points and script packaging [scripts/check.py:89-121]. 

Additionally, `scripts/check.py` supports repository hook installations (`--install-hook`) and pre-push validation (`--pre-push`) to ensure code pushed to remotes satisfies all local test conditions [scripts/check.py:34-77, 134-138]. Remote CI execution replicates this matrix across supported operating systems and Python versions via GitHub Actions workflow definitions (`ci.yml`).

For full documentation on build validation steps and CI matrix definitions, see [Build Checks and Distribution Validation](#6.2).

Sources: `scripts/check.py:34-138`

---

## 6.3 Download Statistics Pipeline

AutoSwarm tracks installation metrics and package usage through an automated pipeline centered around `scripts/collect_downloads.py`. This script handles metric fetching, data merging, output generation, baseline JSON structures, and badge generation, updating the dedicated `download-stats` branch schema securely via GitHub Actions workflows (`download-statistics` workflow).

For detailed information on metrics collection, merge logic, and branch schemas, see [Download Statistics Pipeline](#6.3).

Sources: `scripts/check.py:1-10`

---

