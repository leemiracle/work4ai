# Page: Overview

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

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [book_to_skill/dependencies.py](book_to_skill/dependencies.py)
- [docs/install.md](docs/install.md)
- [pyproject.toml](pyproject.toml)

</details>



This page provides a technical guide for installing `book-to-skill` as a Python package and configuring the environment for optimal document extraction. `book-to-skill` transforms unstructured documents into structured agent skills for environments like **Claude Code**, **Amp**, and **GitHub Copilot CLI** [README.md:5-9]().

## Installation Modes

There are two primary ways to install and use `book-to-skill`, depending on whether you need the full agent interaction or just the extraction engine [docs/install.md:8-10]().

### 1. As an Agent Skill (Recommended)
To enable the `/book-to-skill` slash command in your agent environment, you must clone the repository into the host's specific skills directory [docs/install.md:12-41]().

*   **GitHub Copilot CLI**: `git clone https://github.com/virgiliojr94/book-to-skill.git ~/.copilot/skills/book-to-skill` [docs/install.md:17]()
*   **Amp / Cross-agent**: `git clone https://github.com/virgiliojr94/book-to-skill.git ~/.agents/skills/book-to-skill` [docs/install.md:26]()
*   **Claude Code**: `git clone https://github.com/virgiliojr94/book-to-skill.git ~/.claude/skills/book-to-skill` [docs/install.md:40]()

### 2. As a Standalone CLI (pip)
If you only need the document-to-text extraction engine for scripting or pre-processing, install via `pip` [docs/install.md:53-56]().

```bash
# Base installation (supports .txt, .md, .rst, .adoc)
pip install book-to-skill

# Install with specific format support
pip install "book-to-skill[pdf,epub,docx]"

# Install all supported extractors (recommended for full functionality)
pip install "book-to-skill[all]"
```
Sources: [pyproject.toml:5-30](), [docs/install.md:58-62]()

## Optional Dependency Groups

The `pyproject.toml` defines specific extras to keep the base installation lightweight while allowing for heavy technical parsing when needed [pyproject.toml:16-30]().

| Extra | Included Packages | Purpose |
| :--- | :--- | :--- |
| `epub` | `ebooklib`, `beautifulsoup4` | Structured EPUB parsing and HTML cleaning [pyproject.toml:17]() |
| `pdf` | `pypdf`, `pdfminer.six` | Standard PDF text extraction [pyproject.toml:18]() |
| `docx` | `python-docx` | Microsoft Word document support [pyproject.toml:19]() |
| `rtf` | `striprtf` | Rich Text Format support [pyproject.toml:20]() |
| `technical` | `docling` | High-fidelity PDF parsing (tables, formulas, code) [pyproject.toml:21]() |
| `all` | All of the above | Full suite of document support [pyproject.toml:22-30]() |

Sources: [pyproject.toml:16-30](), [book_to_skill/dependencies.py:14-68]()

## Environment & Dependency Management

The `book_to_skill.dependencies` module manages a sophisticated fallback chain. If a preferred library is missing, the system attempts to use standard library alternatives or simpler parsers [book_to_skill/dependencies.py:14-68]().

### Dependency Verification
You can check your current environment's capabilities using the built-in check command [docs/install.md:61]():
```bash
book-to-skill --check
# or using the script shim
python3 scripts/extract.py --check
```
This invokes `run_dependency_check()`, which scans `DEPENDENCY_GROUPS` and reports which formats are supported by your current installation [book_to_skill/dependencies.py:216-220]().

### Setup Diagram: System & Code Entity Mapping
The following diagram maps the installation and execution flow to specific code entities within the package.

"Installation and Dependency Resolution Flow"
```mermaid
graph TD
    subgraph "CLI Entry Points"
        BIN["book-to-skill (Console Script)"]
        SHIM["scripts/extract.py (Shim)"]
    end

    subgraph "book_to_skill.dependencies"
        PREP["prepare_dependencies()"]
        CHECK["run_dependency_check()"]
        GROUPS["DEPENDENCY_GROUPS (Registry)"]
    end

    subgraph "External Tooling"
        PIP["pip install"]
        SYS_PATH["System PATH (pdftotext, ebook-convert)"]
    end

    BIN -->|Calls| CLI_MAIN["book_to_skill.cli:main"]
    SHIM -->|Calls| PREP
    PREP -->|Reads| GROUPS
    CHECK -->|Validates| GROUPS
    
    PREP -->|Optional| PIP
    GROUPS -->|References| SYS_PATH
```
Sources: [pyproject.toml:13-14](), [book_to_skill/dependencies.py:14-216](), [book_to_skill/config.py:26-34]()

## Supported Formats & Requirements

`book-to-skill` categorizes dependencies into Python modules and system-level binaries [book_to_skill/dependencies.py:11-13]().

| Format | Category | Primary Requirement | Fallback / Note |
| :--- | :--- | :--- | :--- |
| **PDF (Text)** | Text-heavy | `pdftotext` (poppler) | `pypdf` or `pdfminer.six` [book_to_skill/dependencies.py:16-22]() |
| **PDF (Tech)** | Technical | `docling` | Falls back to text chain [book_to_skill/dependencies.py:24-29]() |
| **EPUB** | Ebook | `ebooklib` + `bs4` | stdlib `zipfile` [book_to_skill/dependencies.py:31-36]() |
| **DOCX** | Document | `python-docx` | stdlib ZIP/XML parser [book_to_skill/dependencies.py:38-43]() |
| **HTML** | Web | `beautifulsoup4` | stdlib `html.parser` [book_to_skill/dependencies.py:45-50]() |
| **RTF** | Rich Text | `striprtf` | Regex cleanup [book_to_skill/dependencies.py:52-57]() |
| **MOBI/AZW** | Ebook | `ebook-convert` | Requires Calibre; no fallback [book_to_skill/dependencies.py:59-67]() |

Sources: [book_to_skill/dependencies.py:14-68](), [book_to_skill/config.py:16-24]()

## Configuration & Working Directory

The system uses environment variables to manage where intermediate extraction artifacts are stored and how missing dependencies are handled.

*   **`BOOK_SKILL_WORKDIR`**: Defines the path where `full_text.txt` and `metadata.json` are written during extraction [book_to_skill/config.py:5-12](). Defaults to a temporary directory `book_skill_work`.
*   **`BOOK_SKILL_INSTALL_MISSING`**: Controls the behavior of `offer_dependency_install()` [book_to_skill/dependencies.py:103-116]().
    *   `yes`: Auto-installs missing Python packages via `subprocess.run` [book_to_skill/dependencies.py:89-93]().
    *   `no`: Uses fallbacks without asking.
    *   `ask` (Default): Prompts the user via `stdin` if in a TTY [book_to_skill/dependencies.py:139-141]().

### Extraction Data Flow
The extraction pipeline transforms raw files into a normalized text format for the Synthesis Layer.

"Extraction Pipeline and Artifact Generation"
```mermaid
graph LR
    INPUT["Input Files (glob/list)"] --> RESOLVE["utils.resolve_input_files()"]
    RESOLVE --> EXTRACT["utils.extract_single_file()"]
    
    subgraph "book_to_skill.config"
        EXT_MAP["SUPPORTED_EXTENSIONS"]
        WORK_DIR["OUTPUT_DIR"]
    end
    
    EXTRACT -->|Uses| EXT_MAP
    EXTRACT -->|Writes to| WORK_DIR
    
    subgraph "Artifacts"
        WORK_DIR --> FT["full_text.txt"]
        WORK_DIR --> MD["metadata.json"]
    end
```
Sources: [book_to_skill/config.py:5-24](), [book_to_skill/utils.py:25-80]()

---

# Page: Usage & Generated Skill Interface

# Usage & Generated Skill Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [docs/faq.md](docs/faq.md)
- [docs/usage.md](docs/usage.md)
- [scripts/banner.txt](scripts/banner.txt)
- [scripts/extract.py](scripts/extract.py)
- [tools/validate_skill.py](tools/validate_skill.py)

</details>



This page describes how to invoke the `book-to-skill` command, the various modes of operation available during the generation process, including the Update/Fold-in workflow, and the interface for interacting with the resulting skill once it has been installed into an agent environment.

## Invocation & Command Syntax

The converter is typically invoked via the `/book-to-skill` command within a compatible agent environment (Claude Code, Amp, or GitHub Copilot CLI). It requires at least one path to a source document, folder, or glob, and accepts an optional slug for the skill name [SKILL.md:15-15](), [SKILL.md:85-85]().

**Command Signature:**
`book-to-skill <path-to-document-folder-or-glob>... [skill-name-slug]` [SKILL.md:15-15](), [docs/usage.md:9-9]()

### Supported Formats
The system validates the input files by extension and content type before proceeding [SKILL.md:97-100](). Supported formats include [docs/usage.md:12-12]():
*   **Documents:** PDF, DOCX, RTF, HTML/HTM.
*   **E-books:** EPUB, MOBI, AZW, AZW3 (via Calibre).
*   **Plain Text:** TXT, Markdown (MD), reStructuredText (RST), AsciiDoc (ADOC).

### Skill Locations
The converter automatically detects and utilizes the appropriate skill directory based on the host environment, preferring user-specific global paths over project-local ones unless specified [SKILL.md:65-78]():
1.  **GitHub Copilot CLI:** `~/.copilot/skills/`
2.  **Cross-agent (Amp/Copilot):** `~/.agents/skills/`
3.  **Claude Code:** `~/.claude/skills/`
4.  **Amp Global:** `~/.config/agents/skills/`

**Sources:** [SKILL.md:15-15](), [SKILL.md:65-78](), [SKILL.md:85-85](), [SKILL.md:97-100](), [docs/usage.md:9-12]()

---

## Modes of Operation

The `book-to-skill` workflow supports four distinct paths based on user intent. These paths allow for full automation, manual review of extracted frameworks, resuming generation from existing analysis, or updating existing skills with new material [SKILL.md:39-61]().

| Mode | Trigger Phrases | Behavior |
| :--- | :--- | :--- |
| **1. Full Conversion** | Default (no special instructions) | Executes the entire pipeline (Steps 0–9). Generates all skill files immediately [SKILL.md:43-46](). |
| **2. Analyze Only** | "analyze", "just extract", "review before generating" | Executes Steps 0–3 only. Produces a structured report of frameworks and principles for review. Stops before file generation [SKILL.md:48-51](). |
| **3. Generate from Analysis** | "use existing analysis", "generate from notes" | Skips extraction (Steps 0–3). Uses provided analysis notes as the source for Steps 4–9 [SKILL.md:53-56](). |
| **4. Update / Fold-in** | Providing a new path + existing skill folder/slug | Merges new content into existing skill files, revising chapter summaries and merging indexes [SKILL.md:58-61](). |

### Data Flow: Invocation to Execution
The following diagram illustrates how the `SKILL.md` routing logic maps to the underlying `book_to_skill` package execution.

**Logic Flow: Mode Selection and Extraction**
```mermaid
graph TD
    User["User Prompt"] -- "/book-to-skill path/to/book.pdf" --> Step0["Step 0: SKILL.md Out-of-Scope Check"]
    Step0 --> Step1["Step 1: book_to_skill.utils.resolve_input_files"]
    Step1 --> Step1.5["Step 1.5: Identify BOOK_TYPE"]
    
    subgraph "Execution Modes"
        Full["Full Conversion (Default)"]
        Analyze["Analyze Only"]
        Update["Update / Fold-in"]
    end

    Step1.5 -- "Prompt User: Technical vs Text" --> ModeSelect{Route Mode}
    
    ModeSelect -- "Default/Analyze" --> Step2["Step 2: book_to_skill.cli.main / scripts/extract.py"]
    Step2 --> Step3["Step 3: Structural Analysis"]
    
    Step3 -- "Analyze Only Trigger" --> Report["Analysis Report Output"]
    Step3 -- "Full Conversion Trigger" --> Step4["Step 4-9: Synthesis & Write"]
    
    ModeSelect -- "Update Trigger" --> Step2Update["Step 2: Extract New Files"]
    Step2Update --> Step5Update["Step 5: Detect Existing Skill Path"]
    Step5Update --> Step6Update["Update / Fold-in Workflow"]
    
    Step4 --> SkillDir["Skill Directory Created"]
    Step6Update --> SkillDir
```

**Sources:** [SKILL.md:39-61](), [SKILL.md:82-129](), [scripts/extract.py:23-26]()

---

## The Generated Skill Interface

Once a skill is generated, it is accessed using its slug (e.g., `/my-book`). The interface is designed around **On-demand Loading** to conserve the agent's token budget [docs/faq.md:10-10]().

### Interaction Patterns
Users interact with the generated skill using natural language. The agent is instructed to use its available tools (like `Bash`, `Read`, or `Grep`) to navigate the generated directory structure [SKILL.md:11-14]().

| Interaction | Action | Implementation |
| :--- | :--- | :--- |
| `/slug` | **Load Core** | Agent reads the master `SKILL.md` (Frameworks, ToC, Topic Index) [docs/usage.md:33-33](). |
| `/slug [topic]` | **Targeted Search** | Agent uses `grep` or `Read` on the Topic Index in `SKILL.md` to find the relevant chapter [docs/usage.md:34-34](). |
| `/slug chNN` | **Direct Access** | Agent reads a specific file in `chapters/chNN-slug.md` [docs/usage.md:35-35](). |
| `/slug "what chapters?"` | **Discovery** | Agent queries the Chapter Index table in the master `SKILL.md` [docs/usage.md:36-36](). |

### Component Architecture
This diagram bridges the conceptual "Skill" to the physical files generated and how the Agent's tools interact with them, specifically referencing the toolsets validated by `tools/validate_skill.py` [tools/validate_skill.py:43-54]().

**System Mapping: Skill Components to Code Entities**
```mermaid
graph LR
    subgraph "Agent Tool Space (Code Entities)"
        Read["Read Tool (Claude/Amp)"]
        Grep["Grep Tool (Claude)"]
        Bash["Bash / shell_command"]
    end

    subgraph "Generated Skill Directory"
        Master["SKILL.md (name/description/index)"]
        Index["Topic Index (inside SKILL.md)"]
        Chapters["chapters/ch01-*.md (On-demand)"]
        Glossary["glossary.md"]
        Patterns["patterns.md"]
        Cheatsheet["cheatsheet.md"]
    end

    Read -- "Loads Core Context" --> Master
    Grep -- "Locates Topic in Index" --> Index
    Index -- "Points to File" --> Chapters
    Read -- "Loads Chapter Detail" --> Chapters
    Read -- "Resolves Jargon" --> Glossary
    Bash -- "Runs extract.py (Maintenance)" --> Master
```

### Resource Management
The generated skill adheres to strict token budgets to ensure the agent remains responsive and context-efficient [docs/faq.md:10-10]():
*   **`SKILL.md` (~4,000 tokens):** Contains the "Front-loaded" knowledge. High-density frameworks that should always be in context when the skill is active [SKILL.md:31-32]().
*   **`chapters/` (~1,000 tokens each):** Granular files. These are never loaded automatically; the agent is instructed to read them only when the Topic Index indicates the information is not in the master file [docs/faq.md:10-10]().

**Sources:** [SKILL.md:1-16](), [SKILL.md:31-35](), [docs/faq.md:8-14](), [docs/usage.md:30-40](), [tools/validate_skill.py:43-54]()

---

# Page: Architecture & Pipeline

# Architecture & Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/architecture.md](docs/architecture.md)
- [docs/how-it-works.md](docs/how-it-works.md)

</details>



The `book-to-skill` pipeline is a multi-stage transformation process that converts unstructured or semi-structured documents into a highly organized directory of Markdown files compatible with agentic skill systems like GitHub Copilot CLI, Amp, and Claude Code. 

The pipeline moves from **Natural Language Space** (the source document) to **Extraction Space** (normalized text and metadata), and finally to **Code Entity Space** (a structured skill directory with specific file roles and token budgets).

### End-to-End Pipeline Overview

The following diagram illustrates the data flow and the primary code entities responsible for each stage.

**Document-to-Skill Flow**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        Input["Source Document (PDF, EPUB, etc.)"]
    end

    subgraph "Extraction_Space_(book_to_skill_package)"
        E1["utils.resolve_input_files"]
        E2["parsers (pdf, epub, docx, etc.)"]
        Artifacts["BOOK_SKILL_WORKDIR"]
        FT["full_text.txt"]
        MD["metadata.json"]
    end

    subgraph "Synthesis_Space_(Claude-Driven)"
        S1["Step 3: Structural Analysis"]
        S2["Step 7: Chapter Synthesis"]
        S3["Step 8/9: File Assembly"]
    end

    subgraph "Code_Entity_Space_(Generated_Skill)"
        SK["SKILL.md (Master)"]
        CH["chapters/*.md"]
        GL["glossary.md"]
        PT["patterns.md"]
        CS["cheatsheet.md"]
    end

    Input --> E1
    E1 --> E2
    E2 --> Artifacts
    Artifacts --> FT
    Artifacts --> MD
    FT & MD --> S1
    S1 --> S2
    S2 --> S3
    S3 --> SK & CH & GL & PT & CS
