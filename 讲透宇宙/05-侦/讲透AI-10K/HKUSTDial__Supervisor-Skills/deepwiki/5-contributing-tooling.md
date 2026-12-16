<!-- source: DeepWiki mcp.deepwiki.com · repo HKUSTDial/Supervisor-Skills · page 5 Contributing & Tooling · fetched 2026-11-19 -->

# Contributing & Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This section provides the necessary guidelines and technical requirements for contributing to the **Supervisor-Skills** repository. To maintain high quality and consistency across the machine-executable plugin layer, the project enforces strict structural rules via a custom linter and CI pipeline.

## Authoring a New Skill

The repository follows a "Dual-Track Architecture" where the theoretical foundation lives in the `handbook/` and the executable logic lives in `plugins/phd-research/skills/` [CHANGELOG.md:57-58](). Adding a new skill requires a specific directory structure and adherence to naming conventions.

Each skill must reside in its own directory under `plugins/phd-research/skills/<name>/` and include:
*   **SKILL.md**: The primary entry point containing the system prompt and YAML frontmatter [CONTRIBUTING.md:15-17]().
*   **references/**: A subdirectory for detailed knowledge files that the skill can reference [CONTRIBUTING.md:18-18]().
*   **Optional Components**: Helper scripts or assets for templates [CONTRIBUTING.md:19-19]().

For details on the specific formatting of these files, see [SKILL.md Authoring Conventions](#5.1).

**Sources:** [CONTRIBUTING.md:5-20](), [CHANGELOG.md:57-61]()

---

## Hard Rules & Validation

The project uses a structural linter, `scripts/lint_skills.py`, to enforce "Hard Rules" on every Pull Request [CONTRIBUTING.md:21-30](). These rules ensure that skills remain lightweight, English-centric (for the plugin layer), and free from specific AI-assistant attributions.

### Key Constraints
| Category | Rule |
| :--- | :--- |
| **Length** | `SKILL.md` body must be under 500 lines [CONTRIBUTING.md:23-23](). |
| **Language** | No Chinese characters (CJK) allowed in `SKILL.md` [CONTRIBUTING.md:26-26](). |
| **Character Set** | No em-dashes (`U+2014`); use commas or periods instead [CONTRIBUTING.md:25-25](). |
| **Attribution** | Commits and files must not contain "Claude" or Anthropic-related attribution strings [CONTRIBUTING.md:29-29](). |
| **References** | No nested references (e.g., a reference file cannot point to another reference file) [CONTRIBUTING.md:28-28](). |

For a deep dive into the validation logic and CI integration, see [Linter & CI Pipeline](#5.2).

**Sources:** [CONTRIBUTING.md:21-30](), [scripts/lint_skills.py:1-150]()

---

## Developer Workflow

Contributors are expected to follow a standard workflow to ensure their changes pass the automated checks before submission.

### Development Lifecycle
1.  **Discussion**: Open an issue to confirm the skill fills a gap not covered by the seven anchor skills [CONTRIBUTING.md:7-9]().
2.  **Implementation**: Create the skill directory and files according to the [SKILL.md Authoring Conventions](#5.1).
3.  **Local Linting**: Run the linter locally using `python scripts/lint_skills.py` [CONTRIBUTING.md:33-35]().
4.  **Commit**: Use Conventional Commits (e.g., `feat(skill): <name>`) and ensure no prohibited attribution strings are present [CONTRIBUTING.md:49-58]().

### Tooling Architecture
The following diagram illustrates how the tooling bridges the gap between natural language content and the enforced code structure.

**Figure 1: Contribution Validation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Contributor writes SKILL.md"]
        B["Contributor writes references/*.md"]
    end

    subgraph "Code Entity Space"
        C["scripts/lint_skills.py"]
        D[".github/workflows/lint.yml"]
        E["YAML Frontmatter Parser"]
        F["Regex: CJK/Em-Dash Scanner"]
    end

    A --> C
    B --> C
    C --> E
    C --> F
    E -- "Validates" --> G["Description Word Count"]
    F -- "Enforces" --> H["No Chinese Characters"]
    C -- "Triggers on PR" --> D
end
```

**Sources:** [CONTRIBUTING.md:31-38](), [CONTRIBUTING.md:49-59](), [scripts/lint_skills.py:1-50]()

---

## Relationship Between Handbook and Skills

While the `handbook/` (and its English mirror in `docs/en/handbook/`) contains the canonical curriculum, the skills are decoupled from the handbook's internal structure [CHANGELOG.md:29-35](). 

If a contribution modifies the curriculum, the two trees (Chinese `handbook/` and English `docs/en/handbook/`) must be kept symmetric [CONTRIBUTING.md:39-42](). However, for most contributors, the focus will be on the `plugins/` directory.

**Figure 2: Content Symmetry Mapping**
```mermaid
graph LR
    subgraph "Canonical Curriculum (Source)"
        ZH["handbook/ (Chinese)"]
    end

    subgraph "Documentation Mirror"
        EN["docs/en/handbook/ (English)"]
    end

    subgraph "Executable Layer"
        SK["plugins/phd-research/skills/"]
    end

    ZH -- "Faithful Mirror" --> EN
    ZH -- "Conceptual Basis" --> SK
    SK -- "Hard Rules Enforced by" --> L["scripts/lint_skills.py"]
```

**Sources:** [CONTRIBUTING.md:39-42](), [CHANGELOG.md:57-61](), [CHANGELOG.md:75-78]()

---

## Child Pages
*   [SKILL.md Authoring Conventions](#5.1) — Detailed specification for writing a `SKILL.md` file.
*   [Linter & CI Pipeline](#5.2) — Explains the validation logic and GitHub Actions integration.

---

