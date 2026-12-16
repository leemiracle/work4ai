<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/ms-swift · page 9 Evaluation, Testing, and CI · fetched 2026-11-19 -->

# Evaluation, Testing, and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dev_scripts/ci_container_test.sh](.dev_scripts/ci_container_test.sh)
- [.dev_scripts/dockerci.sh](.dev_scripts/dockerci.sh)
- [.dev_scripts/dockerci_npu.sh](.dev_scripts/dockerci_npu.sh)
- [.github/workflows/citest.yaml](.github/workflows/citest.yaml)
- [.github/workflows/citest_npu.yaml](.github/workflows/citest_npu.yaml)
- [.github/workflows/lint.yaml](.github/workflows/lint.yaml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [docs/source_en/Instruction/Evaluation.md](docs/source_en/Instruction/Evaluation.md)
- [requirements/npu.txt](requirements/npu.txt)
- [tests/run.py](tests/run.py)
- [tests/run_config.yaml](tests/run_config.yaml)

</details>



This page provides an overview of the quality assurance framework in `ms-swift`, covering standardized model evaluation via **EvalScope** integration, the comprehensive test suite (`tests/`), and automated continuous integration (CI) pipelines across GPU and NPU environments.

## Quality Assurance Architecture

The quality assurance subsystem in `ms-swift` spans three primary pillars: evaluation of model capabilities across standard and custom benchmarks, unit/integration testing of internal modules, and containerized CI validation.

```mermaid
graph TB
    subgraph "Evaluation_Subsystem"
        EvalCLI["swift eval"] --> EvalArgs["EvalArguments"]
        EvalArgs --> EvalScope["EvalScope Backends<br/>(Native / OpenCompass / VLMEvalKit)"]
    end

    subgraph "Testing_Subsystem"
        TestScript["tests/run.py"] --> RunConfig["tests/run_config.yaml"]
        RunConfig --> TestSuites["Test Directories<br/>(general / train / infer / deploy)"]
    end

    subgraph "CI_Pipelines"
        GH["GitHub Actions<br/>(.github/workflows/citest.yaml)"] --> DockerCI[".dev_scripts/dockerci.sh"]
        GH_NPU["GitHub Actions NPU<br/>(.github/workflows/citest_npu.yaml)"] --> DockerNPU[".dev_scripts/dockerci_npu.sh"]
        DockerCI --> ContainerTest[".dev_scripts/ci_container_test.sh"]
    end
```

Sources: [docs/source_en/Instruction/Evaluation.md:7-13](), [tests/run.py:102-114](), [.github/workflows/citest.yaml:40-77](), [.github/workflows/citest_npu.yaml:39-98]()

---

## Evaluation System

The evaluation subsystem provides a unified interface for assessing model performance on standard benchmarks and custom datasets. Powered by the **EvalScope** framework, it supports text-based models, multimodal Large Language Models (MLLMs), and models served via OpenAI-compatible endpoints [docs/source_en/Instruction/Evaluation.md:7-13]().

### Evaluation Backends & Arguments
`ms-swift` dispatches evaluation tasks through three backends selected via `--eval_backend` [docs/source_en/Instruction/Evaluation.md:84-84]():
1. **Native**: Default text evaluation backend supporting result visualization and custom datasets [docs/source_en/Instruction/Evaluation.md:15-18]().
2. **OpenCompass**: Advanced NLP benchmark suite for comprehensive LLM assessment [docs/source_en/Instruction/Evaluation.md:25-27]().
3. **VLMEvalKit**: Dedicated multimodal evaluation backend for MLLMs [docs/source_en/Instruction/Evaluation.md:36-38]().

Key configuration arguments managed by `EvalArguments` include `eval_limit`, `eval_generation_config`, `judge_model_args`, and `eval_url` for URL-based API evaluation [docs/source_en/Instruction/Evaluation.md:79-102](). Additionally, evaluation can be executed inline during Supervised Fine-Tuning (SFT) by enabling `--eval_use_evalscope` [docs/source_en/Instruction/Evaluation.md:133-143]().

For detailed instructions on evaluation parameters, custom datasets, and result reporting, see [Evaluation System](#9.1).

Sources: [docs/source_en/Instruction/Evaluation.md:1-152](), [tests/eval/test_eval.py:8-58]()

---

## Test Suite and CI Pipelines

The `tests/` directory houses the test suite for validating core modules, training loops, inference engines, deployment servers, and template Jinja alignments.

### Test Orchestration and CI Workflows
* **Test Suite Execution**: Test runner script `tests/run.py` coordinates test collection and execution across modules using configuration parameters defined in `tests/run_config.yaml` [tests/run.py:102-125](), [tests/run_config.yaml:1-8]().
* **GitHub Actions & Docker CI**: Workflows such as `.github/workflows/citest.yaml` and `.github/workflows/citest_npu.yaml` trigger containerized test scripts (`.dev_scripts/dockerci.sh` and `.dev_scripts/dockerci_npu.sh`) to execute test cases under isolated hardware environments [-.github/workflows/citest.yaml:40-78](), [.github/workflows/citest_npu.yaml:39-98](), [.dev_scripts/dockerci.sh:11-80]().
* **NPU Runtime Verification**: Ascend NPU CI environments are initialized and verified via `.dev_scripts/ci_container_test.sh`, which enforces pip constraint management and runtime checks [.dev_scripts/ci_container_test.sh:1-100]().

For detailed documentation on the `tests/` directory layout, runner configurations, and CI pipelines, see [Test Suite and CI Pipelines](#9.2).

Sources: [tests/run.py:1-125](), [tests/run_config.yaml:1-8](), [.github/workflows/citest.yaml:40-77](), [.github/workflows/citest_npu.yaml:39-98](), [.dev_scripts/ci_container_test.sh:1-100]()

---

