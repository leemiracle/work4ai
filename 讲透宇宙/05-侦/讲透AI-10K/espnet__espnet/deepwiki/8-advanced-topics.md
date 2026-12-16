<!-- source: DeepWiki mcp.deepwiki.com · repo espnet/espnet · page 8 Advanced Topics · fetched 2026-11-19 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ci/test_integration_espnet2.sh](ci/test_integration_espnet2.sh)
- [ci/test_integration_espnetez.sh](ci/test_integration_espnetez.sh)
- [egs2/an4/asr1/README.md](egs2/an4/asr1/README.md)
- [egs2/an4/asr1/conf/decode_asr.yaml](egs2/an4/asr1/conf/decode_asr.yaml)
- [egs2/an4/asr1/conf/train_asr_transformer.yaml](egs2/an4/asr1/conf/train_asr_transformer.yaml)
- [egs2/an4/asr1/run.sh](egs2/an4/asr1/run.sh)
- [egs2/librimix/tse1/cmd.sh](egs2/librimix/tse1/cmd.sh)
- [egs2/librimix/tse1/conf/pbs.conf](egs2/librimix/tse1/conf/pbs.conf)
- [egs2/librimix/tse1/conf/queue.conf](egs2/librimix/tse1/conf/queue.conf)
- [egs2/librimix/tse1/conf/slurm.conf](egs2/librimix/tse1/conf/slurm.conf)
- [egs2/librimix/tse1/conf/train.yaml](egs2/librimix/tse1/conf/train.yaml)
- [egs2/librimix/tse1/conf/tuning/train_enh_tse_td_speakerbeam_16k.yaml](egs2/librimix/tse1/conf/tuning/train_enh_tse_td_speakerbeam_16k.yaml)
- [egs2/librimix/tse1/db.sh](egs2/librimix/tse1/db.sh)
- [egs2/librimix/tse1/local/asr_data_prep.sh](egs2/librimix/tse1/local/asr_data_prep.sh)
- [egs2/librispeech/ssl1/conf/tuning/train_ssl_torchaudiohubert_base_960h_pretrain_it2_40ms.yaml](egs2/librispeech/ssl1/conf/tuning/train_ssl_torchaudiohubert_base_960h_pretrain_it2_40ms.yaml)
- [egs2/mini_an4/asr1/asr.sh](egs2/mini_an4/asr1/asr.sh)
- [egs2/mini_an4/asr1/scripts/audio/format_wav_scp.sh](egs2/mini_an4/asr1/scripts/audio/format_wav_scp.sh)
- [egs2/mini_an4/asr2/conf/train_asr_transformer_debug.yaml](egs2/mini_an4/asr2/conf/train_asr_transformer_debug.yaml)
- [egs2/mini_an4/enh_asr1/conf/train_debug.yaml](egs2/mini_an4/enh_asr1/conf/train_debug.yaml)
- [egs2/mini_an4/spk1/conf/train_conformer.yaml](egs2/mini_an4/spk1/conf/train_conformer.yaml)
- [egs2/mini_an4/spk1/conf/train_ecapa.yaml](egs2/mini_an4/spk1/conf/train_ecapa.yaml)
- [egs2/mini_an4/spk1/conf/train_identity.yaml](egs2/mini_an4/spk1/conf/train_identity.yaml)
- [egs2/mini_an4/spk1/conf/train_rawnet3_dataaug_debug.yaml](egs2/mini_an4/spk1/conf/train_rawnet3_dataaug_debug.yaml)
- [egs2/mini_an4/spk1/conf/train_rawnet3_debug.yaml](egs2/mini_an4/spk1/conf/train_rawnet3_debug.yaml)
- [egs2/mini_an4/spk1/conf/train_rawnet3_sampler.yaml](egs2/mini_an4/spk1/conf/train_rawnet3_sampler.yaml)
- [egs2/mini_an4/spk1/conf/train_ska.yaml](egs2/mini_an4/spk1/conf/train_ska.yaml)
- [egs2/mini_an4/spk1/conf/train_xvector.yaml](egs2/mini_an4/spk1/conf/train_xvector.yaml)
- [egs2/mini_an4/tse1/local/data.sh](egs2/mini_an4/tse1/local/data.sh)
- [egs2/mini_an4/tts1/conf/gan_tts/train_vits_debug.yaml](egs2/mini_an4/tts1/conf/gan_tts/train_vits_debug.yaml)
- [egs2/mini_an4/tts1/tts.sh](egs2/mini_an4/tts1/tts.sh)
- [espnet2/asr/encoder/hubert_encoder.py](espnet2/asr/encoder/hubert_encoder.py)
- [espnet2/asr/espnet_model.py](espnet2/asr/espnet_model.py)
- [espnet2/bin/aggregate_stats_dirs.py](espnet2/bin/aggregate_stats_dirs.py)
- [espnet2/bin/asr_inference.py](espnet2/bin/asr_inference.py)
- [espnet2/bin/hubert_train.py](espnet2/bin/hubert_train.py)
- [espnet2/bin/lm_calc_perplexity.py](espnet2/bin/lm_calc_perplexity.py)
- [espnet2/bin/tokenize_text.py](espnet2/bin/tokenize_text.py)
- [espnet2/enh/espnet_model_tse.py](espnet2/enh/espnet_model_tse.py)
- [espnet2/enh/extractor/abs_extractor.py](espnet2/enh/extractor/abs_extractor.py)
- [espnet2/enh/extractor/td_speakerbeam_extractor.py](espnet2/enh/extractor/td_speakerbeam_extractor.py)
- [espnet2/hubert/espnet_model.py](espnet2/hubert/espnet_model.py)
- [espnet2/hubert/hubert_loss.py](espnet2/hubert/hubert_loss.py)
- [espnet2/layers/global_mvn.py](espnet2/layers/global_mvn.py)
- [espnet2/main_funcs/collect_stats.py](espnet2/main_funcs/collect_stats.py)
- [espnet2/tasks/abs_task.py](espnet2/tasks/abs_task.py)
- [espnet2/tasks/asr.py](espnet2/tasks/asr.py)
- [espnet2/tasks/enh_s2t.py](espnet2/tasks/enh_s2t.py)
- [espnet2/tasks/enh_tse.py](espnet2/tasks/enh_tse.py)
- [espnet2/tasks/hubert.py](espnet2/tasks/hubert.py)
- [espnet2/tasks/lm.py](espnet2/tasks/lm.py)
- [espnet2/tasks/tts.py](espnet2/tasks/tts.py)
- [espnet2/text/sentencepiece_tokenizer.py](espnet2/text/sentencepiece_tokenizer.py)
- [espnet2/torch_utils/recursive_op.py](espnet2/torch_utils/recursive_op.py)
- [espnet2/train/collate_fn.py](espnet2/train/collate_fn.py)
- [espnet2/train/dataset.py](espnet2/train/dataset.py)
- [espnet2/train/reporter.py](espnet2/train/reporter.py)
- [espnet2/train/trainer.py](espnet2/train/trainer.py)
- [espnet2/utils/types.py](espnet2/utils/types.py)
- [test/espnet2/schedulers/test_noam_lr.py](test/espnet2/schedulers/test_noam_lr.py)
- [test/espnet2/train/test_collate_fn.py](test/espnet2/train/test_collate_fn.py)
- [test/espnet2/train/test_reporter.py](test/espnet2/train/test_reporter.py)
- [test/espnet2/utils/test_get_default_kwargs.py](test/espnet2/utils/test_get_default_kwargs.py)
- [test/espnet2/utils/test_nested_dict_action.py](test/espnet2/utils/test_nested_dict_action.py)
- [test/espnet2/utils/test_types.py](test/espnet2/utils/test_types.py)
- [test/espnet2/utils/test_yaml_no_alias_safe_dump.py](test/espnet2/utils/test_yaml_no_alias_safe_dump.py)
- [test/espnetez/test_integration_espnetez.py](test/espnetez/test_integration_espnetez.py)
- [test/espnetez/test_integration_espnetez_ft.py](test/espnetez/test_integration_espnetez_ft.py)