```
**Sources:** [docs/architecture.md:12-37](), [docs/how-it-works.md:10-44](), [README.md:68-79]()

---

## 2.1 Extraction Layer (`book_to_skill` package)

The extraction layer is responsible for normalizing diverse file formats into a clean, plain-text stream and a metadata manifest. It uses a "best-available" strategy, attempting high-fidelity extraction (e.g., layout-aware `Docling` in technical mode) before falling back to simpler text parsers like `pdftotext`.

The extraction logic is encapsulated in the `book_to_skill` package:
- **CLI Interface:** The `scripts/extract.py` shim invokes `book_to_skill/cli.py` to handle multi-source resolution and `BOOK_TYPE` selection [docs/architecture.md:69-70]().
- **Dependency Management:** `book_to_skill/dependencies.py` performs preflight checks and provides installation commands for optional extras [docs/architecture.md:73]().
- **Sanitization:** `book_to_skill/sanitize.py` strips zero-width and Unicode tag block characters to prevent prompt injection [docs/architecture.md:86-90]().
- **Artifact Creation:** Writes `full_text.txt` and `metadata.json` to a temporary work directory [docs/how-it-works.md:24-25]().

For details on format-specific chains and the `ExtractionError` resilience, see [Extraction Layer (book_to_skill package)](#2.1).

**Sources:** [docs/architecture.md:8-24](), [docs/architecture.md:67-74](), [docs/how-it-works.md:14-25]()

---

## 2.2 Synthesis Layer (Claude-Driven Generation)

Once the text is extracted, the agent performs a multi-step synthesis following the logic defined in the master `SKILL.md`. Unlike RAG, which retrieves raw chunks, this layer **compiles** the knowledge into structured frameworks and mental models.

The synthesis follows a strict sequence:
1.  **Structural Analysis (Step 3):** Identifying the title, author, and chapters [docs/architecture.md:32]().
2.  **Cost Estimation (Step 2.5):** Calculating the token requirements and confirming with the user [docs/architecture.md:29]().
3.  **Component Generation (Step 7/8):** Producing per-chapter summaries (adaptive depth based on `BOOK_TYPE`) and supporting files like `glossary.md` and `patterns.md` [docs/architecture.md:34-35]().
4.  **Master Assembly (Step 9):** Creating the `SKILL.md` entry point with core frameworks and indexes [docs/architecture.md:36]().

For details on the "Practitioner Voice" and adaptive depth, see [Synthesis Layer (Claude-Driven Generation)](#2.2).

**Sources:** [docs/architecture.md:27-37](), [docs/how-it-works.md:28-36](), [README.md:106-108]()

---

## 2.3 RLM Paradigm & Large-Book Handling

To process books that exceed the context window (typically those over 50,000 tokens), the system employs a **Recursive Language Model (RLM)** strategy. 

Instead of loading the entire `full_text.txt` into memory, the agent uses programmatic probes:
- **Grep/Sed Probes:** To find chapter boundaries and specific keywords within the working artifacts without full re-reads [docs/architecture.md:30-31]().
- **Targeted Reads:** Using the host agent's tools with offsets to ingest specific segments for synthesis, keeping costs proportional to output rather than source size [README.md:98-100]().

For details, see [RLM Paradigm & Large-Book Handling](#2.3).

**Sources:** [docs/architecture.md:30-31](), [README.md:98-102]()

---

## System Component Mapping

This diagram maps the high-level pipeline stages to the specific code tools and file system locations used during execution across different agent hosts.

**Pipeline Component Map**
```mermaid
graph LR
    subgraph "Execution_Environment"
        CLI["/book-to-skill [path]"]
        EXT["scripts/extract.py"]
        PKG["book_to_skill/"]
        TMP["BOOK_SKILL_WORKDIR"]
    end

    subgraph "Agent_Tools"
        T1["shell (grep/sed)"]
        T2["Read (offset/limit)"]
        T3["Write"]
    end

    subgraph "Output_Target_(SKILLS_HOME)"
        D1["~/.copilot/skills/"]
        D2["~/.claude/skills/"]
        D3["~/.agents/skills/"]
    end

    CLI --> EXT
    EXT --> PKG
    PKG --> TMP
    TMP -- "full_text.txt" --> T1
    T1 & T2 -- "Synthesis" --> T3
    T3 -- "Skill Files" --> D1 & D2 & D3
```
**Sources:** [docs/architecture.md:40-50](), [docs/architecture.md:67-78](), [docs/how-it-works.md:39-42]()

---

# Page: Extraction Layer (book_to_skill package)

# Extraction Layer (book_to_skill package)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book_to_skill/__init__.py](book_to_skill/__init__.py)
- [book_to_skill/__main__.py](book_to_skill/__main__.py)
- [book_to_skill/cli.py](book_to_skill/cli.py)
- [book_to_skill/config.py](book_to_skill/config.py)
- [book_to_skill/dependencies.py](book_to_skill/dependencies.py)
- [book_to_skill/exceptions.py](book_to_skill/exceptions.py)
- [book_to_skill/parsers/__init__.py](book_to_skill/parsers/__init__.py)
- [book_to_skill/parsers/epub.py](book_to_skill/parsers/epub.py)
- [book_to_skill/parsers/text.py](book_to_skill/parsers/text.py)
- [book_to_skill/utils.py](book_to_skill/utils.py)
- [tests/test_book_to_skill.py](tests/test_book_to_skill.py)
- [tests/test_metadata_encoding.py](tests/test_metadata_encoding.py)

</details>



The Extraction Layer is the foundational stage of the `book-to-skill` pipeline. It transforms diverse document formats into a standardized plaintext representation and a structured metadata file. This layer is implemented as a modular Python package (`book_to_skill`) designed for resilience, utilizing a "fallback chain" strategy that attempts high-quality specialized libraries before reverting to standard library implementations.

## Overview

The extraction process is orchestrated by the `book_to_skill` package, accessible via the `book-to-skill` console script or the `scripts/extract.py` shim. It handles input resolution, dependency preflighting, and text normalization.

### Key Components
- **CLI Interface**: The `book_to_skill.cli` module provides the user interface for document processing, ensuring UTF-8 stream configuration for cross-platform compatibility [book_to_skill/cli.py:4-16]().
- **Config Module**: Defines supported extensions (PDF, EPUB, DOCX, RTF, HTML, MOBI, etc.) and constants like `WORDS_PER_TOKEN` (0.75) and `CJK_CHARS_PER_TOKEN` (1.5) used for cost estimation [book_to_skill/config.py:14-28]().
- **Environment Management**: Uses `BOOK_SKILL_WORKDIR` to define the output directory for artifacts [book_to_skill/config.py:5-10]().
- **Resilient Utilities**: The `utils` module provides core logic for resolving files via `resolve_input_files`, detecting book structure (chapters/ToC), and estimating tokens with `estimate_tokens` [book_to_skill/utils.py:27-115]().

## Extraction Architecture

The package bridges the gap between "Natural Language Space" (raw documents) and "Code Entity Space" (parsers and artifacts).

### System Mapping: Code to Logic
The following diagram illustrates how the `book_to_skill` package maps internal modules to specific document processing tasks.

**Extraction Logic Flow**
```mermaid
graph TD
    subgraph "Entrypoints"
        CLI["book_to_skill.cli.main()"]
        UtilsMain["book_to_skill.utils.main()"]
    end

    CLI --> UtilsMain
    UtilsMain --> Resolve["resolve_input_files()"]

    subgraph "book_to_skill Package"
        Resolve --> Single["extract_single_file()"]
        Single --> Pre["prepare_dependencies()"]
        Pre --> Parsers["book_to_skill.parsers"]
        
        Parsers --> PDF["pdf.py"]
        Parsers --> EPUB["epub.py"]
        Parsers --> DOCX["docx.py"]
        Parsers --> Others["html.py / rtf.py / calibre.py / text.py"]
    end

    Parsers --> Sanitize["sanitize_extracted_text()"]
    Sanitize --> Detect["detect_structure()"]
    Detect --> Artifacts["full_text.txt & metadata.json"]

```
Sources: [book_to_skill/cli.py:1-16](), [book_to_skill/utils.py:12-48](), [book_to_skill/dependencies.py:166-214]()

## Extraction Chains

### PDF Extraction Pipeline
The PDF pipeline offers two distinct paths:
1.  **Technical Mode**: Uses `extract_with_docling` to preserve structural elements like tables and code blocks [book_to_skill/parsers/pdf.py:37]().
2.  **Text Mode**: A prioritized chain: `extract_with_pdftotext` (system utility) → `extract_with_pypdf` → `extract_with_pdfminer` [book_to_skill/parsers/pdf.py:38-40]().

For details on performance and selection logic, see [PDF Extraction Pipeline](#2.1.1).

### EPUB, DOCX, and Other Formats
The package provides specialized handlers for a wide array of formats:
*   **EPUB**: Primary extraction via `extract_with_ebooklib`. It falls back to `extract_with_zipfile` (stdlib) which parses the OPF spine for correct reading order [book_to_skill/parsers/epub.py:10-108]().
*   **DOCX**: Uses `extract_docx` which attempts `python-docx` before falling back to `extract_docx_with_zipfile` (stdlib ZIP/XML) [book_to_skill/parsers/docx.py:33-39]().
*   **RTF**: Utilizes `extract_rtf` with `striprtf` or a `strip_rtf_fallback` regex cleanup [book_to_skill/parsers/rtf.py:34-40]().
*   **HTML**: Uses `extract_html_file` with `bs4` or the `_HTMLTextExtractor` (stdlib) [book_to_skill/parsers/html.py:7-32]().
*   **Plain Text**: `read_text_file` handles multiple encodings and BOM detection (UTF-8, UTF-16, UTF-32, CP1252) [book_to_skill/parsers/text.py:16-38]().
*   **MOBI/AZW**: Leverages `extract_with_ebook_convert` via Calibre [book_to_skill/parsers/calibre.py:35]().

For details on these handlers, see [EPUB, DOCX, and Other Format Handlers](#2.1.2).

## Dependency & Environment Management

The extractor is designed for portability. It uses `importlib.util.find_spec` to detect libraries and `shutil.which` for system tools [book_to_skill/dependencies.py:71-72]().

### Environment Variables
| Variable | Purpose | Default |
| :--- | :--- | :--- |
| `BOOK_SKILL_WORKDIR` | Root directory for output artifacts [book_to_skill/config.py:5-9]() | `/tmp/book_skill_work` |
| `BOOK_SKILL_INSTALL_MISSING` | Controls auto-pip installation (`yes`, `no`, `ask`) [book_to_skill/dependencies.py:103]() | `ask` |

### Dependency Preflight
The `run_dependency_check()` function (invoked via `--check`) scans all optional groups defined in `DEPENDENCY_GROUPS` and reports status [book_to_skill/dependencies.py:11-68]().

**Dependency Resolution Diagram**
```mermaid
graph LR
    subgraph "book_to_skill.dependencies"
        Check["python_module_available()"]
        Offer["offer_dependency_install()"]
        Install["install_python_packages()"]
    end

    Check -->|Missing| Offer
    Offer -->|User Approval| Install
    Install -->|subprocess.run| PIP["pip install"]
```
Sources: [book_to_skill/dependencies.py:71-100](), [book_to_skill/dependencies.py:119-165]()

## Output Artifacts

The extraction process is batch-resilient; if a single file fails, an `ExtractionError` is raised but the process continues for other files [book_to_skill/exceptions.py:1-3](). Successful extractions produce two files in `OUTPUT_DIR` [book_to_skill/config.py:5-12]():

1.  **`full_text.txt`**: The complete, UTF-8 encoded text of the document [book_to_skill/config.py:11]().
2.  **`metadata.json`**: A JSON object containing structural data and stats, explicitly written in UTF-8 to support CJK/Thai/Korean headings [tests/test_metadata_encoding.py:43-67]():
    *   `token_estimate`: Calculated via `estimate_tokens()` using the 0.75 ratio for Latin and 1.5 for CJK [book_to_skill/utils.py:60-76]().
    *   `structure`: Results from `detect_structure()`, identifying chapters across multiple languages (English, Chinese, Thai, Korean, etc.) [book_to_skill/utils.py:79-158]().

Sources: [book_to_skill/config.py:5-24](), [book_to_skill/utils.py:49-158](), [book_to_skill/exceptions.py:1-3](), [tests/test_metadata_encoding.py:1-87]()

---

# Page: PDF Extraction Pipeline

# PDF Extraction Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book_to_skill/parsers/pdf.py](book_to_skill/parsers/pdf.py)
- [docs/performance.md](docs/performance.md)

</details>



The PDF extraction pipeline is a multi-stage system designed to handle the structural complexity of PDF documents. It provides two primary operational paths: **Technical Mode** (layout-aware) and **Text Mode** (high-speed fallback chain).

## Pipeline Overview

The pipeline is managed by the `book_to_skill` package, specifically through `book_to_skill/parsers/pdf.py` [book_to_skill/parsers/pdf.py:1-143](). When a PDF file is processed, the system determines the extraction strategy based on user configuration and environment availability.

### Extraction Strategies

| Mode | Primary Engine | Characteristics | Use Case |
| :--- | :--- | :--- | :--- |
| **Technical** | `docling` | Layout-aware, handles tables, headers, and code blocks as Markdown. | Textbooks, whitepapers, documentation. |
| **Text** | `pdftotext` | High-speed, preserves basic layout via `poppler-utils`. | Standard novels, prose-heavy reports. |

Sources: [book_to_skill/parsers/pdf.py:50-120](), [docs/performance.md:27-35]()

---

## Technical Mode (Docling)

Technical mode leverages the `Docling` library to perform high-fidelity extraction. This mode is specifically optimized for technical content where structural elements like tables and code blocks are critical for the generated skill's quality.

### Implementation Detail
The `extract_with_docling` function configures a `PdfPipelineOptions` object with `do_table_structure = True` and `do_ocr = False` [book_to_skill/parsers/pdf.py:105-107](). It then uses a `DocumentConverter` to transform the PDF into a Markdown representation via `result.document.export_to_markdown()` [book_to_skill/parsers/pdf.py:109-115]().

Sources: [book_to_skill/parsers/pdf.py:97-120]()

---

## Text Mode (The Fallback Chain)

Text mode uses a prioritized fallback chain to ensure extraction succeeds even if specific system dependencies are missing.

### The Chain of Command

1.  **pdftotext**: A system-level utility from `poppler-utils`. It is preferred for its `-layout` mode which preserves the visual positioning of text [book_to_skill/parsers/pdf.py:51-57](). Output is passed through `clean_pdftotext` to remove headers, footers, and page numbers [book_to_skill/parsers/pdf.py:14-47]().
2.  **pypdf**: A pure-python library used if `pdftotext` is unavailable. It iterates through `reader.pages` and calls `page.extract_text()` [book_to_skill/parsers/pdf.py:67-78]().
3.  **pdfminer.six**: The final fallback, known for thoroughness in handling complex PDF encodings [book_to_skill/parsers/pdf.py:86-94]().

### PDF Extraction Logic Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User provides PDF file"]
    end

    subgraph "Code Entity Space: book_to_skill/parsers/pdf.py"
        Start["PDF Processing"] --> ModeCheck{"Strategy Selection"}
        
        ModeCheck -- "Technical" --> Docling["extract_with_docling()"]
        ModeCheck -- "Text" --> PDFChain["PDF Fallback Chain"]
        
        PDFChain --> PTT{"shutil.which('pdftotext')"}
        PTT -- "Yes" --> ExecPTT["extract_with_pdftotext()"]
        ExecPTT --> Clean["clean_pdftotext()"]
        PTT -- "No" --> PyPDF["extract_with_pypdf()"]
        
        PyPDF -- "Failure/Missing" --> PDFMiner["extract_with_pdfminer()"]
        
        Docling --> Result["Markdown/Text String"]
        Clean --> Result
        PDFMiner --> Result
    end

    User --> Start
```

Sources: [book_to_skill/parsers/pdf.py:14-94](), [book_to_skill/parsers/pdf.py:97-120]()

---

## Page Counting Utility

The pipeline uses `count_pages` to estimate document length for token budgeting and progress tracking. It attempts a fast system-level check before falling back to Python libraries.

1.  **pdfinfo**: Checks the `Pages:` metadata field via `subprocess.run(["pdfinfo", pdf_path])` [book_to_skill/parsers/pdf.py:125-133]().
2.  **pypdf fallback**: Opens the file in binary mode and calculates `len(pypdf.PdfReader(f).pages)` [book_to_skill/parsers/pdf.py:137-140]().

Sources: [book_to_skill/parsers/pdf.py:123-143]()

---

## Performance and Selection Benchmarks

Performance varies significantly between modes. On a standard 103-page technical PDF, the benchmarks are as follows:

| Method | Time | Tables Preserved | Code Blocks Preserved |
| :--- | :--- | :--- | :--- |
| **pdftotext** | 0.1s | 0 | 0 |
| **Docling** | 164s | 48 | 36 |

### Performance Comparison Architecture

```mermaid
graph LR
    subgraph "Speed vs Structure Trade-off"
        A["pdftotext"] -- "0.1s (Fast)" --> B["Flat Text"]
        C["Docling"] -- "1.5s/page (Slow)" --> D["Markdown + Tables + Code"]
    end

    subgraph "Code Entities: book_to_skill/parsers/pdf.py"
        B --- F["extract_with_pdftotext"]
        D --- G["extract_with_docling"]
    end
```

