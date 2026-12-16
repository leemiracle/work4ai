<!-- source: DeepWiki mcp.deepwiki.com · repo Wan-Video/Wan2.1 · page 11 Development Tools · fetched 2026-11-19 -->

# Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.style.yapf](.style.yapf)
- [Makefile](Makefile)
- [tests/test.sh](tests/test.sh)

</details>



This page documents the development tools, testing framework, and code formatting utilities available in the Wan2.1 codebase. These tools support code quality assurance, automated testing across different model configurations, and consistent code formatting standards.

For information about the main CLI interface that these tools test, see [Command Line Interface](#3). For configuration details of the models being tested, see [Configuration System](#9.1).

## Code Formatting Tools

The codebase uses automated code formatting tools to maintain consistent code style across the project. The formatting configuration is managed through `yapf` (Yet Another Python Formatter) and `isort` for import organization.

### YAPF Configuration

The primary code formatter is configured via [.style.yapf:1-393](), which defines comprehensive formatting rules including:

- **Column limit**: 80 characters [.style.yapf:81]()
- **Indentation**: 4 spaces [.style.yapf:173]()
- **Dictionary formatting**: Each entry on separate line [.style.yapf:120]()
- **Bracket alignment**: Specific rules for closing brackets [.style.yapf:97-113]()
- **Continuation alignment**: Space-based alignment [.style.yapf:92]()

### Make-based Formatting

The formatting workflow is automated through a `Makefile` target:

```bash
make format
```

This command executes [Makefile:4-5]():
- `isort` for import sorting on `generate.py`, `gradio/`, and `wan/` directories
- `yapf` for code formatting with recursive application

**Sources**: [Makefile:1-6](), [.style.yapf:1-393]()

## Testing Framework

The testing framework provides comprehensive validation of all model variants across different GPU configurations and feature combinations.

### Test Script Architecture

```mermaid
graph TD
    subgraph "Test Script Entry"
        TESTSH["test.sh"]
        ARGS["Command Args<br/>(model_dir, gpu_count)"]
    end
    
    subgraph "Test Functions"
        T2V1_3B["t2v_1_3B()"]
        T2V14B["t2v_14B()"]
        T2I14B["t2i_14B()"]
        I2V480P["i2v_14B_480p()"]
        I2V720P["i2v_14B_720p()"]
        VACE1_3B["vace_1_3B()"]
    end
    
    subgraph "Test Scenarios"
        SINGLE_GPU["Single GPU Tests"]
        MULTI_GPU["Multi-GPU Tests"]
        PROMPT_LOCAL["Local Qwen Prompt Extension"]
        PROMPT_DASH["DashScope Prompt Extension"]
    end
    
    subgraph "Target CLI"
        GENERATE["generate.py"]
        TORCHRUN["torchrun launcher"]
    end
    
    TESTSH --> ARGS
    ARGS --> T2V1_3B
    ARGS --> T2V14B
    ARGS --> T2I14B
    ARGS --> I2V480P
    ARGS --> I2V720P
    ARGS --> VACE1_3B
    
    T2V1_3B --> SINGLE_GPU
    T2V1_3B --> MULTI_GPU
    T2V1_3B --> PROMPT_LOCAL
    T2V1_3B --> PROMPT_DASH
    
    T2V14B --> SINGLE_GPU
    T2V14B --> MULTI_GPU
    T2V14B --> PROMPT_LOCAL
    
    T2I14B --> SINGLE_GPU
    T2I14B --> MULTI_GPU
    T2I14B --> PROMPT_LOCAL
    
    I2V480P --> SINGLE_GPU
    I2V480P --> MULTI_GPU
    I2V480P --> PROMPT_LOCAL
    I2V480P --> PROMPT_DASH
    
    I2V720P --> SINGLE_GPU
    I2V720P --> MULTI_GPU
    
    VACE1_3B --> MULTI_GPU
    
    SINGLE_GPU --> GENERATE
    MULTI_GPU --> TORCHRUN
    PROMPT_LOCAL --> TORCHRUN
    PROMPT_DASH --> TORCHRUN
```

**Sources**: [tests/test.sh:1-121]()

### Model Test Configuration

The test framework validates the following model configurations:

| Model Type | Function | Checkpoint Directory | Test Scenarios |
|------------|----------|---------------------|-----------------|
| T2V 1.3B | `t2v_1_3B()` | `Wan2.1-T2V-1.3B` | Single GPU, Multi-GPU, Local Qwen, DashScope |
| T2V 14B | `t2v_14B()` | `Wan2.1-T2V-14B` | Single GPU, Multi-GPU, Local Qwen |
| T2I 14B | `t2i_14B()` | `Wan2.1-T2V-14B` | Single GPU, Multi-GPU, Local Qwen |
| I2V 14B 480P | `i2v_14B_480p()` | `Wan2.1-I2V-14B-480P` | Single GPU, Multi-GPU, Local Qwen, DashScope |
| I2V 14B 720P | `i2v_14B_720p()` | `Wan2.1-I2V-14B-720P` | Single GPU, Multi-GPU |
| VACE 1.3B | `vace_1_3B()` | `VACE-Wan2.1-1.3B-Preview` | Multi-GPU only |

### Test Execution Patterns

#### Single GPU Tests
Single GPU tests use direct Python execution [tests/test.sh:24]():
```bash
python ./generate.py --task t2v-1.3B --size 480*832 --ckpt_dir $T2V_1_3B_CKPT_DIR
```

#### Multi-GPU Tests
Multi-GPU tests use `torchrun` with distributed configuration [tests/test.sh:28]():
```bash
torchrun --nproc_per_node=$GPUS ./generate.py --task t2v-1.3B --ckpt_dir $T2V_1_3B_CKPT_DIR --size 832*480 --dit_fsdp --t5_fsdp --ulysses_size $GPUS
```

#### Prompt Extension Tests
Tests validate both local Qwen models and DashScope API integration [tests/test.sh:31]():
```bash
torchrun --nproc_per_node=$GPUS ./generate.py --task t2v-1.3B --ckpt_dir $T2V_1_3B_CKPT_DIR --size 832*480 --dit_fsdp --t5_fsdp --ulysses_size $GPUS --use_prompt_extend --prompt_extend_model "Qwen/Qwen2.5-3B-Instruct" --prompt_extend_target_lang "en"
```

**Sources**: [tests/test.sh:19-121]()

## Development Workflow

### Test Execution Flow

```mermaid
graph TB
    subgraph "Test Initialization"
        SCRIPT_START["test.sh execution"]
        ARGS_VALIDATE["Validate arguments<br/>(model_dir, gpu_count)"]
        REPO_SETUP["Set REPO_ROOT<br/>cd to repository"]
    end
    
    subgraph "Environment Setup"
        MODEL_DIR["MODEL_DIR resolution"]
        PY_FILE["PY_FILE=./generate.py"]
        GPU_COUNT["GPUS parameter"]
    end
    
    subgraph "Test Execution Sequence"
        T2I_EXEC["t2i_14B execution"]
        T2V1_3B_EXEC["t2v_1_3B execution"]
        T2V14B_EXEC["t2v_14B execution"]
        I2V480P_EXEC["i2v_14B_480p execution"]
        I2V720P_EXEC["i2v_14B_720p execution"]
        VACE_EXEC["vace_1_3B execution"]
    end
    
    subgraph "Test Scenarios per Model"
        SINGLE_TEST["Single GPU test"]
        MULTI_TEST["Multi-GPU test"]
        LOCAL_QWEN["Local Qwen test"]
        DASH_TEST["DashScope test<br/>(if DASH_API_KEY set)"]
    end
    
    SCRIPT_START --> ARGS_VALIDATE
    ARGS_VALIDATE --> REPO_SETUP
    REPO_SETUP --> MODEL_DIR
    MODEL_DIR --> PY_FILE
    PY_FILE --> GPU_COUNT
    
    GPU_COUNT --> T2I_EXEC
    T2I_EXEC --> T2V1_3B_EXEC
    T2V1_3B_EXEC --> T2V14B_EXEC
    T2V14B_EXEC --> I2V480P_EXEC
    I2V480P_EXEC --> I2V720P_EXEC
    I2V720P_EXEC --> VACE_EXEC
    
    T2V1_3B_EXEC --> SINGLE_TEST
    T2V1_3B_EXEC --> MULTI_TEST
    T2V1_3B_EXEC --> LOCAL_QWEN
    T2V1_3B_EXEC --> DASH_TEST
```

### Test Parameter Configuration

The test framework uses consistent parameter patterns across models:

- **Size configurations**: `480*832`, `832*480`, `720*1280` [tests/test.sh:24,28,101]()
- **Distributed flags**: `--dit_fsdp`, `--t5_fsdp`, `--ulysses_size` [tests/test.sh:28]()
- **Prompt extension models**: `Qwen/Qwen2.5-3B-Instruct`, `Qwen/Qwen2.5-VL-3B-Instruct` [tests/test.sh:31,85]()
- **Environment variables**: `DASH_API_KEY` for DashScope tests [tests/test.sh:33]()

### Checkpoint Directory Structure

The test framework expects model checkpoints in a standardized directory structure:

```
$MODEL_DIR/
├── Wan2.1-T2V-1.3B/
├── Wan2.1-T2V-14B/
├── Wan2.1-I2V-14B-480P/
├── Wan2.1-I2V-14B-720P/
└── VACE-Wan2.1-1.3B-Preview/
```

**Sources**: [tests/test.sh:4-121]()

## Usage Instructions

### Running Tests

Execute the test suite with:
```bash
./tests/test.sh <model_directory> <gpu_count>
```

Where:
- `<model_directory>`: Path to directory containing model checkpoints
- `<gpu_count>`: Number of GPUs to use for multi-GPU tests

### Running Code Formatting

Format the codebase with:
```bash
make format
```

This applies consistent formatting to all Python files in the project using the configured YAPF and isort settings.

**Sources**: [tests/test.sh:8-9](), [Makefile:3-5]()