</details>



This page covers advanced features of ESPnet including distributed training, model deployment, testing infrastructure, and the simplified ESPnetEZ API. These topics are relevant across all tasks and represent capabilities that enable production deployment and efficient development workflows.

## Distributed Training

ESPnet2 supports distributed training across multiple GPUs and nodes through PyTorch's DistributedDataParallel (DDP) and Fairscale's ShardedDataParallel.

### Configuration Arguments

The [espnet2/tasks/abs_task.py:384-486]() file defines distributed training arguments:

| Argument | Description | Options |
|----------|-------------|---------|
| `--ngpu` | Number of GPUs per node | Integer (default: 0) |
| `--dist_backend` | Communication backend | `nccl`, `gloo` (default: `nccl`) |
| `--dist_init_method` | Initialization method | `env://`, `tcp://` (default: `env://`) |
| `--dist_launcher` | Job launcher type | `slurm`, `mpi`, `None` |
| `--multiprocessing_distributed` | Use multi-process per node | Boolean (default: False) |
| `--sharded_ddp` | Enable ShardedDataParallel | Boolean (default: False) |
| `--unused_parameters` | Find unused DDP parameters | Boolean (default: False) |
| `--gradient_as_bucket_view` | DDP optimization | Boolean (default: True) |
| `--ddp_comm_hook` | Gradient compression hook | `fp16_compress_hook`, `bf16_compress_hook`, `None` |

