<!-- source: DeepWiki mcp.deepwiki.com · repo floodsung/Deep-Learning-Papers-Reading-Roadmap · page 4 Paper Download Utility · fetched 2026-11-19 -->

# Paper Download Utility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [download.py](download.py)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

The Paper Download Utility is a Python script that automatically downloads all academic papers referenced in the Deep Learning Papers Reading Roadmap. It parses the README.md file, extracts paper links, and creates a structured directory system that mirrors the roadmap's organization. This tool allows users to build a local library of the papers for offline reading and reference.

For information about the overall structure of the reading roadmap, see [Reading Roadmap Structure](#2). For details on installation and dependencies, see [Installation and Dependencies](#4.1).

## Overview

The download utility (`download.py`) is designed to transform the curated list of papers in the repository's README into a local collection of downloadable PDFs and HTML files, organized according to the roadmap's hierarchical structure.

```mermaid
flowchart TD
    A["download.py"] --> B["Parse README.md"]
    B --> C["Extract Paper Links"]
    C --> D["Process Each Link"]
    D --> E{"Link Type?"}
    
    E -->|"PDF Link"| F["Clean PDF Link"]
    E -->|"HTML Link"| G["Process HTML Link"]
    
    F --> H{"Should Download?"}
    G --> H
    
    H -->|"Yes"| I["Download File"]
    H -->|"No"| J["Skip"]
    
    I --> K["Save to Directory Structure"]
    I -->|"Error"| L["Add to Failures List"]
    
    K --> M["Continue to Next Link"]
    J --> M
    L --> M
    
    M --> N["Report Results"]
```

Sources: [download.py:72-135]()

## Key Features

- **Automatic README parsing**: Converts Markdown to HTML and traverses the document structure
- **Intelligent link processing**: Handles different link formats, including arXiv links
- **Organized output**: Creates nested folders matching the roadmap sections
- **Error handling**: Captures and reports download failures
- **Configurable behavior**: Command-line options for customization

## Code Architecture

The utility consists of several modular functions working together to accomplish the downloading task:

```mermaid
classDiagram
    class "download_py" {
        +main()
        +download_pdf()
        +clean_pdf_link()
        +clean_text()
        +print_title()
        +get_extension()
        +shorten_title()
    }
    
    "main()" --> "download_pdf()"
    "main()" --> "clean_pdf_link()"
    "main()" --> "clean_text()"
    "main()" --> "print_title()"
    "main()" --> "get_extension()"
    "main()" --> "shorten_title()"
```

Sources: [download.py:24-71](), [download.py:72-135]()

## Core Functions

### download_pdf()

Downloads a paper from a given link and saves it to the specified location with the provided name.

```python
# Downloads a PDF from the provided link
# Handles HTTP errors and connection timeouts
```

Sources: [download.py:24-35]()

### clean_pdf_link()

Prepares arXiv and other links for direct download by ensuring they point to the PDF version.

```python
# Converts arXiv 'abs' links to 'pdf' links
# Adds .pdf extension if necessary
```

Sources: [download.py:37-44]()

### clean_text()

Sanitizes text for use as file or directory names by replacing problematic characters.

Sources: [download.py:46-49]()

## Command-Line Options

The utility provides several command-line options to customize its behavior:

| Option | Description | Default |
|--------|-------------|---------|
| `-d DIRECTORY` | Specify output directory | `pdfs` |
| `--no-html` | Skip HTML links | `False` |
| `--overwrite` | Remove existing output directory before downloading | `False` |

Sources: [download.py:74-77]()

## Directory Structure Creation

The utility creates a hierarchical directory structure that mirrors the organization of the roadmap in the README:

```mermaid
graph TD
    A["pdfs/"] --> B["1_History_and_Basics/"]
    A --> C["2_Deep_Learning_Methods/"]
    A --> D["3_Applications/"]
    
    B --> B1["1.0_Books/"]
    B --> B2["1.1_Surveys/"]
    
    C --> C1["2.1_Model_Architectures/"]
    C --> C2["2.2_Optimization_Techniques/"]
    C --> C3["2.3_Generative_Models/"]
    
    subgraph "Example Paper Files"
        C1 --> P1["AlexNet.pdf"]
        C1 --> P2["VGGNet.pdf"]
        C1 --> P3["ResNet.pdf"]
        C3 --> P4["GAN.pdf"]
    end
```

Sources: [download.py:97-103]()

## Processing and Download Flow

The download process follows these steps:

1. **Parse README**: Converts the README.md to HTML using mistune
2. **Traverse Structure**: Identifies h1 and h2 headings to create the directory structure
3. **Extract Links**: Finds links within paragraph elements
4. **Process Links**: Cleans links and determines file extensions
5. **Download Files**: Saves files to the appropriate directory, respecting the --no-html flag
6. **Track Results**: Records any failed downloads for reporting

```mermaid
sequenceDiagram
    participant "download.py" as D
    participant "README.md" as R
    participant "Directory Structure" as DS
    participant "Paper Source" as PS
    
    D->>R: Read and parse
    R-->>D: HTML structure
    
    loop For each heading
        D->>DS: Create appropriate directory
    end
    
    loop For each link
        D->>D: Clean link
        D->>D: Determine extension
        D->>PS: Request paper
        PS-->>D: Paper content
        D->>DS: Save to appropriate directory
    end
    
    D->>D: Report results and failures
```

Sources: [download.py:87-135]()

## Error Handling

The utility handles several types of errors:

- HTTP 404 errors when papers are no longer available
- Socket timeout errors when connections take too long
- Keyboard interrupts for user cancellation
- General exceptions for other issues

All failures are tracked and reported at the end of the download process.

Sources: [download.py:30-35](), [download.py:119-127](), [download.py:132-135]()

## Dependencies

The utility relies on several Python packages:

| Dependency | Version | Purpose |
|------------|---------|---------|
| mistune | >=0.7.2 | Markdown parsing |
| beautifulsoup4 | >=4.4.1 | HTML parsing |
| six | >=1.10.0 | Python 2/3 compatibility |
| requests | (not specified) | HTTP requests |

Sources: [requirements.txt:1-3](), [download.py:7-11]()

## Usage Examples

### Basic usage (download all papers to default directory)
```
python download.py
```

### Specify a custom download directory
```
python download.py -d my_papers
```

### Skip HTML files and only download PDFs
```
python download.py --no-html
```

### Start fresh by overwriting existing downloads
```
python download.py --overwrite
```

### Combine options
```
python download.py -d deep_learning_papers --no-html --overwrite
```

Sources: [download.py:74-80]()

## Conclusion

The Paper Download Utility is a valuable companion tool for the Deep Learning Papers Reading Roadmap, enabling easy offline access to all referenced papers. By automating the download process and organizing papers according to the roadmap's structure, it saves time and enhances the learning experience for users following the roadmap.

---

