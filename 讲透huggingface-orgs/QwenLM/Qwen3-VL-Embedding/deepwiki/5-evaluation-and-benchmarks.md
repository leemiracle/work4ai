<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3-VL-Embedding · page 5 Evaluation and Benchmarks · fetched 2026-11-18 -->

# Evaluation and Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/Qwen3VL_Multimodal_RAG.ipynb](examples/Qwen3VL_Multimodal_RAG.ipynb)
- [examples/embedding.ipynb](examples/embedding.ipynb)
- [src/evaluation/mmeb_v2/eval_embedding.py](src/evaluation/mmeb_v2/eval_embedding.py)

</details>



This document describes the comprehensive evaluation framework used to assess the performance of Qwen3-VL-Embedding and Qwen3-VL-Reranker models. It covers the benchmark datasets, task categories, performance metrics, and provides instructions for reproducing evaluation results. The page focuses on the technical aspects of the evaluation infrastructure and interpreting benchmark scores.

For information about the model architectures being evaluated, see [Model Architecture](#3). For usage examples and integration patterns, see [Usage Guide](#4).

---

## 5.1 Benchmark Overview

The Qwen3-VL-Embedding and Qwen3-VL-Reranker models are evaluated across multiple comprehensive benchmarks that span text, image, video, and visual document understanding tasks. The evaluation framework consists of four primary benchmark suites, each targeting specific modalities and capabilities.

### Benchmark Suite Composition

```mermaid
graph TB
    subgraph Benchmarks["Evaluation Benchmark Suite"]
        MMEBV2["MMEB-V2<br/>78 Datasets<br/>Primary Multimodal"]
        MMTEB["MMTEB<br/>9 Task Categories<br/>Text-Focused"]
        JinaVDR["JinaVDR<br/>Visual Document Retrieval"]
        ViDoRe["ViDoRe v3<br/>Visual Document Retrieval"]
    end
    
    subgraph Models["Model Variants"]
        E2B["Qwen3-VL-Embedding-2B"]
        E8B["Qwen3-VL-Embedding-8B"]
        R2B["Qwen3-VL-Reranker-2B"]
        R8B["Qwen3-VL-Reranker-8B"]
    end
    
    subgraph Infrastructure["Evaluation Infrastructure"]
        DownloadScript["data/evaluation/mmeb_v2/<br/>download_data.sh"]
        EvalScript["scripts/evaluation/mmeb_v2/<br/>eval_embedding.sh"]
    end
    
    MMEBV2 -.->|evaluates| E2B
    MMEBV2 -.->|evaluates| E8B
    MMEBV2 -.->|evaluates| R2B
    MMEBV2 -.->|evaluates| R8B
    
    MMTEB -.->|evaluates| E2B
    MMTEB -.->|evaluates| E8B
    MMTEB -.->|"retrieval tasks only"| R2B
    MMTEB -.->|"retrieval tasks only"| R8B
    
    JinaVDR -.->|"reranking only"| R2B
    JinaVDR -.->|"reranking only"| R8B
    
    ViDoRe -.->|"reranking only"| R2B
    ViDoRe -.->|"reranking only"| R8B
    
    DownloadScript -.->|provisions| MMEBV2
    EvalScript -.->|automates| MMEBV2
```

**Sources:** [README.md:387-436](), [README.md:437-456]()

### Benchmark Characteristics

| Benchmark | Dataset Count | Modalities | Task Types | Primary Use |
|-----------|--------------|------------|------------|-------------|
| **MMEB-V2** | 78 | Image, Video, VisDoc | CLS, QA, RET, GD, MRET | Primary multimodal evaluation |
| **MMTEB** | 9 categories | Text | Bitxt Mining, Class., Clust., Inst. Retri., Multi. Class., Pair. Class., Rerank, Retri., STS | Text understanding baseline |
| **JinaVDR** | Multiple | Visual Documents | Document Retrieval | Visual document reranking |
| **ViDoRe v3** | Multiple | Visual Documents | Document Retrieval | Visual document reranking |

**Sources:** [README.md:387-436]()

The evaluation strategy employs different benchmark combinations for embedding and reranker models. Embedding models are evaluated on the full MMEB-V2 suite and MMTEB, while reranker models focus on retrieval subtasks from MMEB-V2 and MMTEB, plus specialized visual document retrieval benchmarks.

---

## 5.2 MMEB-V2 Evaluation

MMEB-V2 (Multimodal Embedding Benchmark Version 2) serves as the primary evaluation framework, providing comprehensive coverage across 78 datasets organized into three major modality categories: Image (36 datasets), Video (18 datasets), and Visual Documents (24 datasets).

### Task Category Breakdown

```mermaid
graph TB
    MMEBV2["MMEB-V2<br/>78 Total Datasets"]
    
    subgraph ImageTasks["Image Tasks - 36 Datasets"]
        ImgCLS["Classification (CLS)<br/>10 datasets<br/>Category recognition"]
        ImgQA["Question Answering (QA)<br/>10 datasets<br/>Visual reasoning"]
        ImgRET["Retrieval (RET)<br/>12 datasets<br/>Cross-modal search"]
        ImgGD["Grounding (GD)<br/>4 datasets<br/>Spatial understanding"]
    end
    
    subgraph VideoTasks["Video Tasks - 18 Datasets"]
        VidCLS["Classification (CLS)<br/>5 datasets<br/>Action/event recognition"]
        VidQA["Question Answering (QA)<br/>5 datasets<br/>Temporal reasoning"]
        VidRET["Retrieval (RET)<br/>5 datasets<br/>Video-text matching"]
        VidMRET["Moment Retrieval (MRET)<br/>3 datasets<br/>Temporal localization"]
    end
    
    subgraph DocTasks["VisDoc Tasks - 24 Datasets"]
        DocVDRv1["ViDoRe v1<br/>10 datasets<br/>Document retrieval"]
        DocVDRv2["ViDoRe v2<br/>4 datasets<br/>Enhanced retrieval"]
        DocVR["VisRAG (VR)<br/>6 datasets<br/>Visual RAG tasks"]
        DocOOD["Out-of-Distribution (OOD)<br/>4 datasets<br/>Generalization"]
    end
    
    MMEBV2 --> ImageTasks
    MMEBV2 --> VideoTasks
    MMEBV2 --> DocTasks
```

**Sources:** [README.md:389-404]()

### Evaluation Metrics

MMEB-V2 reports performance metrics aggregated at multiple granularity levels:

1. **Task-Level Metrics**: Individual scores for each of the 78 datasets
2. **Category-Level Metrics**: Average scores within each task type (CLS, QA, RET, GD, MRET)
3. **Modality-Level Metrics**: Overall scores for Image, Video, and VisDoc domains
4. **Global Average**: Single aggregate score across all 78 datasets

The benchmark evaluates embedding models using cosine similarity for retrieval tasks and classification accuracy for classification tasks. For question answering, metrics vary by dataset (e.g., accuracy, F1 score, or exact match).

**Sources:** [README.md:389-404]()

### MMTEB Task Categories

MMTEB (Massive Text Embedding Benchmark) complements MMEB-V2 by providing text-focused evaluation across 9 task categories:

| Task Category | Description | Number of Datasets |
|---------------|-------------|-------------------|
| **Bitext Mining** | Cross-lingual sentence alignment | Multiple |
| **Classification** | Text categorization | Multiple |
| **Clustering** | Unsupervised grouping | Multiple |
| **Instructed Retrieval** | Task-specific retrieval | Multiple |
| **Multi-label Classification** | Multiple category assignment | Multiple |
| **Pair Classification** | Sentence pair relationships | Multiple |
| **Reranking** | Relevance re-scoring | Multiple |
| **Retrieval** | Information retrieval | Multiple |
| **Semantic Textual Similarity (STS)** | Similarity scoring | Multiple |

**Sources:** [README.md:405-425]()

---

## 5.3 Performance Results

This section presents comprehensive performance metrics for all model variants across the evaluation benchmarks. The results demonstrate consistent scaling behavior from 2B to 8B parameters and validate the two-stage retrieval architecture.

### Embedding Model Performance on MMEB-V2

The table below shows detailed results for Qwen3-VL-Embedding models compared to baseline systems. The Qwen3-VL-Embedding-8B achieves the highest overall score (77.8) among all evaluated models.

```mermaid
graph LR
    subgraph Scores["MMEB-V2 Overall Scores"]
        Q2B["Qwen3-VL-Embedding-2B<br/>73.2"]
        Q8B["Qwen3-VL-Embedding-8B<br/>77.8 (Best)"]
        IFM["IFM-TTE<br/>74.1"]
        Rzen["RzenEmbed<br/>72.9"]
        Seed["Seed-1.6<br/>76.9"]
    end
    
    subgraph Breakdown["Performance Breakdown (8B)"]
        ImageScore["Image Overall<br/>80.1"]
        VideoScore["Video Overall<br/>67.1"]
        DocScore["VisDoc Overall<br/>82.4"]
    end
    
    Q8B --> ImageScore
    Q8B --> VideoScore
    Q8B --> DocScore
```

**Sources:** [README.md:391-404]()

#### Detailed MMEB-V2 Results

| Model | Size | Image Overall | Video Overall | VisDoc Overall | All |
|-------|------|--------------|--------------|----------------|-----|
| VLM2Vec-V2 | 2B | 64.9 | 34.6 | 69.2 | 59.2 |
| GME-7B | 7B | 56.0 | 38.4 | 79.3 | 59.1 |
| Ops-MM-embedding-v1 | 8B | 72.7 | 53.8 | 74.4 | 68.9 |
| IFM-TTE | 8B | 77.9 | 59.2 | 79.5 | 74.1 |
| RzenEmbed | 8B | 75.9 | 55.7 | 81.3 | 72.9 |
| Seed-1.6-embedding-1215 | unknown | 78.0 | 67.7 | 82.2 | 76.9 |
| **Qwen3-VL-Embedding-2B** | 2B | 75.0 | 61.9 | 79.2 | 73.2 |
| **Qwen3-VL-Embedding-8B** | 8B | 80.1 | 67.1 | 82.4 | **77.8** |

**Key Observations:**
- The 8B model improves upon the 2B model by 4.6 points overall (73.2 → 77.8)
- Strongest performance in Image tasks (80.1) and VisDoc tasks (82.4)
- Significant improvement in Video tasks (61.9 → 67.1) demonstrates enhanced temporal understanding

**Sources:** [README.md:391-404]()

#### Granular Task Performance (8B Model)

| Task Category | Image CLS | Image QA | Image RET | Image GD | Video CLS | Video QA | Video RET | Video MRET |
|--------------|----------|---------|-----------|----------|----------|---------|-----------|------------|
| **# Datasets** | 10 | 10 | 12 | 4 | 5 | 5 | 5 | 3 |
| **Score** | 74.2 | 81.1 | 80.0 | 92.2 | 78.4 | 71.0 | 58.7 | 56.1 |

| VisDoc VDRv1 | VisDoc VDRv2 | VisDoc VR | VisDoc OOD |
|--------------|--------------|-----------|-----------|
| 10 datasets | 4 datasets | 6 datasets | 4 datasets |
| 87.2 | 69.9 | 88.7 | 73.3 |

**Sources:** [README.md:391-404]()

### Embedding Model Performance on MMTEB

The MMTEB benchmark evaluates text-focused capabilities. While the multimodal Qwen3-VL-Embedding models score below the text-only Qwen3-Embedding models (as expected), they maintain strong performance across diverse text tasks.

| Model | Size | Mean (Task) | Retrieval | STS | Classification | Clustering |
|-------|------|------------|-----------|-----|----------------|-----------|
| Qwen3-Embedding-8B | 8B | 70.58 | 70.88 | 81.08 | 74.00 | 57.65 |
| Qwen3-Embedding-4B | 4B | 69.45 | 69.60 | 80.86 | 72.33 | 57.15 |
| Gemini Embedding | - | 68.37 | 67.71 | 79.40 | 71.82 | 54.59 |
| **Qwen3-VL-Embedding-8B** | 8B | 67.88 | 69.41 | 75.41 | 71.95 | 55.82 |
| **Qwen3-VL-Embedding-2B** | 2B | 63.87 | 67.12 | 74.29 | 65.86 | 52.50 |

**Sources:** [README.md:405-425]()

### Reranker Model Performance

The reranker models demonstrate consistent improvement over the base embedding models across all retrieval tasks, validating the two-stage architecture design. The cross-attention mechanism in the single-tower architecture enables more precise relevance judgments.

```mermaid
graph TB
    subgraph Comparison["Model Comparison - MMEB-v2 Retrieval"]
        E2B["Qwen3-VL-Embedding-2B<br/>73.4"]
        R2B["Qwen3-VL-Reranker-2B<br/>75.1<br/>(+1.7 improvement)"]
        R8B["Qwen3-VL-Reranker-8B<br/>79.2<br/>(+5.8 improvement)"]
        JinaBase["jina-reranker-m0<br/>Baseline"]
    end
    
    subgraph Tasks["Task Breakdown - Reranker 8B"]
        ImageRet["Image Retrieval<br/>80.7"]
        VideoRet["Video Retrieval<br/>55.8"]
        DocRet["VisDoc Retrieval<br/>86.3"]
    end
    
    R8B --> ImageRet
    R8B --> VideoRet
    R8B --> DocRet
```

**Sources:** [README.md:426-436]()

#### Comprehensive Reranker Results

| Model | Size | MMEB-v2 (Retrieval) Avg | Image | Video | VisDoc | MMTEB (Retrieval) | JinaVDR | ViDoRe (v3) |
|-------|------|-------------------------|-------|-------|---------|-------------------|---------|-------------|
| Qwen3-VL-Embedding-2B | 2B | 73.4 | 74.8 | 53.6 | 79.2 | 68.1 | 71.0 | 52.9 |
| jina-reranker-m0 | 2B | - | 68.2 | - | 85.2 | - | 82.2 | 57.8 |
| **Qwen3-VL-Reranker-2B** | 2B | 75.1 | 73.8 | 52.1 | 83.4 | 70.0 | 80.9 | 60.8 |
| **Qwen3-VL-Reranker-8B** | 8B | 79.2 | 80.7 | 55.8 | 86.3 | 74.9 | 83.6 | 66.7 |

**Key Findings:**
- Reranker-8B achieves 79.2 on MMEB-v2 retrieval tasks, surpassing the Embedding-8B overall score of 77.8
- Consistent improvement across all modalities: Image (+5.9), Video (+2.2), VisDoc (+7.1) from Embedding-2B
- Strong performance on specialized visual document benchmarks (JinaVDR: 83.6, ViDoRe: 66.7)
- The 2B to 8B scaling provides +4.1 points improvement for rerankers

**Sources:** [README.md:426-436]()

### Performance Scaling Analysis

| Model Type | 2B Score | 8B Score | Improvement |
|------------|----------|----------|-------------|
| Embedding (MMEB-V2) | 73.2 | 77.8 | +4.6 |
| Reranker (MMEB-V2 RET) | 75.1 | 79.2 | +4.1 |
| Embedding (MMTEB) | 63.87 | 67.88 | +4.01 |

The consistent ~4 point improvement from 2B to 8B models demonstrates reliable scaling laws across both embedding and reranking architectures.

**Sources:** [README.md:391-436]()

---

## 5.4 Running Evaluations

This section provides step-by-step instructions for reproducing the evaluation results using the provided infrastructure scripts. The evaluation framework is based on the VLM2Vec codebase and is currently available for MMEB-V2 embedding model evaluation.

### Evaluation Infrastructure Overview

```mermaid
graph LR
    subgraph Scripts["Evaluation Scripts"]
        DownloadData["data/evaluation/mmeb_v2/<br/>download_data.sh<br/>(Data provisioning)"]
        EvalScript["scripts/evaluation/mmeb_v2/<br/>eval_embedding.sh<br/>(Run evaluation)"]
    end
    
    subgraph Data["Evaluation Data"]
        ImageData["Image Datasets<br/>36 datasets"]
        VideoData["Video Datasets<br/>18 datasets"]
        DocData["VisDoc Datasets<br/>24 datasets"]
    end
    
    subgraph Models["Model Checkpoints"]
        LocalModel["./models/Qwen3-VL-Embedding-*"]
    end
    
    subgraph Output["Evaluation Results"]
        TaskResults["Task-level scores"]
        AggResults["Aggregated metrics"]
        Summary["Summary report"]
    end
    
    DownloadData -->|provisions| ImageData
    DownloadData -->|provisions| VideoData
    DownloadData -->|provisions| DocData
    
    EvalScript -->|reads| ImageData
    EvalScript -->|reads| VideoData
    EvalScript -->|reads| DocData
    EvalScript -->|loads| LocalModel
    
    EvalScript -->|generates| TaskResults
    EvalScript -->|generates| AggResults
    EvalScript -->|generates| Summary
```

**Sources:** [README.md:437-456]()

### Reproducing Embedding Model Evaluation

The evaluation process consists of two main steps: downloading the evaluation datasets and running the evaluation script.

#### Step 1: Download Evaluation Data

```bash
bash data/evaluation/mmeb_v2/download_data.sh
```

This script downloads the complete MMEB-V2 benchmark suite, including all 78 datasets organized by modality and task type. The download process may take considerable time depending on network speed and dataset sizes.

**Sources:** [README.md:443-446]()

#### Step 2: Run Evaluation

```bash
bash scripts/evaluation/mmeb_v2/eval_embedding.sh
```

Running the script without arguments displays the required parameters. The script will:
1. Load the specified model checkpoint
2. Process each dataset sequentially
3. Compute task-level metrics
4. Aggregate results by category and modality
5. Generate a summary report

The evaluation framework automatically handles:
- Multimodal input processing (text, images, videos)
- Batch processing for efficiency
- Metric computation for different task types
- Result aggregation across hierarchical levels

**Sources:** [README.md:448-452]()

### Reranker Model Evaluation

Evaluation infrastructure for reranker models is currently under development. The documentation will be updated when the evaluation scripts become available.

**Sources:** [README.md:454-456]()

---

## 5.4.1 Evaluation Data Setup

The `download_data.sh` script automates the process of fetching and organizing the MMEB-V2 benchmark datasets. Understanding the data structure and download process is essential for troubleshooting and custom evaluation setups.

### Data Download Process

The script performs the following operations:

1. **Dataset Fetching**: Downloads 78 individual datasets from their respective sources
2. **Directory Organization**: Creates a structured hierarchy by modality and task type
3. **Metadata Extraction**: Processes dataset manifests and evaluation configurations
4. **Validation**: Verifies dataset integrity and completeness

**Sources:** [README.md:443-446]()

### Expected Directory Structure

After successful execution, the evaluation data is organized as follows:

```
data/evaluation/mmeb_v2/
├── image/
│   ├── classification/     # 10 datasets
│   ├── question_answering/ # 10 datasets
│   ├── retrieval/          # 12 datasets
│   └── grounding/          # 4 datasets
├── video/
│   ├── classification/     # 5 datasets
│   ├── question_answering/ # 5 datasets
│   ├── retrieval/          # 5 datasets
│   └── moment_retrieval/   # 3 datasets
└── visdoc/
    ├── vidore_v1/          # 10 datasets
    ├── vidore_v2/          # 4 datasets
    ├── visrag/             # 6 datasets
    └── ood/                # 4 datasets
```

Each dataset directory contains:
- Input files (images, videos, or visual documents)
- Query and document text files
- Ground truth annotations
- Evaluation configuration files

**Sources:** [README.md:389-404](), [README.md:443-446]()

### Troubleshooting Data Download

Common issues and solutions:

| Issue | Cause | Solution |
|-------|-------|----------|
| **Incomplete downloads** | Network interruption | Re-run the script; it will skip completed datasets |
| **Permission errors** | Insufficient write access | Ensure write permissions for `data/evaluation/` directory |
| **Disk space** | Large dataset sizes | Ensure sufficient disk space (multiple GB required) |
| **Connectivity failures** | Source unavailable | Check network connection and retry later |

The evaluation framework is designed to gracefully handle partial downloads, allowing you to resume interrupted data provisioning without re-downloading completed datasets.

**Sources:** [README.md:443-446]()

### Data Requirements

| Modality | Dataset Count | Approximate Size | Required For |
|----------|--------------|------------------|--------------|
| Image | 36 | Varies by dataset | Image task evaluation |
| Video | 18 | Larger datasets | Video task evaluation |
| VisDoc | 24 | Varies by dataset | Visual document evaluation |
| **Total** | **78** | **Multiple GB** | **Complete MMEB-V2** |

Ensure adequate storage and bandwidth before initiating the download process. For partial evaluation, individual datasets can be downloaded selectively by modifying the download script.

**Sources:** [README.md:389-404](), [README.md:443-446]()

---

