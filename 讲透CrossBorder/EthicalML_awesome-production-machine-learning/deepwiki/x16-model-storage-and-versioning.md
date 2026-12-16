<!-- source: DeepWiki mcp.deepwiki.com · repo EthicalML/awesome-production-machine-learning · extra page Model Storage and Versioning · fetched 2026-11-17 -->

# Model Storage and Versioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents tools and techniques for storing machine learning models efficiently and managing their versions throughout the development lifecycle. This includes model serialization formats, compression techniques, and version control systems designed specifically for ML artifacts.

**Scope**: This page covers model storage formats (ONNX, PMML, Safetensors, GGML), compression/quantization libraries (AWQ, GPTQ, neural-compressor), and version control systems for models and datasets (DVC, lakeFS, MLflow Model Registry). For experiment tracking and metadata management, see [2.4.1](#2.4.1). For model serving infrastructure, see [2.5](#2.5).

## Overview

Model storage and versioning addresses two critical production challenges:

1. **Storage Efficiency**: Large models (especially LLMs) require optimized formats and compression to reduce disk space, memory usage, and transfer costs
2. **Version Control**: Models evolve through training iterations, requiring Git-like workflows for reproducibility and rollback capabilities

Unlike traditional code versioning, ML versioning must handle large binary artifacts (multi-GB model weights), track data dependencies, and maintain lineage between models, datasets, and training configurations.

**Sources**: [README.md:532-588]()

## Model Storage Formats

### Standard Interchange Formats

Production ML systems use standardized formats to enable model portability across frameworks and platforms:

| Format | Type | Primary Use Case | Framework Support |
|--------|------|------------------|-------------------|
| ONNX | Binary protobuf | Cross-framework inference | PyTorch, TensorFlow, scikit-learn |
| PMML | XML | Traditional ML models | scikit-learn, R, SAS |
| PFA | JSON | Portable analytics | Hadoop ecosystem |
| NNEF | Binary | Neural network exchange | Khronos standard |
| Safetensors | Binary tensors | Safe tensor storage | Hugging Face ecosystem |

**ONNX** (Open Neural Network Exchange) is the most widely adopted format for neural networks, supporting conversion from PyTorch, TensorFlow, and other frameworks to a common representation [README.md:585](). It enables deployment optimizations through runtime-specific execution engines.

**Safetensors** provides a security-focused alternative to pickle-based formats, preventing arbitrary code execution vulnerabilities while offering fast loading times [README.md:234](). It has become the standard in Hugging Face's model hub.

**PMML** (Predictive Model Markup Language) remains relevant for traditional ML algorithms (decision trees, regression) in enterprise environments [README.md:587]().

```mermaid
graph TB
    subgraph "Training Frameworks"
        PyTorch["PyTorch<br/>.pth, .pt"]
        TensorFlow["TensorFlow<br/>.pb, .h5"]
        ScikitLearn["scikit-learn<br/>.pkl"]
        JAX["JAX<br/>.msgpack"]
    end
    
    subgraph "Standard Formats"
        ONNX["ONNX<br/>github.com/onnx/onnx"]
        Safetensors["Safetensors<br/>github.com/huggingface/safetensors"]
        PMML["PMML<br/>dmg.org/pmml"]
        NNEF["NNEF<br/>khronos.org/nnef"]
    end
    
    subgraph "Optimized Formats"
        GGML["GGML<br/>github.com/ggml-org/ggml"]
        TensorRT["TensorRT<br/>Engine Format"]
        CoreML["CoreML<br/>.mlmodel"]
    end
    
    PyTorch --> ONNX
    TensorFlow --> ONNX
    PyTorch --> Safetensors
    ScikitLearn --> PMML
    PyTorch --> GGML
    
    ONNX --> TensorRT
    ONNX --> CoreML
    
    style ONNX fill:#f9f9f9
    style Safetensors fill:#f9f9f9
    style GGML fill:#f9f9f9
```

**Diagram: Model Format Conversion Pipeline**

**Sources**: [README.md:578-588]()

### CPU-Optimized Formats

**GGML** (GPT-Generated Model Language) enables efficient inference of large language models on CPUs with quantization support [README.md:582](). Used extensively by llama.cpp, it supports various quantization levels (Q4_0, Q5_1, Q8_0) trading accuracy for reduced memory footprint.

Key characteristics:
- Tensor layout optimized for CPU cache locality
- Built-in quantization to 4-bit, 5-bit, 8-bit precision
- Memory-mapped file support for models larger than RAM
- SIMD instruction support (AVX, AVX2, AVX512)

```mermaid
graph LR
    subgraph "GGML Quantization Levels"
        FP16["FP16<br/>Original Model<br/>~13GB for 7B params"]
        Q8["Q8_0<br/>8-bit quantization<br/>~7GB"]
        Q5["Q5_1<br/>5-bit quantization<br/>~4.5GB"]
        Q4["Q4_0<br/>4-bit quantization<br/>~3.5GB"]
    end
    
    FP16 -->|"neural-compressor<br/>AutoAWQ<br/>AutoGPTQ"| Q8
    Q8 --> Q5
    Q5 --> Q4
    
    Q4 -.->|"llama.cpp inference"| CPU["CPU Inference<br/>4GB RAM required"]
```

**Diagram: GGML Quantization Hierarchy**

**Sources**: [README.md:582](), [README.md:271]()

## Model Compression and Quantization

### Quantization Libraries

Quantization reduces model size by converting high-precision weights (FP32, FP16) to lower precision (INT8, INT4), critical for deployment on resource-constrained devices.

**AutoAWQ** (Activation-aware Weight Quantization) performs 4-bit quantization while maintaining accuracy through activation-aware calibration [README.md:579-581]():

```mermaid
graph TB
    subgraph "Quantization Pipeline"
        Model["Original Model<br/>FP16 weights"]
        Calibration["Calibration Dataset<br/>Representative inputs"]
        
        Model --> Analysis["Activation Analysis<br/>AutoAWQ algorithm"]
        Calibration --> Analysis
        
        Analysis --> Quantize["Weight Quantization<br/>FP16 → INT4"]
        Quantize --> Optimized["Quantized Model<br/>4x smaller, 2-4x faster"]
    end
    
    subgraph "Supported Backends"
        Optimized --> vLLM["vLLM serving"]
        Optimized --> TGI["text-generation-inference"]
        Optimized --> ExLlama["ExLlama engine"]
    end
```

**Diagram: AutoAWQ Quantization Workflow**

**AutoGPTQ** implements GPTQ (Generative Pre-trained Transformer Quantization) for post-training quantization [README.md:580]():
- Layer-wise quantization with minimal accuracy loss
- Support for various bit widths (2-bit to 8-bit)
- Integration with Transformers library

**Intel Neural Compressor** provides a comprehensive optimization toolkit supporting quantization, pruning, and distillation across frameworks [README.md:583]():
- Automatic accuracy-aware tuning
- Support for TensorFlow, PyTorch, ONNX
- Post-training and quantization-aware training

**Sources**: [README.md:579-583]()

### Quantization Comparison

| Tool | Algorithm | Bit Width | Calibration Required | Framework Support |
|------|-----------|-----------|---------------------|-------------------|
| AutoAWQ | AWQ | 4-bit | Yes | PyTorch, Transformers |
| AutoGPTQ | GPTQ | 2-8 bit | Yes | PyTorch, Transformers |
| neural-compressor | Multiple | 8-bit | Optional | TF, PyTorch, ONNX |
| Quanto | Dynamic | 2-8 bit | No | PyTorch |

**Sources**: [README.md:579-588]()

## Model Version Control Systems

### Data-Centric Versioning

**DVC** (Data Version Control) extends Git to handle large model files and datasets using content-addressable storage [README.md:537]():

```mermaid
graph TB
    subgraph "Git Repository"
        Code["Python code<br/>.py files"]
        Config["Config files<br/>.yaml, .json"]
        DVCFiles["DVC metafiles<br/>.dvc files"]
    end
    
    subgraph "DVC Remote Storage"
        Models["Model artifacts<br/>model.pkl<br/>weights.pth"]
        Data["Training data<br/>train.csv<br/>images/"]
        Metrics["Metrics<br/>metrics.json"]
    end
    
    Code -->|"git commit"| GitHistory["Git History"]
    DVCFiles -->|"dvc push"| Models
    DVCFiles -.->|"references"| Models
    DVCFiles -.->|"references"| Data
    
    Models -->|"dvc pull"| LocalCache["Local Cache<br/>.dvc/cache/"]
```

**Diagram: DVC Storage Architecture**

DVC workflow:
1. Track large files with `dvc add model.pkl` (creates `model.pkl.dvc`)
2. Commit `.dvc` pointer files to Git
3. Store actual artifacts in remote storage (S3, GCS, Azure Blob)
4. Team members retrieve models with `dvc pull`

**Sources**: [README.md:537]()

### Lake-Based Versioning

**lakeFS** provides Git-like operations on data lakes with atomic commits and branches [README.md:541]():

```mermaid
graph LR
    subgraph "lakeFS Repository"
        Main["main branch<br/>production models"]
        Experiment["experiment-v2 branch<br/>candidate models"]
        
        Main -->|"branch"| Experiment
        Experiment -->|"merge"| Main
    end
    
    subgraph "Object Storage"
        MainObjects["s3://bucket/models/<br/>model-v1.0.onnx<br/>metadata.json"]
        ExpObjects["s3://bucket/models/<br/>model-v2.0.onnx<br/>metadata.json"]
    end
    
    Main -.->|"zero-copy"| MainObjects
    Experiment -.->|"copy-on-write"| ExpObjects
```

**Diagram: lakeFS Branching Model**

Key features:
- **Atomic operations**: Commits are all-or-nothing
- **Zero-copy branching**: Branches don't duplicate data
- **Time travel**: Query historical states
- **Hooks**: Pre-commit validation, post-merge deployment

**Sources**: [README.md:541]()

### Experiment-Integrated Versioning

**MLflow Model Registry** provides centralized model storage with lifecycle management [README.md:542]():

```mermaid
stateDiagram-v2
    [*] --> None: Register model
    None --> Staging: Promote
    Staging --> Production: Validate & promote
    Staging --> Archived: Reject
    Production --> Archived: Retire
    Production --> Staging: Rollback
    Archived --> [*]
    
    note right of Staging
        Model: bert-classifier
        Version: 5
        Stage: Staging
        Tags: exp-123, acc-0.95
    end note
```

**Diagram: MLflow Model Registry Lifecycle**

MLflow tracks:
- Model versions (1, 2, 3...)
- Stages (None, Staging, Production, Archived)
- Metadata (creator, timestamp, tags)
- Lineage (training run, parameters, metrics)

API example workflow:
1. Log model: `mlflow.sklearn.log_model(model, "model")`
2. Register: `mlflow.register_model("runs:/run-id/model", "model-name")`
3. Transition: `client.transition_model_version_stage("model-name", 5, "Production")`

**Sources**: [README.md:542]()

## Integrated Storage and Versioning Solutions

### Model Hub Architecture

**HuggingFace Model Downloader** demonstrates the hub-based distribution pattern [README.md:538]():

```mermaid
graph TB
    subgraph "HuggingFace Hub"
        Repo["Model Repository<br/>organization/model-name"]
        LFS["Git LFS<br/>Large model files"]
        Meta["Metadata<br/>config.json<br/>README.md"]
    end
    
    subgraph "Local Download"
        Downloader["HuggingFaceModelDownloader<br/>github.com/bodaay/HuggingFaceModelDownloader"]
        Cache["~/.cache/huggingface/<br/>Multi-threaded download"]
        Verify["SHA256 Verification"]
    end
    
    Repo --> Downloader
    LFS --> Downloader
    Downloader --> Cache
    Cache --> Verify
    
    Verify -->|"success"| Local["Local model files<br/>pytorch_model.bin<br/>config.json"]
```

**Diagram: Model Hub Download Pipeline**

**Sources**: [README.md:538]()

### Container-Based Packaging

**KitOps** packages models, code, and dependencies into OCI-compliant artifacts [README.md:540]():

```mermaid
graph LR
    subgraph "ModelKit Components"
        Model["Model weights<br/>model.safetensors"]
        Code["Training code<br/>train.py"]
        Data["Sample data<br/>examples/"]
        Config["Kitfile<br/>dependencies, metadata"]
    end
    
    Model --> Kit["ModelKit<br/>OCI artifact"]
    Code --> Kit
    Data --> Kit
    Config --> Kit
    
    Kit -->|"kit push"| Registry["Container Registry<br/>Docker Hub, GHCR"]
    Registry -->|"kit pull"| Deploy["Deployment<br/>All components versioned"]
```

**Diagram: KitOps Packaging Structure**

Benefits:
- All artifacts versioned together (model + code + data)
- Standard OCI tooling (works with Docker registries)
- Reproducible environments
- Git-compatible versioning

**Sources**: [README.md:540]()

## Storage Optimization Techniques

### Deduplication and Compression

Model versioning systems employ various strategies to minimize storage costs:

| System | Technique | Description | Storage Savings |
|--------|-----------|-------------|-----------------|
| DVC | Content-addressable storage | Identical files stored once via hash | 40-60% for similar models |
| lakeFS | Copy-on-write | Unchanged objects shared between branches | 70-90% for branches |
| MLflow | Delta compression | Store only weight differences | 30-50% for fine-tuned models |
| Dolt | Row-level versioning | SQL database with Git semantics | Variable |

**Dolt** provides SQL database versioning with cell-level tracking [README.md:536]():
- `dolt commit`: Save database snapshot
- `dolt diff`: Compare versions at row level
- `dolt merge`: Three-way merge of database states

**Sources**: [README.md:536-542]()

### Format-Specific Optimizations

**Safetensors** format design enables efficient operations [README.md:234]():

```mermaid
graph LR
    subgraph "Safetensors File Structure"
        Header["Header<br/>JSON metadata<br/>Tensor shapes, dtypes"]
        Index["Tensor Index<br/>Byte offsets"]
        Data["Raw Tensor Data<br/>Aligned byte arrays"]
    end
    
    Header -->|"Parse first"| Index
    Index -->|"Memory map"| Data
    
    Data -.->|"Zero-copy load"| Memory["GPU/CPU Memory"]
```

**Diagram: Safetensors Memory-Mapped Loading**

Advantages:
- **Lazy loading**: Load only required tensors
- **Security**: No pickle deserialization
- **Speed**: Zero-copy memory mapping
- **Portability**: Framework-agnostic

**Sources**: [README.md:234]()

## Version Control Workflows

### Git-Based Model Workflow

Typical development workflow combining Git and DVC:

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Git as Git Repository
    participant DVC as DVC Remote
    participant CI as CI/CD Pipeline
    
    Dev->>Dev: Train model locally
    Dev->>DVC: dvc add model.pkl
    Dev->>Git: git add model.pkl.dvc
    Dev->>Git: git commit -m "Update model"
    Dev->>DVC: dvc push
    Dev->>Git: git push
    
    CI->>Git: git pull
    CI->>DVC: dvc pull
    CI->>CI: Run evaluation
    CI->>Git: Update metrics
```

**Diagram: Git + DVC Development Workflow**

**Sources**: [README.md:537]()

### Multi-Model Versioning

Production systems often require coordinated versioning of multiple models:

```mermaid
graph TB
    subgraph "Model Ensemble"
        V1["Ensemble v1.0<br/>Released: 2024-01-15"]
        V2["Ensemble v2.0<br/>Released: 2024-02-20"]
    end
    
    subgraph "Component Models - v1.0"
        Classifier1["BERT Classifier<br/>Version: 2.3"]
        Embedder1["Sentence Embedder<br/>Version: 1.8"]
        Reranker1["Cross-Encoder<br/>Version: 1.2"]
    end
    
    subgraph "Component Models - v2.0"
        Classifier2["BERT Classifier<br/>Version: 2.5"]
        Embedder2["Sentence Embedder<br/>Version: 1.8"]
        Reranker2["Cross-Encoder<br/>Version: 1.4"]
    end
    
    V1 --> Classifier1
    V1 --> Embedder1
    V1 --> Reranker1
    
    V2 --> Classifier2
    V2 --> Embedder2
    V2 --> Reranker2
    
    Embedder1 -.->|"Reused"| Embedder2
```

**Diagram: Multi-Model Version Dependencies**

Systems like **MLflow** and **Neptune** track these dependencies through experiment lineage [README.md:542-543]().

**Sources**: [README.md:542-543]()

## Integration with MLOps Pipeline

Model storage and versioning integrate at multiple pipeline stages:

```mermaid
graph TB
    subgraph "Training"
        Train["Model Training<br/>PyTorch, TF"]
        Checkpoint["Checkpoint<br/>.pth, .h5"]
    end
    
    subgraph "Storage & Versioning"
        Convert["Format Conversion<br/>ONNX, Safetensors"]
        Quantize["Quantization<br/>AutoAWQ, GPTQ"]
        Version["Version Control<br/>DVC, MLflow, lakeFS"]
    end
    
    subgraph "Registry"
        Registry["Model Registry<br/>Staging, Production"]
        Metadata["Metadata Store<br/>Lineage, metrics"]
    end
    
    subgraph "Deployment"
        Serve["Model Serving<br/>Triton, vLLM"]
        Monitor["Monitoring<br/>Performance, drift"]
    end
    
    Train --> Checkpoint
    Checkpoint --> Convert
    Convert --> Quantize
    Quantize --> Version
    Version --> Registry
    Registry --> Metadata
    Registry --> Serve
    Serve --> Monitor
    Monitor -.->|"Rollback"| Registry
```

**Diagram: Model Storage in MLOps Lifecycle**

**Sources**: [README.md:532-588]()

## Best Practices

### Format Selection

Choose storage format based on deployment target:

- **Cloud inference (GPU)**: ONNX for runtime optimization, Safetensors for security
- **Edge devices (CPU)**: GGML with quantization for resource constraints
- **Traditional ML**: PMML for enterprise Java/.NET environments
- **Cross-framework**: ONNX for maximum portability

### Versioning Strategy

Implement comprehensive versioning:

1. **Model weights**: Track via DVC or lakeFS
2. **Training code**: Standard Git versioning
3. **Hyperparameters**: Store in experiment tracking (MLflow, Neptune)
4. **Training data**: Version with DVC or lakeFS
5. **Environment**: Pin dependencies (requirements.txt, conda.yaml)

### Compression Guidelines

Apply quantization based on accuracy requirements:

- **Critical applications**: 8-bit quantization (minimal accuracy loss)
- **General inference**: 4-bit AWQ or GPTQ (good accuracy/size tradeoff)
- **Extreme optimization**: 4-bit + pruning (accept some accuracy loss)
- **Always validate**: Benchmark quantized models against test set

**Sources**: [README.md:578-588]()

## Tool Integration Matrix

Common tool combinations for different use cases:

| Use Case | Storage Format | Versioning | Compression | Registry |
|----------|---------------|------------|-------------|----------|
| Research iteration | PyTorch .pth | DVC + Git | None | MLflow |
| Production serving | ONNX | lakeFS | INT8 (TensorRT) | MLflow Registry |
| Edge deployment | GGML | Git | 4-bit AWQ | Custom S3 |
| Ensemble systems | Safetensors | Neptune | Selective | KitOps |
| Federated learning | PMML | Git | Model pruning | DVC |

**Sources**: [README.md:532-588]()

---

