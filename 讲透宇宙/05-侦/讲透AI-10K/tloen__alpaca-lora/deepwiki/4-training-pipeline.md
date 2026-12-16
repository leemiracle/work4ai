<!-- source: DeepWiki mcp.deepwiki.com · repo tloen/alpaca-lora · page 4 Training Pipeline · fetched 2026-11-19 -->

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [finetune.py](finetune.py)

</details>



The Alpaca-LoRA training pipeline implements an efficient fine-tuning process for large language models (LLMs) using Low-Rank Adaptation (LoRA). This page provides a technical overview of the training pipeline architecture, components, and workflow. For detailed instructions on executing the training process, see [Training Execution](#4.3), and for data preparation specifics, see [Data Preparation](#4.1).

## Pipeline Overview

The training pipeline is designed to minimize computational requirements by applying parameter-efficient fine-tuning techniques to adapt pre-trained language models for instruction following. The core of this system is the `finetune.py` script, which orchestrates the entire process.

```mermaid
flowchart TD
    subgraph "Training Pipeline"
        A["Load Base Model (LlamaForCausalLM)"] --> B["Initialize Tokenizer"]
        B --> C["Prepare for 8-bit Training"]
        C --> D["Configure LoRA Adapter"]
        D --> E["Load Training Data"]
        E --> F["Format Prompts & Tokenize"]
        F --> G["Initialize Trainer"]
        G --> H["Fine-tune with LoRA"]
        H --> I["Save LoRA Weights"]
    end

    subgraph "External Libraries"
        peft["PEFT Library"]
        transformers["HuggingFace Transformers"]
        bitsandbytes["BitsAndBytes"]
    end

    subgraph "Data Resources"
        alpaca_data["Alpaca Dataset"]
        prompt_templates["Prompt Templates"]
    end

    A -.-> transformers
    A -.-> bitsandbytes
    C -.-> bitsandbytes
    D -.-> peft
    E -.-> alpaca_data
    F -.-> prompt_templates
    G -.-> transformers
    H -.-> peft
```

Sources: [finetune.py:112-117](), [finetune.py:119-124](), [finetune.py:174](), [finetune.py:176-184](), [finetune.py:186-225](), [finetune.py:232-260](), [finetune.py:273-275]()

## Key Components and Functions

### 1. Base Model Loading and Configuration

The pipeline begins by loading a pre-trained LLaMA model using 8-bit quantization to reduce memory requirements.

```mermaid
flowchart LR
    A["train()"] --> B["LlamaForCausalLM.from_pretrained()"]
    B --> C["Model loaded in 8-bit"]
    B --> D["Loaded with torch.float16"]
    
    E["LlamaTokenizer.from_pretrained()"] --> F["Configure padding_side='left'"]
    E --> G["Set pad_token_id=0"]
```

Sources: [finetune.py:112-124]()

The 8-bit quantization is a critical optimization that enables fine-tuning of large models on consumer GPUs with limited VRAM.

### 2. LoRA Configuration

LoRA is the key technique that makes efficient fine-tuning possible by adding small trainable matrices to specific layers of the model while keeping most parameters frozen.

```mermaid
flowchart TD
    A["prepare_model_for_int8_training()"] --> B["Model Prepared for 8-bit Training"]
    
    C["LoraConfig"] --> |"Configure"| D["LoRA Parameters"]
    D --> |"r=lora_r"| E["Rank of Update Matrices"]
    D --> |"lora_alpha=lora_alpha"| F["Scaling Factor"]
    D --> |"target_modules=lora_target_modules"| G["Layers to Adapt (q_proj,v_proj)"]
    D --> |"lora_dropout=lora_dropout"| H["Dropout Rate"]
    D --> |"task_type='CAUSAL_LM'"| I["Task Type"]
    
    B --> J["get_peft_model()"]
    C --> J
    J --> K["Model with LoRA Adapters"]
```

Sources: [finetune.py:174-184]()

The LoRA adaptation generally targets the query and value projection matrices in the self-attention layers of the transformer architecture, as seen in the default `lora_target_modules` parameter.

### 3. Data Processing Pipeline

The data processing component loads the training dataset and transforms it into a format suitable for training.

```mermaid
flowchart TD
    A["load_dataset()"] --> B["Raw Dataset"]
    
    B --> C["train_test_split()"]
    C --> D["Training Data"]
    C --> E["Validation Data"]
    
    D --> F["generate_and_tokenize_prompt()"]
    E --> F
    
    F --> G["prompter.generate_prompt()"]
    G --> H["tokenize()"]
    
    H --> I["Tokenized Prompts"]
    I --> |"If train_on_inputs=False"| J["Mask Input Labels with -100"]
    
    I --> K["Ready for Training"]
    J --> K
```

Sources: [finetune.py:148-172](), [finetune.py:186-225]()

The `generate_and_tokenize_prompt` function handles the transformation of raw instruction-input-output triplets into tokenized sequences. The `train_on_inputs` parameter determines whether the model is trained to predict the input text or only the output text.

### 4. Trainer Configuration

The pipeline uses HuggingFace's Trainer API to handle the training loop, gradient accumulation, and checkpointing.

| Parameter | Description | Default Value | Code Reference |
|-----------|-------------|--------------|----------------|
| `micro_batch_size` | Batch size per device | 4 | [finetune.py:35]() |
| `gradient_accumulation_steps` | Steps before weight update | batch_size / micro_batch_size | [finetune.py:89]() |
| `learning_rate` | Learning rate for optimizer | 3e-4 | [finetune.py:37]() |
| `num_epochs` | Number of training epochs | 3 | [finetune.py:36]() |
| `fp16` | Use mixed precision training | True | [finetune.py:242]() |
| `save_steps` | Checkpoint save frequency | 200 | [finetune.py:248]() |
| `eval_steps` | Validation frequency | 200 (if validation enabled) | [finetune.py:247]() |

Sources: [finetune.py:232-260]()

## LoRA Mechanism

Understanding the mechanism behind LoRA is essential for grasping how the training pipeline achieves efficient fine-tuning.

```mermaid
flowchart LR
    subgraph "Original Weight Matrix W"
        W["W (Frozen)"]
    end
    
    subgraph "LoRA Adaptation"
        A["Low-Rank Matrix A"] --> |"Matrix Multiplication"| AB["AB"]
        B["Low-Rank Matrix B"] --> |"Matrix Multiplication"| AB
        AB --> |"Scale by α/r"| scaled["α/r * AB"]
    end
    
    W --> |"Forward Pass"| output["W*x"]
    scaled --> |"Add to output"| final["W*x + α/r*AB*x"]
```

Sources: [finetune.py:176-183]()

LoRA works by decomposing the weight updates into low-rank matrices A and B, where A is a d×r matrix and B is an r×d matrix, with r « d. During training, only these small matrices are updated, which reduces the number of trainable parameters significantly while preserving model quality.

## Data Flow and Processing

The following diagram illustrates how data flows through the training pipeline:

```mermaid
flowchart TD
    A["Alpaca Dataset"] --> |"load_dataset()"| B["Raw Data"]
    B --> |"train_test_split()"| C["Training Split"]
    B --> |"train_test_split()"| D["Validation Split"]
    
    C --> |"map(generate_and_tokenize_prompt)"| E["Tokenized Training Data"]
    D --> |"map(generate_and_tokenize_prompt)"| F["Tokenized Validation Data"]
    
    G["Prompter"] --> |"generate_prompt()"| H["Formatted Prompts"]
    H --> |"tokenize()"| I["Tokenized Sequences"]
    
    E --> J["DataCollatorForSeq2Seq"]
    F --> J
    
    J --> |"Collate into batches"| K["Batched Data"]
    K --> |"Trainer.train()"| L["Training Loop"]
    
    M["Base Model"] --> |"LlamaForCausalLM.from_pretrained()"| N["Loaded Model"]
    N --> |"prepare_model_for_int8_training()"| O["8-bit Model"]
    O --> |"get_peft_model()"| P["Model with LoRA"]
    
    P --> L
    L --> |"model.save_pretrained()"| Q["Saved LoRA Weights"]
```

Sources: [finetune.py:186-225](), [finetune.py:232-260](), [finetune.py:273-275]()

## Hyperparameter Configuration

The training pipeline offers extensive hyperparameter customization. For detailed guidance on selecting optimal values, see [Hyperparameter Configuration](#4.2).

| Category | Parameter | Description | Default Value |
|----------|-----------|-------------|--------------|
| **Training** | `batch_size` | Total batch size | 128 |
|  | `micro_batch_size` | Per-device batch size | 4 |
|  | `num_epochs` | Training epochs | 3 |
|  | `learning_rate` | Optimizer learning rate | 3e-4 |
|  | `cutoff_len` | Maximum sequence length | 256 |
|  | `val_set_size` | Validation set size | 2000 |
| **LoRA** | `lora_r` | Rank of LoRA matrices | 8 |
|  | `lora_alpha` | LoRA scaling factor | 16 |
|  | `lora_dropout` | Dropout probability | 0.05 |
|  | `lora_target_modules` | Layers to apply LoRA | ["q_proj", "v_proj"] |
| **Training Control** | `train_on_inputs` | Train on input text | True |
|  | `group_by_length` | Group similar lengths | False |
|  | `add_eos_token` | Add EOS token | False |

Sources: [finetune.py:28-59]()

## Command Line Interface

The training pipeline is invoked using the command line with the `fire` library, which automatically generates a CLI from the `train()` function signature. Basic usage:

```bash
python finetune.py \
    --base_model 'decapoda-research/llama-7b-hf' \
    --data_path 'yahma/alpaca-cleaned' \
    --output_dir './lora-alpaca'
```

For a complete example with all parameters:

```bash
python finetune.py \
    --base_model 'decapoda-research/llama-7b-hf' \
    --data_path 'yahma/alpaca-cleaned' \
    --output_dir './lora-alpaca' \
    --batch_size 128 \
    --micro_batch_size 4 \
    --num_epochs 3 \
    --learning_rate 1e-4 \
    --cutoff_len 512 \
    --val_set_size 2000 \
    --lora_r 8 \
    --lora_alpha 16 \
    --lora_dropout 0.05 \
    --lora_target_modules '[q_proj,v_proj]' \
    --train_on_inputs \
    --group_by_length
```

Sources: [finetune.py:282-283](), [README.md:35-62]()

## Integration with External Systems

The training pipeline integrates with several external libraries and systems:

```mermaid
flowchart TD
    subgraph "Alpaca-LoRA Training Pipeline"
        finetune["finetune.py"]
    end
    
    subgraph "PEFT Library"
        lora["LoraConfig"]
        peft_model["get_peft_model()"]
        prepare["prepare_model_for_int8_training()"]
    end
    
    subgraph "Transformers"
        tokenizer["LlamaTokenizer"]
        model["LlamaForCausalLM"]
        trainer["Trainer"]
        datacollator["DataCollatorForSeq2Seq"]
    end
    
    subgraph "Data Resources"
        hf_datasets["Hugging Face Datasets"]
        alpaca["Alpaca Dataset"]
    end
    
    subgraph "Utilities"
        prompter["Prompter"]
    end
    
    finetune --> model
    finetune --> tokenizer
    finetune --> lora
    finetune --> peft_model
    finetune --> prepare
    finetune --> trainer
    finetune --> datacollator
    finetune --> hf_datasets
    finetune --> prompter
    
    hf_datasets --> alpaca
```

Sources: [finetune.py:5-25](), [finetune.py:112-124](), [finetune.py:176-184](), [finetune.py:232-260]()

## Output and Artifacts

After successful completion, the training pipeline produces:
1. LoRA adapter weights saved in the specified output directory
2. Training logs and metrics if Weights & Biases logging is enabled
3. Checkpoint files saved at regular intervals during training

These artifacts can then be used with the inference pipeline (see [Inference Pipeline](#5)) or exported to different formats (see [Model Export and Deployment](#6)).

Sources: [finetune.py:273-275](), [finetune.py:246-255]()

---

