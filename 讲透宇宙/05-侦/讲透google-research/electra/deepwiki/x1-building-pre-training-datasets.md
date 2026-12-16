<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/electra · extra page Building Pre-training Datasets · fetched 2026-11-24 -->

# Building Pre-training Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build_pretraining_dataset.py](build_pretraining_dataset.py)

</details>



## Purpose and Scope
This document explains the data processing pipeline that converts raw text into TFRecord files suitable for pre-training ELECTRA models. It focuses on the functionality provided by the `build_pretraining_dataset.py` script, which is the first step in the ELECTRA pre-training pipeline.

For information about processing the OpenWebText corpus specifically, see [OpenWebText Dataset Processing](#2.1.2). For details on configuration options used during pre-training, see [Pre-training Configuration](#2.2).

## Data Pipeline Overview

The pre-training data pipeline transforms raw text documents into TFRecord files containing tokenized examples that ELECTRA can train on.

```mermaid
flowchart TD
    A["Raw Text Files"] --> B["Tokenization\n(FullTokenizer)"]
    B --> C["Example Building\n(ExampleBuilder)"]
    C --> D["TFRecord Writing\n(ExampleWriter)"]
    D --> E["TFRecord Files for Pre-training"]
    
    subgraph "build_pretraining_dataset.py"
        B
        C
        D
    end
```

Sources: [build_pretraining_dataset.py:16-244]()

The pipeline consists of these core components:

1. **Text Reading**: Raw text files are read from a specified corpus directory
2. **Tokenization**: Text is tokenized using a BERT WordPiece tokenizer 
3. **Example Building**: Tokens are assembled into training examples with special tokens and segmentation
4. **TFRecord Writing**: Examples are serialized and written to TFRecord files

## Example Builder

The `ExampleBuilder` class is responsible for converting streams of text into discrete examples for pre-training. It processes text line by line, accumulating tokens until it has enough to create a complete example.

```mermaid
flowchart TD
    A["Input Text Line"] --> B["Tokenize Line\n(add_line method)"]
    B --> C["Add to Current Buffer"]
    C --> D{"Buffer\nLength >= Target?"}
    D -->|"No"| E["Continue"]
    D -->|"Yes"| F["Create Example\n(_create_example)"]
    F --> G["Split into Segments"]
    G --> H["Format as TF Example\n(_make_tf_example)"]
    H --> I["Return Example"]
    E --> J["Read Next Line"]
    J --> A
    
    K["Empty Line"] --> L{"blanks_separate_docs\n= True?"}
    L -->|"Yes"| F
```

Sources: [build_pretraining_dataset.py:34-115]()

### Key Characteristics

1. **Document Boundaries**: Empty lines can optionally mark document boundaries, triggering the creation of a new example
2. **Segmentation**: Each example consists of either one or two "segments" of text:
   - 10% chance of creating a single-segment example (mimicking classification tasks)
   - 90% chance of creating a two-segment example (for next sentence prediction tasks)
3. **Variable Length**: 
   - 95% of examples use the maximum sequence length
   - 5% of examples use a random length between 5 and the maximum
4. **Segment Splitting**: When creating two segments, the algorithm tries to make them roughly equal in length

Sources: [build_pretraining_dataset.py:60-61](), [build_pretraining_dataset.py:90-93](), [build_pretraining_dataset.py:66-79]()

### Example Structure

Each generated example is a TensorFlow Example proto with three feature fields:

```mermaid
flowchart TD
    A["TF Example"] --> B["input_ids"]
    A --> C["input_mask"]
    A --> D["segment_ids"]
    
    B --> E["Token IDs including [CLS], [SEP]"]
    C --> F["Mask (1 for real tokens, 0 for padding)"]
    D --> G["Segment IDs (0 for first segment, 1 for second)"]
```

Sources: [build_pretraining_dataset.py:97-114]()

For a typical two-segment example with maximum sequence length of 128, the structure would be:

| Position | Tokens | Input Mask | Segment IDs |
|----------|--------|------------|-------------|
| 0 | [CLS] | 1 | 0 |
| 1-N | first_segment | 1 | 0 |
| N+1 | [SEP] | 1 | 0 |
| N+2-M | second_segment | 1 | 1 |
| M+1 | [SEP] | 1 | 1 |
| M+2-128 | padding | 0 | 0 |

The `_make_tf_example` method constructs this structure by:
1. Starting with `[CLS]` + first segment + `[SEP]`
2. Adding second segment + `[SEP]` if present
3. Adding appropriate segment IDs (0 for first segment, 1 for second)
4. Setting input mask (1 for real tokens, 0 for padding)
5. Padding all sequences to the maximum length

Sources: [build_pretraining_dataset.py:97-114]()

## Example Writer

The `ExampleWriter` class handles writing the generated examples to TFRecord files. It distributes examples across multiple output files for efficient processing and storage.

```mermaid
flowchart TD
    A["ExampleBuilder"] --> B["TF Example"]
    B --> C["ExampleWriter"]
    C --> D["Distribute Examples\n(Round-robin)"]
    D --> E["TFRecord File 0"]
    D --> F["TFRecord File 1"]
    D --> G["..."]
    D --> H["TFRecord File N-1"]
```

Sources: [build_pretraining_dataset.py:117-157]()

Output files follow the naming pattern `pretrain_data.tfrecord-{i}-of-{total}`, where:
- `i` is the file index (0-based)
- `total` is the total number of output files (default: 1000)

Each `ExampleWriter` instance is responsible for writing to a subset of the output files based on its job ID. The `write_examples` method reads an input file line by line, creating examples, and distributing them across the output files in a round-robin fashion.

Sources: [build_pretraining_dataset.py:133-134](), [build_pretraining_dataset.py:146-148]()

## Parallel Processing

The script supports parallel processing to handle large corpora efficiently. It distributes the workload across multiple processes, with each process handling a subset of the input files and writing to a subset of the output files.

```mermaid
flowchart TD
    A["Input Files"] --> B["Sort and Distribute\nby Process ID"]
    
    B --> C["Process 0"]
    B --> D["Process 1"]
    B --> E["..."]
    B --> F["Process N-1"]
    
    C --> G["Output TFRecord Files\n(subset based on job_id)"]
    D --> G
    E --> G
    F --> G
```

Sources: [build_pretraining_dataset.py:231-240]()

File distribution works as follows:
- Input files are sorted alphabetically
- Files are assigned to processes based on their index modulo the number of processes
- Files are processed in random order within each process to distribute the workload evenly
- Each process only writes to output files where `file_index % num_processes == process_id`

Each process reports progress periodically, showing:
- Number of files processed
- Percentage complete
- Elapsed time
- Estimated time remaining
- Number of examples written

Sources: [build_pretraining_dataset.py:180-181](), [build_pretraining_dataset.py:131-135](), [build_pretraining_dataset.py:182](), [build_pretraining_dataset.py:187-191]()

## Command-line Usage

The script is run as a command-line tool with these options:

| Option | Description | Default |
|--------|-------------|---------|
| `--corpus-dir` | Directory containing raw text files | (Required) |
| `--vocab-file` | BERT vocabulary file | (Required) |
| `--output-dir` | Directory for output TFRecord files | (Required) |
| `--max-seq-length` | Maximum number of tokens per example | 128 |
| `--num-processes` | Number of parallel processes | 1 |
| `--blanks-separate-docs` | Whether blank lines indicate document boundaries | True |
| `--do-lower-case` | Whether to lowercase input text | True |
| `--no-lower-case` | Whether to preserve case in input text | False |
| `--do-strip-accents` | Whether to strip accents from characters | True |
| `--no-strip-accents` | Whether to preserve accents in characters | False |

Sources: [build_pretraining_dataset.py:198-226]()

### Example Command

```bash
python build_pretraining_dataset.py \
  --corpus-dir=/path/to/corpus \
  --vocab-file=/path/to/vocab.txt \
  --output-dir=/path/to/output \
  --max-seq-length=128 \
  --num-processes=8
```

## Integration with Pre-training Pipeline

The TFRecord files generated by this script are used as input to the ELECTRA pre-training process. The `run_pretraining.py` script reads these files and uses them to train the generator and discriminator models.

```mermaid
flowchart LR
    A["Raw Text Files"] --> B["build_pretraining_dataset.py"]
    B --> C["TFRecord Files"]
    C --> D["run_pretraining.py"]
    D --> E["Pre-trained ELECTRA Model"]
    
    F["configure_pretraining.py"] --> B
    F --> D
```

The format of the TFRecord files is designed to be compatible with the input pipeline in `run_pretraining.py`, which expects examples with `input_ids`, `input_mask`, and `segment_ids` features. These features are used to construct masked inputs for the generator, which creates token replacements that the discriminator learns to identify.

---