Sources: [espnet2/tasks/abs_task.py:384-486]()

### Distributed Training Workflow

Diagram: Distributed Training Process Flow

```mermaid
flowchart TB
    subgraph Setup["Distributed Setup (resolve_distributed_mode)"]
        ParseArgs["Parse distributed args"] --> DetectLauncher["Detect launcher:<br/>SLURM_JOB_ID, OMPI_COMM_WORLD_SIZE"]
        DetectLauncher --> SetEnv["Set environment variables:<br/>MASTER_ADDR, MASTER_PORT,<br/>WORLD_SIZE, RANK"]
    end
    
    subgraph Init["Process Initialization"]
        SetEnv --> InitProcGroup["torch.distributed.init_process_group<br/>(backend=dist_backend)"]
        InitProcGroup --> SetDevice["torch.cuda.set_device(local_rank)"]
    end
    
    subgraph Wrapper["Model Wrapping"]
        SetDevice --> CheckSharded{sharded_ddp?}
        CheckSharded -->|Yes| ShardedDDP["fairscale.ShardedDataParallel"]
        CheckSharded -->|No| RegularDDP["torch.nn.parallel.DistributedDataParallel"]
        
        ShardedDDP --> CommHook["Register DDP comm hook<br/>(fp16/bf16 compression)"]
        RegularDDP --> CommHook
    end
    
    subgraph Training["Training Loop"]
        CommHook --> TrainStep["Forward pass on local batch"]
        TrainStep --> Loss["Compute loss"]
        Loss --> Backward["Backward pass"]
        Backward --> GradSync["All-reduce gradients<br/>(torch.distributed.ReduceOp.SUM)"]
        GradSync --> OptStep["Optimizer step"]
    end
    
    OptStep --> NextIter{More iterations?}
    NextIter -->|Yes| TrainStep
    NextIter -->|No| SaveModel["Save checkpoint<br/>(rank 0 only)"]
```

Sources: [espnet2/train/distributed_utils.py](), [espnet2/train/trainer.py:252-296]()

### Multi-GPU Training

Single-node multi-GPU training using DistributedDataParallel:

```bash
# 4 GPUs on single node
./run.sh --ngpu 4
```

The [espnet2/train/trainer.py:259-275]() wraps the model in DDP with device placement:

```python
dp_model = torch.nn.parallel.DistributedDataParallel(
    model,
    device_ids=[torch.cuda.current_device()],  # Single process per GPU
    output_device=torch.cuda.current_device(),
    find_unused_parameters=trainer_options.unused_parameters,
    gradient_as_bucket_view=trainer_options.gradient_as_bucket_view,
)
```

**Important**: Unlike ESPnet1, the total batch size remains constant across GPUs. Each GPU processes `batch_size / ngpu` samples.

Sources: [espnet2/train/trainer.py:252-305]()

### Multi-Node Training

For training across multiple machines, ESPnet2 supports various job launchers:

```bash
# Example: 2 nodes with 4 GPUs each
./run.sh --ngpu 4 --num_nodes 2 --dist_launcher slurm
```

The [espnet2/train/distributed_utils.py]() module handles launcher-specific setup:

