<!-- source: DeepWiki mcp.deepwiki.com · repo agentskills/agentskills · page 4 Skill Creation Guide · fetched 2026-11-13 -->

# Skill Creation Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/client-implementation/adding-skills-support.mdx](docs/client-implementation/adding-skills-support.mdx)
- [docs/clients.mdx](docs/clients.mdx)
- [docs/docs.json](docs/docs.json)
- [docs/skill-creation/best-practices.mdx](docs/skill-creation/best-practices.mdx)
- [docs/skill-creation/evaluating-skills.mdx](docs/skill-creation/evaluating-skills.mdx)
- [docs/skill-creation/optimizing-descriptions.mdx](docs/skill-creation/optimizing-descriptions.mdx)
- [docs/skill-creation/quickstart.mdx](docs/skill-creation/quickstart.mdx)
- [docs/skill-creation/using-scripts.mdx](docs/skill-creation/using-scripts.mdx)
- [docs/snippets/ClientShowcase.jsx](docs/snippets/ClientShowcase.jsx)
- [docs/specification.mdx](docs/specification.mdx)

</details>



The **Skill Creation Guide** provides a comprehensive framework for developing, optimizing, and validating Agent Skills. This workflow ensures that skills are not only technically functional but also highly discoverable and reliable for AI agents.

## Workflow Overview

The skill creation process follows a lifecycle from initial scoping to automated evaluation. The repository provides a set of conventions and tools to support this journey.

### 1. Definition and Discovery
Skills are defined as a directory containing a `SKILL.md` file [docs/specification.mdx:8-12](). This file uses YAML frontmatter to define metadata like `name` and `description` [docs/specification.mdx:23-32](), which agents use for **Discovery** at session startup to determine relevance without loading full instructions [docs/skill-creation/quickstart.mdx:65-65]().

### 2. Implementation
The Markdown body of the `SKILL.md` provides the instructions the agent follows once a skill is activated [docs/specification.mdx:176-178](). Complex logic can be offloaded to executable scripts within a `scripts/` directory [docs/specification.mdx:189-191]().

### 3. Iteration and Optimization
Authors refine skills by optimizing descriptions to improve trigger reliability [docs/skill-creation/optimizing-descriptions.mdx:7-15]() and applying best practices such as **Progressive Disclosure** to manage context window limits [docs/specification.mdx:214-222]().

### 4. Evaluation
High-quality skills are verified using an evaluation framework defined in `evals/evals.json` [docs/skill-creation/evaluating-skills.mdx:17-19](), which supports assertion-based grading and baseline comparisons [docs/skill-creation/evaluating-skills.mdx:48-50]().

---

## Skill Architecture: From Intent to Execution

The following diagrams illustrate how natural language user intent is mapped to code entities and filesystem structures during the skill lifecycle.

### Discovery and Activation Flow
```mermaid
graph TD
    UserIntent["'Roll a d20' (Natural Language)"] --> AgentScanner["Agent Discovery Logic"]
    
    subgraph "Code Entity Space: .agents/skills/"
        SkillDir["roll-dice/ directory"]
        SkillMD["SKILL.md"]
        Frontmatter["YAML Frontmatter (name, description)"]
        MarkdownBody["Markdown Instructions (echo $((RANDOM % sides + 1)))"]
    end

    AgentScanner --> Frontmatter
    Frontmatter -- "Match Found" --> Activation["Skill Activation"]
    Activation --> MarkdownBody
    MarkdownBody -- "Execute" --> Shell["Bash/PowerShell Runtime"]
```
Sources: [docs/skill-creation/quickstart.mdx:18-45](), [docs/skill-creation/quickstart.mdx:61-71](), [docs/specification.mdx:23-32]()

### Scripting and Resource Resolution
```mermaid
graph LR
    subgraph "Natural Language Space"
        Instruction["'Run the validation script'"]
    end

    subgraph "Code Entity Space: Skill Directory"
        SKILL_MD["SKILL.md"]
        ScriptsDir["scripts/"]
        ProcessPy["process.py (PEP 723)"]
        ValidateSh["validate.sh"]
    end

    Instruction --> SKILL_MD
    SKILL_MD -- "Relative Path Resolution" --> ScriptsDir
    ScriptsDir --> ProcessPy
    ScriptsDir --> ValidateSh
    ProcessPy -- "uv run" --> PythonEnv["Isolated Python Environment"]
```
Sources: [docs/skill-creation/using-scripts.mdx:89-116](), [docs/skill-creation/using-scripts.mdx:129-149](), [docs/specification.mdx:224-235]()

---

## Guide Sections

### [Quickstart](#4.1)
Learn how to create a basic "Roll Dice" skill. This section covers the minimal directory setup, required `SKILL.md` fields, and how to verify the skill in VS Code using GitHub Copilot.  
*For details, see [Quickstart](#4.1).*

### [Best Practices](#4.2)
Maximize skill quality by focusing on domain-specific expertise rather than generic LLM knowledge [docs/skill-creation/best-practices.mdx:7-11](). Topics include context parsimony (omitting what the agent already knows), designing coherent units, and matching instruction specificity to task fragility.  
*For details, see [Best Practices](#4.2).*

### [Optimizing Descriptions](#4.3)
The `description` field is the primary mechanism agents use to decide whether to load a skill [docs/skill-creation/optimizing-descriptions.mdx:7-7](). This guide explains how to craft descriptions that reliably trigger the skill for the right tasks, covering trigger rate concepts and iterative refinement.  
*For details, see [Optimizing Descriptions](#4.3).*

### [Evaluating Skills](#4.4)
Move beyond "vibe-based" testing with a structured evaluation framework. Learn how to use `evals/evals.json` to define test cases, run "with-skill" vs "baseline" comparisons, and implement assertion-based grading [docs/skill-creation/evaluating-skills.mdx:127-130]().  
*For details, see [Evaluating Skills](#4.4).*

### [Using Scripts](#4.5)
Extend skill capabilities with executable code. This section covers one-off commands (using `uvx`, `npx`, `pipx`), self-contained scripts with inline dependencies (PEP 723 for Python, Deno, Bun), and best practices for agentic script design [docs/skill-creation/using-scripts.mdx:122-126]().  
*For details, see [Using Scripts](#4.5).*

---

## Summary of Skill Creation Components

| Component | File/Location | Purpose |
| :--- | :--- | :--- |
| **Metadata** | `SKILL.md` (Frontmatter) | Controls discovery and triggering [docs/specification.mdx:23-32]() |
| **Instructions** | `SKILL.md` (Body) | Provides the logic for the agent to follow [docs/specification.mdx:176-178]() |
| **Scripts** | `scripts/` | Bundles reusable, complex logic [docs/specification.mdx:189-191]() |
| **References** | `references/` | Detailed technical documentation loaded on demand [docs/specification.mdx:198-205]() |
| **Evaluations** | `evals/evals.json` | Defines test cases and success criteria [docs/skill-creation/evaluating-skills.mdx:17-19]() |
| **Timing Data** | `timing.json` | Records token count and duration for performance analysis [docs/skill-creation/evaluating-skills.mdx:114-121]() |

Sources: [docs/specification.mdx:6-17](), [docs/specification.mdx:187-213](), [docs/skill-creation/evaluating-skills.mdx:17-121]()

---

