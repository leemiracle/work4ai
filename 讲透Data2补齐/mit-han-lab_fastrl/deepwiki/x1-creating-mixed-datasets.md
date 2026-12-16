<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/fastrl · extra page Creating Mixed Datasets · fetched 2026-11-22 -->

# Creating Mixed Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eagle-train/README.md](eagle-train/README.md)
- [eagle-train/dataset/create_mixed_dataset.py](eagle-train/dataset/create_mixed_dataset.py)

</details>



## Purpose and Scope

This page documents the process of creating unified mixed datasets for Eagle model training using the `create_mixed_dataset.py` script. The script combines multiple conversational datasets (ShareGPT, UltraChat, and OpenThoughts2-1M) into a standardized format suitable for Eagle warm-up training.

This is **Step 1 (Optional)** in the Eagle training pipeline. If you prefer to use a pre-existing mixed dataset, you can download `eagle-mix` from HuggingFace instead of creating your own. For information about processing these datasets into training data with hidden states, see [Data Generation Pipeline](#4.1.2).

**Sources:** [eagle-train/README.md:17-30]()

## Overview

The mixed dataset creation process aggregates diverse conversational datasets and standardizes them into a unified format. This standardization is necessary because different dataset sources use different schema conventions for representing multi-turn conversations.

### Dataset Creation Workflow

```mermaid
graph TB
    subgraph "Input Datasets"
        A1["ShareGPT_V4.3<br/>conversations: [{from: 'human/gpt', value: text}]"]
        A2["UltraChat_200k<br/>messages: [{role: 'user/assistant', content: text}]"]
        A3["OpenThoughts2-1M<br/>conversations: [{from: 'user/assistant', value: text}]"]
    end
    
    subgraph "create_mixed_dataset.py"
        B1["load_dataset()"]
        B2["Sample OpenThoughts<br/>(250k samples)"]
        B3["Format Conversion<br/>to unified schema"]
        B4["concatenate_datasets()"]
        B5["shuffle(seed=42)"]
        B6["save_to_disk()"]
        
        A1 --> B1
        A2 --> B1
        A3 --> B1
        B1 --> B2
        B2 --> B3
        B3 --> B4
        B4 --> B5
        B5 --> B6
    end
    
    subgraph "Output"
        C["eagle-mix Dataset<br/>~/dataset/eagle-mix/<br/>conversations: [{from: 'user/assistant', value: text}]<br/>source: 'ShareGPT/UltraChat/OpenThoughts2'"]
    end
    
    B6 --> C
```

**Sources:** [eagle-train/dataset/create_mixed_dataset.py:1-136]()

## Input Dataset Sources

The script combines three publicly available conversational datasets, each with distinct characteristics:

| Dataset | Source File | Format | Expected Size | Characteristics |
|---------|------------|--------|---------------|-----------------|
| ShareGPT_V4.3 | `ShareGPT_V4.3_unfiltered_cleaned_split.json` | JSON | Variable | User-GPT conversations with `human`/`gpt` roles |
| UltraChat_200k | `ultrachat_200k/` directory | Parquet | ~200k samples | Multi-turn dialogues with `user`/`assistant` roles |
| OpenThoughts2-1M | `OpenThoughts2-1M/` directory | Parquet | 1M+ samples (sampled to 250k) | Extended reasoning conversations |

**Sources:** [eagle-train/dataset/create_mixed_dataset.py:9-26]()

### Dataset Loading

The script uses the HuggingFace `datasets` library to load each source:

```python
# ShareGPT: loaded from JSON file
sharegpt_dataset = datasets.load_dataset(
    "json", data_files="ShareGPT_V4.3_unfiltered_cleaned_split.json", split="train"
)

# UltraChat: loaded from parquet directory
ultrachat_dataset = datasets.load_dataset(
    "parquet", data_dir="ultrachat_200k", split="train_sft"
)

# OpenThoughts2-1M: loaded from parquet directory
openthoughts_dataset = datasets.load_dataset(
    "parquet", data_dir="OpenThoughts2-1M", split="train"
)
```

The OpenThoughts2-1M dataset is sampled down to 250,000 examples using a fixed random seed for reproducibility [eagle-train/dataset/create_mixed_dataset.py:29-34]().

**Sources:** [eagle-train/dataset/create_mixed_dataset.py:9-34]()

## Format Standardization Process

Each dataset uses different field names and role conventions for conversations. The script converts all datasets to a unified format with standardized field names.

### Unified Schema

```mermaid
graph LR
    subgraph "Unified Format"
        A["Dataset Entry"]
        B["conversations: List"]
        C["source: str"]
        D["Turn"]
        E["from: 'user' | 'assistant'"]
        F["value: str"]
        
        A --> B
        A --> C
        B --> D
        D --> E
        D --> F
    end
```

All datasets are converted to have:
- **`conversations`**: A list of conversation turns
- **`source`**: String indicating the dataset origin (`"ShareGPT"`, `"UltraChat"`, or `"OpenThoughts2"`)
- Each conversation turn contains:
  - **`from`**: Role identifier, standardized to `"user"` or `"assistant"`
  - **`value`**: The text content of the turn

**Sources:** [eagle-train/dataset/create_mixed_dataset.py:36-91]()

### Format Conversion Logic

```mermaid
graph TB
    subgraph "ShareGPT Conversion"
        SG1["conversations: [{from: 'human', value: text}]"]
        SG2["Map 'human' → 'user'<br/>Map 'gpt' → 'assistant'"]
        SG3["Add source: 'ShareGPT'"]
        SG1 --> SG2 --> SG3
    end
    
    subgraph "UltraChat Conversion"
        UC1["messages: [{role: 'user', content: text}]"]
        UC2["Rename 'messages' → 'conversations'<br/>Rename 'content' → 'value'<br/>Rename 'role' → 'from'"]
        UC3["Add source: 'UltraChat'"]
        UC1 --> UC2 --> UC3
    end
    
    subgraph "OpenThoughts Conversion"
        OT1["conversations: [{from: 'user', value: text}]"]
        OT2["Already in correct format<br/>No conversion needed"]
        OT3["Add source: 'OpenThoughts2'"]
        OT1 --> OT2 --> OT3
    end
    
    SG3 --> OUT["Dataset.from_list()"]
    UC3 --> OUT
    OT3 --> OUT
    OUT --> CONCAT["concatenate_datasets()"]
```

**Sources:** [eagle-train/dataset/create_mixed_dataset.py:39-81]()

### Implementation Details

The conversion process creates new Python lists containing the transformed data, then constructs HuggingFace `Dataset` objects:

**ShareGPT Conversion** [eagle-train/dataset/create_mixed_dataset.py:39-53]():
- Iterates through `conversations` field
- Maps `"human"` role to `"user"` and `"gpt"` role to `"assistant"`
- Preserves the `value` field unchanged
- Creates new `Dataset` from the converted list

**UltraChat Conversion** [eagle-train/dataset/create_mixed_dataset.py:55-67]():
- Iterates through `messages` field
- Renames `messages` → `conversations`, `content` → `value`, `role` → `from`
- Role values (`"user"`, `"assistant"`) are already in the target format
- Creates new `Dataset` from the converted list

**OpenThoughts2-1M Conversion** [eagle-train/dataset/create_mixed_dataset.py:69-81]():
- Already uses the target format (`conversations` with `from` and `value`)
- Only adds the `source` field
- Creates new `Dataset` from the converted list

**Sources:** [eagle-train/dataset/create_mixed_dataset.py:39-91]()

## Dataset Combination and Shuffling

After format standardization, the script combines all three datasets into a single unified dataset.

### Combination Process

```mermaid
graph LR
    A["sharegpt_dataset_new"] --> D["concatenate_datasets()"]
    B["ultrachat_dataset_new"] --> D
    C["openthoughts_dataset_new"] --> D
    D --> E["mixed_dataset"]
    E --> F["shuffle(seed=42)"]
    F --> G["Shuffled mixed_dataset"]
```

The `concatenate_datasets()` function from HuggingFace datasets library stacks the three datasets vertically [eagle-train/dataset/create_mixed_dataset.py:94-95](). The combined dataset is then shuffled with a fixed seed (`seed=42`) to ensure reproducibility across runs [eagle-train/dataset/create_mixed_dataset.py:100-101]().

**Sources:** [eagle-train/dataset/create_mixed_dataset.py:93-101]()

## Output Format and Statistics

The script saves the final `eagle-mix` dataset to disk and prints detailed statistics about the composition.

### Output Directory Structure

The dataset is saved using HuggingFace's `save_to_disk()` method to the directory `~/dataset/eagle-mix` [eagle-train/dataset/create_mixed_dataset.py:104-106](). This creates a directory structure containing:
- Dataset parquet files
- Dataset metadata
- Feature schema information

### Dataset Composition Statistics

The script generates statistics showing the contribution from each source [eagle-train/dataset/create_mixed_dataset.py:110-131]():

| Metric | Description |
|--------|-------------|
| Source counts | Number of samples from each dataset (ShareGPT, UltraChat, OpenThoughts2) |
| Percentages | Percentage contribution of each source to the total |
| Total size | Combined dataset size (typically ~250k+ samples) |
| Sample examples | Representative examples from each source showing the unified format |

### Example Output

```
Dataset composition:
ShareGPT: XXX,XXX samples (YY.Y%)
UltraChat: XXX,XXX samples (YY.Y%)
OpenThoughts2: 250,000 samples (YY.Y%)

Total: XXX,XXX samples
```

**Sources:** [eagle-train/dataset/create_mixed_dataset.py:110-131]()

## Usage Instructions

### Running the Script

To create a mixed dataset from source datasets:

```bash
python eagle-train/dataset/create_mixed_dataset.py
```

The script expects the following files/directories to be present in the current working directory:
- `ShareGPT_V4.3_unfiltered_cleaned_split.json`
- `ultrachat_200k/` (directory containing parquet files)
- `OpenThoughts2-1M/` (directory containing parquet files)

**Sources:** [eagle-train/README.md:21-23]()

### Using Pre-existing Datasets

Alternatively, download the pre-processed `eagle-mix` dataset from HuggingFace:

```bash
huggingface-cli download Qinghao/eagle-mix --repo-type dataset --local-dir /path/to/your/directory
```

This downloads a ready-to-use mixed dataset that has already been processed with the standardized format.

**Sources:** [eagle-train/README.md:26-30]()

## Key Configuration Parameters

The script uses several hardcoded configuration values that can be modified:

| Parameter | Value | Location | Purpose |
|-----------|-------|----------|---------|
| `target_openthoughts_size` | `250000` | [create_mixed_dataset.py:29]() | Maximum samples from OpenThoughts2-1M |
| `shuffle_seed` | `42` | [create_mixed_dataset.py:33,101]() | Random seed for reproducible shuffling |
| `output_dir` | `"~/dataset/eagle-mix"` | [create_mixed_dataset.py:104]() | Output directory for the mixed dataset |

To customize the mixing ratio or change dataset sources, modify the relevant sections in the `create_mixed_dataset()` function [eagle-train/dataset/create_mixed_dataset.py:6-135]().

**Sources:** [eagle-train/dataset/create_mixed_dataset.py:29-104]()

## Integration with Eagle Training Pipeline

The mixed dataset created by this script serves as the input for subsequent steps in the Eagle training pipeline:

```mermaid
graph LR
    A["create_mixed_dataset.py"] --> B["eagle-mix dataset"]
    B --> C["eagle_datagen.py<br/>(Step 3: Cache Hidden States)"]
    C --> D["eagle_trainer.py or<br/>eagle3_trainer.py<br/>(Step 4: Train)"]
    
    style A fill:#f9f9f9
    style B fill:#e1f5ff
```

After creating the mixed dataset, proceed to:
1. **(Eagle-3 Only)** Generate frequency mappings using `generate_freq.py` - see [Frequency Mapping for Eagle-3](#4.3.1)
2. **Cache hidden states** using `eagle_datagen.py` - see [Data Generation Pipeline](#4.1.2)
3. **Train the Eagle model** using `eagle_trainer.py` or `eagle3_trainer.py` - see [Eagle-2 Training](#4.2) or [Eagle-3 Training](#4.3)

**Sources:** [eagle-train/README.md:17-56]()

---