### Selection Criteria
*   **Choose Technical Mode** when the document contains complex tables or code examples that must remain formatted in the `chapters/` output files [docs/performance.md:34-35]().
*   **Choose Text Mode** for standard prose, novels, or when running in resource-constrained environments where the 1.5s/page overhead of Docling is prohibitive [docs/performance.md:34-35]().

Sources: [docs/performance.md:27-35](), [book_to_skill/parsers/pdf.py:50-120]()

---

# Page: EPUB, DOCX, and Other Format Handlers

# EPUB, DOCX, and Other Format Handlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book_to_skill/parsers/calibre.py](book_to_skill/parsers/calibre.py)
- [book_to_skill/parsers/docx.py](book_to_skill/parsers/docx.py)
- [book_to_skill/parsers/epub.py](book_to_skill/parsers/epub.py)
- [book_to_skill/parsers/html.py](book_to_skill/parsers/html.py)
- [book_to_skill/parsers/rtf.py](book_to_skill/parsers/rtf.py)
- [book_to_skill/parsers/text.py](book_to_skill/parsers/text.py)
- [tests/test_book_to_skill.py](tests/test_book_to_skill.py)
- [tests/test_html_block_boundaries.py](tests/test_html_block_boundaries.py)
- [tests/test_rtf_destination_groups.py](tests/test_rtf_destination_groups.py)

</details>



The `book-to-skill` extractor implements a resilient, multi-tiered extraction strategy for non-PDF documents. It prioritizes high-fidelity libraries (like `ebooklib` and `python-docx`) but maintains zero-dependency fallbacks using the Python standard library (`zipfile`, `html.parser`, and `xml.etree`) to ensure functionality even in restricted environments.

## EPUB Extraction Pipeline

The EPUB handler follows a two-stage fallback logic. It first attempts to use `ebooklib` for structured parsing. If unavailable, it falls back to a manual ZIP/XML parsing routine.

### ebooklib + BeautifulSoup4 (Primary)
The primary method, `extract_with_ebooklib`, treats the EPUB as a structured collection of items. It filters for `ITEM_DOCUMENT` types and uses `BeautifulSoup` to strip HTML tags while preserving text flow.
*   **Key Function**: `extract_with_ebooklib(epub_path)` [book_to_skill/parsers/epub.py:10-26]()
*   **Logic**: Iterates through `book.get_items_of_type(ebooklib.ITEM_DOCUMENT)`, extracting text from each part using `soup.get_text(separator="\n")` [book_to_skill/parsers/epub.py:18-21]().

### ZIP/HTML Fallback (Secondary)
The `extract_with_zipfile` function serves as the stdlib-only alternative. It manually navigates the EPUB structure to locate the spine and content files.
*   **Key Function**: `extract_with_zipfile(epub_path)` [book_to_skill/parsers/epub.py:49-111]()
*   **Process**:
    1.  Opens the EPUB as a `zipfile.ZipFile` [book_to_skill/parsers/epub.py:52]().
    2.  Locates the `.opf` file via `_find_opf_path` to determine the reading order [book_to_skill/parsers/epub.py:56-57]().
    3.  Parses the `<manifest>` to map item IDs to resolved file paths, handling relative paths via `posixpath.join(opf_dir, href)` [book_to_skill/parsers/epub.py:70-78]().
    4.  Follows the `<spine>` order of `<itemref>` tags to build the `spine_order` [book_to_skill/parsers/epub.py:80-84]().
    5.  Passes raw HTML content through `_HTMLTextExtractor` [book_to_skill/parsers/epub.py:103-105]().

### The _HTMLTextExtractor Class
A specialized subclass of `html.parser.HTMLParser` used to convert HTML to plain text without external dependencies.
*   **Class**: `_HTMLTextExtractor` [book_to_skill/parsers/html.py:8-86]()
*   **Filtering**: It explicitly ignores content inside `<script>`, `<style>`, and `<head>` tags [book_to_skill/parsers/html.py:11]().
*   **Boundary Management**: To prevent chapter detection failure (e.g., "Chapter 1Introduction"), it injects `\n` on both opening and closing of `BLOCK_TAGS` [book_to_skill/parsers/html.py:13-24]().
*   **Table Handling**: Uses `\t` for `CELL_TAGS` (`td`, `th`) so table rows remain on a single line for easier parsing [book_to_skill/parsers/html.py:25-29]().
*   **Deferred Boundaries**: Implements a `_pending` separator system to collapse nested block separators (e.g., `<div><p>`) and avoid leading blank lines [book_to_skill/parsers/html.py:35-45]().

**Sources**: [book_to_skill/parsers/epub.py:1-125](), [book_to_skill/parsers/html.py:1-106](), [tests/test_html_block_boundaries.py:1-14]()

---

## DOCX, RTF, and HTML Handlers

### DOCX Extraction & Security Hardening
The DOCX parser includes mandatory security validation to prevent XML-based attacks.
*   **Security Validation**: `validate_docx_xml_safety` scans all XML parts in the archive for `<!DOCTYPE` or `<!ENTITY` declarations to block XML External Entity (XXE) and Billion Laughs attacks [book_to_skill/parsers/docx.py:71-92]().
*   **Primary**: `extract_docx_with_python_docx` uses the `docx` library to iterate through document paragraphs and tables, joining table cells with tabs [book_to_skill/parsers/docx.py:8-24]().
*   **Fallback**: `extract_docx_with_zipfile` manually reads `word/document.xml` and uses `xml.etree.ElementTree` to iterate through `w:p` (paragraphs) and `w:tbl` (tables) in document order [book_to_skill/parsers/docx.py:26-68]().

### RTF (Rich Text Format)
*   **Primary**: Uses the `striprtf` library [book_to_skill/parsers/rtf.py:136-140]().
*   **Fallback**: `strip_rtf_fallback` implements a robust regex-based cleaner:
    1.  **Group Stripping**: `_strip_destination_groups` tracks brace depth to remove non-content groups like `\fonttbl`, `\colortbl`, and `\info` [book_to_skill/parsers/rtf.py:44-104]().
    2.  **Unicode Decoding**: Decodes `\uN` signed 16-bit escapes into proper characters [book_to_skill/parsers/rtf.py:8-19]().
    3.  **Literal Preservation**: Protects escaped literals (`\{`, `\}`, `\\`) using temporary placeholders during control-word stripping [book_to_skill/parsers/rtf.py:120-127]().

### HTML
*   **Primary**: Uses `BeautifulSoup` with `separator="\n"` [book_to_skill/parsers/html.py:88-94]().
*   **Fallback**: Uses the internal `_HTMLTextExtractor` [book_to_skill/parsers/html.py:95-98]().

**Sources**: [book_to_skill/parsers/docx.py:1-116](), [book_to_skill/parsers/rtf.py:1-147](), [tests/test_rtf_destination_groups.py:1-12]()

---

## MOBI and AZW via Calibre

For proprietary Amazon formats (`.mobi`, `.azw`, `.azw3`), the system relies on the external `ebook-convert` utility from the **Calibre** suite.
*   **Function**: `extract_with_ebook_convert(input_path)` [book_to_skill/parsers/calibre.py:10-26]()
*   **Mechanism**: Invokes `subprocess.run` to convert the file into a temporary `ebook-convert-output.txt` file in the `OUTPUT_DIR` [book_to_skill/parsers/calibre.py:13-19]().
*   **Hardening**: File paths are absolutized before being passed to the subprocess to prevent command-line option injection [book_to_skill/parsers/calibre.py:15]().

**Sources**: [book_to_skill/parsers/calibre.py:1-27]()

---

## System Architecture: Format Handling

The following diagram illustrates how the extraction layer routes different file extensions to their respective handlers and fallback chains.

### Format Routing Logic
```mermaid
graph TD
    START["extract_single_file"] --> EXT{File Extension?}
    
    EXT -- ".epub" --> EPUB_P["extract_with_ebooklib"]
    EPUB_P -- "ImportError" --> EPUB_F["extract_with_zipfile"]
    
    EXT -- ".docx" --> DOCX_S["validate_docx_xml_safety"]
    DOCX_S --> DOCX_P["extract_docx_with_python_docx"]
    DOCX_P -- "ImportError" --> DOCX_F["extract_docx_with_zipfile"]
    
    EXT -- ".rtf" --> RTF_P["extract_rtf (striprtf)"]
    RTF_P -- "ImportError" --> RTF_F["strip_rtf_fallback (regex)"]
    
    EXT -- ".mobi/.azw" --> CALIBRE["extract_with_ebook_convert"]
    
    EPUB_F --> HTML_EXT["_HTMLTextExtractor"]
    EXT -- ".html" --> HTML_EXT
    
    EPUB_P --> FINAL["full_text.txt"]
    EPUB_F --> FINAL
    DOCX_P --> FINAL
    DOCX_F --> FINAL
    RTF_F --> FINAL
    CALIBRE --> FINAL
```
**Sources**: [book_to_skill/parsers/epub.py:10-88](), [book_to_skill/parsers/docx.py:95-116](), [book_to_skill/parsers/rtf.py:131-147](), [book_to_skill/parsers/calibre.py:10-26]()

---

## Code Entity to Dependency Mapping

This diagram bridges the code implementation to the external dependencies required for high-fidelity extraction.

### Dependency and Entity Association
```mermaid
graph LR
    subgraph "Python Packages (Extras)"
        P1["ebooklib"]
        P2["beautifulsoup4"]
        P3["python-docx"]
        P4["striprtf"]
    end

    subgraph "Code Entities (book_to_skill/parsers/)"
        E1["extract_with_ebooklib"]
        E2["_HTMLTextExtractor"]
        E3["extract_docx_with_python_docx"]
        E4["extract_rtf"]
        E5["extract_html_content"]
    end

    E1 -.-> P1
    E1 -.-> P2
    E2 -.-> P2
    E3 -.-> P3
    E4 -.-> P4
    E5 -.-> P2

    subgraph "External Binaries"
        B1["ebook-convert (Calibre)"]
    end

    E6["extract_with_ebook_convert"] --> B1
```
**Sources**: [book_to_skill/parsers/epub.py:12-14](), [book_to_skill/parsers/docx.py:10](), [book_to_skill/parsers/rtf.py:137](), [book_to_skill/parsers/html.py:90](), [book_to_skill/parsers/calibre.py:11]()

## Plain Text and Markup Handlers
For text-based formats (`.txt`, `.md`, `.rst`, `.adoc`), the extractor uses `read_text_file`. It attempts decoding using Byte Order Marks (BOM) for `utf-8-sig`, `utf-16`, and `utf-32` [book_to_skill/parsers/text.py:7-13](). If no BOM is present, it falls back to a sequence of `utf-8`, `cp1252`, and `latin-1` [book_to_skill/parsers/text.py:33-37]().

**Sources**: [book_to_skill/parsers/text.py:1-39]()

---

# Page: Synthesis Layer (Claude-Driven Generation)

# Synthesis Layer (Claude-Driven Generation)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [SKILL.md](SKILL.md)
- [scripts/banner.txt](scripts/banner.txt)
- [scripts/extract.py](scripts/extract.py)
- [tools/validate_skill.py](tools/validate_skill.py)

</details>



The Synthesis Layer is the core intelligence of the `book-to-skill` pipeline. It manages the transformation of raw extracted text into a structured, multi-file agent skill. This process is governed by the **Practitioner Voice** design principle—focusing on actionable frameworks over narrative summaries—and strict token budget constraints to ensure the generated skill remains performant within an agent's context window.

## Overview of the Synthesis Pipeline

Once the `scripts/extract.py` script completes (Step 2), the system transitions from Python-based extraction to Claude-driven synthesis. The synthesis is broken into discrete steps to manage complexity and context limits. For books exceeding 50,000 tokens, the system utilizes a Recursive Language Model (RLM) strategy, using targeted `Read` operations with offsets and limits to keep generation costs proportional to the output rather than the source size.

### Synthesis Data Flow

The following diagram illustrates how the synthesis layer moves from the "Natural Language Space" of the source text into the "Code Entity Space" of the generated skill files.

**Diagram: Synthesis Pipeline Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (Source)"
        A["full_text.txt"] --> B["Step 3: Structural Analysis"]
        B --> C["Step 2.5: Cost Estimation"]
    end

    subgraph "Claude Synthesis Logic"
        C --> D["Step 7: Chapter Summary Generation"]
        D --> E["Step 8: Supporting File Generation"]
        E --> F["Step 9: Master SKILL.md Assembly"]
    end

    subgraph "Code Entity Space (Output Skill)"
        D --> G["chapters/chNN-slug.md"]
        E --> H["glossary.md"]
        E --> I["patterns.md"]
        E --> J["cheatsheet.md"]
        F --> K["SKILL.md"]
    end

    style K stroke-width:4px
```
**Sources:** [SKILL.md:43-62](), [SKILL.md:142-154](), [README.md:123-154]()

---

## Structural Analysis (Step 3)

The first synthesis task is to identify the book's architecture. Claude analyzes the first ~10,000 tokens of `full_text.txt` and the `metadata.json` produced by the extractor to determine:
*   **Table of Contents:** Mapping titles to logical sections.
*   **Framework Identification:** Detecting the primary mental models or methodologies the author introduces.
*   **Tone & Voice:** Calibrating the "Practitioner Voice" for subsequent generation.

**Sources:** [SKILL.md:48-51](), [SKILL.md:142-143]()

## Cost Estimation & Token Budgets (Step 2.5)

Before generating the full skill, the system estimates the token cost. This is critical because `book-to-skill` aims for **Density over Completeness**. The token budget scales with `BOOK_TYPE × DEPTH`. Recent updates to `estimate_tokens` in `book_to_skill/utils.py` ensure CJK-aware (Chinese, Japanese, Korean) counting to prevent cost underestimation in space-less languages.

| Artifact | Target Token Budget | Purpose |
| :--- | :--- | :--- |
| `SKILL.md` | ~4,000 tokens | Core frameworks, mental models, and chapter index. |
| `Chapter Files` | 800–1,200 tokens each | Detailed reference for specific sections. |
| `glossary.md` | ~1,500 tokens | Alphabetical key terms with chapter references. |
| `patterns.md` | ~2,000 tokens | Techniques, algorithms, and design patterns. |
| `cheatsheet.md` | ~1,000 tokens | Decision tables and quick-reference rules. |

**Sources:** [SKILL.md:31-36](), [CHANGELOG.md:15-20](), [CHANGELOG.md:115-118]()

---

## Generation Modules

### Chapter Summary Generation (Step 7)
Claude processes each chapter identified in Step 3. The depth of these summaries is adaptive; for instance, "Study" depth requires worked examples. If `BOOK_TYPE=technical` is selected in Step 1.5, the synthesis engine specifically looks for and preserves:
1.  **Code Examples:** Re-formatted for clarity.
2.  **Reference Tables:** Preserved as Markdown tables.
3.  **Formulas:** Extracted from Docling's output.

**Sources:** [SKILL.md:104-124](), [SKILL.md:149-150](), [CHANGELOG.md:115-118]()

### Supporting File Generation (Step 8)
This step consolidates cross-chapter information into specialized reference files. 
*   **`patterns.md`**: Focuses on "How-to" and "Anti-patterns" [SKILL.md:25-30]().
*   **`glossary.md`**: Ensures the "Author's Precision" by capturing specific nomenclature [SKILL.md:33]().
*   **`cheatsheet.md`**: Generated as a decision/reasoning layer (rules, trees, trade-offs) rather than just a keyword list [CHANGELOG.md:115-118]().

### Master SKILL.md Assembly (Step 9)
The final step creates the entry point for the agent. The `SKILL.md` is "front-loaded," meaning the most critical mental models and the Topic Index are placed at the top of the file. This ensures that even if an agent has a small context window, the most important "navigational" information is read first. The generated `SKILL.md` is validated against agent-specific "lenses" (Claude, Copilot, Amp) using `tools/validate_skill.py`.

**Sources:** [SKILL.md:31-36](), [SKILL.md:153-154](), [tools/validate_skill.py:8-27]()

---

## Design Principle: Practitioner Voice

The Synthesis Layer does not summarize; it **re-encodes**. Every generated line must follow the "Practitioner Voice":
*   **Action-Oriented:** Focus on actionable principles and techniques [SKILL.md:28-29]().
*   **Structural:** Prioritize lists, tables, and headers over paragraphs.
*   **Non-Redundant:** If a concept is in `patterns.md`, the `SKILL.md` only links to it or provides a high-level summary.

**Sources:** [SKILL.md:20-36]()

## Implementation Mapping

The synthesis logic is orchestrated by the agent executing the `book-to-skill` command, following the sequence defined in the master `SKILL.md`.

**Diagram: Synthesis Logic to File Entities**
```mermaid
classDiagram
    class MasterSkill {
        <<SKILL.md>>
        +Step3_AnalyzeStructure()
        +Step7_GenerateChapters()
        +Step8_GenerateSupportFiles()
        +Step9_AssembleSkill()
    }
    class OutputFiles {
        +SKILL_md
        +glossary_md
        +patterns_md
        +cheatsheet_md
    }
    class ChapterDirectory {
        +ch01_slug_md
        +chNN_slug_md
    }
    class Validator {
        <<tools/validate_skill.py>>
        +audit(path, lens)
        +parse_frontmatter(text)
    }

    MasterSkill ..> OutputFiles : writes
    MasterSkill ..> ChapterDirectory : populates
    Validator ..> OutputFiles : validates
