<!-- source: DeepWiki mcp.deepwiki.com · repo commaai/openpilot · extra page Jenkins Device Testing · fetched 2026-11-19 -->

# Jenkins Device Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Jenkinsfile](Jenkinsfile)
- [launch_chffrplus.sh](launch_chffrplus.sh)
- [openpilot/common/hardware/comma/power_monitor.py](openpilot/common/hardware/comma/power_monitor.py)
- [openpilot/selfdrive/assets/prep-svg.sh](openpilot/selfdrive/assets/prep-svg.sh)
- [openpilot/selfdrive/pandad/tests/test_pandad.py](openpilot/selfdrive/pandad/tests/test_pandad.py)
- [openpilot/selfdrive/pandad/tests/test_pandad_loopback.py](openpilot/selfdrive/pandad/tests/test_pandad_loopback.py)
- [openpilot/selfdrive/pandad/tests/test_pandad_spi.py](openpilot/selfdrive/pandad/tests/test_pandad_spi.py)
- [openpilot/selfdrive/test/chestnut.sh](openpilot/selfdrive/test/chestnut.sh)
- [openpilot/selfdrive/test/scons_build_test.sh](openpilot/selfdrive/test/scons_build_test.sh)
- [openpilot/selfdrive/test/setup_device_ci.sh](openpilot/selfdrive/test/setup_device_ci.sh)
- [openpilot/selfdrive/test/test_onroad.py](openpilot/selfdrive/test/test_onroad.py)
- [openpilot/selfdrive/test/test_power_draw.py](openpilot/selfdrive/test/test_power_draw.py)
- [openpilot/selfdrive/ui/translations/auto_translate.sh](openpilot/selfdrive/ui/translations/auto_translate.sh)
- [openpilot/system/camerad/test/stress_restart.sh](openpilot/system/camerad/test/stress_restart.sh)
- [openpilot/system/camerad/test/test_camerad.py](openpilot/system/camerad/test/test_camerad.py)
- [openpilot/system/loggerd/tests/test_encoder.py](openpilot/system/loggerd/tests/test_encoder.py)
- [openpilot/system/manager/test/test_manager.py](openpilot/system/manager/test/test_manager.py)
- [openpilot/system/sensord/tests/test_sensord.py](openpilot/system/sensord/tests/test_sensord.py)
- [openpilot/tools/jotpluggler/layout.cc](openpilot/tools/jotpluggler/layout.cc)
- [openpilot/tools/jotpluggler/sketch_layout.cc](openpilot/tools/jotpluggler/sketch_layout.cc)
- [openpilot/tools/sim/launch_openpilot.sh](openpilot/tools/sim/launch_openpilot.sh)
- [scripts/apply-pr.sh](scripts/apply-pr.sh)
- [scripts/checkout-pr.sh](scripts/checkout-pr.sh)
- [scripts/jenkins_loop_test.sh](scripts/jenkins_loop_test.sh)
- [scripts/launch_corolla.sh](scripts/launch_corolla.sh)
- [scripts/retry.sh](scripts/retry.sh)

</details>



## Purpose and Scope

This document describes the Jenkins-based device testing infrastructure used by openpilot for hardware-in-the-loop (HIL) testing. Jenkins orchestrates tests on a pool of physical TICI and TIZI devices, executing comprehensive test suites that validate camera systems, CAN communication, sensor integration, and full system behavior. This infrastructure complements the GitHub Actions workflows (see [5.6.1]()) by providing device-based validation that cannot be performed in containerized environments.

For information about specific test implementations (onroad tests, process replay, model replay, and Chestnut eGPU workflows), see [5.3](), [5.4](), [5.5](), and [3.5]() respectively.

Sources: [Jenkinsfile:1-202](), [openpilot/selfdrive/test/setup_device_ci.sh:1-161]()

---

## Architecture Overview

