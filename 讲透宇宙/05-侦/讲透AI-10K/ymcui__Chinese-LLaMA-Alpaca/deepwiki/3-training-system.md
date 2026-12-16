<!-- source: DeepWiki mcp.deepwiki.com · repo ymcui/Chinese-LLaMA-Alpaca · page 3 Training System · fetched 2026-11-19 -->

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [SHA256.md](SHA256.md)
- [notebooks/gradio_web_demo.ipynb](notebooks/gradio_web_demo.ipynb)
- [pics/banner.png](pics/banner.png)
- [pics/models.png](pics/models.png)
- [pics/screencast.gif](pics/screencast.gif)
- [scripts/training/run_clm_pt_with_peft.py](scripts/training/run_clm_pt_with_peft.py)
- [scripts/training/run_clm_sft_with_peft.py](scripts/training/run_clm_sft_with_peft.py)

</details>



This page explains the training infrastructure and methodology for Chinese-LLaMA and Chinese-Alpaca models. It covers the entire training pipeline including data preparation, vocabulary expansion, pre-training, and instruction fine-tuning. For information about model usage and deployment, see [Model Usage](#2).

## Training Pipeline Overview

The Chinese-LLaMA-Alpaca project uses a three-phase training pipeline: vocabulary expansion, pre-training, and instruction fine-tuning. This approach allows for efficiently enhancing the original LLaMA model's Chinese language capabilities.

### Training Pipeline Diagram

```mermaid
flowchart TD
    origLLaMA["Original LLaMA Model"] --> vocabExp["merge_tokenizers.py: Vocabulary Expansion"]
    vocabExp --> expLLaMA["LLaMA with Expanded Vocabulary"]
    chineseData["Chinese Pre-training Data (.txt files)"] --> preTrain["run_clm_pt_with_peft.py: Pre-training"]
    expLLaMA --> preTrain
    preTrain --> chLLaMA["Chinese LLaMA LoRA Weights"]
    chLLaMA --> insTune["run_clm_sft_with_peft.py: Instruction Fine-tuning"]
    instData["Chinese Instruction Data (.json files)"] --> insTune
    insTune --> chAlpaca["Chinese Alpaca LoRA Weights"]
```

The pipeline begins with vocabulary expansion to add Chinese tokens to the original LLaMA tokenizer. Then, the model with expanded vocabulary undergoes pre-training on Chinese text data to create Chinese-LLaMA. Finally, the Chinese-LLaMA model is instruction fine-tuned on Chinese instruction data to create Chinese-Alpaca.

Both pre-training and instruction fine-tuning use Parameter-Efficient Fine-Tuning (PEFT) with Low-Rank Adaptation (LoRA) to efficiently update the model without modifying all parameters.

Sources: [README.md:237-239](), [README_EN.md:244-250]()

## Data Preparation

### Pre-training Data

Pre-training data consists of Chinese text files (.txt) stored in the dataset directory. The system processes multiple text files, which contain general Chinese text for improving the model's language understanding capabilities.

- Base models (7B, 13B, 33B) are trained on ~20GB of Chinese data
- Plus models are trained on ~120GB of Chinese data

### Instruction Data

Instruction fine-tuning data consists of JSON files containing instruction-response pairs:

- Base Alpaca models use 2-3M instruction samples
- Plus models use 4M instruction samples
- Pro models use 4.3M instruction samples optimized for longer responses

The data is processed using `build_instruction_dataset()` function which creates a dataset suitable for instruction fine-tuning.

Sources: [README.md:98-102](), [scripts/training/run_clm_pt_with_peft.py:457-474](), [scripts/training/run_clm_sft_with_peft.py:310-320]()

## Chinese Tokenization

A critical step in the training process is expanding the original LLaMA's vocabulary to better handle Chinese text.

```mermaid
flowchart TD
    origTokenizer["Original LLaMA Tokenizer (32,000 tokens)"] --> mergeTokenizers["merge_tokenizers.py"]
    chineseTokens["Chinese Tokens"] --> mergeTokenizers
    mergeTokenizers --> expandedTokenizer["Expanded Tokenizer (49,953 tokens)"]
    expandedTokenizer --> llama["Chinese-LLaMA Tokenizer"]
    expandedTokenizer --> padToken["Add Pad Token"]
    padToken --> alpaca["Chinese-Alpaca Tokenizer (49,954 tokens)"]
```

The expanded vocabulary significantly improves encoding/decoding efficiency for Chinese text. Note that Chinese-Alpaca models have one additional padding token compared to Chinese-LLaMA models, making their vocabulary sizes slightly different. These tokenizers must not be mixed in usage.

Sources: [README.md:98-112](), [README_EN.md:96-114]()

## Pre-training Process

Pre-training uses `run_clm_pt_with_peft.py` to continue training the LLaMA model on Chinese text data using the Causal Language Modeling (CLM) objective.

```mermaid
flowchart TD
    main["main(): Entry point"] --> parseArgs["Parse Arguments (ModelArguments, DataTrainingArguments, MyTrainingArguments)"]
    parseArgs --> loadConfig["Load Configuration (AutoConfig)"]
    loadConfig --> loadTokenizer["Load LlamaTokenizer with Expanded Vocabulary"]
    loadTokenizer --> tokenizeData["Tokenize and Process Data (tokenize_function, group_texts)"]
    tokenizeData --> loadModel["Load LLaMA Model (AutoModelForCausalLM)"]
    loadModel --> initPeft["Initialize PEFT with LoRA (target_modules=q_proj,v_proj)"]
    initPeft --> initTrainer["Initialize Trainer with DeepSpeed"]
    initTrainer --> trainModel["Train Model (trainer.train())"]
    trainModel --> saveModel["Save LoRA Weights (SavePeftModelCallback)"]
```

Key aspects of the pre-training process:

1. The script loads the original LLaMA model and tokenizer with expanded vocabulary
2. Text data is tokenized and processed in chunks for causal language modeling
3. PEFT with LoRA targets specific modules (by default `q_proj` and `v_proj`) for efficient fine-tuning
4. The model is trained using the Hugging Face Trainer with DeepSpeed for optimization
5. LoRA weights are saved as `adapter_model.bin` along with configuration

Sources: [scripts/training/run_clm_pt_with_peft.py:320-440]()

## Instruction Fine-tuning Process

Instruction fine-tuning uses `run_clm_sft_with_peft.py` to train the Chinese-LLaMA model on Chinese instruction data.

```mermaid
flowchart TD
    main["main(): Entry point"] --> parseArgs["Parse Arguments (ModelArguments, DataTrainingArguments, MyTrainingArguments)"]
    parseArgs --> loadConfig["Load Configuration (AutoConfig)"]
    loadConfig --> loadTokenizer["Load LlamaTokenizer with Pad Token"]
    loadTokenizer --> buildDataset["Build Instruction Dataset from JSON files"]
    buildDataset --> loadModel["Load Chinese-LLaMA Model (LlamaForCausalLM)"]
    loadModel --> initPeft["Initialize PEFT with LoRA (target_modules=q_proj,v_proj)"]
    initPeft --> initTrainer["Initialize Trainer with DataCollatorForSupervisedDataset"]
    initTrainer --> trainModel["Train Model (trainer.train())"]
    trainModel --> saveModel["Save LoRA Weights (SavePeftModelCallback)"]
```

Key aspects of the instruction fine-tuning process:

1. The script loads the Chinese-LLaMA model and tokenizer (with 49,954 tokens including pad token)
2. Instruction data is processed from JSON files into a suitable format
3. PEFT with LoRA is initialized with the same target modules as pre-training
4. The model is trained using a specialized data collator for supervised instruction following
5. LoRA weights are saved in the same format as pre-training

Sources: [scripts/training/run_clm_sft_with_peft.py:212-439]()

## Training Configuration

The training system uses several key configuration parameters:

### LoRA Configuration

```python
LoraConfig(
    task_type=TaskType.CAUSAL_LM,
    target_modules=target_modules,  # Default: "q_proj,v_proj"
    inference_mode=False,
    r=lora_rank,                    # Default: 8
    lora_alpha=lora_alpha,          # Default: 32.0
    lora_dropout=lora_dropout,      # Default: 0.1
    modules_to_save=modules_to_save
)
```

### Command-line Arguments

Both training scripts accept similar command-line arguments:

| Argument | Description | Default |
|----------|-------------|---------|
| `--model_name_or_path` | Path to original LLaMA model | Required |
| `--tokenizer_name_or_path` | Path to tokenizer with Chinese tokens | Required |
| `--dataset_dir` | Directory containing training data | Required |
| `--output_dir` | Directory to save model | Required |
| `--trainable` | LoRA target modules | "q_proj,v_proj" |
| `--lora_rank` | Rank of LoRA matrices | 8 |
| `--lora_alpha` | Scale parameter for LoRA | 32.0 |
| `--lora_dropout` | Dropout probability for LoRA | 0.1 |
| `--learning_rate` | Learning rate | 2e-5 |
| `--max_steps` | Maximum training steps | 45000 |
| `--per_device_train_batch_size` | Batch size per GPU | 8 |

Sources: [scripts/training/run_clm_pt_with_peft.py:157-315](), [scripts/training/run_clm_sft_with_peft.py:85-207]()

## Training Output

The training process produces the following files:

```
chinese_llama_lora_7b/
  - adapter_config.json     # LoRA weight configuration file
  - adapter_model.bin       # LoRA weight file
  - special_tokens_map.json # special_tokens_map file
  - tokenizer_config.json   # tokenizer configuration file
  - tokenizer.model         # tokenizer file 
```

These files represent the "delta" between the original LLaMA model and the fine-tuned Chinese-LLaMA or Chinese-Alpaca model. They need to be merged with the original model to create the complete model using the merging scripts provided in the repository.

The SHA256 checksums for these files are documented in SHA256.md to ensure file integrity after downloading.

Sources: [README.md:135-142](), [SHA256.md:51-73]()

## Model Variants and Training Data

The project has released multiple model variants trained on different amounts of data:

| Model Type | Model Size | Pre-training Data | Instruction Data | Notes |
|------------|------------|-------------------|------------------|-------|
| Chinese-LLaMA | 7B/13B/33B | 20GB Chinese data | - | Base model |
| Chinese-LLaMA-Plus | 7B/13B/33B | 120GB Chinese data | - | Enhanced base model |
| Chinese-Alpaca | 7B/13B/33B | Same as LLaMA | 2-3M instructions | Instruction-tuned |
| Chinese-Alpaca-Plus | 7B/13B/33B | Same as LLaMA-Plus | 4M instructions | Enhanced instruction model |
| Chinese-Alpaca-Pro | 7B/13B/33B | Same as LLaMA-Plus | 4.3M optimized instructions | Optimized for longer responses |

Sources: [README.md:120-128](), [README_EN.md:122-128]()

## Hardware Requirements

Training these models requires significant computational resources:

- Pre-training: Multiple high-end GPUs (A100 or similar) with sufficient VRAM
- Instruction fine-tuning: Can be done on fewer GPUs or with lower VRAM using techniques like DeepSpeed and LoRA
- Model merging: Requires enough system RAM to hold the complete model (13-120GB depending on model size)

The project provides a low-resource merging script option for systems with limited memory.

Sources: [README.md:175-182](), [README_EN.md:186-190]()

---

