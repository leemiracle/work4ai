<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/Few-NERD · page 2 Getting Started · fetched 2026-11-22 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/download.sh](data/download.sh)
- [requirements.txt](requirements.txt)

</details>



This page provides the essential steps for setting up and running the Few-NERD system for few-shot Named Entity Recognition. It covers dependency installation, data acquisition, and basic usage patterns to get you started with training and evaluation.

For detailed information about specific model implementations, see [Models](#5). For comprehensive training configurations and evaluation metrics, see [Training and Evaluation](#6).

## System Requirements and Dependencies

The Few-NERD system requires specific versions of machine learning and natural language processing libraries. The complete dependency specification is defined in the requirements file.

### Core Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `torch` | 1.7.1 | Deep learning framework |
| `transformers` | 4.0.1 | BERT models and tokenizers |
| `nltk` | ≥3.6.4 | Text processing utilities |
| `numpy` | 1.22.0 | Numerical computations |
| `apex` | 0.9.10dev | Mixed precision training |
| `scikit_learn` | 0.24.1 | Machine learning utilities |
| `seqeval` | latest | Sequence evaluation metrics |

### Installation

Install all dependencies using the provided requirements file:

```bash
pip install -r requirements.txt
```

**Dependency Architecture Overview**

```mermaid
graph TB
    subgraph "ML Framework Stack"
        TORCH["torch==1.7.1<br/>Deep Learning Framework"]
        TRANS["transformers==4.0.1<br/>BERT Models & Tokenizers"]
        APEX["apex==0.9.10dev<br/>Mixed Precision Training"]
    end
    
    subgraph "Data Processing Stack"
        NLTK["nltk>=3.6.4<br/>Text Processing"]
        NUMPY["numpy==1.22.0<br/>Numerical Operations"]
        SKLEARN["scikit_learn==0.24.1<br/>ML Utilities"]
    end
    
    subgraph "Evaluation Stack"
        SEQEVAL["seqeval<br/>Sequence Evaluation"]
    end
    
    subgraph "Few-NERD Components"
        ENCODER["BERTWordEncoder<br/>util/word_encoder.py"]
        FRAMEWORK["FewShotNERFramework<br/>util/framework.py"]
        MODELS["Model Implementations<br/>model/*.py"]
        METRICS["Entity Metrics<br/>util/metric.py"]
    end
    
    TORCH --> FRAMEWORK
    TRANS --> ENCODER
    APEX --> FRAMEWORK
    NLTK --> ENCODER
    NUMPY --> FRAMEWORK
    SKLEARN --> METRICS
    SEQEVAL --> METRICS
    
    ENCODER --> MODELS
    FRAMEWORK --> MODELS
```

Sources: [requirements.txt:1-8]()

## Data Acquisition

The Few-NERD system uses four distinct datasets corresponding to different few-shot learning scenarios. All datasets are hosted on Tsinghua Cloud and can be downloaded using the provided shell script.

### Dataset Types

| Dataset | Purpose | Download Command |
|---------|---------|------------------|
| `supervised` | Traditional NER training | `bash data/download.sh supervised` |
| `inter` | Cross fine-grained types within coarse types | `bash data/download.sh inter` |
| `intra` | Cross coarse types | `bash data/download.sh intra` |
| `episode-data` | Pre-sampled few-shot episodes | `bash data/download.sh episode-data` |

### Download Process

The download script automatically handles the complete acquisition pipeline:

**Data Download Pipeline**

```mermaid
flowchart TD
    subgraph "Download Script Flow"
        START["bash data/download.sh"]
        CHECK_ARGS["Check Arguments"]
        ALL_MODE["No args: Download all datasets"]
        SINGLE_MODE["Single arg: Download specific dataset"]
    end
    
    subgraph "Download Operations"
        WGET["wget -O dataset.zip<br/>cloud.tsinghua.edu.cn"]
        UNZIP["unzip -o -d data/<br/>Extract to data directory"]
        CLEANUP["rm -rf dataset.zip<br/>Remove archive"]
    end
    
    subgraph "Dataset URLs"
        SUP_URL["supervised.zip<br/>c1f71c011d6b461786bc"]
        INTER_URL["inter.zip<br/>3d84d34dc5d845a2bed2"]
        INTRA_URL["intra.zip<br/>a176a4870f0a4f8ba0db"]
        EPISODE_URL["episode-data.zip<br/>56fb277d3fd2437a8ee3"]
    end
    
    START --> CHECK_ARGS
    CHECK_ARGS --> ALL_MODE
    CHECK_ARGS --> SINGLE_MODE
    
    ALL_MODE --> WGET
    SINGLE_MODE --> WGET
    
    WGET --> UNZIP
    UNZIP --> CLEANUP
    
    WGET --> SUP_URL
    WGET --> INTER_URL
    WGET --> INTRA_URL
    WGET --> EPISODE_URL
```

### Complete Data Download

To download all datasets at once:

```bash
bash data/download.sh
```

This executes the default behavior that downloads all four dataset types sequentially [data/download.sh:2-6]().

### Individual Dataset Download

To download a specific dataset:

```bash
# Download supervised learning data
bash data/download.sh supervised

# Download inter-type few-shot data  
bash data/download.sh inter

# Download intra-type few-shot data
bash data/download.sh intra

# Download pre-sampled episodes
bash data/download.sh episode-data
```

Each download operation follows the same pattern: `wget` retrieval, `unzip` extraction, and cleanup [data/download.sh:7-23]().

Sources: [data/download.sh:1-25]()

## Basic Usage Patterns

After installing dependencies and downloading data, you can begin training and evaluating few-shot NER models. The system provides multiple entry points for different training scenarios.

### Training Entry Points

**System Entry Point Architecture**

```mermaid
graph TB
    subgraph "Entry Points"
        MAIN["train_demo.py<br/>Main Training Script"]
        SUP["run_supervised.py<br/>Supervised Training"]
        SHELL["run_supervised.sh<br/>Shell Wrapper"]
    end
    
    subgraph "Core Components"
        FRAMEWORK["FewShotNERFramework<br/>util/framework.py"]
        LOADER["FewShotNERDataset<br/>util/data_loader.py"]
        SAMPLER["FewshotSampler<br/>util/fewshotsampler.py"]
    end
    
    subgraph "Model Selection"
        PROTO["Proto Model<br/>model/proto.py"]
        NNSHOT["NNShot Model<br/>model/nnshot.py"]
        STRUCTSHOT["StructShot Model<br/>model/structshot.py"]
    end
    
    subgraph "Data Sources"
        SUPERVISED["data/supervised/<br/>Traditional NER"]
        INTER["data/inter/<br/>Cross Fine-grained"]
        INTRA["data/intra/<br/>Cross Coarse"]
        EPISODES["data/episode-data/<br/>Pre-sampled Episodes"]
    end
    
    MAIN --> FRAMEWORK
    SUP --> FRAMEWORK
    SHELL --> SUP
    
    FRAMEWORK --> LOADER
    FRAMEWORK --> SAMPLER
    FRAMEWORK --> PROTO
    FRAMEWORK --> NNSHOT
    FRAMEWORK --> STRUCTSHOT
    
    LOADER --> SUPERVISED
    LOADER --> INTER
    LOADER --> INTRA
    LOADER --> EPISODES
```

### Basic Training Commands

The primary training script `train_demo.py` serves as the main entry point for few-shot learning experiments:

```bash
# Basic few-shot training
python train_demo.py --mode inter --model proto --N 5 --K 1

# Supervised training alternative
python run_supervised.py --mode supervised --model proto
```

### Quick Start Workflow

1. **Install dependencies**: `pip install -r requirements.txt`
2. **Download data**: `bash data/download.sh`
3. **Run basic training**: `python train_demo.py --mode inter --model proto --N 5 --K 1`
4. **Check results**: Training progress and evaluation metrics will be displayed

### Next Steps

Once you have completed the basic setup:

- For detailed data processing information, see [Data Management](#3)
- For model selection and configuration, see [Models](#5)  
- For comprehensive training options, see [Training and Evaluation](#6)
- For framework architecture details, see [Core Framework](#4)

Sources: [data/download.sh:1-25](), [requirements.txt:1-8]()

---

