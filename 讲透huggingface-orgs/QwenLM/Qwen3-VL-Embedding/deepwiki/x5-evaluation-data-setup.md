<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3-VL-Embedding · extra page Evaluation Data Setup · fetched 2026-11-18 -->

# Evaluation Data Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/evaluation/mmeb_v2/download_data.sh](data/evaluation/mmeb_v2/download_data.sh)

</details>



This document explains how to download and prepare the MMEB-V2 evaluation datasets required for running embedding and reranking evaluations. The data setup is a prerequisite step that must be completed before running any evaluations. For information about running the actual evaluations, see [Running Embedding Evaluation](#5.4.2) and [Running Reranker Evaluation](#5.4.3). For an overview of the MMEB-V2 benchmark and its dataset coverage, see [Benchmark Overview](#5.1).

## Prerequisites

Before downloading evaluation data, ensure the following requirements are met:

**git-lfs Installation**: The download script requires `git-lfs` (Git Large File Storage) to properly download large binary files from the Hugging Face dataset repository. Install it using your package manager:

```bash
# Ubuntu/Debian
apt-get install git-lfs

# macOS
brew install git-lfs
```

**Storage Requirements**: The complete MMEB-V2 dataset requires significant disk space:
- Image tasks: ~20-30 GB (includes MMEB v1 content)
- Video tasks: ~100-150 GB (includes extracted frames)
- Visual document tasks: ~10-20 GB

**Network Requirements**: Stable internet connection for downloading from Hugging Face Hub. The script supports mirror endpoints for regions with restricted access.

Sources: [data/evaluation/mmeb_v2/download_data.sh:1-5]()

## Dataset Structure Overview

The MMEB-V2 evaluation data is organized into three primary categories, each containing task-specific subdirectories. The download script creates the following directory structure:

```mermaid
graph TB
    ROOT["data/evaluation/mmeb_v2/"]
    
    subgraph "Image Tasks"
        IMG_ROOT["image-tasks/"]
        IMG_MMEB["MMEB content<br/>(from mmeb_v1.tar.gz)"]
        IMG_TASKS["Individual dataset dirs:<br/>cifar10, food101, etc."]
    end
    
    subgraph "Video Tasks"
        VID_ROOT["video-tasks/frames/"]
        VID_CLS["video_cls/<br/>(classification tasks)"]
        VID_RET["video_ret/<br/>(retrieval tasks)"]
        VID_MRET["video_mret/<br/>(moment retrieval)"]
        VID_QA["video_qa/<br/>(question answering)"]
    end
    
    subgraph "Visual Document Tasks"
        DOC_ROOT["visdoc-tasks/"]
        DOC_IMG["images/<br/>(document images)"]
    end
    
    subgraph "Download Helper"
        HFD["hfd.sh<br/>(Hugging Face download script)"]
    end
    
    ROOT --> IMG_ROOT
    ROOT --> VID_ROOT
    ROOT --> DOC_ROOT
    ROOT --> HFD
    
    IMG_ROOT --> IMG_MMEB
    IMG_ROOT --> IMG_TASKS
    
    VID_ROOT --> VID_CLS
    VID_ROOT --> VID_RET
    VID_ROOT --> VID_MRET
    VID_ROOT --> VID_QA
    
    DOC_ROOT --> DOC_IMG
```

**Directory Structure Mapping**:

| Category | Directory Path | Contents | Source Archive |
|----------|---------------|----------|----------------|
| Image Tasks | `image-tasks/` | MMEB v1 image datasets | `mmeb_v1.tar.gz` |
| Video Classification | `video-tasks/frames/video_cls/` | Video classification frames | `video_cls.tar.gz` |
| Video Retrieval | `video-tasks/frames/video_ret/` | Video retrieval frames | `video_ret.tar.gz` |
| Moment Retrieval | `video-tasks/frames/video_mret/` | Moment retrieval frames | `video_mret.tar.gz` |
| Video QA | `video-tasks/frames/video_qa/` | Video QA frames | `video_qa.tar.gz-00` to `-04` (split archive) |
| Visual Documents | `visdoc-tasks/images/` | Document images | `visdoc-tasks.images.tar.gz` |

Sources: [data/evaluation/mmeb_v2/download_data.sh:20-42]()

## Download Process

The data download process consists of two main phases: downloading the dataset from Hugging Face Hub and extracting the compressed archives.

### Download Script Execution

Execute the download script from the appropriate directory:

```bash
cd data/evaluation/mmeb_v2/
bash download_data.sh
```

The script performs the following operations:

```mermaid
graph TB
    START["Start download_data.sh"]
    CHECK["Check if hfd.sh exists"]
    DOWNLOAD_HFD["Download hfd.sh<br/>from hf-mirror.com"]
    CHMOD["chmod a+x hfd.sh"]
    EXECUTE_HFD["Execute: ./hfd.sh TIGER-Lab/MMEB-V2<br/>--dataset --local-dir ."]
    HF_DOWNLOAD["Download all archives from<br/>Hugging Face Dataset"]
    EXTRACT_START["Begin extraction phase"]
    
    START --> CHECK
    CHECK -->|"not found"| DOWNLOAD_HFD
    CHECK -->|"exists"| EXECUTE_HFD
    DOWNLOAD_HFD --> CHMOD
    CHMOD --> EXECUTE_HFD
    EXECUTE_HFD --> HF_DOWNLOAD
    HF_DOWNLOAD --> EXTRACT_START
    
    subgraph "Downloaded Archives"
        ARCH_IMG["mmeb_v1.tar.gz"]
        ARCH_VID_CLS["video_cls.tar.gz"]
        ARCH_VID_RET["video_ret.tar.gz"]
        ARCH_VID_MRET["video_mret.tar.gz"]
        ARCH_VID_QA["video_qa.tar.gz-00<br/>through<br/>video_qa.tar.gz-04"]
        ARCH_DOC["visdoc-tasks.images.tar.gz"]
    end
    
    HF_DOWNLOAD --> ARCH_IMG
    HF_DOWNLOAD --> ARCH_VID_CLS
    HF_DOWNLOAD --> ARCH_VID_RET
    HF_DOWNLOAD --> ARCH_VID_MRET
    HF_DOWNLOAD --> ARCH_VID_QA
    HF_DOWNLOAD --> ARCH_DOC
```

**Download Helper (`hfd.sh`)**: The script first checks if `hfd.sh` exists locally. If not found, it downloads this helper script from `https://hf-mirror.com/hfd/hfd.sh` and makes it executable. This tool facilitates downloading datasets from Hugging Face Hub.

**Dataset Source**: The data is downloaded from the `TIGER-Lab/MMEB-V2` dataset repository on Hugging Face Hub using the `--dataset` flag to ensure proper dataset handling.

**Mirror Support**: For regions with restricted access to Hugging Face, uncomment line 18 in [download_data.sh:18]() to use the mirror endpoint:
```bash
HF_ENDPOINT=https://hf-mirror.com ./hfd.sh TIGER-Lab/MMEB-V2 --dataset --local-dir .
```

Sources: [data/evaluation/mmeb_v2/download_data.sh:9-18]()

## Extraction Process

After downloading, the script extracts compressed archives into their respective directory structures. Each task category has specific extraction requirements:

```mermaid
graph TB
    subgraph "Image Tasks Extraction"
        IMG_EXTRACT["pushd image-tasks/"]
        IMG_TAR["tar -xzvf mmeb_v1.tar.gz"]
        IMG_MOVE["mv MMEB/* .<br/>rmdir MMEB"]
        IMG_DONE["Image tasks ready"]
        
        IMG_EXTRACT --> IMG_TAR
        IMG_TAR --> IMG_MOVE
        IMG_MOVE --> IMG_DONE
    end
    
    subgraph "Video Tasks Extraction"
        VID_EXTRACT["pushd video-tasks/frames/"]
        VID_MKDIR["mkdir video_cls<br/>mkdir video_ret"]
        VID_CLS["tar -xzvf video_cls.tar.gz<br/>-C video_cls"]
        VID_RET["tar -xzvf video_ret.tar.gz<br/>-C video_ret"]
        VID_MRET["tar -xzvf video_mret.tar.gz"]
        VID_QA["cat video_qa.tar.gz-0{0..4}<br/>| tar -xzv"]
        VID_DONE["Video tasks ready"]
        
        VID_EXTRACT --> VID_MKDIR
        VID_MKDIR --> VID_CLS
        VID_MKDIR --> VID_RET
        VID_MKDIR --> VID_MRET
        VID_MKDIR --> VID_QA
        VID_CLS --> VID_DONE
        VID_RET --> VID_DONE
        VID_MRET --> VID_DONE
        VID_QA --> VID_DONE
    end
    
    subgraph "Visual Document Extraction"
        DOC_EXTRACT["pushd visdoc-tasks"]
        DOC_TAR["tar -xzvf<br/>visdoc-tasks.images.tar.gz"]
        DOC_DONE["Visdoc tasks ready"]
        
        DOC_EXTRACT --> DOC_TAR
        DOC_TAR --> DOC_DONE
    end
```

### Image Tasks Extraction

The image tasks extraction flattens the directory structure:

1. Navigate to `image-tasks/` directory
2. Extract `mmeb_v1.tar.gz` which creates a `MMEB/` subdirectory
3. Move all contents from `MMEB/` to the parent directory
4. Remove the now-empty `MMEB/` directory

This results in dataset directories being directly under `image-tasks/` rather than nested under `MMEB/`.

Sources: [data/evaluation/mmeb_v2/download_data.sh:20-24]()

### Video Tasks Extraction

Video tasks require explicit directory creation and special handling for split archives:

1. **Directory Creation**: Create `video_cls/` and `video_ret/` directories. The `video_mret/` and `video_qa/` directories are created automatically during extraction.

2. **Classification and Retrieval**: Extract archives directly into their target directories using the `-C` flag:
   ```bash
   tar -xzvf video_cls.tar.gz -C video_cls
   tar -xzvf video_ret.tar.gz -C video_ret
   ```

3. **Split Archive Handling**: The `video_qa` archive is split into multiple parts (`video_qa.tar.gz-00` through `video_qa.tar.gz-04`) due to size constraints. These are concatenated using `cat` with brace expansion and piped to `tar`:
   ```bash
   cat video_qa.tar.gz-0{0..4} | tar -xzv
   ```

Sources: [data/evaluation/mmeb_v2/download_data.sh:26-34]()

### Visual Document Extraction

Visual document extraction is straightforward:

1. Navigate to `visdoc-tasks/` directory
2. Extract `visdoc-tasks.images.tar.gz` which creates the `images/` subdirectory

**Note**: The script contains commented-out lines for additional visdoc archives (`visdoc-tasks.data.tar.gz` and split archives). These are not currently used but may be enabled in future versions.

Sources: [data/evaluation/mmeb_v2/download_data.sh:36-42]()

## Post-Download Verification

After the download script completes successfully, verify the data structure:

**Expected Directory Structure**:
```
data/evaluation/mmeb_v2/
├── hfd.sh
├── image-tasks/
│   ├── cifar10/
│   ├── food101/
│   └── ... (other image datasets)
├── video-tasks/
│   └── frames/
│       ├── video_cls/
│       ├── video_ret/
│       ├── video_mret/
│       └── video_qa/
└── visdoc-tasks/
    └── images/
```

**Verification Checklist**:

| Item | Command | Expected Result |
|------|---------|----------------|
| Image tasks exist | `ls image-tasks/` | Multiple dataset directories (e.g., `cifar10`, `food101`) |
| Video classification frames | `ls video-tasks/frames/video_cls/` | Frame directories for classification tasks |
| Video retrieval frames | `ls video-tasks/frames/video_ret/` | Frame directories for retrieval tasks |
| Video moment retrieval | `ls video-tasks/frames/video_mret/` | Frame directories for moment retrieval |
| Video QA frames | `ls video-tasks/frames/video_qa/` | Frame directories for QA tasks |
| Visual document images | `ls visdoc-tasks/images/` | Document image files |

**Common Issues**:

- **Incomplete extraction**: If directories are missing, re-run the script. The download step will be skipped if archives already exist.
- **Disk space**: Ensure sufficient space before extraction. The extraction process requires temporary space for both archives and extracted files.
- **Permissions**: Ensure write permissions in the `data/evaluation/mmeb_v2/` directory.

Once verification is complete, proceed to [Running Embedding Evaluation](#5.4.2) or [Running Reranker Evaluation](#5.4.3) to execute evaluations using the prepared data.

Sources: [data/evaluation/mmeb_v2/download_data.sh:1-43]()

---

