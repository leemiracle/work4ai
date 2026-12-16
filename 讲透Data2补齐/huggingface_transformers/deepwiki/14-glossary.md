<!-- source: DeepWiki mcp.deepwiki.com · repo huggingface/transformers · page 14 Glossary · fetched 2026-11-22 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ai/AGENTS.md](.ai/AGENTS.md)
- [.circleci/create_circleci_config.py](.circleci/create_circleci_config.py)
- [README.md](README.md)

</details>



This page defines repository terms and concepts grounded in the supplied code and documentation. It focuses on model-file generation, repository checks, and CircleCI test-job configuration; it does not attempt to define library subsystems whose implementation files are not cited here. [README.md:71-80](), [.ai/AGENTS.md:30-40](), [.circleci/create_circleci_config.py:24-61]()

Sources: [README.md:71-80](), [.ai/AGENTS.md:30-40](), [.circleci/create_circleci_config.py:24-61]()

## Model and Repository Terms

### Model definition

In the README, Transformers is described as a model-definition framework: its model definitions are intended to be shared across training frameworks, inference engines, and adjacent modeling libraries. [README.md:71-80]()

Sources: [README.md:71-80]()

### `modular_<name>.py`

A modular model file is a source file where model code may inherit from other models. The repository instructions identify this as the current way to manage model-code reuse; `make fix-repo` generates standalone `modeling_*.py` and related files from it. When a modular file exists, contributors are instructed to edit that source rather than its generated output. [.ai/AGENTS.md:30-40]()

Sources: [.ai/AGENTS.md:30-40]()

### Generated model files

Generated model files are outputs of the modular conversion process. Editing a generated file instead of its modular source can leave generated outputs stale; the instructions warn that one modular source may generate more than one model implementation file. [.ai/AGENTS.md:34-40]()

Sources: [.ai/AGENTS.md:34-40]()

### `# Copied from ...`

This marker identifies a copied class or function. The repository instructions state that `make fix-repo` re-synchronizes marked code, so edits within a copied block may be reverted. The instructions advise against adding new copied blocks and recommend a modular file for new reuse. [.ai/AGENTS.md:32-35]()

Sources: [.ai/AGENTS.md:32-35]()

### `AttributeError()` in modular definitions

In a modular file, assigning `AttributeError()` to an attribute is a converter instruction to delete an inherited attribute; raising `AttributeError` in a method body is likewise described as deleting an inherited method. These are generation semantics, not placeholders: replacing such an instruction with a value can change behavior. [.ai/AGENTS.md:37-40]()

Sources: [.ai/AGENTS.md:37-40]()

### Model checkpoint

The README uses *model checkpoint* for a model artifact available through the Hugging Face Hub and describes Transformers as a way to use such checkpoints. [README.md:79-84]()

Sources: [README.md:79-84]()

## Contributor Workflow Terms

### `make style`

The repository’s style command, described as running Ruff formatting and lint checks. The agent instructions recommend running it—or `make fix-repo`—as a final step before opening a pull request. [.ai/AGENTS.md:1-9]()

Sources: [.ai/AGENTS.md:1-9]()

### `make typing`

The command for running the `ty` type checker and model-structure rules. [.ai/AGENTS.md:1-6]()

Sources: [.ai/AGENTS.md:1-6]()

### `make fix-repo`

A maintenance command that includes the style fixes and also performs repository operations such as copies, modular conversions, documentation table-of-contents updates, and docstring updates. [.ai/AGENTS.md:1-6]()

Sources: [.ai/AGENTS.md:1-6]()

### `make check-repo`

A repository-check command that includes `make typing` and consistency checks. [.ai/AGENTS.md:1-6]()

Sources: [.ai/AGENTS.md:1-6]()

### Slow tests

Tests marked slow are skipped by default in many CI runs; the instructions show `RUN_SLOW=1 pytest ...` as a way to run them. [.ai/AGENTS.md:7-7]()

Sources: [.ai/AGENTS.md:7-7]()

## CircleCI Test-Configuration Terms

### `CircleCIJob`

`CircleCIJob` is a dataclass used by `.circleci/create_circleci_config.py` to describe a CircleCI job. Its fields include environment additions, disabled-job state, Docker image, installation steps, pytest marker and options, worker count, selected test files, and resource class. Its `to_dict()` method returns a job configuration; when `disabled` is true, it instead returns a small no-op job that prints that the job is disabled. [.circleci/create_circleci_config.py:92-107](), [.circleci/create_circleci_config.py:147-153]()

