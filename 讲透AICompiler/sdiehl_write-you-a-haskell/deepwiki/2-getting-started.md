<!-- source: DeepWiki mcp.deepwiki.com · repo sdiehl/write-you-a-haskell · page 2 Getting Started · fetched 2026-11-17 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [010_renamer.md](010_renamer.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [img/cover-kindle.jpg](img/cover-kindle.jpg)
- [stack.yaml](stack.yaml)
- [template.html](template.html)
- [write-you-a-haskell.cabal](write-you-a-haskell.cabal)

</details>



This document explains how to set up, build, and use the Write You a Haskell tutorial repository. It covers installation of dependencies, building documentation in various formats, working with the code examples, and navigating the tutorial structure.

For information about the overall project structure and goals, see [Overview](#1). For details about the theoretical foundations covered in the tutorial, see [Theoretical Foundations](#3).

## Repository Overview

The Write You a Haskell repository is a comprehensive tutorial for building a modern functional compiler from first principles. It combines educational content with a complete working implementation of a Haskell-like compiler called ProtoHaskell.

### Repository Structure

```mermaid
graph TD
    subgraph "Source Content"
        A["Markdown Chapters<br/>000_introduction.md<br/>001_basics.md<br/>002_parsers.md<br/>etc."]
        B["Code Examples<br/>chapter*/"]
        C["Images & Assets<br/>img/"]
        D["Templates<br/>template.html<br/>template.latex"]
    end
    
    subgraph "Build System"
        E["Makefile<br/>Build Orchestration"]
        F["Stack Configuration<br/>stack.yaml<br/>write-you-a-haskell.cabal"]
        G["Pandoc Filter<br/>includes.hs"]
    end
    
    subgraph "Output Formats"
        H["HTML Files<br/>*.html"]
        I["Combined PDF<br/>WYAH.pdf"]
        J["EPUB<br/>WYAH.epub"]
        K["Tutorial Index<br/>tutorial.html"]
    end
    
    A --> E
    B --> E
    C --> E
    D --> E
    E --> F
    F --> G
    G --> H
    G --> I
    G --> J
    E --> K
```

Sources: [README.md:1-120](), [Makefile:1-56](), [stack.yaml:1-7](), [write-you-a-haskell.cabal:1-22]()

## Prerequisites

### Required Dependencies

The following tools must be installed before building the project:

| Tool | Purpose | Installation |
|------|---------|-------------|
| `stack` or `cabal` | Haskell build system | [Install Stack](https://docs.haskellstack.org/en/stable/README/) |
| `pandoc` | Document converter | Installed via cabal dependencies |
| `alex` | Lexer generator | Installed via build-tools |
| `happy` | Parser generator | Installed via build-tools |

### Optional Dependencies (for PDF generation)

For PDF output, LaTeX packages are required:

```bash
sudo apt-get install texlive-xetex texlive-latex-extra
sudo apt-get install xzdec
sudo tlmgr install zapfding
```

Sources: [README.md:74-82](), [write-you-a-haskell.cabal:20-21]()

## Building the Documentation

### Build System Architecture

```mermaid
graph LR
    subgraph "Input Sources"
        A["SRC Variable<br/>000_introduction.md<br/>001_basics.md<br/>002_parsers.md<br/>003_lambda_calculus.md<br/>etc."]
        B["FILTER<br/>includes.hs"]
        C["TEMPLATE_HTML<br/>template.html"]
        D["TEMPLATE_TEX<br/>template.latex"]
    end
    
    subgraph "Build Process"
        E["PANDOC<br/>pandoc executable"]
        F["FLAGS<br/>--standalone --toc --mathjax"]
        G["MATHJAX<br/>MathJax CDN URL"]
    end
    
    subgraph "Output Targets"
        H["HTML<br/>%.html rule"]
        I["PDF<br/>pdf target"]
        J["EPUB<br/>epub target"]
        K["INDEX<br/>tutorial.html"]
    end
    
    A --> E
    B --> E
    C --> E
    D --> E
    E --> F
    F --> G
    E --> H
    E --> I
    E --> J
    E --> K
```

Sources: [Makefile:1-53]()

### Using Stack (Recommended)

To build all HTML documentation:

```bash
stack exec make
```

To generate PDF output:

```bash
stack exec make pdf
```

To generate EPUB output:

```bash
stack exec make epub
```

To build only the main index page:

```bash
stack exec make index
```

### Using Cabal

```bash
cabal sandbox init
cabal install --only-dependencies
cabal exec bash
make
```

Sources: [README.md:68-98]()

## Build System Details

### Makefile Configuration

The `Makefile` defines several key variables and targets:

| Variable | Value | Purpose |
|----------|-------|---------|
| `PANDOC` | `pandoc` | Document converter executable |
| `IFORMAT` | `markdown` | Input format specification |
| `MATHJAX` | MathJax CDN URL | Mathematical notation rendering |
| `FLAGS` | `--standalone --toc --toc-depth=2` | Pandoc conversion flags |
| `FILTER` | `includes.hs` | Custom pandoc filter |
| `SRC` | List of `.md` files | Source chapter files |

### Build Targets

```mermaid
graph TD
    A["make all"] --> B["Build all HTML + top"]
    A --> C["$(OBJ)<br/>Individual HTML files"]
    A --> D["top target<br/>tutorial.html"]
    
    E["make pdf"] --> F["WYAH.pdf<br/>Combined PDF"]
    G["make epub"] --> H["WYAH.epub<br/>EPUB format"]
    I["make clean"] --> J["Remove *.html *.pdf"]
    
    K["%.html rule"] --> L["pandoc with HTML template"]
    M["%.pdf rule"] --> N["pandoc with LaTeX template"]
    O["%.epub rule"] --> P["pandoc with EPUB settings"]
```

Sources: [Makefile:28-55]()

## Available Output Formats

### Online Documentation

The tutorial is available online in multiple formats:

- **HTML**: http://dev.stephendiehl.com/fun/
- **PDF**: http://dev.stephendiehl.com/fun/WYAH.pdf

### Local Build Outputs

When building locally, the following files are generated:

| Format | Files | Description |
|--------|-------|-------------|
| HTML | `*.html` | Individual chapter pages |
| HTML | `tutorial.html` | Combined tutorial index |
| PDF | `WYAH.pdf` | Complete tutorial as PDF |
| EPUB | `WYAH.epub` | E-book format |

Sources: [README.md:23-27]()

## Chapter Structure and Progress

### Completed Chapters

The tutorial currently includes the following completed chapters:

```mermaid
graph TD
    A["Chapter 1<br/>Introduction<br/>000_introduction.html"] --> B["Chapter 2<br/>Haskell Basics<br/>001_basics.html"]
    B --> C["Chapter 3<br/>Parsing<br/>002_parsers.html"]
    C --> D["Chapter 4<br/>Lambda Calculus<br/>003_lambda_calculus.html"]
    D --> E["Chapter 5<br/>Type Systems<br/>004_type_systems.html"]
    E --> F["Chapter 6<br/>Evaluation<br/>005_evaluation.html"]
    F --> G["Chapter 7<br/>Hindley-Milner<br/>006_hindley_milner.html"]
    G --> H["Chapter 8<br/>ProtoHaskell Design<br/>007_path.html"]
    H --> I["Chapter 9<br/>Extended Parser<br/>008_extended_parser.html"]
    I --> J["Chapter 10<br/>Custom Datatypes<br/>009_datatypes.html"]
    J --> K["Chapter 11<br/>Renamer<br/>010_renamer.html"]
```

### Planned Chapters

Additional chapters are planned but not yet complete:

- Chapter 12: Pattern Matching & Desugaring
- Chapter 13: System-F
- Chapter 14: Type Classes
- Chapters 15-28: Advanced compiler topics

Sources: [README.md:33-61]()

## Working with Code Examples

### Cabal Project Structure

The repository includes a complete Haskell project configured via `write-you-a-haskell.cabal`:

```mermaid
graph LR
    A["write-you-a-haskell.cabal"] --> B["executable<br/>write-you-a-haskell"]
    B --> C["main-is: Main.hs"]
    B --> D["build-depends<br/>base, pretty, containers<br/>transformers, haskeline<br/>pandoc"]
    B --> E["build-tools<br/>alex, happy"]
    B --> F["default-language<br/>Haskell2010"]
```

### Stack Configuration

The `stack.yaml` file configures the project to use LTS 4.2:

- **Resolver**: `lts-4.2`
- **Packages**: Current directory (`.`)
- **Extra dependencies**: None required

Sources: [write-you-a-haskell.cabal:1-22](), [stack.yaml:1-7]()

## Development Workflow

### Building and Testing

1. **Initial setup**:
   ```bash
   git clone https://github.com/sdiehl/write-you-a-haskell.git
   cd write-you-a-haskell
   ```

2. **Build documentation**:
   ```bash
   stack exec make
   ```

3. **View results**:
   - Open `tutorial.html` for the main index
   - Open individual `*.html` files for specific chapters

### File Organization

Generated files are ignored by git as specified in `.gitignore`:

| Pattern | Description |
|---------|-------------|
| `*.html` | Generated HTML documentation |
| `*.hi`, `*.o` | Haskell compilation artifacts |
| `.stack-work/` | Stack build directory |
| `dist/` | Cabal build directory |
| `includes` | Generated pandoc filter |

Sources: [.gitignore:1-15]()

## Contributing and Deployment

For information about contributing to the project, see the contributing guidelines referenced in the README. The project welcomes contributions for grammar corrections, clarifications, and error fixes.

The documentation is automatically built and deployed via Travis CI, with deployment handled by the `deploy.sh` script.

Sources: [README.md:100-108]()

---

