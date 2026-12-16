<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/xtreme · page 4 Model Architectures and Training · fetched 2026-11-24 -->

# Model Architectures and Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/train_pawsx.sh](scripts/train_pawsx.sh)
- [third_party/run_retrieval_qa.py](third_party/run_retrieval_qa.py)
- [third_party/run_tag.py](third_party/run_tag.py)

</details>



This document provides an overview of the model architectures supported by the XTREME benchmark and the training patterns used across different task types. The XTREME repository supports three families of pre-trained multilingual models (BERT, XLM, XLM-RoBERTa) and employs different training strategies depending on the task category.

For detailed information on:
- Specific model architectures and tokenization, see [Supported Model Architectures](#4.1)
- Retrieval model training pipelines, see [Retrieval Model Training](#4.2)
- Standard fine-tuning procedures for classification/tagging/QA tasks, see [Standard Fine-tuning](#4.3)

## Supported Model Families

The XTREME benchmark supports three pre-trained multilingual model families. These models are selected because they are trained on multilingual data and can perform zero-shot cross-lingual transfer.

| Model Family | Supported Variants | Model Type Identifier |
|--------------|-------------------|----------------------|
| BERT | `bert-base-multilingual-cased` | `bert` |
| XLM | `xlm-mlm-100-1280`, `xlm-mlm-tlm-xnli15-1024` | `xlm` |
| XLM-RoBERTa | `xlm-roberta-base`, `xlm-roberta-large` | `xlmr` |

**Sources:** [README.md:47](), [scripts/train_pawsx.sh:17-37]()

### MODEL_CLASSES Abstraction Pattern

The codebase uses a `MODEL_CLASSES` dictionary pattern to abstract model-specific implementations. This allows the same training code to work with different model architectures by mapping a model type string to its configuration class, model class, and tokenizer class.

**Standard Tasks (Classification, Tagging, QA):**

```python
MODEL_CLASSES = {
  "bert": (BertConfig, BertForTokenClassification, BertTokenizer),
  "xlm": (XLMConfig, XLMForTokenClassification, XLMTokenizer),
  "xlmr": (XLMRobertaConfig, XLMRobertaForTokenClassification, XLMRobertaTokenizer),
}
```

**Retrieval Tasks:**

```python
MODEL_CLASSES = {
  "bert-retrieval": (BertConfig, BertForRetrieval, BertTokenizer),
  "xlmr-retrieval": (XLMRobertaConfig, XLMRobertaForRetrieval, XLMRobertaTokenizer),
}
```

**Sources:** [third_party/run_tag.py:64-68](), [third_party/run_retrieval_qa.py:58-62]()

## Model Architecture Overview

```mermaid
graph TB
    subgraph PretrainedModels["Pre-trained Multilingual Models"]
        BERT["bert-base-<br/>multilingual-cased"]
        XLM["xlm-mlm-100-1280<br/>xlm-mlm-tlm-xnli15-1024"]
        XLMR["xlm-roberta-base<br/>xlm-roberta-large"]
    end
    
    subgraph TaskSpecificHeads["Task-Specific Model Heads"]
        BertCLS["BertForSequenceClassification"]
        BertTOK["BertForTokenClassification"]
        BertQA["BertForQuestionAnswering"]
        XLMCLS["XLMForSequenceClassification"]
        XLMTOK["XLMForTokenClassification"]
        XLMQA["XLMForQuestionAnswering"]
        XLMRCLS["XLMRobertaForSequenceClassification"]
        XLMRTOK["XLMRobertaForTokenClassification"]
        XLMRQA["XLMRobertaForQuestionAnswering"]
    end
    
    subgraph RetrievalHeads["Retrieval Model Variants"]
        BertRET["BertForRetrieval"]
        XLMRRET["XLMRobertaForRetrieval"]
    end
    
    subgraph Tasks["Task Categories"]
        CLS["Classification<br/>XNLI, PAWS-X, XCOPA"]
        TAG["Tagging<br/>UD-POS, PAN-X"]
        QA["Question Answering<br/>XQuAD, MLQA, TyDiQA"]
        RET["Retrieval<br/>LAReQA, Mewsli-X"]
    end
    
    BERT --> BertCLS
    BERT --> BertTOK
    BERT --> BertQA
    BERT --> BertRET
    
    XLM --> XLMCLS
    XLM --> XLMTOK
    XLM --> XLMQA
    
    XLMR --> XLMRCLS
    XLMR --> XLMRTOK
    XLMR --> XLMRQA
    XLMR --> XLMRRET
    
    BertCLS --> CLS
    XLMCLS --> CLS
    XLMRCLS --> CLS
    
    BertTOK --> TAG
    XLMTOK --> TAG
    XLMRTOK --> TAG
    
    BertQA --> QA
    XLMQA --> QA
    XLMRQA --> QA
    
    BertRET --> RET
    XLMRRET --> RET
```

**Model Architecture Selection Diagram**: Shows how pre-trained models are adapted with task-specific heads. Standard tasks use classification/tagging/QA heads from Transformers library, while retrieval tasks use custom dual-encoder heads.

**Sources:** [third_party/run_tag.py:64-68](), [third_party/run_retrieval_qa.py:58-62](), [README.md:47]()

## Tokenization Strategy by Model

Each model family has specific tokenization requirements that affect how inputs are preprocessed:

| Model | Tokenizer | Case Sensitivity | Token Type IDs | Language IDs | Special Tokens |
|-------|-----------|------------------|----------------|--------------|----------------|
| BERT | `BertTokenizer` | Case-sensitive | Required | Not used | `[CLS]`, `[SEP]` |
| XLM | `XLMTokenizer` | Optional (via `--do_lower_case`) | Optional | Required for XLM | `<s>`, `</s>` |
| XLM-RoBERTa | `XLMRobertaTokenizer` | Required (via `--do_lower_case`) | Not used | Not used | `<s>`, `</s>` |

**Key Differences:**

- **BERT**: Uses `token_type_ids` to distinguish between segments in sentence pairs. Does not require lowercasing.
- **XLM**: Uses `langs` parameter to specify language IDs. Supports optional lowercasing.
- **XLM-RoBERTa**: Does not use token type IDs. Requires `--do_lower_case` flag for proper operation. Uses RoBERTa-style special tokens.

**Sources:** [scripts/train_pawsx.sh:29-37](), [third_party/run_tag.py:151](), [third_party/run_retrieval_qa.py:188-191]()

## Training Configuration

```mermaid
graph LR
    subgraph InputArgs["Command-line Arguments"]
        MODEL["--model_name_or_path<br/>bert-base-multilingual-cased"]
        MTYPE["--model_type<br/>bert/xlm/xlmr"]
        TASK["--task_name<br/>pawsx/xnli/etc"]
    end
    
    subgraph Selection["Model Selection Logic"]
        LOOKUP["MODEL_CLASSES[model_type]"]
        CONFIG["config_class"]
        MCLASS["model_class"]
        TCLASS["tokenizer_class"]
    end
    
    subgraph Loading["Model Initialization"]
        LOADCFG["config_class.from_pretrained()"]
        LOADTOK["tokenizer_class.from_pretrained()"]
        LOADMOD["model_class.from_pretrained()"]
    end
    
    subgraph Training["Training Setup"]
        OPTIMIZER["AdamW optimizer"]
        SCHEDULER["Linear warmup + decay"]
        TRAIN["Training loop"]
    end
    
    MODEL --> LOOKUP
    MTYPE --> LOOKUP
    LOOKUP --> CONFIG
    LOOKUP --> MCLASS
    LOOKUP --> TCLASS
    
    CONFIG --> LOADCFG
    TCLASS --> LOADTOK
    MCLASS --> LOADMOD
    
    LOADCFG --> LOADMOD
    LOADTOK --> TRAIN
    LOADMOD --> TRAIN
    
    TRAIN --> OPTIMIZER
    TRAIN --> SCHEDULER
```

**Model Loading and Training Flow**: Shows how command-line arguments are used to select and load the appropriate model, tokenizer, and configuration, then set up training.

**Sources:** [third_party/run_tag.py:534-561](), [third_party/run_retrieval_qa.py:609-637]()

## Training Hyperparameters

The repository provides task-specific training scripts that configure hyperparameters based on the model and task. Here are the key hyperparameters:

### Common Hyperparameters

| Parameter | Typical Value | Description |
|-----------|---------------|-------------|
| `learning_rate` | 2e-5 to 5e-5 | Initial learning rate for AdamW |
| `num_train_epochs` | 3 to 5 | Number of training epochs |
| `per_gpu_train_batch_size` | 2 to 8 | Batch size per GPU (adjusted by model size) |
| `gradient_accumulation_steps` | 4 to 16 | Accumulation steps (inversely proportional to batch size) |
| `max_seq_length` | 128 to 384 | Maximum sequence length (task-dependent) |
| `warmup_steps` | 0 | Linear warmup steps |
| `weight_decay` | 0.0 | Weight decay coefficient |
| `adam_epsilon` | 1e-8 | Epsilon for AdamW optimizer |
| `max_grad_norm` | 1.0 | Maximum gradient norm for clipping |

### Model-Specific Batch Size Configuration

Large models require smaller batch sizes and compensate with gradient accumulation:

```python
if [ $MODEL == "xlm-mlm-100-1280" ] || [ $MODEL == "xlm-roberta-large" ]; then
  BATCH_SIZE=2
  GRAD_ACC=16
else
  BATCH_SIZE=8
  GRAD_ACC=4
fi
```

This ensures consistent effective batch size across different model sizes.

**Sources:** [scripts/train_pawsx.sh:25-45](), [third_party/run_tag.py:94-102]()

## Optimizer and Scheduler Configuration

All training scripts use the same optimizer and learning rate scheduler configuration:

### AdamW Optimizer

The optimizer excludes bias and LayerNorm parameters from weight decay:

```python
no_decay = ["bias", "LayerNorm.weight"]
optimizer_grouped_parameters = [
  {
    "params": [p for n, p in model.named_parameters() if not any(nd in n for nd in no_decay)],
    "weight_decay": args.weight_decay,
  },
  {"params": [p for n, p in model.named_parameters() if any(nd in n for nd in no_decay)], "weight_decay": 0.0},
]
optimizer = AdamW(optimizer_grouped_parameters, lr=args.learning_rate, eps=args.adam_epsilon)
```

**Sources:** [third_party/run_tag.py:94-101](), [third_party/run_retrieval_qa.py:93-101]()

### Learning Rate Schedule

Linear warmup with linear decay is used:

```python
scheduler = get_linear_schedule_with_warmup(
  optimizer, num_warmup_steps=args.warmup_steps, num_training_steps=t_total
)
```

The total training steps `t_total` is calculated as:
```
t_total = len(train_dataloader) // gradient_accumulation_steps * num_train_epochs
```

**Sources:** [third_party/run_tag.py:102](), [third_party/run_retrieval_qa.py:102-104]()

## Mixed Precision Training

The codebase supports mixed precision training (FP16) using NVIDIA Apex:

```python
if args.fp16:
  try:
    from apex import amp
  except ImportError:
    raise ImportError("Please install apex from https://www.github.com/nvidia/apex to use fp16 training.")
  model, optimizer = amp.initialize(model, optimizer, opt_level=args.fp16_opt_level)
```

When using FP16, gradient scaling is applied during backpropagation:

```python
if args.fp16:
  with amp.scale_loss(loss, optimizer) as scaled_loss:
    scaled_loss.backward()
else:
  loss.backward()
```

**Sources:** [third_party/run_tag.py:103-108](), [third_party/run_retrieval_qa.py:114-120]()

## Distributed Training Support

Both standard and retrieval training scripts support distributed training:

### GPU Configuration

```python
if args.local_rank == -1 or args.no_cuda:
  device = torch.device("cuda" if torch.cuda.is_available() and not args.no_cuda else "cpu")
  args.n_gpu = torch.cuda.device_count()
else:
  # Distributed training
  torch.cuda.set_device(args.local_rank)
  device = torch.device("cuda", args.local_rank)
  torch.distributed.init_process_group(backend="nccl")
  args.n_gpu = 1
```

### Distributed Data Sampling

```python
train_sampler = RandomSampler(train_dataset) if args.local_rank == -1 else DistributedSampler(train_dataset)
```

### Distributed Model Wrapper

```python
if args.local_rank != -1:
  model = torch.nn.parallel.DistributedDataParallel(
    model, device_ids=[args.local_rank], output_device=args.local_rank, find_unused_parameters=True
  )
```

**Sources:** [third_party/run_tag.py:499-508](), [third_party/run_retrieval_qa.py:576-584]()

## Training Loop Structure

```mermaid
graph TB
    START["Training Start"]
    EPOCH["For each epoch"]
    BATCH["For each batch"]
    FORWARD["Forward pass:<br/>outputs = model(**inputs)"]
    LOSS["Compute loss"]
    BACKWARD["Backward pass"]
    ACCUMULATE["Gradient accumulation"]
    UPDATE["Optimizer step"]
    SCHEDULE["Scheduler step"]
    LOG["Log metrics"]
    SAVE["Save checkpoint"]
    EVAL["Evaluate on dev"]
    
    START --> EPOCH
    EPOCH --> BATCH
    BATCH --> FORWARD
    FORWARD --> LOSS
    LOSS --> BACKWARD
    BACKWARD --> ACCUMULATE
    ACCUMULATE -->|Every N steps| UPDATE
    UPDATE --> SCHEDULE
    SCHEDULE -->|logging_steps| LOG
    SCHEDULE -->|save_steps| SAVE
    SAVE -->|save_only_best| EVAL
    EVAL --> BATCH
    LOG --> BATCH
    BATCH -->|Next batch| BATCH
    BATCH -->|End epoch| EPOCH
    EPOCH -->|End training| END["Training Complete"]
```

**Training Loop Flow**: Shows the structure of the training loop, including forward/backward passes, gradient accumulation, logging, checkpointing, and evaluation.

**Sources:** [third_party/run_tag.py:140-243](), [third_party/run_retrieval_qa.py:173-257]()

## Model Checkpointing

### Checkpoint Saving

Models are saved periodically during training:

```python
if args.local_rank in [-1, 0] and args.save_steps > 0 and global_step % args.save_steps == 0:
  output_dir = os.path.join(args.output_dir, "checkpoint-{}".format(global_step))
  if not os.path.exists(output_dir):
    os.makedirs(output_dir)
  model_to_save = model.module if hasattr(model, "module") else model
  model_to_save.save_pretrained(output_dir)
  tokenizer.save_pretrained(output_dir)
  torch.save(args, os.path.join(output_dir, "training_args.bin"))
```

**Sources:** [third_party/run_tag.py:223-231](), [third_party/run_retrieval_qa.py:233-247]()

### Best Checkpoint Selection

The training scripts support saving only the best checkpoint based on development set performance:

```python
if args.save_only_best_checkpoint:
  result, _ = evaluate(args, model, tokenizer, labels, pad_token_label_id, mode="dev", prefix=global_step, lang=args.train_langs, lang2id=lang2id)
  if result["f1"] > best_score:
    best_score = result["f1"]
    output_dir = os.path.join(args.output_dir, "checkpoint-best")
    best_checkpoint = output_dir
    # Save model
    model_to_save = model.module if hasattr(model, "module") else model
    model_to_save.save_pretrained(output_dir)
```

**Sources:** [third_party/run_tag.py:195-209]()

## Task-Specific Input Formatting

Different task types require different input formatting:

### Standard Tasks (Classification, Tagging, QA)

```python
inputs = {"input_ids": batch[0],
          "attention_mask": batch[1],
          "labels": batch[3]}

if args.model_type != "distilbert":
  inputs["token_type_ids"] = batch[2] if args.model_type in ["bert", "xlnet"] else None

if args.model_type == "xlm":
  inputs["langs"] = batch[4]
```

**Sources:** [third_party/run_tag.py:145-154]()

### Retrieval Tasks

Retrieval tasks encode questions and answers separately:

```python
inputs = {
  "q_input_ids": batch[0],
  "q_attention_mask": batch[1],
  "q_token_type_ids": None if args.model_type == "xlmr-retrieval" else batch[2],
  "a_input_ids": batch[3],
  "a_attention_mask": batch[4],
  "a_token_type_ids": None if args.model_type == "xlmr-retrieval" else batch[5],
}
```

**Sources:** [third_party/run_retrieval_qa.py:185-192]()

## Model Type Determination Flow

```mermaid
graph TD
    INPUT["Model Name<br/>e.g., bert-base-multilingual-cased"]
    
    CHECK1{"Is model<br/>bert-base-*?"}
    CHECK2{"Is model<br/>xlm-mlm-*?"}
    CHECK3{"Is model<br/>xlm-roberta-*?"}
    
    BERT["model_type = 'bert'<br/>No lowercasing"]
    XLM["model_type = 'xlm'<br/>Add --do_lower_case"]
    XLMR["model_type = 'xlmr'<br/>Must use lowercasing"]
    
    LOOKUP["MODEL_CLASSES[model_type]"]
    
    CLASSES["config_class,<br/>model_class,<br/>tokenizer_class"]
    
    INIT["Initialize model,<br/>config, tokenizer"]
    
    INPUT --> CHECK1
    CHECK1 -->|Yes| BERT
    CHECK1 -->|No| CHECK2
    CHECK2 -->|Yes| XLM
    CHECK2 -->|No| CHECK3
    CHECK3 -->|Yes| XLMR
    
    BERT --> LOOKUP
    XLM --> LOOKUP
    XLMR --> LOOKUP
    
    LOOKUP --> CLASSES
    CLASSES --> INIT
```

**Model Type Selection Flow**: Shows how the model type string is determined from the model name and used to look up the appropriate classes.

**Sources:** [scripts/train_pawsx.sh:30-37]()

## Early Stopping

The tagging script supports early stopping based on development set performance:

```python
if args.eval_patience > 0 and patience > args.eval_patience:
  logger.info("early stop! patience={}".format(patience))
  epoch_iterator.close()
  train_iterator.close()
  return global_step, tr_loss / global_step
```

Patience is incremented when the development F1 score does not improve:

```python
if result["f1"] > best_score:
  best_score = result["f1"]
  patience = 0
else:
  patience += 1
```

**Sources:** [third_party/run_tag.py:212-221]()

## Language-Specific Configuration

### XLM Language IDs

XLM models use language embeddings that require `lang2id` mapping:

```python
lang2id = config.lang2id if args.model_type == "xlm" else None
```

During training, language IDs are passed as an additional input:

```python
if args.model_type == "xlm":
  inputs["langs"] = batch[4]
```

**Sources:** [third_party/run_tag.py:554-555](), [third_party/run_tag.py:154]()

### Training Languages

For standard tasks, training can be performed on multiple languages simultaneously:

```bash
--train_langs en
```

The data loader concatenates examples from all specified languages.

**Sources:** [third_party/run_tag.py:479]()

---

