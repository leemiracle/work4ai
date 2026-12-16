<!-- source: DeepWiki mcp.deepwiki.com · repo espnet/espnet · page 1 Overview of ESPnet · fetched 2026-11-19 -->

# Overview of ESPnet

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.mergify.yml](.mergify.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [ci/install.sh](ci/install.sh)
- [ci/test_integration_espnet1.sh](ci/test_integration_espnet1.sh)
- [ci/test_python_espnet1.sh](ci/test_python_espnet1.sh)
- [ci/test_python_espnetez.sh](ci/test_python_espnetez.sh)
- [ci/test_shell_espnet1.sh](ci/test_shell_espnet1.sh)
- [ci/test_shell_espnet2.sh](ci/test_shell_espnet2.sh)
- [codecov.yml](codecov.yml)
- [doc/apis/espnet_bin.rst](doc/apis/espnet_bin.rst)
- [doc/apis/utils_py.rst](doc/apis/utils_py.rst)
- [doc/tutorial.md](doc/tutorial.md)
- [egs/csmsc/tts1/RESULTS.md](egs/csmsc/tts1/RESULTS.md)
- [egs/ljspeech/tts1/RESULTS.md](egs/ljspeech/tts1/RESULTS.md)
- [espnet/nets/pytorch_backend/ctc.py](espnet/nets/pytorch_backend/ctc.py)
- [espnet/nets/pytorch_backend/wavenet.py](espnet/nets/pytorch_backend/wavenet.py)
- [setup.py](setup.py)
- [tools/Makefile](tools/Makefile)
- [tools/check_install.py](tools/check_install.py)
- [tools/installers/install_torch.sh](tools/installers/install_torch.sh)
- [utils/average_checkpoints.py](utils/average_checkpoints.py)
- [utils/generate_wav.sh](utils/generate_wav.sh)
- [utils/generate_wav_from_fbank.py](utils/generate_wav_from_fbank.py)
- [utils/recog_wav.sh](utils/recog_wav.sh)
- [utils/synth_wav.sh](utils/synth_wav.sh)

</details>



ESPnet is an end-to-end speech processing toolkit that provides a comprehensive framework for various speech-related tasks. Built on PyTorch, ESPnet follows Kaldi-style data processing while offering modern deep learning approaches for speech technology research and development.

## Introduction

ESPnet provides a unified framework for multiple speech processing tasks through two main implementations: **ESPnet1** (legacy, located in [espnet/]() and [egs/]()) and **ESPnet2** (current, located in [espnet2/]() and [egs2/]()). Both versions share core neural network implementations in [espnet/nets/pytorch_backend/]() while offering different training infrastructures and recipe systems.

The toolkit uses PyTorch as its deep learning backend and follows Kaldi-style data processing for compatibility with existing speech processing workflows. ESPnet2 has evolved to be independent from Kaldi for most operations, offering on-the-fly feature extraction and modern distributed training capabilities.

### ESPnet Ecosystem Architecture

```mermaid
graph TB
    subgraph "ESPnet Core Library"
        subgraph "ESPnet1 (Legacy)"
            E1Train["espnet/asr/pytorch_backend/asr.py<br/>espnet/tts/pytorch_backend/tts.py"]
            E1Models["espnet/nets/pytorch_backend/<br/>e2e_asr_*.py, e2e_tts_*.py"]
            E1Recipes["egs/*/asr1/run.sh<br/>Kaldi-dependent"]
        end
        
        subgraph "ESPnet2 (Modern)"
            E2Tasks["espnet2/tasks/<br/>AbsTask, ASRTask, TTSTask"]
            E2Models["espnet2/asr/espnet_model.py<br/>espnet2/tts/espnet_model.py"]
            E2Bin["espnet2/bin/<br/>asr_train.py, tts_train.py"]
            E2Recipes["egs2/TEMPLATE/<br/>asr.sh, tts.sh"]
        end
        
        SharedNets["espnet/nets/pytorch_backend/<br/>transformer/, conformer/, ctc.py"]
        BeamSearch["espnet/nets/beam_search.py<br/>espnet/nets/batch_beam_search.py"]
    end
    
    subgraph "External Dependencies"
        PyTorch["PyTorch (torch>=1.11.0)"]
        Kaldi["Kaldi (optional in ESPnet2)"]
        Lightning["Lightning (training)"]
        HF["HuggingFace (model zoo)"]
    end
    
    subgraph "Infrastructure"
        Tools["tools/Makefile<br/>Installation & setup"]
        CI["ci/*.sh<br/>GitHub Actions"]
        ModelZoo["espnet_model_zoo<br/>Pre-trained models"]
    end
    
    E1Train --> E1Models
    E1Models --> SharedNets
    E1Recipes --> Kaldi
    
    E2Tasks --> E2Models
    E2Bin --> E2Tasks
    E2Models --> SharedNets
    E2Recipes -.->|optional| Kaldi
    
    SharedNets --> PyTorch
    E2Bin --> Lightning
    
    BeamSearch --> E1Models
    BeamSearch --> E2Models
    
    ModelZoo --> HF
    Tools --> PyTorch
    CI --> E1Recipes
    CI --> E2Recipes
```

Sources: [README.md:3-42](), [espnet/nets/pytorch_backend/ctc.py:1-273](), [espnet2/tasks/abs_task.py](), [tools/Makefile:1-309](), [ci/install.sh:1-80]()

## Supported Tasks

ESPnet supports a wide range of speech-related tasks. Each task has a corresponding task class in [espnet2/tasks/]() and training/inference scripts in [espnet2/bin/]().

| Task | Task Class | Training Script | Key Features |
|------|------------|-----------------|--------------|
| **ASR** | `espnet2/tasks/asr.py` | `espnet2/bin/asr_train.py` | Hybrid CTC/attention, Transformer, Conformer, Branchformer |
| **ASR-Transducer** | `espnet2/tasks/asr_transducer.py` | `espnet2/bin/asr_transducer_train.py` | RNN-T, streaming ASR, various search algorithms |
| **TTS** | `espnet2/tasks/tts.py` | `espnet2/bin/tts_train.py` | Tacotron2, Transformer-TTS, FastSpeech, VITS, JETS |
| **SE/SS** | `espnet2/tasks/enh.py` | `espnet2/bin/enh_train.py` | TasNet, DPRNN, Conformer-based separators |
| **ST** | `espnet2/tasks/st.py` | `espnet2/bin/st_train.py` | Encoder-decoder with attention, multitask training |
| **MT** | `espnet2/tasks/mt.py` | `espnet2/bin/mt_train.py` | Transformer-based machine translation |
| **SLU** | `espnet2/tasks/slu.py` | `espnet2/bin/slu_train.py` | Intent classification, slot filling, ASR multitask |
| **SVS** | `espnet2/tasks/svs.py` | `espnet2/bin/svs_train.py` | Xiaoice, VISinger, score-conditioned synthesis |
| **SSL** | `espnet2/tasks/hubert.py` | `espnet2/bin/hubert_train.py` | HuBERT pre-training with k-means clustering |
| **LM** | `espnet2/tasks/lm.py` | `espnet2/bin/lm_train.py` | RNNLM, TransformerLM for ASR rescoring |
| **Speaker Diarization** | `espnet2/tasks/diar.py` | `espnet2/bin/diar_train.py` | EEND, speaker embedding extraction |
| **S2T** | `espnet2/tasks/s2t.py` | `espnet2/bin/s2t_train.py` | Whisper-style multilingual multitask models |

### Recipe Organization

Each task has recipes in [egs2/]() following the pattern `egs2/<corpus>/<task>/`. Example:
- `egs2/librispeech/asr1/` - ASR recipe for LibriSpeech
- `egs2/ljspeech/tts1/` - TTS recipe for LJSpeech  
- `egs2/wsj0_2mix/enh1/` - Enhancement recipe for WSJ0-2mix

All recipes inherit from templates in [egs2/TEMPLATE/]() which provide standardized `asr.sh`, `tts.sh`, `enh.sh`, etc.

Sources: [README.md:40-249](), [espnet2/tasks/](), [espnet2/bin/](), [egs2/TEMPLATE/]()

## ESPnet2 Architecture

ESPnet2 provides a three-layer architecture: **Tasks** (factory pattern for building experiments), **Models** (neural network implementations), and **Training Infrastructure** (shared across all tasks).

### Key Design Principles

1. **Independence from Kaldi/Chainer**: No dependencies on Kaldi binaries or Chainer for core functionality
2. **On-the-fly processing**: Feature extraction and text processing during training (no pre-dumping required)
3. **Distributed training**: Native support for `DistributedDataParallel`, `ShardedDataParallel`, multi-node via Slurm/MPI
4. **Template recipes**: Single template in [egs2/TEMPLATE/]() can be applied to any corpus
5. **Dynamic configuration**: `ClassChoices` pattern allows selecting components via YAML configs

### Task Hierarchy and Component Selection

```mermaid
graph TB
    subgraph "Task Layer (Factory Pattern)"
        AbsTask["espnet2/tasks/abs_task.py<br/>AbsTask (abstract base)"]
        
        AbsTask --> ASRTask["espnet2/tasks/asr.py<br/>ASRTask"]
        AbsTask --> TTSTask["espnet2/tasks/tts.py<br/>TTSTask"]
        AbsTask --> ENHTask["espnet2/tasks/enh.py<br/>EnhancementTask"]
        AbsTask --> TransTask["espnet2/tasks/asr_transducer.py<br/>ASRTransducerTask"]
        AbsTask --> STTask["espnet2/tasks/st.py<br/>STTask"]
        AbsTask --> LMTask["espnet2/tasks/lm.py<br/>LMTask"]
    end
    
    subgraph "Model Layer"
        ASRModel["espnet2/asr/espnet_model.py<br/>ESPnetASRModel"]
        TTSModel["espnet2/tts/espnet_model.py<br/>ESPnetTTSModel"]
        ENHModel["espnet2/enh/espnet_model.py<br/>ESPnetEnhancementModel"]
        TransModel["espnet2/asr_transducer/espnet_transducer_model.py<br/>ESPnetASRTransducerModel"]
    end
    
    subgraph "Component Choices (ClassChoices)"
        Encoders["encoder_choices<br/>- TransformerEncoder<br/>- ConformerEncoder<br/>- VGGRNNEncoder<br/>- HubertEncoder"]
        Decoders["decoder_choices<br/>- TransformerDecoder<br/>- RNNDecoder<br/>- TransducerDecoder"]
        Frontends["frontend_choices<br/>- DefaultFrontend (STFT)<br/>- S3prlFrontend<br/>- FusedFrontends"]
    end
    
    ASRTask -->|"build_model()"| ASRModel
    TTSTask -->|"build_model()"| TTSModel
    ENHTask -->|"build_model()"| ENHModel
    TransTask -->|"build_model()"| TransModel
    
    ASRTask --> Encoders
    ASRTask --> Decoders
    ASRTask --> Frontends
    
    subgraph "Training Infrastructure"
        Trainer["espnet2/train/trainer.py<br/>Trainer class"]
        Reporter["espnet2/train/reporter.py<br/>Reporter (metrics)"]
        Dataset["espnet2/train/dataset.py<br/>ESPnetDataset"]
        Preprocessor["espnet2/train/preprocessor.py<br/>CommonPreprocessor"]
    end
    
    AbsTask -->|"instantiates"| Trainer
    AbsTask -->|"builds"| Dataset
    AbsTask -->|"builds"| Preprocessor
    Trainer --> Reporter
```

Sources: [README.md:250-268](), [espnet2/tasks/abs_task.py](), [espnet2/tasks/asr.py](), [espnet2/asr/espnet_model.py](), [espnet2/train/trainer.py]()

### Task Abstraction System

The `AbsTask` class in [espnet2/tasks/abs_task.py]() provides the factory pattern for building all components. Each task implements:

| Method | Purpose | Returns |
|--------|---------|---------|
| `build_model()` | Construct neural network from config | `AbsESPnetModel` instance |
| `build_collate_fn()` | Create data collation function | Callable for batching |
| `build_preprocess_fn()` | Setup preprocessing pipeline | Tuple of preprocessors |
| `build_optimizers()` | Initialize optimizer & scheduler | Tuple of (optimizer, scheduler) |
| `collect_stats()` | Gather dataset statistics | Statistics dict |
| `main()` | Entry point for training script | None |

**Key Classes:**

```python
# espnet2/tasks/abs_task.py
class AbsTask:
    @classmethod
    @abstractmethod
    def add_task_arguments(cls, parser: ArgumentParser)
    
    @classmethod
    @abstractmethod  
    def build_model(cls, args: argparse.Namespace) -> AbsESPnetModel
    
    @classmethod
    def build_collate_fn(cls, args, train: bool) -> Callable
    
    @classmethod
    def build_preprocess_fn(cls, args, train: bool) -> Optional[Callable]
```

**ClassChoices Pattern:**

Tasks use `ClassChoices` to dynamically select components:

```python
# Example from espnet2/tasks/asr.py
encoder_choices = ClassChoices(
    "encoder",
    classes=dict(
        transformer=TransformerEncoder,
        conformer=ConformerEncoder,
        branchformer=BranchformerEncoder,
        ...
    ),
    default="rnn"
)
```

This generates CLI arguments like `--encoder transformer --encoder_conf {...}` and allows configuration via YAML files.

Sources: [espnet2/tasks/abs_task.py](), [espnet2/tasks/asr.py](), [espnet2/utils/build_dataclass.py]()

## Recipe System

ESPnet2 recipes follow a **stage-based pipeline** defined in task scripts ([egs2/TEMPLATE/asr1/asr.sh](), [egs2/TEMPLATE/tts1/tts.sh](), etc.). All corpus-specific recipes inherit from these templates.

### Training Pipeline Stages

```mermaid
graph TB
    Start["./asr.sh or ./tts.sh"] --> Stage1["Stage 1: Data Preparation<br/>local/data.sh<br/>→ data/train, data/dev"]
    
    Stage1 --> Stage2["Stage 2-4: Statistics Collection<br/>espnet2/bin/*_train.py --collect_stats true<br/>→ exp/stats/train/"]
    
    Stage2 --> Stage5["Stage 5: Model Training<br/>espnet2/bin/*_train.py<br/>→ exp/*/valid.*.best.pth"]
    
    Stage5 --> Stage6["Stage 6-8: Model Averaging<br/>utils/average_checkpoints.py<br/>→ exp/*/average.pth"]
    
    Stage6 --> Stage9["Stage 9+: Inference<br/>espnet2/bin/*_inference.py<br/>→ exp/*/decode_*/logdir/"]
    
    Stage9 --> Scoring["Stage 10+: Scoring<br/>scripts/utils/score_*.sh<br/>→ exp/*/RESULTS.txt"]
    
    subgraph "Key Files"
        Config["conf/train.yaml<br/>conf/decode.yaml"]
        Scripts["scripts/utils/<br/>various utilities"]
        PathSh["path.sh<br/>cmd.sh<br/>db.sh"]
    end
    
    Config --> Stage5
    Config --> Stage9
    PathSh --> Start
    Scripts --> Scoring
    
    subgraph "Distributed Training"
        DistSetup["torch.distributed.launch<br/>or torchrun"]
        DDP["DistributedDataParallel"]
        
        DistSetup --> Stage5
        Stage5 --> DDP
    end
```

### Directory Structure

```
egs2/<corpus>/<task>/
├── conf/
│   ├── train.yaml              # Training configuration
│   ├── decode.yaml             # Inference configuration  
│   └── tuning/                 # Additional configs for experiments
├── local/
│   ├── data.sh                 # Corpus-specific data prep
│   └── path.sh                 # Environment variables
├── scripts/                    # Symlink to egs2/TEMPLATE/asr1/scripts
├── pyscripts/                  # Symlink to egs2/TEMPLATE/asr1/pyscripts
├── steps/ & utils/             # Kaldi-style utilities (optional)
├── db.sh                       # Dataset download paths
├── path.sh                     # ESPnet environment setup
├── cmd.sh                      # Job scheduler configuration
├── run.sh                      # High-level recipe orchestration
└── asr.sh (or tts.sh, etc.)   # Task-specific training pipeline
```

### Example Usage

```bash
# Run full pipeline for LibriSpeech ASR
cd egs2/librispeech/asr1
./run.sh --stage 1 --stop_stage 13

# Run only training (skip data prep and stats)
./run.sh --stage 5 --stop_stage 5 --train_config conf/tuning/train_conformer.yaml

# Run inference only with specific model
./run.sh --stage 9 --stop_stage 10 --asr_exp exp/asr_train_conformer/
```

Sources: [egs2/TEMPLATE/asr1/asr.sh](), [egs2/TEMPLATE/tts1/tts.sh](), [CONTRIBUTING.md:50-89](), [doc/tutorial.md:16-27]()

### Recipe Structure

ESPnet2 recipes follow a common directory structure designed for standardization across different datasets and tasks:

```
egs2/dataset_name/task/
  ├── conf/         # Configuration files
  │   ├── train.yaml         # Default training configuration
  │   ├── decode.yaml        # Default decoding configuration
  │   └── tuning/            # Additional configurations for experiments
  ├── scripts/      # Bash and Python scripts
  ├── pyscripts/    # Python utilities
  ├── local/        # Dataset-specific scripts
  ├── steps/        # Common scripts from Kaldi
  ├── utils/        # Common utilities from Kaldi
  ├── db.sh         # Dataset paths
  ├── path.sh       # Environment setup
  ├── cmd.sh        # Job scheduler configuration
  ├── run.sh        # Main experiment script
  └── task.sh       # Task-specific script (asr.sh, tts.sh, etc.)
```

Sources: [doc/espnet2_tutorial.md:77-90](), [CONTRIBUTING.md:78-102]()

## Model Architectures

ESPnet supports multiple model architectures for different speech processing tasks.

### ASR Models

ESPnet supports several ASR architectures:

| Architecture | Description | Key Features |
|--------------|-------------|--------------|
| Hybrid CTC/Attention | Combines CTC and attention models | Fast/accurate training, joint decoding |
| Transducer | RNN-Transducer and variants | Custom encoders, various decoder types, streaming capabilities |
| Transformer/Conformer | Transformer-based encoders/decoders | State-of-the-art performance |
| Branchformer | Parallel branches of self-attention and convolution | Efficient and effective modeling |
| E-Branchformer | Enhanced Branchformer with improved architecture | Better performance than Branchformer |
| Non-autoregressive | Mask-CTC and variants | Fast generation |

```mermaid
flowchart TD
    subgraph "ASR Architectures"
        subgraph "Attention-based"
            attn_enc["Encoder (Transformer/Conformer/Branchformer)"]
            attn_dec["Attention Decoder"]
            attn_enc --> attn_dec
            attn_enc --> ctc["CTC"]
            
            attn_dec & ctc --> hybrid["Joint Decoding"]
        end
        
        subgraph "Transducer-based"
            trans_enc["Encoder (Transformer/Conformer/Branchformer)"]
            trans_dec["Prediction Network (RNN/Stateless)"]
            joint["Joint Network"]
            
            trans_enc --> joint
            trans_dec --> joint
            joint --> trans_out["Text Output"]
        end
        
        subgraph "Non-autoregressive"
            nar_enc["Encoder"]
            mask["Mask-CTC/FastSpeech-like"]
            
            nar_enc --> mask
            mask --> nar_out["Text Output"]
        end
    end
```

Sources: [README.md:72-115](), [espnet2/asr_transducer/espnet_transducer_model.py:30-130](), [espnet2/asr_transducer/beam_search_transducer.py:1-200]()

### TTS Models

ESPnet supports various text-to-speech architectures:

| Architecture | Description | Key Features |
|--------------|-------------|--------------|
| Tacotron 2 | Sequence-to-sequence with attention | Standard autoregressive TTS model |
| Transformer-TTS | Transformer-based TTS | Parallel computation, better alignments |
| FastSpeech/FastSpeech2 | Non-autoregressive TTS | Fast generation, robust control |
| VITS | End-to-end text-to-wav model | One-stage training, high-quality audio |
| JETS | Joint End-to-end TTS | High-quality, fast generation |

```mermaid
flowchart TD
    subgraph "TTS Architectures"
        subgraph "Autoregressive"
            ar_input["Text Input"]
            ar_enc["Text Encoder (Tacotron2/Transformer)"]
            ar_dec["Spectrogram Decoder"]
            ar_post["Postnet"]
            ar_voc["Vocoder"]
            
            ar_input --> ar_enc --> ar_dec --> ar_post --> ar_voc
            ar_voc --> ar_out["Speech Output"]
        end
        
        subgraph "Non-autoregressive"
            nar_input["Text Input"]
            nar_enc["Text Encoder"]
            dur_pred["Duration Predictor"]
            len_reg["Length Regulator"]
            nar_dec["Mel-Spectrogram Decoder"]
            nar_voc["Vocoder"]
            
            nar_input --> nar_enc --> dur_pred --> len_reg --> nar_dec --> nar_voc
            nar_voc --> nar_out["Speech Output"]
        end
        
        subgraph "End-to-End"
            e2e_input["Text Input"]
            e2e_model["VITS/JETS"]
            
            e2e_input --> e2e_model --> e2e_out["Speech Output"]
        end
    end
```

Sources: [README.md:122-152](), [utils/synth_wav.sh:1-100]()

### Speech Enhancement Models

ESPnet provides a unified encoder-separator-decoder structure for speech enhancement:

```mermaid
flowchart LR
    subgraph "Speech Enhancement Architecture"
        input["Noisy/Mixed Speech"]
        
        subgraph "Encoder"
            stft["STFT"]
            conv["Convolutional Encoder"]
        end
        
        subgraph "Separator"
            sep_types["Separator Types:
            - TasNet
            - DPRNN
            - SkiM
            - Conformer
            - Neural Beamformers"]
        end
        
        subgraph "Decoder"
            istft["iSTFT"]
            deconv["Transposed Convolution"]
        end
        
        input --> stft & conv
        stft & conv --> sep_types
        sep_types --> istft & deconv
        istft & deconv --> output["Enhanced/Separated Speech"]
    end
```

Sources: [README.md:158-172]()

## Installation and Setup

ESPnet provides multiple installation methods depending on use case.

### Installation Methods

| Method | Use Case | Command |
|--------|----------|---------|
| **PyPI (basic)** | Python module only, no training | `pip install espnet` |
| **PyPI (extended)** | Module + extras | `pip install "espnet[all]"` |
| **From source** | Full development, training recipes | See below |

### Full Installation (Recommended for Training)

The [tools/Makefile]() orchestrates installation of all dependencies:

```bash
# 1. Clone repository
git clone https://github.com/espnet/espnet
cd espnet/tools

# 2. Setup Python environment (choose one)
make python=3.10  # Using system python
# OR
./setup_miniforge.sh venv espnet 3.10  # Using conda

# 3. Install ESPnet and dependencies
make TH_VERSION=2.7.1

# 4. Install optional components (as needed)
make warp-transducer.done  # For RNN-T
make fairseq.done          # For joint training with fairseq
make s3prl.done            # For self-supervised features
make transformers.done     # For pre-trained models
make parallel-wavegan.done # For TTS vocoders
make k2.done              # For WFST-based decoding
```

### Key Installation Files

| File | Purpose |
|------|---------|
| [tools/Makefile]() | Main installation orchestrator, defines targets for all dependencies |
| [tools/installers/install_torch.sh]() | PyTorch installation with CUDA version management |
| [setup.py]() | ESPnet package definition, specifies core dependencies |
| [tools/activate_python.sh]() | Generated script to activate the Python environment |
| [ci/install.sh]() | CI installation script, shows minimal required setup |

### Core Dependencies (from [setup.py:9-118]())

```python
requirements = {
    "install": [
        "torch>=1.11.0",           # Deep learning framework
        "lightning",                # Training framework  
        "numpy>=2.0.0",            # Numerical computations
        "soundfile>=0.10.2",       # Audio I/O
        "kaldiio>=2.18.0",         # Kaldi-format data reading
        "sentencepiece==0.2.0",    # Subword tokenization
        "librosa>=0.10.2",         # Audio processing
        "PyYAML>=5.1.2",           # Configuration files
        "hydra-core",              # Configuration management
        # ... (see setup.py for complete list)
    ],
    "train": [
        "matplotlib",              # Plotting
        "tensorboard>=1.14",       # Training visualization
        "wandb",                   # Experiment tracking
    ],
    "recipe": [
        "espnet_model_zoo",        # Pre-trained model management
        "gdown",                   # Google Drive downloads
        "resampy",                 # Audio resampling
        # ... (see setup.py for complete list)
    ],
}
```

### Verification

Check installation with [tools/check_install.py]():

```bash
cd tools
. ./activate_python.sh
python check_install.py
```

Sources: [README.md:269-294](), [setup.py:9-165](), [tools/Makefile:1-309](), [tools/installers/install_torch.sh:1-450](), [ci/install.sh:1-80](), [tools/check_install.py:1-200]()

## Advanced Features

### Distributed Training

ESPnet2 natively supports distributed training through [espnet2/train/trainer.py](). Configuration is handled via command-line arguments:

```bash
# Single-node multi-GPU (4 GPUs)
./asr.sh --ngpu 4 --train_config conf/train.yaml

# Multi-node via Slurm
./asr.sh --ngpu 8 --num_nodes 2 \
  --train_config conf/train.yaml \
  --distributed_launch_args "--multiprocessing_distributed"
```

**Supported Backends:**

| Backend | Configuration | Use Case |
|---------|---------------|----------|
| `DistributedDataParallel` | Default for multi-GPU | Standard distributed training |
| `ShardedDataParallel` | `--use_fairscale true` | Memory-efficient training (via fairscale) |
| `DeepSpeed` | `--use_deepspeed true` | Large model training with ZeRO optimization |

**Key Implementation:**
- [espnet2/train/trainer.py]() - Main `Trainer` class with DDP support
- [espnet2/train/distributed_utils.py]() - Distributed setup utilities
- [espnet2/schedulers/warmup_lr.py]() - Learning rate scheduling for distributed training

**Important Notes:**
- Total batch size remains constant across GPUs (unlike ESPnet1)
- Manually increase batch size when increasing GPU count
- See [doc/espnet2_tutorial.md]() for batch size scaling guidelines

Sources: [README.md:250-268](), [doc/espnet2_tutorial.md:219-232](), [doc/tutorial.md:9-15](), [espnet2/train/trainer.py]()

### Streaming ASR

ESPnet supports streaming (online) ASR with blockwise synchronous beam search:

```mermaid
flowchart LR
    subgraph "Streaming ASR"
        audio["Continuous Audio Input"]
        blocks["Blockwise Processing"]
        enc["Contextual Block Transformer/Conformer"]
        dec["Synchronous Beam Search"]
        output["Incremental Output"]
        
        audio --> blocks --> enc --> dec --> output
    end
```

Sources: [doc/espnet2_tutorial.md:354-384](), [espnet2/bin/asr_transducer_inference.py:195-245]()

### Transducer Models

ESPnet provides comprehensive support for Transducer models, including different encoder architectures, decoder types, and beam search algorithms:

```mermaid
flowchart TD
    subgraph "Transducer Architecture"
        subgraph "Encoder Options"
            conformer["Conformer"]
            branchformer["Branchformer"]
            e_branchformer["E-Branchformer"]
            conv1d["Conv1D"]
        end
        
        subgraph "Decoder Options"
            rnn["RNN-based"]
            stateless["Stateless (1D Conv)"]
            rwkv["RWKV"]
            mega["MEGA"]
        end
        
        subgraph "Joint Network"
            joint["Feed-forward Network"]
        end
        
        subgraph "Search Algorithms"
            default["Default Beam Search"]
            tsd["Time Synchronous Decoding"]
            alsd["Alignment-Length Sync Decoding"]
            maes["Modified Adaptive Expansion Search"]
        end
        
        encoder_output["Encoder Output"] --> joint
        decoder_output["Decoder Output"] --> joint
        joint --> search["Beam Search"]
        search --> default & tsd & alsd & maes
    end
```

Sources: [espnet2/asr_transducer/beam_search_transducer.py:46-134](), [espnet2/asr_transducer/encoder/encoder.py:1-10](), [espnet2/asr_transducer/decoder/rnn_decoder.py:1-20](), [README.md:83-102]()

### Model Zoo and Pre-trained Models

ESPnet provides 100+ pre-trained models through the **espnet_model_zoo** package and HuggingFace Hub. Models can be used for inference without training or as starting points for fine-tuning.

#### Model Discovery and Loading

```mermaid
graph LR
    subgraph "Model Distribution"
        HF["HuggingFace Hub<br/>huggingface.co/espnet"]
        Zenodo["Zenodo<br/>(legacy, deprecated)"]
    end
    
    subgraph "Python API"
        ModelZoo["espnet_model_zoo package"]
        Query["ModelDownloader<br/>.query() by task/corpus/lang"]
        Download["ModelDownloader<br/>.download()"]
    end
    
    subgraph "Inference APIs"
        Speech2Text["espnet2.bin.asr_inference<br/>Speech2Text class"]
        Text2Speech["espnet2.bin.tts_inference<br/>Text2Speech class"]
        SeparateSpeech["espnet2.bin.enh_inference<br/>SeparateSpeech class"]
    end
    
    HF --> ModelZoo
    Zenodo -.->|"deprecated"| ModelZoo
    
    ModelZoo --> Query
    Query --> Download
    Download --> Speech2Text
    Download --> Text2Speech
    Download --> SeparateSpeech
    
    subgraph "Usage"
        DirectInfer["Direct inference"]
        Finetune["Fine-tuning with<br/>--init_param option"]
    end
    
    Speech2Text --> DirectInfer
    Text2Speech --> DirectInfer
    SeparateSpeech --> DirectInfer
    
    Download --> Finetune
```

#### Usage Examples

**Python API:**
```python
from espnet2.bin.asr_inference import Speech2Text

# Load pre-trained ASR model
speech2text = Speech2Text.from_pretrained(
    model_tag="espnet/librispeech_conformer"
)

# Inference
text, *_ = speech2text("speech.wav")
```

**CLI Tools:**
```bash
# Query available models
espnet_model_zoo_query task=asr corpus=librispeech

# Download model
espnet_model_zoo_download espnet/librispeech_conformer

# Inference with downloaded model  
asr_inference.py --model_tag espnet/librispeech_conformer audio.wav
```

**Fine-tuning:**
```bash
# Initialize from pre-trained model
./asr.sh --train_config conf/train.yaml \
  --asr_args "--init_param espnet/librispeech_conformer"
```

#### Key Files
- [espnet2/bin/asr_inference.py]() - ASR inference with `Speech2Text` class
- [espnet2/bin/tts_inference.py]() - TTS inference with `Text2Speech` class  
- [utils/synth_wav.sh]() - ESPnet1 TTS synthesis script
- [utils/recog_wav.sh]() - ESPnet1 ASR recognition script

Sources: [README.md:265-267](), [utils/recog_wav.sh:1-257](), [utils/synth_wav.sh:1-414]()

## Community and Development

ESPnet is an open-source project with an active community of contributors. The project follows specific contribution guidelines and uses continuous integration for code quality.

Sources: [README.md:295-298](), [CONTRIBUTING.md:1-20](), [.mergify.yml:1-132]()

---

