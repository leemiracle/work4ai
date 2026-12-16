<!-- source: DeepWiki mcp.deepwiki.com · repo rasbt/LLMs-from-scratch · page 8 Development Infrastructure · fetched 2026-11-19 -->

# Development Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/required-checks.yml](.github/workflows/required-checks.yml)
- [pkg/llms_from_scratch/qwen3.py](pkg/llms_from_scratch/qwen3.py)
- [pkg/llms_from_scratch/tests/test_qwen3.py](pkg/llms_from_scratch/tests/test_qwen3.py)
- [pyproject.toml](pyproject.toml)
- [troubleshooting.md](troubleshooting.md)

</details>



## Purpose and Scope

This document describes the development infrastructure supporting the LLMs-from-scratch codebase, including the Python package structure, dependency management, automated testing, and continuous integration pipeline. This infrastructure ensures code quality, cross-platform compatibility, and ease of use for both educational and production contexts.

For information about model architectures and implementations, see [Model Architectures](#5). For training and fine-tuning workflows, see [Training Pipeline](#6) and [Fine-tuning](#7).

---

## Python Package Structure

### Package Metadata and Configuration

The repository is organized as an installable Python package named `llms-from-scratch`, defined in [pyproject.toml:1-74](). The package uses a workspace layout where source code resides in `pkg/llms_from_scratch/`, separate from the educational notebook content.

**Key configuration elements:**

| Configuration | Value | Purpose |
|--------------|-------|---------|
| `name` | `llms-from-scratch` | PyPI package identifier |
| `version` | `1.0.18` | Semantic versioning |
| `requires-python` | `>=3.10,<3.15` | Python version compatibility |
| `package-dir` | `{"": "pkg"}` | Source code location |

The package supports Python 3.10 through 3.14, ensuring compatibility with both older production environments and the latest Python features.

**Package Structure Diagram**

```mermaid
graph TB
    subgraph "Repository Root"
        PyProject["pyproject.toml<br/>Package metadata<br/>Dependencies"]
        Readme["README.md"]
    end
    
    subgraph "pkg/llms_from_scratch/"
        Ch02["ch02.py<br/>GPTDatasetV1<br/>create_dataloader_v1"]
        Ch03["ch03.py<br/>MultiHeadAttention<br/>CausalAttention"]
        Ch04["ch04.py<br/>GPTModel<br/>generate_text_simple"]
        Ch05["ch05.py<br/>train_model_simple<br/>load_weights_into_gpt"]
        Ch06["ch06.py<br/>SpamDataset<br/>train_classifier_simple"]
        Ch07["ch07.py<br/>InstructionDataset<br/>custom_collate_fn"]
        Llama3["llama3.py<br/>Llama3Model<br/>Llama3Tokenizer"]
        Qwen3["qwen3.py<br/>Qwen3Model<br/>Qwen3Tokenizer"]
        KVCache["kv_cache/<br/>GPTModel (cached)<br/>Llama3Model (cached)"]
        KVCacheBatched["kv_cache_batched/<br/>GPTModel (batched)<br/>Llama3Model (batched)"]
        Utils["utils.py<br/>download_file"]
        Tests["tests/<br/>test_llama3.py<br/>test_qwen3.py"]
    end
    
    subgraph "Educational Content"
        Notebooks["ch*/**.ipynb<br/>Tutorial notebooks"]
        Standalone["Standalone implementations"]
    end
    
    PyProject --> Ch02
    PyProject --> Ch03
    PyProject --> Ch04
    PyProject --> Ch05
    PyProject --> Ch06
    PyProject --> Ch07
    PyProject --> Llama3
    PyProject --> Qwen3
    PyProject --> KVCache
    PyProject --> KVCacheBatched
    PyProject --> Utils
    PyProject --> Tests
    
    Ch04 --> KVCache
    Llama3 --> KVCache
    Qwen3 --> KVCache
    KVCache --> KVCacheBatched
    
    Notebooks -.->|"Educational reference"| Ch02
    Notebooks -.->|"Educational reference"| Ch04
```

**Module Organization**

The package is organized by chapter, making it easy to import specific functionality. Additionally, common utilities and KV cache implementations are provided in dedicated modules:

```python
from llms_from_scratch.ch04 import GPTModel, generate_text_simple
from llms_from_scratch.llama3 import Llama3Model, Llama3Tokenizer
from llms_from_scratch.qwen3 import Qwen3Model, Qwen3Tokenizer
from llms_from_scratch.kv_cache.qwen3 import Qwen3Model as Qwen3ModelKV # KV-cached variant
from llms_from_scratch.kv_cache_batched.qwen3 import Qwen3Model as Qwen3ModelKVBatched # Batched KV-cached variant
from llms_from_scratch.utils import download_file
```

Each chapter module exports the key classes and functions from that stage of the book, allowing users to selectively import only what they need. The `kv_cache` and `kv_cache_batched` directories provide optimized inference implementations, while `utils.py` offers general helper functions like `download_file` [pkg/llms_from_scratch/utils.py:1-10]().

For details, see [Python Package Structure](#8.1).

**Sources:** [pyproject.toml:1-74](), [pkg/llms_from_scratch/tests/test_qwen3.py:6-25]()

---

## Dependency Management

### Platform-Specific Dependencies

The [pyproject.toml:11-29]() defines platform-specific dependency constraints to handle PyTorch's complex distribution requirements:

```python
dependencies = [
  "torch>=2.2.2,<2.6; sys_platform == 'darwin' and platform_machine == 'x86_64' and python_version <= '3.14'",
  "torch>=2.2.2; sys_platform == 'darwin' and platform_machine == 'arm64' and python_version <= '3.14'",
  "torch>=2.2.2; sys_platform == 'linux' and python_version <= '3.14'",
  "torch>=2.2.2; sys_platform == 'win32' and python_version <= '3.14'",
  # TensorFlow, JupyterLab, etc.
]
```

This approach ensures that:
- **Python 3.10-3.14** gets compatible PyTorch versions.
- **macOS Intel** gets compatible PyTorch versions.
- **macOS ARM (M-series)** gets optimized builds.
- **Linux/Windows** get appropriate CPU/CUDA builds.

**Dependency Groups**

The package defines three dependency groups in [pyproject.toml:34-56]():

| Group | Purpose | Key Dependencies |
|-------|---------|-----------------|
| Core | Required for basic functionality | `torch`, `tiktoken`, `jupyterlab`, `matplotlib`, `pytest` |
| `dev` | Development and publishing | `build`, `twine`, `tokenizers`, `safetensors` |
| `bonus` | Optional advanced features | `transformers`, `huggingface_hub`, `openai`, `scikit-learn` |

**Dependency Resolution Flow**

```mermaid
graph LR
    Install["pip/uv install<br/>llms-from-scratch"] --> Resolve["Dependency<br/>Resolver"]
    
    Resolve --> CheckPlatform["Check Platform:<br/>sys_platform<br/>platform_machine"]
    Resolve --> CheckPython["Check Python:<br/>python_version"]
    
    CheckPlatform --> SelectTorch["Select PyTorch:<br/>2.2.2-2.5"]
    CheckPython --> SelectTorch
    
    SelectTorch --> InstallCore["Install Core:<br/>torch, tiktoken,<br/>jupyterlab"]
    InstallCore --> InstallDev{"dev group?"}
    InstallDev -->|Yes| DevDeps["tokenizers<br/>safetensors"]
    InstallDev -->|No| Done["Ready"]
    DevDeps --> Done
    
    InstallCore --> InstallBonus{"bonus group?"}
    InstallBonus -->|Yes| BonusDeps["transformers<br/>huggingface_hub"]
    InstallBonus -->|No| Done
    BonusDeps --> Done
```

**Sources:** [pyproject.toml:11-56]()

---

## Testing Infrastructure

### Test Organization

The testing infrastructure validates code across multiple dimensions: unit tests for individual modules, notebook validation for educational content, and integration tests for model implementations.

**Test Coverage by Module**

```mermaid
graph TB
    subgraph "Chapter Tests"
        Ch02Tests["ch02/<br/>dataloader.ipynb<br/>nbval validation"]
        Ch03Tests["ch03/<br/>multihead-attention.ipynb<br/>nbval validation"]
        Ch04Tests["ch04/01_main-chapter-code/<br/>tests.py<br/>Unit tests"]
        Ch05Tests["ch05/01_main-chapter-code/<br/>tests.py<br/>Unit tests"]
        Ch06Tests["ch06/01_main-chapter-code/<br/>tests.py<br/>Unit tests"]
    end
    
    subgraph "Model Implementation Tests"
        Llama3Tests["ch05/07_gpt_to_llama/tests/<br/>tests_rope_and_parts.py<br/>test_llama32_nb.py"]
        Qwen3Tests["ch05/11_qwen3/tests/<br/>test_qwen3_nb.py"]
        Gemma3Tests["ch05/12_gemma3/tests/<br/>test_gemma3_nb.py<br/>test_gemma3_kv_nb.py"]
        Olmo3Tests["ch05/13_olmo3/tests/<br/>test_olmo3_nb.py<br/>test_olmo3_kvcache_nb.py"]
    end
    
    subgraph "Package Tests"
        PkgLlama["pkg/llms_from_scratch/tests/<br/>test_llama3.py"]
        PkgQwen["pkg/llms_from_scratch/tests/<br/>test_qwen3.py"]
    end
    
    subgraph "Test Runners"
        Pytest["pytest<br/>Unit test runner"]
        Nbval["pytest --nbval<br/>Notebook validator"]
        Ruff["pytest-ruff<br/>Linting tests"]
    end
    
    Ch02Tests --> Nbval
    Ch03Tests --> Nbval
    Ch04Tests --> Pytest
    Ch05Tests --> Pytest
    Ch06Tests --> Pytest
    
    Llama3Tests --> Pytest
    Qwen3Tests --> Pytest
    Gemma3Tests --> Pytest
    Olmo3Tests --> Pytest
    
    PkgLlama --> Pytest
    PkgQwen --> Pytest
```

**Key Testing Patterns**

The test suite employs several patterns to ensure comprehensive validation:

1.  **Fixture-based model weights:** `test_llama3.py` creates deterministic model weights for consistent testing. For example, the `llama3_weights_path` fixture in `pkg/llms_from_scratch/tests/test_llama3.py` generates a `Llama3Model` with a fixed seed and saves its state dictionary [pkg/llms_from_scratch/tests/test_llama3.py:193-203]().

2.  **Cross-reference validation:** Tests compare custom implementations against reference implementations (e.g., HuggingFace Transformers, LitGPT). For instance, `test_rope` in `pkg/llms_from_scratch/tests/test_llama3.py` compares the custom RoPE implementation with `transformers.models.llama.modeling_llama.LlamaRotaryEmbedding` [pkg/llms_from_scratch/tests/test_llama3.py:59-144]().

3.  **Parametrized testing:** Tests use `@pytest.mark.parametrize` to systematically evaluate multiple model variants and generation functions. An example is `test_qwen3_kvcache_equivalence` in [pkg/llms_from_scratch/tests/test_qwen3.py:179-201](), which tests both base and MoE Qwen3 configurations for KV cache equivalence.

For details, see [Testing and CI/CD](#8.2).

**Sources:** [pkg/llms_from_scratch/tests/test_llama3.py:1-326](), [pkg/llms_from_scratch/tests/test_qwen3.py:1-808]()

---

## CI/CD Pipeline

### Workflow Architecture

The CI/CD pipeline runs on every push and pull request, executing tests across a matrix of environments to ensure broad compatibility.

**CI/CD Workflow Matrix**

```mermaid
graph TB
    subgraph "Trigger Events"
        Push["Git Push<br/>to main"]
        PR["Pull Request<br/>to main"]
    end
    
    subgraph "Linux Workflows"
        LinuxUV["Code tests Linux<br/>Python 3.13<br/>uv package manager"]
        LinuxPip["Code tests (plain pip)<br/>Python 3.10<br/>plain pip"]
        LinuxPixi["Code tests (pixi)<br/>Python 3.10<br/>pixi (conda alternative)"]
        OldPyTorch["Test PyTorch 2.3 and 2.5<br/>PyTorch 2.3.0, 2.5.0<br/>Compatibility check"]
        LatestPyTorch["Test latest PyTorch nightly / release candidate<br/>PyTorch nightly<br/>Forward compatibility"]
        LatestPython["Test latest supported Python version<br/>Python 3.13<br/>Latest features"]
    end
    
    subgraph "macOS Workflows"
        MacOS["Code tests macOS<br/>macOS-latest<br/>uv package manager"]
    end
    
    subgraph "Windows Workflows"
        Windows["Code tests Windows (uv/pip)<br/>Python 3.11<br/>uv + pip hybrid"]
    end
    
    subgraph "Quality Checks"
        Lint["PEP8 Style checks<br/>ruff linter<br/>PEP8 compliance"]
        Spell["Spell Check<br/>codespell<br/>Typo detection"]
        Links["Check hyperlinks<br/>pytest-check-links<br/>URL validation"]
    end
    
    Push --> LinuxUV
    Push --> LinuxPip
    Push --> LinuxPixi
    Push --> MacOS
    Push --> Windows
    Push --> OldPyTorch
    Push --> LatestPyTorch
    Push --> LatestPython
    Push --> Lint
    Push --> Spell
    Push --> Links
    
    PR --> LinuxUV
    PR --> LinuxPip
    PR --> LinuxPixi
    PR --> MacOS
    PR --> Windows
    PR --> OldPyTorch
    PR --> LatestPyTorch
    PR --> LatestPython
    PR --> Lint
    PR --> Spell
    PR --> Links
```

**Platform and Version Coverage**

| Workflow | OS | Python | PyTorch | Package Manager | Purpose |
|----------|----|---------|---------|--------------|-|
| `Code tests Linux` | Ubuntu | 3.13 | Latest | uv | Primary Linux testing |
| `Code tests macOS` | macOS | 3.13 | Latest | uv | macOS compatibility |
| `Code tests Windows (uv/pip)` | Windows | 3.11 | Latest | uv + pip | Windows compatibility |
| `Code tests (plain pip)` | Ubuntu | 3.10 | 2.9.1+cpu | pip | Backward compatibility |
| `Code tests (pixi)` | Ubuntu, Windows | 3.10 | Latest | pixi | Alternative package manager |
| `Test PyTorch 2.3 and 2.5` | Ubuntu | 3.13 | 2.3.0, 2.5.0 | uv | PyTorch version compatibility |
| `Test latest PyTorch nightly / release candidate` | Ubuntu | 3.13 | nightly | uv | Forward compatibility |
| `Test latest supported Python version` | Ubuntu | 3.13 | Latest | uv | Latest Python features |

**Test Execution Flow**

```mermaid
graph LR
    Checkout["actions/checkout@v6<br/>Clone repository"] --> SetupPython["actions/setup-python@v6<br/>Install Python"]
    
    SetupPython --> InstallUV["Install uv:<br/>curl astral.sh/uv/install.sh"]
    InstallUV --> SyncDeps["uv sync --dev<br/>Install dependencies"]
    SyncDeps --> InstallExtra["Install extras:<br/>pytest-ruff, nbval"]
    
    InstallExtra --> RunScripts["pytest scripts:<br/>ch04/tests.py<br/>ch05/tests.py<br/>ch06/tests.py"]
    InstallExtra --> RunNotebooks["pytest --nbval:<br/>dataloader.ipynb<br/>multihead-attention.ipynb"]
    InstallExtra --> RunModels["pytest model tests:<br/>test_llama3.py<br/>test_qwen3.py"]
    
    RunScripts --> Report["Test Results"]
    RunNotebooks --> Report
    RunModels --> Report
```

**Key Workflow Features:**

1.  **Concurrency control:** Workflows use `concurrency` settings to prevent duplicate runs and cancel in-progress runs when new commits are pushed [required-checks.yml:22-24]().

2.  **Backward compatibility:** The "Code tests (plain pip)" workflow tests Python 3.10 with plain pip to ensure the package works in older environments.

3.  **Forward compatibility:** The "Test latest PyTorch nightly / release candidate" workflow installs PyTorch nightly builds to catch breaking changes early.

4.  **Selective execution:** Workflows only trigger on relevant file changes (e.g., `.py`, `.ipynb`, `.yml`, `.sh` files) to optimize CI/CD resource usage.

For details, see [Testing and CI/CD](#8.2).

**Sources:** [.github/workflows/required-checks.yml:1-132]()

---

## Code Quality Assurance

### Automated Quality Checks

The repository employs multiple automated tools to maintain code quality, consistency, and documentation accuracy.

**Quality Check Pipeline**

```mermaid
graph LR
    subgraph "Code Quality"
        Ruff["ruff check<br/>Fast linter<br/>PEP8 compliance"]
        RuffConfig["pyproject.toml<br/>line-length: 140<br/>ignore rules"]
    end
    
    subgraph "Documentation Quality"
        Codespell["codespell<br/>Spell checker<br/>Markdown, Python, Notebooks"]
        CodespellConfig["Ignore list:<br/>ocassion, ot, te, tje"]
    end
    
    subgraph "Link Validation"
        LinkCheck["pytest-check-links<br/>URL validator<br/>HTTP status checks"]
        LinkIgnore["Ignore patterns:<br/>platform.openai.com<br/>localhost URLs"]
    end
    
    subgraph "Notebook Validation"
        Nbval["pytest --nbval<br/>Execute notebooks<br/>Validate outputs"]
    end
    
    RuffConfig --> Ruff
    CodespellConfig --> Codespell
    LinkIgnore --> LinkCheck
    
    Ruff --> Pass["Quality Gates"]
    Codespell --> Pass
    LinkCheck --> Pass
    Nbval --> Pass
```

**Ruff Configuration**

The linter configuration in [pyproject.toml:58-66]() balances strictness with practical usability:

```toml
[tool.ruff]
line-length = 140

[tool.ruff.lint]
exclude = [".venv"]
ignore = [
    "C406", "E226", "E402", "E702", "E703",
    "E722", "E731", "E741"
]
```

Key ignored rules include `E402` (module level import not at top of file, common in notebooks), `E722` (bare except, used in fallback scenarios), and `E731` (lambda assignment, used for concise function definitions).

**Link Checking Strategy**

The "Check hyperlinks" workflow validates URLs while excluding problematic domains. This prevents false failures from authentication-required sites (e.g., `https://platform.openai.com/*`), local development URLs (`https?://localhost(:\\d+)?/.*`), and GitHub links (to avoid rate limits).

**Spell Checking Configuration**

The "Spell Check" workflow runs `codespell` across all documentation and code. Ignored terms are domain-specific abbreviations and common technical terms that trigger false positives.

For details, see [Testing and CI/CD](#8.2).

**Sources:** [pyproject.toml:58-66]()

---

## Development Environment Setup

### Package Manager Options

The repository supports multiple package managers to accommodate different workflows and preferences. Each option is validated through CI/CD.

**Environment Setup Options**

```mermaid
graph TB
    subgraph "Fast/Recommended: uv"
        UVInstall["curl -LsSf astral.sh/uv/install.sh | sh"]
        UVSync["uv sync --dev<br/>(from pyproject.toml)"]
        UVActivate["source .venv/bin/activate"]
    end
    
    subgraph "Traditional: pip/conda"
        PipVenv["python -m venv .venv"]
        PipActivate["source .venv/bin/activate"]
        PipInstall["pip install -r requirements.txt"]
    end
    
    subgraph "Polyglot: pixi"
        PixiSetup["pixi init"]
        PixiInstall["pixi install"]
        PixiRun["pixi run --environment tests"]
    end
    
    subgraph "Isolated: Docker"
        DockerBuild["docker build -t llms-scratch ."]
        DockerRun["docker run -it llms-scratch"]
    end
    
    UVInstall --> UVSync
    UVSync --> UVActivate
    UVActivate --> Ready["Development Ready"]
    
    PipVenv --> PipActivate
    PipActivate --> PipInstall
    PipInstall --> Ready
    
    PixiSetup --> PixiInstall
    PixiInstall --> PixiRun
    PixiRun --> Ready
    
    DockerBuild --> DockerRun
    DockerRun --> Ready
```

**uv (Recommended)**

The fastest option, tested in CI/CD, involves installing `uv` and then synchronizing dependencies from `pyproject.toml`:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
uv sync --dev  # Installs dependencies from pyproject.toml
source .venv/bin/activate
```

Benefits include significantly faster dependency resolution, automatic virtual environment management, and native support for dependency groups.

**pip (Traditional)**

The standard Python workflow involves creating a virtual environment and installing dependencies from `requirements.txt`:

```bash
python -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
pip install -e .  # Editable install
```

**pixi (Multi-language)**

For projects mixing Python with other languages, `pixi` can be used. It handles environment setup and dependency management:

```bash
curl -fsSL https://pixi.sh/install.sh | bash
pixi install
pixi run --environment tests pytest
```

**Installation Verification**

After setting up the environment, verify the installation by importing key modules and running tests:

```python
# Test basic imports
from llms_from_scratch.ch04 import GPTModel
from llms_from_scratch.llama3 import Llama3Model
from llms_from_scratch.qwen3 import Qwen3Model

# Run tests
pytest ch04/01_main-chapter-code/tests.py
pytest pkg/llms_from_scratch/tests/
```

**Editable Development Install**

For active development, install the package in editable mode to reflect code changes immediately without reinstalling:

```bash
# With pip
pip install -e .

# With uv
uv add --editable . --dev
```

**Platform-Specific Notes**

Some platforms may have specific considerations, such as different PyTorch builds for macOS Intel vs. Apple Silicon, or specific TensorFlow versions for Windows. For example, the Windows CI workflow explicitly installs `tensorflow-io-gcs-filesystem=0.31.0`.

For details, see [Environment Setup](#2.1).

**Sources:** [troubleshooting.md:56-65]()

---

