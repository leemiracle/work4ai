<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/SkillNet · page 6 Skill Package Format · fetched 2026-11-19 -->

# Skill Package Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skillnet-ai/README.md](skillnet-ai/README.md)
- [skillnet-ai/src/skillnet_ai/prompts.py](skillnet-ai/src/skillnet_ai/prompts.py)
- [skills/skillnet/SKILL.md](skills/skillnet/SKILL.md)

</details>



This page is the authoritative specification for the on-disk layout of a skill package — the unit of knowledge that SkillNet stores, distributes, and evaluates. It covers the required and optional files, the `SKILL.md` schema, naming conventions, and the `## FILE:` block syntax that `SkillCreator` uses to write packages to disk.

For information on how the SDK creates packages from various sources, see page [8.1](#8.1). For how packages are scored after creation, see page [8.2](#8.2). For how relationship edges are extracted across a directory of packages, see page [8.3](#8.3).

---

## Package Directory Structure

A skill package is a single directory. The directory name is the skill's identifier and must be in **kebab-case**.

```
skill-name/
├── SKILL.md          ← required
├── scripts/          ← optional
├── references/       ← optional
└── assets/           ← optional
```

**Directory Structure — Component Map**

```mermaid
graph TD
    PKG["skill-name/\n(kebab-case directory)"]

    PKG --> SKILLMD["SKILL.md\n(required)"]
    PKG --> SCRIPTS["scripts/\n(optional)"]
    PKG --> REFS["references/\n(optional)"]
    PKG --> ASSETS["assets/\n(optional)"]

    SKILLMD --> FM["YAML frontmatter\n--- name: ... description: ... ---"]
    SKILLMD --> BODY["Markdown body\n(instructions)"]

    SCRIPTS --> PY["*.py — Python scripts"]
    SCRIPTS --> SH["*.sh — Bash scripts"]

    REFS --> APIDOC["API docs / schemas"]
    REFS --> MDREF["Markdown reference files"]

    ASSETS --> TMPL["templates"]
    ASSETS --> ICONS["icons / fonts"]
    ASSETS --> EX["example files"]
```

Sources: [skillnet-ai/README.md:261-272](), [skillnet-ai/src/skillnet_ai/prompts.py:72-84]()

---

## `SKILL.md` — The Required File

`SKILL.md` is the single required file in any skill package. It combines a YAML frontmatter block (machine-readable metadata) with a Markdown body (human- and agent-readable instructions).

### YAML Frontmatter

The frontmatter is delimited by `---` fences at the top of the file.

| Field | Required | Type | Description |
|---|---|---|---|
| `name` | **Yes** | string (kebab-case) | Unique identifier for the skill |
| `description` | **Yes** | string | "When-to-use" trigger statement for the agent |
| `metadata` | No | object | Platform-specific metadata (e.g., OpenClaw integration config) |

The `description` field is the primary signal used by agents and the skill relationship analyzer to understand what the skill does. It should be written as a **trigger statement** — describing the conditions under which the skill should be activated, not just what it does.

Example from the live SkillNet skill:

```yaml
---
name: skillnet
description: |
  Search, download, create, evaluate, and analyze reusable agent skills via SkillNet.
  Use when: (1) Before any multi-step task — search SkillNet for existing skills first...
---
```

The optional `metadata` field supports a nested `openclaw` object for OpenClaw agent integration (install commands, required binaries, `primaryEnv`). See [skills/skillnet/SKILL.md:13-38]() for a complete example.

Sources: [skills/skillnet/SKILL.md:1-39](), [skillnet-ai/src/skillnet_ai/prompts.py:107-117]()

### Markdown Body

The Markdown body follows the frontmatter and contains the skill's instructions. The prompt templates used by `SkillCreator` recommend these sections, which serve as a guide for both human authors and the LLM generator:

| Section | Required by generator | Purpose |
|---|---|---|
| Overview / When to Use | Yes | Clarifies activation conditions |
| Prerequisites | Recommended | Libraries, env vars, permissions |
| Installation / Setup | Yes (GitHub mode) | Exact install commands |
| Core Features | Yes (GitHub mode) | Capabilities list |
| Usage Examples | Yes (GitHub mode) | Code extracted from source |
| Key APIs / Models | Yes (GitHub mode) | Specific function signatures |
| Common Patterns | Optional | Best practices |
| Troubleshooting | Optional | Common failure modes |

The exact sections vary by creation mode (trajectory, github, office, prompt) but `name`, `description`, and actionable instructions are always expected.

Sources: [skillnet-ai/src/skillnet_ai/prompts.py:419-465](), [skillnet-ai/src/skillnet_ai/prompts.py:793-812]()

---

## Optional Directories

**Design principle:** `SKILL.md` should be kept lean. Heavy content is offloaded into the optional directories.

### `scripts/`

Contains executable Python or Bash scripts. These implement deterministic, repeatable logic that would otherwise be error-prone if expressed as text instructions.

- Files: `.py` or `.sh`
- Scripts must be self-contained (no references to external activation scripts like `conda activate`)
- Should include proper imports, docstrings, and error handling
- `SkillEvaluator`'s `ScriptRunner` sub-system discovers files here, builds usage commands from docstrings, and optionally executes them with a timeout

### `references/`

Contains static documentation intended to be loaded into agent context on demand.

- API specifications, schemas, markdown reference files
- `SkillEvaluator`'s `SkillLoader` reads up to 10 reference files, capped at 4K characters each, when building the evaluation prompt

### `assets/`

Contains files used as output material — templates, icons, fonts, example data files. These are not loaded into context automatically.

Sources: [skillnet-ai/src/skillnet_ai/prompts.py:82-84](), [skillnet-ai/README.md:265-271]()

---

## Naming Conventions

| Element | Convention | Example |
|---|---|---|
| Skill directory name | kebab-case | `pdf-processor` |
| `name` field in YAML | kebab-case, matches directory | `pdf-processor` |
| Script files | descriptive, snake_case | `extract_text.py` |
| Reference files | descriptive, kebab-case | `api-reference.md` |
| Asset files | as appropriate | `report-template.docx` |

The kebab-case requirement for the directory name and `name` field is enforced by the LLM prompts in `SkillCreator`. See [skillnet-ai/src/skillnet_ai/prompts.py:32-34]() and [skillnet-ai/src/skillnet_ai/prompts.py:626-630]().

---

## The `## FILE:` Block Syntax

`SkillCreator._save_skill_files()` parses LLM output to write packages to disk. The LLM is instructed to emit every file in this format:

```
## FILE: <directory_name>/<path_to_file>
```<language_tag>
<file_content_here>
```
```

**`## FILE:` Block — Parsing Flow**

```mermaid
flowchart LR
    LLM["LLM response text"]
    PARSE["_save_skill_files()\ncreator.py\nparse ## FILE: blocks"]
    SKILLMD2["skill-name/SKILL.md"]
    SCRIPT["skill-name/scripts/run.py"]
    REF["skill-name/references/api.md"]
    ASSET["skill-name/assets/template.txt"]

    LLM --> PARSE
    PARSE -->|"## FILE: skill-name/SKILL.md"| SKILLMD2
    PARSE -->|"## FILE: skill-name/scripts/run.py"| SCRIPT
    PARSE -->|"## FILE: skill-name/references/api.md"| REF
    PARSE -->|"## FILE: skill-name/assets/template.txt"| ASSET
```

The directory name in the path must be the actual kebab-case skill name, not a placeholder. All four `SkillCreator` creation modes (`create_from_trajectory`, `create_from_github`, `create_from_office`, `create_from_prompt`) use this same output format and the same `_save_skill_files()` parser.

Sources: [skillnet-ai/src/skillnet_ai/prompts.py:96-131](), [skillnet-ai/src/skillnet_ai/prompts.py:617-650]()

---

## How SDK Components Read a Package

Different SDK components read different parts of the package. Understanding which component reads what helps authors prioritize content.

**Package Consumption by SDK Component**

```mermaid
graph LR
    subgraph "Skill Package"
        SKILLMD3["SKILL.md"]
        SCRIPTS2["scripts/"]
        REFS2["references/"]
    end

    subgraph "skillnet_ai (src/)"
        LOADER["SkillLoader\n(evaluator.py)\nloads SKILL.md,\nscripts sample,\nreference files"]
        RUNNER["ScriptRunner\n(evaluator.py)\ndiscovers scripts/\nexecutes with timeout"]
        ANALYZER["SkillRelationshipAnalyzer\n(analyzer.py)\nreads name + description\nfrom SKILL.md only"]
        DOWNLOADER["SkillDownloader\n(downloader.py)\nwrites all files to disk"]
    end

    SKILLMD3 -->|"full content"| LOADER
    SKILLMD3 -->|"name + description"| ANALYZER
    SCRIPTS2 -->|"up to 5 scripts\n1.2K chars each"| LOADER
    SCRIPTS2 -->|"discover + execute"| RUNNER
    REFS2 -->|"up to 10 files\n4K chars each"| LOADER
    DOWNLOADER -->|"fetches from GitHub\nwrites to disk"| SKILLMD3
    DOWNLOADER -->|"fetches from GitHub\nwrites to disk"| SCRIPTS2
    DOWNLOADER -->|"fetches from GitHub\nwrites to disk"| REFS2
```

Key size limits enforced by `SkillLoader` and `SkillEvaluator`:

| Content | Limit |
|---|---|
| `SKILL.md` sent to evaluator | ≤ 12K characters |
| Scripts loaded for evaluation | ≤ 5 files × 1.2K chars each |
| Reference files loaded for evaluation | ≤ 10 files × 4K chars each |
| `description` used by analyzer | name + short summary only |

Sources: [skills/skillnet/SKILL.md:458-465](), [skillnet-ai/src/skillnet_ai/prompts.py:134-155]()

---

## Worked Example: Minimal Valid Package

The smallest valid skill package that passes evaluation:

```
pdf-processor/
└── SKILL.md
```

`SKILL.md` content:

```yaml
---
name: pdf-processor
description: When a user asks to extract text or summarize a PDF document. Provides step-by-step guidance on loading, chunking, and summarizing PDF content using pdfplumber.
---

# PDF Processor

## Prerequisites
- Python 3.9+
- `pip install pdfplumber`

## Instructions
1. Load the PDF using `pdfplumber.open(path)`.
2. Iterate over pages and extract text with `page.extract_text()`.
3. Chunk the extracted text into segments of ~500 words.
4. Summarize each chunk, then combine summaries.

## Notes
- Supports text-based PDFs only; scanned PDFs require OCR preprocessing.
```

A package with this structure would score well on Safety, Completeness (assuming complete steps), and Executability (instruction-only skill — no scripts required). Adding a `scripts/extract.py` with runnable code and a `references/pdfplumber-api.md` would improve Completeness and Executability scores further.

Sources: [skillnet-ai/src/skillnet_ai/prompts.py:105-131](), [skillnet-ai/src/skillnet_ai/prompts.py:270-288]()

---

