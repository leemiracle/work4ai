<!-- source: DeepWiki mcp.deepwiki.com · repo natolambert/rlhf-book · page 5 Repository Information · fetched 2026-12-07 -->

# Repository Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/gemini-feedback/SKILL.md](.claude/skills/gemini-feedback/SKILL.md)
- [.claude/skills/push-to-pr/SKILL.md](.claude/skills/push-to-pr/SKILL.md)
- [.claude/skills/update-pr-body/SKILL.md](.claude/skills/update-pr-body/SKILL.md)
- [.gitignore](.gitignore)
- [CLAUDE.md](CLAUDE.md)
- [book/chapters/appendix-00-references.md](book/chapters/appendix-00-references.md)
- [book/favicon.ico](book/favicon.ico)
- [book/images/rlhf_schematic.png](book/images/rlhf_schematic.png)
- [book/images/rlhf_timeline.png](book/images/rlhf_timeline.png)
- [diagrams/scripts/generate_interleaved_thinking.py](diagrams/scripts/generate_interleaved_thinking.py)
- [diagrams/tikz/rlhf_schematic_tikz.tex](diagrams/tikz/rlhf_schematic_tikz.tex)
- [diagrams/tikz/rlhf_timeline_tikz.tex](diagrams/tikz/rlhf_timeline_tikz.tex)
- [pyproject.toml](pyproject.toml)

</details>



This document provides detailed technical information about the RLHF book repository structure, build system, licensing, and contribution guidelines. It covers the organization of files, how content is built into different formats, and relevant licensing considerations.

## Repository Structure

The RLHF book repository is built on the Pandoc book template and follows a specific organization pattern for content files, build configuration, and output formats.

### Repository Organization Diagram

```mermaid
graph TD
    root["Repository Root"]
    build["build/"]
    chapters["chapters/"]
    images["images/"]
    templates["templates/"]
    makefile["Makefile"]
    metadata["metadata.yml"]
    readme["README.md"]
    license_code["LICENSE-Code.md"]
    license_content["LICENSE-Content.md"]
    
    root --> build
    root --> chapters
    root --> images
    root --> templates
    root --> makefile
    root --> metadata
    root --> readme
    root --> license_code
    root --> license_content
    
    build --> pdf["pdf/"]
    build --> html["html/"]
    build --> epub["epub/"]
    build --> docx["docx/"]
    
    chapters --> md_files["Markdown Files (*.md)"]
    chapters --> bib["bib.bib"]
    
    images --> cover["cover.png"]
    images --> other_images["Other Images"]
    
    templates --> html_template["html.html"]
    templates --> pdf_template["pdf.tex"]
    templates --> epub_template["epub.html"]
    templates --> docx_template["docx.docx"]
    templates --> chapter_template["chapter.html"]
```

Sources: [README.md:74-84](), [.gitignore:1-13]()

### Key Directories and Files

| Directory/File | Purpose | Description |
|----------------|---------|-------------|
| `build/` | Output storage | Contains all generated output files organized by format (pdf, html, epub, docx) |
| `chapters/` | Content | Contains markdown files for book content and bibliography file |
| `images/` | Resources | Stores all images used in the book, including the cover image |
| `templates/` | Formatting | Contains templates for different output formats |
| `Makefile` | Build system | Defines build rules and dependencies for generating different output formats |
| `metadata.yml` | Configuration | Contains book metadata (title, author, etc.) |
| `README.md` | Documentation | Repository documentation and usage instructions |
| `LICENSE-Code.md` | Legal | MIT license for code |
| `LICENSE-Content.md` | Legal | Creative Commons license for content |

Sources: [README.md:74-84](), [.gitignore:1-13]()

## Build System Architecture

The repository uses a Makefile-based build system to convert markdown content into various output formats using Pandoc. The build system automates the process of compiling chapters, applying templates, and generating the final output files.

### Build Process Diagram

```mermaid
flowchart LR
    markdown["Markdown Chapters"]
    bib["Bibliography (bib.bib)"]
    meta["Metadata (metadata.yml)"]
    img["Images"]
    templates["Templates"]
    
    markdown --> makefile["Makefile"]
    bib --> makefile
    meta --> makefile
    img --> makefile
    templates --> makefile
    
    makefile --> pandoc["pandoc_command"]
    
    pandoc --> filters["content_filters"]
    
    filters --> pdf["PDF (build/pdf/book.pdf)"]
    filters --> html["HTML (build/html/index.html)"]
    filters --> epub["EPUB (build/epub/book.epub)"]
    filters --> docx["DOCX (build/docx/book.docx)"]
    filters --> latex["LaTeX (build/latex/book.tex)"]
```

Sources: [Makefile:1-39](), [Makefile:77-106]()

### Build Configuration

The build system is defined in the Makefile, which sets up various configuration options and build targets.

Key configuration variables:

| Variable | Description | Defined in |
|----------|-------------|------------|
| `BUILD` | Output directory for built files | [Makefile:7]() |
| `OUTPUT_FILENAME` | Base filename for outputs | [Makefile:9]() |
| `OUTPUT_FILENAME_HTML` | Filename for HTML output | [Makefile:10]() |
| `CHAPTERS` | Pattern for chapter files | [Makefile:12]() |
| `TOC` | Table of contents settings | [Makefile:13]() |
| `METADATA_ARGS` | Metadata file argument | [Makefile:14]() |
| `BIBLIOGRAPHY` | Bibliography settings | [Makefile:19]() |
| `FILTER_ARGS` | Pandoc filter arguments | [Makefile:32]() |
| `PANDOC_COMMAND` | Command to run Pandoc | [Makefile:38]() |

