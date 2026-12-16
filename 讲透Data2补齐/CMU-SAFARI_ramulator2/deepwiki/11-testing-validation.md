<!-- source: DeepWiki mcp.deepwiki.com · repo CMU-SAFARI/ramulator2 · page 11 Testing & Validation · fetched 2026-11-22 -->

# Testing & Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

Ramulator 2.1 employs a comprehensive `pytest`-based testing framework to ensure the correctness of DRAM timing models, controller scheduling logic, and performance fidelity. The testing infrastructure is divided into four distinct suites that range from basic sanity checks to rigorous validation against theoretical peak performance.

## Testing Framework Architecture

The testing system bridges the Python DSL configuration space with the C++ simulation core. It uses specialized "harnesses" (e.g., `DeviceUnderTest`, `ControllerUnderTest`) to isolate specific components for unit and integration testing.

**Testing System Overview**

```mermaid
flowchart TD
    subgraph "Test Suites (pytest)"
        A["Smoke Tests"] --> D["Pytest Runner"]
        B["Device Timing Tests"] --> D
        C["Controller Scheduling"] --> D
        E["Latency-Throughput"] --> D
    end

    subgraph "Harness Space (Python/C++)"
        D --> F["DeviceUnderTest (DUT)"]
        D --> G["ControllerUnderTest (CUT)"]
        F --> H["C++ DRAMSpec/DRAMDevice"]
        G --> I["C++ IDRAMController"]
    end

    subgraph "Validation Logic"
        H --> J["Timing Gate Assertions"]
        I --> K["Command Sequence Validation"]
        E --> L["Theoretical Peak Comparison"]
    end
```

Sources: [README.md:106-112](), [tests/test_smoke.py:1-10]()

## Test Suites Overview

### Smoke Tests
The smoke test suite performs basic sanity checks across all supported DRAM standards (DDR3/4/5, LPDDR5/6, HBM1/2/3/4, GDDR6/7). It ensures that the `codegen` process produces valid C++ code and that the memory system can be instantiated without errors for every organization and timing preset.

For details, see [Smoke & Device Timing Tests](#11.1).

### Device Timing Tests
This suite validates the low-level timing constraints of the DRAM models. Using the `DeviceUnderTest` harness, tests probe the `check_timing()` and `update_timing()` logic of the `DRAMDevice` tree. It verifies that commands like `ACT`, `RD`, and `PRE` are only allowed after their respective timing gates (e.g., `nRAS`, `nRCD`, `nRP`) have been satisfied.

For details, see [Smoke & Device Timing Tests](#11.1).

### Controller Scheduling Tests
The controller scheduling suite focuses on the `IDRAMController` and its interaction with the `IScheduler`. It uses a `ControllerUnderTest` harness to capture `IssuedCommand` objects. These tests verify that the controller correctly sequences commands (e.g., issuing `ACT` before `RD`) and respects multi-cycle constraints like the four-activate window (`tFAW`).

For details, see [Controller Scheduling Tests](#11.2).

### Latency-Throughput Tests
This suite verifies the performance fidelity of the simulator. It runs automated sweeps across different request rates to generate latency-throughput curves. The results are validated against theoretical maximums to ensure that the modeling of bank-level parallelism and bus contention matches expected hardware behavior.

For details, see [Latency-Throughput Tests](#11.3).

## Validation Methodology

| Methodology | Code Entity | Validation Target |
| :--- | :--- | :--- |
| **Timing Probing** | `DeviceUnderTest` | Correctness of `TimingConstraint` logic in `DRAMStandard`. |
| **Command Capture** | `IssuedCommandValidationHook` | Protocol compliance of `GenericDDR` and specialized controllers. |
| **Sweep Analysis** | `run_sweep()` | Performance accuracy against theoretical peak bandwidth. |
| **Sanity Checks** | `pytest` | Integrity of the `codegen` and component tree instantiation. |

Sources: [README.md:30-36](), [tests/test_latency_throughput.py:12-25]()

## Summary of Testing Tools

| Tool | Source Location | Primary Function |
| :--- | :--- | :--- |
| **pytest** | `tests/` | Main test runner for all validation suites. |
| **DUT Harness** | `tests/harness.py` | Python wrapper for direct DRAM device state manipulation. |
| **CUT Harness** | `tests/harness.py` | Python wrapper for injecting requests into controllers. |
| **Plotting** | `tests/plot_curves.py` | Visual validation of latency-throughput characteristics. |

Sources: [README.md:106-112](), [tests/test_smoke.py:1-5]()

---

