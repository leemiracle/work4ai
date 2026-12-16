<!-- source: DeepWiki mcp.deepwiki.com · repo unslothai/unsloth · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/install-blocked-windows.yml](.github/ISSUE_TEMPLATE/install-blocked-windows.yml)
- [install.ps1](install.ps1)
- [install.sh](install.sh)
- [studio/backend/tests/test_torchao_select.py](studio/backend/tests/test_torchao_select.py)
- [studio/install_llama_prebuilt.py](studio/install_llama_prebuilt.py)
- [studio/install_python_stack.py](studio/install_python_stack.py)
- [studio/setup.ps1](studio/setup.ps1)
- [studio/setup.sh](studio/setup.sh)
- [tests/python/test_amd_extras_contract.py](tests/python/test_amd_extras_contract.py)
- [tests/python/test_cross_platform_parity.py](tests/python/test_cross_platform_parity.py)
- [tests/python/test_install_python_stack.py](tests/python/test_install_python_stack.py)
- [tests/python/test_torchcodec_torch_compat.py](tests/python/test_torchcodec_torch_compat.py)
- [tests/security/test_windows_blocked_issue_form.py](tests/security/test_windows_blocked_issue_form.py)
- [tests/sh/test_get_torch_index_url.sh](tests/sh/test_get_torch_index_url.sh)
- [tests/studio/install/smoke_test_llama_prebuilt.py](tests/studio/install/smoke_test_llama_prebuilt.py)
- [tests/studio/install/test_cuda_repair.py](tests/studio/install/test_cuda_repair.py)
- [tests/studio/install/test_install_llama_prebuilt_logic.py](tests/studio/install/test_install_llama_prebuilt_logic.py)
- [tests/studio/install/test_llama_pr_force_and_source.py](tests/studio/install/test_llama_pr_force_and_source.py)
- [tests/studio/install/test_pr4562_bugfixes.py](tests/studio/install/test_pr4562_bugfixes.py)
- [tests/studio/install/test_rocm_support.py](tests/studio/install/test_rocm_support.py)
- [tests/studio/install/test_selection_logic.py](tests/studio/install/test_selection_logic.py)
- [tests/studio/install/test_windows_torch_flavor_invariant.py](tests/studio/install/test_windows_torch_flavor_invariant.py)
- [tests/studio/test_xpu_triton_swap.py](tests/studio/test_xpu_triton_swap.py)

</details>



This page provides a high-level overview of setting up and using Unsloth, guiding users through installation pathways and initial usage for both the core library and the Studio/CLI tools. Detailed step-by-step instructions, dependency handling, and advanced configurations are covered in the respective child pages.

Sources: [install.sh:1-82](), [install.ps1:1-15]()

---

## Installation and Dependencies

Unsloth offers automated setup scripts (`install.sh` and `install.ps1`) and specialized setup routines (`studio/setup.sh` and `studio/setup.ps1`) that orchestrate `uv` virtual environments, probe hardware accelerators (CUDA, ROCm, XPU, MLX), and fetch prebuilt binaries for `llama.cpp`, `sd.cpp`, and Whisper [install.sh:54-82](), [install.ps1:108-115](), [studio/setup.ps1:137-142](), [studio/setup.sh:45-54]().

The installation pipeline leverages `studio/install_python_stack.py` to handle torch variants, torchao specs, and platform-specific wheel requirements [studio/install_python_stack.py:56-72](), while `studio/install_llama_prebuilt.py` manages native backend binaries [studio/install_llama_prebuilt.py:74-85]().

### Installation Architecture

```mermaid
graph TD
    User["User"] -->|sh install.sh / irm install.ps1| Script["install.sh / install.ps1"]
    Script --> Venv["uv Virtual Environment"]
    Venv --> PythonStack["install_python_stack.py"]
    Venv --> LlamaPrebuilt["install_llama_prebuilt.py"]
    PythonStack --> Accelerator["Accelerator Detection (CUDA/ROCm/XPU/MLX)"]
    LlamaPrebuilt --> Binaries["Prebuilt llama.cpp / sd.cpp Binaries"]
```
Sources: [install.sh:54-82](), [install.ps1:108-115](), [studio/install_python_stack.py:56-72](), [studio/install_llama_prebuilt.py:74-85]()

For comprehensive setup procedures, manual configuration, and troubleshooting, see [Installation and Dependencies](#2.1).

---

## Quick Start: Core Library

The core library provides high-performance patching and model loading utilities via `FastLanguageModel` and `FastVisionModel`. These classes automatically apply memory-efficient optimizations, custom Triton kernels, and LoRA adapter setups upon loading.

```python
from unsloth import FastLanguageModel

model, tokenizer = FastLanguageModel.from_pretrained(
    model_name = "unsloth/llama-3-8b-bnb-4bit",
    max_seq_length = 2048,
    load_in_4bit = True,
)
```

### Core Library Execution Flow

```mermaid
graph TD
    NL["User Script"] --> FLM["FastLanguageModel.from_pretrained [unsloth/models/loader.py]"]
    FLM --> Patch["Apply Triton & LoRA Patches [unsloth/models/_utils.py]"]
    Patch --> Model["Optimized Model Instance"]
```
Sources: [unsloth/models/loader.py:1-120](), [unsloth/models/_utils.py:1-182]()

For complete training and inference examples using the core library, see [Quick Start: Core Library](#2.2).

---

## Quick Start: Studio and CLI

Unsloth Studio provides an integrated web UI and a rich set of CLI commands to manage training, inference, and model export workflows without writing custom python scripts. Launching the interface or triggering jobs is handled by command-line entry points [studio/backend/run.py:1-126]().

```bash
unsloth studio
```

### Studio and CLI Interaction Architecture

```mermaid
graph TD
    subgraph "Natural Language Space"
        UILaunch["Launch Web UI"]
        CLIExec["CLI Training/Inference"]
    end

    subgraph "Code Entity Space"
        CLIApp["unsloth_cli [unsloth_cli/__init__.py]"]
        StudioRun["studio.backend.run [studio/backend/run.py]"]
        SubprocessWorker["Subprocess Worker Pattern"]
    end

    UILaunch --> CLIApp
    CLIExec --> CLIApp
    CLIApp --> StudioRun
    StudioRun --> SubprocessWorker
```
Sources: [studio/backend/run.py:1-126](), [unsloth_cli/__init__.py:1-50]()

For details on CLI commands, backend orchestration, and the web UI workflow, see [Quick Start: Studio and CLI](#2.3).

---

## Next Steps

- For deep dives into setup scripts and dependency resolution, see [Installation and Dependencies](#2.1).
- To explore code samples for training and inference with core models, see [Quick Start: Core Library](#2.2).
- For launching the Studio UI and executing CLI tasks, see [Quick Start: Studio and CLI](#2.3).

Sources: [install.sh:1-162](), [install.ps1:1-133](), [studio/install_python_stack.py:1-187]()

---

