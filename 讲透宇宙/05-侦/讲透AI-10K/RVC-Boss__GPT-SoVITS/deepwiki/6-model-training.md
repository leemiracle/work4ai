<!-- source: DeepWiki mcp.deepwiki.com · repo RVC-Boss/GPT-SoVITS · page 6 Model Training · fetched 2026-11-19 -->

# Model Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GPT_SoVITS/prepare_datasets/1-get-text.py](GPT_SoVITS/prepare_datasets/1-get-text.py)
- [GPT_SoVITS/prepare_datasets/2-get-hubert-wav32k.py](GPT_SoVITS/prepare_datasets/2-get-hubert-wav32k.py)
- [GPT_SoVITS/prepare_datasets/3-get-semantic.py](GPT_SoVITS/prepare_datasets/3-get-semantic.py)
- [GPT_SoVITS/s1_train.py](GPT_SoVITS/s1_train.py)
- [api.py](api.py)
- [config.py](config.py)
- [webui.py](webui.py)

</details>



This page provides an overview of the complete model training workflow for GPT-SoVITS. For detailed information about data preparation stages including audio preprocessing and feature extraction, see [Data Preparation](#5). For specifics on dataset structure and file formats, see [Dataset Format and Structure](#6.1). For detailed configuration of GPT training, see [GPT Model Training](#6.2). For SoVITS training specifics, see [SoVITS Model Training](#6.3).

The GPT-SoVITS training system consists of two independent models trained sequentially: a GPT-based Text2Semantic model and a SoVITS acoustic model. Both require preprocessed datasets with extracted features (BERT embeddings, CNHubert features, and semantic tokens).

## Training Architecture Overview

The training workflow orchestrates data preparation, feature extraction, and model training through the main WebUI. The system is designed to work across different model versions (v1, v2, v3, v4, v2Pro, v2ProPlus), each with specific architectural differences and training requirements.

```mermaid
graph TB
    subgraph "WebUI Training Control"
        open1abc["open1abc()<br/>webui.py:1046-1162<br/>One-click preprocessing"]
        open1a["open1a()<br/>webui.py:780-846<br/>Text feature extraction"]
        open1b["open1b()<br/>webui.py:870-937<br/>Audio feature extraction"]
        open1c["open1c()<br/>webui.py:960-1023<br/>Semantic token extraction"]
        open1Bb["open1Bb()<br/>webui.py:590-663<br/>GPT training launcher"]
        open1Ba["open1Ba()<br/>webui.py:489-571<br/>SoVITS training launcher"]
    end
    
    subgraph "Data Preparation Scripts"
        get_text["1-get-text.py<br/>BERT + phoneme extraction<br/>Writes: 2-name2text.txt, 3-bert/*.pt"]
        get_hubert["2-get-hubert-wav32k.py<br/>CNHubert SSL features<br/>Writes: 4-cnhubert/*.pt, 5-wav32k/*.wav"]
        get_sv["2-get-sv.py<br/>Speaker verification<br/>Writes: 5.1-sv/*.pt"]
        get_semantic["3-get-semantic.py<br/>VQ quantization<br/>Writes: 6-name2semantic.tsv"]
    end
    
    subgraph "Training Scripts"
        s1_train["s1_train.py<br/>Text2SemanticLightningModule<br/>PyTorch Lightning + DDP"]
        s2_train["s2_train.py<br/>SynthesizerTrn<br/>v1/v2/v2Pro"]
        s2_train_v3["s2_train_v3_lora.py<br/>SynthesizerTrnV3<br/>v3/v4 LoRA"]
    end
    
    subgraph "Configuration Files"
        s1_config["s1longer.yaml / s1longer-v2.yaml<br/>GPT hyperparameters<br/>Paths, batch size, epochs"]
        s2_config["s2.json / s2v2Pro.json<br/>SoVITS hyperparameters<br/>LoRA rank, learning rates"]
    end
    
    subgraph "Outputs"
        gpt_weights["GPT_weights_v*/<br/>exp_name-e{epoch}.ckpt"]
        sovits_weights["SoVITS_weights_v*/<br/>exp_name_e{epoch}_s{step}.pth"]
    end
    
    open1abc --> open1a
    open1abc --> open1b
    open1abc --> open1c
    
    open1a --> get_text
    open1b --> get_hubert
    open1b --> get_sv
    open1c --> get_semantic
    
    get_text --> open1Bb
    get_semantic --> open1Bb
    
    get_hubert --> open1Ba
    get_text --> open1Ba
    
    open1Bb --> s1_train
    open1Ba --> s2_train
    open1Ba --> s2_train_v3
    
    s1_config --> s1_train
    s2_config --> s2_train
    s2_config --> s2_train_v3
    
    s1_train --> gpt_weights
    s2_train --> sovits_weights
    s2_train_v3 --> sovits_weights
```

**Training Workflow Orchestration**

Sources: [webui.py:489-1162](), [GPT_SoVITS/s1_train.py:1-172](), [config.py:1-219]()

The training process is controlled through launcher functions in the WebUI that spawn separate Python processes for each stage. The `open1abc` function provides one-click execution of all three data preparation stages, while `open1Bb` and `open1Ba` launch the GPT and SoVITS training processes respectively.

## Data Preparation Pipeline

Before training can begin, raw audio and text data must be processed through three sequential stages that extract different types of features. Each stage can be parallelized across multiple GPUs using the `i_part` and `all_parts` parameters.

```mermaid
graph LR
    subgraph "Input"
        inp_text["inp_text.list<br/>wav_path|speaker|lang|text"]
        inp_wav["inp_wav_dir/<br/>Raw audio files"]
    end
    
    subgraph "Stage 1A: get_bert_feature()"
        clean_text_fn["clean_text()<br/>text/cleaner.py<br/>Phoneme conversion"]
        tokenizer["AutoTokenizer<br/>chinese-roberta-wwm-ext-large"]
        bert_model["AutoModelForMaskedLM<br/>Hidden states extraction"]
    end
    
    subgraph "Stage 1B: name2go()"
        load_audio_fn["load_audio()<br/>32kHz resample"]
        cnhubert_model["cnhubert.get_model()<br/>SSL feature extractor"]
    end
    
    subgraph "Stage 1C: extract_latent()"
        vq_model["SynthesizerTrn.extract_latent()<br/>Pretrained VQ-VAE"]
    end
    
    subgraph "Output Files"
        name2text["2-name2text.txt<br/>phonemes + word2ph"]
        bert_dir["3-bert/*.pt<br/>1024-dim tensors"]
        hubert_dir["4-cnhubert/*.pt<br/>768-dim tensors"]
        wav32k["5-wav32k/*.wav<br/>Resampled audio"]
        semantic["6-name2semantic.tsv<br/>Discrete codes"]
    end
    
    inp_text --> clean_text_fn
    inp_text --> tokenizer
    clean_text_fn --> bert_model
    tokenizer --> bert_model
    
    inp_wav --> load_audio_fn
    load_audio_fn --> cnhubert_model
    
    hubert_dir --> vq_model
    
    bert_model --> name2text
    bert_model --> bert_dir
    cnhubert_model --> hubert_dir
    cnhubert_model --> wav32k
    vq_model --> semantic
```

**Feature Extraction Stages**

Sources: [GPT_SoVITS/prepare_datasets/1-get-text.py:1-144](), [GPT_SoVITS/prepare_datasets/2-get-hubert-wav32k.py:1-135](), [GPT_SoVITS/prepare_datasets/3-get-semantic.py:1-119]()

### Stage 1A: Text and BERT Features

The `process()` function in `1-get-text.py` reads the input list and calls `clean_text()` for each entry to obtain phonemes and word-to-phoneme mappings. For Chinese text, it extracts BERT features using `get_bert_feature()`, which concatenates the last three hidden layers of the BERT model and expands features according to word2ph ratios.

| Output | Description | Dimensions |
|--------|-------------|------------|
| `2-name2text.txt` | Tab-separated: name, phones, word2ph, normalized text | Text file |
| `3-bert/*.pt` | BERT contextual embeddings, one per audio file | [1024, num_phones] |

### Stage 1B: Audio Features

The `name2go()` function in `2-get-hubert-wav32k.py` loads audio at 32kHz, applies normalization, and extracts SSL features using CNHubert. Audio is resampled to 16kHz for CNHubert processing, then the original 32kHz version is saved. For v2Pro variants, an additional `2-get-sv.py` script extracts speaker verification embeddings.

| Output | Description | Dimensions |
|--------|-------------|------------|
| `4-cnhubert/*.pt` | Self-supervised learning features | [768, num_frames] |
| `5-wav32k/*.wav` | Standardized audio | 32kHz WAV |
| `5.1-sv/*.pt` | Speaker verification vectors (v2Pro only) | [20480] |

### Stage 1C: Semantic Tokens

The `name2go()` function in `3-get-semantic.py` loads the pretrained SoVITS model and calls `extract_latent()` on CNHubert features to obtain discrete VQ codes. These codes serve as the target sequence for GPT training.

| Output | Description | Format |
|--------|-------------|--------|
| `6-name2semantic.tsv` | Space-separated token IDs per audio file | TSV: name\tsemantic_codes |

Sources: [GPT_SoVITS/prepare_datasets/1-get-text.py:68-98](), [GPT_SoVITS/prepare_datasets/2-get-hubert-wav32k.py:78-105](), [GPT_SoVITS/prepare_datasets/3-get-semantic.py:89-100]()

## Training Configuration System

Both GPT and SoVITS training use version-specific configuration files that are modified programmatically before training begins. The WebUI functions populate these configs with user-selected parameters and write temporary copies to the `TEMP` directory.

```mermaid
graph TB
    subgraph "Version Detection"
        version_env["os.environ['version']<br/>webui.py:4<br/>Global version: v2Pro"]
        check_pretrained["check_pretrained_is_exist()<br/>webui.py:167-183<br/>Validates model files"]
    end
    
    subgraph "GPT Configuration"
        s1_yaml_v1["s1longer.yaml<br/>For v1 only"]
        s1_yaml_v2["s1longer-v2.yaml<br/>For v2/v3/v4/v2Pro"]
        s1_populate["open1Bb()<br/>Populates config:<br/>batch_size, epochs<br/>train_semantic_path<br/>train_phoneme_path"]
        tmp_s1["TEMP/tmp_s1.yaml<br/>Written for training"]
    end
    
    subgraph "SoVITS Configuration"
        s2_json["s2.json<br/>For v1/v2"]
        s2_json_pro["s2v2Pro.json / s2v2ProPlus.json<br/>For v2Pro variants"]
        s1_populate_s2["open1Ba()<br/>Populates config:<br/>batch_size, epochs<br/>pretrained paths<br/>lora_rank (v3/v4)"]
        tmp_s2["TEMP/tmp_s2.json<br/>Written for training"]
    end
    
    subgraph "Pretrained Weights"
        pretrained_sovits["pretrained_sovits_name<br/>config.py:12-19<br/>Version-specific paths"]
        pretrained_gpt["pretrained_gpt_name<br/>config.py:21-28<br/>Version-specific paths"]
    end
    
    version_env --> check_pretrained
    check_pretrained --> pretrained_sovits
    check_pretrained --> pretrained_gpt
    
    version_env --> s1_populate
    s1_yaml_v1 --> s1_populate
    s1_yaml_v2 --> s1_populate
    s1_populate --> tmp_s1
    
    version_env --> s1_populate_s2
    s2_json --> s1_populate_s2
    s2_json_pro --> s1_populate_s2
    s1_populate_s2 --> tmp_s2
    pretrained_sovits --> s1_populate_s2
```

**Configuration Flow**

Sources: [webui.py:4-189](), [webui.py:590-675](), [webui.py:489-583](), [config.py:12-75]()

### GPT Configuration Parameters

The `open1Bb()` function loads the base YAML configuration and modifies it with user inputs before saving to `TEMP/tmp_s1.yaml`. Key parameters include:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `batch_size` | Auto-calculated from GPU memory | Training batch size, halved if `is_half=False` |
| `epochs` | User-specified | Total training epochs |
| `save_every_n_epoch` | User-specified | Checkpoint frequency |
| `if_dpo` | User toggle | Enable DPO loss for repetition reduction |
| `train_semantic_path` | `{exp_dir}/6-name2semantic.tsv` | Path to semantic tokens |
| `train_phoneme_path` | `{exp_dir}/2-name2text.txt` | Path to phoneme sequences |
| `precision` | "32" if `is_half=False`, else from config | Training precision (16/32/bf16) |

### SoVITS Configuration Parameters

The `open1Ba()` function handles version-specific configuration loading, using `s2.json` for v1/v2 and `s2{version}.json` for v2Pro variants:

| Parameter | Version-Specific Defaults | Description |
|-----------|---------------------------|-------------|
| `batch_size` | v1/v2: mem//2, v3/v4: mem//8 | Smaller batches for v3/v4 due to CFM |
| `epochs` | v1/v2: 8, v3/v4: 2 | Fewer epochs needed for v3/v4 |
| `save_every_epoch` | v1/v2: 4, v3/v4: 1 | More frequent checkpoints for v3/v4 |
| `text_low_lr_rate` | User-specified | Learning rate multiplier for text encoder |
| `lora_rank` | User-specified (v3/v4 only) | LoRA rank for memory-efficient training |
| `pretrained_s2G` | Version-specific path | Generator initialization weights |
| `pretrained_s2D` | Derived from s2G path | Discriminator initialization weights |
| `grad_ckpt` | User toggle | Gradient checkpointing for memory savings |

Sources: [webui.py:604-634](), [webui.py:507-540]()

## Training Process Execution

Both GPT and SoVITS training are launched as separate Python processes using `subprocess.Popen`, allowing the WebUI to remain responsive while training runs. The processes are monitored and can be terminated via the WebUI.

### GPT Training Launch

The GPT training process is spawned by `open1Bb()`:

```python
cmd = '"%s" -s GPT_SoVITS/s1_train.py --config_file "%s"' % (python_exec, tmp_config_path)
p_train_GPT = Popen(cmd, shell=True)
p_train_GPT.wait()
```

The `s1_train.py` script uses PyTorch Lightning's `Trainer` with the `Text2SemanticLightningModule`. Training uses DDP (Distributed Data Parallel) for multi-GPU setups, with process group backend set to "nccl" on Linux and "gloo" on Windows.

Key training components from `s1_train.py`:

- **Model**: `Text2SemanticLightningModule` (AR/models/t2s_lightning_module.py)
- **Data Module**: `Text2SemanticDataModule` reads semantic tokens and phonemes
- **Checkpoint Callback**: `my_model_ckpt` extends `ModelCheckpoint` to save both full checkpoints and half-precision weights
- **Resume Logic**: Automatically finds newest checkpoint in `{output_dir}/ckpt/` using `get_newest_ckpt()`

Sources: [webui.py:636-655](), [GPT_SoVITS/s1_train.py:85-148]()

### SoVITS Training Launch

The SoVITS training process selection is version-dependent:

```python
if version in ["v1", "v2", "v2Pro", "v2ProPlus"]:
    cmd = '"%s" -s GPT_SoVITS/s2_train.py --config "%s"' % (python_exec, tmp_config_path)
else:
    cmd = '"%s" -s GPT_SoVITS/s2_train_v3_lora.py --config "%s"' % (python_exec, tmp_config_path)
```

The distinction is critical:
- **v1/v2/v2Pro**: Use `s2_train.py` for full fine-tuning of `SynthesizerTrn`
- **v3/v4**: Use `s2_train_v3_lora.py` for LoRA fine-tuning of `SynthesizerTrnV3`

LoRA training enables v3/v4 training on 8GB VRAM GPUs compared to 14GB+ for full fine-tuning.

Sources: [webui.py:541-563](), [webui.py:119-132]()

## Multi-GPU Training Support

Both training stages support distributed training across multiple GPUs. GPU allocation is managed through environment variables and process spawning.

### Data Preparation Parallelization

Data preparation stages (1A, 1B, 1C) use manual parallelization by spawning multiple processes, one per GPU:

```python
gpu_names = gpu_numbers.split("-")
all_parts = len(gpu_names)
for i_part in range(all_parts):
    config.update({
        "i_part": str(i_part),
        "all_parts": str(all_parts),
        "_CUDA_VISIBLE_DEVICES": str(fix_gpu_number(gpu_names[i_part])),
    })
    os.environ.update(config)
    cmd = '"%s" -s GPT_SoVITS/prepare_datasets/1-get-text.py' % python_exec
    p = Popen(cmd, shell=True)
    ps1a.append(p)
```

Each process handles `lines[int(i_part)::int(all_parts)]`, ensuring even distribution of workload.

### Training Parallelization

GPT training uses PyTorch Lightning's built-in DDP:

```python
trainer = Trainer(
    devices=-1 if torch.cuda.is_available() else 1,
    strategy=DDPStrategy(process_group_backend="nccl" if platform.system() != "Windows" else "gloo"),
)
```

GPU visibility is controlled via `CUDA_VISIBLE_DEVICES`:

```python
os.environ["_CUDA_VISIBLE_DEVICES"] = str(fix_gpu_numbers(gpu_numbers.replace("-", ",")))
```

Sources: [webui.py:796-811](), [GPT_SoVITS/s1_train.py:111-128](), [webui.py:630-631]()

## Version-Specific Training Considerations

Training behavior varies significantly across model versions due to architectural differences:

| Version | Architecture | Training Script | VRAM Required | Typical Epochs | Key Features |
|---------|--------------|-----------------|---------------|----------------|--------------|
| v1 | SynthesizerTrn (direct decode) | s2_train.py | 14GB+ | 8-25 | Original 32kHz architecture |
| v2 | SynthesizerTrn (direct decode) | s2_train.py | 14GB+ | 8-25 | Improved training stability |
| v2Pro | SynthesizerTrn + SV embeddings | s2_train.py | 14GB+ | 8-25 | Enhanced speaker similarity |
| v2ProPlus | SynthesizerTrn + enhanced SV | s2_train.py | 14GB+ | 8-25 | Further improved cloning |
| v3 | SynthesizerTrnV3 + CFM + BigVGAN | s2_train_v3_lora.py | 8GB (LoRA) | 2-16 | 24kHz with vocoder |
| v4 | SynthesizerTrnV3 + CFM + HiFiGAN | s2_train_v3_lora.py | 8GB (LoRA) | 2-16 | 48kHz, no metallic artifacts |

### Batch Size Auto-Calculation

The `set_default()` function calculates appropriate batch sizes based on GPU memory:

```python
if is_gpu_ok:
    minmem = min(mem)
    default_batch_size = int(minmem // 2 if version not in v3v4set else minmem // 8)
    default_batch_size_s1 = int(minmem // 2)
```

v3/v4 use 1/8 of GPU memory for batch size due to the additional memory overhead of the CFM (Conditional Flow Matching) architecture.

### Training Duration Adjustments

Default epoch counts are reduced for v3/v4:

```python
if version not in v3v4set:
    default_sovits_epoch = 8
    max_sovits_epoch = 25
else:
    default_sovits_epoch = 2
    max_sovits_epoch = 16
```

This prevents overfitting as v3/v4 models learn faster due to the more powerful CFM architecture.

Sources: [webui.py:104-137](), [webui.py:119-132]()

## Checkpoint Management and Output Structure

Training outputs are organized in version-specific directories defined in `config.py`:

```
SoVITS_weights_v2/
├── exp_name_e1_s100.pth
├── exp_name_e2_s200.pth
└── exp_name_e8_s800.pth

GPT_weights_v2/
├── exp_name-e1.ckpt
├── exp_name-e5.ckpt
└── exp_name-e12.ckpt
```

The mapping from version to output directory is managed by `SoVITS_weight_version2root` and `GPT_weight_version2root` dictionaries.

### Checkpoint Saving Strategy

Both training scripts support three checkpoint saving modes:

1. **Save Latest Only** (`if_save_latest=True`): Deletes previous checkpoints before saving new ones
2. **Save Every N Epochs** (`save_every_epoch`): Regular checkpoint intervals
3. **Save Every Weights** (`if_save_every_weights=True`): Saves half-precision copies to weights directory

The `my_model_ckpt` callback in `s1_train.py` implements custom saving logic:

```python
if self.if_save_latest == True:
    to_clean = list(os.listdir(self.dirpath))
self._save_topk_checkpoint(trainer, monitor_candidates)
if self.if_save_latest == True:
    for name in to_clean:
        os.remove("%s/%s" % (self.dirpath, name))
```

After training completes, the WebUI calls `change_choices()` to refresh the dropdown menus with newly available checkpoints.

Sources: [config.py:44-75](), [GPT_SoVITS/s1_train.py:29-83](), [webui.py:556-562]()

---

