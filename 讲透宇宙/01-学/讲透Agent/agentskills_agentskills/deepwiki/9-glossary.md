<!-- source: DeepWiki mcp.deepwiki.com · repo agentskills/agentskills · page 9 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/client-implementation/adding-skills-support.mdx](docs/client-implementation/adding-skills-support.mdx)
- [docs/clients.mdx](docs/clients.mdx)
- [docs/docs.json](docs/docs.json)
- [docs/home.mdx](docs/home.mdx)
- [docs/images/logos/zeroclaw/zeroclaw-logo-dark.png](docs/images/logos/zeroclaw/zeroclaw-logo-dark.png)
- [docs/images/logos/zeroclaw/zeroclaw-logo-light.png](docs/images/logos/zeroclaw/zeroclaw-logo-light.png)
- [docs/skill-creation/best-practices.mdx](docs/skill-creation/best-practices.mdx)
- [docs/skill-creation/evaluating-skills.mdx](docs/skill-creation/evaluating-skills.mdx)
- [docs/skill-creation/optimizing-descriptions.mdx](docs/skill-creation/optimizing-descriptions.mdx)
- [docs/skill-creation/quickstart.mdx](docs/skill-creation/quickstart.mdx)
- [docs/skill-creation/using-scripts.mdx](docs/skill-creation/using-scripts.mdx)
- [docs/snippets/ClientShowcase.jsx](docs/snippets/ClientShowcase.jsx)
- [docs/snippets/LogoCarousel.jsx](docs/snippets/LogoCarousel.jsx)
- [docs/snippets/clients.jsx](docs/snippets/clients.jsx)
- [docs/specification.mdx](docs/specification.mdx)
- [docs/style.css](docs/style.css)
- [skills-ref/src/skills_ref/cli.py](skills-ref/src/skills_ref/cli.py)
- [skills-ref/src/skills_ref/models.py](skills-ref/src/skills_ref/models.py)

</details>



This page defines codebase-specific terms, jargon, and abbreviations used throughout the Agent Skills repository. It serves as a technical reference for onboarding engineers to understand the implementation details and data flow of the Agent Skills ecosystem.

## Core Concepts

### Skill
A **Skill** is a structured directory containing procedural knowledge, executable scripts, and static resources designed to extend an AI agent's capabilities [docs/specification.mdx:6-17](). At its technical minimum, a skill must contain a `SKILL.md` file [docs/specification.mdx:8-12]().

### SKILL.md
The primary entry point and manifest for a skill. It uses a hybrid format: **YAML frontmatter** for machine-readable metadata and **Markdown** for human-and-agent-readable instructions [docs/specification.mdx:19-21]().
*   **Implementation**: The `skills-ref` library parses this file to extract structured properties into a `SkillProperties` model [skills-ref/src/skills_ref/models.py:1-10]().

### Progressive Disclosure
A three-phase context management strategy designed to minimize token usage while maximizing agent capability [docs/specification.mdx:214-222]().
1.  **Discovery**: Loading only `name` and `description` metadata (~100 tokens) [docs/specification.mdx:218]().
2.  **Activation**: Loading the full `SKILL.md` body (recommended < 5000 tokens) [docs/specification.mdx:219]().
3.  **Execution**: On-demand loading of auxiliary files in `scripts/`, `references/`, or `assets/` [docs/specification.mdx:220]().

### Logic Flow: Natural Language to Code Entity
The following diagram illustrates how a user's natural language request triggers the transition into the "Code Entity Space" where specific skill files are accessed via the `SKILL.md` manifest.

**Diagram: Skill Activation Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User: 'Roll a d20'"]
    end

    subgraph "Agent Logic (Client Implementation)"
        Scanner["Directory Scanner"]
        Matcher["Semantic Matcher (LLM)"]
        Activator["Skill Activator"]
    end

    subgraph "Code Entity Space (Filesystem)"
        SkillDir["Skill Directory: .agents/skills/roll-dice/"]
        SkillMD["SKILL.md (Metadata + Body)"]
        ScriptsDir["scripts/ (Executable)"]
    end

    UserPrompt --> Matcher
    Scanner -->|Reads name/description| Matcher
    Matcher -->|Matches 'roll-dice'| Activator
    Activator -->|Loads full body| SkillMD
    SkillMD -->|References| ScriptsDir
