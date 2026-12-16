<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/lmdeploy · page 8 Development Infrastructure · fetched 2026-11-19 -->

# Development Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/md-link-config.json](.github/md-link-config.json)
- [.github/workflows/benchmark.yml](.github/workflows/benchmark.yml)
- [.github/workflows/daily_ete_test.yml](.github/workflows/daily_ete_test.yml)
- [.github/workflows/pr_ete_test.yml](.github/workflows/pr_ete_test.yml)
- [autotest/benchmark/test_throughput_performance.py](autotest/benchmark/test_throughput_performance.py)
- [autotest/conftest.py](autotest/conftest.py)
- [autotest/interface/pipeline/test_pipeline_func.py](autotest/interface/pipeline/test_pipeline_func.py)
- [autotest/interface/pipeline/test_pipeline_longtext_func.py](autotest/interface/pipeline/test_pipeline_longtext_func.py)
- [autotest/utils/benchmark_utils.py](autotest/utils/benchmark_utils.py)
- [autotest/utils/config_utils.py](autotest/utils/config_utils.py)
- [autotest/utils/get_run_config.py](autotest/utils/get_run_config.py)
- [autotest/utils/pipeline_chat.py](autotest/utils/pipeline_chat.py)
- [autotest/utils/restful_return_check.py](autotest/utils/restful_return_check.py)
- [autotest/utils/run_client_chat.py](autotest/utils/run_client_chat.py)
- [autotest/utils/run_restful_chat.py](autotest/utils/run_restful_chat.py)
- [docs/en/.readthedocs.yaml](docs/en/.readthedocs.yaml)
- [docs/en/_static/css/readthedocs.css](docs/en/_static/css/readthedocs.css)
- [docs/en/api/openapi.rst](docs/en/api/openapi.rst)
- [docs/en/conf.py](docs/en/conf.py)
- [docs/zh_cn/.readthedocs.yaml](docs/zh_cn/.readthedocs.yaml)
- [docs/zh_cn/_static/css/readthedocs.css](docs/zh_cn/_static/css/readthedocs.css)
- [docs/zh_cn/api/openapi.rst](docs/zh_cn/api/openapi.rst)
- [docs/zh_cn/conf.py](docs/zh_cn/conf.py)
- [lmdeploy/vl/media/connection.py](lmdeploy/vl/media/connection.py)
- [requirements/docs.txt](requirements/docs.txt)
- [tests/test_lmdeploy/test_vl/test_safe_url.py](tests/test_lmdeploy/test_vl/test_safe_url.py)

</details>



## Overview

The LMDeploy development infrastructure offers a comprehensive framework to support development, testing, continuous integration/deployment (CI/CD), and documentation generation. This page provides a high-level overview of the key components coordinating to maintain code quality, automate testing, and facilitate documentation publishing.