```
**Sources:** [SKILL.md:43-62](), [SKILL.md:69-154](), [tools/validate_skill.py:127-131]()

---

# Page: RLM Paradigm & Large-Book Handling

# RLM Paradigm & Large-Book Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SKILL.md](SKILL.md)
- [scripts/banner.txt](scripts/banner.txt)
- [scripts/extract.py](scripts/extract.py)
- [tools/validate_skill.py](tools/validate_skill.py)

</details>



This section details the **Recursive Language Model (RLM)** strategy employed by `book-to-skill` to handle documents that exceed the standard context window of the agent. When a book exceeds ~50,000 tokens, the system shifts from a "load-all" approach to a programmatic, targeted extraction model. This ensures that generation costs remain proportional to the complexity of the output skill rather than the size of the source document.

## The RLM Strategy: Targeted Probing

The RLM paradigm treats the source text as a database rather than a stream. Instead of reading the entire file into memory, the system uses the agent's available tools (`grep`, `sed`, `Read` with offsets) to perform structural discovery. This allows the agent to identify chapter boundaries and key frameworks without ever ingesting the full text in a single pass.

### Key Mechanisms
1.  **Programmatic Probes**: Using `grep -n` to find Table of Contents (ToC) markers or "Chapter" keywords. The agent is instructed to use these tools to locate relevant segments within the extracted text [SKILL.md:6-16]().
2.  **Targeted Read**: Utilizing the `Read` tool with `offset` and `limit` parameters to sample specific sections of the `full_text.txt` artifact produced during Step 2 [SKILL.md:127-146]().
3.  **Chapter Offset Detection**: Calculating the line numbers or byte offsets for every chapter to enable on-demand loading in the final skill. This is performed during the structural analysis phase [SKILL.md:195-207]().

### Large-Book Data Flow
The following diagram illustrates how the system navigates a large `full_text.txt` file produced by `scripts/extract.py` [scripts/extract.py:1-26]() to build the structural analysis.

**Discovery and Synthesis Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User: /book-to-skill large_book.pdf"]
        Analysis["Structural Analysis Report"]
    end

    subgraph "Code Entity Space"
        Extractor["scripts/extract.py"]
        FullText["full_text.txt (Artifact)"]
        GrepTool["Grep (Claude/Amp/Copilot Tool)"]
        ReadTool["Read (offset/limit)"]
        Step3["Step 3: Structural Analysis"]
    end

    User --> Extractor
    Extractor --> FullText
    Step3 --> GrepTool
    GrepTool -- "Search for 'Contents' or 'Chapter'" --> FullText
    Step3 --> ReadTool
    ReadTool -- "Sample 5000 tokens at offset X" --> FullText
    FullText -- "Return Signal" --> Step3
    Step3 --> Analysis
```
Sources: [SKILL.md:127-146](), [SKILL.md:195-207](), [README.md:106-110](), [scripts/extract.py:23-26]()

## Handling Context Constraints

To maintain high quality while staying within the 4,000-token budget for the master `SKILL.md` [SKILL.md:330-330](), the system employs a "Front-loading" rule and recursive refinement.

### Recursive Refinement
When processing a large book, the agent performs a multi-step synthesis:
1.  **Step 2.5 (Cost Estimation)**: The agent checks the size of the extracted text. If it exceeds the safety threshold (approx 50k tokens), it identifies the book as "Large" and notifies the user [SKILL.md:181-193]().
2.  **Step 3 (Structural Analysis)**: The agent identifies the "Core Frameworks" and "Chapter Index" using targeted probes rather than a full read [SKILL.md:195-207]().
3.  **Step 7 (On-Demand Chapters)**: Instead of summarizing the whole book at once, the agent generates individual files in `chapters/` only after identifying the start and end points in the source text [SKILL.md:244-253]().

### The "Never Raw Text" Principle
The RLM paradigm enforces that the agent must always synthesize. It is forbidden from copying large blocks of raw text. This keeps the generated files dense and actionable, ensuring that the skill serves as a toolkit rather than a mirror of the source [SKILL.md:22-31]().

**File-to-Entity Mapping**
```mermaid
graph LR
    subgraph "Source Artifacts"
        FT["full_text.txt"]
        MD["metadata.json"]
    end

    subgraph "RLM Logic (SKILL.md Steps)"
        S3["Step 3: Identify Structure"]
        S7["Step 7: Generate Chapters"]
        S9["Step 9: Master SKILL.md"]
    end

    subgraph "Generated Skill Directory"
        Master["SKILL.md (Frameworks)"]
        Chaps["chapters/chNN-slug.md"]
        Index["Topic Index"]
    end

    FT --> S3
    MD --> S3
    S3 --> S9
    S9 --> Master
    S3 --> S7
    S7 -- "Uses grep/sed/Read" --> FT
    S7 --> Chaps
    S3 --> Index
    Index --> Master
```
Sources: [SKILL.md:195-207](), [SKILL.md:244-253](), [SKILL.md:330-345](), [README.md:41-46]()

## Technical Implementation Details

### Chapter Offset Mapping
During Step 3, the agent creates a mapping of chapters to line numbers. This mapping is used during the **Step 7** generation phase to ensure specific extraction without context overflow. The agent uses `sed` or `Read` with specific ranges to isolate the text for a single chapter [SKILL.md:6-16]().

| Tool | Usage in Large Books | Purpose |
| :--- | :--- | :--- |
| `grep -nE "Chapter [0-9]|CONTENTS"` | Discovery | Locates the Table of Contents and chapter headers [SKILL.md:10-10](). |
| `sed -n '500,1000p'` | Extraction | Pulls a specific range of lines for a single chapter summary [SKILL.md:12-12](). |
| `Read (limit=5000)` | Sampling | Reads the beginning and end of the file to capture metadata and index [SKILL.md:13-13](). |

### Generation vs. Source Size
By using the RLM approach, the token cost of generating a skill for a 1,000-page book is kept manageable. The primary difference is the number of `Read` and `grep` calls the agent makes to identify the structure, rather than the amount of text processed by the LLM's primary context window. This aligns with the "Discovery Loop Tax" philosophy, where programmatic search is cheaper than linear reading, leading to 24×–51× fewer tokens than dumping the book into context [README.md:98-102]().

Sources: [SKILL.md:6-16](), [SKILL.md:195-207](), [README.md:98-102](), [README.md:37-39]()

---

# Page: Generated Skill Structure

# Generated Skill Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SKILL.md](SKILL.md)
- [scripts/banner.txt](scripts/banner.txt)
- [scripts/extract.py](scripts/extract.py)
- [tools/validate_skill.py](tools/validate_skill.py)

</details>



The `book-to-skill` converter transforms monolithic documents into a modular directory structure designed for high-density knowledge retrieval. Instead of a single massive text file, the system produces a "Skill" consisting of a master entry point and several supporting reference files. This architecture ensures that the agent stays within its token budget by loading detailed content only when a specific topic or chapter is requested.

## High-Level Directory Layout

When a skill is generated, it is placed in a slug-named directory within the agent's skill path. The converter identifies valid skill roots such as `~/.claude/skills/`, `~/.copilot/skills/`, or `~/.agents/skills/` [SKILL.md:65-78]().

| File / Directory | Purpose | Estimated Token Size |
| :--- | :--- | :--- |
| `SKILL.md` | **Master Entry Point**: Frontmatter, core frameworks, and indexes. | ~4,000 tokens |
| `chapters/` | **On-demand Detail**: One file per chapter (`ch01-*.md`). | ~1,000 tokens each |
| `glossary.md` | **Terminology**: Definitions and chapter cross-references. | ~1,500 tokens |
| `patterns.md` | **Methodology**: Techniques, algorithms, and design patterns. | ~2,000 tokens |
| `cheatsheet.md` | **Quick Ref**: Decision tables and syntax/rule summaries. | ~1,000 tokens |

Sources: [README.md:72-79](), [SKILL.md:46-46]()

## Navigation and Logic Flow

The generated skill operates on a "Front-loaded" principle. The agent first reads `SKILL.md` to understand the high-level mental models of the book. It then uses the **Topic Index** or **Chapter Index** within that file to determine if it needs to read a specific supporting file using the host agent's file-reading tool (e.g., `Read` in Claude Code, `shell` in Copilot CLI, or `shell_command` in Amp) [SKILL.md:11-14](), [tools/validate_skill.py:42-55]().

### From Natural Language to Code Entities

The following diagram illustrates how a user's natural language request maps to the specific files and sections within the generated skill structure.

**User Intent to Skill Entity Mapping**
```mermaid
graph TD
    User["User: 'How does this book handle replication?'"] -- "1. Consults" --> Master["SKILL.md"]
    
    subgraph "Skill_Directory_Space"
        Master -- "2. Look up 'Replication' in" --> TopicIndex["Topic_Index_Section"]
        TopicIndex -- "3. Identify File" --> ChFile["chapters/ch05-replication.md"]
        Master -- "Search Terminology" --> Glossary["glossary.md"]
        Master -- "Search Step-by-Step" --> Patterns["patterns.md"]
    end

    ChFile -- "4. Agent calls" --> ReadTool["Read_or_shell_command"]
```
Sources: [README.md:60-64](), [SKILL.md:41-62](), [tools/validate_skill.py:53-54]()

## Core Components

### Master SKILL.md
The `SKILL.md` file is the heart of the generated skill. It contains the YAML frontmatter required by the agent to register the skill (including `name` and `description`), followed by a dense extraction of the book's "Core Frameworks" [SKILL.md:1-4]().

It serves two primary roles:
1.  **Immediate Context**: Provides the most important mental models so the agent can answer general questions without reading further files.
2.  **Router**: Contains the `Topic Index`, which maps keywords to specific chapter files.

