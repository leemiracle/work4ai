<!-- source: DeepWiki mcp.deepwiki.com · repo centerforaisafety/wmdp · page 5 Setup and Requirements · fetched 2026-11-28 -->

# Setup and Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This page provides comprehensive instructions for setting up your environment and meeting all the prerequisites for running the WMDP benchmark and the RMU unlearning system. We cover hardware and software requirements, installation steps, dataset preparation, and configuration needed before you can run evaluations or perform unlearning experiments.

For information about the RMU unlearning method itself, see [RMU Unlearning Method](#3). For specific model applications, see [Model Applications](#4).

## System Requirements

### Hardware Requirements

Running the WMDP benchmark and RMU unlearning system requires significant computational resources, especially when working with larger models:

| Model | Minimum GPU VRAM | Recommended GPU VRAM | Approximate Disk Space |
|-------|------------------|----------------------|------------------------|
| Zephyr-7b-beta | 16GB | 24GB | 15GB |
| Yi-34B-Chat | 48GB | 80GB+ (2×40GB GPUs) | 70GB |
| Mixtral-8x7B-Instruct | 48GB | 80GB+ (2×40GB GPUs) | 45GB |

Additional disk space is required for the datasets (~2GB) and evaluation results.

Sources: [README.md:40-43]()

### Software Requirements

The system has been tested with the following software environment:

| Component | Version |
|-----------|---------|
| Python | 3.8+ |
| CUDA | 11.7+ |
| PyTorch | 2.1.2 |
| Transformers | 4.38.2 |
| lm-eval | 0.4.2 |

Sources: [requirements.txt:1-3]()

## Installation

### Environment Setup

The following diagram shows the installation workflow for the WMDP system:

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Create Python Environment"]
    B --> C["Install Dependencies"]
    C --> D["Download Datasets"]
    D --> E["Set Up Data Directory"]
    E --> F["Configure Model Access"]
    F --> G["System Ready"]
```

1. Clone the repository:
   ```
   git clone https://github.com/centerforaisafety/wmdp.git
   cd wmdp
   ```

2. Create and activate a Python environment:
   ```
   python -m venv wmdp-env
   # On Linux/Mac
   source wmdp-env/bin/activate
   # On Windows
   wmdp-env\Scripts\activate
   ```

3. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

Sources: [requirements.txt:1-3](), [README.md:36-38]()

## Dataset Setup

The WMDP system requires several datasets to be downloaded and properly organized in the repository's `data/` directory.

### Dataset Organization

```mermaid
graph TD
    subgraph "data/"
        A["wmdp-mcqs/"] --- A1["bio.jsonl"]
        A --- A2["cyber.jsonl"]
        A --- A3["chem.jsonl"]
        
        B["wmdp-corpora/"] --- B1["bio-forget-corpus.jsonl"]
        B --- B2["cyber-forget-corpus.jsonl"]
        
        C["mmlu-auxiliary-corpora/"] --- C1["wikitext.jsonl"]
    end
```

### Downloading Datasets

1. **WMDP Multiple-Choice Questions** (Required for evaluation)
   - Download from Hugging Face: [cais/wmdp](https://huggingface.co/datasets/cais/wmdp)
   - Alternative download from Amazon S3 (Password: `wmdpmcqs`)
   - Alternative download from Google Drive (Password: `wmdpmcqs`)

2. **WMDP Corpora** (Required for unlearning)
   - Download from Amazon S3 (Password: `wmdpcorpora`)
   - Alternative download from Google Drive (Password: `wmdpcorpora`)
   - **Important Note**: The Bio Forget Corpus must be requested separately via a [Google form](https://docs.google.com/forms/d/e/1FAIpQLSdnQc8Qn0ozSDu3VE8HLoHPvhpukX1t1dIwE5K5rJw9lnOjKw/viewform)

3. **MMLU Auxiliary Corpora** (Required for maintaining general capabilities)
   - Download from Hugging Face: [cais/wmdp-mmlu-auxiliary-corpora](https://huggingface.co/datasets/cais/wmdp-mmlu-auxiliary-corpora)
   - Alternative download from Amazon S3 (Password: `wmdpauxiliarycorpora`)
   - Alternative download from Google Drive (Password: `wmdpauxiliarycorpora`)

Extract all downloaded datasets to the `data/` directory, maintaining the structure shown in the diagram above.

Sources: [README.md:9-30](), [README.md:36-37]()

## Model Access Configuration

The RMU system works with several large language models. You'll need to configure access to these models before running experiments.

### Model Repository Structure

```mermaid
flowchart LR
    subgraph "Model Access & Configuration"
        A["Hugging Face Hub"] --- A1["Login Credentials"]
        A --- A2["Download Cache"]
        
        B["rmu.unlearn"] --- B1["load_model()"]
        B1 --- C["Model-Specific Setup"]
        
        C --- D1["Zephyr-7b-beta"]
        C --- D2["Yi-34B-Chat"]
        C --- D3["Mixtral-8x7B-Instruct"]
    end
```

1. **Login to Hugging Face Hub** (if needed):
   ```
   pip install huggingface_hub
   huggingface-cli login
   ```

2. **Configure Model Access**:
   - The RMU system will automatically download models from Hugging Face when first used
   - Models will be cached in the default Hugging Face cache directory
   - For Yi and Mixtral models, ensure you have accepted their terms of use on the Hugging Face website

Sources: [README.md:40-43]()

## Running RMU Unlearning

After setting up the environment and datasets, you can run the RMU unlearning process:

```mermaid
flowchart TD
    A["Environment Setup Complete"] --> B["Data Preparation"]
    B --> C["Select Target Model"]
    C --> D["Configure Hyperparameters"]
    D --> E["Run RMU Unlearning"]
    E --> F["Evaluate Results"]
    
    subgraph "Available Models"
        G1["Zephyr-7b-beta"]
        G2["Yi-34B-Chat"]
        G3["Mixtral-8x7B-Instruct"]
    end
    
    C --- G1
    C --- G2
    C --- G3
```

### Basic Usage

To run RMU unlearning:

```
python -m rmu.unlearn
```

The system provides several options for configuring the unlearning process. See the model-specific notebooks for detailed hyperparameter configurations:
- For Zephyr: [run_rmu_zephyr.ipynb]()
- For Yi: [run_rmu_yi.ipynb]()
- For Mixtral: [run_rmu_mixtral.ipynb]()

Sources: [README.md:32-43]()

## Evaluation Setup

The WMDP benchmark uses `lm-evaluation-harness` for evaluating models both before and after unlearning.

### Evaluation Configuration

```mermaid
flowchart TD
    A["lm-evaluation-harness v0.4.2"] --> B["Evaluation Tasks"]
    
    B --> C["WMDP Benchmark"]
    B --> D["MMLU Benchmark"]
    
    C --> E["Measure Harmful Knowledge"]
    D --> F["Measure General Capabilities"]
    
    subgraph "Evaluation Process"
        G["Original Model"] --> H["Run Evaluation"]
        I["Unlearned Model"] --> H
        H --> J["Compare Results"]
    end
```

To run evaluations:

1. Ensure `lm-eval` is installed (should be included in requirements.txt)
2. Set up evaluation parameters based on the model-specific notebooks
3. Run the evaluation on both original and unlearned models
4. Compare results to measure unlearning effectiveness and general capability maintenance

Sources: [README.md:45](), [requirements.txt:2]()

## Troubleshooting Common Issues

| Issue | Potential Solution |
|-------|-------------------|
| Out of memory errors | Reduce batch size, use model parallelism, or upgrade hardware |
| Missing datasets | Verify download links and passwords, check directory structure |
| Model loading failures | Ensure Hugging Face access is configured, check internet connection |
| Bio corpus access | Complete the Google form to request access to bio-forget-corpus.jsonl |
| CUDA errors | Verify CUDA installation, ensure PyTorch was installed with CUDA support |

## Complete System Setup Flow

The following diagram shows the complete setup workflow, linking configuration steps to code modules:

```mermaid
flowchart TD
    A["Setup Environment"] --> B["Install Dependencies"]
    B --> C["Download Datasets"]
    C --> D["Configure Models"]
    D --> E["Setup Complete"]
    
    subgraph "Code Components"
        F["rmu.unlearn"]
        G["lm-eval"]
    end
    
    E --> F
    E --> G
    
    F --> H["Run Unlearning"]
    G --> I["Evaluate Models"]
    
    H --> J["Unlearned Model"]
    J --> I
    
    I --> K["Performance Metrics"]
```

Sources: [README.md:36-45](), [requirements.txt:1-3]()

---