Title: "Jenkins Device Testing Architecture"
```mermaid
graph TB
    subgraph "Jenkins Controller"
        JF["Jenkinsfile"]
        CREDS["setupCredentials()"]
        GIT["checkout(scm)"]
    end
    
    subgraph "Device Pool Management"
        LOCK["lock(resource, label: deviceType)"]
        
        subgraph "Device Types & Pools"
            TIZI_CAN["tizi-needs-can"]
            TIZI_COMMON["tizi-common"]
            MICI_CHESTNUT["mici-chestnut-ci"]
            TICI_OS["tici-os04c10"]
            TIZI["tizi"]
        end
    end
    
    subgraph "SSH Execution Layer"
        ALPINE["docker.image('ghcr.io/commaai/alpine-ssh')"]
        SSH_WRAP["device(ip, step_label, cmd)"]
    end
    
    subgraph "Device Provisioning & Execution"
        SETUP["setup_device_ci.sh"]
        CHESTNUT_SH["chestnut.sh"]
        BUILD["system/manager/build.py"]
        TESTS["pytest test_onroad.py / model_replay.py"]
    end
    
    JF --> CREDS
    JF --> GIT
    JF --> LOCK
    LOCK --> TIZI_CAN
    LOCK --> TIZI_COMMON
    LOCK --> MICI_CHESTNUT
    LOCK --> TICI_OS
    LOCK --> TIZI
    
    LOCK --> SSH_WRAP
    SSH_WRAP --> ALPINE
    ALPINE --> SETUP
    SETUP --> CHESTNUT_SH
    CHESTNUT_SH --> BUILD
    BUILD --> TESTS
```
Sources: [Jenkinsfile:12-124](), [openpilot/selfdrive/test/setup_device_ci.sh:1-161]()

---

## Jenkinsfile Pipeline Structure

The Jenkins pipeline is defined in the `Jenkinsfile` at the repository root [Jenkinsfile:1-202](). It implements a multi-stage testing strategy with conditional execution, resource locking, and specialized hardware stages (such as the AMD eGPU Chestnut module).

### Core Pipeline Functions

Title: "Pipeline Orchestration Functions"
```mermaid
graph TB
    subgraph "Pipeline Entry"
        NODE["node"]
        SETUP["setupCredentials()"]
    end
    
    subgraph "Orchestration Functions"
        DS["deviceStage(stageName, deviceType, extra_env, steps)"]
        DEV["device(ip, step_label, cmd)"]
        CHESTNUT["chestnutStage(name)"]
        HPC["hasPathChanged(gitDiff, paths)"]
        IR["isReplay()"]
    end
    
    NODE --> SETUP
    SETUP --> DS
    DS --> DEV
    DS --> HPC
    DS --> IR
    DS --> CHESTNUT
    CHESTNUT --> DS
```
Sources: [Jenkinsfile:81-170]()

The `deviceStage` function [Jenkinsfile:81-124]() manages resource locking, environment setup, repository provisioning via `setup_device_ci.sh`, and step iteration. The `chestnutStage` function [Jenkinsfile:164-170]() configures `UNSAFE=1` and `CHESTNUT=1` for testing the external AMD GPU module.

Sources: [Jenkinsfile:81-170]()

---

## Device Pool Management and Chestnut Integration

Jenkins manages physical devices labeled by capability. Resources are locked exclusively using Jenkins' `lock` step [Jenkinsfile:95]().

### Device Pool Labels & Chestnut eGPU Stage

| Resource Label | Description / Hardware | Key Test Scripts |
|----------------|------------------------|------------------|
| `tizi-needs-can` | TIZI with CAN bus access | `test_onroad.py` |
| `tizi-common` | Standard sensors and CAN | Unit tests, hardware checks |
| `mici-chestnut-ci` | Comma 4 device with Chestnut AMD eGPU | `chestnut.sh`, `model_replay.py --chestnut`, `TestChestnutOnroad` |
| `tici-os04c10` | TICI camera test rig | Camera pipeline tests |

