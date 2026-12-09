<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/evalscope · page 14 Installation and Dependencies · fetched 2026-11-28 -->

# Installation and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/get_started/installation.md](docs/en/get_started/installation.md)
- [docs/zh/get_started/installation.md](docs/zh/get_started/installation.md)
- [evalscope/backend/opencompass/tasks/eval_api.py](evalscope/backend/opencompass/tasks/eval_api.py)
- [evalscope/backend/opencompass/tasks/eval_datasets.py](evalscope/backend/opencompass/tasks/eval_datasets.py)
- [evalscope/backend/vlm_eval_kit/backend_manager.py](evalscope/backend/vlm_eval_kit/backend_manager.py)
- [evalscope/benchmarks/multi_if/multi_if_adapter.py](evalscope/benchmarks/multi_if/multi_if_adapter.py)
- [evalscope/models/litellm_compatible.py](evalscope/models/litellm_compatible.py)
- [evalscope/models/model_apis.py](evalscope/models/model_apis.py)
- [evalscope/utils/import_utils.py](evalscope/utils/import_utils.py)
- [evalscope/version.py](evalscope/version.py)
- [examples/example_eval_swift_openai_api.py](examples/example_eval_swift_openai_api.py)
- [examples/example_eval_vlm_local.py](examples/example_eval_vlm_local.py)
- [examples/example_eval_vlm_swift.py](examples/example_eval_vlm_swift.py)
- [examples/tasks/eval_vlm_local.yaml](examples/tasks/eval_vlm_local.yaml)
- [examples/tasks/eval_vlm_swift.yaml](examples/tasks/eval_vlm_swift.yaml)
- [requirements/dev.txt](requirements/dev.txt)
- [requirements/framework.txt](requirements/framework.txt)
- [requirements/opencompass.txt](requirements/opencompass.txt)
- [requirements/vlmeval.txt](requirements/vlmeval.txt)
- [setup.py](setup.py)
- [tests/swift/test_run_swift_eval.py](tests/swift/test_run_swift_eval.py)
- [tests/swift/test_run_swift_vlm_eval.py](tests/swift/test_run_swift_vlm_eval.py)
- [tests/swift/test_run_swift_vlm_jugde_eval.py](tests/swift/test_run_swift_vlm_jugde_eval.py)
- [tests/test_run_all.py](tests/test_run_all.py)
- [tests/vlm/test_vlmeval.py](tests/vlm/test_vlmeval.py)

</details>



This page provides comprehensive documentation for installing EvalScope and managing its dependencies. It covers system requirements, installation methods, and the framework's modular dependency architecture that enables selective feature installation for different evaluation backends and specialized benchmarks.

## System Requirements

EvalScope requires **Python 3.10 or higher**. The framework is tested on Python 3.10, 3.11, and 3.12 for optimal compatibility across modern environments.

**Operating System Support:**
- **Linux**: Primary development and testing platform.
- **macOS**: Supported for core features and API-based evaluation.
- **Windows**: Supported; WSL (Windows Subsystem for Linux) is recommended for full feature support, particularly for sandboxed code execution.

**Python Version Compatibility:**
- `python >= 3.10` is recommended and used in standard environment setup instructions [docs/zh/get_started/installation.md:9-10]().

Sources: [docs/zh/get_started/installation.md:9-10]()

## Installation Methods

### Method 1: PyPI Installation (Recommended)

The simplest way to install EvalScope is via PyPI. This installs the core framework with minimal dependencies required for standard evaluation tasks.

```bash
# Create and activate conda environment
conda create -n evalscope python=3.10
conda activate evalscope

# Install EvalScope core
pip install evalscope
```

This installs the base dependencies defined in `requirements/framework.txt`.

Sources: [docs/zh/get_started/installation.md:3-17](), [requirements/framework.txt:1-34]()

### Method 2: Source Installation (For Development)

For developers who want to modify the framework or contribute to the project, installing from source allows for real-time code changes.

