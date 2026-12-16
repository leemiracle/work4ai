<!-- source: DeepWiki mcp.deepwiki.com · repo virgiliojr94/book-to-skill · page 4 Design Principles & Philosophy · fetched 2026-11-19 -->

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

