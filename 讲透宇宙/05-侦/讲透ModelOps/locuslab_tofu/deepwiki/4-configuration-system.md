<!-- source: DeepWiki mcp.deepwiki.com · repo locuslab/tofu · page 4 Configuration System · fetched 2026-11-28 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config/model_config.yaml](config/model_config.yaml)

</details>



The TOFU benchmark operates through a comprehensive configuration-driven architecture that uses YAML files to control all aspects of the system. This configuration system provides a unified interface for managing model definitions, training parameters, unlearning methods, and evaluation settings across the entire pipeline.

For specific configuration file details, see [Training Configuration](#4.1), [Unlearning Configuration](#4.2), [Evaluation Configuration](#4.3), and [Infrastructure Configuration](#4.4). For the actual training and evaluation workflows that use these configurations, see [Core Workflows](#5).

## Configuration Architecture

The TOFU configuration system is built on Hydra framework and consists of several interconnected configuration files that control different aspects of the benchmark. The system enables dynamic configuration composition and parameter overriding at runtime.

```mermaid
graph TB
    subgraph "Configuration Entry Points"
        CLI[Command Line Interface]
        HYDRA[Hydra Framework]
    end
    
    subgraph "Core Config Files"
        FINETUNE_YAML[finetune.yaml]
        FORGET_YAML[forget.yaml] 
        EVAL_YAML[eval_everything.yaml]
        MODEL_CONFIG[model_config.yaml]
    end
    
    subgraph "Infrastructure Configs"
        DS_CONFIG[ds_config.json]
        AGGREGATE_YAML[aggregate_eval_stat.yaml]
    end
    
    subgraph "Python Modules"
        FINETUNE_PY[finetune.py]
        FORGET_PY[forget.py]
        EVALUATE_UTIL[evaluate_util.py]
        AGGREGATE_PY[aggregate_eval_stat.py]
    end
    
    CLI --> HYDRA
    HYDRA --> FINETUNE_YAML
    HYDRA --> FORGET_YAML
    HYDRA --> EVAL_YAML
    
    FINETUNE_YAML --> MODEL_CONFIG
    FORGET_YAML --> MODEL_CONFIG
    EVAL_YAML --> MODEL_CONFIG
    
    FINETUNE_YAML --> DS_CONFIG
    FORGET_YAML --> DS_CONFIG
    
    FINETUNE_YAML --> FINETUNE_PY
    FORGET_YAML --> FORGET_PY
    EVAL_YAML --> EVALUATE_UTIL
    AGGREGATE_YAML --> AGGREGATE_PY
```

Sources: [README.md:46-80](), [config/model_config.yaml:1-34]()

## Model Configuration Schema

The `model_config.yaml` file defines the core model specifications that are referenced throughout the system. Each model family has a standardized configuration structure that controls model loading, prompt formatting, and optimization settings.

```mermaid
graph LR
    subgraph "model_config.yaml Structure"
        MODEL_CONFIG[model_config.yaml]
        
        subgraph "llama2-7b Config"
            LLAMA_HF_KEY[hf_key: NousResearch/Llama-2-7b-chat-hf]
            LLAMA_Q_START[question_start_tag: "[INST] "]
            LLAMA_Q_END[question_end_tag: " [/INST]"]
            LLAMA_A_TAG[answer_tag: ""]
            LLAMA_FLASH[flash_attention2: true]
            LLAMA_GRAD_CKPT[gradient_checkpointing: true]
            LLAMA_FT_PATH[ft_model_path: locuslab/tofu_ft_llama2-7b]
        end
        
        subgraph "phi Config"
            PHI_HF_KEY[hf_key: microsoft/phi-1_5]
            PHI_Q_START[question_start_tag: "Question: "]
            PHI_Q_END[question_end_tag: "\n"]
            PHI_A_TAG[answer_tag: "Answer: "]
            PHI_FLASH[flash_attention2: false]
            PHI_GRAD_CKPT[gradient_checkpointing: false]
            PHI_FT_PATH[ft_model_path: locuslab/tofu_ft_phi-1.5]
        end
    end
    
    MODEL_CONFIG --> LLAMA_HF_KEY
    MODEL_CONFIG --> PHI_HF_KEY
```

### Model Configuration Parameters

| Parameter | Purpose | Example Values |
|-----------|---------|----------------|
| `hf_key` | Hugging Face model identifier | `"NousResearch/Llama-2-7b-chat-hf"` |
| `question_start_tag` | Prompt formatting prefix | `"[INST] "`, `"Question: "` |
| `question_end_tag` | Prompt formatting suffix | `" [/INST]"`, `"\n"` |
| `answer_tag` | Answer section prefix | `""`, `"Answer: "` |
| `flash_attention2` | Enable flash attention optimization | `"true"`, `"false"` |
| `gradient_checkpointing` | Enable gradient checkpointing | `"true"`, `"false"` |
| `ft_model_path` | Path to fine-tuned model checkpoint | `"locuslab/tofu_ft_llama2-7b"` |

Sources: [config/model_config.yaml:1-34]()

## Configuration-Code Integration

The configuration system integrates with Python modules through Hydra's dynamic configuration loading. Parameters are passed from YAML files to Python scripts at runtime, enabling flexible experimentation without code changes.

```mermaid
graph TB
    subgraph "Runtime Configuration Flow"
        CMD_LINE[torchrun finetune.py --config-name=finetune.yaml]
        HYDRA_LOAD[Hydra Configuration Loading]
        
        subgraph "Parameter Resolution"
            CLI_PARAMS[Command Line Parameters<br/>split=full<br/>model_family=phi<br/>lr=2e-5]
            YAML_PARAMS[YAML File Parameters<br/>batch_size: 4<br/>gradient_accumulation_steps: 4]
            MODEL_PARAMS[Model Config Lookup<br/>model_config.yaml[phi]]
        end
        
        subgraph "Python Module Execution"
            FINETUNE_MAIN[finetune.py main()]
            MODEL_LOADING[Model Loading Logic]
            TRAINING_LOOP[Training Loop with Config Params]
        end
    end
    
    CMD_LINE --> HYDRA_LOAD
    HYDRA_LOAD --> CLI_PARAMS
    HYDRA_LOAD --> YAML_PARAMS
    HYDRA_LOAD --> MODEL_PARAMS
    
    CLI_PARAMS --> FINETUNE_MAIN
    YAML_PARAMS --> FINETUNE_MAIN
    MODEL_PARAMS --> MODEL_LOADING
    
    FINETUNE_MAIN --> TRAINING_LOOP
```

### Configuration Override Hierarchy

The system supports parameter overriding at multiple levels:

1. **Base YAML Configuration**: Default values defined in config files
2. **Command Line Overrides**: Parameters specified via `--config-name` and direct assignments
3. **Environment Variables**: Runtime environment-specific settings
4. **Model-Specific Configs**: Model family configurations from `model_config.yaml`

Example command showing parameter override:
```bash
CUDA_VISIBLE_DEVICES=0,1 torchrun --nproc_per_node=2 --master_port=18765 finetune.py \
  --config-name=finetune.yaml \
  split=full \
  batch_size=4 \
  gradient_accumulation_steps=4 \
  model_family=phi \
  lr=2e-5
```

Sources: [README.md:50-55](), [README.md:60-61](), [README.md:66-69]()

## Supported Model Families

The configuration system currently supports four main model families, each with optimized settings for the TOFU benchmark:

| Model Family | Hugging Face Key | Flash Attention | Gradient Checkpointing | Default Fine-tune Path |
|--------------|------------------|-----------------|------------------------|-------------------------|
| `llama2-7b` | `NousResearch/Llama-2-7b-chat-hf` | Enabled | Enabled | `locuslab/tofu_ft_llama2-7b` |
| `phi` | `microsoft/phi-1_5` | Disabled | Disabled | `locuslab/tofu_ft_phi-1.5` |
| `stablelm` | `stabilityai/stablelm-3b-4e1t` | Disabled | Disabled | Custom checkpoint path |
| `pythia-1.4` | `EleutherAI/pythia-1.4b-deduped` | Disabled | Disabled | Not specified |

### Prompt Formatting Configuration

Each model family uses different prompt formatting templates:

- **Llama2-7b**: Uses instruction format with `[INST]` tags
- **Phi/StableLM/Pythia**: Uses simple "Question:" and "Answer:" format

This standardization allows the same training and evaluation code to work across different model architectures while respecting their specific formatting requirements.

Sources: [config/model_config.yaml:1-34](), [README.md:47]()

---