```bash
# Clone the repository
git clone https://github.com/modelscope/evalscope.git
cd evalscope

# Install in editable mode
pip install -e .
```

Sources: [docs/zh/get_started/installation.md:38-51](), [setup.py:1-5]()

## Dependency Architecture

EvalScope utilizes a modular dependency system. The core package remains lightweight, while specialized features (like multimodal evaluation, performance testing, or specific backends) are provided as "extras".

### Dependency Hierarchy and Integration

The following diagram illustrates how the installation configurations map high-level features to specific dependency sets.

```mermaid
graph TD
    subgraph "Core_Installation"
        [Base_evalscope] --> [Framework_requirements_framework_txt]
    end
    
    subgraph "Backend_Extras"
        [OC_evalscope_opencompass] --> [OpenCompass_ms_opencompass]
        [VLM_evalscope_vlmeval] --> [VLMEvalKit_ms_vlmeval]
        [RAG_evalscope_rag]
    end
    
    subgraph "Feature_Extras"
        [Perf_evalscope_perf]
        [Service_evalscope_service]
        [AIGC_evalscope_aigc]
    end

    subgraph "Development"
        [Dev_requirements_dev_txt] -.-> [Base_evalscope]
    end
    
    [Framework_requirements_framework_txt] --> [OC_evalscope_opencompass]
    [Framework_requirements_framework_txt] --> [VLM_evalscope_vlmeval]
    [Framework_requirements_framework_txt] --> [RAG_evalscope_rag]
    [Framework_requirements_framework_txt] --> [Perf_evalscope_perf]
    [Framework_requirements_framework_txt] --> [Service_evalscope_service]
    [Framework_requirements_framework_txt] --> [AIGC_evalscope_aigc]
```

Sources: [docs/zh/get_started/installation.md:28-36](), [requirements/framework.txt:1-34](), [requirements/dev.txt:1-4](), [requirements/opencompass.txt:1](), [requirements/vlmeval.txt:1]()

### Core Framework Dependencies

The `requirements/framework.txt` file defines the baseline requirements for EvalScope. These are automatically installed during a standard `pip install evalscope`.

| Category | Key Dependencies | Purpose |
|----------|-----------------|---------|
| **Model/Data** | `modelscope[datasets]>=1.34`, `transformers>=4.33` | Core model loading and dataset management [requirements/framework.txt:13,32]() |
| **Inference** | `openai`, `litellm>=1.55,<2.0` | API-based model invocation and routing [requirements/framework.txt:11,16]() |
| **Metrics** | `nltk`, `rouge-score`, `sacrebleu`, `editdistance` | Standard NLP evaluation metrics [requirements/framework.txt:5,15,27,28]() |
| **Processing** | `pandas`, `pillow`, `jinja2`, `pydantic` | Data manipulation, image handling, and templating [requirements/framework.txt:7,18,19,21]() |
| **Math** | `sympy`, `latex2sympy2_extended` | Mathematical expression parsing [requirements/framework.txt:10,29]() |

Sources: [requirements/framework.txt:1-34]()

## Feature-Specific Extras

EvalScope defines several optional dependency groups. These can be installed using the `pip install 'evalscope[extra]'` syntax.

### Backend Integrations

| Extra | Command | Description |
|-------|---------|-------------|
| **OpenCompass** | `pip install 'evalscope[opencompass]'` | Enables the OpenCompass backend for text evaluation. Installs `ms-opencompass` [requirements/opencompass.txt:1](). |
| **VLMEvalKit** | `pip install 'evalscope[vlmeval]'` | Required for multimodal VLM evaluation. Installs `ms-vlmeval` [requirements/vlmeval.txt:1](). |
| **RAGEval** | `pip install 'evalscope[rag]'` | For embedding and reranker model evaluation [docs/zh/get_started/installation.md:35](). |

### Specialized Capabilities

