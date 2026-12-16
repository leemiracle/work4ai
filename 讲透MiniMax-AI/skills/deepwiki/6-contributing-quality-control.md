<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/skills · page 6 Contributing & Quality Control · fetched 2026-12-14 -->

# Contributing & Quality Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/pr-review/SKILL.md](.claude/skills/pr-review/SKILL.md)
- [.claude/skills/pr-review/references/quality-guidelines.md](.claude/skills/pr-review/references/quality-guidelines.md)
- [.claude/skills/pr-review/references/structure-rules.md](.claude/skills/pr-review/references/structure-rules.md)
- [.claude/skills/pr-review/scripts/validate_skills.py](.claude/skills/pr-review/scripts/validate_skills.py)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)

</details>



This section outlines the standards and procedures for contributing to the MiniMax Skills repository. To maintain a high-quality ecosystem of AI-ready tools, all submissions must undergo a two-tier validation process: automated structural checks and manual content review.

## Contribution Workflow

The repository follows a standard open-source contribution model. Contributors are expected to use **Conventional Commits** for pull request titles (e.g., `feat(<skill-name>): ...` or `fix(<skill-name>): ...`) and ensure each PR has a singular purpose: adding one skill, fixing one bug, or improving one existing feature [`CONTRIBUTING.md:7-28`]().

### Two-Tier Validation Pipeline

The review process is split into "Hard Rules" (enforced by scripts) and "Soft Guidelines" (enforced by maintainers).

| Phase | Type | Tool/Process | Focus |
| :--- | :--- | :--- | :--- |
| **Phase 1** | Automated | `validate_skills.py` | Directory structure, YAML integrity, Secret scanning |
| **Phase 2** | Manual | `pr-review` skill | Scope overlap, file size, trigger quality, README sync |

**Sources:** [`.claude/skills/pr-review/SKILL.md:18-49`](), [`CONTRIBUTING.md:132-146`]()

---

## Skill Structure Requirements

Every skill must follow a mandatory directory layout to be recognized by the validation scripts and AI agents. The core of every skill is the `SKILL.md` file, which contains the YAML frontmatter used for skill discovery.

### Mandatory Layout
- **`skills/<skill-name>/`**: Root directory in lowercase `kebab-case` [`CONTRIBUTING.md:51-51`]().
- **`SKILL.md`**: The entry point containing the skill manifest [`CONTRIBUTING.md:43-43`]().
- **`scripts/`**: Optional helper scripts. If this exists, a `requirements.txt` is mandatory [`CONTRIBUTING.md:46-49`]().

For a detailed breakdown of mandatory fields, kebab-case naming, and file size limits, see **[Skill Structure Requirements](#6.1)**.

**Sources:** [`CONTRIBUTING.md:39-51`](), [`.claude/skills/pr-review/references/structure-rules.md:5-21`]()

---

## Automated Validation

The repository includes a Python-based validation tool, `validate_skills.py`, which requires no external dependencies [`.claude/skills/pr-review/scripts/validate_skills.py:4-4`](). This script is the primary gatekeeper for PR acceptance.

### Key Validation Functions
- **Secret Scanning**: The `scan_secrets()` function checks for high-confidence patterns like OpenAI keys (`sk-`), AWS keys (`AKIA`), and Bearer tokens [`.claude/skills/pr-review/scripts/validate_skills.py:76-80`]().
- **Integrity Checks**: The `validate_skill()` function ensures the `name` field in the YAML frontmatter matches the directory name and that a non-empty `description` is provided [`.claude/skills/pr-review/scripts/validate_skills.py:134-143`]().

For details on CLI usage, exit codes, and regex patterns, see **[Automated Validation (validate_skills.py)](#6.2)**.

**Sources:** [`.claude/skills/pr-review/scripts/validate_skills.py:1-161`](), [`.claude/skills/pr-review/references/structure-rules.md:40-49`]()

---

## Quality Guidelines (Soft Review)

Beyond automated checks, maintainers review submissions against qualitative standards to ensure skills are useful and context-efficient.

### Core Guidelines
1.  **Scope & Overlap**: New skills should not duplicate existing functionality. If a skill's capability is a subset of an existing one, it should be merged into the existing skill [`CONTRIBUTING.md:101-106`]().
2.  **Trigger Quality**: The `description` must include clear trigger conditions so agents know exactly when to activate the skill [`.claude/skills/pr-review/references/quality-guidelines.md:13-22`]().
3.  **Context Window Efficiency**: Individual `.md` files should be concise (ideally < 500 lines). Large datasets should be linked externally rather than inlined [`.claude/skills/pr-review/references/quality-guidelines.md:24-32`]().
4.  **Credential Safety**: Beyond automated scanning, reviewers check for hardcoded API keys assigned to variables or passed as plain strings in code [`.claude/skills/pr-review/references/quality-guidelines.md:33-40`]().

### Quality Control Workflow
The following diagram illustrates how the `pr-review` skill orchestrates the validation of a new submission.

**PR Review Workflow Logic**
```mermaid
graph TD
    "Start_PR_Review" --> "Run_validate_skills.py"
    "Run_validate_skills.py" -- "ERROR_Detected" --> "Block_Merge"
    "Run_validate_skills.py" -- "Exit_Code_0" --> "Manual_Content_Review"
    
    subgraph "Phase 2: Soft Guidelines"
        "Manual_Content_Review" --> "Check_Scope_Overlap"
        "Check_Scope_Overlap" --> "Check_File_Sizes"
        "Check_File_Sizes" --> "Check_Trigger_Descriptions"
        "Check_Trigger_Descriptions" --> "Verify_README_Sync"
    end
    
    "Verify_README_Sync" --> "Approve_PR"
    "Block_Merge" --> "Request_Changes"
```
**Sources:** [`.claude/skills/pr-review/SKILL.md:16-51`](), [`.claude/skills/pr-review/references/quality-guidelines.md:1-60`]()

---

## Technical Validation Mapping

This diagram bridges the natural language requirements to the specific code entities in the validation suite.

**Validation Logic to Code Mapping**
```mermaid
graph LR
    subgraph "Requirement_Space"
        "No_Secrets"
        "Matching_Names"
        "YAML_Integrity"
        "Structure_Check"
    end

    subgraph "Code_Entity_Space"
        "scan_secrets"["scan_secrets()"]
        "validate_skill"["validate_skill()"]
        "extract_frontmatter"["extract_frontmatter()"]
        "find_skill_dirs"["find_skill_dirs()"]
    end

    "No_Secrets" --> "scan_secrets"
    "Matching_Names" --> "validate_skill"
    "YAML_Integrity" --> "extract_frontmatter"
    "Structure_Check" --> "find_skill_dirs"

    "scan_secrets" -.-> "SECRET_PATTERNS"
    "validate_skill" -.-> "parse_frontmatter_fields"
```
**Sources:** [`.claude/skills/pr-review/scripts/validate_skills.py:22-161`]()

---