The `chestnutStage` workflow executes:
1. Flashing the eGPU firmware: `sudo python3 openpilot/system/hardware/chestnut/flash.py` [openpilot/selfdrive/test/chestnut.sh:1-4]()
2. Building manager with SCons: `./openpilot/system/manager/build.py` [openpilot/selfdrive/test/chestnut.sh:6]()
3. Running model replay with `--chestnut`: `openpilot/selfdrive/test/process_replay/model_replay.py --chestnut` [Jenkinsfile:167]()
4. Running Chestnut onroad integration tests: `./openpilot/selfdrive/test/test_onroad.py TestChestnutOnroad` [Jenkinsfile:168]()

Sources: [Jenkinsfile:95-122](), [Jenkinsfile:164-170](), [openpilot/selfdrive/test/chestnut.sh:1-6]()

---

## Repository Provisioning (`setup_device_ci.sh`)

The `setup_device_ci.sh` script [openpilot/selfdrive/test/setup_device_ci.sh:1-161]() provisions the target device workspace (`TEST_DIR`) from the source repository (`SOURCE_DIR`).

Title: "Repository Provisioning Workflow"
```mermaid
graph TB
    subgraph "Provisioning Script"
        START["setup_device_ci.sh"]
        CHECK_UNSAFE["Check UNSAFE env var"]
        SAFE["safe_checkout()"]
        UNSAFE["unsafe_checkout()"]
        LFS["pull_lfs()"]
        SYMLINKS["Create Submodule Symlinks"]
    end
    
    START --> CHECK_UNSAFE
    CHECK_UNSAFE -->|Set| UNSAFE
    CHECK_UNSAFE -->|Unset| SAFE
    UNSAFE -->|Error/Fallback| SAFE
    SAFE --> LFS
    UNSAFE --> LFS
    LFS --> SYMLINKS
```
Sources: [openpilot/selfdrive/test/setup_device_ci.sh:59-161]()

### Checkout Modes and LFS
- **Safe Checkout (`safe_checkout`)**: Cleans `$SOURCE_DIR`, fetches `$GIT_COMMIT` with depth 1, runs `git clean -xdff`, updates submodules recursively, and rsyncs to `$TEST_DIR` (`/data/openpilot`) [openpilot/selfdrive/test/setup_device_ci.sh:86-111]().
- **Unsafe Checkout (`unsafe_checkout`)**: Performs checkout directly inside `$TEST_DIR` to preserve existing build products, falling back to `safe_checkout` if errors occur [openpilot/selfdrive/test/setup_device_ci.sh:113-151]().
- **LFS Handling (`pull_lfs`)**: Pulls Git LFS objects while excluding large reference models unless `CHESTNUT` is enabled (`big_driving_tinygrad.pkl`) [openpilot/selfdrive/test/setup_device_ci.sh:59-84]().

Sources: [openpilot/selfdrive/test/setup_device_ci.sh:59-161]()

---

## Conditional Test Execution

To minimize unnecessary device occupation, Jenkins inspects git changes between `master` and `GIT_BRANCH` using GitHub API comparisons [Jenkinsfile:93]().

- `hasPathChanged(gitDiff, diffPaths)` [Jenkinsfile:126-133] scans the diff for specific file path patterns.
- If a step defines `diffPaths` and no matching files have changed on a non-master branch, the step is skipped [Jenkinsfile:111-113]().
- `isReplay()` prevents manual Jenkins UI pipeline replaying [Jenkinsfile:135-138]().

Sources: [Jenkinsfile:93](), [Jenkinsfile:108-118](), [Jenkinsfile:126-138]()

---

## Retry and Error Handling

The pipeline incorporates multiple levels of resilience:
- `retryWithDelay` [Jenkinsfile:1-10]() handles transient network or execution failures.
- Setup steps are wrapped in `retry(3)` blocks inside `deviceStage` [Jenkinsfile:98-102]() to ensure SSH connectivity and time synchronization succeed.
- Timeouts (`timeout(time: 35, unit: 'MINUTES')`) prevent hung device tests [Jenkinsfile:97]().

Sources: [Jenkinsfile:1-10](), [Jenkinsfile:81-124]()

---

