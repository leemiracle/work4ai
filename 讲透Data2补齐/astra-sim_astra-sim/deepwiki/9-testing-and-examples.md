<!-- source: DeepWiki mcp.deepwiki.com · repo astra-sim/astra-sim · page 9 Testing and Examples · fetched 2026-11-22 -->

# Testing and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [tests/rt_template/refs/stdout.txt](tests/rt_template/refs/stdout.txt)
- [tests/rt_template/run.sh](tests/rt_template/run.sh)
- [tests/run_all.sh](tests/run_all.sh)

</details>



ASTRA-sim provides a robust infrastructure for verifying simulator correctness and demonstrating system capabilities through a combination of regression tests and comprehensive examples. The testing framework ensures that changes to the core logic do not break existing collective communication behaviors or timing models, while the example suite serves as a starting point for users to configure their own simulations across different network backends.

## Regression Test Framework

The regression test framework is designed to automate the validation of simulation results against known-good references. It utilizes a template-based approach to define test cases, covering various workload, system, and network configurations.

### Test Infrastructure Overview
The core of the testing system resides in the `tests/` directory. Each test case follows a standardized structure, typically based on the `rt_template` pattern [tests/rt_template/run.sh:1-41](). Tests are executed by a top-level runner script that iterates through all defined regression test cases [tests/run_all.sh:1-12]().

### Verification Mechanism
The framework validates correctness by comparing the standard output of a simulation run against a reference log. This process involves:
1.  **Input Generation**: Dynamically generating Chakra traces or configuration files [tests/rt_template/run.sh:13-17]().
2.  **Simulation Execution**: Running the `AstraSim_Analytical_Congestion_Aware` binary (or other variants) with specific configuration flags [tests/rt_template/run.sh:22-28]().
3.  **Log Sanitization**: Cleaning timestamps and non-deterministic prefixes from the output using `sed` to ensure stable comparisons [tests/rt_template/run.sh:30-32]().
4.  **Diffing**: Performing a `diff` between the cleaned output and the stored reference file (`refs/stdout.txt`) [tests/rt_template/run.sh:34-39]().

### Regression Test Workflow
The following diagram illustrates the lifecycle of a regression test from invocation to validation.

**Regression Test Execution Flow**
```mermaid
graph TD
    subgraph "Test Management"
        RUN_ALL["tests/run_all.sh"] --> RT_TEMPLATE["tests/rt_template/run.sh"]
    end

    subgraph "Execution Phase"
        RT_TEMPLATE --> GEN["inputs/workload/gen.sh"]
        GEN --> BIN["AstraSim_Analytical_Congestion_Aware"]
        RT_TEMPLATE --> BIN
    end

    subgraph "Validation Phase"
        BIN --> STDOUT["outputs/stdout.txt"]
        STDOUT --> CLEAN["clean_log (sed)"]
        CLEAN --> DIFF["diff"]
        REF["refs/stdout.txt"] --> DIFF
        DIFF -->|Match| SUCCESS["Status: Ok"]
        DIFF -->|Mismatch| FAIL["Status: Failed"]
    end
```
**Sources:** [tests/run_all.sh:7-12](), [tests/rt_template/run.sh:5-39]()

For details on adding new tests or customizing the comparison logic, see [Regression Test Framework](#9.1).

## Example Simulations

The `examples/` directory contains a curated set of workloads and configurations designed to demonstrate ASTRA-sim's versatility across different network backends and collective communication strategies.

### Available Example Components
*   **Workloads**: Includes microbenchmarks for common collectives like All-Reduce, All-Gather, and Reduce-Scatter using Chakra Execution Traces (ET) [examples/README.md:4-9]().
*   **System Configurations**: Provides examples for both native ASTRA-sim collective implementations and custom collectives defined via the CollectiveAPI [examples/README.md:13-15]().
*   **Network Backends**: Configurations and run scripts for Analytical (congestion-aware/unaware), NS-3, and HTSim backends [examples/README.md:17-29]().

### Example Execution Structure
Examples are organized by their network backend, with shell scripts provided to automate the execution of specific scenarios.

| Backend | Variation | Description |
| :--- | :--- | :--- |
| **Analytical** | Congestion Unaware | Fast simulation using constant latency models. |
| **Analytical** | Congestion Aware | Models link contention and queuing delays. |
| **NS-3** | Standard | Discrete-event simulation using the NS-3 network stack. |
| **HTSim** | Standard | High-fidelity simulation using the HTSim backend. |

**System Input to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Input Space"
        W_CFG["workload-configuration"]
        S_CFG["system-configuration"]
        N_CFG["network-configuration"]
        M_CFG["remote-memory-configuration"]
    end

    subgraph "Code Execution"
        BIN_EXE["AstraSim_Analytical_Congestion_Aware"]
        STDOUT_LOG["stdout.txt"]
    end

    W_CFG --> BIN_EXE
    S_CFG --> BIN_EXE
    N_CFG --> BIN_EXE
    M_CFG --> BIN_EXE
    BIN_EXE --> STDOUT_LOG
```
**Sources:** [tests/rt_template/run.sh:22-27](), [examples/README.md:22-29]()

For a detailed walkthrough of running these examples and interpreting the `stdout` statistics (such as Wall time and Comm time), see [Example Simulations](#9.2).

**Sources:**
- [tests/rt_template/run.sh:1-41]()
- [tests/run_all.sh:1-12]()
- [examples/README.md:1-29]()
- [tests/rt_template/refs/stdout.txt:5-45]()

---

