<!-- source: DeepWiki mcp.deepwiki.com · repo virgiliojr94/book-to-skill · page 5 Repository Reference · fetched 2026-11-19 -->

# Repository Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [pyproject.toml](pyproject.toml)

</details>



This page provides a technical reference for the `book-to-skill` repository. It covers the physical organization of the codebase, the Python package structure, CI/CD pipelines, and the development tooling used to maintain the project.

The repository is designed to be a lightweight toolkit that facilitates the transformation of static documents into dynamic agent skills. It achieves this through a combination of a structured Python package for extraction and LLM-driven synthesis.

### Repository Architecture

The repository is structured to separate the extraction logic (packaged as `book_to_skill`) from the CI/CD infrastructure and developer tooling. The following diagram illustrates how the repository components bridge the gap between a raw document and a functional agent skill.

**Code to Skill Mapping**
```mermaid
graph TD
    subgraph "Local Environment"
        [Document] --> |"input"| CLI["book_to_skill.cli:main"]
        CLI --> |"invokes"| EXT["book_to_skill.utils:extract_single_file"]
        CLI --> |"writes"| T["BOOK_SKILL_WORKDIR/full_text.txt"]
    end

    subgraph "Repository Entities"
        PY["pyproject.toml"] --> |"Defines"| PKG["book-to-skill package"]
        SK["SKILL.md"] --> |"Defines"| CMD["/book-to-skill command"]
    end

    subgraph "Claude Code Skill Space"
        T --> |"Claude Processes"| D["~/.claude/skills/&lt;slug&gt;/"]
        D --> F1["SKILL.md (Master)"]
        D --> F2["chapters/*.md"]
    end

    style CLI stroke-width:2px
    style SK stroke-width:2px
```
Sources: [pyproject.toml:5-14](), [SKILL.md:1-10]()

---

## Repository Layout & Configuration

The repository uses a standard modern Python layout with `hatchling` as the build backend [pyproject.toml:1-3](). It is organized to support both direct script execution via a shim and installation as a formal package.

### File Structure
- `book_to_skill/`: The core Python package containing extraction logic.
- `scripts/extract.py`: A shim script for running the extractor without full installation.
- `pyproject.toml`: Defines project metadata, dependencies, and entry points [pyproject.toml:5-31]().
- `.gitignore`: Configured to exclude Python artifacts (`*.pyc`, `__pycache__/`), build outputs (`dist/`, `site/`), and agent session traces (`.stone/`) [.gitignore:1-22]().

### Python Package Extras
The project defines several optional dependency groups in `pyproject.toml` to keep the base install lean:
- `epub`: `ebooklib`, `beautifulsoup4` [pyproject.toml:17]().
- `pdf`: `pypdf`, `pdfminer.six` [pyproject.toml:18]().
- `docx`: `python-docx` [pyproject.toml:19]().
- `rtf`: `striprtf` [pyproject.toml:20]().
- `technical`: `docling` [pyproject.toml:21]().
- `all`: All format-specific dependencies [pyproject.toml:22-30]().

For more details on the file roles and package configuration, see [Repository Layout & Configuration](#5.1).

Sources: [pyproject.toml:1-31](), [.gitignore:1-22]()

---

## CI/CD & Security Infrastructure

The repository utilizes GitHub Actions for quality assurance and security scanning. The pipeline is designed to ensure that the extraction logic remains resilient across Python versions and that the generated skills meet security standards.

The CI suite includes:
- **Multi-job Testing**: Validates the code across Python 3.9 through 3.13 [pyproject.toml:10]().
- **Linting**: Uses `ruff` to enforce syntax and pyflakes rules (`E9`, `F`) [pyproject.toml:34-40]().
- **Security**: Includes CodeQL SAST scanning and dependency CVE reviews via Dependabot.

For more details on the automation pipelines, see [CI/CD & Security Infrastructure](#5.2).

Sources: [pyproject.toml:34-40](), [pyproject.toml:10]()

---

## Tooling: Discovery Tax & Skill Validator

The repository includes specialized tools for developers to measure the efficiency of the "book-to-skill" strategy and validate the integrity of the generated output.

### Developer Tools
- `tools/discovery_tax.py`: A CLI tool used to model and benchmark different information retrieval strategies (Context Dump vs. Discovery Loop vs. Book-to-Skill).
- `tools/validate_skill.py`: A linter for `SKILL.md` to ensure it adheres to agent constraints (e.g., token budgets and structural requirements).

For detailed usage and the math behind these tools, see [Tooling: Discovery Tax & Skill Validator](#5.3).

Sources: [pyproject.toml:41-43]()

---

## License & Community

The project is released under the **MIT License**, allowing for broad commercial and private use provided the copyright notice is preserved [pyproject.toml:11]().

### Contribution Rules
- **Measure, don't assert**: Changes to the extraction or generation logic should be backed by benchmarks.
- **Lean SKILL.md**: The master skill definition must remain under the 4,000-token budget to ensure efficiency in agent context.
- **No Raw Text**: The generated skills focus on structured frameworks and indices; they should never include or reproduce long passages of copyrighted source text.

For the full license terms and community guidelines, see [License & Community](#5.4).

### Extraction Workflow
The following diagram shows the interaction between repository scripts and the environment during the extraction phase.

**System Interaction**
```mermaid
sequenceDiagram
    participant U as User
    participant CLI as book_to_skill.cli
    participant UTIL as book_to_skill.utils
    participant FS as Filesystem

    U->>CLI: book-to-skill --path [file]
    CLI->>UTIL: resolve_input_files()
    UTIL->>UTIL: detect_structure()
    UTIL->>FS: Read Document
    UTIL->>FS: Write full_text.txt
    CLI-->>U: Return success/path
```
Sources: [pyproject.toml:13-14]()

---

