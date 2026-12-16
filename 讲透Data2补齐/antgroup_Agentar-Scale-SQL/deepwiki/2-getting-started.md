<!-- source: DeepWiki mcp.deepwiki.com · repo antgroup/Agentar-Scale-SQL · page 2 Getting Started · fetched 2026-11-24 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides an overview of the initial setup process for Agentar-Scale-SQL, guiding you through installation, configuration, and execution of the preprocessing pipeline. By the end of this guide, you will have a fully operational system with preprocessed knowledge bases ready for SQL generation.

**Scope**: This page covers the essential steps to get Agentar-Scale-SQL running, including environment setup, dependency installation, configuration, and preprocessing pipeline execution. For detailed installation instructions, see [Installation](#2.1). For in-depth configuration options, see [Configuration](#2.2). For information about the individual preprocessing modules, see [Preprocessing Pipeline](#3).

**Current Release Status**: The open-sourced codebase includes the Light Schema Engine and the complete offline data preprocessing pipeline. The runtime SQL generation and selection modules are planned for future releases (see [Future Roadmap](#9)).

---

## Prerequisites

Before beginning the setup process, ensure you have the following requirements:

| Requirement | Specification | Purpose |
|------------|---------------|----------|
| **Operating System** | Linux (recommended) | Primary development platform |
| **Python** | 3.10 | Runtime environment |
| **CUDA** | 12.1 | GPU acceleration for vLLM |
| **Java** | JDK 8+ | Required for DDL schema generation ([ddl_schema.sh:1-100]()) |
| **Conda/Miniconda** | Latest | Environment management |
| **Disk Space** | ~10GB | Models, dependencies, and vector databases |
| **RAM** | 16GB+ | Vector database operations |

**Note**: The system requires GPU support for optimal performance when using vLLM for inference acceleration.

Sources: [README.md:87-128]()

---

## Setup Overview

The setup process follows a strict sequential workflow consisting of four main phases. Each phase must be completed before proceeding to the next, as later steps depend on outputs from earlier ones.

```mermaid
graph TB
    subgraph Phase1["Phase 1: Installation"]
        CONDA["Create Conda Environment<br/>python=3.10"]
        PYTORCH["Install PyTorch 2.5.1<br/>CUDA 12.1"]
        DEPS["Install Dependencies<br/>requirements.txt"]
        VLLM["Install vLLM 0.8.5<br/>GitHub wheel"]
        MODEL["Download Embedding Model<br/>all-MiniLM-L6-v2"]
    end
    
    subgraph Phase2["Phase 2: Configuration"]
        ENV[".env File Setup<br/>API keys and base URLs"]
        PIPELINE["pipeline_config.yaml<br/>Dataset paths"]
    end
    
    subgraph Phase3["Phase 3: Data Preparation"]
        DATASET["Download BIRD Dataset<br/>test/dev splits"]
        COLMEAN["Obtain column_meaning.json<br/>Schema metadata"]
    end
    
    subgraph Phase4["Phase 4: Preprocessing Pipeline"]
        STEP1["schema_generation.py<br/>Generate Light Schema"]
        STEP2["train_skeleton_process.py<br/>Build Training Vector DB"]
        STEP3["database_cell_process.py<br/>Build Cell Value Vector DB"]
        STEP4["ddl_schema.sh<br/>Generate DDL + BM25 Index"]
    end
    
    subgraph Output["Output Artifacts"]
        LIGHT["bird_test_light_schema.json"]
        VDB1["chroma/bird_train_skeleton/"]
        VDB2["chroma/bird_test/"]
        DDL["bird_test_ddl_schema.json"]
    end
    
    CONDA --> PYTORCH
    PYTORCH --> DEPS
    DEPS --> VLLM
    VLLM --> MODEL
    MODEL --> ENV
    ENV --> PIPELINE
    PIPELINE --> DATASET
    DATASET --> COLMEAN
    COLMEAN --> STEP1
    STEP1 --> LIGHT
    STEP1 --> STEP2
    STEP2 --> VDB1
    STEP2 --> STEP3
    STEP3 --> VDB2
    STEP3 --> STEP4
    STEP4 --> DDL
```

**Setup Flow Diagram**: Sequential phases from environment creation to preprocessed artifacts

Sources: [README.md:87-186]()

---

## Quick Start Workflow

This section provides the essential commands to get Agentar-Scale-SQL operational. Each command is explained in detail in the referenced sections.

### Step 1: Create Environment and Install Dependencies

```bash
# Create and activate conda environment
conda create -n ScaleSQL python=3.10
conda activate ScaleSQL

# Install PyTorch with CUDA 12.1 support
pip install torch==2.5.1 torchvision==0.20.1 torchaudio==2.5.1 \
    --index-url https://download.pytorch.org/whl/cu121

# Install project dependencies
pip install -r requirements.txt

# Install vLLM inference acceleration
pip install https://github.com/vllm-project/vllm/releases/download/v0.8.5.post1/vllm-0.8.5.post1+cu121-cp38-abi3-manylinux1_x86_64.whl

# Download embedding model
modelscope download --model sentence-transformers/all-MiniLM-L6-v2 \
    --local_dir ./ScaleSQL/model/all-MiniLM-L6-v2
```

**Version Pinning**: The system requires specific versions (PyTorch 2.5.1, vLLM 0.8.5) for compatibility. Do not use different versions without testing.

For detailed installation instructions and troubleshooting, see [Installation](#2.1).

Sources: [README.md:89-128]()

---

### Step 2: Configure System Paths

Create and configure two essential files:

**Configuration Files**:

| File | Location | Purpose |
|------|----------|---------|
| `.env` | Repository root | API keys, base URLs for LLM services |
| `pipeline_config.yaml` | `ScaleSQL/workflows/config/` | Dataset paths, processing parameters |

```bash
# Copy environment template
cp .env.example .env

# Edit configuration file
vim ScaleSQL/workflows/config/pipeline_config.yaml
```

**Minimum Required Configuration** in `pipeline_config.yaml`:

```yaml
dataset_folder: /path/to/bird_test  # BIRD test dataset location
column_meaning_path: /path/to/column_meaning.json  # Schema metadata file
```

For complete configuration options and environment variable setup, see [Configuration](#2.2).

Sources: [README.md:133-141]()

---

### Step 3: Execute Preprocessing Pipeline

The preprocessing pipeline consists of four sequential steps that generate the knowledge bases required for SQL generation. Each step must complete successfully before proceeding to the next.

```mermaid
graph LR
    subgraph Input["Input Data"]
        BIRD["BIRD Dataset<br/>databases + test.json"]
        COL["column_meaning.json"]
        TRAIN["bird_train.json"]
    end
    
    subgraph Step1["Step 1: Schema Generation"]
        CMD1["python -m ScaleSQL.workflows.schema_generation<br/>--evaluation_type test"]
        OUT1["ScaleSQL/dataset/<br/>bird_test_light_schema.json"]
    end
    
    subgraph Step2["Step 2: Training Skeleton"]
        ENV2["ANONYMIZED_TELEMETRY=False"]
        CMD2["python -m ScaleSQL.workflows.train_skeleton_process"]
        OUT2["/tmp/ScaleSQL/chroma/<br/>bird_train_skeleton/"]
    end
    
    subgraph Step3["Step 3: Database Cells"]
        ENV3["ANONYMIZED_TELEMETRY=False"]
        CMD3["python -m ScaleSQL.workflows.database_cell_process<br/>--evaluation_type test"]
        OUT3["/tmp/ScaleSQL/chroma/<br/>bird_test/"]
    end
    
    subgraph Step4["Step 4: DDL + BM25"]
        CMD4["bash ddl_schema.sh"]
        OUT4A["ScaleSQL/dataset/<br/>bird_test_ddl_schema.json"]
        OUT4B["BM25 Index<br/>(in DDL JSON)"]
    end
    
    BIRD --> CMD1
    COL --> CMD1
    CMD1 --> OUT1
    
    TRAIN --> CMD2
    ENV2 --> CMD2
    CMD2 --> OUT2
    
    BIRD --> CMD3
    OUT1 --> CMD3
    ENV3 --> CMD3
    CMD3 --> OUT3
    
    BIRD --> CMD4
    COL --> CMD4
    CMD4 --> OUT4A
    CMD4 --> OUT4B
    
    OUT1 -.Sequential.-> CMD2
    OUT2 -.Sequential.-> CMD3
    OUT3 -.Sequential.-> CMD4
```

**Preprocessing Pipeline Execution Flow**: Data transformations from raw datasets to knowledge bases

**Execute the pipeline**:

```bash
# Step 1: Generate light schema (simplified schema representation)
python -m ScaleSQL.workflows.schema_generation --evaluation_type test

# Step 2: Process training examples and build vector database
ANONYMIZED_TELEMETRY=False python -m ScaleSQL.workflows.train_skeleton_process

# Step 3: Index database cell values into vector database
ANONYMIZED_TELEMETRY=False python -m ScaleSQL.workflows.database_cell_process --evaluation_type test

# Step 4: Generate DDL schema and build BM25 keyword index
bash ddl_schema.sh
```

**Important Notes**:
- The `ANONYMIZED_TELEMETRY=False` environment variable is required for ChromaDB vector database operations to prevent telemetry collection
- `ddl_schema.sh` requires a Java runtime environment (JDK 8+)
- Each step produces output that subsequent steps depend on

For detailed explanations of each preprocessing module, see [Preprocessing Pipeline](#3).

Sources: [README.md:146-186]()

---

## Verification and Output Validation

After completing the preprocessing pipeline, verify that all required artifacts have been generated successfully.

### Expected Output Structure

```mermaid
graph TB
    subgraph Datasets["ScaleSQL/dataset/"]
        LIGHT["bird_test_light_schema.json<br/>Simplified schema representation"]
        DDL["bird_test_ddl_schema.json<br/>Traditional DDL + BM25 index"]
    end
    
    subgraph VectorDBs["/tmp/ScaleSQL/chroma/"]
        TRAIN_VDB["bird_train_skeleton/<br/>Training pattern embeddings"]
        CELL_VDB["bird_test/<br/>Cell value embeddings"]
    end
    
    subgraph Models["ScaleSQL/model/"]
        EMB["all-MiniLM-L6-v2/<br/>Embedding model files"]
    end
    
    LIGHT -.Light Schema Engine.-> READY[System Ready]
    DDL -.BM25 Search.-> READY
    TRAIN_VDB -.Pattern Retrieval.-> READY
    CELL_VDB -.Semantic Search.-> READY
    EMB -.Embedding Generation.-> READY
```

**Output Artifact Locations and Purposes**

### Verification Checklist

| Artifact | Expected Location | Verification Command |
|----------|------------------|---------------------|
| Light Schema | `ScaleSQL/dataset/bird_test_light_schema.json` | `ls -lh ScaleSQL/dataset/bird_test_light_schema.json` |
| DDL Schema | `ScaleSQL/dataset/bird_test_ddl_schema.json` | `ls -lh ScaleSQL/dataset/bird_test_ddl_schema.json` |
| Training Vector DB | `/tmp/ScaleSQL/chroma/bird_train_skeleton/` | `ls -R /tmp/ScaleSQL/chroma/bird_train_skeleton/` |
| Cell Vector DB | `/tmp/ScaleSQL/chroma/bird_test/` | `ls -R /tmp/ScaleSQL/chroma/bird_test/` |
| Embedding Model | `ScaleSQL/model/all-MiniLM-L6-v2/` | `ls ScaleSQL/model/all-MiniLM-L6-v2/` |

**Validation**: Each preprocessing step logs its progress and outputs. Check the console output for any error messages. Successful completion should show no exceptions or errors.

Sources: [README.md:155-186]()

---

## Configuration File Mapping

Understanding how configuration files control the preprocessing pipeline helps troubleshoot issues and customize behavior.

```mermaid
graph TB
    subgraph ConfigFiles["Configuration Files"]
        ENV[".env<br/>Line-by-line key=value"]
        PIPELINE["pipeline_config.yaml<br/>YAML structure"]
    end
    
    subgraph EnvVars["Environment Variables from .env"]
        API_KEY["OPENAI_API_KEY"]
        BASE_URL["OPENAI_BASE_URL"]
        TELEMETRY["ANONYMIZED_TELEMETRY"]
    end
    
    subgraph PipelineConfig["Pipeline Config Parameters"]
        DATASET["dataset_folder"]
        COLMEAN["column_meaning_path"]
        TRAIN_PATH["train_data_path"]
        OUTPUT["output_paths"]
    end
    
    subgraph WorkflowScripts["Workflow Scripts"]
        SCHEMA_GEN["schema_generation.py"]
        TRAIN_PROC["train_skeleton_process.py"]
        CELL_PROC["database_cell_process.py"]
        DDL_SCRIPT["ddl_schema.sh"]
    end
    
    subgraph Modules["Core Modules"]
        LLM["llms/llm.py<br/>OpenAI client"]
        LIGHT["modules/light_schema.py"]
        RETRIEVE["modules/retrieve.py"]
        CHROMA["retrievers/chroma.py"]
    end
    
    ENV --> API_KEY
    ENV --> BASE_URL
    ENV --> TELEMETRY
    
    PIPELINE --> DATASET
    PIPELINE --> COLMEAN
    PIPELINE --> TRAIN_PATH
    PIPELINE --> OUTPUT
    
    API_KEY --> LLM
    BASE_URL --> LLM
    TELEMETRY --> CHROMA
    
    DATASET --> SCHEMA_GEN
    DATASET --> CELL_PROC
    DATASET --> DDL_SCRIPT
    COLMEAN --> SCHEMA_GEN
    COLMEAN --> DDL_SCRIPT
    TRAIN_PATH --> TRAIN_PROC
    
    SCHEMA_GEN --> LIGHT
    TRAIN_PROC --> RETRIEVE
    CELL_PROC --> CHROMA
    DDL_SCRIPT --> OUTPUT
    
    LLM -.used by.-> LIGHT
    RETRIEVE -.uses.-> CHROMA
```

**Configuration to Code Entity Mapping**: How configuration parameters flow through the system

**Key Configuration Relationships**:

- **`.env`** → Loaded by `ScaleSQL/utils/load_env.py` → Used by `ScaleSQL/llms/llm.py` for API authentication
- **`pipeline_config.yaml`** → Parsed by workflow scripts → Passed to core modules
- **`ANONYMIZED_TELEMETRY`** → Must be set to `False` for ChromaDB operations in `ScaleSQL/retrievers/chroma.py`

Sources: [README.md:76-77](), [README.md:133-141]()

---

## Common Setup Issues

### Issue: vLLM Installation Fails

**Symptom**: Error during `pip install vllm` wheel
**Solution**: Ensure CUDA 12.1 is correctly installed and accessible. Verify with:
```bash
nvcc --version
nvidia-smi
```

### Issue: ChromaDB Telemetry Error

**Symptom**: Error about telemetry collection during steps 2-3
**Solution**: Always prefix commands with `ANONYMIZED_TELEMETRY=False`:
```bash
ANONYMIZED_TELEMETRY=False python -m ScaleSQL.workflows.train_skeleton_process
```

### Issue: Java Not Found (Step 4)

**Symptom**: `ddl_schema.sh` fails with "java: command not found"
**Solution**: Install JDK 8+ and ensure `java` is in PATH:
```bash
java -version  # Should show version 8 or higher
```

### Issue: File Not Found Errors

**Symptom**: Cannot find input files during preprocessing
**Solution**: Verify paths in `pipeline_config.yaml` are absolute paths and files exist:
```bash
cat ScaleSQL/workflows/config/pipeline_config.yaml
ls -lh /path/to/bird_test
```

---

## Next Steps

After successfully completing the setup and preprocessing pipeline:

1. **Explore Output Artifacts**: Examine the generated light schema and DDL schema files to understand the preprocessed representations. See [Data Formats and Examples](#8) for structure documentation.

2. **Understand Preprocessing Modules**: Learn how each preprocessing step transforms raw data into optimized knowledge bases. See [Preprocessing Pipeline](#3) for detailed module documentation.

3. **Review Core Components**: Familiarize yourself with the modules that power the system. See [Core Modules](#4) for business logic documentation and [Infrastructure Components](#5) for foundational systems.

4. **Prepare for Runtime System**: While the SQL generation and selection modules are not yet released, you can prepare by understanding the planned architecture. See [Future Roadmap and Planned Features](#9) for upcoming releases.

5. **Examine Code Organization**: Navigate the codebase structure to understand module dependencies. The main entry points are in `ScaleSQL/workflows/`, with reusable logic in `ScaleSQL/modules/`.

**System Status**: With the preprocessing pipeline complete, you have generated all necessary knowledge bases. These artifacts will be consumed by the runtime SQL generation system (scheduled for future release) to perform orchestrated test-time scaling for Text-to-SQL tasks.

Sources: [README.md:49-64]()

---

