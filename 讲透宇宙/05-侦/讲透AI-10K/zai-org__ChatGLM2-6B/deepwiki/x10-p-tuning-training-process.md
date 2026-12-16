<!-- source: DeepWiki mcp.deepwiki.com · repo zai-org/ChatGLM2-6B · extra page P-Tuning Training Process · fetched 2026-11-19 -->

# P-Tuning Training Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ptuning/README.md](ptuning/README.md)
- [ptuning/main.py](ptuning/main.py)
- [ptuning/trainer.py](ptuning/trainer.py)

</details>



## Purpose and Scope

This page documents the P-Tuning v2 training pipeline implemented in the `ptuning/` directory. It covers the training configuration, model initialization, dataset processing, and checkpoint generation specific to parameter-efficient fine-tuning.

For information about evaluating trained P-Tuning checkpoints and deploying them in production, see [P-Tuning Evaluation & Deployment](#4.1.2). For full parameter fine-tuning using DeepSpeed, see [Full Fine-Tuning with DeepSpeed](#4.2). For custom dataset preparation, see [Custom Datasets & Data Format](#4.3).

---

## Training Configuration Parameters

P-Tuning v2 training is controlled by several key parameters that determine memory usage, training efficiency, and model behavior.

### Core Parameters

| Parameter | Purpose | Default/Example | Impact |
|-----------|---------|-----------------|--------|
| `PRE_SEQ_LEN` | Length of soft prompt prefix | 128 | Number of trainable prefix tokens added before input |
| `LR` | Learning rate | 2e-2 | Controls optimization step size |
| `quantization_bit` | Model quantization level | 4, 8, or None (FP16) | Memory footprint vs precision trade-off |
| `per_device_train_batch_size` | Batch size per GPU | 1 | Samples processed per forward pass |
| `gradient_accumulation_steps` | Gradient accumulation steps | 16 | Effective batch size multiplier |

### Memory vs Performance Trade-offs

The combination of `quantization_bit`, `per_device_train_batch_size`, and `gradient_accumulation_steps` determines memory requirements:

- **INT4 + batch_size=1 + accumulation=16**: Minimum 6.7GB VRAM, effective batch size 16
- **FP16 + batch_size=2 + accumulation=8**: Higher memory (~13GB+), same effective batch size 16
- **INT8**: Middle ground at ~8GB VRAM

Effective batch size = `per_device_train_batch_size × gradient_accumulation_steps × num_gpus`

**Sources:** [ptuning/README.md:33-35]()

---

## Training Pipeline Architecture

The following diagram illustrates the complete training flow from configuration to checkpoint generation:

```mermaid
flowchart TD
    TrainScript["train.sh<br/>Configuration Entry Point"]
    MainPy["main.py<br/>Training Orchestration"]
    
    TrainScript -->|"PRE_SEQ_LEN, LR,<br/>quantization_bit"| MainPy
    
    subgraph "Argument Parsing"
        ModelArgs["ModelArguments<br/>model_name_or_path,<br/>pre_seq_len,<br/>quantization_bit"]
        DataArgs["DataTrainingArguments<br/>train_file,<br/>validation_file,<br/>max_source_length"]
        TrainArgs["Seq2SeqTrainingArguments<br/>output_dir,<br/>learning_rate,<br/>per_device_train_batch_size"]
    end
    
    MainPy --> ModelArgs
    MainPy --> DataArgs
    MainPy --> TrainArgs
    
    subgraph "Model Initialization"
        AutoConfig["AutoConfig.from_pretrained()<br/>+ config.pre_seq_len<br/>+ config.prefix_projection"]
        AutoModel["AutoModel.from_pretrained()<br/>Loads ChatGLM2-6B"]
        Quantize["model.quantize(bit)<br/>INT4/INT8 quantization"]
        HalfPrec["model.half()<br/>prefix_encoder.float()"]
    end
    
    ModelArgs --> AutoConfig
    AutoConfig --> AutoModel
    AutoModel --> Quantize
    Quantize --> HalfPrec
    
    subgraph "Data Processing"
        LoadDataset["load_dataset(extension)<br/>JSON/JSONL files"]
        PreprocTrain["preprocess_function_train()<br/>Tokenize prompt + response"]
        PreprocEval["preprocess_function_eval()<br/>Tokenize for evaluation"]
    end
    
    DataArgs --> LoadDataset
    LoadDataset --> PreprocTrain
    LoadDataset --> PreprocEval
    
    subgraph "Training Execution"
        Seq2SeqTrainer["Seq2SeqTrainer<br/>save_changed=True"]
        GradCheckpoint["gradient_checkpointing_enable()<br/>Memory optimization"]
        TrainLoop["trainer.train()<br/>Forward + backward passes"]
    end
    
    HalfPrec --> Seq2SeqTrainer
    PreprocTrain --> Seq2SeqTrainer
    TrainArgs --> Seq2SeqTrainer
    Seq2SeqTrainer --> GradCheckpoint
    GradCheckpoint --> TrainLoop
    
    subgraph "Checkpoint Output"
        PrefixSave["PrefixTrainer._save()<br/>Filters trainable params"]
        PrefixEncoder["pytorch_model.bin<br/>Only PrefixEncoder weights"]
        TrainingArgsFile["training_args.bin<br/>Training configuration"]
    end
    
    TrainLoop --> PrefixSave
    PrefixSave --> PrefixEncoder
    PrefixSave --> TrainingArgsFile
```

**Sources:** [ptuning/main.py:49-361](), [ptuning/trainer.py:32-70]()

---

## Model Initialization and Configuration

### Loading Base Model with P-Tuning Configuration

The model initialization process configures the ChatGLM2-6B base model for P-Tuning v2 by adding the `PrefixEncoder` component:

```python
# Configuration setup
config = AutoConfig.from_pretrained(model_args.model_name_or_path, trust_remote_code=True)
config.pre_seq_len = model_args.pre_seq_len  # e.g., 128
config.prefix_projection = model_args.prefix_projection  # Usually False
```

The `pre_seq_len` parameter determines the number of trainable prefix tokens that will be prepended to the input. This is typically set to 128, which adds only ~0.1% trainable parameters to the 6B parameter base model.

**Sources:** [ptuning/main.py:106-108]()

### Quantization Application

After loading the base model, quantization is applied to reduce memory footprint while keeping the `PrefixEncoder` trainable:

```python
model = AutoModel.from_pretrained(model_args.model_name_or_path, config=config, trust_remote_code=True)

if model_args.quantization_bit is not None:
    print(f"Quantized to {model_args.quantization_bit} bit")
    model = model.quantize(model_args.quantization_bit)  # INT4 or INT8
```

**Sources:** [ptuning/main.py:123-127]()

### Mixed Precision Setup

P-Tuning v2 uses a mixed precision strategy where the base model is converted to FP16/BF16 while the `PrefixEncoder` remains in FP32 for numerical stability:

```python
if model_args.pre_seq_len is not None:
    # P-tuning v2: Base model in half precision, PrefixEncoder in float
    model = model.half()
    model.transformer.prefix_encoder.float()
else:
    # Full fine-tuning: All parameters in float
    model = model.float()
```

This approach maintains training stability for the prefix parameters while reducing memory for the frozen base model.

**Sources:** [ptuning/main.py:128-134]()

---

## Dataset Preprocessing

### Training Data Preprocessing

The training preprocessing function tokenizes the prompt and response separately, then concatenates them with appropriate masking:

```mermaid
flowchart LR
    subgraph "Input Data"
        Prompt["prompt_column<br/>(query text)"]
        Response["response_column<br/>(target text)"]
        History["history_column<br/>(optional dialogue)"]
    end
    
    subgraph "Tokenization"
        BuildPrompt["tokenizer.build_prompt()<br/>Formats query + history"]
        EncodePrompt["tokenizer.encode(prompt)<br/>→ a_ids"]
        EncodeResponse["tokenizer.encode(answer)<br/>→ b_ids"]
    end
    
    Prompt --> BuildPrompt
    History --> BuildPrompt
    BuildPrompt --> EncodePrompt
    Response --> EncodeResponse
    
    subgraph "Sequence Construction"
        Concat["input_ids = a_ids + b_ids + [eos]"]
        Labels["labels = [pad] * len(a_ids) + b_ids + [eos]"]
        Padding["Pad to max_seq_length"]
    end
    
    EncodePrompt --> Concat
    EncodeResponse --> Concat
    EncodePrompt --> Labels
    EncodeResponse --> Labels
    Concat --> Padding
    Labels --> Padding
    
    Padding --> Output["model_inputs<br/>{input_ids, labels}"]
```

The key aspect is that labels are masked with `pad_token_id` (or -100 if `ignore_pad_token_for_loss=True`) for the prompt portion, ensuring the model only learns to generate the response:

```python
context_length = len(a_ids)  # Length of tokenized prompt
input_ids = a_ids + b_ids + [tokenizer.eos_token_id]
labels = [tokenizer.pad_token_id] * context_length + b_ids + [tokenizer.eos_token_id]

# Replace pad tokens with -100 to ignore in loss calculation
if data_args.ignore_pad_token_for_loss:
    labels = [(l if l != tokenizer.pad_token_id else -100) for l in labels]
```

**Sources:** [ptuning/main.py:180-213]()

### Evaluation Data Preprocessing

For evaluation, the preprocessing is simpler as it separates inputs and labels for generation metrics:

```python
def preprocess_function_eval(examples):
    inputs, targets = [], []
    for i in range(len(examples[prompt_column])):
        query = examples[prompt_column][i]
        history = examples[history_column][i] if history_column is not None else None
        prompt = tokenizer.build_prompt(query, history)
        inputs.append(prompt)
        targets.append(examples[response_column][i])
    
    model_inputs = tokenizer(inputs, max_length=data_args.max_source_length, 
                            truncation=True, padding=True)
    labels = tokenizer(text_target=targets, max_length=max_target_length, truncation=True)
    model_inputs["labels"] = labels["input_ids"]
    return model_inputs
```

**Sources:** [ptuning/main.py:158-178]()

---

## Training Execution

### Trainer Configuration

The training process uses a custom `Seq2SeqTrainer` with `save_changed=True` to ensure only `PrefixEncoder` parameters are saved:

```python
trainer = Seq2SeqTrainer(
    model=model,
    args=training_args,
    train_dataset=train_dataset if training_args.do_train else None,
    eval_dataset=eval_dataset if training_args.do_eval else None,
    tokenizer=tokenizer,
    data_collator=data_collator,
    compute_metrics=compute_metrics if training_args.predict_with_generate else None,
    save_changed=model_args.pre_seq_len is not None  # True for P-Tuning
)
```

**Sources:** [ptuning/main.py:330-339]()

### Memory Optimization Techniques

Before training, two key optimizations are enabled:

```python
model.gradient_checkpointing_enable()  # Reduces memory by recomputing activations
model.enable_input_require_grads()     # Ensures gradients flow to prefix encoder
train_result = trainer.train(resume_from_checkpoint=checkpoint)
```

**Gradient Checkpointing** trades computation for memory by not storing intermediate activations during forward pass, instead recomputing them during backward pass. This is critical for fitting training in limited VRAM.

**Sources:** [ptuning/main.py:348-350]()

---

## Checkpoint Saving Mechanism

### PrefixTrainer Selective Saving

The `PrefixTrainer` class extends the standard HuggingFace `Trainer` to implement selective parameter saving:

```mermaid
flowchart TD
    SaveCall["trainer.save_model()"]
    CheckFlag{"save_changed<br/>== True?"}
    
    SaveCall --> CheckFlag
    
    CheckFlag -->|"Yes (P-Tuning)"| FilterParams["Filter state_dict<br/>Keep only requires_grad=True"]
    CheckFlag -->|"No (Full FT)"| SaveAll["Save all parameters"]
    
    FilterParams --> ExtractPrefix["Extract PrefixEncoder<br/>parameters only"]
    ExtractPrefix --> SavePrefixBin["Save pytorch_model.bin<br/>(~1% of model size)"]
    
    SaveAll --> SaveFullBin["Save pytorch_model.bin<br/>(full model weights)"]
    
    SavePrefixBin --> SaveTokenizer["Save tokenizer"]
    SaveFullBin --> SaveTokenizer
    SaveTokenizer --> SaveTrainArgs["Save training_args.bin"]
```

The filtering logic in `PrefixTrainer._save()`:

```python
if self.save_changed:
    print("Saving PrefixEncoder")
    state_dict = self.model.state_dict()
    filtered_state_dict = {}
    for k, v in self.model.named_parameters():
        if v.requires_grad:  # Only trainable parameters
            filtered_state_dict[k] = state_dict[k]
    self.model.save_pretrained(output_dir, state_dict=filtered_state_dict)
else:
    print("Saving the whole model")
    self.model.save_pretrained(output_dir, state_dict=state_dict)
```

This ensures P-Tuning checkpoints contain only the `transformer.prefix_encoder.*` parameters, typically around 30-60MB for `PRE_SEQ_LEN=128` compared to ~12GB for the full model.

**Sources:** [ptuning/trainer.py:37-70]()

---

## Checkpoint Structure

A P-Tuning checkpoint directory contains the following files:

```
output/adgen-chatglm2-6b-pt-128-2e-2/checkpoint-{step}/
├── pytorch_model.bin          # PrefixEncoder weights only (~30-60MB)
├── training_args.bin           # Serialized training arguments
├── trainer_state.json          # Training state (loss, steps, etc.)
├── optimizer.pt                # Optimizer state
├── scheduler.pt                # Learning rate scheduler state
├── rng_state.pth              # Random number generator state
└── tokenizer files...          # Tokenizer config and vocabulary
```

The `pytorch_model.bin` file contains only parameters with `requires_grad=True`, which in P-Tuning v2 are exclusively the `PrefixEncoder` parameters. The base ChatGLM2-6B model is **not** included in the checkpoint and must be loaded separately during inference.

**Sources:** [ptuning/trainer.py:53-62](), [ptuning/README.md:49-54]()

---

## Evaluation Metrics

During and after training, the model is evaluated using Chinese-specific metrics:

### ROUGE and BLEU Computation

```python
def compute_metrics(eval_preds):
    preds, labels = eval_preds
    decoded_preds = tokenizer.batch_decode(preds, skip_special_tokens=True)
    decoded_labels = tokenizer.batch_decode(labels, skip_special_tokens=True)
    
    score_dict = {"rouge-1": [], "rouge-2": [], "rouge-l": [], "bleu-4": []}
    
    for pred, label in zip(decoded_preds, decoded_labels):
        hypothesis = list(jieba.cut(pred))      # Chinese word segmentation
        reference = list(jieba.cut(label))
        
        rouge = Rouge()
        scores = rouge.get_scores(' '.join(hypothesis), ' '.join(reference))
        # ... accumulate scores
        
        bleu_score = sentence_bleu([list(label)], list(pred), 
                                   smoothing_function=SmoothingFunction().method3)
```

| Metric | Purpose | Range |
|--------|---------|-------|
| ROUGE-1 | Unigram overlap | 0-100 |
| ROUGE-2 | Bigram overlap | 0-100 |
| ROUGE-L | Longest common subsequence | 0-100 |
| BLEU-4 | 4-gram precision with brevity penalty | 0-100 |

These metrics use `jieba` for Chinese word segmentation to properly tokenize Chinese text before comparison.

**Sources:** [ptuning/main.py:288-318]()

---

## Training Script Entry Point

The `train.sh` script provides a convenient wrapper for launching P-Tuning training:

```bash
PRE_SEQ_LEN=128
LR=2e-2
NUM_GPUS=1

torchrun --standalone --nnodes=1 --nproc-per-node=$NUM_GPUS main.py \
    --do_train \
    --train_file AdvertiseGen/train.json \
    --validation_file AdvertiseGen/dev.json \
    --preprocessing_num_workers 10 \
    --prompt_column content \
    --response_column summary \
    --overwrite_cache \
    --model_name_or_path THUDM/chatglm2-6b \
    --output_dir output/adgen-chatglm2-6b-pt-$PRE_SEQ_LEN-$LR \
    --overwrite_output_dir \
    --max_source_length 64 \
    --max_target_length 128 \
    --per_device_train_batch_size 1 \
    --per_device_eval_batch_size 1 \
    --gradient_accumulation_steps 16 \
    --predict_with_generate \
    --max_steps 3000 \
    --logging_steps 10 \
    --save_steps 1000 \
    --learning_rate $LR \
    --pre_seq_len $PRE_SEQ_LEN \
    --quantization_bit 4
```

Key parameter explanations:
- `--pre_seq_len 128`: Adds 128 trainable prefix tokens
- `--quantization_bit 4`: Quantizes base model to INT4 (6.7GB VRAM)
- `--gradient_accumulation_steps 16`: Effective batch size = 1 × 16 = 16
- `--max_steps 3000`: Total training iterations
- `--save_steps 1000`: Save checkpoint every 1000 steps

**Sources:** [ptuning/README.md:27-37]()

---

## Training Process Summary

The complete P-Tuning v2 training workflow:

1. **Configuration**: Set `PRE_SEQ_LEN`, learning rate, and quantization level
2. **Model Loading**: Load ChatGLM2-6B with `PrefixEncoder` configuration
3. **Quantization**: Apply INT4/INT8 quantization to base model (optional)
4. **Precision Setup**: Convert base to FP16, keep `PrefixEncoder` in FP32
5. **Data Processing**: Tokenize and mask prompt-response pairs
6. **Training**: Run gradient-checkpointed training with only `PrefixEncoder` parameters trainable
7. **Checkpoint Saving**: Save only `PrefixEncoder` weights (~0.1% of model size)
8. **Evaluation**: Compute ROUGE and BLEU metrics on validation set

This process enables fine-tuning ChatGLM2-6B with as little as 6.7GB VRAM while maintaining competitive performance on downstream tasks.

**Sources:** [ptuning/main.py:49-402](), [ptuning/trainer.py:32-70](), [ptuning/README.md:1-46]()

---

