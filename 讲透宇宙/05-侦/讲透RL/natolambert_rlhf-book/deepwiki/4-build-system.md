<!-- source: DeepWiki mcp.deepwiki.com · repo natolambert/rlhf-book · page 4 Build System · fetched 2026-12-07 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [README.md](README.md)
- [book/favicon.ico](book/favicon.ico)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

The Build System is responsible for converting the RLHF book's source markdown files into multiple output formats (PDF, EPUB, HTML, and DOCX). It leverages Pandoc as the core conversion engine, with Make orchestrating the process, and supports features like cross-references, bibliographic citations, and mathematical equations. This document covers the build configuration, build process, output generation, and automated deployment. For information about the book content organization, see [Book Content Structure](#3).

Sources: [Makefile:1-20](), [README.md:26-42]()

## Build System Architecture

The build system consists of several interconnected components that transform markdown content into publication-ready formats.

### High-Level Architecture

```mermaid
flowchart TB
    subgraph "ContentSources"
        A["Markdown Chapters (chapters/*.md)"]
        B["Metadata.yml"]
        C["Images Directory (images/)"]
        D["Templates Directory (templates/)"]
        E["Bibliography (chapters/bib.bib)"]
    end
    
    subgraph "BuildProcess"
        F["Makefile"]
        G["Pandoc"]
        H["Filters (pandoc-crossref)"]
    end
    
    subgraph "OutputFormats"
        I["PDF (build/pdf/book.pdf)"]
        J["EPUB (build/epub/book.epub)"]
        K["HTML (build/html/index.html)"]
        L["DOCX (build/docx/book.docx)"]
    end
    
    A --> F
    B --> F
    C --> F
    D --> F
    E --> F
    
    F --> G
    H --> G
    
    G --> I
    G --> J
    G --> K
    G --> L
```

Sources: [Makefile:5-19](), [Makefile:53-58](), [README.md:72-84]()

### File Transformation Flow

```mermaid
flowchart LR
    A["CHAPTERS (chapters/*.md)"] --> B["Content Aggregation (awk)"]
    M["METADATA (metadata.yml)"] --> B
    
    subgraph "PandocProcessing"
        B --> C["CONTENT_FILTERS"]
        C --> D["PANDOC_COMMAND"]
        E["TEMPLATES (templates/)"] --> D
        F["ARGS (TOC, MATH, etc)"] --> D
        G["Format-specific ARGS"] --> D
    end
    
    D --> H["Output Files"]
    
    I["IMAGES (images/)"] -.-> H
    
    H --> J["book.pdf"]
    H --> K["book.epub"]
    H --> L["index.html"]
    H --> N["book.docx"]
```

Sources: [Makefile:22-46](), [README.md:44-57]()

## Configuration and Usage

The build system is configured through variables and targets defined in the Makefile.

### Key Configuration Variables

| Variable | Description | Value |
|----------|-------------|-------|
| `BUILD` | Output directory | `build` |
| `OUTPUT_FILENAME` | Base name for outputs | `book` |
| `OUTPUT_FILENAME_HTML` | HTML output filename | `index` |
| `CHAPTERS` | Source markdown files | `$(wildcard chapters/*.md)` |
| `TOC` | Table of contents settings | `--toc --toc-depth 3` |
| `METADATA_ARGS` | Metadata inclusion | `--metadata-file $(METADATA)` |
| `BIBLIOGRAPHY` | Citation settings | `--bibliography=chapters/bib.bib --citeproc --csl=templates/ieee.csl` |
| `FILTER_ARGS` | Pandoc filter settings | `--filter pandoc-crossref` |

Sources: [Makefile:5-32]()

### Build Targets

| Target | Description | Command |
|--------|-------------|---------|
| `all` or `book` | Build all formats | `make` |
| `pdf` | PDF output only | `make pdf` |
| `epub` | EPUB output only | `make epub` |
| `html` | HTML output only | `make html` |
| `docx` | DOCX output only | `make docx` |
| `latex` | LaTeX source output | `make latex` |
| `clean` | Remove all built files | `make clean` |
| `files` | Copy supporting files | `make files` |

Sources: [Makefile:80-84](), [Makefile:98-112](), [README.md:373-389]()

## HTML Website Structure

The build system creates a specialized structure for the HTML output to support both a comprehensive view and individual chapter pages.

