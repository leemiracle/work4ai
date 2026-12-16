<!-- source: DeepWiki mcp.deepwiki.com · repo syssec-utd/pylingual · page 7 Development Tools · fetched 2026-11-16 -->

# Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev_scripts/cflow.py](dev_scripts/cflow.py)
- [dev_scripts/dataset_generation/bytecode2csv.py](dev_scripts/dataset_generation/bytecode2csv.py)

</details>



This document covers the development tools and utilities provided for testing, debugging, and dataset generation in the PyLingual decompiler. These tools are essential for developers working on control flow reconstruction algorithms and machine learning model training.

The development tools consist of two main components: the Control Flow Analysis Tool for testing decompilation accuracy and the Dataset Generation utilities for creating machine learning training data. For information about the core testing framework used in production, see [Testing and Validation](#6).

## Tool Architecture Overview

The development tools form a comprehensive testing and data generation pipeline that supports both interactive development and batch processing workflows.

```mermaid
graph TD
    subgraph "Control Flow Analysis Tool"
        CLI["cflow.py CLI Interface"]
        PROCESSOR["File Processor"]
        MULTIPROC["Multiprocessing Pool"]
        PROGRESS["Progress Tracking"]
    end
    
    subgraph "Core Processing Pipeline"
        NORMALIZE["normalize_source()"]
        COMPILE["compile_version()"]
        EDIT["edit_pyc_lines()"]
        CFT["bc_to_cft()"]
        RECONSTRUCT["SourceContext()"]
        EQUIV["compare_pyc()"]
    end
    
    subgraph "Output Generation"
        VISUALIZE["CFG.enable_graphing()"]
        RESULTS["print_results()"]
        JSON_OUT["equivalence_report_json()"]
        SUMMARY["Results Summary"]
    end
    
    subgraph "Dataset Generation"
        CSV_GEN["create_csv_dataset()"]
        B2CSV["bytecode2csv()"]
        MASKING["global_masker"]
        SEGMENTATION["Segmentation CSV"]
        STATEMENT["Statement CSV"]
    end
    
    CLI --> PROCESSOR
    PROCESSOR --> MULTIPROC
    PROCESSOR --> NORMALIZE
    NORMALIZE --> COMPILE
    COMPILE --> EDIT
    EDIT --> CFT
    CFT --> RECONSTRUCT
    RECONSTRUCT --> EQUIV
    
    EQUIV --> VISUALIZE
    EQUIV --> RESULTS
    EQUIV --> JSON_OUT
    RESULTS --> SUMMARY
    
    CSV_GEN --> B2CSV
    B2CSV --> MASKING
    MASKING --> SEGMENTATION
    MASKING --> STATEMENT
```

Sources: [dev_scripts/cflow.py:1-224](), [dev_scripts/dataset_generation/bytecode2csv.py:1-217]()

## Development Workflow Integration

The development tools integrate with the core PyLingual pipeline to provide comprehensive testing and validation capabilities.

```mermaid
graph LR
    subgraph "Input Sources"
        PY_FILE["Python Source File"]
        PY_DIR["Python Directory"]
        FILE_LIST["File List"]
    end
    
    subgraph "cflow.py Processing"
        RUN_FUNC["run()"]
        EDIT_LINES["edit_pyc_lines()"]
        RESULT_ENUM["Result Enum"]
    end
    
    subgraph "Core Pipeline Integration"
        PYC_FILE["PYCFile"]
        BC_TO_CFT["bc_to_cft()"]
        SOURCE_CTX["SourceContext"]
        COMPARE_PYC["compare_pyc()"]
    end
    
    subgraph "Result Processing"
        SUCCESS["Result.Success"]
        FAILURE["Result.Failure"]
        ERROR["Result.Error"] 
        COMPILE_ERR["Result.CompileError"]
    end
    
    PY_FILE --> RUN_FUNC
    PY_DIR --> RUN_FUNC
    FILE_LIST --> RUN_FUNC
    
    RUN_FUNC --> EDIT_LINES
    RUN_FUNC --> PYC_FILE
    PYC_FILE --> BC_TO_CFT
    BC_TO_CFT --> SOURCE_CTX
    SOURCE_CTX --> COMPARE_PYC
    
    COMPARE_PYC --> SUCCESS
    COMPARE_PYC --> FAILURE
    COMPARE_PYC --> ERROR
    COMPARE_PYC --> COMPILE_ERR
    
    RESULT_ENUM --> SUCCESS
    RESULT_ENUM --> FAILURE
    RESULT_ENUM --> ERROR
    RESULT_ENUM --> COMPILE_ERR
```

Sources: [dev_scripts/cflow.py:29-34](), [dev_scripts/cflow.py:59-91]()

## Command Line Interface

The development tools provide comprehensive command-line interfaces for various development and testing scenarios.

### Control Flow Analysis Tool Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `input` | Path | Required | Input Python file, directory, or file list |
| `output` | String | "" | Output directory name |
| `-v, --version` | PythonVersion | (3, 12) | Python version to compile as |
| `-p, --processes` | Integer | CPU count | Number of parallel processes |
| `-d, --prefix` | Path | /tmp/cflow_test | Base directory for all output |
| `-g, --graph` | Flag | None | Enable CFG visualization |
| `-j, --jsonout` | Flag | False | Enable JSON output format |
| `-f, --graph-format` | String | jpg | Output format for CFG graphs |

Sources: [dev_scripts/cflow.py:143-151]()

### Processing Modes

The `cflow.py` tool supports three distinct processing modes based on input type:

1. **Single File Mode**: Process individual `.py` files with immediate output
2. **Directory Mode**: Batch process all Python files in a directory
3. **File List Mode**: Process files listed in a text file

```mermaid
flowchart TD
    INPUT_CHECK["Input Type Check"]
    
    subgraph "Single File Processing"
        SINGLE_FILE["input.is_file() && .py"]
        TEMP_DIR["TemporaryDirectory()"]
        SINGLE_RUN["run() single file"]
        PRINT_RESULTS["print_results()"]
    end
    
    subgraph "Batch Processing"
        IS_DIR["input.is_dir()"]
        IS_LIST["File list text"]
        FILES_ITER["files = list(input.iterdir())"]
        LIST_READ["files = input.read_text().split()"]
        MULTIPROC_POOL["multiprocessing.Pool()"]
        PROGRESS_BAR["Progress tracking"]
        BATCH_RESULTS["results.json output"]
    end
    
    INPUT_CHECK --> SINGLE_FILE
    INPUT_CHECK --> IS_DIR
    INPUT_CHECK --> IS_LIST
    
    SINGLE_FILE --> TEMP_DIR
    TEMP_DIR --> SINGLE_RUN
    SINGLE_RUN --> PRINT_RESULTS
    
    IS_DIR --> FILES_ITER
    IS_LIST --> LIST_READ
    FILES_ITER --> MULTIPROC_POOL
    LIST_READ --> MULTIPROC_POOL
    MULTIPROC_POOL --> PROGRESS_BAR
    PROGRESS_BAR --> BATCH_RESULTS
```

Sources: [dev_scripts/cflow.py:170-221]()

## Result Processing and Analysis

The development tools provide comprehensive result analysis and reporting capabilities through multiple output formats.

### Result Classification System

The `Result` enum provides four distinct outcome categories for systematic analysis:

```mermaid
graph TD
    subgraph "Result Classification"
        SUCCESS["Result.Success<br/>All equivalence checks pass"]
        FAILURE["Result.Failure<br/>Equivalence check failures"]
        ERROR["Result.Error<br/>Runtime exceptions"]
        COMPILE_ERROR["Result.CompileError<br/>Compilation failures"]
    end
    
    subgraph "Processing Flow"
        RUN_FUNC["run() function"]
        EQUIV_CHECK["compare_pyc()"]
        EXCEPTION_CATCH["Exception handling"]
        COMPILE_CATCH["CompileError/SyntaxError"]
    end
    
    RUN_FUNC --> EQUIV_CHECK
    EQUIV_CHECK --> SUCCESS
    EQUIV_CHECK --> FAILURE
    RUN_FUNC --> EXCEPTION_CATCH
    RUN_FUNC --> COMPILE_CATCH
    EXCEPTION_CATCH --> ERROR
    COMPILE_CATCH --> COMPILE_ERROR
```

Sources: [dev_scripts/cflow.py:29-34](), [dev_scripts/cflow.py:83-91]()

### Output Formats

The tools support multiple output formats for different use cases:

| Format | Function | Purpose |
|--------|----------|---------|
| Console Display | `print_results()` | Interactive development and debugging |
| JSON Reports | `equivalence_report_json()` | Automated testing and CI integration |
| Progress Tracking | Rich Progress Bars | Batch processing monitoring |
| Results Summary | `results.json` | Statistical analysis and archival |

Sources: [dev_scripts/cflow.py:98-128](), [dev_scripts/cflow.py:155-166]()

## Dataset Generation Pipeline

The dataset generation system converts Python source and bytecode pairs into CSV format suitable for machine learning model training.

```mermaid
graph TD
    subgraph "Dataset Structure"
        TRAIN["train/ split"]
        TEST["test/ split"] 
        VALID["valid/ split"]
    end
    
    subgraph "CSV Generation Process"
        SOURCE_PATH["Source .py files"]
        PYC_PATH["Compiled .pyc files"]
        GLOBAL_MASKER["create_global_masker()"]
        MASK_SOURCE["mask_source()"]
        GET_LNO_INSTS["bc.get_lno_insts()"]
    end
    
    subgraph "CSV Output Types"
        SEGMENTATION_CSV["Segmentation CSV<br/>source, bytecode, boundary, file"]
        STATEMENT_CSV["Statement CSV<br/>source, bytecode, file"]
    end
    
    subgraph "Processing Functions"
        CREATE_DATASET["create_csv_dataset()"]
        WRITE_CSVS["write_csvs()"]
        BYTECODE2CSV["bytecode2csv()"]
        EXCEPTION_WRAPPER["bytecode2csv_exception_wrapper()"]
    end
    
    TRAIN --> CREATE_DATASET
    TEST --> CREATE_DATASET
    VALID --> CREATE_DATASET
    
    CREATE_DATASET --> WRITE_CSVS
    WRITE_CSVS --> BYTECODE2CSV
    BYTECODE2CSV --> EXCEPTION_WRAPPER
    
    SOURCE_PATH --> GLOBAL_MASKER
    PYC_PATH --> GLOBAL_MASKER
    GLOBAL_MASKER --> MASK_SOURCE
    MASK_SOURCE --> GET_LNO_INSTS
    
    GET_LNO_INSTS --> SEGMENTATION_CSV
    GET_LNO_INSTS --> STATEMENT_CSV
```

Sources: [dev_scripts/dataset_generation/bytecode2csv.py:24-30](), [dev_scripts/dataset_generation/bytecode2csv.py:110-216]()

### CSV Schema and Data Processing

The dataset generation creates two types of CSV files with specific schemas optimized for different ML tasks:

#### Segmentation CSV Schema
- **source**: Segmented source lines joined with `" <SEP> "`
- **bytecode**: Model-view bytecode instructions joined with `" <SEP> "`
- **boundary**: BIE notation for bytecode boundaries ("B", "I", "E")
- **file**: Source file path for traceability

#### Statement CSV Schema  
- **source**: Individual normalized source statements
- **bytecode**: Corresponding bytecode instructions
- **file**: Source file path for traceability

Sources: [dev_scripts/dataset_generation/bytecode2csv.py:18-22](), [dev_scripts/dataset_generation/bytecode2csv.py:181-214]()

## Development Utilities

### File Management and Processing

The development tools include sophisticated file management utilities for handling complex processing workflows:

| Function | Purpose | Key Features |
|----------|---------|-------------|
| `get_unused()` | Generate unique output paths | Automatic numbering, collision avoidance |
| `edit_pyc_lines()` | Bytecode line number correction | Version-specific fixes for 3.10, 3.12+ |
| `timeout_handler()` | Process timeout management | 30-second timeouts for safety |

Sources: [dev_scripts/cflow.py:131-141](), [dev_scripts/cflow.py:36-57](), [dev_scripts/dataset_generation/bytecode2csv.py:94-107]()

### Multiprocessing and Progress Tracking

The tools implement robust multiprocessing capabilities with comprehensive progress tracking:

```mermaid
graph LR
    subgraph "Process Management"
        POOL_CHECK["processes > 1 check"]
        MP_POOL["multiprocessing.Pool()"]
        NO_POOL["NoPool fallback"]
    end
    
    subgraph "Progress Tracking"
        PROGRESS_BAR["Rich Progress Bar"]
        TASK_FIELDS["success/processed/srate fields"]
        IMAP_UNORDERED["pool.imap_unordered()"]
        UPDATE_PROGRESS["progress_bar.update()"]
    end
    
    subgraph "Result Aggregation"
        RESULTS_DICT["defaultdict(list)"]
        DIR_MAP["File to directory mapping"]
        SUCCESS_RATE["Success rate calculation"]
        JSON_OUTPUT["results.json export"]
    end
    
    POOL_CHECK --> MP_POOL
    POOL_CHECK --> NO_POOL
    MP_POOL --> PROGRESS_BAR
    PROGRESS_BAR --> TASK_FIELDS
    TASK_FIELDS --> IMAP_UNORDERED
    IMAP_UNORDERED --> UPDATE_PROGRESS
    UPDATE_PROGRESS --> RESULTS_DICT
    RESULTS_DICT --> DIR_MAP
    DIR_MAP --> SUCCESS_RATE
    SUCCESS_RATE --> JSON_OUTPUT
```

Sources: [dev_scripts/cflow.py:195-221](), [dev_scripts/cflow.py:155-166]()

---