Sources: [.circleci/create_circleci_config.py:92-107](), [.circleci/create_circleci_config.py:147-153]()

### `EmptyJob`

`EmptyJob` produces a minimal job configuration with an `ls -la` step. Its special `collection_job` case adds steps to wait for other workflow jobs, process workflow test reports, and store artifacts. [.circleci/create_circleci_config.py:64-89]()

Sources: [.circleci/create_circleci_config.py:64-89]()

### `COMMON_ENV_VARIABLES`

The common CircleCI job environment defaults include `OMP_NUM_THREADS`, `TRANSFORMERS_IS_CI`, `PYTEST_TIMEOUT`, `RUN_PIPELINE_TESTS`, `RUN_FLAKY`, `DISABLE_SAFETENSORS_CONVERSION`, and `NETWORK_DEBUG_REPORT`. `CircleCIJob.to_dict()` starts with a copy of this mapping when building an enabled job’s environment. [.circleci/create_circleci_config.py:24-33](), [.circleci/create_circleci_config.py:147-156]()

Sources: [.circleci/create_circleci_config.py:24-33](), [.circleci/create_circleci_config.py:147-156]()

### Flaky-test failure patterns

`FLAKY_TEST_FAILURE_PATTERNS` lists failure-message substrings treated as common flaky-test signals, including network and timeout errors, missing files, and selected assertion or conversion errors. The file comments identify these patterns as inputs used with `pytest-rerunfailures`. [.circleci/create_circleci_config.py:44-61]()

Sources: [.circleci/create_circleci_config.py:44-61]()

## Natural-Language-to-Code Mappings

These diagrams map repository concepts to searchable code identifiers. The “natural language” nodes name the task or contributor concept; the connected nodes identify the implementation symbols and paths shown in the supplied files. [.ai/AGENTS.md:1-9](), [.ai/AGENTS.md:30-40](), [.circleci/create_circleci_config.py:92-107](), [.circleci/create_circleci_config.py:147-153]()

### Contributor commands and modular model generation

Sources: [.ai/AGENTS.md:1-9](), [.ai/AGENTS.md:30-40]()

```mermaid
flowchart LR
    subgraph "Natural_Language_Space"
        A["Run_style_checks"]
        B["Check_types_and_model_structure"]
        C["Regenerate_model_implementations"]
        D["Edit_model_reuse_source"]
    end

    subgraph "Code_Entity_Space"
        E["make_style"]
        F["make_typing"]
        G["make_fix-repo"]
        H["modular_<name>.py"]
        I["modeling_*.py"]
    end

    A --> E
    B --> F
    C --> G
    G --> I
    D --> H
    H --> G
```

### CircleCI job configuration concepts

Sources: [.circleci/create_circleci_config.py:24-33](), [.circleci/create_circleci_config.py:44-61](), [.circleci/create_circleci_config.py:92-107](), [.circleci/create_circleci_config.py:147-153]()

```mermaid
flowchart LR
    subgraph "Natural_Language_Space"
        A["Configure_test_job"]
        B["Set_common_CI_environment"]
        C["Disable_job_on_runner"]
        D["Recognize_flaky_failure_signatures"]
    end

    subgraph "Code_Entity_Space"
        E["CircleCIJob"]
        F["CircleCIJob.to_dict"]
        G["COMMON_ENV_VARIABLES"]
        H["disabled"]
        I["FLAKY_TEST_FAILURE_PATTERNS"]
        J[".circleci/create_circleci_config.py"]
    end

    A --> E
    E --> F
    B --> G
    C --> H
    H --> F
    D --> I
    F --> J
```

## Input and Inference Terms

### Pipeline

The README describes a `Pipeline` as a high-level inference class for text, audio, vision, and multimodal tasks. It handles input preprocessing and returns the appropriate output; the quickstart demonstrates creating one for text generation. [README.md:124-135]()

Sources: [README.md:124-135]()

### Model download and cache reuse

The quickstart states that specifying a model in a pipeline downloads and caches it for reuse. [README.md:126-135]()

Sources: [README.md:126-135]()

### Hub

The README identifies the Hugging Face Hub as a place to find model checkpoints. In the quickstart, a model identifier is supplied to `pipeline()` as the model to use. [README.md:79-84](), [README.md:126-135]()

Sources: [README.md:79-84](), [README.md:126-135]()