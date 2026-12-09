<!-- source: DeepWiki mcp.deepwiki.com · repo eric-mitchell/mend · page 7 Data Management · fetched 2026-11-28 -->

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data_classes/fever.py](data_classes/fever.py)
- [data_classes/nq.py](data_classes/nq.py)

</details>



This document covers MEND's data management system, including dataset loading, preprocessing, batch generation, and the locality evaluation system used to prevent catastrophic forgetting during model editing. For information about configuring specific model parameters, see [Model Configuration](#6.2). For details about experiment types and their data requirements, see [Experiments](#5).

## Data Directory Structure and Setup

MEND expects data to be organized in the `mend/data/` directory structure. The data must be downloaded from Google Drive and extracted into the appropriate subdirectories.

```mermaid
graph TB
    subgraph "mend/data/ Directory Structure"
        A["mend/data/"] --> B["fever/"]
        A --> C["nq/"]
        A --> D["zsre/"]
        A --> E["wikitext/"]
        A --> F["openwebtext/"]
        
        B --> B1["train.jsonl"]
        B --> B2["validation.jsonl"]
        
        C --> C1["train.json"]
        C --> C2["validation.json"]
        
        D --> D1["zsre_mend_train.json"]
        D --> D2["zsre_mend_eval.json"]
        
        E --> E1["wikitext-103/"]
        F --> F1["webtext/"]
    end
    
    subgraph "Experiment Data Mapping"
        G["Text Generation (gen)"] --> E
        G --> F
        H["Fact Checking (fc)"] --> B
        I["Question Answering (qa)"] --> C
        I --> D
    end
```

**Data Directory Setup Process**
Sources: [README.md:18-23]()

## Dataset Classes and Loading

MEND implements specialized dataset classes for each experiment type, with common patterns for edit batch generation and locality evaluation.

### FEVER Dataset Class

The `BinaryAugmentedKILT` class handles FEVER fact-checking data with support for binary classification and conditional formatting.

```mermaid
graph LR
    subgraph "BinaryAugmentedKILT Class Structure"
        A["BinaryAugmentedKILT"] --> B["__init__()"]
        A --> C["__getitem__()"]
        A --> D["collate_fn()"]
        A --> E["edit_generator()"]
        
        B --> B1["tokenizer"]
        B --> B2["data_path"]
        B --> B3["config"]
        B --> B4["max_length"]
        
        C --> C1["label extraction"]
        C --> C2["rephrase selection"]
        C --> C3["cond_flip/cond_orig"]
        
        D --> D1["batch tokenization"]
        D --> D2["label manipulation"]
        D --> D3["flip_label logic"]
        
        E --> E1["EditBatchSampler"]
        E --> E2["edit_idxs/loc_idxs"]
        E --> E3["batch generation"]
    end
```

**Key Features:**
- **Binary Classification**: Converts FEVER labels to boolean values using `POSITIVE_CLASS = "SUPPORTS"` [data_classes/fever.py:9]()
- **Conditional Formatting**: Creates `cond_flip` and `cond_orig` strings for model conditioning [data_classes/fever.py:49-58]()
- **Rephrase Support**: Randomly selects from `filtered_rephrases` for generalization testing [data_classes/fever.py:42]()

Sources: [data_classes/fever.py:12-123]()

### Natural Questions Dataset Class

The `NQDataset` class provides a simpler interface for question-answering data with automatic generation capabilities.

```mermaid
graph TB
    subgraph "NQDataset Class Methods"
        A["NQDataset"] --> B["__init__()"]
        A --> C["__getitem__()"]
        A --> D["generate()"]
        
        B --> B1["questions"]
        B --> B2["answers"]
        B --> B3["tokenizer"]
        
        C --> C1["index modulo"]
        C --> C2["question/answer pair"]
        
        D --> D1["datasets.load_dataset()"]
        D --> D2["process() function"]
        D --> D3["extract() function"]
        D --> D4["train.json/validation.json"]
    end
    
    subgraph "Data Processing Pipeline"
        E["Raw Natural Questions"] --> F["process()"]
        F --> G["capitalize + question_mark"]
        G --> H["extract short answers"]
        H --> I["JSON output files"]
    end
```

**Data Generation Process:**
- **Text Processing**: Capitalizes first letter and adds question marks [data_classes/nq.py:24-30]()
- **Answer Extraction**: Selects shortest answers from annotations [data_classes/nq.py:34-36]()
- **File Output**: Generates separate train/validation JSON files [data_classes/nq.py:46-49]()

Sources: [data_classes/nq.py:4-57]()

## Locality Evaluation System

The locality evaluation system prevents catastrophic forgetting by using different datasets for edit training and locality assessment. This ensures that model edits don't degrade performance on unrelated tasks.

### Model-Specific Locality Configuration

