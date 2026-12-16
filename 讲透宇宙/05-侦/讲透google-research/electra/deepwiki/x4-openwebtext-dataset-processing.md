<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/electra · extra page OpenWebText Dataset Processing · fetched 2026-11-24 -->

# OpenWebText Dataset Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build_openwebtext_pretraining_dataset.py](build_openwebtext_pretraining_dataset.py)

</details>



## Purpose and Scope

This document explains how the ELECTRA codebase processes the OpenWebText corpus for pre-training language models. It covers the specialized script designed to transform the raw OpenWebText corpus into TFRecord examples suitable for ELECTRA pre-training. For information about general pre-training data preparation, see [Building Pre-training Datasets](#2.1.1).

Sources: [build_openwebtext_pretraining_dataset.py:16-16]()

## OpenWebText Corpus Overview

OpenWebText is a large-scale text corpus created as an open recreation of the WebText dataset used to train models like GPT-2. It consists of text extracted from URLs shared on Reddit that received at least 3 karma. The corpus is distributed as a collection of tar files, each containing multiple text documents.

The ELECTRA repository includes specialized processing for this particular corpus due to its specific packaging format and large size.

## Processing Workflow

```mermaid
flowchart TD
    A["OpenWebText TAR Files"] -->|"Parallel Processing"| B["build_openwebtext_pretraining_dataset.py"]
    B -->|"Job Distribution"| C["Process 0"]
    B -->|"Job Distribution"| D["Process 1"]
    B -->|"Job Distribution"| E["Process N"]
    
    C --> F["ExampleWriter"]
    D --> F
    E --> F
    
    F -->|"write_examples()"| G["Extract TAR files"]
    G -->|"Process text files"| H["Tokenization/Segmentation"]
    H --> I["TFRecord Files"]
    
    J["Vocab File"] --> F
    K["Command Line Args"] --> B
```

**OpenWebText Processing Pipeline**

Sources: [build_openwebtext_pretraining_dataset.py:30-72](), [build_openwebtext_pretraining_dataset.py:75-113]()

The script follows these key steps:

1. Each process is assigned a subset of the tar files in the OpenWebText directory
2. For each tar file, the process:
   - Creates a temporary directory
   - Extracts the tar file contents
   - Processes each extracted text file
   - Converts text into examples using the `ExampleWriter`
   - Cleans up temporary files
3. Example creation includes tokenization, sequence segmentation, and writing to TFRecord format

Sources: [build_openwebtext_pretraining_dataset.py:51-71]()

## Integration with Pretraining Pipeline

```mermaid
flowchart LR
    A["OpenWebText Corpus"] -->|"build_openwebtext_pretraining_dataset.py"| B["TFRecord Files"]
    B --> C["Pretraining Data Input Pipeline"]
    C --> D["ELECTRA Pretraining"]
    
    E["build_pretraining_dataset.py"] --> F["ExampleWriter"]
    F --> B
    
    G["write_examples()"] --> H["extract TAR files"]
    H --> I["process text files"]
    I --> J["create examples"]
    J --> B
```

**Integration with ELECTRA Pretraining System**

Sources: [build_openwebtext_pretraining_dataset.py:40-49]()

The `build_openwebtext_pretraining_dataset.py` script leverages the `ExampleWriter` class from the general `build_pretraining_dataset` module, adapting it specifically for the OpenWebText corpus format. This ensures consistency in the output format regardless of the input corpus type.

## File Organization and Directory Structure

The script expects and creates the following directory structure:

| Directory/File | Purpose |
|----------------|---------|
| `<data_dir>/openwebtext/` | Source location for OpenWebText tar files |
| `<data_dir>/vocab.txt` | Vocabulary file for tokenization |
| `<data_dir>/tmp/job_<id>/` | Temporary directory for extracting tar files |
| `<data_dir>/pretrain_tfrecords/` | Output directory for TFRecord files |

Sources: [build_openwebtext_pretraining_dataset.py:32-33](), [build_openwebtext_pretraining_dataset.py:102]()

## Parallel Processing Architecture

The script implements a multi-processing approach to accelerate data preparation for large corpora like OpenWebText.

```mermaid
flowchart TD
    A["main()"] -->|"args.num_processes > 1"| B["Create Multiple Processes"]
    A -->|"args.num_processes = 1"| C["Single Process"]
    
    B --> D["Process 0"]
    B --> E["Process 1"]
    B --> F["..."]
    B --> G["Process N-1"]
    
    C -->|"write_examples(0, args)"| H["Process all files"]
    
    D -->|"write_examples(0, args)"| I["Process files where i % num_processes = 0"]
    E -->|"write_examples(1, args)"| J["Process files where i % num_processes = 1"]
    G -->|"write_examples(N-1, args)"| K["Process files where i % num_processes = N-1"]
    
    I --> L["TFRecord Shards"]
    J --> L
    K --> L
    H --> L
```

**Parallel Processing Architecture**

Sources: [build_openwebtext_pretraining_dataset.py:103-112]()

Each process:
1. Is assigned a job ID from 0 to `num_processes-1`
2. Processes only tar files where the index modulo `num_processes` equals its job ID
3. Creates its own `ExampleWriter` instance
4. Writes examples to its assigned TFRecord shards

This approach enables efficient parallel processing without file access conflicts.

## Command-Line Options

The script provides several command-line arguments to customize processing:

| Argument | Default | Description |
|----------|---------|-------------|
| `--data-dir` | (Required) | Location of data (vocab file, corpus, etc.) |
| `--max-seq-length` | 128 | Maximum number of tokens per example |
| `--num-processes` | 1 | Number of parallel processes to use |
| `--do-lower-case` / `--no-lower-case` | True | Whether to lowercase input text |
| `--do-strip-accents` / `--no-strip-accents` | True | Whether to strip accents from text |

Sources: [build_openwebtext_pretraining_dataset.py:76-98]()

## Text Processing Specifics

The OpenWebText processor handles text with these specific settings:

- Sets `blanks_separate_docs` to `False`, treating blank lines as part of the same document
- Processes each text file as a continuous stream of text
- Applies optional text normalization (lowercase, accent stripping)
- Uses the same tokenization and sequence length constraints as the general pre-training pipeline

Sources: [build_openwebtext_pretraining_dataset.py:40-49]()

## Usage Example

To process the OpenWebText corpus with 8 parallel processes and a maximum sequence length of 512:

```bash
python build_openwebtext_pretraining_dataset.py \
  --data-dir=/path/to/data \
  --max-seq-length=512 \
  --num-processes=8
```

This will create TFRecord files in `/path/to/data/pretrain_tfrecords/` that can be used for ELECTRA pre-training.

Sources: [build_openwebtext_pretraining_dataset.py:75-102]()

---

