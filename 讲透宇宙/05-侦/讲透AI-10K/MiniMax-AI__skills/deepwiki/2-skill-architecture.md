<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/skills · page 2 Skill Architecture · fetched 2026-11-19 -->

# Skill Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/pr-review/SKILL.md](.claude/skills/pr-review/SKILL.md)
- [.claude/skills/pr-review/references/quality-guidelines.md](.claude/skills/pr-review/references/quality-guidelines.md)
- [.claude/skills/pr-review/references/structure-rules.md](.claude/skills/pr-review/references/structure-rules.md)
- [.claude/skills/pr-review/scripts/validate_skills.py](.claude/skills/pr-review/scripts/validate_skills.py)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [README_zh.md](README_zh.md)

</details>



This page provides a high-level overview of how individual skills within the `minimax-skills` repository are structured, discovered, and invoked by AI agents. The architecture relies on a standardized directory layout and a manifest-driven discovery mechanism to ensure consistent behavior across different development domains.

## Skill Structure and Directory Layout

Every skill in the repository follows a strict directory convention. This modularity allows AI agents to load only the context necessary for a specific task. A standard skill directory typically contains the following components:

*   **`SKILL.md`**: The mandatory entry point and instruction set for the AI agent [CONTRIBUTING.md:43-43]().
*   **`references/`**: Optional detailed reference documents, often split to manage context window limits [CONTRIBUTING.md:44-45]().
*   **`scripts/`**: Optional executable utilities (Python, Node.js, etc.) that perform the heavy lifting, such as API calls or file transformations [CONTRIBUTING.md:46-47]().
*   **`requirements.txt`**: Required if a `scripts/` directory exists to define dependencies [CONTRIBUTING.md:48-48]().

### Discovery Gate: SKILL.md

The `SKILL.md` file serves as the "discovery gate." Agents identify a valid skill by scanning the configured skills path for this file and parsing its YAML frontmatter [CONTRIBUTING.md:54-70]().

**Natural Language to Code Entity Mapping**

The following diagram illustrates how the system bridges user intent to specific code entities within the repository structure.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["User Intent: 'Create a Funko-style GIF'"]
    end

    subgraph "Discovery & Logic Gate"
        SKILL_MD["SKILL.md [YAML Frontmatter]"]
        Trigger["description: '...trigger: GIF, .gif...'"]
    end

    subgraph "Code Entity Space"
        Dir["skills/gif-sticker-maker/"]
        Script["scripts/minimax_video.py"]
        Ref["references/prompt-templates.md"]
    end

    UserIntent --> Trigger
    Trigger --> SKILL_MD
    SKILL_MD -- "Loads" --> Dir
    Dir --> Script
    Dir --> Ref
```

**Sources:** [CONTRIBUTING.md:41-49](), [CONTRIBUTING.md:54-70](), [.claude/skills/pr-review/references/quality-guidelines.md:13-22]()

## Manifest and Validation

The `SKILL.md` file must contain a YAML frontmatter block. This metadata is critical for the agent's routing logic.

| Field | Requirement | Purpose |
| :--- | :--- | :--- |
| `name` | Mandatory | Must match the directory name exactly [CONTRIBUTING.md:58-58](). |
| `description` | Mandatory | Defines the "trigger conditions" used by the agent to activate the skill [CONTRIBUTING.md:59-62](). |
| `metadata` | Recommended | Includes `version`, `category`, and `sources` [CONTRIBUTING.md:64-69](). |

To maintain architectural integrity, the repository uses `validate_skills.py` to enforce these rules, checking for directory naming, frontmatter presence, and the absence of hardcoded secrets [scripts/validate_skills.py:113-161]().

**Sources:** [CONTRIBUTING.md:54-78](), [.claude/skills/pr-review/scripts/validate_skills.py:113-161]()

## Skill Invocation Architecture

The transition from a high-level request to technical implementation is governed by the specialized instructions within each skill's manifest.

```mermaid
graph TD
    User["User Prompt"] --> Agent["AI Agent (Claude Code/Cursor/OpenCode)"]
    Agent --> Registry["Skill Registry (~/.config/opencode/skills/*)"]
    Registry --> Match{"Match SKILL.md description?"}
    
    Match -- "frontend-dev" --> FE["skills/frontend-dev/SKILL.md"]
    Match -- "vision-analysis" --> VS["skills/vision-analysis/SKILL.md"]
    Match -- "minimax-music-gen" --> MG["skills/minimax-music-gen/SKILL.md"]
    
    FE --> FE_Code["React/Next.js Workflow"]
    VS --> VS_Tool["minimax-coding-plan-mcp"]
    MG --> MG_Script["minimax_music.py"]
```

**Sources:** [README.md:11-29](), [CONTRIBUTING.md:72-76](), [.claude/skills/pr-review/references/quality-guidelines.md:13-22]()

## Skill Categories

The repository organizes skills into several specialized categories, each with its own technical stack and workflow.

### Application Development
These skills focus on building user-facing applications across web and mobile platforms.
*   **Frontend Development**: Focuses on React, Next.js, and Tailwind CSS, integrated with MiniMax media APIs. For details, see [Frontend Development Skill](#2.1).
*   **Full-Stack Development**: Manages the bridge between frontend and backend, focusing on REST APIs and auth. For details, see [Full-Stack Development Skill](#2.2).
*   **Mobile Development**: Covers Android (Kotlin), iOS (Swift), Flutter, and React Native. For details, see [Mobile Development Skills](#2.3).

### Creative & Multimedia
These skills leverage specialized rendering engines or MiniMax generative APIs.
*   **Shader Development**: Provides a library of GLSL techniques for visual effects. For details, see [Shader Development Skill](#2.4).
*   **GIF Sticker Maker**: Specialized workflow for generating animated stickers. For details, see [GIF Sticker Maker Skill](#2.5).
*   **Vision Analysis**: Uses MiniMax VL API for image extraction and UI review. For details, see [Vision Analysis Skill](#2.6).

### Document Processing
These skills handle the creation and manipulation of professional document formats via code-driven pipelines.
*   **PDF/Word/Excel/PPTX**: Specialized pipelines (e.g., `minimax-pdf`, `minimax-xlsx`) for generating and editing Office documents. For details, see [Document Processing Skills](#3).

**Sources:** [README.md:11-29](), [README_zh.md:11-29]()

---

