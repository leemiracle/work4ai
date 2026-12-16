<!-- source: DeepWiki mcp.deepwiki.com · repo SWE-bench/SWE-bench · page 1 Overview · fetched 2026-11-13 -->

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