- **SLURM**: Uses `SLURM_PROCID`, `SLURM_JOB_ID`, `SLURM_NODELIST`
- **MPI**: Uses `OMPI_COMM_WORLD_RANK`, `OMPI_COMM_WORLD_SIZE`
- **Manual**: Set `RANK`, `WORLD_SIZE`, `MASTER_ADDR`, `MASTER_PORT` environment variables

Sources: [espnet2/train/distributed_utils.py]()

### Sharded Training with Fairscale

For models too large to fit in GPU memory, enable ShardedDataParallel:

```bash
./run.sh --ngpu 4 --sharded_ddp true
```

The [espnet2/train/trainer.py:253-257]() uses Fairscale's memory-efficient implementation:

```python
dp_model = fairscale.nn.data_parallel.ShardedDataParallel(
    module=model,
    sharded_optimizer=optimizers,
)
```

This shards model parameters, gradients, and optimizer states across GPUs.

Sources: [espnet2/train/trainer.py:207-257]()

### Gradient Compression

To reduce communication overhead in distributed training, use DDP communication hooks:

```bash
./run.sh --ngpu 4 --ddp_comm_hook fp16_compress_hook
```

The [espnet2/train/trainer.py:277-295]() registers compression hooks:

```python
from torch.distributed.algorithms.ddp_comm_hooks.default_hooks import (
    fp16_compress_hook,
    bf16_compress_hook,
)

dp_model.register_comm_hook(None, fp16_compress_hook)
```

This compresses gradients to FP16 before all-reduce, reducing bandwidth requirements.

Sources: [espnet2/train/trainer.py:277-295]()

## Model Zoo and Pretrained Models

ESPnet provides pretrained models through Hugging Face Hub and the `espnet_model_zoo` package.

### Loading Pretrained Models

The `from_pretrained` class method provides unified model loading across tasks. Example from [espnet2/bin/asr_inference.py:684-711]():

```python
from espnet2.bin.asr_inference import Speech2Text

# Load from model tag
speech2text = Speech2Text.from_pretrained(
    model_tag="espnet/librispeech_asr_train_asr_conformer_raw_bpe",
    device="cuda",
)

# Or specify paths directly
speech2text = Speech2Text(
    asr_train_config="config.yaml",
    asr_model_file="model.pth",
    device="cuda",
)
```

Diagram: Model Loading Architecture

```mermaid
flowchart TB
    subgraph API["Inference API Classes"]
        Speech2Text["Speech2Text<br/>(ASR)"]
        Text2Speech["Text2Speech<br/>(TTS)"]
        SeparateSpeech["SeparateSpeech<br/>(Enhancement)"]
        Speech2Understand["Speech2Understand<br/>(SLU)"]
    end
    
    subgraph Loading["Model Loading Methods"]
        FromPretrained["from_pretrained<br/>(model_tag)"]
        DirectPath["Direct instantiation<br/>(config, model_file)"]
    end
    
    subgraph Backend["Backend Components"]
        ModelZoo["espnet_model_zoo.downloader.ModelDownloader"]
        TaskBuildModel["Task.build_model_from_file"]
        LoadPretrained["torch_utils.load_pretrained_model"]
    end
    
    Speech2Text --> FromPretrained
    Text2Speech --> FromPretrained
    SeparateSpeech --> FromPretrained
    Speech2Understand --> FromPretrained
    
    Speech2Text --> DirectPath
    Text2Speech --> DirectPath
    
    FromPretrained --> ModelZoo
    ModelZoo --> |"download & unpack"| TaskBuildModel
    DirectPath --> TaskBuildModel
    
    TaskBuildModel --> LoadPretrained
    LoadPretrained --> |"model.load_state_dict"| LoadedModel["Loaded Model"]
```

Sources: [espnet2/bin/asr_inference.py:684-711](), [espnet2/tasks/asr.py:147-149]()

### Model Zoo Organization

Pretrained models are hosted on Hugging Face Hub under the `espnet` organization. Models are tagged with:

- **Task**: `asr`, `tts`, `enh`, `st`, etc.
- **Language**: `en`, `ja`, `zh`, etc.
- **Dataset**: `librispeech`, `ljspeech`, etc.
- **Architecture**: `conformer`, `transformer`, etc.

Model discovery example:

