<!-- source: DeepWiki mcp.deepwiki.com · repo yaof20/Flash-RL · page 5 Reference · fetched 2026-12-07 -->

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flash_rl/__init__.py](flash_rl/__init__.py)
- [flash_rl/commands.py](flash_rl/commands.py)

</details>



This page provides a complete technical reference for FlashRL developers and advanced users. It covers the core system architecture, initialization flow, and technical implementation details with direct references to code entities and file structures.

For specific configuration details, see [Environment Variables](#5.1), [Configuration File Format](#5.2), and [API Reference](#5.3).

## Technical System Overview

FlashRL implements a runtime patching system that intercepts vLLM operations to enable quantized model inference during RL training. The system operates through environment-controlled initialization and dynamic function replacement.

### Core Initialization Flow

```mermaid
flowchart TD
    IMPORT["`**__init__.py Import**`"]
    ENV_CHECK["`**FLASHRL_CONFIG Check**`"]
    VLLM_CHECK["`**check_vllm_installed()**`"]
    PATCH_PROCESS["`**patch_vllm_process_weights_after_loading()**`"]
    PATCH_LLM["`**patch_vllm_llm()**`"]
    TEST_RELOAD["`**patch_vllm_llm_test_reload()**`"]
    LMHEAD_PATCH["`**patch_vllm_lmhead_to_fp32()**`"]
    SKIP["`**Skip Patching**`"]
    
    IMPORT --> ENV_CHECK
    ENV_CHECK -->|"`FLASHRL_CONFIG exists`"| VLLM_CHECK
    ENV_CHECK -->|"`No FLASHRL_CONFIG`"| SKIP
    VLLM_CHECK -->|"`vLLM available`"| PATCH_PROCESS
    VLLM_CHECK -->|"`vLLM not found`"| SKIP
    PATCH_PROCESS --> PATCH_LLM
    PATCH_LLM --> TEST_RELOAD
    TEST_RELOAD -->|"`FLASHRL_TEST_RELOAD=1`"| LMHEAD_PATCH
    TEST_RELOAD -->|"`Standard mode`"| LMHEAD_PATCH
    LMHEAD_PATCH -->|"`FLASHRL_LMHEAD_FP32=1`"| END["`**Patching Complete**`"]
    LMHEAD_PATCH -->|"`Standard mode`"| END
```

Sources: [flash_rl/__init__.py:43-65]()

### Command-Line Interface Architecture

```mermaid
flowchart TD
    CLI_MAIN["`**run() function**`"]
    PARSER["`**ArgumentParser**`"]
    SUBPARSERS["`**SubParsers**`"]
    
    SETUP_CMD["`**setup_flashrl()**`"]
    PROFILE_CMD["`**profile_flashrl()**`"]
    CLEANUP_CMD["`**clean_up_flashrl()**`"]
    
    SETUP_RUNNER["`**setup_flashrl_runner()**`"]
    PROFILE_RUNNER["`**profile_runner()**`"]
    CLEANUP_RUNNER["`**cleanup_flashrl_runner()**`"]
    
    CONFIG_GEN["`**get_default_config()**`"]
    PROFILE_INT8["`**profiling_int8()**`"]
    PROFILE_FP8["`**profiling_fp8()**`"]
    
    CLI_MAIN --> PARSER
    PARSER --> SUBPARSERS
    SUBPARSERS --> SETUP_CMD
    SUBPARSERS --> PROFILE_CMD
    SUBPARSERS --> CLEANUP_CMD
    
    SETUP_CMD --> SETUP_RUNNER
    PROFILE_CMD --> PROFILE_RUNNER
    CLEANUP_CMD --> CLEANUP_RUNNER
    
    SETUP_RUNNER --> CONFIG_GEN
    PROFILE_RUNNER --> PROFILE_INT8
    PROFILE_RUNNER --> PROFILE_FP8
```

Sources: [flash_rl/commands.py:213-234]()

## Core Components Reference

### Environment Variable System

FlashRL uses a comprehensive environment variable system for runtime control:

| Variable | Purpose | Values | Code Reference |
|----------|---------|--------|----------------|
| `FLASHRL_CONFIG` | Main configuration control | `fp8`, `bf16`, or path to YAML file | [flash_rl/__init__.py:43]() |
| `FLASHRL_TEST_RELOAD` | Enable reload testing | `1` to enable | [flash_rl/__init__.py:55]() |
| `FLASHRL_LMHEAD_FP32` | Force FP32 output head | `1` to enable | [flash_rl/__init__.py:60]() |
| `FLASHRL_LOGGING_FILE` | Logging output file | File path | [flash_rl/__init__.py:5]() |
| `FLASHRL_LOGGING_LEVEL` | Logging level | `DEBUG`, `INFO`, `WARNING`, `ERROR` | [flash_rl/__init__.py:6]() |

Sources: [flash_rl/__init__.py:1-25](), [flash_rl/__init__.py:43-65]()

### Quantization Function Types

The system supports multiple quantization strategies through the `fn` parameter:

```mermaid
graph TD
    FN_TYPE["`**--fn Parameter**`"]
    
    FP8_VLLM["`**fp8_vllm**`"]
    FP8_CHANNEL["`**fp8_channel**`"]
    FP8_TENSOR["`**fp8_tensor**`"]
    FP8["`**fp8**`"]
    
    INT8["`**int8**`"]
    INT8_WO_PRUNE["`**int8_wo_prune**`"]
    INT8_PRUNE["`**int8_prune**`"]
    
    BF16["`**bf16**`"]
    
    FN_TYPE --> FP8_VLLM
    FN_TYPE --> FP8_CHANNEL
    FN_TYPE --> FP8_TENSOR
    FN_TYPE --> FP8
    FN_TYPE --> INT8
    FN_TYPE --> INT8_WO_PRUNE
    FN_TYPE --> INT8_PRUNE
    FN_TYPE --> BF16
    
    FP8 -.->|"`requires`"| PROFILE_FILE["`**Profile File**`"]
    FP8_CHANNEL -.->|"`requires`"| PROFILE_FILE
    FP8_TENSOR -.->|"`requires`"| PROFILE_FILE
    INT8 -.->|"`requires`"| PROFILE_FILE
    INT8_WO_PRUNE -.->|"`requires`"| PROFILE_FILE
    INT8_PRUNE -.->|"`requires`"| PROFILE_FILE
    
    FP8_VLLM -.->|"`uses native vLLM`"| NATIVE["`**Native Support**`"]
    BF16 -.->|"`uses native vLLM`"| NATIVE
```

Sources: [flash_rl/commands.py:35-37](), [flash_rl/commands.py:88-89]()

### Configuration Generation Process

```mermaid
sequenceDiagram
    participant CLI as "`**setup_flashrl_runner**`"
    participant CONFIG as "`**get_default_config**`"
    participant FS as "`**File System**`"
    participant ENV as "`**setup_flashrl_env**`"
    
    CLI->>CONFIG: "`**get_default_config(args.fn)**`"
    CONFIG->>CLI: "`**Default config dict**`"
    CLI->>CLI: "`**Apply args.model, args.profile**`"
    CLI->>CLI: "`**Parse args.columns**`"
    CLI->>FS: "`**Check args.config_output**`"
    FS->>CLI: "`**Existing config or new**`"
    CLI->>FS: "`**Write YAML config**`"
    CLI->>ENV: "`**setup_flashrl_env()**`"
    ENV->>FS: "`**Update usercustomize.py**`"
```

Sources: [flash_rl/commands.py:81-122]()

## Runtime Patching Architecture

### Function Patching Hierarchy

The system patches multiple vLLM components through a hierarchical approach:

```mermaid
graph TD
    INIT_PATCH["`**patch_vllm_llm()**`"]
    PROCESS_PATCH["`**patch_vllm_process_weights_after_loading()**`"]
    LOGPROB_PATCH["`**patch_vllm_logprob_compute()**`"]
    LMHEAD_PATCH["`**patch_vllm_lmhead_to_fp32()**`"]
    RELOAD_PATCH["`**patch_vllm_llm_test_reload()**`"]
    
    VLLM_LLM["`**vllm.LLM.__init__**`"]
    VLLM_PROCESS["`**process_weights_after_loading**`"]
    VLLM_LOGPROB["`**logprob computation**`"]
    VLLM_LMHEAD["`**lm_head layer**`"]
    VLLM_RELOAD["`**LLM reload testing**`"]
    
    INIT_PATCH -.->|"`replaces`"| VLLM_LLM
    PROCESS_PATCH -.->|"`intercepts`"| VLLM_PROCESS
    LOGPROB_PATCH -.->|"`modifies`"| VLLM_LOGPROB
    LMHEAD_PATCH -.->|"`forces FP32`"| VLLM_LMHEAD
    RELOAD_PATCH -.->|"`adds testing`"| VLLM_RELOAD
    
    ENV_CONFIG["`**FLASHRL_CONFIG**`"] --> INIT_PATCH
    ENV_CONFIG --> PROCESS_PATCH
    ENV_RELOAD["`**FLASHRL_TEST_RELOAD**`"] --> RELOAD_PATCH
    ENV_LMHEAD["`**FLASHRL_LMHEAD_FP32**`"] --> LMHEAD_PATCH
```

Sources: [flash_rl/__init__.py:45-63]()

### Import Detection System

```mermaid
flowchart TD
    CHECK_VLLM["`**check_vllm_installed()**`"]
    CHECK_DIST["`**check_dist_initialized()**`"]
    
    IMPORT_VLLM["`**import vllm**`"]
    IMPORT_TORCH["`**from torch.distributed import is_initialized**`"]
    
    SUCCESS["`**Return True**`"]
    FAILURE["`**Return False**`"]
    
    CHECK_VLLM --> IMPORT_VLLM
    IMPORT_VLLM -->|"`Success`"| SUCCESS
    IMPORT_VLLM -->|"`ImportError`"| FAILURE
    
    CHECK_DIST --> IMPORT_TORCH
    IMPORT_TORCH -->|"`Success`"| IS_INIT["`**is_initialized()**`"]
    IMPORT_TORCH -->|"`ImportError`"| FAILURE
    IS_INIT --> SUCCESS
```

Sources: [flash_rl/__init__.py:26-40]()

## Configuration Parameter Processing

### CLI Argument Structure

The CLI system processes arguments through a structured parameter hierarchy:

| Command | Required Args | Optional Args | Function Reference |
|---------|---------------|---------------|-------------------|
| `setup` | None | `--model`, `--profile`, `--fn`, `--config-output`, `--append` | [flash_rl/commands.py:81]() |
| `profile` | `--quantized`, `--output` | `--model`, `--fn` | [flash_rl/commands.py:206]() |
| `cleanup` | None | `--path` | [flash_rl/commands.py:140]() |

### Dynamic Parameter Parsing

```mermaid
flowchart TD
    COLUMNS["`**args.columns**`"]
    SPLIT["`**column.split('=')**`"]
    KEY["`**key**`"]
    VALUE["`**value**`"]
    EVAL["`**eval(value)**`"]
    CONFIG["`**config_data[key]**`"]
    
    COLUMNS --> SPLIT
    SPLIT --> KEY
    SPLIT --> VALUE
    VALUE --> EVAL
    EVAL --> CONFIG
    
    EXAMPLE1["`**distributed_executor_backend=\"external_launcher\"**`"]
    EXAMPLE2["`**module_attribute_to_preserve=[\"workspace\"]**`"]
    EXAMPLE3["`**params_to_ignore=[\"q_scale\"]**`"]
    
    EXAMPLE1 -.->|"`parsed as`"| COLUMNS
    EXAMPLE2 -.->|"`parsed as`"| COLUMNS
    EXAMPLE3 -.->|"`parsed as`"| COLUMNS
