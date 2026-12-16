<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA-NeMo/Speech · page 10 CI/CD and Release Infrastructure · fetched 2026-11-19 -->

# CI/CD and Release Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/test-template/action.yml](.github/actions/test-template/action.yml)
- [.github/workflows/_build_container.yml](.github/workflows/_build_container.yml)
- [.github/workflows/cicd-main-speech.yml](.github/workflows/cicd-main-speech.yml)
- [.github/workflows/cicd-main-unit-tests.yml](.github/workflows/cicd-main-unit-tests.yml)
- [.github/workflows/cicd-main.yml](.github/workflows/cicd-main.yml)
- [.github/workflows/release-freeze.yml](.github/workflows/release-freeze.yml)
- [nemo/collections/asr/data/huggingface/hf_audio_to_text.py](nemo/collections/asr/data/huggingface/hf_audio_to_text.py)
- [tests/collections/asr/test_asr_hf_datasets.py](tests/collections/asr/test_asr_hf_datasets.py)
- [tests/collections/asr/test_asr_multitask_model_bpe.py](tests/collections/asr/test_asr_multitask_model_bpe.py)
- [tests/core/test_ci_notifications.py](tests/core/test_ci_notifications.py)

</details>



The NeMo Speech repository utilizes a robust GitHub Actions-based CI/CD system designed to ensure code quality, maintain high test coverage across diverse hardware (CPU and GPU), and automate the lifecycle of library releases and documentation. The infrastructure is built around containerized execution to ensure environment reproducibility across local development and remote runners.

### Pipeline Orchestration

The primary entry point for the CI system is `cicd-main.yml`, which coordinates pre-flight checks, linting, and the parallel execution of test suites. It manages concurrency to prevent redundant runs and handles different triggers such as pull requests, scheduled nightlies, and manual dispatches [.github/workflows/cicd-main.yml:14-35](). The pipeline is dynamic, using a `configure` job to determine which components (e.g., "speech") and test tiers to run based on PR labels like `no-fail-fast` or `Run e2e nightly` [.github/workflows/cicd-main.yml:51-141]().

#### System Orchestration Flow
The following diagram illustrates how the CI system orchestrates from a GitHub event to containerized test execution via code entities.

"CI Orchestration Logic"
```mermaid
graph TD
    Trigger["GitHub Event (Push/PR/Schedule)"] --> PreFlight["_cicd_preflight.yml"]
    PreFlight --> Config["configure job"]
    Config --> Lint["code-linting.yml"]
    Config --> Build["_build_container.yml"]
    
    Build --> ASR_Tests["cicd-main-speech.yml"]
    Build --> Unit_Tests["cicd-main-unit-tests.yml"]
    
    ASR_Tests --> Template["test-template/action.yml"]
    Unit_Tests --> Template
    
    Template --> DockerRun["docker run (NVIDIA Runtime)"]
    DockerRun --> PyTest["Execute .sh Test Scripts"]
```
**Sources:** [.github/workflows/cicd-main.yml:14-195](), [.github/workflows/cicd-main-speech.yml:21-53](), [.github/actions/test-template/action.yml:67-152]()

### Test Execution and Containerization

Tests are executed within a unified Docker environment. The `_build_container.yml` workflow handles building and pushing container images to a private registry with multi-stage caching [.github/workflows/_build_container.yml:31-119](). A specialized container, `nemo_container_easymagpie_vllm`, is built specifically for TTS serving tests when changes are detected in `tools/easymagpie_vllm_omni/` [.github/workflows/cicd-main-speech.yml:99-107]().

| Component | Responsibility | Code Entity |
|:---|:---|:---|
| **Build System** | Builds the NeMo container with multi-stage caching | `_build_container.yml` |
| **Test Wrapper** | Composite action for Docker volume mapping and GPU selection | `test-template/action.yml` |
| **Speech Matrix** | Defines L0/L2 test tiers for ASR, TTS, Audio, and SpeechLM2 | `cicd-main-speech.yml` |
| **Unit Tests** | Runs CPU and GPU unit test matrices | `cicd-main-unit-tests.yml` |

For details on the test tiers and Docker integration, see **[CI Pipeline and Test Framework](#10.1)**.

**Sources:** [.github/actions/test-template/action.yml:111-152](), [.github/workflows/cicd-main-speech.yml:140-182](), [.github/workflows/cicd-main-unit-tests.yml:43-134](), [.github/workflows/_build_container.yml:31-119]()

### Release and Documentation Lifecycle

The release infrastructure automates the process of publishing releases, cutting release branches, and freezing versions.

*   **Code Freeze:** The `release-freeze.yml` workflow automates the creation of release branches, triggers branch pinning in tutorials, and manages GitHub App tokens for pull requests [.github/workflows/release-freeze.yml:1-95]().
*   **Release Automation:** Additional workflows coordinate wheel building, testing, and deployment.

#### Release Entity Mapping
The following diagram illustrates the relationship between release orchestration workflows and code/artifact entities.

"Release Entity Mapping"
```mermaid
graph LR
    subgraph "Workflow Space"
        RF["release-freeze.yml"] -- "Cuts Branch" --> RB["release-branch (r**)"]
        RB -- "Triggers" --> CF["Code Freeze Job"]
    end

    subgraph "Code Entity Space"
        CF -- "Updates Notebooks" --> NB["tutorials/**/*.ipynb"]
        CF -- "Creates PR" --> PR["create-pull-request Action"]
        BT["_build_container.yml"] -- "Builds Image" --> IMG["nemo_container"]
    end
```
**Sources:** [.github/workflows/release-freeze.yml:31-95](), [.github/workflows/_build_container.yml:5-25]()

For details on branch management and PyPI publishing, see **[Release, Review Automation and Documentation Workflows](#10.2)**.

***

### Child Pages
*   **[CI Pipeline and Test Framework](#10.1)**: Deep dive into `cicd-main.yml`, the `test-template` composite action, speech test matrix tiers, functional tests, nightly e2e model-support tests, and the container build system.
*   **[Release, Review Automation and Documentation Workflows](#10.2)**: Details on `release.yml`, `release-freeze.yml`, docs deployment, CODEOWNERS, and review automation workflows.

---

