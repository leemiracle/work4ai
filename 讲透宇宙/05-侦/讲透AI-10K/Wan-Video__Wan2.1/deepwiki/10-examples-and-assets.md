<!-- source: DeepWiki mcp.deepwiki.com · repo Wan-Video/Wan2.1 · page 10 Examples and Assets · fetched 2026-11-19 -->

# Examples and Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/girl.png](examples/girl.png)
- [examples/snake.png](examples/snake.png)
- [tests/test.sh](tests/test.sh)

</details>



This document provides comprehensive examples of using the Wan2.1 video generation system and describes the organization of test assets, sample data, and validation resources. It covers test scenarios, example configurations, and asset management patterns used throughout the system.

For detailed usage instructions, see [Command Line Interface](#3). For web interface examples, see [Gradio Web Interfaces](#5.1). For model-specific configuration details, see [Configuration System](#9.1).

## Test Scenarios and Usage Examples

The system includes comprehensive test scenarios that demonstrate various model configurations and usage patterns. These examples serve as both validation tools and practical usage references.

### Test Execution Framework

The primary test framework is organized around the `test.sh` script, which provides systematic testing of all model variants and deployment configurations.

```mermaid
graph TD
    TEST_SCRIPT["test.sh"] --> MODEL_DIR["Model Directory Parameter"]
    TEST_SCRIPT --> GPUS["GPU Count Parameter"]
    
    TEST_SCRIPT --> T2V_1_3B["t2v_1_3B()"]
    TEST_SCRIPT --> T2V_14B["t2v_14B()"]
    TEST_SCRIPT --> T2I_14B["t2i_14B()"]
    TEST_SCRIPT --> I2V_14B_480P["i2v_14B_480p()"]
    TEST_SCRIPT --> I2V_14B_720P["i2v_14B_720p()"]
    TEST_SCRIPT --> VACE_1_3B["vace_1_3B()"]
    
    T2V_1_3B --> GENERATE_PY["generate.py"]
    T2V_14B --> GENERATE_PY
    T2I_14B --> GENERATE_PY
    I2V_14B_480P --> GENERATE_PY
    I2V_14B_720P --> GENERATE_PY
    VACE_1_3B --> GENERATE_PY
    
    GENERATE_PY --> SINGLE_GPU["Single GPU Mode"]
    GENERATE_PY --> MULTI_GPU["Multi GPU Mode (torchrun)"]
    
    MULTI_GPU --> FSDP_CONFIG["--dit_fsdp --t5_fsdp"]
    MULTI_GPU --> ULYSSES_CONFIG["--ulysses_size"]
    
    T2V_1_3B --> PROMPT_EXTEND["Prompt Extension Tests"]
    I2V_14B_480P --> PROMPT_EXTEND
    
    PROMPT_EXTEND --> LOCAL_QWEN["Local Qwen Models"]
    PROMPT_EXTEND --> DASHSCOPE["DashScope API"]
```

**Sources:** [tests/test.sh:1-121]()

### Model Configuration Examples

The test suite demonstrates various model configurations and their corresponding asset requirements.

| Model Task | Checkpoint Directory | Resolution | GPU Requirements | Special Features |
|------------|---------------------|------------|------------------|------------------|
| `t2v-1.3B` | `Wan2.1-T2V-1.3B` | 480×832, 832×480 | 1+ GPUs | Prompt extension support |
| `t2v-14B` | `Wan2.1-T2V-14B` | 480×832, 832×480 | 1+ GPUs | Large model variant |
| `t2i-14B` | `Wan2.1-T2V-14B` | 480×832, 832×480 | 1+ GPUs | Uses T2V checkpoint |
| `i2v-14B` | `Wan2.1-I2V-14B-480P` | 832×480 | 1+ GPUs | 480p video generation |
| `i2v-14B` | `Wan2.1-I2V-14B-720P` | 720×1280 | 1+ GPUs | 720p video generation |
| `vace-1.3B` | `VACE-Wan2.1-1.3B-Preview` | 480×832 | Multi-GPU only | Video editing model |

**Sources:** [tests/test.sh:19-121]()

## Asset Organization Structure

The system follows a structured approach to organizing model assets, test data, and configuration files.

```mermaid
graph TB
    subgraph "Model Assets"
        MODEL_DIR["Model Directory Root"]
        MODEL_DIR --> T2V_1_3B_DIR["Wan2.1-T2V-1.3B/"]
        MODEL_DIR --> T2V_14B_DIR["Wan2.1-T2V-14B/"]
        MODEL_DIR --> I2V_14B_480P_DIR["Wan2.1-I2V-14B-480P/"]
        MODEL_DIR --> I2V_14B_720P_DIR["Wan2.1-I2V-14B-720P/"]
        MODEL_DIR --> VACE_1_3B_DIR["VACE-Wan2.1-1.3B-Preview/"]
    end
    
    subgraph "Test Framework"
        TEST_SH["test.sh"]
        GENERATE_PY["generate.py"]
        REPO_ROOT["Repository Root"]
        SCRIPT_DIR["tests/ Directory"]
    end
    
    subgraph "Configuration Parameters"
        CKPT_DIR["--ckpt_dir"]
        TASK_TYPE["--task"]
        SIZE_PARAM["--size"]
        FSDP_FLAGS["--dit_fsdp --t5_fsdp"]
        ULYSSES_PARAM["--ulysses_size"]
    end
    
    TEST_SH --> REPO_ROOT
    SCRIPT_DIR --> REPO_ROOT
    GENERATE_PY --> CKPT_DIR
    GENERATE_PY --> TASK_TYPE
    GENERATE_PY --> SIZE_PARAM
    
    CKPT_DIR --> T2V_1_3B_DIR
    CKPT_DIR --> T2V_14B_DIR
    CKPT_DIR --> I2V_14B_480P_DIR
    CKPT_DIR --> I2V_14B_720P_DIR
    CKPT_DIR --> VACE_1_3B_DIR
```

**Sources:** [tests/test.sh:12-14](), [tests/test.sh:20-110]()

## Example Usage Patterns

### Single GPU Configuration Examples

The system provides standard single GPU usage patterns for each model variant:

```bash
# Text-to-Video 1.3B model
python generate.py --task t2v-1.3B --size 480*832 --ckpt_dir $T2V_1_3B_CKPT_DIR

# Text-to-Video 14B model  
python generate.py --task t2v-14B --size 480*832 --ckpt_dir $T2V_14B_CKPT_DIR

# Text-to-Image 14B model
python generate.py --task t2i-14B --size 480*832 --ckpt_dir $T2V_14B_CKPT_DIR

# Image-to-Video 14B 480p model
python generate.py --task i2v-14B --size 832*480 --ckpt_dir $I2V_14B_CKPT_DIR
```

**Sources:** [tests/test.sh:24](), [tests/test.sh:46](), [tests/test.sh:63](), [tests/test.sh:78]()

### Multi-GPU Configuration Examples

Multi-GPU deployments use `torchrun` with FSDP and Ulysses parallelism:

```bash
# Multi-GPU Text-to-Video with FSDP
torchrun --nproc_per_node=$GPUS generate.py --task t2v-1.3B --ckpt_dir $T2V_1_3B_CKPT_DIR --size 832*480 --dit_fsdp --t5_fsdp --ulysses_size $GPUS

# Multi-GPU Image-to-Video with distributed processing
torchrun --nproc_per_node=$GPUS generate.py --task i2v-14B --ckpt_dir $I2V_14B_CKPT_DIR --size 832*480 --dit_fsdp --t5_fsdp --ulysses_size $GPUS

# VACE model (multi-GPU only)
torchrun --nproc_per_node=$GPUS generate.py --ulysses_size $GPUS --task vace-1.3B --size 480*832 --ckpt_dir $VACE_1_3B_CKPT_DIR
```

**Sources:** [tests/test.sh:28](), [tests/test.sh:82](), [tests/test.sh:110]()

### Prompt Extension Examples

The system supports prompt enhancement through local Qwen models and DashScope API:

```bash
# Local Qwen model prompt extension
torchrun --nproc_per_node=$GPUS generate.py --task t2v-1.3B --ckpt_dir $T2V_1_3B_CKPT_DIR --size 832*480 --dit_fsdp --t5_fsdp --ulysses_size $GPUS --use_prompt_extend --prompt_extend_model "Qwen/Qwen2.5-3B-Instruct" --prompt_extend_target_lang "en"

# DashScope API prompt extension (requires DASH_API_KEY)
torchrun --nproc_per_node=$GPUS generate.py --task t2v-1.3B --ckpt_dir $T2V_1_3B_CKPT_DIR --size 832*480 --dit_fsdp --t5_fsdp --ulysses_size $GPUS --use_prompt_extend --prompt_extend_method "dashscope"

# Vision-language model for I2V prompt extension
torchrun --nproc_per_node=$GPUS generate.py --task i2v-14B --ckpt_dir $I2V_14B_CKPT_DIR --size 832*480 --dit_fsdp --t5_fsdp --ulysses_size $GPUS --use_prompt_extend --prompt_extend_model "Qwen/Qwen2.5-VL-3B-Instruct" --prompt_extend_target_lang "en"
```

**Sources:** [tests/test.sh:31](), [tests/test.sh:35](), [tests/test.sh:85]()

## Environment and Asset Requirements

### Environment Variable Configuration

The test framework checks for specific environment variables and adapts behavior accordingly:

| Environment Variable | Purpose | Usage |
|---------------------|---------|-------|
| `DASH_API_KEY` | DashScope API authentication | Required for DashScope prompt extension |
| `MODEL_DIR` | Base directory for model checkpoints | Passed as script parameter |
| `GPUS` | Number of GPUs for distributed processing | Passed as script parameter |

**Sources:** [tests/test.sh:4-10](), [tests/test.sh:33-38]()

### Test Execution Flow

```mermaid
graph LR
    START["test.sh execution"] --> PARAM_CHECK["Parameter validation"]
    PARAM_CHECK --> ENV_SETUP["Environment setup"]
    ENV_SETUP --> REPO_ROOT_CD["Change to repo root"]
    
    REPO_ROOT_CD --> T2I_TEST["t2i_14B()"]
    T2I_TEST --> T2V_1_3B_TEST["t2v_1_3B()"]
    T2V_1_3B_TEST --> T2V_14B_TEST["t2v_14B()"]
    T2V_14B_TEST --> I2V_480P_TEST["i2v_14B_480p()"]
    I2V_480P_TEST --> I2V_720P_TEST["i2v_14B_720p()"]
    I2V_720P_TEST --> VACE_TEST["vace_1_3B()"]
    
    T2V_1_3B_TEST --> DASH_CHECK["DASH_API_KEY check"]
    I2V_480P_TEST --> DASH_CHECK
    DASH_CHECK --> DASHSCOPE_TEST["DashScope tests"]
    DASH_CHECK --> SKIP_DASHSCOPE["Skip DashScope tests"]
    
    subgraph "Test Types"
        SINGLE_GPU_TEST["Single GPU tests"]
        MULTI_GPU_TEST["Multi GPU tests"]
        PROMPT_EXTEND_TEST["Prompt extension tests"]
    end
    
    T2I_TEST --> SINGLE_GPU_TEST
    T2I_TEST --> MULTI_GPU_TEST
    T2V_1_3B_TEST --> PROMPT_EXTEND_TEST
```

**Sources:** [tests/test.sh:115-121](), [tests/test.sh:33-38](), [tests/test.sh:87-92]()

## Validation and Testing Assets

### Model Checkpoint Requirements

Each model variant requires specific checkpoint directories with consistent naming conventions:

- **T2V Models**: Use `Wan2.1-T2V-{size}` naming pattern
- **I2V Models**: Include resolution specification (`480P`, `720P`)  
- **VACE Models**: Use preview designation (`VACE-Wan2.1-1.3B-Preview`)

### Resolution and Size Specifications

The system supports various resolution configurations optimized for different use cases:

| Resolution | Aspect Ratio | Use Case | Supported Models |
|------------|-------------|----------|------------------|
| 480×832 | 9:16 Portrait | Mobile/vertical video | T2V-1.3B, T2V-14B, T2I-14B, VACE-1.3B |
| 832×480 | 16:9 Landscape | Standard video | T2V-1.3B, T2V-14B, T2I-14B, I2V-14B-480P |
| 720×1280 | 9:16 HD Portrait | High-definition mobile | I2V-14B-720P |

**Sources:** [tests/test.sh:24](), [tests/test.sh:28](), [tests/test.sh:101](), [tests/test.sh:105]()

### Distributed Processing Configuration

The test framework validates distributed processing capabilities across different GPU configurations:

- **FSDP Configuration**: `--dit_fsdp --t5_fsdp` for parameter sharding
- **Ulysses Parallelism**: `--ulysses_size` matching GPU count
- **Torchrun Integration**: Automatic process distribution management

**Sources:** [tests/test.sh:28](), [tests/test.sh:50](), [tests/test.sh:67](), [tests/test.sh:82]()

---