```python
from espnet_model_zoo.downloader import ModelDownloader

d = ModelDownloader()
# Search by task and language
models = d.search_models(task="asr", language="en")
```

Sources: [espnet2/bin/asr_inference.py:698-710]()

### Model Quantization

ESPnet supports dynamic quantization for deployment. Configure in [espnet2/bin/asr_inference.py:113-170]():

```bash
# Quantize ASR model for faster inference
--quantize_asr_model true \
--quantize_modules "Linear" \
--quantize_dtype "qint8"
```

The quantization implementation:

```python
import torch.quantization

qconfig_spec = set([getattr(torch.nn, q) for q in quantize_modules])
quantize_dtype = getattr(torch, quantize_dtype)  # torch.qint8

asr_model = torch.quantization.quantize_dynamic(
    asr_model, 
    qconfig_spec=qconfig_spec, 
    dtype=quantize_dtype
)
```

Supported quantization types:
- `qint8`: 8-bit integer quantization
- `float16`: 16-bit float (requires PyTorch ≥ 1.5.0)

Sources: [espnet2/bin/asr_inference.py:133-170]()

### Inference Optimization

Batch inference with [espnet2/bin/asr_inference.py:369-390]():

```python
# Enable batch beam search when all scorers support batching
if batch_size == 1:
    non_batch = [
        k for k, v in beam_search.full_scorers.items()
        if not isinstance(v, BatchScorerInterface)
    ]
    if len(non_batch) == 0:
        beam_search.__class__ = BatchBeamSearch
        logger.info("BatchBeamSearch implementation is selected.")
```

This automatically switches to efficient batch processing when applicable.

Sources: [espnet2/bin/asr_inference.py:369-390]()

## Testing and CI/CD Infrastructure

ESPnet maintains comprehensive testing infrastructure to ensure code quality and prevent regressions.

### Test Organization

The testing suite is organized in [ci/test_integration_espnet2.sh:1-336]():

| Test Category | Description | Location |
|--------------|-------------|----------|
| Unit Tests | Component-level tests | `test/espnet2/` |
| Integration Tests | Full pipeline tests | `ci/test_integration_espnet2.sh` |
| ESPnetEZ Tests | Simplified API tests | `ci/test_integration_espnetez.sh` |
| Import Tests | Verify package imports | GitHub Actions |
| Platform Tests | Cross-platform compatibility | Ubuntu, CentOS, macOS, Windows |

Sources: [ci/test_integration_espnet2.sh:1-20]()

### Integration Test Workflow

Diagram: Integration Testing Pipeline

```mermaid
flowchart TB
    subgraph PR["Pull Request Triggers"]
        CodeChange["Code Changes"] --> CIStart["GitHub Actions CI"]
    end
    
    subgraph Checks["Automated Checks"]
        CIStart --> Lint["Code Quality<br/>(flake8, shellcheck)"]
        CIStart --> UnitTest["Unit Tests<br/>(pytest)"]
        CIStart --> IntegTest["Integration Tests"]
        CIStart --> ImportTest["Import Tests"]
    end
    
    subgraph IntegTest["Integration Tests"]
        ASRTest["ASR Tests<br/>(mini_an4)"]
        TTSTest["TTS Tests<br/>(mini_an4)"]
        ENHTest["Enhancement Tests"]
        SSLTest["SSL Tests<br/>(HuBERT)"]
        
        ASRTest --> Stages["Stage-based Pipeline"]
        TTSTest --> Stages
        ENHTest --> Stages
        SSLTest --> Stages
    end
    
    subgraph Stages["Test Stages"]
        DataPrep["Stage 1: Data Prep"] --> CollectStats["Stages 2-4: Collect Stats"]
        CollectStats --> Training["Stage 5: Training<br/>(1 epoch, minimal config)"]
        Training --> Inference["Stage 6+: Inference"]
        Inference --> Scoring["Scoring & Validation"]
    end
    
    subgraph Results["Results"]
        Scoring --> Coverage["Code Coverage<br/>(codecov.io)"]
        Coverage --> MergifyCheck{All Pass?}
        MergifyCheck -->|Yes + Label| AutoMerge["Mergify Auto-Merge"]
        MergifyCheck -->|No| Block["Block Merge"]
    end
```

Sources: [ci/test_integration_espnet2.sh:20-148]()

