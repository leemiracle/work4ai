<!-- source: DeepWiki mcp.deepwiki.com · repo meta-pytorch/torchtune · page 2 Getting Started · fetched 2026-11-28 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/api_ref_models.rst](docs/source/api_ref_models.rst)
- [docs/source/deep_dives/configs.rst](docs/source/deep_dives/configs.rst)
- [docs/source/deep_dives/recipe_deepdive.rst](docs/source/deep_dives/recipe_deepdive.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/install.rst](docs/source/install.rst)
- [docs/source/overview.rst](docs/source/overview.rst)
- [docs/source/tune_cli.rst](docs/source/tune_cli.rst)
- [docs/source/tutorials/chat.rst](docs/source/tutorials/chat.rst)
- [docs/source/tutorials/first_finetune_tutorial.rst](docs/source/tutorials/first_finetune_tutorial.rst)
- [docs/source/tutorials/lora_finetune.rst](docs/source/tutorials/lora_finetune.rst)
- [docs/source/tutorials/qat_finetune.rst](docs/source/tutorials/qat_finetune.rst)
- [tests/torchtune/_cli/__init__.py](tests/torchtune/_cli/__init__.py)
- [tests/torchtune/_cli/test_cp.py](tests/torchtune/_cli/test_cp.py)
- [tests/torchtune/_cli/test_download.py](tests/torchtune/_cli/test_download.py)
- [tests/torchtune/_cli/test_ls.py](tests/torchtune/_cli/test_ls.py)
- [tests/torchtune/_cli/test_tune.py](tests/torchtune/_cli/test_tune.py)
- [torchtune/_cli/__init__.py](torchtune/_cli/__init__.py)
- [torchtune/_cli/cp.py](torchtune/_cli/cp.py)
- [torchtune/_cli/download.py](torchtune/_cli/download.py)
- [torchtune/_cli/ls.py](torchtune/_cli/ls.py)
- [torchtune/_recipe_registry.py](torchtune/_recipe_registry.py)

</details>



**Purpose and Scope**: This page provides installation instructions, introduces the torchtune CLI, and walks you through your first fine-tuning job. It covers the essential commands `tune download`, `tune ls`, `tune cp`, `tune run`, and `tune validate` used to manage the fine-tuning lifecycle.

---

## Installation

torchtune requires PyTorch (>=2.4.0), along with `torchvision` (for multimodal models) and `torchao` (for quantization). Install these dependencies first, then install torchtune.

### Install Stable Version

```bash
# Install stable version of PyTorch libraries using pip
pip install torch torchvision torchao

# Install torchtune via PyPI
pip install torchtune
```

**Sources**: [docs/source/install.rst:11-33](), [README.md:180-192]()

### Install Nightly Version

For the latest features, use nightly builds. Note that `torchtune` nightlies are built every evening with the latest commits to the `main` branch.

```bash
# Install PyTorch nightlies (adjust index-url for your hardware: cpu/cu118/cu124/cu126/xpu/rocm)
pip install --pre torch torchvision torchao --index-url https://download.pytorch.org/whl/nightly/cu126

# Install torchtune nightly
pip install --pre torchtune --extra-index-url https://download.pytorch.org/whl/nightly/cpu --no-cache-dir
```

**Sources**: [docs/source/install.rst:21-22](), [docs/source/install.rst:73-81]()

### Install from Source

For contributors or developers needing the latest unreleased features:

```bash
git clone https://github.com/pytorch/torchtune.git
cd torchtune
pip install -e .

# Or for a developer installation with extra testing dependencies
pip install -e ".[dev]"
```

**Sources**: [docs/source/install.rst:56-69]()

---

## CLI Basics

The `tune` CLI is the primary entry point for interacting with torchtune. It is automatically available after installation [docs/source/install.rst:35-40]().

### Command Structure

```mermaid
graph TD
    subgraph "tune CLI [torchtune/_cli/subcommand.py]"
        TUNE["tune"] --> DOWNLOAD["download [torchtune/_cli/download.py]"]
        TUNE --> LS["ls [torchtune/_cli/ls.py]"]
        TUNE --> CP["cp [torchtune/_cli/cp.py]"]
        TUNE --> RUN["run [torchtune/_cli/run.py]"]
        TUNE --> VALIDATE["validate [torchtune/_cli/validate.py]"]
    end
```
**Sources**: [docs/source/tune_cli.rst:19-31](), [torchtune/_cli/download.py:29-30]()

### 1. `tune download`
Downloads model weights and tokenizers from Hugging Face Hub or Kaggle Model Hub.

**Example**:
```bash
# Download Llama-3.2-1B from Hugging Face (requires token for gated models)
tune download meta-llama/Llama-3.2-1B-Instruct --hf-token <HF_TOKEN>
```

**Key Arguments**:
* `--output-dir`: Directory to save weights (defaults to `/tmp/<model_name>`) [torchtune/_cli/download.py:84-89]().
* `--source`: Either `huggingface` (default) or `kaggle` [torchtune/_cli/download.py:105-111]().
* `--ignore-patterns`: Filter files to avoid downloading duplicates (e.g., `*.safetensors`) [torchtune/_cli/download.py:98-103]().

**Sources**: [docs/source/tune_cli.rst:42-61](), [torchtune/_cli/download.py:43-65]()

