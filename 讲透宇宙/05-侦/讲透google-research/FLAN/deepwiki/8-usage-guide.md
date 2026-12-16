<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/FLAN · page 8 Usage Guide · fetched 2026-11-24 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flan/v2/README.md](flan/v2/README.md)
- [flan/v2/run_example.py](flan/v2/run_example.py)
- [flan/v2/setup.sh](flan/v2/setup.sh)

</details>



This document provides comprehensive instructions on how to use the FLAN (Finetuned Language Net) collection for instruction tuning of language models. It covers setup procedures, how to use the provided mixtures, and techniques to create custom mixtures for specific use cases. For information about the overall architecture of FLAN v2, see [FLAN v2 Architecture](#2).

## 8.1 Setup and Installation

Setting up the FLAN repository requires installing the necessary dependencies and unzipping the Natural Instructions v2 (NIv2) exemplar data used for few-shot learning.

### Requirements and Initial Setup

```bash
# Install required packages
bash setup.sh
```

The setup script performs the following key operations:
1. Upgrades pip
2. Installs dependencies listed in `requirements.txt`
3. Extracts the NIv2 exemplar data files needed for few-shot learning

Sources: [flan/v2/setup.sh:1-13]()

### File Structure Overview

```mermaid
flowchart TD
    subgraph "FLAN Repository"
        root["FLAN Root"]
        v2["flan/v2/"]
        mixtures["mixtures.py"]
        run["run_example.py"]
        setup["setup.sh"]
        niv2["niv2_few_shot_data/"]
        exemplars["niv2_exemplars.jsonl-*"]
    end
    
    root --> v2
    v2 --> mixtures
    v2 --> run
    v2 --> setup
    v2 --> niv2
    niv2 --> exemplars
```

Sources: [flan/v2/README.md:1-48](), [flan/v2/setup.sh:1-13]()

## 8.2 Example Usage

FLAN provides pre-defined mixtures that can be used for instruction tuning. These mixtures combine different datasets in specific proportions, with various template styles.

### Available Mixtures

The FLAN Collection consists of several sub-mixtures, each representing different types of tasks and instruction formats:

| Submixture | Description | Content |
|------------|-------------|---------|
| `flan2021_submix` | Original FLAN datasets | Various NLP tasks from Flan 2021 |
| `t0_submix` | P3 datasets | Tasks from P3 excluding Flan 2021 |
| `niv2_submix` | Super-Natural Instructions | Diverse task instructions |
| `cot_submix` | Chain-of-Thought datasets | Reasoning-focused datasets |
| `dialog_submix` | Dialog datasets | Conversational tasks |

Each submixture is available in different template variations:
- `zsopt`: Zero-shot prompts with answer options included
- `fsopt`: Few-shot prompts with answer options included
- `zsnoopt`: Zero-shot prompts without answer options
- `fsnoopt`: Few-shot prompts without answer options

Sources: [flan/v2/README.md:7-18](), [flan/v2/run_example.py:16-73]()

### Using Predefined Mixtures

Here's how to use the predefined mixtures in your code:

```python
import seqio
import flan.v2.mixtures

# Example 1: Using just the chain-of-thought zero-shot data
cot_zs_mixture = seqio.get_mixture_or_task('cot_zsopt')

# Example 2: Using all chain-of-thought templates together
cot_mixture = seqio.get_mixture_or_task('cot_submix')

# Example 3: Using the full Flan Collection
flan_collection = seqio.get_mixture_or_task('flan2022_submix')
```

The mixtures can be used to retrieve datasets for model training or evaluation:

```python
# Configure sequence lengths for inputs and targets
dataset = selected_mixture.get_dataset(
    sequence_length={"inputs": 2056, "targets": 512},
    num_epochs=1,
    shuffle=True,
    copy_pretokenized=True,
    # Track metadata for each example
    passthrough_features=["_template_idx", "_task_source", "_task_name", 
                         "_template", "_template_type"]
)
```

Sources: [flan/v2/run_example.py:76-103]()

### Mixture Architecture and Composition

The following diagram illustrates how the different mixtures are composed and their relationships:

```mermaid
flowchart TD
    subgraph "Submixtures"
        flan["flan2021_submix"]
        t0["t0_submix"]
        niv2["niv2_submix"]
        cot["cot_submix"]
        dialog["dialog_submix"]
    end
    
    subgraph "Template Variations"
        zsopt["Zero-shot with options (zsopt)"]
        fsopt["Few-shot with options (fsopt)"]
        zsnoopt["Zero-shot no options (zsnoopt)"]
        fsnoopt["Few-shot no options (fsnoopt)"]
    end
    
    flan --> zsopt & fsopt & zsnoopt & fsnoopt
    t0 --> zsopt & fsopt & zsnoopt & fsnoopt
    niv2 --> zsopt & fsopt
    cot --> zsopt & fsopt
    dialog --> zsopt & fsopt
    
    zsopt & fsopt & zsnoopt & fsnoopt --> final["flan2022_submix (Final Collection)"]
    
    style flan fill:#f5f5f5,stroke:#333,stroke-width:1px
    style t0 fill:#f5f5f5,stroke:#333,stroke-width:1px
    style niv2 fill:#f5f5f5,stroke:#333,stroke-width:1px
    style cot fill:#f5f5f5,stroke:#333,stroke-width:1px
    style dialog fill:#f5f5f5,stroke:#333,stroke-width:1px
    style final fill:#f5f5f5,stroke:#333,stroke-width:2px
```

The final `flan2022_submix` combines the submixtures with the following mixing rates:
- `flan2021_submix`: 40%
- `t0_submix`: 32%
- `niv2_submix`: 20%
- `cot_submix`: 5%
- `dialog_submix`: 3%

Sources: [flan/v2/run_example.py:25-73]()

### Data Processing Flow

```mermaid
flowchart LR
    subgraph "Mixture Selection"
        mix["seqio.get_mixture_or_task()"]
    end
    
    subgraph "Dataset Generation"
        get["mixture.get_dataset()"]
        params["sequence_length, num_epochs, shuffle"]
        features["passthrough_features"]
    end
    
    subgraph "Data Iteration"
        iterate["enumerate(dataset)"]
        extract["Extract inputs_pretokenized, targets_pretokenized"]
        metadata["Extract _task_name, _template_type, etc."]
    end
    
    mix --> get
    params --> get
    features --> get
    get --> iterate
    iterate --> extract
    iterate --> metadata
    
    style mix fill:#f5f5f5,stroke:#333,stroke-width:1px
    style get fill:#f5f5f5,stroke:#333,stroke-width:1px
    style iterate fill:#f5f5f5,stroke:#333,stroke-width:1px
```

Sources: [flan/v2/run_example.py:76-119]()

### Extracting and Saving Data

You can extract and save data from your selected mixture using the following pattern:

```python
# Initialize storage for examples and counters
save_data = []
source_counter = defaultdict(lambda: 0)
NUM_SAMPLES = 100  # Adjust as needed

# Iterate through the dataset (use dataset.take(NUM_SAMPLES) for a limited sample)
for i, ex in enumerate(dataset.take(NUM_SAMPLES)):
    # Track data sources
    source_counter[ex["_task_name"].numpy()] += 1
    
    # Save the input and target text
    save_data.append((
        ex["inputs_pretokenized"].numpy().decode(),
        ex["targets_pretokenized"].numpy().decode()
    ))
    
    # Optional progress reporting
    if i % 100000 == 0:
        print(i)

# Print statistics and samples
print(f"Data Submixture Counts: {source_counter}")
print(save_data[0])  # Print first example
```

Sources: [flan/v2/run_example.py:105-119]()

## 8.3 Creating Custom Mixtures

You can create custom mixtures by modifying the mixing rates of existing submixtures or by defining entirely new submixtures.

### Custom Mixing Rates

To create a custom mixture with different mixing rates:

```python
import seqio

# Create a custom mixture with modified weights
seqio.MixtureRegistry.add(
    'my_custom_mixture',
    tasks=[
        ('flan2021_submix', 0.5),    # 50% Flan 2021
        ('cot_submix', 0.3),         # 30% Chain-of-Thought
        ('dialog_submix', 0.2),      # 20% Dialog
    ])

# Use your custom mixture
custom_mixture = seqio.get_mixture_or_task('my_custom_mixture')
```

Sources: [flan/v2/run_example.py:64-73]()

### Creating New Submixtures

You can create new submixtures by combining different template variations:

```python
# Create a custom submixture with just zero-shot templates
seqio.MixtureRegistry.add(
    'zeroshot_only_submix',
    tasks=[
        ('flan_zsopt', 0.5),      # 50% Flan zero-shot with options
        ('flan_zsnoopt', 0.5),    # 50% Flan zero-shot without options
    ])

# Create a custom submixture with just few-shot templates
seqio.MixtureRegistry.add(
    'fewshot_only_submix',
    tasks=[
        ('flan_fsopt', 0.5),      # 50% Flan few-shot with options
        ('flan_fsnoopt', 0.5),    # 50% Flan few-shot without options
    ])
```

Sources: [flan/v2/run_example.py:25-62]()

### Downloading Pre-generated Submixtures

If you don't want to generate the submixtures yourself, you can download pre-generated versions from Hugging Face:

| Submixture | Hugging Face Dataset |
|------------|----------------------|
| Flan2021   | conceptofmind/flan2021_submix_original |
| T0         | conceptofmind/t0_submix_original |
| NIv2       | conceptofmind/niv2_submix_original |
| CoT        | conceptofmind/cot_submix_original |
| Dialog     | conceptofmind/dialog_submix_original |

To create the final Flan Collection mixture, simply mix these 5 submixtures according to the mixture rates defined in the `flan2022_submix`.

Sources: [flan/v2/README.md:11-19]()

### Caching Recommendations

Since the FLAN collection involves downloading and processing large amounts of data, it's recommended to:

1. Start with individual submixtures rather than the full collection
2. Cache datasets when using SeqIO/T5X for training
3. For the full collection, first cache each submixture separately:
   - `cot_submix`
   - `flan2021_submix`
   - `dialog_submix`
   - `t0_submix`
   - `niv2_submix`

Sources: [flan/v2/README.md:29-30](), [flan/v2/run_example.py:86-89]()

### Potential Issues and Solutions

Be aware of potential issues when working with the FLAN collection:

1. **Data Volume**: Processing dozens of GBs of data might not be feasible in a single run.
2. **Checksum Errors**: If you encounter checksum errors from Tensorflow Datasets (TFDS), try:
   - Updating to the latest `tfds-nightly`
   - Loading problematic datasets directly with `tfds.load(...)`
3. **Dataset Availability**: Some datasets may require manual download or approval over time.

Sources: [flan/v2/README.md:29-33]()

---

