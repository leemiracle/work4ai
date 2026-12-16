<!-- source: DeepWiki mcp.deepwiki.com · repo zai-org/ChatGLM2-6B · page 4 Fine-Tuning · fetched 2026-11-19 -->

# Fine-Tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ptuning/README.md](ptuning/README.md)

</details>



This document covers fine-tuning ChatGLM2-6B for task-specific adaptation. Two fine-tuning methods are available: **P-Tuning v2** (parameter-efficient, training only 0.1% of model parameters) and **full parameter fine-tuning** (training all model weights using DeepSpeed). Both methods support custom datasets in JSON format and multi-turn dialogue scenarios.

For deployment configuration details after fine-tuning, see [Hardware Deployment Configurations](#3.4). For model architecture fundamentals, see [Model Architecture & Technical Details](#6).

**Sources**: [README.md:54](), [ptuning/README.md:1-4]()

---

## Fine-Tuning Architecture Overview

The following diagram illustrates the two fine-tuning pathways and their relationship to training scripts, data formats, and model components:

```mermaid
graph TB
    subgraph "Input Data"
        ADGEN["ADGEN Dataset<br/>AdvertiseGen/"]
        CustomJSON["Custom JSON Dataset<br/>{prompt, response, history}"]
    end
    
    subgraph "Fine-Tuning Methods"
        PTuning["P-Tuning v2<br/>train.sh"]
        FullFT["Full Fine-Tuning<br/>ds_train_finetune.sh"]
        
        PTuning --> PTConfig["PRE_SEQ_LEN=128<br/>quantization_bit=4<br/>per_device_train_batch_size=1"]
        FullFT --> DSConfig["DeepSpeed Configuration<br/>Multi-GPU Training"]
    end
    
    subgraph "Model Components"
        BaseModel["ChatGLM2-6B Base<br/>AutoModel.from_pretrained"]
        PrefixEnc["PrefixEncoder<br/>transformer.prefix_encoder"]
        AllParams["All Model Parameters<br/>6B weights"]
        
        PTConfig --> PrefixEnc
        DSConfig --> AllParams
    end
    
    subgraph "Training Process"
        PrefixEnc --> PTTrain["main.py<br/>Seq2SeqTrainer"]
        AllParams --> FTTrain["main.py<br/>DeepSpeed Engine"]
        
        PTTrain --> PTCheck["PT Checkpoint<br/>pytorch_model.bin<br/>~1% model size"]
        FTTrain --> FTCheck["FT Checkpoint<br/>Complete model<br/>Full 6B weights"]
    end
    
    subgraph "Evaluation & Deployment"
        PTCheck --> PTEval["evaluate.sh<br/>ROUGE + BLEU-4"]
        FTCheck --> FTEval["evaluate_finetune.sh<br/>ROUGE + BLEU-4"]
        
        PTEval --> PTDeploy["Load: Base + PrefixEncoder<br/>web_demo.sh"]
        FTEval --> FTDeploy["Load: Full Checkpoint<br/>AutoModel.from_pretrained"]
    end
    
    ADGEN --> PTuning
    ADGEN --> FullFT
    CustomJSON --> PTuning
    CustomJSON --> FullFT
    BaseModel -.->|frozen| PrefixEnc
    BaseModel -.->|trainable| AllParams
```

**Sources**: [ptuning/README.md:1-48](), [ptuning/train.sh](), [ptuning/ds_train_finetune.sh]()

---

## P-Tuning v2

P-Tuning v2 is a parameter-efficient fine-tuning method that trains only a small `PrefixEncoder` module (0.1% of total parameters) while keeping the base ChatGLM2-6B model frozen. This approach significantly reduces memory requirements and training time.

### Key Characteristics

| Aspect | Specification |
|--------|---------------|
| **Trainable Parameters** | 0.1% of model (PrefixEncoder only) |
| **Minimum VRAM** | 6.7GB (INT4 quantization) |
| **Base Model State** | Frozen (all 6B parameters) |
| **Checkpoint Size** | ~1% of full model size |
| **Training Script** | `train.sh` |
| **Primary Parameters** | `PRE_SEQ_LEN`, `LR`, `quantization_bit` |

**Sources**: [ptuning/README.md:1-2](), [ptuning/README.md:29-36]()

### P-Tuning v2 Training Pipeline

The training pipeline follows this data flow:

```mermaid
graph LR
    subgraph "Data Preparation"
        DataFile["train_file<br/>validation_file<br/>test_file"]
        DataFile --> Tokenizer["AutoTokenizer.from_pretrained<br/>THUDM/chatglm2-6b"]
    end
    
    subgraph "Model Configuration"
        Config["AutoConfig<br/>pre_seq_len=PRE_SEQ_LEN"]
        BaseLoad["AutoModel.from_pretrained<br/>THUDM/chatglm2-6b"]
        Quant["model.quantize(quantization_bit)"]
        
        Config --> BaseLoad
        BaseLoad --> Quant
    end
    
    subgraph "Training Components"
        Quant --> PrefixE["transformer.prefix_encoder<br/>trainable=True"]
        Quant --> BaseParams["model.parameters<br/>requires_grad=False"]
        
        PrefixE --> Trainer["Seq2SeqTrainer<br/>main.py:246-327"]
        Tokenizer --> Trainer
    end
    
    subgraph "Training Configuration"
        TrainArgs["Seq2SeqTrainingArguments<br/>per_device_train_batch_size<br/>gradient_accumulation_steps<br/>learning_rate"]
        TrainArgs --> Trainer
    end
    
    subgraph "Output"
        Trainer --> Checkpoint["output_dir/<br/>pytorch_model.bin<br/>PrefixEncoder weights only"]
    end
```

**Training Script**: [ptuning/train.sh]()

The script executes with the following key parameters:

```bash
PRE_SEQ_LEN=128              # Prefix/prompt length
LR=2e-2                      # Learning rate
quantization_bit=4           # INT4 quantization
per_device_train_batch_size=1
gradient_accumulation_steps=16  # Effective batch size = 16
```

**Memory Optimization**: With `quantization_bit=4` and batch size configuration, minimum VRAM is 6.7GB. To increase training efficiency while maintaining the same effective batch size (16), adjust `per_device_train_batch_size` and `gradient_accumulation_steps` inversely (e.g., batch_size=2 with accumulation=8).

**Sources**: [ptuning/README.md:29-36](), [ptuning/train.sh](), [ptuning/main.py:246-327]()

### Training Arguments and Configuration

The training process uses `Seq2SeqTrainingArguments` configured in [ptuning/main.py:246-276]():

| Argument | Purpose | Example Value |
|----------|---------|---------------|
| `model_name_or_path` | Base model path | `THUDM/chatglm2-6b` |
| `train_file` | Training data path | `AdvertiseGen/train.json` |
| `validation_file` | Validation data path | `AdvertiseGen/dev.json` |
| `prompt_column` | Input field name | `content` |
| `response_column` | Output field name | `summary` |
| `history_column` | Dialogue history field | `history` (optional) |
| `max_source_length` | Max input tokens | 64 |
| `max_target_length` | Max output tokens | 128 |
| `pre_seq_len` | Prefix encoder length | 128 |

**Local Model Loading**: To load from a local path instead of Hugging Face Hub, replace `THUDM/chatglm2-6b` in `train.sh` with your local model directory path.

**Sources**: [ptuning/README.md:37](), [ptuning/main.py:40-145]()

### P-Tuning Evaluation

Evaluation uses Chinese Rouge scores and BLEU-4 metrics via [ptuning/evaluate.sh]():

```bash
--model_name_or_path THUDM/chatglm2-6b
--ptuning_checkpoint $CHECKPOINT_PATH
```

The evaluation script [ptuning/trainer_seq2seq.py:29-120]() implements:
- **Metric Computation**: Chinese Rouge via `rouge_chinese` and BLEU via `nltk.translate.bleu_score`
- **Output Generation**: Results saved to `output/adgen-chatglm2-6b-pt-128-2e-2/generated_predictions.txt`
- **Pre-processing**: Chinese text segmentation using `jieba`

**Critical**: P-Tuning evaluation requires loading **both** the base model and the PrefixEncoder checkpoint, as only the PrefixEncoder weights are saved during training.

**Sources**: [ptuning/README.md:47-63](), [ptuning/trainer_seq2seq.py:29-120](), [ptuning/evaluate.sh]()

### P-Tuning Deployment

Deployment of P-Tuning checkpoints requires special handling since only PrefixEncoder weights are saved:

```mermaid
graph TB
    subgraph "Checkpoint Components"
        BaseModel["Base Model<br/>THUDM/chatglm2-6b"]
        PTCheckpoint["P-Tuning Checkpoint<br/>pytorch_model.bin<br/>PrefixEncoder only"]
    end
    
    subgraph "Loading Process"
        Config["AutoConfig.from_pretrained<br/>pre_seq_len=128"]
        LoadBase["AutoModel.from_pretrained<br/>config=config"]
        LoadPrefix["torch.load(pytorch_model.bin)<br/>filter 'transformer.prefix_encoder.*'"]
        
        Config --> LoadBase
        BaseModel --> LoadBase
        PTCheckpoint --> LoadPrefix
    end
    
    subgraph "State Dict Merging"
        LoadBase --> Model["model.transformer.prefix_encoder"]
        LoadPrefix --> StateDict["new_prefix_state_dict"]
        StateDict --> Model
    end
    
    subgraph "Post-Processing"
        Model --> Quantize["model.quantize(4)<br/>optional"]
        Quantize --> CUDA["model.cuda()"]
        CUDA --> Eval["model.eval()"]
    end
    
    subgraph "Inference"
        Eval --> Chat["model.chat(tokenizer, prompt, history)"]
    end
```

**Deployment Code Pattern** [ptuning/README.md:90-101]():

```python
from transformers import AutoConfig, AutoModel, AutoTokenizer

tokenizer = AutoTokenizer.from_pretrained("THUDM/chatglm2-6b", trust_remote_code=True)

# Load base model with P-Tuning config
config = AutoConfig.from_pretrained("THUDM/chatglm2-6b", trust_remote_code=True, pre_seq_len=128)
model = AutoModel.from_pretrained("THUDM/chatglm2-6b", config=config, trust_remote_code=True)

# Load PrefixEncoder checkpoint
prefix_state_dict = torch.load(os.path.join(CHECKPOINT_PATH, "pytorch_model.bin"))
new_prefix_state_dict = {}
for k, v in prefix_state_dict.items():
    if k.startswith("transformer.prefix_encoder."):
        new_prefix_state_dict[k[len("transformer.prefix_encoder."):]] = v
model.transformer.prefix_encoder.load_state_dict(new_prefix_state_dict)
```

**Web Demo**: Run [ptuning/web_demo.sh]() to launch a Gradio interface with P-Tuning checkpoint loaded. Modify the script to set correct `CHECKPOINT_PATH` and `PRE_SEQ_LEN` values.

**Sources**: [ptuning/README.md:80-125](), [ptuning/web_demo.sh](), [ptuning/web_demo.py]()

---

## Full Fine-Tuning with DeepSpeed

Full parameter fine-tuning trains all 6 billion model parameters using DeepSpeed for distributed training across multiple GPUs.

### DeepSpeed Training Configuration

**Training Script**: [ptuning/ds_train_finetune.sh]()

The script uses DeepSpeed's distributed training infrastructure:

```bash
deepspeed --num_gpus=N main.py \
    --deepspeed deepspeed.json \
    --do_train \
    --train_file $TRAIN_FILE \
    --model_name_or_path THUDM/chatglm2-6b
```

**Key Differences from P-Tuning**:
- **All parameters trainable**: No parameter freezing
- **No quantization during training**: Full precision or mixed precision
- **Multi-GPU required**: DeepSpeed distributes model and gradients
- **Full checkpoint saved**: Complete model weights, not just adapter

**Sources**: [ptuning/README.md:39-45](), [ptuning/ds_train_finetune.sh]()

### Full Fine-Tuning Deployment

Deployment is simpler than P-Tuning since the checkpoint contains the complete model:

```python
from transformers import AutoModel, AutoTokenizer

tokenizer = AutoTokenizer.from_pretrained("THUDM/chatglm2-6b", trust_remote_code=True)

# Load complete fine-tuned model
model = AutoModel.from_pretrained(CHECKPOINT_PATH, trust_remote_code=True)
model = model.quantize(4)  # Optional quantization
model = model.cuda()
model = model.eval()

response, history = model.chat(tokenizer, "你好", history=[])
```

**Evaluation Script**: [ptuning/evaluate_finetune.sh]()

```bash
--model_name_or_path $CHECKPOINT_PATH  # Complete checkpoint path
```

**Sources**: [ptuning/README.md:56-60](), [ptuning/README.md:104-108]()

---

## Custom Datasets & Data Format

### JSON Data Format

Fine-tuning supports custom datasets in JSON or JSONL format. The data structure maps to configurable column names:

**Single-Turn Example** (ADGEN dataset) [ptuning/README.md:16-21]():

```json
{
    "content": "类型#上衣*版型#宽松*版型#显瘦*图案#线条*衣样式#衬衫*衣袖型#泡泡袖*衣款式#抽绳",
    "summary": "这件衬衫的款式非常的宽松，利落的线条可以很好的隐藏身材上的小缺点，穿在身上有着很好的显瘦效果。领口装饰了一个可爱的抽绳，漂亮的绳结展现出了十足的个性，配合时尚的泡泡袖型，尽显女性甜美可爱的气息。"
}
```

**Configuration in Training Script**:
```bash
--prompt_column content
--response_column summary
```

**Sources**: [ptuning/README.md:14-21](), [ptuning/README.md:128]()

### Multi-Turn Dialogue Format

For multi-turn conversations, include a `history` field containing previous dialogue turns:

**Multi-Turn Example** [ptuning/README.md:134-138]():

```json
{"prompt": "长城h3风扇不转。继电器好的。保险丝好的传感器新的风扇也新的这是为什么。就是继电器缺一个信号线", "response": "用电脑能读数据流吗？水温多少", "history": []}
{"prompt": "95", "response": "上下水管温差怎么样啊？空气是不是都排干净了呢？", "history": [["长城h3风扇不转。继电器好的。保险丝好的传感器新的风扇也新的这是为什么。就是继电器缺一个信号线", "用电脑能读数据流吗？水温多少"]]}
{"prompt": "是的。上下水管都好的", "response": "那就要检查线路了，一般风扇继电器是由电脑控制吸合的，如果电路存在断路，或者电脑坏了的话会出现继电器不吸合的情况！", "history": [["长城h3风扇不转。继电器好的。保险丝好的传感器新的风扇也新的这是为什么。就是继电器缺一个信号线", "用电脑能读数据流吗？水温多少"], ["95", "上下水管温差怎么样啊？空气是不是都排干净了呢？"]]}
```

**Configuration**:
```bash
--history_column history
```

**Processing**: [ptuning/main.py]() automatically concatenates dialogue history during training. Content exceeding `max_source_length` is truncated.

**Training Script**: [ptuning/train_chat.sh]() demonstrates multi-turn dialogue training.

**Sources**: [ptuning/README.md:130-146](), [ptuning/train_chat.sh]()

### Dataset Configuration Summary

The following table maps dataset characteristics to training script parameters:

| Dataset Type | File Format | Key Parameters | Example |
|--------------|-------------|----------------|---------|
| **Single-turn Generation** | JSON/JSONL | `--prompt_column`<br/>`--response_column` | ADGEN (content→summary) |
| **Multi-turn Dialogue** | JSONL | `--prompt_column`<br/>`--response_column`<br/>`--history_column` | Customer service logs |
| **Custom Format** | JSON/JSONL | Any field names | User-defined keys |

**Length Constraints**:
- `max_source_length`: Maximum input tokens (includes concatenated history)
- `max_target_length`: Maximum output tokens
- Adjust these values to match your dataset's characteristics

**Sources**: [ptuning/README.md:128-140](), [ptuning/main.py:40-145]()

---

## Performance Comparison: P-Tuning vs Full Fine-Tuning

### Resource Requirements

```mermaid
graph LR
    subgraph "P-Tuning v2"
        PT_Memory["Memory: 6.7GB VRAM<br/>INT4 quantization"]
        PT_Params["Trainable: 0.1%<br/>PrefixEncoder only"]
        PT_Speed["Training: Faster<br/>Fewer parameters"]
        PT_Checkpoint["Checkpoint: ~1%<br/>pytorch_model.bin"]
    end
    
    subgraph "Full Fine-Tuning"
        FT_Memory["Memory: Multi-GPU<br/>DeepSpeed required"]
        FT_Params["Trainable: 100%<br/>All 6B parameters"]
        FT_Speed["Training: Slower<br/>All parameters"]
        FT_Checkpoint["Checkpoint: 100%<br/>Complete model"]
    end
    
    subgraph "Use Case Selection"
        LimitedGPU["Limited GPU Resources"] --> PT_Memory
        TaskAdaptation["Task Adaptation"] --> PT_Params
        DomainShift["Large Domain Shift"] --> FT_Params
        MultiGPU["Multi-GPU Available"] --> FT_Memory
    end
```

### Training Comparison

| Aspect | P-Tuning v2 | Full Fine-Tuning |
|--------|-------------|------------------|
| **Trainable Parameters** | ~0.1% (PrefixEncoder) | 100% (all weights) |
| **Minimum VRAM** | 6.7GB (INT4) | Multi-GPU required |
| **Training Speed** | Faster (fewer params) | Slower (all params) |
| **Checkpoint Size** | ~1% of model | Full model size |
| **GPU Requirements** | Single GPU | Multi-GPU (DeepSpeed) |
| **Recommended For** | Task adaptation, limited resources | Domain shift, complex tasks |
| **Deployment** | Base model + prefix weights | Complete checkpoint |

**Sources**: [ptuning/README.md:1-2](), [ptuning/README.md:35-45]()

---

## Evaluation Metrics

Both fine-tuning methods use identical evaluation metrics:

### Metrics Implementation

**Chinese Rouge Score**: Implemented via `rouge_chinese` library [ptuning/trainer_seq2seq.py:40-70]()
- **Rouge-1**: Unigram overlap
- **Rouge-2**: Bigram overlap  
- **Rouge-L**: Longest common subsequence

**BLEU-4**: Implemented via `nltk.translate.bleu_score` [ptuning/trainer_seq2seq.py:70-90]()
- Measures n-gram precision up to 4-grams
- Standard metric for generation quality

**Pre-processing**: Chinese text segmentation using `jieba` for accurate token-level metrics.

**Output Files**:
- `generated_predictions.txt`: Model-generated outputs
- Metric scores printed to console and saved in trainer logs

**Sources**: [ptuning/README.md:62-63](), [ptuning/trainer_seq2seq.py:29-120]()

### Example Results

**ADGEN Dataset Examples** [ptuning/README.md:66-77]():

| Metric | Before Fine-Tuning | After P-Tuning v2 |
|--------|---------------------|-------------------|
| **Relevance** | Lists attributes mechanically | Generates coherent descriptions |
| **Fluency** | Repetitive structure | Natural advertising language |
| **Detail** | Misses style elements | Incorporates all input attributes |

**Sources**: [ptuning/README.md:65-77]()

---

## Training Process Deep Dive

### Data Processing Pipeline

```mermaid
graph TB
    subgraph "Data Loading"
        RawData["JSON/JSONL Files<br/>train_file, validation_file"]
        RawData --> DatasetDict["datasets.load_dataset<br/>main.py:147-165"]
    end
    
    subgraph "Tokenization"
        DatasetDict --> Preprocess["preprocess_function<br/>main.py:183-215"]
        Preprocess --> InputIDs["input_ids<br/>tokenized prompts"]
        Preprocess --> Labels["labels<br/>tokenized responses"]
        Preprocess --> History["Concatenated history<br/>if history_column set"]
    end
    
    subgraph "Data Collation"
        InputIDs --> DataCollator["DataCollatorForSeq2Seq<br/>main.py:238-244"]
        Labels --> DataCollator
        DataCollator --> Batches["Padded batches<br/>per_device_train_batch_size"]
    end
    
    subgraph "Training Loop"
        Batches --> Forward["Forward pass<br/>model(input_ids, labels)"]
        Forward --> Loss["Cross-entropy loss<br/>label smoothing"]
        Loss --> Backward["Backward pass<br/>gradient accumulation"]
        Backward --> Optimizer["AdamW optimizer<br/>learning_rate=LR"]
        Optimizer --> Update["Parameter update<br/>PrefixEncoder or all params"]
    end
    
    subgraph "Checkpointing"
        Update --> SaveCheck["Save checkpoint<br/>output_dir/checkpoint-N"]
        SaveCheck --> EvalMetric["Evaluation metrics<br/>validation set"]
    end
```

**Key Processing Steps**:

1. **Data Loading** [ptuning/main.py:147-165](): Uses `datasets` library to load JSON/JSONL
2. **Tokenization** [ptuning/main.py:183-215](): 
   - Tokenizes prompt and response separately
   - Concatenates history if `history_column` provided
   - Applies `max_source_length` and `max_target_length` truncation
3. **Batch Collation** [ptuning/main.py:238-244](): Pads sequences to same length within batch
4. **Training Loop**: Standard Seq2Seq training with gradient accumulation
5. **Checkpointing**: Saves PrefixEncoder (P-Tuning) or full model (DeepSpeed)

**Sources**: [ptuning/main.py:147-327]()

---

## Dependencies

### Required Packages

**Base Dependencies** [ptuning/README.md:6-10]():
```bash
pip install rouge_chinese nltk jieba datasets
```

**DeepSpeed** (for full fine-tuning) [ptuning/README.md:41]():
```bash
pip install deepspeed
```

**Component Roles**:
- `rouge_chinese`: Chinese Rouge metric computation
- `nltk`: BLEU score calculation
- `jieba`: Chinese text segmentation
- `datasets`: Hugging Face datasets library for data loading
- `deepspeed`: Distributed training framework

**Sources**: [ptuning/README.md:6-10](), [ptuning/README.md:41]()

---

