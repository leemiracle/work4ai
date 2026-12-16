<!-- source: DeepWiki mcp.deepwiki.com · repo virgiliojr94/book-to-skill · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)

</details>



`book-to-skill` is a specialized tool designed to transform static documents—such as technical books, academic papers, and manuals—into actionable agent skills for **GitHub Copilot CLI**, **Claude Code**, and **Amp** [README.md:5-9](). Unlike traditional RAG (Retrieval-Augmented Generation) which performs query-time vector searches, `book-to-skill` uses a "compile-time" extraction approach to distill an author's frameworks, principles, and techniques into a structured, hierarchical knowledge base that an AI agent can load on demand [README.md:98-102]().

The primary goal is to move beyond simple summarization and instead create a **Practitioner's Toolkit**. By converting a 200,000-token book into a ~4,000-token core `SKILL.md` supported by auxiliary chapter files, it preserves the author's precision while keeping the agent's context window efficient [README.md:68-82]().

### Core Pipeline
The system operates through a multi-stage pipeline that bridges raw document bytes to a structured skill directory.

#### 1. Extraction (Natural Language Space)
The process begins with the `book_to_skill` package, which identifies the document format and applies the appropriate extraction chain [CHANGELOG.md:118-122](). It supports two primary modes:
*   **Technical Mode**: Uses `Docling` to preserve layout-heavy elements like tables, code blocks, and formulas as Markdown [CHANGELOG.md:75-78]().
*   **Text Mode**: Uses high-speed extractors like `pdftotext` (via `poppler-utils`), `pypdf`, or `pdfminer.six` for prose-heavy content [CHANGELOG.md:76-78]().

#### 2. Synthesis & Generation (Code Entity Space)
Once text is extracted, the system uses Claude to analyze the structure and generate the skill artifacts. This includes the master `SKILL.md` (the entry point for the agent) and supporting files like `glossary.md`, `patterns.md`, and `cheatsheet.md` [README.md:72-79]().

### System Architecture & Code Mapping

The following diagram illustrates how the conceptual stages of the conversion process map to specific code entities and scripts within the repository.

**Conversion Pipeline Mapping**
```mermaid
graph TD
    subgraph "Input Layer"
        [INPUT_PATHS] --> ["scripts/extract.py (Shim)"]
    end

    subgraph "Extraction Layer (book_to_skill/)"
        ["scripts/extract.py (Shim)"] --> ["book_to_skill.dependencies.preflight"]
        ["book_to_skill.dependencies.preflight"] -- "technical" --> ["Docling (Technical Mode)"]
        ["book_to_skill.dependencies.preflight"] -- "text" --> ["FallbackChain (pdftotext/pypdf)"]
        ["Docling (Technical Mode)"] --> ["book_to_skill.utils.extract_single_file"]
        ["FallbackChain (pdftotext/pypdf)"] --> ["book_to_skill.utils.extract_single_file"]
    end

    subgraph "Synthesis Layer (Claude Agent Logic)"
        ["book_to_skill.utils.extract_single_file"] --> ["Step 3: Structural Analysis"]
        ["Step 3: Structural Analysis"] --> ["Step 7: Chapter Generation"]
        ["Step 3: Structural Analysis"] --> ["Step 9: Master SKILL.md Assembly"]
    end

    subgraph "Output (Generated Skill)"
        ["Step 7: Chapter Generation"] --> ["chapters/chNN-slug.md"]
        ["Step 9: Master SKILL.md Assembly"] --> ["SKILL.md (Output)"]
    end
```
Sources: [README.md:106-110](), [CHANGELOG.md:118-123](), [CHANGELOG.md:64-69]()

### Interaction Model

The generated skill follows a specific structural contract based on the [Agent Skills](https://github.com/agentskills/agentskills) open standard [README.md:64](). The agent first loads the `SKILL.md` file, which contains the high-level frameworks and a **Topic Index**. When a user asks a specific question, the agent uses the index to determine which chapter file to `Read`.

**Agent-Skill Interaction Flow**
```mermaid
sequenceDiagram
    participant U as "User"
    participant A as "Claude Code / Copilot / Amp"
    participant S as "SKILL.md (Master)"
    participant C as "chapters/chNN.md"

    U->>A: "/your-book-slug replication"
    A->>S: "Look up 'replication' in Topic Index"
    S-->>A: "Found in chapters/ch05-replication.md"
    A->>C: "Read(chapters/ch05-replication.md)"
    C-->>A: "Detailed Framework Content"
    A->>U: "Explains replication using author's specific techniques"
```
Sources: [README.md:41-46](), [README.md:60-62]()

### Key Features
*   **Multi-Format Support**: Handles PDF, EPUB, DOCX, HTML, Markdown, RTF, and MOBI/AZW [README.md:14]().
*   **Update / Fold-in Workflow**: Allows merging new sources into an existing skill folder, keeping the index and glossary in sync [README.md:116]().
*   **Security Hardening**: Includes protection against DOCX XXE/Billion Laughs attacks [CHANGELOG.md:64-66](), subprocess argument injection [CHANGELOG.md:67-69](), and invisible Unicode extraction hardening [CHANGELOG.md:60-63]().
*   **Performance**: Achieves 24×–51× fewer tokens than dumping the raw book into context by using a "Discovery Loop" optimization [README.md:98-102]().

### Next Steps
For detailed information on setting up the environment and using the converter, see the following child pages:

*   **[Getting Started & Installation](#1.1)**: Covers dependency requirements for different formats (e.g., Docling for technical books) and Python package extras like `pip install book-to-skill[pdf]` [CHANGELOG.md:76-78](), [README.md:122-130]().
*   **[Usage & Generated Skill Interface](#1.2)**: Details the `/book-to-skill` command arguments, operational modes (Analyze, Generate, Update), and how to interact with the output directory [README.md:114-118]().

Sources: [README.md:5-130](), [CHANGELOG.md:3-123]()

---