### 2. `tune ls`
Lists all built-in recipes and their associated YAML configs registered in the library.

**Example**:
```bash
tune ls
```
This lists recipes like `full_finetune_single_device` and `lora_finetune_distributed` alongside their compatible configs (e.g., `llama3/8B_full`) [docs/source/tune_cli.rst:128-140]().

**Sources**: [torchtune/_recipe_registry.py:24-130](), [docs/source/tune_cli.rst:120-125]()

### 3. `tune cp`
Copies a built-in recipe script or configuration file to your local directory for modification.

**Example**:
```bash
# Copy a LoRA config for Llama3
tune cp llama3/8B_lora_single_device ./my_config.yaml
```

**Sources**: [docs/source/tune_cli.rst:144-160](), [torchtune/_cli/cp.py:25-26]()

### 4. `tune run`
Executes a training recipe. It acts as a wrapper around `torchrun` for distributed jobs [docs/source/tune_cli.rst:166-168]().

**Example**:
```bash
# Single GPU run
tune run lora_finetune_single_device --config llama3/8B_lora_single_device

# Multi-GPU run (2 GPUs)
tune run --nproc_per_node 2 full_finetune_distributed --config llama3/8B_full
```

**Sources**: [docs/source/tune_cli.rst:171-177](), [README.md:48-49]()

### 5. `tune validate`
Verifies that a configuration file is well-formed and that all specified components can be instantiated properly.

**Example**:
```bash
tune validate ./my_config.yaml
```

**Sources**: [docs/source/deep_dives/configs.rst:155-165]()

---

## First Fine-Tuning Example

This example demonstrates fine-tuning **Llama3.2-3B** using LoRA on a single device.

### Data Flow Diagram

The following diagram maps the natural language steps to the internal code entities and CLI commands.

```mermaid
graph LR
    subgraph "Natural Language Space"
        STEP1["1. Download Weights"]
        STEP2["2. Customize Config"]
        STEP3["3. Execute Training"]
    end

    subgraph "Code Entity Space"
        DL_CMD["tune download"]
        CP_CMD["tune cp"]
        RUN_CMD["tune run"]
        
        CONFIG["YAML Config"]
        RECIPE["Recipe Class<br/>(e.g. LoRAFinetuneRecipeSingleDevice)"]
        COMP["_component_ Pattern"]
    end

    STEP1 -.-> DL_CMD
    STEP2 -.-> CP_CMD
    STEP3 -.-> RUN_CMD

    DL_CMD --> WEIGHTS["Checkpoints<br/>(HF/Meta Format)"]
    CP_CMD --> CONFIG
    RUN_CMD --> RECIPE
    CONFIG -- "Parsed by" --> COMP
    COMP -- "Instantiates" --> RECIPE
    WEIGHTS -- "Loaded by" --> RECIPE
```
**Sources**: [docs/source/overview.rst:40-50](), [docs/source/deep_dives/configs.rst:27-32](), [torchtune/_recipe_registry.py:45-46]()

### Step-by-Step Workflow

1.  **Download Model**:
    ```bash
    tune download meta-llama/Llama-3.2-3B-Instruct --hf-token <HF_TOKEN>
    ```
    *Note: Access must be granted on Hugging Face for Llama models [docs/source/api_ref_models.rst:72-78]().*

2.  **Get Local Config**:
    ```bash
    tune cp llama3_2/3B_lora_single_device ./custom_lora.yaml
    ```

3.  **Run Training**:
    Update the `checkpointer` paths in `custom_lora.yaml` to point to your downloaded weights, then run:
    ```bash
    tune run lora_finetune_single_device --config ./custom_lora.yaml
    ```

**Sources**: [README.md:20-21](), [docs/source/tutorials/first_finetune_tutorial.rst:31-36](), [docs/source/tune_cli.rst:173-174]()

---

## Configuration System Basics

torchtune uses YAML files to configure everything from model architecture to optimizer hyperparameters. The system relies on the `_component_` pattern to map config keys to Python functions or classes [docs/source/deep_dives/configs.rst:52-57]().

### The `_component_` Pattern

When a config contains a `_component_` key, `torchtune.config.instantiate` uses the dotpath to import and initialize the object.

| Config Key | Code Entity (Dotpath) | Purpose |
| :--- | :--- | :--- |
| `model` | `torchtune.models.llama3_2.lora_llama3_2_3b` | Builder function for the model [torchtune/_recipe_registry.py:238]() |
| `tokenizer` | `torchtune.models.llama3.llama3_tokenizer` | Builder for the Llama3 tokenizer [docs/source/api_ref_models.rst:174]() |
| `dataset` | `torchtune.datasets.alpaca_dataset` | Builder for the SFT dataset [docs/source/deep_dives/configs.rst:58-59]() |

**Sources**: [docs/source/deep_dives/configs.rst:50-81](), [torchtune/_recipe_registry.py:235-241]()

### CLI Overrides

You can override any value in the YAML file directly from the command line using dot-notation.

```bash
tune run lora_finetune_single_device \
    --config llama3_2/3B_lora_single_device \
    epochs=3 \
    batch_size=4 \
    optimizer.lr=2e-5
```

**Sources**: [docs/source/deep_dives/configs.rst:27-32](), [docs/source/tune_cli.rst:173-174]()

---