### Running Integration Tests

The [ci/test_integration_espnet2.sh]() script tests multiple configurations:

```bash
# Test ASR with different feature types and token types
feats_types="raw fbank_pitch"
token_types="bpe char"

for t in ${feats_types}; do
    for t2 in ${token_types}; do
        ./run.sh --use_lm true --ngpu 0 --stage 6 --stop-stage 13 \
            --feats-type "${t}" --token-type "${t2}"
    done
done
```

Specific test examples from [ci/test_integration_espnet2.sh:24-52]():

- Raw features with BPE tokens
- Fbank+pitch features with character tokens
- Streaming ASR with contextual block transformers
- Multi-speaker ASR with PIT models
- Transducer models with RNN-T loss

Sources: [ci/test_integration_espnet2.sh:24-148]()

### Continuous Integration with GitHub Actions

The CI pipeline runs on multiple events:

```yaml
# .github/workflows/ci.yml (conceptual)
on:
  pull_request:
    branches: [master]
  push:
    branches: [master]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout code
      - name: Setup Python
      - name: Install dependencies
      - name: Run tests with coverage
      - name: Upload coverage to Codecov
```

Sources: [ci/test_integration_espnet2.sh:1-10]()

### Mergify Auto-Merge System

The [.mergify.yml]() configuration automates merging of approved PRs:

```yaml
pull_request_rules:
  - name: automatic merge when CI passes
    conditions:
      - check-success=CI
      - label=auto-merge
      - "#approved-reviews-by>=1"
    actions:
      merge:
        method: merge
```

Auto-labeling based on file paths helps categorize PRs:

```yaml
- name: Add ASR label
  conditions:
    - files~=^egs2/.*/asr1/
  actions:
    label:
      add: [ASR]
```

Sources: [ci/test_integration_espnet2.sh:1-10]()

### Testing Best Practices

When contributing to ESPnet:

1. **Add unit tests** for new components in `test/espnet2/`
2. **Run integration tests locally** before submitting PRs:
   ```bash
   cd ci/
   ./test_integration_espnet2.sh
   ```
3. **Check code coverage**: Ensure new code has adequate test coverage
4. **Test multiple configurations**: Verify different feature types, token types, etc.

Sources: [ci/test_integration_espnet2.sh:1-336]()

## ESPnetEZ: Simplified API

ESPnetEZ provides a high-level API for rapid prototyping and simplified training workflows.

### ESPnetEZ Architecture

Diagram: ESPnetEZ API Design

```mermaid
flowchart TB
    subgraph UserAPI["User-Facing API"]
        Config["ez.config.from_yaml<br/>(task, config_path)"]
        Task["ez.tasks.<Task>Trainer<br/>(ASR, TTS, ENH, etc.)"]
        Finetune["ez.finetune<br/>(with LoRA adapters)"]
    end
    
    subgraph Core["Core ESPnet2 Integration"]
        Config --> TaskClass["Task classes<br/>(ASRTask, TTSTask)"]
        Task --> BuildModel["build_model()"]
        Task --> BuildOptimizer["build_optimizers()"]
        Task --> BuildDataset["build_dataset()"]
        
        BuildModel --> TrainLoop["Trainer.run()"]
        BuildOptimizer --> TrainLoop
        BuildDataset --> TrainLoop
    end
    
    subgraph Features["ESPnetEZ Features"]
        AutoSPM["Automatic sentencepiece<br/>model training"]
        AutoStats["Automatic stats<br/>collection"]
        SimpleFinetune["Simplified fine-tuning<br/>with LoRA"]
        
        AutoSPM --> Task
        AutoStats --> Task
        SimpleFinetune --> Finetune
    end
    
    subgraph Adapters["Adapter Support"]
        Finetune --> CreateAdapter["create_lora_adapter()"]
        CreateAdapter --> FreezeParams["Freeze base model"]
        FreezeParams --> TrainAdapter["Train LoRA params only"]
    end
```

Sources: [test/espnetez/test_integration_espnetez.py:1-300]()

### Basic Usage

Example from [test/espnetez/test_integration_espnetez.py:93-204]():