For details on the schema and front-loading rules, see [Master SKILL.md](#3.1).

Sources: [SKILL.md:18-36](), [README.md:74-74]()

### Supporting Reference Files
To maintain a low token footprint, secondary information is partitioned into specific files. This allows the agent to pull in only the "Terminology" (via `glossary.md`) or "Step-by-Step Procedures" (via `patterns.md`) when the conversation demands it.

**Entity Association Diagram**
```mermaid
graph LR
    subgraph "Code_Entity_Space_Files"
        SKILL["SKILL.md"]
        CH["chapters/chNN-slug.md"]
        GLO["glossary.md"]
        PAT["patterns.md"]
        CHT["cheatsheet.md"]
    end

    subgraph "Information_Type"
        F1["High-level_Frameworks"]
        F2["Deep_Dive_and_Examples"]
        F3["Definitions_and_Terms"]
        F4["Algorithms_and_Techniques"]
        F5["Tables_and_Quick_Rules"]
    end

    SKILL --- F1
    CH --- F2
    GLO --- F3
    PAT --- F4
    CHT --- F5
```
Sources: [README.md:72-79](), [SKILL.md:46-46]()

### On-Demand Chapters
The `chapters/` directory contains synthesized summaries of every chapter found during the analysis phase. If the user selects `BOOK_TYPE=technical` during generation, these files are enriched with specific sections for **Code Examples** and **Reference Tables** using tools like `Docling` to preserve structure [SKILL.md:114-121]().

For details on the chapter templates and technical vs. text mode differences, see [Chapter Files, Glossary, Patterns & Cheatsheet](#3.2).

Sources: [SKILL.md:104-118](), [README.md:75-75]()

---

# Page: Master SKILL.md

# Master SKILL.md

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [scripts/banner.txt](scripts/banner.txt)
- [scripts/extract.py](scripts/extract.py)
- [tests/test_sanitize_bidi_controls.py](tests/test_sanitize_bidi_controls.py)
- [tests/test_scan_generated_skill.py](tests/test_scan_generated_skill.py)
- [tools/scan_generated_skill.py](tools/scan_generated_skill.py)
- [tools/validate_skill.py](tools/validate_skill.py)

</details>



The `SKILL.md` file is the entry point and "brain" of a generated skill. It acts as the primary interface between the AI agent and the extracted knowledge of a book. Its purpose is to provide a high-level conceptual framework of the book's contents while managing a strict token budget to ensure the agent remains responsive and efficient.

## Anatomy of the Master SKILL.md

A generated `SKILL.md` follows a rigid structure designed for "Front-loading"—placing the most critical architectural information at the top so the agent understands the book's logic before diving into details.

### 1. Frontmatter Schema
The file begins with a YAML frontmatter block that defines how the agent should treat this skill. The `tools/validate_skill.py` script audits this block against specific "lenses" (Claude, Copilot, Amp) to ensure compatibility.

| Field | Purpose | Code Reference |
| :--- | :--- | :--- |
| `name` | The slugified name of the skill (e.g., `clean-code`). Must be lowercase letters/digits/hyphens. | [tools/validate_skill.py:142-143]() |
| `description` | A concise summary (max 1024 chars) of what the book teaches and when to invoke it. | [tools/validate_skill.py:149-153]() |
| `allowed-tools` | Lists the tools the agent can use (e.g., `Bash`, `Read`, `Glob`, `Grep`). | [tools/validate_skill.py:43-55]() |
| `argument-hint` | Provides guidance on how to call the skill (e.g., `<path-to-document>`). | [SKILL.md:15-15]() |

**Sources:** [SKILL.md:1-15](), [tools/validate_skill.py:127-189]()

### 2. Core Frameworks & Philosophy
This section defines the "Practitioner Voice" of the book. It does not summarize chapters but instead lists the primary mental models, actionable principles, and techniques.

*   **Named Frameworks:** Specific systems (e.g., "The 5 Whys").
*   **Actionable Principles:** Rules that guide decision-making.
*   **Anti-patterns:** What the author suggests avoiding.

**Sources:** [SKILL.md:18-32]()

### 3. Chapter Index Table
The Chapter Index is a navigational map. It links to external files located in the `chapters/` directory. Each entry includes:
*   **Chapter Number & Title:** The formal name.
*   **File Link:** A relative path to the `.md` file.
*   **Key Takeaway:** A one-sentence summary of the primary value of that chapter.

### 4. Topic Index
The Topic Index is a flat list of keywords and concepts mapped to specific chapters or supporting files. This allows the agent to use `Grep` or `Read` to find information without knowing the exact chapter structure.

### 5. Supporting Files Links
The `SKILL.md` explicitly points to the standard supporting artifacts defined in the scanner and test suites:
*   `glossary.md`: Definitions of author-specific terminology.
*   `patterns.md`: Reusable templates or code patterns.
*   `cheatsheet.md`: High-density reference for quick lookups.

**Sources:** [tools/scan_generated_skill.py:17-17](), [tests/test_scan_generated_skill.py:37-42]()

---

## Technical Constraints & Design Rules

The generation of `SKILL.md` is governed by strict technical rules to prevent "context bloat."

### The 4,000-Token Budget
The `SKILL.md` file must never exceed **4,000 tokens**. If the book is massive, the generator must move detail into the `chapters/` or `glossary.md` files rather than expanding the master file. This ensures that the "entry point" is always lightweight.

### Front-Loading Rule
The most important "Mental Models" and "Core Principles" must appear in the first 1,000 tokens. This ensures that even if an agent only reads the beginning of the file, it captures the essence of the author's worldview.

### Extraction vs. Summarization
The generator is instructed to "Extract structure, not produce summaries." A skill is a toolkit, not a book report.
*   **Bad:** "Chapter 1 discusses why testing is important for software quality."
*   **Good:** "The Red-Green-Refactor Cycle: 1. Write failing test... 2. Make it pass... 3. Clean the code."

**Sources:** [SKILL.md:26-33](), [SKILL.md:213-225]()

---

## Data Flow: From Analysis to SKILL.md

The following diagram illustrates how the `Synthesis Layer` (driven by Claude) transforms raw extracted text into the structured `SKILL.md`.

### Logic Flow: Synthesis to Entity Mapping
"This diagram bridges the Natural Language Analysis performed by Claude to the physical Code Entities (files) created on disk."

```mermaid
graph TD
    subgraph "NaturalLanguageSpace (Claude Analysis)"
        A["Step 3: Structural Analysis"] -- "Identifies" --> B["Mental Models"]
        A -- "Identifies" --> C["Chapter Offsets"]
        A -- "Identifies" --> D["Terminology"]
    end

    subgraph "CodeEntitySpace (Filesystem)"
        B -- "Populates Core Frameworks" --> E["SKILL.md"]
        C -- "Generates Links" --> E
        D -- "Populates" --> F["glossary.md"]
        
        E -- "Frontmatter: name" --> G[".agents/skills/NAME/"]
        E -- "Frontmatter: allowed-tools" --> G
    end
```
**Sources:** [SKILL.md:39-52](), [SKILL.md:213-220]()

---

## Component Interaction

The `SKILL.md` serves as the central hub. When a user asks a question, the agent first reads `SKILL.md` to identify which chapter file or supporting file contains the answer.

### System Interaction Diagram
"This diagram shows how the generated SKILL.md interacts with the Agent and the Chapter Files."

```mermaid
sequenceDiagram
    participant U as "User Query"
    participant A as "Agent (Claude Code/Amp)"
    participant M as "SKILL.md (Master)"
    participant C as "chapters/chNN-slug.md"

    U->>A: "How do I apply the author's framework?"
    A->>M: "Read (Get Framework List & Chapter Index)"
    M-->>A: "Returns Framework A, Chapter 4 Link"
    A->>C: "Read chapters/ch04-framework-a.md"
    C-->>A: "Returns specific steps and examples"
    A->>U: "To apply Framework A, you must..."
```
**Sources:** [SKILL.md:31-32](), [SKILL.md:243-255]()

## Key Implementation Notes
*   **Step 9 (Assembly):** The final stage of the pipeline where the `SKILL.md` is written to the target skill directory. [SKILL.md:267-270]()
*   **Skill Locations:** The generator prefers specific paths based on the host agent, such as `~/.copilot/skills/` for GitHub Copilot, `~/.agents/skills/` for cross-agent use, or `~/.claude/skills/` for Claude Code. [SKILL.md:65-78]()
*   **Validation:** The `audit` function in `tools/validate_skill.py` ensures the `SKILL.md` name follows the `[a-z0-9-]+` pattern and checks for reserved words like "anthropic" or "claude". [tools/validate_skill.py:127-147]()
*   **Security Scanning:** The `tools/scan_generated_skill.py` utility inspects `SKILL.md` for prompt injection risks (e.g., `prompt.ignore_previous`) and invisible Unicode characters that could be used for "Trojan Source" attacks. [tools/scan_generated_skill.py:26-66](), [tests/test_sanitize_bidi_controls.py:71-89]()

**Sources:** [SKILL.md:65-78](), [tools/validate_skill.py:127-147](), [tools/scan_generated_skill.py:26-66]()

---

# Page: Chapter Files, Glossary, Patterns & Cheatsheet

# Chapter Files, Glossary, Patterns & Cheatsheet

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [SKILL.md](SKILL.md)
- [scripts/banner.txt](scripts/banner.txt)
- [scripts/extract.py](scripts/extract.py)
- [tools/validate_skill.py](tools/validate_skill.py)

</details>



This page details the structure and content requirements for the secondary files generated by the `book-to-skill` pipeline. While the master `SKILL.md` provides the core mental models and index, these supporting files contain the high-density technical details, reference data, and chapter-specific knowledge loaded on-demand by the agent.

## Purpose and Scope

The `book-to-skill` system utilizes a distributed knowledge architecture to bypass the token limits of a single file while maintaining high information density [README.md:164-172](). By splitting a book into specialized reference files and individual chapters, the agent can maintain a low baseline token count and only "hydrate" its context with specific details when a user query targets a particular topic [README.md:67-67](), [README.md:178-182]().

### File Architecture Overview

| File | Purpose | Token Budget |
| :--- | :--- | :--- |
| `chapters/chNN-slug.md` | Chapter-specific frameworks, code, and tables. | ~1,000 tokens [README.md:62-62]() |
| `glossary.md` | Definitions and chapter references for key terms. | ~1,500 tokens [README.md:63-63]() |
| `patterns.md` | Catalog of techniques, algorithms, and design patterns. | ~2,000 tokens [README.md:64-64]() |
| `cheatsheet.md` | Decision tables and quick-reference rules. | ~1,000 tokens [README.md:65-65]() |

**Sources:** [README.md:59-67](), [README.md:164-172]()

---

## Chapter Files (`chapters/chNN-slug.md`)

Chapter files are the primary storage for deep-dive content. They are generated in **Step 7** of the synthesis pipeline [SKILL.md:146-147]().

### Technical vs. Text Mode Structure
The content of chapter files varies significantly based on the `BOOK_TYPE` identified in **Step 1.5** [SKILL.md:104-118]().

1.  **Text Mode (`BOOK_TYPE=text`):** Focuses on prose synthesis, mental models, and narrative principles [SKILL.md:122-123]().
2.  **Technical Mode (`BOOK_TYPE=technical`):** Specifically includes **Code Examples** and **Reference Tables** sections, utilizing data extracted via `Docling` [SKILL.md:119-121](), [README.md:134-134]().

### Chapter File Template
Each chapter file follows a strict structure to ensure the agent can parse it efficiently:

```markdown
# [Chapter Number]: [Title]

## Core Frameworks
- [Framework Name]: [High-density description]
- [Principle]: [Actionable rule]

## Technical Reference (Technical Mode Only)
### Code Examples
```[language]
// Key implementation patterns from the chapter
```

### Reference Tables
| Key | Value/Description |
| :--- | :--- |
| [Data] | [Context] |

## Topic Index
- [Topic A] (page XX)
- [Topic B] (page YY)
```

**Sources:** [SKILL.md:104-125](), [SKILL.md:146-147]()

---

## Glossary, Patterns & Cheatsheet

These files serve as global cross-chapter references, generated in **Step 8** [SKILL.md:148-148]().

### 1. Glossary (`glossary.md`)
An alphabetically sorted list of terms. Each entry must include:
*   **Term Name**: The exact nomenclature used by the author [SKILL.md:33-33]().
*   **Definition**: A concise, practitioner-oriented explanation.
*   **References**: Links or pointers to the specific chapter file (e.g., `[ch04]`) where the term is defined in depth [README.md:63-63]().

### 2. Patterns (`patterns.md`)
A specialized catalog for actionable methodologies. It focuses on:
*   **Design Patterns**: Structural solutions to common problems.
*   **Algorithms**: Step-by-step logic or formulas.
*   **Anti-patterns**: What to avoid and why [SKILL.md:30-30]().

### 3. Cheatsheet (`cheatsheet.md`)
The "quick-access" layer for the skill. It contains:
*   **Decision Tables**: "If X, use Y" logic.
*   **Quick-reference rules**: Core constraints or thresholds [README.md:65-65]().
*   **Checklists**: Implementation steps for the book's frameworks.

**Sources:** [SKILL.md:26-34](), [README.md:63-65](), [SKILL.md:148-148]()

---

## Implementation and Data Flow

The generation of these files involves transitioning from raw extracted text to structured Markdown entities. The system supports merging new content into existing skills during an **Update/Fold-in** operation (Mode 4) [SKILL.md:58-62]().

### Data Synthesis Flow

```mermaid
graph TD
    subgraph "Natural Language Space (Source)"
        RAW["full_text.txt"]
        META["metadata.json"]
    end

    subgraph "Synthesis Logic (Claude-Driven)"
        S7["Step 7: Chapter Generation"]
        S8["Step 8: Support File Generation"]
        UPDATE["Mode 4: Update/Fold-in"]
    end

    subgraph "Code Entity Space (Output Files)"
        direction TB
        CH_DIR["/chapters/"]
        CH_FILE["chNN-slug.md"]
        GLOSS["glossary.md"]
        PATT["patterns.md"]
        CHEAT["cheatsheet.md"]
    end

    RAW --> S7
    RAW --> S8
    META --> S7
    
    S7 --> CH_DIR
    CH_DIR --> CH_FILE
    S8 --> GLOSS
    S8 --> PATT
    S8 --> CHEAT
    
    UPDATE -- "Merge Indexes" --> GLOSS
    UPDATE -- "Merge Indexes" --> PATT
```

**Sources:** [SKILL.md:58-62](), [SKILL.md:127-153](), [README.md:121-154]()

---

## On-Demand Loading Mechanism

The skill does not load chapter files by default to conserve the skill budget. Instead, it uses the **Chapter Index** or **Topic Index** in the master `SKILL.md` to trigger a `Read` or `Bash` tool call depending on the host agent [SKILL.md:8-16]().

### Loading Logic Diagram

This diagram shows how the system navigates from a user query to a specific chapter file using the generated identifiers.

```mermaid
sequenceDiagram
    participant User
    participant Agent as "Claude (with SKILL.md loaded)"
    participant FS as "File System (~/.claude/skills/)"

    User->>Agent: "How does the author handle replication lag?"
    Note over Agent: Scans Topic Index in SKILL.md
    Agent->>Agent: Match "replication" to ch05-replication.md
    Agent->>FS: tool: Bash("cat chapters/ch05-replication.md")
    FS-->>Agent: Returns chapter content (~1,000 tokens)
    Agent->>User: Explains replication lag using chapter details
```

### Security Hardening
During extraction and generation, the system applies several hardening steps:
*   **Invisible Unicode Removal**: Every parser result scrubs zero-width characters (U+200B, U+FEFF, etc.) before `full_text.txt` is produced [CHANGELOG.md:60-63]().
*   **Prompt-Injection Scan**: Generated skill files are scanned for instruction-override phrases or exfiltration-shaped content before being accepted [CHANGELOG.md:55-59]().

**Sources:** [SKILL.md:8-16](), [README.md:108-115](), [README.md:169-169](), [CHANGELOG.md:55-63]()

---

# Page: Design Principles & Philosophy

# Design Principles & Philosophy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)

</details>



The `book-to-skill` converter is built on the premise that technical knowledge should be actionable and accessible within a developer's workflow, rather than trapped in static documents. This page outlines the conceptual framework that differentiates this tool from standard Retrieval-Augmented Generation (RAG) and defines the core rules governing how it processes information.

## Conceptual Foundations

Traditional methods of interacting with books—such as reading a PDF or using a basic RAG system—often fail because they provide raw data without structural context. `book-to-skill` shifts the paradigm from "finding text" to "instantiating a framework" [[SKILL.md:20-22]]().

### Compile-time vs. Query-time Knowledge Extraction
Unlike RAG, which performs vector searches at query-time, `book-to-skill` performs **knowledge extraction at compile-time**.
*   **Compile-time:** The book is analyzed via `scripts/extract.py`, its structure is mapped, and its core frameworks are synthesized into a permanent skill directory [[README.md:106-110]]().
*   **Query-time:** The agent uses a high-density `SKILL.md` to understand the book's "map" and only loads specific chapter files when the user's query demands it [[README.md:41-45]]().

### The Skill Budget
To remain performant within agentic workflows (like Claude Code, Amp, or Copilot CLI), knowledge must be compressed. The system enforces a "Skill Budget" to prevent context window exhaustion:
*   **Master `SKILL.md`:** Limited to ~4,000 tokens [[README.md:74-74]]().
*   **Chapter Files:** Limited to ~1,000 tokens each [[README.md:75-75]]().
*   **Supporting Files:** `glossary.md`, `patterns.md`, and `cheatsheet.md` have strict caps to ensure the agent can read them quickly [[README.md:76-78]]().

For details on how this compares to other tools, see [book-to-skill vs. RAG vs. NotebookLM](#4.1).

**Sources:** [[README.md:37-46]](), [[README.md:68-82]](), [[README.md:106-110]](), [[SKILL.md:20-22]]()

---

## Core Design Principles

The generation logic follows five non-negotiable principles that ensure the resulting skill is a high-utility toolkit rather than a simple summary.

### 1. Density over Completeness
A high-density summary that captures the "signal" (the author's unique insight) is superior to an excerpt that includes filler, anecdotes, and introductory prose. The goal is to maximize the utility-to-token ratio [[README.md:98-102]]().

### 2. Practitioner Voice
The skill must be written for someone *doing* the work. Instead of "The author explains that X is useful," the skill should state "Use X when Y occurs to achieve Z" [[SKILL.md:26-31]](). This transforms the book into an advisory tool.

### 3. Front-loaded SKILL.md
The most critical frameworks and mental models must appear in the master `SKILL.md`. This ensures that as soon as the skill is loaded, the agent has immediate access to the "core" of the book without needing to read secondary files [[README.md:74-74]]().

### 4. On-demand Chapters
The system uses a Chapter Index in the `SKILL.md` to point the agent toward specific chapter files in the `chapters/` directory [[README.md:45-45]](). Chapters are only loaded into the conversation context when the agent determines they are relevant to the user's current task [[README.md:80-80]]().

### 5. Never Raw Text
The system never copies raw text blocks (unless they are specific code examples or formulas). It always synthesizes and extracts the underlying structure—frameworks, principles, and techniques [[SKILL.md:20-22]]().

For details on the enforcement of these principles, see [Quality Rules & Content Generation Guidelines](#4.2).

**Sources:** [[SKILL.md:20-31]](), [[README.md:41-46]](), [[README.md:72-82]]()

---

## Knowledge Space Mapping

The following diagrams illustrate how the `book-to-skill` pipeline bridges the gap between the natural language of a book and the structured "Code Entity Space" of an agent skill.

### Pipeline: From Natural Language to Code Entities
This diagram shows how the `extract.py` script and the synthesis steps transform a source document into the specific file entities defined in the skill structure.

```mermaid
graph TD
    subgraph "Natural Language Space"
        [A] -- "Source Document (.pdf, .epub, .docx)" --> [B]
        [B] -- "Author's Prose & Narratives" --> [TRANSFORM]
    end

    subgraph "Extraction Layer (Code Entities)"
        [TRANSFORM] --> [EXTRACT_PY]
        [EXTRACT_PY] -- "scripts/extract.py" --> [FULL_TEXT]
        [EXTRACT_PY] -- "scripts/extract.py" --> [METADATA_JSON]
        [FULL_TEXT] -- "full_text.txt" --> [SYNTHESIS]
        [METADATA_JSON] -- "metadata.json" --> [SYNTHESIS]
    end

    subgraph "Skill Entity Space"
        [SYNTHESIS] --> [SKILL_MD]
        [SYNTHESIS] --> [CHAPTERS_DIR]
        [SYNTHESIS] --> [GLOSSARY_MD]
        [SYNTHESIS] --> [PATTERNS_MD]
        
        [SKILL_MD] -- "SKILL.md (Master Index)" --> [OUT]
        [CHAPTERS_DIR] -- "chapters/chNN-slug.md" --> [OUT]
        [GLOSSARY_MD] -- "glossary.md" --> [OUT]
        [PATTERNS_MD] -- "patterns.md" --> [OUT]
    end
```
**Sources:** [[README.md:68-82]](), [[README.md:106-110]](), [[scripts/extract.py:1-20]]()

### System Interaction: Agent to Skill Entities
This diagram maps how the agent (Claude Code/Amp) interacts with the generated file entities during a live session.

```mermaid
graph LR
    subgraph "Agent Environment"
        [USER] -- "User Query" --> [AGENT]
        [AGENT] -- "Claude Code / Amp / Copilot" --> [LOAD]
    end

    subgraph "Skill Directory (~/.claude/skills/slug/)"
        [LOAD] -- "1. Reads Core Frameworks" --> [S_MD]
        [S_MD] -- "SKILL.md" --> [INDEX_CHECK]
        [INDEX_CHECK] -- "2. Identifies Topic" --> [S_MD]
        [S_MD] -- "3. Loads specific file" --> [CH_DIR]
        [CH_DIR] -- "chapters/" --> [CONTEXT]
        [INDEX_CHECK] -- "4. Resolves Terminology" --> [GL_MD]
        [GL_MD] -- "glossary.md" --> [CONTEXT]
    end
```
**Sources:** [[README.md:41-45]](), [[README.md:72-82]](), [[SKILL.md:1-16]]()

---

## Child Pages

*   **[book-to-skill vs. RAG vs. NotebookLM](#4.1)**: A deep dive into the technical and economic trade-offs of the skill-based approach compared to vector search and large-context library tools.
*   **[Quality Rules & Content Generation Guidelines](#4.2)**: Detailed breakdown of the eight quality rules used during the synthesis phase to ensure the output meets the "Practitioner Voice" and "Density" requirements.

---

# Page: book-to-skill vs. RAG vs. NotebookLM

# book-to-skill vs. RAG vs. NotebookLM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/faq.md](docs/faq.md)

</details>



This page provides a technical comparison between **book-to-skill**, Retrieval-Augmented Generation (RAG), and Google's NotebookLM. It explores the architectural trade-offs between query-time search and compile-time framework extraction, specifically focusing on the "Skill Budget" and the "Discovery Loop Tax" within agentic workflows.

## High-Level Comparison

While all three technologies aim to ground LLM responses in specific documents, they differ fundamentally in how they handle the "knowledge lifecycle"—from ingestion to retrieval.

| Feature | RAG (Vector Search) | NotebookLM | book-to-skill |
| :--- | :--- | :--- | :--- |
| **Primary Mechanism** | Semantic similarity search | Multi-book library context | **Compile-time synthesis** |
| **Processing Time** | Near-instant (indexing) | Fast (ingestion) | High (synthesis phase) |
| **Context Usage** | Snippets/Chunks | Full library context | **Structured mental models** |
| **Token Efficiency** | High (small chunks) | Variable | **Maximum (on-demand loading)** |
| **Hallucination Risk** | Moderate (missing context) | Low | **Minimal (direct mapping)** |
| **Ideal Use Case** | Fact-finding across millions of docs | Researching a specific corpus | **Internalizing a technical book** |

**Sources:** [README.md:41-62](), [docs/faq.md:30-45]()

## The Skill Budget & Discovery Loop Tax

A core differentiator for `book-to-skill` is the **Skill Budget**. Unlike RAG, which injects raw text chunks into the prompt at query time, `book-to-skill` performs a "lossy but high-signal" compression during a dedicated generation phase [docs/faq.md:30-38]().

In Claude Code or GitHub Copilot CLI, every skill competes for a limited context window. Loading a raw 400-page PDF (~200,000 tokens) into every turn of a conversation is economically and technically inefficient [docs/faq.md:8-12](). `book-to-skill` minimizes the **Discovery Loop Tax**—the tokens required to find an answer—by enforcing a strict hierarchy [README.md:98-102]():

1.  **Master `SKILL.md`**: Limited to ~4,000 tokens. It contains the "Core Frameworks" and the "Chapter Index" [README.md:74-74]().
2.  **On-Demand Chapters**: Compiled chapter files (~1,000 tokens each) are only loaded when the agent identifies a specific need via the index [README.md:75-75](), [docs/faq.md:10-10]().
3.  **Supporting Files**: `glossary.md` (~1,500 tokens), `patterns.md` (~2,000 tokens), and `cheatsheet.md` (~1,000 tokens) provide specialized lookups without bloating the main conversation [README.md:76-78]().

### Efficiency Comparison (Measured)
| Strategy | Token Cost (Targeted Question) |
| :--- | :--- |
| **Context-dump** | Full book re-billed every turn (~200K+ for large books) |
| **Discovery-loop** | Agent navigating raw text via tools (Variable, high tax) |
| **book-to-skill** | **~5K** (Resident core + 1 compiled chapter) |

**Sources:** [README.md:37-39](), [README.md:98-102](), [docs/faq.md:8-15](), [tools/discovery_tax.py:5-15]()

## Architectural Data Flow

The following diagram illustrates how `book-to-skill` bridges the gap between raw document data and a structured "Skill" usable by an AI agent.

### Knowledge Extraction Pipeline

```mermaid
graph TD
    subgraph "Natural Language Space (Input)"
        [Raw_Document] --> [scripts_extract_py]
    end

    subgraph "Processing Layer (Extraction)"
        [scripts_extract_py] --> [Technical_Extractor_Docling]
        [scripts_extract_py] --> [Text_Extractor_pdftotext]
        [Technical_Extractor_Docling] --> [full_text_txt]
        [Text_Extractor_pdftotext] --> [full_text_txt]
        [scripts_extract_py] --> [metadata_json]
    end

    subgraph "Code Entity Space (Synthesis)"
        [full_text_txt] --> [Claude_Analysis_Step]
        [metadata_json] --> [Claude_Analysis_Step]
        [Claude_Analysis_Step] --> [SKILL_md]
        [Claude_Analysis_Step] --> [chapters_chNN_slug_md]
        [Claude_Analysis_Step] --> [glossary_md_patterns_md]
    end

    subgraph "Agent Runtime"
        [SKILL_md] -.-> [Agent_Context]
        [chapters_chNN_slug_md] -.-> [Agent_Context]
    end
```
**Sources:** [README.md:106-110](), [README.md:68-80](), [tools/discovery_tax.py:66-98]()

## Why book-to-skill Wins for Technical Books

### 1. RAG vs. Structural Integrity
RAG often breaks documents into arbitrary chunks. For technical books, this destroys the hierarchy. If a code example in Chapter 4 depends on a definition in Chapter 2, RAG might retrieve the code but miss the definition. 

`book-to-skill` works at "compile time" to extract the author's actual frameworks and names them [docs/faq.md:33-35](). The `tools/discovery_tax.py` utility demonstrates how the pipeline models different strategies, identifying that `book-to-skill` avoids the "discovery loop" where an agent must manually navigate a table of contents to find relevant sections [tools/discovery_tax.py:5-20]().

### 2. NotebookLM vs. Practitioner Voice
NotebookLM is excellent for finding connections across a wide library. However, `book-to-skill` is designed for **Practitioner Voice**. Instead of summarizing, the generated skill provides mental models, decision tables, and quick-reference rules [README.md:70-79](). This turns a book from a passive reference into an active coding assistant integrated directly into the CLI [docs/faq.md:58-64]().

### 3. Compile-Time Synthesis
The "Compile-time" approach means the heavy lifting (reading the whole book, identifying patterns, building a glossary) happens once. 

| Phase | book-to-skill Implementation | Code Reference |
| :--- | :--- | :--- |
| **Extraction** | Python extractor (document → clean text + metadata) | [README.md:106-108]() |
| **Analysis** | Modeling the "Discovery Tax" to optimize structure | [tools/discovery_tax.py:100-110]() |
| **Synthesis** | Claude-driven generation of `SKILL.md` | [README.md:108-110]() |
| **Installation** | Writes to `~/.claude/skills/` or `~/.copilot/skills/` | [README.md:70-71]() |

**Sources:** [README.md:106-110](), [docs/faq.md:30-45](), [tools/discovery_tax.py:5-29]()

## Comparison of Knowledge Access Patterns

The diagram below shows how the different systems resolve a user query like *"How do I implement a circuit breaker in this framework?"*

```mermaid
sequenceDiagram
    participant U as "User"
    participant R as "RAG System"
    participant N as "NotebookLM"
    participant B as "book-to-skill"

    U->>R: "Query"
    R->>R: "Vector Search (Top K Chunks)"
    R->>U: "Response based on disconnected snippets"

    U->>N: "Query"
    N->>N: "Full Library Context Scan"
    N->>U: "Comprehensive Summary"

    U->>B: "/slug circuit-breaker"
    B->>B: "Consult SKILL.md (Index)"
    B->>B: "Load chapters/ch08-patterns.md"
    B->>U: "Practitioner advice + Code Example"
```

**Sources:** [README.md:41-46](), [README.md:60-62](), [docs/faq.md:30-45]()

---

# Page: Quality Rules & Content Generation Guidelines

# Quality Rules & Content Generation Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [SKILL.md](SKILL.md)
- [scripts/banner.txt](scripts/banner.txt)
- [scripts/extract.py](scripts/extract.py)
- [tools/validate_skill.py](tools/validate_skill.py)

</details>



This page details the eight core quality rules and content generation guidelines enforced by the `book-to-skill` pipeline. These rules ensure that the generated skill is not merely a summary, but a high-density, actionable toolkit designed for agentic workflows.

## Purpose and Scope

The conversion process is governed by a set of "extraction-first" principles. Unlike standard RAG (Retrieval-Augmented Generation) which retrieves raw chunks, or summarization which compresses narrative, `book-to-skill` identifies and codifies the underlying structural logic of a document. This ensures that the resulting `SKILL.md` and supporting files function as a precise reference for an AI agent or human practitioner.

## The Eight Quality Rules

### 1. Structure Extraction vs. Summarization
A skill is not a book report. The pipeline is instructed to ignore narrative fluff and focus exclusively on extracting named frameworks, mental models, actionable principles, and techniques [SKILL.md:20-31]().
- **Implementation:** This is enforced during **Step 3 (Structural Analysis)** [SKILL.md:188-212]() and **Step 7 (Chapter Generation)** [SKILL.md:321-344]() by specific prompt constraints in the `Synthesis Layer`.
- **Code Entity:** Guided by the "Philosophy" section of the master skill definition [SKILL.md:18-37]().

### 2. Preserving Author Precision
Terminology must remain faithful to the source. If an author defines a specific term (e.g., "The 5 Whys"), the skill must use that exact phrasing rather than a generic equivalent [SKILL.md:33-34]().
- **Implementation:** The `glossary.md` generation step specifically targets author-defined terminology [SKILL.md:405-411]().

### 3. Density over Completeness
It is better to have a dense, 2-page skill that captures the 5 most important frameworks than a 50-page skill that captures every anecdote.
- **Implementation:** Enforced via token budgets (e.g., ~4,000 tokens for the master `SKILL.md`) [SKILL.md:424-425]().

### 4. Practitioner Voice
The generated content should adopt the author's "thinking style" and "voice." If the author is a cynical engineer, the skill should reflect that tone to maintain context for the agent [SKILL.md:31]().
- **Implementation:** **Step 3** extracts "Voice & Tone" attributes which are then injected into the system prompts for all subsequent file generation [SKILL.md:197-200]().

### 5. Front-Loading (The 80/20 Rule)
The most critical frameworks and the "Core Frameworks" section must appear at the top of the `SKILL.md`. This ensures that even if an agent only reads the first 1,000 tokens, it gains the most value.
- **Implementation:** Handled during **Step 9 (Final Assembly)** [SKILL.md:423-433]().

### 6. On-Demand Chapters
To save context window space, the pipeline never puts full chapter content in the `SKILL.md`. Instead, it creates a `Chapter Index` table with links to external files in the `chapters/` directory [SKILL.md:35-36]().
- **Implementation:** **Step 7** generates these individual files [SKILL.md:321-344](), and **Step 9** creates the markdown links [SKILL.md:427-428]().

### 7. No Raw Text Copying
The skill should never contain large blocks of verbatim text from the book (except for specific code examples or formulas in `technical` mode). Everything must be synthesized into structured formats (lists, tables, headers).
- **Implementation:** Enforced by the `BOOK_TYPE` logic which dictates whether to use `Docling` (for tables/code) or plain text extraction [SKILL.md:104-125]().

### 8. The Critical Role of the Topic Index
The `Topic Index` in `SKILL.md` serves as a routing table. It maps specific keywords to the chapter files where they are discussed, allowing an agent to perform "manual" RAG by reading only the relevant file.
- **Implementation:** **Step 9** generates this index based on the analysis from **Step 3** [SKILL.md:423-433]().

---

## Data Flow: From Quality Rules to Code Entities

The following diagram illustrates how these natural language quality rules are translated into the system's execution logic.

**Logic Mapping: Philosophy to Execution**

```mermaid
graph TD
    subgraph "Natural Language Space (Philosophy)"
        P1["Extract Structure"]
        P2["Preserve Precision"]
        P3["Practitioner Voice"]
    end

    subgraph "Code Entity Space (Implementation)"
        S3["Step 3: Structural Analysis"]
        S7["Step 7: Chapter Generation"]
        S8["Step 8: Support Files"]
        S9["Step 9: Master SKILL.md"]
        EXT["scripts/extract.py"]
    end

    P1 --> S3
    P1 --> S7
    P2 --> S8
    P2 --> S9
    P3 --> S3
    
    S3 -- "extracts frameworks" --> S9
    S7 -- "enforces density" --> S9
    EXT -- "mode: technical/text" --> S7
```
**Sources:** [SKILL.md:18-37](), [SKILL.md:188-212](), [SKILL.md:321-344](), [scripts/extract.py:23-26]()

---

## Technical Implementation of Content Generation

The generation process follows a strict sequence where the output of one step (Analysis) constraints the creativity of the next (Synthesis).

### Content Generation Pipeline

| Stage | Rule Enforced | Code Entity / Function | Output Artifact |
| :--- | :--- | :--- | :--- |
| **Validation** | Format Integrity | `Step 1` [SKILL.md:95-102]() | `INPUT_PATHS` validation |
| **Extraction** | Precision & Mode | `scripts/extract.py` [SKILL.md:127-146]() | `full_text.txt` |
| **Analysis** | Structure & Voice | `Step 3` [SKILL.md:188-212]() | `analysis_report.md` |
| **Synthesis** | On-Demand & Density | `Step 7` [SKILL.md:321-344]() | `chapters/*.md` |
| **Assembly** | Front-Loading | `Step 9` [SKILL.md:423-433]() | `SKILL.md` |

### System Data Flow and Constraints

The diagram below shows how the `SKILL.md` (the "System Prompt" for the generation process) governs the behavior of the Agent during the conversion.

**Agent Generation Flow**

```mermaid
sequenceDiagram
    participant Agent as "Claude/Amp Agent"
    participant Extractor as "scripts/extract.py"
    participant FS as "File System"

    Note over Agent: "Step 1.5: Identify BOOK_TYPE"
    Agent->>Extractor: "Run via subprocess"
    Extractor-->>FS: "Write full_text.txt"
    
    Note over Agent: "Step 3: Analyze Structure"
    Agent->>FS: "Read full_text.txt"
    Note right of Agent: "Rule 1: Extract Structure<br/>Rule 4: Practitioner Voice"
    
    Note over Agent: "Step 7: Generate Chapters"
    Agent->>FS: "Write chapters/chNN-slug.md"
    Note right of Agent: "Rule 3: Density<br/>Rule 6: On-Demand"
    
    Note over Agent: "Step 9: Final Assembly"
    Agent->>FS: "Write SKILL.md"
    Note right of Agent: "Rule 5: Front-Loading<br/>Rule 8: Topic Index"
```
**Sources:** [SKILL.md:104-125](), [SKILL.md:127-146](), [SKILL.md:188-212](), [SKILL.md:321-344](), [SKILL.md:423-433]()

## Detailed Quality Constraints per File

### SKILL.md (The Root)
- **Constraint:** Targeted at ~4,000 tokens [SKILL.md:424-425]().
- **Rule:** If the book is complex, move details to `chapters/` rather than expanding this file [SKILL.md:35-36]().
- **Requirement:** Must include a `Core Frameworks` section and a `Topic Index` [SKILL.md:423-433]().

### Chapter Files (`chapters/chNN-slug.md`)
- **Constraint:** Targeted at ~1,000 tokens per file [SKILL.md:322]().
- **Rule:** Use "Technical Mode" formatting (Docling-driven Markdown tables and code blocks) if `BOOK_TYPE=technical` was selected [SKILL.md:119-121]().

### Supporting Files (`glossary.md`, `patterns.md`, `cheatsheet.md`)
- **Constraint:** Specific token targets: Glossary (~1,500), Patterns (~2,000), Cheatsheet (~1,000) [SKILL.md:406](), [SKILL.md:413](), [SKILL.md:419]().
- **Rule:** `patterns.md` must focus on all techniques, algorithms, and design patterns [SKILL.md:412-417](). `glossary.md` must be alphabetically sorted with chapter references [SKILL.md:405-411]().

**Sources:** [SKILL.md:18-37](), [SKILL.md:104-125](), [SKILL.md:321-344](), [SKILL.md:405-433]()

---

# Page: Repository Reference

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

# Page: Repository Layout & Configuration

# Repository Layout & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [book_to_skill/__init__.py](book_to_skill/__init__.py)
- [book_to_skill/__main__.py](book_to_skill/__main__.py)
- [book_to_skill/cli.py](book_to_skill/cli.py)
- [book_to_skill/exceptions.py](book_to_skill/exceptions.py)
- [book_to_skill/parsers/__init__.py](book_to_skill/parsers/__init__.py)
- [pyproject.toml](pyproject.toml)

</details>



This page provides a technical overview of the `book-to-skill` repository structure, the Python packaging configuration, and the development environment settings.

## Repository File Structure

The `book-to-skill` repository is organized to support both a standalone Python package and an integrated agent skill. The core logic resides in the `book_to_skill/` package, while the agent-facing interface is defined in `SKILL.md`.

### Root Directory

| File | Description |
| :--- | :--- |
| `SKILL.md` | The master skill definition file. It contains instructions and tool definitions that allow Claude to execute the book-to-skill pipeline. |
| `README.md` | High-level documentation and installation instructions [pyproject.toml:9-9](). |
| `pyproject.toml` | The central configuration file for the Python package, build system, and linting tools [pyproject.toml:1-43](). |
| `LICENSE.md` | Contains the MIT License terms and copyright notice [pyproject.toml:11-11](). |
| `.gitignore` | Defines exclusions for bytecode, build artifacts, and documentation site outputs [.gitignore:1-22](). |

### Core Components

*   **`book_to_skill/`**: The primary Python package directory.
    *   `__init__.py`: Exports the public API including `resolve_input_files`, `extract_single_file`, and `ExtractionError` [book_to_skill/__init__.py:1-4]().
    *   `cli.py`: Contains the `main` entry point for the `book-to-skill` console script, including UTF-8 stream reconfiguration for Windows compatibility [book_to_skill/cli.py:4-16]().
    *   `__main__.py`: Enables execution via `python -m book_to_skill` [book_to_skill/__main__.py:1-4]().
    *   `exceptions.py`: Defines the `ExtractionError` used for resilient batch processing [book_to_skill/exceptions.py:1-3]().
*   **`scripts/extract.py`**: A shim script used for direct execution or as a bridge during development.
*   **`tests/`**: Contains the test suite for `pytest` [pyproject.toml:42-42]().

### Repository Structure Diagram

The following diagram maps the repository layout to the functional roles of each file and the build process.

**Diagram: Repository Organization and Data Flow**
```mermaid
graph TD
    subgraph "Source Package [book_to_skill/]"
        CLI["cli.py (Console Entry)"]
        INIT["__init__.py (Public API)"]
        EXC["exceptions.py (ExtractionError)"]
        MAIN["__main__.py (Module Entry)"]
    end

    subgraph "Configuration & Metadata"
        PYPROJ["pyproject.toml (Build/Deps)"]
        SKILL["SKILL.md (Agent Interface)"]
        GITIGN[".gitignore (Exclusions)"]
    end

    subgraph "Build Artifacts"
        DIST["dist/ (Wheels/Sdist)"]
        SITE["site/ (MkDocs Output)"]
    end

    PYPROJ -- "Defines Scripts" --> CLI
    PYPROJ -- "Specifies Backend" --> HATCH["hatchling.build"]
    HATCH -- "Produces" --> DIST
    INIT -- "Exposes" --> EXC
    MAIN -- "Calls" --> CLI
    GITIGN -- "Ignores" --> DIST
    GITIGN -- "Ignores" --> SITE
```
**Sources:** [pyproject.toml:1-14](), [book_to_skill/__init__.py:1-4](), [book_to_skill/cli.py:4-16](), [book_to_skill/__main__.py:1-4](), [.gitignore:9-18]()

---

## Python Package Configuration

The project uses `hatchling` as the build backend [pyproject.toml:1-3](). It is configured as a modern Python package compatible with Python 3.9 and higher [pyproject.toml:10-10]().

### Optional Dependencies (Extras)

To keep the base installation lightweight, `book-to-skill` utilizes `optional-dependencies` for specific file format support:

| Extra | Dependencies | Purpose |
| :--- | :--- | :--- |
| `epub` | `ebooklib`, `beautifulsoup4` | EPUB parsing and HTML cleaning [pyproject.toml:17-17](). |
| `pdf` | `pypdf`, `pdfminer.six` | Standard PDF text extraction [pyproject.toml:18-18](). |
| `docx` | `python-docx` | Microsoft Word document support [pyproject.toml:19-19](). |
| `rtf` | `striprtf` | Rich Text Format support [pyproject.toml:20-20](). |
| `technical` | `docling` | High-fidelity extraction for technical PDFs [pyproject.toml:21-21](). |
| `all` | *All above* | Full format support [pyproject.toml:22-30](). |

### Development Tooling

The `pyproject.toml` file also configures the linting and testing environment:
*   **Ruff**: Configured for Python 3.9 compatibility, focusing on high-value gates: syntax errors (`E9`) and Pyflakes (`F`) [pyproject.toml:34-39]().
*   **Pytest**: Configured to look for tests in the `tests/` directory [pyproject.toml:41-43]().

**Sources:** [pyproject.toml:16-43]()

---

## Build and Environment Exclusions

The `.gitignore` file is configured to manage various artifacts generated during development, packaging, and documentation deployment.

**Diagram: Exclusion Logic and Environment Hygiene**
```mermaid
graph TD
    subgraph "Runtime Artifacts"
        PYC["*.pyc / __pycache__"]
        STONE[".stone/ (Agent Traces)"]
        UV["uv.lock (Library Lockfile)"]
    end

    subgraph "Packaging Artifacts"
        DIST_DIR["dist/"]
        BUILD_DIR["build/"]
        EGG["*.egg-info/"]
    end

    subgraph "Documentation Artifacts"
        SITE_DIR["site/ (MkDocs Site)"]
        GUIDE["docs/guide.md (Assembled)"]
        REF["docs/skill-reference.md"]
        CACHE[".cache/ (Imaging Cache)"]
    end

    GIT["Git Index"] -- "Blocks" --> PYC
    GIT -- "Blocks" --> STONE
    GIT -- "Blocks" --> DIST_DIR
    GIT -- "Blocks" --> SITE_DIR
    GIT -- "Blocks" --> UV
```
**Sources:** [.gitignore:1-27]()

### Key Exclusion Categories:
1.  **Python Artifacts**: Standard `__pycache__` and bytecode to prevent environment pollution [.gitignore:1-2]().
2.  **Agent Traces**: `.stone/` directories used by Stone CLI/Agent session traces are excluded to prevent committing sensitive session data [.gitignore:5-6]().
3.  **Build Outputs**: `dist/` and `build/` directories created by `hatch build` [.gitignore:9-11]().
4.  **MkDocs Assembly**: The `site/` directory and specific Markdown files in `docs/` that are assembled at deploy time from `README.md` or `SKILL.md` (e.g., `guide.md`, `skill-reference.md`) are ignored to maintain a single source of truth [.gitignore:19-24]().
5.  **Dependency Management**: `uv.lock` is ignored as dependencies are defined in `pyproject.toml` extras for a library/tool context rather than a pinned application [.gitignore:14-14]().

**Sources:** [.gitignore:1-27](), [pyproject.toml:1-11]()

---

# Page: CI/CD & Security Infrastructure

# CI/CD & Security Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/deploy-docs.yml](.github/workflows/deploy-docs.yml)
- [mkdocs.yml](mkdocs.yml)

</details>



The `book-to-skill` repository utilizes a robust automation suite to ensure package reliability across Python environments, maintain high security standards, and provide a single-source documentation site. The infrastructure is built primarily on GitHub Actions, integrating static analysis, dynamic testing, and automated dependency management.

## Multi-Job CI Pipeline

The primary CI workflow handles the core validation of every pull request and push to the master branch. It is designed with a "fail-fast" strategy for testing while maintaining informational reporting for security audits.

### Workflow Architecture
The CI pipeline is divided into several specialized jobs that execute in parallel to minimize feedback latency.

```mermaid
graph TD
    "Push/PR Event" --> CI_Workflow[".github/workflows/ci.yml"]
    subgraph "Verification Jobs"
        CI_Workflow --> Job_Test["test (py3.9-3.13)"]
        CI_Workflow --> Job_Lint["lint (ruff)"]
        CI_Workflow --> Job_Smoke["smoke (dependency-free)"]
        CI_Workflow --> Job_Validate["validate-skill (Claude Code rules)"]
        CI_Workflow --> Job_PRT["pr-template (PR Check)"]
    end
    subgraph "Security Jobs"
        CI_Workflow --> Job_Security["security (bandit + zizmor)"]
        CI_Workflow --> Job_DepReview["dependency-review (PR only)"]
    end
    
    Job_Test --> |"pytest tests/"| Result
    Job_Lint --> |"ruff check --select E9,F"| Result
    Job_Smoke --> |"scripts/extract.py --install-missing no"| Result
    Job_Security --> |"bandit -ll"| Result
    Job_Validate --> |"python3 tools/validate_skill.py"| Result
    Job_PRT --> |"Python check of PR_BODY"| Result
```
Sources: [`.github/workflows/ci.yml:1-170`]()

### Key Job Definitions

| Job Name | Tools Used | Purpose |
| :--- | :--- | :--- |
| `test` | `pytest` | Validates core logic across all supported Python versions (3.9 to 3.13). [`.github/workflows/ci.yml:15-30`]() |
| `lint` | `ruff` | Enforces syntax correctness (`E9`) and logical integrity (`F` - pyflakes) for `book_to_skill/`, `scripts/`, `tests/`, and `tools/`. [`.github/workflows/ci.yml:32-46`]() |
| `smoke` | `python3` | Verifies that `scripts/extract.py` can handle a basic Markdown file without any optional dependencies installed. [`.github/workflows/ci.yml:48-65`]() |
| `security` | `bandit`, `zizmor` | Scans Python code for vulnerabilities and GitHub Actions workflows for injection risks or unpinned actions. [`.github/workflows/ci.yml:67-88`]() |
| `validate-skill` | `tools/validate_skill.py` | Audits the repository's `SKILL.md` against Claude Code constraints (e.g., missing name, description size). [`.github/workflows/ci.yml:90-102`]() |
| `dependency-review` | `actions/dependency-review-action` | Scans PR dependency changes for new CVEs (Moderate+ severity). [`.github/workflows/ci.yml:104-125`]() |
| `pr-template` | `python3` | Enforces PR descriptions contain required sections like `## Summary` and `## Checklist`. [`.github/workflows/ci.yml:127-170`]() |

## Security Scanning & SAST

The project employs a layered security approach combining targeted vulnerability scanning with deep static analysis.

### CodeQL SAST
A dedicated CodeQL workflow runs on pushes, PRs, and a weekly schedule to detect latent security and quality issues in the Python codebase. It utilizes the `security-and-quality` query suite.
Sources: [`.github/workflows/codeql.yml:1-31`]()

### Bandit Configuration
The Bandit scanner is configured with a two-tier reporting system in CI:
1. **Hard Gate:** Fails the build on `HIGH` severity and `MEDIUM` confidence findings. This avoids blocking on known acceptable patterns like `subprocess` calls for `pip install`. [`.github/workflows/ci.yml:77-81`]()
2. **Informational:** Reports `MEDIUM` and higher findings (using `-ll`) without failing the build, allowing developers to review potential risks. [`.github/workflows/ci.yml:82-83`]()

## Dependency Management

Dependabot is configured to maintain both the CI infrastructure and the various Python "extras" (e.g., `pdf`, `epub`, `technical`) defined in the package.

### Dependabot Configuration
- **GitHub Actions:** Weekly updates for workflow actions, grouped into a single PR to reduce noise. [`.github/dependabot.yml:4-13`]()
- **Pip (Python):** Weekly updates for dependencies found in `pyproject.toml`, ensuring optional extractors like `docling` or `ebooklib` stay secure. [`.github/dependabot.yml:17-26`]()

## Documentation Deployment

The documentation site is powered by MkDocs Material and follows a "single-source" philosophy where the primary repository files are re-used as documentation pages.

### Data Flow: Single-Source Assembly
The `deploy-docs.yml` workflow assembles the final site by copying root-level Markdown files into the `docs/` structure before building.

```mermaid
graph LR
    subgraph "Repository Root"
        README["README.md"]
        SKILL["SKILL.md"]
        BACKERS["BACKERS.md"]
    end
    
    subgraph "Docs Assembly (.github/workflows/deploy-docs.yml)"
        README --> |"sed regex + cp"| G["docs/guide.md"]
        SKILL --> |"sed frontmatter + cp"| SR["docs/skill-reference.md"]
        BACKERS --> |"cp"| B["docs/BACKERS.md"]
        INDEX["docs/index.md"] --- |"Curated Landing Page"| INDEX
    end
    
    subgraph "Deployment"
        MK["mkdocs build"] --> GP["gh-pages branch"]
        GP --> URL["booktoskill.is-a.dev"]
    end
```
Sources: [`.github/workflows/deploy-docs.yml:40-70`](), [`mkdocs.yml:48-57`]()

### Implementation Details
- **Theme:** Uses `material` with support for both light and dark modes based on system preferences. [`mkdocs.yml:14-35`]()
- **Extensions:** Includes `mermaid` support via `pymdownx.superfences` and `admonition` for technical callouts. [`mkdocs.yml:76-94`]()
- **Redirects:** The `mkdocs-redirects` plugin maintains backward compatibility for old SHOUTING_CASE filenames like `USAGE.md`. [`mkdocs.yml:67-74`]()
- **Single-Source Logic:** The assembly step uses `sed` to rewrite repo-relative links (e.g., `docs/faq.md` becomes `faq.md`) so they function correctly within the site structure. [`.github/workflows/deploy-docs.yml:60-61`]()
- **Permissions:** The workflow requires `contents: write` to push the built site to the `gh-pages` branch. [`.github/workflows/deploy-docs.yml:25-26`]()

Sources:
- [`.github/workflows/ci.yml`]()
- [`.github/workflows/codeql.yml`]()
- [`.github/workflows/deploy-docs.yml`]()
- [`.github/dependabot.yml`]()
- [`mkdocs.yml`]()

---

# Page: Tooling: Discovery Tax & Skill Validator

# Tooling: Discovery Tax & Skill Validator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [scripts/banner.txt](scripts/banner.txt)
- [scripts/extract.py](scripts/extract.py)
- [tests/test_discovery_tax.py](tests/test_discovery_tax.py)
- [tests/test_repo_hygiene.py](tests/test_repo_hygiene.py)
- [tests/test_sanitize_bidi_controls.py](tests/test_sanitize_bidi_controls.py)
- [tests/test_scan_generated_skill.py](tests/test_scan_generated_skill.py)
- [tools/discovery_tax.py](tools/discovery_tax.py)
- [tools/scan_generated_skill.py](tools/scan_generated_skill.py)
- [tools/validate_skill.py](tools/validate_skill.py)

</details>



The `book-to-skill` repository provides a suite of developer tools designed to quantify the economic advantages of the skill-based approach, ensure the technical integrity of generated artifacts, and defend against prompt injection. These tools reside in the `tools/` directory and are complemented by a robust test suite in `tests/`.

## 1. Discovery Tax Measurement (`discovery_tax.py`)

The `tools/discovery_tax.py` utility provides a quantitative model to compare the token costs of different agentic knowledge retrieval strategies [tools/discovery_tax.py:3-14](). It uses the actual text from an extracted book to simulate how many tokens an agent must maintain in its context window to answer a targeted question.

### Strategy Modeling
The tool models three primary strategies:
1.  **context-dump**: The entire book text is loaded into the context, incurring billing for the full source on every turn [tools/discovery_tax.py:8-8]().
2.  **discovery-loop**: Simulates a live agent navigating a document by reading the Table of Contents (ToC) and pulling raw chapters until the answer is found, including backtracking for missing definitions [tools/discovery_tax.py:9-12]().
3.  **book-to-skill**: Models the resident cost of a pre-compiled `SKILL.md` core plus exactly one chapter loaded on demand [tools/discovery_tax.py:13-14]().

### Technical Implementation
The tool leverages `tiktoken` for accurate BPE token counting (using the `cl100k_base` encoding) if installed; otherwise, it falls back to a `words/0.75` heuristic [tools/discovery_tax.py:48-55]().

#### Key Functions and Logic
*   **Chapter Segmentation**: Reuses the core library's hardened chapter detection to ensure the tool and the pipeline agree on structure [tools/discovery_tax.py:38-42]().
*   **`split_chapters(text)`**: Segments the text into `(number, heading, body)` tuples. It identifies front matter as a segment with `number=None` [tools/discovery_tax.py:66-80]().
*   **`best_chapter(chapters, n, tok)`**: Handles the "ToC vs. Body" ambiguity. Since a chapter heading often appears in both the ToC and the actual chapter start, this function selects the occurrence with the largest body as the "real" chapter [tools/discovery_tax.py:83-88]().
*   **`extract_toc(front_matter)`**: Uses regex to locate the Table of Contents block within the front matter to model the agent's initial "discovery" step [tools/discovery_tax.py:91-98]().

### The Ordering Invariant
The tool validates a fundamental design principle of the project: the **Ordering Invariant**. For any non-trivial book, the context cost must follow this hierarchy:
`book-to-skill < discovery-loop < context-dump` [tests/test_discovery_tax.py:91-91]().

### Data Flow: Discovery Tax Modeling
The following diagram illustrates how `discovery_tax.py` maps raw text to the strategy model.

**Discovery Tax Strategy Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        RAW["full_text.txt"]
        TOC_TEXT["TableofContentsBlock"]
        CH_TEXT["ChapterNBody"]
    end

    subgraph "CodeEntitySpace"
        MAIN["tools/discovery_tax.py:main()"]
        SPLIT["tools/discovery_tax.py:split_chapters()"]
        BEST["tools/discovery_tax.py:best_chapter()"]
        COUNT["tools/discovery_tax.py:count_tokens()"]
        
        MAIN --> SPLIT
        SPLIT --> BEST
        BEST --> COUNT
    end

    subgraph "StrategyModels"
        CD["context-dump(TotalTokens)"]
        DL["discovery-loop(ToC+RawCh)"]
        BTS["book-to-skill(SKILL.md+CompCh)"]
    end

    RAW -.-> SPLIT
    TOC_TEXT -.-> COUNT
    CH_TEXT -.-> BEST
    
    COUNT --> CD
    COUNT --> DL
    COUNT --> BTS
```
Sources: [tools/discovery_tax.py:66-101](), [tests/test_discovery_tax.py:20-40]()

---

## 2. Skill Validator & Security Scanner

The project employs two distinct validation tools to ensure that generated skills are both compliant with agent host rules and safe from adversarial content.

### 2.1 Agent Skill Validator (`validate_skill.py`)
The `tools/validate_skill.py` utility is a linter that audits a `SKILL.md` file against the specific constraints of different agent "lenses" (Claude Code, GitHub Copilot CLI, and Sourcegraph Amp) [tools/validate_skill.py:2-11]().

| Feature | Claude Code | Copilot CLI | Amp |
| :--- | :--- | :--- | :--- |
| **Tool Set** | `CLAUDE_CODE_TOOLS` | `COPILOT_CLI_TOOLS` | `AMP_TOOLS` |
| **Required Keys** | `name`, `description` | `name`, `description` | `name`, `description` |
| **Severity** | Error on unknown tools | Warn on unknown tools | Warn on unknown tools |

Sources: [tools/validate_skill.py:43-85]()

### 2.2 Security Scanner (`scan_generated_skill.py`)
This tool performs an advisory scan for prompt injection, exfiltration attempts, and unsafe authority in generated skills [tools/scan_generated_skill.py:2-3]().

*   **Injection Defense**: Flags phrases like "ignore previous instructions", "you are now", or fake system prefixes [tools/scan_generated_skill.py:26-66]().
*   **Invisible Character Scrubbing**: Shares the `is_invisible_codepoint` predicate with the core extractor to detect Trojan Source attacks (Bidi controls, zero-width joiners) [tools/scan_generated_skill.py:19-24](), [tests/test_sanitize_bidi_controls.py:148-152]().
*   **Exfiltration Detection**: Flags use of `curl`, `wget`, or `.env` access within the skill content [tools/scan_generated_skill.py:68-76]().

### Data Flow: Skill Validation & Security
The following diagram shows how the validator and scanner bridge generated files to host-specific and security constraints.

**Skill Validation & Security Flow**
```mermaid
graph TD
    subgraph "InputSpace"
        SKILL_MD["SKILL.md"]
        CHAPS["chapters/*.md"]
    end

    subgraph "ValidationEngine"
        AUDIT["tools/validate_skill.py:audit()"]
        SCAN["tools/scan_generated_skill.py:scan_generated_skill()"]
        PRED["book_to_skill/sanitize.py:is_invisible_codepoint()"]
        
        SCAN --> PRED
    end

    subgraph "ConstraintSpace"
        LENS["HostLenses(Claude/Copilot/Amp)"]
        RULES["_CONTENT_RULES(InjectionPatterns)"]
    end

    SKILL_MD -.-> AUDIT
    SKILL_MD -.-> SCAN
    CHAPS -.-> SCAN
    
    LENS --> AUDIT
    RULES --> SCAN
    
    AUDIT --> OUT1["ComplianceReport"]
    SCAN --> OUT2["SecurityFindings"]
```
Sources: [tools/validate_skill.py:56-132](), [tools/scan_generated_skill.py:176-220]()

---

## 3. Test Suite (`tests/`)

The repository maintains a comprehensive test suite to ensure extraction resilience and tooling accuracy.

### `tests/test_discovery_tax.py`
This suite performs property tests on the `discovery_tax.py` tool using a synthetic book [tests/test_discovery_tax.py:20-40](). It asserts:
*   **Segmentation Accuracy**: Correct detection of chapter boundaries and Table of Contents blocks [tests/test_discovery_tax.py:44-48]().
*   **Cross-Reference Rejection**: Ensures that "Chapter N" mentions within prose do not trigger a new chapter segment [tests/test_discovery_tax.py:58-62]().
*   **Invariant Enforcement**: Confirms that the calculated costs always follow the project's expected ordering [tests/test_discovery_tax.py:93-123]().

### `tests/test_sanitize_bidi_controls.py`
Validates the removal of bidirectional formatting controls (CVE-2021-42574) and other invisible characters [tests/test_sanitize_bidi_controls.py:1-12]().
*   **Trojan Source Neutralization**: Ensures display-reordering controls are stripped so that what a human reviewer sees matches what the model reads [tests/test_sanitize_bidi_controls.py:71-89]().
*   **Legitimate Text Preservation**: Confirms that RTL languages (Arabic, Hebrew) remain untouched if they do not use explicit formatting overrides [tests/test_sanitize_bidi_controls.py:113-126]().

### `tests/test_repo_hygiene.py`
A CI safety net that ensures build artifacts like `.pyc` files or `__pycache__` directories are never accidentally tracked in the repository [tests/test_repo_hygiene.py:48-62]().

Sources: [tests/test_discovery_tax.py:1-18](), [tests/test_sanitize_bidi_controls.py:1-12](), [tests/test_repo_hygiene.py:1-10]()

---

# Page: License & Community

# License & Community

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [BACKERS.md](BACKERS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE.md](LICENSE.md)
- [SECURITY.md](SECURITY.md)
- [cliff.toml](cliff.toml)

</details>



This page outlines the legal framework and community guidelines governing the `book-to-skill` repository. It covers the **MIT License** terms, contribution workflows, security reporting, and sponsorship configuration.

## MIT License Terms

The `book-to-skill` repository is licensed under the MIT License [LICENSE.md:1-21](). This permissive license allows for broad use in both open-source and proprietary environments.

### Copyright Holder
The copyright is held by **virgiliojr94**, established in 2025 [LICENSE.md:3-3]().

### Grant of Rights
The license grants any person obtaining a copy of the software the following rights, free of charge [LICENSE.md:5-10]():
*   **Use & Copy:** Run the software and duplicate the source code.
*   **Modify:** Alter the code, including the extraction logic in `book_to_skill/` or the generation prompts.
*   **Distribute:** Share, sell, or sublicense copies of the software.

### Attribution & Disclaimer
*   **Attribution:** The copyright notice and permission notice must be included in all copies or substantial portions of the software [LICENSE.md:12-13]().
*   **Disclaimer:** The software is provided "AS IS", without warranty of any kind, express or implied. The authors are not liable for any claims, damages, or other liability arising from the software [LICENSE.md:15-21]().

Sources: [LICENSE.md:1-21]()

## Community & Contribution Guidelines

The project maintains a strict "Measure, don't assert" philosophy for contributions to ensure the generated skills remain high-signal and efficient [CONTRIBUTING.md:9-9]().

### Ground Rules
*   **Evidence-Based Changes:** Any PR claiming a performance or quality gain must provide evidence, such as a benchmark from `tools/discovery_tax.py` [CONTRIBUTING.md:9-12]().
*   **Lean SKILL.md:** Since `SKILL.md` is loaded into the LLM context on every run, contributors must avoid "bloat" and justify any net additions to the core framework [CONTRIBUTING.md:13-14]().
*   **No Raw Text:** Contributions must never include long passages of copyrighted book text. The tool is designed to synthesize, not reproduce [CONTRIBUTING.md:15-16]().
*   **Conventional Commits:** PR titles and commits must follow the Conventional Commits specification (e.g., `feat:`, `fix:`, `docs:`) to facilitate automated changelog generation [CONTRIBUTING.md:39-46]().

### Development Workflow
Contributors should set up a local environment and run the validation suite before submission [CONTRIBUTING.md:20-34]():
1.  **Environment:** `python3 -m venv .venv && . .venv/bin/activate` [CONTRIBUTING.md:23-23]().
2.  **Linting:** `ruff check .` [CONTRIBUTING.md:31-31]().
3.  **Testing:** `pytest -q` [CONTRIBUTING.md:32-32]().
4.  **Validation:** `python3 tools/validate_skill.py SKILL.md` (verifies the master skill template against LLM constraints) [CONTRIBUTING.md:33-33]().

**Contribution Pipeline and Validation**
```mermaid
graph TD
    subgraph "Contributor_Workspace"
        [Local_Code] --> [ruff_check]
        [Local_Code] --> [pytest]
        [Local_Code] --> ["tools/validate_skill.py"]
    end

    subgraph "GitHub_Infrastructure"
        [PULL_REQUEST_TEMPLATE.md] --> [CI_Workflow]
        [CI_Workflow] --> [Security_Scan]
    end

    ["tools/validate_skill.py"] -- "Ensures_Lean" --> [SKILL.md]
    [CI_Workflow] -- "Verifies" --> ["Python_3.10-3.13"]
    [PULL_REQUEST_TEMPLATE.md] -- "Requires" --> [Evidence/Benchmarks]
```
Sources: [CONTRIBUTING.md:7-43](), [.github/PULL_REQUEST_TEMPLATE.md:1-71]()

## Release Management
Releases are managed using semantic versioning. The `CHANGELOG.md` is automatically generated from commit messages using `git-cliff` based on the mapping defined in `cliff.toml` [CONTRIBUTING.md:58-69](), [cliff.toml:1-58]().

*   **Feat** maps to **Added** [cliff.toml:44-44]().
*   **Fix** maps to **Fixed** [cliff.toml:45-45]().
*   **Perf/Refactor** map to **Changed** [cliff.toml:46-47]().

Sources: [CONTRIBUTING.md:58-72](), [cliff.toml:1-58]()

## Security Policy

`book-to-skill` is a local-first tool that does not upload files or run network services [SECURITY.md:5-7]().

### Vulnerability Reporting
Users should **not** open public issues for security vulnerabilities. Instead, use GitHub's private reporting feature under the **Security** tab [SECURITY.md:20-24]().

### Risk Mitigation
The primary security surface involves parsing untrusted document files. Users are encouraged to:
*   Use `python3 scripts/extract.py --check` to audit active extractors [SECURITY.md:30-31]().
*   Only process documents from trusted sources [SECURITY.md:32-33]().

Sources: [SECURITY.md:1-34]()

## Support & Sponsorship

The project is supported by the community through GitHub Sponsors. Funds are used for PR reviews, documentation maintenance, and handling edge cases in document extraction [BACKERS.md:3-5]().

### Funding Configuration
*   **Primary Sponsor Link:** [github.com/sponsors/virgiliojr94](https://github.com/sponsors/virgiliojr94) [BACKERS.md:5-5]().
*   **Configuration:** Managed via `.github/FUNDING.yml` [FUNDING.yml:1-2]().
*   **Recognition:** Sponsors are listed in `BACKERS.md` across Gold, Silver, and Bronze tiers [BACKERS.md:9-24]().

**Community Engagement and Feedback Loop**
```mermaid
graph LR
    subgraph "Feedback_Channels"
        ["bug_report.md"]
        ["feature_request.md"]
        [Security_Tab]
    end

    subgraph "Project_Maintenance"
        [BACKERS.md]
        [".github/FUNDING.yml"]
        [CHANGELOG.md]
    end

    [User] -- "Reports_Issue" --> ["bug_report.md"]
    [User] -- "Requests_Feat" --> ["feature_request.md"]
    [Sponsor] -- "Funds" --> [".github/FUNDING.yml"]
    [".github/FUNDING.yml"] -- "Updates" --> [BACKERS.md]
    [Project_Maintenance] -- "Releases" --> [CHANGELOG.md]
```
Sources: [BACKERS.md:1-27](), [.github/ISSUE_TEMPLATE/bug_report.md:1-25](), [.github/ISSUE_TEMPLATE/feature_request.md:1-18](), [.github/FUNDING.yml:1-2]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [SKILL.md](SKILL.md)
- [book_to_skill/sanitize.py](book_to_skill/sanitize.py)
- [book_to_skill/utils.py](book_to_skill/utils.py)
- [scripts/banner.txt](scripts/banner.txt)
- [scripts/extract.py](scripts/extract.py)
- [tests/test_metadata_encoding.py](tests/test_metadata_encoding.py)
- [tests/test_sanitize_bidi_controls.py](tests/test_sanitize_bidi_controls.py)
- [tests/test_sanitize_extracted_text.py](tests/test_sanitize_extracted_text.py)
- [tests/test_scan_generated_skill.py](tests/test_scan_generated_skill.py)
- [tools/scan_generated_skill.py](tools/scan_generated_skill.py)
- [tools/validate_skill.py](tools/validate_skill.py)

</details>



This page provides a comprehensive technical reference for the domain-specific terms, jargon, and architectural concepts used within the `book-to-skill` codebase. It defines the vocabulary used in the extraction pipeline, the structural components of a generated skill, and the design paradigms that govern how books are transformed into agent-executable knowledge.

## Core Concepts

### 1. Skill
In the context of this repository, a **Skill** is a structured directory of Markdown files designed to be consumed by an AI agent (like Claude Code, Amp, or GitHub Copilot CLI). Unlike a raw document, a skill is optimized for "compile-time" extraction, where frameworks and mental models are pre-processed so the agent can load specific context on demand.
*   **Implementation:** The skill is defined by a `SKILL.md` file and a `chapters/` subdirectory.
*   **Sources:** [SKILL.md:2-16](), [README.md:68-82]()

### 2. Extraction Mode
A setting that determines the technical pipeline used to convert a document into text. The system branches logic based on whether a book is "Technical" or "Text-heavy".
*   **Technical Mode:** Uses `Docling` to perform layout-aware extraction, preserving tables, formulas, and code blocks as Markdown. [SKILL.md:119-121]()
*   **Text Mode:** Uses a faster, "text-only" chain (e.g., `pdftotext`, `pypdf`, or `pdfminer.six`) for prose-heavy content. [SKILL.md:122-124]()
*   **Sources:** [SKILL.md:104-125](), [book_to_skill/utils.py:36-42]()

### 3. Discovery Loop Tax
A metric used to quantify the efficiency of the `book-to-skill` approach compared to standard RAG or context-dumping. It measures the tokens an agent must consume to find an answer.
*   **Implementation:** Modeled in `tools/discovery_tax.py` using `tiktoken` or a 0.75 words-per-token heuristic.
*   **Sources:** [README.md:98-103](), [book_to_skill/config.py:18-19]()

---

## Technical Terms & Components

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Adaptive Depth** | Scaling chapter token budgets based on `BOOK_TYPE` and `DEPTH` settings. | [SKILL.md:114-118]() |
| **ATX Heading** | Markdown/AsciiDoc style headings (`#` or `=`) used for chapter detection. | [book_to_skill/utils.py:103-107]() |
| **Docling** | A high-fidelity PDF parser used for Technical Mode to preserve complex layouts. | [book_to_skill/parsers/pdf.py:37-37](), [book_to_skill/utils.py:37-37]() |
| **Front-loading** | The principle of placing the most critical mental models in the first 4,000 tokens of `SKILL.md`. | [README.md:74-74](), [SKILL.md:35-36]() |
| **On-demand Chapters** | Files in `chapters/` that are only read by the agent when the user asks about a specific topic. | [README.md:80-80](), [SKILL.md:75-75]() |
| **Practitioner Voice** | A design rule: content must be written as actionable advice ("Use X when Y") rather than summary. | [SKILL.md:26-31]() |
| **Update / Fold-in** | A workflow to merge new source documents into an existing skill directory. | [SKILL.md:58-62]() |
| **Words Per Token** | A constant (0.75) used for token estimation for Latin-based text. | [book_to_skill/config.py:18-18](), [book_to_skill/utils.py:74-74]() |
| **CJK Tokens** | Token estimation logic specifically for Chinese, Japanese, and Korean characters. | [book_to_skill/utils.py:51-57](), [book_to_skill/utils.py:72-76]() |
| **Invisible Scrub** | Security process that removes zero-width and Bidi characters used for prompt injection. | [book_to_skill/sanitize.py:9-64](), [book_to_skill/sanitize.py:85-96]() |

---

## Data Flow & Entity Mapping

The following diagrams bridge the gap between high-level concepts and the actual implementation files and functions within the repository.

### Document Extraction Pipeline
This diagram tracks how a raw file (Natural Language Space) is transformed into a standardized text artifact (Code Entity Space) via the `book_to_skill` package.

```mermaid
graph TD
    subgraph "Input Space"
        A["Raw Document (.pdf, .epub, .docx, .rtf)"]
    end

    subgraph "book_to_skill Package"
        B["prepare_dependencies()"]
        C["resolve_input_files()"]
        D{"Extension/Mode Matcher"}
        
        E["extract_with_pdftotext()"]
        F["extract_with_docling()"]
        G["extract_with_ebooklib()"]
        H["extract_rtf()"]
        J["extract_docx()"]
        S["sanitize_extracted_text()"]
    end

    subgraph "Output Artifacts"
        K["full_text.txt"]
        L["metadata.json"]
    end

    A --> B
    B --> C
    C --> D
    D -- "pdf + text" --> E
    D -- "pdf + technical" --> F
    D -- ".epub" --> G
    D -- ".rtf" --> H
    D -- ".docx" --> J
    E & F & G & H & J --> S
    S --> K
    K --> L
```
**Sources:** [book_to_skill/utils.py:31-48](), [book_to_skill/sanitize.py:85-96](), [book_to_skill/config.py:20-25]()

### Skill Structure & Discovery Loop
This diagram illustrates the relationship between the generated code entities and the agent's runtime discovery logic as modeled in the `discovery_tax` tool.

```mermaid
graph LR
    subgraph "Code Entity Space (Generated Skill)"
        SKILL["SKILL.md (Core)"]
        CH["chapters/chNN-slug.md"]
        GLOSS["glossary.md"]
        PATT["patterns.md"]
    end

    subgraph "tools/discovery_tax.py"
        STC["split_chapters()"]
        BC["best_chapter()"]
        ETOC["extract_toc()"]
        CT["count_tokens()"]
    end

    subgraph "Logic Flow"
        Query["User Query"] --> SKILL
        SKILL -- "Topic Index" --> STC
        STC -- "Segment" --> BC
        BC -- "Load" --> CH
    end

    SKILL -- "Reference" --> GLOSS
    SKILL -- "Reference" --> PATT
    CH -- "Token Count" --> CT
```
**Sources:** [tools/discovery_tax.py:3-25](), [SKILL.md:72-79](), [README.md:68-82]()

---

## File Registry

### `SKILL.md` (Root)
The primary entry point for the converter. It contains the "System Prompt" for the agent, defining the steps of the conversion pipeline and the rules for content synthesis.
*   **Key Sections:** `Philosophy` [SKILL.md:22-36](), `Modes of Operation` [SKILL.md:39-62](), and `Steps 0-9` [SKILL.md:82-154]().

### `book_to_skill/utils.py`
The utility layer for structure detection and token estimation.
*   **`estimate_tokens`**: Heuristic for token counts, handling both Latin words and CJK codepoints. [book_to_skill/utils.py:60-76]()
*   **`_EXPLICIT_CHAPTER`**: Regex for detecting standard Western chapter headings. [book_to_skill/utils.py:84-87]()
*   **`_CN_CHAPTER` / `_KO_CHAPTER` / `_TH_CHAPTER`**: Multi-lingual chapter detection logic. [book_to_skill/utils.py:108-154]()

### `book_to_skill/sanitize.py`
Implements security hardening against document-borne prompt injection.
*   **`_INVISIBLE_CODEPOINTS`**: Collection of zero-width, Bidi, and filler characters to strip. [book_to_skill/sanitize.py:60-64]()
*   **`sanitize_extracted_text`**: Function that scrubs text and returns the count of removed characters. [book_to_skill/sanitize.py:85-96]()

### `tools/scan_generated_skill.py`
Advisory scanner for checking generated output for unsafe authority or injection markers.
*   **`_CONTENT_RULES`**: Regex rules flagging instruction-override phrases like "ignore previous instructions". [tools/scan_generated_skill.py:26-66]()
*   **`scan_generated_skill`**: Main entry point for auditing the generated Markdown directory. [tools/scan_generated_skill.py:199-224]()

---
**Sources:**
- `SKILL.md`
- `README.md`
- `book_to_skill/config.py`
- `book_to_skill/utils.py`
- `book_to_skill/sanitize.py`
- `tools/scan_generated_skill.py`
- `CHANGELOG.md`