| Extra | Command | Description |
|-------|---------|-------------|
| **Performance** | `pip install 'evalscope[perf]'` | Enables the `evalscope perf` CLI for stress testing [docs/zh/get_started/installation.md:30](). |
| **AIGC** | `pip install 'evalscope[aigc]'` | Required for text-to-image and image editing tasks. Checks for `torch`, `torchvision`, `diffusers` [evalscope/models/model_apis.py:75-78](). |
| **Service** | `pip install 'evalscope[service]'` | Installs dependencies for the web dashboard and API service [docs/zh/get_started/installation.md:31](). |

Sources: [docs/zh/get_started/installation.md:28-36](), [requirements/opencompass.txt:1](), [requirements/vlmeval.txt:1](), [evalscope/models/model_apis.py:75-78]()

## Runtime Dependency Validation

EvalScope uses a lazy-loading and validation pattern to ensure dependencies are present only when a specific feature is invoked. This is primarily managed via the `check_import` utility in `evalscope/utils/import_utils.py`.

### Import Validation Logic

The `check_import` function validates if modules are available and provides helpful installation hints if they are missing [evalscope/utils/import_utils.py:19-43]().

```mermaid
sequenceDiagram
    participant Component as "evalscope.models.model_apis"
    participant Utils as "evalscope.utils.import_utils.check_import"
    participant Sys as "importlib.import_module"

    Component->>Utils: check_import(module_name='anthropic', package='anthropic', raise_error=True)
    Utils->>Sys: import_module('anthropic')
    alt Module Missing
        Sys-->>Utils: ImportError
        Utils-->>Component: raise ImportError("Please run pip install anthropic")
    else Module Present
        Utils-->>Component: return True
    end
```

Sources: [evalscope/utils/import_utils.py:19-93](), [evalscope/models/model_apis.py:30]()

### Model API Dependency Checks

The `evalscope/models/model_apis.py` registry uses these checks to guard model-specific implementations:

- **Anthropic API**: Checks for `anthropic` [evalscope/models/model_apis.py:30]().
- **LiteLLM**: Checks for `litellm` [evalscope/models/model_apis.py:39]().
- **ModelScope/Local Checkpoints**: Checks for `torch` [evalscope/models/model_apis.py:56]().
- **AIGC (Text2Image/ImageEditing)**: Checks for `torch`, `torchvision`, and `diffusers`, suggesting the `evalscope[aigc]` extra [evalscope/models/model_apis.py:75-78, 87-90]().

## Verification and Troubleshooting

### Verification

After installation, you can verify the core and optional features:

```bash
# Core CLI check
evalscope --version

# Check if VLM backend is ready (requires vlmeval extra)
python -c "from evalscope.backend.vlm_eval_kit import VLMEvalKitBackendManager; print('VLM Ready')"
```

Sources: [evalscope/version.py:3](), [evalscope/backend/vlm_eval_kit/backend_manager.py:20-21]()

### Common Issues

1.  **Multimodal Imports**: If running VLM tasks, ensure `evalscope[vlmeval]` is installed. The backend manager will fail if `ms-vlmeval` is missing [examples/example_eval_vlm_swift.py:4]().
2.  **OpenCompass Datasets**: Using the OpenCompass backend requires specific data preparation. Users often need to download the core dataset zip separately [examples/example_eval_swift_openai_api.py:8-9]().
3.  **Benchmark-Specific Requirements**: Some benchmarks like `Multi-IF` require specific libraries (`nltk`, `langdetect`, `emoji`, `pythainlp`) which are checked at runtime [evalscope/benchmarks/multi_if/multi_if_adapter.py:93-98]().
4.  **Legacy Compatibility**: The project was formerly named `llmuses`. For versions `<= 0.4.3`, use `pip install llmuses`. For `v1.0.0+`, use `pip install evalscope` [docs/zh/get_started/installation.md:69-71]().

Sources: [examples/example_eval_vlm_swift.py:4](), [examples/example_eval_swift_openai_api.py:8-9](), [evalscope/benchmarks/multi_if/multi_if_adapter.py:93-98](), [docs/zh/get_started/installation.md:69-71]()

---

