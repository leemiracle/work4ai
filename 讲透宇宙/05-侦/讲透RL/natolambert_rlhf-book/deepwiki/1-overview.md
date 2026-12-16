<!-- source: DeepWiki mcp.deepwiki.com · repo natolambert/rlhf-book · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CLAUDE.md](CLAUDE.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [book/favicon.ico](book/favicon.ico)
- [book/images/rlhf_schematic.png](book/images/rlhf_schematic.png)
- [book/images/rlhf_timeline.png](book/images/rlhf_timeline.png)
- [diagrams/tikz/rlhf_schematic_tikz.tex](diagrams/tikz/rlhf_schematic_tikz.tex)
- [diagrams/tikz/rlhf_timeline_tikz.tex](diagrams/tikz/rlhf_timeline_tikz.tex)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This document provides an overview of the `rlhf-book` repository, a multi-format technical book on Reinforcement Learning from Human Feedback (RLHF) and post-training of language models. The repository contains the full book source, reference code implementations, diagram generation tooling, and the build system that produces the published website at `https://rlhfbook.com`.

The book covers the post-training pipeline from supervised fine-tuning through reward modeling, policy optimization, and direct alignment methods, as well as advanced topics like reasoning models and RLVR. For the conceptual framework, see page 2 (RLHF Conceptual Framework).

Sources: [README.md:1-23]()

## Repository Structure

The repository is organized into four main top-level areas, plus a root-level build system.

**Top-level layout:**

```
rlhf-book/
├── book/                   # Book source and templates
│   ├── chapters/           # Markdown source files (01-introduction.md, etc.)
│   ├── images/             # Figures referenced in chapters
│   ├── assets/             # Brand assets (covers, logos)
│   ├── templates/          # Pandoc templates (HTML, PDF, EPUB, DOCX)
│   ├── scripts/            # Build utility scripts
│   ├── data/               # Library data (library.json)
│   └── metadata.yml        # Book metadata for Pandoc
├── code/                   # Reference implementations
│   ├── policy_gradients/   # PPO, REINFORCE, GRPO, RLOO
│   ├── reward_models/      # Preference RM, ORM, PRM training
│   └── direct_alignment/   # DPO and variants
├── diagrams/               # Diagram source files
│   ├── scripts/            # Python/matplotlib generation scripts
│   ├── tikz/               # LaTeX/TikZ sources
│   └── specs/              # YAML specifications
├── build/                  # Generated output (git-ignored)
├── Makefile                # Root build orchestration
└── pyproject.toml          # Python env for diagram/script deps
```

The following diagram maps the major subsystems and their relationships:

**Repository component dependencies**

```mermaid
graph TD
    subgraph "book/"
        chapters["book/chapters/*.md"]
        templates["book/templates/"]
        images["book/images/"]
        meta["book/metadata.yml\nbook/chapters/bib.bib\nbook/templates/ieee.csl"]
    end

    subgraph "diagrams/"
        tikz["diagrams/tikz/*.tex"]
        pyScripts["diagrams/scripts/*.py"]
        specs["diagrams/specs/*.yaml"]
        diagMake["diagrams/Makefile"]
    end

    subgraph "code/"
        pg["code/policy_gradients/"]
        rm["code/reward_models/"]
        da["code/direct_alignment/"]
    end

    subgraph "Build"
        rootMake["Makefile"]
        pyproj["pyproject.toml"]
    end

    subgraph "build/"
        html["build/html/"]
        pdf["build/pdf/book.pdf"]
        epub["build/epub/book.epub"]
        kindle["build/kindle/book.kindle.epub"]
        docx["build/docx/book.docx"]
        latex["build/latex/ + arxiv.zip"]
    end

    tikz --> diagMake
    pyScripts --> diagMake
    specs --> diagMake
    diagMake -->|"PNG/SVG to book/images/"| images

    chapters --> rootMake
    templates --> rootMake
    images --> rootMake
    meta --> rootMake

    rootMake --> html
    rootMake --> pdf
    rootMake --> epub
    rootMake --> kindle
    rootMake --> docx
    rootMake --> latex
```

Sources: [README.md:25-45](), [Makefile:7-16](), [CLAUDE.md:30-45]()

## Book Content Structure

The book source lives in `book/chapters/` as numbered Markdown files. The `CHAPTERS` variable in the `Makefile` collects all `book/chapters/*.md` files (excluding `README.md`) and concatenates them in filename order for Pandoc.

Major topic areas covered include:

| Area | Topics |
|------|--------|
| Introductions | RLHF overview, historical development, seminal works |
| Problem Setup | Training pipeline overview, preferences, preference data collection |
| Core Methods | Reward modeling, instruction tuning, rejection sampling, policy gradients |
| Direct Alignment | DPO and variants, preference optimization without RL loop |
| Regularization | KL divergence, pretraining gradients, evaluation methods |
| Advanced Topics | Reasoning models, RLVR, inference-time scaling, tool use, agents |
| Practical Appendices | Style effects, compute costs, training stability, model merging |

For a detailed map of chapters, see page 3 (Book Content Structure). For advanced topics, see page 3.1. For practical appendix content, see page 3.2.

The bibliography is at `book/chapters/bib.bib`, processed with `citeproc` and the `book/templates/ieee.csl` citation style.

Sources: [Makefile:12-13](), [README.md:25-55]()

## RLHF Conceptual Framework

The book covers three main post-training stages that build on a base language model:

**Post-training pipeline overview**

```mermaid
flowchart TB
    base["Base Language Model"]
    sft["SFT Model\n(Supervised Fine-Tuning)"]
    pref["Human Preference Data"]
    rm["Reward Model\n(Bradley-Terry / ORM / PRM)"]
    rl["RL Optimization\n(PPO / GRPO / RLOO)"]
    aligned["RLHF-Aligned Model"]
    dpo["Direct Alignment\n(DPO / IPO / SimPO / KTO)"]

    base --> sft
    pref --> rm
    sft --> rl
    rm --> rl
    sft -.->|"KL reference"| rl
    rl --> aligned

    sft --> dpo
    pref --> dpo
    dpo --> aligned
```

- **SFT (Supervised Fine-Tuning)**: Trains the base model on instruction-response pairs.
- **Reward Modeling**: Trains a model to predict human preference scores from pairwise comparison data.
- **Policy Optimization**: Uses RL algorithms (PPO, GRPO, RLOO, etc.) with the reward model as a signal; a KL divergence penalty relative to the SFT model prevents reward hacking.
- **Direct Alignment**: Methods such as DPO bypass the RL loop by optimizing the policy directly from preference data.

For implementation details, see page 2.2 (Policy Optimization Methods) and page 2.3 (Alternative Alignment Approaches). Reference implementations are in `code/policy_gradients/` and `code/direct_alignment/`.

Sources: [README.md:48-54](), [diagrams/tikz/rlhf_schematic_tikz.tex:1-75]()

## Build System

The root `Makefile` orchestrates a Pandoc-based pipeline. Chapter files are concatenated by the `CONTENT` variable using `awk`, then piped to `pandoc` with format-specific argument sets.

**Makefile build targets**

```mermaid
flowchart LR
    subgraph "Inputs"
        md["book/chapters/*.md\n(via CONTENT awk concat)"]
        meta["book/metadata.yml"]
        imgs["book/images/"]
        tmpls["book/templates/"]
        bib["book/chapters/bib.bib\nbook/templates/ieee.csl"]
    end

    subgraph "Makefile targets"
        all["all / book"]
        htmlT["html\nnested_html"]
        pdfT["pdf"]
        epubT["epub"]
        kindleT["kindle"]
        docxT["docx"]
        latexT["latex"]
        csT["rl-cheatsheet"]
        filesT["files"]
        pgfT["pagefind"]
    end

    subgraph "Outputs"
        htmlO["build/html/index.html\nbuild/html/c/*.html\nbuild/html/library.html"]
        pdfO["build/pdf/book.pdf"]
        epubO["build/epub/book.epub"]
        kindleO["build/kindle/book.kindle.epub"]
        docxO["build/docx/book.docx"]
        latexO["build/latex/book.tex\nbuild/arxiv.zip"]
        csO["build/html/rl-cheatsheet/"]
    end

    md --> all
    meta --> all
    imgs --> all
    tmpls --> all
    bib --> all

    all --> htmlT
    all --> pdfT
    all --> epubT
    all --> kindleT
    all --> docxT
    all --> csT

    htmlT --> htmlO
    pdfT --> pdfO
    epubT --> epubO
    kindleT --> kindleO
    docxT --> docxO
    latexT --> latexO
    csT --> csO

    filesT -->|"copies assets, PDF, EPUB\ninto build/html/"| htmlO
    pgfT -->|"npx pagefind\nsearch index"| htmlO
```

Key Makefile variables:

| Variable | Value |
|----------|-------|
| `CHAPTERS` | `book/chapters/*.md` (excludes `README.md`) |
| `CONTENT` | `awk` concatenation of `$(CHAPTERS)` |
| `METADATA` | `book/metadata.yml` |
| `BIBLIOGRAPHY` | `--bibliography=book/chapters/bib.bib --citeproc --csl=book/templates/ieee.csl` |
| `FILTER_ARGS` | `--filter pandoc-crossref` |
| `MATH_FORMULAS` | `--mathjax` (HTML); `--mathml` (EPUB) |
| `OUTPUT_FILENAME` | `book` |

For full build pipeline details, see page 4 (Build System). For the CI/CD deployment pipeline, see page 4.1.

Sources: [Makefile:1-99](), [Makefile:100-270]()

## Usage Guide

### Building the Book

| Command | Description | Primary Output |
|---------|-------------|----------------|
| `make` or `make book` | All formats (epub, kindle, html, pdf, docx, rl-cheatsheet) | `build/` |
| `make html` | HTML site + per-chapter HTML | `build/html/index.html`, `build/html/c/*.html` |
| `make pdf` | PDF via pdflatex | `build/pdf/book.pdf` |
| `make epub` | EPUB | `build/epub/book.epub` |
| `make kindle` | Kindle EPUB (Lua math filter) | `build/kindle/book.kindle.epub` |
| `make docx` | Word document | `build/docx/book.docx` |
| `make latex` | LaTeX source + arXiv bundle | `build/latex/book.tex`, `build/arxiv.zip` |
| `make files` | Copies assets, PDF, EPUB into HTML tree | `build/html/` |
| `make pagefind` | Builds search index (runs `html` + `files` first) | `build/html/_pagefind/` |
| `make clean` | Removes `build/` | — |

Run `make files` after `make html` to populate `build/html/` with images, JS files, PDF, and EPUB assets needed by the website.

### Dependencies

- **Pandoc** (3.7.0.2 used in CI): document conversion
- **pandoc-crossref**: cross-reference filter (`FILTER_ARGS`)
- **pdflatex** (basictex / texlive): for `make pdf` and `make latex`
- **make**: build automation
- **uv** + Python ≥ 3.11: for diagram generation scripts and LaTeX post-processing scripts
- **Node.js** / `npx`: for `pagefind` search indexing

Python dependencies are declared in `pyproject.toml` at the root (matplotlib, transformers, datasets). The `code/` subdirectory has its own `pyproject.toml` for ML dependencies.

Sources: [Makefile:88-99](), [Makefile:236-270](), [CLAUDE.md:10-27](), [pyproject.toml:1-19]()

## Website Structure

`make html` produces both a single-page version and a per-chapter multi-page version. `make files` populates the full asset tree needed for the deployed site.

**build/html/ directory layout**

```mermaid
flowchart TD
    root["build/html/"]
    root --> idx["index.html\n(full single-page book)"]
    root --> lib["library.html\n(RLHF Model Completions Library)"]
    root --> chap["c/\n(per-chapter HTML)"]
    root --> imgs["c/images/\n(book/images/ copied here)"]
    root --> assets["assets/\n(brand assets)"]
    root --> js["*.js\nnav.js, header-anchors.js,\ntable-scroll.js, citation-tooltips.js,\ncopy-code.js, conversation.js"]
    root --> css["style.css"]
    root --> pdf["book.pdf"]
    root --> epubf["book.epub\nbook.kindle.epub"]
    root --> fav["favicon.ico"]
    root --> redir["_redirects\n(Netlify URL migrations)"]
    root --> cheet["rl-cheatsheet/\n(PDF + HTML cheatsheet)"]
    root --> data["data/library.json"]
    chap --> chapfiles["01-introduction.html\n02-related-works.md → html\n... (one per chapter)"]
```

- `build/html/index.html`: Single-page book built with `book/templates/html.html`
- `build/html/c/*.html`: Per-chapter pages built with `book/templates/chapter.html`
- `build/html/library.html`: Copied from `book/templates/library.html`
- JS files are sourced from `book/templates/` and copied to both `build/html/` and `build/html/c/`

For template and CSS details, see page 4.2 (Document Templates).

Sources: [Makefile:136-162](), [Makefile:236-268]()

## Licensing

The repository uses dual licensing:

- **Code** (build system, templates): MIT License
- **Content** (chapters, images): Creative Commons Non-Commercial Attribution License (CC BY-NC 4.0)

Proper attribution should be given when citing or referencing the book.

Sources: [README.md:4-8]()

## Citation

For academic or technical references to this book, use the following citation format:

```
@book{rlhf2024,
  author       = {Nathan Lambert},
  title        = {Reinforcement Learning from Human Feedback},
  year         = {2024},
  publisher    = {Online},
  url          = {https://rlhfbook.com}
}
```

Sources: [README.md:11-23]()

---

