<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/arxiv-latex-cleaner · page 4 System Architecture · fetched 2026-11-24 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [arxiv_latex_cleaner/__main__.py](arxiv_latex_cleaner/__main__.py)
- [arxiv_latex_cleaner/arxiv_latex_cleaner.py](arxiv_latex_cleaner/arxiv_latex_cleaner.py)

</details>



This document outlines the high-level architecture of the arXiv LaTeX Cleaner system. It explains the core components, data flow, and interactions between different parts of the system. For details on using the tool, see [Usage Guide](#3).

## Overview

The arXiv LaTeX Cleaner is designed as a pipeline system that processes LaTeX projects to prepare them for submission to arXiv. It cleans LaTeX files by removing unnecessary elements, resizes images to meet size constraints, and organizes files into a clean output structure.

```mermaid
flowchart TD
    subgraph "System Overview"
        A["Input LaTeX Project"] --> B["Command Line Interface"]
        B --> C["Configuration System"]
        C --> D["Cleaning Pipeline"]
        D --> E["LaTeX Processing"]
        D --> F["File Management"]
        D --> G["Image Processing"]
        E --> H["Output LaTeX Project"]
        F --> H
        G --> H
    end
```

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:754-864](), [arxiv_latex_cleaner/__main__.py:15-231]()

## Core Components

The system consists of three main components that work together to clean LaTeX projects:

1. **Command Line Interface**: Entry point for the tool that parses user arguments
2. **Cleaning Pipeline**: Core processing system that orchestrates the cleaning operations
3. **File Management System**: Handles file operations, copying, and organizing

### Command Line Interface

The command line interface is implemented in `__main__.py` and provides users with various options to customize the cleaning process. It handles argument parsing and configuration loading.

```mermaid
flowchart LR
    A["User Input"] --> B["Argument Parser"]
    B --> C{"Config File\nSpecified?"}
    C -- Yes --> D["Load YAML Config"]
    D --> E["merge_args_into_config()"]
    C -- No --> E
    B --> E
    E --> F["run_arxiv_cleaner()"]
```

Sources: [arxiv_latex_cleaner/__main__.py:31-230]()

### Cleaning Pipeline

The cleaning pipeline is orchestrated by the `run_arxiv_cleaner()` function, which serves as the main entry point for the core functionality.

```mermaid
flowchart TD
    A["run_arxiv_cleaner()"] --> B["_split_all_files()"]
    B --> C["_read_all_tex_contents()"]
    C --> D["Process LaTeX Files"]
    D --> D1["Remove Comments"]
    D --> D2["Remove Commands"]
    D --> D3["Remove Environments"]
    D --> D4["Simplify Conditionals"]
    D --> D5["Replace TikZ/SVG"]
    D1 --> E["_keep_only_referenced_tex()"]
    D2 --> E
    D3 --> E
    D4 --> E
    D5 --> E
    E --> F["Process Images"]
    E --> G["Copy Referenced Files"]
    F --> H["Output Generation"]
    G --> H
```

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:754-864]()

## Data Flow

The data flow through the system follows a clear pipeline pattern, starting from input collection and ending with output generation:

```mermaid
sequenceDiagram
    actor User
    participant CLI as Command Line Interface
    participant Config as Configuration System
    participant Cleaner as run_arxiv_cleaner
    participant LaTeX as LaTeX Processor
    participant Files as File Manager
    participant Images as Image Processor
    
    User->>CLI: Run with arguments
    CLI->>Config: Parse arguments
    opt With config file
        CLI->>Config: Load YAML config
        Config->>Config: Merge settings
    end
    Config->>Cleaner: Pass parameters
    Cleaner->>Files: Analyze file structure
    Cleaner->>LaTeX: Read and process LaTeX files
    LaTeX->>LaTeX: Remove comments/commands
    LaTeX->>LaTeX: Replace TikZ/SVG
    LaTeX->>Files: Identify referenced files
    Files->>Images: Process required images
    Images->>Files: Return processed images
    Files->>Cleaner: Organize output files
    Cleaner->>User: Return cleaned project
```

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:754-864](), [arxiv_latex_cleaner/__main__.py:210-231]()

## File Processing System

The file processing system determines which files to include in the output and how to process them:

```mermaid
flowchart TD
    A["_split_all_files()"] --> B["Categorize Files"]
    B --> C1["tex_in_root"]
    B --> C2["tex_not_in_root"]
    B --> C3["figures"]
    B --> C4["external_tikz_figures"]
    B --> C5["svg_inkscape"]
    B --> C6["non_tex_in_root"]
    B --> C7["non_tex_not_in_root"]
    C1 --> D["_keep_only_referenced_tex()"]
    C2 --> D
    D --> E["tex_to_copy"]
    E --> F["File Processing"]
    C3 --> G["_resize_and_copy_figures_if_referenced()"]
    C6 --> H["Copy directly"]
    C7 --> I["_copy_only_referenced_non_tex_not_in_root()"]
    F --> J["Output Project"]
    G --> J
    H --> J
    I --> J
```

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:687-743](), [arxiv_latex_cleaner/arxiv_latex_cleaner.py:572-597]()

## LaTeX Processing Functions

The system uses several specialized functions to process LaTeX content:

| Function | Purpose | Source |
|----------|---------|--------|
| `_remove_comments_inline()` | Removes inline comments from LaTeX files | [arxiv_latex_cleaner/arxiv_latex_cleaner.py:373-411]() |
| `_remove_command()` | Removes specified LaTeX commands | [arxiv_latex_cleaner/arxiv_latex_cleaner.py:107-166]() |
| `_remove_environment()` | Removes specified LaTeX environments | [arxiv_latex_cleaner/arxiv_latex_cleaner.py:169-177]() |
| `_simplify_conditional_blocks()` | Simplifies conditional blocks (if/else) | [arxiv_latex_cleaner/arxiv_latex_cleaner.py:180-370]() |
| `_replace_tikzpictures()` | Replaces TikZ pictures with included graphics | [arxiv_latex_cleaner/arxiv_latex_cleaner.py:463-486]() |
| `_replace_includesvg()` | Replaces SVG inclusions with PDF_TEX equivalents | [arxiv_latex_cleaner/arxiv_latex_cleaner.py:489-509]() |

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:107-509]()

## Image Processing System

The image processing system handles the resizing and compression of images:

```mermaid
flowchart TD
    A["_resize_and_copy_figures_if_referenced()"] --> B{"Referenced?"}
    B -- No --> C["Skip"]
    B -- Yes --> D{"File Type?"}
    D -- "JPG/PNG" --> E{"Resize?"}
    D -- "PDF" --> F{"Compress?"}
    D -- "Other" --> G["Copy Directly"]
    E -- Yes --> H["Resize with PIL"]
    E -- No --> G
    F -- Yes --> I["Compress with Ghostscript"]
    F -- No --> G
    H --> J["Output Folder"]
    I --> J
    G --> J
```

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:512-570]()

## Configuration Management

The system uses a flexible configuration approach that combines command-line arguments with optional YAML configuration files:

```mermaid
flowchart LR
    A["Command Line Arguments"] --> C["merge_args_into_config()"]
    B["YAML Configuration File"] --> C
    C --> D["Final Parameters"]
    D --> E["run_arxiv_cleaner()"]
```

Sources: [arxiv_latex_cleaner/__main__.py:210-231](), [arxiv_latex_cleaner/arxiv_latex_cleaner.py:876-894]()

## File Selection Logic

The system implements a selective approach to determine which files to include in the output:

1. **Root TeX Files**: Always included
2. **Non-Root TeX Files**: Included only if referenced from other included TeX files
3. **Images and PDFs**: Included only if referenced from included TeX files
4. **Other Files**: Included based on reference patterns and exclude lists

The reference tracking is implemented through a series of functions:

```mermaid
flowchart TD
    A["Input Files"] --> B["_split_all_files()"]
    B --> C1["TeX Files"]
    B --> C2["Images"]
    B --> C3["Other Files"]
    C1 --> D["_keep_only_referenced_tex()"]
    D --> E["Referenced TeX Files"]
    E --> F["_search_reference()"]
    C2 --> F
    C3 --> F
    F --> G["Final File List"]
```

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:600-651](), [arxiv_latex_cleaner/arxiv_latex_cleaner.py:654-674](), [arxiv_latex_cleaner/arxiv_latex_cleaner.py:687-743]()

## Error Handling

The system implements error handling for various scenarios:

1. **Malformed LaTeX**: Warnings for malformed conditional blocks
2. **Missing Files**: Skips missing referenced files
3. **Process Timeouts**: Timeouts for PDF compression operations
4. **Configuration Errors**: Validation of configuration parameters

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:180-370](), [arxiv_latex_cleaner/arxiv_latex_cleaner.py:553-570]()

---

