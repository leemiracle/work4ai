<!-- source: DeepWiki mcp.deepwiki.com · repo zai-org/ChatGLM2-6B · extra page P-Tuning Evaluation & Deployment · fetched 2026-11-19 -->

# P-Tuning Evaluation & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ptuning/README.md](ptuning/README.md)
- [ptuning/evaluate.sh](ptuning/evaluate.sh)
- [ptuning/trainer_seq2seq.py](ptuning/trainer_seq2seq.py)

</details>



## Purpose and Scope

This page describes how to evaluate trained P-Tuning v2 checkpoints and deploy them for inference. P-Tuning evaluation differs from full fine-tuning because it requires loading both the base ChatGLM2-6B model and the separately saved PrefixEncoder weights. This document covers the evaluation pipeline using `evaluate.sh`, checkpoint loading procedures, and deployment options.

For information on the P-Tuning training process itself, see [P-Tuning Training Process](#4.1.1). For full fine-tuning evaluation, see [Full Fine-Tuning with DeepSpeed](#4.2).

---

## Evaluation Pipeline

### Evaluation Script Configuration

The P-Tuning evaluation process is managed by the `evaluate.sh` script, which invokes the training pipeline in prediction mode. The script requires configuration of checkpoint-specific parameters:

| Parameter | Purpose | Example Value |
|-----------|---------|---------------|
| `PRE_SEQ_LEN` | Length of soft prompt (must match training) | `128` |
| `CHECKPOINT` | Checkpoint directory name | `adgen-chatglm2-6b-pt-128-2e-2` |
| `STEP` | Specific checkpoint step to evaluate | `3000` |
| `NUM_GPUS` | Number of GPUs for evaluation | `1` |

**Sources:** [ptuning/evaluate.sh:1-4]()

### Evaluation Execution Flow

```mermaid
flowchart TD
    EvalScript["evaluate.sh"]
    MainPy["main.py"]
    Seq2SeqTrainer["Seq2SeqTrainer"]
    
    EvalScript -->|"torchrun --do_predict"| MainPy
    MainPy -->|"instantiates"| Seq2SeqTrainer
    
    subgraph "Model Loading"
        BaseModel["AutoModel.from_pretrained<br/>THUDM/chatglm2-6b"]
        PTConfig["AutoConfig<br/>pre_seq_len=128"]
        PTCheckpoint["PrefixEncoder Checkpoint<br/>./output/.../checkpoint-3000"]
        
        PTConfig -->|"config parameter"| BaseModel
        PTCheckpoint -->|"--ptuning_checkpoint"| BaseModel
    end
    
    Seq2SeqTrainer -->|"loads"| BaseModel
    
    subgraph "Prediction Process"
        Dataset["dev.json<br/>--test_file parameter"]
        PredictMethod["Seq2SeqTrainer.predict()"]
        PredictionStep["prediction_step()<br/>model.generate()"]
        
        Dataset --> PredictMethod
        PredictMethod --> PredictionStep
        PredictionStep -->|"--predict_with_generate"| GeneratedTokens["Generated Tokens"]
    end
    
    BaseModel --> PredictMethod
    
    subgraph "Metrics Computation"
        GeneratedTokens --> Decode["Tokenizer.decode()"]
        Decode --> Metrics["ROUGE + BLEU-4"]
        Metrics --> Output["generated_predictions.txt"]
    end
    
    subgraph "Configuration"
        Quantization["--quantization_bit 4<br/>INT4 quantization"]
        BatchSize["--per_device_eval_batch_size 1"]
        MaxLength["--max_source_length 64<br/>--max_target_length 64"]
        
        Quantization -.->|"optimizes"| BaseModel
        BatchSize -.->|"configures"| PredictMethod
        MaxLength -.->|"configures"| PredictMethod
    end
```
**Diagram: P-Tuning Evaluation Pipeline**

**Sources:** [ptuning/evaluate.sh:6-22](), [ptuning/trainer_seq2seq.py:80-136]()

### Key Evaluation Parameters

The `evaluate.sh` script passes critical parameters to `main.py`:

```bash
torchrun --standalone --nnodes=1 --nproc-per-node=$NUM_GPUS main.py \
    --do_predict \
    --validation_file AdvertiseGen/dev.json \
    --test_file AdvertiseGen/dev.json \
    --model_name_or_path THUDM/chatglm2-6b \
    --ptuning_checkpoint ./output/$CHECKPOINT/checkpoint-$STEP \
    --predict_with_generate \
    --pre_seq_len $PRE_SEQ_LEN \
    --quantization_bit 4
```

**Critical Parameters:**
- `--do_predict`: Activates prediction mode instead of training
- `--ptuning_checkpoint`: Path to saved PrefixEncoder weights (not the full model)
- `--model_name_or_path`: Path to base ChatGLM2-6B model (unchanged from training)
- `--pre_seq_len`: Must match the value used during training
- `--predict_with_generate`: Triggers generative evaluation using `model.generate()`

**Sources:** [ptuning/evaluate.sh:6-22]()

### Seq2SeqTrainer Implementation

The evaluation logic is implemented in the `Seq2SeqTrainer` class, which extends `PrefixTrainer`:

```mermaid
graph TB
    subgraph "Seq2SeqTrainer Hierarchy"
        PrefixTrainer["PrefixTrainer<br/>(base class)"]
        Seq2SeqTrainer["Seq2SeqTrainer<br/>ptuning/trainer_seq2seq.py"]
        PrefixTrainer --> Seq2SeqTrainer
    end
    
    subgraph "Evaluation Methods"
        Evaluate["evaluate(eval_dataset)<br/>Lines 31-78"]
        Predict["predict(test_dataset)<br/>Lines 80-136"]
        PredictionStep["prediction_step(model, inputs)<br/>Lines 138-229"]
        
        Seq2SeqTrainer --> Evaluate
        Seq2SeqTrainer --> Predict
        Seq2SeqTrainer --> PredictionStep
    end
    
    subgraph "Generation Configuration"
        GenKwargs["_gen_kwargs"]
        MaxLength["generation_max_length"]
        NumBeams["generation_num_beams"]
        
        Evaluate -->|"sets"| GenKwargs
        Predict -->|"sets"| GenKwargs
        GenKwargs --> MaxLength
        GenKwargs --> NumBeams
    end
    
    subgraph "Prediction Step Logic"
        CheckGenerate["Check predict_with_generate flag<br/>Line 166"]
        PrepareInputs["_prepare_inputs(inputs)<br/>Line 172"]
        ModelGenerate["model.generate(**gen_kwargs)<br/>Line 202"]
        PadTokens["_pad_tensors_to_max_len()<br/>Lines 231-247"]
        
        PredictionStep --> CheckGenerate
        CheckGenerate -->|"if True"| PrepareInputs
        PrepareInputs --> ModelGenerate
        ModelGenerate --> PadTokens
    end
```
**Diagram: Seq2SeqTrainer Evaluation Architecture**

**Sources:** [ptuning/trainer_seq2seq.py:30-247]()

### Generation Process Details

The `prediction_step()` method orchestrates the generation process:

1. **Input Preparation** [ptuning/trainer_seq2seq.py:166-172]():
   - Checks `predict_with_generate` flag
   - Prepares inputs using `_prepare_inputs()`

2. **Generation Configuration** [ptuning/trainer_seq2seq.py:175-191]():
   - Extracts `attention_mask`, `position_ids` from inputs
   - Configures `synced_gpus` for DeepSpeed ZeRO-3 compatibility

3. **Token Generation** [ptuning/trainer_seq2seq.py:196-203]():
   - Calls `model.generate()` with configured parameters
   - Strips input tokens from output: `generated_tokens[:, generation_inputs.size()[-1]:]`

4. **Padding** [ptuning/trainer_seq2seq.py:206-211]():
   - Pads generated tokens to `max_length` or `max_new_tokens`
   - Uses `_pad_tensors_to_max_len()` with `pad_token_id`

**Sources:** [ptuning/trainer_seq2seq.py:138-229]()

### Evaluation Metrics

The evaluation process computes:
- **ROUGE (Chinese)**: Measures overlap between generated and reference summaries
- **BLEU-4**: Measures n-gram precision up to 4-grams

Generated predictions are saved to `./output/<CHECKPOINT>/generated_predictions.txt` for manual inspection.

**Sources:** [ptuning/README.md:62-63]()

---

## Loading P-Tuning Checkpoints

### Dual-Component Loading Architecture

P-Tuning checkpoints require loading two separate components because only the PrefixEncoder parameters are saved during training, while the base model remains frozen.

```mermaid
flowchart LR
    subgraph "Base Model"
        BaseModelPath["THUDM/chatglm2-6b<br/>(or local path)"]
        AutoConfig["AutoConfig.from_pretrained()<br/>trust_remote_code=True<br/>pre_seq_len=128"]
        AutoModel["AutoModel.from_pretrained()<br/>config=config"]
        
        BaseModelPath --> AutoConfig
        AutoConfig -->|"config parameter"| AutoModel
    end
    
    subgraph "PrefixEncoder Checkpoint"
        CheckpointPath["CHECKPOINT_PATH/<br/>pytorch_model.bin"]
        TorchLoad["torch.load()"]
        StateDict["prefix_state_dict"]
        
        CheckpointPath --> TorchLoad
        TorchLoad --> StateDict
    end
    
    subgraph "State Dict Processing"
        StateDict --> FilterKeys["Filter keys:<br/>k.startswith<br/>('transformer.prefix_encoder.')"]
        FilterKeys --> NewStateDict["new_prefix_state_dict<br/>(keys without prefix)"]
    end
    
    subgraph "Model Assembly"
        AutoModel --> PrefixEncoder["model.transformer<br/>.prefix_encoder"]
        NewStateDict -->|"load_state_dict()"| PrefixEncoder
    end
    
    subgraph "Deployment Ready"
        PrefixEncoder --> OptionalQuant["Optional:<br/>model.quantize(4)"]
        OptionalQuant --> CUDA["model.cuda()"]
        CUDA --> Eval["model.eval()"]
        Eval --> Chat["model.chat(tokenizer, ...)"]
    end
```
**Diagram: P-Tuning Checkpoint Loading Process**

**Sources:** [ptuning/README.md:90-119]()

### Step-by-Step Loading Procedure

#### Step 1: Load Tokenizer

```python
from transformers import AutoConfig, AutoModel, AutoTokenizer

tokenizer = AutoTokenizer.from_pretrained("THUDM/chatglm2-6b", trust_remote_code=True)
```

The tokenizer is loaded from the base model path, not from the checkpoint.

**Sources:** [ptuning/README.md:83-88]()

#### Step 2: Configure and Load Base Model

```python
config = AutoConfig.from_pretrained("THUDM/chatglm2-6b", trust_remote_code=True, pre_seq_len=128)
model = AutoModel.from_pretrained("THUDM/chatglm2-6b", config=config, trust_remote_code=True)
```

**Critical Configuration:**
- `pre_seq_len=128`: Must match the `PRE_SEQ_LEN` value used during training
- `trust_remote_code=True`: Required for custom modeling code
- Base model path (`THUDM/chatglm2-6b`): Points to original ChatGLM2-6B, not the checkpoint

**Sources:** [ptuning/README.md:93-94]()

#### Step 3: Load and Process PrefixEncoder State Dict

```python
import torch
import os

prefix_state_dict = torch.load(os.path.join(CHECKPOINT_PATH, "pytorch_model.bin"))
new_prefix_state_dict = {}
for k, v in prefix_state_dict.items():
    if k.startswith("transformer.prefix_encoder."):
        new_prefix_state_dict[k[len("transformer.prefix_encoder."):]] = v
```

**Key Processing Steps:**
1. Load the saved state dict from `pytorch_model.bin`
2. Filter keys that start with `"transformer.prefix_encoder."`
3. Strip the prefix to create module-relative keys
4. Example transformation: `"transformer.prefix_encoder.embedding.weight"` → `"embedding.weight"`

**Sources:** [ptuning/README.md:95-99]()

#### Step 4: Load State Dict into PrefixEncoder

```python
model.transformer.prefix_encoder.load_state_dict(new_prefix_state_dict)
```

The processed state dict is loaded directly into the `model.transformer.prefix_encoder` module, which is the only trainable component.

**Sources:** [ptuning/README.md:100]()

### Comparison: P-Tuning vs Full Fine-Tuning Loading

| Aspect | P-Tuning Checkpoint | Full Fine-Tuning Checkpoint |
|--------|---------------------|------------------------------|
| **Loading Method** | Dual-component (base + prefix) | Single `from_pretrained()` |
| **Base Model** | Always load from original path | Embedded in checkpoint |
| **Checkpoint Size** | ~1% of model size | 100% of model size |
| **Configuration** | Requires `pre_seq_len` parameter | Standard configuration |
| **Code** | [ptuning/README.md:93-100]() | [ptuning/README.md:107]() |

**Full Fine-Tuning Loading (for comparison):**
```python
model = AutoModel.from_pretrained(CHECKPOINT_PATH, trust_remote_code=True)
```

**Sources:** [ptuning/README.md:90-108]()

---

## Deployment Options

### Web Demo Deployment

The P-Tuning repository includes `web_demo.sh` for deploying a Gradio-based web interface with P-Tuning checkpoints.

#### web_demo.sh Configuration

The deployment script requires environment variables specifying checkpoint parameters:

```bash
PRE_SEQ_LEN=128
CHECKPOINT=adgen-chatglm2-6b-pt-128-2e-2
STEP=3000

python web_demo.py
```

The `web_demo.py` script uses these environment variables to configure checkpoint loading with the dual-component approach described above.

**Sources:** [ptuning/README.md:121-125]()

### Programmatic Deployment

#### Basic Deployment Pattern

```mermaid
flowchart TD
    LoadTokenizer["AutoTokenizer.from_pretrained<br/>'THUDM/chatglm2-6b'"]
    LoadConfig["AutoConfig.from_pretrained<br/>pre_seq_len=128"]
    LoadBaseModel["AutoModel.from_pretrained<br/>with config"]
    LoadPrefixState["torch.load<br/>pytorch_model.bin"]
    ProcessKeys["Filter & strip<br/>transformer.prefix_encoder."]
    LoadIntoPrefix["prefix_encoder<br/>.load_state_dict()"]
    
    LoadTokenizer --> LoadConfig
    LoadConfig --> LoadBaseModel
    LoadPrefixState --> ProcessKeys
    ProcessKeys --> LoadIntoPrefix
    LoadBaseModel --> LoadIntoPrefix
    
    subgraph "Optional Optimizations"
        Quantize["model.quantize(4)<br/>INT4 quantization"]
        CUDA["model.cuda()<br/>GPU deployment"]
        Eval["model.eval()<br/>Inference mode"]
    end
    
    LoadIntoPrefix --> Quantize
    Quantize --> CUDA
    CUDA --> Eval
    
    subgraph "Inference"
        Eval --> Chat["model.chat(tokenizer, prompt, history)"]
        Chat --> StreamChat["or model.stream_chat()<br/>for streaming"]
    end
```
**Diagram: Programmatic P-Tuning Deployment Workflow**

**Sources:** [ptuning/README.md:81-119]()

#### Quantization During Deployment

P-Tuning checkpoints support the same quantization options as the base model:

```python
# INT4 quantization (recommended, 6GB VRAM)
model = model.quantize(4)

# INT8 quantization (8GB VRAM)
model = model.quantize(8)

# No quantization (13GB VRAM)
# Skip quantize() call
```

Quantization is applied **after** loading the PrefixEncoder state dict but **before** moving to GPU.

**Sources:** [ptuning/README.md:113-114]()

#### Inference Invocation

```python
model = model.cuda()
model = model.eval()

response, history = model.chat(tokenizer, "你好", history=[])
```

The `model.chat()` interface is identical for P-Tuning and base models. The PrefixEncoder modifications are applied transparently during forward passes.

**Sources:** [ptuning/README.md:115-118]()

### Deployment Memory Requirements

| Configuration | VRAM Required | Notes |
|---------------|---------------|-------|
| FP16 (no quantization) | ~13GB | Best quality, highest memory |
| INT8 quantization | ~8GB | Small quality loss |
| INT4 quantization | ~6GB | Recommended for P-Tuning |
| INT4 + gradient checkpointing | ~7GB | Training-only optimization |

P-Tuning adds minimal memory overhead (~1% of model size) since only the PrefixEncoder parameters are additional.

**Sources:** [ptuning/README.md:1-3](), [ptuning/README.md:35]()

---

## Local Model Loading

### Path Configuration

When loading from local model files instead of Hugging Face Hub:

```python
# Replace "THUDM/chatglm2-6b" with local path
config = AutoConfig.from_pretrained("/path/to/local/chatglm2-6b", 
                                     trust_remote_code=True, 
                                     pre_seq_len=128)
model = AutoModel.from_pretrained("/path/to/local/chatglm2-6b", 
                                   config=config, 
                                   trust_remote_code=True)
```

**Important:** The local path should point to the **base ChatGLM2-6B model directory**, not the P-Tuning checkpoint directory. The checkpoint is loaded separately via `torch.load()`.

**Sources:** [ptuning/README.md:102]()

### Checkpoint Path vs Model Path

```mermaid
graph TD
    subgraph "Directory Structure"
        BaseModelDir["Base Model Directory<br/>/path/to/chatglm2-6b/<br/>(config.json, pytorch_model.bin, tokenizer)"]
        CheckpointDir["Checkpoint Directory<br/>./output/adgen-chatglm2-6b-pt-128-2e-2/checkpoint-3000/<br/>(pytorch_model.bin only)"]
    end
    
    subgraph "Loading Process"
        AutoConfig["AutoConfig.from_pretrained()"]
        AutoModel["AutoModel.from_pretrained()"]
        TorchLoad["torch.load()"]
        
        BaseModelDir -->|"--model_name_or_path"| AutoConfig
        BaseModelDir -->|"--model_name_or_path"| AutoModel
        CheckpointDir -->|"--ptuning_checkpoint"| TorchLoad
    end
    
    subgraph "Result"
        FullModel["Complete Model<br/>Base + PrefixEncoder"]
    end
    
    AutoModel --> FullModel
    TorchLoad -->|"load_state_dict()"| FullModel
```
**Diagram: Path Resolution for P-Tuning Deployment**

**Sources:** [ptuning/README.md:37](), [ptuning/README.md:52-53](), [ptuning/README.md:102]()

---

## Common Deployment Issues

### Pre-Sequence Length Mismatch

**Problem:** `RuntimeError` when loading checkpoint if `pre_seq_len` doesn't match training configuration.

**Solution:** Ensure the `pre_seq_len` parameter in `AutoConfig` matches the `PRE_SEQ_LEN` used during training:

```python
# Must match training configuration
config = AutoConfig.from_pretrained("THUDM/chatglm2-6b", 
                                     trust_remote_code=True, 
                                     pre_seq_len=128)  # Match this value
```

**Sources:** [ptuning/README.md:102]()

### Incorrect Checkpoint Path

**Problem:** Loading fails with "file not found" when pointing to base model instead of checkpoint.

**Clarification:**
- `--model_name_or_path` or `from_pretrained()`: Base ChatGLM2-6B model
- `--ptuning_checkpoint` or `torch.load()`: P-Tuning checkpoint directory

**Sources:** [ptuning/evaluate.sh:13-14]()

### State Dict Key Errors

**Problem:** Loading fails if state dict keys are not properly filtered.

**Solution:** Always filter keys by `"transformer.prefix_encoder."` prefix and strip it:

```python
new_prefix_state_dict = {}
for k, v in prefix_state_dict.items():
    if k.startswith("transformer.prefix_encoder."):
        new_prefix_state_dict[k[len("transformer.prefix_encoder."):]] = v
```

**Sources:** [ptuning/README.md:97-99]()

---

## Summary

P-Tuning evaluation and deployment requires understanding the dual-component architecture:

1. **Evaluation** uses `evaluate.sh` with `--do_predict` and `--ptuning_checkpoint` flags
2. **Checkpoint Loading** requires both base model and PrefixEncoder state dict
3. **Deployment** supports quantization (INT4/INT8) and standard `model.chat()` interface
4. **Web Demo** provides ready-to-use Gradio interface via `web_demo.sh`

The key distinction from full fine-tuning is the separation of base model and PrefixEncoder components, which keeps checkpoint sizes small (~1% of full model) while maintaining inference compatibility.

**Sources:** [ptuning/README.md:1-126](), [ptuning/evaluate.sh:1-23](), [ptuning/trainer_seq2seq.py:30-247]()

---

