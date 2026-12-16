<!-- source: DeepWiki mcp.deepwiki.com · repo SWE-bench/SWE-bench · page 2 System Architecture · fetched 2026-11-13 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [swebench/__init__.py](swebench/__init__.py)
- [swebench/harness/constants/__init__.py](swebench/harness/constants/__init__.py)
- [swebench/harness/constants/java.py](swebench/harness/constants/java.py)
- [swebench/harness/constants/rust.py](swebench/harness/constants/rust.py)
- [swebench/harness/docker_build.py](swebench/harness/docker_build.py)
- [swebench/harness/docker_utils.py](swebench/harness/docker_utils.py)
- [swebench/harness/dockerfiles/c.py](swebench/harness/dockerfiles/c.py)
- [swebench/harness/log_parsers/__init__.py](swebench/harness/log_parsers/__init__.py)
- [swebench/harness/log_parsers/java.py](swebench/harness/log_parsers/java.py)
- [swebench/harness/log_parsers/javascript.py](swebench/harness/log_parsers/javascript.py)
- [swebench/harness/log_parsers/python.py](swebench/harness/log_parsers/python.py)
- [swebench/harness/prepare_images.py](swebench/harness/prepare_images.py)
- [swebench/harness/run_evaluation.py](swebench/harness/run_evaluation.py)
- [tests/test_log_parsers_java.py](tests/test_log_parsers_java.py)

</details>



## Purpose and Scope

This document explains the high-level architecture of SWE-bench, describing how the primary modules (`collect`, `harness`, `versioning`, `inference`) work together to enable end-to-end evaluation of language models on real-world GitHub issues. It covers the major subsystems, data flow from GitHub repositories to evaluation results, and integration points between modules.

