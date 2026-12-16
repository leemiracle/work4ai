<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/xtreme · page 2 Getting Started · fetched 2026-11-24 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [install_tools.sh](install_tools.sh)
- [scripts/download_data.sh](scripts/download_data.sh)

</details>



This document provides an overview of the initial setup process for the XTREME benchmark repository. It covers the complete workflow from environment installation through data acquisition and preprocessing, preparing your system to run training and evaluation scripts.

For detailed documentation of specific setup components, see:
- **Environment Setup**: [Environment Setup](#2.1) for comprehensive `install_tools.sh` documentation
- **Data Acquisition**: [Data Acquisition](#2.2) for detailed `download_data.sh` documentation  
- **Data Preprocessing**: [Data Preprocessing](#2.3) for `utils_preprocess.py` documentation

## Overview

The XTREME setup process consists of three sequential stages that prepare your environment and data for benchmark evaluation. Each stage must complete successfully before proceeding to the next.

### Setup Workflow

```mermaid
graph LR
    START["Repository Clone"]
    INSTALL["install_tools.sh<br/>Environment Setup"]
    DOWNLOAD["scripts/download_data.sh<br/>Data Acquisition"]
    PREPROCESS["utils_preprocess.py<br/>Data Preprocessing"]
    READY["Ready for Training"]
    
    START --> INSTALL
    INSTALL --> DOWNLOAD
    DOWNLOAD --> PREPROCESS
    PREPROCESS --> READY
```

**Workflow Description:**

| Stage | Script | Duration | Output |
|-------|--------|----------|--------|
| Environment | `install_tools.sh` | 10-15 min | Conda environment `xtreme` with dependencies |
| Data Download | `scripts/download_data.sh` | 20-30 min | Raw datasets in `download/` directory |
| Preprocessing | `utils_preprocess.py` | 5-10 min | Task-formatted data ready for training |

Sources: [install_tools.sh:1-54](), [scripts/download_data.sh:1-313]()

## Prerequisites

Before beginning setup, ensure your system meets these requirements:

- **Operating System**: Linux or macOS
- **Python**: 3.6 or higher (managed via conda)
- **Conda**: Anaconda or Miniconda installed
- **Disk Space**: ~10 GB for downloaded datasets and processed data
- **Network**: Stable internet connection for downloading datasets
- **Build Tools**: For compiling KyTea tokenizer (gcc, make, autotools)

## Quick Start

Execute these commands in sequence from the repository root:

```bash
# Clone repository
git clone https://github.com/google-research/xtreme
cd xtreme

# Stage 1: Install dependencies and create environment
bash install_tools.sh

# Stage 2: Activate environment and download datasets
conda activate xtreme
bash scripts/download_data.sh

# Stage 3: Preprocessing (integrated into download_data.sh)
# Preprocessing runs automatically during download for each dataset
```

**Note**: The PAN-X dataset requires manual download. See [Data Acquisition](#2.2) for instructions.

Sources: [install_tools.sh:22-31](), [scripts/download_data.sh:16-18]()

## Setup Components and Dependencies

The following diagram shows the relationship between setup scripts, their dependencies, and outputs:

```mermaid
graph TB
    subgraph "install_tools.sh"
        CONDA_ENV["conda environment 'xtreme'<br/>conda-env.txt"]
        TRANSFORMERS["huggingface/transformers<br/>commit: cefd51c"]
        PYTHON_DEPS["Python packages:<br/>seqeval, tensorboardx"]
        TOKENIZERS["Language tokenizers:<br/>sacremoses, pythainlp<br/>jieba, kytea"]
    end
    
    subgraph "scripts/download_data.sh"
        DL_FUNCS["Download functions:<br/>download_xnli()<br/>download_pawsx()<br/>download_squad()<br/>download_xquad()<br/>download_mlqa()<br/>download_tydiqa()<br/>download_udpos()<br/>download_panx()<br/>download_tatoeba()<br/>download_bucc18()<br/>download_xcopa()<br/>download_siqa()<br/>download_mewslix()<br/>download_lareqa()"]
    end
    
    subgraph "Output Directory Structure"
        DOWNLOAD_DIR["download/<br/>Root data directory"]
        TASK_DIRS["Task subdirectories:<br/>xnli/, pawsx/, squad/<br/>xquad/, mlqa/, tydiqa/<br/>udpos/, panx/, tatoeba/<br/>bucc2018/, xcopa/, siqa/<br/>mewslix/, lareqa/"]
    end
    
    subgraph "utils_preprocess.py"
        PREPROC["Called by download functions<br/>Task-specific preprocessing"]
    end
    
    CONDA_ENV --> TRANSFORMERS
    TRANSFORMERS --> PYTHON_DEPS
    PYTHON_DEPS --> TOKENIZERS
    
    TOKENIZERS --> DL_FUNCS
    DL_FUNCS --> DOWNLOAD_DIR
    DOWNLOAD_DIR --> TASK_DIRS
    
    DL_FUNCS --> PREPROC
    PREPROC --> TASK_DIRS
```

Sources: [install_tools.sh:23-53](), [scripts/download_data.sh:20-313]()

## Directory Structure Created

After successful setup, your repository will have the following structure:

```
xtreme/
├── third_party/              # Created by install_tools.sh
│   ├── transformers/         # Hugging Face library
│   └── kytea/               # Japanese tokenizer
└── download/                # Created by download_data.sh
    ├── download.log         # Success/failure log
    ├── xnli/               # XNLI classification data
    ├── pawsx/              # PAWS-X paraphrase data
    ├── squad/              # SQuAD training data
    ├── xquad/              # XQuAD evaluation data
    ├── mlqa/               # MLQA evaluation data
    ├── tydiqa/             # TyDiQA evaluation data
    ├── udpos/              # UD-POS tagging data
    ├── panx/               # PAN-X NER data
    ├── tatoeba/            # Tatoeba retrieval data
    ├── bucc2018/           # BUCC bitext mining data
    ├── xcopa/              # XCOPA causal reasoning data
    ├── siqa/               # SIQA pretraining data
    ├── mewslix/            # Mewsli-X entity linking data
    └── lareqa/             # LAReQA retrieval QA data
```

Each task directory contains splits: `train`, `dev` (development), and `test` where applicable. Training data is typically English-only for zero-shot evaluation scenarios.

Sources: [install_tools.sh:18-20](), [scripts/download_data.sh:16-18]()

## Dataset Download and Preprocessing Integration

The XTREME setup integrates download and preprocessing in a single pass. Each dataset function follows this pattern:

```mermaid
graph TB
    FUNC_START["download_<task>() function"]
    DOWNLOAD["Download raw data<br/>wget/curl/svn"]
    EXTRACT["Extract archives<br/>unzip/tar"]
    PREPROCESS["utils_preprocess.py --task <task>"]
    CLEANUP["Remove temporary files"]
    LOG["Log success to download.log"]
    
    FUNC_START --> DOWNLOAD
    DOWNLOAD --> EXTRACT
    EXTRACT --> PREPROCESS
    PREPROCESS --> CLEANUP
    CLEANUP --> LOG
```

**Example Flow for XNLI** [scripts/download_data.sh:21-41]():

1. `download_xnli()` creates temporary directory `download/xnli-tmp/`
2. Downloads `XNLI-MT-1.0.zip` and `XNLI-1.0.zip` from Facebook
3. Extracts archives
4. Calls `utils_preprocess.py --task xnli` for format conversion
5. Moves processed data to `download/xnli/`
6. Removes temporary directory
7. Logs "Successfully downloaded data at download/xnli"

This integrated approach ensures data is immediately usable after the download script completes.

Sources: [scripts/download_data.sh:21-41]()

## Special Cases and Manual Steps

### PAN-X Manual Download

The PAN-X dataset requires manual download due to licensing restrictions [scripts/download_data.sh:115-137]():

1. Visit: https://www.amazon.com/clouddrive/share/d3KGCRCIYwhKJF0H3eWA26hjg2ZCRhjpEQtDL70FSBN
2. Download `AmazonPhotos.zip`
3. Save to `download/AmazonPhotos.zip`
4. Re-run `bash scripts/download_data.sh`

The script detects the file's presence and automatically extracts and processes it.

### Mewsli-X Extended Download

Mewsli-X download takes 5-10 minutes and creates a temporary conda environment [scripts/download_data.sh:248-283]():

- Uses `svn export` to fetch extraction scripts from google-research repository
- Creates dedicated `mewsli_env` conda environment
- Runs entity linking dataset extraction pipeline
- Cleans up temporary environment after completion

### Conda Activation Issues

If `conda activate` fails during `install_tools.sh` or Mewsli-X download, uncomment these lines to initialize conda properly [install_tools.sh:26-29]():

```bash
CONDA_PATH=$(conda info | grep -i 'base environment' | awk '{print $4}')
source $CONDA_PATH/etc/profile.d/conda.sh
```

Sources: [scripts/download_data.sh:115-137](), [scripts/download_data.sh:248-283](), [install_tools.sh:26-29]()

## Verification

After completing all setup stages, verify successful installation:

### Environment Verification

```bash
conda activate xtreme
python -c "import transformers; print(transformers.__version__)"
python -c "import seqeval; import tensorboardx"
python -c "import sacremoses; import jieba; import pythainlp"
```

Expected: No errors, transformers version printed.

### Data Verification

```bash
cat download/download.log
```

Expected output should include success messages for each dataset:

```
Successfully downloaded data at download/xnli
Successfully downloaded data at download/pawsx
Successfully downloaded data at download/tatoeba
Successfully downloaded data at download/bucc2018
Successfully downloaded data at download/squad
Successfully downloaded data at download/xquad
Successfully downloaded data at download/mlqa
Successfully downloaded data at download/tydiqa
Successfully downloaded data at download/udpos
Successfully downloaded data at download/panx
Successfully downloaded data at download/xcopa
Successfully downloaded data at download/siqa
Successfully downloaded data at download/mewslix
Successfully downloaded data at download/lareqa
```

### Directory Size Check

```bash
du -sh download/
```

Expected: ~10 GB total size across all datasets.

Sources: [scripts/download_data.sh:40](), [scripts/download_data.sh:53](), [scripts/download_data.sh:282]()

## Next Steps

After successful setup, you can proceed to:

1. **Training Models**: See task-specific training documentation
   - [LAReQA](#3.1.1) for retrieval question answering
   - [Mewsli-X](#3.1.2) for entity linking
   - [Question Answering Tasks](#3.2) for XQuAD/MLQA/TyDiQA
   - [Classification Tasks](#3.3) for XNLI/PAWS-X/XCOPA
   - [Sequence Tagging Tasks](#3.4) for UD-POS/PAN-X

2. **Model Architecture Selection**: Review [Supported Model Architectures](#4.1) for choosing between BERT, XLM, and XLM-RoBERTa

3. **Understanding Training Scripts**: See [Model Architectures and Training](#4) for training pipeline documentation

4. **Evaluation**: See [Evaluation System](#5) for running benchmark evaluation

## Troubleshooting Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| `conda: command not found` | Conda not installed or not in PATH | Install Anaconda/Miniconda, ensure it's in PATH |
| KyTea compilation fails | Missing build tools | Install gcc, make, autotools: `apt-get install build-essential autoconf` |
| Download timeouts | Network issues | Re-run `scripts/download_data.sh` - it skips completed downloads |
| "PAN-X not downloaded" | Manual download required | Follow PAN-X manual download instructions above |
| Transformers import error | Wrong version installed | Verify commit hash `cefd51c50cc08be8146c1151544495968ce8f2ad` in `third_party/transformers` |

Sources: [install_tools.sh:49-53](), [scripts/download_data.sh:134-136]()

---

**Summary**: This page provides the complete setup workflow for XTREME. The three-stage process (environment, download, preprocess) prepares your system for running cross-lingual benchmark experiments. For detailed documentation of each stage, refer to the child pages [Environment Setup](#2.1), [Data Acquisition](#2.2), and [Data Preprocessing](#2.3).

---

