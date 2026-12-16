<!-- source: DeepWiki mcp.deepwiki.com · repo h2oai/h2ogpt · page 7 Model Fine-Tuning · fetched 2026-11-19 -->

# Model Fine-Tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [blog/README.md](blog/README.md)
- [data/NGSL_1.2_stats.csv.zip](data/NGSL_1.2_stats.csv.zip)
- [docs/FINETUNE.md](docs/FINETUNE.md)
- [docs/README_LangChain.md](docs/README_LangChain.md)
- [finetune.py](finetune.py)

</details>



This document explains how to fine-tune language models with h2oGPT. Fine-tuning allows you to adapt pre-trained models to specific tasks, styles, or domains using your own data. For information about deploying pre-trained models, see [Core Architecture](#2) and [LLM Integration](#3).

## What is Fine-Tuning?

Fine-tuning and pre-training serve different purposes in the LLM lifecycle:

- **Pre-training** is the initial training of a model on massive datasets (typically TBs) to learn language patterns. This requires significant computational resources (weeks/months on multiple GPUs) and primarily addresses underfitting.

- **Fine-tuning** adapts an existing pre-trained model using smaller datasets (typically MBs or GBs) to improve performance on specific tasks or align with particular interaction styles. This process is much more efficient (hours/days on fewer GPUs) but must carefully manage overfitting.

```mermaid
flowchart TD
    subgraph "Pre-Training Phase"
        direction LR
        RawData["Raw Text Data\n(TBs)"] --> PreTraining["Pre-Training\n(Weeks/Months)"] --> BaseModel["Base Language Model"]
    end
    
    subgraph "Fine-Tuning Phase"
        direction LR
        BaseModel --> FineTuning["Fine-Tuning\n(Hours/Days)"]
        CustomData["Task-Specific Data\n(MBs/GBs)"] --> FineTuning
        Hyperparams["Hyperparameters\n- LoRA settings\n- Learning rate\n- Batch size"] --> FineTuning
        FineTuning --> FineTunedModel["Fine-Tuned Model"]
    end
    
    subgraph "Deployment Phase"
        FineTunedModel --> Inference["Inference"]
        UserPrompt["User Prompt"] --> Inference
        Inference --> Response["Generated Response"]
    end
```

Sources: [docs/FINETUNE.md:6-9](), [finetune.py:30-180]()

## Fine-Tuning Dataset Format

h2oGPT requires specific formats for fine-tuning data to effectively teach the model the desired behavior.

### Input Format Requirements

The fine-tuning dataset must consist of structured examples showing input and expected output. Three common formats are:

1. **Instruction format** (for general tasks):
   ```
   Instruction: <task description>
   Input: <input text>
   Output: <target response>
   ```

2. **Chat format** (for conversational models):
   ```
   <human>: <user message>
   <bot>: <assistant response>
   ```

3. **Prompt-completion pairs** (simpler format):
   ```
   <prompt>
   <completion>
   ```

The dataset format should be consistent with how you plan to use the model after fine-tuning.

```mermaid
flowchart LR
    subgraph "Dataset Preparation"
        direction TB
        RawData["Raw Data"] --> DataCleaning["Data Cleaning"]
        DataCleaning --> Formatting["Formatting"]
        Formatting --> Dataset["Fine-Tuning Dataset"]
    end
    
    subgraph "Dataset Structure"
        direction TB
        Dataset --> Format1["Instruction Format"]
        Dataset --> Format2["Chat Format"]
        Dataset --> Format3["Prompt-Completion"]
    end
    
    subgraph "Generation Function"
        direction TB
        PromptTemplate["Prompt Template"] --> TokenizedPrompt["Tokenized Prompt"]
        Dataset --> PromptTemplate
    end
    
    PromptTemplate -- "Used during" --> FineTuning["Fine-Tuning"]
    PromptTemplate -- "Must match during" --> Inference["Inference"]
```

Sources: [docs/FINETUNE.md:12-50](), [finetune.py:579-637]()

## Creating Fine-Tuning Datasets

h2oGPT provides tools to help create high-quality instruction datasets suitable for fine-tuning.

### High-Quality Dataset Creation

To create a high-quality instruction dataset from open-source data with permissive licenses:

```bash
pytest -s create_data.py::test_download_useful_data_as_parquet
pytest -s create_data.py::test_assemble_and_detox
pytest -s create_data.py::test_chop_by_lengths
pytest -s create_data.py::test_grade
pytest -s create_data.py::test_finalize_to_json
```

This pipeline downloads, cleans, filters, and processes publicly available datasets to create instruction data suitable for fine-tuning.

Sources: [docs/FINETUNE.md:58-68]()

## Fine-Tuning System Architecture

The fine-tuning system in h2oGPT integrates multiple components to enable efficient model adaptation.

```mermaid
flowchart TD
    subgraph "Fine-Tuning Pipeline"
        LoadModel["Load Base Model"] --> PrepareModel["Prepare Model\n(PEFT/LoRA/Quantization)"]
        PrepareModel --> LoadData["Load & Process Data"]
        LoadData --> Setup["Setup Training\nHyperparameters"]
        Setup --> Train["Train Model"]
        Train --> SaveModel["Save Fine-Tuned Model"]
    end
    
    subgraph "Code Components"
        get_loaders["get_loaders()"] -- "Loads model" --> LoadModel
        get_tokenizer["get_tokenizer()"] -- "Loads tokenizer" --> LoadModel
        generatePrompt["generate_prompt()"] -- "Creates prompts" --> LoadData
        tokenize["tokenize()"] -- "Converts to tokens" --> LoadData
        LoraConfig["LoraConfig"] -- "Configures LoRA" --> PrepareModel
        TrainingArgs["TrainingArguments"] -- "Sets training params" --> Setup
        Trainer["Trainer"] -- "Manages training" --> Train
    end
    
    subgraph "Input Parameters"
        baseModel["base_model"] --> LoadModel
        dataPath["data_path"] --> LoadData
        promptType["prompt_type"] --> LoadData
        loraParams["lora_r, lora_alpha"] --> PrepareModel
        batchParams["batch_size, micro_batch_size"] --> Setup
        learningRate["learning_rate"] --> Setup
        trainEpochs["num_epochs"] --> Setup
    end
```

Sources: [finetune.py:30-180](), [finetune.py:187-217](), [finetune.py:219-238](), [finetune.py:520-574]()

## Running Fine-Tuning

To fine-tune a model with h2oGPT, install the required dependencies and run the fine-tuning script with appropriate parameters.

### Install Fine-Tuning Dependencies

```bash
pip install -r reqs_optional/requirements_optional_training.txt
```

### Fine-Tuning Command

Basic fine-tuning command using LoRA (Low-Rank Adaptation) on a single or multi-GPU system:

```bash
export NGPUS=`nvidia-smi -L | wc -l`
torchrun --nproc_per_node=$NGPUS finetune.py \
    --base_model=h2oai/h2ogpt-oasst1-512-20b \
    --data_path=h2oai/h2ogpt-oig-oasst1-instruct-cleaned-v2 \
    --output_dir=h2ogpt_lora_weights
```

### Memory Optimization Options

For GPUs with limited memory, use these options:
- `--train_4bit=True` or `--train_8bit=True`: Enable quantized training
- `--micro_batch_size=1`: Reduce per-device batch size
- `--batch_size=$NGPUS`: Set overall batch size to number of GPUs
- `--cutoff_len=256`: Reduce maximum sequence length

### Key Fine-Tuning Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `base_model` | Pre-trained model to fine-tune | `h2oai/h2ogpt-4096-llama2-7b` |
| `data_path` | Path to dataset (local or HF) | `h2oai/openassistant_oasst1_h2ogpt` |
| `prompt_type` | Format of prompts in dataset | `plain` |
| `output_dir` | Directory to save fine-tuned model | Auto-generated |
| `batch_size` | Total batch size across all GPUs | `128` |
| `micro_batch_size` | Batch size per GPU | `4` |
| `num_epochs` | Number of training epochs | `1` |
| `learning_rate` | Learning rate | `3e-4` |
| `lora_r` | LoRA rank parameter | `8` |
| `lora_alpha` | LoRA alpha parameter | `16` |
| `cutoff_len` | Maximum sequence length | `512` |

Sources: [docs/FINETUNE.md:72-96](), [finetune.py:30-105](), [finetune.py:641-675]()

## Fine-Tuning Process Flow

The fine-tuning process involves several steps from data preparation to model usage.

```mermaid
sequenceDiagram
    participant User
    participant Data as Data Preparation
    participant FT as Fine-Tuning Script
    participant HF as Hugging Face
    participant Model as LLM Model
    participant Eval as Evaluation
    
    User->>Data: Prepare instruction dataset
    Data->>FT: Submit data path
    
    User->>FT: Configure fine-tuning parameters
    FT->>HF: Request base model
    HF->>FT: Download model weights
    
    FT->>Model: Initialize model for fine-tuning
    FT->>Model: Apply LoRA configuration
    FT->>Model: Prepare for training (quantization if needed)
    
    loop For each batch in dataset
        FT->>Data: Load batch
        Data->>FT: Return formatted examples
        FT->>Model: Forward pass
        Model->>FT: Calculate loss
        FT->>Model: Backward pass & update weights
        
        alt If validation step
            FT->>Eval: Run validation
            Eval->>FT: Return metrics
        end
    end
    
    FT->>Model: Save fine-tuned weights
    User->>Model: Load for inference
```

Sources: [finetune.py:520-575](), [docs/FINETUNE.md:89-96]()

## LoRA Fine-Tuning Architecture

h2oGPT primarily uses LoRA (Low-Rank Adaptation) for efficient fine-tuning, which significantly reduces the number of trainable parameters.

```mermaid
flowchart TD
    subgraph "LoRA Architecture"
        direction TB
        Input["Input"] --> PreTrained["Pre-Trained Weight Matrix\n(Frozen)"]
        Input --> LoRADown["LoRA Down-Projection\n(Trainable)"]
        LoRADown --> LoRAUp["LoRA Up-Projection\n(Trainable)"]
        PreTrained --> Addition["+ Addition"]
        LoRAUp --> Addition
        Addition --> Output["Output"]
    end
    
    subgraph "h2oGPT Implementation"
        LoraConfig["LoraConfig\nr, alpha, target_modules"] --> get_peft_model["get_peft_model()"]
        get_peft_model --> PeftModel["PeftModel"]
        PeftModel -- "Trainable modules" --> Trainer["Trainer"]
    end
    
    subgraph "Memory Benefits"
        FullFT["Full Fine-Tuning\n(All weights)"] -- "vs" --> LoRAFT["LoRA Fine-Tuning\n(~0.1% weights)"]
        LoRAFT --> MemReduction["Memory Reduction\n>10x"]
    end
```

Sources: [finetune.py:219-267](), [docs/FINETUNE.md:6-9]()

## Using Fine-Tuned Models

After fine-tuning, you can use your model for inference with the standard h2oGPT interface.

### Starting a Chatbot with Fine-Tuned Weights

```bash
python generate.py --load_8bit=True --base_model=h2oai/h2ogpt-oasst1-512-20b --lora_weights=h2ogpt_lora_weights --prompt_type=human_bot
```

For machines with less memory, use `--load_4bit=True` instead of `--load_8bit=True`.

### Ensuring Prompt Consistency

For optimal results, use the same prompt format (`--prompt_type`) that was used during fine-tuning. This ensures the model receives inputs in the format it was trained to process.

Sources: [docs/FINETUNE.md:89-96]()

## Multi-GPU Training

h2oGPT supports distributed training across multiple GPUs using PyTorch's distributed training capabilities.

### Single Node Multi-GPU

```bash
WORLD_SIZE=4 CUDA_VISIBLE_DEVICES="0,1,2,3" torchrun --nproc_per_node=4 finetune.py \
    --base_model='h2oai/h2ogpt-oig-oasst1-512-6_9b' \
    --data_path=data/config.json \
    --prompt_type='dai_faq' \
    --run_id=13 \
    --batch_size=16 \
    --micro_batch_size=4 \
    --num_epochs=100 \
    --val_set_size=0
```

### Multi-Node Training

For larger models, h2oGPT supports training across multiple machines:

```bash
# On first node (master)
NCCL_P2P_LEVEL=LOC WORLD_SIZE=7 CUDA_VISIBLE_DEVICES="0,1,2" torchrun --node_rank 0 \
    --nproc_per_node=3 --master_port=1234 --nnodes=3 --master_addr=10.10.10.2 \
    finetune.py --data_path=merged_data.json --micro_batch_size=1 --batch_size=7

# On second node
NCCL_P2P_LEVEL=LOC WORLD_SIZE=7 CUDA_VISIBLE_DEVICES="0,1" torchrun --node_rank 1 \
    --nproc_per_node=2 --master_port=1234 --nnodes=3 --master_addr=10.10.10.2 \
    finetune.py --data_path=merged_data.json --micro_batch_size=1 --batch_size=7

# On third node
NCCL_P2P_LEVEL=LOC WORLD_SIZE=7 CUDA_VISIBLE_DEVICES="0,1" torchrun --node_rank 2 \
    --nproc_per_node=2 --master_port=1234 --nnodes=3 --master_addr=10.10.10.2 \
    finetune.py --data_path=merged_data.json --micro_batch_size=1 --batch_size=7
```

Sources: [finetune.py:645-666]()

## Monitoring and Evaluation

h2oGPT supports monitoring training progress and evaluating model performance with various tools.

### Logging and Metrics

The fine-tuning script supports:
- TensorBoard for tracking training metrics
- Neptune for experiment tracking
- Standard console logging

Metrics can be computed during evaluation, including:
- BLEU
- ROUGE
- SACREBLEU
- METEOR

```mermaid
flowchart LR
    subgraph "Evaluation System"
        Trainer["Trainer"] --> compute_metrics["compute_metrics()"]
        compute_metrics --> Metrics["Evaluation Metrics"]
        Metrics --> TensorBoard["TensorBoard"]
        Metrics --> Neptune["Neptune"]
        Metrics --> Console["Console Output"]
    end
    
    subgraph "Metric Types"
        Metrics --> BLEU["BLEU Score"]
        Metrics --> ROUGE["ROUGE Score"]
        Metrics --> SACREBLEU["SACREBLEU Score"]
        Metrics --> METEOR["METEOR Score"]
    end
    
    subgraph "Evaluation Settings"
        eval_steps["eval_steps"] --> Trainer
        val_set_size["val_set_size"] --> Trainer
        val_metrics["val_metrics"] --> compute_metrics
    end
```

Sources: [finetune.py:433-511](), [finetune.py:293-307](), [finetune.py:520-575]()

## Best Practices for Fine-Tuning

### Data Quality

- **Data quality** matters more than quantity for fine-tuning
- **Clean and consistent formatting** is essential
- **Diverse examples** help improve generalization
- **Well-structured tasks** lead to better learning

### Hyperparameters

- Start with **smaller learning rates** (1e-4 to 5e-5) for stable training
- For LoRA, begin with **r=8, alpha=16** and adjust if needed
- Set **cutoff_len** to accommodate your typical input/output pairs
- **Batch size** should be maximized within memory constraints

### Process

- **Validate regularly** during training to catch overfitting early
- **Save checkpoints** throughout training 
- **Evaluate** the model on realistic examples similar to intended use
- **Train in stages** for complex tasks, starting with general knowledge and refining with specific examples

Sources: [docs/FINETUNE.md:6-9](), [finetune.py:30-105]()

## Troubleshooting

Common issues and solutions when fine-tuning h2oGPT models:

| Issue | Possible Causes | Solutions |
|-------|-----------------|-----------|
| Out of memory errors | Model too large, batch size too high | Use `--train_4bit=True`, reduce `--micro_batch_size`, enable `--gradient_checkpointing` |
| Poor performance | Learning rate issues, data quality problems | Try different learning rates, improve data quality, increase training time |
| Slow training | Hardware limitations, inefficient settings | Enable mixed precision with `--bf16=True` or `--fp16=True`, use `--group_by_length=True` |
| Overfitting | Too much training, small dataset | Reduce epochs, increase dataset size, add regularization with higher `--lora_dropout` |
| Model doesn't follow instructions | Prompt format mismatch | Ensure `--prompt_type` during training matches inference |
| CUDA errors | Version mismatches, driver issues | Check CUDA versions, update drivers, verify PyTorch compatibility |

Sources: [finetune.py:105-166](), [finetune.py:432-475]()

## Fine-Tuning Code Architecture

The fine-tuning system is implemented primarily in `finetune.py`, with several key components:

```mermaid
classDiagram
    class train {
        +save_code: bool
        +run_id: int
        +base_model: str
        +data_path: str
        +prompt_type: str
        +output_dir: str
        +lora_weights: str
        +batch_size: int
        +micro_batch_size: int
        +...()
        +Run fine-tuning process()
    }
    
    class generate_and_tokenize_prompt {
        +data_point: dict
        +prompt_type: str
        +train_on_inputs: bool
        +add_eos_token: bool
        +cutoff_len: int
        +tokenizer: object
        +Generate full prompt()
        +Tokenize prompt()
        +Apply labels for loss()
    }
    
    class tokenize {
        +prompt: str
        +tokenizer: object
        +cutoff_len: int
        +add_eos_token: bool
        +Convert text to tokens()
    }
    
    class compute_metrics {
        +eval_preds: object
        +Calculate evaluation metrics()
        +Return metrics dict()
    }
    
    train --> generate_and_tokenize_prompt: uses
    generate_and_tokenize_prompt --> tokenize: calls
    train --> compute_metrics: uses for evaluation
```

Sources: [finetune.py:30-575](), [finetune.py:579-637]()

---