```python
import espnetez as ez

# 1. Load configuration
training_config = ez.config.from_yaml("asr", "conf/train_asr.yaml")
training_config["max_epoch"] = 10
training_config["ngpu"] = 1

# 2. Define data sources
data_info = {
    "speech": ["wav.scp", "sound"],
    "text": ["text", "text"],
}

# 3. Create trainer
trainer = ez.Trainer(
    task="asr",
    train_config=training_config,
    train_dump_dir="dump/train",
    valid_dump_dir="dump/valid",
    data_info=data_info,
    output_dir="exp/asr_train",
)

# 4. Train
trainer.train()
```

Sources: [test/espnetez/test_integration_espnetez.py:93-204]()

### Fine-tuning with LoRA

ESPnetEZ simplifies fine-tuning with Low-Rank Adaptation (LoRA) as shown in [test/espnetez/test_integration_espnetez_ft.py:89-150]():

```python
from espnet2.layers.create_adapter_fn import create_lora_adapter

# 1. Load pretrained model
pretrained_model = ASRInference.from_pretrained(
    "exp/asr/config.yaml",
    "exp/asr/model.pth",
)

# 2. Apply LoRA adapters
def build_model_fn(args):
    pretrained_model = get_pretrained_model(args)
    model = pretrained_model.asr_model
    
    # Apply LoRA to specified modules
    create_lora_adapter(
        model,
        target_modules=["w_1", "w_2", "merge_proj"],
        r=8,  # LoRA rank
        alpha=8,
    )
    
    # Freeze non-LoRA parameters
    for n, p in model.named_parameters():
        if "lora" not in n:
            p.requires_grad = False
    
    return model

# 3. Fine-tune with LoRA
trainer = ez.Trainer(
    task="asr",
    train_config=config,
    train_dump_dir=train_dump_path,
    valid_dump_dir=valid_dump_path,
    data_info=data_info,
    output_dir=output_dir,
    build_model_fn=build_model_fn,
)

trainer.train()
```

LoRA reduces memory requirements and speeds up fine-tuning by only training low-rank adapter matrices.

Sources: [test/espnetez/test_integration_espnetez_ft.py:89-150]()

### Task Support

ESPnetEZ supports all major ESPnet tasks as defined in [test/espnetez/test_integration_espnetez.py:8-25]():

| Task | ESPnetEZ Support | Notes |
|------|-----------------|-------|
| `asr` | ✓ | Standard ASR |
| `asr_transducer` | ✓ | RNN-T models |
| `tts` | ✓ | Text-to-speech |
| `gan_tts` | ✓ | GAN-based TTS |
| `enh` | ✓ | Speech enhancement |
| `enh_tse` | ✓ | Target speaker extraction |
| `enh_s2t` | ✓ | Enhancement + ASR |
| `lm` | ✓ | Language modeling |
| `mt` | ✓ | Machine translation |
| `st` | ✓ | Speech translation |
| `slu` | ✓ | Spoken language understanding |
| `spk` | ✓ | Speaker verification |
| `s2t` | ✓ | Speech to text (general) |
| `s2st` | ✓ | Speech to speech translation |

Sources: [test/espnetez/test_integration_espnetez.py:8-25]()

### Automatic Features

ESPnetEZ automates common preprocessing steps:

```python
# Automatically train sentencepiece model
trainer = ez.Trainer(
    ...,
    train_sentencepiece=True,  # Trains BPE model automatically
)

# Automatically collect statistics for normalization
trainer.collect_stats()  # Called automatically before training

# Run complete pipeline
trainer.train()  # Includes stats collection if needed
```

The implementation in [test/espnetez/test_integration_espnetez.py:67-80]() handles these automatically based on flags.

Sources: [test/espnetez/test_integration_espnetez.py:67-80]()

## Summary

This page covered advanced usage topics in ESPnet, including:

1. Distributed training with multi-GPU and multi-node setups
2. Working with pretrained models from the ESPnet Model Zoo
3. Streaming ASR for real-time applications
4. Transducer models and advanced decoding strategies
5. Model optimization techniques like quantization and Flash Attention
6. Integration with self-supervised learning representations
7. Comparison with OpenAI Whisper
8. Installation of optional components
9. Advanced TTS synthesis with neural vocoders

These advanced features enable ESPnet users to push the boundaries of speech processing research and applications by leveraging the full capabilities of the toolkit.

---

