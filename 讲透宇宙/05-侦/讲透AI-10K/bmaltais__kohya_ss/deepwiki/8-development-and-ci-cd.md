<!-- source: DeepWiki mcp.deepwiki.com · repo bmaltais/kohya_ss · page 8 Development and CI/CD · fetched 2026-11-19 -->

# Development and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker_publish.yml](.github/workflows/docker_publish.yml)
- [.github/workflows/typos.yaml](.github/workflows/typos.yaml)
- [AGENTS.md](AGENTS.md)
- [SECURITY.md](SECURITY.md)
- [_typos.toml](_typos.toml)
- [assets/js/icon_button_titles.js](assets/js/icon_button_titles.js)
- [assets/js/iframeResizer.contentWindow.min.js](assets/js/iframeResizer.contentWindow.min.js)
- [docs/AGENTS.md](docs/AGENTS.md)
- [examples/pull kohya_ss sd-scripts updates in.md](examples/pull kohya_ss sd-scripts updates in.md)
- [kohya_gui/AGENTS.md](kohya_gui/AGENTS.md)
- [kohya_gui/class_anima.py](kohya_gui/class_anima.py)
- [kohya_gui/class_hunyuan_image.py](kohya_gui/class_hunyuan_image.py)
- [kohya_gui/localization.py](kohya_gui/localization.py)
- [kohya_gui/localization_ext.py](kohya_gui/localization_ext.py)
- [kohya_gui/settings_gui.py](kohya_gui/settings_gui.py)
- [localizations/zh-TW.json](localizations/zh-TW.json)
- [test/AGENTS.md](test/AGENTS.md)
- [tests/AGENTS.md](tests/AGENTS.md)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_anima_lora_gui.py](tests/test_anima_lora_gui.py)
- [tests/test_dreambooth_gui.py](tests/test_dreambooth_gui.py)
- [tests/test_finetune_gui.py](tests/test_finetune_gui.py)
- [tests/test_get_executable_path.py](tests/test_get_executable_path.py)
- [tests/test_hunyuan_image_lora_gui.py](tests/test_hunyuan_image_lora_gui.py)
- [tests/test_lora_gui.py](tests/test_lora_gui.py)
- [tests/test_textual_inversion_gui.py](tests/test_textual_inversion_gui.py)
- [tools/AGENTS.md](tools/AGENTS.md)

</details>



This document covers the development tools, continuous integration/continuous deployment (CI/CD) pipeline, code quality management, and localization systems used in the kohya_ss repository. This includes automated testing, code quality checks, translation management, and deployment processes that support the development workflow.

## Code Quality Management

The repository implements automated code quality checks through GitHub Actions workflows and configuration-driven tools.

### Typos Detection System

The codebase uses the `typos` tool for automated spell checking and typo detection across the entire repository.

```mermaid
graph TD
    subgraph "GitHub Actions"
        PushEvent["Push Event"]
        PREvent["Pull Request Event"]
        TyposWorkflow["typos.yaml workflow"]
    end
    
    subgraph "Typos Configuration"
        TyposConfig["_typos.toml"]
        ExtendWords["extend-words section"]
        ExtendIds["extend-identifiers section"]
        FileExclusions["files.extend-exclude"]
    end
    
    subgraph "Typos Tool"
        TyposAction["crate-ci/typos@v1.34.0"]
        TyposCheck["Typo Detection"]
        TyposReport["Error Report"]
    end
    
    PushEvent --> TyposWorkflow
    PREvent --> TyposWorkflow
    TyposWorkflow --> TyposAction
    TyposConfig --> TyposAction
    ExtendWords --> TyposAction
    ExtendIds --> TyposAction
    FileExclusions --> TyposAction
    TyposAction --> TyposCheck
    TyposCheck --> TyposReport
```

The typos checking system is configured through `_typos.toml` [1-41]() with custom word extensions and exclusions. The workflow `.github/workflows/typos.yaml` [1-22]() runs automatically on pushes and pull requests, using the `crate-ci/typos@v1.34.0` action.

**Sources:** [.github/workflows/typos.yaml:1-22](), [_typos.toml:1-41]()

### Configuration Structure

The typos configuration supports several key sections:

| Section | Purpose | Example |
|---------|---------|---------|
| `[default.extend-words]` | Custom words to allow | `parms="parms"`, `byt="byt"` (ByT5) |
| `[default.extend-identifiers]` | Custom identifiers | Technical abbreviations |
| `[files]` | File exclusions | `extend-exclude = ["_typos.toml", "venv"]` |

The configuration includes numerous technical terms and abbreviations commonly used in machine learning contexts, such as `nin`, `parms`, `shs`, `sts`, and model-specific terms like `byt` for the ByT5 text encoder used in HunyuanImage-2.1 [_typos.toml:7-32]().

**Sources:** [_typos.toml:4-32](), [_typos.toml:35-41]()

## Test Suite Structure

The repository maintains a regression test suite using `unittest` and `pytest` to ensure GUI logic correctly maps to backend CLI arguments.

### Test Architecture and Flow

