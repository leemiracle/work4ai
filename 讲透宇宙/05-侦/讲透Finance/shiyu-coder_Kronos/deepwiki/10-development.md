<!-- source: DeepWiki mcp.deepwiki.com · repo shiyu-coder/Kronos · page 10 Development · fetched 2026-11-12 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [finetune_csv/data/HK_ali_09988_kline_5min_all.csv](finetune_csv/data/HK_ali_09988_kline_5min_all.csv)
- [requirements.txt](requirements.txt)

</details>



This page provides essential information for developers and contributors working with the Kronos codebase. It covers development environment setup, contribution workflows, testing procedures, and code organization principles for the foundation model for financial K-line sequences.

For detailed dependency information, see [Dependencies](#10.1). For project structure details, see [Project Structure](#10.2). For licensing information, see [License](#10.3).

## Development Environment Setup

### Prerequisites

Kronos requires Python 3.8+ with PyTorch 2.0.0 or higher. The complete dependency list is maintained in `requirements.txt`.

| Requirement | Version | Purpose |
|------------|---------|---------|
| `torch` | >=2.0.0 | Core neural network framework |
| `einops` | 0.8.1 | Tensor manipulation operations |
| `pandas` | 2.2.2 | Data processing and manipulation |
| `numpy` | (latest) | Numerical computations |
| `huggingface_hub` | 0.33.1 | Model loading and distribution |
| `safetensors` | 0.6.2 | Safe model serialization |
| `matplotlib` | 3.9.3 | Visualization |
| `tqdm` | 4.67.1 | Progress bars |

Sources: [requirements.txt:1-11]()

### Installation for Development

1. Clone the repository:
```bash
git clone https://github.com/shiyu-coder/Kronos.git
cd Kronos
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. For GPU support, ensure CUDA is properly configured with PyTorch.

Sources: [requirements.txt:1-11]()

## Development Workflow

The Kronos development workflow follows a modular approach where different components can be developed and tested independently. The system bridges "Natural Language Space" (high-level concepts) to "Code Entity Space" (specific classes and files).

### System Architecture Mapping

The following diagram maps high-level system concepts to specific code entities within the repository.

**Diagram: Concept to Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Concept_Tokenizer["Hierarchical Tokenizer"]
        Concept_Model["Transformer Foundation Model"]
        Concept_Predictor["Inference Engine"]
        Concept_Quantizer["Binary Spherical Quantization"]
    end

    subgraph "Code Entity Space"
        Entity_Tokenizer["KronosTokenizer<br/>kronos/tokenizer.py"]
        Entity_Model["Kronos<br/>kronos/model.py"]
        Entity_Predictor["KronosPredictor<br/>kronos/predictor.py"]
        Entity_Quantizer["BSQuantizer<br/>kronos/tokenizer.py"]
    end

    Concept_Tokenizer --> Entity_Tokenizer
    Concept_Model --> Entity_Model
    Concept_Predictor --> Entity_Predictor
    Concept_Quantizer --> Entity_Quantizer
```
Sources: [kronos/tokenizer.py:1-10](), [kronos/model.py:1-10](), [kronos/predictor.py:1-10]()

### Training and Fine-tuning Workflow

Developers working on model improvements interact with specific training scripts that utilize Distributed Data Parallel (DDP).

**Diagram: Training Pipeline Components**
```mermaid
graph LR
    subgraph "Data Input"
        CSV["CSV Data<br/>finetune_csv/data/"]
    end

    subgraph "Training Logic"
        TS["train_sequential.py"]
        TT["train_tokenizer.py"]
        TP["train_predictor.py"]
    end

    subgraph "Core Library"
        KL["kronos/"]
    end

    CSV --> TS
    TS --> TT
    TS --> TP
    TT --> KL
    TP --> KL
```
Sources: [finetune_csv/train_sequential.py:1-50](), [finetune_csv/data/HK_ali_09988_kline_5min_all.csv:1-5]()

## Code Organization Principles

- **Modular Design**: Core components like `KronosTokenizer` and `Kronos` are decoupled to allow independent scaling and optimization.
- **Reproducibility**: Training parameters and configurations are centralized in YAML files or script arguments.
- **Distributed Training**: The codebase includes built-in support for `torchrun` and DDP to handle large-scale financial datasets.
- **Clean Interfaces**: The `KronosPredictor` class provides a high-level API that abstracts away the complexity of hierarchical tokenization and auto-regressive sampling.

For details on the directory layout, see [Project Structure](#10.2).

## Testing and Validation

Contributors are expected to validate changes using the following methods:

1. **Regression Tests**: Verify that model outputs remain consistent with baseline versions.
2. **Inference Examples**: Run `prediction_example.py` to ensure the high-level `KronosPredictor` still functions correctly.
3. **Data Pipeline Checks**: Validate that new data formats are correctly handled by the preprocessing logic in the `finetune_csv` directory.

Sources: [finetune_csv/train_sequential.py:1-100]()

---

