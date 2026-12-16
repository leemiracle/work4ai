<!-- source: DeepWiki mcp.deepwiki.com · repo EleutherAI/pythia · page 5 Development Guide · fetched 2026-11-26 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [case-studies/README.md](case-studies/README.md)
- [evals/README.md](evals/README.md)
- [utils/checksum_shards.py](utils/checksum_shards.py)
- [utils/scrape.py](utils/scrape.py)
- [utils/shard_hashes.txt](utils/shard_hashes.txt)

</details>



## Purpose and Scope

This guide provides technical information for developers who want to work with the Pythia codebase. It covers development environment setup, repository structure, data processing tools, model training integration, and common developer workflows. For information about using Pythia models, see [Model Access and Usage](#1.3); for research applications, see [Research Applications](#3).

The guide is intended for technical contributors who need to understand how the Pythia codebase operates internally, how to set up their development environment, and how to modify or extend the system.

## Repository Structure

The Pythia repository is organized around several key components that enable training, analysis, and research with language models.

```mermaid
flowchart TD
    subgraph "Repository Structure"
        A["Pythia Repository"]
        B["Models Configuration"]
        C["Data Processing Utilities"]
        D["Evaluation Framework"]
        E["Research Applications"]
        F["Case Studies"]
        G["GPT-NeoX Integration"]
    
        A --> B
        A --> C
        A --> D
        A --> E
        A --> F
        A --> G
        
        B -- "YAML configs" --> G
        C --> G
        G -- "Checkpoints" --> D
        D --> E
        D --> F
    end
```

Sources: [README.md:29-45](), [README.md:47-70]()

### Key Directories and Files

The repository contains the following main components:

| Directory/File | Purpose |
|----------------|---------|
| `models/` | Contains YAML configuration files for different model sizes |
| `utils/` | Contains data processing utilities (sharding, unsharding, verification) |
| `evals/` | Contains evaluation results from LM Evaluation Harness |
| `case-studies/` | Contains example research applications and notebooks |
| `predictable-memorization/` | Code for memorization analysis research |
| `polypythias/` | Code for training stability analysis across seeds |

Sources: [README.md:12-15](), [README.md:67-69]()

## Development Environment Setup

### Prerequisites

To work with the Pythia codebase, you'll need:

1. Python 3.8+ environment
2. Git with LFS support (for downloading data and models)
3. CUDA-compatible hardware for training/evaluation
4. Docker (recommended for reproducible environments)

### Setting Up the Environment

The Pythia codebase relies heavily on the GPT-NeoX library for training and some utilities. Below is the process to set up your development environment:

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Install Dependencies"]
    B --> C["Setup Data"]
    C --> D["Configure GPT-NeoX"]
    D --> E["Development Ready"]
    
    subgraph "Data Setup Process"
        F["Download Preprocessed Data\nfrom Hugging Face"]
        G["Verify Data Integrity\nutils/checksum_shards.py"]
        H["Merge Shards\nutils/unshard_memmap.py"]
        I["Explore Data\nutils/batch_viewer.py"]
    end
    
    C --> F
    F --> G
    G --> H
    H --> I
```

Sources: [README.md:135-147](), [README.md:217-229]()

### Setting Up GPT-NeoX

Pythia models are trained using the GPT-NeoX library. To set it up:

```bash
git clone https://github.com/EleutherAI/gpt-neox.git
cd gpt-neox
git checkout v1.0
pip install -r requirements/requirements-flashattention.txt
docker build -t pythia:latest .
```

Sources: [README.md:152-158]()

To run the GPT-NeoX container:

```bash
docker run --runtime=nvidia --rm -it -e NVIDIA_VISIBLE_DEVICES=0,1,2,3 --shm-size=1g --ulimit memlock=-1 --mount type=bind,src=$PWD,dst=/gpt-neox -v $(pwd):/workspace/ pythia:latest bash
```

Sources: [README.md:159-164]()

## Data Processing Workflows

The Pythia codebase includes several utilities for working with the tokenized, memory-mapped training data.

### Data Processing Pipeline

```mermaid
flowchart LR
    A["Raw Dataset\n(The Pile)"] --> B["Tokenized Data"]
    B --> C["Sharded Files\n(.bin/.idx format)"]
    
    C --> D["Verify Data Integrity\nchecksum_shards.py"]
    C --> E["Merge Shards\nunshard_memmap.py"]
    E --> F["Memory-Mapped Dataset"]
    
    F --> G["Training Pipeline\nGPT-NeoX"]
    F --> H["Data Inspection\nbatch_viewer.py"]
```

Sources: [README.md:133-147](), [README.md:217-229]()

### Working with Sharded Data

The preprocessed Pile dataset used for training Pythia models is distributed as sharded binary files with corresponding index files. These utilities help manage these files:

1. **Download Data**: Use Hugging Face Hub to download the preprocessed data
   ```python
   # For deduped version
   from huggingface_hub import hf_hub_download
   hf_hub_download(repo_id="EleutherAI/pile-deduped-pythia-preshuffled", 
                  repo_type="dataset", 
                  cache_dir="path/to/local/folder")
   ```

2. **Verify Data Integrity**: Use the checksum verification script
   ```bash
   python utils/checksum_shards.py
   ```

3. **Merge Shards**: Combine sharded files into a single memory-mapped file
   ```bash
   python utils/unshard_memmap.py --input_file "path/to/file.bin" \
                                 --num_shards 21 \
                                 --output_dir "output/path/"
   ```

4. **Explore Data**: View specific portions of the training data
   ```bash
   python utils/batch_viewer.py \
     --start_iteration 0 \
     --end_iteration 1000 \
     --load_path path/to/data/document \
     --save_path path/to/save/folder/ \
     --conf_dir utils/dummy_config.yml
   ```

Sources: [README.md:230-277](), [utils/checksum_shards.py:1-35]()

## Model Configuration and Training

### Model Configuration Files

Pythia models are configured using YAML files located in the `models/` directory. These files specify:

1. Model architecture parameters (layers, hidden size, heads)
2. Training hyperparameters (learning rate, batch size)
3. Data paths and tokenizer settings
4. Parallelism strategy (pipeline, model parallel)

```mermaid
flowchart TD
    subgraph "Model Configuration System"
        A["YAML Config File"] --> B["Architecture Parameters"]
        A --> C["Training Hyperparameters"]
        A --> D["Data Configuration"]
        A --> E["Tokenizer Settings"]
        
        B --> F["GPT-NeoX Training"]
        C --> F
        D --> F
        E --> F
        
        F --> G["Model Checkpoints"]
        G --> H["Evaluation"]
        G --> I["HF Conversion"]
    end
```

Sources: [README.md:67-69](), [README.md:152-214]()

### Training Process Integration

To train a Pythia model, you need to:

1. Prepare a YAML configuration file
2. Update data paths and tokenizer paths in the config
   ```yaml
   "train-data-paths": ["/path/to/data/pile_tokenizer_text_document"],
   "valid-data-paths": ["/path/to/data/pile_tokenizer_text_document"],
   "test-data-paths": ["/path/to/data/pile_tokenizer_text_document"],
   
   "tokenizer-type": "HFTokenizer",
   "vocab-file": "/path/to/20B_tokenizer.json",
   ```

3. Adjust batch size parameters to fit your hardware
   ```yaml
   "train_micro_batch_size_per_gpu": 4, # Adjust based on GPU memory
   "gradient_accumulation_steps": 256, # Adjust to maintain total batch size
   ```

4. Add checkpointing configuration
   ```yaml
   "save": "checkpoints",
   "load": "checkpoints",
   "checkpoint_validation_with_forward_pass": False,
   ```

5. Run the training script
   ```bash
   python deepy.py train.py pythia-160m-deduped.yml
   ```

Sources: [README.md:166-194]()

### Converting Checkpoints to Hugging Face Format

To convert GPT-NeoX checkpoints to the Hugging Face `transformers` format:

```bash
python tools/convert_to_hf.py \
    --input_dir checkpoints/global_step143000/ \
    --config_file checkpoints/global_step143000/configs/pythia-70m.yml \
    --output_dir ./output/
```

Note: You may need to manually adjust the tokenizer configuration files if they don't match the expected format.

Sources: [README.md:197-205]()

## Evaluation Framework

Pythia models can be evaluated using the LM Evaluation Harness. Here's how to set it up:

```bash
git clone https://github.com/EleutherAI/lm-evaluation-harness
cd lm-evaluation-harness
pip install -e .
```

To run evaluations:

```bash
python main.py \
    --model hf-causal-experimental \
    --model_args pretrained=path/to/model \
    --tasks lambada_openai,piqa,winogrande,arc_easy,sciq,wikitext \
    --device cuda:0
```

Sources: [README.md:206-214]()

## Research Application Development

When developing new research applications using Pythia, you'll typically work with:

1. **Model Checkpoints**: Access intermediate checkpoints to study learning dynamics
2. **Data Exploration Tools**: Analyze the training data seen by models
3. **Evaluation Framework**: Create custom evaluations for your research

```mermaid
flowchart TD
    subgraph "Research Development Process"
        A["Select Research Question"]
        B["Choose Model Checkpoint(s)"]
        C["Prepare Custom Evaluation"]
        D["Run Analysis"]
        E["Visualize Results"]
        
        A --> B
        B --> C
        C --> D
        D --> E
    end
    
    subgraph "Available Tools"
        F["Model Checkpoints\nHugging Face Hub"]
        G["Data Utilities\nutils/batch_viewer.py"]
        H["Evaluation Harness\nlm-evaluation-harness"]
        I["Analysis Templates\ncase-studies/"]
    end
    
    B -.-> F
    C -.-> G
    C -.-> H
    D -.-> I
```

Sources: [README.md:302-343](), [case-studies/README.md:1-25]()

## Troubleshooting

### Common Issues

1. **Tokenizer Mismatch**: When converting models to Hugging Face format, you might encounter issues with tokenizer configuration.
   - Solution: Replace generated tokenizer files with those from the official Hugging Face models.
   ```bash
   # Replace tokenizer files with those from Hugging Face
   cp path/to/downloaded/tokenizer_config.json path/to/your/model/
   cp path/to/downloaded/special_tokens_map.json path/to/your/model/
   ```

2. **Data Integrity Issues**: If you encounter issues with data files:
   - Verify checksums using `utils/checksum_shards.py`
   - Check that you've properly unsharded the files
   - Confirm the SHA256 hash of the complete dataset: `0cd548efd15974d5cca78f9baddbd59220ca675535dcfc0c350087c79f504693`

3. **Docker Runtime Issues**: If encountering issues with Docker:
   - Ensure NVIDIA Docker runtime is installed
   - Increase shared memory allocation with `--shm-size=1g`
   - Set appropriate ulimit with `--ulimit memlock=-1`

Sources: [README.md:147-147](), [README.md:205-205](), [README.md:159-164]()

## Contribution Guidelines

When contributing to the Pythia repository:

1. **Code Style**: Follow the existing code style in the repository.
2. **Documentation**: Add comments and update documentation for new features.
3. **Testing**: Ensure new code is tested and maintains compatibility with existing systems.
4. **Pull Requests**: Submit pull requests with clear descriptions of changes and their purpose.

## Reference Tables

### Available Model Sizes

| Model Size | Parameters | Layers | Hidden Size | Attention Heads | 
|------------|------------|--------|-------------|-----------------|
| Pythia-14M | 14M | 6 | 128 | 4 |
| Pythia-31M | 31M | 6 | 256 | 8 |
| Pythia-70M | 70M | 6 | 512 | 8 |
| Pythia-160M | 160M | 12 | 768 | 12 |
| Pythia-410M | 410M | 24 | 1024 | 16 |
| Pythia-1B | 1B | 16 | 2048 | 8 |
| Pythia-1.4B | 1.4B | 24 | 2048 | 16 |
| Pythia-2.8B | 2.8B | 32 | 2560 | 32 |
| Pythia-6.9B | 6.9B | 32 | 4096 | 32 |
| Pythia-12B | 12B | 36 | 5120 | 40 |

Sources: [README.md:54-64]()

### Core Utility Scripts

| Script | Purpose | Example Usage |
|--------|---------|--------------|
| `utils/checksum_shards.py` | Verify data file integrity | `python utils/checksum_shards.py` |
| `utils/unshard_memmap.py` | Merge sharded data files | `python utils/unshard_memmap.py --input_file file.bin --num_shards 21 --output_dir ./output/` |
| `utils/batch_viewer.py` | Examine training data | `python utils/batch_viewer.py --start_iteration 0 --end_iteration 1000` |
| `utils/scrape.py` | Scrape SHA256 hashes for verification | Used to generate `shard_hashes.txt` |

Sources: [utils/checksum_shards.py:1-35](), [utils/scrape.py:1-41](), [README.md:217-277]()

---