```mermaid
flowchart TB
    A["build/html/index.html"] --> B["Main Landing Page"]
    
    A --> C["Chapter Navigation"]
    
    C --> D["build/html/c/01-introduction.html"]
    C --> E["build/html/c/02-installation.html"]
    C --> F["...additional chapters"]
    
    G["book.pdf"] -.-> B
    H["favicon.ico"] -.-> B
    
    I["images/"] -.-> D
    I -.-> E
    I -.-> F
    
    J["JavaScript Files (*.js)"] -.-> B
    J -.-> D
    J -.-> E
    J -.-> F
```

Sources: [Makefile:133-152](), [Makefile:208-218]()

## Build Process Details

### Content Aggregation

The build process begins by combining all chapter files with proper spacing:

```
CONTENT = awk 'FNR==1 && NR!=1 {print "\n\n"}{print}' $(CHAPTERS)
```

This concatenated content is then piped through optional filters before being processed by Pandoc.

Sources: [Makefile:22-23]()

### Format-Specific Processing

Each output format has specialized arguments and templates:

| Format | Template | Specific Arguments |
|--------|----------|-------------------|
| HTML | `templates/html.html` | `--standalone --to html5 --listings` |
| PDF | `templates/pdf.tex` | `--pdf-engine xelatex --listings` |
| EPUB | `templates/epub.html` | `--epub-cover-image $(COVER_IMAGE)` |
| DOCX | N/A | `--reference-doc templates/docx.docx` |

Each format also has its own build rule with specific post-processing steps, particularly for HTML which requires copying additional resources and generating individual chapter files.

Sources: [Makefile:42-46](), [Makefile:111-203]()

### Special Processing for LaTeX/PDF

The PDF output requires additional processing to handle LaTeX-specific requirements:

1. Generate LaTeX file with Pandoc
2. Copy images to the build directory
3. Normalize image paths
4. Fix Unicode characters for LaTeX compatibility
5. Copy bibliography files

This ensures that the PDF output displays correctly and that LaTeX can process all elements properly.

Sources: [Makefile:155-194]()

## Automated Deployment

The repository uses GitHub Actions to automatically build and deploy the book to GitHub Pages.

```mermaid
flowchart TB
    A["Git Push to main Branch"] --> B["GitHub Actions Workflow"]
    
    subgraph "BuildProcess"
        B --> C["Install Dependencies (brew)"]
        C --> D["Set up LaTeX PATH"]
        D --> E["Clean and Create build Directory"]
        E --> F["Run make and make files"]
    end
    
    F --> G["Setup GitHub Pages"]
    G --> H["Upload HTML Files"]
    H --> I["Deploy to GitHub Pages"]
    I --> J["Published at rlhfbook.com"]
```

The GitHub Actions workflow:
1. Installs required dependencies (Pandoc, Make, pandoc-crossref, BasicTeX)
2. Sets up the proper environment paths
3. Builds all formats using the Makefile
4. Uploads the HTML output to GitHub Pages
5. Deploys to the book's website

Sources: [.github/workflows/static.yml:1-78]()

## Dependencies and Requirements

Building the book requires several external tools:

| Dependency | Purpose | Installation (Linux) | Installation (Mac) |
|------------|---------|----------------------|-------------------|
| Pandoc | Core conversion engine | `apt-get install pandoc` | `brew install pandoc` |
| Make | Build orchestration | `apt-get install make` | `brew install make` |
| pandoc-crossref | Cross-references | N/A | `brew install pandoc-crossref` |
| LaTeX | PDF generation | `apt-get install texlive-fonts-recommended texlive-xetex` | `brew install --cask basictex` |

Sources: [README.md:44-69](), [.github/workflows/static.yml:27-41]()

## Customization Options

The build system supports several customization options:

1. **Content Filters**: Process markdown before conversion using pipe commands
   ```
   CONTENT_FILTERS = sed 's/@pagebreak/"<div style=\"page-break-before: always;\"><\/div>"/g'
   ```

2. **Templates**: Modify files in the `templates/` directory to change the appearance of output formats

3. **Build Configuration**: Adjust variables in the Makefile to change output paths, filenames, or Pandoc options

Sources: [README.md:320-338](), [README.md:396-401](), [Makefile:23-24]()

---

