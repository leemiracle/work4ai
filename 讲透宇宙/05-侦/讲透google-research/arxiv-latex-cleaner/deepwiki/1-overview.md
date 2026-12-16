<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/arxiv-latex-cleaner · page 1 Overview · fetched 2026-11-24 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [arxiv_latex_cleaner/arxiv_latex_cleaner.py](arxiv_latex_cleaner/arxiv_latex_cleaner.py)

</details>



This document provides a comprehensive overview of the ArXiv LaTeX Cleaner system, a tool designed to prepare LaTeX documents for submission to arXiv by cleaning unnecessary content and optimizing file sizes.

## Purpose and Scope

ArXiv LaTeX Cleaner takes a folder containing LaTeX code and creates a cleaned version ready for arXiv submission. It addresses key challenges in arXiv submissions:

1. **Privacy concerns** - Removing comments and auxiliary files that might contain sensitive information
2. **Size limits** - Reducing the submission to meet arXiv's 50MB limit
3. **Code organization** - Handling complex LaTeX projects with multiple files and dependencies

For detailed installation instructions, see [Installation](#2).
For usage guidance, see [Usage Guide](#3).

## Core Functionality

ArXiv LaTeX Cleaner processes LaTeX projects through a series of specialized operations:

```mermaid
flowchart TD
    A["Input LaTeX Project"] --> B["run_arxiv_cleaner()"]
    B --> C["Cleaning Operations"]
    C --> D1["Comment Removal"]
    C --> D2["Unused File Removal"]
    C --> D3["Image Optimization"]
    C --> D4["Command Deletion"]
    C --> D5["Pattern Replacement"]
    D1 --> E["Output LaTeX Project"]
    D2 --> E
    D3 --> E
    D4 --> E
    D5 --> E
    
    class A,E emphasis
```

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:754-864]()

### Key Features

#### Privacy-Oriented Features

- Removes all auxiliary files (`.aux`, `.log`, `.out`, etc.)
- Removes comments from LaTeX code (including `\begin{comment}\end{comment}`, `\iffalse\fi`)
- Supports removal of user-defined commands (e.g., `\todo{}`)
- Simplifies conditional blocks (e.g., `\iftrue ... \else ... \fi`)

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:107-166](), [arxiv_latex_cleaner/arxiv_latex_cleaner.py:169-177](), [arxiv_latex_cleaner/arxiv_latex_cleaner.py:180-370]()

#### Size-Oriented Features

- Removes unused `.tex` files not referenced in the main document
- Removes unused images that aren't included in any `.tex` file
- Optionally resizes images to reduce submission size
- Optionally compresses PDF files using ghostscript

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:512-570](), [arxiv_latex_cleaner/arxiv_latex_cleaner.py:600-651]()

#### Special Processing Features

- TikZ picture source code concealment (replacing with precompiled PDFs)
- SVG handling through Inkscape
- Custom regex pattern replacements

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:463-486](), [arxiv_latex_cleaner/arxiv_latex_cleaner.py:489-509](), [arxiv_latex_cleaner/arxiv_latex_cleaner.py:896-928]()

## System Architecture

The ArXiv LaTeX Cleaner system is organized around a core cleaning pipeline with specialized components for different types of processing:

```mermaid
graph TD
    subgraph "Command Line Interface"
        CLI["__main__.py"]
        Config["YAML Configuration"]
    end
    
    subgraph "Core Processing"
        Main["run_arxiv_cleaner()"]
        
        subgraph "Text Processing"
            T1["_remove_comments_inline()"]
            T2["_remove_command()"]
            T3["_remove_environment()"] 
            T4["_simplify_conditional_blocks()"]
            T5["_find_and_replace_patterns()"]
        end
        
        subgraph "Image Processing"
            I1["_resize_and_copy_figure()"]
            I2["_resize_pdf_figure()"]
        end
        
        subgraph "File Management"
            F1["_split_all_files()"]
            F2["_keep_only_referenced()"]
            F3["_keep_only_referenced_tex()"]
            F4["_copy_file()"]
        end
        
        subgraph "Special Handling"
            S1["_replace_tikzpictures()"]
            S2["_replace_includesvg()"]
        end
    end
    
    CLI --> Main
    Config --> Main
    Main --> T1
    Main --> T2
    Main --> T3
    Main --> T4
    Main --> T5
    Main --> I1
    Main --> I2
    Main --> F1
    Main --> F2
    Main --> F3
    Main --> F4
    Main --> S1
    Main --> S2
```

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:754-864]()

