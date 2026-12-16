# Page: Overview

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

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document explains how to install the arxiv-latex-cleaner tool, which cleans LaTeX code for arXiv submissions. For information about how to use the tool after installation, see [Usage Guide](#3).

## Prerequisites

Before installing arxiv-latex-cleaner, ensure you have:

- **Python 3.9 or newer** installed on your system
- Pip (Python package manager)
- For PDF compression functionality: Ghostscript (Linux and Mac only)

```mermaid
graph TD
    A["Prerequisites"] --> B["Python ≥ 3.9"]
    A --> C["Pip Package Manager"]
    A --> D["Ghostscript (Optional)"]
    D --> E["Required only for PDF compression"]
    D --> F["Linux/Mac only"]
```

Sources: [README.md:26-27]()

## Installation Methods

There are three ways to install arxiv-latex-cleaner:

### Method 1: Using pip (Recommended)

The simplest way to install arxiv-latex-cleaner is using pip:

```bash
pip install arxiv-latex-cleaner
```

This command installs the package and its dependencies automatically, and makes the `arxiv_latex_cleaner` command available in your system path.

### Method 2: Using Homebrew (macOS only)

For macOS users with [Homebrew](https://brew.sh/) installed:

```bash
brew install arxiv_latex_cleaner
```

### Method 3: Installing from source

To install directly from the source code:

1. Clone the repository:
   ```bash
   git clone https://github.com/google-research/arxiv-latex-cleaner
   cd arxiv-latex-cleaner/
   ```

2. Install using setup.py:
   ```bash
   python setup.py install
   ```

   Alternatively, you can run the tool directly without installation:
   ```bash
   python -m arxiv_latex_cleaner --help
   ```

```mermaid
flowchart LR
    A["Installation Methods"] --> B["pip install"]
    A --> C["Homebrew (macOS)"]
    A --> D["Source Installation"]
    
    B --> E["pip install arxiv-latex-cleaner"]
    C --> F["brew install arxiv_latex_cleaner"]
    
    D --> G["1. git clone repository"]
    G --> H["2. cd arxiv-latex-cleaner/"]
    H --> I["3. python setup.py install"]
    
    style A stroke-width:2px
```

Sources: [README.md:20-47](), [setup.py:33-52]()

## Dependencies

arxiv-latex-cleaner relies on the following Python packages:

| Dependency | Purpose |
|------------|---------|
| absl_py (≥0.12) | Command-line flags handling |
| pillow | Image processing functionality |
| pyyaml | YAML configuration file parsing |
| regex | Enhanced regular expression support |

These dependencies are automatically installed when using pip or the setup.py installation method.

```mermaid
graph TD
    A["arxiv_latex_cleaner"] --> B["Dependencies"]
    B --> C["absl_py ≥0.12"]
    B --> D["pillow"]
    B --> E["pyyaml"]
    B --> F["regex"]
    
    C --> C1["Command-line flags"]
    D --> D1["Image resizing"]
    E --> E1["YAML config parsing"]
    F --> F1["Pattern replacement"]
```

Sources: [requirements.txt:1-4](), [setup.py:26-31]()

## Installation Process

When you install arxiv-latex-cleaner, the installation process creates an entry point that allows you to run the tool from the command line. This entry point maps the `arxiv_latex_cleaner` command to the `__main__` function in the package.

```mermaid
flowchart TD
    A["Installation Process"] --> B["Package Installation"]
    B --> C["setup.py"]
    C --> D["entry_points configuration"]
    D --> E["arxiv_latex_cleaner command"]
    E --> F["Points to arxiv_latex_cleaner.__main__:__main__"]
    
    G["User Terminal"] --> H["$ arxiv_latex_cleaner /path/to/latex"]
    H --> F
    
    style A stroke-width:2px
    style G stroke-width:2px
```

Sources: [setup.py:45-47]()

## Verifying Installation

To verify that arxiv-latex-cleaner was installed correctly, run:

```bash
arxiv_latex_cleaner --help
```

This should display the help message with all available command-line options. If you see this output, the installation was successful.

Alternatively, you can check if the command exists in your system:

```bash
which arxiv_latex_cleaner
```

## Package Structure

When installed, the arxiv-latex-cleaner package has the following structure:

```mermaid
graph TD
    A["arxiv_latex_cleaner/"] --> B["__init__.py"]
    A --> C["__main__.py"]
    A --> D["arxiv_latex_cleaner.py"]
    A --> E["_version.py"]
    
    C --> F["Command-line Entry Point"]
    D --> G["Core Cleaning Logic"]
    E --> H["Version Information"]
    
    I["setup.py"] --> J["Package Distribution"]
    J --> K["arxiv_latex_cleaner Command"]
    K --> C
```

Sources: [setup.py:33-53]()

## Troubleshooting

If you encounter installation issues:

1. **Python Version:** Ensure you have Python 3.9 or newer installed:
   ```bash
   python --version
   ```

2. **Permission Issues:** If you get permission errors using pip, try:
   ```bash
   pip install --user arxiv-latex-cleaner
   ```
   
3. **Dependencies:** If dependencies fail to install, try installing them separately:
   ```bash
   pip install absl-py pillow pyyaml regex
   ```

4. **Path Issues:** If the command is not found after installation, ensure your Python scripts directory is in your PATH.

For more complex issues, see [Troubleshooting](#8).

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [arxiv_latex_cleaner/__main__.py](arxiv_latex_cleaner/__main__.py)

</details>



This guide provides comprehensive instructions for using the arxiv-latex-cleaner tool to prepare LaTeX projects for submission to arXiv. It covers basic usage, command-line options, configuration files, and common workflows. For installation instructions, please refer to [Installation](#2).

## Basic Usage

The arxiv-latex-cleaner tool helps you create a clean version of your LaTeX project suitable for arXiv submission. At its simplest, you can run:

```bash
arxiv_latex_cleaner /path/to/latex
```

This creates a cleaned version in a new folder named `/path/to/latex_arXiv/` with:
- All auxiliary files (.aux, .log, .out, etc.) removed
- All comments removed from LaTeX files
- Unused .tex files and images removed

For more complete cleaning with image resizing:

```bash
arxiv_latex_cleaner /path/to/latex --resize_images --im_size 500 --images_allowlist='{"images/important.png":1000}'
```

This command additionally resizes images to help meet arXiv's 50MB size limit, with exceptions for specific images.

## Command-Line Interface

The tool provides numerous options to customize the cleaning process:

### Input Specification

| Option | Description | Required |
|--------|-------------|----------|
| `input_folder` | Path to the folder containing your LaTeX project | Yes |

### Image Processing Options

| Option | Description | Default |
|--------|-------------|---------|
| `--resize_images` | Enable image resizing | False |
| `--im_size` | Maximum image size in pixels (longest side) | 500 |
| `--compress_pdf` | Enable PDF compression (Linux/Mac only) | False |
| `--pdf_im_resolution` | Resolution for PDF resampling in dpi | 500 |
| `--images_allowlist` | JSON dictionary of images with custom sizes | {} |

### Content Cleaning Options

| Option | Description | Default |
|--------|-------------|---------|
| `--keep_bib` | Preserve .bib files | False |
| `--commands_to_delete` | LaTeX commands to remove completely | [] |
| `--commands_only_to_delete` | Commands to remove while keeping their content | [] |
| `--environments_to_delete` | LaTeX environments to remove | [] |
| `--if_exceptions` | Exceptions for TeX conditional processing | [] |

### Special Features

| Option | Description | Default |
|--------|-------------|---------|
| `--use_external_tikz` | Folder with externalized TikZ figures | None |
| `--svg_inkscape` | Handle SVG files generated by Inkscape | "svg-inkscape" (when enabled) |

### Configuration and Debugging

| Option | Description | Default |
|--------|-------------|---------|
| `--config` | Path to YAML configuration file | None |
| `--verbose` | Enable detailed output logging | False |

Sources: [README.md:121-215](), [arxiv_latex_cleaner/__main__.py:31-208]()

## Using Configuration Files

For complex setups, you can use a YAML configuration file instead of lengthy command-line arguments:

```yaml
# Example cleaner_config.yaml
resize_images: true
im_size: 800
compress_pdf: true
pdf_im_resolution: 600
commands_to_delete:
  - todo
  - note
environments_to_delete:
  - comment
images_allowlist:
  "figures/important-diagram.png": 1200
  "images/photo.jpg": 1000
```

To use a configuration file:

```bash
arxiv_latex_cleaner /path/to/latex --config cleaner_config.yaml
```

The configuration file can contain any of the options available via command line. When both command-line arguments and a configuration file are provided, the command-line arguments take precedence through the `merge_args_into_config()` function.

### Configuration Processing Workflow

```mermaid
graph TD
    A["Command Line Arguments"] --> B["PARSER.parse_args()"]
    C["YAML Config File"] --> D["yaml.safe_load()"]
    B --> E["merge_args_into_config()"]
    D --> E
    E --> F["run_arxiv_cleaner()"]
    F --> G["Cleaned Output"]
```

Sources: [arxiv_latex_cleaner/__main__.py:193-230](), [README.md:14-18]()

## Common Usage Patterns

### Basic Cleaning Without Image Processing

```bash
arxiv_latex_cleaner /path/to/latex
```

Use this when your project is already under the size limit and you just need to remove comments and auxiliary files.

### Full Cleaning with Image Optimization

```bash
arxiv_latex_cleaner /path/to/latex --resize_images --im_size 500 --compress_pdf
```

This comprehensively reduces the submission size by resizing images and compressing PDFs.

### Custom Image Sizes for Specific Files

```bash
arxiv_latex_cleaner /path/to/latex --resize_images --im_size 500 --images_allowlist='{"images/important.png":1000,"figures/diagram.pdf":600}'
```

This maintains higher resolution for critical figures while reducing others.

### Removing Custom Commands

```bash
arxiv_latex_cleaner /path/to/latex --commands_to_delete todo note draft
```

This removes all instances of `\todo{}`, `\note{}`, and `\draft{}` from your LaTeX files.

### Preserving Command Content

```bash
arxiv_latex_cleaner /path/to/latex --commands_only_to_delete highlight color emphasis
```

This transforms `\highlight{important text}` to just `important text`.

### Working with TikZ Externalization

```bash
arxiv_latex_cleaner /path/to/latex --use_external_tikz tikz_exported
```

This replaces TikZ code with `\includegraphics` commands pointing to pre-compiled PDFs.

### SVG Handling with Inkscape

```bash
arxiv_latex_cleaner /path/to/latex --svg_inkscape
```

This processes SVG images included via `\includesvg`, replacing them with references to generated PDFs.

Sources: [README.md:77-94](), [arxiv_latex_cleaner/__main__.py:167-191]()

## End-to-End Cleaning Process

The following diagram illustrates how the tool processes your LaTeX project:

```mermaid
graph TD
    A["Input LaTeX Project"] --> B["run_arxiv_cleaner()"]
    
    B --> C["Text Processing"]
    C --> C1["remove_comments()"]
    C --> C2["remove_commands()"]
    C --> C3["remove_environments()"]
    C --> C4["clean_up_conditionals()"]
    
    B --> D["File Analysis"]
    D --> D1["find_root_tex_file()"]
    D --> D2["parse_for_includes()"]
    D --> D3["find_used_files()"]
    
    B --> E["Image Processing"]
    E --> E1{"resize_images?"}
    E1 -- "Yes" --> E2["resize_and_copy_images()"]
    E1 -- "No" --> E3["copy_only_used_files()"]
    
    B --> F["PDF Processing"]
    F --> F1{"compress_pdf?"}
    F1 -- "Yes" --> F2["compress_pdf_if_necessary()"]
    F1 -- "No" --> F3["copy_pdf_files()"]
    
    B --> G["Special Processing"]
    G --> G1["handle_tikz_externalization()"]
    G --> G2["handle_svg_inkscape()"]
    
    C1 --> H["Cleaned LaTeX Files"]
    C2 --> H
    C3 --> H
    C4 --> H
    
    D3 --> I["File Selection"]
    E2 --> J["Processed Images"]
    E3 --> J
    F2 --> K["Processed PDFs"]
    F3 --> K
    
    H --> L["Output Directory"]
    I --> L
    J --> L
    K --> L
    G1 --> L
    G2 --> L
```

This diagram shows how different components of your LaTeX project are processed by specific functions within the cleaning pipeline, from text processing to image handling to special features.

Sources: [README.md:49-75]()

## Special Features

### Pattern Replacements with Regular Expressions

The tool supports sophisticated pattern replacements using regular expressions. These can be defined in your configuration file:

```yaml
patterns:
  - pattern: '(?:\\figcomp{\s*)(?P<first>.*?)\s*}\s*{\s*(?P<second>.*?)\s*}\s*{\s*(?P<third>.*?)\s*}'
    insertion: '\parbox[c]{{ {second} \linewidth}} {{ \includegraphics[width= {third} \linewidth]{{figures/{first} }} }}'
    description: "Replace figcomp"
```

This example finds all `\figcomp{path}{w1}{w2}` commands and replaces them with `\parbox[c]{w1\linewidth}{\includegraphics[width=w2\linewidth]{figures/path}}`.

### TikZ Externalization

The TikZ externalization feature helps conceal TikZ source code in your submission:

1. It replaces `\begin{tikzpicture}...\end{tikzpicture}` environments with `\includegraphics` commands
2. It only affects environments preceded by `\tikzsetnextfilename{picture_name}`
3. It requires pre-compiled PDF versions of your TikZ figures

### SVG Processing

For projects using the `svg` package with Inkscape:

1. It replaces `\includesvg` commands with `\includeinkscape` commands
2. It references the PDF files generated by Inkscape
3. By default, it looks for these files in the `./svg-inkscape` directory

Sources: [README.md:77-118](), [arxiv_latex_cleaner/__main__.py:167-191]()

## Command-Line Processing Workflow

```mermaid
graph TD
    A["User Command"] --> B["__main__.py:PARSER.parse_args()"]
    B --> C{"Config file specified?"}
    
    C -- "Yes" --> D["Load YAML config"]
    D --> E["merge_args_into_config()"]
    E --> F["run_arxiv_cleaner()"]
    
    C -- "No" --> F
    
    F --> G["Create output directory"]
    F --> H["Process LaTeX files"]
    F --> I["Handle images and PDFs"]
    F --> J["Copy selected files"]
    
    G --> K["input_folder_arXiv/"]
    H --> K
    I --> K
    J --> K
```

This diagram illustrates how command-line arguments flow through the program, from parsing to configuration merging to the actual cleaning process.

Sources: [arxiv_latex_cleaner/__main__.py:210-230]()

## Key Tips for Effective Usage

1. **Start simple** then add options as needed: Begin with basic cleaning and only add image resizing if your submission exceeds 10MB
2. **Use the verbose flag** for troubleshooting: `--verbose` provides detailed information about what files are being processed
3. **Adjust image sizes incrementally**: Start with a higher `--im_size` value and reduce it if your submission is still too large
4. **Check the output thoroughly**: Always verify that the cleaned version maintains the correct formatting and appearance
5. **Use configuration files for complex setups**: Save your preferred settings in a YAML file for easy reuse across projects

By following this guide, you should be able to efficiently prepare your LaTeX projects for arXiv submission, ensuring they meet size requirements while maintaining essential content and formatting.

---

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [arxiv_latex_cleaner/__main__.py](arxiv_latex_cleaner/__main__.py)

</details>



This document describes the command-line interface for the arxiv-latex-cleaner tool, which allows users to interact with the cleaning functionality through terminal commands. For information about using configuration files instead of or alongside command-line arguments, see [Configuration File](#3.2).

## Overview

The arxiv-latex-cleaner tool provides a command-line interface that allows users to specify various cleaning operations and parameters. The interface is implemented in the [`__main__.py`](arxiv_latex_cleaner/__main__.py) file, which defines all available arguments and handles their processing.

```mermaid
flowchart TD
    User["User"] -- "Invokes command" --> CLI["Command-Line Interface"]
    CLI -- "Parses arguments" --> Parser["ArgumentParser"]
    Parser -- "Produces" --> Args["Parsed Arguments"]
    Config["Config File (Optional)"] -- "Loaded if specified" --> ConfigMerge["merge_args_into_config()"]
    Args -- "Combined with" --> ConfigMerge
    ConfigMerge -- "Produces" --> FinalArgs["Final Configuration"]
    FinalArgs -- "Passed to" --> Cleaner["run_arxiv_cleaner()"]
    Cleaner -- "Returns" --> CleanedProject["Cleaned LaTeX Project"]
```

Sources: [arxiv_latex_cleaner/__main__.py:11-230](arxiv_latex_cleaner/__main__.py:11-230)

## Basic Usage

The basic command syntax is:

```
arxiv_latex_cleaner [options] input_folder
```

Where `input_folder` is the path to the directory containing your LaTeX project, and `[options]` are the various command-line arguments described below.

Sources: [README.md:10-12](README.md:10-12), [arxiv_latex_cleaner/__main__.py:31-43](arxiv_latex_cleaner/__main__.py:31-43)

## Command-Line Arguments

### Required Arguments

| Argument | Description |
|----------|-------------|
| `input_folder` | Path to the directory containing your LaTeX project files |

### Optional Arguments

#### General Options

| Argument | Default | Description |
|----------|---------|-------------|
| `-h`, `--help` | - | Display help message and exit |
| `--verbose` | False | Enable detailed output logging |
| `--config CONFIG` | None | Path to YAML configuration file |

#### Image Processing Options

| Argument | Default | Description |
|----------|---------|-------------|
| `--resize_images` | False | Enable image resizing |
| `--im_size IM_SIZE` | 500 | Maximum size in pixels (longest side) for images |
| `--images_allowlist IMAGES_ALLOWLIST` | {} | Dictionary of image paths and their custom sizes |

#### PDF Processing Options

| Argument | Default | Description |
|----------|---------|-------------|
| `--compress_pdf` | False | Enable PDF compression using ghostscript |
| `--pdf_im_resolution PDF_IM_RESOLUTION` | 500 | Resolution in DPI for resampling PDF images |

#### LaTeX Content Cleaning Options

| Argument | Default | Description |
|----------|---------|-------------|
| `--keep_bib` | False | Preserve BIB files in the output |
| `--commands_to_delete COMMANDS_TO_DELETE` | [] | List of LaTeX commands to remove completely |
| `--commands_only_to_delete COMMANDS_ONLY_TO_DELETE` | [] | LaTeX commands to remove while keeping their content |
| `--environments_to_delete ENVIRONMENTS_TO_DELETE` | [] | LaTeX environments to remove |
| `--if_exceptions IF_EXCEPTIONS` | [] | Exceptions to the TeX conditional simplification logic |

#### Special Features

| Argument | Default | Description |
|----------|---------|-------------|
| `--use_external_tikz USE_EXTERNAL_TIKZ` | None | Folder containing externalized TikZ figures |
| `--svg_inkscape [SVG_INKSCAPE]` | None | Include PDF files generated by Inkscape |

Sources: [arxiv_latex_cleaner/__main__.py:31-208](arxiv_latex_cleaner/__main__.py:31-208), [README.md:123-214](README.md:123-214)

## Command-Line Argument Categories

```mermaid
flowchart TD
    CLI["arxiv_latex_cleaner CLI"] --> Required["Required Arguments"]
    CLI --> Optional["Optional Arguments"]
    
    Required --> InputFolder["input_folder"]
    
    Optional --> General["General Options"]
    Optional --> Images["Image Options"]
    Optional --> PDFs["PDF Options"]
    Optional --> LaTeX["LaTeX Content Options"]
    Optional --> Special["Special Features"]
    
    General --> Help["--help"]
    General --> Verbose["--verbose"]
    General --> Config["--config"]
    
    Images --> ResizeImages["--resize_images"]
    Images --> ImSize["--im_size"]
    Images --> ImagesAllowlist["--images_allowlist"]
    
    PDFs --> CompressPDF["--compress_pdf"]
    PDFs --> PDFImResolution["--pdf_im_resolution"]
    
    LaTeX --> KeepBib["--keep_bib"]
    LaTeX --> CommandsToDelete["--commands_to_delete"]
    LaTeX --> CommandsOnlyToDelete["--commands_only_to_delete"]
    LaTeX --> EnvironmentsToDelete["--environments_to_delete"]
    LaTeX --> IfExceptions["--if_exceptions"]
    
    Special --> UseExternalTikz["--use_external_tikz"]
    Special --> SVGInkscape["--svg_inkscape"]
```

Sources: [arxiv_latex_cleaner/__main__.py:31-208](arxiv_latex_cleaner/__main__.py:31-208)

## Detailed Description of Arguments

### Required Arguments

#### `input_folder`

Path to the directory containing your LaTeX project. This is the only required argument and must be provided as the last positional argument (not immediately following certain option flags).

### Optional Arguments

#### General Options

- **`-h`, `--help`**: Displays the help message with information about all available command-line arguments.

- **`--verbose`**: Enables detailed logging output during execution. When this flag is present, the logging level is set to INFO; otherwise, it's set to ERROR.

- **`--config CONFIG`**: Specifies a YAML configuration file to load settings from. If command-line arguments are also provided, they will override the corresponding settings from the config file.

#### Image Processing Options

- **`--resize_images`**: When this flag is present, images in the project will be resized according to the specified size limit.

- **`--im_size IM_SIZE`**: Sets the maximum size (in pixels, along the longest side) for resized images. The default is 500 pixels. This helps reduce the total size of the submission to fit within arXiv's 10MB limit.

- **`--images_allowlist IMAGES_ALLOWLIST`**: A JSON dictionary specifying custom sizes for specific images. For example: `--images_allowlist='{"images/im.png":2000}'`. This allows certain important images to be kept at higher resolution than the global setting.

#### PDF Processing Options

- **`--compress_pdf`**: Enables compression of PDF files using ghostscript. This feature is only available on Linux and Mac systems.

- **`--pdf_im_resolution PDF_IM_RESOLUTION`**: Sets the resolution (in DPI) for resampling PDF images during compression. The default is 500 DPI.

#### LaTeX Content Cleaning Options

- **`--keep_bib`**: By default, the tool removes BIB files in the output. When this flag is present, BIB files are preserved.

- **`--commands_to_delete COMMANDS_TO_DELETE`**: A list of LaTeX commands that should be completely removed from the source. For example, `--commands_to_delete todo1 todo2` will remove all occurrences of `\todo1{}` and `\todo2{}`.

- **`--commands_only_to_delete COMMANDS_ONLY_TO_DELETE`**: Similar to `--commands_to_delete`, but preserves the content wrapped by the commands. This is useful for removing formatting commands while keeping the text they contain.

- **`--environments_to_delete ENVIRONMENTS_TO_DELETE`**: A list of LaTeX environments that should be removed from the source. For example, `--environments_to_delete note` will remove all occurrences of `\begin{note}...\end{note}`.

- **`--if_exceptions IF_EXCEPTIONS`**: A list of command names that start with "if" but are not TeX primitive conditionals. By default, the tool simplifies TeX conditionals by keeping true branches and removing false branches. This option allows you to specify exceptions to this rule.

#### Special Features

- **`--use_external_tikz USE_EXTERNAL_TIKZ`**: Specifies a folder (relative to the input folder) containing externalized TikZ figures in PDF format. This is used to replace TikZ environments with `\includegraphics` commands.

- **`--svg_inkscape [SVG_INKSCAPE]`**: Enables handling of SVG files included via the `\includesvg` command from the `svg` package. The tool replaces these with `\includeinkscape` commands pointing to generated PDF_TEX files. If a value is provided, it specifies the path (relative to the input folder) where these files are located; otherwise, the default path "./svg-inkscape" is used.

Sources: [arxiv_latex_cleaner/__main__.py:31-208](arxiv_latex_cleaner/__main__.py:31-208), [README.md:123-214](README.md:123-214)

## Command Line Parsing Process

```mermaid
sequenceDiagram
    participant User as "User"
    participant CLI as "Command Line"
    participant Parser as "ArgumentParser"
    participant Config as "Config File Handler"
    participant Cleaner as "run_arxiv_cleaner()"
    
    User->>CLI: Enter command with arguments
    CLI->>Parser: Parse arguments
    Parser->>CLI: Return parsed arguments
    
    alt Config file specified
        CLI->>Config: Read YAML config file
        Config->>CLI: Return config parameters
        CLI->>Config: merge_args_into_config()
        Config->>CLI: Return merged parameters
    end
    
    CLI->>CLI: Set logging level based on --verbose flag
    CLI->>Cleaner: Pass final arguments
    Cleaner->>User: Return cleaned project
```

Sources: [arxiv_latex_cleaner/__main__.py:209-230](arxiv_latex_cleaner/__main__.py:209-230)

## Usage Examples

### Basic Usage

Clean a LaTeX project without any additional options:

```bash
arxiv_latex_cleaner /path/to/latex
```

This will create a new directory `/path/to/latex_arXiv/` with the cleaned project.

### Image Processing Example

Resize images to a maximum of 800 pixels on the longest side:

```bash
arxiv_latex_cleaner /path/to/latex --resize_images --im_size 800
```

### Image Allowlist Example

Resize most images to 500 pixels, but keep specific images at higher resolution:

```bash
arxiv_latex_cleaner /path/to/latex --resize_images --im_size 500 --images_allowlist='{"figures/important_diagram.png":2000,"figures/detailed_plot.pdf":1200}'
```

### LaTeX Content Cleaning Example

Remove custom todo commands and comment environments:

```bash
arxiv_latex_cleaner /path/to/latex --commands_to_delete todo note fixme --environments_to_delete comment draft
```

### Using a Configuration File

Use settings from a YAML configuration file:

```bash
arxiv_latex_cleaner /path/to/latex --config cleaner_config.yaml
```

### Complete Example

A more complex example using multiple options:

```bash
arxiv_latex_cleaner /path/to/latex --resize_images --im_size 600 --compress_pdf --pdf_im_resolution 300 --commands_to_delete todo note --environments_to_delete comment draft --use_external_tikz figures/tikz --verbose
```

Sources: [README.md:8-18](README.md:8-18), [arxiv_latex_cleaner/__main__.py:11-230](arxiv_latex_cleaner/__main__.py:11-230)

## Integration with Configuration Files

The command-line interface can be used in conjunction with configuration files. When both are used, the process is as follows:

1. The command-line arguments are parsed first
2. If a configuration file is specified with `--config`, it is loaded
3. The `merge_args_into_config()` function combines the settings from both sources
4. Command-line arguments take precedence over configuration file settings

This allows for a hybrid approach where common settings are stored in a configuration file, and specific overrides are provided via command-line arguments.

For more detailed information about configuration files, see [Configuration File](#3.2).

Sources: [arxiv_latex_cleaner/__main__.py:193-223](arxiv_latex_cleaner/__main__.py:193-223), [README.md:13-18](README.md:13-18)

---

# Page: Configuration File

# Configuration File

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [arxiv_latex_cleaner/__main__.py](arxiv_latex_cleaner/__main__.py)
- [cleaner_config.yaml](cleaner_config.yaml)

</details>



## Purpose and Scope

This page explains how to use YAML configuration files with the arxiv-latex-cleaner tool to manage cleaning settings. Configuration files provide a convenient way to store and reuse complex settings, especially for projects that require specific cleaning rules or pattern replacements.

For information about command-line arguments that can also be used to configure the tool, see [Command-Line Interface](#3.1).

## Overview

Instead of specifying multiple command-line arguments, you can consolidate all settings in a YAML configuration file and reference it with the `--config` option:

```bash
arxiv_latex_cleaner /path/to/latex --config cleaner_config.yaml
```

This approach is particularly useful for:
- Reusing the same configuration across multiple cleaning operations
- Defining complex regex pattern replacements
- Managing long lists of commands or environments to delete
- Setting up project-specific cleaning rules

Sources: [README.md:14-18](), [README.md:210-214]()

## Configuration File Structure

The configuration file uses YAML format and can contain all the settings available via command-line arguments, plus some additional features like pattern replacements.

```mermaid
flowchart TD
    A["Configuration File"] --> B["Basic Options"]
    A --> C["Pattern Replacements"]
    A --> D["Commands to Delete"]
    A --> E["Commands Only to Delete"]
    A --> F["Environments to Delete"]
    A --> G["Special Features"]
    
    B --> B1["resize_images: true/false"]
    B --> B2["im_size: pixels"]
    B --> B3["compress_pdf: true/false"]
    B --> B4["keep_bib: true/false"]
    B --> B5["verbose: true/false"]
    
    C --> C1["patterns_and_insertions: list"]
    
    D --> D1["commands_to_delete: list"]
    
    E --> E1["commands_only_to_delete: list"]
    
    F --> F1["environments_to_delete: list"]
    
    G --> G1["use_external_tikz: path"]
    G --> G2["svg_inkscape: path"]
```

**Configuration File Structure Diagram**

Sources: [cleaner_config.yaml:1-23](), [__main__.py:212-225]()

## Loading and Merging Configuration

When you specify a configuration file with the `--config` option, the arxiv-latex-cleaner performs the following process:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "Command Line Interface"
    participant YAML as "YAML Parser"
    participant Merger as "merge_args_into_config()"
    participant Cleaner as "run_arxiv_cleaner()"
    
    User->>CLI: arxiv_latex_cleaner input_folder --config file.yaml [options]
    CLI->>YAML: Load config file
    YAML->>CLI: Return config_params
    CLI->>Merger: merge_args_into_config(args, config_params)
    Merger->>CLI: Return final_args
    CLI->>Cleaner: run_arxiv_cleaner(final_args)
    Note over CLI,Cleaner: If config file specified in command line doesn't exist, ignores it and uses command line args only
```

**Configuration Loading Sequence Diagram**

The configuration file is loaded first, then any command-line arguments are applied on top, overriding any conflicting settings from the file.

Sources: [__main__.py:212-225](), [__main__.py:230]()

## Basic Configuration Options

The following basic options can be specified in the configuration file:

| Option | Type | Description | Default |
|--------|------|-------------|---------|
| `resize_images` | boolean | Whether to resize images | `false` |
| `im_size` | integer | Image size in pixels (longest side) | `500` |
| `compress_pdf` | boolean | Whether to compress PDF files | `false` |
| `pdf_im_resolution` | integer | Resolution for PDF resampling (dpi) | `500` |
| `images_allowlist` | dict | Images excluded from global resizing with custom sizes | `{}` |
| `keep_bib` | boolean | Whether to keep .bib files | `false` |
| `verbose` | boolean | Enable detailed output | `false` |

Example basic configuration:

```yaml
resize_images: true
im_size: 800
compress_pdf: true
pdf_im_resolution: 300
keep_bib: true
verbose: false
```

Sources: [__main__.py:39-208](), [cleaner_config.yaml:19]()

## Commands and Environments to Delete

You can specify which LaTeX commands and environments should be deleted during the cleaning process:

```yaml
commands_to_delete:
  - "todo"
  - "comment"
  - "highlight"

commands_only_to_delete:
  - "textcolor"
  - "textbf"
  - "emph"

environments_to_delete:
  - "comment"
  - "draft"
  - "notes"
```

- `commands_to_delete`: Commands and their content will be completely removed
- `commands_only_to_delete`: Commands will be removed but their content preserved
- `environments_to_delete`: Environments and their content will be removed

Sources: [cleaner_config.yaml:20-22](), [__main__.py:92-136]()

## Pattern Replacements

One of the most powerful features available through the configuration file is the ability to define custom pattern replacements using regular expressions:

```mermaid
flowchart LR
    A["LaTeX Source"] --> B["Pattern Matching"]
    B -- "Matches Pattern" --> C["Capture Groups"]
    C --> D["Template Filling"]
    D --> E["Replacement"]
    E --> F["Modified LaTeX"]
    B -- "No Match" --> F
```

**Pattern Replacement Process Diagram**

The `patterns_and_insertions` configuration option allows you to define a list of pattern replacement rules, each with:

- `pattern`: A regular expression pattern with named capture groups
- `insertion`: A template string that will replace the matched pattern
- `description`: Optional description of what the replacement does
- `strip_whitespace`: Optional flag to control whitespace handling (default: `y`)

Example:

```yaml
patterns_and_insertions:
  - pattern: '(?:\\figcomp{\s*)(?P<first>.*?)\s*}\s*{\s*(?P<second>.*?)\s*}\s*{\s*(?P<third>.*?)\s*}'
    insertion: '\parbox[c]{{ {second} \linewidth}} {{ \includegraphics[width= {third} \linewidth]{{figures/{first} }} }}'
    description: "Replace figcomp"
    # strip_whitespace: n  # Uncomment to disable whitespace stripping
```

This example will find all occurrences of `\figcomp{path}{w1}{w2}` and replace them with `\parbox[c]{w1\linewidth}{\includegraphics[width=w2\linewidth]{figures/path}}`.

Notes:
- The pattern uses Python's regular expression syntax with named capture groups
- Use double braces `{{` and `}}` to escape literal braces in the insertion template
- Named capture groups from the pattern are referenced in the insertion template

Sources: [cleaner_config.yaml:1-18](), [README.md:95-118]()

## Special Features Configuration

### External TikZ Figures

To replace TikZ environments with pre-compiled PDF figures:

```yaml
use_external_tikz: "tikz-figures"
```

This setting specifies the folder (relative to the input folder) containing externalized TikZ figures in PDF format. The tool will replace TikZ environments with `\includegraphics` commands pointing to these PDFs.

### SVG Inkscape Support

To handle SVG figures processed by Inkscape:

```yaml
svg_inkscape: "svg-inkscape"  # Default path if enabled without a value
```

This setting enables support for SVG files included with the `\includesvg` command from the `svg` package, replacing them with `\includeinkscape` commands pointing to the generated PDF files.

Sources: [__main__.py:167-191]()

## Complete Example Configuration

Below is a comprehensive example of a configuration file with various settings:

```yaml
# Basic settings
resize_images: true
im_size: 800
compress_pdf: true
pdf_im_resolution: 300
keep_bib: true
verbose: false

# Image allowlist (custom sizes for specific images)
images_allowlist:
  "figures/important-diagram.png": 1200
  "figures/chart.pdf": 600

# Commands and environments to delete
commands_to_delete:
  - "todo"
  - "draft"
commands_only_to_delete:
  - "textcolor"
environments_to_delete:
  - "comment"
  - "notes"

# Conditional handling exceptions
if_exceptions:
  - "iffootnote"
  - "ifexample"

# Special features
use_external_tikz: "tikz-figures"
svg_inkscape: "svg-inkscape"

# Pattern replacements
patterns_and_insertions:
  - pattern: '(?:\\figcomp{\s*)(?P<first>.*?)\s*}\s*{\s*(?P<second>.*?)\s*}\s*{\s*(?P<third>.*?)\s*}'
    insertion: '\parbox[c]{{ {second} \linewidth}} {{ \includegraphics[width= {third} \linewidth]{{figures/{first} }} }}'
    description: "Replace figcomp command"
  
  - pattern: '(?:\\customref{\s*)(?P<label>.*?)\s*}'
    insertion: 'Section~\\ref{sec:{label}}'
    description: "Replace customref with section references"
```

Sources: [cleaner_config.yaml:1-23](), [README.md:95-118](), [__main__.py:39-208]()

## Command Line Integration

When using both a configuration file and command-line arguments, the command-line arguments take precedence and override the corresponding settings in the configuration file:

```mermaid
flowchart TD
    A["Configuration File"] --> C["Merged Configuration"]
    B["Command Line Arguments"] --> C
    C --> D["run_arxiv_cleaner()"]
    
    style A fill:#ddd,stroke:#333
    style B fill:#ddd,stroke:#333
    style C fill:#ddd,stroke:#333
    style D fill:#ddd,stroke:#333
    
    subgraph "Priority"
        direction TB
        E["Command Line Arguments (Higher Priority)"]
        F["Configuration File (Lower Priority)"]
    end
```

**Configuration Precedence Diagram**

For example, if your configuration file specifies `im_size: 800` but you run the command with `--im_size 500`, the final value used will be `500`.

This allows you to maintain a base configuration file while occasionally overriding specific settings for particular runs.

Sources: [__main__.py:196-200](), [__main__.py:212-225]()

---

# Page: System Architecture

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

# Page: Core Cleaning Process

# Core Cleaning Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [arxiv_latex_cleaner/arxiv_latex_cleaner.py](arxiv_latex_cleaner/arxiv_latex_cleaner.py)

</details>



## Purpose and Scope

This document describes the core cleaning process of the arXiv LaTeX Cleaner tool. It explains the main pipeline that orchestrates the cleaning of LaTeX projects, from input parsing to output generation. The process includes file classification, processing of LaTeX files, reference tracking, and handling of images and other assets.

For details on specific LaTeX text processing functions, see [LaTeX Processing Functions](#4.2). For information on image and PDF processing, see [Image and PDF Processing](#4.3). For file selection logic, see [File Selection Logic](#4.4).

## Process Overview

The arXiv LaTeX Cleaner follows a structured process to transform a LaTeX project into an arXiv-ready submission. The core of this process is orchestrated by the `run_arxiv_cleaner` function.

```mermaid
flowchart TD
    A["Input Project"] --> B["Parameter Setup"]
    B --> C["Create Output Folder"]
    C --> D["Split Files by Type/Location"]
    D --> E["Read All TeX Files"]
    E --> F["Process TeX Content"]
    F --> G["Track File References"]
    G --> H["Apply Pattern Replacements"]
    H --> I["Write Modified TeX Files"]
    I --> J["Copy Referenced Non-TeX Files"]
    J --> K["Resize and Copy Referenced Images"]
    K --> L["Output Project"]

    classDef process fill:#ffffff,stroke:#000000
    class A,B,C,D,E,F,G,H,I,J,K,L process
```

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:754-864]()

## Main Cleaning Function

The main cleaning function `run_arxiv_cleaner` in `arxiv_latex_cleaner.py` is the entry point for the entire cleaning process. It takes a parameters dictionary that controls the behavior of the cleaner.

```mermaid
flowchart TD
    A["run_arxiv_cleaner()"] --> B["Setup File Patterns"]
    B --> C["Create Output Folder"]
    C --> D["Handle ZIP Input"]
    D --> E["Split All Files"]
    E --> F["Read TeX Content"]
    
    F --> G["Remove Comments\nand Commands"]
    G --> H["Replace SVG Includes"]
    H --> I["Replace TikZ Pictures"]
    I --> J["Track Referenced Files"]
    J --> K["Apply Pattern Replacements"]
    
    K --> L["Write Modified TeX Files"]
    L --> M["Copy Referenced Non-TeX Files"]
    M --> N["Copy Non-TeX Root Files"]
    N --> O["Resize and Copy Figures"]

    classDef func fill:#ffffff,stroke:#000000
    class A,B,C,D,E,F,G,H,I,J,K,L,M,N,O func
```

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:754-864]()

## File Classification System

The cleaning process begins by classifying all files in the input project into different categories using the `_split_all_files` function. This classification determines how each file will be processed.

```mermaid
flowchart TD
    A["_split_all_files()"] --> B["all files"]
    B --> C["in_root"]
    B --> D["not_in_root"]
    
    C --> E["to_copy_in_root"]
    D --> F["to_copy_not_in_root"]
    
    E --> G["tex_in_root"]
    E --> H["non_tex_in_root"]
    
    F --> I["tex_not_in_root"]
    F --> J["non_tex_not_in_root"]
    
    B --> K["figures"]
    B --> L["external_tikz_figures"]
    B --> M["svg_inkscape"]

    classDef category fill:#ffffff,stroke:#000000
    class A,B,C,D,E,F,G,H,I,J,K,L,M category
```

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:687-743]()

The file classification system uses the following categories:

| Category | Description |
|----------|-------------|
| `all` | All files in the input folder (excluding `.git` directory) |
| `in_root` | Files in the root directory |
| `not_in_root` | Files in subdirectories |
| `to_copy_in_root` | Files in root to be copied (excluding files matching deletion patterns) |
| `to_copy_not_in_root` | Files in subdirectories to be copied |
| `tex_in_root` | TeX files in root directory |
| `tex_not_in_root` | TeX files in subdirectories |
| `non_tex_in_root` | Non-TeX files in root directory |
| `non_tex_not_in_root` | Non-TeX files in subdirectories |
| `figures` | Files matching figure patterns (e.g., `.png`, `.jpg`, `.pdf`) |
| `external_tikz_figures` | TikZ figures to be included |
| `svg_inkscape` | SVG files processed with Inkscape |

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:687-743]()

## TeX Content Processing

The cleaner processes TeX content in multiple steps to remove unnecessary elements and simplify the document.

```mermaid
flowchart LR
    A["Original TeX"] --> B["_remove_comments_and_commands_to_delete()"]
    B --> C["_replace_includesvg()"]
    C --> D["_replace_tikzpictures()"]
    D --> E["_find_and_replace_patterns()"]
    E --> F["Cleaned TeX"]

    classDef process fill:#ffffff,stroke:#000000
    class A,B,C,D,E,F process
```

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:817-846]()

### Comment and Command Removal

The function `_remove_comments_and_commands_to_delete` processes TeX content to:

1. Remove inline comments using `_remove_comments_inline`
2. Remove comment environments using `_remove_environment`
3. Simplify conditional blocks using `_simplify_conditional_blocks`
4. Remove specified environments using `_remove_environment`
5. Remove specified commands using `_remove_command`

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:447-460]()

### Special Content Processing

The cleaner includes specialized processors for certain LaTeX constructs:

1. **SVG Processing**: The `_replace_includesvg` function replaces `\includesvg` commands with `\includeinkscape` commands that reference the PDF_TeX versions of SVG files.

2. **TikZ Processing**: The `_replace_tikzpictures` function replaces TikZ picture environments with `\includegraphics` commands that reference pre-compiled PDF versions of the TikZ pictures.

3. **Pattern Replacements**: The `_find_and_replace_patterns` function applies custom regex pattern replacements specified in the configuration.

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:489-509](), [arxiv_latex_cleaner/arxiv_latex_cleaner.py:463-486](), [arxiv_latex_cleaner/arxiv_latex_cleaner.py:895-928]()

## Reference Tracking

The cleaner uses a reference tracking system to determine which files should be included in the output.

```mermaid
flowchart TD
    A["TeX Content"] --> B["_keep_only_referenced_tex()"]
    B --> C["Referenced TeX Files"]
    
    A --> D["_keep_only_referenced()"]
    D --> E["Referenced Non-TeX Files"]
    
    A --> F["_keep_only_referenced()"]
    F --> G["Referenced Figures"]
    
    C --> H["_add_root_tex_files()"]
    H --> I["Final TeX Files to Copy"]

    classDef process fill:#ffffff,stroke:#000000
    class A,B,C,D,E,F,G,H,I process
```

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:837-838](), [arxiv_latex_cleaner/arxiv_latex_cleaner.py:857-862]()

### TeX File References

The `_keep_only_referenced_tex` function identifies which TeX files are referenced by other TeX files. It performs multiple iterations until a fixed point is reached to handle indirect references.

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:654-674]()

### Non-TeX File References

The `_keep_only_referenced` function identifies which non-TeX files (including images) are referenced in the TeX content. It can operate in two modes:

1. **Strict mode**: Requires exact filename matches including path and extension
2. **Non-strict mode**: Makes path prefixes and extensions optional, allowing more flexible matching

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:642-651](), [arxiv_latex_cleaner/arxiv_latex_cleaner.py:600-640]()

## Output Generation

The final phase of the cleaning process generates the output files:

```mermaid
flowchart TD
    A["Modified TeX Content"] --> B["_write_file_content()"]
    B --> C["TeX Files in Output"]
    
    D["Referenced Non-TeX Files"] --> E["_copy_file()"]
    E --> F["Non-TeX Files in Output"]
    
    G["Referenced Figures"] --> H["_resize_and_copy_figure()"]
    H --> I["Processed Figures in Output"]

    classDef process fill:#ffffff,stroke:#000000
    class A,B,C,D,E,F,G,H,I process
```

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:849-852](), [arxiv_latex_cleaner/arxiv_latex_cleaner.py:857-862]()

### File Writing

The cleaner writes the modified TeX content to the output folder using `_write_file_content`. It also copies non-TeX files using `_copy_file` and processes referenced figures using `_resize_and_copy_figure`.

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:441-444](), [arxiv_latex_cleaner/arxiv_latex_cleaner.py:97-104](), [arxiv_latex_cleaner/arxiv_latex_cleaner.py:512-550]()

## Default File Patterns

The cleaner uses the following default patterns for file handling:

### Files to Delete

By default, the cleaner removes the following file types:

```
.aux, .sh, .blg, .brf, .log, .out, .ps, .dvi, .synctex.gz, ~, .backup,
.gitignore, .DS_Store, .svg, .idea, .dpth, .md5, .dep, .auxlock, .fls, .fdb_latexmk
```

If `keep_bib` is not enabled, `.bib` files will also be removed.

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:757-782]()

### Figures to Process

The cleaner processes the following figure types:

```
.png, .jpg, .jpeg, .pdf
```

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:786-791]()

## Error Handling

The cleaner includes several error handling mechanisms:

1. **Conditional Block Handling**: If malformed conditional blocks are detected, the cleaner will print a warning and leave the conditional blocks untouched.

2. **PDF Processing Timeout**: When compressing PDF files, a timeout is set to prevent the process from hanging if GhostScript encounters an issue.

3. **ZIP File Processing**: When processing ZIP files, a temporary directory is created and then cleaned up when processing is complete.

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:181-330](), [arxiv_latex_cleaner/arxiv_latex_cleaner.py:553-570](), [arxiv_latex_cleaner/arxiv_latex_cleaner.py:797-807]()

## Integration with Configuration System

The core cleaning process integrates with the configuration system through the `parameters` dictionary. This dictionary contains all configuration options, including:

- Input and output folders
- Commands and environments to delete
- Image sizing and compression options
- Custom pattern replacements
- File handling preferences

The configuration can come from command-line arguments, a YAML configuration file, or a combination of both, merged using the `merge_args_into_config` function.

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:876-892]()

---

# Page: LaTeX Processing Functions

# LaTeX Processing Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [arxiv_latex_cleaner/arxiv_latex_cleaner.py](arxiv_latex_cleaner/arxiv_latex_cleaner.py)
- [arxiv_latex_cleaner/tests/arxiv_latex_cleaner_test.py](arxiv_latex_cleaner/tests/arxiv_latex_cleaner_test.py)

</details>



## Purpose and Scope

This page documents the LaTeX processing functions used by the arxiv-latex-cleaner tool to transform LaTeX content before submission to arXiv. These functions handle operations such as removing comments, deleting specific commands, removing environments, simplifying conditional blocks, and performing pattern replacements. For information about image and PDF processing, see [Image and PDF Processing](#4.3). For file selection logic, see [File Selection Logic](#4.4).

## Processing Overview

LaTeX processing happens during the cleaning pipeline and is one of the core functionalities of the arxiv-latex-cleaner tool.

```mermaid
flowchart TD
    A["LaTeX Files"] --> B["_remove_comments_and_commands_to_delete()"]
    B --> C["_remove_comments_inline()"]
    B --> D["_remove_environment()"]
    B --> E["_simplify_conditional_blocks()"]
    B --> F["_remove_command()"]
    G["Pattern Replacements"] --> H["_find_and_replace_patterns()"]
    I["TikZ Pictures"] --> J["_replace_tikzpictures()"]
    K["SVG Graphics"] --> L["_replace_includesvg()"]
    A --> G
    A --> I
    A --> K
    C & D & E & F --> M["Cleaned LaTeX Files"]
    H --> M
    J --> M
    L --> M
```

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:447-459](), [arxiv_latex_cleaner/arxiv_latex_cleaner.py:817-835]()

## Comment Processing

Comments in LaTeX are removed through the `_remove_comments_inline` function which handles standard LaTeX comments (lines starting with `%`) and inline comments.

```mermaid
flowchart TD
    A["LaTeX Line"] --> B{"Starts with % (after whitespace)?"}
    B -- Yes --> C["Return empty string"]
    B -- No --> D{"Contains URL?"}
    D -- Yes --> E["Split by URL patterns"]
    D -- No --> F{"Contains % not in URL?"}
    F -- Yes --> G["Keep text before %, add newline"]
    F -- No --> H["Keep entire line"]
    E --> I["Process non-URL segments"]
    I --> J["Join segments"]
    G & H & J --> K["Processed Line"]
```

Special considerations:
- Comments marked with `%auto-ignore` are preserved
- Percent signs inside `\url{}` commands are not treated as comment markers
- Ensures processed text ends with a newline

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:373-411](), [arxiv_latex_cleaner/tests/arxiv_latex_cleaner_test.py:270-320]()

## Environment Removal

The `_remove_environment` function removes entire LaTeX environments based on their type.

```mermaid
flowchart LR
    A["LaTeX Content"] --> B["Regex Pattern: \begin{environment}...\end{environment}"]
    B --> C["Remove Matching Text"]
    C --> D["Cleaned LaTeX Content"]
```

By default, the tool removes the `comment` environment. Additional environments can be specified through the `environments_to_delete` parameter.

Example:
```
\begin{comment}
This text will be removed
\end{comment}
```

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:169-177](), [arxiv_latex_cleaner/tests/arxiv_latex_cleaner_test.py:417-436]()

## Command Processing

The `_remove_command` function removes LaTeX commands matching a specified pattern. It can either remove the entire command or keep the content inside the command's curly braces.

```mermaid
flowchart TD
    A["LaTeX Content"] --> B["Find Command Pattern: \command{...}"]
    B --> C{"Keep Text?"}
    C -- Yes --> D["Extract Text Inside Braces"]
    C -- No --> E["Replace with Empty String or %"]
    D & E --> F["Check for Nested Commands"]
    F --> G["Apply Replacements"]
    G --> H["Cleaned LaTeX Content"]
```

Key features:
- Handles nested commands when `keep_text=True`
- Preserves document structure by adding `%` when removing commands at line ends
- Supports commands with optional arguments like `\command[opt]{arg}`
- Uses regex with balanced braces matching

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:107-166](), [arxiv_latex_cleaner/tests/arxiv_latex_cleaner_test.py:322-414]()

## Commands Configuration

The arxiv-latex-cleaner tool processes two types of command removals:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `commands_to_delete` | `['mytodo']` (default) | Commands to completely remove including their content |
| `commands_only_to_delete` | Empty by default | Commands to remove while preserving their content |

For example:
- With `commands_to_delete = ['todo']`, `\todo{Fix this}` becomes empty
- With `commands_only_to_delete = ['emph']`, `\emph{Important text}` becomes `Important text`

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:456-459](), [arxiv_latex_cleaner/tests/arxiv_latex_cleaner_test.py:929-934]()

## Conditional Block Processing

The `_simplify_conditional_blocks` function handles LaTeX conditional blocks using `\if...`, `\else`, and `\fi` commands. It reduces conditional expressions to their evaluated form.

```mermaid
flowchart TD
    A["LaTeX Content"] --> B["Parse Conditional Tree"]
    B --> C{"Conditional Type"}
    C -- "\iffalse or \if0" --> D["Remove Block or Keep Else Branch"]
    C -- "\iftrue or \if1" --> E["Keep Block, Remove Else Branch"]
    C -- "unknown if" --> F["Keep As Is"]
    D & E & F --> G["Apply Transformations"]
    G --> H["Cleaned LaTeX Content"]
```

Key behaviors:
- `\iffalse...\else...\fi` simplifies to just the else branch
- `\iftrue...\else...\fi` simplifies to just the if branch
- `\if0...\else...\fi` simplifies to just the else branch
- `\if1...\else...\fi` simplifies to just the if branch
- Unknown conditionals are preserved
- Handles nested conditionals
- Includes exception list for conditionals that should not be processed

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:180-370](), [arxiv_latex_cleaner/tests/arxiv_latex_cleaner_test.py:438-518]()

## Custom Pattern Replacement

The `_find_and_replace_patterns` function enables custom transformations using regex patterns and insertions.

```mermaid
flowchart LR
    A["LaTeX Content"] --> B["Apply Pattern Replacements"]
    B --> C["Extract Matched Groups"]
    C --> D["Format Insertion String"]
    D --> E["Replace in Original Text"]
    E --> F["Cleaned LaTeX Content"]
```

Patterns are specified as dictionaries with:
- `pattern`: Regular expression pattern with named capture groups
- `insertion`: Replacement string that can reference captured groups
- `description`: Description of the transformation for logging

Example pattern replacement:
```json
{
  "pattern": "(?:\\figcompfigures{\\s*)(?P<first>.*?)\\s*}\\s*{\\s*(?P<second>.*?)\\s*}\\s*{\\s*(?P<third>.*?)\\s*}",
  "insertion": "\\parbox[c]{{{second}\\linewidth}}{{\\includegraphics[width={third}\\linewidth]{{figures/{first}}}}}",
  "description": "Replace figcompfigures"
}
```

This would transform:
```
\figcompfigures{image.jpg}{\ww}{1.0}
```
into:
```
\parbox[c]{\ww\linewidth}{\includegraphics[width=1.0\linewidth]{figures/image.jpg}}
```

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:896-928](), [arxiv_latex_cleaner/tests/arxiv_latex_cleaner_test.py:560-579]()

## TikZ Processing

The `_replace_tikzpictures` function replaces TikZ picture environments with `\includegraphics` commands that reference externally compiled PDF figures.

```mermaid
flowchart TD
    A["LaTeX Content"] --> B["Find TikZ Picture Environments"]
    B --> C{"External Figure Available?"}
    C -- Yes --> D["Replace with \includegraphics"]
    C -- No --> E["Keep Original TikZ"]
    D & E --> F["Cleaned LaTeX Content"]
```

The function searches for TikZ pictures with `\tikzsetnextfilename{filename}` and replaces them with references to pre-compiled PDFs in the specified external folder.

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:463-486](), [arxiv_latex_cleaner/tests/arxiv_latex_cleaner_test.py:582-614]()

## SVG Processing

The `_replace_includesvg` function replaces `\includesvg` commands with `\includeinkscape` commands that reference pre-compiled PDF_TEX files.

```mermaid
flowchart TD
    A["LaTeX Content"] --> B["Find \includesvg Commands"]
    B --> C{"Matching PDF_TEX Available?"}
    C -- Yes --> D["Replace with \includeinkscape"]
    C -- No --> E["Keep Original \includesvg"]
    D & E --> F["Cleaned LaTeX Content"]
```

This function handles SVG files that have been processed with Inkscape to produce PDF_TEX files, which are better supported by arXiv's compilation environment.

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:489-509](), [arxiv_latex_cleaner/tests/arxiv_latex_cleaner_test.py:616-673]()

## Integration in Cleaning Pipeline

The LaTeX processing functions are integrated into the main cleaning pipeline through the `run_arxiv_cleaner` function.

```mermaid
flowchart TD
    A["Start Cleaning Process"] --> B["Split Files by Type"]
    B --> C["Read TeX Content"]
    C --> D["Process Each TeX File"]
    D --> E["Remove Comments and Commands"]
    E --> F["Replace SVG Includes"]
    F --> G["Replace TikZ Pictures"] 
    G --> H["Find and Replace Patterns"]
    H --> I["Write Modified Content"]
    I --> J["End Cleaning Process"]
```

The sequence of operations is important:
1. Comments and unused commands/environments are removed first
2. SVG includes are processed next
3. TikZ pictures are replaced
4. Custom pattern replacements are applied
5. Modified content is written to the output directory

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:754-864]()

---

# Page: Image and PDF Processing

# Image and PDF Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [arxiv_latex_cleaner/arxiv_latex_cleaner.py](arxiv_latex_cleaner/arxiv_latex_cleaner.py)
- [arxiv_latex_cleaner/tests/arxiv_latex_cleaner_test.py](arxiv_latex_cleaner/tests/arxiv_latex_cleaner_test.py)

</details>



This page documents the image and PDF processing capabilities of the arxiv-latex-cleaner tool. The system includes functionality to resize images and compress PDFs to help meet arXiv's file size limits while preserving document quality. For information about how the system identifies which files to process, see [File Selection Logic](#4.4).

## Overview

When preparing a LaTeX document for arXiv submission, images and PDFs often contribute significantly to the total file size. The arxiv-latex-cleaner tool provides automated methods to optimize these files while maintaining acceptable quality.

```mermaid
flowchart TD
    A["Input LaTeX Project"] --> B["File Analysis"]
    B --> C{"File Type?"}
    C -->|"JPG/JPEG/PNG"| D["Image Processing"]
    C -->|"PDF"| E["PDF Processing"]
    D --> F{"resize_images = true?"}
    F -->|"Yes"| G["Resize Image"]
    F -->|"No"| H["Copy Original"]
    E --> I{"compress_pdf = true?"}
    I -->|"Yes"| J["Compress PDF"]
    I -->|"No"| K["Copy Original"]
    G --> L["Output Files"]
    H --> L
    J --> L
    K --> L
```

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:512-550](), [arxiv_latex_cleaner/arxiv_latex_cleaner.py:579-597]()

## Image Processing

### Supported Formats

The system supports resizing the following image formats:
- JPEG (.jpg, .jpeg)
- PNG (.png)

Images are resized while maintaining their aspect ratio, ensuring that the largest dimension does not exceed the specified size limit.

### Resizing Logic

When `resize_images` is set to `true`, the tool uses the Python Imaging Library (PIL) to resize images. The resizing process:

1. Loads the original image
2. Checks if the image's dimensions exceed the specified maximum size
3. If so, resizes the image maintaining aspect ratio
4. Saves the resized image with appropriate quality settings

```mermaid
flowchart TD
    A["Load Image"] --> B{"Max Dimension > im_size?"}
    B -->|"Yes"| C["Calculate New Dimensions"]
    B -->|"No"| D["Keep Original Size"]
    C --> E["Resize Using LANCZOS Algorithm"]
    D --> F{"Image Format?"}
    E --> F
    F -->|"JPEG"| G["Save with Quality 90"]
    F -->|"PNG"| H["Save with Default Quality"]
```

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:512-550]()

The code snippet responsible for image resizing is:

```
if resize_image and os.path.splitext(filename)[1].lower() in ['.jpg', '.jpeg', '.png']:
    im = Image.open(os.path.join(origin_folder, filename))
    if max(im.size) > image_size:
        im = im.resize(
            tuple([int(x * float(image_size) / max(im.size)) for x in im.size]),
            Image.Resampling.LANCZOS,
        )
    if os.path.splitext(filename)[1].lower() in ['.jpg', '.jpeg']:
        im.save(os.path.join(destination_folder, filename), 'JPEG', quality=90)
    elif os.path.splitext(filename)[1].lower() in ['.png']:
        im.save(os.path.join(destination_folder, filename), 'PNG')
```

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:526-540]()

## PDF Processing

### Compression Method

The system uses Ghostscript to compress PDFs through downsampling color images. This is particularly useful for PDFs that contain high-resolution images or complex vector graphics.

The compression is performed using the following command:

```
gs -sDEVICE=pdfwrite -dCompatibilityLevel=1.4 -dNOPAUSE -dQUIET -dBATCH 
   -dDownsampleColorImages=true -dColorImageResolution={resolution} 
   -dColorImageDownsampleThreshold=1.0 -dAutoRotatePages=/None 
   -sOutputFile={output} {input}
```

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:29-34]()

The function `_resize_pdf_figure` handles the PDF compression process:

```mermaid
flowchart TD
    A["Call Ghostscript Command"] --> B["Apply Resolution Parameter"]
    B --> C["Start Subprocess"]
    C --> D{"Process Completes Within Timeout?"}
    D -->|"Yes"| E["Compressed PDF Created"]
    D -->|"No"| F["Kill Process"]
    F --> G["Log Error"]
```

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:553-570]()

## Image and PDF Configuration

### Global Settings

The following parameters control image and PDF processing:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `resize_images` | Boolean | False | Whether to resize images |
| `im_size` | Integer | 500 | Maximum size in pixels for the largest dimension of an image |
| `compress_pdf` | Boolean | False | Whether to compress PDF files |
| `pdf_im_resolution` | Integer | 500 | Resolution (in DPI) for images in compressed PDFs |

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:780-792](), [arxiv_latex_cleaner/tests/arxiv_latex_cleaner_test.py:24-48]()

### Per-File Configuration with Allowlist

The `images_allowlist` parameter allows customizing the size of specific images beyond the global setting. It's a dictionary mapping file paths to specific size values:

```python
images_allowlist = {
    'images/logo.png': 1000,  # Keep logo at higher resolution
    'figures/important_graph.jpg': 800  # Keep this graph at 800px
}
```

The tool uses a smart matching system to apply these custom settings:

```mermaid
flowchart TD
    A["For Each Referenced Image"] --> B["Check if in images_allowlist"]
    B -->|"Yes"| C["Use Custom Size"]
    B -->|"No"| D["Use Default im_size"]
    C --> E["Resize and Copy"]
    D --> E
```

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:580-597]()

## Integration with Main Workflow

The image and PDF processing functions are integrated into the main workflow through the `_resize_and_copy_figures_if_referenced` function, which is called after determining which files should be included in the output.

```mermaid
flowchart TD
    A["run_arxiv_cleaner"] --> B["Split Files by Type"]
    B --> C["Process LaTeX Files"]
    C --> D["Identify Referenced Files"]
    D --> E["_resize_and_copy_figures_if_referenced"]
    E --> F["For Each Referenced Figure"]
    F --> G{"File Extension?"}
    G -->|".jpg/.jpeg/.png"| H{"resize_images?"}
    H -->|"Yes"| I["Resize Image"]
    H -->|"No"| J["Copy Original"]
    G -->|".pdf"| K{"compress_pdf?"}
    K -->|"Yes"| L["Compress PDF"]
    K -->|"No"| M["Copy Original"]
    I --> N["Write to Output Folder"]
    J --> N
    L --> N
    M --> N
```

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:754-863]()

## Using Image and PDF Processing

### Command-Line Usage

To enable image resizing and PDF compression when running the tool from the command line:

```bash
arxiv_latex_cleaner --resize_images --im_size=300 --compress_pdf --pdf_im_resolution=150 /path/to/latex/project
```

For more details on command-line options, see [Command-Line Interface](#3.1).

### Configuration File

You can also specify these options in a YAML configuration file:

```yaml
resize_images: true
im_size: 300
compress_pdf: true
pdf_im_resolution: 150
images_allowlist:
  figures/important.png: 600
  drawings/diagram.jpg: 800
```

For more information on using configuration files, see [Configuration File](#3.2).

Sources: [arxiv_latex_cleaner/tests/arxiv_latex_cleaner_test.py:919-935]()

## Implementation Details

### Key Functions

The image and PDF processing is primarily implemented through these functions:

1. `_resize_and_copy_figure`: Main function that handles both image resizing and PDF compression
2. `_resize_pdf_figure`: Specialized function for PDF compression using Ghostscript
3. `_resize_and_copy_figures_if_referenced`: Orchestrator function that processes all referenced figures

The system uses the Python Imaging Library (PIL) for image manipulation and subprocess calls to Ghostscript for PDF compression.

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:512-570]()

### Error Handling

The PDF compression process includes a timeout mechanism to prevent hanging if Ghostscript encounters issues. If the process doesn't complete within the timeout period (default 10 seconds), it's terminated and an error message is logged.

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:564-569]()

## Example of Image Sizes Before and After

Consider a LaTeX project with the following images:

| File | Original Size | After Processing |
|------|---------------|------------------|
| figure1.jpg | 1200×800 pixels | 300×200 pixels |
| figure2.png | 600×400 pixels | 300×200 pixels |
| logo.png | 400×300 pixels | 400×300 pixels (unchanged) |
| figure3.pdf | 10MB | 2MB |

With configuration:
```yaml
resize_images: true
im_size: 300
compress_pdf: true
pdf_im_resolution: 150
images_allowlist:
  logo.png: 500
```

The first two images are resized because their dimensions exceed the `im_size` value. The logo remains unchanged because it's smaller than the global limit and its allowlist entry is larger than its actual size. The PDF is compressed according to the specified resolution.

---

# Page: File Selection Logic

# File Selection Logic

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [arxiv_latex_cleaner/arxiv_latex_cleaner.py](arxiv_latex_cleaner/arxiv_latex_cleaner.py)
- [arxiv_latex_cleaner/tests/arxiv_latex_cleaner_test.py](arxiv_latex_cleaner/tests/arxiv_latex_cleaner_test.py)

</details>



This document explains how arxiv-latex-cleaner determines which files from the original LaTeX project to include in the cleaned output. It covers the file categorization process, reference detection mechanisms, and decision logic that ensures only necessary files are retained.

For information about how these selected files are processed, see [Core Cleaning Process](#4.1) and [LaTeX Processing Functions](#4.2).

## 1. File Categorization Flow

The arxiv-latex-cleaner begins by categorizing all files in the input directory into different groups to determine how they should be processed.

```mermaid
flowchart TD
    A["Input Folder"] --> B["_split_all_files()"]
    B --> C["all"] 
    B --> D["in_root"]
    B --> E["not_in_root"]
    B --> F["to_copy_in_root"]
    B --> G["to_copy_not_in_root"]
    B --> H["figures"]
    B --> I["tex_in_root"]
    B --> J["tex_not_in_root"]
    B --> K["non_tex_in_root"]
    B --> L["non_tex_not_in_root"]
    B --> M["external_tikz_figures"]
    B --> N["svg_inkscape"]
    
    C["all - All files in input folder"] 
    D["in_root - Files directly in root dir"]
    E["not_in_root - Files in subdirectories"]
    F["to_copy_in_root - Root files not marked for deletion"]
    G["to_copy_not_in_root - Non-root files not marked for deletion"]
    H["figures - Image files (.png, .jpg, .pdf)"]
    I["tex_in_root - .tex/.tikz files in root"]
    J["tex_not_in_root - .tex/.tikz files in subdirectories"]
    K["non_tex_in_root - Non-tex files in root"]
    L["non_tex_not_in_root - Non-tex files in subdirectories"]
    M["external_tikz_figures - External TikZ PDFs"]
    N["svg_inkscape - SVG-related files"]
```

Sources: [arxiv_latex_cleaner.py:687-743]()

## 2. Reference Detection System

The system uses regex pattern matching to detect references between files. This allows it to determine which files are actually used in the LaTeX project.

### 2.1 Reference Search Logic

```mermaid
flowchart TB
    A["Input: filename, contents, strict flag"] --> B{"strict mode?"}
    B -- "Yes" --> C["Create exact regex pattern\nfor file path and extension"]
    B -- "No" --> D["Create flexible regex pattern\n(optional path prefixes and extension)"]
    D --> E["Add optional ./ prefix pattern"]
    C --> E
    E --> F["Pad with braces and optional whitespace"]
    F --> G["Search pattern in contents with IGNORECASE flag"]
    G --> H{"Match found?"}
    H -- "Yes" --> I["Return match object"]
    H -- "No" --> J["Return None"]
```

Sources: [arxiv_latex_cleaner.py:600-639]()

### 2.2 Path and Extension Handling

In non-strict mode, the reference detection is more flexible and will match files even if:

1. The path is partially or completely omitted
2. The file extension is omitted
3. The path uses relative notation (e.g., `./path/to/file`)

For example, a file `images/figure.png` could be referenced as:
- `{figure.png}`
- `{figure}`
- `{images/figure}`
- `{./images/figure.png}`

```mermaid
flowchart LR
    A["Original Filename:\npath/to/img.ext"] --> B["Path Processing"]
    A --> C["Extension Processing"]
    
    B --> D["Optional Path Components:\n(path/)?(to/)?"]
    C --> E["Optional Extension:\n(img)(.ext)?"]
    
    D --> F["Combined Pattern"]
    E --> F
    
    F --> G["Final Pattern:\n\\{[\\s%]*(./)?((path/)?(to/)?)?(img)(.ext)?[\\s%]*\\}"]
```

Sources: [arxiv_latex_cleaner.py:610-637](), [arxiv_latex_cleaner_test.py:599-873]()

## 3. File Selection Rules

The arxiv-latex-cleaner applies different rules to select files based on their categories.

### 3.1 Selection Process Overview

```mermaid
flowchart TD
    A["Run Cleaner"] --> B["Split Files into Categories"]
    B --> C["Process TeX Files"]
    C --> D["Identify Referenced TeX Files"]
    D --> E["Add Root TeX Files"]
    E --> F["Get Referenced Non-TeX Files"]
    F --> G["Copy Selected Files to Output"]
    
    subgraph "Selection Rules"
        H["1. All TeX files in root directory"]
        I["2. TeX files referenced from other selected TeX files"]
        J["3. Non-TeX files referenced from selected TeX files"]
        K["4. Images referenced from selected TeX files"]
    end
```

Sources: [arxiv_latex_cleaner.py:754-863]()

### 3.2 TeX File Selection

For TeX files, the system:

1. Includes all TeX files in the root directory
2. Recursively includes TeX files referenced by other included TeX files
3. Continues until reaching a fixed point (no more files to include)

```mermaid
flowchart TD
    A["Initial Set: TeX files in root"] --> B{"For Each File"}
    B --> C{"Referenced by Another Selected File?"}
    C -- "Yes" --> D["Add to Selected Set"]
    C -- "No" --> E["Skip File"]
    D --> F{"Any New Files Added?"}
    F -- "Yes" --> B
    F -- "No" --> G["Final Selected TeX Files"]
    G --> H["Add any Root TeX Files not yet Selected"]
```

Sources: [arxiv_latex_cleaner.py:654-684]()

### 3.3 Non-TeX File Selection

For non-TeX files, the system:

1. Includes files referenced from the selected TeX files
2. Uses strict or non-strict matching based on file type
3. Applies special handling for figures (resizing, compression)

| File Type | Selection Mode | Notes |
|-----------|----------------|-------|
| TeX in root | Always included | Files like main.tex |
| TeX not in root | Included if referenced | Files like chapters/intro.tex |
| Non-TeX in root | Always included | Files like README, Makefile |
| Non-TeX not in root | Strict reference check | Files like data/values.csv |
| Figures | Non-strict reference check | Files like images/figure.png |

Sources: [arxiv_latex_cleaner.py:572-597](), [arxiv_latex_cleaner.py:642-651]()

## 4. Special File Type Handling

Certain file types receive special handling during the selection and processing.

### 4.1 Figure Files

Figure files (PNG, JPG, PDF) are:
1. Detected using non-strict reference detection
2. Optionally resized based on configuration
3. Subject to allowlisting for custom sizing

```mermaid
flowchart TD
    A["Referenced Figure File"] --> B{"File Type?"}
    B -- "JPG/PNG" --> C{"Resize Images Enabled?"}
    C -- "Yes" --> D{"In Allowlist?"}
    D -- "Yes" --> E["Resize to Allowlist Size"]
    D -- "No" --> F["Resize to Default Size"]
    C -- "No" --> G["Copy Original"]
    
    B -- "PDF" --> H{"Compress PDF Enabled?"}
    H -- "Yes" --> I{"In Allowlist?"}
    I -- "Yes" --> J["Compress with Allowlist Resolution"]
    I -- "No" --> K["Compress with Default Resolution"]
    H -- "No" --> G
    
    E --> L["Copy to Output"]
    F --> L
    G --> L
    J --> L
    K --> L
```

Sources: [arxiv_latex_cleaner.py:512-570](), [arxiv_latex_cleaner.py:579-597]()

### 4.2 TikZ and SVG Graphics

TikZ pictures and SVG graphics are handled specially:

1. TikZ pictures can be replaced with pre-compiled PDF versions
2. SVG files included with `\includesvg` are replaced with PDF_TeX versions

| Original Command | Transformed To | Condition |
|------------------|----------------|-----------|
| `\tikzsetnextfilename{name}...\end{tikzpicture}` | `\includegraphics{ext_tikz/name.pdf}` | If external TikZ PDF exists |
| `\includesvg[options]{name}` | `\includeinkscape[options]{ext_svg/name-tex.pdf_tex}` | If SVG PDF_TeX exists |

Sources: [arxiv_latex_cleaner.py:463-509]()

### 4.3 Excluded File Types

The system automatically excludes certain file types from the cleaning process:

```
.aux, .sh, .blg, .brf, .log, .out, .ps, .dvi, 
.synctex.gz, backup files, .gitignore, .DS_Store,
.svg, .idea/, .dpth, .md5, .dep, .auxlock, 
.fls, .fdb_latexmk
```

Additionally, `.bib` files are excluded unless the `keep_bib` option is enabled.

Sources: [arxiv_latex_cleaner.py:757-783]()

## 5. Implementation Details

### 5.1 Core Selection Functions

| Function | Purpose |
|----------|---------|
| `_split_all_files` | Categorizes all files in the input folder |
| `_search_reference` | Detects if a file is referenced in LaTeX content |
| `_keep_only_referenced` | Filters list to only referenced files |
| `_keep_only_referenced_tex` | Recursively finds referenced TeX files |
| `_add_root_tex_files` | Ensures all root TeX files are included |
| `_copy_only_referenced_non_tex_not_in_root` | Copies only referenced non-TeX files |
| `_resize_and_copy_figures_if_referenced` | Handles referenced image files |

Sources: [arxiv_latex_cleaner.py:572-597](), [arxiv_latex_cleaner.py:600-743]()

### 5.2 Regular Expression Patterns

The file reference detection uses regex patterns that handle:

1. Optional path components
2. Optional file extensions  
3. Case insensitivity
4. Whitespace and comments within braces

Example pattern for a file `path/to/img.ext` in non-strict mode:
```
\{[\s%]*(./)?((path/)?(to/)?)?(img)(.ext)?[\s%]*\}
```

Sources: [arxiv_latex_cleaner.py:610-637]()

### 5.3 Testing and Edge Cases

The system includes comprehensive tests for file selection logic:

1. Files with similar names but different paths
2. Files with the same basename but different extensions
3. Files referenced with partial paths
4. Files referenced with/without extensions
5. Paths starting with dot-slash notation

The tests validate both the strict and non-strict reference detection modes.

Sources: [arxiv_latex_cleaner_test.py:85-224](), [arxiv_latex_cleaner_test.py:680-873]()

---

# Page: Special Features

# Special Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [arxiv_latex_cleaner/arxiv_latex_cleaner.py](arxiv_latex_cleaner/arxiv_latex_cleaner.py)
- [cleaner_config.yaml](cleaner_config.yaml)

</details>



This document covers the specialized functionality of arxiv-latex-cleaner that goes beyond basic text cleaning and file processing. These features provide advanced handling of specific LaTeX elements and enable powerful customization options. For basic usage information, see [Usage Guide](#3), and for configuration file details, see [Configuration File](#3.2).

## TikZ Picture Processing

The tool provides specialized handling of TikZ pictures to prevent the upload of tikzpicture source code or raw simulation data, which can be useful for both privacy and file size considerations.

```mermaid
flowchart LR
    A["TikZ Code in LaTeX"] -->|"_replace_tikzpictures()"| B["Processed LaTeX"]
    
    subgraph "Input Process"
        C["\\tikzsetnextfilename{name}
\\begin{tikzpicture}
  ...TikZ code...
\\end{tikzpicture}"]
    end
    
    subgraph "External Folder"
        D["name.pdf"]
    end
    
    subgraph "Output Result"
        E["\\includegraphics{path/to/name.pdf}"]
    end
    
    C --> A
    D -.->|"Referenced"| B
    B --> E
```

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:463-486]()

### How It Works

The TikZ processing feature:

1. Looks for TikZ environments with preceding `\tikzsetnextfilename{name}` commands
2. Finds the matching externalized PDF file in the specified external folder
3. Replaces the entire TikZ code block with an `\includegraphics{name.pdf}` command

### Configuration

To use this feature, you need to:

1. Externalize your TikZ pictures (see section 52 in the PGF/TikZ manual)
2. Use the `\tikzsetnextfilename{name}` command before each TikZ environment
3. Provide the path to your externalized TikZ PDFs using the `--use_external_tikz` option

Example command:
```
arxiv_latex_cleaner /path/to/latex --use_external_tikz tikz_external
```

Sources: [README.md:77-93](), [arxiv_latex_cleaner/arxiv_latex_cleaner.py:729-734]()

## SVG and Inkscape Integration

The tool provides support for SVG graphics created with Inkscape that were included using the `svg` package's `\includesvg` command.

```mermaid
flowchart LR
    A["LaTeX with \\includesvg"] -->|"_replace_includesvg()"| B["LaTeX with \\includeinkscape"]
    
    subgraph "Input"
        C["\\includesvg[options]{path/to/file.svg}"]
    end
    
    subgraph "svg-inkscape folder"
        D["file-tex.pdf_tex"]
        E["file-tex.pdf"]
    end
    
    subgraph "Output"
        F["\\includeinkscape[options]{path/to/file-tex.pdf_tex}"]
    end
    
    C --> A
    D -.->|"Referenced"| B
    E -.->|"Required by PDF_TEX"| D
    B --> F
```

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:489-509]()

### How It Works

The SVG processing feature:

1. Identifies `\includesvg` commands in your LaTeX files
2. Looks for the corresponding `.pdf_tex` files generated by Inkscape
3. Replaces `\includesvg` commands with `\includeinkscape` commands pointing to these files

### Configuration

Use the `--svg_inkscape` option to enable this feature:

```
arxiv_latex_cleaner /path/to/latex --svg_inkscape
```

If your Inkscape-generated files are not in the default `svg-inkscape` folder, you can specify a custom path:

```
arxiv_latex_cleaner /path/to/latex --svg_inkscape custom/path
```

Sources: [README.md:199-209](), [arxiv_latex_cleaner/arxiv_latex_cleaner.py:736-741]()

## Custom Pattern Replacements

This powerful feature allows you to define sophisticated text pattern replacements using regular expressions with named group captures.

```mermaid
flowchart TD
    A["LaTeX Source"] -->|"_find_and_replace_patterns()"| F["Processed LaTeX"]
    
    subgraph "Pattern Matching Process"
        B["1. Find Pattern Match"] --> C["2. Extract Named Groups"]
        C --> D["3. Format Insertion Template"]
        D --> E["4. Replace Original Text"]
    end
    
    subgraph "YAML Configuration"
        G["pattern: '(?:\\figcomp{\\s*)(?P<first>.*?)\\s*}\\s*{\\s*(?P<second>.*?)\\s*}\\s*{\\s*(?P<third>.*?)\\s*}'"]
        H["insertion: '\\parbox[c]{{ {second} \\linewidth}} {{ \\includegraphics[width= {third} \\linewidth]{{figures/{first} }} }}'"]
        I["description: 'Replace figcomp'"]
    end
    
    G -.->|"Defines"| B
    H -.->|"Formats"| D
    B --> E
    E --> F
```

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:895-927]()

### How It Works

Custom pattern replacements allow you to:

1. Define LaTeX commands or environments specific to your workflow
2. Have them automatically replaced with standard LaTeX code during cleaning
3. Use complex regex patterns with named group captures for advanced replacements

### Configuration

Define patterns in a YAML configuration file (e.g., `cleaner_config.yaml`):

```yaml
patterns_and_insertions:
    [
        {
            "pattern": '(?:\\figcomp{\\s*)(?P<first>.*?)\\s*}\\s*{\\s*(?P<second>.*?)\\s*}\\s*{\\s*(?P<third>.*?)\\s*}',
            "insertion": '\\parbox[c]{{ {second} \\linewidth}} {{ \\includegraphics[width= {third} \\linewidth]{{figures/{first} }} }}',
            "description": "Replace figcomp",
            "strip_whitespace": true  # Optional, defaults to true
        }
    ]
```

Then use the config file with:

```
arxiv_latex_cleaner /path/to/latex --config cleaner_config.yaml
```

### Example

This transforms a custom command like `\figcomp{image.png}{0.5}{0.8}` into standard LaTeX:
`\parbox[c]{0.5\linewidth}{\includegraphics[width=0.8\linewidth]{figures/image.png}}`

Sources: [README.md:95-118](), [cleaner_config.yaml:1-18]()

## Conditional Block Simplification

The tool can intelligently handle LaTeX conditional blocks, keeping true branches and removing false branches.

```mermaid
flowchart LR
    A["LaTeX with Conditionals"] -->|"_simplify_conditional_blocks()"| G["Simplified LaTeX"]
    
    subgraph "Input Examples"
        B["\\iffalse
Some text that 
should be removed
\\else
Text to keep
\\fi"]
        
        C["\\iftrue
Text to keep
\\else
Text to remove
\\fi"]
    end
    
    subgraph "Output Results"
        E["Text to keep"]
        
        F["Text to keep"]
    end
    
    B --> A
    C --> A
    G --> E
    G --> F
```

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:180-370]()

### How It Works

The conditional block processing:

1. Parses and identifies TeX primitive conditionals in your document
2. Analyzes the structure of conditional blocks including nested conditions
3. Simplifies them by keeping true branches and removing false branches
4. Handles both `\iffalse`/`\iftrue` and `\if0`/`\if1` syntax

### Configuration

By default, this processing handles standard TeX conditionals, but you can specify exceptions with the `--if_exceptions` option:

```
arxiv_latex_cleaner /path/to/latex --if_exceptions ifcustom ifanother
```

This is useful for commands that start with `\if` but aren't true conditionals, like custom macros.

Sources: [README.md:187-196](), [arxiv_latex_cleaner/arxiv_latex_cleaner.py:195-246]()

## Command and Environment Removal

The tool provides specialized handling for removing user-defined commands and environments.

```mermaid
flowchart TD
    A["LaTeX Source"] -->|"_remove_command()"| B["Commands Removed"]
    B -->|"_remove_environment()"| C["Environments Removed"]
    
    subgraph "Command Removal Options"
        D["Delete Command & Content
--commands_to_delete"]
        E["Delete Command, Keep Content
--commands_only_to_delete"]
    end
    
    subgraph "Environment Removal
--environments_to_delete"
        F["\\begin{note}
Text inside note
\\end{note}"]
        G["(Entire environment removed)"]
    end
    
    D -.->|"Controls"| A
    E -.->|"Controls"| A
    F --> A
    C --> G
```

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:107-177](), [arxiv_latex_cleaner/arxiv_latex_cleaner.py:454-459]()

### Commands Removal Options

Two distinct command removal behaviors are available:

1. **Complete Removal** (`--commands_to_delete`): Completely removes the command and its content
   ```
   \todo{Fix this section} → (removed entirely)
   ```

2. **Command-Only Removal** (`--commands_only_to_delete`): Removes the command but keeps its content
   ```
   \highlight{Important text} → Important text
   ```

### Environment Removal

You can also remove entire environments:
```
\begin{note}
This is a note that won't appear in the final version.
\end{note}
```
This would be completely removed from the output.

### Configuration

Command line usage:
```
arxiv_latex_cleaner /path/to/latex --commands_to_delete todo note --commands_only_to_delete highlight --environments_to_delete comment draft
```

Config file:
```yaml
commands_to_delete: [
    'todo',
    'note'
]
commands_only_to_delete: [
    'highlight'
]
environments_to_delete: [
    'comment',
    'draft'
]
```

Sources: [README.md:160-186](), [arxiv_latex_cleaner/arxiv_latex_cleaner.py:447-459]()

## Integration of Special Features

These special features work together in the arxiv-latex-cleaner pipeline:

```mermaid
flowchart TB
    A["LaTeX Project"] --> B["Read TeX Files"]
    B --> C["Remove Comments"]
    C --> D["Simplify Conditionals"]
    D --> E["Process SVG"]
    E --> F["Process TikZ"]
    F --> G["Apply Custom Patterns"]
    G --> H["Copy Referenced Files"]
    H --> I["Cleaned Project"]
    
    subgraph "Special Features"
        D
        E
        F
        G
    end
```

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:754-863]()

The special features are processed in a specific order in the main pipeline, ensuring correct handling of dependencies:

1. First, comments and commands are removed
2. Then conditional blocks are simplified
3. Next, SVG and TikZ processing are applied
4. Finally, custom pattern replacements are performed
5. Referenced files are determined after all transformations

This order allows the tool to correctly handle cases where one feature might affect another, such as a conditional block containing a TikZ picture.

---

# Page: TikZ and SVG Handling

# TikZ and SVG Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [arxiv_latex_cleaner/arxiv_latex_cleaner.py](arxiv_latex_cleaner/arxiv_latex_cleaner.py)
- [tex/main.tex](tex/main.tex)
- [tex_arXiv_true/main.tex](tex_arXiv_true/main.tex)

</details>



This page documents how arxiv-latex-cleaner processes TikZ pictures and SVG graphics in LaTeX documents. The system can automatically replace TikZ environments with external PDF figures and transform SVG includes into the appropriate format for arXiv submission. For information about other custom replacements, see [Custom Replacements](#5.2).

## Overview

When submitting papers to arXiv, TikZ pictures and SVG graphics present special challenges:

1. TikZ pictures are rendered at compilation time and may cause issues with arXiv's LaTeX processing
2. SVG files are not directly supported by arXiv's system

arxiv-latex-cleaner addresses these issues by:
- Replacing TikZ pictures with pre-compiled PDF figures 
- Converting SVG includes to compatible PDF_tex includes

```mermaid
flowchart TD
    A["LaTeX File"] --> B["Process LaTeX Content"]
    B --> C["Replace TikZ Pictures"]
    B --> D["Replace SVG Includes"]
    C --> E["External PDF Figures"]
    D --> F["PDF_tex Files"]
    E --> G["Final LaTeX File"]
    F --> G
```

Sources: [arxiv_latex_cleaner.py:463-486](), [arxiv_latex_cleaner.py:489-509]()

## TikZ Picture Handling

The system searches for TikZ picture environments in LaTeX files that are preceded by a `\tikzsetnextfilename` command. It then replaces these environments with `\includegraphics` commands that reference external PDF figures.

### TikZ Replacement Process

```mermaid
flowchart LR
    A["LaTeX Content"] --> B["Search for TikZ Pattern"]
    B --> C{"TikZ Pattern\nFound?"}
    C -- "Yes" --> D["Extract filename from\n\\tikzsetnextfilename"]
    D --> E{"Matching PDF\nFile Exists?"}
    E -- "Yes" --> F["Replace with\n\\includegraphics"]
    E -- "No" --> G["Keep Original\nTikZ Code"]
    C -- "No" --> H["Done"]
    F --> B
    G --> B
```

Sources: [arxiv_latex_cleaner.py:463-486]()

The key function that handles TikZ picture replacement is `_replace_tikzpictures()`. This function:

1. Searches for patterns where `\tikzsetnextfilename{...}` is followed by a TikZ picture environment
2. Extracts the filename from the `\tikzsetnextfilename` command
3. Looks for a matching PDF file in the available external figures
4. If found, replaces the entire TikZ picture with an `\includegraphics` command

### Configuration Options

To enable TikZ picture replacement, you need to specify the `use_external_tikz` parameter in your configuration. This parameter should be set to a pattern that matches the location of your external TikZ PDF files.

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `use_external_tikz` | string | Regular expression pattern matching path to external TikZ PDFs | `"ext_tikz/.*\\.pdf$"` |

Sources: [arxiv_latex_cleaner.py:729-735]()

### Example

**Before cleaning:**
```latex
\tikzsetnextfilename{test1}
\begin{tikzpicture}
    \node (test) at (0,0) {Test1};
\end{tikzpicture}
```

**After cleaning:**
```latex
\includegraphics{ext_tikz/test1.pdf}
```

Sources: [tex/main.tex:75-80](), [tex_arXiv_true/main.tex:43]()

## SVG Handling

The system can also process SVG graphics included with the `\includesvg` command, replacing them with `\includeinkscape` commands that reference PDF_tex files.

### SVG Replacement Process

```mermaid
flowchart LR
    A["LaTeX Content"] --> B["Search for \\includesvg Commands"]
    B --> C{"\\includesvg\nFound?"}
    C -- "Yes" --> D["Extract SVG Path"]
    D --> E["Form PDF_tex Filename"]
    E --> F{"Matching PDF_tex\nFile Exists?"}
    F -- "Yes" --> G["Replace with\n\\includeinkscape"]
    F -- "No" --> H["Keep Original\n\\includesvg Command"]
    C -- "No" --> I["Done"]
    G --> B
    H --> B
```

Sources: [arxiv_latex_cleaner.py:489-509]()

The function `_replace_includesvg()` handles SVG file replacement:

1. Searches for `\includesvg` commands in the LaTeX content
2. Extracts the path to the SVG file
3. Removes the `.svg` extension if present
4. Forms the filename for the corresponding PDF_tex file
5. Looks for a matching PDF_tex file in the available files
6. If found, replaces the `\includesvg` command with an `\includeinkscape` command

### Configuration Options

To enable SVG replacement, you need to specify the `svg_inkscape` parameter in your configuration. This parameter should be set to a pattern that matches the location of your SVG-derived PDF_tex files.

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `svg_inkscape` | string | Regular expression pattern matching path to SVG-derived PDF_tex files | `"svg-inkscape/.*\\.pdf_tex$"` |

Sources: [arxiv_latex_cleaner.py:736-741]()

### Example

**Before cleaning:**
```latex
\includesvg[width=0.8\textwidth]{figures/diagram.svg}
```

**After cleaning:**
```latex
\includeinkscape[width=0.8\textwidth]{svg-inkscape/diagram-tex.pdf_tex}
```

## Integration with the Cleaning Pipeline

The TikZ and SVG replacement processes are integrated into the main cleaning pipeline. They are executed after comment removal and before file references are analyzed for inclusion in the output.

```mermaid
sequenceDiagram
    participant LC as "LaTeX Cleaner"
    participant TP as "Text Processing"
    participant TR as "TikZ Replacement"
    participant SR as "SVG Replacement"
    participant FM as "File Management"
    
    LC->>TP: "Remove comments and commands"
    TP-->>LC: "Cleaned content"
    LC->>SR: "Replace SVG includes"
    SR-->>LC: "Content with SVG replaced"
    LC->>TR: "Replace TikZ pictures"
    TR-->>LC: "Content with TikZ replaced"
    LC->>FM: "Analyze file references"
    FM-->>LC: "Files to include"
```

Sources: [arxiv_latex_cleaner.py:795-862]()

The specific sequence of operations in the cleaning process:

1. Comments and specified commands are removed from LaTeX files
2. SVG includes are replaced with `\includeinkscape` commands
3. TikZ pictures are replaced with `\includegraphics` commands
4. File references are analyzed to determine which files to include in the output

## Code Entities and Function Roles

Below is a mapping of the key functions and data structures involved in TikZ and SVG handling:

```mermaid
classDiagram
    class "run_arxiv_cleaner()" {
        Main cleaning function
        Orchestrates all steps
    }
    class "_replace_tikzpictures()" {
        Replaces TikZ pictures
        with includegraphics commands
    }
    class "_replace_includesvg()" {
        Replaces includesvg commands
        with includeinkscape commands
    }
    class "_split_all_files()" {
        Categorizes files by type
        Sets up external_tikz_figures
        Sets up svg_inkscape
    }
    
    "run_arxiv_cleaner()" --> "_split_all_files()"
    "run_arxiv_cleaner()" --> "_replace_tikzpictures()"
    "run_arxiv_cleaner()" --> "_replace_includesvg()"
```

Sources: [arxiv_latex_cleaner.py:463-486](), [arxiv_latex_cleaner.py:489-509](), [arxiv_latex_cleaner.py:687-742](), [arxiv_latex_cleaner.py:754-863]()

## Best Practices

To effectively use the TikZ and SVG handling features:

1. **For TikZ pictures:**
   - Compile your TikZ pictures externally
   - Use the `\tikzsetnextfilename{filename}` command to specify the output filename
   - Store external PDFs in a consistent location
   - Configure `use_external_tikz` to point to this location

2. **For SVG graphics:**
   - Convert SVGs to PDF_tex files using Inkscape
   - Store these files in a consistent location
   - Use the `\includesvg` command in your LaTeX
   - Configure `svg_inkscape` to point to the location of your PDF_tex files

By following these practices, you can ensure that your TikZ pictures and SVG graphics are properly processed when preparing your submission for arXiv.

---

# Page: Custom Replacements

# Custom Replacements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [arxiv_latex_cleaner/arxiv_latex_cleaner.py](arxiv_latex_cleaner/arxiv_latex_cleaner.py)
- [cleaner_config.yaml](cleaner_config.yaml)

</details>



## Purpose and Overview

The Custom Replacements feature in arxiv-latex-cleaner allows you to define custom regular expression patterns to find specific text constructs in your LaTeX files and replace them with alternative content. This is particularly useful for:

- Converting custom LaTeX macros to standard LaTeX commands that arXiv can process
- Simplifying complex custom environments before submission
- Replacing references to resources in multiple files with standardized references
- Automating repetitive text transformations across your LaTeX project

For information about handling TikZ pictures and SVG images, which use specialized processing, see [TikZ and SVG Handling](#5.1).

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:895-928]()

## How Custom Replacements Work

The custom replacement system works by applying user-defined regex patterns to find matching content in your LaTeX files and replacing those matches with specified insertion templates.

```mermaid
flowchart LR
    subgraph "Custom Replacement Process"
        A["LaTeX Content"] --> B["Find Pattern Matches"]
        B --> C["Extract Named Groups"]
        C --> D["Format Insertion Template"]
        D --> E["Replace Original Match"]
        E --> F["Process Next Match"]
        F --> G["Modified LaTeX Content"]
    end
```

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:895-928]()

## Configuration

Custom replacements are defined in the `patterns_and_insertions` list, which can be specified in a YAML configuration file and/or through command-line arguments. Each replacement consists of three required fields and one optional field:

| Field | Required | Description |
|-------|----------|-------------|
| `pattern` | Yes | Regular expression pattern to search for |
| `insertion` | Yes | Template for the replacement text |
| `description` | Yes | Human-readable description of the replacement |
| `strip_whitespace` | No | Whether to remove whitespace from the insertion (default: `true`) |

Sources: [cleaner_config.yaml:1-18](), [arxiv_latex_cleaner/arxiv_latex_cleaner.py:896-916]()

### YAML Configuration Example

Here's an example from the default configuration file:

```yaml
patterns_and_insertions:
    [
        {
            "pattern": '(?:\\figcomp{\s*)(?P<first>.*?)\s*}\s*{\s*(?P<second>.*?)\s*}\s*{\s*(?P<third>.*?)\s*}',
            "insertion": '\parbox[c]{{ {second} \linewidth}} {{ \includegraphics[width= {third} \linewidth]{{figures/{first} }} }}',
            "description": "Replace figcomp",
            # "strip_whitespace": n 
        },
    ]
```

Sources: [cleaner_config.yaml:1-18]()

## Pattern and Insertion Syntax

### Pattern Syntax

The pattern uses Python's regex syntax with named capture groups:

1. Use single quotes for regex patterns in YAML to avoid escaping issues
2. Escape backslashes with double backslashes (e.g., `\\figcomp` for a LaTeX command `\figcomp`)
3. Use named groups with the syntax `(?P<name>...)` to capture parts of the text
4. Use `.*?` for non-greedy matching to capture content between delimiters

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:896-916](), [cleaner_config.yaml:3-6]()

### Insertion Syntax

The insertion template uses Python's string formatting to insert the captured groups:

1. Reference captured groups using `{name}` where `name` is the name of a capture group
2. Escape curly braces by doubling them (e.g., `{{` and `}}`) when they should appear literally in the output
3. When strip_whitespace is enabled (default), all whitespace is removed from the insertion text

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:920-923](), [cleaner_config.yaml:7-10]()

```mermaid
flowchart TD
    subgraph "Pattern and Insertion Structure"
        A["Original LaTeX: \figcomp{image.png}{0.5}{0.8}"]
        B["Pattern with Named Groups:
        (?:\\figcomp{\s*)(?P<first>.*?)\s*}\s*{\s*(?P<second>.*?)\s*}\s*{\s*(?P<third>.*?)\s*}"]
        C["Captured Values:
        first = image.png
        second = 0.5
        third = 0.8"]
        D["Insertion Template:
        \parbox[c]{{ {second} \linewidth}} {{ \includegraphics[width= {third} \linewidth]{{figures/{first} }} }}"]
        E["Final Replacement:
        \parbox[c]{0.5\linewidth}{\includegraphics[width=0.8\linewidth]{figures/image.png}}"]
        
        A --> B
        B --> C
        C --> D
        D --> E
    end
```

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:895-928](), [cleaner_config.yaml:12-17]()

## Implementation Details

The custom replacement functionality is implemented in the `_find_and_replace_patterns` function, which is called during the LaTeX cleaning process:

```mermaid
flowchart TB
    subgraph "Custom Replacements in Cleaning Pipeline"
        A["run_arxiv_cleaner()"] --> B["Process LaTeX Files"]
        B --> C["Remove Comments"]
        C --> D["Remove Commands"]
        D --> E["Remove Environments"]
        E --> F["_find_and_replace_patterns()"]
        F --> G["Apply Custom Replacements"]
        G --> H["Write Modified Files"]
    end
```

For each pattern-insertion pair, the function:

1. Compiles the regular expression
2. Searches for matches in the content
3. For each match:
   - Extracts the named groups
   - Formats the insertion template with the captured values
   - Optionally strips whitespace from the insertion
   - Replaces the original match with the formatted insertion
4. Moves to the next pattern-insertion pair

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:846-845](), [arxiv_latex_cleaner/arxiv_latex_cleaner.py:895-928]()

## Examples

### Example 1: Replacing a Custom Figure Macro

This example replaces a custom figure macro with standard LaTeX commands:

| Aspect | Value |
|--------|-------|
| **Purpose** | Convert custom figure macro to standard LaTeX |
| **Original** | `\figcomp{image.png}{0.5}{0.8}` |
| **Pattern** | `(?:\\figcomp{\s*)(?P<first>.*?)\s*}\s*{\s*(?P<second>.*?)\s*}\s*{\s*(?P<third>.*?)\s*}` |
| **Insertion** | `\parbox[c]{{ {second} \linewidth}} {{ \includegraphics[width= {third} \linewidth]{{figures/{first} }} }}` |
| **Result** | `\parbox[c]{0.5\linewidth}{\includegraphics[width=0.8\linewidth]{figures/image.png}}` |

Sources: [cleaner_config.yaml:12-17]()

### Example 2: Removing Custom Notes (Hypothetical)

| Aspect | Value |
|--------|-------|
| **Purpose** | Remove editorial notes from final submission |
| **Original** | `\note{This needs revision}` |
| **Pattern** | `\\note{(?P<content>.*?)}` |
| **Insertion** | `% Editorial note removed: {content}` |
| **Result** | `% Editorial note removed: This needs revision` |

## Best Practices

1. **Test your patterns** on a small subset of your LaTeX files before running on the full project
2. **Use descriptive names** for your patterns to make the configuration file easier to maintain
3. **Be specific** with your patterns to avoid unintended matches
4. **Consider whitespace** - set `strip_whitespace` to `false` if preserving whitespace is important
5. **Escape properly** - remember to double-escape backslashes in patterns and double curly braces in insertions

## Integration with Configuration System

Custom replacements are integrated with the configuration system as shown in the diagram below:

```mermaid
flowchart TD
    subgraph "Configuration Flow"
        A["Command Line Arguments"] --> C["merge_args_into_config()"]
        B["YAML Configuration File"] --> C
        C --> D["Final Configuration Parameters"]
        D --> E["patterns_and_insertions List"]
        E --> F["_find_and_replace_patterns()"]
    end
```

For more details on configuring arxiv-latex-cleaner, see [Configuration File](#3.2).

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:876-892]()

## Limitations

1. The replacement is applied sequentially, so if one replacement produces text that matches another pattern, the second replacement will be applied to the result of the first
2. Complex LaTeX constructs with nested braces might require carefully crafted regex patterns
3. The pattern matching uses Python's regex module, which may have limitations when dealing with very complex LaTeX structures

## Troubleshooting

If your replacements aren't working as expected:

1. Enable verbose logging by setting `verbose: True` in your configuration
2. Check the pattern for syntax errors, especially with escape sequences
3. Verify that your named groups are correctly referenced in the insertion template
4. Consider simplifying your pattern to isolate the issue

For more troubleshooting information, see [Troubleshooting](#8).

Sources: [cleaner_config.yaml:19](), [arxiv_latex_cleaner/arxiv_latex_cleaner.py:923-924]()

---

# Page: Examples

# Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tex/main.tex](tex/main.tex)
- [tex_arXiv_true/main.tex](tex_arXiv_true/main.tex)

</details>



This page provides practical examples of how to use the arxiv-latex-cleaner tool and demonstrates the transformations it makes to LaTeX files. Through before/after comparisons, you'll see how the tool prepares your LaTeX project for arXiv submission. For installation instructions, see [Installation](#2), and for detailed usage options, see [Usage Guide](#3).

## Basic Usage Example

The simplest way to use arxiv-latex-cleaner is with a command like:

```bash
arxiv_latex_cleaner /path/to/latex --resize_images --im_size 500
```

This command takes your LaTeX project in `/path/to/latex/` and creates a new, cleaned version in `/path/to/latex_arXiv/`.

Alternatively, you can use a configuration file:

```bash
arxiv_latex_cleaner /path/to/latex --config cleaner_config.yaml
```

Sources: [README.md:8-18]()

## Transformation Examples

Let's examine specific transformations with before/after examples.

### Comment Removal

Comments in LaTeX are visible when uploaded to arXiv, so the tool removes them.

**Before:**
```tex
Text
% Whole line comment

Text% Inline comment
\begin{comment}
This is an environment comment.
\end{comment}
```

**After:**
```tex
Text

Text%


```

Sources: [tex/main.tex:2-8](), [tex_arXiv_true/main.tex:2-6]()

### Command Deletion

Custom commands like `\todo{}` can be removed with the `--commands_to_delete` option:

**Before:**
```tex
This line should\mytodo{Do this later} not be separated
\mytodo{This is a todo command with a nested \textit{command}.
Please remember that up to \texttt{2 levels} of \textit{nesting} are supported.}
from this one.
```

**After:**
```tex
This line should not be separated
%
from this one.
```

Sources: [tex/main.tex:29-32](), [tex_arXiv_true/main.tex:18-20]()

### Command-Only Deletion

Commands that format text can be removed while keeping their content using `--commands_only_to_delete`:

**Before:**
```tex
\newcommand{\red}[1]{{\color{red} #1}}
hello test \red{hello
test \red{hello}}
test
```

**After:**
```tex
\newcommand{\red}[1]{{\color{red} #1}}
hello test hello
test hello
test
```

Sources: [tex/main.tex:65-68](), [tex_arXiv_true/main.tex:35-38]()

### Environment Deletion

Custom environments can be removed with `--environments_to_delete`:

**Before:**
```tex
\begin{mynote}
  This is a custom environment that could be excluded.
\end{mynote}
```

**After:**
The environment is completely removed.

Sources: [tex/main.tex:34-36]()

### Conditional Simplification

TeX conditional constructs are simplified:

**Before:**
```tex
\iffalse I shall be gone (iffalse block)!\else Expect me (else block of iffalse)!\fi

\iftrue Expect me (iftrue block)!\else I shall be gone (else block of iftrue)!\fi
```

**After:**
```tex
Expect me (else block of iffalse)!
Expect me (iftrue block)!
```

Sources: [tex/main.tex:57-59](), [tex_arXiv_true/main.tex:32-33]()

## Cleaning Process Overview

The following diagram illustrates the overall cleaning process:

```mermaid
flowchart TD
    subgraph "Input"
        A["Input LaTeX Project"]
        B["Original .tex Files"]
        C["Original Images"]
        D["Original PDFs"]
    end
    
    subgraph "run_arxiv_cleaner()"
        E["Text Processing"]
        F["Image Processing"]
        G["File Management"]
    end
    
    subgraph "Text Processing"
        E1["Remove Comments"]
        E2["Remove Commands"]
        E3["Remove Environments"]
        E4["Simplify Conditionals"]
        E5["Replace Patterns"]
    end
    
    subgraph "Image Processing"
        F1["Resize Images (--im_size)"]
        F2["Compress PDFs (--compress_pdf)"]
    end
    
    subgraph "File Management"
        G1["Copy Referenced Files"]
        G2["Skip Unused Files"]
    end
    
    subgraph "Output"
        H["Cleaned LaTeX Project"]
        I["Cleaned .tex Files"]
        J["Processed Images"]
        K["Processed PDFs"]
    end
    
    A --> B
    A --> C
    A --> D
    
    B --> E
    E --> E1
    E --> E2
    E --> E3
    E --> E4
    E --> E5
    
    C --> F
    D --> F
    F --> F1
    F --> F2
    
    E --> G
    F --> G
    G --> G1
    G --> G2
    
    G --> H
    G1 --> I
    G1 --> J
    G1 --> K
    G2 --> H
```

Sources: [README.md:49-76]()

## Advanced Examples

### TikZ Picture Handling

The tool can replace TikZ pictures with pre-compiled PDFs, which helps conceal your TikZ source code and may reduce file size:

**Before:**
```tex
\tikzsetnextfilename{test1}
\begin{tikzpicture}
    \node (test) at (0,0) {Test1};
\end{tikzpicture}
```

**After:**
```tex
\includegraphics{ext_tikz/test1.pdf}
```

Sources: [tex/main.tex:77-80](), [tex_arXiv_true/main.tex:43](), [README.md:77-94]()

### TikZ Replacement Process

```mermaid
sequenceDiagram
    participant "Original .tex" as tex
    participant "run_arxiv_cleaner()" as cleaner
    participant "TikZ Processor" as tikz
    participant "External PDFs" as pdfs
    participant "Cleaned .tex" as clean
    
    tex->>cleaner: Process file
    cleaner->>tikz: Find TikZ environments
    tikz->>tex: Locate "\tikzsetnextfilename{name}"
    tikz->>pdfs: Check if "name.pdf" exists in external folder
    pdfs-->>tikz: Confirm PDF exists
    tikz->>clean: Replace with "\includegraphics{path/to/name.pdf}"
    
    Note over tex,clean: Only replaces TikZ environments with matching external PDFs
```

Sources: [README.md:77-94]()

### Custom Pattern Replacements

You can define custom regex replacements in a configuration file to transform complex LaTeX commands into simpler ones:

**Example configuration:**
```yaml
replacements:
- {
    "pattern": '(?:\\figcomp{\s*)(?P<first>.*?)\s*}\s*{\s*(?P<second>.*?)\s*}\s*{\s*(?P<third>.*?)\s*}',
    "insertion": '\parbox[c]{{ {second} \linewidth}} {{ \includegraphics[width= {third} \linewidth]{{figures/{first} }} }}',
    "description": "Replace figcomp"
}
```

**Before:**
```tex
\figcomp{image.png}{0.5}{0.8}
```

**After:**
```tex
\parbox[c]{ 0.5 \linewidth} { \includegraphics[width= 0.8 \linewidth]{figures/image.png } }
```

Sources: [README.md:95-118]()

### Custom Replacement Process

```mermaid
flowchart TD
    A["Original .tex Files"] --> B["run_arxiv_cleaner()"]
    B --> C["load_pattern_replacements()"]
    
    C --> D["Parse YAML Configuration"]
    D --> E["Extract Pattern, Insertion, Description"]
    
    E --> F["clean_latex_file()"]
    F --> G["Apply Pattern Replacements"]
    
    G --> H1["Find Pattern Matches"]
    H1 --> H2["Extract Named Groups"]
    H2 --> H3["Format Insertion Template"]
    H3 --> H4["Replace Match with Formatted Insertion"]
    
    H4 --> I["Cleaned .tex Files"]
    
    Note over G,I: "Replacements happen before \includegraphics processing"
```

Sources: [README.md:95-118]()

## Image Handling Examples

### Image Resizing

The tool can resize images to reduce the overall size of your submission, which is important given arXiv's 50MB limit:

```bash
arxiv_latex_cleaner /path/to/latex --resize_images --im_size 500
```

This resizes all images to a maximum dimension of 500 pixels.

### Image Allowlist

You can specify certain images to use different resolutions:

```bash
arxiv_latex_cleaner /path/to/latex --resize_images --im_size 500 --images_allowlist='{"images/im.png":2000}'
```

This resizes all images to 500 pixels except for `images/im.png`, which will be resized to 2000 pixels.

Sources: [README.md:62-75](), [README.md:10-12]()

## Combined Configuration Example

For complex projects, you can use a configuration file with multiple settings:

**cleaner_config.yaml:**
```yaml
resize_images: true
im_size: 500
compress_pdf: true
pdf_im_resolution: 150
images_allowlist: {"figures/important_plot.png": 1200, "figures/diagram.pdf": 300}
commands_to_delete: [todo, fixme]
environments_to_delete: [comment, draft]
use_external_tikz: "tikz_figures"
```

Then run:
```bash
arxiv_latex_cleaner /path/to/latex --config cleaner_config.yaml
```

This combines multiple cleaning operations in a single command.

Sources: [README.md:14-17](), [README.md:119-215]()

## File Selection Logic

The tool intelligently determines which files to include in the output:

```mermaid
flowchart TD
    A["Identify Root .tex File"] --> B["Parse File for References"]
    B --> C["Find \\input, \\include, \\includegraphics"]
    C --> D{"Is File Referenced?"}
    D -- "Yes" --> E["Copy to Output"]
    D -- "No" --> F["Skip File"]
    
    E --> G["Parse Referenced File"]
    G --> C
    
    H["Image Files"] --> I{"Referenced by \\includegraphics?"}
    I -- "Yes" --> J{"Resize/Compress Needed?"}
    J -- "Yes" --> K["Process Image"]
    J -- "No" --> L["Copy Original"]
    I -- "No" --> M["Skip Image"]
    
    K --> N["Output Directory"]
    L --> N
```

Sources: [README.md:65-69]()

This comprehensive set of examples demonstrates how arxiv-latex-cleaner transforms your LaTeX project to make it ready for arXiv submission.

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [arxiv_latex_cleaner/tests/arxiv_latex_cleaner_test.py](arxiv_latex_cleaner/tests/arxiv_latex_cleaner_test.py)

</details>



This guide provides information for developers who want to contribute to the arxiv-latex-cleaner project. It covers setting up a development environment, understanding the codebase structure, running tests, and the release process. For information on how to use the tool, please refer to the [Usage Guide](#3).

## Setting Up a Development Environment

To set up a development environment for arxiv-latex-cleaner, follow these steps:

1. Clone the repository:
   ```bash
   git clone https://github.com/google-research/arxiv-latex-cleaner
   cd arxiv-latex-cleaner/
   ```

2. Install the development dependencies:
   ```bash
   pip install -e .
   ```

3. Install any additional test dependencies:
   ```bash
   pip install unittest absl-testing parameterized pillow
   ```

This will install the package in development mode, allowing you to make changes to the code and have them immediately reflected in your environment.

## Codebase Structure

The arxiv-latex-cleaner project has a relatively simple structure:

```mermaid
graph TD
    A["arxiv_latex_cleaner/"] --> B["__init__.py"]
    A --> C["__main__.py"]
    A --> D["arxiv_latex_cleaner.py"]
    A --> E["_version.py"]
    A --> F["tests/"]
    F --> G["arxiv_latex_cleaner_test.py"]
    H["setup.py"] --> I["Package Installation"]
```

Sources: [README.md:217-221]()

### Core Components

The system is organized into several logical components:

```mermaid
graph TD
    subgraph "User Interface"
        A["__main__.py"] --> B["Command-line Parser"]
        B --> C["Configuration Management"]
    end
    
    subgraph "Core Processing"
        D["arxiv_latex_cleaner.py"] --> E["run_arxiv_cleaner()"]
        E --> F["Text Processing"]
        E --> G["Image Processing"]
        E --> H["File Management"]
        
        F --> F1["Comment Removal"]
        F --> F2["Command Removal"]
        F --> F3["Environment Removal"]
        F --> F4["Conditional Simplification"]
        F --> F5["Pattern Replacement"]
        
        G --> G1["Image Resizing"]
        G --> G2["PDF Compression"]
        
        H --> H1["Reference Analysis"]
        H --> H2["File Copying"]
    end
    
    C --> E
```

Sources: [arxiv_latex_cleaner/tests/arxiv_latex_cleaner_test.py:20-21]()

### Key Functions and Components

The main entry point for the cleaning logic is the `run_arxiv_cleaner()` function in [arxiv_latex_cleaner.py](). This function orchestrates the entire cleaning process including:

1. **LaTeX Processing**:
   - Removing comments: `_remove_comments_inline()` 
   - Removing specified commands: `_remove_command()`
   - Removing specified environments: `_remove_environment()`
   - Simplifying conditional blocks: `_simplify_conditional_blocks()`
   - Pattern replacement: `_find_and_replace_patterns()`

2. **Image Processing**:
   - Resizing images
   - Compressing PDFs

3. **Special Features**:
   - TikZ picture replacement: `_replace_tikzpictures()`
   - SVG handling: `_replace_includesvg()`

4. **File Management**:
   - Tracking and copying referenced files: `_search_reference()`

Sources: [arxiv_latex_cleaner/tests/arxiv_latex_cleaner_test.py:317-320](), [arxiv_latex_cleaner/tests/arxiv_latex_cleaner_test.py:410-414](), [arxiv_latex_cleaner/tests/arxiv_latex_cleaner_test.py:434-436](), [arxiv_latex_cleaner/tests/arxiv_latex_cleaner_test.py:516-518](), [arxiv_latex_cleaner/tests/arxiv_latex_cleaner_test.py:614-615](), [arxiv_latex_cleaner/tests/arxiv_latex_cleaner_test.py:676-678](), [arxiv_latex_cleaner/tests/arxiv_latex_cleaner_test.py:683-691]()

## Testing

The arxiv-latex-cleaner project uses Python's unittest framework for testing, with additional support from absl.testing and parameterized. The tests are located in the `arxiv_latex_cleaner/tests/` directory.

### Test Organization

The tests are divided into two main categories:

```mermaid
graph TD
    A["Tests"] --> B["Unit Tests"]
    A --> C["Integration Tests"]
    
    B --> D["UnitTests Class"]
    D --> D1["test_merge_args_into_config"]
    D --> D2["test_remove_comments_inline"]
    D --> D3["test_remove_command"]
    D --> D4["test_remove_environment"]
    D --> D5["test_simplify_conditional_blocks"]
    D --> D6["test_keep_pattern"]
    D --> D7["test_remove_pattern"]
    D --> D8["test_find_and_replace_patterns"]
    D --> D9["test_replace_tikzpictures"]
    D --> D10["test_replace_includesvg"]
    D --> D11["test_search_reference_weak"]
    D --> D12["test_search_reference_strong"]
    D --> D13["test_search_reference_filewise"]
    
    C --> E["IntegrationTests Class"]
    E --> E1["test_complete"]
```

Sources: [arxiv_latex_cleaner/tests/arxiv_latex_cleaner_test.py:228-874](), [arxiv_latex_cleaner/tests/arxiv_latex_cleaner_test.py:876-951]()

### Running Tests

To run the complete test suite, execute:

```bash
python -m unittest arxiv_latex_cleaner.tests.arxiv_latex_cleaner_test
```

This will run both unit tests and integration tests.

Sources: [README.md:217-221]()

### Test Data

The integration tests rely on test data located in the `tex` and `tex_arXiv_true` directories. The first contains input LaTeX files, and the second contains the expected output after running the cleaner.

The unit tests use parameterized inputs to test various aspects of the codebase function by function.

Sources: [arxiv_latex_cleaner/tests/arxiv_latex_cleaner_test.py:910-946]()

## Adding New Features

When adding new features to arxiv-latex-cleaner, follow these steps:

1. **Plan Your Change**:
   - Determine which component(s) need to be modified
   - Consider the impact on existing functionality

2. **Implement Tests First**:
   - Add appropriate unit tests for any new functions
   - Modify integration tests if necessary to verify end-to-end behavior

3. **Implement the Feature**:
   - Add your code to the appropriate file(s)
   - Follow existing code style and patterns

4. **Test Your Changes**:
   - Run the unit tests to verify your implementation
   - Run the integration tests to ensure end-to-end functionality

5. **Document Your Changes**:
   - Add appropriate docstrings to new functions
   - Update the README.md if necessary to document new command-line options or features

```mermaid
graph TD
    A["Feature Development Process"] --> B["1. Plan Your Change"]
    B --> C["2. Implement Tests"]
    C --> D["3. Implement Feature"]
    D --> E["4. Test Changes"]
    E --> F["5. Document Changes"]
    F --> G["6. Submit Pull Request"]
```

## Understanding the Data Flow

Understanding how data flows through the system is crucial for development:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "__main__.py CLI"
    participant Config as "Configuration"
    participant Cleaner as "run_arxiv_cleaner()"
    participant LaTeX as "LaTeX Processing"
    participant Images as "Image Processing"
    participant Files as "File Management"
    
    User->>CLI: Run command
    CLI->>Config: Parse arguments
    Alt Load config file
        CLI->>Config: Load YAML
    end
    Config->>Cleaner: Provide configuration
    Cleaner->>LaTeX: Process LaTeX files
    Cleaner->>Images: Process images
    LaTeX->>Files: Track file references
    Images->>Files: Provide processed images
    Files->>Cleaner: Copy files to output
    Cleaner->>User: Return cleaned project
```

Sources: [arxiv_latex_cleaner/tests/arxiv_latex_cleaner_test.py:919-935]()

## Extending Pattern Replacements

One of the core features of arxiv-latex-cleaner is its pattern replacement system, which uses regular expressions to transform LaTeX code. When extending this functionality:

1. Design your regex pattern carefully to capture all relevant components
2. Create a template for insertion that uses named group captures
3. Test thoroughly with a variety of inputs

Example pattern structure:

```
{
    "pattern": "(?:\\command{\s*)(?P<parameter>.*?)\s*}",
    "insertion": "\\newcommand{\\parameter}",
    "description": "Replace command with newcommand"
}
```

Sources: [arxiv_latex_cleaner/tests/arxiv_latex_cleaner_test.py:67-83](), [arxiv_latex_cleaner/tests/arxiv_latex_cleaner_test.py:574-579]()

## Release Process

While the exact release process is not detailed in the provided files, here are some general steps that are likely followed:

1. **Version Bump**:
   - Update version number in `_version.py`
   - Update version references in documentation

2. **Final Testing**:
   - Run the full test suite to ensure everything is working

3. **Package Creation**:
   - Create distribution packages using `python setup.py sdist bdist_wheel`

4. **Publication**:
   - Upload to PyPI using `twine upload dist/*`
   - For Homebrew, update the formula

5. **Documentation**:
   - Update documentation with new features or changes
   - Create release notes

Sources: This section is based on standard Python package release processes, as the exact process wasn't detailed in the provided files.

## Common Pitfalls

When developing for arxiv-latex-cleaner, be aware of these common issues:

1. **Regular Expression Complexity**: The LaTeX parsing uses complex regular expressions that can be difficult to maintain. Test thoroughly when modifying these.

2. **LaTeX Command/Environment Parsing**: Ensure that when you modify the command or environment handling, you account for nested structures and proper whitespace handling.

3. **File Reference Detection**: The `_search_reference()` function has complex logic for detecting file references in LaTeX code. Changes to this function should be tested with a variety of file paths.

4. **Image Processing Dependencies**: The image processing features depend on external libraries like PIL. Make sure these dependencies are properly handled.

Sources: [arxiv_latex_cleaner/tests/arxiv_latex_cleaner_test.py:680-873]()

## Conclusion

The arxiv-latex-cleaner project has a reasonably straightforward architecture centered around text processing, file management, and image transformation. By understanding the core components and how they interact, you can effectively contribute to the project's development.

For specific questions about testing, refer to the [Testing](#7.1) section. For information about the release process, see the [Release Process](#7.2) section.

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [arxiv_latex_cleaner/tests/arxiv_latex_cleaner_test.py](arxiv_latex_cleaner/tests/arxiv_latex_cleaner_test.py)

</details>



This page documents the testing framework for the ArXiv LaTeX Cleaner project. It covers how tests are organized, how to run tests, and how to add new tests when extending the codebase. For information about the release process, see [Release Process](#7.2).

## Testing Overview

ArXiv LaTeX Cleaner uses Python's `unittest` framework with the `parameterized` extension from the `absl.testing` package to provide comprehensive test coverage of both individual functions and the complete cleaning pipeline.

```mermaid
flowchart TB
    subgraph "Test Structure"
        UnitTests["UnitTests Class"]
        IntegrationTests["IntegrationTests Class"]
        
        UnitTests --> TestHelpers["Test Helpers
        - make_args()
        - make_contents()
        - make_patterns()
        - make_search_reference_tests()"]
        
        UnitTests --> ParameterizedTests["Parameterized Tests
        - test_merge_args_into_config
        - test_remove_comments_inline
        - test_remove_command
        - etc."]
        
        IntegrationTests --> SetupTeardown["Setup/Teardown
        - setUp()
        - tearDown()"]
        
        IntegrationTests --> EndToEndTest["End-to-End Test
        - test_complete()"]
    end
```

Sources: [arxiv_latex_cleaner/tests/arxiv_latex_cleaner_test.py:16-954]()

## Test Types

The testing framework includes two main types of tests:

1. **Unit Tests**: Test individual functions and components in isolation
2. **Integration Tests**: Test the entire pipeline to verify correct end-to-end behavior

```mermaid
flowchart LR
    subgraph "Test Coverage"
        direction TB
        
        subgraph "Unit Tests"
            Config["Configuration Testing"]
            TextProcessing["Text Processing Functions"]
            FileManagement["File Management Functions"]
            PatternMatching["Pattern Matching & Replacement"]
        end
        
        subgraph "Integration Tests"
            CompleteRun["Complete Run From
            Directory or ZIP"]
            OutputValidation["Output Validation
            Against Ground Truth"]
        end
        
        Config --> CompleteRun
        TextProcessing --> CompleteRun
        FileManagement --> CompleteRun
        PatternMatching --> CompleteRun
        CompleteRun --> OutputValidation
    end
```

Sources: [arxiv_latex_cleaner/tests/arxiv_latex_cleaner_test.py:228-950]()

## Unit Tests

The `UnitTests` class contains parametrized tests for individual functions within the ArXiv LaTeX Cleaner. Each test function tests a specific functionality with multiple input/output pairs to ensure correct behavior across different scenarios.

### Key Unit Test Functions

| Test Function | Target Function | Tests |
|---------------|----------------|-------|
| `test_merge_args_into_config` | `merge_args_into_config` | Configuration merging between CLI arguments and YAML config |
| `test_remove_comments_inline` | `_remove_comments_inline` | Comment removal from LaTeX content |
| `test_remove_command` | `_remove_command` | LaTeX command removal |
| `test_remove_environment` | `_remove_environment` | LaTeX environment removal |
| `test_simplify_conditional_blocks` | `_simplify_conditional_blocks` | LaTeX conditional block simplification (if/else) |
| `test_keep_pattern` / `test_remove_pattern` | `_keep_pattern` / `_remove_pattern` | Pattern filtering operations |
| `test_find_and_replace_patterns` | `_find_and_replace_patterns` | Pattern replacement in LaTeX content |
| `test_replace_tikzpictures` | `_replace_tikzpictures` | TikZ picture replacement with external PDFs |
| `test_replace_includesvg` | `_replace_includesvg` | SVG inclusion replacement |
| `test_search_reference` | `_search_reference` | File reference detection in LaTeX content |

Sources: [arxiv_latex_cleaner/tests/arxiv_latex_cleaner_test.py:228-874]()

### Parameterized Tests

The tests use `parameterized.named_parameters` to define multiple test cases for each function. For example, the `test_remove_comments_inline` function has test cases for:

- Lines without comments
- Lines with the `auto-ignore` directive
- Lines with inline comments
- Lines with escaped percent signs
- URL strings containing percent characters

Similarly, other test functions cover different edge cases and functionality variations of their target functions.

```mermaid
flowchart TB
    subgraph "Parameterized Test Structure"
        TestCase["Test Case Definition
        @parameterized.named_parameters()"]
        
        TestCase --> TestParams["Test Parameters
        - testcase_name
        - input data
        - expected output"]
        
        TestParams --> TestExec["Test Execution
        assertEqual(actual, expected)"]
        
        TestHelper["Test Helper Functions
        make_args()
        make_contents()
        make_patterns()
        make_search_reference_tests()"]
        
        TestHelper --> TestParams
    end
```

Sources: [arxiv_latex_cleaner/tests/arxiv_latex_cleaner_test.py:24-83](), [arxiv_latex_cleaner/tests/arxiv_latex_cleaner_test.py:230-265]()

## Integration Tests

The `IntegrationTests` class tests the entire ArXiv LaTeX Cleaner pipeline by:

1. Setting up a test environment with sample LaTeX files
2. Running the cleaner with specific configuration options
3. Comparing the output to a known "ground truth" set of files
4. Cleaning up the test environment

```mermaid
sequenceDiagram
    participant TestCase as "IntegrationTests.test_complete"
    participant Cleaner as "run_arxiv_cleaner"
    participant FileSystem as "File System"
    participant Validator as "_compare_files"
    
    Note over TestCase: Test starts
    
    TestCase->>FileSystem: Check output dir doesn't exist
    TestCase->>Cleaner: run_arxiv_cleaner with test config
    Cleaner->>FileSystem: Process and output files
    
    TestCase->>FileSystem: Get output files
    TestCase->>FileSystem: Get expected files
    TestCase->>TestCase: Compare file lists
    
    loop For each output file
        TestCase->>Validator: _compare_files
        alt Is Image
            Validator->>Validator: Compare image dimensions
        else Is Text File
            Validator->>Validator: Compare file contents
        end
        Validator->>TestCase: Assertion result
    end
    
    TestCase->>FileSystem: tearDown (clean up)
    
    Note over TestCase: Test ends
```

Sources: [arxiv_latex_cleaner/tests/arxiv_latex_cleaner_test.py:876-950]()

### Integration Test Configuration

The integration test uses a specific configuration to test various features:

- Testing with both directory and ZIP inputs
- Image resizing with allowlist and specific size limits
- Command and environment deletion
- External TikZ file handling

The test verifies that all output files match the expected files in both presence and content.

Sources: [arxiv_latex_cleaner/tests/arxiv_latex_cleaner_test.py:906-946]()

## Running Tests

To run the tests, you can use Python's built-in `unittest` module:

```
python -m unittest discover arxiv_latex_cleaner/tests
```

Or you can run the test file directly:

```
python arxiv_latex_cleaner/tests/arxiv_latex_cleaner_test.py
```

### Requirements for Running Tests

The tests require:

1. The Python dependencies listed in the project requirements
2. The `PIL` (Pillow) library for image comparison
3. Sample test data (included in the repository)

## Adding New Tests

When adding new functionality to the ArXiv LaTeX Cleaner, you should also add corresponding tests:

1. **For new functions or modifications to existing functions:**
   - Add parameterized test cases to the `UnitTests` class
   - Include a variety of edge cases and typical usage patterns

2. **For new features affecting the overall pipeline:**
   - Update the integration test to verify the new feature
   - Add sample files to the test directory
   - Update the expected "ground truth" files

### Unit Test Pattern

New unit tests should follow the existing pattern:

```python
@parameterized.named_parameters(
    {
        'testcase_name': 'descriptive_name',
        'input_param1': value1,
        'input_param2': value2,
        'true_output': expected_result,
    },
    # Additional test cases...
)
def test_your_function(self, input_param1, input_param2, true_output):
    result = arxiv_latex_cleaner.your_function(input_param1, input_param2)
    self.assertEqual(result, true_output)
```

```mermaid
flowchart TB
    subgraph "Test Addition Process"
        direction TB
        
        NewFeature["New Feature Development"]
        UnitTestAddition["Unit Test Addition
        1. Identify test cases
        2. Add to UnitTests class
        3. Test in isolation"]
        
        IntegrationUpdate["Integration Test Update
        1. Update test input files
        2. Update expected output
        3. Test full pipeline"]
        
        NewFeature --> UnitTestAddition
        UnitTestAddition --> IntegrationUpdate
        IntegrationUpdate --> Verification["Verification
        Run full test suite"]
    end
```

Sources: [arxiv_latex_cleaner/tests/arxiv_latex_cleaner_test.py:230-874]()

## Test Helpers and Utilities

The test file includes several helper functions to simplify test case creation:

1. `make_args()`: Creates a dictionary with default arguments for the cleaner
2. `make_contents()`: Generates sample LaTeX content
3. `make_patterns()`: Creates regex pattern dictionaries
4. `make_search_reference_tests()`: Defines test cases for file reference searching
5. `_compare_files()`: Utility to compare output files with expected files

These helpers make it easier to create comprehensive test cases and reduce code repetition.

Sources: [arxiv_latex_cleaner/tests/arxiv_latex_cleaner_test.py:24-226](), [arxiv_latex_cleaner/tests/arxiv_latex_cleaner_test.py:882-904]()

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [arxiv_latex_cleaner/__init__.py](arxiv_latex_cleaner/__init__.py)
- [arxiv_latex_cleaner/_version.py](arxiv_latex_cleaner/_version.py)

</details>



This document details the process for creating and publishing new releases of the arxiv-latex-cleaner tool. It covers version management, package building, and distribution to PyPI and GitHub. For information about testing before release, see [Testing](#7.1).

## 1. Version Management

The project uses semantic versioning with a "v" prefix. The current version is stored in the `__version__` variable in `_version.py`.

```mermaid
flowchart TB
    subgraph "Version Numbering"
        V["v1.0.8"] --> Major["Major (1)"]
        V --> Minor["Minor (0)"]
        V --> Patch["Patch (8)"]
    end
    
    Major --> M1["Breaking changes"]
    Minor --> M2["New features (backward compatible)"]
    Patch --> M3["Bug fixes (backward compatible)"]
```

Sources: [arxiv_latex_cleaner/_version.py:16-16]()

## 2. Release Workflow

The release process follows these key steps:

```mermaid
flowchart TD
    A["Update Version"] --> B["Run Tests"]
    B --> C["Build Package"]
    C --> D["Publish to PyPI"]
    D --> E["Create GitHub Release"]
    
    subgraph "Code Files"
        F["_version.py"] -- "contains" --> G["__version__"]
    end
    
    A --> F
```

Sources: [arxiv_latex_cleaner/_version.py:16-16]()

## 3. Detailed Release Steps

### 3.1 Update Version Number

1. Open [arxiv_latex_cleaner/_version.py]() and update the `__version__` string
2. Commit the change with a message like "Bump version to vX.Y.Z"

```mermaid
flowchart LR
    A["Developer"] -- "edits" --> B["_version.py"]
    B -- "contains" --> C["__version__ = 'vX.Y.Z'"]
    A -- "commits" --> D["Git Repository"]
    D -- "contains" --> B
```

Sources: [arxiv_latex_cleaner/_version.py:16-16]()

### 3.2 Build Distribution Package

Build both source and wheel distributions:

```
python setup.py sdist bdist_wheel
```

This creates distribution files in the `dist/` directory:
- `arxiv-latex-cleaner-X.Y.Z.tar.gz` (source distribution)
- `arxiv_latex_cleaner-X.Y.Z-py3-none-any.whl` (wheel distribution)

### 3.3 Upload to PyPI

Use twine to upload the package to PyPI:

```
twine upload dist/*
```

This makes the new version available for installation via pip:

```
pip install arxiv-latex-cleaner
```

### 3.4 Create GitHub Release

1. Go to the [Releases page](https://github.com/google-research/arxiv-latex-cleaner/releases) on GitHub
2. Click "Draft a new release"
3. Set tag version to match the version in `_version.py` (e.g., "v1.0.8")
4. Add release title and description
5. Include a changelog detailing:
   - New features
   - Bug fixes
   - Breaking changes (if any)
6. Optionally attach the built distribution files
7. Publish the release

## 4. Versioning Guidelines

| Change Type | Version Component to Increment | Example |
|-------------|--------------------------------|---------|
| Bug fixes   | Patch (Z)                      | v1.0.7 → v1.0.8 |
| New features | Minor (Y)                     | v1.0.8 → v1.1.0 |
| Breaking changes | Major (X)                 | v1.1.0 → v2.0.0 |

Sources: [arxiv_latex_cleaner/_version.py:16-16]()

## 5. Release Verification

After publishing a release, verify:

1. The package is accessible on PyPI
2. The latest version can be installed with pip
3. Basic functionality works as expected

```mermaid
sequenceDiagram
    participant Developer
    participant GitHub as GitHub Repository
    participant PyPI as PyPI Repository
    participant User
    
    Developer->>Developer: Update "_version.py"
    Developer->>GitHub: Commit and push changes
    Developer->>Developer: Build package
    Developer->>PyPI: Upload package
    Developer->>GitHub: Create release
    
    User->>PyPI: pip install arxiv-latex-cleaner
    PyPI->>User: Latest version
    User->>User: Verify functionality
```

Sources: [arxiv_latex_cleaner/_version.py:16-16]()

## 6. Hotfix Process

For critical bug fixes that need immediate release:

1. Create a branch from the tag of the latest release
2. Fix the bug
3. Update version (increment patch number)
4. Follow the standard release process
5. Document that it was a hotfix release in the release notes

## 7. Release Checklist

- [ ] Update version in `_version.py`
- [ ] Run all tests
- [ ] Update documentation if needed
- [ ] Build distribution package
- [ ] Upload to PyPI
- [ ] Create GitHub release with changelog
- [ ] Verify installation works
- [ ] Announce release if appropriate

Sources: [arxiv_latex_cleaner/_version.py:16-16]()

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [arxiv_latex_cleaner/arxiv_latex_cleaner.py](arxiv_latex_cleaner/arxiv_latex_cleaner.py)

</details>



This page provides solutions to common issues users may encounter when using arxiv-latex-cleaner. The document covers installation problems, configuration errors, file processing issues, and other challenges that might arise during the cleaning process.

For information about basic usage, see [Usage Guide](#3), and for details on configuration options, see [Configuration File](#3.2).

## Common Installation Issues

### Python Version Compatibility

Error: `SyntaxError` or import errors when running the tool.

Solution:
- Ensure you're using Python 3.9 or higher (`python --version`)
- arxiv-latex-cleaner is not compatible with older Python versions
- Create a virtual environment with a compatible Python version if needed

### Dependency Installation Problems

Error: Missing module errors for PIL, regex, or other dependencies.

Solution:
- Install dependencies manually: `pip install pillow regex`
- For PDF compression, ensure ghostscript is installed on your system:
  - Linux: `apt-get install ghostscript`
  - macOS: `brew install ghostscript`
  - Windows: Install from the ghostscript website

Sources: [README.md:22-33]()

## Troubleshooting the Cleaning Process

```mermaid
flowchart TD
    A["Error During Cleaning"] --> B{"Identify Error Phase"}
    B --> C["Input Processing"]
    B --> D["LaTeX File Cleaning"]
    B --> E["Image Processing"]
    B --> F["Output Generation"]
    
    C --> C1["Check input folder exists"]
    C --> C2["Check file permissions"]
    C --> C3["Check for zip handling"]
    
    D --> D1["LaTeX syntax issues"]
    D --> D2["Conditional blocks problems"]
    D --> D3["Command parsing issues"]
    
    E --> E1["Image resize failures"]
    E --> E2["PDF compression timeout"]
    E --> E3["TikZ/SVG conversion issues"]
    
    F --> F1["Output folder permission denied"]
    F --> F2["Size still exceeds limit"]
    F --> F3["Missing files in output"]
```

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:754-863]()

### File Not Found or Permission Issues

Error: "No such file or directory" or "Permission denied" messages.

Solution:
- Verify the input folder exists and is accessible
- Ensure you have write permissions for the output location
- If using a zip file input, verify it's a valid zip archive
- For Windows, avoid paths exceeding 260 characters

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:55-63]()

### LaTeX Command Removal Issues

Error: Commands not being removed correctly, or content removed unintentionally.

Solution:
- Check for nested commands that might not be processed correctly
- Use `--verbose` flag to see detailed processing information
- For complex custom commands, consider manually simplifying them before running the cleaner
- If text is being removed with commands when you want to keep it, use `--commands_only_to_delete` instead of `--commands_to_delete`

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:107-166](), [arxiv_latex_cleaner/arxiv_latex_cleaner.py:447-459]()

### Conditional Block Processing Problems

Error: Warning about malformed conditional trees, or content not being processed correctly.

Solution:
- The tool tries to simplify `\if` constructs (keeping true branches, removing false ones)
- For custom commands starting with `\if` that are not conditionals, add them to `--if_exceptions`
- Check your LaTeX files for unmatched `\if`, `\else`, or `\fi` statements
- Consider removing complex conditional structures manually

```mermaid
graph TD
    A["Conditional Block Processing"] --> B{"Is it \iffalse or \iftrue?"}
    B -->|"\iffalse"| C["Remove everything up to \else"]
    B -->|"\iftrue"| D["Remove \iftrue but keep content"]
    B -->|"Other \if..."| E{"Is it in exceptions list?"}
    
    C --> F["Keep content after \else"]
    C --> G["Remove \fi"]
    
    D --> H["Remove \else and everything after"]
    D --> I["Remove \fi"]
    
    E -->|"Yes"| J["Skip processing"]
    E -->|"No"| K["Process as normal conditional"]
    
    L["Error Conditions"] --> M["Unmatched \else"]
    L --> N["Unmatched \fi"]
    L --> O["Duplicate \else"]
    L --> P["Unknown conditional"]
```

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:180-370]()

### Image Processing Issues

Error: "Failed to resize image" or PDF compression issues.

Solution:
- For image resize failures:
  - Verify the image files are valid and not corrupted
  - Pre-resize problematic images manually
  - Use `--images_allowlist` to specify custom sizes for problematic images
- For PDF compression issues:
  - Ensure ghostscript is installed correctly
  - Check for timeout errors with large PDFs
  - Try manually compressing problem PDFs before running the cleaner

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:512-570]()

### TikZ and SVG Processing Problems

Error: TikZ pictures not replaced correctly or SVG files not processed.

Solution:
- For TikZ externalization:
  - Ensure the external TikZ figures are compiled and available in the specified folder
  - Verify each TikZ picture has a preceding `\tikzsetnextfilename{name}` command
  - Check file paths are correct
- For SVG processing:
  - Ensure the PDF_TEX files generated by Inkscape are in the expected location
  - Verify the SVG file paths in your LaTeX files match the actual files
  - Check that the `svg-inkscape` folder (or your custom path) exists

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:463-509]()

## Size-Related Troubleshooting

### Output Still Exceeds arXiv's 50MB Limit

Solution:
- Use more aggressive image resizing with a smaller `--im_size` value
- Enable PDF compression with `--compress_pdf`
- Use `--images_allowlist` to specify important figures that should retain higher quality
- Check for large non-image files that might be included
- Consider splitting very large papers into multiple submissions if necessary

Sources: [README.md:62-76]()

### Missing Files in Output

Problem: Some necessary files are not included in the cleaned output.

Solution:
- The cleaner only copies files that are referenced in the TeX documents
- Verify that all necessary files are properly referenced in your LaTeX code
- For files that need to be included but aren't referenced directly, copy them manually to the output folder
- Check for files that might be referenced with different paths or case sensitivity

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:600-651]()

## Pattern Replacement Issues

```mermaid
graph LR
    A["Pattern Replacement Process"] --> B["Load patterns from configuration"]
    B --> C["For each pattern in LaTeX files"]
    C --> D{"Pattern found?"}
    D -->|"Yes"| E["Extract named groups"]
    D -->|"No"| C
    E --> F["Create replacement using template"]
    F --> G["Replace pattern with new content"]
    G --> C
    
    H["Common Issues"] --> I["Regex syntax errors"]
    H --> J["Missing named groups"]
    H --> K["Template references undefined groups"]
    
    I -.-> B
    J -.-> E
    K -.-> F
```

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:895-928]()

Error: Custom pattern replacements not working as expected.

Solution:
- Verify your pattern regex syntax is correct
- Ensure all named groups used in the insertion template are defined in the pattern
- Use `--verbose` to see detailed logs of pattern matching
- Test complex regex patterns separately before including them in your config
- Remember that replacement is processed before other operations like file copying

## System-Specific Issues

### Windows Path Problems

Error: Issues with file paths on Windows systems.

Solution:
- The tool automatically handles Windows path separators by replacing `\` with `/`
- Avoid paths exceeding Windows' path length limitations
- Use forward slashes in configuration files and command arguments
- If file not found errors persist, try using relative paths instead of absolute paths

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:37-52]()

### Linux/macOS PDF Compression Issues

Error: PDF compression not working on Linux or macOS.

Solution:
- Install ghostscript via your package manager
- Verify ghostscript is in your PATH
- Check if ghostscript has appropriate permissions to read/write files
- Try running ghostscript manually to verify it works: 
  `gs -sDEVICE=pdfwrite -dCompatibilityLevel=1.4 -dNOPAUSE -dQUIET -dBATCH -sOutputFile=output.pdf input.pdf`

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:29-34](), [arxiv_latex_cleaner/arxiv_latex_cleaner.py:553-570]()

## Troubleshooting Process Diagram

```mermaid
flowchart TD
    A["Start Troubleshooting"] --> B["Run with --verbose flag"]
    B --> C{"Error identified?"}
    
    C -->|"Yes"| D["Check error message against known issues"]
    C -->|"No, but output not as expected"| E["Compare input and output manually"]
    
    D --> F{"Installation issue?"}
    F -->|"Yes"| G["Fix Python version/dependencies"]
    F -->|"No"| H{"Configuration issue?"}
    
    H -->|"Yes"| I["Check YAML syntax and arguments"]
    H -->|"No"| J{"File processing issue?"}
    
    J -->|"Yes"| K["Check file permissions and paths"]
    J -->|"No"| L{"LaTeX processing issue?"}
    
    L -->|"Yes"| M["Review custom commands/environments"]
    L -->|"No"| N{"Image processing issue?"}
    
    N -->|"Yes"| O["Check image formats and ghostscript"]
    N -->|"No"| P["Manual inspection of processing steps"]
    
    E --> Q["Check log for warnings"]
    E --> R["Compare file lists in input/output"]
    E --> S["Review LaTeX content transformations"]
    
    G --> T["Issue resolved?"]
    I --> T
    K --> T
    M --> T
    O --> T
    P --> T
    Q --> T
    R --> T
    S --> T
    
    T -->|"No"| U["Report issue on GitHub with complete details"]
    T -->|"Yes"| V["Success!"]
```

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:754-864]()

## Diagnosing Timeout Issues

Problem: The tool seems to hang or takes extremely long to process.

Solution:
- PDF compression has a 10-second timeout for each file; very large PDFs may timeout
- Use `--verbose` to identify which file is causing the hang
- Process problematic PDFs manually before running the cleaner
- For large projects with many files, consider running the cleaner on smaller subsets
- Disable image resizing and PDF compression to identify if they're causing the issue

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:553-569]()

## Reporting Unresolved Issues

If you encounter an issue not covered in this troubleshooting guide:

1. Run the tool with the `--verbose` flag to get detailed logs
2. Check the GitHub repository for existing issues
3. Report new issues with:
   - Complete error message
   - Your command-line arguments or config file
   - Information about your environment (OS, Python version)
   - A minimal example that reproduces the problem (if possible)

The repository is actively maintained, and the community can help with difficult issues.

Sources: [README.md:217-225]()