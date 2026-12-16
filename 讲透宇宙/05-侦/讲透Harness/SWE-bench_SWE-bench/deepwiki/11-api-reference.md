<!-- source: DeepWiki mcp.deepwiki.com · repo SWE-bench/SWE-bench · page 11 API Reference · fetched 2026-11-13 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [swebench/__init__.py](swebench/__init__.py)
- [swebench/collect/__init__.py](swebench/collect/__init__.py)
- [swebench/harness/__init__.py](swebench/harness/__init__.py)
- [swebench/versioning/__init__.py](swebench/versioning/__init__.py)
- [swebench/versioning/get_versions.py](swebench/versioning/get_versions.py)

</details>



This page provides a comprehensive programmatic reference for the SWE-bench package. It documents all public functions, classes, and constants available for import, organized by functional area.

**Scope**: This section covers the Python API for direct programmatic usage of SWE-bench components. For high-level usage guides and tutorials, see [User Guides](#9). For implementation details of individual systems, see [System Architecture](#2) and its subsections.

**Organization**: The API reference is divided into four main areas:
- [Core Package API](#11.1): Top-level exports including collection, versioning, and constants.
- [Harness API](#11.2): Evaluation harness functions and classes.
- [Collection API](#11.3): GitHub data collection and task instance building.
- [Inference API](#11.4): Model inference and generation utilities.

---

## Package Structure

The `swebench` package is organized into several subpackages, each providing distinct functionality within the evaluation pipeline. The top-level `__init__.py` re-exports the most commonly used components for convenience.

```mermaid
graph TB
    subgraph "swebench Package"
        INIT["swebench.__init__<br/>(Top-level exports)"]
        
        subgraph "Core Modules"
            COLLECT["swebench.collect<br/>GitHub data pipeline"]
            HARNESS["swebench.harness<br/>Evaluation system"]
            VERSION["swebench.versioning<br/>Version management"]
            INFERENCE["swebench.inference<br/>Model inference"]
        end
        
        subgraph "collect Submodules"
            PRINT["print_pulls.py<br/>PR extraction"]
            BUILD["build_dataset.py<br/>Instance creation"]
            TASKS["get_tasks_pipeline.py<br/>Task pipeline"]
        end
        
        subgraph "harness Submodules"
            RUNEVAL["run_evaluation.py<br/>Main orchestrator"]
            DOCKER["docker_build.py<br/>Image building"]
            DUTILS["docker_utils.py<br/>Container ops"]
            GRADE["grading.py<br/>Metrics computation"]
            LOGPARSE["log_parsers.py<br/>Test output parsing"]
            TESTSPEC["test_spec.py<br/>Test specifications"]
            HCONST["constants.py<br/>Keys & mappings"]
            UTILS["utils.py<br/>Helpers"]
        end
        
        subgraph "versioning Submodules"
            GETVER["get_versions.py<br/>Version assignment"]
            VCONST["constants.py<br/>Version mappings"]
            VUTILS["utils.py<br/>Splitting utilities"]
        end
    end
    
    INIT --> COLLECT
    INIT --> HARNESS
    INIT --> VERSION
    INIT --> INFERENCE
    
    COLLECT --> PRINT
    COLLECT --> BUILD
    COLLECT --> TASKS
    
    HARNESS --> RUNEVAL
    HARNESS --> DOCKER
    HARNESS --> DUTILS
    HARNESS --> GRADE
    HARNESS --> LOGPARSE
    HARNESS --> TESTSPEC
    HARNESS --> HCONST
    HARNESS --> UTILS
    
    VERSION --> GETVER
    VERSION --> VCONST
    VERSION --> VUTILS
```

**Sources**: [swebench/__init__.py:1-69](), [swebench/harness/__init__.py:1-31]()

---

## Top-Level Exports

The top-level `swebench` package exports frequently-used components from its subpackages. This allows for simplified imports without navigating deep module hierarchies.

### Functional Categories

The exports are organized into the following functional categories:

| Category | Exports | Source Module |
|----------|---------|---------------|
| **Version** | `__version__` | `swebench.__init__` |
| **Collection** | `build_dataset`, `get_tasks_pipeline`, `print_pulls` | `swebench.collect` |
| **Constants** | `KEY_INSTANCE_ID`, `KEY_MODEL`, `KEY_PREDICTION`, `MAP_REPO_VERSION_TO_SPECS` | `swebench.harness.constants` |
| **Docker Building** | `build_image`, `build_base_images`, `build_env_images`, `build_instance_images`, `build_instance_image`, `close_logger`, `setup_logger` | `swebench.harness.docker_build` |
| **Docker Utils** | `cleanup_container`, `remove_image`, `copy_to_container`, `exec_run_with_timeout`, `list_images` | `swebench.harness.docker_utils` |
| **Grading** | `compute_fail_to_pass`, `compute_pass_to_pass`, `get_logs_eval`, `get_eval_report`, `get_resolution_status`, `ResolvedStatus`, `TestStatus` | `swebench.harness.grading` |
| **Log Parsing** | `MAP_REPO_TO_PARSER` | `swebench.harness.log_parsers` |
| **Evaluation** | `run_evaluation` | `swebench.harness.run_evaluation` |
| **Utilities** | `run_threadpool` | `swebench.harness.utils` |
| **Versioning** | `MAP_REPO_TO_VERSION_PATHS`, `MAP_REPO_TO_VERSION_PATTERNS`, `get_version`, `get_versions_from_build`, `get_versions_from_web`, `map_version_to_task_instances`, `split_instances` | `swebench.versioning` |

**Sources**: [swebench/__init__.py:1-69]()

---

## Import Patterns

### Direct Top-Level Import

The simplest import pattern uses the top-level exports:

```python
from swebench import (
    run_evaluation,
    build_dataset,
    MAP_REPO_VERSION_TO_SPECS,
    ResolvedStatus,
    TestStatus,
)
```

### Module-Level Import

For accessing less common components, import from specific modules:

```python
from swebench.harness.test_spec import make_test_spec, TestSpec
from swebench.harness.grading import get_eval_tests_report
from swebench.collect.build_dataset import extract_patches
```

### Command-Line Entry Points

Main functions can be called programmatically or via command-line:

```python
# Programmatic
from swebench import run_evaluation
run_evaluation()

# Command-line equivalent
# python -m swebench.harness.run_evaluation --dataset_name ... --predictions_path ...
```

**Sources**: [swebench/__init__.py:1-69](), [CHANGELOG.md:15-15]()

---

## Core API Components

This diagram maps high-level concepts to their corresponding code entities, enabling developers to quickly locate the programmatic interfaces they need.

```mermaid
graph TB
    subgraph "Task Instance Management"
        INSTANCE["Task Instance<br/>(dict with required keys)"]
        KII["KEY_INSTANCE_ID<br/>'instance_id'"]
        KM["KEY_MODEL<br/>'model_name_or_path'"]
        KP["KEY_PREDICTION<br/>'model_patch'"]
        
        INSTANCE --> KII
        INSTANCE --> KM
        INSTANCE --> KP
    end
    
    subgraph "Evaluation Orchestration"
        RUNE["run_evaluation()<br/>Main entry point"]
        TESTSPEC["TestSpec<br/>dataclass"]
        MAKESPEC["make_test_spec()<br/>Generator function"]
        
        RUNE --> MAKESPEC
        MAKESPEC --> TESTSPEC
    end
    
    subgraph "Docker Management"
        BUILD["build_image()<br/>Universal builder"]
        BUILDBASE["build_base_images()<br/>OS + Miniconda"]
        BUILDENV["build_env_images()<br/>Python environment"]
        BUILDINST["build_instance_images()<br/>Repo + code"]
        
        BUILD --> BUILDBASE
        BUILD --> BUILDENV
        BUILD --> BUILDINST
        
        CLEANUP["cleanup_container()<br/>Stop & remove"]
        REMOVE["remove_image()<br/>Delete image"]
        COPY["copy_to_container()<br/>File transfer"]
        EXEC["exec_run_with_timeout()<br/>Command execution"]
    end
    
    subgraph "Test Execution & Grading"
        LOGSEVAL["get_logs_eval()<br/>Parse test output"]
        PARSER["MAP_REPO_TO_PARSER<br/>dict[str, Callable]"]
        
        LOGSEVAL --> PARSER
        
        F2P["compute_fail_to_pass()<br/>Fail→Pass ratio"]
        P2P["compute_pass_to_pass()<br/>Pass→Pass ratio"]
        EVALREP["get_eval_report()<br/>TestSpec + logs"]
        RESSTAT["get_resolution_status()<br/>FULL/PARTIAL/NO"]
        
        EVALREP --> F2P
        EVALREP --> P2P
        EVALREP --> RESSTAT
        
        TS["TestStatus<br/>PASSED/FAILED/ERROR"]
        RS["ResolvedStatus<br/>FULL/PARTIAL/NO"]
    end
    
    subgraph "Versioning System"
        MAPVER["MAP_REPO_VERSION_TO_SPECS<br/>dict[tuple, dict]"]
        GETVER["get_version()<br/>Extract from instance"]
        MAPINST["map_version_to_task_instances()<br/>Assign versions"]
        SPLIT["split_instances()<br/>Group by repo+version"]
        
        GETVER --> MAPVER
        MAPINST --> MAPVER
        SPLIT --> MAPVER
    end
    
    subgraph "Collection Pipeline"
        PP["print_pulls()<br/>Fetch PR data"]
        BD["build_dataset()<br/>Create instances"]
        GTP["get_tasks_pipeline()<br/>Full pipeline"]
        
        PP --> BD
        BD --> GTP
    end
    
    subgraph "Parallel Execution"
        POOL["run_threadpool()<br/>ThreadPoolExecutor wrapper"]
    end
    
    RUNE -.-> POOL
    BUILD -.-> POOL
    
    style RUNE fill:#e6f3ff
    style TESTSPEC fill:#ffe6e6
    style MAPVER fill:#fff4e1
    style TS fill:#e6ffe6
    style RS fill:#e6ffe6
```

**Sources**: [swebench/__init__.py:7-68](), [swebench/versioning/get_versions.py:58-103]()

---

## Key Constants

### Instance Dictionary Keys

These constants define the required keys in task instance dictionaries and prediction objects:

| Constant | Value | Description |
|----------|-------|-------------|
| `KEY_INSTANCE_ID` | `"instance_id"` | Unique identifier for each task instance |
| `KEY_MODEL` | `"model_name_or_path"` | Model identifier in predictions |
| `KEY_PREDICTION` | `"model_patch"` | Generated patch content |

**Sources**: [swebench/__init__.py:7-12]()

### Versioning Mappings

| Constant | Type | Description |
|----------|------|-------------|
| `MAP_REPO_VERSION_TO_SPECS` | `dict[tuple[str, str], dict]` | Maps `(repo, version)` to installation specs |
| `MAP_REPO_TO_VERSION_PATHS` | `dict[str, list[str]]` | Maps repo to file paths containing version info |
| `MAP_REPO_TO_VERSION_PATTERNS` | `dict[str, str]` | Maps repo to regex patterns for version extraction |

**Sources**: [swebench/__init__.py:11-11](), [swebench/__init__.py:54-57](), [swebench/versioning/get_versions.py:12-16]()

### Log Parsing Mappings

| Constant | Type | Description |
|----------|------|-------------|
| `MAP_REPO_TO_PARSER` | `dict[str, Callable]` | Maps repo names to log parser functions |

**Sources**: [swebench/__init__.py:42-44]()

---

## Enumerations

### TestStatus

Represents the status of an individual test case:

| Value | Description |
|-------|-------------|
| `PASSED` | Test executed successfully |
| `FAILED` | Test failed with assertion error |
| `ERROR` | Test encountered an error (e.g., import failure) |

**Sources**: [swebench/__init__.py:39-39]()

### ResolvedStatus

Indicates the resolution level of a model's patch:

| Value | Description |
|-------|-------------|
| `FULL` | All fail→pass transitions achieved, no pass→fail |
| `PARTIAL` | Some fail→pass transitions, no pass→fail |
| `NO` | No resolution (no fail→pass or some pass→fail) |

**Sources**: [swebench/__init__.py:38-38]()

---

## Utility Functions

### Parallel Execution

The `run_threadpool` function provides a standardized interface for parallel execution using `ThreadPoolExecutor`:

```python
from swebench import run_threadpool

def process_instance(instance):
    # Process single instance
    return result

# Execute in parallel
results = run_threadpool(
    func=process_instance,
    inputs=instances,
    num_workers=8
)
```

**Sources**: [swebench/__init__.py:50-52]()

---

## Navigation Guide

The API reference is organized into four detailed sections. Each section provides comprehensive documentation for a specific functional area:

### [Core Package API](#11.1)
Documents the top-level package exports including:
- Package version information.
- Collection pipeline main functions.
- Core constants and key definitions.
- Versioning utility re-exports.

### [Harness API](#11.2)
Comprehensive reference for the evaluation harness:
- `run_evaluation.py`: Main orchestrator and entry point.
- `docker_build.py`: Image building functions and logging.
- `docker_utils.py`: Container management utilities.
- `grading.py`: Metrics computation and status enumerations.
- `test_spec.py`: Test specification generation.
- `log_parsers.py`: Language-specific log parsing.
- `modal_eval`: Modal-based cloud execution.

### [Collection API](#11.3)
Documentation for GitHub data collection:
- `print_pulls.py`: PR extraction and rate limiting.
- `build_dataset.py`: Instance creation and validation.
- `get_tasks_pipeline.py`: Complete collection pipeline.
- Helper functions for patch extraction and problem statement generation.

### [Inference API](#11.4)
Reference for model inference utilities:
- `run_llama.py`: SWE-Llama model execution.
- `run_api.py`: API-based inference (OpenAI/Anthropic).
- `run_live.py`: Live inference on GitHub issues.
- BM25 retrieval and dataset preparation for inference.

---

## Version Information

The current package version is exposed via the `__version__` attribute:

```python
import swebench
print(swebench.__version__)  # "4.1.0"
```

**Version Scheme**: SWE-bench follows semantic versioning (MAJOR.MINOR.PATCH). Major version changes (like 2.0.0) introduce breaking changes such as the move to Docker-based evaluation.

**Sources**: [swebench/__init__.py:1-1](), [CHANGELOG.md:1-111]()

---

