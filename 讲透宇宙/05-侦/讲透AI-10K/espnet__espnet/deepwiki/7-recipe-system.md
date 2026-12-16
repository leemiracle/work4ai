<!-- source: DeepWiki mcp.deepwiki.com · repo espnet/espnet · page 7 Recipe System · fetched 2026-11-19 -->

# Recipe System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [egs/ami/asr1/run.sh](egs/ami/asr1/run.sh)
- [egs/an4/asr1/run.sh](egs/an4/asr1/run.sh)
- [egs/babel/asr1/run.sh](egs/babel/asr1/run.sh)
- [egs/chime4/asr1/run.sh](egs/chime4/asr1/run.sh)
- [egs/chime5/asr1/run.sh](egs/chime5/asr1/run.sh)
- [egs/csj/asr1/run.sh](egs/csj/asr1/run.sh)
- [egs/fisher_swbd/asr1/run.sh](egs/fisher_swbd/asr1/run.sh)
- [egs/hkust/asr1/run.sh](egs/hkust/asr1/run.sh)
- [egs/li10/asr1/run.sh](egs/li10/asr1/run.sh)
- [egs/librispeech/asr1/run.sh](egs/librispeech/asr1/run.sh)
- [egs/swbd/asr1/run.sh](egs/swbd/asr1/run.sh)
- [egs/voxforge/asr1/run.sh](egs/voxforge/asr1/run.sh)
- [egs/wsj/asr1/run.sh](egs/wsj/asr1/run.sh)
- [egs2/README.md](egs2/README.md)
- [egs2/TEMPLATE/asr1/db.sh](egs2/TEMPLATE/asr1/db.sh)
- [egs2/dns_icassp22/enh1/README.md](egs2/dns_icassp22/enh1/README.md)
- [egs2/dns_icassp22/enh1/cmd.sh](egs2/dns_icassp22/enh1/cmd.sh)
- [egs2/dns_icassp22/enh1/conf/pbs.conf](egs2/dns_icassp22/enh1/conf/pbs.conf)
- [egs2/dns_icassp22/enh1/conf/queue.conf](egs2/dns_icassp22/enh1/conf/queue.conf)
- [egs2/dns_icassp22/enh1/conf/slurm.conf](egs2/dns_icassp22/enh1/conf/slurm.conf)
- [egs2/dns_icassp22/enh1/conf/tuning/train.yaml](egs2/dns_icassp22/enh1/conf/tuning/train.yaml)
- [egs2/dns_icassp22/enh1/db.sh](egs2/dns_icassp22/enh1/db.sh)
- [egs2/dns_icassp22/enh1/enh.sh](egs2/dns_icassp22/enh1/enh.sh)
- [egs2/dns_icassp22/enh1/local/data.sh](egs2/dns_icassp22/enh1/local/data.sh)
- [egs2/dns_icassp22/enh1/local/dns_create_mixture.sh](egs2/dns_icassp22/enh1/local/dns_create_mixture.sh)
- [egs2/dns_icassp22/enh1/local/download_dns4_dataset.sh](egs2/dns_icassp22/enh1/local/download_dns4_dataset.sh)
- [egs2/dns_icassp22/enh1/local/noisyspeech_synthesizer.py](egs2/dns_icassp22/enh1/local/noisyspeech_synthesizer.py)
- [egs2/dns_icassp22/enh1/run.sh](egs2/dns_icassp22/enh1/run.sh)
- [egs2/urgent24/enh1/cmd.sh](egs2/urgent24/enh1/cmd.sh)
- [egs2/urgent24/enh1/conf/pbs.conf](egs2/urgent24/enh1/conf/pbs.conf)
- [egs2/urgent24/enh1/conf/queue.conf](egs2/urgent24/enh1/conf/queue.conf)
- [egs2/urgent24/enh1/conf/slurm.conf](egs2/urgent24/enh1/conf/slurm.conf)
- [egs2/urgent24/enh1/conf/tuning/train_enh_bsrnn_large_noncausal.yaml](egs2/urgent24/enh1/conf/tuning/train_enh_bsrnn_large_noncausal.yaml)
- [egs2/urgent24/enh1/conf/tuning/train_enh_conv_tasnet.yaml](egs2/urgent24/enh1/conf/tuning/train_enh_conv_tasnet.yaml)
- [egs2/urgent24/enh1/conf/tuning/train_enh_tfgridnet.yaml](egs2/urgent24/enh1/conf/tuning/train_enh_tfgridnet.yaml)
- [egs2/urgent24/enh1/db.sh](egs2/urgent24/enh1/db.sh)
- [egs2/urgent24/enh1/enh.sh](egs2/urgent24/enh1/enh.sh)
- [egs2/urgent24/enh1/local/data.sh](egs2/urgent24/enh1/local/data.sh)

</details>



## Purpose and Scope

The Recipe System in ESPnet provides a standardized framework for conducting speech processing experiments. It consists of shell scripts (`run.sh` in ESPnet1, task-specific `.sh` files in ESPnet2) that orchestrate the entire pipeline from data preparation to model training and evaluation. Recipes ensure reproducibility by defining explicit stages for data processing, feature extraction, training, and inference.

This document covers both ESPnet1 (legacy, Kaldi-dependent) and ESPnet2 (modern, flexible) recipe systems, their structure, execution flow, and customization options.