```mermaid
graph TD
    subgraph "Test Execution"
        Pytest["pytest"]
        Conftest["conftest.py"]
    end

    subgraph "Test Classes"
        LoraTests["TestLoraGuiFieldRegistry"]
        HunyuanTests["TestHunyuanImageLoraConfigOutput"]
        AnimaTests["TestAnimaLoraConfigOutput"]
    end

    subgraph "Mocking & Adapters"
        MockExec["mock_executor()"]
        BuildKwargs["build_train_model_kwargs()"]
        RunLoadTOML["run_train_model_and_load_toml()"]
    end

    subgraph "Code Entities"
        TrainModel["lora_gui.train_model"]
        FieldReg["FIELD_REGISTRY"]
        PrintTOML["print_command_and_toml"]
    end

    Pytest --> Conftest
    Conftest --> BuildKwargs
    BuildKwargs --> TrainModel
    LoraTests --> FieldReg
    HunyuanTests --> RunLoadTOML
    AnimaTests --> RunLoadTOML
    RunLoadTOML --> PrintTOML
    MockExec --> TrainModel
```

### Key Testing Components

*   **Regression Testing**: Tests verify that specific GitHub issues (e.g., #3520, #3522, #3543) remain fixed. For instance, `TestLoraGuiFieldRegistry` ensures the `FIELD_REGISTRY` matches the `train_model` signature order [tests/test_lora_gui.py:4-11]().
*   **Headless Validation**: The `build_train_model_kwargs` function in `conftest.py` [78-125]() allows calling training functions without a live Gradio session by filling missing parameters with type-appropriate defaults.
*   **TOML Verification**: `run_train_model_and_load_toml` [tests/conftest.py:136-150]() executes the training logic in `print_only` mode, captures the generated TOML configuration, and loads it for assertion.
*   **Model Specific Tests**:
    *   **HunyuanImage-2.1**: Verifies that `network_module` is set to `networks.lora_hunyuan_image` and incompatible SD args like `clip_skip` are excluded [tests/test_hunyuan_image_lora_gui.py:119-150]().
    *   **Anima**: Ensures `anima_train_network.py` is invoked when the Anima checkbox is enabled [tests/test_anima_lora_gui.py:182-199]().

**Sources:** [tests/test_lora_gui.py:1-11](), [tests/conftest.py:78-150](), [tests/test_hunyuan_image_lora_gui.py:119-150](), [tests/test_anima_lora_gui.py:182-199]()

## Localization System

The localization system uses JSON-based translation files to map English keys to various languages.

### Translation Architecture

The system uses `localization.py` and `localization_ext.py` to handle string replacements. The [localizations/zh-TW.json]() file provides a comprehensive mapping for Traditional Chinese.

| English Key | Translation (zh-TW) | Context |
|-------------|---------------------|---------|
| `"Learning rate"` | `"學習率"` | Basic Training [localizations/zh-TW.json:185]() |
| `"Cache latents"` | `"暫存潛空間資料"` | Performance [localizations/zh-TW.json:52]() |
| `"Network Dimension (Rank)"` | `"網路維度 (Rank)"` | LoRA Configuration [localizations/zh-TW.json:254]() |

**Sources:** [localizations/zh-TW.json:52-254]()

## CI/CD Pipeline

The repository uses GitHub Actions for both quality assurance and automated deployment.

### Docker Publish Workflow

The `.github/workflows/docker_publish.yml` workflow automates the creation of container images.

```mermaid
graph LR
    subgraph "Triggers"
        TagPush["Tag Push (v*)"]
        Manual["workflow_dispatch"]
    end

    subgraph "Job: docker-tag"
        Checkout["Checkout (submodules: true)"]
        DiskSpace["Free Disk Space"]
        Buildx["Set up Docker Buildx"]
        BuildPush["Build and Push"]
    end

    subgraph "Registry"
        GHCR["ghcr.io/kohya-ss-gui"]
    end

    TagPush --> Checkout
    Manual --> Checkout
    Checkout --> DiskSpace
    DiskSpace --> Buildx
    Buildx --> BuildPush
    BuildPush --> GHCR
```

*   **Image Metadata**: Uses `docker/metadata-action` to tag images with semver patterns (e.g., `v2`, `v2.1.0`) [.github/workflows/docker_publish.yml:45-58]().
*   **Resource Management**: Includes a "Free Disk Space" step to handle the large image size (~10GB) [.github/workflows/docker_publish.yml:33-44]().
*   **Caching**: Implements registry-based caching (`type=registry`) to avoid GitHub Actions capacity limits [.github/workflows/docker_publish.yml:87-89]().

**Sources:** [.github/workflows/docker_publish.yml:1-92]()

## Coding Guidelines (AGENTS.md)

The repository includes `AGENTS.md` files (e.g., in `kohya_gui/`, `tools/`, `tests/`) which serve as instructions for AI coding agents and developers. These guidelines emphasize:
*   Maintaining the `FIELD_REGISTRY` pattern for Gradio component management.
*   Ensuring argument parity between GUI tabs and backend scripts.
*   Handling path resolution via `resolve_repo_path` to maintain cross-platform compatibility [tests/conftest.py:56-75]().

**Sources:** [tests/conftest.py:56-75](), [kohya_gui/AGENTS.md](), [AGENTS.md]()

---