```
Sources: [docs/home.mdx:33-43](), [docs/specification.mdx:6-17](), [docs/skill-creation/quickstart.mdx:61-72]()

---

## Technical Terms & Components

### skills-ref
The reference Python library used for validating skill structures and parsing metadata.
*   **Key CLI Commands**:
    *   `validate`: Checks `SKILL.md` for schema compliance and directory name matches [skills-ref/src/skills_ref/cli.py:1-20]().
    *   `read-properties`: Outputs structured JSON of the skill's metadata [skills-ref/src/skills_ref/cli.py:22-35]().
    *   `to-prompt`: Generates the `<available_skills>` XML block for system prompt injection [skills-ref/src/skills_ref/cli.py:37-50]().

### Trigger Rate
A metric used during description optimization to measure how reliably an agent activates a skill for relevant prompts. It is calculated as the fraction of runs where the skill was invoked [docs/skill-creation/optimizing-descriptions.mdx:85-89]().

### Context Parsimony
A best practice principle of omitting information that an LLM already knows (like general programming syntax or definitions of common file formats) to focus strictly on domain-specific expertise [docs/skill-creation/best-practices.mdx:50-53]().

### Assertion-Based Grading
A structured evaluation method where verifiable statements (assertions) are checked against agent outputs to determine skill quality [docs/skill-creation/evaluating-skills.mdx:1-20]().

---

## System Architecture

The following diagram maps the documentation site's React components to the data structures and assets they consume within the repository.

**Diagram: Documentation Site Data Mapping**
```mermaid
graph TD
    subgraph "Data Entities (Code Space)"
        ClientsArray["clients.jsx: export const clients = [...]"]
    end

    subgraph "UI Components (Natural Language/Visual Space)"
        LogoCarousel["LogoCarousel.jsx (Animated Slider)"]
        ClientShowcase["ClientShowcase.jsx (Filterable List)"]
    end

    subgraph "Asset Entities"
        Logos["/docs/images/logos/ (SVG/PNG)"]
    end

    ClientsArray -->|Mapped to| LogoCarousel
    ClientsArray -->|Mapped to| ClientShowcase
    Logos -->|Rendered by| LogoCarousel
    Logos -->|Rendered by| ClientShowcase
```
Sources: [docs/snippets/clients.jsx:8-142](), [docs/home.mdx:7-8](), [CONTRIBUTING.md:32-33](), [docs/snippets/ClientShowcase.jsx:6-31](), [docs/snippets/LogoCarousel.jsx:5-49]()

---

## Glossary Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Frontmatter** | The YAML block at the top of a `SKILL.md` file containing metadata. | [docs/specification.mdx:23-32]() |
| **Allowed-Tools** | Experimental field listing pre-approved tools a skill may use. | [docs/specification.mdx:163-174]() |
| **Compatibility** | Optional field indicating environment requirements like system packages or network access. | [docs/specification.mdx:123-141]() |
| **to-prompt** | API/CLI function to generate XML blocks for agent system prompts. | [skills-ref/src/skills_ref/cli.py:37-50]() |
| **Near-miss** | A test query that shares keywords with a skill but should not trigger it. | [docs/skill-creation/optimizing-descriptions.mdx:53-55]() |
| **Progressive Disclosure** | The three-tier loading strategy: Discovery -> Activation -> Execution. | [docs/home.mdx:33-43]() |
| **benchmark.json** | Aggregated statistics file produced during structured skill evaluation. | [docs/skill-creation/evaluating-skills.mdx:1-10]() |
| **LogoCarousel** | React component that shuffles and scrolls partner logos. | [docs/snippets/LogoCarousel.jsx:5-49]() |
| **ClientShowcase** | React component for filtering and displaying compatible platforms. | [docs/snippets/ClientShowcase.jsx:6-82]() |

Sources: [docs/specification.mdx:23-32](), [docs/specification.mdx:163-174](), [skills-ref/src/skills_ref/cli.py:37-50](), [docs/skill-creation/optimizing-descriptions.mdx:53-55](), [docs/snippets/LogoCarousel.jsx:5-49](), [docs/snippets/ClientShowcase.jsx:6-82]()