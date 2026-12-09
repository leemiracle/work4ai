<!-- source: DeepWiki mcp.deepwiki.com · repo internlm/lmdeploy · page 8 Development Infrastructure · fetched 2026-11-28 -->

# Development Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/action_tools.py](.github/scripts/action_tools.py)
- [.github/scripts/eval_base_config.py](.github/scripts/eval_base_config.py)
- [.github/scripts/eval_chat_config.py](.github/scripts/eval_chat_config.py)
- [.github/workflows/benchmark.yml](.github/workflows/benchmark.yml)
- [.github/workflows/daily_ete_test.yml](.github/workflows/daily_ete_test.yml)
- [.github/workflows/evaluate.yml](.github/workflows/evaluate.yml)
- [.github/workflows/pr_ete_test.yml](.github/workflows/pr_ete_test.yml)
- [autotest/interface/pipeline/test_pipeline_func.py](autotest/interface/pipeline/test_pipeline_func.py)
- [autotest/interface/pipeline/test_pipeline_longtext_func.py](autotest/interface/pipeline/test_pipeline_longtext_func.py)
- [autotest/utils/benchmark_utils.py](autotest/utils/benchmark_utils.py)
- [autotest/utils/get_run_config.py](autotest/utils/get_run_config.py)
- [autotest/utils/pipeline_chat.py](autotest/utils/pipeline_chat.py)
- [autotest/utils/run_client_chat.py](autotest/utils/run_client_chat.py)
- [autotest/utils/run_restful_chat.py](autotest/utils/run_restful_chat.py)
- [docs/en/api/openapi.rst](docs/en/api/openapi.rst)
- [docs/en/conf.py](docs/en/conf.py)
- [docs/en/index.rst](docs/en/index.rst)
- [docs/zh_cn/api/openapi.rst](docs/zh_cn/api/openapi.rst)
- [docs/zh_cn/conf.py](docs/zh_cn/conf.py)
- [docs/zh_cn/index.rst](docs/zh_cn/index.rst)
- [lmdeploy/vl/media/connection.py](lmdeploy/vl/media/connection.py)
- [requirements/docs.txt](requirements/docs.txt)
- [tests/test_lmdeploy/test_vl/test_safe_url.py](tests/test_lmdeploy/test_vl/test_safe_url.py)

</details>



## Overview

The LMDeploy development infrastructure provides automated testing, continuous integration/deployment (CI/CD), and documentation generation capabilities. This page provides an overview of the infrastructure components and their interactions. For detailed information about specific subsystems, see:

- [Testing and CI/CD](#8.1) — Detailed information about test workflows, categories, and execution.
- [Documentation System](#8.2) — Detailed information about Sphinx-based documentation generation.

## Architecture Overview

The development infrastructure consists of three major subsystems: GitHub Actions workflows for automation, a comprehensive testing framework (`autotest`), and a Sphinx-based documentation system.

```mermaid
graph TB
    subgraph "Developer Actions"
        PR["Pull Request"]
        Commit["Push to main"]
        Manual["Manual Trigger"]
    end
    
    subgraph "GitHub Actions Workflows"
        BuildWorkflow["linux-build<br/>.github/workflows/daily_ete_test.yml"]
        PRTest["pr_ete_test<br/>.github/workflows/pr_ete_test.yml"]
        DailyTest["daily_ete_test<br/>.github/workflows/daily_ete_test.yml"]
        Evaluate["evaluate<br/>.github/workflows/evaluate.yml"]
        Benchmark["benchmark_test<br/>.github/workflows/benchmark.yml"]
    end
    
    subgraph "Testing Infrastructure"
        TestUtils["autotest/utils/<br/>config_utils.py<br/>pipeline_chat.py<br/>run_restful_chat.py"]
        TestCases["Test Cases<br/>autotest/interface/<br/>autotest/tools/<br/>autotest/benchmark/"]
        Fixtures["Test Fixtures<br/>pytest markers<br/>config files"]
    end
    
    subgraph "Documentation System"
        SphinxConf["docs/*/conf.py<br/>Sphinx Configuration"]
        DocSources["docs/*/index.rst<br/>Markdown Sources"]
        OpenAPIGen["OpenAPI Spec<br/>Generation"]
    end
    
    subgraph "Artifacts & Reports"
        Wheels["Python Wheels<br/>lmdeploy-*.whl"]
        DockerImages["Docker Images<br/>openmmlab/lmdeploy"]
        AllureReports["Allure Reports<br/>Test Results"]
        Coverage["Coverage Reports<br/>.coverage"]
        Docs["HTML Documentation<br/>ReadTheDocs"]
        CSVMetrics["CSV Metrics<br/>Benchmark Results"]
    end
    
    PR --> PRTest
    Commit --> DailyTest
    Manual --> Evaluate
    Manual --> Benchmark
    
    PRTest --> BuildWorkflow
    DailyTest --> BuildWorkflow
    Evaluate --> BuildWorkflow
    Benchmark --> BuildWorkflow
    
    BuildWorkflow --> Wheels
    
    PRTest --> TestUtils
    DailyTest --> TestUtils
    TestUtils --> TestCases
    TestCases --> Fixtures
    
    TestUtils --> AllureReports
    TestUtils --> Coverage
    
    Benchmark --> CSVMetrics
    Evaluate --> CSVMetrics
    
    SphinxConf --> OpenAPIGen
    DocSources --> SphinxConf
    SphinxConf --> Docs
    
    Wheels --> DockerImages
```

**Sources:** [.github/workflows/daily_ete_test.yml:1-58](), [.github/workflows/pr_ete_test.yml:1-30](), [.github/workflows/evaluate.yml:1-46](), [.github/workflows/benchmark.yml:1-43]()

## GitHub Actions Workflow System

LMDeploy uses GitHub Actions for automated builds, testing, and deployment. The workflow system is organized into several specialized workflows:

| Workflow | File | Trigger | Purpose |
|----------|------|---------|---------|
| `daily_ete_test` | [.github/workflows/daily_ete_test.yml:1-42]() | Schedule (weekdays 14:00 UTC), Manual | Comprehensive end-to-end testing |
| `pr_ete_test` | [.github/workflows/pr_ete_test.yml:1-17]() | Pull Request | Fast validation tests for PRs |
| `evaluate` | [.github/workflows/evaluate.yml:1-41]() | Manual | Model evaluation with OpenCompass |
| `benchmark_test` | [.github/workflows/benchmark.yml:1-31]() | Manual | Performance benchmarking |

### Build Pipeline

All workflows begin with a `linux-build` job that creates Python wheel packages using the `build_wheel.sh` script:

```mermaid
graph LR
    Checkout["Checkout Code<br/>actions/checkout@v6"]
    Build["Build Wheel<br/>builder/manywheel/build_wheel.sh"]
    Upload["Upload Artifacts<br/>actions/upload-artifact@v4"]
    
    Checkout --> Build
    Build --> Upload
    
    subgraph "Build Configuration"
        Python["Python: py312"]
        Platform["Platform: manylinux2014_x86_64"]
        CUDA["CUDA: 12.8"]
    end
    
    Build --> Python
    Build --> Platform
    Build --> CUDA
```

The build process uses Docker containers to ensure reproducible builds across different platforms and CUDA versions (defaulting to `cuda12.8`). 

**Sources:** [.github/workflows/daily_ete_test.yml:64-108](), [.github/workflows/benchmark.yml:54-98](), [.github/workflows/evaluate.yml:52-97]()

### Test Job Matrix

Workflows like `benchmark_test` use a matrix strategy to test multiple configurations (backends, GPU counts, and transformer versions) in parallel.

```mermaid
graph TB
    subgraph "Test Categories"
        Quant["test_quantization<br/>AWQ W4A16<br/>W8A8"]
        Tools["test_tools<br/>Backend x Model x Function"]
        Restful["test_restful<br/>Multiple Models<br/>TP Configurations"]
        Pipeline["test_pipeline<br/>Longtext Tests"]
        Bench["test_benchmark<br/>Performance Tests"]
    end
    
    subgraph "Matrix Dimensions"
        Backend["backend:<br/>turbomind, pytorch"]
        Model["model:<br/>llm, mllm"]
        Function["function:<br/>chat, pipeline, restful"]
        GPU["gpu_num:<br/>gpu_num_1, 2, 4, 8"]
    end
    
    Tools --> Backend
    Tools --> Model
    Tools --> Function
    
    Bench --> GPU
    
    subgraph "Test Execution"
        Container["Docker Container<br/>openmmlab/lmdeploy:nightly-test-cu12.8"]
        Volumes["Mounted Volumes<br/>/nvme/qa_test_models<br/>/nvme/huggingface_hub"]
        pytest["pytest -n N --alluredir"]
    end
    
    Quant --> Container
    Tools --> Container
    Container --> Volumes
    Container --> pytest
```

**Sources:** [.github/workflows/daily_ete_test.yml:156-175](), [.github/workflows/benchmark.yml:143-162](), [.github/workflows/pr_ete_test.yml:31-66]()

## Testing Infrastructure

The testing infrastructure is built on `pytest` with custom utilities to manage complex test scenarios across different backends, models, and hardware configurations.

### Core Testing Utilities

| Utility | Purpose | Key Functions |
|---------|---------|---------------|
| `config_utils.py` | Test configuration management | `get_case_str_by_config()`, `get_cli_common_param()`, `resolve_extra_params()` |
| `pipeline_chat.py` | Pipeline testing helpers | `run_pipeline_llm_test()`, `run_pipeline_mllm_test()` |
| `run_restful_chat.py` | RESTful API testing | `start_openai_service()`, `run_all_step()`, `terminate_restful_api()` |
| `benchmark_utils.py` | Performance test helpers | `throughput_test()`, `longtext_throughput_test()`, `restful_test()` |

**Sources:** [autotest/utils/pipeline_chat.py:14-100](), [autotest/utils/run_restful_chat.py:28-124](), [autotest/utils/benchmark_utils.py:17-144]()

### Test Execution Flow

```mermaid
graph TB
    Worker["pytest Worker<br/>gw0, gw1, etc."]
    
    GetConfig["get_case_str_by_config()<br/>Generate test identifiers"]
    
    MatrixConfig["Test Matrix<br/>backend x model x quant x parallel"]
    
    SetupEnv["Setup Environment<br/>CUDA_VISIBLE_DEVICES<br/>MASTER_PORT"]
    
    ExecuteTest{{"Test Type"}}
    
    Pipeline["Pipeline Test<br/>run_pipeline_llm_test()"]
    Restful["RESTful Test<br/>start_openai_service()<br/>run_all_step()"]
    CLI["CLI Test<br/>hf_command_line_test()"]
    
    Validate["Validate Results<br/>assert_result()<br/>assert_pipeline_*_return()"]
    
    SaveLogs["Save Logs<br/>Allure attachments<br/>Coverage data"]
    
    Worker --> GetConfig
    GetConfig --> MatrixConfig
    MatrixConfig --> SetupEnv
    SetupEnv --> ExecuteTest
    
    ExecuteTest -->|pipeline| Pipeline
    ExecuteTest -->|api_server| Restful
    ExecuteTest -->|chat| CLI
    
    Pipeline --> Validate
    Restful --> Validate
    CLI --> Validate
    
    Validate --> SaveLogs
```

Each test type uses specialized helpers:
- **Pipeline tests**: `run_pipeline_llm_test` executes inference via `autotest/tools/pipeline/llm_case.py` using `cuda_prefix` to isolate GPUs. [autotest/utils/pipeline_chat.py:45-48]()
- **RESTful tests**: `start_openai_service` spawns the `lmdeploy serve api_server` process, modifies `extra_params` for ports, and performs health checks. [autotest/utils/run_restful_chat.py:29-100]()

**Sources:** [autotest/utils/pipeline_chat.py:19-48](), [autotest/utils/run_restful_chat.py:29-100](), [autotest/interface/pipeline/test_pipeline_func.py:38-46](), [autotest/utils/run_client_chat.py:29-54]()

## Documentation System

LMDeploy uses Sphinx to generate documentation in English and Chinese. The system supports multi-language tutorials and API references.

### Documentation Structure

The documentation is organized by language and category, including:
- **Get Started**: Installation and basic usage. [docs/en/index.rst:37-44]()
- **Model Support**: Compatibility matrices. [docs/en/index.rst:46-52]()
- **Deployment**: LLM and VLM serving instructions. [docs/en/index.rst:54-75]()
- **Advanced Guide**: Deep dives into `TurboMind` and `PyTorch` engines. [docs/en/index.rst:104-121]()

**Sources:** [docs/en/index.rst:1-128](), [docs/zh_cn/index.rst:1-129]()

## Reporting and Evaluation

The `action_tools.py` script provides utilities for model evaluation using `OpenCompass` and for generating GitHub Step Summaries from CSV results.

```mermaid
graph LR
    BenchmarkCSV["Benchmark CSV Files<br/>throughput/*.csv<br/>restful/*.csv"]
    
    SummaryGen["add_summary()<br/>Parse CSV to Markdown"]
    
    OC_Eval["evaluate()<br/>Run OpenCompass"]
    
    AppendSummary["_append_summary()<br/>Add to GITHUB_STEP_SUMMARY"]
    
    BenchmarkCSV --> SummaryGen
    SummaryGen --> AppendSummary
    OC_Eval --> AppendSummary
```

The `evaluate` function in `action_tools.py` clones the `opencompass` repository, installs it, and runs evaluations using `Config.fromfile` to load model-specific parameters.

**Sources:** [.github/scripts/action_tools.py:77-135](), [.github/scripts/action_tools.py:57-75](), [.github/workflows/evaluate.yml:153-159]()

---

