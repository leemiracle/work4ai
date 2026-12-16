<!-- source: DeepWiki mcp.deepwiki.com · repo SWE-bench/SWE-bench · page 3 Evaluation System · fetched 2026-11-13 -->

# Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [swebench/harness/docker_build.py](swebench/harness/docker_build.py)
- [swebench/harness/docker_utils.py](swebench/harness/docker_utils.py)
- [swebench/harness/grading.py](swebench/harness/grading.py)
- [swebench/harness/prepare_images.py](swebench/harness/prepare_images.py)
- [swebench/harness/reporting.py](swebench/harness/reporting.py)
- [swebench/harness/run_evaluation.py](swebench/harness/run_evaluation.py)
- [tests/test_evaluation.py](tests/test_evaluation.py)

</details>



## Purpose and Scope

The Evaluation System is the **most critical component** of SWE-bench, responsible for testing model predictions in isolated Docker environments. It transforms a model's proposed code changes (patches) into measurable software engineering metrics.

Key responsibilities include:
1. **Containerized Execution**: Building three-tier Docker images (base → env → instance) for isolated evaluation [swebench/harness/docker_build.py:162-468]().
2. **Patch Application**: Applying model-generated patches using multiple strategies like `git apply` and `patch --fuzz` [swebench/harness/run_evaluation.py:64-68]().
3. **Test Execution**: Running repository test suites with robust timeout management [swebench/harness/docker_utils.py:175-218]().
4. **Result Processing**: Parsing framework-specific logs and computing Fail-to-Pass (F2P) and Pass-to-Pass (P2P) metrics [swebench/harness/grading.py:94-191]().
5. **Parallel Orchestration**: Managing concurrent evaluation of multiple instances via thread pools [swebench/harness/run_evaluation.py:276-372]().

This page provides a high-level overview of the evaluation harness architecture. Detailed documentation for subsystems:

| Subsystem | Purpose | Page |
|-----------|---------|------|
| Evaluation Harness Core | `run_evaluation.py` orchestration, parallel execution | [Evaluation Harness Core](#3.1) |
| Docker Infrastructure | Three-tier image hierarchy, build system | [Docker Infrastructure](#3.2) |
| Test Specifications | `TestSpec` dataclass, script generation | [Test Specifications](#3.3) |
| Grading and Resolution | F2P/P2P metrics, resolution status | [Grading and Resolution](#3.4) |
| Log Parsing System | Framework-specific parsers | [Log Parsing System](#3.5) |
| Reporting System | Aggregate statistics, results.json | [Reporting System](#3.6) |
| Cloud Execution with Modal | Modal-based cloud evaluation | [Cloud Execution with Modal](#3.7) |
| Multi-Language Support | Support for Python, JS, Java, Go, etc. | [Multi-Language Support](#3.8) |

**Sources:** [swebench/harness/run_evaluation.py:1-63](), [swebench/harness/grading.py:1-25]()

## Architecture Overview

The evaluation system implements a layered architecture that bridges the gap between a model's natural language/patch output and concrete code execution results.

### Evaluation Harness Component Architecture

```mermaid
graph TB
    subgraph "Entry Points"
        CLI["CLI Entry<br/>run_evaluation.py"]
        PREP["prepare_images.py<br/>Pre-build images"]
    end
    
    subgraph "Orchestration Layer [run_evaluation.py]"
        MAIN["main()<br/>lines 474-578"]
        RUN_INST["run_instances()<br/>lines 276-372"]
        MODAL_EXEC["run_instances_modal()<br/>modal_eval.py"]
    end
    
    subgraph "Instance Execution [run_evaluation.py]"
        RUN_ONE["run_instance()<br/>lines 71-273"]
        BUILD_CONT["build_container()<br/>docker_build.py:470-533"]
        PATCH_APPLY["GIT_APPLY_CMDS loop<br/>lines 168-186"]
        EXEC["exec_run_with_timeout()<br/>docker_utils.py:175-218"]
    end
    
    subgraph "Docker Infrastructure [docker_build.py]"
        BUILD_IMG["build_image()<br/>lines 76-160"]
        BUILD_BASE["build_base_images()<br/>lines 162-213"]
        BUILD_ENV["build_env_images()<br/>lines 270-334"]
        DOCKER_CLIENT["docker.DockerClient"]
    end
    
    subgraph "Result Processing"
        GET_REPORT["get_eval_report()<br/>grading.py"]
        PARSE_LOG["MAP_REPO_TO_PARSER<br/>log_parsers.py"]
        MAKE_REPORT["make_run_report()<br/>reporting.py"]
    end
    
    subgraph "Configuration System"
        TESTSPEC["make_test_spec()<br/>test_spec.py"]
        VERSIONING["MAP_REPO_VERSION_TO_SPECS<br/>constants.py"]
    end
    
    CLI --> MAIN
    MAIN --> RUN_INST
    MAIN --> MODAL_EXEC
    
    RUN_INST --> RUN_ONE
    RUN_ONE --> BUILD_CONT
    RUN_ONE --> PATCH_APPLY
    RUN_ONE --> EXEC
    RUN_ONE --> GET_REPORT
    
    BUILD_CONT --> BUILD_IMG
    BUILD_IMG --> DOCKER_CLIENT
    EXEC --> DOCKER_CLIENT
    
    GET_REPORT --> PARSE_LOG
    GET_REPORT --> MAKE_REPORT
    
    VERSIONING --> TESTSPEC
    TESTSPEC --> RUN_ONE
```

### Key Function Responsibilities

| Function | File | Lines | Responsibility |
|----------|------|-------|----------------|
| `main()` | `run_evaluation.py` | 474-578 | Orchestrates the entire evaluation pipeline from prediction loading to reporting. |
| `run_instances()` | `run_evaluation.py` | 276-372 | Parallel execution manager using `ThreadPoolExecutor`. |
| `run_instance()` | `run_evaluation.py` | 71-273 | Evaluates a single task instance; returns completion and resolution status. |
| `build_image()` | `docker_build.py` | 76-160 | Core Docker image builder using the Docker SDK for Python. |
| `get_eval_report()` | `grading.py` | 224-273 | Coordinates log parsing and metric computation for an instance. |
| `make_run_report()` | `reporting.py` | 17-160 | Aggregates individual instance reports into a final `results.json`. |

**Sources:** [swebench/harness/run_evaluation.py:71-578](), [swebench/harness/docker_build.py:76-160](), [swebench/harness/reporting.py:17-160]()

## Evaluation Lifecycle

The evaluation process follows a deterministic sequence to ensure reproducibility.

### Complete Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant main as "main()<br/>run_evaluation.py"
    participant BuildEnv as "build_env_images()<br/>docker_build.py"
    participant RunInst as "run_instances()<br/>run_evaluation.py"
    participant RunOne as "run_instance()<br/>run_evaluation.py"
    participant Grade as "get_eval_report()<br/>grading.py"
    participant Report as "make_run_report()<br/>reporting.py"
    
    User->>main: Execute run_evaluation.py
    main->>BuildEnv: Build required environment images
    BuildEnv-->>main: (successful, failed)
    
    main->>RunInst: Start parallel evaluation
    
    loop For each instance (Parallel)
        RunInst->>RunOne: Evaluate prediction
        Note over RunOne: Build Container<br/>Apply Model Patch<br/>Run eval.sh
        RunOne->>Grade: Parse logs & score
        Grade-->>RunOne: report.json
        RunOne-->>RunInst: {completed, resolved}
    end
    
    RunInst-->>main: All instances finished
    main->>Report: Aggregate all results
    Report-->>User: results.json
```

**Sources:** [swebench/harness/run_evaluation.py:276-372](), [swebench/harness/docker_build.py:270-334](), [swebench/harness/grading.py:224-273]()

## Docker-Based Execution

The evaluation system uses Docker to provide isolated, reproducible execution environments.

### Three-Tier Image Hierarchy

The system uses a caching strategy to optimize build times [swebench/harness/docker_build.py:162-468]():

1.  **Base Images** (`sweb.base.*`): OS + language runtime (e.g., Python 3.9).
2.  **Environment Images** (`sweb.env.*`): Base image + repository-specific dependencies (e.g., `pip install`).
3.  **Instance Images** (`sweb.eval.*`): Environment image + cloned repository at a specific `base_commit`.

### Container Lifecycle

| Constant | Value | Location | Purpose |
|----------|-------|----------|---------|
| `DOCKER_USER` | `"swebench"` | `constants.py` | Non-root user for execution. |
| `DOCKER_WORKDIR` | `"/testbed"` | `constants.py` | Working directory for the repo. |
| `DOCKER_PATCH` | `"/tmp/patch.diff"` | `constants.py` | Path for the model patch. |

**Sources:** [swebench/harness/constants.py:11-31](), [swebench/harness/docker_utils.py:100-173]()

## Grading and Metrics

Grading is performed by comparing the test results of the model-patched repository against the "Gold" results of the task instance [swebench/harness/grading.py:94-191]().

### Metric Definitions

-   **Fail-to-Pass (F2P)**: Tests that failed in the original repository but must pass after the fix.
-   **Pass-to-Pass (P2P)**: Tests that passed in the original repository and must continue to pass (no regressions).
-   **Resolved Status**: An instance is `FULL` resolved if all F2P tests pass and all P2P tests pass [swebench/harness/grading.py:215-222]().

### Log Parsing System

Language-specific parsers extract test results from raw console output. The `MAP_REPO_TO_PARSER` registry in `log_parsers.py` dispatches the correct parser based on the repository [swebench/harness/grading.py:53-56]().

**Sources:** [swebench/harness/grading.py:94-222](), [swebench/harness/constants.py:3-21]()

## Execution Modes

The system supports two primary execution environments:

1.  **Local Docker**: Uses the local Docker daemon and `ThreadPoolExecutor` for parallelism [swebench/harness/run_evaluation.py:276-372]().
2.  **Modal Cloud**: Offloads execution to the Modal serverless platform for massive scale [swebench/harness/run_evaluation.py:523-530]().

**Sources:** [swebench/harness/run_evaluation.py:523-530](), [swebench/harness/modal_eval.py]()

## Reporting and Auditing

The `make_run_report` function in `reporting.py` provides a comprehensive summary of the evaluation run, including [swebench/harness/reporting.py:17-160]():
-   Count of submitted, completed, and resolved instances.
-   Identification of instances with errors or empty patches.
-   **Infrastructure Audit**: Lists unstopped containers or unremoved images to ensure environment hygiene [swebench/harness/reporting.py:89-111]().

**Sources:** [swebench/harness/reporting.py:17-160](), [swebench/harness/run_evaluation.py:49]()

---

