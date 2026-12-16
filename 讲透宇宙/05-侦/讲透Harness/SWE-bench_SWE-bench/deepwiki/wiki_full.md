# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/faq.md](docs/faq.md)
- [docs/guides/datasets.md](docs/guides/datasets.md)
- [docs/guides/quickstart.md](docs/guides/quickstart.md)
- [docs/index.md](docs/index.md)
- [docs/other_languages/README_CN.md](docs/other_languages/README_CN.md)
- [docs/other_languages/README_JP.md](docs/other_languages/README_JP.md)
- [docs/other_languages/README_TW.md](docs/other_languages/README_TW.md)
- [docs/reference/versioning.md](docs/reference/versioning.md)
- [swebench/__init__.py](swebench/__init__.py)

</details>



This page introduces SWE-bench, its core purpose as a software engineering benchmark, and the overall ecosystem architecture. For detailed information about specific subsystems, see:
- Evaluation system: [Evaluation System](#3)
- Data collection: [Data Collection System](#5)
- Dataset preparation: [Dataset Preparation](#6)
- Versioning and environment management: [Versioning System](#4)

---

## Purpose and Scope

SWE-bench is a benchmark for evaluating large language models on real-world software engineering tasks extracted from GitHub repositories. The benchmark infrastructure consists of three main components: a **data collection pipeline** that extracts task instances from GitHub, a **Docker-based evaluation harness** that tests model-generated patches, and a **versioning system** that manages environment specifications across repositories and programming languages.

The system has recently expanded to include **multi-language support** (Python, JavaScript, Java, Go, Rust, Ruby, PHP, and C) and **multimodal capabilities** (tasks involving visual UI elements).

**Sources:** [README.md:41-44](), [docs/index.md:7](), [docs/faq.md:17]()

---

## What is SWE-bench

SWE-bench transforms real GitHub pull requests into evaluation tasks. Each task consists of:
- A **codebase** at a specific commit
- An **issue** describing a problem or feature request
- A **gold patch** that resolves the issue
- **Test cases** that verify the resolution

A language model is given the codebase and issue, then tasked with generating a patch that passes the test suite. The model succeeds if its patch makes failing tests pass without breaking previously passing tests.

**Sources:** [README.md:42-44](), [docs/faq.md:5-7](), [docs/guides/datasets.md:43-61]()

---

## Key Concepts

### Task Instance

A task instance is represented by the `SWEbenchInstance` typed dictionary and contains:
- `instance_id`: Unique identifier (format: `owner_name__repo_name-issue_number`)
- `repo`: GitHub repository name
- `base_commit`: Repository commit before the fix
- `problem_statement`: The issue description
- `test_patch`: Changes to test files
- `patch`: The gold solution patch
- `version`: Repository version at the time of the issue
- `FAIL_TO_PASS`: List of tests that fail before the patch and pass after
- `PASS_TO_PASS`: List of tests that pass both before and after the patch

**Sources:** [swebench/__init__.py:7-12](), [docs/guides/datasets.md:43-61]()

### Patches and Resolution

Models generate patches in unified diff format. The evaluation harness applies the patch and runs tests to determine the **resolution status**:

- `FULL`: All `FAIL_TO_PASS` tests pass and all `PASS_TO_PASS` tests remain passing.
- `PARTIAL`: Some but not all `FAIL_TO_PASS` tests pass, with all `PASS_TO_PASS` tests passing.
- `NO`: Failed to meet resolution criteria.

The `ResolvedStatus` enum and resolution logic are defined in `swebench/harness/grading.py`.

**Sources:** [swebench/__init__.py:32-40](), [docs/faq.md:28-40]()

---

## System Architecture Overview

**System Architecture Diagram**: The diagram below shows the complete data flow through SWE-bench, from GitHub data collection to evaluation results. Module names, function names, and file paths correspond directly to code entities in the repository.

```mermaid
graph TB
    subgraph External["External Data Sources"]
        GH["GitHub API<br/>Pull Requests & Issues"]
        HF["Hugging Face Hub<br/>princeton-nlp/SWE-bench"]
    end
    
    subgraph Collect["swebench.collect"]
        Repo["Repo class<br/>print_pulls.py"]
        BuildDS["build_dataset()<br/>build_dataset.py"]
        Pipeline["get_tasks_pipeline()<br/>get_tasks_pipeline.py"]
    end
    
    subgraph Data["Dataset Artifacts"]
        JSONL["*.jsonl files<br/>Task instances"]
        TextDS["create_text_dataset.py<br/>Training data"]
        BM25["bm25_retrieval.py<br/>RAG context"]
    end
    
    subgraph Harness["swebench.harness"]
        Main["main()<br/>run_evaluation.py"]
        TestSpec["TestSpec class<br/>test_spec.py"]
        DockerBuild["build_instance_images()<br/>docker_build.py"]
        RunInst["run_instance()<br/>run_evaluation.py"]
        Grade["get_eval_report()<br/>grading.py"]
        Modal["run_evaluation_modal_entrypoint.py<br/>Cloud Execution"]
    end
    
    subgraph Versioning["swebench.versioning"]
        VerMap["MAP_REPO_VERSION_TO_SPECS<br/>constants.py"]
        GetVer["get_version()<br/>get_versions.py"]
    end
    
    subgraph Inference["swebench.inference"]
        RunLlama["run_llama.py<br/>Model generation"]
        RunAPI["run_api.py<br/>OpenAI/Anthropic"]
    end
    
    subgraph Output["Results"]
        Reports["results.json<br/>instance_results.jsonl"]
        LB["swebench.com<br/>Leaderboard"]
    end
    
    GH --> Repo
    Repo --> BuildDS
    Pipeline --> BuildDS
    BuildDS --> JSONL
    
    JSONL --> TextDS
    JSONL --> BM25
    JSONL --> HF
    
    HF --> Main
    HF --> RunLlama
    HF --> RunAPI
    RunLlama --> Main
    RunAPI --> Main
    
    Main --> TestSpec
    VerMap --> TestSpec
    GetVer --> TestSpec
    TestSpec --> DockerBuild
    DockerBuild --> RunInst
    RunInst --> Grade
    RunInst --> Modal
    
    Grade --> Reports
    Reports --> LB
```

**Sources:** [swebench/__init__.py:1-69](), [README.md:78-119](), [docs/index.md:37-53]()

---

## Core Modules and Entry Points

**Module API Mapping**: This diagram maps the public API in `swebench/__init__.py` to the underlying implementation modules.

```mermaid
graph LR
    subgraph API["swebench.__init__.py<br/>Lines 1-69"]
        CollectAPI["build_dataset<br/>get_tasks_pipeline<br/>print_pulls"]
        HarnessAPI["run_evaluation<br/>build_image<br/>build_instance_images"]
        GradingAPI["compute_fail_to_pass<br/>get_eval_report<br/>get_resolution_status"]
        VersionAPI["get_version<br/>get_versions_from_build"]
        Constants["MAP_REPO_VERSION_TO_SPECS<br/>MAP_REPO_TO_PARSER"]
    end
    
    subgraph Collect["swebench/collect/"]
        PrintPulls["print_pulls.py<br/>main(), Repo class"]
        BuildDataset["build_dataset.py<br/>main()"]
        Pipeline["get_tasks_pipeline.py<br/>main()"]
    end
    
    subgraph Harness["swebench/harness/"]
        RunEval["run_evaluation.py<br/>main()"]
        DockerBuild["docker_build.py<br/>build_image()"]
        Grading["grading.py<br/>TestStatus enum"]
        LogParsers["log_parsers.py<br/>MAP_REPO_TO_PARSER"]
    end
    
    subgraph Version["swebench/versioning/"]
        GetVer["get_versions.py<br/>get_version()"]
    end
    
    CollectAPI --> PrintPulls
    CollectAPI --> BuildDataset
    CollectAPI --> Pipeline
    HarnessAPI --> RunEval
    HarnessAPI --> DockerBuild
    GradingAPI --> Grading
    VersionAPI --> GetVer
```

### Primary Entry Points

| Command | Function | Module | Purpose |
|---------|----------|--------|---------|
| `python -m swebench.harness.run_evaluation` | `main()` | [swebench/harness/run_evaluation.py:160-313]() | Evaluate model predictions |
| `python -m swebench.collect.build_dataset` | `main()` | [swebench/collect/build_dataset.py:236-281]() | Create task instances from PRs |
| `python -m swebench.inference.run_llama` | `main()` | [swebench/inference/run_llama.py:175-260]() | Run inference with local Llama models |

**Sources:** [swebench/__init__.py:1-69](), [README.md:67-89]()

---

## Dataset Variants

SWE-bench provides multiple variants hosted on HuggingFace Hub:

| Dataset | Size | Purpose |
|---------|------|---------|
| **SWE-bench** | 2,294 instances | Full benchmark |
| **SWE-bench Lite** | 534 instances | Smaller subset for faster iteration |
| **SWE-bench Verified** | 500 instances | Expert-verified solvable problems |
| **SWE-bench Multimodal** | 100 dev / 500 test | Tasks involving UI/visual elements |
| **SWE-bench Multilingual** | 300 instances | 9 languages, 42 repositories |

**Sources:** [docs/guides/datasets.md:7-16](), [docs/faq.md:9-18]()

---

## Evaluation Workflow

**Evaluation Pipeline Diagram**: This diagram shows the complete evaluation flow with actual function and constant names.

```mermaid
graph TB
    Input["Predictions JSONL<br/>instance_id + model_patch"]
    
    LoadDataset["load_swebench_dataset()<br/>utils.py"]
    
    MakeSpec["make_test_spec()<br/>test_spec.py<br/>Uses MAP_REPO_VERSION_TO_SPECS"]
    
    BuildBase["build_base_images()<br/>docker_build.py"]
    
    BuildEnv["build_env_images()<br/>docker_build.py<br/>setup_env_script"]
    
    BuildInst["build_instance_image()<br/>docker_build.py<br/>install_repo_script"]
    
    RunInst["run_instance()<br/>run_evaluation.py"]
    
    ExecTests["exec_run_with_timeout()<br/>docker_utils.py"]
    
    ParseLogs["MAP_REPO_TO_PARSER[repo]<br/>log_parsers.py"]
    
    Grade["get_eval_report()<br/>grading.py"]
    
    Report["make_run_report()<br/>reporting.py"]
    
    Input --> MakeSpec
    LoadDataset --> MakeSpec
    MakeSpec --> BuildBase
    BuildBase --> BuildEnv
    BuildEnv --> BuildInst
    BuildInst --> RunInst
    RunInst --> ExecTests
    ExecTests --> ParseLogs
    ParseLogs --> Grade
    Grade --> Report
```

### Core Function Call Chain

The evaluation orchestration follows this hierarchy:
1. `run_evaluation.py:main()` calls `run_instances()`.
2. `run_instances()` uses `utils.py:run_threadpool()` to parallelize `run_instance()`.
3. `run_instance()` performs:
   - `test_spec.py:make_test_spec()`: Generates execution scripts.
   - `docker_build.py:build_instance_image()`: Prepares the container.
   - `docker_utils.py:exec_run_with_timeout()`: Runs tests inside the container.
   - `grading.py:get_eval_report()`: Parses logs and determines success.

**Sources:** [swebench/harness/run_evaluation.py:160-313](), [swebench/harness/docker_build.py:141-182](), [swebench/harness/grading.py:175-236]()

---

## Docker Infrastructure

**Docker Image Hierarchy**: The three-tier system optimizes build times.

```mermaid
graph TB
    subgraph Base["Base Images<br/>sweb.base.{language}"]
        BaseImg["OS + Language Runtime"]
        BaseKey["base_image_key()"]
    end
    
    subgraph Env["Environment Images<br/>sweb.env.{hash}"]
        EnvImg["+ Dependencies Installed"]
        EnvKey["env_image_key()"]
    end
    
    subgraph Instance["Instance Images<br/>sweb.eval.{instance_id}"]
        InstImg["+ Cloned Repo<br/>+ Applied Patch"]
        InstKey["instance_image_key()"]
    end
    
    BaseImg --> EnvImg
    EnvImg --> InstImg
```

### Multi-Language Support
The system supports multiple languages by dispatching to language-specific Dockerfiles and test script generators:
- **Python**: Uses `conda` or `pip` environments.
- **JavaScript**: Uses `npm` or `yarn`.
- **Java**: Uses `maven` or `gradle`.
- **Rust**: Uses `cargo` (including `Cargo.lock` fixtures).
- **Go/C/Ruby/PHP**: Uses standard build tools and framework-specific log parsers.

**Sources:** [CHANGELOG.md:51](), [docs/faq.md:17](), [docs/guides/datasets.md:15]()

---

## Related Projects

SWE-bench is part of a larger ecosystem of tools:

- **SWE-agent**: State-of-the-art agent for solving SWE-bench tasks.
- **SWE-smith**: Toolkit for creating execution environments and task instances at scale.
- **SWE-rex**: Runtime execution framework.
- **sb-cli**: Cloud-based evaluation tool for submitting to the private test split.

**Sources:** [README.md:34-38](), [docs/index.md:9-31](), [docs/reference/versioning.md:3-12]()

---

# Page: System Architecture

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

# Page: Evaluation System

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

# Page: Evaluation Harness Core

# Evaluation Harness Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [swebench/harness/docker_build.py](swebench/harness/docker_build.py)
- [swebench/harness/docker_utils.py](swebench/harness/docker_utils.py)
- [swebench/harness/prepare_images.py](swebench/harness/prepare_images.py)
- [swebench/harness/run_evaluation.py](swebench/harness/run_evaluation.py)
- [swebench/harness/test_spec/python.py](swebench/harness/test_spec/python.py)
- [swebench/harness/utils.py](swebench/harness/utils.py)
- [tests/test_harness_utils.py](tests/test_harness_utils.py)

</details>



The `run_evaluation.py` module is the main orchestrator for local evaluation in SWE-bench. It coordinates the complete evaluation pipeline: loading datasets and predictions, building Docker images, executing tests in parallel, and generating reports. This page documents the core orchestration logic, parallel execution model, and instance processing workflow.

For Docker image building details, see [Docker Infrastructure](3.2). For test specifications, see [Test Specifications](3.3). For grading logic, see [Grading and Resolution](3.4). For cloud execution with Modal, see [Cloud Execution with Modal](3.7).

## Overview

The evaluation harness executes model predictions against task instances in isolated Docker containers. The core workflow:

1.  **Load** dataset instances and model predictions.
2.  **Filter** instances to run (excluding completed, empty patches).
3.  **Build** Docker environment images for unique repository versions.
4.  **Execute** tests in parallel using a threadpool.
5.  **Collect** results and generate aggregated reports.

### System Entry Point

```mermaid
flowchart TB
    CLI["Command Line\npython -m swebench.harness.run_evaluation"] --> main["main()"]
    
    main --> validate["Validate inputs\nrun_id, dataset_name, predictions_path"]
    validate --> get_preds["get_predictions_from_file()"]
    validate --> load_ds["load_swebench_dataset()"]
    
    get_preds --> filter["get_dataset_from_preds()"]
    load_ds --> filter
    
    filter --> modal_check{"modal flag?"}
    modal_check -->|true| validate_modal["validate_modal_credentials()"]
    validate_modal --> run_modal["run_instances_modal()"]
    
    modal_check -->|false| resource_limit["Set resource.RLIMIT_NOFILE"]
    resource_limit --> docker_client["docker.from_env()"]
    docker_client --> build_env["build_env_images()"]
    build_env --> run_local["run_instances()"]
    
    run_local --> clean["clean_images()"]
    run_modal --> clean
    clean --> report["make_run_report()"]
```

The `main()` function at [swebench/harness/run_evaluation.py:474-577]() orchestrates the entire evaluation flow, handling both local Docker execution and Modal cloud execution paths.

**Sources:**
- [swebench/harness/run_evaluation.py:474-577]()
- [swebench/harness/run_evaluation.py:580-677]()

## Dataset Preparation

Before running evaluations, the harness filters the dataset to identify which instances need to be evaluated.

### Dataset Loading and Filtering Flow

```mermaid
flowchart TB
    main["main()"] --> get_preds["get_predictions_from_file()"]
    main --> load_full["load_swebench_dataset()\nFull dataset"]
    
    get_preds --> validate_format["Validate prediction format\nKEY_INSTANCE_ID must exist"]
    validate_format --> pred_dict["predictions: dict[instance_id → pred]"]
    
    pred_dict --> filter_func["get_dataset_from_preds()"]
    load_full --> filter_func
    
    subgraph "Filtering Logic"
        filter_func --> check_ids["Validate prediction IDs in dataset"]
        check_ids --> rewrite_check{"rewrite_reports?"}
        
        rewrite_check -->|true| find_outputs["Find instances with\nexisting test_output.txt"]
        find_outputs --> output_filtered["Filtered dataset"]
        
        rewrite_check -->|false| check_completed["Check for existing report.json"]
        check_completed --> exclude_completed["Exclude completed\nif exclude_completed=True"]
        exclude_completed --> filter_empty["Filter empty/null patches"]
        filter_empty --> final_dataset["Final dataset to run"]
    end
    
    output_filtered --> return["Return filtered instances"]
    final_dataset --> return
```

**Key Functions:**

*   `get_predictions_from_file()` at [swebench/harness/utils.py:41-77]() loads predictions from JSON/JSONL or uses gold patches when `predictions_path="gold"`.
*   `get_dataset_from_preds()` at [swebench/harness/run_evaluation.py:374-471]() filters instances based on:
    *   **Prediction availability**: Only instances with predictions.
    *   **Completion status**: Skips instances with existing `report.json` (unless `rewrite_reports=True`).
    *   **Empty patches**: Excludes predictions with `None` or `""` patches.
    *   **Report rewrite mode**: Only returns instances with existing `test_output.txt`.

The function validates that all prediction IDs exist in the dataset, raising `ValueError` if mismatches are found.

**Sources:**
- [swebench/harness/run_evaluation.py:374-471]()
- [swebench/harness/utils.py:41-77]()
- [swebench/harness/utils.py:133-177]()

## Parallel Execution Model

The `run_instances()` function at [swebench/harness/run_evaluation.py:276-372]() orchestrates parallel evaluation using a threadpool-based architecture.

### Threadpool Execution Architecture

```mermaid
flowchart TB
    run_instances["run_instances()"] --> make_specs["Create TestSpec objects\nfor each instance"]
    make_specs --> check_images["Check existing instance images"]
    check_images --> build_payloads["Build payloads list\n(test_spec, pred, rm_image, ...)"]
    
    build_payloads --> progress["Initialize tqdm progress bar\nstats = {✓: 0, ✖: 0, error: 0}"]
    progress --> threadpool["run_threadpool()\nmax_workers threads"]
    
    subgraph "Threadpool with Progress Tracking"
        threadpool --> wrapper["run_evaluation_with_progress()"]
        wrapper --> run_inst["run_instance()"]
        run_inst --> result["result dict\n{completed, resolved}"]
        result --> update_stats["Update stats with lock\nIncrement ✓/✖/error"]
        update_stats --> update_bar["pbar.update()"]
    end
    
    update_bar --> next{"More instances?"}
    next -->|yes| wrapper
    next -->|no| complete["All instances complete"]
```

**Parallel Execution Details:**

The `run_instances()` function:
1.  Creates `TestSpec` objects for each instance via `make_test_spec()` (see [Test Specifications](3.3)).
2.  Checks for existing Docker images to determine if rebuild is needed.
3.  Builds a list of payloads containing `(test_spec, prediction, rm_image, force_rebuild, client, run_id, timeout, rewrite_reports)`.
4.  Executes payloads in parallel using `run_threadpool()` from [swebench/harness/utils.py:80-108]().

**Progress Tracking:**

A wrapper function `run_evaluation_with_progress()` at [swebench/harness/run_evaluation.py:356-368]() wraps each `run_instance()` call to:
*   Track completion statistics (✓ for resolved, ✖ for unresolved, error for failures).
*   Update progress bar using `threading.Lock()` for thread-safe updates.
*   Display real-time progress with `tqdm`.

**Threadpool Implementation:**

The `run_threadpool()` utility at [swebench/harness/utils.py:80-108]() uses `ThreadPoolExecutor`:
*   Submits tasks to worker threads.
*   Uses `as_completed()` to process results as they finish.
*   Returns `(succeeded, failed)` tuples for reporting.
*   Handles exceptions gracefully, logging failures without crashing the entire run.

**Sources:**
- [swebench/harness/run_evaluation.py:276-372]()
- [swebench/harness/utils.py:80-108]()
- [swebench/harness/test_spec/test_spec.py:1-100]()

## Single Instance Execution

The `run_instance()` function at [swebench/harness/run_evaluation.py:71-273]() handles the complete evaluation workflow for a single task instance.

### Instance Execution Workflow

```mermaid
flowchart TB
    run_instance["run_instance(test_spec, pred, ...)"] --> setup_dirs["Setup log directory\nRUN_EVALUATION_LOG_DIR/run_id/model/instance_id"]
    
    setup_dirs --> check_report{"report.json exists?"}
    check_report -->|yes| return_cached["Return cached result\n{completed: True, resolved: ...}"]
    
    check_report -->|no| setup_log["setup_logger()\nLog to instance.log"]
    setup_log --> build["build_container()\nSee Docker Infrastructure (3.2)"]
    
    build --> start["container.start()"]
    start --> write_patch["Write patch.diff\ncopy_to_container()"]
    
    write_patch --> apply["Apply patch\nTry GIT_APPLY_CMDS in sequence"]
    apply --> applied_check{"Patch applied?"}
    applied_check -->|no| raise_error["Raise EvaluationError\nAPPLY_PATCH_FAIL"]
    
    applied_check -->|yes| git_before["git diff before\nRecord baseline state"]
    git_before --> write_eval["Write eval.sh\ncopy_to_container(/eval.sh)"]
    
    write_eval --> exec["exec_run_with_timeout()\nRun /bin/bash /eval.sh"]
    exec --> timed_out{"Timed out?"}
    timed_out -->|yes| timeout_error["Raise EvaluationError\nTimeout after N seconds"]
    
    timed_out -->|no| write_output["Write test_output.txt"]
    write_output --> git_after["git diff after\nCheck for changes"]
    git_after --> grade["get_eval_report()\nParse test results"]
    
    grade --> write_report["Write report.json\n{instance_id: {resolved: ...}}"]
    write_report --> cleanup["cleanup_container()"]
    cleanup --> rm_check{"rm_image?"}
    rm_check -->|yes| rm_img["remove_image()"]
    rm_check -->|no| close["close_logger()"]
    rm_img --> close
    
    close --> return_result["Return result\n{completed, resolved}"]
    
    raise_error --> cleanup
    timeout_error --> cleanup
```

**Execution Phases:**

1.  **Setup Phase** ([lines 94-144]()):
    *   Create log directory structure: `RUN_EVALUATION_LOG_DIR/run_id/model_name/instance_id/`.
    *   Check for existing `report.json` to skip completed instances.
    *   Create symlink to image build directory.
    *   Initialize logger.
2.  **Container Preparation** ([lines 146-186]()):
    *   Call `build_container()` to ensure instance image exists (see [Docker Infrastructure](3.2)).
    *   Start container with `container.start()`.
    *   Copy `patch.diff` to container using `copy_to_container()`.
    *   Attempt patch application using `GIT_APPLY_CMDS` fallback strategy (see Patch Application section).
3.  **Test Execution** ([lines 188-220]()):
    *   Record git diff before running tests.
    *   Copy `eval.sh` script to container.
    *   Execute tests with `exec_run_with_timeout()` at [swebench/harness/docker_utils.py:175-217]().
    *   Write test output to `test_output.txt`.
    *   Handle timeout errors.
4.  **Result Processing** ([lines 222-252]()):
    *   Record git diff after tests.
    *   Call `get_eval_report()` to parse test results (see [Grading and Resolution](3.4)).
    *   Write structured `report.json` with resolution status.
5.  **Cleanup** ([lines 264-273]()):
    *   Stop and remove container via `cleanup_container()`.
    *   Optionally remove instance image.
    *   Close logger to prevent file handle leaks.

**Sources:**
- [swebench/harness/run_evaluation.py:71-273]()
- [swebench/harness/docker_utils.py:18-51]()
- [swebench/harness/docker_utils.py:175-217]()
- [swebench/harness/docker_build.py:470-532]()

## Patch Application Strategy

The harness attempts to apply model-generated patches using a three-tiered fallback strategy defined in `GIT_APPLY_CMDS` at [swebench/harness/run_evaluation.py:64-68]().

### Patch Application Fallback Sequence

```mermaid
flowchart TB
    copy["copy_to_container(patch.diff, DOCKER_PATCH)"] --> try1["Attempt 1: git apply --verbose"]
    
    try1 --> check1{"exit_code == 0?"}
    check1 -->|yes| success1["Log APPLY_PATCH_PASS\napplied_patch = True"]
    
    check1 -->|no| log1["Log failure message"]
    log1 --> try2["Attempt 2: git apply --verbose --reject"]
    
    try2 --> check2{"exit_code == 0?"}
    check2 -->|yes| success2["Log APPLY_PATCH_PASS\napplied_patch = True"]
    
    check2 -->|no| log2["Log failure message"]
    log2 --> try3["Attempt 3: patch --batch --fuzz=5 -p1 -i"]
    
    try3 --> check3{"exit_code == 0?"}
    check3 -->|yes| success3["Log APPLY_PATCH_PASS\napplied_patch = True"]
    
    check3 -->|no| log3["Log APPLY_PATCH_FAIL"]
    log3 --> raise["Raise EvaluationError\nInclude patch failure output"]
    
    success1 --> continue["Continue execution"]
    success2 --> continue
    success3 --> continue
```

**Fallback Commands:**

The `GIT_APPLY_CMDS` list at [swebench/harness/run_evaluation.py:64-68]() defines three patch application strategies:

1.  **`git apply --verbose`**: Standard git patch application.
2.  **`git apply --verbose --reject`**: Applies hunks that succeed, creates `.rej` files for failures.
3.  **`patch --batch --fuzz=5 -p1 -i`**: Uses GNU patch with fuzzy matching (5-line tolerance).

**Implementation Details:**

The patch application loop at [swebench/harness/run_evaluation.py:167-186]():
*   Executes each command in sequence via `container.exec_run()`.
*   Checks `exit_code == 0` to determine success.
*   Logs output from each attempt using `APPLY_PATCH_PASS` or `APPLY_PATCH_FAIL` constants.
*   Breaks on first successful application.
*   Raises `EvaluationError` if all three attempts fail.

The patch file is written to `DOCKER_PATCH` location in the container, typically `/patch.diff`, and applied in `DOCKER_WORKDIR` as the `DOCKER_USER` (see [swebench/harness/constants.py]()).

**Sources:**
- [swebench/harness/run_evaluation.py:64-68]()
- [swebench/harness/run_evaluation.py:158-186]()
- [swebench/harness/constants.py:16-21]()

## Error Handling

The `run_instance()` function implements comprehensive error handling using a try-except-finally pattern at [swebench/harness/run_evaluation.py:150-273]().

### Exception Handling Flow

```mermaid
flowchart TB
    try_block["try block\nExecute evaluation workflow"] --> exception{"Exception raised?"}
    
    exception -->|EvaluationError| log_eval["Log error message\ntraceback to instance.log"]
    exception -->|BuildImageError| log_build["Log error message\ntraceback to instance.log"]
    exception -->|General Exception| log_general["Log full traceback\ninclude logger path in error"]
    
    exception -->|none| success["eval_completed = True\nreport contains results"]
    
    log_eval --> print_error["print(e)"]
    log_build --> print_error
    log_general --> error_msg["Construct error message\nwith instance_id and log path"]
    error_msg --> logger_error["logger.error(error_msg)"]
    
    print_error --> finally_block["finally block"]
    logger_error --> finally_block
    success --> finally_block
    
    subgraph "finally block (always executes)"
        finally_block --> cleanup["cleanup_container(client, container, logger)"]
        cleanup --> rm_check{"rm_image flag?"}
        rm_check -->|yes| remove["remove_image(client, instance_image_key, logger)"]
        rm_check -->|no| close["close_logger(logger)"]
        remove --> close
        close --> return_dict["return dict\n{completed: eval_completed, resolved: ...}"]
    end
```

**Exception Types:**

1.  **`EvaluationError`** ([swebench/harness/utils.py:25-38]()):
    *   Raised for patch application failures.
    *   Raised for test execution timeouts.
    *   Contains `instance_id`, error message, and logger reference.
    *   Logged with traceback to `instance.log`.
2.  **`BuildImageError`** ([swebench/harness/docker_build.py:27-39]()):
    *   Raised when Docker image building fails.
    *   Contains `image_name`, error message, and log path.
    *   Provides detailed build logs for debugging.
3.  **General `Exception`**:
    *   Catches unexpected errors during evaluation.
    *   Logs full traceback with context.
    *   Includes logger file path in error message.

**Resource Cleanup (finally block):**

The finally block at [swebench/harness/run_evaluation.py:264-273]() ensures cleanup always occurs:

1.  **Container cleanup**: `cleanup_container()` at [swebench/harness/docker_utils.py:100-172]().
    *   Attempts graceful `container.stop(timeout=15)`.
    *   Falls back to force kill via PID if stop fails.
    *   Removes container with `container.remove(force=True)`.
2.  **Image cleanup**: `remove_image()` at [swebench/harness/docker_utils.py:63-97]().
    *   Only executes if `rm_image` flag is True.
3.  **Logger cleanup**: `close_logger()` at [swebench/harness/docker_build.py:69-73]().
    *   Closes all file handlers.
    *   Prevents file descriptor leaks.

**Sources:**
- [swebench/harness/run_evaluation.py:150-273]()
- [swebench/harness/utils.py:25-38]()
- [swebench/harness/docker_build.py:27-39]()
- [swebench/harness/docker_utils.py:100-172]()
- [swebench/harness/docker_build.py:69-73]()

## Pre-building Images

The `prepare_images.py` script allows for pre-building Docker images before starting a full evaluation run. This is useful for populating the Docker cache or verifying environment setups.

### Image Preparation Flow

```mermaid
flowchart TB
    main["main()"] --> load_ds["load_swebench_dataset()"]
    main --> filter["filter_dataset_to_build()"]
    
    subgraph "Filtering for Build"
        filter --> list_imgs["list_images(client)"]
        list_imgs --> loop["Loop through dataset instances"]
        loop --> make_spec["make_test_spec()"]
        make_spec --> check_exists{"Image exists?"}
        check_exists -->|no| add["Add to build list"]
        check_exists -->|yes| force{"force_rebuild?"}
        force -->|yes| add
        force -->|no| skip["Skip instance"]
    end
    
    add --> build_call["build_instance_images()"]
    build_call --> threadpool["run_threadpool()"]
    threadpool --> build_func["build_instance_image()"]
```

The script at [swebench/harness/prepare_images.py:65-111]() manages:
*   Setting resource limits for file descriptors.
*   Filtering the dataset to only include instances whose images are missing (or all if `force_rebuild` is True).
*   Invoking `build_instance_images()` from [swebench/harness/docker_build.py:341-395]() for parallel image construction.

**Sources:**
- [swebench/harness/prepare_images.py:13-62]()
- [swebench/harness/prepare_images.py:65-111]()
- [swebench/harness/docker_build.py:341-395]()

## Execution Modes

The `main()` function supports two execution modes controlled by the `--modal` flag.

### Local vs. Modal Execution

```mermaid
flowchart TB
    main["main()"] --> modal_flag{"modal flag?"}
    
    subgraph "Modal Cloud Execution"
        modal_flag -->|true| validate_creds["validate_modal_credentials()"]
        validate_creds --> run_modal["run_instances_modal()"]
        run_modal --> modal_note["See Cloud Execution with Modal (3.7)\nfor detailed documentation"]
    end
    
    subgraph "Local Docker Execution"
        modal_flag -->|false| set_limit["resource.setrlimit()\nRLIMIT_NOFILE = open_file_limit"]
        set_limit --> docker_client["client = docker.from_env()"]
        docker_client --> list_imgs["existing_images = list_images(client)"]
        list_imgs --> build_env["build_env_images()\nSee Docker Infrastructure (3.2)"]
        build_env --> run_local["run_instances()"]
        run_local --> clean_imgs["clean_images(client, existing_images, ...)"]
    end
    
    modal_note --> report["make_run_report()"]
    clean_imgs --> report
```

**Local Execution** (default, `--modal false`):
*   Uses native Docker client via `docker.from_env()` at [swebench/harness/run_evaluation.py:535]().
*   Increases file descriptor limit with `resource.setrlimit()` for parallel containers.
*   Builds environment images before running instances.
*   Cleans up images based on `cache_level` and `clean` flags.

**Modal Cloud Execution** (`--modal true`):
*   Validates Modal credentials via `validate_modal_credentials()` at [swebench/harness/run_evaluation.py:528]().
*   Offloads execution to Modal cloud platform.
*   Uses `run_instances_modal()` from `swebench.harness.modal_eval`.

**Sources:**
- [swebench/harness/run_evaluation.py:523-577]()
- [swebench/harness/run_evaluation.py:50-52]()
- [swebench/harness/docker_utils.py:33-40]()

---

# Page: Docker Infrastructure

# Docker Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/docker_setup.md](docs/guides/docker_setup.md)
- [swebench/harness/docker_build.py](swebench/harness/docker_build.py)
- [swebench/harness/docker_utils.py](swebench/harness/docker_utils.py)
- [swebench/harness/dockerfiles/__init__.py](swebench/harness/dockerfiles/__init__.py)
- [swebench/harness/dockerfiles/go.py](swebench/harness/dockerfiles/go.py)
- [swebench/harness/dockerfiles/java.py](swebench/harness/dockerfiles/java.py)
- [swebench/harness/dockerfiles/javascript.py](swebench/harness/dockerfiles/javascript.py)
- [swebench/harness/dockerfiles/php.py](swebench/harness/dockerfiles/php.py)
- [swebench/harness/dockerfiles/python.py](swebench/harness/dockerfiles/python.py)
- [swebench/harness/dockerfiles/ruby.py](swebench/harness/dockerfiles/ruby.py)
- [swebench/harness/dockerfiles/rust.py](swebench/harness/dockerfiles/rust.py)
- [swebench/harness/prepare_images.py](swebench/harness/prepare_images.py)
- [swebench/harness/remove_containers.py](swebench/harness/remove_containers.py)
- [swebench/harness/run_evaluation.py](swebench/harness/run_evaluation.py)
- [swebench/harness/test_spec/test_spec.py](swebench/harness/test_spec/test_spec.py)

</details>



The Docker Infrastructure provides containerized execution environments for evaluating LLM-generated patches against software engineering tasks. This system ensures consistent, reproducible results by isolating each evaluation instance within a tiered image hierarchy.

## Docker Architecture Overview

The SWE-bench evaluation system uses a three-tier Docker image hierarchy to manage OS dependencies, project environments, and instance-specific code.

### Image Hierarchy

Title: Three-Tier Docker Image Hierarchy
```mermaid
graph TD
    subgraph "Base Images (Tier 1)"
        BASE_PY["sweb.base.py.{arch}"]
        BASE_JS["sweb.base.js.{arch}"]  
        BASE_JAVA["sweb.base.java.{arch}"]
        BASE_OTHER["sweb.base.{lang}.{arch}"]
    end
    
    subgraph "Environment Images (Tier 2)"
        ENV_PY["sweb.env.py.{arch}.{hash}"]
        ENV_JS["sweb.env.js.{arch}.{hash}"]
        ENV_JAVA["sweb.env.java.{arch}.{hash}"]
        ENV_OTHER["sweb.env.{lang}.{arch}.{hash}"]
    end
    
    subgraph "Instance Images (Tier 3)"
        INST_1["sweb.eval.{arch}.{instance_id}"]
        INST_2["sweb.eval.{arch}.{instance_id}"]
        INST_3["sweb.eval.{arch}.{instance_id}"]
        INST_N["sweb.eval.{arch}.{instance_id}"]
    end
    
    BASE_PY --> ENV_PY
    BASE_JS --> ENV_JS
    BASE_JAVA --> ENV_JAVA
    BASE_OTHER --> ENV_OTHER
    
    ENV_PY --> INST_1
    ENV_JS --> INST_2
    ENV_JAVA --> INST_3
    ENV_OTHER --> INST_N
```
Sources: [swebench/harness/test_spec/test_spec.py:72-143](), [docs/guides/docker_setup.md:64-70]()

### Image Layer Responsibilities

The `TestSpec` dataclass defines the properties used to generate these images:

| Layer | Purpose | Code Entity / Key | Rebuild Logic |
|-------|---------|-------------------|---------------|
| **Base** | Language runtime & OS | `TestSpec.base_image_key` | Changes in `docker_specs` [swebench/harness/test_spec/test_spec.py:72-87]() |
| **Environment** | Project dependencies | `TestSpec.env_image_key` | Hash of `env_script_list` [swebench/harness/test_spec/test_spec.py:90-104]() |
| **Instance** | Repository & Tests | `TestSpec.instance_image_key` | Per `instance_id` [swebench/harness/test_spec/test_spec.py:107-111]() |

Sources: [swebench/harness/test_spec/test_spec.py:28-48](), [swebench/harness/test_spec/test_spec.py:72-143]()

## Image Building Process

The build process is managed by `docker_build.py` and orchestrated for datasets via `prepare_images.py`.

### Build Orchestration Flow

Title: Image Building Data Flow (Code Entity Space)
```mermaid
graph TD
    DATASET["Dataset (SWEbenchInstance list)"] --> PREPARE["prepare_images.py: main()"]
    PREPARE --> FILTER["filter_dataset_to_build()"]
    FILTER --> BUILD_INST["docker_build.py: build_instance_images()"]
    
    subgraph "Build Sequence"
        BUILD_INST --> BUILD_BASE["build_base_images()"]
        BUILD_BASE --> BUILD_ENV["build_env_images()"]
        BUILD_ENV --> BUILD_IMG["build_image()"]
    end
    
    BUILD_IMG --> DOCKER_API["docker-py: client.api.build()"]
    DOCKER_API --> SUCCESS["Image Tagged"]
```
Sources: [swebench/harness/prepare_images.py:65-108](), [swebench/harness/docker_build.py:76-151](), [swebench/harness/docker_build.py:162-211]()

### Caching and Rebuild Strategies
*   **Hash-based Invalidation**: Environment images use a SHA256 hash of the `env_script_list` to detect if a rebuild is necessary [swebench/harness/test_spec/test_spec.py:97-104]().
*   **Force Rebuild**: The `force_rebuild` flag in `build_base_images` and `build_env_images` triggers a `remove_image` call before starting the build [swebench/harness/docker_build.py:194-196]().
*   **Cache Levels**: Users can configure `cache_level` (none, base, env, instance) to manage disk space vs. performance [docs/guides/docker_setup.md:93-101]().

Sources: [swebench/harness/docker_build.py:162-177](), [swebench/harness/test_spec/test_spec.py:90-104](), [docs/guides/docker_setup.md:93-101]()

## Container Lifecycle Management

The `run_evaluation.py` script manages the lifecycle of a container for a specific task instance.

### Execution Flow
1.  **Container Creation**: `build_container` creates and starts a container from the instance image [swebench/harness/run_evaluation.py:152-155]().
2.  **Patch Application**: The model prediction is written to a `patch.diff` and copied to the container using `copy_to_container` [swebench/harness/run_evaluation.py:159-164]().
3.  **Command Execution**: `exec_run_with_timeout` executes the evaluation script within the container, capturing output and handling timeouts [swebench/harness/run_evaluation.py:206-208]().
4.  **Cleanup**: After execution, `cleanup_container` stops and removes the container, using `SIGKILL` if a graceful stop fails [swebench/harness/docker_utils.py:100-159]().

Title: Container Lifecycle (Natural Language to Code)
```mermaid
graph LR
    START["Start Instance"] --> BUILD_C["run_evaluation.py: build_container()"]
    BUILD_C --> COPY_P["docker_utils.py: copy_to_container()"]
    COPY_P --> EXEC_E["docker_utils.py: exec_run_with_timeout()"]
    EXEC_E --> CLEAN["docker_utils.py: cleanup_container()"]
    
    subgraph "Cleanup Logic"
        CLEAN --> STOP["container.stop()"]
        STOP -- "If Failed" --> KILL["os.kill(pid, SIGKILL)"]
        KILL --> RM["container.remove(force=True)"]
    end
```
Sources: [swebench/harness/run_evaluation.py:152-217](), [swebench/harness/docker_utils.py:100-174](), [swebench/harness/docker_utils.py:175-217]()

### Utilities for Cleanup
*   **`clean_images`**: Prunes images based on the specified `cache_level` [swebench/harness/docker_utils.py:32-40]().
*   **`remove_containers.py`**: A standalone utility to manually remove containers associated with specific `instance_ids` [swebench/harness/remove_containers.py:11-37]().

Sources: [swebench/harness/docker_utils.py:32-40](), [swebench/harness/remove_containers.py:1-57]()

## Multi-Language Dockerfiles

The system uses language-specific templates located in `swebench/harness/dockerfiles/`.

### Dockerfile Registry
The `dockerfiles/__init__.py` module acts as a registry for language-specific templates:
*   `get_dockerfile_base`: Formats base templates with architecture and platform info [swebench/harness/dockerfiles/__init__.py:65-80]().
*   `get_dockerfile_env`: Formats environment templates, defaulting to the base template if no specific env template exists for the language [swebench/harness/dockerfiles/__init__.py:83-94]().
*   `get_dockerfile_instance`: Links the instance image to the correct environment image [swebench/harness/dockerfiles/__init__.py:97-100]().

### Supported Language Templates
| Language | Base Template | Instance Template | Key Features |
| :--- | :--- | :--- | :--- |
| **Python** | `_DOCKERFILE_BASE_PY` | `_DOCKERFILE_INSTANCE_PY` | Miniconda, pip, non-root user [swebench/harness/dockerfiles/python.py:1-55]() |
| **JavaScript** | `_DOCKERFILE_BASE_JS` | `_DOCKERFILE_INSTANCE_JS` | NVM, Chrome, pnpm, dbus [swebench/harness/dockerfiles/javascript.py:1-135]() |
| **Java** | `_DOCKERFILE_BASE_JAVA` | `_DOCKERFILE_INSTANCE_JAVA` | Maven, Ant, mvnd [swebench/harness/dockerfiles/java.py:1-33]() |
| **Go** | `_DOCKERFILE_BASE_GO` | `_DOCKERFILE_INSTANCE_GO` | Go toolchain installation [swebench/harness/dockerfiles/go.py:3-63]() |

Sources: [swebench/harness/dockerfiles/__init__.py:37-62](), [swebench/harness/dockerfiles/python.py:1-56](), [swebench/harness/dockerfiles/javascript.py:1-176](), [swebench/harness/dockerfiles/java.py:1-33](), [swebench/harness/dockerfiles/go.py:1-63]()

---

# Page: Test Specifications

# Test Specifications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [swebench/collect/cleanup/remove_envs.py](swebench/collect/cleanup/remove_envs.py)
- [swebench/collect/get_top_pypi.py](swebench/collect/get_top_pypi.py)
- [swebench/collect/make_lite/make_lite.py](swebench/collect/make_lite/make_lite.py)
- [swebench/harness/constants/javascript.py](swebench/harness/constants/javascript.py)
- [swebench/harness/dockerfiles/__init__.py](swebench/harness/dockerfiles/__init__.py)
- [swebench/harness/dockerfiles/javascript.py](swebench/harness/dockerfiles/javascript.py)
- [swebench/harness/dockerfiles/python.py](swebench/harness/dockerfiles/python.py)
- [swebench/harness/test_spec/__init__.py](swebench/harness/test_spec/__init__.py)
- [swebench/harness/test_spec/create_scripts.py](swebench/harness/test_spec/create_scripts.py)
- [swebench/harness/test_spec/javascript.py](swebench/harness/test_spec/javascript.py)
- [swebench/harness/test_spec/python.py](swebench/harness/test_spec/python.py)
- [swebench/harness/test_spec/test_spec.py](swebench/harness/test_spec/test_spec.py)
- [swebench/harness/test_spec/utils.py](swebench/harness/test_spec/utils.py)
- [swebench/harness/utils.py](swebench/harness/utils.py)
- [swebench/versioning/extract_web/get_versions_pydicom.py](swebench/versioning/extract_web/get_versions_pydicom.py)
- [tests/test_harness_utils.py](tests/test_harness_utils.py)

</details>



This page documents the `TestSpec` dataclass, the generation of test specifications from task instances via `make_test_spec`, and the language-dispatching layer in `create_scripts.py`. It covers Python-specific, JavaScript-specific, and common fallback scripts used for the expanded multi-language support (Go, Java, Rust, Ruby, PHP, and C).

## Overview

The test specification system translates raw task instances into executable instructions for Docker containers. It defines how to set up the repository, configure the environment, and execute the tests. The system uses a hierarchical approach where common logic is shared across languages, while specialized handlers manage language-specific nuances like Python's `conda` environments or JavaScript's `npm/yarn` ecosystems.

```mermaid
graph TD
    subgraph "Input Space"
        INST["SWEbenchInstance<br/>(Raw Data)"]
    end

    subgraph "Code Entity Space: swebench/harness/test_spec/"
        MTS["make_test_spec()"]
        TS["TestSpec (Dataclass)"]
        CSL["create_scripts.py<br/>(Dispatch Layer)"]
    end

    subgraph "Language Handlers"
        PY_H["python.py<br/>(Python Logic)"]
        JS_H["javascript.py<br/>(JS Logic)"]
        CM_H["utils.py<br/>(Common/Fallback)"]
    end

    INST --> MTS
    MTS --> TS
    TS --> CSL
    CSL --> PY_H
    CSL --> JS_H
    CSL --> CM_H
```
Sources: [swebench/harness/test_spec/test_spec.py:28-48](), [swebench/harness/test_spec/create_scripts.py:17-54]()

## The TestSpec Dataclass

The `TestSpec` class is the central data structure representing a complete evaluation plan for a single instance. It encapsulates all metadata and shell scripts required to build the three-tier Docker image hierarchy (Base, Environment, Instance).

### Key Attributes
* **Scripts**: `repo_script_list`, `eval_script_list`, and `env_script_list` store the raw bash commands.
* **Image Keys**: Properties like `base_image_key` and `env_image_key` generate unique identifiers based on content hashes of the scripts and Docker specifications [swebench/harness/test_spec/test_spec.py:72-104]().
* **Dockerfiles**: Properties like `base_dockerfile` call into the `swebench.harness.dockerfiles` module to generate the actual Dockerfile strings [swebench/harness/test_spec/test_spec.py:123-144]().

### Script Assembly
The class provides properties to join script lists into valid bash scripts with safety flags (`set -euxo pipefail`):
* `setup_env_script`: Environment setup [swebench/harness/test_spec/test_spec.py:50-54]().
* `eval_script`: Test execution [swebench/harness/test_spec/test_spec.py:57-62]().
* `install_repo_script`: Repository installation [swebench/harness/test_spec/test_spec.py:65-69]().

Sources: [swebench/harness/test_spec/test_spec.py:28-152]()

## Specification Generation Flow

The conversion from a `SWEbenchInstance` to a `TestSpec` is handled by `make_test_spec`. This function performs the following steps:

1. **Lookup Specs**: Retrieves repository-specific configurations from `MAP_REPO_VERSION_TO_SPECS` [swebench/harness/test_spec/test_spec.py:209]().
2. **Dispatch Script Creation**: Calls `make_repo_script_list`, `make_env_script_list`, and `make_eval_script_list` from the `create_scripts.py` layer [swebench/harness/test_spec/test_spec.py:212-216]().
3. **Language Routing**: `create_scripts.py` uses `MAP_REPO_TO_EXT` to decide whether to use Python-specific, JavaScript-specific, or common fallback functions [swebench/harness/test_spec/create_scripts.py:22-53]().

```mermaid
graph LR
    subgraph "Dispatch Logic (create_scripts.py)"
        RE["make_repo_script_list"]
        EN["make_env_script_list"]
        EV["make_eval_script_list"]
    end

    subgraph "Python Handlers"
        PY_RE["make_repo_script_list_py"]
        PY_EN["make_env_script_list_py"]
        PY_EV["make_eval_script_list_py"]
    end

    subgraph "Common Handlers (Go, Java, Rust, etc.)"
        CM_RE["make_repo_script_list_common"]
        CM_EN["make_env_script_list_common"]
        CM_EV["make_eval_script_list_common"]
    end

    RE -- "ext == 'py'" --> PY_RE
    RE -- "else" --> CM_RE
    EV -- "ext == 'js'" --> JS_EV["make_eval_script_list_js"]
    EV -- "ext == 'py'" --> PY_EV
```
Sources: [swebench/harness/test_spec/create_scripts.py:17-54](), [swebench/harness/test_spec/test_spec.py:209-224]()

## Python-Specific Scripts

Python specifications handle complex dependency resolution via `conda` and `pip`.

* **Environment Cleaning**: The functions `clean_environment_yml` and `clean_requirements` perform critical maintenance, such as replacing yanked packages (e.g., `types-pkg_resources` → `types-setuptools`) to ensure environment reproducibility [swebench/harness/test_spec/python.py:55-113](), [swebench/harness/test_spec/python.py:184-206]().
* **Dynamic Retrieval**: Environment files are fetched directly from GitHub based on the instance's `base_commit` or `environment_setup_commit` [swebench/harness/test_spec/python.py:116-134]().
* **Conda Logic**: `make_env_script_list_py` generates commands to create a named conda environment and install dependencies [swebench/harness/test_spec/python.py:308-373]().

Sources: [swebench/harness/test_spec/python.py:25-28](), [swebench/harness/test_spec/python.py:308-373]()

## JavaScript-Specific Scripts

The JavaScript handler manages `npm`, `yarn`, and `pnpm` environments, often requiring specialized browser dependencies for testing.

* **Custom Test Commands**: `make_eval_script_list_js` can override default test commands using `MAP_REPO_TO_TEST_CMDS`. For example, `get_test_cmds_calypso` handles version-specific Jest configurations for the `wp-calypso` repository [swebench/harness/test_spec/javascript.py:14-67]().
* **Image Assets**: Some JS instances require external assets. `get_download_img_commands` generates `curl` commands to fetch these before running tests [swebench/harness/test_spec/javascript.py:71-84]().
* **Docker Variants**: Supports multiple base image variants (e.g., `js_2` for modern Ubuntu/Node versions) via `_variant` flags in `docker_specs` [swebench/harness/dockerfiles/__init__.py:74-76]().

Sources: [swebench/harness/test_spec/javascript.py:88-106](), [swebench/harness/constants/javascript.py:249]()

## Common Fallback Scripts

For languages like Go, Java, Rust, Ruby, PHP, and C, the system uses "common" script generators defined in `swebench/harness/test_spec/utils.py`.

* **`make_repo_script_list_common`**: Standardizes cloning, resetting to `base_commit`, and running the `install` commands defined in the repository's `SPECS` [swebench/harness/test_spec/utils.py]().
* **`make_env_script_list_common`**: Handles system-level package installation via `apt-get` based on the `apt-pkgs` list in the specs [swebench/harness/test_spec/utils.py]().
* **`make_eval_script_list_common`**: A template that applies the test patch, runs the `test_cmd`, and then reverts the test patch to ensure a clean state for subsequent runs [swebench/harness/test_spec/utils.py]().

Sources: [swebench/harness/test_spec/create_scripts.py:10-14](), [swebench/harness/test_spec/test_spec.py:209-211]()

---

# Page: Grading and Resolution

# Grading and Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [swebench/harness/grading.py](swebench/harness/grading.py)
- [swebench/harness/reporting.py](swebench/harness/reporting.py)
- [tests/test_evaluation.py](tests/test_evaluation.py)

</details>



This page documents the grading and resolution system in SWE-bench, which processes test execution outputs to determine whether a model's patch successfully resolves a task instance. The system parses language-specific test logs, categorizes test results, computes success metrics, and assigns resolution status.

For information about test execution and Docker container management, see [3.3. Test Specifications](). For report generation and statistics aggregation, see [3.6. Reporting System]().

## Overview

The grading system operates as a post-processor that transforms raw test execution logs into structured evaluation reports. It consists of four main components:

1.  **Log Parsing**: Extracts test results from diverse test framework outputs using repository-specific parsers.
2.  **Test Categorization**: Classifies tests into `FAIL_TO_PASS` and `PASS_TO_PASS` categories based on the "gold" ground truth.
3.  **Metrics Computation**: Calculates success rates for resolution (F2P) and maintenance (P2P).
4.  **Resolution Determination**: Assigns `FULL`, `PARTIAL`, or `NO` resolution status based on metrics.

### Grading Data Flow

The following diagram bridges the natural language concepts of "Grading" to the code entities in `swebench/harness/grading.py`.

```mermaid
graph TB
    subgraph "Natural Language Space"
        LOG["test_output.txt<br/>Raw Test Logs"]
        SPEC["TestSpec<br/>instance_id, repo, version<br/>FAIL_TO_PASS, PASS_TO_PASS"]
        PRED["Prediction<br/>model_patch"]
    end
    
    subgraph "Code Entity Space (swebench/harness/grading.py)"
        GET_LOGS["get_logs_eval()"]
        SELECT["MAP_REPO_TO_PARSER[repo]"]
        PARSE["log_parser(content, test_spec)"]
        STATUSMAP["status_map: dict[str, str]"]
        
        GET_TESTS_REPORT["get_eval_tests_report()"]
        F2P["FAIL_TO_PASS Tests"]
        P2P["PASS_TO_PASS Tests"]
        CLASSIFY["check_test_case()"]
        REPORT["report: dict"]
        
        RESOLVE_LOGIC["Resolution Computation"]
        CF2P["compute_fail_to_pass()"]
        CP2P["compute_pass_to_pass()"]
        GET_RES["get_resolution_status()"]
    end
    
    subgraph "Output Entities"
        EVAL_REPORT["Evaluation Report<br/>(resolved, tests_status)"]
    end
    
    LOG --> GET_LOGS
    SPEC --> GET_LOGS
    GET_LOGS --> SELECT
    SELECT --> PARSE
    PARSE --> STATUSMAP
    
    STATUSMAP --> GET_TESTS_REPORT
    SPEC --> GET_TESTS_REPORT
    GET_TESTS_REPORT --> F2P
    GET_TESTS_REPORT --> P2P
    
    F2P --> CLASSIFY
    P2P --> CLASSIFY
    CLASSIFY --> REPORT
    
    REPORT --> CF2P
    REPORT --> CP2P
    CF2P --> GET_RES
    CP2P --> GET_RES
    
    GET_RES --> EVAL_REPORT
    PRED --> EVAL_REPORT
```

**Sources**: [swebench/harness/grading.py:39-296](), [swebench/harness/constants.py:3-21]()

## Log Parsing System

### Parser Selection

The system maintains a centralized mapping from repositories to their appropriate log parsers in `MAP_REPO_TO_PARSER`. This registry aggregates parsers from all supported languages (Python, JavaScript, Java, Go, C, Ruby, Rust, PHP).

The `get_logs_eval` function retrieves the appropriate parser based on the repository name [swebench/harness/grading.py:51-53](). The parser is then invoked with the test output content extracted between `START_TEST_OUTPUT` and `END_TEST_OUTPUT` markers [swebench/harness/grading.py:79-82]().

**Fallback Mechanism**: If no results are found within markers (common in Modal environments where output might be redirected), the entire log is parsed as a fallback [swebench/harness/grading.py:86-89]().

### TestStatus Enumeration

All parsers map test results to the `TestStatus` enum values [swebench/harness/grading.py:20]().

| Status | Meaning | Evaluation Logic |
| :--- | :--- | :--- |
| `PASSED` | Test succeeded | Counted as success in `test_passed` [swebench/harness/grading.py:28]() |
| `FAILED` | Test failed assertion | Counted as failure in `test_failed` [swebench/harness/grading.py:33]() |
| `ERROR` | Test encountered runtime error | Counted as failure in `test_failed` [swebench/harness/grading.py:34]() |
| `XFAIL` | Expected failure | Counted as success in `test_passed` [swebench/harness/grading.py:28]() |

**Sources**: [swebench/harness/grading.py:27-36](), [swebench/harness/grading.py:39-92](), [swebench/harness/log_parsers/__init__.py:1-25]()

## Test Categorization and Metrics

### Test Categories

Tests are categorized into four groups based on their behavior relative to the "Gold" results [swebench/harness/grading.py:110-121]():

*   **FAIL_TO_PASS (F2P)**: Tests that were failing in the original instance but should pass after the fix. This is the primary resolution metric.
*   **PASS_TO_PASS (P2P)**: Tests that were already passing and should remain passing (maintenance/regression testing).
*   **FAIL_TO_FAIL (F2F)**: Tests that remain failing (extra credit/not scored).
*   **PASS_TO_FAIL (P2F)**: Tests that transition from passing to failing (not considered).

### Metric Computation Functions

The system provides specialized functions to compute success rates from the report generated by `get_eval_tests_report`.

| Function | Logic | Purpose |
| :--- | :--- | :--- |
| `compute_fail_to_pass` | `success / (success + failure)` | Calculates the fraction of resolved issues [swebench/harness/grading.py:194-201](). |
| `compute_pass_to_pass` | `success / (success + failure)` | Calculates the fraction of maintained functionality [swebench/harness/grading.py:204-212](). |

**Sources**: [swebench/harness/grading.py:143-191](), [swebench/harness/grading.py:194-213]()

## Resolution Status Determination

The `get_resolution_status` function determines the final outcome of an evaluation instance based on the computed metrics [swebench/harness/grading.py:215-233]().

```mermaid
graph TD
    subgraph "get_resolution_status() Logic"
        START["Input: Report Dict"]
        CF2P["f2p = compute_fail_to_pass(report)"]
        CP2P["p2p = compute_pass_to_pass(report)"]
        
        IS_FULL{"f2p == 1 AND<br/>p2p == 1?"}
        IS_PARTIAL{"f2p > 0 AND<br/>p2p == 1?"}
        
        FULL["ResolvedStatus.FULL"]
        PARTIAL["ResolvedStatus.PARTIAL"]
        NO["ResolvedStatus.NO"]
    end

    START --> CF2P
    START --> CP2P
    CF2P --> IS_FULL
    CP2P --> IS_FULL
    
    IS_FULL -- "Yes" --> FULL
    IS_FULL -- "No" --> IS_PARTIAL
    
    IS_PARTIAL -- "Yes" --> PARTIAL
    IS_PARTIAL -- "No" --> NO
```

### Status Definitions
*   **FULL**: 100% of `FAIL_TO_PASS` tests pass AND 100% of `PASS_TO_PASS` tests pass [swebench/harness/grading.py:221-224]().
*   **PARTIAL**: At least one `FAIL_TO_PASS` test passes AND 100% of `PASS_TO_PASS` tests pass [swebench/harness/grading.py:225-228]().
*   **NO**: Any other case, specifically including any regression (P2P < 100%) or zero F2P progress [swebench/harness/grading.py:229-231]().

**Sources**: [swebench/harness/grading.py:215-233](), [swebench/harness/constants.py:19-20]()

## Reporting and Aggregation

### Evaluation Report Generation
The `get_eval_report` function orchestrates the entire grading flow for a single instance. It checks if the patch exists, whether it applied successfully, parses the logs, and computes the final resolution status [swebench/harness/grading.py:235-296]().

### Run-Level Reporting
The `make_run_report` function in `swebench/harness/reporting.py` aggregates these individual instance results into a summary for the entire evaluation run [swebench/harness/reporting.py:17-160]().

It performs the following:
1.  Iterates through the dataset and checks for existing `report.json` files [swebench/harness/reporting.py:51-68]().
2.  Counts `completed_ids`, `resolved_ids`, and `error_ids` [swebench/harness/reporting.py:40-46]().
3.  Checks for Docker infrastructure leaks (unstopped containers/unremoved images) if a client is provided [swebench/harness/reporting.py:89-111]().
4.  Generates a final JSON report (e.g., `model_name.run_id.json`) containing comprehensive statistics [swebench/harness/reporting.py:127-158]().

**Sources**: [swebench/harness/grading.py:235-296](), [swebench/harness/reporting.py:17-160](), [tests/test_evaluation.py:20-32]()

---

# Page: Log Parsing System

# Log Parsing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [swebench/harness/constants/__init__.py](swebench/harness/constants/__init__.py)
- [swebench/harness/constants/java.py](swebench/harness/constants/java.py)
- [swebench/harness/constants/rust.py](swebench/harness/constants/rust.py)
- [swebench/harness/dockerfiles/c.py](swebench/harness/dockerfiles/c.py)
- [swebench/harness/grading.py](swebench/harness/grading.py)
- [swebench/harness/log_parsers/__init__.py](swebench/harness/log_parsers/__init__.py)
- [swebench/harness/log_parsers/c.py](swebench/harness/log_parsers/c.py)
- [swebench/harness/log_parsers/go.py](swebench/harness/log_parsers/go.py)
- [swebench/harness/log_parsers/java.py](swebench/harness/log_parsers/java.py)
- [swebench/harness/log_parsers/javascript.py](swebench/harness/log_parsers/javascript.py)
- [swebench/harness/log_parsers/php.py](swebench/harness/log_parsers/php.py)
- [swebench/harness/log_parsers/python.py](swebench/harness/log_parsers/python.py)
- [swebench/harness/log_parsers/ruby.py](swebench/harness/log_parsers/ruby.py)
- [swebench/harness/log_parsers/rust.py](swebench/harness/log_parsers/rust.py)
- [swebench/harness/reporting.py](swebench/harness/reporting.py)
- [tests/test_evaluation.py](tests/test_evaluation.py)
- [tests/test_log_parsers_java.py](tests/test_log_parsers_java.py)

</details>



## Purpose and Scope

The log parsing system extracts structured test results from raw test execution logs. After tests run in Docker containers, this system converts framework-specific output formats into a unified status map that the grading system uses to compute evaluation metrics. Each parser handles the unique output format of a specific testing framework (pytest, Django, Jest, Maven, Cargo, etc.).

This page documents the parser architecture, language-specific implementations, and status extraction logic. For information about how these parsed results are used to compute metrics, see [Grading and Resolution](3.4). For details on the overall evaluation flow, see [Evaluation Harness Core](3.1).

## System Architecture

The log parsing system sits between test execution and grading, transforming unstructured log output into structured test status maps:

```mermaid
graph TB
    subgraph "Test Execution"
        EXEC["Container Execution<br/>(run_instance)"]
        LOGS["Raw Test Logs<br/>stdout/stderr"]
    end
    
    subgraph "Log Parsing System"
        SELECT["Parser Selection<br/>MAP_REPO_TO_PARSER"]
        PARSE["Language Parser<br/>parse_log_*"]
        EXTRACT["Status Extraction<br/>regex patterns"]
    end
    
    subgraph "Grading System"
        SMAP["Status Map<br/>{test_name: TestStatus}"]
        METRICS["Metrics Computation<br/>F2P/P2P ratios"]
    end
    
    EXEC --> LOGS
    LOGS --> SELECT
    SELECT --> PARSE
    PARSE --> EXTRACT
    EXTRACT --> SMAP
    SMAP --> METRICS
    
    SELECT -.->|"lookup by repo"| REPO["MAP_REPO_TO_PARSER<br/>dict[str, Callable]"]
    EXTRACT -.->|"returns"| STATUS["TestStatus enum<br/>PASSED/FAILED/ERROR/SKIPPED/XFAIL"]
```

**Sources:** [swebench/harness/grading.py:39-92](), [swebench/harness/log_parsers/__init__.py:1-24]()

The parsing flow operates in three stages:

1.  **Parser Selection**: [`get_logs_eval`](swebench/harness/grading.py:39-92)() looks up the repository in `MAP_REPO_TO_PARSER` to select the appropriate parser function.
2.  **Content Extraction**: Extracts test output between `START_TEST_OUTPUT` and `END_TEST_OUTPUT` markers, with fallback to full log content if the marker-based extraction yields an empty map [swebench/harness/grading.py:79-89]().
3.  **Status Mapping**: The parser applies regex patterns to extract test names and their statuses, returning a dictionary.

## Parser Interface

All parsers follow a consistent interface signature:

```python
def parse_log_<framework>(log: str, test_spec: TestSpec) -> dict[str, str]
```

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `log` | `str` | Raw log content from test execution |
| `test_spec` | `TestSpec` | Test specification containing instance metadata |
| **Returns** | `dict[str, str]` | Mapping from test name to `TestStatus.value` |

The return dictionary maps test names (as strings) to status values from the `TestStatus` enum:

| Status | Value | Meaning |
| :--- | :--- | :--- |
| `PASSED` | `"PASSED"` | Test executed successfully |
| `FAILED` | `"FAILED"` | Test assertion failed |
| `ERROR` | `"ERROR"` | Test raised an exception |
| `SKIPPED` | `"SKIPPED"` | Test was skipped |
| `XFAIL` | `"XFAIL"` | Expected failure (counts as passed) |

**Sources:** [swebench/harness/log_parsers/python.py:7-26](), [swebench/harness/constants/__init__.py:52-58]()

## Parser Registration System

The system maintains separate parser mappings for each programming language, which are then aggregated into a global lookup table using the spread operator [swebench/harness/log_parsers/__init__.py:10-19]():

```mermaid
graph LR
    subgraph "Language-Specific Mappings"
        PY["MAP_REPO_TO_PARSER_PY<br/>Python frameworks"]
        JS["MAP_REPO_TO_PARSER_JS<br/>JavaScript frameworks"]
        JAVA["MAP_REPO_TO_PARSER_JAVA<br/>Java frameworks"]
        GO["MAP_REPO_TO_PARSER_GO<br/>Go frameworks"]
        RUST["MAP_REPO_TO_PARSER_RUST<br/>Rust frameworks"]
        RUBY["MAP_REPO_TO_PARSER_RUBY<br/>Ruby frameworks"]
        PHP["MAP_REPO_TO_PARSER_PHP<br/>PHP frameworks"]
        C["MAP_REPO_TO_PARSER_C<br/>C frameworks"]
    end
    
    subgraph "Global Registry"
        GLOBAL["MAP_REPO_TO_PARSER<br/>dict spread operator"]
    end
    
    PY --> GLOBAL
    JS --> GLOBAL
    JAVA --> GLOBAL
    GO --> GLOBAL
    RUST --> GLOBAL
    RUBY --> GLOBAL
    PHP --> GLOBAL
    C --> GLOBAL
    
    GLOBAL --> USAGE["get_logs_eval<br/>parser = MAP_REPO_TO_PARSER[repo]"]
```

**Sources:** [swebench/harness/log_parsers/__init__.py:10-19](), [swebench/harness/grading.py:53]()

## Python Log Parsers

Python parsers handle output from pytest, Django's test runner, and specialized frameworks:

### pytest Parser
The base pytest parser [`parse_log_pytest`](swebench/harness/log_parsers/python.py:7-26)() matches lines that start with status values. It normalizes `FAILED` status lines by replacing `" - "` with `" "` to ensure consistent splitting [swebench/harness/log_parsers/python.py:20-21]().

### Django Test Parser
Django's test runner produces multi-line output that requires stateful parsing [`parse_log_django`](swebench/harness/log_parsers/python.py:64-141)(). It tracks the `prev_test` name when it encounters an ellipsis (` ... `) and maps the status when the outcome (e.g., `ok`, `FAIL`, `ERROR`) appears later [swebench/harness/log_parsers/python.py:87-118]().

## JavaScript Log Parsers

JavaScript parsers handle diverse test runners with varying output formats:

### Jest Parser
The Jest parser [`parse_log_jest`](swebench/harness/log_parsers/javascript.py:182-205)() handles verbose output by matching symbols like `✓` (PASSED), `✕` (FAILED), and `○` (SKIPPED).

### Karma Parser
The Karma parser [`parse_log_karma`](swebench/harness/log_parsers/javascript.py:250-296)() uses indentation to track the current test suite stack, prepending suite names to the test name with ` > ` as a separator [swebench/harness/log_parsers/javascript.py:284-285]().

## Java Log Parsers

Java parsers handle Maven, Ant, and Gradle output.

### Maven Parser
[`parse_log_maven`](swebench/harness/log_parsers/java.py:6-65)() extracts test names from shell tracing lines (matching `-Dtest=`) and associates them with subsequent `BUILD SUCCESS` or `BUILD FAILURE` lines [swebench/harness/log_parsers/java.py:30-46](). It includes a FIFO queue to handle race conditions where multiple commands appear before their results [swebench/harness/log_parsers/java.py:50-56]().

### Gradle Custom Parser
[`parse_log_gradle_custom`](swebench/harness/log_parsers/java.py:85-147)() handles output generated after applying custom `testLogging` configurations [swebench/harness/constants/java.py:41-74](). It handles interleaved logs by tracking `pending_test_name` when a test name appears without an immediate status [swebench/harness/log_parsers/java.py:125-140]().

| Repository | Parser |
| :--- | :--- |
| `google/gson`, `apache/druid`, `javaparser/javaparser` | `parse_log_maven` |
| `projectlombok/lombok` | `parse_log_ant` |
| `apache/lucene`, `reactivex/rxjava` | `parse_log_gradle_custom` |

**Sources:** [swebench/harness/log_parsers/java.py:150-157](), [swebench/harness/constants/java.py:34-87]()

## Multi-Language Parsers

The system includes specialized parsers for other languages:

*   **Go**: [`parse_log_go`](swebench/harness/log_parsers/go.py) parses `go test` output, identifying `PASS` and `FAIL` markers.
*   **Rust**: [`parse_log_rust`](swebench/harness/log_parsers/rust.py) parses `cargo test` output.
*   **Ruby**: [`parse_log_rspec`](swebench/harness/log_parsers/ruby.py) parses RSpec output.
*   **PHP**: [`parse_log_phpunit`](swebench/harness/log_parsers/php.py) parses PHPUnit output.
*   **C**: [`parse_log_redis`](swebench/harness/log_parsers/c.py) specifically handles the TCL-based test suite used by Redis.

**Sources:** [swebench/harness/log_parsers/__init__.py:1-19]()

## Parsing Flow Integration

The log parsing system integrates into the evaluation pipeline through [`get_logs_eval`](swebench/harness/grading.py:39-91)():

```mermaid
graph TD
    START["get_logs_eval(test_spec, log_fp)"]
    
    READ["Read log file content"]
    START --> READ
    
    CHECK_ERRORS{{"Contains error markers?"}}
    READ --> CHECK_ERRORS
    CHECK_ERRORS -->|"APPLY_PATCH_FAIL<br/>RESET_FAILED<br/>TESTS_ERROR<br/>TESTS_TIMEOUT"| ERROR_RETURN["return {}, False"]
    
    CHECK_MARKERS{{"Contains START_TEST_OUTPUT<br/>and END_TEST_OUTPUT?"}}
    CHECK_ERRORS -->|No errors| CHECK_MARKERS
    CHECK_MARKERS -->|No| MARKER_ERROR["return {}, False"]
    
    EXTRACT["Extract content between markers"]
    CHECK_MARKERS -->|Yes| EXTRACT
    
    SELECT["Select parser:<br/>log_parser = MAP_REPO_TO_PARSER[repo]"]
    EXTRACT --> SELECT
    
    PARSE["status_map = log_parser(test_content, test_spec)"]
    SELECT --> PARSE
    
    CHECK_EMPTY{{"status_map empty?"}}
    PARSE --> CHECK_EMPTY
    
    FALLBACK["status_map = log_parser(full_log, test_spec)"]
    CHECK_EMPTY -->|Yes| FALLBACK
    
    SUCCESS["return status_map, True"]
    CHECK_EMPTY -->|No| SUCCESS
    FALLBACK --> SUCCESS
```

**Key Features:**
*   **Error Detection**: Pre-screens for known failure markers like `APPLY_PATCH_FAIL` [swebench/harness/grading.py:61-73]().
*   **Fallback Strategy**: If marker-based parsing yields no results, the system parses the entire log content as a fallback [swebench/harness/grading.py:86-89]().

**Sources:** [swebench/harness/grading.py:39-91]()

## Usage in Grading System

The parsed status map is used by [`get_eval_tests_report`](swebench/harness/grading.py:94-191)() to classify tests into Success or Failure categories for F2P and P2P metrics.

**Helper Functions** [swebench/harness/grading.py:27-35]():
*   [`test_passed`](swebench/harness/grading.py:27-28)(): Returns `True` if the test is in the status map and marked `PASSED` or `XFAIL`.
*   [`test_failed`](swebench/harness/grading.py:31-35)(): Returns `True` if the test is missing from the map or marked `FAILED` or `ERROR`.

**Sources:** [swebench/harness/grading.py:27-35](), [swebench/harness/grading.py:94-191]()

---

# Page: Reporting System

# Reporting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [swebench/harness/grading.py](swebench/harness/grading.py)
- [swebench/harness/reporting.py](swebench/harness/reporting.py)
- [tests/test_evaluation.py](tests/test_evaluation.py)

</details>



## Purpose and Scope

The Reporting System aggregates evaluation results and generates comprehensive reports at both instance and run levels. After the [Grading and Resolution](3.4) system processes individual test outputs, the reporting system collects these results, computes statistics, and produces final reports for analysis and leaderboard submission. This system handles two distinct report types: instance-level reports containing detailed test results for single evaluations, and run-level reports aggregating statistics across all instances in an evaluation run.

The reporting layer acts as the final reconciliation point between the input dataset, the model predictions, and the on-disk artifacts generated by the [Evaluation Harness](3.1).

---

## Report Types and Storage

The system generates two complementary report types with different scopes and purposes.

### Instance-Level Reports

Instance reports contain detailed evaluation results for a single task instance. These reports are generated by the `get_eval_report` function in `swebench/harness/grading.py` [swebench/harness/grading.py:235-296]() and stored at:

```
logs/run_evaluation/{run_id}/{model_name}/{instance_id}/report.json
```

Each instance report contains:
- **Patch validation flags**: `patch_is_None`, `patch_exists`, `patch_successfully_applied`
- **Resolution status**: Boolean indicating if the instance was fully resolved
- **Test results** (optional): Detailed status of `FAIL_TO_PASS` and `PASS_TO_PASS` tests

### Run-Level Reports

Run reports aggregate statistics across all instances in an evaluation run. These reports are generated by the `make_run_report` function in `swebench/harness/reporting.py` [swebench/harness/reporting.py:17-161]() and stored in the root directory as:

```
{model_name}.{run_id}.json
```

Run reports contain aggregate counts and lists of instance IDs categorized by outcome (resolved, unresolved, error, etc.).

**Sources:** [swebench/harness/grading.py:235-296](), [swebench/harness/reporting.py:17-161](), [swebench/harness/constants.py:10-12]()

---

## Report Generation Flow

```mermaid
graph TB
    subgraph "Instance Evaluation [run_evaluation.py]"
        EXEC["Test Execution<br/>run_instance()"]
        LOG["test_output.txt"]
    end
    
    subgraph "Instance Report Generation [grading.py]"
        GRADE["get_eval_report()"]
        LOGS["get_logs_eval()"]
        PARSER["Language Parser<br/>MAP_REPO_TO_PARSER"]
        TESTS["get_eval_tests_report()"]
        STATUS["get_resolution_status()"]
    end
    
    subgraph "Instance Report Output"
        INST_JSON["report.json<br/>Instance Report"]
    end
    
    subgraph "Run Report Generation [reporting.py]"
        SCAN["Scan Predictions<br/>& Dataset"]
        COLLECT["Collect Instance<br/>Reports"]
        DOCKER["Docker Resource<br/>Tracking"]
        AGGREGATE["make_run_report()"]
    end
    
    subgraph "Run Report Output"
        RUN_JSON["{model}.{run_id}.json<br/>Run Report"]
        CONSOLE["Console Output<br/>Summary Statistics"]
    end
    
    EXEC --> LOG
    LOG --> LOGS
    LOGS --> PARSER
    PARSER --> TESTS
    TESTS --> STATUS
    STATUS --> GRADE
    GRADE --> INST_JSON
    
    INST_JSON --> COLLECT
    SCAN --> COLLECT
    COLLECT --> AGGREGATE
    DOCKER --> AGGREGATE
    AGGREGATE --> RUN_JSON
    AGGREGATE --> CONSOLE
```

**Diagram: Report Generation Pipeline** - Shows the flow from test execution through instance reports to final run reports.

**Sources:** [swebench/harness/grading.py:39-92](), [swebench/harness/grading.py:235-296](), [swebench/harness/reporting.py:17-161]()

---

## Instance Report Structure

Instance reports are generated by `get_eval_report()` and contain structured data about patch application and test results.

### Report Fields

| Field | Type | Description |
|-------|------|-------------|
| `patch_is_None` | boolean | True if prediction patch is `None` |
| `patch_exists` | boolean | True if prediction patch is not empty |
| `patch_successfully_applied` | boolean | True if patch applied without errors |
| `resolved` | boolean | True if instance achieved `FULL` resolution |
| `tests_status` | dict | Detailed test results (optional) |

### Instance Report Generation Logic

```mermaid
graph TB
    START["get_eval_report()"]
    INIT["Initialize Report<br/>patch_is_None=False<br/>patch_exists=False<br/>patch_successfully_applied=False<br/>resolved=False"]
    
    CHECK_NONE{"Prediction<br/>is None?"}
    CHECK_LOGS{"get_logs_eval()<br/>Found Results?"}
    CHECK_RES{"Resolution<br/>Status?"}
    
    NONE_REPORT["Set patch_is_None=True<br/>Return Report"]
    EXISTS["Set patch_exists=True"]
    APPLIED["Set patch_successfully_applied=True"]
    RESOLVED["Set resolved=True"]
    
    EVAL_TESTS["get_eval_tests_report()"]
    GET_STATUS["get_resolution_status()"]
    
    RETURN["Return Report"]
    
    START --> INIT
    INIT --> CHECK_NONE
    CHECK_NONE -->|Yes| NONE_REPORT
    CHECK_NONE -->|No| EXISTS
    EXISTS --> CHECK_LOGS
    CHECK_LOGS -->|No| RETURN
    CHECK_LOGS -->|Yes| APPLIED
    APPLIED --> EVAL_TESTS
    EVAL_TESTS --> GET_STATUS
    GET_STATUS --> CHECK_RES
    CHECK_RES -->|FULL| RESOLVED
    CHECK_RES -->|PARTIAL/NO| RETURN
    RESOLVED --> RETURN
    NONE_REPORT --> RETURN
```

**Diagram: Instance Report Generation Logic** - Decision flow for creating instance reports.

The report distinguishes between different failure modes:
- **Patch is None**: Model produced no output.
- **Patch exists but failed to apply**: Invalid patch format or merge conflicts.
- **Patch applied but tests failed**: Code changes didn't resolve the issue.

**Sources:** [swebench/harness/grading.py:235-296](), [swebench/harness/grading.py:215-233]()

---

## Log Parsing and Status Extraction

Before reports can be generated, test logs must be parsed to extract test statuses. The `get_logs_eval` function handles this with fallback logic.

### Log Parsing Flow

The function `get_logs_eval` [swebench/harness/grading.py:39-92]() performs:

1. **Bad Code Detection**: Checks for error markers like `APPLY_PATCH_FAIL`, `RESET_FAILED`, `TESTS_ERROR`, `TESTS_TIMEOUT` [swebench/harness/grading.py:61-73]().
2. **Marker Extraction**: Extracts content between `START_TEST_OUTPUT` and `END_TEST_OUTPUT` [swebench/harness/grading.py:74-79]().
3. **Parser Selection**: Routes to language-specific parser via `MAP_REPO_TO_PARSER` [swebench/harness/grading.py:53]().
4. **Fallback Parsing**: If marker parsing fails (common in Modal), tries parsing entire log content [swebench/harness/grading.py:84-89]().

### Test Status Map Structure

Status values are defined by the `TestStatus` enum:
- `PASSED`: Test passed successfully.
- `FAILED`: Test failed with assertion error.
- `ERROR`: Test encountered an error.
- `SKIPPED`: Test was skipped.
- `XFAIL`: Expected failure (treated as pass) [swebench/harness/grading.py:28]().

**Sources:** [swebench/harness/grading.py:39-92](), [swebench/harness/grading.py:20-21]()

---

## Run Report Structure

Run reports aggregate instance outcomes and provide evaluation statistics. The report schema is versioned (currently version 2) for compatibility tracking.

### Run Report Fields

```mermaid
graph LR
    subgraph "Counts [reporting.py]"
        TOTAL["total_instances"]
        SUBMITTED["submitted_instances"]
        COMPLETED["completed_instances"]
        RESOLVED["resolved_instances"]
        UNRESOLVED["unresolved_instances"]
        EMPTY["empty_patch_instances"]
        ERROR["error_instances"]
        UNSTOPPED["unstopped_instances"]
    end
    
    subgraph "ID Lists [reporting.py]"
        COMP_IDS["completed_ids[]"]
        INC_IDS["incomplete_ids[]"]
        EMPTY_IDS["empty_patch_ids[]"]
        SUB_IDS["submitted_ids[]"]
        RES_IDS["resolved_ids[]"]
        UNRES_IDS["unresolved_ids[]"]
        ERR_IDS["error_ids[]"]
        CONT_IDS["unstopped_containers[]"]
        IMG_IDS["unremoved_images[]"]
    end
    
    TOTAL -.aggregates.-> SUBMITTED
    SUBMITTED -.aggregates.-> COMPLETED
    COMPLETED -.aggregates.-> RESOLVED
    COMPLETED -.aggregates.-> UNRESOLVED
    COMPLETED -.includes.-> COMP_IDS
    RESOLVED -.includes.-> RES_IDS
    UNRESOLVED -.includes.-> UNRES_IDS
```

**Diagram: Run Report Structure** - Hierarchical relationship between counts and ID lists.

### Report Generation Process

The `make_run_report` function [swebench/harness/reporting.py:17-161]() processes instances in stages:

1. **Instance Categorization** [swebench/harness/reporting.py:50-88]():
   - Checks if prediction exists in predictions dict.
   - Validates patch is not empty.
   - Reads `report.json` from the evaluation log directory.
   - Categorizes based on the `resolved` boolean.

2. **Docker Resource Tracking** [swebench/harness/reporting.py:89-111]() (optional):
   - Lists remaining Docker images via `list_images`.
   - Checks for unstopped containers matching the `run_id`.
   - Identifies unremoved instance images by comparing `TestSpec.instance_image_key` against active images.

3. **Console Output** [swebench/harness/reporting.py:112-125]():
   - Prints summary statistics to stdout.
   - Shows Docker resource warnings (unstopped containers/unremoved images) if a client was provided.

4. **JSON Export** [swebench/harness/reporting.py:126-160]():
   - Writes structured report to `{model}.{run_id}.json`.
   - Sets `schema_version: 2` [swebench/harness/reporting.py:142]().

**Sources:** [swebench/harness/reporting.py:17-161](), [swebench/harness/docker_utils.py:13]()

---

## Statistics Aggregation

Run reports aggregate instances into distinct outcome categories based on their evaluation results.

### Instance Categories

```mermaid
graph TB
    ALL["All Instances<br/>full_dataset"]
    
    PRED{"Has<br/>Prediction?"}
    EMPTY{"Empty<br/>Patch?"}
    REPORT{"Report<br/>Exists?"}
    VALID{"Valid<br/>JSON?"}
    RES{"Resolved<br/>Flag?"}
    
    INCOMPLETE["incomplete_ids<br/>No Prediction"]
    EMPTY_PATCH["empty_patch_ids<br/>Empty/None Patch"]
    COMPLETED["completed_ids<br/>Report Exists"]
    RESOLVED["resolved_ids<br/>Fully Resolved"]
    UNRESOLVED["unresolved_ids<br/>Not Resolved"]
    ERROR["error_ids<br/>Invalid/Missing Report"]
    
    ALL --> PRED
    PRED -->|No| INCOMPLETE
    PRED -->|Yes| EMPTY
    EMPTY -->|Yes| EMPTY_PATCH
    EMPTY -->|No| REPORT
    REPORT -->|No| ERROR
    REPORT -->|Yes| VALID
    VALID -->|No| ERROR
    VALID -->|Yes| COMPLETED
    COMPLETED --> RES
    RES -->|Yes| RESOLVED
    RES -->|No| UNRESOLVED
```

**Diagram: Instance Categorization Logic** - Decision tree for classifying instances in run reports.

### Aggregation Implementation

The categorization logic [swebench/harness/reporting.py:50-88]() uses set operations to track instance IDs:

| Category | Condition | Set Variable |
|----------|-----------|--------------|
| Incomplete | No prediction in predictions dict | `incomplete_ids` |
| Empty Patch | Prediction is `""` or `None` | `empty_patch_ids` |
| Completed | `report.json` file exists and is valid | `completed_ids` |
| Error | Missing/invalid `report.json` | `error_ids` |
| Resolved | `report[instance_id]["resolved"] == True` | `resolved_ids` |
| Unresolved | `report[instance_id]["resolved"] == False` | `unresolved_ids` |

The function handles edge cases like empty report files [swebench/harness/reporting.py:71-74]() and JSON parsing errors [swebench/harness/reporting.py:82-84]().

**Sources:** [swebench/harness/reporting.py:39-88]()

---

## Docker Resource Tracking

When a `docker.DockerClient` is provided to `make_run_report`, the system audits remaining Docker resources that may indicate cleanup failures.

### Resource Tracking Process

1. **Image Auditing**: The system calls `make_test_spec` for every instance in the dataset to determine the expected `instance_image_key` [swebench/harness/reporting.py:92-102](). It then checks if these names appear in the output of `list_images(client)` [swebench/harness/reporting.py:103-106]().
2. **Container Auditing**: The system lists all containers and checks if the `run_id` is present in the container name [swebench/harness/reporting.py:107-110]().

These resources indicate potential issues:
- **Unremoved images**: Suggests the image pruning logic in `clean_images` was bypassed or failed.
- **Unstopped containers**: Indicates that `cleanup_container` was not successfully called for some instances.

**Sources:** [swebench/harness/reporting.py:89-111](), [swebench/harness/docker_utils.py:13]()

---

## Integration with Evaluation Pipeline

The reporting system integrates at the final stage of the evaluation pipeline, consuming outputs from all prior stages.

### Pipeline Integration Points

```mermaid
sequenceDiagram
    participant Harness as run_evaluation.py
    participant Instance as run_instance()
    participant Grade as grading.py:get_eval_report
    participant InstReport as report.json
    participant Report as reporting.py:make_run_report
    participant RunReport as model.run_id.json
    
    Harness->>Instance: Execute instances
    Instance->>Instance: Run tests in container
    Instance->>Grade: Call with test_spec, prediction, log_path
    Grade->>Grade: Parse logs
    Grade->>Grade: Compute resolution
    Grade->>InstReport: Write instance report
    
    Note over Harness,InstReport: Repeat for all instances
    
    Harness->>Report: Call with predictions, dataset, run_id
    Report->>InstReport: Read all report.json files
    Report->>Report: Aggregate statistics
    Report->>Report: Track Docker resources
    Report->>RunReport: Write final report
    Report->>Harness: Return report path
```

**Diagram: Reporting Integration** - Sequence showing how reporting fits into the evaluation lifecycle.

### Error Handling and Edge Cases

- **Zero-Division Protection**: `compute_fail_to_pass` and `compute_pass_to_pass` return `1` if the total number of tests in the category is zero [swebench/harness/grading.py:198-201](), [swebench/harness/grading.py:208-212]().
- **Empty Reports**: If `report.json` is empty or malformed, the instance is added to `error_ids` [swebench/harness/reporting.py:72-74]().
- **Sanitized Paths**: Model names containing slashes (e.g., `openai/gpt-4`) are sanitized by replacing `/` with `__` when determining report file paths [swebench/harness/reporting.py:64](), [swebench/harness/reporting.py:153]().

**Sources:** [swebench/harness/grading.py:194-213](), [swebench/harness/reporting.py:61-88](), [swebench/harness/reporting.py:152-156]()

---

# Page: Cloud Execution with Modal

# Cloud Execution with Modal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/assets/evaluation.md](docs/assets/evaluation.md)
- [docs/guides/evaluation.md](docs/guides/evaluation.md)
- [docs/reference/harness.md](docs/reference/harness.md)
- [pyproject.toml](pyproject.toml)
- [swebench/harness/modal_eval/__init__.py](swebench/harness/modal_eval/__init__.py)
- [swebench/harness/modal_eval/run_evaluation_modal.py](swebench/harness/modal_eval/run_evaluation_modal.py)
- [swebench/harness/modal_eval/run_evaluation_modal_entrypoint.py](swebench/harness/modal_eval/run_evaluation_modal_entrypoint.py)
- [swebench/harness/modal_eval/utils.py](swebench/harness/modal_eval/utils.py)

</details>



This document describes the Modal-based cloud evaluation system, which enables running SWE-bench evaluations on cloud infrastructure without requiring local Docker installation or resource management. For local Docker-based evaluation, see [Evaluation Harness Core](3.1).

Modal execution provides scalability advantages for large evaluation runs by distributing work across cloud workers, eliminating local hardware constraints, and handling network flakiness through built-in retry mechanisms.

---

## Overview

The Modal execution system (`swebench.harness.modal_eval`) provides an alternative execution backend to the local Docker-based evaluation harness. It leverages [Modal's](https://modal.com/) serverless infrastructure to run task instances in isolated sandboxes on cloud machines.

**Key characteristics:**
- No local Docker installation required.
- Automatic parallelization across cloud workers via `starmap`.
- On-the-fly image building using Modal's programmatic image builder API.
- Ephemeral sandboxes with automatic cleanup.
- Built-in retry logic for network resilience via `tenacity`.
- Results synced back to the local filesystem for consistent reporting.

The system is activated by passing `--modal true` to `run_evaluation.py`:

```bash
python -m swebench.harness.run_evaluation \
    --dataset_name princeton-nlp/SWE-bench_Lite \
    --predictions_path predictions.jsonl \
    --run_id my_run \
    --modal true
```

Sources: [swebench/harness/run_evaluation.py:488-530](), [docs/guides/evaluation.md:63-80](), [docs/assets/evaluation.md:47-56]()

---

## System Architecture

The Modal execution system consists of three primary components:

### Cloud Orchestration Architecture
```mermaid
graph TB
    subgraph "Local_Machine"
        ["run_evaluation.py"] -- "--modal true" --> CLI["run_evaluation.py"]
        REPORT["Results Sync<br/>report.json, test_output.txt"]
    end
    
    subgraph "Modal_Cloud_Infrastructure"
        MODAL_CLIENT["modal.App<br/>'swebench-evaluation'"]
        STARMAP["run_instances_modal<br/>Parallel Distribution"]
        
        subgraph "Worker_1"
            FUNC1["@app.function<br/>run_instance_modal"]
            RUNTIME1["ModalSandboxRuntime"]
            SANDBOX1["modal.Sandbox"]
        end
        
        subgraph "Worker_2"
            FUNC2["@app.function<br/>run_instance_modal"]
            RUNTIME2["ModalSandboxRuntime"]
            SANDBOX2["modal.Sandbox"]
        end
        
        subgraph "Worker_N"
            FUNCN["@app.function<br/>run_instance_modal"]
            RUNTIMEN["ModalSandboxRuntime"]
            SANDBOXN["modal.Sandbox"]
        end
    end
    
    CLI -->|"validate_modal_credentials"| MODAL_CLIENT
    CLI -->|"run_instances_modal"| STARMAP
    STARMAP -->|"starmap()"| FUNC1
    STARMAP -->|"starmap()"| FUNC2
    STARMAP -->|"starmap()"| FUNCN
    
    FUNC1 --> RUNTIME1
    FUNC2 --> RUNTIME2
    FUNCN --> RUNTIMEN
    
    RUNTIME1 --> SANDBOX1
    RUNTIME2 --> SANDBOX2
    RUNTIMEN --> SANDBOXN
    
    SANDBOX1 -.->|"TestOutput"| REPORT
    SANDBOX2 -.->|"TestOutput"| REPORT
    SANDBOXN -.->|"TestOutput"| REPORT
```

**Execution flow:**
1. Local CLI validates Modal credentials using `validate_modal_credentials` [swebench/harness/modal_eval/utils.py:4-14]() and prepares task specifications.
2. `run_instances_modal` [swebench/harness/modal_eval/run_evaluation_modal.py:394-463]() distributes instances using `starmap()` for parallel execution.
3. Each worker runs `run_instance_modal` [swebench/harness/modal_eval/run_evaluation_modal.py:233-392]() as a decorated `@app.function`.
4. Workers create `ModalSandboxRuntime` [swebench/harness/modal_eval/run_evaluation_modal.py:51-137]() which builds images and executes tests.
5. Results are returned as `TestOutput` [swebench/harness/modal_eval/run_evaluation_modal.py:40-48]() dataclasses and synced to the local filesystem.

Sources: [swebench/harness/modal_eval/run_evaluation_modal.py:394-463](), [swebench/harness/run_evaluation.py:523-530](), [swebench/harness/modal_eval/utils.py:4-14]()

---

## ModalSandboxRuntime

The `ModalSandboxRuntime` class encapsulates all sandbox operations, including image building, file writing, and command execution.

### Class Structure

| Method | Purpose | Implementation Details |
|--------|---------|------------------------|
| `_get_sandbox` | Creates Modal sandbox with retry logic | Decorated with `@tenacity.retry`, 7 attempts with exponential backoff [swebench/harness/modal_eval/run_evaluation_modal.py:68-86]() |
| `write_file` | Writes content to sandbox filesystem | Uses `sandbox.open(file_path, "w").write(content)` [swebench/harness/modal_eval/run_evaluation_modal.py:116-117]() |
| `exec` | Executes commands via entrypoint module | Calls Python module `SANDBOX_ENTRYPOINT` to run bash commands [swebench/harness/modal_eval/run_evaluation_modal.py:119-137]() |
| `_read_stream` | Async stream reader for stdout/stderr | Uses `asyncio` to read output without blocking [swebench/harness/modal_eval/run_evaluation_modal.py:88-100]() |

### Sandbox Creation with Retry Logic

The sandbox creation implements exponential backoff to handle network flakiness:

```python
@tenacity.retry(
    stop=tenacity.stop_after_attempt(7),
    wait=tenacity.wait_exponential(multiplier=1, min=4, max=10),
)
def _get_sandbox(self, timeout: int | None = None):
    # Default 30 minutes
    if timeout is None:
        timeout = 60 * 30
    
    return modal.Sandbox.create(
        image=self.image.add_local_file(
            REMOTE_SANDBOX_ENTRYPOINT_PATH,
            REMOTE_SANDBOX_ENTRYPOINT_PATH,
        ),
        timeout=timeout,
        cpu=4,
    )
```

This retries up to 7 times with delays between 4 and 10 seconds, addressing transient cloud infrastructure failures [swebench/harness/modal_eval/run_evaluation_modal.py:68-86]().

Sources: [swebench/harness/modal_eval/run_evaluation_modal.py:51-137]()

---

## Image Building Process

Unlike local execution which builds Docker images using Dockerfiles, Modal uses a programmatic image builder API. The `get_instance_image` static method [swebench/harness/modal_eval/run_evaluation_modal.py:159-214]() constructs images layer-by-layer.

### Image Construction Flow

```mermaid
graph TB
    START["modal.Image.from_registry<br/>ubuntu:22.04, python=3.11"]
    APT["apt_install<br/>wget, git, build-essential, etc."]
    CONDA["run_commands<br/>Download & install Miniconda"]
    USER["run_commands<br/>adduser nonroot"]
    ENV_SCRIPT["add_local_file<br/>setup_env.sh"]
    REPO_SCRIPT["add_local_file<br/>setup_repo.sh"]
    RUN_ENV["run_commands<br/>Execute setup_env.sh"]
    RUN_REPO["run_commands<br/>Execute setup_repo.sh"]
    WORKDIR["workdir<br/>/testbed/"]
    
    START --> APT
    APT --> CONDA
    CONDA --> USER
    USER --> ENV_SCRIPT
    ENV_SCRIPT --> REPO_SCRIPT
    REPO_SCRIPT --> RUN_ENV
    RUN_ENV --> RUN_REPO
    RUN_REPO --> WORKDIR
```

### Image Layer Specifications

The image building process mirrors the three-tier Docker hierarchy (base → env → instance) but executes it as a single chained operation:

| Layer Equivalent | Modal Operations | Purpose |
|------------------|------------------|---------|
| **Base** | `from_registry`, `apt_install`, conda setup | OS + package manager [swebench/harness/modal_eval/run_evaluation_modal.py:178-200]() |
| **Environment** | `add_local_file(setup_env.sh)`, execute script | Install dependencies from `requirements.txt` [swebench/harness/modal_eval/run_evaluation_modal.py:201-203]() |
| **Instance** | `add_local_file(setup_repo.sh)`, execute script | Clone repo at correct commit [swebench/harness/modal_eval/run_evaluation_modal.py:204-206]() |

**Important modifications for Modal:**
- **PyPI mirror trust**: Adds `--trusted-host pypi-mirror.modal.local` flag to avoid connection issues [swebench/harness/modal_eval/run_evaluation_modal.py:163-166]().
- **Locale handling**: Django tests require `locale-gen en_US.UTF-8` [swebench/harness/modal_eval/run_evaluation_modal.py:304]().
- **Recursion limit**: Sets `sys.setrecursionlimit(10000)` for testing [swebench/harness/modal_eval/run_evaluation_modal.py:314]().

Sources: [swebench/harness/modal_eval/run_evaluation_modal.py:159-214](), [swebench/harness/modal_eval/run_evaluation_modal.py:303-316]()

---

## Execution Flow

The `run_instance_modal` function orchestrates the complete evaluation workflow for a single instance.

### Modal Execution Sequence
```mermaid
sequenceDiagram
    participant Main as "run_instances_modal"
    participant Func as "@app.function<br/>run_instance_modal"
    participant Runtime as "ModalSandboxRuntime"
    participant Sandbox as "modal.Sandbox"
    participant FS as "Local Filesystem"
    
    Main->>Func: TestSpec + prediction + run_id
    Func->>Func: Setup logger (add_stdout=True)
    Func->>Runtime: Create runtime (test_spec, timeout)
    Runtime->>Sandbox: Sandbox.create (with retry)
    
    Note over Func,Sandbox: 1. Apply Patch
    Func->>Runtime: write_file("/tmp/patch.diff", patch)
    Func->>Runtime: exec("git apply -v /tmp/patch.diff")
    alt Patch fails
        Func->>Runtime: exec("patch --batch --fuzz=5 -p1 -i /tmp/patch.diff")
    end
    
    Note over Func,Sandbox: 2. Execute Tests
    Func->>Runtime: write_file("/root/eval.sh", eval_script)
    Func->>Runtime: exec("cd /testbed && /bin/bash /root/eval.sh")
    Runtime->>Sandbox: Python entrypoint module
    Sandbox-->>Runtime: stdout + stderr streams
    
    Note over Func,FS: 3. Grade & Report
    Func->>Func: get_eval_report(test_output)
    Func->>FS: Write test_output.txt
    Func->>FS: Write report.json
    Func-->>Main: Return TestOutput
```

### Command Execution via Entrypoint

Modal sandboxes execute commands indirectly through a Python entrypoint module `run_evaluation_modal_entrypoint.py` [swebench/harness/modal_eval/run_evaluation_modal_entrypoint.py:1-124]().

This indirection is necessary because Modal imposes a container stdio rate limit of 64 KiB/s [swebench/harness/modal_eval/run_evaluation_modal_entrypoint.py:3-7](). The entrypoint script:
- Controls the rate at which stdio is streamed to the container using a token bucket algorithm [swebench/harness/modal_eval/run_evaluation_modal_entrypoint.py:28-91]().
- Separates stdout/stderr streams [swebench/harness/modal_eval/run_evaluation_modal_entrypoint.py:81-99]().
- Ensures valid UTF-8 character boundaries are maintained [swebench/harness/modal_eval/run_evaluation_modal_entrypoint.py:71-80]().

### TestOutput Dataclass

Results are captured in the `TestOutput` dataclass [swebench/harness/modal_eval/run_evaluation_modal.py:40-48]():

```python
@dataclass
class TestOutput:
    instance_id: str
    test_output: str           # Raw test execution output
    report_json_str: str       # Grading report as JSON string
    run_instance_log: str      # Logger output
    patch_diff: str            # Applied patch content
    log_dir: Path              # Local directory path
    errored: bool              # Whether execution failed
```

Sources: [swebench/harness/modal_eval/run_evaluation_modal.py:233-392](), [swebench/harness/modal_eval/run_evaluation_modal.py:119-137](), [swebench/harness/modal_eval/run_evaluation_modal_entrypoint.py:1-124]()

---

## Orchestration and Parallelization

The `run_instances_modal` function coordinates parallel execution across multiple Modal workers.

### Parallel Distribution

```mermaid
graph LR
    PRED["predictions dict"]
    INSTANCES["instances list"]
    SPECS["test_specs list"]
    
    PRED --> CHECK{Instance<br/>already run?}
    INSTANCES --> SPECS
    CHECK -->|No| QUEUE["run_test_specs"]
    CHECK -->|Yes| SKIP["Skip"]
    
    QUEUE --> STARMAP["run_instance_modal.starmap"]
    
    subgraph "Modal_Cloud_Workers"
        STARMAP --> W1["Worker 1<br/>Instance A"]
        STARMAP --> W2["Worker 2<br/>Instance B"]
        STARMAP --> W3["Worker 3<br/>Instance C"]
        STARMAP --> WN["Worker N<br/>Instance Z"]
    end
    
    W1 --> RESULTS["List[TestOutput]"]
    W2 --> RESULTS
    W3 --> RESULTS
    WN --> RESULTS
    
    RESULTS --> SYNC["Sync to local FS"]
    SYNC --> REPORT["make_run_report"]
```

### Starmap Invocation

The `starmap` method distributes tasks across workers [swebench/harness/modal_eval/run_evaluation_modal.py:427-433]():

```python
results = run_instance_modal.starmap(
    [
        (test_spec, predictions[test_spec.instance_id], run_id, timeout)
        for test_spec in run_test_specs
    ],
    return_exceptions=True,
)
```

### Result Synchronization

Results are synced back to the local filesystem [swebench/harness/modal_eval/run_evaluation_modal.py:440-461](). This ensures results appear in the same `RUN_EVALUATION_LOG_DIR` structure as local execution, enabling consistent post-processing via `make_run_report` [swebench/harness/modal_eval/run_evaluation_modal.py:462]().

Sources: [swebench/harness/modal_eval/run_evaluation_modal.py:394-463]()

---

## Comparison: Local vs. Modal Execution

### Architectural Differences

| Aspect | Local Execution | Modal Execution |
|--------|----------------|-----------------|
| **Container API** | `docker.from_env()` | `modal.Sandbox.create()` [swebench/harness/modal_eval/run_evaluation_modal.py:79]() |
| **Image Building** | Dockerfile + `client.api.build()` | Programmatic `modal.Image` chain [swebench/harness/modal_eval/run_evaluation_modal.py:177]() |
| **Parallelization** | `ThreadPoolExecutor` | `starmap()` across cloud workers [swebench/harness/modal_eval/run_evaluation_modal.py:427]() |
| **Resource Management** | Explicit `cleanup_container()` | Automatic sandbox termination [swebench/harness/modal_eval/run_evaluation_modal.py:153]() |
| **Retry Logic** | None | 7 attempts with exponential backoff [swebench/harness/modal_eval/run_evaluation_modal.py:68]() |
| **Command Execution** | `container.exec_run()` | Python entrypoint + `sandbox.exec()` [swebench/harness/modal_eval/run_evaluation_modal.py:126]() |

### Entry Point Selection

The execution mode is selected in `run_evaluation.py:main()` [swebench/harness/run_evaluation.py:523-530]():

```python
if modal:
    # run instances on Modal
    if not dataset:
        print("No instances to run.")
    else:
        validate_modal_credentials()
        run_instances_modal(predictions, dataset, full_dataset, run_id, timeout)
    return
```

Sources: [swebench/harness/run_evaluation.py:523-530](), [swebench/harness/modal_eval/run_evaluation_modal.py:394-463]()

---

## Error Handling and Recovery

### Exception Hierarchy

Modal execution implements comprehensive error handling [swebench/harness/modal_eval/run_evaluation_modal.py:358-391]():

1. **Timeout errors**: Specific handling for `modal.exception.SandboxTimeoutError` [swebench/harness/modal_eval/run_evaluation_modal.py:359]().
2. **Evaluation errors**: Expected failures (patch application, test failures) mapped to `EvaluationError` [swebench/harness/modal_eval/run_evaluation_modal.py:361]().
3. **Unexpected errors**: Catch-all for infrastructure issues [swebench/harness/modal_eval/run_evaluation_modal.py:365]().

### Graceful Degradation

If an instance fails, the system continues processing remaining instances via `starmap(return_exceptions=True)` [swebench/harness/modal_eval/run_evaluation_modal.py:427]() and marks failures in the `TestOutput.errored` field.

Sources: [swebench/harness/modal_eval/run_evaluation_modal.py:68-86](), [swebench/harness/modal_eval/run_evaluation_modal.py:358-391]()

---

# Page: Multi-Language Support

# Multi-Language Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [swebench/collect/cleanup/remove_envs.py](swebench/collect/cleanup/remove_envs.py)
- [swebench/collect/get_top_pypi.py](swebench/collect/get_top_pypi.py)
- [swebench/collect/make_lite/make_lite.py](swebench/collect/make_lite/make_lite.py)
- [swebench/harness/constants/__init__.py](swebench/harness/constants/__init__.py)
- [swebench/harness/constants/fixtures/tokio-rs__axum-1119.Cargo.lock](swebench/harness/constants/fixtures/tokio-rs__axum-1119.Cargo.lock)
- [swebench/harness/constants/fixtures/tokio-rs__axum-1730.Cargo.lock](swebench/harness/constants/fixtures/tokio-rs__axum-1730.Cargo.lock)
- [swebench/harness/constants/fixtures/tokio-rs__axum-1934.Cargo.lock](swebench/harness/constants/fixtures/tokio-rs__axum-1934.Cargo.lock)
- [swebench/harness/constants/fixtures/tokio-rs__axum-2096.Cargo.lock](swebench/harness/constants/fixtures/tokio-rs__axum-2096.Cargo.lock)
- [swebench/harness/constants/fixtures/tokio-rs__axum-682.Cargo.lock](swebench/harness/constants/fixtures/tokio-rs__axum-682.Cargo.lock)
- [swebench/harness/constants/fixtures/tokio-rs__axum-691.Cargo.lock](swebench/harness/constants/fixtures/tokio-rs__axum-691.Cargo.lock)
- [swebench/harness/constants/fixtures/tokio-rs__axum-734.Cargo.lock](swebench/harness/constants/fixtures/tokio-rs__axum-734.Cargo.lock)
- [swebench/harness/constants/fixtures/tokio-rs__tokio-4384.Cargo.lock](swebench/harness/constants/fixtures/tokio-rs__tokio-4384.Cargo.lock)
- [swebench/harness/constants/fixtures/tokio-rs__tokio-4867.Cargo.lock](swebench/harness/constants/fixtures/tokio-rs__tokio-4867.Cargo.lock)
- [swebench/harness/constants/fixtures/tokio-rs__tokio-4898.Cargo.lock](swebench/harness/constants/fixtures/tokio-rs__tokio-4898.Cargo.lock)
- [swebench/harness/constants/fixtures/tokio-rs__tokio-6551.Cargo.lock](swebench/harness/constants/fixtures/tokio-rs__tokio-6551.Cargo.lock)
- [swebench/harness/constants/java.py](swebench/harness/constants/java.py)
- [swebench/harness/constants/javascript.py](swebench/harness/constants/javascript.py)
- [swebench/harness/constants/php.py](swebench/harness/constants/php.py)
- [swebench/harness/constants/python.py](swebench/harness/constants/python.py)
- [swebench/harness/constants/ruby.py](swebench/harness/constants/ruby.py)
- [swebench/harness/constants/rust.py](swebench/harness/constants/rust.py)
- [swebench/harness/dockerfiles/c.py](swebench/harness/dockerfiles/c.py)
- [swebench/harness/log_parsers/__init__.py](swebench/harness/log_parsers/__init__.py)
- [swebench/harness/log_parsers/java.py](swebench/harness/log_parsers/java.py)
- [swebench/harness/log_parsers/javascript.py](swebench/harness/log_parsers/javascript.py)
- [swebench/harness/log_parsers/python.py](swebench/harness/log_parsers/python.py)
- [swebench/harness/test_spec/create_scripts.py](swebench/harness/test_spec/create_scripts.py)
- [swebench/harness/test_spec/javascript.py](swebench/harness/test_spec/javascript.py)
- [swebench/versioning/extract_web/get_versions_pydicom.py](swebench/versioning/extract_web/get_versions_pydicom.py)
- [tests/test_log_parsers_java.py](tests/test_log_parsers_java.py)

</details>



SWE-bench provides a robust evaluation framework that extends beyond Python to include **JavaScript, Java, Go, Rust, Ruby, PHP, and C**. This multi-language support is implemented through a modular architecture involving language-specific Docker infrastructure, test execution scripts, and specialized log parsers.

## Dispatch Mechanism

The evaluation harness determines how to process a task instance based on the repository's primary language. This dispatching happens at multiple layers of the pipeline.

### Repository Mapping
The system uses the repository name to determine the file extensions and language-specific logic to apply. This is primarily handled through internal mapping registries.

*   **Extension Mapping**: Used to identify relevant files for context and patching.
*   **Test Specification Dispatch**: The `make_test_spec` function in `swebench/harness/test_spec/test_spec.py` uses language-specific script generators based on the instance metadata.
*   **Log Parser Dispatch**: The `MAP_REPO_TO_PARSER` registry in `swebench/harness/log_parsers/__init__.py` routes raw execution logs to the correct parsing function.

### Data Flow for Multi-Language Evaluation

The following diagram illustrates how an instance is processed through language-specific paths:

**Multi-Language Execution Pipeline**
```mermaid
graph TD
    subgraph "Input Space"
        A["Task Instance"] --> B{"Language Check"}
    end

    subgraph "Test Specification Layer"
        B -- "Python" --> C1["make_eval_script_list_py"]
        B -- "JavaScript" --> C2["make_eval_script_list_js"]
        B -- "Other (Go/Rust/C/...)" --> C3["make_eval_script_list_common"]
    end

    subgraph "Execution Layer"
        C1 --> D["Docker Container"]
        C2 --> D
        C3 --> D
        D --> E["Raw Test Logs"]
    end

    subgraph "Grading Layer"
        E --> F{"MAP_REPO_TO_PARSER"}
        F -- "google/gson" --> G1["parse_log_maven"]
        F -- "Automattic/wp-calypso" --> G2["parse_log_calypso"]
        F -- "redis/redis" --> G3["parse_log_c"]
        G1 & G2 & G3 --> H["TestStatus Map"]
    end
```
Sources: [swebench/harness/test_spec/javascript.py:88-105](), [swebench/harness/log_parsers/java.py:150-157](), [swebench/harness/log_parsers/javascript.py:65-67]()

---

## Language-Specific Configurations

Each language defines its own constants, installation procedures, and testing commands within the `swebench/harness/constants/` directory.

### Python Support
Python remains the most detailed implementation, supporting complex environment managers like `conda` and `pip`.
*   **Frameworks**: Supports `pytest`, `unittest` (Django), and `tox`.
*   **Constants**: Defines `SPECS_SKLEARN`, `SPECS_FLASK`, `SPECS_DJANGO`, etc., which include specific Python versions and package requirements [swebench/harness/constants/python.py:19-177]().

### JavaScript Support
JavaScript evaluation centers around `npm` and `jest`.
*   **Image Assets**: Some JS instances require external image assets, which are downloaded during environment setup using `get_download_img_commands` [swebench/harness/test_spec/javascript.py:71-84]().
*   **Custom Commands**: Repositories like `wp-calypso` use specialized test command generators to handle complex monorepo structures [swebench/harness/test_spec/javascript.py:14-62]().

### Java Support
Java support covers `Maven`, `Ant`, and `Gradle` build systems.
*   **Build Interception**: For frameworks like `Ant` or `Gradle`, SWE-bench injects custom XML or Groovy snippets to ensure test results are printed in a parsable format [swebench/harness/constants/java.py:5-31]().
*   **Maven Specifics**: Since `mvn test` often suppresses passed test names, the harness runs tests individually and parses the `BUILD SUCCESS/FAILURE` status [swebench/harness/log_parsers/java.py:6-20]().

### Rust Support and Cargo.lock Fixtures
Rust evaluation utilizes `cargo`. A unique challenge in Rust is dependency reproducibility across versions.
*   **Cargo.lock Fixtures**: For specific instances (e.g., `tokio`, `axum`), SWE-bench stores pre-generated `Cargo.lock` files as fixtures [swebench/harness/constants/rust.py:4-10]().
*   **Pre-install Scripts**: The function `_write_cargo_lock_script` generates commands to write these fixtures into the testbed before compilation [swebench/harness/constants/rust.py:4-10]().

---

## Log Parsing Architecture

The `log_parser` layer is responsible for converting unstructured stdout/stderr from various test runners into a uniform `dict[str, TestStatus]`.

| Language | Framework/Parser | Key Logic |
| :--- | :--- | :--- |
| **Python** | `parse_log_pytest` | Extracts status from lines starting with `PASSED`, `FAILED`, or `ERROR` [swebench/harness/log_parsers/python.py:7-26](). |
| **Java** | `parse_log_gradle_custom` | Handles race conditions where test names and statuses are interleaved due to concurrent output [swebench/harness/log_parsers/java.py:85-108](). |
| **JavaScript** | `parse_log_jest` | Parses verbose Jest output, handling suite indentation to build full test names [swebench/harness/log_parsers/javascript.py:182-190](). |
| **C** | `parse_log_redis` | Specialized for Redis TCL test suite output. |

### Handling Interleaved Logs (Java Example)
In high-concurrency environments like Gradle, logs can become interleaved. The `parse_log_gradle_custom` function uses a stateful approach to track `pending_test_name` across lines [swebench/harness/log_parsers/java.py:108-140]().

**Stateful Log Parsing Logic**
```mermaid
graph TD
    L["Read Log Line"] --> C{"Match Pattern?"}
    C -- "Name + Status" --> S["Update test_status_map"]
    C -- "Name Only" --> P["Set pending_test_name"]
    C -- "Status Only" --> PS{"pending_test_name set?"}
    PS -- "Yes" --> S
    PS -- "No" --> W["Warning"]
```
Sources: [swebench/harness/log_parsers/java.py:85-147](), [tests/test_log_parsers_java.py:30-45]()

---

## Docker Infrastructure

Multi-language support is underpinned by language-specific base Dockerfiles. These are defined in `swebench/harness/dockerfiles/`.

*   **C Environment**: Based on `ubuntu:22.04`, installs `build-essential`, `cmake`, `tcl`, and other native build tools [swebench/harness/dockerfiles/c.py:1-31]().
*   **Rust Environment**: Installs specific Rust toolchains (e.g., 1.81, 1.84) as defined in the `docker_specs` for each instance [swebench/harness/constants/rust.py:15, 109]().
*   **User Management**: All multi-language Dockerfiles create a `nonroot` user to ensure consistent permissions during test execution [swebench/harness/dockerfiles/c.py:30]().

Sources: [swebench/harness/dockerfiles/c.py:1-40](), [swebench/harness/constants/rust.py:13-32]()

---

# Page: Versioning System

# Versioning System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [swebench/__init__.py](swebench/__init__.py)
- [swebench/collect/__init__.py](swebench/collect/__init__.py)
- [swebench/harness/__init__.py](swebench/harness/__init__.py)
- [swebench/versioning/__init__.py](swebench/versioning/__init__.py)
- [swebench/versioning/constants.py](swebench/versioning/constants.py)
- [swebench/versioning/get_versions.py](swebench/versioning/get_versions.py)

</details>



The Versioning System is a critical subsystem in SWE-bench, responsible for managing environment specifications across multiple programming languages, repositories, and versions. It provides the mapping between task instances and their exact execution environments, ensuring reproducible evaluation by specifying package dependencies, build commands, test commands, and Docker runtime configurations.

## System Architecture

The versioning system serves as a central registry that connects task instances to their precise environment configurations. It operates as a lookup table that maps `(repository, version)` tuples to detailed specifications, which are then used to generate Docker images and execution scripts.

```mermaid
graph TB
    subgraph "Input Sources"
        INSTANCE["SWEbenchInstance<br/>repo + version + base_commit"]
        WEB["Web Sources<br/>GitHub/PyPI"]
        BUILD["Build Configs<br/>setup.py/package.json"]
    end
    
    subgraph "Version Discovery"
        GET_VER["get_version()<br/>Resolve version string"]
        PATTERNS["MAP_REPO_TO_VERSION_PATTERNS<br/>Regex patterns"]
        PATHS["MAP_REPO_TO_VERSION_PATHS<br/>File locations"]
        
        PATTERNS --> GET_VER
        PATHS --> GET_VER
    end
    
    subgraph "Central Registry"
        SPECS_DB["MAP_REPO_VERSION_TO_SPECS<br/>{repo: {version: specs}}"]
        
        subgraph "Language Modules"
            PY_SPECS["Python Specs<br/>MAP_REPO_VERSION_TO_SPECS_PY"]
            JS_SPECS["JavaScript Specs<br/>MAP_REPO_VERSION_TO_SPECS_JS"]
            JAVA_SPECS["Java Specs<br/>MAP_REPO_VERSION_TO_SPECS_JAVA"]
            GO_SPECS["MAP_REPO_VERSION_TO_SPECS_GO"]
            C_SPECS["MAP_REPO_VERSION_TO_SPECS_C"]
            OTHER["Ruby/Rust/PHP Specs"]
        end
    end
    
    subgraph "Specification Components"
        INSTALL["install commands"]
        BUILD_CMD["build commands"]
        TEST_CMD["test_cmd"]
        DOCK["docker_specs"]
        PRE["pre_install"]
        ENV_VARS["env_vars"]
    end
    
    subgraph "Script Generation"
        ENV_SCRIPT["make_env_script_list()<br/>Environment setup"]
        REPO_SCRIPT["make_repo_script_list()<br/>Repository preparation"]
        EVAL_SCRIPT["make_eval_script_list()<br/>Test execution"]
    end
    
    subgraph "Output"
        TESTSPEC["TestSpec object<br/>Complete specification"]
        DOCKER_IMGS["Docker Images<br/>base/env/instance"]
    end
    
    INSTANCE --> GET_VER
    WEB --> GET_VER
    BUILD --> GET_VER
    
    GET_VER --> SPECS_DB
    
    PY_SPECS --> SPECS_DB
    JS_SPECS --> SPECS_DB
    JAVA_SPECS --> SPECS_DB
    GO_SPECS --> SPECS_DB
    C_SPECS --> SPECS_DB
    OTHER --> SPECS_DB
    
    SPECS_DB --> INSTALL
    SPECS_DB --> BUILD_CMD
    SPECS_DB --> TEST_CMD
    SPECS_DB --> DOCK
    SPECS_DB --> PRE
    SPECS_DB --> ENV_VARS
    
    INSTALL --> ENV_SCRIPT
    BUILD_CMD --> REPO_SCRIPT
    TEST_CMD --> EVAL_SCRIPT
    DOCK --> ENV_SCRIPT
    PRE --> ENV_SCRIPT
    
    ENV_SCRIPT --> TESTSPEC
    REPO_SCRIPT --> TESTSPEC
    EVAL_SCRIPT --> TESTSPEC
    
    TESTSPEC --> DOCKER_IMGS
```

Sources: [swebench/__init__.py:7-12](), [swebench/__init__.py:54-68](), [swebench/versioning/get_versions.py:58-103](), [swebench/versioning/constants.py:2-56]()

## Central Configuration Database

The core of the versioning system is `MAP_REPO_VERSION_TO_SPECS`, a nested dictionary structure that maps repository names to version-specific configurations. This constant is exported from the main package and used throughout the evaluation harness.

```mermaid
graph LR
    subgraph "MAP_REPO_VERSION_TO_SPECS Structure"
        ROOT["MAP_REPO_VERSION_TO_SPECS"]
        
        subgraph "Repository Level"
            REPO1["'astropy/astropy'"]
            REPO2["'django/django'"]
            REPO3["'redis/redis'"]
            REPON["'...'"]
        end
        
        subgraph "Version Level"
            V1["'3.0'"]
            V2["'3.1'"]
            V3["'4.0'"]
        end
        
        subgraph "Specification Fields"
            INST["install: list[str]"]
            BUILD["build: list[str]"]
            TEST["test_cmd: list[str]"]
            DOCK["docker_specs: dict"]
            PRE["pre_install: list[str]"]
            ENV["env_vars: dict"]
            PIP["pip_packages: list[str]"]
            PKGS["packages: str"]
        end
    end
    
    ROOT --> REPO1
    ROOT --> REPO2
    ROOT --> REPO3
    ROOT --> REPON
    
    REPO1 --> V1
    REPO1 --> V2
    REPO2 --> V3
    
    V1 --> INST
    V1 --> BUILD
    V1 --> TEST
    V1 --> DOCK
    V1 --> PRE
    V1 --> ENV
    V1 --> PIP
    V1 --> PKGS
```

The database is assembled from language-specific modules and exported as a single constant:

| Export Symbol | Source Module | Purpose |
|---------------|---------------|---------|
| `MAP_REPO_VERSION_TO_SPECS` | `swebench.harness.constants` | Main export point |
| `MAP_REPO_VERSION_TO_SPECS_PY` | `swebench.harness.constants.python` | Python repositories |
| `MAP_REPO_VERSION_TO_SPECS_JS` | `swebench.harness.constants.javascript` | JavaScript repositories |
| `MAP_REPO_VERSION_TO_SPECS_JAVA` | `swebench.harness.constants.java` | Java repositories |
| `MAP_REPO_VERSION_TO_SPECS_GO` | `swebench.harness.constants.go` | Go repositories |
| `MAP_REPO_VERSION_TO_SPECS_C` | `swebench.harness.constants.c` | C/C++ repositories |

Sources: [swebench/__init__.py:7-12](), [swebench/harness/constants.py:1-end]()

## Version Discovery

The versioning system provides functions to discover and resolve version strings from various sources. These functions support two primary strategies: web scraping and build configuration parsing.

### Version Discovery Logic

The `get_version` function is the primary entry point for looking up an instance's version. It can either look up the version by searching GitHub at the instance's base commit or by building the repository locally and parsing the build artifacts.

```mermaid
graph TB
    subgraph "Version Discovery Functions"
        GET_VER["get_version(instance, is_build, path_repo)<br/>Main entry point"]
        FROM_WEB["get_versions_from_web(data)<br/>Scrape online sources"]
        FROM_BUILD["get_versions_from_build(data)<br/>Parse build configs"]
        FIND_TEXT["_find_version_in_text(text, instance)<br/>Regex matching"]
    end
    
    subgraph "Repository-Specific Patterns"
        PATTERNS["MAP_REPO_TO_VERSION_PATTERNS<br/>Regex patterns by repo"]
        PATHS["MAP_REPO_TO_VERSION_PATHS<br/>File paths by repo"]
    end
    
    subgraph "Version Sources"
        GITHUB["GitHub Raw URL"]
        BUILD_FILES["Local Files (is_build=True)"]
    end
    
    subgraph "Output"
        MAP_VER["map_version_to_task_instances()<br/>Link versions to instances"]
    end
    
    PATTERNS --> FIND_TEXT
    PATHS --> GET_VER
    
    GITHUB --> GET_VER
    BUILD_FILES --> GET_VER
    
    GET_VER --> FIND_TEXT
    FIND_TEXT --> GET_VER
    
    GET_VER --> MAP_VER
```

The `MAP_REPO_TO_VERSION_PATTERNS` and `MAP_REPO_TO_VERSION_PATHS` constants provide repository-specific configuration for version discovery:

| Constant | Purpose | Structure |
|----------|---------|-----------|
| `MAP_REPO_TO_VERSION_PATTERNS` | Regex patterns to extract version strings | `{repo: [pattern1, pattern2, ...]}` |
| `MAP_REPO_TO_VERSION_PATHS` | File paths where versions are defined | `{repo: [path1, path2, ...]}` |

Sources: [swebench/versioning/get_versions.py:32-57](), [swebench/versioning/get_versions.py:58-103](), [swebench/versioning/get_versions.py:106-128](), [swebench/versioning/constants.py:2-22](), [swebench/versioning/constants.py:25-56]()

## Implementation Details

### Version Extraction from Text
The `_find_version_in_text` function applies regex patterns defined in `MAP_REPO_TO_VERSION_PATTERNS` to text extracted from version files. It includes special handling for repositories like `pyvista/pyvista` to correctly parse complex version strings.

Sources: [swebench/versioning/get_versions.py:32-57]()

### Version Resolution Strategy
1. **Local Build**: If `is_build` is `True`, `get_version` searches for version files at `path_repo` using paths from `MAP_REPO_TO_VERSION_PATHS`.
2. **Web Lookup**: Otherwise, it constructs a URL using `SWE_BENCH_URL_RAW` (set to `https://raw.githubusercontent.com/`), the repository name, and the base commit to fetch the version file directly from GitHub.

Sources: [swebench/versioning/get_versions.py:58-103](), [swebench/versioning/constants.py:58-58]()

### Batch Processing
`map_version_to_task_instances` takes a list of task instances and returns a mapping from version strings to lists of instances. If instances already have a "version" key, it uses it; otherwise, it calls `get_version` for each instance.

Sources: [swebench/versioning/get_versions.py:106-128]()

## Reproducible Environments

Versioning ensures reproducibility by pinning the environment to a specific state. When an instance is processed:
1. The `base_commit` determines the exact state of the code.
2. The `version` string (discovered via `get_version`) selects the correct specification from `MAP_REPO_VERSION_TO_SPECS`.
3. The specification defines the exact `install` commands, `pip_packages`, and `docker_specs` (e.g., `python_version`, `conda_version`) required to recreate the environment as it existed when that version was current.

Sources: [swebench/versioning/get_versions.py:156-190](), [swebench/harness/constants.py:1-end]()

---

# Page: Data Collection System

# Data Collection System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [swebench/collect/README.md](swebench/collect/README.md)
- [swebench/collect/build_dataset.py](swebench/collect/build_dataset.py)
- [swebench/collect/get_tasks_pipeline.py](swebench/collect/get_tasks_pipeline.py)
- [swebench/collect/make_lite/criteria.py](swebench/collect/make_lite/criteria.py)
- [swebench/collect/print_pulls.py](swebench/collect/print_pulls.py)
- [swebench/collect/utils.py](swebench/collect/utils.py)
- [tests/test_collect_cli.py](tests/test_collect_cli.py)
- [tests/test_data/pvlib.jsonl](tests/test_data/pvlib.jsonl)

</details>



## Purpose and Scope

The Data Collection system extracts task instances from GitHub repositories by mining closed pull requests (PRs) and their associated issues. This system forms the foundation of SWE-bench by converting real-world software engineering work into structured evaluation tasks.

This page provides an overview of the collection pipeline architecture and data flow. For detailed information about specific components, see:
- [GitHub Data Pipeline](#5.1) — PR extraction, API interaction, and rate limiting.
- [Task Instance Construction](#5.2) — Converting PRs to task instances, patch extraction, and validation.

For information about what happens after collection (dataset preparation for training/evaluation), see [Dataset Preparation](#6).

**Sources:** [swebench/collect/README.md:1-65]()

## Overview

The collection pipeline automatically extracts task instances from GitHub repositories by:

1.  **Mining Pull Requests**: Retrieving all closed PRs from target repositories using the GitHub API via the `Repo` class [swebench/collect/utils.py:34-49]().
2.  **Extracting Metadata**: Identifying resolved issues, problem statements, and code patches [swebench/collect/build_dataset.py:21-48]().
3.  **Validating Instances**: Filtering for PRs with valid test modifications and merged status [swebench/collect/build_dataset.py:51-80]().
4.  **Generating Outputs**: Creating structured JSONL files containing task instances [swebench/collect/build_dataset.py:142-181]().

The pipeline is primarily designed for PyPI packages [swebench/collect/README.md:16-16]() and can process multiple repositories in parallel using multiple GitHub API tokens to maximize throughput [swebench/collect/get_tasks_pipeline.py:118-139]().

**Key Components:**
- `print_pulls.py`: Extracts PR metadata from GitHub [swebench/collect/print_pulls.py:23-50]().
- `build_dataset.py`: Converts raw PR metadata into structured task instances [swebench/collect/build_dataset.py:97-188]().
- `get_tasks_pipeline.py`: Orchestrates multi-repository collection across parallel processes [swebench/collect/get_tasks_pipeline.py:97-140]().
- `utils.py`: Contains the `Repo` class and shared extraction logic [swebench/collect/utils.py:34-34]().

**Sources:** [swebench/collect/print_pulls.py:1-139](), [swebench/collect/build_dataset.py:1-197](), [swebench/collect/get_tasks_pipeline.py:1-168]()

## Collection Pipeline Architecture

The following diagram shows the complete collection pipeline from GitHub repositories to task instance files, bridging the Natural Language Space (Issues/PR descriptions) to the Code Entity Space (Patches/Commits).

### Collection Data Flow
```mermaid
graph TB
    subgraph "Input_Sources"
        REPOS["Repository List<br/>(owner/name)"]
        TOKENS["GITHUB_TOKENS<br/>(Environment Var)"]
    end
    
    subgraph "Pipeline_Orchestration [get_tasks_pipeline.py]"
        GTP["main()"]
        SPLIT["split_instances()<br/>Distribute by Token"]
        POOL["multiprocessing.Pool<br/>Parallel Workers"]
    end
    
    subgraph "PR_Extraction [print_pulls.py]"
        PP["log_all_pulls()"]
        REPO_CLASS["Repo Class<br/>(utils.py)"]
        GET_PULLS["get_all_loop()<br/>Paginated API"]
        EXTRACT_ISS["extract_resolved_issues()<br/>Regex Keyword Match"]
        PR_FILE["repo-prs.jsonl<br/>(Raw Metadata)"]
    end
    
    subgraph "Task_Construction [build_dataset.py]"
        BD["main()"]
        VALIDATE["is_valid_pull()<br/>(Merged + Issues)"]
        CREATE["create_instance()"]
        PATCHES["extract_patches()<br/>(unidiff)"]
        PROB["extract_problem_statement_and_hints()"]
    end
    
    subgraph "Output_Files"
        ALL_FILE["jsonl.all<br/>(Training Set)"]
        EVAL_FILE["jsonl<br/>(Eval Set w/ Tests)"]
    end
    
    REPOS --> GTP
    TOKENS --> GTP
    GTP --> SPLIT
    SPLIT --> POOL
    POOL --> PP
    POOL --> BD
    
    PP --> REPO_CLASS
    REPO_CLASS --> GET_PULLS
    GET_PULLS --> EXTRACT_ISS
    EXTRACT_ISS --> PR_FILE
    
    PR_FILE --> BD
    BD --> VALIDATE
    VALIDATE --> CREATE
    CREATE --> PATCHES
    CREATE --> PROB
    PATCHES --> ALL_FILE
    PROB --> ALL_FILE
    ALL_FILE --> EVAL_FILE
```

**Sources:** [swebench/collect/get_tasks_pipeline.py:41-95](), [swebench/collect/print_pulls.py:23-50](), [swebench/collect/build_dataset.py:97-188](), [swebench/collect/utils.py:34-233]()

## Data Flow and Task Instance Structure

The pipeline transforms GitHub PRs through several validation stages to produce structured task instances.

### Natural Language to Code Mapping
The pipeline maps natural language descriptions (Problem Statements) to specific code entities (Patches and Base Commits).

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        ISSUE["GitHub Issue<br/>(Title + Body)"]
        HINTS["Issue Comments<br/>(Pre-PR)"]
    end

    subgraph "Mapping_Logic"
        KW["PR_KEYWORDS<br/>(close, fix, resolve)"]
        REG["extract_resolved_issues()"]
    end

    subgraph "Code_Entity_Space"
        BASE["base_commit<br/>(Git SHA)"]
        PATCH["patch<br/>(Gold Solution)"]
        TEST["test_patch<br/>(Test Suite Δ)"]
    end

    ISSUE --> REG
    KW --> REG
    REG --> BASE
    REG --> PATCH
    HINTS --> PROB["problem_statement"]
    ISSUE --> PROB
    PROB --> INSTANCE["SWEbenchInstance"]
    BASE --> INSTANCE
    PATCH --> INSTANCE
    TEST --> INSTANCE
```

**Task Instance Structure:**
A task instance is a JSON object defined by the `create_instance` function [swebench/collect/build_dataset.py:21-48]():

| Field | Type | Description |
| :--- | :--- | :--- |
| `repo` | `str` | The `owner/repo` full name [swebench/collect/build_dataset.py:36-36]() |
| `instance_id` | `str` | Unique ID: `owner__repo-pull_number` [swebench/collect/build_dataset.py:38-40]() |
| `base_commit` | `str` | Git SHA of the commit the PR branched from [swebench/collect/build_dataset.py:42-42]() |
| `patch` | `str` | The solution diff (excluding tests) [swebench/collect/build_dataset.py:43-43]() |
| `test_patch` | `str` | The test modifications diff [swebench/collect/build_dataset.py:44-44]() |
| `problem_statement`| `str` | Combined text of linked issues [swebench/collect/build_dataset.py:45-45]() |

**Sources:** [swebench/collect/build_dataset.py:21-48](), [swebench/collect/utils.py:312-333]()

## Multi-Repository Parallel Processing

The pipeline supports efficient collection from multiple repositories using parallel processing with multiple GitHub API tokens.

**Token Distribution Strategy:**
1.  Load all tokens from `GITHUB_TOKENS` environment variable [swebench/collect/get_tasks_pipeline.py:118-122]().
2.  Split repository list into sublists using `split_instances` [swebench/collect/get_tasks_pipeline.py:18-38]().
3.  Spawn a `multiprocessing.Pool` where each worker uses a unique token [swebench/collect/get_tasks_pipeline.py:138-139]().

**Rate Limit Handling:**
-   Each API call is wrapped in `call_api` [swebench/collect/utils.py:50-76]().
-   On `HTTP403ForbiddenError`, the system checks the rate limit and sleeps for 5 minutes if exhausted [swebench/collect/utils.py:64-73]().

**Sources:** [swebench/collect/get_tasks_pipeline.py:18-39](), [swebench/collect/get_tasks_pipeline.py:97-140](), [swebench/collect/utils.py:50-76]()

## Output Files and Their Uses

The collection pipeline generates two primary types of output files [swebench/collect/README.md:21-28]():

| File Type | Purpose | Validation Criteria |
| :--- | :--- | :--- |
| `<repo>-prs.jsonl` | Raw PR metadata | All PRs fetched from GitHub API [swebench/collect/print_pulls.py:43-45]() |
| `<repo>-task-instances.jsonl.all` | Training Data | Must have `patch` and `problem_statement` [swebench/collect/build_dataset.py:67-80]() |
| `<repo>-task-instances.jsonl` | Evaluation Data | Must have a non-empty `test_patch` [swebench/collect/build_dataset.py:83-94]() |

**Sources:** [swebench/collect/build_dataset.py:142-181](), [swebench/collect/README.md:21-28]()

## Filtering and Criteria

The system includes a `make_lite` module for attribute-based filtering of task instances.

**Lite Criteria Functions:**
-   `leq_n_code_lines`: Filters by maximum lines of code changed [swebench/collect/make_lite/criteria.py:145-156]().
-   `leq_n_files`: Filters by maximum number of files modified [swebench/collect/make_lite/criteria.py:158-163]().
-   `contains_image`: Excludes instances containing image or video links [swebench/collect/make_lite/criteria.py:39-74]().
-   `contains_git_commit_hash`: Detects if the problem statement contains specific commit references [swebench/collect/make_lite/criteria.py:8-19]().

**Sources:** [swebench/collect/make_lite/criteria.py:1-180]()

---

# Page: GitHub Data Pipeline

# GitHub Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [swebench/collect/build_dataset.py](swebench/collect/build_dataset.py)
- [swebench/collect/get_tasks_pipeline.py](swebench/collect/get_tasks_pipeline.py)
- [swebench/collect/make_lite/criteria.py](swebench/collect/make_lite/criteria.py)
- [swebench/collect/print_pulls.py](swebench/collect/print_pulls.py)
- [swebench/collect/utils.py](swebench/collect/utils.py)
- [tests/test_collect_cli.py](tests/test_collect_cli.py)
- [tests/test_data/pvlib.jsonl](tests/test_data/pvlib.jsonl)

</details>



## Purpose and Scope

The GitHub Data Pipeline is a critical component of SWE-bench that collects real-world software tasks from GitHub repositories. This pipeline extracts pull requests, identifies associated issues, and transforms them into structured task instances that can be used for evaluation. The pipeline is designed to efficiently handle GitHub API limitations while collecting comprehensive metadata about software changes.

## Pipeline Overview

The GitHub Data Pipeline implements data collection and transformation through three main scripts: `print_pulls.py`, `build_dataset.py`, and `get_tasks_pipeline.py`. The pipeline uses the `Repo` class from `swebench/collect/utils.py` for GitHub API interaction and applies filtering criteria to create high-quality task instances.

### Natural Language to Code Entity Space: Collection Flow
This diagram maps the logical steps of data collection to the specific functions and classes in the codebase.

```mermaid
flowchart LR
    subgraph "GitHub Data Collection [print_pulls.py]"
        GH["GitHub API"] --> RA["Repo.call_api()"]
        RA --> GP["Repo.get_all_pulls()"]
        GP --> LP["log_all_pulls()"]
        LP --> JSONL["{repo}-prs.jsonl"]
    end
    
    subgraph "Task Instance Creation [build_dataset.py]"
        JSONL --> CI["create_instance()"]
        CI --> EP["extract_patches()"]
        CI --> EPSH["extract_problem_statement_and_hints()"]
        EP --> VI["is_valid_instance()"]
        EPSH --> VI
        VI --> HTP["has_test_patch()"]
        HTP --> OUT1["{repo}-task-instances.jsonl"]
        VI --> OUT2["{repo}-task-instances.jsonl.all"]
    end
    
    subgraph "Pipeline Orchestration [get_tasks_pipeline.py]"
        GTP["get_tasks_pipeline.main()"] --> CDF["construct_data_files()"]
        CDF --> PP["print_pulls.main()"]
        CDF --> BD["build_dataset.main()"]
    end
```

Sources: [swebench/collect/print_pulls.py:23-50](), [swebench/collect/build_dataset.py:21-48](), [swebench/collect/get_tasks_pipeline.py:97-140](), [swebench/collect/utils.py:34-76]()

## Key Components

### 1. PR Data Collection (`print_pulls.py`)

The `print_pulls.py` script extracts pull request data using the `Repo` class. It supports both bulk collection and single PR extraction.

*   **`log_all_pulls`**: Iterates over all PRs in a repository, extracts resolved issues, and writes them to a `.jsonl` file [swebench/collect/print_pulls.py:23-50]().
*   **`log_single_pull`**: Fetches a specific PR by number and logs its metadata [swebench/collect/print_pulls.py:52-85]().
*   **`extract_resolved_issues`**: A method of the `Repo` class that searches PR titles, bodies, and commit messages for keywords (e.g., "fixes", "resolves") followed by issue numbers [swebench/collect/utils.py:78-109]().

Sources: [swebench/collect/print_pulls.py:23-85](), [swebench/collect/utils.py:78-109](), [swebench/collect/utils.py:21-31]()

### 2. The `Repo` Class and API Interaction

The `Repo` class in `swebench/collect/utils.py` serves as the primary interface for the GitHub API, wrapping `GhApi`.

*   **`call_api`**: A wrapper that handles rate limiting. If a `HTTP403ForbiddenError` is encountered, it checks the rate limit and sleeps for 5 minutes if exhausted [swebench/collect/utils.py:50-76]().
*   **`get_all_loop`**: A pagination helper that yields values from API endpoints. It continues fetching pages until no more values are returned or a `num_pages` limit is reached [swebench/collect/utils.py:111-170]().

### Natural Language to Code Entity Space: API & Rate Limiting
This diagram illustrates how the system manages GitHub's strict API limits using specific code constructs.

```mermaid
flowchart TD
    subgraph "API_Layer [swebench/collect/utils.py]"
        F["GhApi(token)"] --> G["Repo.call_api()"]
        G --> H{"HTTP403ForbiddenError?"}
        H -->|"Yes"| I["api.rate_limit.get()"]
        H -->|"No"| J["return values"]
        I --> K{"remaining > 0?"}
        K -->|"No"| L["time.sleep(300)"]
        L --> I
        K -->|"Yes"| G
    end
    
    subgraph "Pagination_Logic"
        M["Repo.get_all_loop()"] --> N["yield from values"]
        N --> O["page += 1"]
        O --> G
    end
```

Sources: [swebench/collect/utils.py:50-76](), [swebench/collect/utils.py:111-170]()

### 3. Task Instance Creation (`build_dataset.py`)

This script transforms raw PR JSONL data into task instances.

*   **`is_valid_pull`**: Filters for PRs that are merged and have at least one resolved issue [swebench/collect/build_dataset.py:51-64]().
*   **`create_instance`**: Orchestrates the extraction of patches and problem statements [swebench/collect/build_dataset.py:21-48]().
    *   **`extract_patches`**: Uses the PR's diff URL to separate changes into `patch` (code changes) and `test_patch` (test file changes) [swebench/collect/utils.py:312-333]().
    *   **`extract_problem_statement_and_hints`**: Retrieves the issue text associated with the PR and extracts comments (hints) posted before the PR's first commit [swebench/collect/utils.py:235-266]().
*   **`is_valid_instance`**: Ensures the instance has a non-empty patch and problem statement [swebench/collect/build_dataset.py:67-80]().

Sources: [swebench/collect/build_dataset.py:21-80](), [swebench/collect/utils.py:235-266](), [swebench/collect/utils.py:312-333]()

### 4. Pipeline Orchestration (`get_tasks_pipeline.py`)

This script provides a high-level orchestrator to process multiple repositories in parallel using multiple GitHub tokens.

*   **Multiprocessing**: Uses `multiprocessing.Pool` to spawn workers based on the number of available `GITHUB_TOKENS` [swebench/collect/get_tasks_pipeline.py:118-139]().
*   **`split_instances`**: Divides the list of repositories into sublists, one for each token [swebench/collect/get_tasks_pipeline.py:18-38]().
*   **`construct_data_files`**: The worker function that sequentially runs `print_pulls` and `build_dataset` for a subset of repositories [swebench/collect/get_tasks_pipeline.py:41-95]().

Sources: [swebench/collect/get_tasks_pipeline.py:18-139]()

## Data Formats

### Task Instance Metadata
The final output of the pipeline is a task instance containing the following fields:

| Field | Source | Description |
| :--- | :--- | :--- |
| `repo` | `repo.full_name` | Repository identifier (owner/name) |
| `instance_id` | Calculated | Unique ID: `owner__repo-pull_number` |
| `base_commit` | `pull["base"]["sha"]` | The commit the PR was branched from |
| `patch` | `extract_patches` | The "gold" solution patch (non-test files) |
| `test_patch` | `extract_patches` | The test suite patch (test files) |
| `problem_statement` | `extract_problem_statement_and_hints` | The issue description |
| `hints_text` | `_extract_hints` | Comments on the issue before the PR started |

Sources: [swebench/collect/build_dataset.py:21-48](), [swebench/collect/utils.py:312-333]()

## Specialized Handling

### Django Trac Integration
Django uses a custom issue tracker (Trac) instead of GitHub Issues. The pipeline handles this via `extract_problem_statement_and_hints_django`, which scrapes `code.djangoproject.com` using `BeautifulSoup` to extract ticket descriptions and comments with their respective timestamps [swebench/collect/utils.py:337-407]().

### Lite Criteria Filtering
The `swebench/collect/make_lite/criteria.py` module provides utilities to filter for "Lite" instances, such as:
*   **`leq_n_code_lines`**: Checks if a patch has $\le N$ lines [swebench/collect/make_lite/criteria.py:145-156]().
*   **`contains_issue_reference`**: Checks if the problem statement refers to other issues [swebench/collect/make_lite/criteria.py:77-104]().

Sources: [swebench/collect/utils.py:337-407](), [swebench/collect/make_lite/criteria.py:1-180]()

---

# Page: Task Instance Construction

# Task Instance Construction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [swebench/collect/build_dataset.py](swebench/collect/build_dataset.py)
- [swebench/collect/cleanup/remove_envs.py](swebench/collect/cleanup/remove_envs.py)
- [swebench/collect/get_tasks_pipeline.py](swebench/collect/get_tasks_pipeline.py)
- [swebench/collect/get_top_pypi.py](swebench/collect/get_top_pypi.py)
- [swebench/collect/make_lite/criteria.py](swebench/collect/make_lite/criteria.py)
- [swebench/collect/make_lite/make_lite.py](swebench/collect/make_lite/make_lite.py)
- [swebench/collect/print_pulls.py](swebench/collect/print_pulls.py)
- [swebench/collect/utils.py](swebench/collect/utils.py)
- [swebench/harness/constants/javascript.py](swebench/harness/constants/javascript.py)
- [swebench/harness/test_spec/create_scripts.py](swebench/harness/test_spec/create_scripts.py)
- [swebench/harness/test_spec/javascript.py](swebench/harness/test_spec/javascript.py)
- [swebench/versioning/extract_web/get_versions_pydicom.py](swebench/versioning/extract_web/get_versions_pydicom.py)
- [tests/test_collect_cli.py](tests/test_collect_cli.py)
- [tests/test_data/pvlib.jsonl](tests/test_data/pvlib.jsonl)

</details>



This document describes the `build_dataset.py` module, which converts raw GitHub pull request data into structured task instances. The construction process transforms PR metadata from `print_pulls.py` into standardized task instances with problem statements, code patches, test patches, and validation metadata.

For information about the initial GitHub PR collection, see [GitHub Data Pipeline](#5.1). For dataset variants created from these instances, see [Dataset Variants](#6.3).

## Overview

The `build_dataset.py` module implements the core transformation logic that converts raw PR data from `print_pulls.py` into task instances. The `main()` function processes JSONL files containing PR metadata, applies validation logic via `is_valid_pull()` and `is_valid_instance()`, extracts patches and problem statements, and writes two output files: `.jsonl.all` (all valid instances) and `.jsonl` (instances with test patches).

**Diagram: build_dataset.py Processing Flow**

```mermaid
graph TD
    INPUT["repo-prs.jsonl<br/>(from print_pulls)"]
    MAIN["main()<br/>build_dataset.py:97-188"]
    
    LOAD["for line in open(pr_file)<br/>load PR dict"]
    VALID_PULL["is_valid_pull(pull)<br/>line 51-64"]
    REPO_OBJ["Repo(owner, repo, token)<br/>utils.py:34-48"]
    
    CREATE["create_instance(repo, pull)<br/>line 21-48"]
    EXTRACT_PROB["extract_problem_statement_and_hints()<br/>utils.py:235-266"]
    EXTRACT_PATCH["extract_patches(pull, repo)<br/>utils.py:312-333"]
    
    VALID_INST["is_valid_instance(instance)<br/>line 67-80"]
    HAS_TEST["has_test_patch(instance)<br/>line 83-94"]
    
    ALL_OUT["output.jsonl.all<br/>(all valid instances)"]
    TEST_OUT["output.jsonl<br/>(with test patches)"]
    
    INPUT --> MAIN
    MAIN --> LOAD
    LOAD --> VALID_PULL
    VALID_PULL -->|"merged_at != None<br/>len(resolved_issues) >= 1"| REPO_OBJ
    REPO_OBJ --> CREATE
    
    CREATE --> EXTRACT_PROB
    CREATE --> EXTRACT_PATCH
    EXTRACT_PROB --> VALID_INST
    EXTRACT_PATCH --> VALID_INST
    
    VALID_INST -->|"patch != ''<br/>problem_statement != ''"| ALL_OUT
    VALID_INST --> HAS_TEST
    HAS_TEST -->|"test_patch != ''"| TEST_OUT
```

**Sources:** [swebench/collect/build_dataset.py:97-188](), [swebench/collect/build_dataset.py:21-48](), [swebench/collect/build_dataset.py:51-94](), [swebench/collect/utils.py:34-48](), [swebench/collect/utils.py:235-333]()

## Task Instance Structure

The `create_instance()` function at [swebench/collect/build_dataset.py:21-48]() constructs standardized task instance dictionaries from PR objects. Each instance contains all information needed for evaluation: the problem description, code changes, test changes, and repository metadata.

**Diagram: create_instance() Field Construction**

```mermaid
graph TB
    PR["pull dict<br/>(from GitHub API)"]
    
    subgraph "create_instance() Construction"
        EXTRACT_PATCH["extract_patches(pull, repo)<br/>returns (patch, test_patch)"]
        EXTRACT_PROB["extract_problem_statement_and_hints(pull, repo)<br/>returns (problem_statement, hints)"]
        
        BUILD["Build instance dict:<br/>line 35-48"]
    end
    
    subgraph "Instance Fields"
        REPO["repo: repo.repo.full_name<br/>(e.g. 'django/django')"]
        PULL_NUM["pull_number: pull['number']"]
        INST_ID["instance_id:<br/>repo + '-' + pull_number<br/>replace '/' with '__'"]
        ISSUES["issue_numbers:<br/>pull['resolved_issues']"]
        BASE["base_commit:<br/>pull['base']['sha']"]
        PATCH["patch: str<br/>(non-test files)"]
        TEST_PATCH["test_patch: str<br/>(test files)"]
        PROB["problem_statement: str<br/>(issue title + body)"]
        HINTS["hints_text: str<br/>(pre-commit comments)"]
        CREATED["created_at:<br/>pull['created_at']"]
    end
    
    PR --> EXTRACT_PATCH
    PR --> EXTRACT_PROB
    
    EXTRACT_PATCH --> PATCH
    EXTRACT_PATCH --> TEST_PATCH
    EXTRACT_PROB --> PROB
    EXTRACT_PROB --> HINTS
    
    BUILD --> REPO
    BUILD --> PULL_NUM
    BUILD --> INST_ID
    BUILD --> ISSUES
    BUILD --> BASE
    BUILD --> CREATED
    
    PATCH --> BUILD
    TEST_PATCH --> BUILD
    PROB --> BUILD
    HINTS --> BUILD
```

**Task Instance Field Mapping**

| Field | Type | Source Expression | Example Value |
|-------|------|-------------------|---------------|
| `repo` | str | `repo.repo.full_name` | `"django/django"` |
| `pull_number` | int | `pull["number"]` | `12345` |
| `instance_id` | str | `repo.replace("/", "__") + "-" + str(pull_number)` | `"django__django-12345"` |
| `issue_numbers` | list[str] | `pull["resolved_issues"]` | `["123", "456"]` |
| `base_commit` | str | `pull["base"]["sha"]` | `"abc123..."` |
| `patch` | str | `extract_patches()[0]` | Unified diff (non-test) |
| `test_patch` | str | `extract_patches()[1]` | Unified diff (test files) |
| `problem_statement` | str | `extract_problem_statement_and_hints()[0]` | Issue title + body |
| `hints_text` | str | `extract_problem_statement_and_hints()[1]` | Pre-commit comments |
| `created_at` | str | `pull["created_at"]` | `"2023-01-15T10:30:00Z"` |

**Sources:** [swebench/collect/build_dataset.py:21-48](), [swebench/collect/utils.py:312-333](), [swebench/collect/utils.py:235-266]()

## Problem Statement Extraction

The `extract_problem_statement_and_hints()` function at [swebench/collect/utils.py:235-266]() retrieves problem descriptions from GitHub issues. The `resolved_issues` field comes from `Repo.extract_resolved_issues()` at [swebench/collect/utils.py:78-109](), which scans PR titles, bodies, and commit messages for issue keywords.

**Diagram: extract_problem_statement_and_hints() Flow**

```mermaid
graph TB
    INPUT["pull dict with<br/>pull['resolved_issues']"]
    FUNC["extract_problem_statement_and_hints(pull, repo)<br/>utils.py:235-266"]
    
    DJANGO_CHECK{"repo.name == 'django'?"}
    DJANGO_FUNC["extract_problem_statement_and_hints_django()<br/>utils.py:337-407"]
    
    subgraph "Standard GitHub Issues"
        LOOP["for issue_number in pull['resolved_issues']"]
        API_CALL["repo.api.issues.get(issue_number)<br/>line 251-256"]
        TITLE_BODY["text += issue.title + issue.body<br/>line 259-261"]
        HINTS["_extract_hints(pull, repo, issue_number)<br/>utils.py:269-309"]
    end
    
    subgraph "Django Tickets (Trac)"
        URL["url = 'https://code.djangoproject.com/ticket/{}'"]
        SCRAPE["BeautifulSoup(resp.text)<br/>line 357"]
        EXTRACT_DESC["soup.find('div', id='ticket')<br/>title + body"]
        EXTRACT_COMM["soup.find('div', id='changelog')<br/>comments before first commit"]
    end
    
    OUTPUT["return (problem_statement, hints_text)"]
    
    INPUT --> FUNC
    FUNC --> DJANGO_CHECK
    DJANGO_CHECK -->|"Yes"| DJANGO_FUNC
    DJANGO_CHECK -->|"No"| LOOP
    
    LOOP --> API_CALL
    API_CALL --> TITLE_BODY
    API_CALL --> HINTS
    
    DJANGO_FUNC --> URL
    URL --> SCRAPE
    SCRAPE --> EXTRACT_DESC
    SCRAPE --> EXTRACT_COMM
    
    TITLE_BODY --> OUTPUT
    HINTS --> OUTPUT
    EXTRACT_DESC --> OUTPUT
    EXTRACT_COMM --> OUTPUT
```

**Issue Resolution Keywords**

The `PR_KEYWORDS` set at [swebench/collect/utils.py:21-31]() defines keywords that indicate issue resolution:

```python
PR_KEYWORDS = {
    "close", "closes", "closed",
    "fix", "fixes", "fixed",
    "resolve", "resolves", "resolved"
}
```

Pattern matching in `Repo.extract_resolved_issues()` looks for `<keyword> #<number>` patterns in PR titles, bodies, and commit messages using regex `(\w+)\s+\#(\d+)` [swebench/collect/utils.py:88-103]().

**Hints Extraction**

The `_extract_hints()` function at [swebench/collect/utils.py:269-309]() extracts comments from issues that were posted before the first commit in the PR. This provides contextual information available to the original developer:

1. Get all commits: `repo.api.pulls.list_commits(pull_number)` [swebench/collect/utils.py:281-283]().
2. Get first commit timestamp: `commits[0].commit.author.date` [swebench/collect/utils.py:289]().
3. Get all issue comments: `repo.api.issues.list_comments(issue_number)` [swebench/collect/utils.py:292-294]().
4. Filter comments created before first commit timestamp [swebench/collect/utils.py:298-305]().

**Sources:** [swebench/collect/utils.py:235-266](), [swebench/collect/utils.py:78-109](), [swebench/collect/utils.py:269-309](), [swebench/collect/utils.py:337-407](), [swebench/collect/utils.py:21-31]()

## Patch Separation

The `extract_patches()` function at [swebench/collect/utils.py:312-333]() downloads unified diffs from GitHub and separates them into code patches (`patch_fix`) and test patches (`patch_test`) based on file path patterns using the `unidiff` library.

**Diagram: extract_patches() Implementation**

```mermaid
graph TB
    INPUT["pull dict with pull['diff_url']"]
    DOWNLOAD["requests.get(pull['diff_url']).text<br/>line 323"]
    PATCHSET["PatchSet(patch)<br/>from unidiff library<br/>line 326"]
    
    INIT["patch_test = ''<br/>patch_fix = ''<br/>line 324-325"]
    
    LOOP["for hunk in PatchSet(patch)<br/>line 326"]
    
    CHECK{"any(test_word in hunk.path<br/>for test_word in<br/>['test', 'tests', 'e2e', 'testing'])<br/>line 327-328"}
    
    TEST_APPEND["patch_test += str(hunk)<br/>line 330"]
    FIX_APPEND["patch_fix += str(hunk)<br/>line 332"]
    
    RETURN["return (patch_fix, patch_test)<br/>line 333"]
    
    INPUT --> DOWNLOAD
    DOWNLOAD --> PATCHSET
    PATCHSET --> INIT
    INIT --> LOOP
    
    LOOP --> CHECK
    CHECK -->|"True<br/>(is test file)"| TEST_APPEND
    CHECK -->|"False<br/>(is code file)"| FIX_APPEND
    
    TEST_APPEND --> LOOP
    FIX_APPEND --> LOOP
    LOOP --> RETURN
```

**File Classification Logic**

The function iterates through each hunk (file change) in the unified diff and classifies it based on path string matching [swebench/collect/utils.py:327-328]():

- **Test files**: Path contains `"test"`, `"tests"`, `"e2e"`, or `"testing"` → added to `patch_test`.
- **Code files**: All other paths → added to `patch_fix`.

**Sources:** [swebench/collect/utils.py:312-333]()

## Validation Functions

The `build_dataset.py` module implements three validation functions that filter PRs and instances at different stages of processing.

### is_valid_pull()

The `is_valid_pull()` function at [swebench/collect/build_dataset.py:51-64]() checks PR eligibility before creating an instance:

- `pull["merged_at"]` must not be `None` [swebench/collect/build_dataset.py:60-61]().
- `pull["resolved_issues"]` must contain at least one reference [swebench/collect/build_dataset.py:62-63]().

### is_valid_instance()

The `is_valid_instance()` function at [swebench/collect/build_dataset.py:67-80]() verifies that a constructed instance has complete data:

- `instance["patch"]` must be non-empty [swebench/collect/build_dataset.py:76-77]().
- `instance["problem_statement"]` must be non-empty [swebench/collect/build_dataset.py:78-79]().

### has_test_patch()

The `has_test_patch()` function at [swebench/collect/build_dataset.py:83-94]() determines if an instance includes test modifications:

- `instance["test_patch"]` must not be `None` or empty after stripping whitespace [swebench/collect/build_dataset.py:92-93]().

**Sources:** [swebench/collect/build_dataset.py:51-94]()

## Output Files: .jsonl vs .jsonl.all

The `main()` function writes two output files with different content:

1. **`.jsonl.all`**: Contains all instances that pass `is_valid_instance()` [swebench/collect/build_dataset.py:173-176]().
2. **`.jsonl`**: A subset of `.all` containing only instances that also pass `has_test_patch()` [swebench/collect/build_dataset.py:178-181]().

**Resume Capability**

The `main()` function supports resuming interrupted runs by checking for existing output files at [swebench/collect/build_dataset.py:122-139](). It reads `instance_id` values from the existing `.jsonl.all` file into a `seen_prs` set and skips those PRs during processing [swebench/collect/build_dataset.py:160-162]().

**Sources:** [swebench/collect/build_dataset.py:119-146](), [swebench/collect/build_dataset.py:163-181](), [swebench/collect/build_dataset.py:122-139]()

## Pipeline Orchestration

The `get_tasks_pipeline.py` script at [swebench/collect/get_tasks_pipeline.py:1-168]() orchestrates multi-repository processing with parallel execution across multiple GitHub tokens using `multiprocessing.Pool` [swebench/collect/get_tasks_pipeline.py:138-139]().

**Token Distribution**

The `split_instances()` function at [swebench/collect/get_tasks_pipeline.py:18-38]() divides the repository list across available tokens provided in the `GITHUB_TOKENS` environment variable [swebench/collect/get_tasks_pipeline.py:118-124]().

**Sources:** [swebench/collect/get_tasks_pipeline.py:97-140](), [swebench/collect/get_tasks_pipeline.py:41-95](), [swebench/collect/get_tasks_pipeline.py:18-38]()

## Lite Criteria Filtering

The `swebench/collect/make_lite/criteria.py` module provides functions to filter instances for the "Lite" version of the benchmark, focusing on simplicity and self-containment.

| Function | Logic | Code Pointer |
| :--- | :--- | :--- |
| `leq_n_files` | `len(patch.modified_files) <= n` | [swebench/collect/make_lite/criteria.py:158-164]() |
| `leq_n_hunks` | Sum of hunks across modified files `<= n` | [swebench/collect/make_lite/criteria.py:167-173]() |
| `leq_n_code_lines` | Sum of added and removed lines `<= n` | [swebench/collect/make_lite/criteria.py:145-156]() |
| `contains_image` | Regex match for common image/video extensions | [swebench/collect/make_lite/criteria.py:39-74]() |
| `contains_hyperlinks` | Detects URLs (excluding the repo itself) | [swebench/collect/make_lite/criteria.py:22-37]() |
| `contains_pytest_match_arg` | Checks for `match` argument in `pytest.raises` | [swebench/collect/make_lite/criteria.py:115-143]() |

The `make_lite.py` script applies these filters to the dataset to create a more manageable evaluation set [swebench/collect/make_lite/make_lite.py:49-58]().

**Sources:** [swebench/collect/make_lite/criteria.py:1-180](), [swebench/collect/make_lite/make_lite.py:49-58]()

---

# Page: Dataset Preparation

# Dataset Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [swebench/inference/__init__.py](swebench/inference/__init__.py)
- [swebench/inference/codellama_device_maps.json](swebench/inference/codellama_device_maps.json)
- [swebench/inference/llamao/__init__.py](swebench/inference/llamao/__init__.py)
- [swebench/inference/make_datasets/__init__.py](swebench/inference/make_datasets/__init__.py)
- [swebench/inference/make_datasets/bm25_retrieval.py](swebench/inference/make_datasets/bm25_retrieval.py)
- [swebench/inference/make_datasets/create_text_dataset.py](swebench/inference/make_datasets/create_text_dataset.py)

</details>



## Purpose and Scope

The Dataset Preparation system transforms raw task instances collected from GitHub into training-ready datasets suitable for fine-tuning language models and evaluation. This system sits between the data collection pipeline (see [Task Instance Construction](#5.2)) and the model inference system (see [Model Inference](#7)).

The system performs two primary functions:
1.  **Text Dataset Creation**: Formats task instances with prompts and context for text-to-text training and evaluation.
2.  **Retrieval Augmentation**: Builds searchable indexes and retrieves relevant code context using BM25.

For information about the specific dataset variants produced (Lite, Verified, Multilingual), see [Dataset Variants](#6.3).

**Sources:** [swebench/inference/make_datasets/create_text_dataset.py:3-5](), [swebench/inference/make_datasets/bm25_retrieval.py:11-15]()

## Overview of Dataset Creation Workflow

The dataset preparation pipeline takes `.jsonl` or `.jsonl.all` files produced by the collection system and enhances them with additional context and formatting.

```mermaid
graph TB
    subgraph "Input Sources"
        JSONL_ALL[".jsonl.all Files<br/>All valid instances"]
        JSONL[".jsonl Files<br/>Evaluation candidates"]
    end
    
    subgraph "Enhancement Stage"
        TEXT_PREP["create_text_dataset.py<br/>Text Formatting"]
        BM25_PREP["bm25_retrieval.py<br/>Context Retrieval"]
        
        subgraph "Text Processing"
            PROMPTS["PROMPT_FUNCTIONS<br/>Prompt Templates"]
            FILE_SRC["File Source Selection<br/>oracle/bm25/all"]
            TOKEN["TOKENIZER_FUNCS<br/>Tokenization"]
        end
        
        subgraph "Retrieval Processing"
            INDEX["Lucene indexing<br/>via Pyserini"]
            ENCODE["DOCUMENT_ENCODING_FUNCTIONS<br/>Document Encoding"]
            SEARCH["LuceneSearcher<br/>BM25 Search"]
        end
    end
    
    subgraph "Output Products"
        TEXT_DS["Text-to-Text Datasets<br/>HuggingFace format"]
        RAG_DS["RAG Results<br/>.retrieval.jsonl"]
    end
    
    JSONL_ALL --> TEXT_PREP
    JSONL --> TEXT_PREP
    JSONL_ALL --> BM25_PREP
    JSONL --> BM25_PREP
    
    TEXT_PREP --> PROMPTS
    TEXT_PREP --> FILE_SRC
    TEXT_PREP --> TOKEN
    
    BM25_PREP --> INDEX
    BM25_PREP --> ENCODE
    BM25_PREP --> SEARCH
```

**Dataset Preparation Workflow**: Raw task instances flow through parallel enhancement pipelines. The text preparation path formats instances with prompts, while the retrieval path builds searchable indexes.

**Sources:** [swebench/inference/make_datasets/create_text_dataset.py:15-19](), [swebench/inference/make_datasets/bm25_retrieval.py:146-150]()

## Text Dataset Creation

The `create_text_dataset.py` module transforms raw task instances into training-ready datasets by applying prompt templates, selecting relevant files, and optionally limiting context length through tokenization.

### Core Logic
The main entry point `main` orchestrates the loading of datasets and the processing of splits [swebench/inference/make_datasets/create_text_dataset.py:114-126](). It relies on `add_text_inputs` from `create_instance.py` to populate the `text_inputs` field based on the chosen `prompt_style` and `file_source` [swebench/inference/make_datasets/create_text_dataset.py:188-197]().

### File Source Strategies
The system supports different strategies for selecting context:
*   **Oracle**: Uses actual files modified by the gold patch.
*   **BM25**: Uses top-k files from BM25 retrieval results.
*   **All**: Includes all repository files.

For details on prompt styles, tokenization, and context window management, see [Text Dataset Creation](#6.1).

**Sources:** [swebench/inference/make_datasets/create_text_dataset.py:81-95](), [swebench/inference/make_datasets/create_text_dataset.py:162-177]()

## BM25 Retrieval System

The `bm25_retrieval.py` module builds searchable indexes of repository code and retrieves relevant files using BM25 ranking. This enables creating retrieval-augmented (RAG) datasets.

### Retrieval Architecture

```mermaid
graph LR
    subgraph "Indexing"
        CM["ContextManager<br/>Checkout base_commit"]
        DOCS["build_documents()<br/>Extract file contents"]
        ENC["DOCUMENT_ENCODING_FUNCTIONS<br/>Encoding Strategy"]
    end
    
    subgraph "Pyserini Integration"
        LUCENE["LuceneSearcher<br/>Search Index"]
        P_INDEX["pyserini.index<br/>Index Builder"]
    end
    
    CM --> DOCS
    DOCS --> ENC
    ENC --> P_INDEX
    P_INDEX --> LUCENE
```

**BM25 Retrieval Architecture**: The system uses a `ContextManager` [swebench/inference/make_datasets/bm25_retrieval.py:25-46]() to ensure the repository is at the correct `base_commit` before indexing. It supports multiple encoding strategies, including `file_name_and_contents` and `file_name_and_docs_jedi` [swebench/inference/make_datasets/bm25_retrieval.py:146-150]().

For details on Lucene indexing, search implementation, and concurrency management via `FileLock`, see [BM25 Retrieval System](#6.2).

**Sources:** [swebench/inference/make_datasets/bm25_retrieval.py:46-72](), [swebench/inference/make_datasets/bm25_retrieval.py:196-204]()

## Dataset Variants

The preparation pipeline is used to generate several standard variants of the SWE-bench dataset:

| Variant | Size (Instances) | Description |
| :--- | :--- | :--- |
| **Full** | 2,294 | The complete set of task instances. |
| **Lite** | 534 | A subset filtered for self-containedness and evaluation speed. |
| **Verified** | 500 | Instances manually verified by human engineers. |
| **Multilingual** | 300 | Instances across 9 languages (Java, Go, Rust, etc.). |

For details on filtering criteria and RAG variants (Oracle vs BM25-13K/40K), see [Dataset Variants](#6.3).

**Sources:** [swebench/inference/make_datasets/create_text_dataset.py:103-111](), [swebench/inference/make_datasets/bm25_retrieval.py:526-530]()

---

# Page: Text Dataset Creation

# Text Dataset Creation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [swebench/inference/make_datasets/bm25_retrieval.py](swebench/inference/make_datasets/bm25_retrieval.py)
- [swebench/inference/make_datasets/create_text_dataset.py](swebench/inference/make_datasets/create_text_dataset.py)

</details>



## Purpose and Scope

This page documents the text dataset creation system, which transforms raw SWE-bench task instances into text-to-text formatted training datasets suitable for fine-tuning language models. The system formats problem statements and relevant code context as input text, with corresponding patches as target outputs. For information about extracting raw task instances from GitHub, see [Task Instance Construction](#5.2). For information about the BM25 retrieval system that can provide file context, see [BM25 Retrieval System](#6.2).

**Sources:** [swebench/inference/make_datasets/create_text_dataset.py:1-23]()

## System Overview

The text dataset creation pipeline takes raw SWE-bench instances and converts them into training-ready text-to-text datasets. The core transformation adds formatted input text (combining problem statements with code context) and wraps patches in special tokens. The system supports multiple prompt styles, file selection strategies, and context limitation mechanisms.

```mermaid
graph TB
    subgraph "Input Sources"
        HF_DS["HuggingFace Dataset<br/>or Local Path"]
        RET_FILE["Retrieval Results<br/>(optional .retrieval.jsonl)"]
    end
    
    subgraph "create_text_dataset.py Main Pipeline"
        LOAD["load_dataset() / load_from_disk()<br/>Load instances"]
        SPLIT["Process Each Split<br/>(train/test/validation)"]
        ADD_TEXT["add_text_inputs()<br/>Format prompts + context"]
        EXTRACT["extract_fields()<br/>Create text + patch fields"]
        CREATE_DS["Dataset.from_dict()<br/>Build HF Dataset"]
    end
    
    subgraph "Configuration"
        PROMPT["PROMPT_FUNCTIONS<br/>(from create_instance.py)"]
        FILE_SRC["File Source Strategy<br/>oracle/bm25/all"]
        TOK["TOKENIZER_FUNCS<br/>(from tokenize_dataset.py)"]
    end
    
    subgraph "Output"
        PROGRESS[".progress.jsonl<br/>Intermediate Results"]
        FINAL["Final Dataset<br/>(train/validation/test)"]
        HUB["HuggingFace Hub<br/>(optional)"]
    end
    
    HF_DS --> LOAD
    LOAD --> SPLIT
    RET_FILE --> ADD_TEXT
    SPLIT --> ADD_TEXT
    PROMPT --> ADD_TEXT
    FILE_SRC --> ADD_TEXT
    TOK --> ADD_TEXT
    
    ADD_TEXT --> PROGRESS
    PROGRESS --> EXTRACT
    EXTRACT --> CREATE_DS
    CREATE_DS --> FINAL
    FINAL --> HUB
```

**Diagram: Text Dataset Creation Pipeline**

**Sources:** [swebench/inference/make_datasets/create_text_dataset.py:114-254]()

## Core Components

### Main Entry Point

The `main()` function orchestrates the entire dataset creation process. It validates arguments, loads the source dataset, processes each split, and saves the final output.

**Key Parameters:**
- `dataset_name_or_path`: HuggingFace dataset name or local path [swebench/inference/make_datasets/create_text_dataset.py:115]()
- `splits`: List of splits to process (e.g., ["train", "test"]) [swebench/inference/make_datasets/create_text_dataset.py:116]()
- `prompt_style`: Formatting style for input text (default: "style-3") [swebench/inference/make_datasets/create_text_dataset.py:120]()
- `file_source`: Strategy for selecting files ("oracle", "bm25", or "all") [swebench/inference/make_datasets/create_text_dataset.py:121]()
- `retrieval_file`: Path to BM25 retrieval results (required for file_source="bm25") [swebench/inference/make_datasets/create_text_dataset.py:119]()
- `k`: Maximum number of files to include in context [swebench/inference/make_datasets/create_text_dataset.py:122]()
- `max_context_len`: Maximum token count for context [swebench/inference/make_datasets/create_text_dataset.py:123]()
- `tokenizer_name`: Tokenizer for counting tokens [swebench/inference/make_datasets/create_text_dataset.py:124]()
- `validation_ratio`: Proportion of train split for validation (default: 0.01) [swebench/inference/make_datasets/create_text_dataset.py:117]()
- `output_dir`: Local output directory (if not pushing to Hub) [swebench/inference/make_datasets/create_text_dataset.py:118]()
- `push_to_hub_user`: HuggingFace username for Hub upload [swebench/inference/make_datasets/create_text_dataset.py:125]()

**Sources:** [swebench/inference/make_datasets/create_text_dataset.py:114-254](), [swebench/inference/make_datasets/create_text_dataset.py:256-320]()

### Data Loading Functions

The system provides utilities for loading instances from various file formats:

```mermaid
graph LR
    INPUT["Input Files"]
    LOAD_JSONL["load_jsonl_file()"]
    INST_GEN["instances_generator()"]
    
    subgraph "Supported Formats"
        JSONL[".jsonl files"]
        JSONL_ALL[".jsonl.all files"]
        JSON[".json files"]
    end
    
    INPUT --> LOAD_JSONL
    JSONL --> LOAD_JSONL
    JSONL_ALL --> LOAD_JSONL
    JSON --> LOAD_JSONL
    LOAD_JSONL --> INST_GEN
    INST_GEN --> OUTPUT["List of Instances"]
```

**Diagram: Data Loading Pipeline**

The `load_jsonl_file()` function handles `.jsonl`, `.jsonl.all`, and `.json` formats, parsing each line or loading the entire JSON structure [swebench/inference/make_datasets/create_text_dataset.py:25-35](). The `instances_generator()` function aggregates instances from multiple files with a progress bar [swebench/inference/make_datasets/create_text_dataset.py:38-42]().

**Sources:** [swebench/inference/make_datasets/create_text_dataset.py:25-42]()

### Field Extraction

The `extract_fields()` function transforms processed instances into the final format:

| Input Field | Output Field | Transformation |
|------------|--------------|----------------|
| `text_inputs` | `text` | Strip whitespace, add newlines [swebench/inference/make_datasets/create_text_dataset.py:63]() |
| `patch` | `patch` | Wrap in `<patch>...</patch>` tags [swebench/inference/make_datasets/create_text_dataset.py:67]() |
| All other fields | Same | Pass through unchanged [swebench/inference/make_datasets/create_text_dataset.py:68]() |

The function returns `None` for instances missing `text_inputs` or `patch`, logging a warning [swebench/inference/make_datasets/create_text_dataset.py:60-66]().

**Sources:** [swebench/inference/make_datasets/create_text_dataset.py:58-68]()

## File Source Strategies

The `file_source` parameter controls how relevant code files are selected for inclusion in the input context:

```mermaid
graph TB
    INSTANCE["Task Instance"]
    
    subgraph "File Source Options"
        ORACLE["oracle<br/>Use ground-truth modified files"]
        BM25["bm25<br/>Use BM25 retrieval results"]
        ALL["all<br/>Use all repository files"]
    end
    
    subgraph "Context Limitations"
        K_LIMIT["k parameter<br/>Max number of files"]
        TOKEN_LIMIT["max_context_len<br/>Max token count"]
    end
    
    INSTANCE --> ORACLE
    INSTANCE --> BM25
    INSTANCE --> ALL
    
    ORACLE --> K_LIMIT
    BM25 --> K_LIMIT
    ALL --> K_LIMIT
    
    K_LIMIT --> TOKEN_LIMIT
    TOKEN_LIMIT --> CONTEXT["Final Context"]
```

**Diagram: File Source Strategy Selection**

### Oracle Mode

Uses the ground-truth set of files that were modified in the solution patch. This provides the ideal context but is only suitable for training, not evaluation. The oracle files are already present in each instance's metadata.

**Validation:** Cannot be used with `k` or `max_context_len` parameters [swebench/inference/make_datasets/create_text_dataset.py:86-95]().

### BM25 Mode

Uses files retrieved by the BM25 search system. Requires a `retrieval_file` containing search results from [BM25 Retrieval System](#6.2). This simulates realistic retrieval scenarios where the model must work with imperfect context.

**Validation:** Can be used with `k` and `max_context_len` to limit retrieved context [swebench/inference/make_datasets/create_text_dataset.py:188-197]().

### All Mode

Includes all non-test files from the repository. This provides maximum context but is computationally expensive and may include irrelevant information.

**Validation:** Cannot be used with `k` or `max_context_len` parameters [swebench/inference/make_datasets/create_text_dataset.py:86-95]().

**Sources:** [swebench/inference/make_datasets/create_text_dataset.py:71-96](), [swebench/inference/make_datasets/create_text_dataset.py:289-295]()

## Prompt Formatting

The `prompt_style` parameter references functions in `PROMPT_FUNCTIONS` from `create_instance.py` [swebench/inference/make_datasets/create_text_dataset.py:15-18](). These functions format the problem statement and code context into a coherent input prompt. The default style "style-3" is used for most training scenarios.

The `add_text_inputs()` function (imported from `create_instance.py`) applies the selected prompt style to each instance, combining problem statements, selected code files, and special formatting tokens [swebench/inference/make_datasets/create_text_dataset.py:188-197]().

**Sources:** [swebench/inference/make_datasets/create_text_dataset.py:15-18](), [swebench/inference/make_datasets/create_text_dataset.py:188-197]()

## Context Management

### Token-Based Limiting

When `max_context_len` is specified, the system uses a tokenizer to count tokens and truncate context:

```mermaid
graph LR
    FILES["Selected Files"]
    TOK_FUNC["TOKENIZER_FUNCS[tokenizer_name]"]
    COUNT["Count Tokens"]
    TRUNCATE["Truncate if > max_context_len"]
    OUTPUT["Limited Context"]
    
    FILES --> TOK_FUNC
    TOK_FUNC --> COUNT
    COUNT --> TRUNCATE
    TRUNCATE --> OUTPUT
```

**Diagram: Token-Based Context Limitation**

Available tokenizers are defined in `TOKENIZER_FUNCS` from `tokenize_dataset.py` [swebench/inference/make_datasets/create_text_dataset.py:19](). The system accumulates file contents while tracking token count, stopping when the limit is reached.

**Requirements:**
- Must specify `tokenizer_name` when using `max_context_len` [swebench/inference/make_datasets/create_text_dataset.py:81-91]()
- Cannot be used with "oracle" or "all" file sources [swebench/inference/make_datasets/create_text_dataset.py:86-88]()

**Sources:** [swebench/inference/make_datasets/create_text_dataset.py:81-91](), [swebench/inference/make_datasets/create_text_dataset.py:19]()

### File Count Limiting

The `k` parameter limits the number of files included in context [swebench/inference/make_datasets/create_text_dataset.py:92-95](). For BM25 mode, this uses the top-k ranked files by relevance score.

**Requirements:**
- Cannot be used with "oracle" or "all" file sources [swebench/inference/make_datasets/create_text_dataset.py:93-95]()

**Sources:** [swebench/inference/make_datasets/create_text_dataset.py:92-95](), [swebench/inference/make_datasets/create_text_dataset.py:296-301]()

## Output Dataset Schema

The final dataset contains the following columns for each instance [swebench/inference/make_datasets/create_text_dataset.py:162-177]():

| Column | Type | Description |
|--------|------|-------------|
| `instance_id` | string | Unique identifier (repo__pull_number) |
| `text` | string | Formatted input text (prompt + context) |
| `repo` | string | GitHub repository (owner/name) |
| `base_commit` | string | Git commit hash at task start |
| `problem_statement` | string | Issue description or PR body |
| `hints_text` | string | Additional hints or context |
| `created_at` | string | Task creation timestamp |
| `patch` | string | Target patch wrapped in `<patch>` tags |
| `test_patch` | string | Test modifications (if any) |
| `version` | string | Repository version identifier |
| `FAIL_TO_PASS` | list | Test identifiers that should pass after fix |
| `PASS_TO_PASS` | list | Tests that should remain passing |
| `environment_setup_commit` | string | Commit for environment setup |

**Sources:** [swebench/inference/make_datasets/create_text_dataset.py:162-177]()

## Processing Workflow

```mermaid
sequenceDiagram
    participant User
    participant Main as main()
    participant Validate as validate_arguments()
    participant Load as load_dataset()
    participant AddText as add_text_inputs()
    participant Extract as extract_fields()
    participant Create as Dataset.from_dict()
    participant Save as save/push
    
    User->>Main: Run script with args
    Main->>Validate: Check arguments
    Validate-->>Main: Validated config
    Main->>Load: Load dataset
    Load-->>Main: DatasetDict
    
    loop For each split
        Main->>AddText: Process instances
        Note over AddText: Creates .progress.jsonl
        AddText-->>Main: Progress file path
        Main->>Extract: Read progress file
        Extract->>Extract: Filter valid instances
        Extract-->>Main: Formatted data dict
        Main->>Create: Build HF Dataset
        Create-->>Main: Dataset object
    end
    
    Main->>Main: Create validation split
    Main->>Save: Output dataset
    alt Push to Hub
        Save->>Save: push_to_hub()
    else Save to disk
        Save->>Save: save_to_disk()
    end
    Save-->>Main: Complete
    Main->>Main: Cleanup progress files
    Main-->>User: Success
```

**Diagram: Dataset Creation Sequence**

### Progress Files

During processing, the system writes instances to intermediate `.progress.jsonl` files (one per split). This enables recovery from interruptions and provides incremental output visibility. Progress files are automatically deleted after the final dataset is created [swebench/inference/make_datasets/create_text_dataset.py:185-197](), [swebench/inference/make_datasets/create_text_dataset.py:248-251]().

**Format:** Each line is a JSON object with all instance fields plus the newly added `text_inputs` field.

**Sources:** [swebench/inference/make_datasets/create_text_dataset.py:180-197](), [swebench/inference/make_datasets/create_text_dataset.py:248-251]()

### Validation Split Creation

If `validation_ratio > 0` and a "train" split exists, the system automatically creates a validation split using `train_test_split()` with `seed=42` [swebench/inference/make_datasets/create_text_dataset.py:228-234]().

**Sources:** [swebench/inference/make_datasets/create_text_dataset.py:228-234]()

## Output Filename Construction

The output filename encodes all configuration parameters [swebench/inference/make_datasets/create_text_dataset.py:99-111]():

```
{dataset_name}__{prompt_style}__fs-{file_source}
```

Optional suffixes:
- `__k-{k}` if file count limit specified [swebench/inference/make_datasets/create_text_dataset.py:107-108]()
- `__mcc-{max_context_len}-{tokenizer_name}` if token limit specified [swebench/inference/make_datasets/create_text_dataset.py:109-110]()

**Sources:** [swebench/inference/make_datasets/create_text_dataset.py:99-111]()

## Distribution Options

### Local Storage

When `output_dir` is specified without `push_to_hub_user`, datasets are saved locally using `save_to_disk()` [swebench/inference/make_datasets/create_text_dataset.py:140-150](), [swebench/inference/make_datasets/create_text_dataset.py:246]().

**Deduplication:** If the output path already exists, the script checks for existing splits and aborts if any requested split is already present [swebench/inference/make_datasets/create_text_dataset.py:141-150]().

**Sources:** [swebench/inference/make_datasets/create_text_dataset.py:140-150](), [swebench/inference/make_datasets/create_text_dataset.py:246]()

### HuggingFace Hub

When `push_to_hub_user` is specified, datasets are uploaded to HuggingFace Hub using the `HUGGING_FACE_HUB_TOKEN` [swebench/inference/make_datasets/create_text_dataset.py:75-80](), [swebench/inference/make_datasets/create_text_dataset.py:241-244]().

**Sources:** [swebench/inference/make_datasets/create_text_dataset.py:75-80](), [swebench/inference/make_datasets/create_text_dataset.py:241-244]()

## Error Handling and Validation

### Argument Validation

The `validate_arguments()` function enforces consistency constraints [swebench/inference/make_datasets/create_text_dataset.py:71-96]().

**Validation Rules:**
1. Hub token required when pushing to Hub [swebench/inference/make_datasets/create_text_dataset.py:76-79]()
2. Cannot specify both `output_dir` and `push_to_hub_user` [swebench/inference/make_datasets/create_text_dataset.py:80]()
3. `tokenizer_name` required when using `max_context_len` [swebench/inference/make_datasets/create_text_dataset.py:89-91]()
4. "oracle" and "all" file sources incompatible with `k` or `max_context_len` [swebench/inference/make_datasets/create_text_dataset.py:86-95]()

**Sources:** [swebench/inference/make_datasets/create_text_dataset.py:71-96]()

### Instance Filtering

During processing, instances are filtered based on missing `text_inputs` or `patch` fields [swebench/inference/make_datasets/create_text_dataset.py:58-68](). Invalid instances are logged but don't cause the script to fail.

**Sources:** [swebench/inference/make_datasets/create_text_dataset.py:58-68](), [swebench/inference/make_datasets/create_text_dataset.py:207-224]()

## Integration with Other Systems

```mermaid
graph TB
    subgraph "Upstream Systems"
        COLLECT["Task Instance Collection<br/>(build_dataset.py)"]
        RETRIEVE["BM25 Retrieval<br/>(bm25_retrieval.py)"]
    end
    
    subgraph "create_text_dataset.py"
        CREATE_INST["create_instance.py<br/>PROMPT_FUNCTIONS<br/>add_text_inputs()"]
        TOKENIZE["tokenize_dataset.py<br/>TOKENIZER_FUNCS"]
    end
    
    subgraph "Downstream Usage"
        TRAIN["Model Training<br/>(run_llama.py, etc.)"]
        EVAL["Evaluation Harness<br/>(run_evaluation.py)"]
    end
    
    COLLECT --> CREATE_INST
    RETRIEVE --> CREATE_INST
    CREATE_INST --> TRAIN
    TOKENIZE --> CREATE_INST
    TRAIN --> EVAL
```

**Diagram: System Integration**

The text dataset creation system serves as a bridge between raw task instances and training systems [swebench/inference/make_datasets/create_text_dataset.py:15-19]().

**Sources:** [swebench/inference/make_datasets/create_text_dataset.py:15-19]()

---

# Page: BM25 Retrieval System

# BM25 Retrieval System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [swebench/inference/make_datasets/bm25_retrieval.py](swebench/inference/make_datasets/bm25_retrieval.py)
- [swebench/inference/make_datasets/create_text_dataset.py](swebench/inference/make_datasets/create_text_dataset.py)

</details>



## Purpose and Scope

The BM25 Retrieval System builds searchable indexes of repository code and retrieves relevant context files for each SWE-bench task instance. This system enables the creation of Retrieval-Augmented Generation (RAG) datasets by identifying which files in a repository are most relevant to a given problem statement using the BM25 ranking algorithm via Pyserini.

This page documents the retrieval and indexing infrastructure. For information about how retrieval results are consumed during dataset creation, see [Text Dataset Creation (6.1)](./6.1). For the overall dataset preparation workflow, see [Dataset Preparation (6)](./6).

**Sources:** [swebench/inference/make_datasets/bm25_retrieval.py:1-546]()

## System Overview

The BM25 retrieval system operates in two phases: **indexing** and **searching**. During indexing, it clones repositories, checks out specific commits, encodes files as documents, and builds Lucene indexes. During searching, it queries these indexes using problem statements to retrieve the top-k most relevant files.

### Retrieval Data Flow

```mermaid
graph TB
    subgraph "Input"
        DS["Dataset<br/>(SWE-bench instances)"]
        TOKEN["GITHUB_TOKEN<br/>(environment)"]
    end
    
    subgraph "Indexing Phase"
        CLONE["clone_repo()<br/>Clone repository"]
        CM["ContextManager<br/>Checkout base_commit"]
        BUILD["build_documents()<br/>Encode files"]
        ENCODE["DOCUMENT_ENCODING_FUNCTIONS<br/>file_name_and_contents<br/>file_name_and_documentation<br/>file_name_and_docs_jedi"]
        INDEX["make_index()<br/>Build Pyserini index"]
        
        CLONE --> CM
        CM --> BUILD
        BUILD --> ENCODE
        ENCODE --> INDEX
    end
    
    subgraph "Searching Phase"
        SEARCH["search()<br/>LuceneSearcher"]
        QUERY["problem_statement<br/>(truncated if needed)"]
        HITS["Top-20 hits<br/>docid + score"]
    end
    
    subgraph "Output"
        JSONL["*.retrieval.jsonl<br/>instance_id + hits"]
        TEXT_DS["Text Dataset Creation<br/>create_text_dataset.py"]
    end
    
    DS --> CLONE
    TOKEN --> CLONE
    DS --> QUERY
    INDEX --> SEARCH
    QUERY --> SEARCH
    SEARCH --> HITS
    HITS --> JSONL
    JSONL --> TEXT_DS
```

**Workflow:** For each task instance, the system clones the repository, checks out the `base_commit`, encodes all non-test files using a selected encoding strategy, builds a Lucene index via Pyserini's command-line interface, and then searches the index using the `problem_statement` as the query. Results are saved as JSON lines with instance IDs mapped to ranked file lists.

**Sources:** [swebench/inference/make_datasets/bm25_retrieval.py:461-524](), [swebench/inference/make_datasets/bm25_retrieval.py:196-274](), [swebench/inference/make_datasets/bm25_retrieval.py:309-347]()

## Core Components

### ContextManager Class

The `ContextManager` class manages Git repository state, ensuring that operations are performed at the correct commit.

```mermaid
classDiagram
    class ContextManager {
        +str repo_path
        +str base_commit
        +bool verbose
        +Repo repo
        +__enter__() self
        +get_readme_files() list
        +__exit__(exc_type, exc_val, exc_tb) None
    }
    
    class Repo {
        <<GitPython>>
        +git
    }
    
    ContextManager --> Repo : uses
```

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `__enter__()` | Switch to specified commit | Executes `git reset --hard` and `git clean -fdxq` [swebench/inference/make_datasets/bm25_retrieval.py:56-57]() |
| `get_readme_files()` | Find README files | Filters files starting with "readme" (case-insensitive) [swebench/inference/make_datasets/bm25_retrieval.py:64-68]() |
| `__exit__()` | Cleanup (no-op) | Does not restore original state [swebench/inference/make_datasets/bm25_retrieval.py:70-71]() |

**Sources:** [swebench/inference/make_datasets/bm25_retrieval.py:25-72]()

### Document Encoding Strategies

Three encoding strategies transform source files into searchable documents. These bridge the "Natural Language Space" (queries) to the "Code Entity Space" (repository contents).

```mermaid
graph LR
    subgraph "Code Entity Space"
        FILE["Source File<br/>(filename, relative_path)"]
        AST["AST Entities<br/>(FunctionDef, ClassDef)"]
        JEDI["Jedi Symbols<br/>(script.get_names)"]
    end
    
    subgraph "DOCUMENT_ENCODING_FUNCTIONS"
        FNC["file_name_and_contents<br/>Full file text"]
        FND["file_name_and_documentation<br/>AST-based docstrings"]
        FNDJ["file_name_and_docs_jedi<br/>Jedi-powered docs"]
    end
    
    subgraph "Natural Language Space"
        DOC["Encoded Document<br/>(relative_path + content)"]
    end
    
    FILE --> FNC
    AST --> FND
    JEDI --> FNDJ
    FNC --> DOC
    FND --> DOC
    FNDJ --> DOC
```

| Function | Strategy | Use Case |
|----------|----------|----------|
| `file_name_and_contents` | Returns full file contents [swebench/inference/make_datasets/bm25_retrieval.py:74-79]() | Maximum context, larger indexes |
| `file_name_and_documentation` | Extracts docstrings using `ast` [swebench/inference/make_datasets/bm25_retrieval.py:81-101]() | Python-specific, documentation-focused |
| `file_name_and_docs_jedi` | Uses `jedi` to extract signatures and docs [swebench/inference/make_datasets/bm25_retrieval.py:104-143]() | Advanced Python introspection |

**Encoding Details:**
- **`file_name_and_contents`**: Format is `{relative_path}\n{file_contents}`.
- **`file_name_and_documentation`**: Uses `ast.parse` and `ast.get_docstring`. It walks the AST to find `ast.FunctionDef`, `ast.AsyncFunctionDef`, and `ast.ClassDef` nodes [swebench/inference/make_datasets/bm25_retrieval.py:89-95]().
- **`file_name_and_docs_jedi`**: Uses `jedi.Script` to resolve names and docstrings. It iterates through `script.get_names(all_scopes=True, definitions=True)` and follows imports with `name.goto(follow_imports=True)` [swebench/inference/make_datasets/bm25_retrieval.py:118-125]().

**Sources:** [swebench/inference/make_datasets/bm25_retrieval.py:74-150]()

## Index Building Pipeline

### Repository Management

The `clone_repo()` function clones repositories to a structured directory format, replacing `/` with `__` for filesystem safety [swebench/inference/make_datasets/bm25_retrieval.py:165-170]().

The `build_documents()` function processes all repository files at a specific commit:
1. Enters `ContextManager` to checkout `base_commit`.
2. Gets all non-test files via `list_files(repo_dir, include_tests=False)` [swebench/inference/make_datasets/bm25_retrieval.py:188]().
3. Encodes each file using the selected `document_encoding_func`.
4. Returns a dictionary mapping `relative_path` to `encoded_text`.

**Sources:** [swebench/inference/make_datasets/bm25_retrieval.py:153-194]()

### Pyserini Index Creation

The `make_index()` function builds Lucene indexes via Pyserini's CLI:

```mermaid
graph TB
    INPUT["Input Parameters<br/>repo_dir, commit,<br/>instance_id"]
    
    CHECK{"Index exists?<br/>(index__instance_id/)"}
    RETURN["Return existing<br/>index_path"]
    
    BUILD_DOCS["build_documents()<br/>Generate documents"]
    WRITE["Write documents.jsonl<br/>{id, contents}"]
    
    CMD["subprocess.Popen()<br/>python -m pyserini.index"]
    ARGS["Arguments:<br/>--collection JsonCollection<br/>--threads 2<br/>--storePositions<br/>--storeDocvectors<br/>--storeRaw"]
    
    INDEX_OUT["Output:<br/>index__instance_id/index/"]
    
    INPUT --> CHECK
    CHECK -->|Yes| RETURN
    CHECK -->|No| BUILD_DOCS
    BUILD_DOCS --> WRITE
    WRITE --> CMD
    ARGS --> CMD
    CMD --> INDEX_OUT
```

**Parameters:**
- `--collection JsonCollection`: Input format (JSONL with `id` and `contents`).
- `--storePositions`: Store term positions for phrase queries.
- `--storeDocvectors`: Store document vectors for analysis.
- `--storeRaw`: Store raw document text for retrieval.

**Sources:** [swebench/inference/make_datasets/bm25_retrieval.py:196-274]()

## Search Implementation

### Query Execution with Truncation Fallback

The `search()` function queries Pyserini indexes using problem statements. It includes a fallback mechanism for long queries that exceed Lucene's `maxClauseCount`.

```mermaid
graph TB
    subgraph "Natural Language Space"
        INSTANCE["Task Instance<br/>instance_id<br/>problem_statement"]
        QUERY["Query String<br/>problem_statement[:cutoff]"]
    end
    
    subgraph "Lucene Engine"
        SEARCHER["LuceneSearcher<br/>(index_path)"]
        CHECK{"maxClauseCount<br/>error?"}
        REDUCE["Reduce cutoff<br/>cutoff = int(cutoff * 0.8)"]
    end
    
    subgraph "Code Entity Space"
        HITS["Search Results<br/>k=20, remove_dups=True"]
        DOCS["Top Files<br/>(docid, score)"]
    end
    
    INSTANCE --> QUERY
    QUERY --> SEARCHER
    SEARCHER --> CHECK
    CHECK -->|Yes| REDUCE
    REDUCE --> QUERY
    CHECK -->|No| HITS
    HITS --> DOCS
```

**Implementation Details:**
- **Truncation:** If the search fails with a "maxClauseCount" error, the `cutoff` for the problem statement is reduced to 80% of its current value and the search is retried [swebench/inference/make_datasets/bm25_retrieval.py:328-333]().
- **De-duplication:** Uses `remove_dups=True` in the `searcher.search` call [swebench/inference/make_datasets/bm25_retrieval.py:335]().
- **Result Format:** Returns a list of dictionaries containing `docid` (file path) and `score` [swebench/inference/make_datasets/bm25_retrieval.py:342-345]().

**Sources:** [swebench/inference/make_datasets/bm25_retrieval.py:309-347]()

### Concurrency and Persistence

The `search_indexes()` function processes multiple instances and uses `FileLock` to ensure atomic writes to the shared output file [swebench/inference/make_datasets/bm25_retrieval.py:364-368]().

**Sources:** [swebench/inference/make_datasets/bm25_retrieval.py:349-369]()

## Main Execution Flow

The `main()` function orchestrates the entire process:
1. **Loading:** Loads the dataset and optionally shards it for parallel execution [swebench/inference/make_datasets/bm25_retrieval.py:461-480]().
2. **Filtering:** Calls `get_remaining_instances()` to resume from previous runs [swebench/inference/make_datasets/bm25_retrieval.py:484]().
3. **Indexing:** Iterates through instances, cloning repos and calling `make_index()` [swebench/inference/make_datasets/bm25_retrieval.py:494-503]().
4. **Retrieval:** Calls `search_indexes()` to perform the actual BM25 search [swebench/inference/make_datasets/bm25_retrieval.py:506-511]().
5. **Cleanup:** Removes temporary repository directories [swebench/inference/make_datasets/bm25_retrieval.py:514-517]().

**Sources:** [swebench/inference/make_datasets/bm25_retrieval.py:461-524]()

## Dataset Enrichment

The output of this system is a `.retrieval.jsonl` file. This file is used by `create_text_dataset.py` to populate the context of training/evaluation instances.

- **`add_text_inputs`**: This function in `create_instance.py` (called by `create_text_dataset.py`) loads the retrieval results and fetches the file contents to build the final prompt [swebench/inference/make_datasets/create_text_dataset.py:188-197]().
- **Context Length**: The retrieval results can be limited by parameter `k` (top-k files) or `max_context_len` (token limit) [swebench/inference/make_datasets/create_text_dataset.py:121-124]().

**Sources:** [swebench/inference/make_datasets/create_text_dataset.py:114-198]()

---

# Page: Dataset Variants

# Dataset Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/faq.md](docs/faq.md)
- [docs/guides/datasets.md](docs/guides/datasets.md)
- [docs/guides/quickstart.md](docs/guides/quickstart.md)
- [docs/other_languages/README_CN.md](docs/other_languages/README_CN.md)
- [docs/other_languages/README_JP.md](docs/other_languages/README_JP.md)
- [docs/other_languages/README_TW.md](docs/other_languages/README_TW.md)
- [docs/reference/versioning.md](docs/reference/versioning.md)

</details>



## Purpose and Scope

This page documents the different variants of the SWE-bench dataset, including their characteristics, filtering criteria, instance counts, and intended use cases. Each variant serves a specific purpose in the evaluation ecosystem, from comprehensive benchmarking to efficient development and specialized domains.

For information about collecting raw task instances from GitHub, see [GitHub Data Pipeline](#5.1). For information about creating training-ready text datasets and retrieval augmentation, see [Text Dataset Creation](#6.1) and [BM25 Retrieval System](#6.2).

## Dataset Variant Hierarchy

```mermaid
graph TB
    subgraph "Collection Pipeline"
        PR["GitHub Pull Requests<br/>Raw PR Data"]
        ALL["repo-task-instances.jsonl.all<br/>All Valid Instances<br/>(with issue + gold patch)"]
        TEST["repo-task-instances.jsonl<br/>Test-Modified Instances<br/>(+ test modifications)"]
    end
    
    subgraph "Full Dataset"
        FULL["SWE-bench Full<br/>2,294 instances<br/>12 repositories"]
    end
    
    subgraph "Filtered Variants"
        LITE["SWE-bench Lite<br/>534 instances<br/>Filtered for accessibility"]
        VERIFIED["SWE-bench Verified<br/>500 instances<br/>Engineer-confirmed solvable"]
        MULTI["SWE-bench Multimodal<br/>100 dev / 500 test instances<br/>With screenshots/UI elements"]
        MULTILANG["SWE-bench Multilingual<br/>300 instances<br/>9 languages, 42 repositories"]
    end
    
    subgraph "Distribution"
        HF["HuggingFace Hub<br/>princeton-nlp/* or SWE-bench/*"]
    end
    
    PR --> ALL
    ALL --> TEST
    TEST --> FULL
    
    FULL --> LITE
    FULL --> VERIFIED
    FULL --> MULTI
    
    LITE --> HF
    VERIFIED --> HF
    MULTI --> HF
    MULTILANG --> HF
    FULL --> HF
```

**Sources:** [README.md:30-37](), [docs/faq.md:9-18](), [docs/guides/datasets.md:9-15]()

## Dataset Variants Overview

| Variant | Instance Count | Repositories | Languages | Purpose | Evaluation Access |
|---------|---------------|--------------|-----------|---------|-------------------|
| **SWE-bench Full** | 2,294 | 12 | Python | Comprehensive benchmarking | Public |
| **SWE-bench Lite** | 534 | Subset of Full | Python | Faster iteration, development | Public |
| **SWE-bench Verified** | 500 | Subset of Full | Python | High-quality validated instances | Public |
| **SWE-bench Multimodal** | 100 dev / 500 test | GUI-focused repos | Python | Visual/UI task evaluation | Test split private |
| **SWE-bench Multilingual** | 300 | 42 | 9 languages | Cross-language evaluation | Public |

**Sources:** [docs/faq.md:11-17](), [docs/guides/datasets.md:9-15]()

## SWE-bench Full

The complete SWE-bench dataset containing 2,294 task instances collected from 12 popular Python repositories. It serves as the primary benchmark for evaluating LLMs on real-world software engineering tasks.

### Characteristics
- **Size:** 2,294 task instances [docs/faq.md:13-13]().
- **Repositories:** 12 Python projects from PyPI top packages [docs/guides/datasets.md:11-11]().
- **Instance Structure:** Includes `instance_id`, `repo`, `base_commit`, `patch`, `test_patch`, `problem_statement`, `FAIL_TO_PASS`, and `PASS_TO_PASS` [docs/guides/datasets.md:43-60]().

**Sources:** [README.md:42-51](), [docs/faq.md:13-13](), [docs/guides/datasets.md:43-60]()

## SWE-bench Lite

A curated subset of 534 instances [docs/guides/datasets.md:12-12](), filtered to reduce evaluation cost and complexity while maintaining representativeness.

### Filtering Criteria (`make_lite`)

The filtering logic ensures instances are accessible and self-contained, avoiding complex multi-file edits or external dependencies.

```mermaid
graph LR
    FULL["SWE-bench Full<br/>2,294 instances"]
    
    subgraph "make_lite Filtering"
        F1["Remove: Images,<br/>Hyperlinks, Commit SHAs"]
        F2["Remove: Problem Statement<br/>&lt; 40 words"]
        F3["Remove: Edits<br/>&gt; 1 file"]
        F4["Remove: Patch<br/>&gt; 3 edit hunks"]
        F5["Remove: Creates/Removes<br/>files"]
        F6["Remove: Tests with<br/>error message checks"]
    end
    
    LITE["SWE-bench Lite<br/>534 instances"]
    
    FULL --> F1
    F1 --> F2
    F2 --> F3
    F3 --> F4
    F4 --> F5
    F5 --> F6
    F6 --> LITE
```

### Detailed Filtering Rules
1. **Content Complexity:** Removes instances with embedded images, external hyperlinks, or specific commit SHA references.
2. **Statement Quality:** Requires problem statements to be at least 40 words.
3. **Patch Constraints:** Limits edits to a single file and a maximum of 3 hunks. Instances that create or delete files are excluded.
4. **Test Constraints:** Excludes tests that perform brittle error message string matching.

**Sources:** [docs/faq.md:14-14](), [docs/guides/datasets.md:12-12]()

## SWE-bench Verified

A high-quality subset of 500 instances confirmed by professional software engineers as solvable [README.md:36-37]().

### Characteristics
- **Verification:** Created in collaboration with OpenAI Preparedness [README.md:36-37]().
- **Solvability:** Every instance is confirmed to have a clear problem statement and a verifiable solution.
- **Metadata:** Includes an additional `difficulty` field [docs/guides/datasets.md:63-70]().

**Sources:** [README.md:36-37](), [docs/faq.md:15-15](), [docs/guides/datasets.md:63-70]()

## SWE-bench Multimodal

A specialized variant designed for visual software domains, incorporating screenshots and UI elements [README.md:30-34]().

### Characteristics
- **Size:** 100 development instances and 500 test instances [docs/faq.md:16-16]().
- **Visual Assets:** Includes `image_assets` for the problem statement, gold patch, and test patches [docs/guides/datasets.md:72-82]().
- **Private Evaluation:** The test split is private; evaluation must be performed via the `sb-cli` tool [README.md:34-34]().

**Sources:** [README.md:30-34](), [docs/faq.md:16-16](), [docs/guides/datasets.md:72-85]()

## SWE-bench Multilingual

A cross-language variant expanding the benchmark to 9 programming languages across 42 repositories [docs/faq.md:17-17]().

### Language and Repository Coverage
The multilingual support spans the following languages:
- **Go:** 5 repositories including `caddy`, `terraform`, `prometheus`, `hugo`, and `gin` [swebench/harness/constants/go.py:237-247]().
- **C/C++:** 6 repositories including `redis`, `jq`, `nlohmann/json`, `micropython`, `valkey`, and `fmt` [swebench/harness/constants/c.py:245-256]().
- **Others:** JavaScript/TypeScript, Java, Rust, Ruby, PHP [docs/faq.md:17-17]().

```mermaid
graph TD
    subgraph "Multilingual Repo Dispatch"
        REPO["Repository Name"]
        MAP["MAP_REPO_TO_EXT"]
        PARSER["MAP_REPO_TO_PARSER"]
    end

    REPO --> MAP
    REPO --> PARSER

    subgraph "Language Specs"
        PY["Python (Pytest/Django)"]
        JS["JavaScript (Jest/Mocha)"]
        JAVA["Java (Maven/Gradle)"]
        GO_SPEC["Go (go test)"]
        C_SPEC["C (Redis TCL/Custom)"]
    end

    MAP --> PY
    MAP --> JS
    MAP --> JAVA
    MAP --> GO_SPEC
    MAP --> C_SPEC
```

**Sources:** [docs/faq.md:17-17](), [docs/guides/datasets.md:15-15](), [swebench/harness/constants/go.py:237-247](), [swebench/harness/constants/c.py:245-256]()

## RAG Variants (Retrieval-Augmented Generation)

To support models with limited context windows, SWE-bench provides pre-retrieved context variants using different strategies.

| Variant | Strategy | Context Size | Use Case |
|---------|----------|--------------|----------|
| **Oracle** | Ground Truth | Variable | Upper bound performance; assumes perfect retrieval. |
| **BM25-13K** | BM25 | 13,000 tokens | Small context models. |
| **BM25-27K** | BM25 | 27,000 tokens | Medium context models. |
| **BM25-40K** | BM25 | 40,000 tokens | Large context models. |
| **BM25-50K** | BM25 | 50,000 tokens | Llama-tokenized optimized context. |

### Accessing RAG Datasets
RAG variants are available on Hugging Face and can be loaded directly:
```python
from datasets import load_dataset
# Example: Load BM25 27K variant
dataset = load_dataset('princeton-nlp/SWE-bench_bm25_27K', split='test')
```

**Sources:** [README.md:123-127](), [docs/guides/datasets.md:87-99]()

## Dataset Selection Guide

| Requirement | Recommended Variant |
|-------------|---------------------|
| Comprehensive Research | **SWE-bench Full** |
| Fast Prototyping | **SWE-bench Lite** |
| Reliable Benchmarking | **SWE-bench Verified** |
| Vision-Language Models | **SWE-bench Multimodal** |
| Language Generalization | **SWE-bench Multilingual** |

**Sources:** [docs/guides/datasets.md:9-15](), [docs/faq.md:91-96]()

---

# Page: Model Inference

# Model Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [swebench/inference/llamao/distributed_attention.py](swebench/inference/llamao/distributed_attention.py)
- [swebench/inference/llamao/modeling_flash_llama.py](swebench/inference/llamao/modeling_flash_llama.py)
- [swebench/inference/make_datasets/create_instance.py](swebench/inference/make_datasets/create_instance.py)
- [swebench/inference/make_datasets/eval_retrieval.py](swebench/inference/make_datasets/eval_retrieval.py)
- [swebench/inference/make_datasets/tokenize_dataset.py](swebench/inference/make_datasets/tokenize_dataset.py)
- [swebench/inference/make_datasets/utils.py](swebench/inference/make_datasets/utils.py)
- [swebench/inference/run_api.py](swebench/inference/run_api.py)
- [swebench/inference/run_live.py](swebench/inference/run_live.py)
- [swebench/inference/run_llama.py](swebench/inference/run_llama.py)

</details>



## Purpose and Scope

This document describes the model inference system that runs language models on SWE-bench task instances to generate patch predictions. The system supports a variety of inference modes:
*   **Local Llama Inference**: Optimized execution of Llama-based models (e.g., SWE-Llama) using custom Flash Attention.
*   **API-Based Inference**: Integration with OpenAI and Anthropic APIs for proprietary models.
*   **Live Inference**: Running models on real-time GitHub issues using BM25 retrieval for context.

For information about creating the text datasets used for inference, see [Dataset Preparation](#6). For details on evaluating the generated patches, see [Evaluation System](#3).

## Overview

The inference system provides a complete pipeline for generating software engineering patches:

1.  **Model Loading**: Loads local weights with PEFT adapters or initializes API clients.
2.  **Prompt Construction**: Converts task instances (issue text + codebase) into model prompts.
3.  **Context Retrieval**: Uses BM25 to find relevant files for "live" issues.
4.  **Generation**: Runs inference with configurable parameters and intelligent stopping criteria.
5.  **Output Processing**: Extracts and repairs patches from raw model outputs.

## Architecture

The following diagram illustrates the data flow from a task instance to a generated patch across different inference pathways.

```mermaid
graph TD
    subgraph "Input Space (Natural Language & Metadata)"
        ISSUE["GitHub Issue / Problem Statement"]
        REPO["Repository Codebase"]
        INSTANCE["SWEbenchInstance TypedDict"]
    end

    subgraph "Inference Orchestration"
        RL["run_llama.py"]
        RA["run_api.py"]
        RLIVE["run_live.py"]
    end

    subgraph "Model Execution (Code Entity Space)"
        FLASH["modeling_flash_llama.py<br/>LlamaForCausalLM"]
        API["API Clients<br/>OpenAI / Anthropic"]
        DIST["distributed_attention.py<br/>DistributedAttention"]
    end

    subgraph "Post-Processing"
        EXTRACT["extract_diff()"]
        REPAIR["repair_patch()"]
        MIN["extract_minimal_patch()"]
    end

    ISSUE --> INSTANCE
    REPO --> INSTANCE
    INSTANCE --> RL
    INSTANCE --> RA
    INSTANCE --> RLIVE

    RL --> FLASH
    FLASH --> DIST
    RA --> API
    RLIVE --> RA
    
    FLASH --> EXTRACT
    API --> EXTRACT
    EXTRACT --> REPAIR
    REPAIR --> MIN
    MIN --> PATCH["Final .patch File"]
```

**Architecture Diagram: Inference Pathways**

Sources: [swebench/inference/run_llama.py:1-24]() | [swebench/inference/run_api.py:1-29]() | [swebench/inference/run_live.py:1-45]() | [swebench/inference/make_datasets/utils.py:114-138]()

## Subsystems

### Llama Model Execution
The local execution system is optimized for Llama-based models. It features a custom `LlamaForCausalLM` implementation in `modeling_flash_llama.py` that utilizes Flash Attention for long-context performance. It supports loading PEFT adapters and distributing model layers across multiple GPUs using `DEVICE_MAPS`.

For details, see [Llama Model Execution](#7.1).

Sources: [swebench/inference/run_llama.py:105-154]() | [swebench/inference/llamao/modeling_flash_llama.py:1-54]()

### API-Based Inference
The `run_api.py` script handles inference for models like GPT-4 and Claude. It manages token limits via `MODEL_LIMITS`, tracks costs using `MODEL_COST_PER_INPUT`, and implements robust retry logic using the `tenacity` library. This system also powers `run_live.py`, which allows users to point the system at any GitHub issue URL to generate a fix.

For details, see [API-Based Inference](#7.2).

Sources: [swebench/inference/run_api.py:32-83]() | [swebench/inference/run_live.py:161-170]()

### Inference Utilities
A collection of helper modules supports the inference process:
*   **Prompting**: `create_instance.py` defines `PROMPT_FUNCTIONS` (e.g., `prompt_style_2`) to format issues and code into LLM-ready text.
*   **Tokenization**: `tokenize_dataset.py` provides `TOKENIZER_FUNCS` for Llama and OpenAI (cl100k) encodings.
*   **Retrieval**: `bm25_retrieval.py` enables finding the most relevant files in a repository to fit within context windows.
*   **Patch Repair**: `utils.py` contains logic to fix malformed hunk headers and extract minimal diffs.

For details, see [Inference Utilities](#7.3).

Sources: [swebench/inference/make_datasets/create_instance.py:165-190]() | [swebench/inference/make_datasets/tokenize_dataset.py:31-34]() | [swebench/inference/make_datasets/utils.py:65-86]()

## Data Transformation: From Issue to Code

The inference system bridges the gap between a natural language issue and a code patch by transforming the problem through several stages.

```mermaid
graph LR
    subgraph "Natural Language Space"
        P_STMT["problem_statement<br/>(Issue Description)"]
    end

    subgraph "Retrieval & Context"
        BM25["make_index()<br/>search()"]
        FILES["file_contents<br/>(Relevant Code Entities)"]
    end

    subgraph "Prompt Space"
        ST_2["prompt_style_2()"]
        T_INP["text_inputs<br/>(Prompt String)"]
    end

    subgraph "Code Entity Space"
        GEN["model.generate()"]
        DIFF["model_patch<br/>(Unified Diff)"]
    end

    P_STMT --> BM25
    BM25 --> FILES
    FILES --> ST_2
    P_STMT --> ST_2
    ST_2 --> T_INP
    T_INP --> GEN
    GEN --> DIFF
```

**Diagram: Transformation from NL to Code Patch**

Sources: [swebench/inference/run_live.py:69-158]() | [swebench/inference/make_datasets/create_instance.py:127-136]()

## Summary of Components

| Component | File Path | Role |
| :--- | :--- | :--- |
| **Llama Runner** | `swebench/inference/run_llama.py` | Orchestrates local Llama inference and sharding. |
| **API Runner** | `swebench/inference/run_api.py` | Orchestrates OpenAI/Anthropic inference and cost tracking. |
| **Live Runner** | `swebench/inference/run_live.py` | Handles real-time GitHub issues with retrieval. |
| **Flash Attention** | `swebench/inference/llamao/modeling_flash_llama.py` | Optimized Llama implementation for long context. |
| **Patch Utils** | `swebench/inference/make_datasets/utils.py` | Functions for `extract_diff` and `repair_patch`. |
| **Prompting** | `swebench/inference/make_datasets/create_instance.py` | Logic for building LLM prompts from task data. |

Sources: [swebench/inference/run_llama.py:1-24]() | [swebench/inference/run_api.py:1-29]() | [swebench/inference/run_live.py:1-45]() | [swebench/inference/make_datasets/utils.py:1-21]() | [swebench/inference/make_datasets/create_instance.py:1-18]()

---

# Page: Llama Model Execution

# Llama Model Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [swebench/inference/llamao/distributed_attention.py](swebench/inference/llamao/distributed_attention.py)
- [swebench/inference/llamao/modeling_flash_llama.py](swebench/inference/llamao/modeling_flash_llama.py)
- [swebench/inference/make_datasets/eval_retrieval.py](swebench/inference/make_datasets/eval_retrieval.py)
- [swebench/inference/make_datasets/tokenize_dataset.py](swebench/inference/make_datasets/tokenize_dataset.py)
- [swebench/inference/make_datasets/utils.py](swebench/inference/make_datasets/utils.py)
- [swebench/inference/run_llama.py](swebench/inference/run_llama.py)

</details>



## Purpose and Scope

This page documents the Llama model inference system in SWE-bench, specifically the `run_llama.py` script and supporting components. This covers:

- Loading SWE-Llama models with Flash Attention optimizations.
- PEFT (Parameter-Efficient Fine-Tuning) adapter loading via `PeftModel`.
- Dataset preparation, tokenization, and sharding for parallel inference.
- Text generation with custom `RepeatingTokensCriteria` stopping criteria.
- Patch extraction from model outputs using `extract_diff`.

For information about creating training datasets for these models, see [Text Dataset Creation](6.1). For evaluation of generated patches, see [Evaluation Harness Core](3.1).

Sources: [swebench/inference/run_llama.py:1-468]()

## System Overview

The Llama model execution system generates code patches for SWE-bench task instances using fine-tuned language models. The pipeline consists of four main stages:

### Model Execution Pipeline
```mermaid
flowchart TD
    CLI["Command Line Entry<br/>python -m swebench.inference.run_llama"]
    
    subgraph "1. Model Loading"
        LOAD_MODEL["load_model()<br/>line 105-154"]
        LOAD_TOK["load_tokenizer()<br/>line 157-160"]
        BASE["AutoModelForCausalLM.from_pretrained<br/>LlamaForCausalLM with Flash Attention"]
        PEFT["PeftModel.from_pretrained<br/>Optional PEFT adapters"]
        
        LOAD_MODEL --> BASE
        BASE --> PEFT
    end
    
    subgraph "2. Dataset Preparation"
        LOAD_DATA["load_data()<br/>line 163-243"]
        TOKENIZE["Tokenize text field"]
        FILTER["Filter by length<br/>min_len, max_len"]
        SHARD["Shard dataset<br/>shard_id, num_shards"]
        EXISTING["Filter existing IDs<br/>get_all_existing_ids()"]
        
        LOAD_DATA --> TOKENIZE
        TOKENIZE --> FILTER
        FILTER --> SHARD
        SHARD --> EXISTING
    end
    
    subgraph "3. Generation Loop"
        GEN["generate()<br/>line 246-336"]
        STOP["RepeatingTokensCriteria<br/>Custom stopping criteria"]
        MODEL_GEN["model.generate()<br/>max_new_tokens=200"]
        
        GEN --> STOP
        STOP --> MODEL_GEN
    end
    
    subgraph "4. Output Processing"
        DECODE["tokenizer.decode()"]
        EXTRACT["extract_diff()<br/>Parse patch from output"]
        WRITE["Write to JSONL<br/>instance_id, model_patch"]
        
        DECODE --> EXTRACT
        EXTRACT --> WRITE
    end
    
    CLI --> LOAD_MODEL
    CLI --> LOAD_TOK
    CLI --> LOAD_DATA
    LOAD_MODEL --> GEN
    LOAD_TOK --> GEN
    LOAD_DATA --> GEN
    GEN --> DECODE
```

**Key Components:**

| Component | File/Function | Purpose |
|-----------|--------------|---------|
| Main orchestrator | `main()` [swebench/inference/run_llama.py:360-424]() | Coordinates loading, generation, and output. |
| Model loader | `load_model()` [swebench/inference/run_llama.py:105-154]() | Loads base model and PEFT adapters. |
| Data loader | `load_data()` [swebench/inference/run_llama.py:163-243]() | Prepares dataset with tokenization and filtering. |
| Generator | `generate()` [swebench/inference/run_llama.py:246-336]() | Runs generation loop with custom stopping. |
| Output file builder | `get_output_file()` [swebench/inference/run_llama.py:28-102]() | Constructs output path with all parameters. |
| Existing ID tracker | `get_all_existing_ids()` [swebench/inference/run_llama.py:338-357]() | Resumes interrupted runs by checking existing outputs. |

Sources: [swebench/inference/run_llama.py:28-467]()

## Model Loading and Configuration

### Device Map Strategy

The system supports distributed model loading across multiple GPUs using pre-configured device maps for 7B, 13B, and 34B parameter models stored in `codellama_device_maps.json`.

### Model Initialization and PEFT Loading
```mermaid
flowchart LR
    subgraph "Device Map Configuration"
        JSON["codellama_device_maps.json<br/>Pre-configured mappings"]
        
        subgraph "Model Size Detection"
            SIZE{"-7b/-13b/-34b<br/>in model path?"}
        end
        
        subgraph "GPU Configuration"
            COUNT["torch.cuda.device_count()"]
            MEM["Max memory per GPU<br/>total_memory // 1_010_000_000 GIB"]
        end
        
        MAP["device_map dictionary<br/>layer → GPU mapping"]
    end
    
    JSON --> SIZE
    SIZE -->|7b| MAP
    SIZE -->|13b| MAP
    SIZE -->|34b| MAP
    COUNT --> MAP
    MEM --> MAP
    
    subgraph "Model Instantiation"
        MAP --> BASE["AutoModelForCausalLM.from_pretrained<br/>max_memory, device_map, torch_dtype=bfloat16"]
    end
    
    subgraph "PEFT Adapter Loading"
        PEFT_PATH{peft_path<br/>provided?}
        PEFT_LOAD["PeftModel.from_pretrained<br/>Load adapters onto base model"]
        
        BASE --> PEFT_PATH
        PEFT_PATH -->|Yes| PEFT_LOAD
        PEFT_PATH -->|No| DONE["Return base model"]
        PEFT_LOAD --> DONE
    end
```

**Implementation Details:**

The `load_model()` function [swebench/inference/run_llama.py:105-154]() performs the following steps:

1. **Calculate GPU Memory:** Query each GPU's total memory and allocate proportionally [swebench/inference/run_llama.py:120-126]().
2. **Select Device Map:** Choose from pre-configured maps based on model size keywords in the path [swebench/inference/run_llama.py:128-135]().
3. **Load Base Model:** Instantiate `AutoModelForCausalLM` (which is an alias for `LlamaForCausalLM` in `modeling_flash_llama.py`) with `torch.bfloat16` precision [swebench/inference/run_llama.py:137-142]().
4. **Load PEFT Adapters (Optional):** Apply parameter-efficient fine-tuning adapters if `peft_path` is provided [swebench/inference/run_llama.py:147-153]().

Sources: [swebench/inference/run_llama.py:105-154](), [swebench/inference/run_llama.py:25]()

### Tokenizer Loading

The tokenizer is loaded using `LlamaTokenizer.from_pretrained` [swebench/inference/run_llama.py:157-160](). It is used for converting text to token IDs during dataset preparation and decoding generated sequences back to text.

## Dataset Preparation and Sharding

### Data Loading Pipeline

The `load_data` function [swebench/inference/run_llama.py:163-243]() handles the end-to-end preparation of task instances.

### Dataset Processing Flow
```mermaid
flowchart TD
    INPUT["Dataset Path<br/>Local or HuggingFace Hub"]
    
    subgraph "Load Dataset"
        CHECK{Path exists<br/>locally?}
        LOCAL["load_from_disk(path / split)"]
        HF["load_dataset(path, split=split)"]
        
        INPUT --> CHECK
        CHECK -->|Yes| LOCAL
        CHECK -->|No| HF
    end
    
    subgraph "Tokenization"
        HAS_TOKENS{"'input_ids'<br/>in columns?"}
        TOKENIZE["dataset.map()<br/>tokenizer(x['text'])"]
        
        LOCAL --> HAS_TOKENS
        HF --> HAS_TOKENS
        HAS_TOKENS -->|No| TOKENIZE
    end
    
    subgraph "SWE-Llama Special Handling"
        IS_SWE{"'SWE-Llama'<br/>in model name?"}
        CHECK_NEWLINES{"Last 2 tokens<br/>== [13, 13]?"}
        ADD_NEWLINE["Add token 13<br/>Ensure double newline"]
        
        TOKENIZE --> IS_SWE
        HAS_TOKENS -->|Yes| IS_SWE
        IS_SWE -->|Yes| CHECK_NEWLINES
        CHECK_NEWLINES -->|No| ADD_NEWLINE
    end
    
    subgraph "Length Filtering"
        FILTER_DEF{"min_len or max_len<br/>specified?"}
        FILTER["filter(lambda x: filter_func(len(x['input_ids'])))"]
        
        ADD_NEWLINE --> FILTER_DEF
        CHECK_NEWLINES -->|Yes| FILTER_DEF
        IS_SWE -->|No| FILTER_DEF
        FILTER_DEF -->|Yes| FILTER
    end
    
    subgraph "Sorting and Sharding"
        SORT["Sort by sequence length<br/>lens.argsort()"]
        SHARD_CHECK{"shard_id and<br/>num_shards?"}
        SHARD["dataset.shard(num_shards, shard_id,<br/>contiguous=True)"]
        
        FILTER --> SORT
        FILTER_DEF -->|No| SORT
        SORT --> SHARD_CHECK
        SHARD_CHECK -->|Yes| SHARD
    end
    
    subgraph "Deduplication"
        EXISTING["Get existing IDs<br/>get_all_existing_ids()"]
        FILTER_EXIST["filter(lambda x: x['instance_id']<br/>not in existing_ids)"]
        
        SHARD --> EXISTING
        SHARD_CHECK -->|No| EXISTING
        EXISTING --> FILTER_EXIST
    end
    
    OUTPUT["Final Dataset<br/>Ready for generation"]
    FILTER_EXIST --> OUTPUT
```

**Key Operations:**

1. **Tokenization** [swebench/inference/run_llama.py:204-209](): Convert text to token IDs if not already tokenized.
2. **SWE-Llama Handling** [swebench/inference/run_llama.py:210-214](): SWE-Llama models require exactly two newlines (token ID 13) at the end of the input.
3. **Length Filtering** [swebench/inference/run_llama.py:216-225](): Filter sequences by token count using `min_len` and `max_len`.
4. **Sorting** [swebench/inference/run_llama.py:226-227](): Order by sequence length to improve efficiency.
5. **Sharding** [swebench/inference/run_llama.py:228-229](): Distribute work across parallel processes using `dataset.shard`.
6. **Deduplication** [swebench/inference/run_llama.py:230-233](): Skip already-processed instances found in the output directory.

Sources: [swebench/inference/run_llama.py:163-243]()

## Generation Process

### Custom Stopping Criteria

The generation process uses a custom `RepeatingTokensCriteria` class [swebench/inference/run_llama.py:246-271]() to detect when the model is stuck in repetitive output loops.

### Stopping Logic
```mermaid
flowchart TD
    subgraph "RepeatingTokensCriteria"
        INIT["__init__<br/>min_length=100, min_tokens=10"]
        
        subgraph "Stopping Logic"
            CALL["__call__(input_ids, scores)"]
            
            EOS{Last token<br/>== EOS?}
            LEN{Length >=<br/>min_length?}
            SUFFIX["Extract last min_length tokens"]
            UNIQUE["Count unique tokens<br/>len(set(suffix))"]
            CHECK{Unique count <=<br/>min_tokens?}
            
            CALL --> EOS
            EOS -->|Yes| STOP_TRUE["Return True<br/>Stop generation"]
            EOS -->|No| LEN
            LEN -->|No| CONT["Return False<br/>Continue"]
            LEN -->|Yes| SUFFIX
            SUFFIX --> UNIQUE
            UNIQUE --> CHECK
            CHECK -->|Yes| STOP_TRUE
            CHECK -->|No| CONT
        end
    end
```

**Generation Parameters:**

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `temperature` | User-specified | Controls randomness; 0.0 = greedy [swebench/inference/run_llama.py:302](). |
| `top_p` | User-specified | Nucleus sampling threshold [swebench/inference/run_llama.py:303](). |
| `max_new_tokens` | 200 | Maximum tokens to generate per instance [swebench/inference/run_llama.py:306](). |
| `use_cache` | `False` | Disable KV cache for memory efficiency [swebench/inference/run_llama.py:307](). |

The loop catches exceptions per instance and raises a `ValueError` after 3 consecutive failures [swebench/inference/run_llama.py:330-334]().

Sources: [swebench/inference/run_llama.py:246-336]()

## Patch Extraction

The `extract_diff()` function [swebench/inference/make_datasets/utils.py:114-139]() parses the model's raw text output to extract the actual patch.

### Extraction Logic
```mermaid
flowchart TD
    INPUT["Model output text"]
    
    subgraph "Pattern Matching"
        XML["Search for &lt;diff&gt;...&lt;/diff&gt;<br/>or &lt;patch&gt;...&lt;/patch&gt;"]
        MARKDOWN["Search for ```diff or ```patch<br/>code blocks"]
        
        INPUT --> XML
        INPUT --> MARKDOWN
    end
    
    subgraph "Priority Selection"
        DIFF_MATCHES["diff_matches list"]
        OTHER_MATCHES["other_matches list"]
        
        XML --> DIFF_MATCHES
        MARKDOWN --> DIFF_MATCHES
        XML --> OTHER_MATCHES
        MARKDOWN --> OTHER_MATCHES
    end
    
    SELECT{Match<br/>found?}
    DIFF_MATCHES --> SELECT
    SELECT -->|diff_matches| RETURN_DIFF["Return first diff match"]
    SELECT -->|other_matches| RETURN_OTHER["Return first other match"]
    SELECT -->|None| FALLBACK["Return text before &lt;/s&gt;"]
```

Sources: [swebench/inference/make_datasets/utils.py:114-139](), [swebench/inference/run_llama.py:321]()

## Flash Attention Architecture

The inference system uses a custom LLaMA implementation in `modeling_flash_llama.py` with Flash Attention optimizations.

### Flash Attention Integration
```mermaid
graph TB
    subgraph "Model Architecture"
        LFC["LlamaForCausalLM<br/>modeling_flash_llama.py"]
        LM["LlamaModel<br/>Transformer decoder"]
        LAYERS["layers: ModuleList<br/>LlamaDecoderLayer"]
        
        LFC --> LM
        LM --> LAYERS
    end
    
    subgraph "LlamaAttention"
        LA["LlamaAttention"]
        ROPE["rotary_emb: FlashRotaryEmbedding"]
        FLASH["flash_attn_kvpacked_func"]
        DIST["distributed_attn_func:<br/>DistributedAttention"]
        
        LA --> ROPE
        LA --> FLASH
        LA --> DIST
    end
    
    LAYERS --> LA
```

**Key Optimization Components:**

| Component | File/Class | Purpose |
|-----------|-----------|---------|
| `LlamaAttention` | [modeling_flash_llama.py:283-460]() | Multi-head attention using Flash Attention kernels. |
| `FlashRotaryEmbedding` | [modeling_flash_llama.py:83-251]() | Rotary position embeddings with fused CUDA kernels. |
| `DistributedAttention` | [distributed_attention.py:44-89]() | Sequence parallelism for multi-GPU setups. |
| `SeqAllToAll` | [distributed_attention.py:15-41]() | All-to-all communication for sequence sharding. |

Sources: [swebench/inference/llamao/modeling_flash_llama.py:1-873](), [swebench/inference/llamao/distributed_attention.py:1-89]()

---

# Page: API-Based Inference

# API-Based Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [swebench/inference/make_datasets/create_instance.py](swebench/inference/make_datasets/create_instance.py)
- [swebench/inference/run_api.py](swebench/inference/run_api.py)
- [swebench/inference/run_live.py](swebench/inference/run_live.py)

</details>



This page documents the inference infrastructure for generating code patches using proprietary and open-access LLM APIs, specifically focusing on OpenAI and Anthropic integrations. It covers the orchestration of large-scale inference runs, cost management, retry logic, and live inference on real-world GitHub issues.

## Overview of API Inference Components

The API inference system is designed to handle high-latency network calls, strict rate limits, and token-based pricing models.

| Component | Primary File | Purpose |
|-----------|-------------|---------|
| API Orchestrator | `run_api.py` | Main entry point for OpenAI/Anthropic batch inference |
| Live Inference | `run_live.py` | End-to-end pipeline for real GitHub issues |
| Token Management | `run_api.py` | Cost calculation and context limit enforcement |
| Prompt Construction | `make_datasets/create_instance.py` | Formatting issues and code into LLM prompts |
| Retrieval Integration | `run_live.py` | BM25 search for context selection in live sessions |

**Sources:** [swebench/inference/run_api.py:1-29](), [swebench/inference/run_live.py:1-45](), [swebench/inference/make_datasets/create_instance.py:1-18]()

## Batch Inference with run_api.py

The `run_api.py` script manages the execution of a dataset against an API provider. It implements logic to sort instances by length to optimize throughput and provides persistent progress tracking to survive network interruptions.

### Model Configuration and Limits

The system maintains internal tables for model constraints and pricing to prevent over-budget runs and context overflows.

*   **`MODEL_LIMITS`**: Maps model identifiers to their maximum context window (e.g., `gpt-4-1106-preview` at 128,000 tokens) [[swebench/inference/run_api.py:32-45]]().
*   **`MODEL_COST_PER_INPUT` / `MODEL_COST_PER_OUTPUT`**: Stores per-token pricing for financial tracking [[swebench/inference/run_api.py:48-83]]().

### Resilience and Retry Logic

API calls are wrapped using the `tenacity` library to handle transient errors (rate limits, timeouts) gracefully.

```python
@retry(wait=wait_random_exponential(min=30, max=600), stop=stop_after_attempt(3))
def call_chat(model_name_or_path, inputs, use_azure, temperature, top_p, **model_args):
    # Implementation for OpenAI ChatCompletion
```

The `call_chat` function [[swebench/inference/run_api.py:114-160]]() and `call_anthropic` function [[swebench/inference/run_api.py:228-264]]() use exponential backoff to comply with provider rate limits while ensuring high completion rates for large datasets.

### Inference Data Flow

The following diagram illustrates how `run_api.py` processes a dataset using the `openai_inference` or `anthropic_inference` loops.

```mermaid
graph TD
    subgraph "Initialization"
        DS["Input Dataset"] --> FLT["Filter by MODEL_LIMITS"]
        FLT --> SRT["Sort by Token Length"]
    end

    subgraph "Execution Loop (openai_inference / anthropic_inference)"
        SRT --> EX["Check existing_ids<br/>(Resume Progress)"]
        EX --> CALL["call_chat / call_anthropic<br/>(with @retry)"]
        CALL --> CST["calc_cost()"]
        CST --> SAV["Append to output_file"]
    end

    SAV --> FIN["Final Results (.jsonl)"]
```

**Diagram: API Inference Data Flow with progress persistence and cost tracking**

**Sources:** [swebench/inference/run_api.py:93-110](), [swebench/inference/run_api.py:113-114](), [swebench/inference/run_api.py:174-225](), [swebench/inference/run_api.py:267-314]()

## Live Inference on GitHub Issues

The `run_live.py` module allows SWE-bench to be applied to "live" software engineering problems by fetching data directly from GitHub.

### Implementation Details

The `main` function in `run_live.py` coordinates several subsystems to transform a URL into a patch:

1.  **Issue Parsing**: `parse_issue_url` extracts owner, repo, and issue number [[swebench/inference/run_live.py:161-171]]().
2.  **Problem Statement**: `get_problem_statement` uses `ghapi` to fetch the issue title and body [[swebench/inference/run_live.py:47-56]]().
3.  **Repository Setup**: `clone_repo` clones the target codebase locally [[swebench/inference/run_live.py:110]]().
4.  **Context Retrieval**: `make_index` and `search` (from `bm25_retrieval.py`) identify the most relevant files for the problem statement [[swebench/inference/run_live.py:118-127]]().
5.  **Prompt Generation**: `make_instance` constructs the final LLM prompt by packing retrieved files until the `max_context_len` is reached [[swebench/inference/run_live.py:69-158]]().

### Bridge: Natural Language to Code Entity Space

This diagram shows how `run_live.py` bridges the gap between a GitHub issue (Natural Language) and the codebase (Code Entity Space) using the `make_instance` function.

```mermaid
graph TB
    subgraph "Natural Language Space (GitHub)"
        URL["issue_url"] --> GH["GhApi.issues.get"]
        GH --> PS["problem_statement<br/>(title + body)"]
    end

    subgraph "Code Entity Space (Local Clone)"
        PS --> BM25["bm25_retrieval.make_index"]
        BM25 --> SRCH["bm25_retrieval.search"]
        SRCH --> HITS["hits (List of docid/path)"]
    end

    subgraph "Context Assembly (make_instance)"
        HITS --> ING["ingest_files"]
        ING --> CTX["ContextManager<br/>(Repo checkout)"]
        CTX --> PROMPT["PROMPT_FUNCTIONS[style]"]
    end

    PROMPT --> LLM["API Call<br/>(call_chat / call_anthropic)"]
```

**Diagram: Bridging GitHub issues to codebase entities via BM25 retrieval**

**Sources:** [swebench/inference/run_live.py:47-56](), [swebench/inference/run_live.py:108-158](), [swebench/inference/run_live.py:161-171](), [swebench/inference/make_datasets/create_instance.py:165-190]()

## Prompt Construction and Formatting

The `make_datasets/create_instance.py` module defines how the model perceives the task. It provides various "styles" of prompts that structure the issue and the code.

### Prompt Styles

*   **`prompt_style_2`**: Provides a premise, the issue within `<issue>` tags, and the code within `<code>` tags, followed by instructions and a `<patch>` example [[swebench/inference/make_datasets/create_instance.py:165-190]]().
*   **`prompt_style_3`**: Similar to style 2 but includes a detailed explanation of what a patch file is and how it should be formatted [[swebench/inference/make_datasets/create_instance.py:221-253]]().

### Utility Functions for Formatting

*   **`make_code_text`**: Iterates through a dictionary of file contents and wraps them in `[start of filename]` and `[end of filename]` markers, optionally adding line numbers via `add_lines` [[swebench/inference/make_datasets/create_instance.py:127-136]]().
*   **`add_lines`**: Prefixes every line of code with its line number to help the model reference specific locations [[swebench/inference/make_datasets/create_instance.py:123-124]]().

```mermaid
graph LR
    subgraph "Code Entity Formatting"
        FD["files_dict<br/>{path: content}"] --> MCT["make_code_text"]
        MCT --> AL["add_lines<br/>(Line Numbering)"]
    end

    subgraph "Prompt Assembly"
        AL --> PS2["prompt_style_2"]
        PS["problem_statement"] --> PS2
        PS2 --> OUT["Final API Prompt"]
    end
```

**Diagram: Formatting code entities into the final API prompt structure**

**Sources:** [swebench/inference/make_datasets/create_instance.py:116-124](), [swebench/inference/make_datasets/create_instance.py:127-136](), [swebench/inference/make_datasets/create_instance.py:165-190]()

## Usage and Execution

### Running API Inference
The script is typically invoked with arguments specifying the model and the dataset:
```bash
python run_api.py --model_name_or_path gpt-4-1106-preview --dataset_name princeton-nlp/SWE-bench_Lite --output_file predictions.jsonl
```
Key arguments include `--max_cost` to set a hard ceiling on spending and `--temperature`/`--top_p` for generation control [[swebench/inference/run_api.py:317-376]]().

### Running Live Inference
For a specific GitHub issue:
```bash
python run_live.py --issue_url https://github.com/owner/repo/issues/123 --model_name claude-3-opus-20240229
```
This triggers the full pipeline: cloning, indexing, retrieving, and prompting [[swebench/inference/run_live.py:173-234]]().

**Sources:** [swebench/inference/run_api.py:317-376](), [swebench/inference/run_live.py:173-234]()

---

# Page: Inference Utilities

# Inference Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [swebench/inference/__init__.py](swebench/inference/__init__.py)
- [swebench/inference/codellama_device_maps.json](swebench/inference/codellama_device_maps.json)
- [swebench/inference/llamao/__init__.py](swebench/inference/llamao/__init__.py)
- [swebench/inference/llamao/distributed_attention.py](swebench/inference/llamao/distributed_attention.py)
- [swebench/inference/llamao/modeling_flash_llama.py](swebench/inference/llamao/modeling_flash_llama.py)
- [swebench/inference/make_datasets/__init__.py](swebench/inference/make_datasets/__init__.py)
- [swebench/inference/make_datasets/eval_retrieval.py](swebench/inference/make_datasets/eval_retrieval.py)
- [swebench/inference/make_datasets/tokenize_dataset.py](swebench/inference/make_datasets/tokenize_dataset.py)
- [swebench/inference/make_datasets/utils.py](swebench/inference/make_datasets/utils.py)
- [swebench/inference/run_llama.py](swebench/inference/run_llama.py)

</details>



The inference system provides the necessary infrastructure for running large language models (LLMs) on SWE-bench tasks. This includes optimized model execution via distributed attention, tokenization utilities for dataset preparation, and sharding mechanisms for parallelized inference.

## Distributed Attention

The `distributed_attention.py` module implements a sequence-parallel attention mechanism using `torch.distributed`. It allows for splitting the sequence dimension across multiple GPUs, which is critical for processing the long contexts (entire repositories or large file sets) often required in software engineering tasks.

### Implementation Details
The core of this module is the `SeqAllToAll` class, which inherits from `torch.autograd.Function` [swebench/inference/llamao/distributed_attention.py:15-15](). It uses `dist.all_to_all` to redistribute tensors between the sequence dimension and the head dimension [swebench/inference/llamao/distributed_attention.py:31-31]().

The `DistributedAttention` module wraps a local attention implementation [swebench/inference/llamao/distributed_attention.py:44-53]():
1. **Scatter**: It splits the input query and key-values across the head axis using `SeqAllToAll` [swebench/inference/llamao/distributed_attention.py:79-82]().
2. **Local Attention**: Computes attention on the local shard [swebench/inference/llamao/distributed_attention.py:85-85]().
3. **Gather**: Recombines the results back into the sequence axis [swebench/inference/llamao/distributed_attention.py:88-88]().

**Sources:**
* [swebench/inference/llamao/distributed_attention.py:15-89]()

## Tokenization Utilities

The `tokenize_dataset.py` module provides standardized functions for converting raw text instances into tokenized formats suitable for training or inference.

### TOKENIZER_FUNCS
The system supports two primary tokenization backends through the `TOKENIZER_FUNCS` registry [swebench/inference/make_datasets/tokenize_dataset.py:31-34]():
* `cl100k`: Uses `tiktoken` (standard for OpenAI models) [swebench/inference/make_datasets/tokenize_dataset.py:21-22]().
* `llama`: Uses `LlamaTokenizer` from `transformers` [swebench/inference/make_datasets/tokenize_dataset.py:25-28]().

### Data Flow for Tokenization
The `extract_fields` function handles the logic for creating training examples, including the generation of `input_ids` and `labels` (masking the prompt for loss calculation) [swebench/inference/make_datasets/tokenize_dataset.py:37-71](). For inference (testing), `extract_test_fields` is used to prepare the prompt without labels [swebench/inference/make_datasets/tokenize_dataset.py:74-96]().

### Diagram: Tokenization Pipeline
This diagram illustrates how raw text from the "Natural Language Space" (Problem Statements) and "Code Space" (Patches) is transformed into "Token Space".

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        PS["Problem Statement"]
    end
    
    subgraph "Code_Entity_Space"
        P["patch (gold)"]
    end

    subgraph "Tokenization_Logic"
        TF["TOKENIZER_FUNCS"]
        EF["extract_fields"]
        ETF["extract_test_fields"]
    end

    PS --> EF
    P --> EF
    PS --> ETF
    
    TF -- "llama / cl100k" --> EF
    TF -- "llama / cl100k" --> ETF

    EF --> OUT_TRAIN["input_ids + labels"]
    ETF --> OUT_TEST["input_ids (Prompt)"]
```
**Sources:**
* [swebench/inference/make_datasets/tokenize_dataset.py:21-96]()

## Dataset Sharding and Parallel Inference

To scale inference across multiple nodes or GPUs, `run_llama.py` implements a sharding mechanism. This allows a large dataset to be split into chunks, with each process handling a specific `shard_id`.

### Sharding Logic
The `load_data` function filters the dataset based on the provided `shard_id` and `num_shards` [swebench/inference/run_llama.py:163-188](). This is typically used in conjunction with `get_output_file`, which generates unique filenames containing the shard information to prevent write conflicts [swebench/inference/run_llama.py:28-102]().

### Model Loading and Parallelism
The `load_model` function uses a pre-defined `DEVICE_MAPS` (loaded from `codellama_device_maps.json`) to distribute model layers across available GPUs [swebench/inference/run_llama.py:105-154](). It calculates `max_memory` dynamically based on the hardware [swebench/inference/run_llama.py:120-127]().

**Sources:**
* [swebench/inference/run_llama.py:28-102]()
* [swebench/inference/run_llama.py:105-154]()
* [swebench/inference/run_llama.py:163-188]()
* [swebench/inference/codellama_device_maps.json:1-1]()

## Prompt Construction and Output Extraction

The `create_instance.py` module (referenced via `extract_diff` in `run_llama.py`) and related utilities in `make_datasets/utils.py` handle the transition between model-generated text and valid code patches.

### Patch Extraction
Models often wrap their output in markdown or custom tags. The `extract_diff` function uses regular expressions to find code blocks within tags like `<diff>`, `<patch>`, or standard markdown triple backticks [swebench/inference/make_datasets/utils.py:114-138]().

### Patch Repair
The `repair_patch` and `extract_minimal_patch` functions attempt to fix malformed model outputs by recalculating hunk headers (e.g., `@@ -1,1 +1,1 @@`) based on the actual content of the generated hunk [swebench/inference/make_datasets/utils.py:65-111]().

### Diagram: Inference and Patch Recovery
This diagram shows the flow from the model's generated response back into the "Code Entity Space".

```mermaid
graph LR
    subgraph "Model_Output"
        R["Raw Response"]
    end

    subgraph "Inference_Utilities"
        ED["extract_diff"]
        RP["repair_patch"]
        EMP["extract_minimal_patch"]
    end

    subgraph "Code_Entity_Space"
        CP["Clean .patch file"]
    end

    R --> ED
    ED -- "regex matches" --> RP
    RP -- "hunk stats" --> EMP
    EMP --> CP
```

**Sources:**
* [swebench/inference/make_datasets/utils.py:65-111]()
* [swebench/inference/make_datasets/utils.py:114-138]()
* [swebench/inference/run_llama.py:20-20]()

## Stopping Criteria

In `run_llama.py`, custom `StoppingCriteria` can be applied to the generation process [swebench/inference/run_llama.py:14-15](). This ensures the model stops generating once it has produced a complete patch or reached a logical boundary, saving compute resources during large-scale evaluation.

**Sources:**
* [swebench/inference/run_llama.py:12-16]()

---

# Page: Core Utilities

# Core Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [swebench/harness/docker_build.py](swebench/harness/docker_build.py)
- [swebench/harness/docker_utils.py](swebench/harness/docker_utils.py)
- [swebench/harness/prepare_images.py](swebench/harness/prepare_images.py)
- [swebench/harness/run_evaluation.py](swebench/harness/run_evaluation.py)
- [swebench/harness/test_spec/python.py](swebench/harness/test_spec/python.py)
- [swebench/harness/utils.py](swebench/harness/utils.py)
- [tests/test_harness_utils.py](tests/test_harness_utils.py)

</details>



This page provides an overview of the shared utility functions and helper modules that form the foundational infrastructure layer for the SWE-bench framework. These utilities support all major subsystems, including evaluation orchestration, Docker container management, and environment configuration.

The core utilities are organized into three primary categories:

- **Harness Utilities** ([Harness Utilities](#8.1)): Dataset loading (`load_swebench_dataset`), prediction parsing (`get_predictions_from_file`), patch normalization (`extract_minimal_patch`), and parallel execution (`run_threadpool`).
- **Docker Utilities** ([Docker Utilities](#8.2)): Container lifecycle management (`cleanup_container`), file transfers (`copy_to_container`), and timed command execution (`exec_run_with_timeout`).
- **Environment Management** ([Environment Management](#8.3)): Python dependency sanitization (`clean_environment_yml`, `clean_requirements`) and repository-specific installation logic.

## System Architecture

The following diagram illustrates how utility modules bridge high-level system requirements to low-level code entities and how they are consumed by primary orchestrators.

### Core Utilities Architecture
```mermaid
graph TB
    subgraph "Harness Utilities [swebench/harness/utils.py]"
        LOAD["load_swebench_dataset()"]
        PRED["get_predictions_from_file()"]
        THREAD["run_threadpool()"]
        PATCH["extract_minimal_patch()"]
        ERR["EvaluationError"]
    end
    
    subgraph "Docker Utilities [swebench/harness/docker_utils.py]"
        COPY["copy_to_container()"]
        EXEC["exec_run_with_timeout()"]
        CLEAN["cleanup_container()"]
        IMG["remove_image()"]
    end
    
    subgraph "Environment Management [swebench/harness/test_spec/python.py]"
        ENV_YML["clean_environment_yml()"]
        REQ["clean_requirements()"]
        COMMIT_LOGIC["get_environment_yml_by_commit()"]
    end
    
    subgraph "Primary Consumers"
        EVAL["run_evaluation.py"]
        BUILD["docker_build.py"]
        PREP["prepare_images.py"]
        SPEC["test_spec.py"]
    end
    
    LOAD --> EVAL
    PRED --> EVAL
    THREAD --> PREP
    PATCH --> EVAL
    ERR --> EVAL
    
    COPY --> EVAL
    EXEC --> EVAL
    CLEAN --> EVAL
    IMG --> BUILD
    
    ENV_YML --> SPEC
    REQ --> SPEC
    COMMIT_LOGIC --> SPEC
```
Sources: [swebench/harness/utils.py:1-62](), [swebench/harness/docker_utils.py:1-15](), [swebench/harness/test_spec/python.py:1-30]()

## Harness Utilities Overview

The harness utilities provide the data-plumbing required for evaluation. They handle the transition from raw dataset files to the structured inputs required by the `run_instance` function [swebench/harness/run_evaluation.py:71-80]().

| Function / Entity | Purpose | Implementation |
|----------|---------|---------------|
| `load_swebench_dataset` | Loads instances from HuggingFace or local `.json`/`.jsonl` files. | [swebench/harness/utils.py:133-182]() |
| `get_predictions_from_file` | Parses model outputs and validates the presence of `instance_id`. | [swebench/harness/utils.py:41-77]() |
| `run_threadpool` | Manages concurrent execution of tasks using `ThreadPoolExecutor`. | [swebench/harness/utils.py:80-108]() |
| `EvaluationError` | Custom exception that captures `instance_id` and logs specific failure context. | [swebench/harness/utils.py:25-38]() |
| `PATCH_PATTERN` | Regex for identifying unified diff hunks during patch correction. | [swebench/harness/utils.py:186-189]() |

For detailed documentation, see [Harness Utilities](#8.1).

Sources: [swebench/harness/utils.py:25-189](), [swebench/harness/run_evaluation.py:55-62]()

## Docker Utilities Overview

Docker utilities abstract the complexity of the Docker Engine API, providing robust methods for interacting with ephemeral evaluation containers.

| Function | Logic | Code Pointer |
|----------|-------|--------------|
| `copy_to_container` | Packages files into a temporary `.tar` archive before using `put_archive`. | [swebench/harness/docker_utils.py:18-52]() |
| `exec_run_with_timeout` | Runs commands in a separate thread to enforce strict execution timeouts. | [swebench/harness/docker_utils.py:175-217]() |
| `cleanup_container` | Attempts a graceful `stop()`, falling back to `SIGKILL` on the container PID if necessary. | [swebench/harness/docker_utils.py:100-173]() |
| `remove_image` | Forcefully removes images by ID while handling `ImageNotFound` errors. | [swebench/harness/docker_utils.py:63-98]() |

For detailed documentation, see [Docker Utilities](#8.2).

Sources: [swebench/harness/docker_utils.py:18-217](), [swebench/harness/run_evaluation.py:32-40]()

## Environment Management Overview

Environment management ensures that the Python environments built within Docker images are functional and reproducible. This includes sanitizing legacy requirements that might no longer be available on PyPI.

- **Dependency Sanitization**: The `REPLACE_REQ_PACKAGES` list is used to swap problematic packages, such as replacing `types-pkg_resources` with `types-setuptools` [swebench/harness/test_spec/python.py:25-28]().
- **Conda Cleaning**: `clean_environment_yml` uses regex to locate the `pip` section of a YAML file and apply replacements only within that scope [swebench/harness/test_spec/python.py:55-113]().
- **Requirement Cleaning**: `clean_requirements` performs similar string substitutions for standard `requirements.txt` formats [swebench/harness/test_spec/python.py:184-206]().

For detailed documentation, see [Environment Management](#8.3).

Sources: [swebench/harness/test_spec/python.py:25-206](), [tests/test_harness_utils.py:16-140]()

## Component Integration Flow

The following diagram shows how utilities bridge "Natural Language Space" (task descriptions/requirements) to "Code Entity Space" (Docker containers/scripts).

### Utility Integration Flow
```mermaid
flowchart LR
    subgraph "Input Space"
        DS[("HuggingFace Dataset")]
        PRED[("Model Predictions")]
    end

    subgraph "Core Utilities Layer"
        LDR["load_swebench_dataset()"]
        P_PROC["extract_minimal_patch()"]
        D_MGR["docker_utils.py"]
    end

    subgraph "Execution Space"
        INST["Instance Container"]
        EVAL_S["eval.sh"]
    end

    DS --> LDR
    PRED --> P_PROC
    LDR --> INST
    P_PROC -- "copy_to_container()" --> INST
    D_MGR -- "exec_run_with_timeout()" --> EVAL_S
```
Sources: [swebench/harness/run_evaluation.py:147-217](), [swebench/harness/utils.py:133-182]()

---

# Page: Harness Utilities

# Harness Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [swebench/harness/test_spec/python.py](swebench/harness/test_spec/python.py)
- [swebench/harness/utils.py](swebench/harness/utils.py)
- [tests/test_harness_utils.py](tests/test_harness_utils.py)

</details>



The `swebench.harness.utils` module provides core utility functions that support the evaluation harness. These utilities handle dataset loading, prediction file processing, parallel execution orchestration, patch normalization, and various helper functions used throughout the evaluation pipeline. This page documents the functions and classes in [swebench/harness/utils.py]().

For information about Docker container management utilities, see [8.2 Docker Utilities](). For information about the main evaluation orchestrator that uses these utilities, see [3.1 Evaluation Harness Core]().

## Module Overview

The utilities module serves five primary functions:

1.  **Dataset Loading**: Loading SWE-bench datasets from Hugging Face Hub or local files.
2.  **Prediction Processing**: Reading and validating model predictions from JSON/JSONL files.
3.  **Parallel Execution**: `ThreadPoolExecutor`-based parallel processing with error tracking.
4.  **Patch Correction**: Normalizing and cleaning git patches for consistent application.
5.  **Miscellaneous Helpers**: String conversion, error detection, file retrieval, and ANSI handling.

```mermaid
graph TB
    subgraph "Dataset Operations"
        LoadDataset["load_swebench_dataset()"]
        GetPredictions["get_predictions_from_file()"]
    end
    
    subgraph "Execution Control"
        RunThreadpool["run_threadpool()"]
        RunSequential["run_sequential()"]
    end
    
    subgraph "Patch Processing"
        ExtractPatch["extract_minimal_patch()"]
        GetModFiles["get_modified_files()"]
        PatchPatterns["PATCH_PATTERN<br/>PATCH_FILE_PATTERN<br/>PATCH_HUNK_PATTERN"]
    end
    
    subgraph "Error Handling"
        EvalError["EvaluationError"]
        HasAttrError["has_attribute_or_import_error()"]
    end
    
    subgraph "Helper Utilities"
        Str2Bool["str2bool()"]
        OptionalStr["optional_str()"]
        GetRepoFile["get_repo_file()"]
        AnsiEscape["ansi_escape()"]
        LoadCachedEnv["load_cached_environment_yml()"]
    end
    
    LoadDataset -->|"instances"| GetPredictions
    GetPredictions -->|"predictions"| RunThreadpool
    RunThreadpool -->|"max_workers <= 0"| RunSequential
    
    ExtractPatch -->|"uses"| PatchPatterns
    
    EvalError -->|"raised by"| RunThreadpool
    EvalError -->|"raised by"| RunSequential
```

**Sources:** [swebench/harness/utils.py:1-369]()

## Dataset Loading

The `load_swebench_dataset` function provides a unified interface for loading SWE-bench datasets from multiple sources [swebench/harness/utils.py:133-135]().

### Loading Sources

The function supports several input formats [swebench/harness/utils.py:143-167]():

| Format | Detection | Loading Method |
| :--- | :--- | :--- |
| Local JSON | `name.endswith(".json")` | `json.loads(Path(name).read_text())` |
| Local JSONL | `name.endswith(".jsonl")` | Line-by-line JSON parsing |
| Local Parquet | `name.endswith(".parquet")` | `load_dataset("parquet", ...)` |
| Hugging Face Dataset | Otherwise | `load_dataset()` or `load_from_disk()` |

### Dataset Name Aliases

For Hugging Face datasets, the function recognizes common aliases [swebench/harness/utils.py:151-160]():

*   **SWE-bench**: `"swe-bench"`, `"swebench"`, `"swe_bench"` → `"SWE-bench/SWE-bench"`
*   **SWE-bench Lite**: `"swe-bench-lite"`, `"lite"`, etc. → `"SWE-bench/SWE-bench_Lite"`

### Instance Filtering

When `instance_ids` is provided, the function validates that all requested IDs exist in the dataset and raises a `ValueError` if any are missing [swebench/harness/utils.py:169-176](). It then filters the dataset to return only the requested instances [swebench/harness/utils.py:177-182]().

**Sources:** [swebench/harness/utils.py:133-182]()

## Prediction Processing

The `get_predictions_from_file` function loads model predictions and validates their structure [swebench/harness/utils.py:41]().

### Prediction Sources

1.  **Gold Predictions**: If `predictions_path == "gold"`, it loads the ground-truth patches from the dataset [swebench/harness/utils.py:42-52]().
2.  **JSON Files**: Supports both lists of predictions and dictionaries mapping `instance_id` to prediction (compatible with SWE-agent) [swebench/harness/utils.py:53-63]().
3.  **JSONL Files**: Parses one prediction per line [swebench/harness/utils.py:64-66]().

### Validation

Each prediction must be a dictionary and must contain the `instance_id` key [swebench/harness/utils.py:71-75]().

**Sources:** [swebench/harness/utils.py:41-77]()

## Parallel Execution

The `run_threadpool` function orchestrates parallel execution of evaluation tasks [swebench/harness/utils.py:80]().

### Execution Modes

*   **Parallel**: Uses `ThreadPoolExecutor` with `max_workers`. It uses `as_completed` to process results as they finish [swebench/harness/utils.py:95-99]().
*   **Sequential**: If `max_workers <= 0`, it falls back to `run_sequential` [swebench/harness/utils.py:92-93]().

### Error Handling

The function catches all exceptions within the thread pool, prints the traceback, and tracks failed payloads separately [swebench/harness/utils.py:104-107](). This ensures that one failing instance does not halt the entire evaluation run.

**Sources:** [swebench/harness/utils.py:80-131](), [tests/test_harness_utils.py:7-14]()

## Patch Correction Utilities

The patch correction system normalizes git patches to ensure consistent application by the `git apply` command.

### Patch Regular Expressions

The module defines several regex patterns for parsing and identifying patch components:
*   `PATCH_PATTERN`: Identifies file-level diff blocks [swebench/harness/utils.py:186-189]().
*   `PATCH_FILE_PATTERN`: Identifies the `--- a/` and `+++ b/` headers [swebench/harness/utils.py:190]().
*   `PATCH_HUNK_PATTERN`: Identifies individual hunks and extracts line numbers [swebench/harness/utils.py:191-194]().

### Minimal Patch Extraction

The `extract_minimal_patch` function [swebench/harness/utils.py:223]() performs:
1.  **Content Stripping**: Removes leading/trailing lines in a hunk that do not contain changes (`+` or `-`) [swebench/harness/utils.py:239-242]().
2.  **Recalculation**: Updates the hunk header (e.g., `@@ -1,4 +1,4 @@`) to reflect the actual number of lines after stripping and ensures the `post_start` line number is adjusted based on cumulative changes (`total_delta`) [swebench/harness/utils.py:246-258]().

```mermaid
graph LR
    Hunk["Hunk Content"]
    
    Hunk --> CountLines["Count lines by prefix"]
    
    CountLines --> Context["context: lines with no prefix"]
    CountLines --> Added["added: lines starting with '+'"]
    CountLines --> Subtracted["subtracted: lines starting with '-'"]
    
    Context --> CalcPre["pre_len = context + subtracted"]
    Added --> CalcPost["post_len = context + added"]
    Subtracted --> CalcPre
    
    CalcPre --> AdjustStart["post_start = pre_start + total_delta"]
    CalcPost --> AdjustStart
    
    AdjustStart --> UpdateDelta["total_delta += (post_len - pre_len)"]
    
    UpdateDelta --> NewHeader["@@ -pre_start,pre_len +post_start,post_len @@"]
```

**Sources:** [swebench/harness/utils.py:186-267]()

## Error Handling and Reporting

### EvaluationError

A custom exception [swebench/harness/utils.py:25]() used to report failures during the evaluation process. It captures the `instance_id`, the log file path, and automatically logs the traceback when converted to a string [swebench/harness/utils.py:26-38]().

### Log Analysis

The `has_attribute_or_import_error` function checks log output for specific patterns indicating environment setup failures (like `ImportError` or `AttributeError`) rather than actual test failures [swebench/harness/utils.py:269-298]().

**Sources:** [swebench/harness/utils.py:25-39](), [swebench/harness/utils.py:269-298]()

## Miscellaneous Utilities

*   **`ansi_escape(text)`**: Removes ANSI escape sequences from terminal logs using regex [swebench/harness/utils.py:300-302]().
*   **`get_modified_files(patch)`**: Uses `unidiff.PatchSet` to extract a list of files modified by a patch, excluding new files [swebench/harness/utils.py:313-317]().
*   **`get_repo_file(repo, commit, filepath)`**: Fetches a raw file from GitHub for a specific repo and commit [swebench/harness/utils.py:330-341]().
*   **`load_cached_environment_yml(instance_id)`**: Attempts to load a pre-saved `environment.yml` from the `swebench.resources` package [swebench/harness/utils.py:352-369]().
*   **`str2bool(v)`**: Converts various string truth values (e.g., "yes", "true", "1") to boolean [swebench/harness/utils.py:305-311]().

**Sources:** [swebench/harness/utils.py:300-369](), [swebench/harness/test_spec/python.py:18]()

---

# Page: Docker Utilities

# Docker Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [swebench/harness/docker_build.py](swebench/harness/docker_build.py)
- [swebench/harness/docker_utils.py](swebench/harness/docker_utils.py)
- [swebench/harness/prepare_images.py](swebench/harness/prepare_images.py)
- [swebench/harness/remove_containers.py](swebench/harness/remove_containers.py)
- [swebench/harness/run_evaluation.py](swebench/harness/run_evaluation.py)

</details>



This page documents the Docker management utilities in [swebench/harness/docker_utils.py](). These functions provide low-level Docker operations used throughout the evaluation system, including file transfers, command execution with timeout, container cleanup, and image cache management. For higher-level Docker image building, see [Docker Infrastructure](#3.2). For the overall evaluation workflow, see [Evaluation Harness Core](#3.1).

## Overview of Utility Functions

The `docker_utils.py` module provides core utility functions that abstract common Docker operations:

| Function | Purpose | Primary Use Case |
|----------|---------|------------------|
| `copy_to_container` | Transfer files from host to container | Copy patch files and eval scripts |
| `write_to_container` | Write string data directly to container files | Quick file creation without tarball |
| `exec_run_with_timeout` | Execute commands with timeout protection | Run tests with time limits |
| `cleanup_container` | Stop and remove containers forcefully | Resource cleanup after evaluation |
| `remove_image` | Delete Docker images by ID | Cache management |
| `list_images` | List all Docker images | Track existing images |
| `find_dependent_images` | Find images built on a base image | Dependency tracking |
| `clean_images` | Batch remove images by cache level | Post-run cleanup |
| `should_remove` | Determine if image should be deleted | Cache policy enforcement |

**Sources:** [swebench/harness/docker_utils.py:1-312]()

## Container File Operations

### File Transfer Architecture

```mermaid
graph TB
    subgraph "Host System"
        SRC["Source File<br/>(patch.diff, eval.sh)"]
        TAR["Temporary TAR Archive"]
    end
    
    subgraph "copy_to_container"
        CREATE["Create TAR with<br/>destination filename"]
        READ["Read TAR bytes"]
        MKDIR["container.exec_run<br/>mkdir -p parent"]
        PUT["container.put_archive<br/>Extract TAR"]
        CLEAN["Unlink temporary TAR"]
    end
    
    subgraph "Docker Container"
        DST["Destination File<br/>(e.g., /testbed/patch.diff)"]
    end
    
    SRC --> CREATE
    CREATE --> TAR
    TAR --> READ
    READ --> MKDIR
    MKDIR --> PUT
    PUT --> DST
    PUT --> CLEAN
```

The `copy_to_container` function implements a TAR-based file transfer mechanism. It creates a temporary TAR archive containing the source file with the destination filename, sends it to the container using Docker's `put_archive` API, and extracts it at the target location.

**Implementation Details:**
- [swebench/harness/docker_utils.py:18-52]() defines `copy_to_container`.
- Archives are created with `arcname=dst.name` to ensure correct filename after extraction [swebench/harness/docker_utils.py:36-38]().
- Parent directories are created automatically with `mkdir -p` [swebench/harness/docker_utils.py:45]().
- Temporary TAR files are cleaned up after transfer [swebench/harness/docker_utils.py:51]().

### Direct String Writing

The `write_to_container` function provides a lighter-weight alternative using heredoc syntax with a unique `HEREDOC_DELIMITER` ("EOF_1399519320"):

```bash
cat <<'EOF_1399519320' > /path/to/file
<data content>
EOF_1399519320
```

This avoids TAR overhead for small string data, though it requires shell heredoc support in the container.

**Sources:** [swebench/harness/docker_utils.py:15-15](), [swebench/harness/docker_utils.py:54-61]()

### Usage in Evaluation

The `run_instance` function utilizes these utilities to prepare the environment before test execution.

```mermaid
graph LR
    subgraph "run_instance Workflow"
        PATCH["Write patch.diff<br/>to log directory"]
        COPY1["copy_to_container<br/>patch.diff → /patch.diff"]
        EVAL_SCRIPT["Write eval.sh<br/>to log directory"]
        COPY2["copy_to_container<br/>eval.sh → /eval.sh"]
        EXEC["exec_run_with_timeout<br/>/bin/bash /eval.sh"]
    end
    
    PATCH --> COPY1
    COPY1 --> EVAL_SCRIPT
    EVAL_SCRIPT --> COPY2
    COPY2 --> EXEC
```

**Sources:** [swebench/harness/run_evaluation.py:159-208]()

## Command Execution with Timeout

### Threading-Based Timeout Mechanism

The `exec_run_with_timeout` function executes commands in containers with strict timeout enforcement using Python threading:

```mermaid
sequenceDiagram
    participant Main as Main Thread
    participant Worker as Worker Thread
    participant API as Docker API
    participant Container
    
    Main->>Worker: Start thread(run_command)
    Main->>Main: thread.join(timeout)
    
    Worker->>API: exec_create(container, cmd)
    API-->>Worker: exec_id
    Worker->>API: exec_start(exec_id, stream=True)
    
    loop Stream chunks
        API-->>Worker: chunk
        Worker->>Worker: Append to exec_result
    end
    
    alt Timeout occurs
        Main->>Main: thread.is_alive() == True
        Main->>API: exec_inspect(exec_id) → pid
        Main->>Container: exec_run(kill -TERM pid)
        Main-->>Main: Return (output, True, elapsed)
    else Completes normally
        Worker-->>Main: Thread finishes
        Main-->>Main: Return (output, False, elapsed)
    end
```

**Key Implementation Details:**
- [swebench/harness/docker_utils.py:175-218]() implements the timeout mechanism.
- Uses `threading.Thread` to run the command in the background [swebench/harness/docker_utils.py:202-204]().
- Main thread waits with `thread.join(timeout)` [swebench/harness/docker_utils.py:205]().
- If the thread is still alive after the timeout, it retrieves the PID via `exec_inspect` and sends `kill -TERM` to the process [swebench/harness/docker_utils.py:211-214]().
- Returns tuple: `(output: str, timed_out: bool, elapsed_time: float)` [swebench/harness/docker_utils.py:217]().

**Sources:** [swebench/harness/docker_utils.py:175-218]()

## Container Lifecycle Management

### Cleanup Process

The `cleanup_container` function implements a two-stage cleanup process with fallback mechanisms to ensure resources are released even if the Docker daemon is unresponsive.

```mermaid
graph TB
    START["cleanup_container(client, container, logger)"]
    CHECK["container exists?"]
    STOP_TRY["container.stop(timeout=15)"]
    STOP_SUCCESS{"Success?"}
    INSPECT["client.api.inspect_container<br/>Get PID"]
    PID_CHECK{"PID > 0?"}
    KILL["os.kill(pid, SIGKILL)<br/>Force kill"]
    REMOVE_TRY["container.remove(force=True)"]
    REMOVE_SUCCESS{"Success?"}
    LOG_ERROR["Log error"]
    END["Return"]
    
    START --> CHECK
    CHECK -->|No| END
    CHECK -->|Yes| STOP_TRY
    STOP_TRY --> STOP_SUCCESS
    STOP_SUCCESS -->|Yes| REMOVE_TRY
    STOP_SUCCESS -->|No| INSPECT
    INSPECT --> PID_CHECK
    PID_CHECK -->|Yes| KILL
    PID_CHECK -->|No| LOG_ERROR
    KILL --> REMOVE_TRY
    LOG_ERROR --> REMOVE_TRY
    REMOVE_TRY --> REMOVE_SUCCESS
    REMOVE_SUCCESS -->|Yes| END
    REMOVE_SUCCESS -->|No| LOG_ERROR
```

**Robustness Features:**
- Tolerates missing containers (no-op if container is None) [swebench/harness/docker_utils.py:110-111]().
- Attempts graceful `container.stop(timeout=15)` [swebench/harness/docker_utils.py:135]().
- Uses `os.kill(pid, signal.SIGKILL)` as fallback when Docker API stop fails [swebench/harness/docker_utils.py:150]().
- Always attempts removal with `force=True` even if stop fails [swebench/harness/docker_utils.py:164]().

**Sources:** [swebench/harness/docker_utils.py:100-173]()

## Image Management

### Image Removal with Dependency Handling

The `remove_image` function provides flexible logging and error handling for image deletion.

```mermaid
graph TB
    subgraph "remove_image Function"
        START["remove_image(client, image_id, logger)"]
        TRY["client.images.remove<br/>(image_id, force=True)"]
        SUCCESS{"Success?"}
        NOT_FOUND{"ImageNotFound?"}
        LOG_SUCCESS["Log: Image removed"]
        LOG_NOT_FOUND["Log: Image not found"]
        LOG_ERROR["Log: Error with traceback"]
        RAISE{"raise_error?"}
        RAISE_EXCEPTION["Raise exception"]
        END["Return"]
    end
    
    START --> TRY
    TRY --> SUCCESS
    SUCCESS -->|Yes| LOG_SUCCESS
    SUCCESS -->|No| NOT_FOUND
    NOT_FOUND -->|Yes| LOG_NOT_FOUND
    NOT_FOUND -->|No| LOG_ERROR
    LOG_SUCCESS --> END
    LOG_NOT_FOUND --> END
    LOG_ERROR --> RAISE
    RAISE -->|Yes| RAISE_EXCEPTION
    RAISE -->|No| END
```

**Sources:** [swebench/harness/docker_utils.py:63-98]()

### Finding Dependent Images

The `find_dependent_images` function traverses image history to find all images built upon a base image. This is used to identify child images (like environment or instance images) that might need cleanup if a parent image is modified.

**Algorithm:**
1. Get ID of base image [swebench/harness/docker_utils.py:233]().
2. List all local images [swebench/harness/docker_utils.py:235]().
3. For each image, check its history layers [swebench/harness/docker_utils.py:241-242]().
4. If base image ID appears in history, add to dependents [swebench/harness/docker_utils.py:245-247]().

**Sources:** [swebench/harness/docker_utils.py:220-256]()

## Cache Management System

### Three-Tier Cache Hierarchy

The system defines four cache levels (`none`, `base`, `env`, `instance`) that determine which images are preserved after a run.

| Image Prefix | Removed at Cache Level |
|--------------|------------------------|
| `sweb.base.*` | `none` |
| `sweb.env.*` | `none`, `base` |
| `sweb.eval.*` | `none`, `base`, `env` |

### Cache Policy Implementation

The `should_remove` function implements the logic for determining image deletion based on the specified `cache_level` and whether the image existed prior to the current run.

- `clean=True`: Remove all images matching the cache level criteria, regardless of when they were created [swebench/harness/docker_utils.py:302-303]().
- `clean=False`: Only remove images that were created during the current session (not in `prior_images`) [swebench/harness/docker_utils.py:304-305]().

**Sources:** [swebench/harness/docker_utils.py:295-312]()

### Batch Cleanup Process

The `clean_images` function iterates through all current images and applies the `should_remove` logic to prune the Docker environment.

```mermaid
sequenceDiagram
    participant Main as run_evaluation.main()
    participant Store as prior_images set
    participant Build as build_env_images()
    participant Run as run_instances()
    participant Clean as clean_images()
    
    Main->>Store: list_images(client)
    Note over Store: Snapshot of existing images
    
    Main->>Build: Build environment images
    Main->>Run: Run evaluations
    Note over Run: Creates instance images
    
    Main->>Clean: clean_images(client, prior_images, cache_level, clean)
    
    loop For each current image
        Clean->>Clean: should_remove(image, cache_level, clean, prior_images)
        alt Should remove
            Clean->>Clean: remove_image(client, image, "quiet")
        else Keep
            Clean->>Clean: Skip
        end
    end
```

**Sources:** [swebench/harness/docker_utils.py:266-293](), [swebench/harness/run_evaluation.py:537-568]()

## Integration with Evaluation System

### Usage Patterns in run_evaluation.py

The evaluation harness integrates these utilities at multiple stages of the lifecycle:

1. **Initialization:** `list_images` captures the baseline state [swebench/harness/run_evaluation.py:537]().
2. **Setup:** `copy_to_container` is used to inject the model's patch and the evaluation script into the container [swebench/harness/run_evaluation.py:164](), [swebench/harness/run_evaluation.py:203]().
3. **Execution:** `exec_run_with_timeout` runs the shell script inside the container and captures output [swebench/harness/run_evaluation.py:206]().
4. **Instance Cleanup:** `cleanup_container` and `remove_image` (if `rm_image` is True) are called in the `finally` block of `run_instance` [swebench/harness/run_evaluation.py:266-268]().
5. **Final Cleanup:** `clean_images` is called at the very end of the evaluation run to enforce the global cache policy [swebench/harness/run_evaluation.py:568]().

**Sources:** [swebench/harness/run_evaluation.py:71-578]()

### Image Pruning in prepare_images.py

The `prepare_images.py` script uses `list_images` to determine which instances in a dataset already have built images, allowing it to skip redundant work unless `force_rebuild` is specified [swebench/harness/prepare_images.py:32-60]().

**Sources:** [swebench/harness/prepare_images.py:13-62]()

### Manual Container Removal

The `remove_containers.py` utility script provides a standalone way to clean up containers named with the `sweb.eval.{instance_id}` pattern using standard Docker client calls [swebench/harness/remove_containers.py:26-32]().

**Sources:** [swebench/harness/remove_containers.py:1-58]()

---

# Page: Environment Management

# Environment Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [swebench/harness/test_spec/python.py](swebench/harness/test_spec/python.py)
- [swebench/harness/utils.py](swebench/harness/utils.py)
- [tests/test_harness_utils.py](tests/test_harness_utils.py)

</details>



## Purpose and Scope

This page documents the Python environment management system in SWE-bench, which is responsible for creating reproducible conda/pip environments for evaluation instances. The system handles fetching dependency files from GitHub, cleaning problematic packages, and generating bash scripts for environment setup.

For Docker image construction that uses these scripts, see [3.2 Docker Infrastructure](). For the broader test specification system, see [3.3 Test Specifications](). For evaluation script execution, see [3.1 Evaluation Harness Core]().

**Key responsibilities:**
*   Retrieving `requirements.txt` and `environment.yml` files from GitHub at specific commits [swebench/harness/test_spec/python.py:32-41]().
*   Cleaning dependency files by replacing yanked or problematic packages like `types-pkg_resources` [swebench/harness/test_spec/python.py:55-113]().
*   Generating bash scripts for conda environment creation and package installation [swebench/harness/test_spec/python.py:333-402]().
*   Managing the three-phase setup: environment → repository → evaluation [swebench/harness/test_spec/python.py:264-453]().

Sources: [swebench/harness/test_spec/python.py:1-454]()

## System Architecture

```mermaid
graph TB
    subgraph "Input Sources"
        GH["GitHub Repository<br/>at specific commit"]
        INST["SWEbenchInstance<br/>with base_commit"]
        SPECS["MAP_REPO_VERSION_TO_SPECS<br/>version specifications"]
    end
    
    subgraph "Dependency Fetching"
        GH --> FETCH_ENV["get_environment_yml_by_commit()"]
        GH --> FETCH_REQ["get_requirements_by_commit()"]
        INST --> FETCH_ENV
        INST --> FETCH_REQ
        FETCH_ENV --> ENV_RAW["Raw environment.yml"]
        FETCH_REQ --> REQ_RAW["Raw requirements.txt"]
    end
    
    subgraph "Dependency Cleaning"
        ENV_RAW --> CLEAN_ENV["clean_environment_yml()"]
        REQ_RAW --> CLEAN_REQ["clean_requirements()"]
        CLEAN_ENV --> ENV_CLEAN["Cleaned environment.yml<br/>types-pkg_resources → types-setuptools"]
        CLEAN_REQ --> REQ_CLEAN["Cleaned requirements.txt<br/>removed version specifiers"]
    end
    
    subgraph "Script Generation"
        ENV_CLEAN --> MAKE_ENV["make_env_script_list_py()"]
        REQ_CLEAN --> MAKE_ENV
        SPECS --> MAKE_ENV
        SPECS --> MAKE_REPO["make_repo_script_list_py()"]
        SPECS --> MAKE_EVAL["make_eval_script_list_py()"]
        
        MAKE_ENV --> ENV_SCRIPT["env_script_list<br/>conda create/install"]
        MAKE_REPO --> REPO_SCRIPT["repo_script_list<br/>git clone/setup"]
        MAKE_EVAL --> EVAL_SCRIPT["eval_script_list<br/>test execution"]
    end
    
    subgraph "TestSpec Construction"
        ENV_SCRIPT --> TS["TestSpec dataclass"]
        REPO_SCRIPT --> TS
        EVAL_SCRIPT --> TS
        TS --> DOCKER["Docker Image Building<br/>Base → Env → Instance"]
    end
```

**Diagram: Environment Management Pipeline**

This architecture shows the process of fetching dependency files, cleaning them, and generating bash scripts embedded in Docker images.

Sources: [swebench/harness/test_spec/python.py:32-453](), [swebench/harness/test_spec/python.py:25-28]()

## Package Dependency Retrieval

### Fetching environment.yml

The `get_environment_yml_by_commit` function retrieves conda environment files from GitHub at a specific commit:

```mermaid
graph LR
    INPUT["repo + commit + env_name"] --> LOOP["Iterate over<br/>MAP_REPO_TO_ENV_YML_PATHS"]
    LOOP --> URL["Construct GitHub raw URL<br/>SWE_BENCH_URL_RAW/repo/commit/path"]
    URL --> REQUEST["requests.get()"]
    REQUEST --> CHECK{Status 200?}
    CHECK -->|Yes| PROCESS["Parse lines<br/>Rename environment"]
    CHECK -->|No| NEXT["Try next path"]
    NEXT --> LOOP
    PROCESS --> RETURN["Return yml text"]
    NEXT -->|No paths| ERROR["Raise ValueError"]
```

**Diagram: environment.yml Retrieval Flow**

**Key implementation details:**
*   **Caching**: Decorated with `@cache` for performance [swebench/harness/test_spec/python.py:31]().
*   **Path Iteration**: Tries multiple paths from `MAP_REPO_TO_ENV_YML_PATHS` sequentially [swebench/harness/test_spec/python.py:33-41]().
*   **Environment Renaming**: Renames the environment to the specified `env_name` by modifying the `name:` field [swebench/harness/test_spec/python.py:46-50]().

Sources: [swebench/harness/test_spec/python.py:31-52]()

### Fetching requirements.txt

The `get_requirements_by_commit` function handles `requirements.txt` files with support for recursive requirements:

| Feature | Implementation |
|---------|----------------|
| **Multiple paths** | Tries paths from `MAP_REPO_TO_REQS_PATHS` [swebench/harness/test_spec/python.py:139-147]() |
| **Recursive requirements** | Follows `-r` directives to fetch and include additional files [swebench/harness/test_spec/python.py:158-172]() |
| **Exclusions** | Filters lines starting with `-e .`, `#`, or `.[test` [swebench/harness/test_spec/python.py:153-155]() |
| **Caching** | `@cache` decorator for repeated access [swebench/harness/test_spec/python.py:137]() |

Sources: [swebench/harness/test_spec/python.py:137-181]()

## Dependency Cleaning

### Package Replacement System

The cleaning system addresses packages that have been yanked from PyPI or cause installation issues. The primary example is `types-pkg_resources`, which has been replaced by `types-setuptools`.

**Replacement configuration:**
```python
REPLACE_REQ_PACKAGES = [
    # pkg-to-replace, replacement
    ("types-pkg_resources", "types-setuptools")
]
```
Sources: [swebench/harness/test_spec/python.py:25-28]()

### Cleaning environment.yml

The `clean_environment_yml` function uses regex-based replacement specifically targeting the `pip` section of conda environment files:

```mermaid
graph TB
    INPUT["yml_text"] --> FIND["Find pip section<br/>regex: '^\\s*-\\s*pip\\s*:\\s*\\n'"]
    FIND --> CHECK{Pip section<br/>exists?}
    CHECK -->|No| RETURN1["Return unchanged"]
    CHECK -->|Yes| EXTRACT["Extract pip section<br/>by indentation level"]
    EXTRACT --> ITERATE["For each package in<br/>REPLACE_REQ_PACKAGES"]
    ITERATE --> REPLACE["Regex replace<br/>pkg-to-replace → replacement<br/>Preserves non-pip sections"]
    REPLACE --> REASSEMBLE["Reassemble:<br/>prefix + cleaned_pip + suffix"]
    REASSEMBLE --> RETURN2["Return cleaned yml"]
```

**Diagram: environment.yml Cleaning Algorithm**

**Critical design decisions:**
*   **Scope**: Only modifies the `pip` section, not conda dependencies [swebench/harness/test_spec/python.py:70]().
*   **Indentation Analysis**: Uses indentation to find the end of the `pip` section [swebench/harness/test_spec/python.py:76-94]().
*   **Version Stripping**: Removes version specifiers during replacement to avoid conflicts [swebench/harness/test_spec/python.py:108-109]().

Sources: [swebench/harness/test_spec/python.py:55-113](), [tests/test_harness_utils.py:16-150]()

### Cleaning requirements.txt

The `clean_requirements` function performs simpler line-by-line replacement using the pattern `^{pkg_to_replace}([<>=!~]=?.*|$)` to match package names and optional version specifiers at the start of a line [swebench/harness/test_spec/python.py:184-206]().

Sources: [swebench/harness/test_spec/python.py:184-206](), [tests/test_harness_utils.py:152-197]()

## Environment Setup Script Generation

### Script Generation Functions

The system produces bash command lists for three distinct phases:

| Function | Purpose | Output Location |
|----------|---------|-----------------|
| `make_env_script_list_py` | Conda environment creation & package installation | `setup_env.sh` [swebench/harness/test_spec/python.py:333]() |
| `make_repo_script_list_py` | Git clone & repository setup | `setup_repo.sh` [swebench/harness/test_spec/python.py:264]() |
| `make_eval_script_list_py` | Test patch application & execution | `eval.sh` [swebench/harness/test_spec/python.py:405]() |

Sources: [swebench/harness/test_spec/python.py:264-453]()

### Environment Script Generation

The `make_env_script_list_py` function generates commands based on the `packages` specification:

```mermaid
graph TB
    START["make_env_script_list_py()"] --> CACHE{Cached<br/>environment.yml<br/>exists?}
    CACHE -->|Yes| USE_CACHE["make_env_script_list_py_from_conda()"]
    CACHE -->|No| CHECK["Check specs['packages']"]
    
    CHECK --> PKG_TYPE{packages<br/>value?}
    
    PKG_TYPE -->|"requirements.txt"| REQ_PATH["Get requirements via<br/>get_requirements()"]
    REQ_PATH --> CREATE_REQ["conda create -n testbed<br/>python=X.Y"]
    CREATE_REQ --> INSTALL_REQ["pip install -r requirements.txt"]
    
    PKG_TYPE -->|"environment.yml"| ENV_PATH["Get environment.yml via<br/>get_environment_yml()"]
    ENV_PATH --> NO_USE{no_use_env<br/>flag?}
    NO_USE -->|True| CREATE_UPDATE["conda create + conda env update"]
    NO_USE -->|False| ENV_CREATE["conda env create --file"]
```

**Diagram: Environment Script Generation Logic**

**Key features:**
*   **Cached Optimization**: Uses `load_cached_environment_yml` if available to skip fetching [swebench/harness/test_spec/python.py:338-342]().
*   **HEREDOC Pattern**: Uses a unique delimiter `EOF_59812759871` to safely embed multi-line file content in bash scripts [swebench/harness/test_spec/python.py:343]().
*   **Pip Fallback**: Allows additional `pip_packages` to be installed after the main environment setup [swebench/harness/test_spec/python.py:395-397]().

Sources: [swebench/harness/test_spec/python.py:333-402]()

### Repository Setup Script Generation

The `make_repo_script_list_py` function creates commands for cloning and preparing the repository. It includes sophisticated git operations to prevent the agent from seeing future commits (temporal isolation) [swebench/harness/test_spec/python.py:280-295]().

**Command sequence:**
1. `git clone --single-branch` [swebench/harness/test_spec/python.py:266]().
2. `git reset --hard` to exact base commit [swebench/harness/test_spec/python.py:277]().
3. Tag filtering to remove tags newer than the base commit [swebench/harness/test_spec/python.py:280-295]().
4. Repository installation using `MAP_REPO_TO_INSTALL` [swebench/harness/test_spec/python.py:313]().

Sources: [swebench/harness/test_spec/python.py:264-317]()

### Evaluation Script Generation

The `make_eval_script_list_py` function creates the test execution script:

```mermaid
graph TB
    START["make_eval_script_list_py()"] --> ACTIVATE["source activate testbed"]
    ACTIVATE --> RESET["git checkout base_commit test_files"]
    RESET --> APPLY["git apply test_patch"]
    APPLY --> MARKER["echo START_TEST_OUTPUT"]
    MARKER --> TEST["test_cmd + test_directives"]
    TEST --> END_MARKER["echo END_TEST_OUTPUT"]
    END_MARKER --> CLEANUP["git checkout base_commit test_files"]
```

**Diagram: Evaluation Script Structure**

**Critical sections:**
*   **Test Patch Application**: Applies the test patch with `git apply -v` via HEREDOC [swebench/harness/test_spec/python.py:415-417]().
*   **Output Markers**: Delimits output with `START_TEST_OUTPUT` and `END_TEST_OUTPUT` for the log parsing system [swebench/harness/test_spec/python.py:448-450]().

Sources: [swebench/harness/test_spec/python.py:405-453]()

## Test Directive Extraction

The `get_test_directives` function extracts test file paths from the test patch and transforms them based on repository conventions. For example, Django uses module-style references (e.g., `auth.test_models`) instead of file paths [swebench/harness/test_spec/python.py:252-259]().

Sources: [swebench/harness/test_spec/python.py:230-261]()

## Performance and Reliability

### Function Caching
Fetch functions use `@cache` (unlimited size LRU) to avoid redundant network requests and stay within GitHub rate limits [swebench/harness/test_spec/python.py:31](), [swebench/harness/test_spec/python.py:137]().

### Error Handling
The system uses a `for...else` pattern when iterating over possible dependency file paths, raising a `ValueError` only if all paths are exhausted [swebench/harness/test_spec/python.py:33-41]().

Sources: [swebench/harness/test_spec/python.py:31-41](), [swebench/harness/test_spec/python.py:137-147]()

---

# Page: User Guides

# User Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/faq.md](docs/faq.md)
- [docs/guides/datasets.md](docs/guides/datasets.md)
- [docs/guides/quickstart.md](docs/guides/quickstart.md)
- [docs/other_languages/README_CN.md](docs/other_languages/README_CN.md)
- [docs/other_languages/README_JP.md](docs/other_languages/README_JP.md)
- [docs/other_languages/README_TW.md](docs/other_languages/README_TW.md)
- [docs/reference/versioning.md](docs/reference/versioning.md)

</details>



This document provides practical guidance for users who want to install, configure, and use SWE-bench to evaluate models on real-world software engineering tasks. It covers installation, running evaluations, and working with datasets.

For detailed information about the internal evaluation architecture, see [Evaluation System](#3). For dataset creation and collection procedures, see [Data Collection System](#5) and [Dataset Preparation](#6).

---

## Installation and Setup

### Prerequisites

SWE-bench requires Docker for reproducible evaluations. Docker creates isolated containers that ensure consistent test execution across different platforms.

**Installation Workflow:**

```mermaid
graph LR
    subgraph "Prerequisites"
        DOCKER["Install Docker<br/>(docker.com)"]
        PYTHON["Python 3.8+"]
    end
    
    subgraph "SWE-bench Installation"
        CLONE["git clone<br/>SWE-bench"]
        INSTALL["pip install -e ."]
        VERIFY["run_evaluation<br/>--predictions_path gold"]
    end
    
    subgraph "Platform Check"
        X86["x86_64<br/>Pull from DockerHub"]
        ARM["ARM (M-series Mac)<br/>Build locally with<br/>--namespace ''"]
    end
    
    DOCKER --> CLONE
    PYTHON --> CLONE
    CLONE --> INSTALL
    INSTALL --> VERIFY
    
    VERIFY --> X86
    VERIFY --> ARM
```

**Sources:** [README.md:53-77]()

### Installation Steps

1. **Install Docker:** Follow the [Docker installation guide](https://docs.docker.com/engine/install/). For Linux systems, also complete the [post-installation steps](https://docs.docker.com/engine/install/linux-postinstall/) to run Docker without `sudo`.

2. **Clone SWE-bench:**
   ```bash
   git clone git@github.com:princeton-nlp/SWE-bench.git
   cd SWE-bench
   pip install -e .
   ```

3. **Verify Installation:**
   ```bash
   python -m swebench.harness.run_evaluation \
       --predictions_path gold \
       --max_workers 1 \
       --instance_ids sympy__sympy-20590 \
       --run_id validate-gold
   ```

This verification command evaluates a single instance (`sympy__sympy-20590`) using the gold (ground truth) patch. If successful, you should see evaluation results in `evaluation_results/validate-gold/`. For a detailed setup guide, see [Installation and Setup](#9.1).

**Sources:** [README.md:53-77](), [docs/guides/quickstart.md:7-13](), [docs/guides/quickstart.md:48-56]()

### System Requirements

SWE-bench evaluation is resource-intensive. The requirements vary based on the dataset size and cache level:

| Resource | Minimum | Recommended |
|----------|---------|-------------|
| Storage | 120GB free | 150GB+ free |
| RAM | 16GB | 32GB |
| CPU Cores | 8 | 12+ |
| Architecture | x86_64 | x86_64 |

**Storage Notes:**
- **Cache level `none` or `base`:** ~120GB during evaluation.
- **Cache level `env` (default):** ~100GB persistent storage.
- **Cache level `instance`:** Significant persistent storage (up to 2,000GB for full datasets).

The `--max_workers` parameter controls parallel execution. It is recommended to use fewer than `min(0.75 * os.cpu_count(), 24)` workers to avoid system instability. For Docker Desktop, ensure virtual disk space is increased to at least 120GB.

**Sources:** [README.md:96-102](), [docs/faq.md:44-59]()

### Platform-Specific Notes

**x86_64 (Linux, Intel/AMD):**
- Default configuration pulls pre-built images from DockerHub (`swebench` namespace).
- Fastest evaluation performance.

**ARM64 (Apple M-series, ARM servers):**
- Support is experimental.
- Add `--namespace ''` flag to build images locally instead of pulling from DockerHub.
- Example:
  ```bash
  python -m swebench.harness.run_evaluation \
      --predictions_path gold \
      --namespace '' \
      --instance_ids sympy__sympy-20590
  ```

**Sources:** [README.md:73-77](), [README.md:100-102]()

---

## Running Evaluations

### Basic Evaluation Workflow

The evaluation harness (`swebench.harness.run_evaluation`) orchestrates the complete evaluation process:

```mermaid
graph TB
    START["User Invokes<br/>run_evaluation"]
    
    subgraph "Input Processing"
        LOAD_DS["load_swebench_dataset()<br/>[swebench/harness/utils.py:113-134]"]
        LOAD_PRED["get_predictions_from_file()<br/>[swebench/harness/utils.py:137-160]"]
    end
    
    subgraph "Docker Setup"
        BUILD_BASE["build_base_images()<br/>[swebench/harness/docker_build.py]"]
        BUILD_ENV["build_env_images()<br/>[swebench/harness/docker_build.py]"]
    end
    
    subgraph "Parallel Execution"
        RUN_INST["run_instances()<br/>[swebench/harness/run_evaluation.py]"]
        
        subgraph "Per Instance"
            BUILD_INST["build_instance_image()"]
            APPLY["Apply model_patch<br/>GIT_APPLY_CMDS"]
            EXEC["exec_run_with_timeout()<br/>[swebench/harness/docker_utils.py:107-138]"]
            PARSE["MAP_REPO_TO_PARSER<br/>Log Extraction"]
        end
    end
    
    subgraph "Results"
        GRADE["get_eval_report()<br/>[swebench/harness/grading.py:186-224]"]
        REPORT["make_run_report()<br/>[swebench/harness/reporting.py:133-167]"]
        OUTPUT["evaluation_results/<br/>run_id/"]
    end
    
    START --> LOAD_DS
    START --> LOAD_PRED
    LOAD_DS --> BUILD_BASE
    BUILD_BASE --> BUILD_ENV
    BUILD_ENV --> RUN_INST
    LOAD_PRED --> RUN_INST
    
    RUN_INST --> BUILD_INST
    BUILD_INST --> APPLY
    APPLY --> EXEC
    EXEC --> PARSE
    PARSE --> GRADE
    
    GRADE --> REPORT
    REPORT --> OUTPUT
```

**Sources:** [README.md:81-89](), [docs/faq.md:21-27](), [docs/guides/quickstart.md:40-44]()

### Command-Line Interface

The `run_evaluation` module accepts predictions and executes them against task instances. For a complete list of arguments, see [Running Evaluations](#9.2).

**Basic Usage:**
```bash
python -m swebench.harness.run_evaluation \
    --dataset_name princeton-nlp/SWE-bench_Lite \
    --predictions_path <path_to_predictions.jsonl> \
    --max_workers 8 \
    --run_id my_evaluation_run
```

**Key Parameters:**

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--dataset_name` | HuggingFace dataset identifier | `princeton-nlp/SWE-bench` |
| `--predictions_path` | Path to predictions JSONL (or `gold` for ground truth) | Required |
| `--max_workers` | Number of parallel workers | 4 |
| `--run_id` | Identifier for this evaluation run | `validate-gold` |
| `--modal` | Run on Modal cloud infrastructure | `false` |

**Sources:** [README.md:81-89](), [docs/faq.md:83-85](), [docs/guides/quickstart.md:40-44]()

### Cloud Execution Options

SWE-bench supports cloud-based evaluation to avoid local resource constraints. For setup details, see [Running Evaluations](#9.2).

**Modal Cloud:**
Modal provides serverless execution, handling resource provisioning automatically.
```bash
python -m swebench.harness.run_evaluation \
    --dataset_name princeton-nlp/SWE-bench_Lite \
    --predictions_path predictions.jsonl \
    --modal true
```

**sb-cli (AWS):**
[sb-cli](https://github.com/swe-bench/sb-cli) is used for cloud-based evaluation on AWS and is required for private test splits like `SWE-bench_Multimodal`.

**Sources:** [README.md:34-35](), [README.md:88](), [README.md:110-112](), [docs/faq.md:120-131]()

---

## Working with Datasets

### Loading Datasets

SWE-bench datasets are hosted on HuggingFace Hub. For a guide on data structures, see [Working with Datasets](#9.3).

```python
from datasets import load_dataset

# Load SWE-bench Lite
dataset = load_dataset('princeton-nlp/SWE-bench_Lite', split='test')
```

**Dataset Structure:**
Each instance includes critical fields such as `instance_id`, `problem_statement`, `base_commit`, `patch` (gold solution), and `test_patch`.

**Sources:** [README.md:47-51](), [docs/guides/datasets.md:41-61](), [docs/guides/quickstart.md:21-33]()

### Dataset Variants

| Dataset | Instances | Use Case |
|---------|-----------|----------|
| **SWE-bench** | 2,294 | Full benchmark for comprehensive evaluation |
| **SWE-bench Lite** | 534 | Smaller subset for faster iteration |
| **SWE-bench Verified** | 500 | Engineer-verified solvable problems |
| **SWE-bench Multimodal** | 100 dev | UI/Visual software domain tasks |
| **SWE-bench Multilingual**| 300 | Evaluation across 9 programming languages |

**Sources:** [README.md:34-36](), [docs/faq.md:9-17](), [docs/guides/datasets.md:5-15]()

---

## Creating New Task Instances

Users can create their own task instances from GitHub repositories using the collection pipeline. For a step-by-step guide, see [Creating New Task Instances](#9.4).

**Creation Workflow:**
1. **GitHub Setup:** Configure GitHub tokens to handle rate limiting.
2. **Task Collection:** Run `get_tasks_pipeline.py` to extract pull requests and issues.
3. **Repository Preparation:** Use `make_repo.sh` to clone and prepare the environment.
4. **Validation:** Use the evaluation harness with `--predictions_path gold` to ensure the instance is valid and reproducible.

**Sources:** [README.md:117-118](), [docs/reference/versioning.md:23-46]()

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| **Stuck/Slow Eval** | Reduce `--max_workers` or check Docker resource limits. |
| **Disk Space** | Use `docker system prune` or set `--cache_level=env` and `--clean=True`. |
| **Build Failures** | Check internet access and Docker network configuration (`docker network ls`). |
| **ARM Failures** | Ensure `--namespace ''` is used for local builds. |

**Sources:** [README.md:73-77](), [docs/faq.md:44-59](), [docs/faq.md:103-115]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/docker_setup.md](docs/guides/docker_setup.md)

</details>



This page provides instructions for installing SWE-bench and configuring your system to run evaluations. It covers system requirements, platform compatibility, and the initial setup process. For information about running evaluations after installation, see [Running Evaluations](#9.2). For details on the Docker infrastructure used during evaluation, see [Docker Infrastructure](#3.2).

## System Requirements

SWE-bench uses Docker containers for reproducible evaluations. Your system must meet the following minimum requirements:

| Resource | Minimum Requirement | Recommended |
|----------|-------------------|-------------|
| Storage | 120 GB free space | 200+ GB for caching |
| RAM | 16 GB | 32+ GB for parallel execution |
| CPU Cores | 4 cores | 8+ cores |
| Architecture | x86_64 or arm64 | x86_64 |

**Storage Notes:**
- The 120 GB requirement is a baseline for the Docker virtual disk image size [docs/guides/docker_setup.md:13-14]().
- Cache level `env` (default) requires ~100 GB ongoing storage [docs/guides/docker_setup.md:100]().
- Cache level `instance` can require up to ~2,000 GB for full dataset caching [docs/guides/docker_setup.md:101]().
- If using Docker Desktop (macOS/Windows), ensure the disk image size is explicitly set to at least 120GB in settings [docs/guides/docker_setup.md:25-45]().

**CPU Notes:**
- Maximum recommended workers: `min(0.75 * os.cpu_count(), 24)` [docs/guides/docker_setup.md:120]().
- For an 8-core machine, 6 workers is typically appropriate to avoid resource contention [docs/guides/docker_setup.md:121-127]().

Sources: [docs/guides/docker_setup.md:13-45](), [docs/guides/docker_setup.md:96-101](), [docs/guides/docker_setup.md:118-127]()

## Platform Compatibility

### x86_64 (Recommended)
SWE-bench is primarily developed and tested on x86_64 Linux systems. Pre-built Docker images are available on DockerHub for this architecture, providing the fastest evaluation experience.

### ARM (Experimental)
ARM-based systems (including Apple M-series Macs) are supported. Key differences:
- Pre-built Docker images from DockerHub are x86_64 only.
- ARM systems must build images locally using the `--namespace ""` flag.
- Image building adds significant time to the first evaluation.
- Users must allocate at least 8 CPUs and 16GB RAM in Docker Desktop settings [docs/guides/docker_setup.md:24-44]().

Sources: [docs/guides/docker_setup.md:18-46]()

## Installation Process

### Step 1: Install Docker

SWE-bench requires Docker for containerized evaluation environments.

**Installation Logic**
Title: Docker Installation Flow
```mermaid
graph LR
    A["Install Docker"] --> B{"Platform?"}
    B -->|"Linux"| C["Follow Docker<br/>Install Guide"]
    B -->|"macOS"| D["Install Docker<br/>Desktop"]
    B -->|"Windows"| E["Install Docker<br/>Desktop + WSL2"]
    C --> F["Post-install:<br/>Add user to 'docker' group"]
    D --> G["Allocate Resources:<br/>120GB+ disk,<br/>8+ CPUs, 16GB+ RAM"]
    E --> G
    F --> H["Verify with:<br/>'docker run hello-world'"]
    G --> H
```

**Installation Steps:**
1. Download Docker from the [official website](https://docs.docker.com/engine/install/) [docs/guides/docker_setup.md:11]().
2. **Linux users**: Add your user to the `docker` group to run without `sudo` [docs/guides/docker_setup.md:30-35]():
   ```bash
   sudo groupadd docker
   sudo usermod -aG docker $USER
   newgrp docker
   ```
3. **Docker Desktop users**: Configure Resources > Advanced to allocate 8 CPUs, 16GB RAM, and 120GB disk [docs/guides/docker_setup.md:21-25]().

Sources: [docs/guides/docker_setup.md:11-46]()

### Step 2: Clone and Install SWE-bench

```bash
# Clone the repository
git clone git@github.com:princeton-nlp/SWE-bench.git
cd SWE-bench

# Install in editable mode
pip install -e .
```

This installs the `swebench` package and its core dependencies.

### Step 3: Verify Installation

Verify Docker and the harness by running a validation evaluation on a single instance using the "gold" patch (the ground truth solution):

```bash
python -m swebench.harness.run_evaluation \
    --predictions_path gold \
    --max_workers 1 \
    --instance_ids sympy__sympy-20590 \
    --run_id validate-gold
```

**Expected Behavior:**
1. Docker images are built or pulled.
2. The test environment for `sympy__sympy-20590` is initialized.
3. The gold patch is applied and tests are executed.
4. Results are saved to `evaluation_results/validate-gold/`.

Sources: [docs/guides/docker_setup.md:105-110]()

## Installation Architecture

This diagram maps the high-level installation components to the underlying code entities.

Title: Installation and Entry Point Mapping
```mermaid
graph TB
    subgraph "System Requirements"
        DOCKER["Docker Engine"]
        DISK["120GB Disk Space"]
    end
    
    subgraph "Code Entity Space"
        SWEBENCH_PKG["swebench (Python Package)"]
        RUN_EVAL["swebench.harness.run_evaluation"]
        DOCKER_UTILS["swebench.harness.docker_utils"]
        VERSION_SPECS["swebench.versioning.MAP_REPO_VERSION_TO_SPECS"]
    end
    
    DOCKER -.->|"Managed by"| DOCKER_UTILS
    SWEBENCH_PKG -->|"Entry point"| RUN_EVAL
    RUN_EVAL -->|"Consults"| VERSION_SPECS
    DISK -.->|"Required for"| DOCKER
```

Sources: [docs/guides/docker_setup.md:5-15](), [docs/guides/docker_setup.md:66-70]()

## Configuration and Environment Setup

### Docker Resource Management

SWE-bench manages images in a three-tier hierarchy [docs/guides/docker_setup.md:66-70]():
1. **Base image**: Common dependencies for all evaluations.
2. **Environment images**: Language/version specific environments (~60 images).
3. **Instance images**: Specific dependencies for a single task instance.

**Cache Level Configuration:**
The `--cache_level` flag in `run_evaluation.py` controls storage impact [docs/guides/docker_setup.md:96-101]():

| Level | Description | Storage Impact | Performance |
|-------|-------------|----------------|------------|
| `none` | No image caching | Minimal (~120GB during run) | Slowest |
| `base` | Cache only base image | Minimal (~120GB during run) | Slow |
| `env` | Cache base and environment (Default) | Moderate (~100GB) | Moderate |
| `instance` | Cache all images | High (~2,000GB) | Fastest |

Sources: [docs/guides/docker_setup.md:66-70](), [docs/guides/docker_setup.md:96-101]()

### Data Flow during Setup Verification

This diagram illustrates the data flow when verifying the setup with a gold patch.

Title: Verification Data Flow
```mermaid
flowchart LR
    subgraph "Natural Language Space"
        PROMPT["Problem Statement"]
        GOLD_PATCH["Gold Solution"]
    end

    subgraph "Code Entity Space"
        INSTANCE["SWEbenchInstance (TypedDict)"]
        TEST_SPEC["TestSpec (Dataclass)"]
        DOCKER_EXEC["docker_utils.exec_run_with_timeout"]
    end

    PROMPT --> INSTANCE
    GOLD_PATCH --> INSTANCE
    INSTANCE -->|"make_test_spec"| TEST_SPEC
    TEST_SPEC -->|"Applied via"| DOCKER_EXEC
```

Sources: [docs/guides/docker_setup.md:106-110]()

## Troubleshooting Installation

### Common Docker Issues

1. **Insufficient disk space**: Run `docker system df` to check usage and `docker system prune` to reclaim space [docs/guides/docker_setup.md:80-89]().
2. **Permission issues**: Ensure the user is in the `docker` group (Linux) [docs/guides/docker_setup.md:33]().
3. **Docker build failures**: Inspect logs in `logs/build_images` and check network connectivity [docs/guides/docker_setup.md:140-142]().

### Reclaiming Space
After running evaluations, you can clean up resources [docs/guides/docker_setup.md:164-171]():
```bash
# Remove all unused Docker resources
docker system prune -a

# Remove only stopped containers
docker container prune
```

Sources: [docs/guides/docker_setup.md:76-90](), [docs/guides/docker_setup.md:136-158](), [docs/guides/docker_setup.md:162-171]()

---

# Page: Running Evaluations

# Running Evaluations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/assets/evaluation.md](docs/assets/evaluation.md)
- [docs/guides/evaluation.md](docs/guides/evaluation.md)
- [docs/other_languages/README_CN.md](docs/other_languages/README_CN.md)
- [docs/other_languages/README_JP.md](docs/other_languages/README_JP.md)
- [docs/other_languages/README_TW.md](docs/other_languages/README_TW.md)
- [docs/reference/harness.md](docs/reference/harness.md)
- [pyproject.toml](pyproject.toml)
- [swebench/harness/modal_eval/run_evaluation_modal.py](swebench/harness/modal_eval/run_evaluation_modal.py)

</details>



This guide provides step-by-step instructions for running SWE-bench evaluations. It covers command-line usage, prediction file formats, performance tuning, and troubleshooting. For installation requirements, see [Installation and Setup](#9.1). For technical details on the evaluation system architecture, see [Evaluation System](#3) and [Evaluation Harness Core](#3.1).

## Prerequisites

Before running evaluations, ensure:
- Docker is installed and running [README.md:54-56]()
- SWE-bench is installed (`pip install -e .`) [README.md:59-63]()
- You have at least 120GB free disk space [README.md:96-97]()
- You have 16GB+ RAM and 8+ CPU cores (recommended) [README.md:96-97]()

Verify your setup by running a single gold instance:

```bash
python -m swebench.harness.run_evaluation \
    --predictions_path gold \
    --max_workers 1 \
    --instance_ids sympy__sympy-20590 \
    --run_id validate-gold
```

Sources: [README.md:67-72](), [docs/guides/evaluation.md:1-156](), [docs/reference/harness.md:139-144]()

## Basic Evaluation Command

The main entry point is the `swebench.harness.run_evaluation` module. A minimal evaluation command looks like:

```bash
python -m swebench.harness.run_evaluation \
    --dataset_name princeton-nlp/SWE-bench_Lite \
    --predictions_path predictions.jsonl \
    --max_workers 8 \
    --run_id my_evaluation
```

This command:
1. Loads the dataset and predictions [docs/guides/evaluation.md:131-138]()
2. Builds Docker images for each instance [docs/reference/harness.md:38-43]()
3. Applies patches in parallel containers [docs/reference/harness.md:38-43]()
4. Runs tests and grades results [docs/reference/harness.md:38-43]()
5. Generates reports in `logs/run_evaluation/<run_id>/` [README.md:91-93]()

Sources: [README.md:81-89](), [docs/guides/evaluation.md:13-43](), [docs/reference/harness.md:48-62]()

## Prediction File Format

Predictions must be in JSONL format (one JSON object per line). Each prediction requires three fields:

```json
{
  "instance_id": "django__django-12184",
  "model_name_or_path": "gpt-4",
  "model_patch": "diff --git a/django/db/models/query.py b/django/db/models/query.py\n..."
}
```

### Field Specifications

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| `instance_id` | string | Unique identifier from dataset | `"sympy__sympy-20590"` |
| `model_name_or_path` | string | Model identifier (for organization) | `"claude-3-opus"` |
| `model_patch` | string | Unified diff format patch or empty string | `"diff --git a/file.py..."` |

### Special Values

- **Gold predictions**: Use `--predictions_path gold` to evaluate ground truth patches from the dataset [docs/guides/evaluation.md:86-86]()
- **Empty patches**: Predictions with `model_patch = ""` are reported as "Empty Patch" in the final summary.

Sources: [docs/guides/evaluation.md:45-61](), [docs/assets/evaluation.md:9-16]()

## Command-Line Arguments

### Essential Arguments

**Dataset Selection**
```bash
--dataset_name princeton-nlp/SWE-bench_Lite  # Which dataset to evaluate
--split test                                   # Which split (default: test)
```

**Prediction Source**
```bash
--predictions_path predictions.jsonl  # Path to predictions file
--predictions_path gold               # Special: use ground truth patches
```

**Run Configuration**
```bash
--run_id my_evaluation_v1  # Required: identifies this evaluation run
--max_workers 8            # Parallel instances (default: 4)
--timeout 1800             # Seconds per instance (default: 1800 = 30 min)
```

### Performance Arguments

**Caching Strategy**
```bash
--cache_level env  # Options: none, base, env, instance (default: env)
--clean false      # Remove images above cache_level after run (default: false)
--force_rebuild    # Rebuild all images from scratch
```

**Cloud Execution**
```bash
--modal true  # Run on Modal cloud infrastructure
```

Sources: [docs/reference/harness.md:91-113](), [docs/assets/evaluation.md:25-34]()

## Execution Flow Diagram

The following diagram maps the Natural Language evaluation process to the Code Entity Space.

```mermaid
graph TB
    Start["User CLI Input"]
    
    subgraph "swebench.harness.run_evaluation"
        Main["main()"]
        GetDS["get_dataset_from_preds()"]
        RunInst["run_instances()"]
    end
    
    subgraph "Parallel Workers"
        RunOne["run_instance()"]
        BuildCont["build_container()"]
        ExecRun["exec_run_with_timeout()"]
    end

    subgraph "Grading Logic"
        Grade["get_eval_report()"]
        MakeRep["make_run_report()"]
    end
    
    Start --> Main
    Main --> GetDS
    GetDS --> RunInst
    RunInst --> RunOne
    RunOne --> BuildCont
    BuildCont --> ExecRun
    ExecRun --> Grade
    Grade --> MakeRep
    
    style Main fill:#f9f9f9
    style RunInst fill:#f9f9f9
    style Grade fill:#f9f9f9
```

Sources: [swebench/harness/run_evaluation_modal.py:31-38](), [docs/reference/harness.md:38-43]()

## Dataset Selection

SWE-bench provides multiple dataset variants optimized for different use cases:

### Available Datasets

| Dataset | Instance Count | Split | Description |
|---------|----------------|-------|-------------|
| `princeton-nlp/SWE-bench_Lite` | 300 | `test` | Curated subset [docs/assets/evaluation.md:37-37]() |
| `princeton-nlp/SWE-bench_Verified` | 500 | `test` | Engineer-verified [README.md:36-36]() |
| `princeton-nlp/SWE-bench` | 2,294 | `test` | Full benchmark [docs/assets/evaluation.md:40-40]() |
| `princeton-nlp/SWE-bench_Multimodal` | 102 | `dev` | Visual domains [docs/assets/evaluation.md:41-41]() |

### Special Case: Multimodal Test Split

The test split of `SWE-bench_Multimodal` cannot be evaluated locally. Use [sb-cli](https://github.com/swe-bench/sb-cli) for submission [docs/assets/evaluation.md:43-45]().

Sources: [docs/guides/evaluation.md:21-43](), [docs/reference/harness.md:129-136](), [docs/assets/evaluation.md:36-41]()

## Performance Tuning

### Choosing `max_workers`

The `max_workers` parameter controls parallel instance execution. 

**Recommended Formula:**
```python
max_workers = min(0.75 * os.cpu_count(), 24)
```

**Warning Signs of Too Many Workers:**
- System becomes unresponsive
- Docker errors about resource limits
- Evaluation actually slows down

### Cache Level Strategy

The `--cache_level` parameter controls how Docker images are cached [docs/reference/harness.md:117-124]():

| Level | Description | Storage Impact | Speed |
|-------|-------------|----------------|-------|
| `none` | No caching | Minimal | Slowest |
| `base` | Cache only base image | Minimal | Slow |
| `env` | Cache base and environment images | Moderate | Moderate |
| `instance` | Cache all images | High (~2,000GB) | Fastest |

Sources: [README.md:98-102](), [docs/reference/harness.md:116-127](), [docs/guides/evaluation.md:112-119]()

## Monitoring Evaluation Progress

### Log Structure

Logs are organized by run ID and model [README.md:91-93]():

```
logs/
├── run_evaluation/
│   └── <run_id>/
│       └── <model_name>/
│           └── <instance_id>/
│               ├── instance.log           # Main evaluation trace
│               ├── test_output.txt        # Raw test output
│               └── report.json            # Per-instance results
└── build_images/
    └── <image_type>/                      # Build logs
```

Sources: [README.md:91-93](), [docs/guides/evaluation.md:131-138](), [docs/reference/harness.md:165-170]()

## Cloud Execution with Modal

Run evaluations on Modal's cloud infrastructure to avoid local resource constraints [swebench/harness/run_evaluation_modal.py:1-12]().

### Modal Execution Flow

```mermaid
graph LR
    Local["Local CLI"]
    ModalApp["modal.App('swebench-evaluation')"]
    Sandbox["ModalSandboxRuntime"]
    Entry["run_evaluation_modal_entrypoint.py"]
    
    Local --> ModalApp
    ModalApp --> Sandbox
    Sandbox --> Entry
    Entry --> Result["Evaluation Results"]
```

**Usage:**
```bash
python -m swebench.harness.run_evaluation \
    --predictions_path gold \
    --run_id validate-gold-modal \
    --modal true
```

### Key Components
- `ModalSandboxRuntime`: Manages instance execution in a Modal Sandbox [swebench/harness/run_evaluation_modal.py:51-67]().
- `get_instance_image`: Dynamically builds Modal images with retry logic [swebench/harness/run_evaluation_modal.py:160-205]().
- `tenacity.retry`: Handles network flakiness during image builds [swebench/harness/run_evaluation_modal.py:68-71]().

Sources: [swebench/harness/run_evaluation_modal.py:1-205](), [docs/assets/evaluation.md:47-56](), [docs/guides/evaluation.md:65-80]()

## Troubleshooting

### Common Issues and Solutions

1. **Docker Space Issues**: Prune unused resources with `docker system prune -a` [docs/reference/harness.md:176-176]().
2. **Build Failures**: Check `logs/build_images` for specific errors [docs/reference/harness.md:177-177]().
3. **Evaluation Failures**: Examine `logs/run_evaluation` to diagnose test failures [docs/reference/harness.md:178-178]().
4. **Resource Constraints**: Reduce `--max_workers` if the system slows down [docs/reference/harness.md:179-179]().

Sources: [docs/guides/evaluation.md:147-156](), [docs/reference/harness.md:172-182]()

---

# Page: Working with Datasets

# Working with Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/faq.md](docs/faq.md)
- [docs/guides/datasets.md](docs/guides/datasets.md)
- [docs/guides/quickstart.md](docs/guides/quickstart.md)
- [docs/other_languages/README_CN.md](docs/other_languages/README_CN.md)
- [docs/other_languages/README_JP.md](docs/other_languages/README_JP.md)
- [docs/other_languages/README_TW.md](docs/other_languages/README_TW.md)
- [docs/reference/versioning.md](docs/reference/versioning.md)

</details>



This page provides a practical guide for loading and working with SWE-bench datasets. It covers accessing datasets from Hugging Face, understanding task instance structure, working with retrieval-augmented datasets, and creating custom datasets.

For information about running evaluations on datasets, see [9.2 Running Evaluations](). For details on the data collection pipeline, see the collection documentation referenced at the end of this page.

## Dataset Variants

SWE-bench provides several dataset variants, each serving different evaluation and training purposes:

| Dataset | Size | Hugging Face Path | Purpose |
|---------|------|------------------|---------|
| **SWE-bench** | 2,294 instances | `princeton-nlp/SWE-bench` | Full benchmark with all task instances |
| **SWE-bench Lite** | 300 instances | `princeton-nlp/SWE-bench_Lite` | Smaller subset for faster evaluation (534 total available) |
| **SWE-bench Verified** | 500 instances | `princeton-nlp/SWE-bench_Verified` | Engineer-confirmed solvable instances |
| **SWE-bench Multimodal** | 100 dev / 500 test | `SWE-bench/SWE-bench_Multimodal` | Instances with UI elements and screenshots |
| **SWE-bench Multilingual** | 300 instances | `SWE-bench/SWE-bench_Multilingual` | 9 languages (Python, JS, Java, Go, Rust, Ruby, PHP, C) across 42 repos |

Sources: [README.md:120-127](), [docs/faq.md:11-17](), [docs/guides/datasets.md:7-15]()

## Loading Datasets from Hugging Face

### Basic Dataset Loading

All SWE-bench datasets are hosted on Hugging Face Hub and can be loaded using the `datasets` library:

```python
from datasets import load_dataset

# Load the full SWE-bench dataset
swebench = load_dataset('princeton-nlp/SWE-bench', split='test')

# Load SWE-bench Lite
swebench_lite = load_dataset('princeton-nlp/SWE-bench_Lite', split='test')

# Load SWE-bench Verified
swebench_verified = load_dataset('princeton-nlp/SWE-bench_Verified', split='test')

# Load SWE-bench Multimodal (development split)
swebench_mm = load_dataset('SWE-bench/SWE-bench_Multimodal', split='dev')

# Load SWE-bench Multilingual
swebench_ml = load_dataset('SWE-bench/SWE-bench_Multilingual', split='test')
```

### Dataset Loading Flow

```mermaid
graph LR
    subgraph "HuggingFace Hub"
        HF_FULL["princeton-nlp/SWE-bench"]
        HF_LITE["princeton-nlp/SWE-bench_Lite"]
        HF_VERIFIED["princeton-nlp/SWE-bench_Verified"]
        HF_MM["SWE-bench/SWE-bench_Multimodal"]
        HF_ML["SWE-bench/SWE-bench_Multilingual"]
    end
    
    subgraph "Local Loading"
        LOAD["load_dataset()"]
        INSTANCES["Dataset object"]
    end
    
    subgraph "Evaluation Harness"
        LOAD_SWE["load_swebench_dataset()"]
        FILTER["filter_instances()"]
        SPECS["TestSpec objects"]
    end
    
    HF_FULL --> LOAD
    HF_LITE --> LOAD
    HF_VERIFIED --> LOAD
    HF_MM --> LOAD
    HF_ML --> LOAD
    
    LOAD --> INSTANCES
    
    INSTANCES --> LOAD_SWE
    LOAD_SWE --> FILTER
    FILTER --> SPECS
```

Sources: [README.md:47-51](), [docs/guides/quickstart.md:17-33](), [docs/guides/datasets.md:17-39]()

## Task Instance Structure

Each SWE-bench task instance represents a real GitHub issue and its resolution. The structure is standardized across variants to ensure compatibility with the evaluation harness.

### Core Instance Fields

```mermaid
graph TB
    subgraph "SWEbenchInstance Entity"
        ID["instance_id<br/>'owner__repo-issue'"]
        
        subgraph "Natural Language Space"
            PROB["problem_statement<br/>Issue description"]
            HINTS["hints_text<br/>PR comments/hints"]
        end
        
        subgraph "Code Entity Space"
            BASE["base_commit<br/>Git SHA"]
            REPO["repo<br/>'owner/repo'"]
            VERSION["version<br/>Package version"]
            PATCH["patch<br/>Gold solution diff"]
            TPATCH["test_patch<br/>Test diff"]
        end
        
        subgraph "Evaluation Metadata"
            F2P["FAIL_TO_PASS<br/>Tests that must flip"]
            P2P["PASS_TO_PASS<br/>Regression tests"]
        end
    end
    
    ID --> PROB
    ID --> BASE
    ID --> PATCH
    ID --> F2P
```

### Key Instance Fields

| Field | Type | Description |
|-------|------|-------------|
| `instance_id` | `str` | Unique identifier in format `owner__repo-issue_number` |
| `problem_statement` | `str` | Natural language description of the issue to resolve |
| `repo` | `str` | GitHub repository in format `owner/repo` |
| `base_commit` | `str` | Git commit SHA representing the starting state |
| `version` | `str` | Repository package version (used for env setup) |
| `patch` | `str` | Gold standard patch that resolves the issue |
| `test_patch` | `str` | Patch containing the tests used to verify the fix |
| `FAIL_TO_PASS` | `list[str]` | Test cases that fail before the patch and pass after |
| `PASS_TO_PASS` | `list[str]` | Test cases that pass both before and after the patch |

### Variant-Specific Fields

- **Verified**: Includes a `difficulty` field [docs/guides/datasets.md:63-69]().
- **Multimodal**: Includes `image_assets` containing URLs for problem statements and patches [docs/guides/datasets.md:72-83]().

Sources: [docs/guides/datasets.md:41-85](), [docs/faq.md:68-74]()

## Working with Retrieval Datasets (RAG)

The SWE-bench paper introduced several retrieval-augmented variants to help models handle large codebases by providing relevant context.

### RAG Variant Types

| Variant | Source | Token Limit |
|---------|--------|-------------|
| **Oracle** | `princeton-nlp/SWE-bench_oracle` | Ground truth files modified by gold patch |
| **BM25 13K** | `princeton-nlp/SWE-bench_bm25_13K` | Top files retrieved by BM25 (~13k tokens) |
| **BM25 27K** | `princeton-nlp/SWE-bench_bm25_27K` | Top files retrieved by BM25 (~27k tokens) |
| **BM25 40K** | `princeton-nlp/SWE-bench_bm25_40K` | Top files retrieved by BM25 (~40k tokens) |
| **BM25 50K** | `princeton-nlp/SWE-bench_bm25_50k_llama` | Optimized for Llama tokenizer (~50k tokens) |

Sources: [README.md:121-129](), [docs/guides/datasets.md:87-99]()

### Retrieval Implementation

The BM25 retrieval system is implemented using Pyserini. It indexes the repository at the `base_commit` and searches for files relevant to the `problem_statement`.

```mermaid
graph TD
    subgraph "Retrieval Pipeline"
        PS["problem_statement"]
        IDX["Pyserini / Lucene Index"]
        SEARCH["bm25_retrieval.py"]
    end

    subgraph "Output Context"
        FILES["retrieved_files<br/>List of paths"]
        CONT["file_contents<br/>Map[path, content]"]
        SCORE["scores<br/>BM25 relevance"]
    end

    PS --> SEARCH
    IDX --> SEARCH
    SEARCH --> FILES
    SEARCH --> CONT
    SEARCH --> SCORE
```

Sources: [README.md:121-129](), [docs/guides/datasets.md:87-99]()

## Creating Custom Datasets

Users can create their own task instances from GitHub repositories using the collection pipeline.

### Collection Workflow

1.  **Extract PRs**: Use `print_pulls.py` to fetch pull request metadata from GitHub.
2.  **Build Instances**: Use `build_dataset.py` to transform raw PRs into `SWEbenchInstance` objects.
3.  **Validate**: The pipeline checks if the PR has a linked issue, a valid patch, and whether it introduces/modifies tests.

### Output File Types
- **`repo.jsonl.all`**: All valid task instances extracted from the repository.
- **`repo.jsonl`**: A subset of instances that include test modifications, making them suitable for execution-based evaluation.

Sources: [README.md:117-118](), [docs/faq.md:140-142]()

## Versioning and Reproducibility

Each instance includes a `version` field. The versioning system ensures that the evaluation harness uses the correct environment configuration (e.g., Python version, dependencies) for that specific point in the repository's history.

- **`get_versions.py`**: A tool to retrieve version information by building the repo or querying GitHub [docs/reference/versioning.md:23-30]().
- **`MAP_REPO_VERSION_TO_SPECS`**: A core registry used by the harness to map repository versions to specific installation commands [docs/reference/versioning.md:13-15]().

Sources: [docs/reference/versioning.md:13-30]()

## Best Practices

1.  **Start with Lite**: For development and debugging, use `SWE-bench Lite` to save time and compute resources [README.md:78-85]().
2.  **Verify Setup**: Run the evaluation harness on "gold" patches first to ensure your Docker environment is correctly configured [README.md:65-72]().
3.  **Manage Disk Space**: Evaluation images can be large. Use `docker system prune` or the harness `--clean` flag to manage storage [docs/faq.md:44-58]().
4.  **Check Resource Limits**: Ensure Docker has access to at least 120GB disk and 16GB RAM [README.md:95-102]().

Sources: [README.md:65-102](), [docs/faq.md:44-58]()

---

# Page: Creating New Task Instances

# Creating New Task Instances

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [swebench/collect/README.md](swebench/collect/README.md)
- [swebench/collect/build_dataset.py](swebench/collect/build_dataset.py)
- [swebench/collect/get_tasks_pipeline.py](swebench/collect/get_tasks_pipeline.py)
- [swebench/collect/make_lite/criteria.py](swebench/collect/make_lite/criteria.py)
- [swebench/collect/make_repo/make_repo.sh](swebench/collect/make_repo/make_repo.sh)
- [swebench/collect/print_pulls.py](swebench/collect/print_pulls.py)
- [swebench/collect/utils.py](swebench/collect/utils.py)
- [tests/test_collect_cli.py](tests/test_collect_cli.py)
- [tests/test_data/pvlib.jsonl](tests/test_data/pvlib.jsonl)

</details>



This guide explains how to create new task instances from GitHub repositories using the SWE-bench collection pipeline. Task instances are structured representations of pull requests that include problem statements, patches, tests, and metadata needed for evaluation. This process enables users to extend SWE-bench with custom datasets or create training data for software engineering models.

For information about the underlying GitHub data collection system, see [GitHub Data Pipeline](#5.1). For details on task instance construction internals, see [Task Instance Construction](#5.2). For working with existing datasets, see [Working with Datasets](#9.3).

## Overview

The collection pipeline transforms GitHub pull requests into task instances through a three-step process:

```mermaid
flowchart LR
    GH["GitHub Repository<br/>(owner/repo)"] --> PR["print_pulls.py"]
    PR --> JSONL["PR Metadata<br/>(repo-prs.jsonl)"]
    JSONL --> BUILD["build_dataset.py"]
    BUILD --> ALL["All Instances<br/>(repo-task-instances.jsonl.all)"]
    BUILD --> TEST["Instances with Tests<br/>(repo-task-instances.jsonl)"]
    
    style GH fill:#f9f9f9
    style ALL fill:#e6ffe6
    style TEST fill:#e6ffe6
```

**Sources:** [swebench/collect/README.md:20-28](), [swebench/collect/get_tasks_pipeline.py:1-4]()

## Prerequisites

### GitHub Token

A GitHub personal access token is required for API access. The token should be set as an environment variable:

```bash
export GITHUB_TOKEN=$(gh auth token)
```

For parallel processing with multiple tokens (recommended for large collections):

```bash
export GITHUB_TOKENS=token1,token2,token3
```

**Sources:** [swebench/collect/print_pulls.py:106-107](), [swebench/collect/get_tasks_pipeline.py:118-122]()

### Repository Selection

The collection pipeline is designed for PyPI packages but can work with any GitHub repository that contains:
- Merged pull requests with associated issues.
- A test suite in the repository.
- Code patches that modify source files.

**Sources:** [swebench/collect/README.md:16]()

## Task Instance Structure

A task instance created by `create_instance` contains the following fields:

| Field | Type | Description |
|-------|------|-------------|
| `repo` | string | Repository name in `owner/name` format |
| `pull_number` | integer | GitHub pull request number |
| `instance_id` | string | Unique identifier (`owner__name-PR_number`) |
| `issue_numbers` | list[string] | Associated issue numbers |
| `base_commit` | string | SHA of the base commit |
| `patch` | string | Gold patch (excludes test files) |
| `test_patch` | string | Test patch (test files only) |
| `problem_statement` | string | Combined issue title and body |
| `hints_text` | string | Comments from issues before first commit |
| `created_at` | string | PR creation timestamp |

**Sources:** [swebench/collect/build_dataset.py:21-48]()

## Step 1: Collecting Pull Request Data

The `print_pulls.py` script retrieves PR metadata from GitHub's REST API using the `Repo` class wrapper.

### Basic Usage

Collect all PRs from a repository:

```bash
python -m swebench.collect.print_pulls \
    owner/repo \
    output-prs.jsonl \
    --token $GITHUB_TOKEN
```

### Advanced Options

| Option | Description | Example |
|--------|-------------|---------|
| `--max_pulls N` | Limit number of PRs collected | `--max_pulls 100` |
| `--cutoff_date YYYYMMDD` | Stop collecting before date | `--cutoff_date 20230101` |
| `--pull_number N` | Collect single PR | `--pull_number 1234` |

**Sources:** [swebench/collect/print_pulls.py:87-138]()

### Rate Limiting and API Interaction

The `Repo` class implements automatic rate limit handling and pagination:

```mermaid
sequenceDiagram
    participant Script as print_pulls.py
    participant Repo as Repo.call_api()
    participant API as GitHub API
    
    Script->>Repo: get_all_pulls()
    loop For each page via get_all_loop()
        Repo->>API: pulls.list(page=N)
        alt Rate limit OK
            API-->>Repo: Pull data
            Repo-->>Script: Yield pulls
        else Rate limit exceeded (HTTP 403)
            API-->>Repo: HTTP 403 Forbidden
            loop Every 5 minutes
                Repo->>API: rate_limit.get()
                alt Limit reset
                    API-->>Repo: remaining > 0
                    Repo->>API: Retry request
                else Still limited
                    API-->>Repo: remaining = 0
                    Note over Repo: Sleep 5 minutes
                end
            end
        end
    end
```

**Sources:** [swebench/collect/utils.py:50-77](), [swebench/collect/utils.py:111-171]()

## Step 2: Building Task Instances

The `build_dataset.py` script converts PR metadata to structured task instances.

### Validation Criteria

```mermaid
graph TD
    PR["Pull Request"] --> V1{"is_valid_pull()"}
    V1 -->|No| INV1["Invalid: Not merged<br/>or no issues"]
    V1 -->|Yes| V2{"create_instance()"}
    V2 --> V3{"is_valid_instance()"}
    V3 -->|No| INV2["Invalid: No patch<br/>or problem statement"]
    V3 -->|Yes| VALID["Valid Instance<br/>→ .jsonl.all"]
    VALID --> V5{"has_test_patch()"}
    V5 -->|No| TRAIN["Training Only"]
    V5 -->|Yes| EVAL["Evaluation Ready<br/>→ .jsonl"]
```

**Sources:** [swebench/collect/build_dataset.py:51-95]()

### Basic Usage

```bash
python -m swebench.collect.build_dataset \
    output-prs.jsonl \
    output-task-instances.jsonl \
    --token $GITHUB_TOKEN
```

This generates two files:
- `output-task-instances.jsonl.all`: All valid instances (for training).
- `output-task-instances.jsonl`: Instances with test patches (for evaluation).

**Sources:** [swebench/collect/build_dataset.py:97-188]()

## Step 3: Automated Pipeline

The `get_tasks_pipeline.py` script automates the entire workflow for multiple repositories with parallel token usage.

### Parallel Processing

```mermaid
graph TD
    ENV["GITHUB_TOKENS=<br/>token1,token2,token3"] --> SPLIT["split_instances()"]
    REPOS["Repository List"] --> SPLIT
    SPLIT --> P1["Pool Worker 1<br/>(token1)"]
    SPLIT --> P2["Pool Worker 2<br/>(token2)"]
    SPLIT --> P3["Pool Worker 3<br/>(token3)"]
    
    P1 --> CF1["construct_data_files()"]
    P2 --> CF2["construct_data_files()"]
    P3 --> CF3["construct_data_files()"]
    
    CF1 --> PR1["print_pulls.py"]
    PR1 --> B1["build_dataset.py"]
    
    CF2 --> PR2["print_pulls.py"]
    PR2 --> B2["build_dataset.py"]
    
    CF3 --> PR3["print_pulls.py"]
    PR3 --> B3["build_dataset.py"]
```

**Sources:** [swebench/collect/get_tasks_pipeline.py:18-140]()

## Mirroring Repositories

The `make_repo.sh` script is used to create a mirror repository of an existing GitHub repository, typically under the `swe-bench-repos` organization. This is useful for creating stable evaluation environments.

### Mirroring Process

1. **Verify Access**: Checks if the target repository exists via `gh repo view`.
2. **Create Mirror**: Creates a new private repository in the target organization.
3. **Mirror Push**: Performs a bare clone of the target and a mirror push to the new repository.
4. **Cleanup**: Removes GitHub automation files to prevent unwanted triggers:
    - `.github/workflows`
    - `.github/dependabot.yml`
    - `.devcontainer`
    - Metadata files like `CODEOWNERS`, `SECURITY.md`, and templates.

**Sources:** [swebench/collect/make_repo/make_repo.sh:1-133]()

## Quality Filtering (Lite Criteria)

For creating high-quality evaluation datasets like SWE-bench Lite, the `swebench/collect/make_lite/criteria.py` module provides filters:

| Filter Function | Purpose |
|-----------------|---------|
| `contains_git_commit_hash` | Excludes instances referencing specific 40-char SHAs. |
| `contains_hyperlinks` | Excludes external URL dependencies. |
| `contains_image` | Filters out multimodal/UI-heavy tasks. |
| `contains_issue_reference`| Filters tasks that reference other issues. |
| `leq_n_code_lines` | Limits patch size (default <= 25 lines). |
| `leq_n_files` | Limits modification scope (default <= 1 file). |
| `leq_n_hunks` | Limits patch fragmentation (default <= 3 hunks). |

**Sources:** [swebench/collect/make_lite/criteria.py:8-180]()

## Troubleshooting

### Resumable Processing
The `build_dataset.py` script supports resuming interrupted runs by reading the existing `.all` output file and skipping PRs already present in `seen_prs`.

**Sources:** [swebench/collect/build_dataset.py:120-139]()

### Common Failure Points
- **Rate Limits**: If `GITHUB_TOKENS` is not set, the pipeline will fail.
- **Missing Issues**: PRs without closing keywords (e.g., `fixes #123`) in the title, body, or commit messages are filtered out by `is_valid_pull`.
- **Empty Patches**: PRs that don't result in a valid diff are filtered out by `is_valid_instance`.

**Sources:** [swebench/collect/get_tasks_pipeline.py:118-122](), [swebench/collect/build_dataset.py:51-80](), [swebench/collect/utils.py:21-31]()

---

# Page: Development and Contribution

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/workflows/pytest.yaml](.github/workflows/pytest.yaml)
- [codecov.yml](codecov.yml)
- [docs/blog/index.md](docs/blog/index.md)
- [mkdocs.yml](mkdocs.yml)
- [tests/test_cli.py](tests/test_cli.py)

</details>



This page provides guidance for developers who want to contribute to the SWE-bench project. It covers development setup, testing infrastructure, documentation systems, CI/CD workflows, and contribution guidelines. For details on using SWE-bench as an end user, see [Installation and Setup](#9.1) and [Running Evaluations](#9.2).

## Purpose and Scope

This documentation helps contributors:

- Set up a local development environment
- Understand the repository structure and development tools
- Run tests and verify code changes
- Build and preview documentation locally
- Navigate the CI/CD pipeline
- Follow contribution best practices

The three child pages provide detailed information:
- [Testing Infrastructure](#10.1) — Document the test suite, pytest configuration, and coverage requirements.
- [Documentation System](#10.2) — Explain the MkDocs-based documentation site and auto-generated API reference.
- [CI/CD Workflows](#10.3) — Document GitHub Actions workflows for testing and deployment.

## Development Environment Setup

### Installation for Development

Install SWE-bench in editable mode with development dependencies. The project uses `uv` for fast dependency management as seen in the CI configuration [ .github/workflows/pytest.yaml:38-46]().

```bash
# Clone the repository
git clone https://github.com/SWE-bench/SWE-bench.git
cd SWE-bench

# Install with uv (recommended)
curl -LsSf https://astral.sh/uv/install.sh | sh
uv pip install --python ${Python_ROOT_DIR} '.'
uv pip install --python ${Python_ROOT_DIR} pytest pytest-cov

# Or with pip
pip install -e .
pip install pytest pytest-cov
```

### System Requirements

| Component | Requirement |
|-----------|-------------|
| Python | 3.10 or higher [ .github/workflows/pytest.yaml:37-37]() |
| Docker | Required for evaluation harness testing |
| Git | For version control |
| Storage | ~120GB for full Docker image cache |

Sources: [.github/workflows/pytest.yaml:37-46]()

## Repository Structure for Contributors

The SWE-bench repository is organized into functional modules for collection, evaluation (harness), and inference.

### Code to System Mapping

This diagram maps specific code entities to the high-level systems described in the documentation.

```mermaid
graph TD
    subgraph "Natural Language Space"
        EV[Evaluation System]
        DC[Data Collection]
        DS[Documentation System]
        CI[CI/CD Pipeline]
    end

    subgraph "Code Entity Space"
        RUN_EVAL["swebench.harness.run_evaluation"]
        DOCKER_UTILS["swebench.harness.docker_utils"]
        GET_TASKS["swebench.collect.get_tasks_pipeline"]
        MKDOCS_CONFIG["mkdocs.yml"]
        PYTEST_WF[".github/workflows/pytest.yaml"]
    end

    EV --> RUN_EVAL
    EV --> DOCKER_UTILS
    DC --> GET_TASKS
    DS --> MKDOCS_CONFIG
    CI --> PYTEST_WF
```

Sources: [mkdocs.yml:1-5]() , [.github/workflows/pytest.yaml:1-5]() , [tests/test_cli.py:5-5]()

## Testing Infrastructure Overview

SWE-bench uses `pytest` for testing with coverage reporting via Codecov. The testing infrastructure ensures code quality and prevents regressions.

### Test Execution Logic

The CI environment executes tests using `sjvrijn/pytest-last-failed` to prioritize previously failed tests [ .github/workflows/pytest.yaml:55-57]().

```mermaid
graph LR
    subgraph "tests/ directory"
        T_CLI["test_cli.py"]
        T_HARNESS["test_harness_utils.py"]
    end

    subgraph "Execution"
        PYTEST["pytest --cov"]
        COV_XML["coverage xml"]
    end

    T_CLI --> PYTEST
    T_HARNESS --> PYTEST
    PYTEST --> COV_XML
    COV_XML --> CODECOV["Codecov Upload"]
```

### Coverage Configuration
The project maintains a minimum coverage target of 45% as configured in `codecov.yml` [ codecov.yml:4-7](). Patch coverage is marked as informational [ codecov.yml:12-12]().

For detailed information on test structure and pytest configuration, see [Testing Infrastructure](#10.1).

Sources: [tests/test_cli.py:1-30]() , [codecov.yml:1-16]() , [.github/workflows/pytest.yaml:54-63]()

## Documentation System Overview

SWE-bench uses MkDocs with the Material theme for documentation [ mkdocs.yml:1-4](). The documentation includes user guides, API references, and a blog [ docs/blog/index.md:1-1]().

### Documentation Configuration

The system uses `mkdocstrings` to generate API documentation directly from Python docstrings [ mkdocs.yml:79-83]().

| Feature | Configuration / Path |
|---------|---------|
| Theme | Material [ mkdocs.yml:4-4]() |
| API Path | `swebench` [ mkdocs.yml:83-83]() |
| Blog | `plugins: - blog` [ mkdocs.yml:75-75]() |
| Custom CSS | `css/custom.css` [ mkdocs.yml:100-100]() |

### Building Documentation Locally

```bash
# Serve documentation with live reload
mkdocs serve
```

For comprehensive documentation system details, see [Documentation System](#10.2).

Sources: [mkdocs.yml:1-109]() , [docs/blog/index.md:1-3]()

## CI/CD Workflows Overview

SWE-bench uses GitHub Actions for continuous integration. The primary workflow is `pytest.yaml` which triggers on pushes and pull requests to the `main` branch [ .github/workflows/pytest.yaml:8-18]().

### CI/CD Pipeline Flow

```mermaid
graph TD
    TRIGGER["Push/PR to main"]
    CLEAN["Clean Python Cache"]
    INSTALL["Install uv & deps"]
    TEST["Run pytest --cov"]
    UPLOAD["Upload to Codecov"]

    TRIGGER --> CLEAN
    CLEAN --> INSTALL
    INSTALL --> TEST
    TEST --> UPLOAD
```

### Path Exclusions
To save resources, the CI does not run for changes only affecting documentation or the README [ .github/workflows/pytest.yaml:12-15]().

For detailed workflow configuration and secrets management, see [CI/CD Workflows](#10.3).

Sources: [.github/workflows/pytest.yaml:1-64]()

## Contribution Guidelines

### Reporting Issues
The project provides templates for bug reports and feature requests [ .github/ISSUE_TEMPLATE/bug_report.yml:1-3](). Users are encouraged to search past issues before submitting [ .github/ISSUE_TEMPLATE/bug_report.yml:9-10]().

### Community Support
- **Discord**: For real-time discussion with developers [ .github/ISSUE_TEMPLATE/config.yml:3-5]().
- **GitHub Issues**: For formal bug reports and feature tracking [ .github/ISSUE_TEMPLATE/config.yml:7-8]().

### Code Quality Standards
- **Testing**: Add tests for new functionality in the `tests/` directory.
- **Coverage**: Maintain or improve code coverage (target: 45%+).
- **Documentation**: Update docstrings (Google style) and guides in `docs/`.

Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:1-60]() , [.github/ISSUE_TEMPLATE/config.yml:1-9]() , [mkdocs.yml:85-85]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/workflows/pytest.yaml](.github/workflows/pytest.yaml)
- [codecov.yml](codecov.yml)
- [swebench/harness/constants/java.py](swebench/harness/constants/java.py)
- [swebench/harness/constants/rust.py](swebench/harness/constants/rust.py)
- [swebench/harness/dockerfiles/c.py](swebench/harness/dockerfiles/c.py)
- [swebench/harness/grading.py](swebench/harness/grading.py)
- [swebench/harness/log_parsers/java.py](swebench/harness/log_parsers/java.py)
- [swebench/harness/reporting.py](swebench/harness/reporting.py)
- [swebench/harness/test_spec/python.py](swebench/harness/test_spec/python.py)
- [swebench/harness/utils.py](swebench/harness/utils.py)
- [tests/test_cli.py](tests/test_cli.py)
- [tests/test_evaluation.py](tests/test_evaluation.py)
- [tests/test_harness_utils.py](tests/test_harness_utils.py)
- [tests/test_log_parsers_java.py](tests/test_log_parsers_java.py)

</details>



## Purpose and Scope

This document describes SWE-bench's testing infrastructure, including the test suite organization, pytest configuration, continuous integration workflows, and coverage reporting. The testing system validates core utilities, log parsers for multiple languages, and ensures code quality through automated testing on every push and pull request.

For information about the evaluation system that tests model-generated patches against repository test suites, see [Evaluation System](#3). This page focuses specifically on testing the SWE-bench codebase itself.

## Test Suite Organization

SWE-bench uses `pytest` as its testing framework with a focused test suite that validates critical utility functions and language-specific components.

```mermaid
graph TB
    subgraph "Test Suite Structure [tests/]"
        ROOT["tests/"]
        
        HARNESS["test_harness_utils.py<br/>Utility Function Tests"]
        CLI["test_cli.py<br/>CLI Smoke Tests"]
        JAVA_PARSER["test_log_parsers_java.py<br/>Java Log Parsing Tests"]
        EVAL_TEST["test_evaluation.py<br/>Report Generation Tests"]
        
        ROOT --> HARNESS
        ROOT --> CLI
        ROOT --> JAVA_PARSER
        ROOT --> EVAL_TEST
    end
    
    subgraph "Code Entities [swebench/]"
        UTILS["swebench.harness.utils<br/>run_threadpool<br/>get_predictions_from_file"]
        PYTHON_SPEC["swebench.harness.test_spec.python<br/>clean_environment_yml<br/>clean_requirements"]
        JAVA_LOGS["swebench.harness.log_parsers.java<br/>parse_log_maven<br/>parse_log_gradle_custom"]
        REPORTING["swebench.harness.reporting<br/>make_run_report"]
    end
    
    HARNESS --> UTILS
    HARNESS --> PYTHON_SPEC
    JAVA_PARSER --> JAVA_LOGS
    EVAL_TEST --> REPORTING
```

**Sources:** [tests/test_harness_utils.py](), [tests/test_cli.py](), [tests/test_log_parsers_java.py](), [tests/test_evaluation.py]()

### Test Modules

| Module | Purpose | Key Test Cases |
|--------|---------|----------------|
| `test_harness_utils.py` | Validates core utility functions | Thread pool execution, environment cleaning, requirements processing |
| `test_cli.py` | Validates command-line interface | Help text generation, single instance evaluation smoke tests |
| `test_log_parsers_java.py` | Validates Java test output parsing | Maven BUILD SUCCESS/FAILURE, Gradle custom log events |
| `test_evaluation.py` | Validates reporting logic | `make_run_report` schema and file generation |

## Unit Tests

### Harness Utilities Tests

The `UtilTests` class in [tests/test_harness_utils.py:6-198]() provides comprehensive testing for critical harness utility functions.

#### Thread Pool Execution

The `test_run_threadpool_all_failures` test validates error handling in parallel execution [tests/test_harness_utils.py:7-14](). It ensures that `run_threadpool` correctly catches exceptions and populates the `failed` list when the worker function raises errors [swebench/harness/utils.py:80-108]().

**Sources:** [tests/test_harness_utils.py:7-14](), [swebench/harness/utils.py:80-108]()

#### Environment YAML and Requirements Cleaning

The environment cleaning tests validate `clean_environment_yml` and `clean_requirements`, which ensure reproducibility by replacing yanked packages (e.g., `types-pkg_resources` with `types-setuptools`) [swebench/harness/test_spec/python.py:25-28]().

1. **YAML Cleaning:** Targets only the `pip` section of conda environment files [swebench/harness/test_spec/python.py:55-113](). Validated by `test_environment_yml_cleaner` [tests/test_harness_utils.py:16-86]().
2. **Requirements Cleaning:** Processes standard `requirements.txt` files [swebench/harness/test_spec/python.py:184-206](). Validated by `test_requirements_txt_cleaner_version_specifiers` [tests/test_harness_utils.py:152-197]().

**Sources:** [swebench/harness/test_spec/python.py:55-206](), [tests/test_harness_utils.py:16-197]()

### Java Log Parser Tests

With the expansion to multi-language support, specific tests exist for parsing Java build tool outputs.

| Parser Function | Tool | Logic Tested |
|-----------------|------|--------------|
| `parse_log_maven` | Maven | Matches `BUILD SUCCESS/FAILURE` against pending `-Dtest` names [swebench/harness/log_parsers/java.py:6-65]() |
| `parse_log_gradle_custom` | Gradle | Handles interleaved output where test names and `PASSED/FAILED` statuses appear on different lines [swebench/harness/log_parsers/java.py:85-147]() |

**Sources:** [swebench/harness/log_parsers/java.py:6-147](), [tests/test_log_parsers_java.py]()

## Integration and Reporting Tests

### Reporting System Validation

The `test_make_run_report` function in [tests/test_evaluation.py:20-32]() validates the aggregation of individual instance results into a final JSON report.

```mermaid
graph LR
    PREDS["Predictions Dict"]
    DATASET["Full Dataset List"]
    CLIENT["Docker Client"]
    
    REPORT_FUNC["make_run_report<br/>(swebench/harness/reporting.py)"]
    
    OUTPUT["Report JSON<br/>(schema_version: 2)"]
    
    PREDS --> REPORT_FUNC
    DATASET --> REPORT_FUNC
    CLIENT --> REPORT_FUNC
    REPORT_FUNC --> OUTPUT
```

This test ensures that the `schema_version` is correctly set to `2` and that the resulting file contains the expected structure of resolved, unresolved, and error IDs [swebench/harness/reporting.py:17-160]().

**Sources:** [tests/test_evaluation.py:20-32](), [swebench/harness/reporting.py:17-160]()

### CLI Integration Tests

The `test_cli.py` module performs smoke tests on the `run_evaluation` entry point.

- `test_smoke_test`: Verifies that `python -m swebench.harness.run_evaluation --help` returns exit code 0 [tests/test_cli.py:4-9]().
- `test_one_instance`: Runs a full evaluation for a single instance (`sympy__sympy-20590`) using `gold` predictions to verify the end-to-end pipeline [tests/test_cli.py:12-29]().

**Sources:** [tests/test_cli.py:4-29]()

## CI/CD and Coverage

### GitHub Actions Workflow

The `Pytest` workflow [.github/workflows/pytest.yaml]() automates testing on Ubuntu.

1. **Setup:** Uses `uv` for high-performance dependency installation [ .github/workflows/pytest.yaml:38-46]().
2. **Execution:** Runs `pytest` with the `--cov` flag and uses `pytest-last-failed` to prioritize previously failing tests [.github/workflows/pytest.yaml:54-57]().
3. **Reporting:** Converts coverage to XML and uploads to Codecov [.github/workflows/pytest.yaml:58-64]().

**Sources:** [.github/workflows/pytest.yaml:1-64]()

### Coverage Requirements

Codecov thresholds are defined in `codecov.yml`.

- **Project Coverage:** Targeted at 45% [codecov.yml:4-8]().
- **Patch Coverage:** Set as informational only [codecov.yml:9-12]().
- **Annotations:** Disabled to reduce PR noise [codecov.yml:13-15]().

**Sources:** [codecov.yml:1-17]()

## Running Tests Locally

To run the full suite locally, ensure Docker is running and execute:

```bash
# Install test dependencies
pip install pytest pytest-cov

# Run all tests with coverage
pytest --cov

# Run specific language parser tests
pytest tests/test_log_parsers_java.py
```

### Local Environment Cleanup
The CI workflow includes steps to clean the environment which can be replicated locally [.github/workflows/pytest.yaml:47-53]():
- Remove `__pycache__` and `*.pyc` files.
- Uninstall any existing `swebench` package to ensure the local source is tested.

**Sources:** [.github/workflows/pytest.yaml:47-53]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy-docs.yml](.github/workflows/deploy-docs.yml)
- [docs/blog/index.md](docs/blog/index.md)
- [mkdocs.yml](mkdocs.yml)
- [swebench/collect/make_lite/README.md](swebench/collect/make_lite/README.md)
- [swebench/harness/constants/c.py](swebench/harness/constants/c.py)
- [swebench/harness/constants/go.py](swebench/harness/constants/go.py)

</details>



## Purpose and Scope

The Documentation System describes the MkDocs-based documentation infrastructure that powers the SWE-bench documentation site at https://swe-bench.com. This system integrates manually authored guides with auto-generated API references extracted directly from the Python source code. This ensures that technical details, such as the `TestSpec` dataclass or evaluation constants, remain synchronized with the codebase.

## Documentation Architecture

The SWE-bench documentation system uses MkDocs with the Material theme. It consists of three primary components: manually written Markdown documentation, auto-generated API references via `mkdocstrings`, and a GitHub Actions-based deployment pipeline.

### Documentation Data Flow

The following diagram illustrates how source code and markdown files are transformed into the live documentation site.

**Documentation Build Pipeline**
```mermaid
graph TB
    subgraph "Source_Space [Source Content]"
        MD["Manual Markdown Files<br/>docs/**/*.md"]
        PY["Python Source<br/>swebench/**/*.py"]
        CFG["mkdocs.yml<br/>Configuration"]
        CSS["Custom Styles<br/>docs/css/*.css"]
    end
    
    subgraph "Processing_Space [MkDocs Build]"
        MK_BUILD["mkdocs build"]
        
        subgraph "Plugins"
            MKDS["mkdocstrings-python"]
            BLOG["blog plugin"]
            SRCH["search plugin"]
        end
        
        PY -- "Extract Docstrings" --> MKDS
        MKDS -- "Generate API Markdown" --> MK_BUILD
        MD --> MK_BUILD
        CFG --> MK_BUILD
        CSS --> MK_BUILD
        BLOG --> MK_BUILD
     graph "Output_Space [Deployment]"
        MK_BUILD --> SITE["Static Site<br/>/site/"]
        SITE -- "gh-deploy" --> GHP["GitHub Pages<br/>swe-bench.com"]
    end
```
**Sources:** [mkdocs.yml:1-109](), [.github/workflows/deploy-docs.yml:1-48]()

## MkDocs Configuration

The `mkdocs.yml` file is the central manifest for the documentation system [mkdocs.yml:1-109]().

### Theme and UI Features
The project uses the `material` theme [mkdocs.yml:4]() with the following specific configurations:
*   **Palette**: Supports light and dark modes via `scheme: default` and `scheme: slate`, with automatic switching based on user system preferences [mkdocs.yml:10-28]().
*   **Navigation**: Uses `navigation.tabs` and `navigation.tabs.sticky` for a horizontal top-level menu [mkdocs.yml:30-31]().
*   **Code Interactivity**: Enables `content.code.copy` for one-click code copying and `content.code.annotate` for inline explanations [mkdocs.yml:35, 39]().
*   **Assets**: Uses `assets/swellama.svg` as both the logo and favicon [mkdocs.yml:8-9]().

### Markdown Extensions
To support technical documentation, several extensions are enabled [mkdocs.yml:40-53]():
*   `pymdownx.superfences`: Allows for complex nested blocks, including Mermaid diagrams.
*   `pymdownx.snippets`: Enables including snippets of code from other files with `check_paths: true` [mkdocs.yml:49-50]().
*   `admonition` & `pymdownx.details`: Support for "Note", "Warning", and collapsible "Details" blocks.

**Sources:** [mkdocs.yml:3-53]()

## Auto-Generated API Reference

The `mkdocstrings` plugin is used to bridge the "Natural Language Space" of documentation with the "Code Entity Space" of the `swebench` package [mkdocs.yml:79-95]().

### Plugin Configuration
The plugin is configured to use the `google` docstring style [mkdocs.yml:85](). It points to the `swebench` directory to find source files [mkdocs.yml:83]().

**API Generation Mapping**
```mermaid
graph LR
    subgraph "Code_Entity_Space [Python Entities]"
        CONST_GO["swebench/harness/constants/go.py"]
        CONST_C["swebench/harness/constants/c.py"]
        LITE_MOD["swebench/collect/make_lite/make_lite.py"]
    end

    subgraph "Doc_Space [Documentation Pages]"
        API_H["api/harness.md"]
        API_I["api/inference.md"]
        API_V["api/versioning.md"]
    end

    CONST_GO -- "mkdocstrings" --> API_H
    CONST_C -- "mkdocstrings" --> API_H
    LITE_MOD -- "mkdocstrings" --> API_V
```
**Sources:** [mkdocs.yml:79-95](), [swebench/harness/constants/go.py:1-74](), [swebench/harness/constants/c.py:1-65]()

### Implementation in Markdown
API documentation is pulled into the site using the `:::` identifier. For example, to document the harness, a page contains:
```markdown
::: swebench.harness
```
This triggers the handler to inspect `swebench/harness/` and render all functions and classes, such as `run_evaluation`, using the options defined in `mkdocs.yml`, such as `show_signature_annotations: true` [mkdocs.yml:89]().

## Blog and Supplemental Systems

*   **Blog**: A blog system is enabled via the `blog` plugin [mkdocs.yml:75](). The index for the blog is located at `docs/blog/index.md` [docs/blog/index.md:1-3]().
*   **Search**: Local search is provided by the `search` plugin [mkdocs.yml:77]().
*   **Lightbox**: Image zooming is handled by `glightbox` [mkdocs.yml:76]().

## Build and Deployment Process

The documentation is built and deployed automatically using GitHub Actions.

### Local Development
To preview changes locally, developers use the `mkdocs` CLI. The environment is typically prepared using `uv`:
1.  Install dependencies: `uv pip install '.[docs]'` [.github/workflows/deploy-docs.yml:42]().
2.  Serve locally: `mkdocs serve`.

### CI/CD Pipeline
The workflow in `.github/workflows/deploy-docs.yml` automates the lifecycle:
*   **Trigger**: On pushes to `main` or pull requests [ .github/workflows/deploy-docs.yml:8-15]().
*   **Build**: Runs `mkdocs build` on PRs to verify documentation integrity [.github/workflows/deploy-docs.yml:43-45]().
*   **Deploy**: Runs `mkdocs gh-deploy --force` only when changes are merged to `main`, pushing the static site to the `gh-pages` branch [.github/workflows/deploy-docs.yml:46-48]().
*   **Caching**: Uses `actions/cache` for `.cache` directory to speed up Material theme builds [.github/workflows/deploy-docs.yml:33-38]().

**Sources:** [.github/workflows/deploy-docs.yml:1-48]()

## Documentation Standards

The project enforces specific standards to maintain high-quality documentation:
1.  **Docstring Style**: All new Python code must use Google-style docstrings to ensure compatibility with `mkdocstrings` [mkdocs.yml:85]().
2.  **Navigation**: New pages must be manually added to the `nav` section in `mkdocs.yml` [mkdocs.yml:54-73]().
3.  **Lite Documentation**: Specific documentation for dataset variants, such as SWE-bench Lite, is maintained within the collection module and referenced in the main docs [swebench/collect/make_lite/README.md:1-14]().

**Sources:** [mkdocs.yml:54-95](), [swebench/collect/make_lite/README.md:1-14]()

---

# Page: CI/CD Workflows

# CI/CD Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/ISSUE_TEMPLATE/question.yml](.github/ISSUE_TEMPLATE/question.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/deploy-docs.yml](.github/workflows/deploy-docs.yml)
- [.github/workflows/pytest.yaml](.github/workflows/pytest.yaml)
- [codecov.yml](codecov.yml)
- [swebench/collect/make_lite/README.md](swebench/collect/make_lite/README.md)
- [swebench/harness/constants/c.py](swebench/harness/constants/c.py)
- [swebench/harness/constants/go.py](swebench/harness/constants/go.py)
- [tests/test_cli.py](tests/test_cli.py)

</details>



This document describes the continuous integration and continuous deployment (CI/CD) workflows that automatically test SWE-bench code changes and manage documentation. The system uses GitHub Actions to run pytest-based tests, report coverage metrics to Codecov, and deploy the MkDocs-based documentation site.

For information about the test infrastructure and test suite organization, see [Testing Infrastructure](#10.1). For documentation standards and local builds, see [Documentation System](#10.2).

## Overview

SWE-bench utilizes two primary GitHub Actions workflows:
1.  **Pytest (`pytest.yaml`)**: Executes the test suite and measures code coverage on every push and pull request.
2.  **Build Docs (`deploy-docs.yml`)**: Builds the documentation and deploys it to GitHub Pages when changes are merged into the main branch.

**Workflow Diagram: CI/CD Pipeline**

```mermaid
graph TD
    subgraph "Trigger Events"
        PUSH["Push to main<br/>or test-ci/**"]
        PR["Pull Request<br/>to main"]
    end
    
    subgraph "Path Filtering & Concurrency"
        PUSH --> FILTER{Paths Changed?}
        PR --> FILTER
        FILTER -->|"docs/, README.md,<br/>mkdocs.yml"| DOCS_ONLY["Trigger deploy-docs.yml"]
        FILTER -->|Code Files| CODE_CHANGE["Trigger pytest.yaml"]
    end
    
    subgraph "Testing Workflow (pytest.yaml)"
        CODE_CHANGE --> SETUP_PY["Setup Python 3.10<br/>Install uv"]
        SETUP_PY --> INSTALL_PY["uv pip install '.'<br/>pytest, pytest-cov"]
        INSTALL_PY --> RUN_PYTEST["pytest --exitfirst --cov"]
        RUN_PYTEST --> COV_XML["coverage xml"]
        COV_XML --> CODECOV["Upload to Codecov<br/>(Target: 45%)"]
    end
    
    subgraph "Documentation Workflow (deploy-docs.yml)"
        DOCS_ONLY --> SETUP_DOCS["Setup Python 3.x<br/>Install uv"]
        SETUP_DOCS --> INSTALL_DOCS["uv pip install '.[docs]'"]
        INSTALL_DOCS --> BUILD_DOCS["mkdocs build"]
        BUILD_DOCS --> DEPLOY{Is Main Branch?}
        DEPLOY -->|Yes| GHPAGES["mkdocs gh-deploy<br/>(to gh-pages)"]
        DEPLOY -->|No| PR_VERIFY["Verify build only"]
    end
```

Sources: [.github/workflows/pytest.yaml:1-64](), [.github/workflows/deploy-docs.yml:1-48]()

## Testing Workflow (pytest.yaml)

The `pytest.yaml` workflow ensures code quality by executing tests and measuring coverage before changes are merged.

### Workflow Triggers and Filtering
The workflow activates on pushes to `main` or `test-ci/**` branches and on all pull requests targeting `main` [[.github/workflows/pytest.yaml:7-18]](). It ignores changes exclusively in `docs/**`, `README.md`, or `mkdocs.yml` to save compute resources [[.github/workflows/pytest.yaml:12-22]]().

### Execution Steps
The job runs on `ubuntu-latest` and follows these technical steps:

1.  **Environment Setup**: Uses `actions/setup-python@v5` for Python 3.10 and installs the `uv` package manager via `curl` [[.github/workflows/pytest.yaml:35-40]]().
2.  **Dependency Installation**:
    *   Installs the core package: `uv pip install --python ${Python_ROOT_DIR} '.'` [[.github/workflows/pytest.yaml:43]]().
    *   Installs test tools: `uv pip install --python ${Python_ROOT_DIR} pytest pytest-cov` [[.github/workflows/pytest.yaml:46]]().
3.  **Clean State Enforcement**:
    *   Removes all `__pycache__` and `*.pyc` files [[.github/workflows/pytest.yaml:49-50]]().
    *   Uninstalls any existing `swebench` package to ensure the current source is tested [[.github/workflows/pytest.yaml:53]]().
4.  **Execution**: Uses `sjvrijn/pytest-last-failed@v2` with `--exitfirst --cov` flags [[.github/workflows/pytest.yaml:55-57]](). This action prioritizes running tests that failed in the previous run.
5.  **Coverage Reporting**: Converts results to XML via `coverage xml` and uploads to Codecov using `codecov/codecov-action@v4.0.1` [[.github/workflows/pytest.yaml:59-64]]().

Sources: [.github/workflows/pytest.yaml:27-64]()

## Documentation Workflow (deploy-docs.yml)

The `deploy-docs.yml` workflow manages the lifecycle of the documentation site.

### Concurrency and Permissions
To prevent race conditions during deployment to the `gh-pages` branch, the workflow uses a concurrency group `build-docs-${{ github.ref }}` [[.github/workflows/deploy-docs.yml:4-6]](). It requires `contents: write` permissions to push the built site [[.github/workflows/deploy-docs.yml:16-17]]().

### Implementation Details
1.  **Git Configuration**: Configures `github-actions[bot]` credentials for the deployment commit [[.github/workflows/deploy-docs.yml:25-28]]().
2.  **Caching**: Implements a weekly cache for `mkdocs-material` assets using a `cache_id` based on the UTC week number [[.github/workflows/deploy-docs.yml:32-38]]().
3.  **Build & Deploy Logic**:
    *   Installs documentation dependencies: `uv pip install --python ${Python_ROOT_DIR} '.[docs]'` [[.github/workflows/deploy-docs.yml:42]]().
    *   **Pull Requests**: Runs `mkdocs build` to verify the documentation compiles without errors [[.github/workflows/deploy-docs.yml:44-45]]().
    *   **Main Branch**: Runs `mkdocs gh-deploy --force` to update the live site [[.github/workflows/deploy-docs.yml:47-48]]().

Sources: [.github/workflows/deploy-docs.yml:1-48]()

## Coverage Configuration (codecov.yml)

The project enforces coverage standards through `codecov.yml`.

**Coverage Enforcement Mapping**

```mermaid
graph LR
    subgraph "Codecov Logic"
        CFG["codecov.yml"]
        CFG --> PROJECT["Project Status"]
        CFG --> PATCH["Patch Status"]
    end
    
    subgraph "Thresholds"
        PROJECT --> TARGET["target: 45%"]
        PATCH --> INFO["informational: true"]
    end
    
    subgraph "CI Impact"
        TARGET --> FAIL_COND["Fail if Total < 45%"]
        INFO --> NO_FAIL["Never fail on PR lines alone"]
    end
    
    subgraph "GitHub UI"
        ANNOT["annotations: false"]
        NO_FAIL --> ANNOT
    end
```

### Configuration Parameters
*   **Project Target**: The overall project coverage must be at least 45%. If it falls below this, the GitHub check fails [[codecov.yml:5-7]]().
*   **Patch Status**: Set to `informational: true`, meaning that even if a specific pull request has low coverage for its new lines, it will not block the CI pipeline [[codecov.yml:9-12]]().
*   **Annotations**: Disabled (`annotations: false`) to prevent Codecov from cluttering the GitHub "Files changed" view with uncovered line markers [[codecov.yml:13-15]]().

Sources: [codecov.yml:1-16]()

## Test Suite Integration

The CI workflows execute tests defined in the `tests/` directory. The primary entry point for integration testing is `tests/test_cli.py`.

### Key Test Entities
*   `test_smoke_test`: Executes `python -m swebench.harness.run_evaluation --help` to verify the CLI entry point and basic dependency resolution [[tests/test_cli.py:4-9]]().
*   `test_one_instance`: Performs a high-level integration test by running a full evaluation on the `sympy__sympy-20590` instance using the `--predictions_path gold` argument [[tests/test_cli.py:12-29]]().

**Test Data Flow**

```mermaid
sequenceDiagram
    participant CI as GitHub Action
    participant PY as Pytest
    participant EVAL as run_evaluation.py
    participant PROC as Subprocess
    
    CI->>PY: Run tests/test_cli.py
    PY->>EVAL: test_one_instance()
    EVAL->>PROC: python -m swebench.harness.run_evaluation
    Note over PROC: --instance_ids sympy__sympy-20590
    PROC-->>EVAL: ReturnCode 0
    EVAL-->>PY: Assert Success
    PY-->>CI: Pass Job
```

Sources: [tests/test_cli.py:1-30](), [.github/workflows/pytest.yaml:54-57]()

## Contribution Lifecycle

The CI/CD process is integrated into the contributor workflow via issue and pull request templates.

*   **Issue Templates**: The repository provides specialized templates for `bug_report.yml`, `feature_request.yml`, and `question.yml` to ensure developers receive necessary reproduction steps and system information [[.github/ISSUE_TEMPLATE/bug_report.yml:1-60]]().
*   **PR Template**: The `PULL_REQUEST_TEMPLATE.md` prompts contributors to link reference issues and explain implementation details, which facilitates the review of CI results [[.github/PULL_REQUEST_TEMPLATE.md:1-23]]().

Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:1-60](), [.github/PULL_REQUEST_TEMPLATE.md:1-23]()

---

# Page: API Reference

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

# Page: Core Package API

# Core Package API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [swebench/__init__.py](swebench/__init__.py)
- [swebench/collect/__init__.py](swebench/collect/__init__.py)
- [swebench/harness/__init__.py](swebench/harness/__init__.py)
- [swebench/versioning/__init__.py](swebench/versioning/__init__.py)
- [swebench/versioning/constants.py](swebench/versioning/constants.py)
- [swebench/versioning/get_versions.py](swebench/versioning/get_versions.py)

</details>



## Purpose and Scope

This document provides a comprehensive API reference for the top-level `swebench` package exports. When you import from `swebench` directly, these are the functions, classes, and constants available to you without needing to navigate sub-packages.

The `swebench` package acts as a convenience facade, re-exporting commonly used functionality from its sub-packages. This page documents what is available at the top level and provides a quick reference for their purposes.

For detailed documentation of:
- Evaluation harness internals, see [Harness API](#11.2)
- Data collection implementation details, see [Collection API](#11.3)
- Model inference utilities, see [Inference API](#11.4)
- Docker infrastructure details, see [Docker Infrastructure](#3.2)
- Grading system internals, see [Grading and Resolution](#3.4)

**Sources:** [swebench/__init__.py:1-69]()

## Package Organization

The `swebench` package is organized into five major functional areas, each containing related exports:

Title: swebench Package Export Structure
```mermaid
graph TB
    subgraph "swebench Package"
        VERSION["__version__<br/>Package metadata"]
        
        subgraph "Collection Pipeline"
            COLLECT1["build_dataset"]
            COLLECT2["get_tasks_pipeline"]
            COLLECT3["print_pulls"]
        end
        
        subgraph "Evaluation Harness"
            EVAL["run_evaluation"]
            THREAD["run_threadpool"]
        end
        
        subgraph "Docker Infrastructure"
            BUILD1["build_image"]
            BUILD2["build_base_images"]
            BUILD3["build_env_images"]
            BUILD4["build_instance_images"]
            BUILD5["build_instance_image"]
            BUILD6["setup_logger"]
            BUILD7["close_logger"]
            
            UTILS1["cleanup_container"]
            UTILS2["remove_image"]
            UTILS3["copy_to_container"]
            UTILS4["exec_run_with_timeout"]
            UTILS5["list_images"]
        end
        
        subgraph "Grading System"
            GRADE1["compute_fail_to_pass"]
            GRADE2["compute_pass_to_pass"]
            GRADE3["get_logs_eval"]
            GRADE4["get_eval_report"]
            GRADE5["get_resolution_status"]
            GRADE6["ResolvedStatus"]
            GRADE7["TestStatus"]
            PARSE["MAP_REPO_TO_PARSER"]
        end
        
        subgraph "Versioning System"
            CONST1["MAP_REPO_VERSION_TO_SPECS"]
            CONST2["MAP_REPO_TO_VERSION_PATHS"]
            CONST3["MAP_REPO_TO_VERSION_PATTERNS"]
            
            VER1["get_version"]
            VER2["get_versions_from_build"]
            VER3["get_versions_from_web"]
            VER4["map_version_to_task_instances"]
            VER5["split_instances"]
        end
        
        subgraph "Data Format Constants"
            KEY1["KEY_INSTANCE_ID"]
            KEY2["KEY_MODEL"]
            KEY3["KEY_PREDICTION"]
        end
    end
```

**Sources:** [swebench/__init__.py:1-69]()

## Package Version

### `__version__`

**Type:** `str`

The semantic version of the installed `swebench` package.

**Current Value:** `"4.1.0"`

**Usage:**
```python
import swebench
print(swebench.__version__)  # "4.1.0"
```

**Sources:** [swebench/__init__.py:1]()

## Collection Pipeline API

The collection pipeline functions enable creation of task instances from GitHub repositories. These functions scrape pull requests, extract patches, and construct benchmark instances.

| Function | Source Module | Purpose |
|----------|---------------|---------|
| `build_dataset` | `swebench.collect.build_dataset` | Convert raw pull request data into task instances |
| `get_tasks_pipeline` | `swebench.collect.get_tasks_pipeline` | End-to-end pipeline for task extraction |
| `print_pulls` | `swebench.collect.print_pulls` | Retrieve and print pull requests from GitHub |

### `build_dataset`

Main entry point for building a dataset of task instances from collected pull request data.

**Import:** `from swebench import build_dataset`

**Source Function:** `main()` in `swebench.collect.build_dataset` [swebench/__init__.py:3]()

**Purpose:** Processes `.jsonl` files containing GitHub pull request metadata, validates them, extracts patches, and generates task instances suitable for evaluation.

### `get_tasks_pipeline`

End-to-end pipeline that combines pull request retrieval and dataset building.

**Import:** `from swebench import get_tasks_pipeline`

**Source Function:** `main()` in `swebench.collect.get_tasks_pipeline` [swebench/__init__.py:4]()

**Purpose:** Orchestrates the complete collection workflow from GitHub API to task instances.

### `print_pulls`

Retrieve pull requests from GitHub repositories and output them in structured format.

**Import:** `from swebench import print_pulls`

**Source Function:** `main()` in `swebench.collect.print_pulls` [swebench/__init__.py:5]()

**Purpose:** Queries GitHub API for pull requests matching specified criteria, handles rate limiting, and writes results to `.jsonl` files.

**Sources:** [swebench/__init__.py:3-5]()

## Data Format Constants

These constants define the standard field names used throughout task instances and prediction files.

| Constant | Value | Purpose |
|----------|-------|---------|
| `KEY_INSTANCE_ID` | `"instance_id"` | Unique identifier for each task instance |
| `KEY_MODEL` | `"model_name_or_path"` | Model identifier in prediction files |
| `KEY_PREDICTION` | `"model_patch"` | Generated patch field in predictions |

**Sources:** [swebench/__init__.py:7-12](), [swebench/harness/constants.py:8-10]()

## Versioning System Constants

The versioning system ensures reproducible evaluation environments by mapping repositories and instances to specific version specifications.

| Constant | Type | Purpose |
|----------|------|---------|
| `MAP_REPO_VERSION_TO_SPECS` | `dict` | Maps (repo, version) tuples to environment specifications |
| `MAP_REPO_TO_VERSION_PATHS` | `dict` | Maps repositories to version file paths |
| `MAP_REPO_TO_VERSION_PATTERNS` | `dict` | Maps repositories to version extraction patterns |

### `MAP_REPO_VERSION_TO_SPECS`

**Type:** `dict[tuple[str, str], dict]`

**Purpose:** Central registry of environment configurations for each repository version. Used during Docker image building to ensure correct dependencies are installed.

**Sources:** [swebench/__init__.py:7-12](), [swebench/harness/constants.py:11]()

### `MAP_REPO_TO_VERSION_PATHS` and `MAP_REPO_TO_VERSION_PATTERNS`

These constants define where to look for version strings within a repository (e.g., `__init__.py`) and what regex patterns to use to extract them.

**Example Mappings:**
- `django/django`: `["django/__init__.py"]` [swebench/versioning/constants.py:4]()
- `pytest-dev/pytest`: `["src/_pytest/_version.py", "_pytest/_version.py"]` [swebench/versioning/constants.py:16]()

**Sources:** [swebench/versioning/constants.py:2-56]()

## Docker Build API

The Docker build API provides functions for constructing the three-tier Docker image hierarchy used in evaluation.

Title: Docker Image Building Functions
```mermaid
graph LR
    subgraph "Docker Build Functions"
        BUILD["build_image<br/>Generic image builder"]
        
        BASE["build_base_images<br/>OS + Miniconda"]
        ENV["build_env_images<br/>Python env + packages"]
        INST_MULTI["build_instance_images<br/>Multiple instances"]
        INST_SINGLE["build_instance_image<br/>Single instance"]
        
        LOG1["setup_logger<br/>Configure logging"]
        LOG2["close_logger<br/>Cleanup logging"]
    end
    
    BASE -->|"Base layer"| ENV
    ENV -->|"Env layer"| INST_MULTI
    ENV -->|"Env layer"| INST_SINGLE
    
    LOG1 -.->|"Used by"| BUILD
    LOG2 -.->|"Used by"| BUILD
```

| Function | Purpose |
|----------|---------|
| `build_image` | Low-level Docker image builder with customizable Dockerfile |
| `build_base_images` | Build base images with OS and Miniconda (tier 1) |
| `build_env_images` | Build environment images with dependencies (tier 2) |
| `build_instance_images` | Build multiple instance images with repo code (tier 3) |
| `build_instance_image` | Build a single instance image |
| `setup_logger` | Configure logging for build operations |
| `close_logger` | Cleanup and close logger handlers |

**Sources:** [swebench/__init__.py:14-22](), [swebench/harness/docker_build.py:15-21]()

## Docker Utilities API

Low-level utilities for Docker container and image management during evaluation.

| Function | Purpose |
|----------|---------|
| `cleanup_container` | Stop and remove a Docker container |
| `remove_image` | Delete a Docker image from the local registry |
| `copy_to_container` | Copy files/directories into a running container |
| `exec_run_with_timeout` | Execute command in container with timeout protection |
| `list_images` | List Docker images matching a pattern |

**Sources:** [swebench/__init__.py:24-30](), [swebench/harness/docker_utils.py:25-29]()

## Grading and Evaluation API

The grading API computes evaluation metrics by comparing test outcomes before and after patch application.

Title: Grading and Resolution Logic
```mermaid
graph TB
    subgraph "Grading Workflow"
        LOGS["Test Logs<br/>stdout/stderr"]
        PARSE["MAP_REPO_TO_PARSER<br/>Select parser"]
        
        LOGS --> PARSE
        PARSE --> STATUS["TestStatus objects"]
        
        STATUS --> F2P["compute_fail_to_pass<br/>Failed tests now passing"]
        STATUS --> P2P["compute_pass_to_pass<br/>Passing tests still passing"]
        
        F2P --> REPORT["get_eval_report<br/>Aggregate metrics"]
        P2P --> REPORT
        
        REPORT --> RES["get_resolution_status<br/>FULL/PARTIAL/NO"]
        
        RES --> FULL["ResolvedStatus.FULL<br/>F2P=1.0, P2P=1.0"]
        RES --> PARTIAL["ResolvedStatus.PARTIAL<br/>F2P>0, P2P=1.0"]
        RES --> NO["ResolvedStatus.NO<br/>Otherwise"]
    end
```

### Enums

| Enum | Values | Purpose |
|------|--------|---------|
| `TestStatus` | `PASSED`, `FAILED`, `SKIPPED`, `ERROR` | Test execution outcome |
| `ResolvedStatus` | `FULL`, `PARTIAL`, `NO` | Instance resolution status |

### Functions

| Function | Returns | Purpose |
|----------|---------|---------|
| `compute_fail_to_pass` | `float` | Ratio of failed tests that now pass (F2P metric) |
| `compute_pass_to_pass` | `float` | Ratio of passing tests still passing (P2P metric) |
| `get_logs_eval` | `dict` | Parse logs and extract test statuses |
| `get_eval_report` | `dict` | Compute comprehensive evaluation report |
| `get_resolution_status` | `ResolvedStatus` | Determine if instance is fully/partially/not resolved |

**Sources:** [swebench/__init__.py:32-40](), [swebench/harness/grading.py:32-39]()

### `MAP_REPO_TO_PARSER`

**Type:** `dict[str, callable]`

Maps repository names to their appropriate log parser functions. Each repository may use different testing frameworks (pytest, Django, Jest, etc.), requiring specialized parsing logic.

**Sources:** [swebench/__init__.py:42-44](), [swebench/harness/log_parsers.py:43]()

## Evaluation Execution API

### `run_evaluation`

**Import:** `from swebench import run_evaluation`

**Source Function:** `main()` in `swebench.harness.run_evaluation` [swebench/__init__.py:47]()

**Purpose:** Main entry point for running the evaluation harness. Orchestrates the complete evaluation workflow including image building, test execution, and grading.

**Sources:** [swebench/__init__.py:46-48]()

## Utilities API

### `run_threadpool`

**Signature:** `run_threadpool(func, items, max_workers, logger) -> list`

**Purpose:** Execute a function over a list of items in parallel using a thread pool. Provides progress logging and exception handling.

**Sources:** [swebench/__init__.py:50-52](), [swebench/harness/utils.py:51]()

## Versioning API

Functions for version extraction, mapping, and instance splitting based on repository versions.

| Function | Purpose |
|----------|---------|
| `get_version` | Extract version from a repository at a specific commit |
| `get_versions_from_build` | Extract version by building the package |
| `get_versions_from_web` | Extract version from web-hosted version files |
| `map_version_to_task_instances` | Assign versions to task instances |
| `split_instances` | Split instances into version groups |

### `get_version`

**Signature:** `get_version(instance, is_build=False, path_repo=None) -> str` [swebench/versioning/get_versions.py:58]()

**Purpose:** Extracts the software version from a repository at a specific commit SHA by searching predefined paths [swebench/versioning/get_versions.py:77]() or building the repo [swebench/versioning/get_versions.py:187]().

### `map_version_to_task_instances`

**Signature:** `map_version_to_task_instances(task_instances: list) -> dict` [swebench/versioning/get_versions.py:106]()

**Purpose:** Creates a map of version keys to lists of task instances. If versions are missing, it attempts to look them up via `get_version` [swebench/versioning/get_versions.py:124]().

**Sources:** [swebench/__init__.py:54-68](), [swebench/versioning/get_versions.py:58-131]()

## API Stability and Versioning

The `swebench` package follows semantic versioning as documented in the changelog.

### Version History

| Version | Release Date | Notable Changes |
|---------|--------------|-----------------|
| 4.1.0 | Current | Latest stable release [swebench/__init__.py:1]() |
| 2.0.0 | 2024-06-27 | Major upgrade: Docker-based evaluation harness [CHANGELOG.md:41-48]() |
| 1.1.0 | 2024-04-15 | Added `env_vars_test` and `pip_packages` changes [CHANGELOG.md:53-64]() |
| 1.0.1 | 2024-03-31 | First stable PyPI release [CHANGELOG.md:78-82]() |

**Sources:** [swebench/__init__.py:1](), [CHANGELOG.md:1-111]()

---

# Page: Harness API

# Harness API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/assets/evaluation.md](docs/assets/evaluation.md)
- [docs/guides/evaluation.md](docs/guides/evaluation.md)
- [docs/reference/harness.md](docs/reference/harness.md)
- [pyproject.toml](pyproject.toml)
- [swebench/harness/docker_build.py](swebench/harness/docker_build.py)
- [swebench/harness/docker_utils.py](swebench/harness/docker_utils.py)
- [swebench/harness/dockerfiles/__init__.py](swebench/harness/dockerfiles/__init__.py)
- [swebench/harness/dockerfiles/javascript.py](swebench/harness/dockerfiles/javascript.py)
- [swebench/harness/dockerfiles/python.py](swebench/harness/dockerfiles/python.py)
- [swebench/harness/grading.py](swebench/harness/grading.py)
- [swebench/harness/modal_eval/run_evaluation_modal.py](swebench/harness/modal_eval/run_evaluation_modal.py)
- [swebench/harness/prepare_images.py](swebench/harness/prepare_images.py)
- [swebench/harness/reporting.py](swebench/harness/reporting.py)
- [swebench/harness/run_evaluation.py](swebench/harness/run_evaluation.py)
- [swebench/harness/test_spec/test_spec.py](swebench/harness/test_spec/test_spec.py)
- [tests/test_evaluation.py](tests/test_evaluation.py)

</details>



This page provides detailed API documentation for the SWE-bench evaluation harness module (`swebench.harness`). The harness API is responsible for orchestrating the complete evaluation workflow: loading datasets, building Docker images, running instances in containers, and collecting results.

For information about the overall evaluation system architecture, see [Evaluation System](#3). For details on test specifications and Docker infrastructure, see [Test Specifications](#3.3) and [Docker Infrastructure](#3.2).

## Overview

The harness API consists of several key modules:

- **`run_evaluation.py`** - Main orchestration logic and entry points [swebench/harness/run_evaluation.py:1-63]().
- **`prepare_images.py`** - Utility for pre-building Docker images [swebench/harness/prepare_images.py:1-12]().
- **`docker_build.py`** - Docker image building and container creation [swebench/harness/docker_build.py:1-25]().
- **`docker_utils.py`** - Low-level Docker operations and utilities [swebench/harness/docker_utils.py:1-15]().
- **`grading.py`** - Logic for parsing logs and determining resolution status [swebench/harness/grading.py:1-24]().
- **`modal_eval/`** - Logic for cloud-based evaluation on Modal [swebench/harness/modal_eval/run_evaluation_modal.py:1-38]().

The API supports both programmatic access and CLI execution via `python -m swebench.harness.run_evaluation`.

## Main Orchestration API

### Entry Point Functions

#### `run_instance()`

Evaluates a single task instance by applying a patch and running tests in a Docker container.

**Signature:**
```python
def run_instance(
    test_spec: TestSpec,
    pred: dict,
    rm_image: bool,
    force_rebuild: bool,
    client: docker.DockerClient,
    run_id: str,
    timeout: int | None = None,
    rewrite_reports: bool = False,
) -> dict
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `test_spec` | `TestSpec` | Test specification for the instance [swebench/harness/test_spec/test_spec.py:28-48](). |
| `pred` | `dict` | Prediction with keys: `model_name_or_path`, `model_patch`, `instance_id` [swebench/harness/run_evaluation.py:86](). |
| `rm_image` | `bool` | Remove instance image after execution [swebench/harness/run_evaluation.py:87](). |
| `force_rebuild` | `bool` | Force rebuild instance image [swebench/harness/run_evaluation.py:88](). |
| `client` | `docker.DockerClient` | Docker client [swebench/harness/run_evaluation.py:89](). |
| `run_id` | `str` | Run identifier [swebench/harness/run_evaluation.py:90](). |
| `timeout` | `int \| None` | Test execution timeout [swebench/harness/run_evaluation.py:91](). |
| `rewrite_reports` | `bool` | Only regenerate report from existing output [swebench/harness/run_evaluation.py:92](). |

**Returns:** Dictionary with keys `completed` (bool) and `resolved` (bool) [swebench/harness/run_evaluation.py:114-123]().

**Execution Flow:**

```mermaid
graph TB
    START["run_instance()"]
    CHECK_REPORT{"report.json<br/>exists?"}
    LOAD_REPORT["Load existing report"]
    BUILD_CONTAINER["build_container()"]
    START_CONTAINER["container.start()"]
    COPY_PATCH["copy_to_container()<br/>patch.diff"]
    APPLY_PATCH["Apply patch<br/>GIT_APPLY_CMDS"]
    APPLY_SUCCESS{"Patch<br/>applied?"}
    GIT_DIFF_BEFORE["git diff (before)"]
    COPY_EVAL["copy_to_container()<br/>eval.sh"]
    EXEC_TESTS["exec_run_with_timeout()<br/>/bin/bash /eval.sh"]
    TIMEOUT{"Timed<br/>out?"}
    GIT_DIFF_AFTER["git diff (after)"]
    GRADE["get_eval_report()"]
    SAVE_REPORT["Write report.json"]
    CLEANUP["cleanup_container()"]
    RETURN["Return result"]
    
    START --> CHECK_REPORT
    CHECK_REPORT -->|yes| LOAD_REPORT
    CHECK_REPORT -->|no| BUILD_CONTAINER
    BUILD_CONTAINER --> START_CONTAINER
    START_CONTAINER --> COPY_PATCH
    COPY_PATCH --> APPLY_PATCH
    APPLY_PATCH --> APPLY_SUCCESS
    APPLY_SUCCESS -->|no| CLEANUP
    APPLY_SUCCESS -->|yes| GIT_DIFF_BEFORE
    GIT_DIFF_BEFORE --> COPY_EVAL
    COPY_EVAL --> EXEC_TESTS
    EXEC_TESTS --> TIMEOUT
    TIMEOUT -->|yes| CLEANUP
    TIMEOUT -->|no| GIT_DIFF_AFTER
    GIT_DIFF_AFTER --> GRADE
    GRADE --> SAVE_REPORT
    SAVE_REPORT --> CLEANUP
    CLEANUP --> RETURN
    LOAD_REPORT --> RETURN
```

**Patch Application:** The function attempts three patch application strategies defined in `GIT_APPLY_CMDS` [swebench/harness/run_evaluation.py:64-68]():
1. `git apply --verbose`
2. `git apply --verbose --reject`
3. `patch --batch --fuzz=5 -p1 -i`

**Sources:** [swebench/harness/run_evaluation.py:71-273](), [swebench/harness/run_evaluation.py:64-68]().

---

#### `run_instances()`

Executes evaluation for multiple instances in parallel using a thread pool.

**Signature:**
```python
def run_instances(
    predictions: dict,
    instances: list,
    cache_level: str,
    clean: bool,
    force_rebuild: bool,
    max_workers: int,
    run_id: str,
    timeout: int,
    namespace: str | None = "swebench",
    instance_image_tag: str = "latest",
    env_image_tag: str = "latest",
    rewrite_reports: bool = False,
)
```

**Sources:** [swebench/harness/run_evaluation.py:276-371]().

## Docker Image Building API

### Image Hierarchy

SWE-bench uses a three-tier Docker image hierarchy [swebench/harness/dockerfiles/__init__.py:37-62]():

```mermaid
graph LR
    BASE["Base Image<br/>get_dockerfile_base()<br/>OS + Runtime"]
    ENV["Environment Image<br/>get_dockerfile_env()<br/>+ Dependencies"]
    INST["Instance Image<br/>get_dockerfile_instance()<br/>+ Repository Code"]
    
    BASE --> ENV
    ENV --> INST
```

### Core Building Functions

#### `build_image()`

Generic Docker image builder that creates an image from a Dockerfile and setup scripts.

**Signature:**
```python
def build_image(
    image_name: str,
    setup_scripts: dict,
    dockerfile: str,
    platform: str,
    client: docker.DockerClient,
    build_dir: Path,
    nocache: bool = False,
)
```

**Sources:** [swebench/harness/docker_build.py:76-160]().

---

#### `build_container()`

Creates a Docker container from an instance image with specific security capabilities and persistence.

**Signature:**
```python
def build_container(
    test_spec: TestSpec,
    client: docker.DockerClient,
    run_id: str,
    logger: logging.Logger,
    nocache: bool,
    force_rebuild: bool = False,
)
```

**Returns:** A `docker.models.containers.Container` object configured with `DOCKER_USER` and specific `cap_add` capabilities if defined in `test_spec.docker_specs` [swebench/harness/docker_build.py:470-532]().

**Sources:** [swebench/harness/docker_build.py:470-532]().

## Grading and Resolution API

#### `get_logs_eval()`

Parses a test log file to extract the status map of test cases.

**Signature:**
```python
def get_logs_eval(test_spec: TestSpec, log_fp: str) -> tuple[dict[str, str], bool]
```

**Behavior:**
- Identifies the correct parser using `MAP_REPO_TO_PARSER` [swebench/harness/grading.py:53]().
- Extracts content between `START_TEST_OUTPUT` and `END_TEST_OUTPUT` [swebench/harness/grading.py:74-79]().
- Falls back to parsing the entire log if markers are missing (common in Modal) [swebench/harness/grading.py:86-89]().

**Sources:** [swebench/harness/grading.py:39-91]().

---

#### `get_eval_tests_report()`

Computes metrics by comparing evaluation results against gold results.

**Signature:**
```python
def get_eval_tests_report(
    eval_status_map: dict[str, str],
    gold_results: dict[str, str],
    calculate_to_fail: bool = False,
    eval_type: EvalType = EvalType.PASS_AND_FAIL,
) -> dict[str, dict[str, list[str]]]
```

**Metrics Calculated:**
- **Fail-to-Pass (F2P)**: Tests that failed in gold but passed in eval [swebench/harness/grading.py:144-148]().
- **Pass-to-Pass (P2P)**: Tests that passed in gold and must remain passing [swebench/harness/grading.py:150-154]().

**Sources:** [swebench/harness/grading.py:94-191]().

## Container Lifecycle and Utilities

#### `exec_run_with_timeout()`

Executes a command in a container using a separate thread to enforce a timeout.

**Signature:**
```python
def exec_run_with_timeout(container, cmd, timeout: int | None = 60)
```

**Behavior:**
- Uses `container.client.api.exec_start` with `stream=True` [swebench/harness/docker_utils.py:195]().
- If the thread is alive after the timeout, it attempts to kill the process inside the container using the PID from `exec_inspect` [swebench/harness/docker_utils.py:211-214]().

**Sources:** [swebench/harness/docker_utils.py:175-217]().

---

#### `cleanup_container()`

Forcefully stops and removes a container, including a `SIGKILL` fallback if the standard API call fails.

**Signature:**
```python
def cleanup_container(client, container, logger)
```

**Sources:** [swebench/harness/docker_utils.py:100-173]().

## Cloud Execution (Modal)

#### `ModalSandboxRuntime`

A class for managing evaluation environments within Modal Sandboxes.

**Key Methods:**
- `_get_sandbox()`: Creates a `modal.Sandbox` with retry logic and specific CPU allocations [swebench/harness/modal_eval/run_evaluation_modal.py:72-86]().
- `exec()`: Executes a command and captures stdout/stderr streams simultaneously to avoid blocking [swebench/harness/modal_eval/run_evaluation_modal.py:119-138]().
- `get_instance_image()`: Dynamically constructs a `modal.Image` by converting `TestSpec` scripts into `run_commands` [swebench/harness/modal_eval/run_evaluation_modal.py:160-205]().

**Sources:** [swebench/harness/modal_eval/run_evaluation_modal.py:51-205]().

## Code Entity Mapping

The following diagram maps high-level evaluation concepts to specific code entities within the `swebench.harness` package.

```mermaid
classDiagram
    class EvaluationOrchestrator {
        run_evaluation.py
        run_instance()
        run_instances()
    }
    class DockerManager {
        docker_build.py
        build_container()
        build_image()
        docker_utils.py
        cleanup_container()
    }
    class GradingSystem {
        grading.py
        get_logs_eval()
        get_eval_tests_report()
        log_parsers.py
        MAP_REPO_TO_PARSER
    }
    class CloudRuntime {
        run_evaluation_modal.py
        ModalSandboxRuntime
        run_instances_modal()
    }

    EvaluationOrchestrator --> DockerManager : uses
    EvaluationOrchestrator --> GradingSystem : invokes
    EvaluationOrchestrator --> CloudRuntime : delegates to
```

**Sources:** [swebench/harness/run_evaluation.py:1-63](), [swebench/harness/docker_build.py:1-25](), [swebench/harness/grading.py:1-24](), [swebench/harness/modal_eval/run_evaluation_modal.py:1-38]().

---

# Page: Collection API

# Collection API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [swebench/collect/__init__.py](swebench/collect/__init__.py)
- [swebench/collect/build_dataset.py](swebench/collect/build_dataset.py)
- [swebench/collect/get_tasks_pipeline.py](swebench/collect/get_tasks_pipeline.py)
- [swebench/collect/make_lite/criteria.py](swebench/collect/make_lite/criteria.py)
- [swebench/collect/print_pulls.py](swebench/collect/print_pulls.py)
- [swebench/collect/utils.py](swebench/collect/utils.py)
- [swebench/harness/__init__.py](swebench/harness/__init__.py)
- [swebench/versioning/__init__.py](swebench/versioning/__init__.py)
- [swebench/versioning/get_versions.py](swebench/versioning/get_versions.py)
- [tests/test_collect_cli.py](tests/test_collect_cli.py)
- [tests/test_data/pvlib.jsonl](tests/test_data/pvlib.jsonl)

</details>



## Purpose and Scope

This page documents the programmatic API for the `swebench.collect` module, which provides functions for extracting pull request data from GitHub repositories and converting them into SWE-bench task instances. This API reference covers function signatures, parameters, return types, and usage patterns for programmatic access to the collection pipeline.

For conceptual documentation on the collection system architecture and data flow, see [Data Collection System](#5). For detailed guides on using the collection tools from the command line, see [Creating New Task Instances](#9.4).

---

## API Overview

The collection API consists of three main entry points and supporting utilities:

| Function | Purpose | Input | Output |
|----------|---------|-------|--------|
| `print_pulls` | Retrieve PR data from GitHub API | Repository name, GitHub token | JSONL file with raw PR metadata |
| `build_dataset` | Convert PRs to task instances | PR JSONL file | Task instance JSONL files (.jsonl and .jsonl.all) |
| `get_tasks_pipeline` | Orchestrate collection for multiple repos | List of repositories | PR and task files for each repo |

**Sources:** [swebench/collect/print_pulls.py:23-50](), [swebench/collect/build_dataset.py:97-188](), [swebench/collect/get_tasks_pipeline.py:97-140]()

---

## Collection Pipeline Architecture

The following diagram shows how the main API functions interact and transform data through the collection pipeline:

```mermaid
graph TB
    subgraph "API Entry Points"
        GPT["get_tasks_pipeline(repos, path_prs, path_tasks)"]
        PP["print_pulls(repo_name, output, token)"]
        BD["build_dataset(pr_file, output, token)"]
    end
    
    subgraph "Core Classes"
        REPO["Repo(owner, name, token)"]
        API["GhApi (ghapi library)"]
    end
    
    subgraph "Utility Functions"
        EPS["extract_problem_statement_and_hints()"]
        EPT["extract_patches()"]
        ERI["extract_resolved_issues()"]
        IVP["is_valid_pull()"]
        IVI["is_valid_instance()"]
        HTP["has_test_patch()"]
    end
    
    subgraph "Data Files"
        PRS["PR Files<br/>(owner-name-prs.jsonl)"]
        TASKS["Task Files<br/>(owner-name-task-instances.jsonl)"]
        TASKSALL["Task Files All<br/>(*.jsonl.all)"]
    end
    
    GPT -->|"calls for each repo"| PP
    GPT -->|"calls for each PR file"| BD
    
    PP -->|"creates"| REPO
    PP -->|"writes"| PRS
    
    BD -->|"reads"| PRS
    BD -->|"creates"| REPO
    BD -->|"uses"| EPS
    BD -->|"uses"| EPT
    BD -->|"uses"| IVP
    BD -->|"uses"| IVI
    BD -->|"uses"| HTP
    BD -->|"writes valid instances"| TASKS
    BD -->|"writes all instances"| TASKSALL
    
    REPO -->|"wraps"| API
    REPO -->|"provides"| ERI
```

**Sources:** [swebench/collect/print_pulls.py:87-114](), [swebench/collect/build_dataset.py:97-188](), [swebench/collect/get_tasks_pipeline.py:97-140]()

---

## Main Functions

### print_pulls

Retrieves pull request data from a GitHub repository and writes it to a JSONL file. Each line contains the complete metadata for one pull request, including title, body, commit information, and resolved issues.

**Signature:**
```python
def main(
    repo_name: str,
    output: str,
    token: Optional[str] = None,
    max_pulls: int = None,
    cutoff_date: str = None,
    pull_number: int = None,
) -> None
```

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `repo_name` | `str` | Yes | Repository in format `owner/name` (e.g., `"django/django"`) |
| `output` | `str` | Yes | Path to output JSONL file |
| `token` | `Optional[str]` | No | GitHub API token; defaults to `GITHUB_TOKEN` env variable |
| `max_pulls` | `int` | No | Maximum number of PRs to retrieve; `None` for all |
| `cutoff_date` | `str` | No | Stop retrieval at this date (format: `YYYYMMDD`) |
| `pull_number` | `int` | No | Retrieve only this specific PR number |

**Behavior:**

- If `pull_number` is specified, retrieves only that single PR via `log_single_pull()` [swebench/collect/print_pulls.py:52-85]().
- Otherwise, iterates through all PRs via `log_all_pulls()` [swebench/collect/print_pulls.py:23-50]().
- For each PR, extracts `resolved_issues` using keyword detection [swebench/collect/utils.py:78-109]().
- Writes one PR per line in JSON format using `fastcore.xtras.obj2dict` [swebench/collect/print_pulls.py:45]().

**Sources:** [swebench/collect/print_pulls.py:87-138](), [swebench/collect/print_pulls.py:23-50](), [swebench/collect/print_pulls.py:52-85]()

---

### build_dataset

Converts raw pull request data into SWE-bench task instances by extracting patches, problem statements, and test suites. Produces two output files: one with instances that have test patches (for evaluation) and one with all valid instances (for training).

**Signature:**
```python
def main(pr_file: str, output: str, token: Optional[str] = None) -> None
```

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `pr_file` | `str` | Yes | Path to input JSONL file containing PR data |
| `output` | `str` | Yes | Path to output JSONL file (will create `output` and `output.all`) |
| `token` | `Optional[str]` | No | GitHub API token; defaults to `GITHUB_TOKEN` env variable |

**Output Files:**

| File | Content | Purpose |
|------|---------|---------|
| `{output}` | Instances with test patches | Evaluation dataset |
| `{output}.all` | All valid instances | Training dataset (includes instances without tests) |

**Instance Structure:**

Each line in the output files is a JSON object with these fields, constructed by `create_instance` [swebench/collect/build_dataset.py:21-48]():

```python
{
    "repo": str,              # "owner/name" format
    "pull_number": int,       # PR number
    "instance_id": str,       # "owner__name-pull_number"
    "issue_numbers": list,    # List of resolved issue numbers
    "base_commit": str,       # SHA of base commit
    "patch": str,             # Gold patch (non-test files)
    "test_patch": str,        # Test patch (test files)
    "problem_statement": str, # Issue title + body
    "hints_text": str,        # Comments before first commit
    "created_at": str         # ISO 8601 timestamp
}
```

**Validation Logic:**

The function applies three levels of filtering:

1. **PR Validation** (`is_valid_pull`) [swebench/collect/build_dataset.py:51-64]():
   - PR must be merged (`merged_at` is not None).
   - PR must have at least one resolved issue.

2. **Instance Validation** (`is_valid_instance`) [swebench/collect/build_dataset.py:67-80]():
   - Must have non-empty `patch`.
   - Must have non-empty `problem_statement`.

3. **Test Patch Check** (`has_test_patch`) [swebench/collect/build_dataset.py:83-94]():
   - Must have non-empty `test_patch`.

**Sources:** [swebench/collect/build_dataset.py:97-197](), [swebench/collect/build_dataset.py:21-48](), [swebench/collect/build_dataset.py:51-94]()

---

### get_tasks_pipeline

Orchestrates the collection pipeline for multiple repositories, optionally using multiple GitHub tokens for parallel processing. This is the highest-level API for bulk collection.

**Signature:**
```python
def main(
    repos: list,
    path_prs: str,
    path_tasks: str,
    max_pulls: int = None,
    cutoff_date: str = None,
) -> None
```

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `repos` | `list` | Yes | List of repositories in `owner/name` format |
| `path_prs` | `str` | Yes | Directory to store PR JSONL files |
| `path_tasks` | `str` | Yes | Directory to store task instance JSONL files |
| `max_pulls` | `int` | No | Maximum pulls per repository |
| `cutoff_date` | `str` | No | Date cutoff in `YYYYMMDD` format |

**Environment Requirements:**

- `GITHUB_TOKENS` environment variable: Comma-separated list of GitHub tokens [swebench/collect/get_tasks_pipeline.py:118-123]().
- The function splits repositories across available tokens for parallel processing using a `multiprocessing.Pool` [swebench/collect/get_tasks_pipeline.py:124-139]().

**Processing Flow:**

```mermaid
graph LR
    INPUT["repos list"]
    SPLIT["split_instances()"]
    POOL["Pool(n_tokens)"]
    
    subgraph "Per Token Thread"
        CDF["construct_data_files()"]
        PPCHECK{"PR file exists?"}
        PP["print_pulls()"]
        TCHECK{"Task file exists?"}
        BD["build_dataset()"]
    end
    
    OUTPUT_PR["path_prs/{repo}-prs.jsonl"]
    OUTPUT_TASK["path_tasks/{repo}-task-instances.jsonl"]
    
    INPUT --> SPLIT
    SPLIT --> POOL
    POOL --> CDF
    CDF --> PPCHECK
    PPCHECK -->|No| PP
    PP --> OUTPUT_PR
    PPCHECK -->|Yes| TCHECK
    OUTPUT_PR --> TCHECK
    TCHECK -->|No| BD
    BD --> OUTPUT_TASK
    TCHECK -->|Yes| OUTPUT_TASK
```

**Sources:** [swebench/collect/get_tasks_pipeline.py:97-167](), [swebench/collect/get_tasks_pipeline.py:41-95](), [swebench/collect/get_tasks_pipeline.py:18-38]()

---

## Repo Class

The `Repo` class encapsulates GitHub API interactions with rate limiting, pagination, and repository-specific parsing logic.

### Class Structure

```mermaid
classDiagram
    class Repo {
        +str owner
        +str name
        +str token
        +GhApi api
        +dict repo
        +__init__(owner, name, token)
        +call_api(func, **kwargs) dict
        +get_all_loop(func, per_page, num_pages, quiet, **kwargs) Iterator
        +get_all_issues(per_page, num_pages, direction, sort, state, quiet) Iterator
        +get_all_pulls(per_page, num_pages, direction, sort, state, quiet) Iterator
        +extract_resolved_issues(pull) list
    }
    
    class GhApi {
        <<external>>
        +pulls
        +issues
        +repos
        +rate_limit
    }
    
    Repo --> GhApi : uses
```

### Constructor

**Signature:**
```python
def __init__(self, owner: str, name: str, token: Optional[str] = None)
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `owner` | `str` | Repository owner (user or organization) |
| `name` | `str` | Repository name |
| `token` | `Optional[str]` | GitHub token; None uses unauthenticated access |

**Initialization:**
- Creates `GhApi` instance with provided token [swebench/collect/utils.py:47]().
- Fetches repository metadata via `api.repos.get` [swebench/collect/utils.py:48]().

**Sources:** [swebench/collect/utils.py:34-48]()

---

### Core Methods

#### call_api

Wrapper for GitHub API calls with automatic rate limit handling.

**Signature:**
```python
def call_api(self, func: Callable, **kwargs) -> dict | None
```

**Behavior:**
- Calls the provided API function with kwargs [swebench/collect/utils.py:62]().
- On `HTTP403ForbiddenError`: Polls rate limit every 5 minutes until reset [swebench/collect/utils.py:64-73]().
- On `HTTP404NotFoundError`: Returns `None` [swebench/collect/utils.py:74-76]().

**Sources:** [swebench/collect/utils.py:50-76]()

---

#### get_all_loop

Generic paginated API endpoint iterator.

**Signature:**
```python
def get_all_loop(
    self,
    func: Callable,
    per_page: int = 100,
    num_pages: Optional[int] = None,
    quiet: bool = False,
    **kwargs,
) -> Iterator
```

**Sources:** [swebench/collect/utils.py:111-170]()

---

#### extract_resolved_issues

Extracts issue numbers referenced by a pull request using keyword detection in title, body, and commit messages.

**Signature:**
```python
def extract_resolved_issues(self, pull: dict) -> list[str]
```

**Keywords recognized:** `close`, `closes`, `closed`, `fix`, `fixes`, `fixed`, `resolve`, `resolves`, `resolved` [swebench/collect/utils.py:21-31]().

**Sources:** [swebench/collect/utils.py:78-109]()

---

## Lite Criteria Functions

The `swebench.collect.make_lite.criteria` module provides filtering functions used to create the "Lite" version of the dataset by limiting task complexity.

| Function | Purpose |
|----------|---------|
| `leq_n_code_lines(patch, n=25)` | Checks if patch has $\le n$ lines of code changed [swebench/collect/make_lite/criteria.py:145-156](). |
| `leq_n_files(patch, n=1)` | Checks if patch modifies $\le n$ files [swebench/collect/make_lite/criteria.py:158-164](). |
| `leq_n_hunks(patch, n=3)` | Checks if patch has $\le n$ hunks [swebench/collect/make_lite/criteria.py:166-173](). |
| `leq_n_words(text, n=50)` | Checks if text (e.g., problem statement) has $\le n$ words [swebench/collect/make_lite/criteria.py:175-180](). |
| `contains_image(text)` | Returns True if text contains image/video file extensions [swebench/collect/make_lite/criteria.py:39-75](). |
| `contains_hyperlinks(text, repo)` | Returns True if text contains external URLs [swebench/collect/make_lite/criteria.py:22-37](). |
| `contains_pytest_match_arg(patch)`| Returns True if test patch uses `match` arguments in assertions [swebench/collect/make_lite/criteria.py:115-143](). |

**Sources:** [swebench/collect/make_lite/criteria.py:1-180]()

---

## Error Handling and Resilience

### Rate Limiting

The collection API implements automatic rate limit handling in both `call_api` and `get_all_loop`:

1. **Detection:** Catches `HTTP403ForbiddenError` [swebench/collect/utils.py:64]().
2. **Response:** Polls `api.rate_limit.get()` every 5 minutes [swebench/collect/utils.py:73]().
3. **Recovery:** Resumes when `resources.core.remaining > 0` [swebench/collect/utils.py:71]().

**Sources:** [swebench/collect/utils.py:50-76](), [swebench/collect/utils.py:152-166]()

### Incremental Collection

The `build_dataset` function supports incremental processing by checking existing output files and skipping already processed `instance_id` values [swebench/collect/build_dataset.py:122-139]().

**Sources:** [swebench/collect/build_dataset.py:122-139]()

---

# Page: Inference API

# Inference API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/inference.md](docs/api/inference.md)
- [swebench/inference/llamao/distributed_attention.py](swebench/inference/llamao/distributed_attention.py)
- [swebench/inference/llamao/modeling_flash_llama.py](swebench/inference/llamao/modeling_flash_llama.py)
- [swebench/inference/make_datasets/bm25_retrieval.py](swebench/inference/make_datasets/bm25_retrieval.py)
- [swebench/inference/make_datasets/create_instance.py](swebench/inference/make_datasets/create_instance.py)
- [swebench/inference/make_datasets/create_text_dataset.py](swebench/inference/make_datasets/create_text_dataset.py)
- [swebench/inference/make_datasets/eval_retrieval.py](swebench/inference/make_datasets/eval_retrieval.py)
- [swebench/inference/make_datasets/tokenize_dataset.py](swebench/inference/make_datasets/tokenize_dataset.py)
- [swebench/inference/make_datasets/utils.py](swebench/inference/make_datasets/utils.py)
- [swebench/inference/run_api.py](swebench/inference/run_api.py)
- [swebench/inference/run_live.py](swebench/inference/run_live.py)
- [swebench/inference/run_llama.py](swebench/inference/run_llama.py)

</details>



This page provides the API reference for the `swebench.inference` subpackage, which implements model inference capabilities for generating patches from task instances. This includes model loading, dataset preparation, retrieval-augmented generation (RAG), and various utility functions for processing model outputs.

## Overview

The inference system provides four main functional areas:

1.  **Model Execution**: Loading and running language models (SWE-Llama variants via `run_llama.py` or API-based models via `run_api.py`).
2.  **Dataset Utilities**: Tools for preparing text datasets, tokenization, and context window management via `create_text_dataset.py` and `create_instance.py`.
3.  **Retrieval System**: BM25-based file retrieval to select relevant context for large repositories via `bm25_retrieval.py`.
4.  **Patch Processing**: Functions for extracting, validating, and repairing patch outputs from model generations in `swebench/inference/make_datasets/utils.py`.

---

## Inference Architecture

The following diagram illustrates the flow from a raw SWE-bench task instance to a generated patch using the inference components.

### Data Flow: From Instance to Patch
```mermaid
graph TD
    subgraph "Dataset Preparation"
        DSET["SWE-bench Dataset"] --> CTD["create_text_dataset.py"]
        BM25["bm25_retrieval.py"] --> CTD
        CTD --> INST["create_instance.py"]
        INST --> TOK["tokenize_dataset.py"]
    end

    subgraph "Model Inference"
        TOK --> LLAMA["run_llama.py<br/>(Local Llama/PEFT)"]
        TOK --> API["run_api.py<br/>(OpenAI/Anthropic)"]
        LIVE["run_live.py<br/>(GitHub Issue)"] --> BM25
    end

    subgraph "Post-Processing"
        LLAMA --> UEXT["utils.py<br/>extract_diff()"]
        API --> UEXT
        UEXT --> UREP["utils.py<br/>repair_patch()"]
        UREP --> PRED["predictions.jsonl"]
    end

    subgraph "Evaluation"
        PRED --> EV["Evaluation Harness"]
    end
```
**Sources**: [swebench/inference/run_llama.py:1-23](), [swebench/inference/run_api.py:1-29](), [swebench/inference/make_datasets/create_text_dataset.py:1-23](), [swebench/inference/make_datasets/bm25_retrieval.py:1-22]()

---

## Model Execution API

### Local Llama Execution (`run_llama.py`)

This module handles local inference for Llama-based models, specifically optimized for the SWE-Llama series using Flash Attention and PEFT.

*   **`load_model(model_name_or_path, peft_path)`**: Loads a base model and optionally applies PEFT adapters. It uses a `DEVICE_MAPS` registry to allocate model layers across available GPUs [swebench/inference/run_llama.py:105-154]().
*   **`load_data(...)`**: Prepares the dataset by tokenizing, filtering by length (`min_len`/`max_len`), and sharding for parallel inference [swebench/inference/run_llama.py:163-243]().
*   **`RepeatingTokensCriteria`**: A custom `StoppingCriteria` that halts generation if the model enters a repetitive loop, defined by a minimum unique token threshold in the recent output window [swebench/inference/run_llama.py:256-289]().
*   **`generate(...)`**: The main execution loop that iterates through the dataset and writes results to a JSONL file [swebench/inference/run_llama.py:246-336]().

### API-Based Inference (`run_api.py`)

Supports proprietary models from OpenAI and Anthropic.

*   **`MODEL_LIMITS`**: Dictionary defining the context window for models like `gpt-4-1106-preview` (128k) and `claude-3-opus` (200k) [swebench/inference/run_api.py:32-45]().
*   **`MODEL_COST_PER_INPUT` / `MODEL_COST_PER_OUTPUT`**: Tables used to track and limit expenditure during large-scale inference runs [swebench/inference/run_api.py:48-83]().
*   **`call_chat(...)`**: Wrapper for OpenAI's ChatCompletion API with `tenacity` retry logic [swebench/inference/run_api.py:114-160]().
*   **`call_anthropic(...)`**: Wrapper for the Anthropic Messages API [swebench/inference/run_api.py:273-316]().

### Live Inference (`run_live.py`)

Enables running SWE-bench style inference on real, live GitHub issues.

*   **`parse_issue_url(issue_url)`**: Extracts owner, repo, and issue number from a GitHub URL [swebench/inference/run_live.py:161-171]().
*   **`make_instance(...)`**: Orchestrates a live pipeline: clones the repo, builds a BM25 index, retrieves files, and constructs a prompt [swebench/inference/run_live.py:69-158]().

**Sources**: [swebench/inference/run_llama.py:105-336](), [swebench/inference/run_api.py:32-316](), [swebench/inference/run_live.py:69-171]()

---

## Dataset Preparation API

### Text Dataset Creation (`create_text_dataset.py`)

Converts raw task instances into formatted text prompts for training or inference.

*   **`add_text_inputs(...)`**: The core logic that iterates over instances and applies a `prompt_style` to generate the `text_inputs` field [swebench/inference/make_datasets/create_text_dataset.py:188-198]().
*   **`construct_output_filename(...)`**: Generates descriptive filenames based on retrieval settings, context limits, and tokenizers [swebench/inference/make_datasets/create_text_dataset.py:99-111]().

### Prompt Construction (`create_instance.py`)

Defines the templates used to present code and issues to the model.

*   **`PROMPT_FUNCTIONS`**: A registry of prompt styles.
    *   **`style-2`**: Provides issue description followed by code files wrapped in `<code>` tags [swebench/inference/make_datasets/create_instance.py:165-190]().
    *   **`style-3`**: Adds an explicit explanation of the patch format to the prompt [swebench/inference/make_datasets/create_instance.py:221-255]().
*   **`make_code_text(files_dict)`**: Formats a dictionary of filenames and contents into a single string with `[start of filename]` and `[end of filename]` markers [swebench/inference/make_datasets/create_instance.py:127-136]().

### BM25 Retrieval (`bm25_retrieval.py`)

Implements RAG for repositories that exceed the model's context window.

*   **`DOCUMENT_ENCODING_FUNCTIONS`**: Strategies for indexing files.
    *   `file_name_and_contents`: Indexes raw code [swebench/inference/make_datasets/bm25_retrieval.py:74-79]().
    *   `file_name_and_docs_jedi`: Uses `jedi` to extract function and class docstrings for more semantic indexing [swebench/inference/make_datasets/bm25_retrieval.py:104-143]().
*   **`make_index(...)`**: Uses `pyserini` to build a Lucene index of the repository at a specific commit [swebench/inference/make_datasets/bm25_retrieval.py:196-248]().
*   **`search(...)`**: Executes a query against the Lucene index and returns ranked "hits" [swebench/inference/make_datasets/bm25_retrieval.py:251-285]().

**Sources**: [swebench/inference/make_datasets/create_text_dataset.py:99-198](), [swebench/inference/make_datasets/create_instance.py:127-255](), [swebench/inference/make_datasets/bm25_retrieval.py:74-285]()

---

## Optimized Modeling API

The `swebench.inference.llamao` subpackage contains a specialized implementation of Llama for high-performance inference.

### Modeling Entity Mapping
```mermaid
graph LR
    subgraph "Natural Language Prompt"
        PR["Prompt String"]
    end

    subgraph "Code Entity Space (modeling_flash_llama.py)"
        PR --> TOK["LlamaTokenizer"]
        TOK --> EMB["LlamaModel.embed_tokens"]
        EMB --> DEC["LlamaDecoderLayer"]
        DEC --> ATTN["LlamaAttention"]
        ATTN --> FLASH["flash_attn_kvpacked_func"]
        ATTN --> DIST["DistributedAttention"]
    end

    subgraph "Distributed Hardware"
        DIST --> SAA["SeqAllToAll<br/>(distributed_attention.py)"]
        SAA --> GPU["NVIDIA GPU Cluster"]
    end
```
**Sources**: [swebench/inference/llamao/modeling_flash_llama.py:283-460](), [swebench/inference/llamao/distributed_attention.py:15-89]()

*   **`LlamaForCausalLM`**: A modified version of the standard Llama architecture that integrates Flash Attention directly [swebench/inference/llamao/modeling_flash_llama.py:737-864]().
*   **`LlamaAttention`**: Uses `flash_attn` kernels for O(N) memory scaling and supports `DistributedAttention` for sequence parallelism [swebench/inference/llamao/modeling_flash_llama.py:283-460]().
*   **`DistributedAttention`**: Implements sequence-parallel attention by scattering heads across GPUs using `SeqAllToAll` communication primitives [swebench/inference/llamao/distributed_attention.py:44-89]().

---

## Inference Utilities API

### Patch and Text Utilities (`utils.py`)

*   **`extract_diff(response)`**: Extracts diff/patch blocks from model responses, supporting both markdown backticks and XML-style tags [swebench/inference/make_datasets/utils.py:114-139]().
*   **`repair_patch(model_patch)`**: Fixes malformed patches by recalculating hunk headers (`@@ -L,C +L,C @@`) based on the actual number of lines added/removed [swebench/inference/make_datasets/utils.py:65-86]().
*   **`extract_minimal_patch(model_patch)`**: Trims unnecessary context from hunks to produce a more robust patch [swebench/inference/make_datasets/utils.py:89-111]().
*   **`AutoContextManager`**: A context manager that handles cloning repositories and checking out the correct `base_commit` for data processing [swebench/inference/make_datasets/utils.py:183-210]().

### Tokenization Utilities (`tokenize_dataset.py`)

*   **`TOKENIZER_FUNCS`**: Registry for `cl100k` (OpenAI) and `llama` tokenizers [swebench/inference/make_datasets/tokenize_dataset.py:31-34]().
*   **`extract_fields(...)`**: Prepares training data by concatenating text and patches, applying proper label masking for the loss function [swebench/inference/make_datasets/tokenize_dataset.py:37-71]().

**Sources**: [swebench/inference/make_datasets/utils.py:65-210](), [swebench/inference/make_datasets/tokenize_dataset.py:31-71]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/other_languages/README_CN.md](docs/other_languages/README_CN.md)
- [docs/other_languages/README_JP.md](docs/other_languages/README_JP.md)
- [docs/other_languages/README_TW.md](docs/other_languages/README_TW.md)
- [swebench/__init__.py](swebench/__init__.py)
- [swebench/harness/constants/__init__.py](swebench/harness/constants/__init__.py)
- [swebench/harness/constants/java.py](swebench/harness/constants/java.py)
- [swebench/harness/constants/rust.py](swebench/harness/constants/rust.py)
- [swebench/harness/docker_build.py](swebench/harness/docker_build.py)
- [swebench/harness/docker_utils.py](swebench/harness/docker_utils.py)
- [swebench/harness/dockerfiles/c.py](swebench/harness/dockerfiles/c.py)
- [swebench/harness/grading.py](swebench/harness/grading.py)
- [swebench/harness/log_parsers/__init__.py](swebench/harness/log_parsers/__init__.py)
- [swebench/harness/log_parsers/java.py](swebench/harness/log_parsers/java.py)
- [swebench/harness/log_parsers/javascript.py](swebench/harness/log_parsers/javascript.py)
- [swebench/harness/log_parsers/python.py](swebench/harness/log_parsers/python.py)
- [swebench/harness/prepare_images.py](swebench/harness/prepare_images.py)
- [swebench/harness/reporting.py](swebench/harness/reporting.py)
- [swebench/harness/run_evaluation.py](swebench/harness/run_evaluation.py)
- [tests/test_evaluation.py](tests/test_evaluation.py)
- [tests/test_log_parsers_java.py](tests/test_log_parsers_java.py)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used throughout the SWE-bench ecosystem. It serves as a technical reference for onboarding engineers to understand the evaluation metrics, system components, and data structures.

## Evaluation Terminology

The following terms define how model performance is measured and categorized during the evaluation process.

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **F2P (Fail-to-Pass)** | A set of test cases that failed in the original codebase (the "gold" state) but must pass after the fix is applied. This is the primary metric for **Resolution**. | [swebench/harness/grading.py:8]() |
| **P2P (Pass-to-Pass)** | A set of test cases that passed in the original codebase and must continue to pass after the fix. This measures **Maintenance** and ensures no regressions. | [swebench/harness/grading.py:13]() |
| **Gold Patch** | The original human-written solution (Pull Request) that resolved the issue on GitHub. Used as a ground-truth reference. | [swebench/harness/run_evaluation.py:68]() |
| **Resolved Status** | A categorical result of an evaluation instance, indicating if the model's patch successfully fixed the issue. | [swebench/harness/grading.py:215-240]() |

### ResolvedStatus Categories
Defined in `swebench/harness/constants/__init__.py`, the `ResolvedStatus` enum classifies the outcome:
*   **`FULL`**: All F2P tests pass AND all P2P tests pass.
*   **`PARTIAL`**: Some F2P tests pass, but not all.
*   **`NO`**: No F2P tests pass.

**Sources:** [swebench/harness/grading.py:110-121](), [swebench/harness/grading.py:215-240](), [swebench/harness/constants/__init__.py:19]()

---

## System Components & Data Structures

### TestSpec
The `TestSpec` is a dataclass that contains all the necessary instructions to build a Docker environment and run tests for a specific instance. It acts as the "blueprint" for the evaluation harness.

*   **Generation**: Created via `make_test_spec` which dispatches to language-specific logic.
*   **Contents**: Includes `env_script`, `repo_script`, `eval_script`, and base image requirements.

### SWEbenchInstance
A `TypedDict` representing a single task in the dataset. Key fields include:
*   `instance_id`: Unique identifier (e.g., `django__django-11157`).
*   `patch`: The gold patch.
*   `test_patch`: The tests that verify the fix.
*   `problem_statement`: The text from the GitHub issue.

### MAP_REPO_VERSION_TO_SPECS
A central registry mapping repository names and versions to their specific installation and testing requirements (e.g., `pip_install` commands, `test_cmd`).

**Sources:** [swebench/harness/test_spec/test_spec.py:54](), [swebench/harness/constants/__init__.py:11](), [swebench/harness/run_evaluation.py:71-80]()

---

## Docker Image Hierarchy

SWE-bench uses a three-tier Docker image hierarchy to optimize build times and storage.

```mermaid
graph TD
    subgraph "Docker Image Hierarchy"
    A["Base Image (e.g., swebench/python:3.9)"] --> B["Env Image (Repository + Dependencies)"]
    B --> C["Instance Image (Specific Commit/Version)"]
    end

    subgraph "Code Entity Mapping"
    A_CODE["swebench/harness/docker_build.py: build_base_images"]
    B_CODE["swebench/harness/docker_build.py: build_env_images"]
    C_CODE["swebench/harness/docker_build.py: build_instance_images"]
    
    A -.-> A_CODE
    B -.-> B_CODE
    C -.-> C_CODE
    end
```

| Image Type | Description | Implementation |
| :--- | :--- | :--- |
| **Base Image** | OS-level dependencies and language runtimes. | `build_base_images` |
| **Env Image** | Shared environment for a specific repo/version (e.g., all Django 2.2 instances). | `build_env_images` |
| **Instance Image** | The specific state of the repo at the `base_commit` for one task. | `build_instance_image` |

**Sources:** [swebench/harness/docker_build.py:14-19](), [swebench/harness/docker_build.py:162-187](), [README.md:54-57]()

---

## Data Flow: From Prediction to Report

This diagram bridges the natural language concept of "grading" to the specific functions and constants in the code.

```mermaid
sequenceDiagram
    participant P as Prediction (JSONL)
    participant H as run_evaluation.py
    participant D as Docker Container
    participant G as grading.py
    participant R as reporting.py

    P->>H: load_swebench_dataset()
    H->>D: exec_run_with_timeout("/eval.sh")
    D->>H: LOG_TEST_OUTPUT (test_output.log)
    H->>G: get_eval_report(test_spec, prediction, test_log_path)
    G->>G: MAP_REPO_TO_PARSER[repo](content)
    G->>G: get_eval_tests_report()
    G->>H: ResolvedStatus (FULL/PARTIAL/NO)
    H->>R: make_run_report()
    R->>H: results.json
```

**Sources:** [swebench/harness/run_evaluation.py:206-213](), [swebench/harness/grading.py:39-91](), [swebench/harness/grading.py:94-191](), [swebench/harness/reporting.py:49]()

---

## Multi-Language Concepts

SWE-bench supports multiple languages by dispatching to specific parsers and constants based on the repository name.

*   **`MAP_REPO_TO_PARSER`**: A registry in `swebench/harness/log_parsers/__init__.py` that routes raw test logs to the correct parsing function (e.g., `parse_log_pytest`, `parse_log_jest`, `parse_log_cargo`).
*   **`MAP_REPO_TO_EXT`**: Maps repository names to their primary file extensions to help the model focus on relevant files.
*   **Language-Specific Constants**: Files like `swebench/harness/constants/rust.py` or `swebench/harness/constants/java.py` define the unique build systems (Cargo, Maven/Gradle) used for those languages.

**Sources:** [swebench/harness/grading.py:53](), [swebench/harness/log_parsers/javascript.py:8-182](), [swebench/harness/constants/rust.py:1-10]()

---

## Dataset Variants

*   **SWE-bench Full**: The original 2,294 instances.
*   **SWE-bench Lite**: A subset of 534 instances selected for being self-contained and easier to evaluate.
*   **SWE-bench Verified**: 500 instances manually verified by software engineers to be solvable.
*   **SWE-bench Multimodal**: Instances requiring visual reasoning (e.g., UI/UX issues).
*   **Oracle RAG**: A variant where the model is given the exact files changed in the gold patch as context.

**Sources:** [README.md:30-40](), [README.md:121-130]()