<!-- source: DeepWiki mcp.deepwiki.com · repo virgiliojr94/book-to-skill · page 3 Generated Skill Structure · fetched 2026-11-19 -->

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