### Processing Pipeline

The system follows a structured workflow to process LaTeX projects:

```mermaid
sequenceDiagram
    participant User
    participant CLI as Command Line Interface
    participant Cleaner as run_arxiv_cleaner
    participant Files as File Management
    participant Text as Text Processing
    participant Images as Image Processing
    
    User->>CLI: Input LaTeX folder
    CLI->>Cleaner: Call with parameters
    
    Cleaner->>Files: _split_all_files()
    Files-->>Cleaner: File categorization
    
    Cleaner->>Text: Read & clean LaTeX files
    Text->>Text: Remove comments
    Text->>Text: Remove commands
    Text->>Text: Process environments
    Text->>Text: Replace patterns
    Text-->>Cleaner: Cleaned content
    
    Cleaner->>Files: Identify referenced files
    Files-->>Cleaner: Referenced file list
    
    Cleaner->>Images: Process images
    Images->>Images: Resize if needed
    Images->>Images: Compress PDFs if needed
    Images-->>Cleaner: Optimized images
    
    Cleaner->>Files: Write output files
    Cleaner-->>User: Output folder with cleaned files
```

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:754-864]()

## Data Flow and File Handling

The system manages files through a carefully structured workflow to ensure only necessary files are included in the final output:

| File Category | Description | Handling |
|---------------|-------------|----------|
| `tex_in_root` | Main .tex files in root directory | Always included |
| `tex_not_in_root` | Secondary .tex files in subdirectories | Included only if referenced |
| `figures` | Image files (.png, .jpg, .pdf) | Included only if referenced, optionally resized |
| `external_tikz_figures` | Pre-compiled TikZ figures | Used to replace TikZ environments |
| `svg_inkscape` | SVG files processed by Inkscape | Replaced with PDF_tex references |
| `non_tex_in_root` | Non-tex files in root (e.g., .bib) | Copied to output |
| `non_tex_not_in_root` | Non-tex files in subdirectories | Included only if referenced |

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:684-742](), [arxiv_latex_cleaner/arxiv_latex_cleaner.py:572-651]()

## Configuration Options

The system supports configuration through command-line arguments and/or a YAML configuration file, with flexible options for customization:

| Category | Options |
|----------|---------|
| Image Processing | Image resizing, PDF compression, resolution settings, image allowlists |
| Content Removal | Commands to delete, environments to delete, conditional block handling |
| Special Handling | TikZ externalization, SVG processing, pattern replacement rules |
| File Management | Bibliography file retention |

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:876-892](), [README.md:121-215]()

## Implementation Details

ArXiv LaTeX Cleaner uses several specialized techniques to process LaTeX files:

1. **Reference detection** - Uses regular expressions to identify file references in LaTeX content
2. **Tree-based conditional parsing** - Parses TeX conditional blocks (`\if...\else...\fi`) as a tree structure
3. **Pattern-based replacements** - Supports named capture groups for sophisticated text substitutions
4. **Image optimization** - Uses PIL for image resizing and ghostscript for PDF compression

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:600-640](), [arxiv_latex_cleaner/arxiv_latex_cleaner.py:180-370](), [arxiv_latex_cleaner/arxiv_latex_cleaner.py:896-928](), [arxiv_latex_cleaner/arxiv_latex_cleaner.py:512-570]()

## Integration Points

The system is designed as a standalone tool, with the main entry point being `run_arxiv_cleaner()`. It can be used:

1. As a command-line tool via `arxiv_latex_cleaner` command
2. Programmatically by calling `run_arxiv_cleaner()` with appropriate parameters
3. With configuration files for more complex setups

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:754-864](), [README.md:8-18]()

For detailed information about the architecture and implementation, see [System Architecture](#4).
For specific feature information, see [Special Features](#5).

---