```

Sources: [flash_rl/commands.py:96-98](), [flash_rl/commands.py:54-59]()

## File System Integration

### Configuration File Management

FlashRL manages configuration files through a standardized YAML structure:

```mermaid
graph TD
    CONFIG_OUTPUT["`**args.config_output**`"]
    DEFAULT_PATH["`**~/.flashrl_config.yaml**`"]
    EXISTING_CHECK["`**os.path.exists()**`"]
    
    APPEND_MODE["`**args.append**`"]
    NEW_CONFIG["`**{'configs': [config_data]}**`"]
    APPEND_CONFIG["`**meta_configs['configs'].append()**`"]
    
    YAML_DUMP["`**yaml.dump()**`"]
    
    CONFIG_OUTPUT -->|"`None`"| DEFAULT_PATH
    CONFIG_OUTPUT --> EXISTING_CHECK
    EXISTING_CHECK -->|"`exists + append`"| APPEND_MODE
    EXISTING_CHECK -->|"`new file`"| NEW_CONFIG
    APPEND_MODE --> APPEND_CONFIG
    NEW_CONFIG --> YAML_DUMP
    APPEND_CONFIG --> YAML_DUMP
```

Sources: [flash_rl/commands.py:82-84](), [flash_rl/commands.py:103-114]()

### User Environment Setup

```mermaid
sequenceDiagram
    participant SETUP as "`**setup_flashrl_env()**`"
    participant SITE as "`**site.getsitepackages()[0]**`"
    participant UC as "`**usercustomize.py**`"
    
    SETUP->>SITE: "`**Get site packages path**`"
    SETUP->>UC: "`**Check existing imports**`"
    UC->>SETUP: "`**Scan for 'import flash_rl'**`"
    SETUP->>SETUP: "`**Determine need_usercustomize**`"
    SETUP->>UC: "`**Append import statement**`"
    Note over UC: try: import flash_rl<br/>except ImportError: pass
```

Sources: [flash_rl/commands.py:64-79]()

## Reference Sections

This technical reference is organized into the following detailed sections:

- **[Environment Variables](#5.1)**: Complete specification of all environment variables and their effects on system behavior
- **[Configuration File Format](#5.2)**: Detailed YAML configuration schema and parameter descriptions  
- **[API Reference](#5.3)**: Module-level API documentation for all public interfaces and extension points

Each section provides implementation-level details for developers working with or extending FlashRL's functionality.

Sources: [flash_rl/__init__.py](), [flash_rl/commands.py]()

---