For detailed information about specific subsystems:
- Evaluation infrastructure: see [Evaluation System](#3)
- Version management and environment specifications: see [Versioning System](#4)
- GitHub data extraction: see [Data Collection System](#5)
- Dataset creation workflows: see [Dataset Preparation](#6)
- Model Patch Generation: see [Model Inference](#7)

**Sources:** [swebench/__init__.py:1-69](), [CHANGELOG.md:41-48]()

---

## Primary Modules

SWE-bench is architecturally organized into four top-level modules that handle distinct phases of the benchmark lifecycle:

```mermaid
graph TB
    subgraph COLLECT["swebench.collect"]
        PP["print_pulls.py<br/>Extract PR metadata"]
        BD["build_dataset.py<br/>Create task instances"]
        GTP["get_tasks_pipeline.py<br/>Multi-repo orchestration"]
    end
    
    subgraph VERSIONING["swebench.versioning"]
        SPECS["MAP_REPO_VERSION_TO_SPECS<br/>Central configuration database"]
        GV["get_versions.py<br/>Version discovery"]
        CONST["constants.py<br/>Version patterns & paths"]
    end

    subgraph INFERENCE["swebench.inference"]
        RL["run_llama.py<br/>Local Model Execution"]
        RA["run_api.py<br/>Provider API Inference"]
        CTD["create_text_dataset.py<br/>Prompt Formatting"]
    end
    
    subgraph HARNESS["swebench.harness"]
        RE["run_evaluation.py<br/>Main orchestrator"]
        DB["docker_build.py<br/>Image management"]
        DU["docker_utils.py<br/>Container operations"]
        GRADE["grading.py<br/>Resolution determination"]
        LP["log_parsers/<br/>Language-specific parsers"]
    end
    
    GH[("GitHub<br/>Repositories")] --> PP
    PP --> BD
    BD --> DS[("Datasets<br/>HuggingFace")]
    
    DS --> CTD
    CTD --> RL
    CTD --> RA
    RL --> PRED[("Predictions<br/>JSONL")]
    RA --> PRED
    
    PRED --> RE
    SPECS --> RE
    SPECS --> DB
    
    RE --> DB
    DB --> DU
    DU --> GRADE
    GRADE --> LP
    LP --> RESULTS[("Evaluation<br/>Results")]
    
    GV --> SPECS
    CONST --> GV
```

### Module: `swebench.collect`
**Purpose:** Extracts pull request data from GitHub and constructs task instances for evaluation. [swebench/collect/build_dataset.py:3-5]().

### Module: `swebench.versioning`
**Purpose:** Manages repository version specifications and environment configurations across 8+ programming languages. [swebench/versioning/get_versions.py:59-64]().

### Module: `swebench.inference`
**Purpose:** Generates model predictions (patches) using local Llama models or external APIs (OpenAI/Anthropic). [CHANGELOG.md:15-15]().

### Module: `swebench.harness`
**Purpose:** Executes evaluations in isolated Docker environments and determines resolution status. [swebench/harness/run_evaluation.py:46-49]().

**Sources:** [swebench/__init__.py:1-69](), [CHANGELOG.md:15-15]()

---

## Complete System Architecture

The following diagram maps the complete SWE-bench ecosystem, showing how modules interact through shared data structures and the `docker` client.

```mermaid
graph TB
    subgraph SOURCES["Data Sources"]
        GH["GitHub<br/>Repositories"]
    end
    
    subgraph COLLECT["Collection Module"]
        PP["print_pulls<br/>main()"]
        BD["build_dataset<br/>main()"]
        GTP["get_tasks_pipeline<br/>main()"]
    end
    
    subgraph VERSIONING["Versioning Module"]
        SPECS["MAP_REPO_VERSION_TO_SPECS<br/>dict"]
        GV["get_version<br/>function"]
    end
    
    subgraph DATASET["Dataset Artifacts"]
        INST["SWEbenchInstance<br/>TypedDict"]
        PRED["Predictions<br/>JSONL"]
        HF["HuggingFace Hub"]
    end
    
    subgraph HARNESS["Evaluation Harness"]
        RE_MAIN["run_evaluation.py<br/>main()"]
        RUN_INST["run_instance<br/>function"]
        D_BUILD["docker_build.py<br/>build_image()"]
    end
    
    subgraph DOCKER["Docker Engine"]
        CLIENT["docker.DockerClient"]
        BASE["Base Images<br/>sweb.base.*"]
        ENV["Env Images<br/>sweb.env.*"]
        IIMG["Instance Images<br/>sweb.eval.*"]
    end
    
    subgraph GRADING["Grading System"]
        PARSE["MAP_REPO_TO_PARSER<br/>dict"]
        RESOLVE["get_resolution_status<br/>function"]
    end
    
    GH --> PP
    PP --> BD
    BD --> INST
    INST --> HF
    HF --> RE_MAIN
    
    GV --> SPECS
    SPECS --> D_BUILD
    
    RE_MAIN --> RUN_INST
    RUN_INST --> CLIENT
    CLIENT --> D_BUILD
    D_BUILD --> BASE
    BASE --> ENV
    ENV --> IIMG
    
    PRED --> RUN_INST
    RUN_INST --> PARSE
    PARSE --> RESOLVE
    RESOLVE --> REPORT["make_run_report<br/>function"]
```

**Key Integration Points:**
1. **Dataset Loading:** `run_evaluation.py` uses `load_swebench_dataset` to pull from HuggingFace. [swebench/harness/run_evaluation.py:57-57]().
2. **Prediction Input:** `get_predictions_from_file` parses the model-generated patches. [swebench/harness/run_evaluation.py:58-58]().
3. **Environment Dispatch:** `make_test_spec` uses `MAP_REPO_VERSION_TO_SPECS` to determine the correct environment setup. [swebench/harness/run_evaluation.py:54-54]().
4. **Container Control:** `docker_utils.py` provides `exec_run_with_timeout` and `copy_to_container` to manage the lifecycle of the evaluation sandbox. [swebench/harness/docker_utils.py:18-28]().

**Sources:** [swebench/harness/run_evaluation.py:1-62](), [swebench/harness/docker_utils.py:1-30]()

---

## Data Flow Pipeline

The complete data flow from GitHub issues to evaluation results follows this sequence:

```mermaid
sequenceDiagram
    participant GitHub as "GitHub API"
    participant Collect as "collect module"
    participant HF as "HuggingFace Hub"
    participant Inference as "inference module"
    participant Harness as "harness module"
    participant Docker as "Docker Engine"
    participant Grade as "grading module"
    
    Note over GitHub,Collect: Phase 1: Data Collection
    GitHub->>Collect: print_pulls()
    Collect->>Collect: build_dataset()
    Collect->>HF: Upload task instances
    
    Note over HF,Inference: Phase 2: Inference
    HF->>Inference: load_dataset()
    Inference->>Inference: run_api() or run_llama()
    Inference-->>Harness: predictions.jsonl
    
    Note over Harness,Grade: Phase 3: Evaluation
    Harness->>Docker: build_env_images()
    loop For each instance
        Harness->>Docker: build_container()
        Harness->>Docker: copy_to_container(patch.diff)
        Harness->>Docker: exec_run(/eval.sh)
        Docker-->>Harness: test_output.log
        Harness->>Grade: get_eval_report(test_output.log)
    end
    Grade-->>Harness: report.json
```

### Phase 1: Data Collection
- **PR Extraction:** `print_pulls` queries GitHub API for metadata. [swebench/collect/print_pulls.py:5-5]().
- **Instance Construction:** `build_dataset` extracts the problem statement and the gold patch. [swebench/collect/build_dataset.py:3-3]().

### Phase 2: Inference
- **Patch Generation:** The `inference` sub-package formats prompts and generates patches. [CHANGELOG.md:15-15]().

### Phase 3: Evaluation
- **Sandbox Execution:** `run_instance` applies the model patch using `GIT_APPLY_CMDS`. [swebench/harness/run_evaluation.py:64-68]().
- **Test Running:** `exec_run_with_timeout` executes the generated `eval.sh`. [swebench/harness/run_evaluation.py:206-208]().
- **Log Parsing:** `MAP_REPO_TO_PARSER` selects the correct parser (e.g., `parse_log_pytest`, `parse_log_maven`). [swebench/harness/log_parsers/python.py:7-9](), [swebench/harness/log_parsers/java.py:6-8]().

**Sources:** [swebench/harness/run_evaluation.py:71-217](), [swebench/harness/docker_utils.py:175-183]()

---

## Key Subsystems

### Docker Image Hierarchy
SWE-bench uses a three-tier Docker image hierarchy for efficient caching:

1. **Base Images:** OS + language runtimes (e.g., Python, Java, Rust). [swebench/harness/docker_build.py:162-169]().
2. **Environment Images:** Pre-installed dependencies based on `MAP_REPO_VERSION_TO_SPECS`. [swebench/harness/docker_build.py:17-18]().
3. **Instance Images:** Contains the specific repository state at the `base_commit`. [swebench/harness/docker_build.py:18-19]().

### Log Parsing System
The system supports multiple languages by mapping repositories to specific parsers in `MAP_REPO_TO_PARSER`. [swebench/harness/log_parsers/__init__.py]().

| Language | Framework | Parser Function |
| :--- | :--- | :--- |
| **Python** | Pytest | `parse_log_pytest` [swebench/harness/log_parsers/python.py:7]() |
| **Python** | Django | `parse_log_django` [swebench/harness/log_parsers/python.py:64]() |
| **JavaScript** | Jest | `parse_log_jest` [swebench/harness/log_parsers/javascript.py:182]() |
| **Java** | Maven | `parse_log_maven` [swebench/harness/log_parsers/java.py:6]() |
| **Java** | Gradle | `parse_log_gradle_custom` [swebench/harness/log_parsers/java.py:85]() |
| **Rust** | Cargo | `parse_log_rust` (via generic parser) |

### Multi-Language Support
Multi-language support is implemented via language-specific constants and Dockerfiles:
- **Java:** Custom scripts for Lombok, Lucene, and RxJava. [swebench/harness/constants/java.py:5-90]().
- **Rust:** Fixture-based `Cargo.lock` injection to ensure reproducible builds. [swebench/harness/constants/rust.py:4-10]().
- **C:** Specialized Ubuntu-based Dockerfiles for build-essential tools. [swebench/harness/dockerfiles/c.py:1-31]().

**Sources:** [swebench/harness/log_parsers/python.py:1-170](), [swebench/harness/log_parsers/java.py:1-157](), [swebench/harness/constants/rust.py:1-190]()

---

