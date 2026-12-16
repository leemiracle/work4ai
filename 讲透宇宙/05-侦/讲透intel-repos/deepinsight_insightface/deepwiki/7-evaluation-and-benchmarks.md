<!-- source: DeepWiki mcp.deepwiki.com · repo deepinsight/insightface · page 7 Evaluation and Benchmarks · fetched 2026-11-19 -->

# Evaluation and Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [challenges/README.md](challenges/README.md)
- [challenges/cvpr23-fas-wild/README.md](challenges/cvpr23-fas-wild/README.md)
- [challenges/iccv21-mfr/README.md](challenges/iccv21-mfr/README.md)
- [challenges/mfr/README.md](challenges/mfr/README.md)

</details>



This document covers the evaluation infrastructure, benchmark datasets, and challenge platforms maintained by InsightFace for assessing face recognition, detection, and anti-spoofing algorithms. The evaluation system includes multiple test datasets, standardized metrics, and automated submission platforms for academic and industry research.

For information about specific model implementations and training procedures, see [Dataset Preparation and Training](#7.2). For details about challenge-specific platforms and competitions, see [Challenge Platforms](#7.1).

## Overview of Evaluation Infrastructure

The InsightFace evaluation system provides comprehensive benchmarking capabilities across multiple face analysis tasks through standardized datasets, metrics, and automated evaluation platforms.

```mermaid
graph TB
    subgraph "Evaluation Infrastructure"
        CODALAB["Codalab Competitions<br/>codalab.lisn.upsaclay.fr"]
        SUBMIT_SERVER["Submission Server<br/>iccv21-mfr.com"]
        EVAL_ENGINE["Evaluation Engine<br/>ONNX Runtime GPU"]
        LEADERBOARD["Public Leaderboards<br/>insightface.ai/mfr21"]
    end
    
    subgraph "Challenge Platforms"
        ICCV21_MFR["ICCV21-MFR<br/>Masked Face Recognition"]
        CVPR23_FAS["CVPR23-FAS-Wild<br/>Face Anti-spoofing"]
        MFR_ONGOING["MFR-Ongoing<br/>Continuous Evaluation"]
    end
    
    subgraph "Test Datasets"
        MASK_SET["Mask Test Set<br/>6,964 identities"]
        CHILDREN_SET["Children Test Set<br/>14,344 identities"]
        MULTIRACIAL_SET["Multi-racial Test Set<br/>242,143 identities"]
        PUBLIC_BENCHMARKS["Public Benchmarks<br/>IJBC, LFW, CFPFP, AgeDB"]
    end
    
    subgraph "Evaluation Metrics"
        TAR_METRICS["TAR at FAR thresholds<br/>e-4, e-5, e-6"]
        FAS_METRICS["Anti-spoofing Metrics<br/>APCER, BPCER, ACER"]
        COSINE_SIM["Cosine Similarity<br/>Matching Scores"]
    end
    
    ICCV21_MFR --> SUBMIT_SERVER
    CVPR23_FAS --> CODALAB
    MFR_ONGOING --> SUBMIT_SERVER
    
    SUBMIT_SERVER --> EVAL_ENGINE
    CODALAB --> EVAL_ENGINE
    EVAL_ENGINE --> LEADERBOARD
    
    EVAL_ENGINE --> MASK_SET
    EVAL_ENGINE --> CHILDREN_SET
    EVAL_ENGINE --> MULTIRACIAL_SET
    EVAL_ENGINE --> PUBLIC_BENCHMARKS
    
    MASK_SET --> TAR_METRICS
    CHILDREN_SET --> TAR_METRICS
    MULTIRACIAL_SET --> TAR_METRICS
    PUBLIC_BENCHMARKS --> FAS_METRICS
    
    TAR_METRICS --> COSINE_SIM
    FAS_METRICS --> COSINE_SIM
```

**Sources:** [challenges/README.md:1-30](), [challenges/iccv21-mfr/README.md:1-188](), [challenges/cvpr23-fas-wild/README.md:1-173](), [challenges/mfr/README.md:1-140]()

## Test Datasets and Benchmarks

The evaluation system encompasses multiple specialized datasets designed to test different aspects of face recognition performance under various conditions.

### Core Test Datasets

The primary evaluation datasets focus on challenging scenarios that are underrepresented in typical training data:

| Dataset | Identities | Images | Positive Pairs | Negative Pairs | Purpose |
|---------|------------|--------|----------------|----------------|---------|
| Mask Test Set | 6,964 | 20,892 | 13,928 | 96,983,824 | Masked vs non-masked evaluation |
| Children Test Set | 14,344 | 157,280 | 1,773,428 | 24,735,067,692 | Age 2-16 recognition |
| Multi-racial Test Set | 242,143 | 1,624,305 | 4,689,037 | 2,638,360,419,683 | Cross-racial performance |

### Multi-racial Test Set Breakdown

The multi-racial dataset provides comprehensive evaluation across different ethnic groups:

| Race Category | Identities | Images | Positive Pairs | Negative Pairs |
|---------------|------------|--------|----------------|----------------|
| African | 43,874 | 298,010 | 870,091 | 88,808,791,999 |
| Caucasian | 103,293 | 697,245 | 2,024,609 | 486,147,868,171 |
| Indian | 35,086 | 237,080 | 688,259 | 56,206,001,061 |
| Asian | 59,890 | 391,970 | 1,106,078 | 153,638,982,852 |

### Public Benchmark Integration

The system also evaluates performance on established public benchmarks:

- **IJBC**: Evaluated at FAR ≤ 1e-5 and FAR ≤ 1e-4
- **LFW**: 1:1 verification protocol
- **CFPFP**: Cross-pose face verification
- **AgeDB-30**: Age-invariant face verification

**Sources:** [challenges/iccv21-mfr/README.md:43-89](), [challenges/mfr/README.md:26-76](), [challenges/cvpr23-fas-wild/README.md:98-173]()

## Evaluation Metrics and Protocols

### Face Recognition Metrics

The evaluation system uses True Acceptance Rate (TAR) at fixed False Acceptance Rate (FAR) thresholds:

```mermaid
graph LR
    subgraph "TAR Evaluation Protocol"
        INPUT["Model Predictions<br/>Cosine Similarity Scores"]
        THRESHOLD["Threshold Selection<br/>Based on FAR"]
        TAR_CALC["TAR Calculation<br/>At Fixed FAR"]
        RANKING["Final Ranking<br/>Combined Score"]
    end
    
    subgraph "Dataset-Specific FAR Thresholds"
        MASK_FAR["Mask Set<br/>FAR ≤ 1e-4"]
        CHILDREN_FAR["Children Set<br/>FAR ≤ 1e-4"]
        MULTIRACIAL_FAR["Multi-racial Set<br/>FAR ≤ 1e-6"]
        IJBC_FAR["IJBC<br/>FAR ≤ 1e-5, 1e-4"]
    end
    
    subgraph "Scoring Formula"
        COMBINED_SCORE["Combined Score<br/>0.25 × TAR@Mask + 0.75 × TAR@MR-All"]
    end
    
    INPUT --> THRESHOLD
    THRESHOLD --> TAR_CALC
    TAR_CALC --> RANKING
    
    MASK_FAR --> COMBINED_SCORE
    MULTIRACIAL_FAR --> COMBINED_SCORE
    COMBINED_SCORE --> RANKING
```

### Anti-spoofing Metrics

For face anti-spoofing challenges, the system uses ISO/IEC 30107-3 standardized metrics:

- **APCER**: Attack Presentation Classification Error Rate
- **BPCER**: Bona Fide Presentation Classification Error Rate  
- **ACER**: Average Classification Error Rate (final evaluation criterion)

**Sources:** [challenges/iccv21-mfr/README.md:90-99](), [challenges/mfr/README.md:78-89](), [challenges/cvpr23-fas-wild/README.md:60-96]()

## Submission and Evaluation Process

### Model Submission Pipeline

The evaluation system processes ONNX model submissions through an automated pipeline:

```mermaid
graph TB
    subgraph "Submission Process"
        ONNX_MODEL["ONNX Model<br/>model.onnx"]
        ZIP_PACKAGE["ZIP Package<br/>zip xxx.zip model.onnx"]
        VALIDATION["Model Validation<br/>onnx_helper.py"]
        SUBMISSION["Platform Submission<br/>Codalab/Submission Server"]
    end
    
    subgraph "Evaluation Runtime"
        ONNX_RUNTIME["ONNX Runtime GPU 1.8<br/>CUDA 11.1, cuDNN 8.0.5"]
        GPU_EVAL["GPU Evaluation<br/>RTX3090/Tesla V100"]
        INFERENCE["Inference Pipeline<br/>3×112×112 RGB input"]
        SCORING["Score Calculation<br/>Cosine Similarity"]
    end
    
    subgraph "Result Processing"
        LEADERBOARD_UPDATE["Leaderboard Update<br/>Public/Private Rankings"]
        METRIC_CALC["Metric Calculation<br/>TAR/APCER/BPCER/ACER"]
        FINAL_RANKING["Final Ranking<br/>Combined Scores"]
    end
    
    ONNX_MODEL --> ZIP_PACKAGE
    ZIP_PACKAGE --> VALIDATION
    VALIDATION --> SUBMISSION
    
    SUBMISSION --> ONNX_RUNTIME
    ONNX_RUNTIME --> GPU_EVAL
    GPU_EVAL --> INFERENCE
    INFERENCE --> SCORING
    
    SCORING --> METRIC_CALC
    METRIC_CALC --> LEADERBOARD_UPDATE
    LEADERBOARD_UPDATE --> FINAL_RANKING
```

### Submission Requirements

**Technical Constraints:**
- Input shape: `[*, 3, 112, 112]` (RGB order)
- Model format: ONNX
- Model size: ≤ 1GB
- Feature length: ≤ 512 (Sub-Track A) or ≤ 1024 (Sub-Track B)
- Inference time: ≤ 10ms (Sub-Track A) or ≤ 20ms (Sub-Track B) on Tesla V100
- Float-16 weights prohibited

**Submission Limits:**
- Maximum 3 submissions per day per participant
- ZIP packaging required: `zip xxx.zip model.onnx`
- Real organization names required for registration

**Sources:** [challenges/iccv21-mfr/README.md:124-141](), [challenges/mfr/README.md:118-131](), [challenges/cvpr23-fas-wild/README.md:34-46]()

## Baseline Performance Analysis

### Face Recognition Baselines

The evaluation system provides comprehensive baseline results across different backbones and training datasets:

| Backbone | Dataset | Method | Mask TAR | Children TAR | MR-All TAR | Model Size | Inference Time |
|----------|---------|---------|----------|--------------|------------|------------|----------------|
| ResNet18 | MS1MV3 | ArcFace | 47.853% | 41.047% | 68.326% | 91.658 MB | 1.856 ms |
| ResNet34 | MS1MV3 | ArcFace | 58.723% | 55.834% | 77.365% | 130.245 MB | 3.054 ms |
| ResNet50 | MS1MV3 | ArcFace | 63.850% | 60.457% | 80.533% | 166.305 MB | 4.262 ms |
| ResNet100 | MS1MV3 | ArcFace | 69.091% | 66.864% | 84.312% | 248.590 MB | 7.031 ms |
| ResNet100 | Glint360K | ArcFace | 75.567% | 75.202% | 90.659% | 248.590 MB | 7.038 ms |

### Anti-spoofing Baselines

| Backbone | Input Size | FLOPs | APCER | BPCER | ACER |
|----------|------------|-------|--------|--------|-------|
| ResNet18 | 224×224 | 1.8G | 4.244% | 4.245% | 4.245% (Dev) |
| ResNet18 | 224×224 | 1.8G | 6.145% | 8.874% | 7.509% (Test) |

**Sources:** [challenges/iccv21-mfr/README.md:101-117](), [challenges/mfr/README.md:93-112](), [challenges/cvpr23-fas-wild/README.md:152-166]()

## Evaluation Server Architecture

### Hardware and Software Stack

The evaluation infrastructure runs on standardized hardware configurations:

```mermaid
graph TB
    subgraph "Evaluation Server Stack"
        HARDWARE["Hardware Layer<br/>Tesla V100 / RTX3090 GPU"]
        CUDA["CUDA Runtime<br/>CUDA 11.1, cuDNN 8.0.5"]
        ONNX_RT["ONNX Runtime<br/>onnxruntime-gpu==1.8"]
        EVAL_SERVICE["Evaluation Service<br/>Model Loading & Inference"]
    end
    
    subgraph "Model Processing Pipeline"
        MODEL_LOAD["Model Loading<br/>ONNX Model Validation"]
        BATCH_PROC["Batch Processing<br/>Test Image Inference"]
        FEATURE_EXTRACT["Feature Extraction<br/>512/1024-dim vectors"]
        SIMILARITY_CALC["Similarity Calculation<br/>Cosine Distance"]
    end
    
    subgraph "Result Management"
        SCORE_DB["Score Database<br/>Submission Results"]
        LEADERBOARD_SVC["Leaderboard Service<br/>Public/Private Rankings"]
        NOTIFICATION["Result Notification<br/>Email/Web Interface"]
    end
    
    HARDWARE --> CUDA
    CUDA --> ONNX_RT
    ONNX_RT --> EVAL_SERVICE
    
    EVAL_SERVICE --> MODEL_LOAD
    MODEL_LOAD --> BATCH_PROC
    BATCH_PROC --> FEATURE_EXTRACT
    FEATURE_EXTRACT --> SIMILARITY_CALC
    
    SIMILARITY_CALC --> SCORE_DB
    SCORE_DB --> LEADERBOARD_SVC
    LEADERBOARD_SVC --> NOTIFICATION
```

### Validation and Quality Assurance

The system includes automated validation to ensure submission quality:

- **Model Validation**: `onnx_helper.py` checks for valid ONNX format
- **Input Shape Validation**: Ensures `[*, 3, 112, 112]` RGB input
- **Weight Precision Check**: Prohibits float-16 weights
- **Size Constraints**: Enforces model size limits
- **Inference Time Monitoring**: Tracks execution performance

**Sources:** [challenges/iccv21-mfr/README.md:136-141](), [challenges/mfr/README.md:124-131](), [challenges/cvpr23-fas-wild/README.md:34-41]()

---

