<!-- source: DeepWiki mcp.deepwiki.com · repo OpenLMLab/MOSS-RLHF · page 7 Multilingual Support · fetched 2026-12-07 -->

# Multilingual Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [merge_weight_en.py](merge_weight_en.py)
- [merge_weight_zh.py](merge_weight_zh.py)
- [train_ppo_en.sh](train_ppo_en.sh)
- [train_ppo_zh.sh](train_ppo_zh.sh)

</details>



## Purpose and Scope

This document details how MOSS-RLHF implements multilingual capabilities for both English and Chinese language models. It covers language-specific model initialization, training pipelines, weight management, and configuration differences. For information about the general RLHF architecture and training methodology, see [Overview](#1) and [Training Pipelines](#3).

## Supported Languages and Architecture

MOSS-RLHF provides dedicated model paths, training scripts, and weight management mechanisms for both English and Chinese language models.

```mermaid
graph TD
    A["MOSS-RLHF System"] --> B["English Pipeline (--lang en)"]
    A --> C["Chinese Pipeline (--lang zh)"]
    
    B --> D["English Reward Model<br>moss-rlhf-reward-model-7B-en"]
    B --> E["English SFT Model<br>moss-rlhf-sft-model-7B-en"]
    B --> F["English Policy Model<br>ppo_model_en"]
    
    C --> G["Chinese Reward Model<br>moss-rlhf-reward-model-7B-zh"]
    C --> H["Chinese SFT Model<br>sft_model"]
    C --> I["Chinese Policy Model<br>ppo_model_zh"]
    
    D -.-> J["LlamaRewardModel.from_pretrained()"]
    E -.-> K["Llama.from_pretrained()"]
    G -.-> J
    H -.-> K
```

Sources: [train_ppo_en.sh:9-12](), [train_ppo_zh.sh:9-12]()

## Language-Specific Training Pipelines

MOSS-RLHF implements language-specific PPO training pipelines for English and Chinese, controlled through the `--lang` parameter in training scripts.

```mermaid
graph TD
    A["train_ppo.py"] -->|"--lang en"| B["English PPO Pipeline"]
    A -->|"--lang zh"| C["Chinese PPO Pipeline"]
    
    B --> D["English Tokenizer<br>moss-rlhf-reward-model-7B-en"]
    B --> E["English Policy Model<br>moss-rlhf-sft-model-7B-en/recover"]
    B --> F["English Critic Model<br>moss-rlhf-reward-model-7B-en/recover"]
    B --> G["English Hyperparameters<br>kl_penalty_weight=0.01"]
    
    C --> H["Chinese Tokenizer<br>moss-rlhf-reward-model-7B-zh"]
    C --> I["Chinese Policy Model<br>sft_model"]
    C --> J["Chinese Critic Model<br>moss-rlhf-reward-model-7B-zh/recover"]
    C --> K["Chinese Hyperparameters<br>kl_penalty_weight=0.1"]
    
    G --> L["train_ppo_en.sh"]
    K --> M["train_ppo_zh.sh"]
```

Sources: [train_ppo_en.sh:9-39](), [train_ppo_zh.sh:9-39]()

### Configuration Differences

The training configurations for English and Chinese models have subtle but important differences:

| Parameter | English | Chinese |
|-----------|---------|---------|
| Tokenizer Path | `moss-rlhf-reward-model-7B-en` | `moss-rlhf-reward-model-7B-zh` |
| Policy Model Path | `moss-rlhf-sft-model-7B-en/recover` | `sft_model` |
| KL Penalty Weight | 0.01 | 0.1 |
| Language Flag | `--lang en` | `--lang zh` |
| Log Directory | `outputs/tensorboard_log/ppo/ppo_model_en` | `outputs/tensorboard_log/ppo/ppo_model_zh` |

Sources: [train_ppo_en.sh:9-39](), [train_ppo_zh.sh:9-39]()

## Weight Management System

MOSS-RLHF employs a weight differencing mechanism for both languages to create distributable weight differences that can be applied to base models.

```mermaid
graph TD
    A["Base LLaMA Model"] --> B{"Language Selection"}
    B -->|"English Models"| C["make_diff in merge_weight_en.py"]
    B -->|"Chinese Models"| D["make_diff in merge_weight_zh.py"]
    
    C --> E["English Reward Model Diff"]
    C --> F["English SFT Model Diff"]
    C --> G["English Policy Model Diff"]
    D --> H["Chinese Reward Model Diff"]
    
    E --> I["recover in merge_weight_en.py<br>model_type='reward'"]
    F --> J["recover in merge_weight_en.py<br>model_type='sft'"]
    G --> K["recover in merge_weight_en.py<br>model_type='policy'"]
    H --> L["recover in merge_weight_zh.py"]
    
    I --> M["Full English Reward Model<br>Checksum: 50810.703125"]
    J --> N["Full English SFT Model<br>Checksum: 50874.84765625"]
    K --> O["Full English Policy Model"]
    L --> P["Full Chinese Reward Model<br>Checksum: 49954.0859375"]
```

Sources: [merge_weight_en.py:24-73](), [merge_weight_zh.py:24-65](), [merge_weight_en.py:89-173](), [merge_weight_zh.py:69-129]()

### English Weight Management

The English weight management system handles three model types:

1. **Reward Model**: Uses `LlamaRewardModel.from_pretrained()` with checksum `50810.703125`
2. **SFT Model**: Uses `Llama.from_pretrained()` with checksum `50874.84765625`
3. **Policy Model**: Uses `Llama.from_pretrained()` with custom checksum

The `merge_weight_en.py` script provides two main functions:
- `make_diff()`: Creates weight differences between fine-tuned and base models
- `recover()`: Reconstructs full model weights from base models and weight differences

Sources: [merge_weight_en.py:24-173]()

### Chinese Weight Management

The Chinese weight management primarily focuses on the reward model:

1. **Reward Model**: Uses `LlamaRewardModel.from_pretrained()` with checksum `49954.0859375`

The `merge_weight_zh.py` script provides similar functionality as its English counterpart but is specifically configured for Chinese models.

Sources: [merge_weight_zh.py:24-137]()

## Implementation Details

### Weight Differencing Mechanism

Both language pipelines use a similar approach for weight differencing:

1. Load the tuned model and the base model
2. Compute the difference between their weights
3. Save the differences for distribution

For recovery:
1. Load the base model and the weight differences
2. Add the differences to the base model weights
3. Verify the integrity through checksums

```python
# Weight differencing pseudocode
for key in model_weights:
    if 'layers' in key:
        tuned_weights[key] -= base_weights[key]

# Recovery pseudocode
for key in model_weights:
    if 'layers' in key:
        recovered_weights[key] += base_weights[key]
```

Sources: [merge_weight_en.py:82-86](), [merge_weight_en.py:158-160](), [merge_weight_zh.py:61-63](), [merge_weight_zh.py:115-116]()

## Using Multilingual Models

To switch between English and Chinese models:

1. **For English:**
   ```bash
   # Use English models
   --tokenizer_name_or_path models/moss-rlhf-reward-model-7B-en
   --policy_model_path models/moss-rlhf-sft-model-7B-en/recover
   --critic_model_path models/moss-rlhf-reward-model-7B-en/recover
   --lang en
   ```

2. **For Chinese:**
   ```bash
   # Use Chinese models
   --tokenizer_name_or_path models/moss-rlhf-reward-model-7B-zh
   --policy_model_path models/sft_model
   --critic_model_path models/moss-rlhf-reward-model-7B-zh/recover
   --lang zh
   ```

Sources: [train_ppo_en.sh:9-38](), [train_ppo_zh.sh:9-38]()

## Language-specific Integrity Checks

Each language model has its own integrity verification mechanism:

```mermaid
graph TD
    A["Model Integrity Verification"] --> B{"Language Selection"}
    
    B -->|"English"| C["English Reward Model<br>Checksum: 50810.703125"]
    B -->|"English"| D["English SFT Model<br>Checksum: 50874.84765625"]
    B -->|"English"| E["English Policy Model<br>Custom Checksum"]
    
    B -->|"Chinese"| F["Chinese Reward Model<br>Checksum: 49954.0859375"]
    
    C --> G["torch.allclose() verification"]
    D --> G
    E --> G
    F --> G
    
    G -->|"Success"| H["Model Verified"]
    G -->|"Failure"| I["Integrity Check Failed"]
```

Sources: [merge_weight_en.py:162-168](), [merge_weight_zh.py:118-124]()

The integrity check is performed using `torch.allclose()` to verify that the sum of all model parameters matches the expected checksum value for the specific language and model type.

---

