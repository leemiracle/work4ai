<!-- source: DeepWiki mcp.deepwiki.com · repo Donchitos/Claude-Code-Game-Studios · page 8 CCGS Skill Testing Framework · fetched 2026-11-12 -->

# CCGS Skill Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CCGS Skill Testing Framework/CLAUDE.md](CCGS Skill Testing Framework/CLAUDE.md)
- [CCGS Skill Testing Framework/README.md](CCGS Skill Testing Framework/README.md)
- [CCGS Skill Testing Framework/catalog.yaml](CCGS Skill Testing Framework/catalog.yaml)
- [CCGS Skill Testing Framework/quality-rubric.md](CCGS Skill Testing Framework/quality-rubric.md)

</details>



The **CCGS Skill Testing Framework** is a self-contained quality assurance infrastructure located in the `CCGS Skill Testing Framework/` directory. Its primary purpose is to validate the behavior, structural compliance, and categorical quality of the 72 skills and 49 agents that make up the Claude Code Game Studios system. 

Crucially, this framework is designed to test the **tools themselves**, not the game code being authored by the user. It is entirely optional and can be deleted without affecting the core functionality of the studio.

### Core Components

The framework consists of a master registry, behavioral specifications (specs), and a quality rubric.

*   **`catalog.yaml`**: The authoritative registry tracking the test status and metadata for every skill and agent [CCGS Skill Testing Framework/catalog.yaml:1-26236]().
*   **`quality-rubric.md`**: Defines category-specific PASS/FAIL metrics (e.g., `gate`, `review`, `authoring`) used to evaluate if a skill's instructions meet studio standards [CCGS Skill Testing Framework/quality-rubric.md:1-115]().
*   **Behavioral Specs**: Markdown files located in `skills/` and `agents/` that define expected outcomes for specific test cases [CCGS Skill Testing Framework/README.md:21-41]().

### Framework Structure and Code Entities

The following diagram illustrates how the testing infrastructure maps to the files and directories within the framework.

**Testing Framework Entity Map**
```mermaid
graph TD
    subgraph "Natural Language Space (Specs & Rubrics)"
        A["quality-rubric.md"] -- "Defines Metrics for" --> B["Skill Categories"]
        C["templates/skill-test-spec.md"] -- "Template for" --> D["skills/[category]/[name].md"]
        E["templates/agent-test-spec.md"] -- "Template for" --> F["agents/[tier]/[name].md"]
    end

    subgraph "Code Entity Space (Registry & Results)"
        G["catalog.yaml"] -- "Tracks" --> D
        G -- "Tracks" --> F
        H["/skill-test spec"] -- "Writes to" --> I["results/"]
        H -- "Updates" --> G
        J["/skill-improve"] -- "Refines" --> K[".claude/skills/"]
    end

    B -->|"gate, review, authoring, etc."| D
```
Sources: [CCGS Skill Testing Framework/README.md:14-47](), [CCGS Skill Testing Framework/CLAUDE.md:8-16]()

---

## Skill and Agent Behavioral Specs
The behavioral spec system provides a formal way to verify that an agent or skill follows the **Collaborative Protocol** and produces the expected technical output. Each spec includes 5 test cases and specific protocol compliance assertions. The `catalog.yaml` file serves as the "Source of Truth" for where these specs reside and their last known pass/fail state.

For details, see [Skill and Agent Behavioral Specs](#8.1).

**Sources:** [CCGS Skill Testing Framework/CLAUDE.md:18-27](), [CCGS Skill Testing Framework/catalog.yaml:3-15]()

---

## Running Tests and Improving Skills
The framework is operated via two primary slash commands: `/skill-test` and `/skill-improve`. These commands allow for different levels of validation:
*   **Static**: Checks for structural compliance (7 specific checks).
*   **Spec**: Evaluates a skill or agent against its specific behavioral Markdown file.
*   **Category**: Uses the `quality-rubric.md` to ensure the skill adheres to its categorical requirements (e.g., ensuring a `gate` skill does not auto-advance without confirmation).
*   **Audit**: Provides a high-level overview of total test coverage across the entire studio.

The `/skill-improve` command automates a "Test → Diagnose → Propose Fix → Retest" loop to iteratively fix failing skills.

For details, see [Running Tests and Improving Skills](#8.2).

**Sources:** [CCGS Skill Testing Framework/README.md:51-86](), [CCGS Skill Testing Framework/quality-rubric.md:14-28]()

---

## Integration and Portability
The testing framework is designed to be non-intrusive. While the core `.claude/` directory contains the logic for `/skill-test`, it does not depend on the presence of the `CCGS Skill Testing Framework/` folder to function.

| Feature | Behavior if Folder is Present | Behavior if Folder is Deleted |
| :--- | :--- | :--- |
| **`/skill-test`** | Executes tests against catalog and specs. | Reports missing `catalog.yaml`; offers to initialize. |
| **`/skill-improve`** | Uses specs to validate fixes. | Functions in a limited "static-only" mode. |
| **Studio Performance** | No impact (self-contained). | No impact. |

**Testing Workflow and Tool Association**
```mermaid
graph LR
    subgraph "User Commands"
        U1["/skill-test static"]
        U2["/skill-test spec"]
        U3["/skill-test category"]
        U4["/skill-improve"]
    end

    subgraph "Framework Logic"
        L1["Structural Validation"]
        L2["Behavioral Assertion"]
        L3["Rubric Compliance"]
        L4["Iterative Repair"]
    end

    U1 --> L1
    U2 --> L2
    U3 --> L3
    U4 --> L4

    L2 -->|"Reads"| S1["skills/*.md"]
    L3 -->|"Reads"| R1["quality-rubric.md"]
    L4 -->|"Modifies"| C1[".claude/skills/"]
```
Sources: [CCGS Skill Testing Framework/README.md:140-150](), [CCGS Skill Testing Framework/CLAUDE.md:89-94]()

---

