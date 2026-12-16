<!-- source: DeepWiki mcp.deepwiki.com · repo yaof20/Flash-RL · page 3 User Guide · fetched 2026-12-07 -->

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [setup.py](setup.py)

</details>



This document provides practical guidance for installing, configuring, and using FlashRL to accelerate RL training with quantized rollouts. FlashRL operates as a plug-and-play system that patches vLLM to enable quantized inference during RL training workflows.

For detailed architecture information, see [Core Architecture](#2). For installation verification and troubleshooting, see [Installation Verification](#4.2). For complete CLI command reference, see [CLI Commands](#3.2).

## Installation

FlashRL installs as a standard Python package with automatic vLLM integration setup.

```bash
pip install flash-llm-rl
```

The installation process automatically configures FlashRL to patch vLLM imports through the `usercustomize.py` mechanism. This enables transparent activation when environment variables are set.

**Verification Options:**
- Set `FLASHRL_LOGGING_LEVEL=DEBUG` to verify activation
- Use `FLASHRL_TEST_RELOAD=1` for installation testing
- Follow the detailed verification guide in [Installation Verification](#4.2)

Sources: [README.md:30-34](), [setup.py:13-29]()

## Quick Start Workflows

FlashRL supports multiple quantization strategies controlled entirely through environment variables. No code changes are required in existing RL training scripts.

### FP8 Online Quantization

The simplest configuration uses vLLM's native FP8 support:

```bash
export FLASHRL_CONFIG=fp8
bash your_rl_training_script.sh
```

### BF16 Precision Control

For logprob-only patching without quantization (useful for importance sampling):

```bash
export FLASHRL_CONFIG=bf16
bash your_rl_training_script.sh
```

### Multi-Node Ray Deployment

For distributed training with Ray:

```bash
# Add to runtime environment
echo "  FLASHRL_CONFIG: 'fp8'" >> verl/trainer/runtime_env.yaml
bash your_distributed_script.sh
```

Sources: [README.md:36-60]()

## Configuration Workflow Overview

FlashRL operates through a three-stage configuration system for advanced quantization modes:

```mermaid
graph TD
    subgraph "Simple Modes"
        FP8_ENV["FLASHRL_CONFIG=fp8"]
        BF16_ENV["FLASHRL_CONFIG=bf16"]
    end
    
    subgraph "Advanced Modes Setup"
        PROFILE_CMD["flashrl profile"]
        SETUP_CMD["flashrl setup"]
        CONFIG_FILE["config.yaml"]
    end
    
    subgraph "Runtime Execution"
        ENV_VAR["FLASHRL_CONFIG=path/to/config.yaml"]
        RL_SCRIPT["RL Training Script"]
        VLLM_PATCH["vLLM Patching"]
    end
    
    FP8_ENV --> RL_SCRIPT
    BF16_ENV --> RL_SCRIPT
    
    PROFILE_CMD --> SETUP_CMD
    SETUP_CMD --> CONFIG_FILE
    CONFIG_FILE --> ENV_VAR
    ENV_VAR --> RL_SCRIPT
    
    RL_SCRIPT --> VLLM_PATCH
    
    PROFILE_CMD -.->|"Compares BF16 vs Quantized"| PROFILE_CMD
    SETUP_CMD -.->|"Creates quantization mapping"| CONFIG_FILE
```

**FlashRL Configuration Workflow**

Sources: [README.md:64-89]()

## Advanced Configuration for INT8/Custom Quantization

For INT8 or custom quantization strategies, FlashRL requires model profiling and configuration generation:

### Model Profiling

The `profile` command compares baseline and quantized models to create quantization metadata:

```bash
# Profile Qwen2.5-32B for INT8 quantization
flashrl profile \
  -m Qwen/Qwen2.5-32B \
  -qm LiyuanLucasLiu/Qwen2.5-32B-quantized.w8a8 \
  -o $HOME/profile.32b.pt \
  --fn int8

# Profile smaller model
flashrl profile \
  -m Qwen/Qwen2.5-0.5B-Instruct \
  -qm RedHatAI/Qwen2.5-0.5B-Instruct-quantized.w8a8 \
  -o $HOME/profile.0_5b.pt \
  --fn int8
```

### Configuration Generation

The `setup` command creates YAML configuration files from profiles:

```bash
# Generate configuration for 32B model
flashrl setup \
  -m LiyuanLucasLiu/Qwen2.5-32B-quantized.w8a8 \
  -p $HOME/profile.32b.pt \
  --fn int8 \
  -o $HOME/.flashrl_config.32b.yaml

# Generate configuration for smaller model  
flashrl setup \
  -m RedHatAI/Qwen2.5-0.5B-Instruct-quantized.w8a8 \
  -p $HOME/profile.0_5b.pt \
  --fn int8 \
  -o $HOME/.flashrl_config.0_5b.yaml
```

### Runtime Activation

```bash
export FLASHRL_CONFIG=$HOME/.flashrl_config.32b.yaml
bash your_rl_training_script.sh
```

Sources: [README.md:68-89]()

## Environment Variables Control System

FlashRL's behavior is controlled entirely through environment variables, enabling zero-code integration:

```mermaid
graph TD
    subgraph "Control Variables"
        CONFIG["FLASHRL_CONFIG"]
        LMHEAD["FLASHRL_LMHEAD_FP32"]
        LOGGING["FLASHRL_LOGGING_LEVEL"]
        LOGFILE["FLASHRL_LOGGING_FILE"] 
        RELOAD["FLASHRL_TEST_RELOAD"]
    end
    
    subgraph "Configuration Sources"
        SIMPLE_FP8["'fp8'"]
        SIMPLE_BF16["'bf16'"]
        LOCAL_PATH["'/path/to/config.yaml'"]
        HF_PATH["'model/config.yaml'"]
    end
    
    subgraph "Runtime Effects"
        PATCH_ACTIVATION["Patcher Activation"]
        PRECISION_CONTROL["Precision Control"]
        DEBUG_OUTPUT["Debug Logging"]
        FILE_LOGGING["File Output"]
        INSTALL_TEST["Installation Testing"]
    end
    
    CONFIG --> SIMPLE_FP8
    CONFIG --> SIMPLE_BF16  
    CONFIG --> LOCAL_PATH
    CONFIG --> HF_PATH
    
    CONFIG --> PATCH_ACTIVATION
    LMHEAD --> PRECISION_CONTROL
    LOGGING --> DEBUG_OUTPUT
    LOGFILE --> FILE_LOGGING
    RELOAD --> INSTALL_TEST
    
    SIMPLE_FP8 -.->|"Native vLLM FP8"| PATCH_ACTIVATION
    SIMPLE_BF16 -.->|"Logprob-only patching"| PATCH_ACTIVATION
    LOCAL_PATH -.->|"Custom quantization"| PATCH_ACTIVATION
    HF_PATH -.->|"Remote configuration"| PATCH_ACTIVATION
```

**FlashRL Environment Variable Control System**

| Variable | Values | Purpose |
|----------|--------|---------|
| `FLASHRL_CONFIG` | `fp8`, `bf16`, file paths, HuggingFace paths | Primary patcher control |
| `FLASHRL_LMHEAD_FP32` | `1` | Force FP32 computation in lm_head |
| `FLASHRL_LOGGING_LEVEL` | `DEBUG` | Enable verbose logging |
| `FLASHRL_LOGGING_FILE` | file path | Save logs to file |
| `FLASHRL_TEST_RELOAD` | `1` | Test installation functionality |

Sources: [README.md:92-100]()

## Integration Patterns

FlashRL integrates transparently with existing RL training frameworks through vLLM patching:

```mermaid
graph LR
    subgraph "RL Framework Layer"
        VERL["VeRL Training"]
        OPENRLHF["OpenRLHF Training"]
        CUSTOM["Custom RL Scripts"]
    end
    
    subgraph "FlashRL Middleware"
        ENV_CHECK["Environment Check"]
        CONFIG_LOAD["Configuration Loading"]
        VLLM_PATCH["vLLM Patching"]
    end
    
    subgraph "Inference Layer"
        VLLM_ORIG["vLLM LLM Class"]
        QUANTIZED["Quantized Inference"]
        ROLLOUTS["RL Rollouts"]
    end
    
    VERL --> VLLM_ORIG
    OPENRLHF --> VLLM_ORIG
    CUSTOM --> VLLM_ORIG
    
    VLLM_ORIG --> ENV_CHECK
    ENV_CHECK --> CONFIG_LOAD
    CONFIG_LOAD --> VLLM_PATCH
    VLLM_PATCH --> QUANTIZED
    QUANTIZED --> ROLLOUTS
    
    ENV_CHECK -.->|"FLASHRL_CONFIG set"| CONFIG_LOAD
    CONFIG_LOAD -.->|"Loads profiles/configs"| VLLM_PATCH
    VLLM_PATCH -.->|"Patches load_weights, logprob"| QUANTIZED
```

**FlashRL Integration Architecture**

### Single-Node Usage

```bash
# Set environment and run existing script
export FLASHRL_CONFIG=fp8
bash existing_ppo_script.sh
```

### Multi-Node Ray Usage

```bash
# Modify runtime environment
echo "  FLASHRL_CONFIG: 'fp8'" >> runtime_env.yaml
ray submit cluster.yaml training_script.py
```

### Custom Integration

FlashRL activates automatically when vLLM imports occur. No explicit FlashRL imports are needed in training scripts.

Sources: [README.md:37-60](), [README.md:102-109]()

## Configuration File Sources

FlashRL supports multiple configuration sources for flexibility:

| Configuration Type | Example | Use Case |
|-------------------|---------|----------|
| Built-in modes | `FLASHRL_CONFIG=fp8` | Quick start with native vLLM support |
| Local files | `FLASHRL_CONFIG=/home/user/.flashrl_config.yaml` | Custom quantization profiles |
| HuggingFace Hub | `FLASHRL_CONFIG=model/config.yaml` | Shared configurations |
| Remote profiles | `FLASHRL_CONFIG=LiyuanLucasLiu/model-profile/config.yaml` | Pre-built quantization profiles |

The system automatically detects configuration type and loads appropriate handlers for each source.

Sources: [README.md:96]()

---