```mermaid
graph TB
    subgraph "Locality Data Overrides"
        A["Model Configuration"] --> B["distilgpt2"]
        A --> C["bert-base"]
        A --> D["bart-base"]
        
        B --> B1["data.wiki_webtext=False"]
        B --> B2["Prevents WikiText in locality"]
        B --> B3["Uses OpenWebText only"]
        
        C --> C1["Standard configuration"]
        C --> C2["Uses Natural Questions"]
        
        D --> D1["data.zsre_nq=False"]
        D --> D2["Prevents zsRE in locality"]
        D --> D3["Uses alternative data"]
    end
    
    subgraph "Locality Evaluation Logic"
        E["Training Data"] --> F["Edit Examples"]
        G["Separate Dataset"] --> H["Locality Examples"]
        F --> I["Model Editing"]
        H --> J["Performance Assessment"]
        I --> K["Edited Model"]
        J --> L["Locality Score"]
    end
```

**Configuration Rationale:**
- **DistilGPT-2**: Fine-tuned on WikiText, so `wiki_webtext=False` prevents data leakage [README.md:41-43]()
- **BART-base**: Uses `zsre_nq=False` to avoid zsRE data in locality evaluation [README.md:43]()
- **Natural Questions vs zsRE**: Training uses Natural Questions for drawdown computation in QA experiments [README.md:39-40]()

Sources: [README.md:38-43]()

## Multi-Edit Batch Processing

MEND supports processing multiple edits simultaneously using a specialized batch sizing convention that separates edit examples from locality (drawdown) examples.

### Batch Size Convention

```mermaid
graph LR
    subgraph "Multi-Edit Batch Configuration"
        A["data.n_edits=5"] --> B["Number of edits"]
        C["batch_size=6"] --> D["Total batch size"]
        E["val_batch_size=6"] --> F["Validation batch size"]
        
        B --> G["5 edit examples"]
        D --> H["6 total examples"]
        G --> I["Apply model edits"]
        
        subgraph "Batch Composition"
            J["Batch[0:5]"] --> K["Edit Examples"]
            L["Batch[5]"] --> M["Drawdown Example"]
        end
        
        K --> N["Edit Loss Computation"]
        M --> O["Locality Loss Computation"]
        N --> P["Combined Training Loss"]
        O --> P
    end
```

**Batch Processing Logic:**
- **Edit Examples**: First `n_edits` examples used for model editing [README.md:48-51]()
- **Drawdown Example**: Remaining example(s) used for locality assessment [README.md:51]()
- **Loss Combination**: Edit and locality losses are combined during training

### EditBatchSampler Integration

The `EditBatchSampler` utility class coordinates the selection of edit and locality indices for batch generation.

```mermaid
graph TB
    subgraph "EditBatchSampler Workflow"
        A["EditBatchSampler"] --> B["sample()"]
        B --> C["edit_idxs"]
        B --> D["loc_idxs"]
        
        C --> E["Single edit example"]
        D --> F["Multiple locality examples"]
        
        E --> G["idxs = loc_idxs + edit_idxs"]
        F --> G
        
        G --> H["collate_fn()"]
        H --> I["edit_inner"]
        H --> J["edit_outer"]
        H --> K["loc"]
        H --> L["cond"]
    end
    
    subgraph "Batch Structure Output"
        M["edit_inner"] --> M1["Last batch element"]
        N["edit_outer"] --> N1["Rephrase or same as inner"]
        O["loc"] --> O1["All but last elements"]
        P["cond"] --> P1["Conditioning information"]
    end
```

**Sampling Strategy:**
- **Memorize Mode**: `config.single_batch` controls whether to use the same batch repeatedly [data_classes/fever.py:97]()
- **Index Selection**: `edit_idxs` contains exactly one element, `loc_idxs` contains the rest [data_classes/fever.py:100-101]()
- **Batch Assembly**: Locality examples come first, edit example comes last [data_classes/fever.py:101-102]()

Sources: [README.md:45-52](), [data_classes/fever.py:94-123]()

## Data Configuration Options

### Experiment-Specific Data Flags

| Flag | Purpose | Default | Models Affected |
|------|---------|---------|-----------------|
| `data.wiki_webtext` | Use WikiText for locality evaluation | `True` | distilgpt2, gpt2 variants |
| `data.zsre_nq` | Use zsRE for locality evaluation | `True` | BART, T5 variants |
| `data.rephrase` | Use rephrased inputs for edit evaluation | Varies | All models |
| `data.n_edits` | Number of simultaneous edits | `1` | All models |

### Tokenization and Length Limits

```mermaid
graph LR
    subgraph "Tokenization Pipeline"
        A["Raw Text"] --> B["tokenizer()"]
        B --> C["return_tensors='pt'"]
        B --> D["padding=True"]
        B --> E["max_length"]
        B --> F["truncation=True"]
        
        C --> G["PyTorch Tensors"]
        D --> H["Batch Padding"]
        E --> I["Length Truncation"]
        F --> I
        
        G --> J["input_ids"]
        G --> K["attention_mask"]
        H --> J
        H --> K
        I --> J
        I --> K
    end
```

**Tokenization Parameters:**
- **Max Length**: Configurable per dataset (e.g., `max_length=32` for FEVER) [data_classes/fever.py:18]()
- **Padding Strategy**: Always pad to maximum length in batch [data_classes/fever.py:82]()
- **Tensor Format**: PyTorch tensors for direct model input [data_classes/fever.py:79]()

Sources: [data_classes/fever.py:77-92]()

---