For information about the ESPnet2 core architecture, see [ESPnet2 Core Architecture](#2).

Sources:
- [egs2/README.md:1-9]()
- [egs/wsj/asr1/run.sh:1-315]()
- [egs2/urgent24/enh1/enh.sh:1-10]()

## Recipe Organization

ESPnet recipes are organized by dataset and task. **ESPnet1** recipes reside in `egs/` and follow a Kaldi-style structure with `run.sh` as the main entry point. **ESPnet2** recipes reside in `egs2/` with task-specific entry scripts (`asr.sh`, `tts.sh`, `enh.sh`, etc.).

### Directory Structure Comparison

**ESPnet1 Recipe Structure** (`egs/`)
```
egs/
├── wsj/asr1/
│   ├── run.sh              # Main recipe script
│   ├── path.sh             # Environment setup
│   ├── cmd.sh              # Job submission config
│   ├── conf/               # Configuration files
│   │   ├── train.yaml
│   │   ├── decode.yaml
│   │   └── lm.yaml
│   └── local/              # Dataset-specific scripts
│       ├── wsj_data_prep.sh
│       └── wsj_format_data.sh
├── librispeech/asr1/
├── csj/asr1/
└── ...
```

**ESPnet2 Recipe Structure** (`egs2/`)
```
egs2/
├── TEMPLATE/               # Template recipes for all tasks
│   ├── asr1/
│   │   ├── asr.sh         # ASR recipe script
│   │   ├── db.sh          # Database paths
│   │   ├── path.sh
│   │   ├── cmd.sh
│   │   ├── conf/
│   │   └── local/
│   ├── tts1/
│   ├── enh1/
│   └── ...
├── librispeech/asr1/      # Corpus-specific recipes
├── dns_icassp22/enh1/     # Enhancement recipe
├── urgent24/enh1/         # Multi-rate enhancement
└── ...
```

**ESPnet2 Recipe Directory Structure Diagram**

```mermaid
flowchart TD
    subgraph "ESPnet2 Recipe Structure"
        egs2["egs2/"]
        
        egs2 --> TEMPLATE["TEMPLATE/"]
        egs2 --> librispeech["librispeech/asr1/"]
        egs2 --> dns["dns_icassp22/enh1/"]
        egs2 --> urgent["urgent24/enh1/"]
        
        TEMPLATE --> asr1["asr1/"]
        TEMPLATE --> tts1["tts1/"]
        TEMPLATE --> enh1["enh1/"]
        
        asr1 --> asr_sh["asr.sh"]
        asr1 --> db_sh["db.sh"]
        asr1 --> conf_asr["conf/"]
        asr1 --> local_asr["local/"]
        
        enh1 --> enh_sh["enh.sh"]
        enh1 --> conf_enh["conf/"]
        enh1 --> local_enh["local/"]
        
        urgent --> urgent_enh["enh.sh"]
        urgent --> urgent_conf["conf/"]
        urgent --> urgent_local["local/"]
        urgent --> urgent_db["db.sh"]
        
        urgent_local --> data_sh["data.sh"]
    end
```

Sources:
- [egs2/README.md:1-9]()
- [egs/wsj/asr1/run.sh:1-10]()
- [egs/librispeech/asr1/run.sh:1-10]()
- [egs2/urgent24/enh1/enh.sh:1-3]()
- [egs2/urgent24/enh1/local/data.sh:1-20]()
- [egs2/TEMPLATE/asr1/db.sh:1-10]()

## Recipe Components

Both ESPnet1 and ESPnet2 recipes consist of several key components:

### Core Scripts

1. **Main Entry Script**
   - ESPnet1: `run.sh` (universal for all tasks)
   - ESPnet2: Task-specific (e.g., `asr.sh`, `tts.sh`, `enh.sh`)

2. **Environment Setup**: `path.sh` and `cmd.sh`
   - `path.sh`: Sets up Python paths and tool locations
   - `cmd.sh`: Configures job submission (local, queue, slurm, etc.)

3. **Database Configuration**: `db.sh`
   - Specifies corpus locations for different datasets
   - Supports environment-specific paths (e.g., JHU CLSP cluster)

### Configuration Files (`conf/`)

Configuration files define model architecture, training hyperparameters, and inference settings:

- `train.yaml` / `train*.yaml`: Model and training configuration
- `decode.yaml`: Inference/decoding parameters
- `lm.yaml`: Language model configuration (for ASR/ST)
- `tuning/*.yaml`: Hyperparameter tuning configurations
- Cluster configs: `queue.conf`, `slurm.conf`, `pbs.conf`

Example configuration structure:
```
conf/
├── train.yaml                    # Main training config
├── decode.yaml                   # Inference config
├── lm.yaml                       # Language model config
├── tuning/
│   ├── train_enh_bsrnn_large_noncausal.yaml
│   ├── train_enh_tfgridnet.yaml
│   └── train_enh_conv_tasnet.yaml
├── queue.conf                    # SGE cluster config
├── slurm.conf                    # SLURM cluster config
└── pbs.conf                      # PBS cluster config
```

### Local Scripts (`local/`)

Dataset-specific preparation scripts:
- `data.sh`: Main data preparation entry point (ESPnet2)
- `{dataset}_data_prep.sh`: Corpus-specific data preparation
- `download*.sh`: Download scripts for public datasets

Sources:
- [egs/wsj/asr1/run.sh:6-7]()
- [egs2/urgent24/enh1/cmd.sh:1-10]()
- [egs2/urgent24/enh1/conf/queue.conf:1-12]()
- [egs2/urgent24/enh1/conf/slurm.conf:1-12]()
- [egs2/urgent24/enh1/conf/pbs.conf:1-12]()
- [egs2/urgent24/enh1/local/data.sh:1-77]()
- [egs2/dns_icassp22/enh1/local/download_dns4_dataset.sh:1-20]()
- [egs2/urgent24/enh1/conf/tuning/train_enh_bsrnn_large_noncausal.yaml:1-97]()

## Recipe Execution Flow

Both ESPnet1 and ESPnet2 recipes use a **stage-based execution model** controlled by `--stage` and `--stop_stage` parameters. This allows resumption from any point in the pipeline.

### ESPnet1 Recipe Flow (Example: WSJ ASR)

```mermaid
flowchart TD
    subgraph "ESPnet1 ASR Recipe Flow (run.sh)"
        start([Start: run.sh]) --> check_stage["Parse --stage, --stop_stage"]
        
        check_stage --> stage0{"stage <= 0"}
        stage0 -->|Yes| data_prep["Stage 0: Data Preparation\nlocal/wsj_data_prep.sh\nlocal/wsj_format_data.sh"]
        stage0 -->|No| stage1
        
        data_prep --> stage1{"stage <= 1"}
        stage1 -->|Yes| feat_gen["Stage 1: Feature Generation\nsteps/make_fbank_pitch.sh\ncompute-cmvn-stats\ndump.sh"]
        stage1 -->|No| stage2
        
        feat_gen --> stage2{"stage <= 2"}
        stage2 -->|Yes| dict_json["Stage 2: Dictionary & JSON\ntext2token.py\ndata2json.sh"]
        stage2 -->|No| stage3
        
        dict_json --> stage3{"stage <= 3"}
        stage3 -->|Yes| lm_train["Stage 3: LM Training\nlm_train.py"]
        stage3 -->|No| stage4
        
        lm_train --> stage4{"stage <= 4"}
        stage4 -->|Yes| asr_train["Stage 4: Network Training\nasr_train.py"]
        stage4 -->|No| stage5
        
        asr_train --> stage5{"stage <= 5"}
        stage5 -->|Yes| decode["Stage 5: Decoding\naverage_checkpoints.py\nasr_recog.py\nscore_sclite.sh"]
        
        decode --> end_stage([End])
    end
```

**Code Mapping for ESPnet1 ASR (WSJ)**:
- Stage 0: [egs/wsj/asr1/run.sh:68-74]()
- Stage 1: [egs/wsj/asr1/run.sh:78-114]()
- Stage 2: [egs/wsj/asr1/run.sh:120-156]()
- Stage 3: [egs/wsj/asr1/run.sh:160-213]()
- Stage 4: [egs/wsj/asr1/run.sh:227-247]()
- Stage 5: [egs/wsj/asr1/run.sh:249-314]()

### ESPnet2 Recipe Flow (Example: Enhancement)

ESPnet2 recipes use similar stage-based flow but with task-specific entry scripts. Example from `enh.sh`:

```mermaid
flowchart TD
    subgraph "ESPnet2 Enhancement Recipe Flow (enh.sh)"
        start([Start: enh.sh]) --> parse["Parse Arguments\n--stage, --stop_stage\n--train_set, --valid_set"]
        
        parse --> stage1{"stage <= 1"}
        stage1 -->|Yes| data_prep["Stage 1: Data Preparation\nlocal/data.sh\nutils/validate_data_dir.sh"]
        stage1 -->|No| stage2
        
        data_prep --> stage2{"stage <= 2"}
        stage2 -->|Yes| speed_perturb["Stage 2: Speed Perturbation\n(Optional)"]
        stage2 -->|No| stage3
        
        speed_perturb --> stage3{"stage <= 3"}
        stage3 -->|Yes| format["Stage 3: Format WAV.scp\nscripts/audio/format_wav_scp.sh"]
        stage3 -->|No| stage4
        
        format --> stage4{"stage <= 4"}
        stage4 -->|Yes| filter["Stage 4: Remove Long/Short Data\nremove_longshortdata.sh"]
        stage4 -->|No| stage5
        
        filter --> stage5{"stage <= 5"}
        stage5 -->|Yes| stats["Stage 5: Collect Statistics\nenh_train.py --collect_stats"]
        stage5 -->|No| stage10
        
        stats --> stage10{"stage <= 10"}
        stage10 -->|Yes| train["Stage 10: Enhancement Training\nenh_train.py"]
        stage10 -->|No| stage11
        
        train --> stage11{"stage <= 11"}
        stage11 -->|Yes| inference["Stage 11: Enhancement Inference\nenh_inference.py"]
        
        inference --> end_stage([End])
    end
```

### Stage Control Variables

Both ESPnet1 and ESPnet2 use conditional execution:

```bash
# Stage execution pattern
if [ ${stage} -le 1 ] && [ ${stop_stage} -ge 1 ]; then
    echo "stage 1: Feature Generation"
    # Stage 1 code here
fi
```

This allows:
- Skipping completed stages: `--stage 3`
- Running specific stage range: `--stage 2 --stop_stage 4`
- Resuming after failure: `--stage N` where N is the failed stage

Sources:
- [egs/wsj/asr1/run.sh:55-62]()
- [egs/wsj/asr1/run.sh:68-314]()
- [egs/librispeech/asr1/run.sh:74-321]()
- [egs2/dns_icassp22/enh1/run.sh:1-31]()
- [egs2/urgent24/enh1/local/data.sh:22-77]()

### Standard Stages Detailed

#### Stage 0: Data Preparation

**Purpose**: Convert raw corpus to Kaldi-style directory structure with required files.

**ESPnet1 Example** (WSJ):
```bash
# Stage 0: Data preparation
local/wsj_data_prep.sh ${wsj0}/??-{?,??}.? ${wsj1}/??-{?,??}.?
local/wsj_format_data.sh
```

Creates Kaldi-format directories with:
- `wav.scp`: Audio file paths (utterance_id → path)
- `text`: Transcriptions (utterance_id → text)
- `utt2spk`: Utterance to speaker mapping
- `spk2utt`: Speaker to utterance mapping

**ESPnet2 Example** (URGENT24):
```bash
# Stage 1: Data Preparation
local/data.sh --stage 1 --stop_stage 2
```

Sources:
- [egs/wsj/asr1/run.sh:68-74]()
- [egs/librispeech/asr1/run.sh:81-89]()
- [egs2/urgent24/enh1/local/data.sh:62-77]()

#### Stage 1: Feature Extraction

**Purpose**: Extract acoustic features (fbank, MFCC, or raw waveform) and apply CMVN normalization.

**ESPnet1 Feature Pipeline**:
```bash
# Generate fbank features
steps/make_fbank_pitch.sh --cmd "$train_cmd" --nj 32 \
    data/${x} exp/make_fbank/${x} ${fbankdir}

# Compute global CMVN
compute-cmvn-stats scp:data/${train_set}/feats.scp data/${train_set}/cmvn.ark

# Dump features with CMVN applied
dump.sh --cmd "$train_cmd" --nj 32 --do_delta ${do_delta} \
    data/${train_set}/feats.scp data/${train_set}/cmvn.ark \
    exp/dump_feats/train ${feat_tr_dir}
```

**Key Kaldi Tools Used**:
- `steps/make_fbank_pitch.sh`: Extract 80-dim fbank + pitch features
- `compute-cmvn-stats`: Calculate mean/variance for normalization
- `dump.sh`: Apply normalization and dump to target directory

Sources:
- [egs/wsj/asr1/run.sh:78-114]()
- [egs/csj/asr1/run.sh:98-136]()
- [egs/hkust/asr1/run.sh:96-129]()

#### Stage 2: Dictionary and Data Manifest Creation

**Purpose**: Create vocabulary dictionary and convert Kaldi data to JSON format for ESPnet training.

**Dictionary Creation**:
```bash
# Create character-level dictionary
echo "<unk> 1" > ${dict}  # <unk> must be 1, blank is 0 for CTC
text2token.py -s 1 -n 1 data/${train_set}/text | cut -f 2- -d" " | \
    tr " " "\n" | sort | uniq | grep -v -e '^\s*$' | \
    awk '{print $0 " " NR+1}' >> ${dict}
```

**JSON Conversion**:
```bash
# Convert to JSON format
data2json.sh --feat ${feat_tr_dir}/feats.scp \
    data/${train_set} ${dict} > ${feat_tr_dir}/data.json
```

Sources:
- [egs/wsj/asr1/run.sh:120-156]()
- [egs/an4/asr1/run.sh:125-144]()
- [egs/csj/asr1/run.sh:140-159]()

#### Stage 3: Language Model Training (Optional)

**Purpose**: Train RNN language model for shallow fusion during decoding.

```bash
# LM training
lm_train.py \
    --config ${lm_config} \
    --ngpu ${ngpu} \
    --backend ${backend} \
    --outdir ${lmexpdir} \
    --train-label ${lmdatadir}/train.txt \
    --valid-label ${lmdatadir}/valid.txt \
    --dict ${lmdict}
```

Sources:
- [egs/wsj/asr1/run.sh:200-212]()
- [egs/csj/asr1/run.sh:179-190]()
- [egs/swbd/asr1/run.sh:236-247]()

#### Stage 4: Network Training

**Purpose**: Train the main end-to-end model (ASR, TTS, Enhancement, etc.).

```bash
# ESPnet1 ASR Training
asr_train.py \
    --config ${train_config} \
    --preprocess-conf ${preprocess_config} \
    --ngpu ${ngpu} \
    --backend ${backend} \
    --outdir ${expdir}/results \
    --tensorboard-dir tensorboard/${expname} \
    --dict ${dict} \
    --train-json ${feat_tr_dir}/data.json \
    --valid-json ${feat_dt_dir}/data.json
```

Sources:
- [egs/wsj/asr1/run.sh:230-246]()
- [egs/librispeech/asr1/run.sh:228-244]()
- [egs/chime5/asr1/run.sh:222-236]()

#### Stage 5: Decoding and Evaluation

**Purpose**: Generate predictions and compute metrics (WER, CER, BLEU, etc.).

**Model Averaging** (for Transformer/Conformer models):
```bash
# Average last N checkpoints
average_checkpoints.py --backend ${backend} \
    --snapshots ${expdir}/results/snapshot.ep.* \
    --out ${expdir}/results/${recog_model} \
    --num ${n_average}
```

**Decoding**:
```bash
# Run decoding with optional LM
asr_recog.py \
    --config ${decode_config} \
    --ngpu ${ngpu} \
    --backend ${backend} \
    --recog-json ${feat_recog_dir}/split${nj}utt/data.JOB.json \
    --result-label ${expdir}/${decode_dir}/data.JOB.json \
    --model ${expdir}/results/${recog_model} \
    --rnnlm ${lmexpdir}/rnnlm.model.best
```

**Scoring**:
```bash
# Compute WER/CER
score_sclite.sh ${expdir}/${decode_dir} ${dict}
```

Sources:
- [egs/wsj/asr1/run.sh:249-314]()
- [egs/librispeech/asr1/run.sh:247-321]()
- [egs/csj/asr1/run.sh:225-289]()

## Recipe Configuration

### Command-line Arguments

Recipes use `utils/parse_options.sh` to parse arguments. Common parameters include:

**ESPnet1 Common Arguments**:
```bash
# From run.sh
backend=pytorch        # chainer or pytorch
stage=0               # start stage
stop_stage=100        # end stage
ngpu=1                # number of GPUs
resume=               # resume training from checkpoint
train_config=conf/train.yaml
decode_config=conf/decode.yaml
lm_config=conf/lm.yaml
recog_model=model.acc.best  # model for decoding
n_average=10          # number of models to average
```

**Example invocation**:
```bash
./run.sh --stage 2 --stop_stage 4 --ngpu 4 \
    --train_config conf/train_conformer.yaml \
    --tag conformer_baseline
```

Sources:
- [egs/wsj/asr1/run.sh:9-55]()
- [egs/librispeech/asr1/run.sh:9-61]()
- [egs/csj/asr1/run.sh:9-48]()

### YAML Configuration Files

Configuration files define model architecture, training hyperparameters, and inference settings.

#### Training Configuration Example

From [egs2/dns_icassp22/enh1/conf/tuning/train.yaml:1-36]():
```yaml
optim: adam
init: xavier_uniform
max_epoch: 100
batch_type: folded
batch_size: 8
iterator_type: chunk
chunk_length: 320000  # 20s at 16kHz
num_workers: 4
grad_clip: 5.0
optim_conf:
    lr: 1.0e-03
    eps: 1.0e-08
scheduler: steplr
scheduler_conf:
    step_size: 2
    gamma: 0.98
```

#### Multi-Rate Enhancement Configuration

From [egs2/urgent24/enh1/conf/tuning/train_enh_bsrnn_large_noncausal.yaml:1-97]():
```yaml
# Multi-rate enhancement configuration
allow_multi_rates: true
categories:
- 1ch_8000Hz
- 1ch_16000Hz
- 1ch_22050Hz
- 1ch_24000Hz
- 1ch_32000Hz
- 1ch_44100Hz
- 1ch_48000Hz

encoder: stft
encoder_conf:
    n_fft: 960
    hop_length: 480
    default_fs: 48000

separator: bsrnn
separator_conf:
    num_spk: 1
    num_channels: 196
    num_layers: 6
    target_fs: 48000
    causal: false
```

**Key Configuration Parameters**:
- `optim`: Optimizer type (adam, sgd, etc.)
- `max_epoch`: Maximum training epochs
- `batch_type`: Batching strategy (folded, sorted, numel)
- `iterator_type`: Data iteration method (sequence, chunk)
- `encoder`/`decoder`/`separator`: Model component choices
- `criterions`: Loss functions with weights

Sources:
- [egs2/dns_icassp22/enh1/conf/tuning/train.yaml:1-36]()
- [egs2/urgent24/enh1/conf/tuning/train_enh_bsrnn_large_noncausal.yaml:1-97]()
- [egs2/urgent24/enh1/conf/tuning/train_enh_tfgridnet.yaml:1-97]()
- [egs2/urgent24/enh1/conf/tuning/train_enh_conv_tasnet.yaml:1-70]()

### Cluster Configuration

Job submission is configured via `cmd.sh` which sources cluster-specific configuration:

**Queue Configuration** ([egs2/urgent24/enh1/conf/queue.conf:1-12]()):
```bash
# SGE configuration
command qsub -v PATH -cwd -S /bin/bash -j y -l arch=*64*
option name=* -N $0
option mem=* -l mem_free=$0,ram_free=$0
option num_threads=* -pe smp $0
```

**SLURM Configuration** ([egs2/urgent24/enh1/conf/slurm.conf:1-12]()):
```bash
# SLURM configuration
command sbatch --export=PATH
option name=* --job-name $0
option time=* --time $0
option mem=* --mem-per-cpu $0
option num_threads=* --cpus-per-task $0
option gpu=* --gres=gpu:$0
```

Sources:
- [egs2/urgent24/enh1/cmd.sh:1-10]()
- [egs2/urgent24/enh1/conf/queue.conf:1-12]()
- [egs2/urgent24/enh1/conf/slurm.conf:1-12]()
- [egs2/urgent24/enh1/conf/pbs.conf:1-12]()

## Database Configuration (`db.sh`)

The `db.sh` file centralizes corpus path definitions, supporting automatic downloads and environment-specific paths.

### Database Path Structure

From [egs2/TEMPLATE/asr1/db.sh:1-383]():
```bash
# Corpus paths - "downloads" means auto-downloadable
LIBRISPEECH=downloads
AN4=downloads
COMMONVOICE=downloads
WSJ0=/export/corpora5/LDC/LDC93S6B  # Licensed corpus
WSJ1=/export/corpora5/LDC/LDC94S13B
CHIME5=  # Empty = must be set by user

# Environment-specific overrides
if [[ "$(hostname -d)" == clsp.jhu.edu ]]; then
    # JHU CLSP cluster paths
    LIBRISPEECH=/export/corpora5/LibriSpeech
    BABEL_101=/export/babel/data/101-cantonese
    AMI=/export/corpora4/ami/amicorpus
fi

# CMU TIR environment
if [[ "$(hostname)" == tir* ]]; then
    BABEL_101=/projects/tir5/data/speech_corpora/babel/IARPA_BABEL_BP_101/
fi
```

**Usage in Recipes**:
```bash
. ./db.sh || exit 1;

if [ ! -e "${WSJ0}" ]; then
    echo "Fill the value of 'WSJ0' in db.sh"
    exit 1
fi
```

### Supported Corpora

From [egs2/README.md:9-227](), ESPnet2 supports 200+ datasets including:

| Corpus | Task | Language | Variable Name |
|--------|------|----------|---------------|
| LibriSpeech | ASR | English | LIBRISPEECH |
| CommonVoice | ASR/TTS | Multi-lingual | COMMONVOICE |
| WSJ | ASR | English | WSJ0, WSJ1 |
| CHiME-5 | Noisy ASR | English | CHIME5 |
| DNS Challenge | Enhancement | Multi-lingual | DNS, DNS2, DNS3, DNS4 |
| VCTK | TTS | English | VCTK |
| LJSpeech | TTS | English | LJSPEECH |
| BABEL | ASR | 20+ languages | BABEL_101 - BABEL_404 |

Sources:
- [egs2/TEMPLATE/asr1/db.sh:1-383]()
- [egs2/README.md:9-227]()
- [egs2/urgent24/enh1/local/data.sh:40-56]()

## Task-Specific Recipe Examples

### ASR Recipe Example: LibriSpeech

**Complete ASR Pipeline** from [egs/librispeech/asr1/run.sh:1-321]():

```mermaid
flowchart LR
    subgraph "LibriSpeech ASR Recipe Flow"
        raw["LibriSpeech Raw Data"] --> download["Stage -1: Download\nlocal/download_and_untar.sh"]
        download --> prep["Stage 0: Data Prep\nlocal/data_prep.sh"]
        
        prep --> fbank["Stage 1: Fbank + Pitch\nsteps/make_fbank_pitch.sh\nSpeed perturbation (0.9x, 1.0x, 1.1x)"]
        fbank --> dict["Stage 2: BPE/Dict\nspm_train → 5000 BPE units\ndata2json.sh"]
        
        dict --> lm["Stage 3: RNN LM\nlm_train.py\nExternal text: librispeech-lm-norm.txt"]
        lm --> train["Stage 4: ASR Training\nasr_train.py\nConformer/Transformer encoder-decoder"]
        
        train --> avg["Stage 5: Model Averaging\naverage_checkpoints.py"]
        avg --> decode["Decoding\nasr_recog.py\nBeam search + RNN LM fusion"]
        
        decode --> score["Scoring\nscore_sclite.sh\nCompute WER"]
    end
```

**Key Configuration**:
- Training set: `train_960` (960h with speed perturbation)
- Dev set: `dev` (dev-clean + dev-other)
- Test sets: `test_clean`, `test_other`, `dev_clean`, `dev_other`
- Tokenization: 5000 BPE units via SentencePiece
- LM: External LibriSpeech LM corpus

Sources:
- [egs/librispeech/asr1/run.sh:74-321]()

### Enhancement Recipe Example: DNS Challenge

**DNS ICASSP 2022 Enhancement Recipe** from [egs2/dns_icassp22/enh1/run.sh:1-31]():

```bash
#!/usr/bin/env bash
sample_rate=48k

train_set=tr_synthetic
valid_set=cv_synthetic
test_sets="cv_synthetic tt_synthetic"

./enh.sh \
    --lang en \
    --train_set "${train_set}" \
    --valid_set "${valid_set}" \
    --test_sets "${test_sets}" \
    --fs ${sample_rate} \
    --ngpu 1 \
    --ref_num 1 \
    --local_data_opts "--total_hours 150 --nj 8 --fs ${sample_rate}" \
    --enh_config ./conf/tuning/train.yaml \
    --use_dereverb_ref false \
    --use_noise_ref false \
    --max_wav_duration 31 \
    --inference_model "valid.loss.best.pth"
```

**Data Preparation** from [egs2/dns_icassp22/enh1/local/data.sh:1-77]():
- Downloads DNS-4 fullband dataset (clean speech, noise, RIRs)
- Synthesizes noisy speech using [noisyspeech_synthesizer.py]()
- Creates train/validation/test splits

Sources:
- [egs2/dns_icassp22/enh1/run.sh:1-31]()
- [egs2/dns_icassp22/enh1/local/data.sh:1-77]()
- [egs2/dns_icassp22/enh1/local/noisyspeech_synthesizer.py:1-117]()
- [egs2/dns_icassp22/enh1/local/download_dns4_dataset.sh:1-200]()

### Multi-Rate Enhancement: URGENT Challenge

**URGENT 2024 Multi-Rate Enhancement** from [egs2/urgent24/enh1/local/data.sh:1-77]():

**Challenge**: Handle audio at multiple sampling rates (8/16/22.05/24/32/44.1/48 kHz) simultaneously.

**Data Sources**:
1. WSJ0 (clean speech)
2. CommonVoice 11.0 (English)
3. DNS-4 noise corpus
4. Various sampling rates through resampling

**Recipe Configuration** from [egs2/urgent24/enh1/conf/tuning/train_enh_bsrnn_large_noncausal.yaml:32-53]():
```yaml
allow_multi_rates: true
categories:
- 1ch_8000Hz
- 1ch_16000Hz
- 1ch_22050Hz
- 1ch_24000Hz
- 1ch_32000Hz
- 1ch_44100Hz
- 1ch_48000Hz

model_conf:
    normalize_variance_per_ch: true
    categories: *categories

encoder: stft
encoder_conf:
    n_fft: 960
    hop_length: 480
    default_fs: 48000
    
separator: bsrnn
separator_conf:
    num_spk: 1
    num_channels: 196
    num_layers: 6
    target_fs: 48000
    causal: false
```

**Model Architectures Tested**:
- BSRNN (Band-Split RNN): [train_enh_bsrnn_large_noncausal.yaml]()
- TF-GridNet: [train_enh_tfgridnet.yaml]()
- Conv-TasNet: [train_enh_conv_tasnet.yaml]()

Sources:
- [egs2/urgent24/enh1/local/data.sh:1-77]()
- [egs2/urgent24/enh1/conf/tuning/train_enh_bsrnn_large_noncausal.yaml:1-97]()
- [egs2/urgent24/enh1/conf/tuning/train_enh_tfgridnet.yaml:1-97]()
- [egs2/urgent24/enh1/conf/tuning/train_enh_conv_tasnet.yaml:1-70]()

## Integration with ESPnet2 Python Code

Recipe shell scripts call Python training/inference scripts, which instantiate Task classes from the ESPnet2 architecture.

### Recipe-to-Code Mapping

```mermaid
flowchart TD
    subgraph "Shell Script Layer"
        run_sh["run.sh / asr.sh / enh.sh"]
        run_sh --> parse_args["Parse command-line arguments\nutils/parse_options.sh"]
        parse_args --> stage_control["Stage-based execution\nif [ stage -le N ]"]
    end
    
    subgraph "Python Script Layer"
        stage_control -->|Stage 4/10| train_script["asr_train.py\nenh_train.py\ntts_train.py"]
        stage_control -->|Stage 5/11| infer_script["asr_inference.py\nenh_inference.py\ntts_inference.py"]
        
        train_script --> build_task["Task.build_model_from_file()\nTask.build_optimizers()"]
        train_script --> trainer["Trainer.run()"]
        
        infer_script --> load_model["Speech2Text()\nSeparateSpeech()\nText2Speech()"]
    end
    
    subgraph "Task Class Layer"
        build_task --> task_classes["ASRTask\nEnhancementTask\nTTSTask"]
        task_classes -->|Inherits| AbsTask["AbsTask"]
        
        task_classes --> build_model["build_model():\nAssemble encoder, decoder,\nfrontend, etc."]
        build_model --> model_instance["ESPnetASRModel\nESPnetEnhancementModel\nESPnetTTSModel"]
    end
    
    subgraph "Model Layer"
        model_instance --> forward["model.forward()\nCompute loss"]
        forward --> backward["loss.backward()\noptimizer.step()"]
    end
```

### ESPnet1 Training Invocation Example

From [egs/wsj/asr1/run.sh:230-246]():
```bash
# Stage 4: Network Training
${cuda_cmd} --gpu ${ngpu} ${expdir}/train.log \
    asr_train.py \
    --config ${train_config} \
    --preprocess-conf ${preprocess_config} \
    --ngpu ${ngpu} \
    --backend ${backend} \
    --outdir ${expdir}/results \
    --tensorboard-dir tensorboard/${expname} \
    --dict ${dict} \
    --train-json ${feat_tr_dir}/data.json \
    --valid-json ${feat_dt_dir}/data.json
```

### ESPnet1 Decoding Invocation Example

From [egs/wsj/asr1/run.sh:296-304]():
```bash
# Stage 5: Decoding
${decode_cmd} JOB=1:${nj} ${expdir}/${decode_dir}/log/decode.JOB.log \
    asr_recog.py \
    --config ${decode_config} \
    --ngpu ${ngpu} \
    --backend ${backend} \
    --recog-json ${feat_recog_dir}/split${nj}utt/data.JOB.json \
    --result-label ${expdir}/${decode_dir}/data.JOB.json \
    --model ${expdir}/results/${recog_model} \
    ${recog_opts}
```

The `${cuda_cmd}` and `${decode_cmd}` are defined in `cmd.sh` and handle job submission (local, queue, slurm).

Sources:
- [egs/wsj/asr1/run.sh:227-314]()
- [egs/librispeech/asr1/run.sh:227-321]()
- [egs2/urgent24/enh1/cmd.sh:1-10]()

For more on Task classes and model building, see [Task Abstraction System](#2.1) and [Model Building and Component Selection](#2.2).

## Best Practices and Usage Tips

### Running a Recipe

1. **Environment Setup**
   ```bash
   cd egs2/librispeech/asr1  # or egs/wsj/asr1 for ESPnet1
   . ./path.sh
   . ./cmd.sh
   . ./db.sh
   ```

2. **Configure Corpus Paths**
   - Edit `db.sh` to set corpus locations
   - Use `downloads` for auto-downloadable corpora
   - Specify absolute paths for licensed datasets

3. **Execute Recipe**
   ```bash
   # Run full recipe
   ./run.sh  # ESPnet1
   ./asr.sh  # ESPnet2
   
   # Run specific stages
   ./run.sh --stage 2 --stop_stage 4
   
   # With GPU
   ./run.sh --ngpu 4
   
   # With custom config
   ./run.sh --train_config conf/train_conformer.yaml --tag conformer_exp1
   ```

### Resuming Training

Training can be resumed from checkpoints:

```bash
# Resume from checkpoint
./run.sh --stage 4 --stop_stage 4 \
    --resume exp/train_*/results/snapshot.ep.10
```

Snapshots are saved as `snapshot.ep.<epoch>` in the results directory.

### Parallel Decoding

Recipes support parallel decoding via job splitting:

From [egs/wsj/asr1/run.sh:290-304]():
```bash
nj=32  # Number of parallel jobs

# Split JSON data
splitjson.py --parts ${nj} ${feat_recog_dir}/data.json

# Decode in parallel (JOB=1:32)
${decode_cmd} JOB=1:${nj} ${expdir}/${decode_dir}/log/decode.JOB.log \
    asr_recog.py \
    --recog-json ${feat_recog_dir}/split${nj}utt/data.JOB.json \
    --result-label ${expdir}/${decode_dir}/data.JOB.json \
    ...
```

### Creating Custom Recipes

For new datasets:

1. **Copy Template**
   ```bash
   cd egs2
   cp -r TEMPLATE/asr1 mycorpus/asr1
   cd mycorpus/asr1
   ```

2. **Implement Data Preparation**
   - Edit `local/data.sh` to create Kaldi-format directories
   - Generate `wav.scp`, `text`, `utt2spk`, `spk2utt`

3. **Update Database Path**
   ```bash
   # In db.sh
   MYCORPUS=/path/to/corpus
   ```

4. **Configure Training**
   - Adjust `conf/train.yaml` for dataset size
   - Set `--train_set`, `--valid_set`, `--test_sets` in run command

### Debugging Tips

1. **Small-Scale Testing**
   ```bash
   # Reduce data size
   utils/subset_data_dir.sh data/train 1000 data/train_small
   
   # Reduce epochs
   ./run.sh --train_config conf/train_debug.yaml  # with max_epoch: 2
   ```

2. **Check Stage Outputs**
   ```bash
   # Verify data preparation
   ./run.sh --stage 0 --stop_stage 0
   utils/validate_data_dir.sh data/train
   
   # Check features
   ./run.sh --stage 1 --stop_stage 1
   ls dump/train/delta*/feats.scp
   ```

3. **Monitor Training**
   - Check `exp/*/train.log` for training progress
   - Use TensorBoard: `tensorboard --logdir tensorboard/`

### Performance Tuning

**Batch Size and GPUs**:
```bash
# Multiple GPUs with larger batch size
./run.sh --ngpu 4  # Automatically adjusts batch size

# Manual batch size control via YAML
# In conf/train.yaml:
#   batch_bins: 8000000  # Increase for more GPU memory
```

**Model Averaging**:
```bash
# Average last N checkpoints (improves generalization)
./run.sh --n_average 10
```

From [egs/librispeech/asr1/run.sh:254-266]():
```bash
if ${use_valbest_average}; then
    # Average best N models by validation score
    recog_model=model.val${n_average}.avg.best
    average_checkpoints.py --log ${expdir}/results/log \
        --snapshots ${expdir}/results/snapshot.ep.* \
        --out ${expdir}/results/${recog_model} \
        --num ${n_average}
else
    # Average last N models
    recog_model=model.last${n_average}.avg.best
    average_checkpoints.py \
        --snapshots ${expdir}/results/snapshot.ep.* \
        --out ${expdir}/results/${recog_model} \
        --num ${n_average}
fi
```

Sources:
- [egs2/README.md:1-9]()
- [egs/wsj/asr1/run.sh:55-314]()
- [egs/librispeech/asr1/run.sh:254-266]()
- [egs/librispeech/asr1/run.sh:290-306]()

## Conclusion

The ESPnet Recipe System provides a unified framework for conducting speech processing experiments across different tasks. By standardizing the experimental pipeline from data preparation to evaluation, it ensures reproducibility and facilitates fair comparison between different approaches. The stage-based structure allows for flexible execution, while the extensive configuration options enable adaptation to various research needs.

---