Sources: [Makefile:1-39]()

### Build Targets

The Makefile defines several build targets for generating different output formats:

| Target | Description | Output Location | Command |
|--------|-------------|-----------------|---------|
| `all` | Builds all formats | N/A | `make` |
| `book` | Builds all book formats | N/A | `make book` |
| `clean` | Removes the build directory | N/A | `make clean` |
| `epub` | Builds EPUB version | build/epub/book.epub | `make epub` |
| `html` | Builds HTML version | build/html/index.html | `make html` |
| `pdf` | Builds PDF version | build/pdf/book.pdf | `make pdf` |
| `docx` | Builds DOCX version | build/docx/book.docx | `make docx` |
| `latex` | Builds LaTeX version | build/latex/book.tex | `make latex` |
| `nested_html` | Builds individual HTML files | build/html/c/*.html | `make nested_html` |
| `files` | Copies support files | Various locations | `make files` |

Sources: [Makefile:80-153](), [Makefile:208-218]()

### HTML Output Structure

The HTML output consists of a main index.html file and individual HTML files for each chapter, creating a navigable web version of the book.

```mermaid
graph TD
    build_html["build/html/"]
    index["index.html (Main Page)"]
    c_dir["c/ (Chapter Directory)"]
    resources["Resources"]
    
    build_html --> index
    build_html --> c_dir
    build_html --> resources
    
    c_dir --> ch_files["Individual Chapter HTML Files"]
    c_dir --> ch_images["images/"]
    c_dir --> ch_js["JavaScript Files"]
    
    resources --> images["images/"]
    resources --> favicon["favicon.ico"]
    resources --> pdf["book.pdf"]
    resources --> js["JavaScript Files"]
    
    js --> nav_js["nav.js"]
    js --> anchors_js["header-anchors.js"]
```

Sources: [Makefile:100-102](), [Makefile:124-152](), [Makefile:208-216]()

## Licensing Structure

The repository uses dual licensing to address different components:

```mermaid
graph TD
    repo["Repository Content"]
    code["Code Components"]
    content["Book Content"]
    
    repo --> code
    repo --> content
    
    code --> makefile["Makefile"]
    code --> templates["Templates"]
    code --> js["JavaScript Files"]
    
    content --> chapters["Chapters (*.md)"]
    content --> images["Images"]
    
    mit["MIT License (LICENSE-Code.md)"]
    cc["CC BY-NC-SA 4.0 (LICENSE-Content.md)"]
    
    code --> mit
    content --> cc
```

Sources: [README.md:4-8](), [LICENSE-Code.md](), [LICENSE-Content.md]()

### License Details

| Component | License | Key Provisions |
|-----------|---------|----------------|
| **Code** | MIT License | - Permission to use, copy, modify, and distribute<br>- Must include original copyright notice<br>- No warranty provided |
| **Content** | CC BY-NC-SA 4.0 | - Attribution required<br>- Non-commercial use only<br>- Share-alike (derivative works must use same license) |

Sources: [README.md:4-8](), [LICENSE-Code.md:1-25](), [LICENSE-Content.md:1-437]()

## Citation Information

To cite the RLHF book in academic work, use the following BibTeX format:

```bibtex
@book{rlhf2024,
  author       = {Nathan Lambert},
  title        = {Reinforcement Learning from Human Feedback},
  year         = {2024},
  publisher    = {Online},
  url          = {https://rlhfbook.com}
}
```

Sources: [README.md:11-23]()

## Development and Contribution

### Required Tools

Building the book from source requires the following tools:

| Tool | Purpose | Installation (Linux) | Installation (macOS) |
|------|---------|----------------------|----------------------|
| Pandoc | Document converter | `sudo apt-get install pandoc` | `brew install pandoc` |
| Make | Build automation | `sudo apt-get install make` | `brew install make` |
| LaTeX | PDF generation | `sudo apt-get install texlive-fonts-recommended texlive-xetex` | Via MacTeX |
| pandoc-crossref | Cross-references | Via cabal or pip | `brew install pandoc-crossref` |

Sources: [README.md:44-71](), [README.md:276-283]()

### Build Workflow

The typical workflow for building the book:

1. Edit markdown files in the `chapters/` directory
2. Run `make` to build all formats or `make <format>` for a specific format
3. Run `make files` to copy additional files into the build directory
4. Check the output in the `build/` directory

For development, use `make clean` to remove all build artifacts before rebuilding.

Sources: [README.md:32-36](), [Makefile:80-87]()

### Content Creation Guidelines

When adding content to the book:

1. Create markdown files in the `chapters/` directory, preferably with numeric prefixes for ordering
2. Use `#` for chapter titles and `##` for sections
3. Reference other chapters using anchor links
4. Insert images using markdown syntax with optional sizing parameters
5. Insert tables with captions using `Table: Caption text` syntax
6. Add equations using LaTeX syntax between `$` delimiters

Sources: [README.md:110-257]()

## Known Issues and Limitations

- Links between chapters in the PDF are broken due to the nested structure used for the website
- Best practice is to avoid putting links to `rlhfbook.com` within the markdown files
- Non-HTML versions are not well-suited for web links

Sources: [README.md:38-41]()

---