For detailed information on specific subsystems, see the child pages:
- [Testing and CI/CD](#8.1) — Covers GitHub Actions workflows, unit and integration tests, the autotest end-to-end framework, model YAML configurations, pre-commit hooks, and lint/build automation.
- [Documentation System](#8.2) — Details the Sphinx-based documentation build system, OpenAPI spec generation, multilingual support, FAQ, and documentation layout.

## Architecture Overview

The development infrastructure encompasses three primary subsystems working together to enable efficient contribution and maintenance:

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

This infrastructure automates code validation on pull requests and scheduled runs, manages testing via extensive autotest modules, builds distributable Python wheels, and generates documentation sites in multiple languages.

**Sources:** [.github/workflows/daily_ete_test.yml:1-58](), [.github/workflows/pr_ete_test.yml:1-30](), [.github/workflows/evaluate.yml:1-46](), [.github/workflows/benchmark.yml:1-43]()

---

## GitHub Actions Workflow System

LMDeploy leverages GitHub Actions as its core CI/CD platform, orchestrating builds, tests, evaluations, and benchmarks through multiple dedicated workflows.

| Workflow Name      | Config File                              | Trigger                          | Purpose                                             |
|--------------------|----------------------------------------|---------------------------------|-----------------------------------------------------|
| `daily_ete_test`   | `.github/workflows/daily_ete_test.yml` | Scheduled (weekdays 14:00 UTC), manual trigger | Full end-to-end testing covering backends and models |
| `pr_ete_test`      | `.github/workflows/pr_ete_test.yml`    | Pull Request                    | Fast validations on PRs to catch regressions early  |
| `evaluate`         | `.github/workflows/evaluate.yml`       | Manual trigger                 | Runs model evaluation with OpenCompass framework    |
| `benchmark_test`   | `.github/workflows/benchmark.yml`      | Manual trigger                 | Executes benchmarking tests for performance metrics |

### Build Pipeline

All workflows share a `linux-build` job that builds Python wheel packages using Docker containers to ensure consistent environments. The build pipeline details:

```mermaid
graph LR
    Checkout["Checkout Code<br/>actions/checkout@v6"]
    Build["Build Python Wheel<br/>builder/manywheel/build_wheel.sh"]
    Upload["Upload Build Artifacts<br/>actions/upload-artifact@v4"]

    Checkout --> Build --> Upload

    subgraph "Build Config"
        PythonVer["Python 3.12"]
        Platform["Platform: manylinux_2_28_x86_64"]
        CUDAVer["CUDA 12.8"]
    end

    Build --> PythonVer
    Build --> Platform
    Build --> CUDAVer
```

The build executes on `ubuntu-latest` runners (or self-hosted with GPUs for downstream tasks), producing `.whl` files that are uploaded as artifacts for use in testing and deployment.

**Sources:** [.github/workflows/daily_ete_test.yml:64-108](), [.github/workflows/benchmark.yml:54-98](), [.github/workflows/evaluate.yml:52-97]()

### Test Job Matrix & Execution

Various workflows implement matrix strategies to run tests in parallel across configurations:

- Backends: `turbomind`, `pytorch`
- Models: Large Language Models (`llm`), Multimodal Models (`mllm`)
- Functions: `chat`, `pipeline`, `restful`
- GPU counts: 1, 2, 4, 8 for scalability tests

```mermaid
graph TB
    subgraph "Test Types"
        Quant["Quantization Tests"]
        Tools["Tooling Tests"]
        Restful["RESTful Server Tests"]
        Pipeline["Pipeline Functional Tests"]
        Bench["Benchmark Tests"]
    end

    subgraph "Matrix Dimensions"
        Backend["Backends:<br/>turbomind, pytorch"]
        ModelType["Models:<br/>llm, mllm"]
        Function["Functions:<br/>chat, pipeline, restful"]
        GPUCount["GPU counts:<br/>1, 2, 4, 8"]
    end

    Tools --> Backend
    Tools --> ModelType
    Tools --> Function

    Bench --> GPUCount

    subgraph "Test Runtime"
        Container["Docker Container<br/>openmmlab/lmdeploy:nightly-test-cu12.8"]
        Volumes["Mounted Volumes:<br/>/nvme/qa_test_models"]
        Pytest["pytest -n parallel --alluredir"]
    end

    Quant --> Container
    Tools --> Container
    Restful --> Container
    Pipeline --> Container
    Bench --> Container

    Container --> Volumes
    Container --> Pytest
```

Tests run inside Docker images specialized for GPU CUDA environments, mounting volume paths with models, datasets, and logs for consistent access.

**Sources:** [.github/workflows/daily_ete_test.yml:156-175](), [.github/workflows/benchmark.yml:143-162](), [.github/workflows/pr_ete_test.yml:31-66]()

---

## Testing Infrastructure

The LMDeploy test framework utilizes `pytest` with an extensive autotest helper library to validate functionality across engines, model configurations, and serving modes.

### Core Testing Utilities

| Utility Script             | Purpose                              | Notable Functions/Classes                        |
|---------------------------|------------------------------------|-------------------------------------------------|
| `config_utils.py`          | Test config parsing and probing    | `get_case_str_by_config()`, `get_cli_common_param()`, `resolve_extra_params()` |
| `pipeline_chat.py`         | Pipeline-based functional tests    | `run_pipeline_llm_test()`, `run_pipeline_mllm_test()` |
| `run_restful_chat.py`      | RESTful API server testing         | `start_openai_service()`, `run_all_step()`, `terminate_restful_api()` |
| `benchmark_utils.py`       | Support utilities for benchmarks   | `throughput_test()`, `longtext_throughput_test()`, `restful_test()` |
| `run_client_chat.py`       | CLI-based interaction tests        | `hf_command_line_test()`, `command_test()` |

These utilities handle test orchestration logic such as environment variable setup, model path resolution, prompt dispatching, and result validation.

**Sources:** [autotest/utils/pipeline_chat.py:20-117](), [autotest/utils/run_restful_chat.py:53-125](), [autotest/utils/config_utils.py:99-130]()

### Test Execution Flow

```mermaid
graph TB
    Worker["pytest Worker<br/>(e.g. gw0, gw1)"]
    GetConfig["Resolve Test Case String<br/>get_case_str_by_config()"]
    MatrixConfig["Select Config Matrix<br/>backend × model × quant × parallel"]
    SetupEnv["Configure Environment<br/>CUDA_VISIBLE_DEVICES, MASTER_PORT"]
    ExecuteTest{{"Run Test"}}
    PipelineTest["Pipeline Test<br/>run_pipeline_llm_test()"]
    RestfulTest["RESTful API Test<br/>start_openai_service() / run_all_step()"]
    CLITest["CLI Test<br/>hf_command_line_test()"]
    Validate["Assert Results<br/>assert_result(), assert_pipeline_*_return()"]
    SaveLogs["Save Logs<br/>Allure reports, coverage"]

    Worker --> GetConfig --> MatrixConfig --> SetupEnv --> ExecuteTest
    ExecuteTest -->|pipeline| PipelineTest --> Validate --> SaveLogs
    ExecuteTest -->|restful| RestfulTest --> Validate --> SaveLogs
    ExecuteTest -->|cli| CLITest --> Validate --> SaveLogs
```

- **Pipeline tests** invoke the pipeline API via subprocess execution of autotest scripts with model and config parameters isolated per GPU.  
- **RESTful tests** spawn the `lmdeploy serve api_server` process on configured ports, perform health checks, run batch REST calls, and verify responses systematically.
- **CLI tests** test command-line utilities such as `lmdeploy chat` with scripted inputs and parse output for correctness.

The combined framework captures detailed logs and attaches them as Allure reports for UI review and debugging.

**Sources:** [autotest/utils/pipeline_chat.py:20-49](), [autotest/utils/run_restful_chat.py:53-125](), [autotest/interface/pipeline/test_pipeline_func.py:45-61](), [autotest/utils/config_utils.py:114-130]()

---

## Documentation System

LMDeploy's documentation is generated using Sphinx with support for both English and Chinese (zh_cn) localizations. The docs are structured to cover user guides, API references, tutorials, and FAQs.

### Documentation Organization

The documentation hierarchy includes:

- **Get Started** covering installation and initial usage instructions  
- **Model Support** detailing supported models and backend compatibility  
- **Deployment** instructions for TurboMind and PyTorch engines  
- **Advanced Guides** explaining core inference concepts and configuration options  

Content is authored in reStructuredText (rst) and Markdown linked from `docs/en/` and `docs/zh_cn/` directories configured with separate Sphinx `conf.py` files.

A key feature is dynamic OpenAPI specification generation for the FastAPI-based serving APIs, included transparently within the docs.

The resulting HTML sites are published to ReadTheDocs or similar hosting.

**Sources:** [docs/en/conf.py](), [docs/zh_cn/conf.py](), [docs/en/index.rst:1-136](), [docs/zh_cn/index.rst:1-130]()

---

## Reporting and Model Evaluation

The repository includes helper scripts (e.g. in `.github/scripts/action_tools.py`) to aggregate test results and evaluate model benchmarks:

```mermaid
graph LR
    BenchmarkCSV["Benchmark CSV Files<br/>summary_*.csv"]
    SummaryGenerator["add_summary()<br/>Parse CSV to Markdown Tables"]
    OpenCompassEval["evaluate()<br/>Runs OpenCompass Evaluations"]
    AppendSummary["_append_summary()<br/>Append to GITHUB_STEP_SUMMARY"]

    BenchmarkCSV --> SummaryGenerator --> AppendSummary
    OpenCompassEval --> AppendSummary
```

The `evaluate()` function clones the OpenCompass repository, installs dependencies, and runs evaluation configurations loaded via `Config.fromfile`. The results and formatted summaries are then added to GitHub Action step logs for visibility.

This supports continuous monitoring of model quality and benchmark results as part of CI runs.

**Sources:** [.github/scripts/action_tools.py:57-185](), [.github/workflows/evaluate.yml:153-159]()

---

# Summary

The LMDeploy development infrastructure is a tightly integrated set of automated workflows, testing frameworks, and documentation tooling supporting the project's high-quality codebase and ease of collaboration. It leverages GitHub Actions for continuous validation, pytest for layered testing, Allure for rich reporting, and Sphinx for multilingual documentation.

Comprehensive build pipelines create portable Python distributions, while rigorous matrix-based testing ensures cross-backend and cross-model correctness. Documentation is dynamically generated and kept synchronized with code updates.

Contributors benefit from this infrastructure to write, verify, and document code reliably and efficiently.

For in-depth technical details on testing and documentation, refer to the child pages:
- [Testing and CI/CD](#8.1)
- [Documentation System](#8.2)

---

**Sources:**

- `.github/workflows/daily_ete_test.yml:1-168`  
- `.github/workflows/pr_ete_test.yml:1-136`  
- `.github/workflows/benchmark.yml:1-168`  
- `autotest/utils/pipeline_chat.py:1-117`  
- `autotest/utils/run_restful_chat.py:1-184`  
- `autotest/utils/config_utils.py:1-130`  
- `autotest/interface/pipeline/test_pipeline_func.py:1-61`  
- `docs/en/conf.py`  
- `docs/zh_cn/conf.py`  
- `.github/scripts/action_tools.py:50-185`

---

