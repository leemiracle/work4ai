# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/home.mdx](docs/home.mdx)
- [docs/snippets/LogoCarousel.jsx](docs/snippets/LogoCarousel.jsx)
- [docs/style.css](docs/style.css)

</details>



This document provides a high-level introduction to the Agent Skills repository located at https://github.com/agentskills/agentskills. It covers the repository's purpose, major components, and how they relate to each other as an open standard for extending AI agent capabilities.

## Purpose and Scope

The Agent Skills repository serves as the central hub for a simple, open format designed to give AI agents new capabilities and expertise [README.md:1-5](). Skills are packaged as folders containing instructions, scripts, and resources that agents can discover and use to perform tasks more accurately and efficiently [docs/home.mdx:10-15]().

The project addresses the "context gap" where agents lack the specific procedural knowledge or organizational context needed for reliable work [docs/home.mdx:25-27](). By providing a standardized format, it enables:
*   **Skill Authors**: To build capabilities once and deploy them across multiple agent products [docs/home.mdx:31]().
*   **Agent Developers**: To allow end users to provide agents with new capabilities out of the box [docs/home.mdx:27]().
*   **Teams and Enterprises**: To capture organizational knowledge in portable, version-controlled packages [docs/home.mdx:27-29]().

**Sources**: [README.md:1-5](), [docs/home.mdx:10-31]()

## Repository Architecture

The repository is organized into three primary functional areas: the specification/documentation, the reference implementation, and the ecosystem configuration.

### Repository Structure Overview

```mermaid
graph TB
    Root["Repository Root"]
    
    subgraph "Format & Documentation"
        Docs["docs/"]
        Home["docs/home.mdx"]
        ClientsSnippet["docs/snippets/clients.jsx"]
        StyleCSS["docs/style.css"]
    end
    
    subgraph "Reference Implementation"
        SkillsRef["skills-ref/"]
        LicenseFile["LICENSE"]
    end
    
    subgraph "Ecosystem & Assets"
        LogosDir["docs/images/logos/"]
        CarouselComp["docs/snippets/LogoCarousel.jsx"]
    end
    
    Root --> Docs
    Root --> SkillsRef
    Root --> LicenseFile
    Docs --> Home
    Docs --> ClientsSnippet
    Docs --> LogosDir
    Docs --> CarouselComp
    Docs --> StyleCSS
```

**Sources**: [README.md:14](), [docs/home.mdx:1-23](), [CONTRIBUTING.md:32-40](), [docs/style.css:1-108]()

### Component Relationships

| Component | Location | Primary Purpose | Key Outputs |
|-----------|----------|-----------------|-------------|
| **Format Specification** | `docs/` | Define the `SKILL.md` structure and metadata requirements | Standardized agent instructions [docs/home.mdx:68-73]() |
| **Reference Library** | `skills-ref/` | Provide a Python SDK for validating skills and generating prompts | `skills-ref` package, CLI tools [README.md:14](), [CONTRIBUTING.md:38-41]() |
| **Documentation Site** | `docs/` | Host the Mintlify-based portal at agentskills.io | Searchable web documentation [CONTRIBUTING.md:53-56]() |
| **Ecosystem Assets** | `docs/snippets/` | Manage partner logos and reusable UI components | `LogoCarousel` component, `clients` data [docs/snippets/LogoCarousel.jsx:5-49](), [CONTRIBUTING.md:26-36]() |

**Sources**: [README.md:14-22](), [docs/home.mdx:45-74](), [CONTRIBUTING.md:53-66](), [docs/snippets/LogoCarousel.jsx:5-49]()

## The Agent Skills Format

Agent Skills are defined by a specific directory structure centered around a `SKILL.md` file. This file uses YAML frontmatter for metadata (at minimum `name` and `description`) and Markdown for the body of instructions [docs/home.mdx:10-15]().

### Progressive Disclosure Model

A core technical principle of the Agent Skills standard is **progressive disclosure**. This mechanism optimizes the agent's context window by loading information in three phases:

1.  **Discovery**: At startup, agents load only the name and description of each available skill, just enough to know when it might be relevant [docs/home.mdx:37]().
2.  **Activation**: When a task matches a skill's description, the agent reads the full `SKILL.md` instructions into context [docs/home.mdx:39]().
3.  **Execution**: The agent follows the instructions, optionally executing bundled code or loading referenced files as needed [docs/home.mdx:41]().

**Sources**: [docs/home.mdx:33-43]()

## Reference Implementation: skills-ref

The `skills-ref` directory contains the reference implementation of the standard. It is a Python-based library designed to help developers validate their skills and integrate support into their own agents [README.md:14](). 

### Implementation Mapping

The following diagram bridges the conceptual "Skill" space to the actual code entities in the reference library.

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserIntent["User wants to 'Validate a Skill'"]
        AgentNeed["Agent needs 'System Prompt XML'"]
    end

    subgraph "Code Entity Space (skills-ref)"
        CLI["skills-ref CLI"]
        Validator["validator.py"]
        Parser["parser.py"]
        PromptGen["prompt.py"]
        Props["SkillProperties (models.py)"]
    end

    UserIntent --> CLI
    CLI --> Validator
    CLI --> Parser
    Parser --> Props
    AgentNeed --> PromptGen
    PromptGen --> Props
```

**Sources**: [README.md:14](), [docs/home.mdx:68-73]()

## Documentation and Ecosystem

The project maintains a high-quality documentation site using Mintlify [CONTRIBUTING.md:53-56](). It includes custom React components like the `LogoCarousel` to showcase the growing ecosystem of compatible tools [docs/home.mdx:7-8, 49]().

### Dynamic Components

The `LogoCarousel` component implements a fair-exposure mechanism by using a Fisher-Yates shuffle on the `clients` array upon mounting [docs/snippets/LogoCarousel.jsx:8-19](). It renders logos in a continuous horizontal scroll using the `logo-scroll` animation defined in `docs/style.css` [docs/snippets/LogoCarousel.jsx:40](), [docs/style.css:100-103]().

### Adopting Platforms
Agent Skills are supported by a variety of AI development tools and platforms. Organizations can request to be listed by providing logo files (SVG/PNG) and adding a client entry to the `docs/snippets/clients.jsx` file [CONTRIBUTING.md:26-36]().

### Licensing
*   **Code**: The reference implementation and repository code are licensed under the **Apache License 2.0** [README.md:58-59](), [LICENSE:1-200]().
*   **Documentation**: The documentation content in the `docs/` directory is licensed under **CC-BY-4.0** [README.md:59](), [CONTRIBUTING.md:113-115]().

**Sources**: [README.md:58-59](), [CONTRIBUTING.md:26-36, 113-115](), [LICENSE:1-200](), [docs/snippets/LogoCarousel.jsx:8-19](), [docs/style.css:100-103]()

## Use Cases

Agent Skills enable several categories of capabilities:
*   **Domain expertise**: Specialized knowledge like legal reviews or data pipelines [docs/home.mdx:29]().
*   **Repeatable workflows**: Consistent, auditable multi-step tasks [docs/home.mdx:30]().
*   **Cross-product reuse**: Building a skill once and using it across any compatible agent [docs/home.mdx:31]().

**Sources**: [docs/home.mdx:25-32]()

---

# Page: Agent Skills Format

# Agent Skills Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/client-implementation/adding-skills-support.mdx](docs/client-implementation/adding-skills-support.mdx)
- [docs/skill-creation/best-practices.mdx](docs/skill-creation/best-practices.mdx)
- [docs/skill-creation/optimizing-descriptions.mdx](docs/skill-creation/optimizing-descriptions.mdx)
- [docs/specification.mdx](docs/specification.mdx)

</details>



This document provides a high-level overview of the Agent Skills format specification. It covers the structure of a skill directory, the `SKILL.md` file format, and the progressive disclosure model that enables efficient context management.

For detailed information about specific aspects of the format:
- For an introduction to the core value proposition, see [What Are Skills](#2.1)
- For the complete technical specification of the `SKILL.md` file, see [SKILL.md Specification](#2.2)
- For details on the progressive disclosure mechanism, see [Progressive Disclosure Model](#2.3)
- For directory structure requirements and subdirectories, see [Skill Directory Structure](#2.4)

## Core Format Structure

At its most basic level, a skill is a directory containing a `SKILL.md` file. This file acts as the entry point, containing both machine-readable metadata and human-readable instructions for the agent [docs/specification.mdx:8-12]().

```
skill-name/
├── SKILL.md          # Required: metadata + instructions
├── scripts/          # Optional: executable code
├── references/       # Optional: additional documentation
└── assets/           # Optional: templates, resources
```

**Sources:** [docs/specification.mdx:6-17](), [README.md:13-20]()

### Skill Entity Mapping

The following diagram maps the logical components of a skill to the specific file entities defined in the specification, bridging the gap between natural language requirements and the filesystem.

```mermaid
graph TB
    subgraph "Code Entity Space (Filesystem)"
        DIR["[skill-name]/"]
        S_MD["SKILL.md"]
        S_SCR["scripts/"]
        S_REF["references/"]
        S_AST["assets/"]
    end

    subgraph "Natural Language Space (Agent Context)"
        DISC["Discovery Metadata (name, description)"]
        INST["Task Instructions (Markdown body)"]
        TOOL["Executable Logic (Python/Bash/JS)"]
        KNOW["Domain Knowledge (References/Assets)"]
    end

    DIR --> S_MD
    S_MD -- "Frontmatter" --> DISC
    S_MD -- "Markdown Body" --> INST
    S_SCR -- "scripts/*.py" --> TOOL
    S_REF -- "REFERENCE.md" --> KNOW
    S_AST -- "templates/" --> KNOW
```

**Sources:** [docs/specification.mdx:8-16](), [docs/specification.mdx:187-213](), [README.md:13-20]()

## The SKILL.md File

The `SKILL.md` file is the heart of every skill. It uses YAML frontmatter for metadata and standard Markdown for the instruction body [docs/specification.mdx:21-22]().

### Metadata (Frontmatter)
The frontmatter must contain at least a `name` and a `description`. The `name` must match the parent directory name and follow strict alphanumeric constraints [docs/specification.mdx:58-66](). The `description` is critical as it is the primary mechanism agents use to decide whether to "activate" a skill for a given task [docs/specification.mdx:91-97](), [docs/skill-creation/optimizing-descriptions.mdx:7-15]().

Optional fields include `license`, `compatibility` (for environment requirements like `Python 3.14+` or specific system packages), `metadata` (arbitrary key-value mapping), and `allowed-tools` (experimental field for pre-approved tool access) [docs/specification.mdx:110-174]().

### Instructions (Body)
The Markdown body follows the frontmatter. It contains the procedural knowledge the agent needs. The specification recommends including step-by-step instructions, examples of inputs/outputs, and common edge cases [docs/specification.mdx:176-186](). Creators are encouraged to move detailed reference material to separate files to keep the main `SKILL.md` under 500 lines [docs/specification.mdx:222-223]().

**Sources:** [docs/specification.mdx:21-56](), [docs/specification.mdx:176-186](), [docs/skill-creation/optimizing-descriptions.mdx:7-15]()

## Progressive Disclosure Model

Agent Skills use a three-phase "Progressive Disclosure" model to manage the agent's context window efficiently. This prevents the agent from being overwhelmed by too many instructions at once [README.md:32-43]().

| Phase | What is Loaded | When | Token Cost |
| :--- | :--- | :--- | :--- |
| **1. Discovery** | `name` and `description` | Session startup | ~50-100 tokens per skill |
| **2. Activation** | Full `SKILL.md` body | Task matches description | < 5000 tokens (recommended) |
| **3. Execution** | Files in `scripts/`, `references/`, etc. | Referenced in instructions | Varies |

**Sources:** [docs/specification.mdx:214-223](), [docs/client-implementation/adding-skills-support.mdx:18-31](), [README.md:32-43]()

### Disclosure Flow Logic

This diagram illustrates how an agent moves from "knowing about" a skill to "executing" it using the progressive disclosure phases.

```mermaid
sequenceDiagram
    participant A as AI Agent
    participant FS as Filesystem (SKILL.md)
    participant R as Resources (scripts/assets)

    Note over A, FS: Phase 1: Discovery (Startup)
    A->>FS: Read YAML Frontmatter (name, description)
    A->>A: Register skill in Catalog

    Note over A, FS: Phase 2: Activation (Task Match)
    A->>A: Task matches description in Catalog
    A->>FS: Read full SKILL.md Markdown Body
    A->>A: Load instructions into context

    Note over A, R: Phase 3: Execution (On-demand)
    A->>A: Follow instructions
    opt If resource needed
        A->>R: Read scripts/extract.py or references/REFERENCE.md
    end
```

**Sources:** [README.md:32-43](), [docs/client-implementation/adding-skills-support.mdx:18-31](), [docs/specification.mdx:214-235]()

## Validation

Skills can be validated using the `skills-ref` reference library [docs/specification.mdx:237-239](). Validation ensures that the `SKILL.md` file follows the YAML schema, the `name` field adheres to constraints, and directory structures are correct.

```bash
# Example validation using the reference library
skills-ref validate ./my-skill
```

**Sources:** [docs/specification.mdx:237-244]()

---

# Page: What Are Skills

# What Are Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/client-implementation/adding-skills-support.mdx](docs/client-implementation/adding-skills-support.mdx)
- [docs/skill-creation/best-practices.mdx](docs/skill-creation/best-practices.mdx)
- [docs/skill-creation/optimizing-descriptions.mdx](docs/skill-creation/optimizing-descriptions.mdx)
- [docs/specification.mdx](docs/specification.mdx)

</details>



This document explains what Agent Skills are, their purpose, and the core value propositions for different stakeholders. For the detailed technical specification of the `SKILL.md` format, see **2.2 SKILL.md Specification**.

## Definition

Agent Skills are a lightweight, open format for extending AI agent capabilities with specialized knowledge and workflows [README.md:9-9](). At its core, a skill is a directory containing a `SKILL.md` file, which includes metadata and instructions that tell an agent how to perform a specific task [README.md:11-11](), [docs/specification.mdx:8-8]().

```text
skill-name/
├── SKILL.md          # Required: metadata + instructions
├── scripts/          # Optional: executable code
├── references/       # Optional: documentation
├── assets/           # Optional: templates, resources
└── ...               # Any additional files or directories
```
[docs/specification.mdx:10-17](), [README.md:13-20]()

The `SKILL.md` file serves as the primary entry point, containing:
- **YAML frontmatter**: Required fields include `name` and `description` [docs/specification.mdx:21-28]().
- **Markdown body**: Procedural instructions that guide the agent's behavior during execution [docs/specification.mdx:176-178]().

Sources: [docs/specification.mdx:6-32](), [README.md:7-20]()

## Why Agent Skills?

### The Context Problem
Agents are increasingly capable but often lack the specific context needed to perform real-world work reliably [README.md:24-24](). Without standardized skills, agents struggle with:
- **Domain expertise**: Capturing specialized knowledge—from legal review processes to data analysis pipelines—as reusable instructions [README.md:26-26]().
- **Repeatable workflows**: Turning multi-step tasks into consistent, auditable procedures [README.md:27-27]().
- **Portability**: Building a skill once and using it across any skills-compatible agent [README.md:28-28]().

### Core Value Propositions
| Stakeholder | Value Proposition |
| :--- | :--- |
| **Skill Authors** | **Build once, deploy everywhere.** Skills are portable, version-controlled folders that agents load on demand [README.md:24-25](). |
| **Agent Developers** | **Context Parsimony.** Use progressive disclosure to keep base context small while providing access to many skills [docs/specification.mdx:214-222](). |
| **Enterprises** | **Knowledge Synthesis.** Ground agents in real expertise by synthesizing skills from internal runbooks, API specs, and project artifacts [docs/skill-creation/best-practices.mdx:22-33](). |

Sources: [README.md:22-29](), [docs/specification.mdx:214-222](), [docs/skill-creation/best-practices.mdx:7-33]()

## Technical Implementation & Data Flow

Agent Skills bridge the gap between "Natural Language Space" (user intent) and "Code Entity Space" (file structures and parsers).

### Discovery to Execution Flow
The following diagram illustrates how an agent system interacts with the skill directory structure to move from a user request to an executed action.

**Diagram: Skill Life Cycle**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserTask["User Prompt"]
        SystemPrompt["System Prompt: <available_skills>"]
    end

    subgraph "CodeEntitySpace"
        Scanner["Directory Scanner"]
        Parser["SKILL.md Parser"]
        Loader["Skill Activation (Full Markdown Body)"]
        FS["Filesystem: skill-name/SKILL.md"]
    end

    UserTask --> Scanner
    FS --> Scanner
    Scanner --> Parser
    Parser -->|"Extract name & description"| SystemPrompt
    SystemPrompt --> Match["Intent Match?"]
    Match -- "Yes" --> Loader
    Loader -->|"Read instructions"| AgentAction["Agent runs scripts/ or reads assets/"]
```
Sources: [docs/client-implementation/adding-skills-support.mdx:32-74](), [docs/specification.mdx:214-222]()

### Progressive Disclosure Model
To manage finite context windows, skills are processed in three distinct stages [docs/specification.mdx:214-216]():
1.  **Discovery (Metadata)**: At startup, agents load only the `name` and `description` (~100 tokens). This allows the agent to know when a skill is relevant without bloating the context [docs/specification.mdx:218-218](), [README.md:34-34]().
2.  **Activation (Instructions)**: When a task matches the description, the full `SKILL.md` body is loaded into the active context [docs/specification.mdx:219-219](), [README.md:36-36]().
3.  **Execution (Resources)**: The agent follows instructions to load specific files from `scripts/`, `references/`, or `assets/` only when required [docs/specification.mdx:220-220](), [README.md:38-38]().

Sources: [docs/specification.mdx:214-223](), [README.md:30-40](), [docs/client-implementation/adding-skills-support.mdx:18-31]()

## Reference Implementation: `skills-ref`

The repository includes a reference library in `skills-ref/` to assist developers in adopting the standard. This library provides the core logic for bridging the filesystem and the agent's prompt.

**Diagram: Reference Implementation API**
```mermaid
graph LR
    subgraph "skills-ref Code Entities"
        V["validate()"]
        RP["read_properties()"]
        TP["to_prompt()"]
    end

    subgraph "Integration Sites"
        CLI["CLI: skills-ref validate"]
        Agent["Agent Integration Logic"]
    end

    CLI --> V
    Agent --> RP
    Agent --> TP
    RP -->|"Returns SkillProperties Metadata"| Agent
    TP -->|"Returns Formatted Prompt String"| Agent
```
Sources: [docs/specification.mdx:237-241](), [docs/client-implementation/adding-skills-support.mdx:103-114]()

### Key Components
- **`validate()`**: Ensures a skill directory adheres to the specification, checking constraints on fields like `name` (max 64 chars) and `description` [docs/specification.mdx:27-28]().
- **`read_properties()`**: Extracts YAML frontmatter for the Discovery phase, identifying available capabilities [docs/client-implementation/adding-skills-support.mdx:107-112]().
- **`to_prompt()`**: Converts the `SKILL.md` content into a structured format for injection into an agent's context [docs/client-implementation/adding-skills-support.mdx:12-12]().

Sources: [docs/specification.mdx:23-32](), [docs/client-implementation/adding-skills-support.mdx:103-114]()

## Ecosystem and Governance

The Agent Skills format was originally developed by **Anthropic** and is released as an open standard [README.md:55-55]().

- **Open Development**: The standard is open to contributions from the broader ecosystem [README.md:55-56]().
- **Licensing**: Code in this repository is licensed under **Apache 2.0**, while documentation is licensed under **CC-BY-4.0** [README.md:58-59](), [LICENSE:1-3]().
- **Adoption**: The format has been adopted by a growing number of agent products and development tools [README.md:55-56]().

Sources: [README.md:53-60](), [LICENSE:1-3]()

---

# Page: SKILL.md Specification

# SKILL.md Specification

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



This document provides the detailed technical specification for the `SKILL.md` file format, which is the core component of every Agent Skill. It defines the structure, required and optional fields, validation constraints, and content conventions.

For an overview of what skills are and why they exist, see [What Are Skills](). For information about the three-phase loading mechanism (metadata, instructions, resources), see [Progressive Disclosure Model](). For the complete skill directory structure including optional subdirectories, see [Skill Directory Structure]().

## File Format Overview

Every skill must contain a `SKILL.md` file at its root [docs/specification.mdx:8-12](). This file consists of two parts: YAML frontmatter and Markdown body content [docs/specification.mdx:21-21]().

Title: "SKILL.md Structural Components"
```mermaid
graph TD
    [SKILL_MD_File] --> [YAML_Frontmatter]
    [SKILL_MD_File] --> [Markdown_Body]
    
    subgraph "Frontmatter (bounded by ---)"
    [YAML_Frontmatter] --> [Required_Fields]
    [YAML_Frontmatter] --> [Optional_Fields]
    
    [Required_Fields] --> [name_field]
    [Required_Fields] --> [description_field]
    
    [Optional_Fields] --> [license_field]
    [Optional_Fields] --> [compatibility_field]
    [Optional_Fields] --> [metadata_field]
    [Optional_Fields] --> [allowed_tools_field]
    end
    
    subgraph "Markdown Body (Instructions)"
    [Markdown_Body] --> [Step_by_step_instructions]
    [Markdown_Body] --> [Examples_and_edge_cases]
    [Markdown_Body] --> [File_references_relative_paths]
    end
```

**Sources:** [docs/specification.mdx:8-32](), [docs/specification.mdx:176-186]()

## YAML Frontmatter Structure

The frontmatter is delimited by triple dashes (`---`) at the beginning and end. It must appear at the start of the `SKILL.md` file [docs/specification.mdx:21-23]().

**Basic structure:** [docs/specification.mdx:37-42]()

```yaml
---
name: skill-name
description: A description of what this skill does and when to use it.
---
```

**Structure with all optional fields:** [docs/specification.mdx:46-55]()

```yaml
---
name: pdf-processing
description: Extract text and tables from PDF files, fill forms, merge documents.
license: Apache-2.0
compatibility: Requires git, docker, jq, and access to the internet
metadata:
  author: example-org
  version: "1.0"
allowed-tools: Bash(git:*) Bash(jq:*) Read
---
```

**Sources:** [docs/specification.mdx:21-55]()

## Field Specifications

### Required Fields

| Field | Type | Constraints | Purpose |
|-------|------|-------------|---------|
| `name` | string | 1-64 characters, lowercase alphanumeric and hyphens only, must not start/end with hyphen, no consecutive hyphens | Short identifier for the skill |
| `description` | string | 1-1024 characters, non-empty | Describes what the skill does and when to use it |

**Sources:** [docs/specification.mdx:25-28](), [docs/specification.mdx:60-66]()

### Optional Fields

| Field | Type | Constraints | Purpose |
|-------|------|-------------|---------|
| `license` | string | None | License name or reference to bundled license file |
| `compatibility` | string | 1-500 characters if provided | Environment requirements (product, packages, network) |
| `metadata` | object | String keys to string values | Additional custom metadata |
| `allowed-tools` | string | Space-delimited list | Pre-approved tools (experimental) |

**Sources:** [docs/specification.mdx:29-32](), [docs/specification.mdx:112-174]()

### `name` Field Constraints

The `name` field has strict validation rules enforced by the specification [docs/specification.mdx:60-66]().

**Requirements:**
- Must be 1-64 characters [docs/specification.mdx:61-61]()
- May only contain unicode lowercase alphanumeric characters (`a-z`, `0-9`) and hyphens (`-`) [docs/specification.mdx:62-62]()
- Must not start or end with a hyphen (`-`) [docs/specification.mdx:63-63]()
- Must not contain consecutive hyphens (`--`) [docs/specification.mdx:64-64]()
- Must match the parent directory name [docs/specification.mdx:65-65]()

**Sources:** [docs/specification.mdx:58-89]()

### `description` Field Guidelines

The `description` field serves as the primary mechanism for skill discovery. It is loaded at startup to help agents identify relevant tasks [docs/specification.mdx:93-97](), [docs/skill-creation/optimizing-descriptions.mdx:11-15]().

**Requirements:**
- Must be 1-1024 characters [docs/specification.mdx:94-94]()
- Should describe both **what** the skill does and **when** to use it [docs/specification.mdx:95-95]()
- Should include specific keywords that help agents identify relevant tasks [docs/specification.mdx:96-96]()
- Should use imperative phrasing: "Use this skill when..." [docs/skill-creation/optimizing-descriptions.mdx:23-23]()

**Sources:** [docs/specification.mdx:91-108](), [docs/skill-creation/optimizing-descriptions.mdx:21-27]()

### `license` Field

The optional `license` field specifies the license applied to the skill. The specification recommends keeping it short [docs/specification.mdx:112-114]().

**Sources:** [docs/specification.mdx:110-121]()

### `compatibility` Field

The optional `compatibility` field indicates specific environment requirements for the skill [docs/specification.mdx:125-129]().

**Requirements:**
- Must be 1-500 characters if provided [docs/specification.mdx:126-126]()
- Can indicate intended product, required system packages, or network access needs [docs/specification.mdx:128-128]()

**Sources:** [docs/specification.mdx:123-145]()

### `metadata` Field

The optional `metadata` field is a map from string keys to string values for additional properties. Clients can use this to store properties not defined by the Agent Skills spec [docs/specification.mdx:149-152]().

**Sources:** [docs/specification.mdx:147-161]()

### `allowed-tools` Field

The optional `allowed-tools` field contains a space-delimited list of tools that are pre-approved to run. This is an experimental feature [docs/specification.mdx:165-168]().

**Sources:** [docs/specification.mdx:163-174]()

## Markdown Body Content

The Markdown body follows the YAML frontmatter and contains the actual skill instructions. There are no format restrictions [docs/specification.mdx:176-178]().

**Recommended sections:** [docs/specification.mdx:180-183]()
- Step-by-step instructions
- Examples of inputs and outputs
- Common edge cases

**Best practices for body content:**
- Focus on what the agent lacks (project-specific conventions), omit what it knows (general HTTP/PDF knowledge) [docs/skill-creation/best-practices.mdx:50-53]().
- Match specificity to fragility: be prescriptive for fragile tasks, give freedom for flexible ones [docs/skill-creation/best-practices.mdx:94-98]().

**Sources:** [docs/specification.mdx:176-186](), [docs/skill-creation/best-practices.mdx:46-109]()

## File Reference Convention

When referencing other files within your skill, use relative paths from the skill root directory [docs/specification.mdx:224-226]().

**Example:** [docs/specification.mdx:228-233]()
```markdown
See [the reference guide](references/REFERENCE.md) for details.

Run the extraction script:
scripts/extract.py
```

**Best practices:** [docs/specification.mdx:234-235]()
- Keep file references one level deep from `SKILL.md`
- Avoid deeply nested reference chains

**Sources:** [docs/specification.mdx:224-235]()

## SKILL.md Processing Flow

Title: "Implementation Data Flow for Parsing SKILL.md"
```mermaid
graph LR
    subgraph "File System Space"
        [SKILL_FILE_PATH] -- "read" --> [SKILL_MD_Content]
    end
    
    subgraph "Code Entity Space (Client Implementation)"
        [SKILL_MD_Content] -- "parse_frontmatter" --> [FM_Fields]
        [SKILL_MD_Content] -- "parse_body" --> [Markdown_Instructions]
        
        [FM_Fields] -- "extract_metadata" --> [SkillProperties_Object]
    end
    
    subgraph "Natural Language Space (Agent Context)"
        [SkillProperties_Object] -- "to_prompt_tier1" --> [Catalog_Metadata]
        [Markdown_Instructions] -- "to_prompt_tier2" --> [Full_Skill_Instructions]
    end
```

**Sources:** [docs/client-implementation/adding-skills-support.mdx:18-31](), [docs/client-implementation/adding-skills-support.mdx:103-114]()

## Validation Logic

Title: "Validation Constraints for SKILL.md"
```mermaid
graph TD
    [SKILL_MD_Content] --> [Validator_Logic]
    
    subgraph "Frontmatter Checks"
    [Validator_Logic] --> [V_NAME]
    [Validator_Logic] --> [V_DESC]
    [Validator_Logic] --> [V_COMPAT]
    end
    
    subgraph "Constraint Entities"
    [V_NAME] --> [Constraint_Name_Lowercase_Alphanumeric_Hyphens_1_64_chars]
    [V_DESC] --> [Constraint_Description_Non_empty_max_1024_chars]
    [V_COMPAT] --> [Constraint_Compatibility_Max_500_chars]
    end
```

**Sources:** [docs/specification.mdx:60-66](), [docs/specification.mdx:93-94](), [docs/specification.mdx:125-126]()

## Content Size Recommendations

The specification follows a progressive disclosure model with recommended size limits for efficient context management [docs/specification.mdx:214-222]().

| Component | Recommended Size | When Loaded |
|-----------|------------------|-------------|
| Metadata (`name` + `description`) | ~100 tokens | At agent startup (Discovery) [docs/specification.mdx:218-218]() |
| Instructions (full `SKILL.md` body) | < 5000 tokens | When skill is activated (Activation) [docs/specification.mdx:219-219]() |
| Resources (`scripts/`, `references/`, `assets/`) | As needed | On-demand during execution [docs/specification.mdx:220-220]() |

**Best practice:** Keep the main `SKILL.md` under 500 lines [docs/specification.mdx:222-222](). If a skill needs more content, move detailed reference material to separate files in `references/` [docs/skill-creation/best-practices.mdx:88-91]().

**Sources:** [docs/specification.mdx:214-222](), [docs/skill-creation/best-practices.mdx:86-91]()

---

# Page: Progressive Disclosure Model

# Progressive Disclosure Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/client-implementation/adding-skills-support.mdx](docs/client-implementation/adding-skills-support.mdx)
- [docs/skill-creation/best-practices.mdx](docs/skill-creation/best-practices.mdx)
- [docs/skill-creation/optimizing-descriptions.mdx](docs/skill-creation/optimizing-descriptions.mdx)
- [docs/specification.mdx](docs/specification.mdx)

</details>



This document explains the progressive disclosure mechanism used by Agent Skills to manage context efficiently. Progressive disclosure is a three-phase loading strategy that minimizes the amount of information in an agent's context window at any given time, loading skill details only when they become relevant.

## Overview

Progressive disclosure is the core architectural pattern that makes Agent Skills practical for large-scale agent deployments. Rather than loading all skill instructions at startup, the system reveals skill information in three distinct phases, each providing increasingly detailed information as needed.

The model addresses a fundamental constraint of AI agents: limited context window size. By loading only metadata initially and deferring detailed instructions and resources until activation, agents can be aware of hundreds of skills while maintaining efficient context usage [docs/client-implementation/adding-skills-support.mdx:18-31]().

Sources: [docs/specification.mdx:214-222](), [docs/client-implementation/adding-skills-support.mdx:18-31]()

## The Three Phases

### Phase 1: Discovery

During the discovery phase, agents load only the minimal metadata required to identify when a skill might be relevant. This occurs at agent startup or when skills directories are rescanned [docs/client-implementation/adding-skills-support.mdx:32-34]().

**Discovery Phase Workflow**
```mermaid
graph LR
    STARTUP["Agent Startup"]
    SCAN["Scan Skills Directories"]
    PARSE["Parse SKILL.md Frontmatter"]
    EXTRACT["Extract name + description"]
    INJECT["Inject into System Prompt"]
    
    STARTUP --> SCAN
    SCAN --> PARSE
    PARSE --> EXTRACT
    EXTRACT --> INJECT
```

The agent reads only the YAML frontmatter from each `SKILL.md` file, extracting:
- `name`: The skill identifier [docs/specification.mdx:60-65]()
- `description`: When and why to use the skill [docs/specification.mdx:93-97]()

**Context usage during discovery:** ~100 tokens per skill [docs/specification.mdx:218]().

This allows an agent to maintain awareness of many skills while consuming minimal context. The `description` field should be written specifically to help agents determine relevance without reading the full instructions [docs/skill-creation/optimizing-descriptions.mdx:7-17]().

Sources: [docs/specification.mdx:218](), [docs/client-implementation/adding-skills-support.mdx:32-34](), [docs/skill-creation/optimizing-descriptions.mdx:11-18]()

### Phase 2: Activation

When a user task matches a skill's description, the agent transitions to the activation phase. At this point, the agent loads the complete `SKILL.md` file, including the full Markdown body containing detailed instructions [README.md:36-37]().

**Activation Phase Sequence**
```mermaid
sequenceDiagram
    participant User
    participant Agent
    participant SkillMetadata as "Skill Metadata<br/>(in context)"
    participant SKILL_MD as "SKILL.md File"
    
    User->>Agent: "Roll a d20"
    Agent->>SkillMetadata: Match description
    SkillMetadata-->>Agent: "roll-dice matches"
    Agent->>SKILL_MD: Read full instructions
    SKILL_MD-->>Agent: Markdown Body content
    Agent->>Agent: Follow instructions
```

During activation, the agent:
1. Identifies which skill(s) match the current task based on metadata [docs/skill-creation/optimizing-descriptions.mdx:13-15]().
2. Reads the entire `SKILL.md` file into context [docs/specification.mdx:185-186]().
3. Receives detailed step-by-step instructions [docs/specification.mdx:180-184]().

**Context usage during activation:** < 5000 tokens recommended [docs/specification.mdx:219]().

The specification recommends keeping `SKILL.md` files under 500 lines to ensure efficient activation [docs/specification.mdx:222]().

Sources: [docs/specification.mdx:185-186](), [docs/specification.mdx:219-222](), [README.md:32-41](), [docs/skill-creation/optimizing-descriptions.mdx:11-18]()

### Phase 3: Execution

The execution phase involves accessing optional resources bundled with the skill. These resources are loaded on-demand, only when the skill instructions explicitly reference them [docs/specification.mdx:216-220]().

**Execution Phase Resource Loading**
```mermaid
graph TD
    ACTIVATE["Skill Activated<br/>SKILL.md loaded"]
    EXECUTE["Follow Instructions"]
    NEED_SCRIPT{"Instructions<br/>reference script?"}
    NEED_REF{"Instructions<br/>reference docs?"}
    NEED_ASSET{"Instructions<br/>reference assets?"}
    LOAD_SCRIPT["Load scripts/*"]
    LOAD_REF["Load references/*"]
    LOAD_ASSET["Load assets/*"]
    COMPLETE["Task Complete"]
    
    ACTIVATE --> EXECUTE
    EXECUTE --> NEED_SCRIPT
    NEED_SCRIPT -->|Yes| LOAD_SCRIPT
    NEED_SCRIPT -->|No| NEED_REF
    LOAD_SCRIPT --> NEED_REF
    NEED_REF -->|Yes| LOAD_REF
    NEED_REF -->|No| NEED_ASSET
    LOAD_REF --> NEED_ASSET
    NEED_ASSET -->|Yes| LOAD_ASSET
    NEED_ASSET -->|No| COMPLETE
    LOAD_ASSET --> COMPLETE
```

During execution, the agent may access:
- **`scripts/`**: Executable code (Python, Bash, JS) to run specific operations [docs/specification.mdx:189-196]().
- **`references/`**: Additional documentation like `REFERENCE.md` or `FORMS.md` [docs/specification.mdx:198-206]().
- **`assets/`**: Templates, images, or data files [docs/specification.mdx:207-213]().

**Context usage during execution:** Variable, loaded as needed [docs/specification.mdx:220]().

Sources: [docs/specification.mdx:187-213](), [docs/specification.mdx:220]()

## Directory Structure and Loading Map

The progressive disclosure model maps directly to the skill directory structure [docs/specification.mdx:6-17]().

| Directory/File | Phase | Loaded | Context Impact |
|----------------|-------|--------|----------------|
| `SKILL.md` frontmatter | Discovery | Always (startup) | ~100 tokens |
| `SKILL.md` body | Activation | On skill match | < 5000 tokens |
| `scripts/*` | Execution | On demand | Variable |
| `references/*` | Execution | On demand | Variable |
| `assets/*` | Execution | On demand | Variable |

**Directory Structure to Loading Phase Mapping**
```mermaid
graph TD
    ROOT["skill-name/"]
    SKILL_MD["SKILL.md"]
    FRONTMATTER["--- YAML Frontmatter ---<br/>name, description"]
    BODY["# Markdown Body<br/>Detailed instructions"]
    SCRIPTS["scripts/<br/>Executable code"]
    REFS["references/<br/>Additional docs"]
    ASSETS["assets/<br/>Templates, data"]
    
    PHASE1["Phase 1: Discovery<br/>~100 tokens"]
    PHASE2["Phase 2: Activation<br/><5000 tokens"]
    PHASE3["Phase 3: Execution<br/>Variable"]
    
    ROOT --> SKILL_MD
    ROOT --> SCRIPTS
    ROOT --> REFS
    ROOT --> ASSETS
    
    SKILL_MD --> FRONTMATTER
    SKILL_MD --> BODY
    
    FRONTMATTER -.->|Loaded| PHASE1
    BODY -.->|Loaded| PHASE2
    SCRIPTS -.->|Loaded| PHASE3
    REFS -.->|Loaded| PHASE3
    ASSETS -.->|Loaded| PHASE3
```

Sources: [docs/specification.mdx:6-17](), [docs/specification.mdx:214-222]()

## Context Optimization Best Practices

### Metadata Optimization
The `description` field carries the entire burden of triggering [docs/skill-creation/optimizing-descriptions.mdx:15](). It should focus on user intent and use imperative phrasing [docs/skill-creation/optimizing-descriptions.mdx:21-26]().

### Instruction Size Management
Keep the main `SKILL.md` body under 500 lines [docs/specification.mdx:222](). When instructions grow larger, move detailed reference material to separate files in `references/` and tell the agent *when* to load each file specifically [docs/skill-creation/best-practices.mdx:88-91]().

### Reference File Granularity
Keep individual reference files focused. Since agents load these on-demand, smaller files mean less use of context [docs/specification.mdx:205]().

Sources: [docs/specification.mdx:205-222](), [docs/skill-creation/best-practices.mdx:86-91](), [docs/skill-creation/optimizing-descriptions.mdx:11-26]()

## Progressive Disclosure State Diagram

```mermaid
stateDiagram-v2
    [*] --> Discovery
    Discovery --> Discovery: Scan additional skills
    Discovery --> Activation: Task matches description
    Activation --> Execution: Load resources
    Activation --> Discovery: Task complete
    Execution --> Execution: Load additional resources
    Execution --> Discovery: Task complete
    
    note right of Discovery
        All skills: name + description
        ~100 tokens per skill
    end note
    
    note right of Activation
        Matched skill: full SKILL.md
        <5000 tokens per skill
    end note
    
    note right of Execution
        Referenced files only
        Variable tokens per file
    end note
```

Sources: [docs/specification.mdx:214-222](), [docs/client-implementation/adding-skills-support.mdx:20-31]()

---

# Page: Skill Directory Structure

# Skill Directory Structure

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



This document describes the expected directory structure for an Agent Skill, including the required `SKILL.md` file and the optional `scripts/`, `references/`, and `assets/` subdirectories. It explains how these directories facilitate the progressive disclosure of information to an AI agent.

## Directory Structure Overview

An Agent Skill is defined as a directory. At its most basic level, it must contain a `SKILL.md` file [docs/specification.mdx:8-9](). To support more complex workflows, it can include optional subdirectories for executable code, extended documentation, and static resources.

### Standard Layout

```mermaid
graph TD
    subgraph "Skill Directory Space"
    Root["skill-name/ (Directory)"]
    SkillMD["SKILL.md (File)"]
    Scripts["scripts/ (Directory)"]
    Refs["references/ (Directory)"]
    Assets["assets/ (Directory)"]
    end

    subgraph "Code Entity Space"
    Parser["Parser (skills-ref)"]
    Discovery["Discovery Mechanism"]
    Activation["Activation Logic"]
    end

    Root --> SkillMD
    Root -.-> Scripts
    Root -.-> Refs
    Root -.-> Assets

    Discovery -->|"Scans for SKILL.md"| Root
    Parser -->|"Reads Frontmatter"| SkillMD
    Activation -->|"Loads Body"| SkillMD
```

**Directory Component Summary**

| Component | Requirement | Purpose |
| :--- | :--- | :--- |
| `SKILL.md` | **Required** | Contains YAML metadata and core Markdown instructions. [docs/specification.mdx:12-12]() |
| `scripts/` | Optional | Contains executable code (Python, Bash, JS) that the agent can run. [docs/specification.mdx:13-13]() |
| `references/` | Optional | Contains supplemental documentation to keep the main context small. [docs/specification.mdx:14-14]() |
| `assets/` | Optional | Stores static resources like templates, images, or data schemas. [docs/specification.mdx:15-15]() |

Sources: [docs/specification.mdx:6-17](), [docs/client-implementation/adding-skills-support.mdx:62-73]()

## The Required SKILL.md File

The `SKILL.md` file is the entry point for every skill. It must contain YAML frontmatter followed by Markdown content [docs/specification.mdx:21-21]().

### Validation Rules
- **Naming**: The `name` field in the YAML frontmatter must match the parent directory name exactly [docs/specification.mdx:65-65]().
- **Activation**: The file is used by the agent to decide whether to "activate" the skill based on the `description` field [docs/skill-creation/quickstart.mdx:43-45]().
- **Format**: The frontmatter must be enclosed between `---` delimiters [docs/client-implementation/adding-skills-support.mdx:109-109]().

Sources: [docs/specification.mdx:19-21](), [docs/skill-creation/quickstart.mdx:41-46](), [docs/client-implementation/adding-skills-support.mdx:107-113]()

## Optional Subdirectories

### 1. scripts/
The `scripts/` directory houses executable logic. This is used when a task is too complex for the agent to generate code for on-the-fly, or when specific environment/dependency management is required [docs/skill-creation/using-scripts.mdx:87-88]().

- **Self-Containment**: Scripts should be self-contained or clearly document dependencies [docs/specification.mdx:191-192](). Python scripts often use PEP 723 for inline dependency declarations [docs/skill-creation/using-scripts.mdx:129-137]().
- **Invocation**: Agents are instructed via `SKILL.md` to run these scripts using relative paths (e.g., `bash scripts/validate.sh`) [docs/skill-creation/using-scripts.mdx:108-110]().

### 2. references/
This directory is for "Context Parsimony." Instead of bloating the `SKILL.md` with thousands of lines of documentation, authors move detailed technical specs here [docs/specification.mdx:205-206]().

- **On-Demand Loading**: The agent only reads these files if the instructions in `SKILL.md` explicitly tell it to [docs/specification.mdx:205-205](). For example: "Read `references/api-errors.md` if the API returns a non-200 status code" [docs/skill-creation/best-practices.mdx:90-91]().
- **Recommended Files**: `REFERENCE.md` for technical details and `FORMS.md` for structured templates or data formats [docs/specification.mdx:201-202]().

### 3. assets/
The `assets/` directory contains static resources that do not fall into the category of executable scripts or documentation [docs/specification.mdx:207-208]().
- **Templates**: Document or configuration templates [docs/specification.mdx:210-210]().
- **Images**: Diagrams or examples [docs/specification.mdx:211-211]().
- **Data Files**: Lookup tables, schemas, or data files [docs/specification.mdx:212-212]().

Sources: [docs/specification.mdx:189-213](), [docs/skill-creation/using-scripts.mdx:7-8](), [docs/skill-creation/best-practices.mdx:86-91]()

## Data Flow and Progressive Disclosure

The directory structure is designed to support the **Progressive Disclosure Model**, ensuring the agent's context window is used efficiently by loading details only as needed [docs/specification.mdx:214-216]().

```mermaid
sequenceDiagram
    participant Agent as "AI Agent (Client)"
    participant Disk as "Filesystem (.agents/skills/)"
    participant Context as "Context Window (Prompt)"

    Note over Agent, Context: Phase 1: Discovery (Catalog)
    Agent->>Disk: "Scan directories for SKILL.md"
    Disk-->>Agent: "Metadata (name, description)"
    Agent->>Context: "Load Metadata (~50-100 tokens/skill)"

    Note over Agent, Context: Phase 2: Activation (Instructions)
    Agent->>Agent: "Match User Prompt to Description"
    Agent->>Disk: "Read SKILL.md Body"
    Agent->>Context: "Load Instructions (<5000 tokens)"

    Note over Agent, Context: Phase 3: Execution (Resources)
    Agent->>Disk: "Read scripts/ or references/"
    Disk-->>Agent: "File Content"
    Agent->>Context: "Load Resource (On-demand)"
```

| Tier | Content | Location | Trigger |
| :--- | :--- | :--- | :--- |
| **1. Catalog** | `name`, `description` | `SKILL.md` Frontmatter | Session Start [docs/client-implementation/adding-skills-support.mdx:24-24]() |
| **2. Instructions** | Markdown Body | `SKILL.md` Body | Skill Activation [docs/client-implementation/adding-skills-support.mdx:25-25]() |
| **3. Resources** | Scripts, Assets, Docs | `scripts/`, `references/`, `assets/` | Explicit Reference [docs/client-implementation/adding-skills-support.mdx:26-26]() |

Sources: [docs/specification.mdx:214-222](), [docs/client-implementation/adding-skills-support.mdx:18-31]()

## File Referencing Conventions

When referencing other files in your skill, use **relative paths** from the skill root [docs/specification.mdx:226-227]().

- **Depth Limit**: It is recommended to keep file references one level deep from `SKILL.md` [docs/specification.mdx:235-235]().
- **Avoid Nesting**: Authors should avoid deeply nested reference chains to minimize complexity for the agent [docs/specification.mdx:235-236]().
- **Script Paths**: Script execution paths in code blocks are relative to the skill directory root because the agent runs commands from there [docs/skill-creation/using-scripts.mdx:119-120]().

Sources: [docs/specification.mdx:224-236](), [docs/skill-creation/using-scripts.mdx:91-92](), [docs/skill-creation/using-scripts.mdx:118-120]()

## Validation of Structure

The `skills-ref` reference library provides a validation utility to ensure a directory adheres to the Agent Skills specification [docs/specification.mdx:239-240]().

```bash
# Example validation command
skills-ref validate ./my-skill
```

The validation process (typically performed by a `validate()` function in the reference implementation) ensures:
1. The directory contains a `SKILL.md` file [docs/specification.mdx:8-9]().
2. The `SKILL.md` file contains valid YAML frontmatter [docs/specification.mdx:21-21]().
3. The `name` and `description` fields are present and meet length/character constraints [docs/specification.mdx:27-28]().
4. The `name` field matches the parent directory name [docs/specification.mdx:65-65]().

Sources: [docs/specification.mdx:237-245](), [docs/client-implementation/adding-skills-support.mdx:107-115]()

---

# Page: Integration Guide

# Integration Guide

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



This document provides an overview of integrating Agent Skills support into AI agent systems. It explains the core concepts, integration approaches, and lifecycle phases required to make an agent compatible with the Agent Skills format.

For detailed specifications of the `SKILL.md` format itself, see [SKILL.md Specification](#2.2). For information about the progressive disclosure mechanism, see [Progressive Disclosure Model](#2.3). For practical validation and tooling, see [skills-ref Reference Library](#5).

## Purpose and Scope

Integration enables AI agents to discover, load, and execute skills from the Agent Skills format. This document covers:

- The two primary integration approaches (filesystem-based and tool-based) [docs/client-implementation/adding-skills-support.mdx:9-14]()
- The three-phase integration lifecycle (discovery, activation, execution) [docs/client-implementation/adding-skills-support.mdx:20-31]()
- How skill metadata flows into agent system prompts [docs/client-implementation/adding-skills-support.mdx:116-120]()
- Reference implementation utilities available in `skills-ref` [docs/specification.mdx:239-245]()

Detailed implementation requirements for each approach are covered in child pages: [Integration Requirements](#3.1), [Filesystem-Based Integration](#3.2), [Tool-Based Integration](#3.3), and [System Prompt Injection](#3.4).

---

## Integration Architecture Overview

```mermaid
graph TB
    subgraph "Agent_System"
        AGENT["Agent_Runtime"]
        SYS_PROMPT["System_Prompt<br/>with_available_skills"]
        CONTEXT["Context_Window"]
    end
    
    subgraph "Skill_Discovery_Phase"
        SCAN["Directory_Scanner"]
        YAML_PARSE["YAML_Frontmatter_Parser"]
        META_CACHE["Metadata_Cache<br/>{name,_description,_path}"]
    end
    
    subgraph "Skill_Files_on_Disk"
        SKILL_DIR["skill-name/"]
        SKILL_MD["SKILL.md<br/>frontmatter_+_body"]
        SCRIPTS["scripts/"]
        REFS["references/"]
        ASSETS["assets/"]
    end
    
    subgraph "Integration_Approach"
        FS_ACCESS["Filesystem_Access<br/>(cat,_ls_commands)"]
        TOOL_IMPL["Tool_Implementation<br/>(custom_tools)"]
    end
    
    SKILL_DIR --> SKILL_MD
    SKILL_DIR --> SCRIPTS
    SKILL_DIR --> REFS
    SKILL_DIR --> ASSETS
    
    SCAN --> SKILL_MD
    YAML_PARSE --> META_CACHE
    SKILL_MD --> YAML_PARSE
    
    META_CACHE --> SYS_PROMPT
    SYS_PROMPT --> AGENT
    AGENT --> CONTEXT
    
    AGENT --> FS_ACCESS
    AGENT --> TOOL_IMPL
    
    FS_ACCESS --> SKILL_MD
    TOOL_IMPL --> SKILL_MD
    
    FS_ACCESS --> SCRIPTS
    FS_ACCESS --> REFS
    FS_ACCESS --> ASSETS
    
    TOOL_IMPL --> SCRIPTS
    TOOL_IMPL --> REFS
    TOOL_IMPL --> ASSETS
```

**Integration Architecture: Skills-Compatible Agent System**

The architecture separates skill storage (filesystem), metadata extraction (discovery phase), and skill access (integration approach). The agent system maintains a lightweight metadata cache and injects it into the system prompt, enabling the model to identify relevant skills without loading full instructions.

Sources: [docs/client-implementation/adding-skills-support.mdx:7-31](), [docs/specification.mdx:6-17]()

---

## Integration Approaches

Agent Skills supports two primary integration approaches, determined by the agent's execution environment and capabilities.

| Approach | Environment | Access Method | Complexity | Capabilities |
|----------|-------------|---------------|------------|--------------|
| **Filesystem-based** | Computer environment with bash/unix | Shell commands (`cat`, `ls`, etc.) | Low | Full skill capabilities including script execution |
| **Tool-based** | No dedicated computer environment | Custom tools implemented by agent | Medium | Limited by tool implementation |

### Filesystem-Based Integration

Filesystem-based agents operate within a computer environment where the model can issue shell commands directly. Skills are accessed through standard filesystem operations.

**Characteristics:**
- Skills activated via `cat /path/to/skill/SKILL.md` [docs/client-implementation/adding-skills-support.mdx:12]()
- Scripts executed via direct shell invocation (e.g., `python scripts/extract.py`) [docs/specification.mdx:231-233]()
- Resources accessed through relative paths from skill root [docs/specification.mdx:226-235]()
- Requires agent to have shell command execution capability [docs/client-implementation/adding-skills-support.mdx:127]()

Detailed implementation guidance: [Filesystem-Based Integration](#3.2)

### Tool-Based Integration

Tool-based agents lack direct filesystem access and must implement custom tools that abstract skill operations.

**Characteristics:**
- Agent implements tools like `read_skill`, `execute_skill_script`, `get_skill_resource` [docs/client-implementation/adding-skills-support.mdx:12]()
- Tool signatures and behavior defined by implementer [docs/client-implementation/adding-skills-support.mdx:12]()
- Works in sandboxed or cloud-hosted environments [docs/client-implementation/adding-skills-support.mdx:93-102]()
- Requires explicit tool design and implementation [docs/client-implementation/adding-skills-support.mdx:12]()

Detailed implementation guidance: [Tool-Based Integration](#3.3)

Sources: [docs/client-implementation/adding-skills-support.mdx:9-16](), [docs/specification.mdx:226-235]()

---

## Integration Lifecycle

```mermaid
sequenceDiagram
    participant Agent as "Agent_Runtime"
    participant Scanner as "Skill_Scanner"
    participant FS as "Filesystem<br/>(skill_directories)"
    participant Parser as "YAML_Parser"
    participant Prompt as "System_Prompt"
    participant Model as "LLM"
    
    Note over Agent,Model: Phase 1: Discovery (Startup)
    Agent->>Scanner: scan_skill_directories(["/path/to/skills"])
    Scanner->>FS: list directories
    FS-->>Scanner: ["pdf-processing/", "data-analysis/", ...]
    
    loop For each skill directory
        Scanner->>FS: read "SKILL.md"
        FS-->>Scanner: file contents
        Scanner->>Parser: extract frontmatter
        Parser-->>Scanner: {name, description}
    end
    
    Scanner-->>Agent: skill_metadata[]
    
    Note over Agent,Model: Phase 2: Load Metadata
    Agent->>Prompt: inject available_skills XML
    Prompt-->>Agent: updated system prompt
    
    Note over Agent,Model: Phase 3: Match Task to Skill
    Model->>Agent: "I need to extract data from a PDF"
    Agent->>Model: context includes skill descriptions
    Model->>Model: identify "pdf-processing" skill
    
    Note over Agent,Model: Phase 4: Activate Skill
    Model->>Agent: cat /path/to/pdf-processing/SKILL.md
    Agent->>FS: read full SKILL.md
    FS-->>Agent: complete file (frontmatter + body)
    Agent-->>Model: skill instructions in context
    
    Note over Agent,Model: Phase 5: Execute Resources
    Model->>Agent: python scripts/extract_pdf.py input.pdf
    Agent->>FS: execute script
    FS-->>Agent: script output
    Agent-->>Model: execution results
```

**Integration Lifecycle: Phases from Discovery to Execution**

The lifecycle follows the progressive disclosure pattern: minimal metadata at startup, full instructions on activation, and resources on demand. Each phase minimizes context usage while maximizing capability.

Sources: [docs/client-implementation/adding-skills-support.mdx:20-31](), [docs/specification.mdx:214-223]()

---

## Core Integration Requirements

```mermaid
graph LR
    subgraph "Required_Capabilities"
        DIR_SCAN["Directory_Scanning<br/>Find_SKILL.md_files"]
        YAML_PARSE["YAML_Parsing<br/>Extract_name_+_description"]
        PROMPT_INJ["Prompt_Injection<br/>available_skills_block"]
    end
    
    subgraph "Optional_Capabilities"
        VALIDATE["Validation<br/>skills-ref_validate"]
        PROPS_READ["Property_Reading<br/>skills-ref_read-properties"]
    end
    
    subgraph "Skill_Access_Layer"
        FS_OPS["Filesystem_Operations"]
        TOOL_IMPL["Tool_Implementation"]
    end
    
    DIR_SCAN --> YAML_PARSE
    YAML_PARSE --> PROMPT_INJ
    
    VALIDATE -.->|"optional_helper"| DIR_SCAN
    PROPS_READ -.->|"optional_helper"| YAML_PARSE
    
    PROMPT_INJ --> FS_OPS
    PROMPT_INJ --> TOOL_IMPL
```

**Core vs Optional Integration Capabilities**

A minimally compliant agent must implement directory scanning, YAML parsing, and prompt injection. The `skills-ref` library provides optional utilities but is not required for integration.

### Minimum Required Implementation

1. **Skill Discovery**: Scan configured directories (e.g., `.agents/skills/`) for folders containing `SKILL.md` files [docs/client-implementation/adding-skills-support.mdx:45-54, 62-73]().
2. **Metadata Extraction**: Parse YAML frontmatter from each `SKILL.md` to extract `name` and `description` fields [docs/client-implementation/adding-skills-support.mdx:103-114]().
3. **System Prompt Injection**: Format skill metadata into system prompt (typically as XML `<available_skills>` blocks) [docs/client-implementation/adding-skills-support.mdx:116-120]().
4. **Skill Activation**: Provide mechanism for model to read full `SKILL.md` contents [docs/client-implementation/adding-skills-support.mdx:25]().
5. **Resource Access**: Enable model to access `scripts/`, `references/`, and `assets/` directories [docs/specification.mdx:187-213]().

Detailed requirements specification: [Integration Requirements](#3.1)

### Optional Reference Utilities

The `skills-ref` library provides optional utilities:

| Utility | Purpose | Usage |
|---------|---------|-------|
| `skills-ref validate` | Validate `SKILL.md` format | Development-time checking [docs/specification.mdx:242]() |
| `skills-ref read-properties` | Extract metadata as JSON | Programmatic metadata access [docs/specification.mdx:242]() |

See [skills-ref Reference Library](#5) for complete documentation of these utilities.

Sources: [docs/client-implementation/adding-skills-support.mdx:20-31](), [docs/specification.mdx:239-245]()

---

## SKILL.md File Structure Integration

```mermaid
graph TD
    subgraph "SKILL.md_File"
        FILE["skill-name/SKILL.md"]
        
        subgraph "YAML_Frontmatter"
            NAME["name:_skill-name"]
            DESC["description:_When_to_use..."]
            LICENSE["license:_Apache-2.0"]
            COMPAT["compatibility:_Requirements"]
            META["metadata:_{author,_version}"]
            TOOLS["allowed-tools:_Bash_Read"]
        end
        
        subgraph "Markdown_Body"
            INSTRUCTIONS["#_Instructions<br/>##_When_to_use<br/>##_How_to..."]
        end
    end
    
    subgraph "Discovery_Phase_Extraction"
        PARSE_NAME["Extract:_name"]
        PARSE_DESC["Extract:_description"]
        IGNORE_REST["Ignore:_other_frontmatter"]
        SKIP_BODY["Skip:_markdown_body"]
    end
    
    subgraph "System_Prompt_Format"
        XML_SKILL["skill<br/>name.../name<br/>description.../description<br/>location.../location<br/>/skill"]
    end
    
    FILE --> NAME
    FILE --> DESC
    FILE --> LICENSE
    FILE --> COMPAT
    FILE --> META
    FILE --> TOOLS
    FILE --> INSTRUCTIONS
    
    NAME --> PARSE_NAME
    DESC --> PARSE_DESC
    LICENSE --> IGNORE_REST
    COMPAT --> IGNORE_REST
    META --> IGNORE_REST
    TOOLS --> IGNORE_REST
    INSTRUCTIONS --> SKIP_BODY
    
    PARSE_NAME --> XML_SKILL
    PARSE_DESC --> XML_SKILL
```

**SKILL.md Parsing for Discovery Phase**

During discovery, only `name` and `description` fields are extracted from YAML frontmatter. All other frontmatter fields and the entire markdown body are ignored to minimize initial context usage. The extracted metadata is formatted into the system prompt.

### Frontmatter Field Constraints

| Field | Required | Discovery Phase | Constraints |
|-------|----------|----------------|-------------|
| `name` | Yes | **Extracted** | 1-64 chars, lowercase alphanumeric + hyphens [docs/specification.mdx:27, 58-65]() |
| `description` | Yes | **Extracted** | 1-1024 chars, explains when to use skill [docs/specification.mdx:28, 91-97]() |
| `license` | No | Ignored | License identifier or file reference [docs/specification.mdx:29, 110-115]() |
| `compatibility` | No | Ignored | Max 500 chars, environment requirements [docs/specification.mdx:30, 123-129]() |
| `metadata` | No | Ignored | Arbitrary key-value mapping [docs/specification.mdx:31, 147-152]() |
| `allowed-tools` | No | Ignored | Space-delimited tool list (experimental) [docs/specification.mdx:32, 163-168]() |

The markdown body containing skill instructions is loaded only during the activation phase, not during discovery [docs/client-implementation/adding-skills-support.mdx:25]().

Sources: [docs/specification.mdx:21-32](), [docs/client-implementation/adding-skills-support.mdx:103-114]()

---

## Progressive Disclosure Integration Pattern

The integration follows a state machine where each phase loads progressively more content. Discovery loads minimal metadata (~100 tokens per skill), activation loads full instructions (<5000 tokens), and execution accesses resources on demand.

### Context Usage by Phase

| Tier | What's loaded | When | Token cost |
|------|--------------|------|------------|
| 1. Catalog | Name + description | Session start | ~50-100 tokens per skill [docs/client-implementation/adding-skills-support.mdx:24]() |
| 2. Instructions | Full `SKILL.md` body | When skill is activated | <5000 tokens (recommended) [docs/client-implementation/adding-skills-support.mdx:25]() |
| 3. Resources | Scripts, references, assets | When instructions reference them | Varies [docs/client-implementation/adding-skills-support.mdx:26]() |

This phased approach allows agents to maintain awareness of dozens or hundreds of skills without overwhelming the context window, loading full details only when relevant.

Sources: [docs/client-implementation/adding-skills-support.mdx:20-31](), [docs/specification.mdx:214-223]()

---

## Security Considerations

Script execution and resource access introduce security risks that integrations must address.

**Trust Considerations**: Project-level skills come from the repository being worked on, which may be untrusted. Consider gating project-level skill loading on a trust check to prevent untrusted repositories from silently injecting instructions [docs/client-implementation/adding-skills-support.mdx:89-92]().

**Scanning Bounds**: Set reasonable bounds (e.g., max depth of 4-6 levels, max 2000 directories) to prevent runaway scanning in large directory trees [docs/client-implementation/adding-skills-support.mdx:79]().

Sources: [docs/client-implementation/adding-skills-support.mdx:75-92]()

---

## Integration Checklist

Use this checklist to verify integration completeness:

**Discovery Phase:**
- [ ] Scan configured directories (Project, User, Global) for `SKILL.md` files [docs/client-implementation/adding-skills-support.mdx:38-54]()
- [ ] Parse YAML frontmatter from each file [docs/client-implementation/adding-skills-support.mdx:103-114]()
- [ ] Handle name collisions (Project-level overrides User-level) [docs/client-implementation/adding-skills-support.mdx:81-88]()

**System Prompt Phase:**
- [ ] Format metadata into `<available_skills>` XML [docs/client-implementation/adding-skills-support.mdx:116-120]()
- [ ] Inject XML block into system prompt [docs/client-implementation/adding-skills-support.mdx:12]()

**Activation Phase:**
- [ ] Provide mechanism to read full `SKILL.md` contents [docs/client-implementation/adding-skills-support.mdx:25]()
- [ ] Load complete markdown body into context [docs/client-implementation/adding-skills-support.mdx:25]()

**Execution Phase:**
- [ ] Enable access to `scripts/`, `references/`, and `assets/` directories [docs/specification.mdx:187-213]()
- [ ] Support relative path references from skill root [docs/specification.mdx:226-235]()

Sources: [docs/client-implementation/adding-skills-support.mdx:1-114](), [docs/specification.mdx:187-237]()

---

# Page: Integration Requirements

# Integration Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/client-implementation/adding-skills-support.mdx](docs/client-implementation/adding-skills-support.mdx)
- [docs/skill-creation/best-practices.mdx](docs/skill-creation/best-practices.mdx)
- [docs/skill-creation/optimizing-descriptions.mdx](docs/skill-creation/optimizing-descriptions.mdx)
- [docs/specification.mdx](docs/specification.mdx)

</details>



## Purpose and Scope

This document defines the technical requirements for AI agent systems to support the Agent Skills standard. To be compatible, an agent must implement a lifecycle that handles skill discovery, metadata parsing, and multi-stage activation. These requirements ensure that agents can scale to hundreds of specialized capabilities without overwhelming their context window by following the principle of progressive disclosure [docs/client-implementation/adding-skills-support.mdx:7-14]().

For implementation-specific guides, see [Filesystem-Based Integration](3.2) or [Tool-Based Integration](3.3).

## The Core Principle: Progressive Disclosure

Every skills-compatible agent follows a three-tier loading strategy to manage context tokens efficiently. This flow moves from high-level discovery to deep execution.

| Tier | What's Loaded | When | Token Cost |
| :--- | :--- | :--- | :--- |
| **1. Catalog** | `name` + `description` | Session start | ~50-100 tokens per skill |
| **2. Instructions** | Full `SKILL.md` body | On activation | < 5000 tokens (recommended) |
| **3. Resources** | Scripts, references, assets | On demand | Variable |

**Sources:** [docs/client-implementation/adding-skills-support.mdx:18-30](), [docs/specification.mdx:214-223]()

## Step 1: Skill Discovery

Agents must scan specific environment locations to find valid skill directories. A directory is recognized as a skill if it contains a file named exactly `SKILL.md` [docs/client-implementation/adding-skills-support.mdx:62-63]().

### Directory Scanning Logic
Agents should scan multiple scopes to support both project-specific and global skills. While the specification doesn't mandate paths, the following have emerged as industry conventions:

| Scope | Recommended Path | Purpose |
| :--- | :--- | :--- |
| **Project** | `<project>/.agents/skills/` | Cross-client interoperability [docs/client-implementation/adding-skills-support.mdx:50-50]() |
| **User** | `~/.agents/skills/` | Shared skills across all projects [docs/client-implementation/adding-skills-support.mdx:52-52]() |

### Discovery Workflow
1. **Identify Roots**: Locate project and user home directories. Some implementations also scan ancestor directories up to the git root or XDG config directories [docs/client-implementation/adding-skills-support.mdx:56-58]().
2. **Scan**: Look for subdirectories containing `SKILL.md`. Agents should skip `node_modules` and `.git` and optionally respect `.gitignore` [docs/client-implementation/adding-skills-support.mdx:75-79]().
3. **Handle Collisions**: If two skills share a name, **project-level skills override user-level skills** [docs/client-implementation/adding-skills-support.mdx:83-85]().
4. **Trust Check**: For project-level skills (which may come from untrusted repos), agents should gate loading behind a user trust confirmation [docs/client-implementation/adding-skills-support.mdx:89-92]().

**Sources:** [docs/client-implementation/adding-skills-support.mdx:32-55](), [docs/client-implementation/adding-skills-support.mdx:75-92]()

## Step 2: Metadata Parsing

Once discovered, the agent must parse the `SKILL.md` frontmatter. This is a YAML block delimited by `---` [docs/specification.mdx:21-23]().

### Required Fields
The agent must extract these fields for the Tier 1 Catalog:
*   **`name`**: 1-64 chars, lowercase alphanumeric and hyphens. It must match the parent directory name [docs/specification.mdx:58-65]().
*   **`description`**: 1-1024 chars, used by the LLM to decide when to trigger the skill. It should use imperative phrasing (e.g., "Use this skill when...") [docs/specification.mdx:91-97](), [docs/skill-creation/optimizing-descriptions.mdx:21-26]().

### Data Flow: Discovery to Metadata
The following diagram maps the transition from the filesystem (Natural Language Space) to the internal agent data structures (Code Entity Space).

Title: Skill Discovery and Metadata Extraction Flow
```mermaid
graph TD
    subgraph "Filesystem (Natural Language Space)"
        FS_DIR["/path/to/my-skill/"]
        FS_MD["SKILL.md"]
    end

    subgraph "Agent Implementation (Code Entity Space)"
        SCAN["scanForSkills()"]
        PARSE["parseMetadata()"]
        YAML["YAML.parse(frontmatter)"]
        PROPS["SkillProperties object"]
        CACHE["skillsCache: Map<string, SkillProperties>"]
    end

    FS_DIR --> SCAN
    SCAN --> FS_MD
    FS_MD --> PARSE
    PARSE --> YAML
    YAML --> PROPS
    PROPS -->|"name & description"| CACHE
```

**Sources:** [docs/specification.mdx:21-33](), [docs/client-implementation/adding-skills-support.mdx:103-113](), [docs/specification.mdx:58-65]()

## Step 3: Task Matching & Prompt Injection

The agent makes the LLM aware of available skills by injecting their metadata into the system prompt. This allows the model to "see" the capabilities without loading full instructions [docs/client-implementation/adding-skills-support.mdx:12-13]().

### System Prompt Injection
The standard format for injection uses an `<available_skills>` XML block. This block should contain the name and description of every discovered skill [docs/client-implementation/adding-skills-support.mdx:131-143]().

```xml
<available_skills>
  <skill>
    <name>pdf-processing</name>
    <description>Extract PDF text, fill forms, merge files. Use when handling PDFs.</description>
  </skill>
</available_skills>
```

**Sources:** [docs/client-implementation/adding-skills-support.mdx:131-143]()

## Step 4: Skill Activation

When the LLM identifies a task matching a skill description, the agent moves to Tier 2: **Activation**.

1. **Trigger**: The model requests the full content of the skill. This can be done via a file-reading tool or a dedicated skill-loading tool [docs/client-implementation/adding-skills-support.mdx:145-155]().
2. **Content Loading**: The agent reads the entire `SKILL.md` file, including the Markdown body content [docs/specification.mdx:185-185]().
3. **Context Injection**: The full instructions are added to the conversation history or system prompt to guide the agent's next steps [docs/client-implementation/adding-skills-support.mdx:145-155]().

**Sources:** [docs/client-implementation/adding-skills-support.mdx:145-155](), [docs/specification.mdx:214-223]()

## Step 5: Resource Execution

Tier 3 involves the agent accessing auxiliary files within the skill directory on an as-needed basis [docs/specification.mdx:214-223]().

### Directory Resolution
Agents must resolve relative paths from the skill root to support the following optional directories [docs/specification.mdx:226-235]():
*   **`scripts/`**: Executable code (Python, Bash, JS). Scripts should be self-contained or clearly document dependencies [docs/specification.mdx:189-196]().
*   **`references/`**: Documentation like `REFERENCE.md` or `FORMS.md`. These should be loaded on demand to save context [docs/specification.mdx:198-206]().
*   **`assets/`**: Static resources like templates or data files [docs/specification.mdx:207-213]().

### Resource Execution Flow
This diagram illustrates how an agent resolves a request for a script file within a skill, bridging the instructions in the prompt to the execution in the environment.

Title: Skill Resource Resolution and Execution
```mermaid
graph TD
    subgraph "LLM Context (Natural Language Space)"
        INSTR["SKILL.md instructions:<br/>'Run scripts/extract.py'"]
    end

    subgraph "Agent Implementation (Code Entity Space)"
        REQ["handleResourceRequest()"]
        RESOLVE["resolveRelativePath(skillRoot, 'scripts/extract.py')"]
        EXEC["executeScript()"]
        SHELL["subprocess.run(['python3', ...])"]
    end

    INSTR --> REQ
    REQ --> RESOLVE
    RESOLVE --> EXEC
    EXEC --> SHELL
```

**Sources:** [docs/specification.mdx:187-213](), [docs/specification.mdx:224-235]()

## Technical Implementation Checklist

| Requirement | Description | Reference |
| :--- | :--- | :--- |
| **YAML Support** | Must parse frontmatter between `---` delimiters. | [docs/specification.mdx:21-23]() |
| **Relative Pathing** | Must resolve files relative to the `SKILL.md` location. | [docs/specification.mdx:224-228]() |
| **Interpreter Support** | Should support common runtimes (Python, Node, Bash). | [docs/specification.mdx:196-196]() |
| **Token Management** | Must avoid loading Tier 2/3 content until requested. | [docs/client-implementation/adding-skills-support.mdx:18-30]() |
| **Validation** | Use `skills-ref validate` to ensure skill compatibility. | [docs/specification.mdx:237-242]() |

**Sources:** [docs/specification.mdx:21-242](), [docs/client-implementation/adding-skills-support.mdx:18-30]()

---

# Page: Filesystem-Based Integration

# Filesystem-Based Integration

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



This document describes the integration approach for AI agents that operate within a computer environment with direct filesystem access (bash/unix). This method allows agents to discover, activate, and execute skills through standard shell operations and file manipulation.

For agents without direct filesystem access, see **3.3 Tool-Based Integration**. For the underlying format details, see **2.2 SKILL.md Specification**.

## Overview

In a filesystem-based integration, skills are represented as directories on the local or remote storage [docs/specification.mdx:6-17](). The agent interacts with these skills using standard system commands like `ls`, `cat`, and script interpreters (e.g., `python`, `node`, `uv`, `npx`). This approach leverages the host's existing environment for execution and dependency management [docs/client-implementation/adding-skills-support.mdx:11-12]().

**Sources:** [docs/client-implementation/adding-skills-support.mdx:11-12](), [docs/specification.mdx:6-17]()

## Skill Discovery and Scanning

At session startup, the agent identifies available skills by scanning specific directory scopes. A directory is recognized as a skill if it contains a file named exactly `SKILL.md` [docs/client-implementation/adding-skills-support.mdx:62-67]().

### Recommended Scan Scopes

To ensure interoperability and user convenience, agents should scan the following locations:

| Scope | Path Convention | Purpose |
| :--- | :--- | :--- |
| **Project** | `<project>/.agents/skills/` | Cross-client interoperability within a repo [docs/client-implementation/adding-skills-support.mdx:50-50]() |
| **Project** | `<project>/.<your-client>/skills/` | Client-specific project skills [docs/client-implementation/adding-skills-support.mdx:49-49]() |
| **User** | `~/.agents/skills/` | Global skills shared across all projects [docs/client-implementation/adding-skills-support.mdx:52-52]() |
| **User** | `~/.<your-client>/skills/` | Client-specific global skills [docs/client-implementation/adding-skills-support.mdx:51-51]() |

### Scanning Constraints
To prevent performance degradation in large filesystems (e.g., monorepos), the scanner should:
- Skip directories that won't contain skills, such as `node_modules/` and `.git/` [docs/client-implementation/adding-skills-support.mdx:77-77]().
- Optionally respect `.gitignore` rules to avoid scanning build artifacts [docs/client-implementation/adding-skills-support.mdx:78-78]().
- Set reasonable bounds, such as a max depth of 4-6 levels and a max of 2000 directories [docs/client-implementation/adding-skills-support.mdx:79-79]().

**Sources:** [docs/client-implementation/adding-skills-support.mdx:38-80]()

## Data Flow: Discovery to Prompt

The following diagram illustrates how the system transitions from the physical filesystem into the agent's logical "Code Entity Space" by parsing metadata into a system prompt.

### Discovery and Metadata Extraction
```mermaid
flowchart TD
    subgraph "Filesystem Space"
        DIR["Skill Directory: .agents/skills/pdf-tool/"]
        FILE["SKILL.md"]
    end

    subgraph "Code Entity Space (Parser)"
        PARSE["Parser Logic"]
        FRONT["YAML Frontmatter"]
        BODY["Markdown Body"]
    end

    subgraph "Natural Language Space (Agent Context)"
        PROMPT["System Prompt XML"]
        DESC["Skill Description"]
        NAME["Skill Name"]
    end

    DIR --> FILE
    FILE --> PARSE
    PARSE --> FRONT
    PARSE --> BODY
    
    FRONT -->|extract name| NAME
    FRONT -->|extract description| DESC
    NAME -->|inject into available_skills| PROMPT
    DESC -->|inject into available_skills| PROMPT
```
**Sources:** [docs/client-implementation/adding-skills-support.mdx:103-115](), [docs/specification.mdx:214-223]()

## Progressive Disclosure Implementation

Filesystem agents implement progressive disclosure by strictly controlling when file content is read into the LLM context. This manages the agent's context window efficiently [docs/specification.mdx:214-217]().

| Tier | Content | Filesystem Operation | Context Impact |
| :--- | :--- | :--- | :--- |
| **1. Catalog** | `name`, `description` | `cat SKILL.md` (Partial/Head) | ~100 tokens [docs/specification.mdx:218-218]() |
| **2. Instructions** | Full `SKILL.md` body | `cat SKILL.md` (Full) | < 5000 tokens (recommended) [docs/specification.mdx:219-219]() |
| **3. Resources** | Scripts, References, Assets | `cat`, `python`, `ls`, `npx`, `uv run` | Variable [docs/specification.mdx:220-220]() |

### Activation Mechanism
When an agent determines a skill is relevant based on its `description` [docs/skill-creation/optimizing-descriptions.mdx:7-15](), it must explicitly read the file. In a filesystem-based integration, the agent typically uses a file-reading tool to load the full `SKILL.md` content [docs/client-implementation/adding-skills-support.mdx:12-13]().

**Sources:** [docs/client-implementation/adding-skills-support.mdx:18-31](), [docs/specification.mdx:214-223](), [docs/skill-creation/optimizing-descriptions.mdx:11-18]()

## Execution and Resource Access

Once a skill is activated, the agent follows the instructions in the `SKILL.md` body. These instructions often reference files in subdirectories [docs/specification.mdx:189-213]().

### Relative Path Resolution
All references within `SKILL.md` are relative to the skill's root directory [docs/specification.mdx:226-227](). Agents are encouraged to keep file references one level deep (e.g., `scripts/` or `references/`) [docs/specification.mdx:234-235]().

### Script Runtimes
For filesystem-based agents, several runtimes support self-contained scripts with inline dependency management:
- **Python**: Use `uv run scripts/file.py` to handle [PEP 723](https://peps.python.org/pep-0723/) metadata [docs/skill-creation/using-scripts.mdx:130-151]().
- **Node.js**: Use `npx package@version` for one-off commands [docs/skill-creation/using-scripts.mdx:37-46]().
- **Deno**: Use `deno run scripts/file.ts` for native URL-based imports [docs/skill-creation/using-scripts.mdx:158-172]().

### Resource Interaction Diagram
```mermaid
sequenceDiagram
    participant LLM as "Agent (LLM)"
    participant Shell as "Bash/Shell"
    participant FS as "Filesystem"

    Note over LLM: Matches task to 'pdf-processing'
    LLM->>Shell: cat /path/to/pdf-processing/SKILL.md
    Shell->>FS: Read SKILL.md
    FS-->>LLM: Return full instructions
    
    Note over LLM: Instruction: "Use scripts/extract.py"
    LLM->>Shell: uv run /path/to/pdf-processing/scripts/extract.py input.pdf
    Shell->>FS: Execute Script (Isolated Env)
    FS-->>LLM: Return script output (JSON/Text)
    
    Note over LLM: Instruction: "Read references/REFERENCE.md"
    LLM->>Shell: cat /path/to/pdf-processing/references/REFERENCE.md
    Shell->>FS: Read Documentation
    FS-->>LLM: Return technical details
```
**Sources:** [docs/specification.mdx:189-205](), [docs/specification.mdx:224-235](), [docs/skill-creation/best-practices.mdx:86-91](), [docs/skill-creation/using-scripts.mdx:145-151]()

## Key Implementation Considerations

### Handling Collisions
If two skills share the same `name`, agents apply a deterministic precedence rule. The universal convention is that **project-level skills override user-level skills** [docs/client-implementation/adding-skills-support.mdx:83-88]().

### Trust Boundaries
Because project-level skills can be part of an untrusted repository, agents should implement a **trust check** before loading or executing skills found in a project directory. This prevents untrusted code from silently injecting instructions or running malicious scripts [docs/client-implementation/adding-skills-support.mdx:89-92]().

### Directory Structure Requirements
A valid skill directory must follow the structure defined in the specification [docs/specification.mdx:6-17]():
- `SKILL.md`: Required root file containing metadata and instructions [docs/specification.mdx:12-12]().
- `scripts/`: Optional directory for executable code [docs/specification.mdx:13-13]().
- `references/`: Optional directory for additional documentation [docs/specification.mdx:14-14]().
- `assets/`: Optional directory for static resources like templates [docs/specification.mdx:15-15]().

**Sources:** [docs/client-implementation/adding-skills-support.mdx:83-92](), [docs/specification.mdx:6-17]()

---
**Sources:**
- [docs/specification.mdx:6-17]()
- [docs/specification.mdx:189-213]()
- [docs/specification.mdx:214-235]()
- [docs/client-implementation/adding-skills-support.mdx:11-13]()
- [docs/client-implementation/adding-skills-support.mdx:18-31]()
- [docs/client-implementation/adding-skills-support.mdx:38-80]()
- [docs/client-implementation/adding-skills-support.mdx:83-92]()
- [docs/client-implementation/adding-skills-support.mdx:103-115]()
- [docs/skill-creation/best-practices.mdx:86-91]()
- [docs/skill-creation/optimizing-descriptions.mdx:7-18]()
- [docs/skill-creation/using-scripts.mdx:37-46]()
- [docs/skill-creation/using-scripts.mdx:130-172]()

---

# Page: Tool-Based Integration

# Tool-Based Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/client-implementation/adding-skills-support.mdx](docs/client-implementation/adding-skills-support.mdx)
- [docs/skill-creation/best-practices.mdx](docs/skill-creation/best-practices.mdx)
- [docs/skill-creation/optimizing-descriptions.mdx](docs/skill-creation/optimizing-descriptions.mdx)
- [docs/specification.mdx](docs/specification.mdx)

</details>



This document describes how agents without direct filesystem access integrate Agent Skills support through custom tool implementations. Tool-based agents cannot execute shell commands like `ls` or `cat` directly on the host, so they must provide alternative mechanisms for skill activation and resource access. For agents with bash/unix environment access, see [Filesystem-Based Integration](). For the general integration requirements all agents must implement, see [Integration Requirements]().

**Sources:** [docs/client-implementation/adding-skills-support.mdx:9-14]()

## Purpose and Scope

Tool-based integration is designed for agents operating in constrained or managed environments:
- Web-based AI assistants without a terminal interface.
- Sandboxed environments where filesystem operations are restricted to specific APIs.
- Platforms where custom tool definition is the primary extensibility mechanism.
- Agents that prefer explicit tool invocation over raw shell commands for better observability.

The agent developer must implement custom tools that allow the model to trigger skill activation and access bundled resources. The specific tool names, parameters, and behavior are implementation-defined but should follow the progressive disclosure pattern.

**Sources:** [docs/client-implementation/adding-skills-support.mdx:11-14](), [docs/client-implementation/adding-skills-support.mdx:18-31]()

## Architecture Overview

Tool-based agents replace direct file reading with structured tool calls. The following diagram shows how a tool-based agent bridges the gap between the Natural Language Space (User Intent) and the Code Entity Space (Skill Assets).

### From Intent to Skill Execution
Title: "Tool-Based Skill Interaction Flow"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        ["USER_REQ"] --> ["MODEL_DECISION"]
        ["USER_REQ"] ["User Request:<br/>'Process this PDF'"]
        ["MODEL_DECISION"] ["Model identifies<br/>'pdf-processing' skill"]
    end
    
    subgraph "AgentIntegrationLayer"
        ["TOOL_REGISTRY"] ["Tool Registry"]
        ["ACTIVATE"] ["activate_skill"]
        ["READ_REF"] ["read_reference"]
        ["EXEC_SCRIPT"] ["execute_script"]
    end
    
    subgraph "CodeEntitySpace"
        ["SKILL_DIR"] ["pdf-processing/"]
        ["SKILL_MD"] ["SKILL.md"]
        ["REF_DIR"] ["references/"]
        ["SCRIPT_DIR"] ["scripts/"]
    end
    
    ["MODEL_DECISION"] -->|"Call Tool"| ["ACTIVATE"]
    ["MODEL_DECISION"] -->|"Call Tool"| ["READ_REF"]
    
    ["ACTIVATE"] -->|"Read Body"| ["SKILL_MD"]
    ["READ_REF"] -->|"Read File"| ["REF_DIR"]
    ["EXEC_SCRIPT"] -->|"Run Code"| ["SCRIPT_DIR"]
    
    ["TOOL_REGISTRY"] -.-> ["ACTIVATE"]
    ["TOOL_REGISTRY"] -.-> ["READ_REF"]
    ["TOOL_REGISTRY"] -.-> ["EXEC_SCRIPT"]
```
**Sources:** [docs/client-implementation/adding-skills-support.mdx:18-31](), [docs/specification.mdx:6-17]()

## Required Tool Implementations

To support the full lifecycle of a skill, an agent should implement tools corresponding to the tiers of progressive disclosure.

| Tier | Tool Purpose | Parameters | Returns |
| :--- | :--- | :--- | :--- |
| **Activation** | Load full instructions | `skill_name: str` | `SKILL.md` body content (Markdown) |
| **Discovery** | Read reference file | `skill_name: str`, `file: str` | Content of file in `references/` |
| **Resource** | Read asset file | `skill_name: str`, `file: str` | Content of file in `assets/` |
| **Execution** | Execute script | `skill_name: str`, `script: str` | Stdout/Stderr from `scripts/` |

**Sources:** [docs/client-implementation/adding-skills-support.mdx:22-26](), [docs/specification.mdx:187-213]()

### Tool Implementation Details

#### The `activate_skill` Tool
This tool transitions the agent from Tier 1 (Metadata) to Tier 2 (Instructions). When the model's router identifies a relevant skill from the system prompt, it invokes this tool to ingest the specific "how-to" guide.

- **Input**: The `name` field from the skill's YAML frontmatter [docs/specification.mdx:27-27]().
- **Logic**: The agent locates the `SKILL.md` file, parses the YAML frontmatter [docs/client-implementation/adding-skills-support.mdx:107-114](), and returns only the Markdown body content to the model [docs/specification.mdx:176-178]().

#### The `read_reference` and `read_asset` Tools
These tools support Tier 3 (Resources). They prevent context bloat by allowing the model to pull in supplementary data (like `REFERENCE.md` or `FORMS.md`) only when the primary instructions require it [docs/specification.mdx:198-205]().

**Sources:** [docs/specification.mdx:214-223]()

## Skill Activation Workflow

The following sequence diagram maps the internal logic of a tool-based agent during a multi-step task.

### Sequence of Progressive Disclosure
Title: "Tool-Based Activation Sequence"
```mermaid
sequenceDiagram
    participant U as "User"
    participant M as "Model"
    participant T as "Tools (activate_skill)"
    participant S as "Storage (SKILL.md)"

    U->>M: "I need to fill out a PDF form"
    Note over M: Scans available_skills in prompt
    M->>T: activate_skill("pdf-processing")
    T->>S: Read SKILL.md
    S-->>T: YAML + Markdown content
    T-->>M: Markdown instructions only
    Note over M: Instructions say: "Read references/FORMS.md"
    M->>T: read_reference("pdf-processing", "FORMS.md")
    T-->>M: Form field schema
    M-->>U: "I'm ready to fill the form..."
```
**Sources:** [docs/client-implementation/adding-skills-support.mdx:18-31](), [docs/specification.mdx:214-223]()

## System Prompt Metadata

For tool-based agents, the system prompt must include the skill catalog (Tier 1). Unlike filesystem-based agents, tool-based agents do not necessarily need to provide the absolute path to the model, as the `skill_name` acts as the unique identifier for the custom tools.

```xml
<available_skills>
  <skill>
    <name>pdf-processing</name>
    <description>Extract PDF text, fill forms, merge files. Use when handling PDFs.</description>
  </skill>
</available_skills>
```

**Sources:** [docs/client-implementation/adding-skills-support.mdx:22-26](), [docs/specification.mdx:38-41]()

## Handling Optional Directories

The agent's tool implementations must resolve relative paths defined in the `SKILL.md` body to the actual storage location [docs/specification.mdx:224-235]().

1. **Scripts**: Files in `scripts/` should be executed using the appropriate runtime (Python, Node, or Bash) as supported by the agent implementation [docs/specification.mdx:189-196]().
2. **References**: Files in `references/` are intended for reading and context injection [docs/specification.mdx:198-206]().
3. **Assets**: Static files in `assets/` (templates, images, data) [docs/specification.mdx:208-213]().

**Sources:** [docs/specification.mdx:187-213]()

## Security and Trust

In tool-based integrations, the agent developer acts as a gatekeeper for execution and data access.

- **Project-level skills**: If the agent is operating on a remote or freshly cloned repository, it should verify if the user trusts the repository before allowing `activate_skill` to load instructions [docs/client-implementation/adding-skills-support.mdx:89-92]().
- **Allowed Tools**: Agents should respect the `allowed-tools` field in the frontmatter to restrict which host-level tools a skill is permitted to invoke [docs/specification.mdx:163-174]().

**Sources:** [docs/client-implementation/adding-skills-support.mdx:89-92](), [docs/specification.mdx:32-32]()

---

# Page: System Prompt Injection

# System Prompt Injection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/client-implementation/adding-skills-support.mdx](docs/client-implementation/adding-skills-support.mdx)
- [docs/skill-creation/best-practices.mdx](docs/skill-creation/best-practices.mdx)
- [docs/skill-creation/optimizing-descriptions.mdx](docs/skill-creation/optimizing-descriptions.mdx)
- [docs/specification.mdx](docs/specification.mdx)
- [skills-ref/README.md](skills-ref/README.md)

</details>



## Purpose and Scope

This page documents the technical implementation of injecting Agent Skills metadata into an AI agent's system prompt. This mechanism is the primary driver for the **Discovery** phase of the progressive disclosure model, allowing the model to identify relevant skills from a large catalog without the overhead of loading full instructions for every available skill [docs/specification.mdx:214-221]().

For the high-level theory behind this approach, see **2.3 Progressive Disclosure Model**. For implementation details on scanning and parsing, see **3.1 Integration Requirements**.

---

## Overview

System prompt injection occurs during agent initialization. Instead of providing the full contents of every `SKILL.md` file, the agent client extracts only the `name` and `description` from the YAML frontmatter of discovered skills [docs/client-implementation/adding-skills-support.mdx:20-31](). These snippets are then formatted into a structured block (typically XML) and appended to the system prompt.

This approach ensures that:
1. The model is aware of all available capabilities [docs/client-implementation/adding-skills-support.mdx:28-30]().
2. Initial context usage remains low (approx. 100 tokens per skill) [docs/specification.mdx:218]().
3. The model has a "hook" (the file path or a tool call) to request the full instructions when needed [docs/client-implementation/adding-skills-support.mdx:12-13]().

**Sources:** [docs/specification.mdx:214-221](), [docs/client-implementation/adding-skills-support.mdx:18-31]()

---

## XML Format Specification

While the Agent Skills standard is model-agnostic, the reference implementation and best practices are optimized for XML-tag-aware models like Anthropic's Claude [skills-ref/README.md:89-91]().

### The `<available_skills>` Block

The recommended structure for injecting skills into a system prompt uses the following hierarchy, as demonstrated in the `skills-ref` documentation [skills-ref/README.md:93-107]():

```xml
<available_skills>
  <skill>
    <name>skill-name</name>
    <description>What this skill does and when to use it</description>
    <location>/absolute/path/to/skill-directory/SKILL.md</location>
  </skill>
</available_skills>
```

### Schema Elements

| Element | Source | Requirement | Role |
| :--- | :--- | :--- | :--- |
| `<name>` | `SKILL.md` frontmatter | Required | Unique identifier (1-64 chars, lowercase/hyphens) [docs/specification.mdx:27](). |
| `<description>` | `SKILL.md` frontmatter | Required | Trigger text (1-1024 chars) used by the model for task matching [docs/specification.mdx:28](). |
| `<location>` | Filesystem path | Conditional | The path used by the agent to find and read the full instructions [skills-ref/README.md:109-110](). |

**Sources:** [docs/specification.mdx:25-32](), [docs/client-implementation/adding-skills-support.mdx:103-115](), [skills-ref/README.md:93-110]()

---

## Data Flow: From Frontmatter to Prompt

The following diagram bridges the **Natural Language Space** (the skill author's Markdown) to the **Code Entity Space** (the parsed metadata and final prompt string).

```mermaid
graph TD
    subgraph "Skill_Directory_Filesystem"
        SKILL_FILE["SKILL.md"]
    end

    subgraph "Code_Entity_Space_Parser_Logic"
        PARSER["read_properties()"]
        PROPS["SkillProperties_Object<br/>(name, description)"]
        TO_PROMPT["to_prompt()_Function"]
    end

    subgraph "System_Prompt_String_Buffer"
        XML_BLOCK["&quot;&lt;available_skills&gt;<br/>  &lt;skill&gt;...&lt;/skill&gt;<br/>&lt;/available_skills&gt;&quot;"]
    end

    SKILL_FILE -- "Read File" --> PARSER
    PARSER -- "Extract YAML" --> PROPS
    PROPS -- "List of SkillProperties" --> TO_PROMPT
    TO_PROMPT -- "XML Serialization" --> XML_BLOCK
```

**Diagram: Metadata Extraction and Prompt Serialization Flow**

**Sources:** [skills-ref/README.md:69-87](), [docs/client-implementation/adding-skills-support.mdx:103-115]()

---

## Implementation via `skills-ref`

The `skills-ref` reference library provides the standard implementation for this injection logic [skills-ref/README.md:3-6]().

### CLI Generation
The `to-prompt` command automates the generation of the XML block for one or more skill directories. This is useful for testing how skills will appear to the model [skills-ref/README.md:65-67]().

### Python API Integration
In a Python-based agent client, the `to_prompt` function is used to build the system message dynamically [skills-ref/README.md:84-87]():

```python
from pathlib import Path
from skills_ref import to_prompt

# 1. Discover skill paths
skill_paths = [Path("./skills/pdf-processing"), Path("./skills/data-analysis")]

# 2. Generate the XML block
available_skills_xml = to_prompt(skill_paths)

# 3. Inject into system prompt
system_prompt = f"You are a helpful assistant.\n\n{available_skills_xml}"
```
**Sources:** [skills-ref/README.md:69-87]()

---

## Integration Patterns

The content of the `<location>` element and the model's behavior change based on the agent's architecture [docs/client-implementation/adding-skills-support.mdx:9-14]().

### 1. Filesystem-Based (Bash/Unix)
For agents with direct shell access, the `<location>` provides the path. The model is instructed to read that path when it needs the full instructions [docs/client-implementation/adding-skills-support.mdx:11-12]().

### 2. Tool-Based (Sandboxed)
For agents in restricted environments (cloud-hosted or sandboxed), discovery might happen via a remote registry or static assets [docs/client-implementation/adding-skills-support.mdx:95-99](). The agent might provide a dedicated tool to load skill content programmatically [docs/client-implementation/adding-skills-support.mdx:12-13]().

**Sources:** [docs/client-implementation/adding-skills-support.mdx:9-15](), [docs/client-implementation/adding-skills-support.mdx:93-101]()

---

## Lifecycle: Discovery to Activation

The diagram below illustrates how the injected metadata in the system prompt enables the transition from the Discovery phase to the Activation phase.

```mermaid
sequenceDiagram
    participant User
    participant Agent_Client
    participant LLM
    participant Filesystem

    Note over Agent_Client, Filesystem: Phase 1: Discovery (Startup)
    Agent_Client->>Filesystem: Scan directories (e.g. .agents/skills/)
    Filesystem-->>Agent_Client: List of skill directories
    Agent_Client->>Agent_Client: "to_prompt([skill_paths])"
    Agent_Client->>LLM: System Prompt with &lt;available_skills&gt;

    Note over User, LLM: Phase 2: Activation (Runtime)
    User->>LLM: "Merge these two PDF files."
    LLM->>LLM: Match "PDF" to description in &lt;available_skills&gt;
    LLM->>Agent_Client: Read file from &lt;location&gt;
    Agent_Client->>Filesystem: Read full SKILL.md body
    Filesystem-->>LLM: Full Instructions & Examples
    LLM->>User: Follows instructions to perform task
```

**Diagram: The Role of System Prompt Injection in Skill Activation**

**Sources:** [docs/specification.mdx:214-221](), [docs/client-implementation/adding-skills-support.mdx:18-31](), [docs/skill-creation/optimizing-descriptions.mdx:11-18]()

---

## Token and Performance Optimization

To maintain agent performance as the number of skills grows, clients and authors should adhere to these constraints:

*   **Description Calibration:** Use imperative phrasing and focus on user intent [docs/skill-creation/optimizing-descriptions.mdx:21-26]().
*   **Context Parsimony:** Add what the agent lacks, omit what it knows [docs/skill-creation/best-practices.mdx:50-54]().
*   **Metadata Overhead:** The `name` and `description` fields are loaded at startup for all skills, targeting ~100 tokens per skill [docs/specification.mdx:218]().
*   **Size Limits:** The `description` field is limited to 1024 characters [docs/specification.mdx:28]().

**Sources:** [docs/specification.mdx:91-108](), [docs/skill-creation/best-practices.mdx:48-54](), [docs/skill-creation/optimizing-descriptions.mdx:21-26]()

---

# Page: Skill Creation Guide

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

# Page: Quickstart

# Quickstart

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/clients.mdx](docs/clients.mdx)
- [docs/docs.json](docs/docs.json)
- [docs/skill-creation/evaluating-skills.mdx](docs/skill-creation/evaluating-skills.mdx)
- [docs/skill-creation/quickstart.mdx](docs/skill-creation/quickstart.mdx)
- [docs/skill-creation/using-scripts.mdx](docs/skill-creation/using-scripts.mdx)
- [docs/snippets/ClientShowcase.jsx](docs/snippets/ClientShowcase.jsx)

</details>



This guide provides a step-by-step walkthrough for creating your first Agent Skill. You will build a "Dice Roller" skill that enables an AI agent to generate random numbers using terminal commands. By the end of this guide, you will understand how to structure a skill directory, write the `SKILL.md` file, and verify its discovery by a compatible agent.

## Prerequisites

To follow this guide, you should have a compatible agent environment. While Agent Skills is an open standard, the following tools are recommended for initial verification:
*   **VS Code** with the **GitHub Copilot** extension [docs/skill-creation/quickstart.mdx:10-10]().
*   Access to **Agent Mode** within the Copilot Chat panel [docs/skill-creation/quickstart.mdx:51-51]().

## 1. Directory Setup

An Agent Skill is defined as a directory containing a mandatory `SKILL.md` file [docs/skill-creation/quickstart.mdx:18-18](). Agents typically scan specific paths to discover these skills.

1.  Navigate to your project root.
2.  Create the standard discovery directory: `.agents/skills/`.
3.  Create a unique subdirectory for your skill: `roll-dice/`.
4.  Create the specification file: `SKILL.md`.

**Target Path:** `.agents/skills/roll-dice/SKILL.md` [docs/skill-creation/quickstart.mdx:18-18]().

## 2. Writing the SKILL.md

The `SKILL.md` file consists of two primary sections: YAML frontmatter for discovery and a Markdown body for execution instructions.

### Frontmatter (Discovery Metadata)
The frontmatter tells the agent *what* the skill is and *when* to use it.
*   **`name`**: A short identifier for the skill. It must match the folder name [docs/skill-creation/quickstart.mdx:43-43]().
*   **`description`**: The trigger logic. The agent uses this to decide whether to activate the skill based on the user's prompt [docs/skill-creation/quickstart.mdx:44-44]().

### Body (Execution Instructions)
The body contains the specific procedures, code snippets, or commands the agent should follow once the skill is activated [docs/skill-creation/quickstart.mdx:45-45]().

### Implementation Example
Copy the following content into your `.agents/skills/roll-dice/SKILL.md`:

```markdown
---
name: roll-dice
description: Roll dice using a random number generator. Use when asked to roll a die (d6, d20, etc.), roll dice, or generate a random dice roll.
---

To roll a die, use the following command that generates a random number from 1
to the given number of sides:

```bash
echo $((RANDOM % <sides> + 1))
```

```powershell
Get-Random -Minimum 1 -Maximum (<sides> + 1)
```

Replace `<sides>` with the number of sides on the die (e.g., 6 for a standard
die, 20 for a d20).
```
[docs/skill-creation/quickstart.mdx:20-39]()

Sources: [docs/skill-creation/quickstart.mdx:18-45]()

## 3. Data Flow and Progressive Disclosure

Agent Skills utilize a **Progressive Disclosure** model to manage the agent's context window efficiently [docs/skill-creation/quickstart.mdx:71-71](). Instead of loading every instruction for every skill at once, the agent follows a three-step lifecycle.

### Skill Lifecycle Diagram
The following diagram illustrates the transition from Natural Language triggers to the execution of code entities (scripts/commands).

**Skill Activation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User: 'Roll a d20'"]
        Match["Agent matches Prompt to SKILL.md 'description'"]
    end

    subgraph "Code Entity Space"
        Discovery["Agent scans .agents/skills/"]
        Metadata["Read SKILL.md Frontmatter (name, description)"]
        Activation["Load full SKILL.md Body into Context"]
        Execution["Execute Bash/PowerShell Command"]
    end

    UserPrompt --> Discovery
    Discovery --> Metadata
    Metadata --> Match
    Match --> Activation
    Activation --> Execution
```
Sources: [docs/skill-creation/quickstart.mdx:61-71]()

## 4. Verification

To verify that the agent has correctly indexed your new skill:

1.  **Check Discovery**: In your agent's chat interface (e.g., VS Code Copilot Chat in Agent Mode), type `/skills` [docs/skill-creation/quickstart.mdx:52-52]().
2.  **Confirm Visibility**: Ensure `roll-dice` appears in the list of available skills.
3.  **Test Triggering**: Send a prompt such as **"Roll a d20"** [docs/skill-creation/quickstart.mdx:53-53]().
4.  **Observe Execution**: The agent should identify the skill via the description, load the instructions, and attempt to run the terminal command (e.g., `echo $((RANDOM % 20 + 1))`) [docs/skill-creation/quickstart.mdx:55-55]().

### Verification Logic Diagram
This diagram bridges the user's intent to the specific file system entities that satisfy the request.

**Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Intent"
        Intent["'I need a random number'"]
    end

    subgraph "File System Entities"
        Folder[".agents/skills/roll-dice/"]
        File["SKILL.md"]
        Logic["Bash/PowerShell Code Block"]
    end

    Intent -- "Triggers via Description" --> File
    File -- "Contained in" --> Folder
    File -- "Defines" --> Logic
```
Sources: [docs/skill-creation/quickstart.mdx:18-45](), [docs/skill-creation/quickstart.mdx:61-71]()

## 5. Extending Skills with Scripts

While the quickstart uses inline shell commands, complex skills often bundle executable scripts in a `scripts/` directory [docs/skill-creation/using-scripts.mdx:7-7](). 

### Script Integration Example
If you were to move the dice logic into a Python script:
1. Create `.agents/skills/roll-dice/scripts/roll.py`.
2. Reference it in `SKILL.md`:
   ```markdown
   Run the script to roll:
   ```bash
   python3 scripts/roll.py --sides 20
   ```
   ```
[docs/skill-creation/using-scripts.mdx:102-116]()

## 6. Summary Table

| Component | Purpose | Location/Requirement |
| :--- | :--- | :--- |
| **Skill Directory** | Root container for the skill | `.agents/skills/<skill-name>/` [docs/skill-creation/quickstart.mdx:18-18]() |
| **`SKILL.md`** | Core definition file | Must be in the skill directory root [docs/skill-creation/quickstart.mdx:18-18]() |
| **Frontmatter** | Metadata for discovery | YAML block at the top of `SKILL.md` [docs/skill-creation/quickstart.mdx:21-24]() |
| **Body** | Step-by-step instructions | Markdown content below frontmatter [docs/skill-creation/quickstart.mdx:26-39]() |
| **Trigger** | User prompt matching | Controlled by the `description` field [docs/skill-creation/quickstart.mdx:44-44]() |

Sources: [docs/skill-creation/quickstart.mdx:18-45](), [docs/skill-creation/using-scripts.mdx:7-7]()

---

# Page: Best Practices

# Best Practices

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



This page documents authoring best practices for creating high-quality Agent Skills. It focuses on technical strategies for grounding skills in real expertise, managing agent context efficiently, and implementing iterative loops to ensure reliability.

## Core Philosophy: Expertise over Generality

A common pitfall is relying on an LLM's general training data to generate a skill. This results in vague instructions that fail to capture the nuances of specific APIs, project conventions, or edge cases [docs/skill-creation/best-practices.mdx:7-11](). Effective skills are grounded in real expertise.

### Data Synthesis Procedures
To create a high-value skill, authors should follow these procedures:

1.  **Extract from Hands-on Tasks**: Perform the task manually in conversation with an agent. Note the specific sequence of actions, corrections made to the agent's initial approach, and the exact input/output formats encountered [docs/skill-creation/best-practices.mdx:13-21]().
2.  **Synthesize from Project Artifacts**: Feed existing technical debt or knowledge into the skill. High-quality sources include internal runbooks, API schemas, version control history (specifically patches/fixes), and real-world failure cases [docs/skill-creation/best-practices.mdx:22-33]().

### Skill Refinement Loop
The following diagram illustrates the recommended "Plan-Validate-Execute" loop for skill development, bridging the gap between natural language requirements and code execution.

**Skill Iteration Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        [A_User_Intent_Expertise] --> [B_Draft_SKILL_md]
        [B_Draft_SKILL_md] --> [C_Trigger_Eval_Queries_eval_queries_json]
    end

    subgraph "CodeEntitySpace"
        [C_Trigger_Eval_Queries_eval_queries_json] --> [D_Agent_Client_e_g_Claude_Code]
        [D_Agent_Client_e_g_Claude_Code] --> [E_Discovery_read_properties]
        [E_Discovery_read_properties] --> [F_Activation_to_prompt]
        [F_Activation_to_prompt] --> [G_Execution_bash_python_scripts]
    end

    [G_Execution_bash_python_scripts] --> [H_evals_evals_json_Assertions]
    [H_evals_evals_json_Assertions] --> [I_benchmark_json_Results]
    [I_benchmark_json_Results] -->| "Refine Instructions" | [B_Draft_SKILL_md]
```
Sources: [docs/skill-creation/best-practices.mdx:34-44](), [docs/client-implementation/adding-skills-support.mdx:107-115](), [docs/skill-creation/optimizing-descriptions.mdx:11-18](), [docs/skill-creation/optimizing-descriptions.mdx:32-37](), [docs/skill-creation/evaluating-skills.mdx:81-84]()

## Context Parsimony

Once a skill activates, its full body is loaded into the agent's context window. Every token in `SKILL.md` competes for the agent's attention [docs/skill-creation/best-practices.mdx:46-49]().

### The "Omit what it knows" Rule
Do not explain general concepts (e.g., how HTTP works or what a PDF is). Focus exclusively on project-specific conventions and non-obvious procedures [docs/skill-creation/best-practices.mdx:50-53]().

| Bad (Verbose) | Good (Parsimonious) |
| :--- | :--- |
| "PDFs are a common format containing text..." | "Use pdfplumber for text extraction." |
| "Handle errors by checking status codes..." | "If API returns 429, retry with exponential backoff." |

Sources: [docs/skill-creation/best-practices.mdx:54-77]()

### Progressive Disclosure Implementation
For skills requiring extensive reference material, use a tiered loading strategy. Keep the core `SKILL.md` under 500 lines (recommended < 5,000 tokens) and move details to the `references/` directory [docs/specification.mdx:214-223](), [docs/skill-creation/best-practices.mdx:86-91]().

**Context Loading Architecture**
```mermaid
sequenceDiagram
    participant Agent
    participant FS as "Filesystem (.agents/skills/)"
    
    Note over Agent, FS: "Discovery Phase (Tier 1)"
    Agent->>FS: "Scan SKILL.md frontmatter (name, description)"
    
    Note over Agent, FS: "Activation Phase (Tier 2)"
    Agent->>FS: "Read full SKILL.md body"
    
    Note over Agent, FS: "Execution Phase (Tier 3)"
    Agent->>Agent: "Follows instruction: Read references/api-errors.md"
    Agent->>FS: "Read references/api-errors.md"
```
Sources: [docs/skill-creation/best-practices.mdx:90-91](), [docs/specification.mdx:214-223](), [docs/client-implementation/adding-skills-support.mdx:18-31]()

## Calibrating Control

Match the specificity of instructions to the fragility of the task. 

*   **Freedom**: Use descriptive language ("Check for SQL injection") when multiple approaches are valid and the task tolerates variation. Explaining *why* can be more effective than rigid directives for flexible tasks [docs/skill-creation/best-practices.mdx:96-107]().
*   **Prescriptive**: Use strict, stepwise instructions and code blocks when operations are fragile, consistency matters, or a specific sequence must be followed [docs/skill-creation/best-practices.mdx:109-110]().

### Agentic Script Design
When bundling scripts in `scripts/`, follow these practices:
*   **Self-Containment**: Scripts should be self-contained or clearly document dependencies [docs/specification.mdx:191-197](). Use [PEP 723](https://peps.python.org/pep-0723/) for Python with `uv run` or `npx`/`deno` for JavaScript to handle dependencies automatically [docs/skill-creation/using-scripts.mdx:129-156]().
*   **Relative Pathing**: Always reference scripts using relative paths from the skill root (e.g., `scripts/extract.py`). The agent resolves these relative to the `SKILL.md` location [docs/specification.mdx:226-235](), [docs/skill-creation/using-scripts.mdx:89-91]().

## Evaluation and Validation

Reliability is achieved through structured evaluations and description optimization.

### Designing Test Cases
A robust evaluation suite should include:
*   **Should-trigger queries**: Test if the `description` field in the YAML frontmatter correctly activates the skill for relevant tasks [docs/skill-creation/optimizing-descriptions.mdx:41-50]().
*   **Near-miss queries**: Queries that share keywords (e.g., "CSV") but require different tools (e.g., "Postgres"), testing the precision of the description [docs/skill-creation/optimizing-descriptions.mdx:53-65]().
*   **Trigger Rate**: Run queries multiple times (e.g., 3 runs) to account for LLM non-determinism and calculate a success percentage [docs/skill-creation/optimizing-descriptions.mdx:85-91]().

### Benchmarking ROI
Run test cases twice: once with the skill and once without (baseline) [docs/skill-creation/evaluating-skills.mdx:48-50](). Record the following to ensure the skill provides a positive ROI on context and time:
*   `total_tokens`: Total context consumed [docs/skill-creation/evaluating-skills.mdx:116-121]().
*   `duration_ms`: Time to completion [docs/skill-creation/evaluating-skills.mdx:116-121]().
*   `grading.json`: Results of specific quality checks (assertions) [docs/skill-creation/evaluating-skills.mdx:67-71]().

Sources: [docs/skill-creation/optimizing-descriptions.mdx:1-18](), [docs/specification.mdx:238-242](), [docs/skill-creation/evaluating-skills.mdx:48-50]()

---

# Page: Optimizing Descriptions

# Optimizing Descriptions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/client-implementation/adding-skills-support.mdx](docs/client-implementation/adding-skills-support.mdx)
- [docs/skill-creation/best-practices.mdx](docs/skill-creation/best-practices.mdx)
- [docs/skill-creation/optimizing-descriptions.mdx](docs/skill-creation/optimizing-descriptions.mdx)
- [docs/specification.mdx](docs/specification.mdx)

</details>



This page explains how to craft and refine the `description` field in a `SKILL.md` file to ensure skills trigger reliably. It covers the technical mechanics of skill activation, the methodology for testing trigger rates, and iterative refinement using "near-miss" test cases and train/validation split methodology.

## How Skill Triggering Works

The Agent Skills framework utilizes a **progressive disclosure** model to manage the agent's context window efficiently [docs/client-implementation/adding-skills-support.mdx:18-20]().

1.  **Discovery**: At session startup, the agent scans registered skill directories [docs/client-implementation/adding-skills-support.mdx:32-34](). It parses the YAML frontmatter of each `SKILL.md` file, extracting specifically the `name` and `description` fields [docs/client-implementation/adding-skills-support.mdx:109-112]().
2.  **Activation**: The agent compares the user's prompt against the available descriptions. At this stage, only the `name` and `description` (approx. 100 tokens) are in context [docs/specification.mdx:218-218](). If a match is found, the agent "activates" the skill by loading the full Markdown body (Instructions) into the active context [docs/specification.mdx:219-219]().
3.  **Execution**: The agent follows the detailed instructions provided in the body and may load additional **Resources** (scripts, references, assets) as needed [docs/specification.mdx:220-220]().

Because the full instructions are hidden until activation, the `description` field carries the entire burden of triggering the skill [docs/skill-creation/optimizing-descriptions.mdx:15-15](). Agents typically consult skills for tasks requiring specialized knowledge beyond their base capabilities [docs/skill-creation/optimizing-descriptions.mdx:17-17]().

### Triggering Data Flow

The following diagram illustrates how the description acts as the gatekeeper between the discovery phase and the execution phase within the agent's logic.

**Natural Language Space to Code Entity Space: Skill Activation**
```mermaid
sequenceDiagram
    participant U as "User Prompt (Natural Language)"
    participant A as "Agent Client (e.g. Claude Code)"
    participant FM as "SKILL.md Frontmatter (YAML)"
    participant BD as "SKILL.md Body (Markdown)"

    U->>A: "Process this PDF for me"
    A->>FM: "read_properties() -> SkillProperties"
    Note over A,FM: "Matches 'description' field?"
    FM-->>A: "Match Found"
    A->>BD: "to_prompt() -> Full Instructions"
    BD-->>A: "Skill Instructions Loaded"
    A->>U: "Executes task via tool_use"
```
Sources: [docs/skill-creation/optimizing-descriptions.mdx:11-17](), [docs/client-implementation/adding-skills-support.mdx:20-30](), [docs/specification.mdx:214-222]()

## Designing Trigger Eval Queries

To optimize a description, authors should develop a suite of approximately 20 evaluation queries [docs/skill-creation/optimizing-descriptions.mdx:39-39](). These queries are categorized into two types:

### 1. Should-Trigger Queries
These test the breadth and clarity of the description. They should vary by:
*   **Phrasing**: Mix formal requests with casual language and typos [docs/skill-creation/optimizing-descriptions.mdx:45-45]().
*   **Explicitness**: Some should name the domain (e.g., "analyze this CSV"), while others should only describe the goal (e.g., "my boss wants a chart from this data file") [docs/skill-creation/optimizing-descriptions.mdx:46-46]().
*   **Complexity**: Include single-step tasks and tasks where the skill is just one part of a larger workflow [docs/skill-creation/optimizing-descriptions.mdx:48-48]().
*   **Realism**: Include file paths, personal context, and specific details like column names [docs/skill-creation/optimizing-descriptions.mdx:68-73]().

### 2. Should-Not-Trigger Queries (Near-Misses)
The most critical tests are **near-misses**—prompts that share keywords with the skill but require a different capability [docs/skill-creation/optimizing-descriptions.mdx:52-54]().

| Skill Type | Near-Miss Example | Why it shouldn't trigger |
| :--- | :--- | :--- |
| **CSV Analysis** | "Update formulas in my Excel budget" | Needs Excel editing, not CSV processing [docs/skill-creation/optimizing-descriptions.mdx:63-63]() |
| **CSV Analysis** | "Write a script to upload CSV to Postgres" | Needs Database ETL, not analysis [docs/skill-creation/optimizing-descriptions.mdx:64-64]() |

Sources: [docs/skill-creation/optimizing-descriptions.mdx:28-74]()

## Testing and Iteration

### The Trigger Rate Concept
Model behavior is nondeterministic. A single test run is insufficient to determine if a description is well-calibrated. Authors should run each query multiple times (e.g., 3 runs) to calculate a **trigger rate** [docs/skill-creation/optimizing-descriptions.mdx:87-88]().

*   **Target for Should-Trigger**: Rate > 0.5 [docs/skill-creation/optimizing-descriptions.mdx:89-89]().
*   **Target for Should-Not-Trigger**: Rate < 0.5 [docs/skill-creation/optimizing-descriptions.mdx:89-90]().

### Iterative Refinement Methodology
To avoid "overfitting" a description to a specific set of test cases, use a split methodology:
1.  **Train Set**: Use a subset of queries to identify gaps and refine the description [docs/skill-creation/optimizing-descriptions.mdx:114-114]().
2.  **Validation Set**: Test the refined description against a separate "held-out" set of queries to ensure improvements generalize to new prompts [docs/skill-creation/optimizing-descriptions.mdx:115-115]().

**Trigger Rate Evaluation Logic**
```mermaid
graph TD
    Start["Start Eval Loop"] --> Load["Load eval_queries.json"]
    Load --> Split["Split into Train/Validation Sets"]
    Split --> Loop["For each Query in Train Set"]
    Loop --> SubLoop["Repeat N times (e.g., 3)"]
    SubLoop --> Invoke["Invoke Agent (e.g. via CLI)"]
    Invoke --> Check["Check tool_use/logs for Skill activation"]
    Check --> Result{"Skill Triggered?"}
    Result -- "Yes" --> Inc["Increment Trigger Count"]
    Result -- "No" --> Next["Next Run"]
    Inc --> Next
    Next --> EndSub{"Finished N runs?"}
    EndSub -- "No" --> SubLoop
    EndSub -- "Yes" --> Calc["Calculate Trigger Rate (Count / N)"]
    Calc --> Validate{"Rate matches should_trigger?"}
    Validate -- "Fail" --> Refine["Refine 'description' in SKILL.md"]
    Validate -- "Pass" --> NextQuery["Move to next Query"]
    Refine --> Start
    NextQuery --> FinalVal["Final Check against Validation Set"]
```
Sources: [docs/skill-creation/optimizing-descriptions.mdx:85-117]()

## Refinement Best Practices

When a skill fails to trigger or triggers too often, refine the `description` field using these principles:

*   **Imperative Phrasing**: Use "Use this skill when..." to provide a direct instruction to the agent [docs/skill-creation/optimizing-descriptions.mdx:23-23]().
*   **Intent Over Mechanics**: Describe the user's goal (e.g., "extract text from PDFs") rather than the internal implementation (e.g., "runs pdfplumber") [docs/skill-creation/optimizing-descriptions.mdx:24-24]().
*   **Explicit Contexts**: List specific scenarios, even if the user might not use technical terms (e.g., "even if they don't explicitly mention 'CSV'") [docs/skill-creation/optimizing-descriptions.mdx:25-25]().
*   **Conciseness**: Keep the description under the 1024-character limit to avoid context bloat [docs/specification.mdx:94-94]().
*   **Fragility Calibration**: For fragile tasks, be more prescriptive in the description about when the skill is the *only* valid path [docs/skill-creation/best-practices.mdx:109-109]().
*   **Avoid Redundancy**: Do not explain general concepts the agent already knows (e.g., what a PDF is); focus on the unique value the skill adds [docs/skill-creation/best-practices.mdx:50-52]().

Sources: [docs/skill-creation/optimizing-descriptions.mdx:19-27](), [docs/skill-creation/best-practices.mdx:50-53](), [docs/specification.mdx:91-108]()

---

# Page: Evaluating Skills

# Evaluating Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/clients.mdx](docs/clients.mdx)
- [docs/docs.json](docs/docs.json)
- [docs/skill-creation/evaluating-skills.mdx](docs/skill-creation/evaluating-skills.mdx)
- [docs/skill-creation/quickstart.mdx](docs/skill-creation/quickstart.mdx)
- [docs/skill-creation/using-scripts.mdx](docs/skill-creation/using-scripts.mdx)
- [docs/snippets/ClientShowcase.jsx](docs/snippets/ClientShowcase.jsx)

</details>



Evaluating a skill is the process of systematically testing whether it produces high-quality, reliable outputs across varied prompts and edge cases. This framework moves beyond "vibes-based" testing to an engineering-driven feedback loop involving test cases, assertion-based grading, and baseline comparisons.

## The Evaluation Framework

The evaluation system is designed to compare the performance of an agent **with** a skill against its performance **without** that skill (the baseline). This ensures that the skill is actually providing value and not just consuming context tokens.

### Workspace Structure

Evaluation results are organized into a workspace directory separate from the skill itself. This prevents test artifacts from polluting the skill's distribution.

```text
csv-analyzer/
├── SKILL.md
└── evals/
    └── evals.json             # Source of truth for test cases
csv-analyzer-workspace/
└── iteration-1/               # A single pass of the eval loop
    ├── eval-case-id/          # Results for a specific test case
    │   ├── with_skill/        # Run with the skill active
    │   │   ├── outputs/       # Files produced by the agent
    │   │   ├── timing.json    # Token usage and duration
    │   │   └── grading.json   # Results of assertions
    │   └── without_skill/     # Baseline run (no skill)
    │       ├── outputs/
    │       ├── timing.json
    │       └── grading.json
    └── benchmark.json         # Aggregated stats for the iteration
```
Sources: [docs/skill-creation/evaluating-skills.mdx:52-82]()

## Test Case Definition (`evals.json`)

Test cases are stored in the `evals/evals.json` file within the skill directory. Each case defines the input environment and the criteria for success.

| Field | Type | Description |
| :--- | :--- | :--- |
| `skill_name` | `string` | The identifier of the skill being tested. |
| `id` | `integer` | A unique identifier for the test case. |
| `prompt` | `string` | The realistic user message to send to the agent. |
| `expected_output` | `string` | A human-readable description of success. |
| `files` | `array` | Paths to mock data or input files needed for the task. |
| `assertions` | `array` | (Optional) List of verifiable statements for grading. |

### Example Structure
```json
{
  "skill_name": "csv-analyzer",
  "evals": [
    {
      "id": 1,
      "prompt": "Find the top 3 months by revenue in data/sales_2025.csv.",
      "expected_output": "A bar chart image with labeled axes.",
      "files": ["evals/files/sales_2025.csv"],
      "assertions": [
        "The output file is a valid PNG",
        "The axes are labeled 'Month' and 'Revenue'"
      ]
    }
  ]
}
```
Sources: [docs/skill-creation/evaluating-skills.mdx:19-37](), [docs/skill-creation/evaluating-skills.mdx:146-155]()

## Execution and Data Flow

The evaluation process follows a strict flow to ensure clean context and reproducible results. Each run starts with a fresh session to isolate the agent's behavior to the provided `SKILL.md` instructions.

Title: Skill Evaluation Data Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["'Analyze this CSV'"]
        SuccessCriteria["'Valid JSON output'"]
    end

    subgraph "Code Entity Space (Files & Structures)"
        EvalsJSON["evals/evals.json"]
        SkillMD["SKILL.md"]
        TimingJSON["timing.json"]
        GradingJSON["grading.json"]
        BenchmarkJSON["benchmark.json"]
    end

    UserPrompt -->|"stored in 'prompt' field"| EvalsJSON
    SuccessCriteria -->|"stored in 'assertions' array"| EvalsJSON
    SkillMD -->|"loaded into context"| AgentRun["Agent Execution"]
    EvalsJSON -->|"provides input"| AgentRun
    AgentRun -->|"emits stats"| TimingJSON
    AgentRun -->|"produces files"| GradingJSON
    TimingJSON -->|"aggregated into"| BenchmarkJSON
    GradingJSON -->|"aggregated into"| BenchmarkJSON
```
Sources: [docs/skill-creation/evaluating-skills.mdx:19-37](), [docs/skill-creation/evaluating-skills.mdx:88-95](), [docs/skill-creation/evaluating-skills.mdx:116-121](), [docs/skill-creation/evaluating-skills.mdx:163-171]()

## Assertion-Based Grading

Assertions are objective, verifiable statements used to grade the agent's performance. They are typically added after an initial review of the first run's output to establish a standard for "good" performance.

1.  **Objective Checks**: Programmatic verification (e.g., "Output is valid JSON").
2.  **Observable Checks**: Specific UI or content elements (e.g., "The chart has labeled axes").
3.  **Grading**: Each assertion is marked as `true` (pass) or `false` (fail).

### Output Format (`grading.json`)
The results of these checks are persisted in a `grading.json` file for each run.
```json
{
  "assertions": [
    {
      "assertion": "The output file is a valid PNG",
      "passed": true,
      "reason": "File exists at outputs/chart.png and has correct magic bytes."
    }
  ]
}
```
Sources: [docs/skill-creation/evaluating-skills.mdx:127-142](), [docs/skill-creation/evaluating-skills.mdx:163-171]()

## Performance Metrics

Beyond correctness, evaluations track the "cost" of a skill in terms of latency and token consumption. This allows authors to identify if a skill adds excessive overhead.

### Execution Transcripts and Timing
Every run generates a `timing.json` file. This data is often captured from agent notifications (e.g., Claude Code task completion messages).

| Metric | Key in `timing.json` | Source |
| :--- | :--- | :--- |
| **Token Usage** | `total_tokens` | Agent API / Task Completion |
| **Latency** | `duration_ms` | Wall clock time of the run |

Sources: [docs/skill-creation/evaluating-skills.mdx:116-121](), [docs/skill-creation/evaluating-skills.mdx:123-125]()

## Blind Comparison

To eliminate bias during human review, the framework supports "blind" comparison. A reviewer is presented with two outputs (Output A and Output B) without knowing which one was produced with the skill and which was the baseline.

### Comparison Workflow
1.  **Snapshot**: The reviewer looks at `with_skill/outputs` and `without_skill/outputs`.
2.  **Selection**: The reviewer chooses the better output based on the `expected_output` criteria.
3.  **Record**: The preference is recorded in the iteration's `benchmark.json`.

Sources: [docs/skill-creation/evaluating-skills.mdx:173-195]()

## Aggregation (`benchmark.json`)

At the end of an evaluation iteration, all data is aggregated into a single `benchmark.json` file. This file provides the high-level metrics used to decide if a skill is ready for release.

Title: Evaluation Result Aggregation
```mermaid
graph LR
    subgraph "Per-Run Entities"
        T_WS["with_skill/timing.json"]
        G_WS["with_skill/grading.json"]
        T_WOS["without_skill/timing.json"]
        G_WOS["without_skill/grading.json"]
    end

    subgraph "Summary Entity"
        B["benchmark.json"]
    end

    T_WS -->|"sums tokens"| B
    T_WOS -->|"sums tokens"| B
    G_WS -->|"calculates pass rate"| B
    G_WOS -->|"calculates pass rate"| B
    B -->|"outputs"| FinalReport["Final Pass/Fail %"]
```
Sources: [docs/skill-creation/evaluating-skills.mdx:81-84](), [docs/skill-creation/evaluating-skills.mdx:163-171]()

## Iteration Loop

The evaluation process is iterative, using the results of one run to refine the skill instructions or description.

1.  **Draft**: Write the `SKILL.md`.
2.  **Define**: Create `evals.json` with prompts and files.
3.  **Execute**: Run the agent with and without the skill.
4.  **Grade**: Add assertions to `evals.json` and fill `grading.json`.
5.  **Analyze**: Review `benchmark.json` for regressions or token bloat.
6.  **Refine**: Update `SKILL.md` or the `description` and repeat.

Sources: [docs/skill-creation/evaluating-skills.mdx:7-8](), [docs/skill-creation/evaluating-skills.mdx:48-50]()

---

# Page: Using Scripts

# Using Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/clients.mdx](docs/clients.mdx)
- [docs/docs.json](docs/docs.json)
- [docs/skill-creation/evaluating-skills.mdx](docs/skill-creation/evaluating-skills.mdx)
- [docs/skill-creation/quickstart.mdx](docs/skill-creation/quickstart.mdx)
- [docs/skill-creation/using-scripts.mdx](docs/skill-creation/using-scripts.mdx)
- [docs/snippets/ClientShowcase.jsx](docs/snippets/ClientShowcase.jsx)

</details>



This page provides a technical guide for adding executable scripts to Agent Skills. It covers supported runtimes, dependency management strategies, and architectural principles for designing scripts that are effectively utilized by AI agents.

## Overview

While the `SKILL.md` file provides the primary instructions for an agent, complex logic, specialized data processing, or fragile multi-step operations are often better handled by executable scripts [docs/skill-creation/using-scripts.mdx:7-8](). Scripts allow skill authors to bundle reusable logic within a `scripts/` directory, ensuring that the agent has access to reliable, tested tools rather than relying solely on generated code [docs/skill-creation/using-scripts.mdx:87-88]().

## Script Invocation Flow

The following diagram illustrates how an agent transitions from natural language instructions in `SKILL.md` to executing a concrete script entity within the skill's filesystem.

**Natural Language to Script Execution Bridge**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Skill Instructions"] -- "References" --> B["## Available scripts"]
        B -- "Describes" --> C["scripts/process.py"]
        D["## Workflow"] -- "Instructs execution" --> E["bash scripts/validate.sh"]
    }

    subgraph "CodeEntitySpace"
        F["/.agents/skills/my-skill/"]
        G["SKILL.md"]
        H["scripts/"]
        I["scripts/process.py"]
        J["scripts/validate.sh"]
        
        F --> G
        F --> H
        H --> I
        H --> J
    }

    C -.-> I
    E -.-> J
```
Sources: [docs/skill-creation/using-scripts.mdx:93-116](), [docs/skill-creation/quickstart.mdx:18-24]()

## Supported Runtimes and Dependency Management

Agent Skills support various runtimes. The preferred approach is using "self-contained scripts" that declare their own dependencies inline, eliminating the need for complex environment setup or separate manifest files [docs/skill-creation/using-scripts.mdx:122-124]().

### Python (PEP 723 / uv)
Python scripts can use [PEP 723](https://peps.python.org/pep-0723/) metadata to define dependencies in a TOML block inside `# ///` markers [docs/skill-creation/using-scripts.mdx:130-132]().
*   **Execution:** `uv run scripts/script.py` is recommended as it creates isolated environments and handles caching [docs/skill-creation/using-scripts.mdx:145-149]().
*   **Alternative:** `pipx run` also supports PEP 723 [docs/skill-creation/using-scripts.mdx:151-151]().

### Node.js / TypeScript (npx / Deno / Bun)
*   **npx:** Runs npm packages on demand, bundled with Node.js [docs/skill-creation/using-scripts.mdx:37-44]().
*   **Deno:** Uses `npm:` and `jsr:` import specifiers for self-contained scripts, requiring permission flags like `--allow-read` for filesystem access [docs/skill-creation/using-scripts.mdx:67-67](), [docs/skill-creation/using-scripts.mdx:158-160]().
*   **Bun:** Automatically installs missing packages at runtime if `node_modules` is absent [docs/skill-creation/using-scripts.mdx:180-181]().

### One-off Commands
For simple tasks, agents can invoke tools directly using ecosystem-specific runners:

| Tool | Runtime | Description |
| :--- | :--- | :--- |
| `uvx` | Python | Runs packages in isolated, cached environments [docs/skill-creation/using-scripts.mdx:15-18](). |
| `pipx` | Python | Mature alternative to `uvx` with broad OS package manager availability [docs/skill-creation/using-scripts.mdx:25-34](). |
| `npx` | Node.js | Standard tool for running npm packages without local install [docs/skill-creation/using-scripts.mdx:37-40](). |
| `bunx` | Node.js | Drop-in replacement for `npx` in Bun-based environments [docs/skill-creation/using-scripts.mdx:48-57](). |
| `deno run` | TypeScript | Runs scripts directly from URLs or specifiers with strict permissions [docs/skill-creation/using-scripts.mdx:59-69](). |
| `go run` | Go | Compiles and runs Go packages directly [docs/skill-creation/using-scripts.mdx:71-74](). |

Sources: [docs/skill-creation/using-scripts.mdx:11-81](), [docs/skill-creation/using-scripts.mdx:128-181]()

## Path Resolution and References

Agents resolve script paths relative to the **skill directory root** [docs/skill-creation/using-scripts.mdx:91-92](). This applies both to the `SKILL.md` instructions and any supporting documentation in `references/` [docs/skill-creation/using-scripts.mdx:118-120]().

**Path Resolution Logic**
```mermaid
flowchart LR
    subgraph "AgentRuntime"
        direction TB
        K["Working_Directory"]
        L["Skill_Root_Path"]
    end

    subgraph "SkillDirectoryStructure"
        M["SKILL.md"]
        N["scripts/task.py"]
    end

    K -- "Resolves" --> L
    L -- "Relative Reference" --> N
    M -- "Code Block: python3 scripts/task.py" --> N
```
Sources: [docs/skill-creation/using-scripts.mdx:89-120]()

## Agentic Script Design Principles

When writing scripts for agents, authors should follow "agentic" design principles to ensure reliability and observability.

1.  **Match Specificity to Fragility:** Use prescriptive scripts for fragile operations where consistency and exact sequences matter [docs/skill-creation/using-scripts.mdx:87-88]().
2.  **Explicit Prerequisites:** State runtime requirements (e.g., "Requires Node.js 18+") in the `SKILL.md` or use the `compatibility` frontmatter field [docs/skill-creation/using-scripts.mdx:86-86]().
3.  **Version Pinning:** Always pin versions (e.g., `npx eslint@9.0.0`) to ensure reproducible behavior across different agent environments [docs/skill-creation/using-scripts.mdx:85-85]().
4.  **Complex Logic Encapsulation:** Move complex commands into scripts when they grow hard to get right on the first try via raw terminal instructions [docs/skill-creation/using-scripts.mdx:87-88]().

### Progressive Disclosure for Scripts
For large skills, use scripts and reference files to implement progressive disclosure. Instead of bloating the `SKILL.md` with every instruction, provide high-level metadata and instruct the agent to run specific scripts or read specific files only when the skill is activated for a relevant task [docs/skill-creation/quickstart.mdx:63-71]().

Sources: [docs/skill-creation/using-scripts.mdx:83-88](), [docs/skill-creation/quickstart.mdx:61-71]()

---

# Page: skills-ref Reference Library

# skills-ref Reference Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills-ref/README.md](skills-ref/README.md)
- [skills-ref/src/skills_ref/cli.py](skills-ref/src/skills_ref/cli.py)

</details>



## Purpose and Scope

The `skills-ref` reference library is a Python-based implementation demonstrating how to work with the Agent Skills format. It provides validation, metadata extraction, and prompt generation capabilities for `SKILL.md` files. **This library is intended for demonstration purposes only and is not designed for production use** [skills-ref/README.md:5-6]().

This page provides an architectural overview of the `skills-ref` library, its core capabilities, and how it processes Agent Skills. For detailed information on specific aspects:
- Installation procedures, see [Installation and Setup](#5.1)
- CLI command usage, see [Command-Line Interface](#5.2)
- Python API functions, see [Python API](#5.3)
- Contributing to development, see [Development Guide](#5.4)
- Project dependencies and configuration, see [Dependencies and Configuration](#5.5)

For information on the `SKILL.md` format that this library processes, see [SKILL.md Specification](#2.2).

## Role in the Agent Skills Ecosystem

The `skills-ref` library serves as a reference implementation for two primary audiences:

1. **Skill Authors**: Validates `SKILL.md` files during development to ensure conformance with the specification.
2. **Agent Developers**: Demonstrates how to integrate Agent Skills support, including metadata extraction and prompt generation.

### Ecosystem Position

```mermaid
graph TD
    SkillAuthor["Skill Author"]
    SkillDirectory["Skill Directory<br/>containing SKILL.md"]
    
    subgraph "skills-ref Library"
        Validate["validate()<br/>[src/skills_ref/validator.py]"]
        ReadProps["read_properties()<br/>[src/skills_ref/parser.py]"]
        ToPrompt["to_prompt()<br/>[src/skills_ref/prompt.py]"]
    end
    
    ValidationReport["Validation Problems<br/>List[str]"]
    SkillProps["SkillProperties<br/>Object"]
    XMLPrompt["<available_skills><br/>XML Block"]
    
    AgentDeveloper["Agent Developer"]
    AgentSystem["Agent System<br/>Implementation"]
    SystemPrompt["Agent System Prompt<br/>with Skill Metadata"]
    
    SkillAuthor --> SkillDirectory
    SkillDirectory --> Validate
    Validate --> ValidationReport
    ValidationReport --> SkillAuthor
    
    SkillDirectory --> ReadProps
    ReadProps --> SkillProps
    
    SkillDirectory --> ToPrompt
    ToPrompt --> XMLPrompt
    
    AgentDeveloper --> ToPrompt
    XMLPrompt --> SystemPrompt
    SystemPrompt --> AgentSystem
```

**Sources:** [skills-ref/README.md:1-113](), [skills-ref/src/skills_ref/cli.py:9-12]()

## Core Capabilities

The `skills-ref` library exposes three primary functions through both CLI and Python API interfaces:

| Capability | CLI Command | Python Function | Purpose |
|------------|-------------|-----------------|---------|
| **Validation** | `skills-ref validate` | `validate()` | Checks `SKILL.md` conformance to specification |
| **Property Extraction** | `skills-ref read-properties` | `read_properties()` | Extracts metadata from `SKILL.md` frontmatter |
| **Prompt Generation** | `skills-ref to-prompt` | `to_prompt()` | Generates XML blocks for agent system prompts |

Each capability operates on filesystem paths pointing to skill directories containing `SKILL.md` files. The CLI includes a helper `_is_skill_md_file` to resolve paths if a user points directly to the Markdown file instead of the directory [skills-ref/src/skills_ref/cli.py:15-18]().

## Command and Function Flow

### Validation Flow

The `validate` command checks for proper frontmatter, naming conventions, and required fields.

```mermaid
graph LR
    SkillPath["Path to Skill<br/>Directory"]
    
    subgraph "CLI Interface [src/skills_ref/cli.py]"
        ValidateCLI["validate_cmd()"]
    end
    
    subgraph "Python API [src/skills_ref/validator.py]"
        ValidateFunc["validate()"]
    end
    
    subgraph "Processing Logic"
        LoadSKILL["Load SKILL.md"]
        ParseYAML["Parse YAML Frontmatter"]
        CheckSchema["Check Required Fields"]
    end
    
    Problems["List[str]<br/>Validation Problems"]
    Success["Exit Code 0"]
    
    SkillPath --> ValidateCLI
    SkillPath --> ValidateFunc
    
    ValidateCLI --> ValidateFunc
    ValidateFunc --> LoadSKILL
    LoadSKILL --> ParseYAML
    ParseYAML --> CheckSchema
    
    CheckSchema --> Problems
    CheckSchema --> Success
```

**Sources:** [skills-ref/src/skills_ref/cli.py:27-51](), [skills-ref/src/skills_ref/cli.py:15-18]()

### Property Extraction and Prompt Generation Flow

The `read-properties` command parses YAML frontmatter into a JSON object, while `to-prompt` aggregates multiple skills into an XML block for LLM consumption.

```mermaid
graph TD
    SkillPathA["Path(/skill-a)"]
    SkillPathB["Path(/skill-b)"]
    
    subgraph "read-properties [src/skills_ref/parser.py]"
        ReadPropsCLI["read_properties_cmd()"]
        ReadPropsFunc["read_properties()"]
    end
    
    subgraph "to-prompt [src/skills_ref/prompt.py]"
        ToPromptCLI["to_prompt_cmd()"]
        ToPromptFunc["to_prompt()"]
        AvailableSkills["XML String Output"]
    end
    
    SkillPathA --> ReadPropsCLI
    ReadPropsCLI --> ReadPropsFunc
    
    SkillPathA --> ToPromptCLI
    SkillPathB --> ToPromptCLI
    ToPromptCLI --> ToPromptFunc
    ToPromptFunc --> AvailableSkills
    
    subgraph "XML Structure"
        Skill["<skill>"]
        Name["<name>"]
        Desc["<description>"]
        Loc["<location>"]
    end
    
    AvailableSkills --> Skill
    Skill --> Name
    Skill --> Desc
    Skill --> Loc
```

**Sources:** [skills-ref/src/skills_ref/cli.py:53-101](), [skills-ref/src/skills_ref/cli.py:15-18]()

## Module Architecture

### Entry Points and Interfaces

The library is structured using `click` for the CLI and exposes its core logic through `src/skills_ref/`.

```mermaid
graph TD
    User["User"]
    
    subgraph "Entry Points [src/skills_ref/cli.py]"
        CLIEntry["main()"]
        ValidateCmd["validate_cmd()"]
        ReadPropsCmd["read_properties_cmd()"]
        ToPromptCmd["to_prompt_cmd()"]
    end
    
    subgraph "Core Logic"
        ValidateAPI["validate() [validator.py]"]
        ReadPropsAPI["read_properties() [parser.py]"]
        ToPromptAPI["to_prompt() [prompt.py]"]
    end
    
    subgraph "Data Models & Errors"
        SkillProps["SkillProperties"]
        SkillErr["SkillError [errors.py]"]
    end
    
    User --> CLIEntry
    CLIEntry --> ValidateCmd
    CLIEntry --> ReadPropsCmd
    CLIEntry --> ToPromptCmd
    
    ValidateCmd --> ValidateAPI
    ReadPropsCmd --> ReadPropsAPI
    ToPromptCmd --> ToPromptAPI
    
    ValidateAPI --> SkillErr
    ReadPropsAPI --> SkillProps
    ToPromptAPI --> ReadPropsAPI
```

**Sources:** [skills-ref/src/skills_ref/cli.py:20-101](), [skills-ref/src/skills_ref/cli.py:9-12]()

## Usage Patterns

### CLI Usage Pattern

The CLI provides direct command-line access to all three capabilities, outputting results to `stdout` or errors to `stderr` [skills-ref/src/skills_ref/cli.py:45-48]():

```bash
# Validation: exits with 0 on success, or prints errors on failure
skills-ref validate path/to/skill

# Property extraction: outputs JSON to stdout
skills-ref read-properties path/to/skill

# Prompt generation: outputs XML to stdout
skills-ref to-prompt path/to/skill-a path/to/skill-b
```

**Sources:** [skills-ref/README.md:58-67]()

### Python API Usage Pattern

The Python API allows developers to integrate skill parsing directly into their agentic workflows:

```python
from pathlib import Path
from skills_ref import validate, read_properties, to_prompt

# Validation returns list of problem strings
problems = validate(Path("my-skill"))

# Property extraction returns a SkillProperties object
props = read_properties(Path("my-skill"))

# Prompt generation returns XML string
prompt = to_prompt([Path("skill-a"), Path("skill-b")])
```

**Sources:** [skills-ref/README.md:71-87]()

## Integration with Agent Systems

The `to-prompt` command generates the suggested `<available_skills>` XML block for an agent's system prompt [skills-ref/README.md:91]().

```xml
<available_skills>
<skill>
<name>
my-skill
</name>
<description>
What this skill does and when to use it
</description>
<location>
/path/to/my-skill/SKILL.md
</location>
</skill>
</available_skills>
```

The `<location>` element is critical as it tells the agent where to find the full instructions (the "Activation" phase of progressive disclosure) [skills-ref/README.md:109]().

**Sources:** [skills-ref/README.md:93-107]()

## Design Philosophy

The `skills-ref` library embodies several key design principles:

1. **Demonstration Focus**: Explicitly not production-ready; serves as an educational reference [skills-ref/README.md:5-6]().
2. **Standardization**: Implements the Agent Skills specification to ensure interoperability.
3. **Path-Based Resolution**: Handles both directory paths and direct file paths to `SKILL.md` [skills-ref/src/skills_ref/cli.py:15-18]().
4. **Error Handling**: Uses a custom `SkillError` to provide clear feedback during parsing or prompt generation [skills-ref/src/skills_ref/cli.py:71-73]().

## Installation Overview

The library supports multiple installation methods across platforms, primarily focusing on `pip` and `uv` [skills-ref/README.md:8-52]().

For complete installation procedures, see [Installation and Setup](#5.1).

## License

The `skills-ref` library is released under the Apache License 2.0 [skills-ref/README.md:111-113]().

For detailed licensing information, see [Licensing](#5.6).

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills-ref/README.md](skills-ref/README.md)
- [skills-ref/pyproject.toml](skills-ref/pyproject.toml)

</details>



## Purpose and Scope

This page describes how to install the `skills-ref` reference library and configure a development environment. It covers system requirements, installation methods, dependency management, and verification procedures. The `skills-ref` library serves as a demonstration tool for validating and processing Agent Skills, rather than a production-ready framework [skills-ref/README.md:5-6]().

---

## Prerequisites

The `skills-ref` library requires Python 3.11 or higher, as specified in the project configuration [skills-ref/pyproject.toml:10]().

**System Requirements:**

| Requirement | Version |
|-------------|---------|
| Python | ≥ 3.11 |
| Package Manager | `pip` (standard) or `uv` (recommended) |

**Sources:** [skills-ref/pyproject.toml:10](), [skills-ref/README.md:10-25]()

---

## Installation Methods

The library supports two primary installation approaches: traditional `pip` installation and modern `uv` synchronization. Both methods are designed to set up an editable installation suitable for development.

### Installation Flow Decision Tree

```mermaid
graph TD
    Start["Install skills-ref"]
    CheckUV{"Have uv installed?"}
    UseUV["Use uv sync method"]
    UsePip["Use pip method"]
    
    subgraph "Pip Workflow"
        CreateVenv["python -m venv .venv"]
        ActivateVenv["source .venv/bin/activate"]
        PipInstall["pip install -e ."]
    end
    
    subgraph "UV Workflow"
        UvSync["uv sync"]
        UvActivate["source .venv/bin/activate"]
    end
    
    Verify["Verify: skills-ref --help"]
    
    Start --> CheckUV
    CheckUV -->|Yes| UseUV
    CheckUV -->|No| UsePip
    UsePip --> CreateVenv
    CreateVenv --> ActivateVenv
    ActivateVenv --> PipInstall
    UseUV --> UvSync
    UvSync --> UvActivate
    PipInstall --> Verify
    UvActivate --> Verify
```

**Sources:** [skills-ref/README.md:10-50]()

### Using pip

For macOS/Linux and Windows (PowerShell/CMD), the standard installation uses Python's built-in virtual environment module:

**macOS / Linux:**
```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

**Windows (PowerShell):**
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e .
```

**Windows (Command Prompt):**
```cmd
python -m venv .venv
.venv\Scripts\activate.bat
pip install -e .
```

The `-e` flag performs an "editable" install, meaning changes to the source code in `src/skills_ref` are immediately available without re-running the installation [skills-ref/README.md:17]().

**Sources:** [skills-ref/README.md:10-18](), [skills-ref/README.md:29-43]()

### Using uv

[uv](https://docs.astral.sh/uv/) provides a faster, more reliable installation experience by managing the virtual environment and dependencies in a single step:

**macOS / Linux:**
```bash
uv sync
source .venv/bin/activate
```

**Windows (PowerShell):**
```powershell
uv sync
.venv\Scripts\Activate.ps1
```

**Sources:** [skills-ref/README.md:22-25](), [skills-ref/README.md:45-50]()

---

## Dependency Architecture

The library's dependencies are defined in `pyproject.toml` and managed via two distinct groups: core runtime and development.

### Dependency Graph (Natural Language to Code Entity)

This diagram bridges the conceptual requirements (e.g., "YAML Parsing") to the specific libraries and entry points defined in the codebase.

```mermaid
graph LR
    subgraph "Natural Language Space"
        CLI["Command Line Interface"]
        YAML["YAML Validation"]
        Test["Unit Testing"]
        Lint["Code Quality"]
    end

    subgraph "Code Entity Space"
        Click["click>=8.0"]
        StrictYAML["strictyaml>=1.7.3"]
        Pytest["pytest>=7.0"]
        Ruff["ruff>=0.8.0"]
        Entry["skills-ref (CLI Entrypoint)"]
    end

    CLI --> Entry
    Entry --> Click
    YAML --> StrictYAML
    Test --> Pytest
    Lint --> Ruff
```

**Sources:** [skills-ref/pyproject.toml:11-30](), [skills-ref/pyproject.toml:16-17]()

### Runtime Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `click` | ≥ 8.0 | Powers the CLI commands in `skills_ref.cli:main` [skills-ref/pyproject.toml:17]() |
| `strictyaml` | ≥ 1.7.3 | Used for schema-based parsing of `SKILL.md` frontmatter [skills-ref/pyproject.toml:13]() |

### Development Dependencies

Defined under the `[dependency-groups]` dev section [skills-ref/pyproject.toml:26-30]():
- **pytest**: For running the test suite [skills-ref/pyproject.toml:28]().
- **ruff**: For linting and formatting the codebase [skills-ref/pyproject.toml:29]().

**Sources:** [skills-ref/pyproject.toml:11-30]()

---

## Project Structure and Build Configuration

The project follows a `src/` layout, which is configured in the build system settings to ensure proper packaging.

### Code Entity Mapping

```mermaid
graph TD
    subgraph "Project Root"
        PP["pyproject.toml"]
        RM["README.md"]
    end

    subgraph "Source Code (src/skills_ref/)"
        CLI_MOD["cli.py"]
        INIT["__init__.py"]
    end

    subgraph "Build Artifacts"
        WHEEL["Wheel Target"]
    end

    PP -- "Defines Package" --> INIT
    PP -- "Maps Entrypoint" --> CLI_MOD
    PP -- "Hatchling Config" --> WHEEL
```

The `pyproject.toml` file uses **Hatchling** as the build backend [skills-ref/pyproject.toml:19-21](). It explicitly defines the package location to include only the `src/skills_ref` directory in the final distribution [skills-ref/pyproject.toml:23-24]().

**Sources:** [skills-ref/pyproject.toml:19-24](), [skills-ref/README.md:71-73]()

---

## Verifying Installation

Once installed, the `skills-ref` executable is added to the `PATH` within the activated virtual environment [skills-ref/README.md:52]().

### Verification Commands

1. **Check CLI Accessibility:**
   ```bash
   skills-ref --help
   ```
   This confirms that the `project.scripts` mapping `skills-ref = "skills_ref.cli:main"` is working correctly [skills-ref/pyproject.toml:16-17]().

2. **Verify Python API:**
   Run a short script to ensure the package is importable:
   ```python
   from pathlib import Path
   from skills_ref import validate
   problems = validate(Path("my-skill"))
   print("Installation successful")
   ```
   The `validate` function is exported via the top-level `skills_ref` package [skills-ref/README.md:71-76]().

**Sources:** [skills-ref/README.md:52-67](), [skills-ref/README.md:71-87](), [skills-ref/pyproject.toml:16-17]()

---

## License and Metadata

- **License**: Apache-2.0 [skills-ref/pyproject.toml:5]().
- **Author**: Keith Lazuka (Anthropic) [skills-ref/pyproject.toml:7-9]().
- **Version**: 0.1.0 [skills-ref/pyproject.toml:3]().

**Sources:** [skills-ref/pyproject.toml:1-9](), [skills-ref/README.md:111-113]()

---

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills-ref/README.md](skills-ref/README.md)
- [skills-ref/src/skills_ref/cli.py](skills-ref/src/skills_ref/cli.py)

</details>



## Purpose and Scope

This document describes the command-line interface (CLI) provided by the `skills-ref` reference library. The CLI exposes three primary commands for working with Agent Skills: `validate`, `read-properties`, and `to-prompt`. These commands enable validation of skill directories, extraction of skill metadata, and generation of XML blocks for agent system prompts.

The CLI is implemented using the `click` library and serves as a thin wrapper around the core logic in `parser.py`, `validator.py`, and `prompt.py`.

**Sources:** [skills-ref/src/skills_ref/cli.py:1-13](), [skills-ref/README.md:1-7]()

---

## Overview

The `skills-ref` CLI is installed as a command-line executable when the library is installed via `pip install -e .` or `uv sync` [skills-ref/README.md:8-52](). All commands operate on skill directories containing a `SKILL.md` file. A helper function `_is_skill_md_file` allows the CLI to accept either a directory path or a direct path to a `SKILL.md` file by resolving to the parent directory [skills-ref/src/skills_ref/cli.py:15-18]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        USER_INPUT["User Command & Paths"]
    end

    subgraph "Code Entity Space"
        CLI_MAIN["cli.py: main()"]
        CMD_VAL["cli.py: validate_cmd()"]
        CMD_READ["cli.py: read_properties_cmd()"]
        CMD_PROMPT["cli.py: to_prompt_cmd()"]
        
        VAL_FUNC["validator.py: validate()"]
        READ_FUNC["parser.py: read_properties()"]
        PROMPT_FUNC["prompt.py: to_prompt()"]
    end

    USER_INPUT --> CLI_MAIN
    CLI_MAIN --> CMD_VAL
    CLI_MAIN --> CMD_READ
    CLI_MAIN --> CMD_PROMPT

    CMD_VAL --> VAL_FUNC
    CMD_READ --> READ_FUNC
    CMD_PROMPT --> PROMPT_FUNC
```

**Diagram: Mapping CLI Commands to Implementation Functions**

**Sources:** [skills-ref/src/skills_ref/cli.py:15-24](), [skills-ref/src/skills_ref/cli.py:27-101]()

---

## Command Reference

### validate

The `validate` command checks a skill directory for compliance with the specification. It calls the `validate()` function from the `validator` module.

#### Syntax
```bash
skills-ref validate path/to/skill
```

#### Implementation Detail
The command checks if the provided path is a file named `skill.md` (case-insensitive) via `_is_skill_md_file` [skills-ref/src/skills_ref/cli.py:15-17](); if so, it uses the parent directory [skills-ref/src/skills_ref/cli.py:39-40](). It then executes `validate(skill_path)` and iterates through any returned errors [skills-ref/src/skills_ref/cli.py:42]().

- **Success (Exit 0):** Prints "Valid skill: [path]" to stdout [skills-ref/src/skills_ref/cli.py:49-50]().
- **Failure (Exit 1):** Prints "Validation failed for [path]:" followed by a list of errors to stderr [skills-ref/src/skills_ref/cli.py:44-48]().

**Sources:** [skills-ref/src/skills_ref/cli.py:15-17](), [skills-ref/src/skills_ref/cli.py:27-51]()

---

### read-properties

The `read-properties` command extracts metadata from a skill's YAML frontmatter and outputs it as a JSON object.

#### Syntax
```bash
skills-ref read-properties path/to/skill
```

#### Implementation Detail
This command invokes `read_properties(skill_path)` from the `parser` module [skills-ref/src/skills_ref/cli.py:69](). The resulting `SkillProperties` object is converted to a dictionary via `props.to_dict()` and printed as indented JSON [skills-ref/src/skills_ref/cli.py:70]().

- **Error Handling:** If a `SkillError` occurs during parsing, the error message is printed to stderr and the process exits with code 1 [skills-ref/src/skills_ref/cli.py:71-73]().

**Sources:** [skills-ref/src/skills_ref/cli.py:53-73]()

---

### to-prompt

The `to-prompt` command generates XML-formatted `<available_skills>` blocks suitable for agent system prompts. It supports multiple skill paths.

#### Syntax
```bash
skills-ref to-prompt path/to/skill-a path/to/skill-b [...]
```

#### Implementation Detail
The command accepts a variable number of arguments via `nargs=-1` [skills-ref/src/skills_ref/cli.py:78](). It resolves each path (handling direct `SKILL.md` references) and passes the list of resolved paths to `to_prompt(resolved_paths)` from the `prompt` module [skills-ref/src/skills_ref/cli.py:90-97]().

#### Output Format
The generated XML follows this structure, which is recommended for Anthropic's models to facilitate progressive disclosure:
```xml
<available_skills>
<skill>
<name>
my-skill
</name>
<description>
What this skill does and when to use it
</description>
<location>
/path/to/my-skill/SKILL.md
</location>
</skill>
</available_skills>
```

**Sources:** [skills-ref/src/skills_ref/cli.py:76-101](), [skills-ref/README.md:90-107]()

---

## Data Flow and Error Handling

The CLI acts as a coordinator between user input and the library's internal logic.

```mermaid
flowchart TD
    subgraph "CLI Entry (cli.py)"
        START["main()"]
        PATH_RES["_is_skill_md_file()"]
    end

    subgraph "Core Logic"
        P_READ["parser.py: read_properties()"]
        P_VAL["validator.py: validate()"]
        P_PROMPT["prompt.py: to_prompt()"]
    end

    subgraph "Output Processing"
        JSON_OUT["json.dumps(props.to_dict())"]
        XML_OUT["click.echo(output)"]
        ERR_OUT["click.echo(err=True)"]
    end

    START --> PATH_RES
    PATH_RES --> P_READ & P_VAL & P_PROMPT
    
    P_READ -- "SkillProperties" --> JSON_OUT
    P_VAL -- "list[str]" --> ERR_OUT
    P_PROMPT -- "str (XML)" --> XML_OUT
    
    P_READ -. "SkillError" .-> ERR_OUT
    P_PROMPT -. "SkillError" .-> ERR_OUT
```

**Diagram: CLI Data Flow and Error Handling**

**Sources:** [skills-ref/src/skills_ref/cli.py:9-13](), [skills-ref/src/skills_ref/cli.py:39-48](), [skills-ref/src/skills_ref/cli.py:65-73](), [skills-ref/src/skills_ref/cli.py:89-101]()

---

## Exit Codes

The CLI uses standard exit codes to signal the result of operations:

| Exit Code | Command | Meaning |
|-----------|---------|---------|
| 0 | All | Operation completed successfully. |
| 1 | `validate` | Validation errors were found in the skill [skills-ref/src/skills_ref/cli.py:48](). |
| 1 | `read-properties` | A `SkillError` occurred (e.g., missing file, invalid YAML) [skills-ref/src/skills_ref/cli.py:73](). |
| 1 | `to-prompt` | A `SkillError` occurred during prompt generation [skills-ref/src/skills_ref/cli.py:101](). |

**Sources:** [skills-ref/src/skills_ref/cli.py:48](), [skills-ref/src/skills_ref/cli.py:73](), [skills-ref/src/skills_ref/cli.py:101]()

---

# Page: Python API

# Python API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills-ref/src/skills_ref/__init__.py](skills-ref/src/skills_ref/__init__.py)
- [skills-ref/src/skills_ref/models.py](skills-ref/src/skills_ref/models.py)
- [skills-ref/src/skills_ref/parser.py](skills-ref/src/skills_ref/parser.py)
- [skills-ref/src/skills_ref/prompt.py](skills-ref/src/skills_ref/prompt.py)
- [skills-ref/src/skills_ref/validator.py](skills-ref/src/skills_ref/validator.py)

</details>



This document covers the Python API provided by the `skills-ref` reference library. The API exposes functions for programmatically validating skills, reading skill metadata, and generating agent prompt XML.

## Purpose and Scope

The Python API enables programmatic integration of Agent Skills validation and processing into custom tooling, build pipelines, and agent systems. The API mirrors the functionality of the CLI but provides structured return types suitable for programmatic consumption.

> [!IMPORTANT]
> This library is intended for demonstration purposes only. It is not meant to be used in production.

**Sources:** [skills-ref/src/skills_ref/__init__.py:1-20]()

## Module Structure

The `skills_ref` package exports its primary functions and classes from the top-level `__init__.py` file.

```python
from skills_ref import (
    validate,          # Skill validation logic
    read_properties,   # Metadata parsing
    to_prompt,         # XML generation
    SkillProperties,   # Data model
    SkillError,        # Base exception
    ParseError,        # Parsing exception
    ValidationError    # Validation exception
)
```

**Sources:** [skills-ref/src/skills_ref/__init__.py:3-18]()

## API Architecture

The following diagram bridges the Natural Language concepts of "Skills" to the specific Code Entities in the `skills-ref` library.

### Code Entity Space Mapping
```mermaid
graph TD
    subgraph "Natural-Language-Space"
        ["Agent Skill"]
        ["Frontmatter"]
        ["System Prompt"]
    end

    subgraph "Code-Entity-Space"
        DIR["Path (skill_dir)"]
        MODEL["SkillProperties class"]
        VALIDATE_FN["validate() function"]
        READ_FN["read_properties() function"]
        PROMPT_FN["to_prompt() function"]
        PARSER["parse_frontmatter() function"]
    end

    ["Agent Skill"] -- "represented by" --> DIR
    ["Frontmatter"] -- "parsed into" --> MODEL
    ["System Prompt"] -- "generated by" --> PROMPT_FN
    
    DIR -- "input to" --> VALIDATE_FN
    DIR -- "input to" --> READ_FN
    READ_FN -- "calls" --> PARSER
    PARSER -- "returns" --> MODEL
```
**Sources:** [skills-ref/src/skills_ref/parser.py:30-64](), [skills-ref/src/skills_ref/parser.py:67-112](), [skills-ref/src/skills_ref/validator.py:150-177](), [skills-ref/src/skills_ref/prompt.py:9-58](), [skills-ref/src/skills_ref/models.py:8-26]()

## Data Models

### SkillProperties

The `SkillProperties` dataclass represents the structured metadata extracted from a skill's YAML frontmatter [skills-ref/src/skills_ref/models.py:8-19]().

| Attribute | Type | Description |
|-----------|------|-------------|
| `name` | `str` | Skill name in kebab-case (required) |
| `description` | `str` | Purpose and usage instructions (required) |
| `license` | `Optional[str]` | License information |
| `compatibility` | `Optional[str]` | Compatibility notes |
| `allowed_tools` | `Optional[str]` | Tool patterns required by the skill |
| `metadata` | `dict[str, str]` | Client-specific key-value pairs (defaults to empty dict) |

**Methods:**
- `to_dict()`: Converts the instance to a dictionary, excluding `None` values and empty `metadata`. Note that `allowed_tools` is mapped to the key `allowed-tools` in the output dictionary [skills-ref/src/skills_ref/models.py:28-39]().

**Sources:** [skills-ref/src/skills_ref/models.py:7-40]()

## Core Functions

### validate()
Validates a skill directory against the Agent Skills specification [skills-ref/src/skills_ref/validator.py:150-177]().

- **Input:** `skill_dir: Path`
- **Returns:** `list[str]` - A list of error messages. An empty list indicates a valid skill.
- **Implementation:**
  1. Checks if the directory and `SKILL.md` exist [skills-ref/src/skills_ref/validator.py:161-169]().
  2. Parses YAML frontmatter using `parse_frontmatter` [skills-ref/src/skills_ref/validator.py:173]().
  3. Validates field constraints via `validate_metadata`:
     - `name`: Lowercase, kebab-case, max 64 chars, matches directory name [skills-ref/src/skills_ref/validator.py:25-67]().
     - `description`: Non-empty, max 1024 chars [skills-ref/src/skills_ref/validator.py:70-84]().
     - `compatibility`: Max 500 chars [skills-ref/src/skills_ref/validator.py:87-101]().
     - Schema: Only allowed fields (`name`, `description`, `license`, `allowed-tools`, `metadata`, `compatibility`) are present [skills-ref/src/skills_ref/validator.py:15-22](), [skills-ref/src/skills_ref/validator.py:104-115]().

**Sources:** [skills-ref/src/skills_ref/validator.py:10-177]()

### read_properties()
Parses the `SKILL.md` frontmatter into a structured object [skills-ref/src/skills_ref/parser.py:67-112]().

- **Input:** `skill_dir: Path`
- **Returns:** `SkillProperties`
- **Raises:** `ParseError` if YAML is invalid; `ValidationError` if required fields (`name`, `description`) are missing or empty [skills-ref/src/skills_ref/parser.py:80-103]().
- **Implementation:** Locates `SKILL.md` (case-insensitive) using `find_skill_md` [skills-ref/src/skills_ref/parser.py:12-27](), extracts the content between `---` delimiters [skills-ref/src/skills_ref/parser.py:42-50](), and loads it using `strictyaml` [skills-ref/src/skills_ref/parser.py:52-56]().

**Sources:** [skills-ref/src/skills_ref/parser.py:1-112]()

### to_prompt()
Generates the recommended `<available_skills>` XML block for agent system prompts [skills-ref/src/skills_ref/prompt.py:9-58]().

- **Input:** `skill_dirs: list[Path]`
- **Returns:** `str` (XML formatted string)
- **Implementation:** Iterates through provided directories, calls `read_properties()` to get metadata [skills-ref/src/skills_ref/prompt.py:39](), and wraps the HTML-escaped name, description, and absolute file path in XML tags [skills-ref/src/skills_ref/prompt.py:41-56]().

**Sources:** [skills-ref/src/skills_ref/prompt.py:1-58]()

## Data Flow Diagram

The following diagram illustrates how data moves from the filesystem through the library's internal modules.

```mermaid
flowchart TD
    subgraph "Filesystem"
        MD["SKILL.md"]
    end

    subgraph "parser.py"
        FIND["find_skill_md()"]
        PARSE_FM["parse_frontmatter()"]
        READ_PROP["read_properties()"]
    end

    subgraph "validator.py"
        VAL["validate()"]
        VAL_META["validate_metadata()"]
    end

    subgraph "prompt.py"
        TOPROMPT["to_prompt()"]
    end

    MD --> FIND
    FIND --> PARSE_FM
    PARSE_FM --> READ_PROP
    
    READ_PROP -- "Metadata Dict" --> VAL_META
    VAL -- "Calls" --> PARSER_CALL["parse_frontmatter()"]
    VAL -- "Calls" --> VAL_META
    
    TOPROMPT -- "Calls" --> READ_PROP
    READ_PROP -- "Returns" --> SP["SkillProperties"]
    TOPROMPT -- "Formats" --> XML["XML String"]
```
**Sources:** [skills-ref/src/skills_ref/parser.py:1-112](), [skills-ref/src/skills_ref/validator.py:150-177](), [skills-ref/src/skills_ref/prompt.py:9-58]()

## Usage Examples

### Validating and Reading a Skill
```python
from pathlib import Path
from skills_ref import validate, read_properties

skill_path = Path("skills/my-skill")

# 1. Validate structure
errors = validate(skill_path)
if errors:
    print(f"Invalid skill: {errors}")
else:
    # 2. Access metadata
    props = read_properties(skill_path)
    print(f"Skill Name: {props.name}")
    print(f"Description: {props.description}")
```
**Sources:** [skills-ref/src/skills_ref/validator.py:150-158](), [skills-ref/src/skills_ref/parser.py:67-82]()

### Generating System Prompts
```python
from pathlib import Path
from skills_ref import to_prompt

skills = [Path("skills/search"), Path("skills/calculator")]
xml_block = to_prompt(skills)

# This block can be injected into a Claude system prompt
print(xml_block)
```
**Sources:** [skills-ref/src/skills_ref/prompt.py:9-31]()

## Error Handling

The API uses custom exception classes for different failure modes defined in `errors.py` and exported via `__init__.py` [skills-ref/src/skills_ref/__init__.py:3-12]().

- `SkillError`: Base class for all library errors.
- `ParseError`: Raised when `SKILL.md` is missing, the YAML frontmatter is not properly delimited, or the YAML is syntactically incorrect [skills-ref/src/skills_ref/parser.py:39-59]().
- `ValidationError`: Raised by `read_properties` when the frontmatter is valid YAML but fails basic constraints like missing required fields [skills-ref/src/skills_ref/parser.py:81-103]().

Note that `validate()` does **not** raise `ValidationError`; it returns a list of strings to allow for reporting multiple issues at once [skills-ref/src/skills_ref/validator.py:150-177]().

**Sources:** [skills-ref/src/skills_ref/__init__.py:3-5](), [skills-ref/src/skills_ref/parser.py:67-112](), [skills-ref/src/skills_ref/validator.py:150-177]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills-ref/CLAUDE.md](skills-ref/CLAUDE.md)
- [skills-ref/tests/test_parser.py](skills-ref/tests/test_parser.py)
- [skills-ref/tests/test_prompt.py](skills-ref/tests/test_prompt.py)
- [skills-ref/tests/test_validator.py](skills-ref/tests/test_validator.py)

</details>



## Purpose and Scope

This document provides guidance for developers contributing to the `skills-ref` reference library. It covers the development environment setup, code quality tools, testing procedures, and the development workflow. This guide is intended for contributors working on the `skills-ref` Python package itself, not for end users of the library. For information about installing and using `skills-ref`, see [Installation and Setup](#5.1). For details on the Python API, see [Python API](#5.3).

## Development Environment

The `skills-ref` library requires Python 3.11 or higher as specified in [skills-ref/pyproject.toml:10](). The project uses `hatchling` as its build backend [skills-ref/pyproject.toml:20-21]().

### Development Dependencies

Development dependencies are managed through a dependency group in `pyproject.toml`:

| Dependency | Version | Purpose |
|------------|---------|---------|
| `pytest` | >=7.0 | Test framework |
| `ruff` | >=0.8.0 | Code formatting and linting |

These are specified in [skills-ref/pyproject.toml:26-30]() under the `[dependency-groups]` section.

### Ignored Artifacts

The project's `.gitignore` is configured to exclude common Python development artifacts:

- Build artifacts: `dist/`, `build/`, `.eggs/`, `*.egg-info/` [skills-ref/.gitignore:1-4]()
- Bytecode: `__pycache__/`, `*.py[cod]` [skills-ref/.gitignore:6-8]()
- Virtual environments: `.venv/`, `venv/` [skills-ref/.gitignore:10-11]()
- Test artifacts: `.pytest_cache/`, `.coverage`, `htmlcov/` [skills-ref/.gitignore:14-16]()
- Tool caches: `.ruff_cache/`, `.mypy_cache/` [skills-ref/.gitignore:22-23]()

Sources: [skills-ref/.gitignore:1-23](), [skills-ref/pyproject.toml:26-30]()

## Code Quality Tools

### Ruff

The project uses `ruff` for both code formatting and linting. Ruff is a fast Python linter and formatter written in Rust that combines the functionality of multiple tools (flake8, isort, black, etc.).

#### Formatting

Format code with:

```bash
uv run ruff format .
```

This command formats all Python files in the current directory and subdirectories according to ruff's default style rules [skills-ref/CLAUDE.md:8]().

#### Linting

Run linting checks and auto-fix issues with:

```bash
uv run ruff check --fix .
```

The `--fix` flag automatically corrects issues that can be safely fixed [skills-ref/CLAUDE.md:9](). Ruff caches results in `.ruff_cache/` to speed up subsequent runs [skills-ref/.gitignore:22]().

Sources: [skills-ref/CLAUDE.md:3-10](), [skills-ref/pyproject.toml:29]()

## Testing Framework

### Pytest

The project uses `pytest` (version 7.0 or higher) as its testing framework [skills-ref/pyproject.toml:28]().

Run the test suite with:

```bash
uv run pytest
```

Pytest automatically discovers test files (typically named `test_*.py` or `*_test.py`) and executes them [skills-ref/CLAUDE.md:17](). Test results are cached in `.pytest_cache/` [skills-ref/.gitignore:14]() to enable features like `--lf` (last-failed) and `--ff` (failed-first) test selection.

### Test Coverage and Implementation

The test suite covers the core logic of the reference implementation, focusing on parsing, validation, and prompt generation:

- **Parser Tests**: Validate frontmatter extraction, YAML handling, and `SKILL.md` file discovery. Tests include handling of missing or unclosed frontmatter [skills-ref/tests/test_parser.py:29-42](), invalid YAML syntax [skills-ref/tests/test_parser.py:44-53](), and preference for uppercase `SKILL.md` over lowercase `skill.md` [skills-ref/tests/test_parser.py:128-137](). It also verifies parsing of experimental fields like `allowed-tools` [skills-ref/tests/test_parser.py:173-189]().
- **Validator Tests**: Ensure skill names, descriptions, and directory structures meet the specification. It validates name length [skills-ref/tests/test_validator.py:54-66](), hyphen usage [skills-ref/tests/test_validator.py:68-92](), and character sets including i18n support for Chinese and Russian [skills-ref/tests/test_validator.py:165-220](). It also enforces the 1024 character limit for descriptions [skills-ref/tests/test_validator.py:221-234]() and 500 character limit for compatibility strings [skills-ref/tests/test_validator.py:251-265]().
- **Prompt Tests**: Verify that skill metadata is correctly transformed into the XML format used for agent system prompts [skills-ref/tests/test_prompt.py:1-71](). This includes testing for XML special character escaping (e.g., `<`, `&`) in descriptions [skills-ref/tests/test_prompt.py:55-71]().

### Test Entity Mapping

The following diagram maps test functions to the core code entities they exercise.

Test Mapping to Code Entities
```mermaid
graph LR
    subgraph "Code Entity Space"
        PARSER["skills_ref.parser.read_properties"]
        VALIDATOR["skills_ref.validator.validate"]
        PROMPT["skills_ref.prompt.to_prompt"]
    end

    subgraph "Test Space"
        T_PARSER["test_read_valid_skill<br/>test_parser.py"]
        T_VALID["test_valid_skill<br/>test_validator.py"]
        T_PROMPT["test_single_skill<br/>test_prompt.py"]
        T_FAIL["test_missing_name<br/>test_parser.py"]
        T_I18N["test_i18n_chinese_name<br/>test_validator.py"]
        T_TOOLS["test_read_with_allowed_tools<br/>test_parser.py"]
    end

    T_PARSER --> PARSER
    T_FAIL --> PARSER
    T_TOOLS --> PARSER
    T_VALID --> VALIDATOR
    T_I18N --> VALIDATOR
    T_PROMPT --> PROMPT
```

Sources: [skills-ref/tests/test_parser.py:67-81](), [skills-ref/tests/test_validator.py:6-17](), [skills-ref/tests/test_prompt.py:11-27](), [skills-ref/tests/test_parser.py:104-114](), [skills-ref/tests/test_validator.py:165-177](), [skills-ref/tests/test_parser.py:173-189]()

## Development Workflow

### Recommended Development Cycle

1. **Make code changes** to the `src/skills_ref` package.
2. **Format code** using `uv run ruff format .` [skills-ref/CLAUDE.md:8]().
3. **Run linting** using `uv run ruff check --fix .` [skills-ref/CLAUDE.md:9]().
4. **Execute tests** using `uv run pytest` [skills-ref/CLAUDE.md:17]().
5. **Commit changes** once all checks pass.

### Quality Checks Pipeline

Development Workflow Pipeline
```mermaid
graph LR
    CODE["Source Code<br/>src/skills_ref/"]
    
    subgraph "Quality Checks"
        RUFF_FMT["ruff format .<br/>Code Formatting"]
        RUFF_CHK["ruff check --fix .<br/>Linting + Auto-fix"]
        PYTEST["pytest<br/>Test Execution"]
    end
    
    subgraph "Artifacts"
        RUFF_CACHE[".ruff_cache/"]
        PYTEST_CACHE[".pytest_cache/"]
    end
    
    CODE --> RUFF_FMT
    RUFF_FMT --> RUFF_CHK
    RUFF_CHK --> PYTEST
    
    RUFF_FMT -.->|"Uses"| RUFF_CACHE
    RUFF_CHK -.->|"Uses"| RUFF_CACHE
    PYTEST -.->|"Uses"| PYTEST_CACHE
    
    PYTEST -->|"Pass"| READY["Ready to Commit"]
    PYTEST -->|"Fail"| CODE
    RUFF_CHK -->|"Errors"| CODE
```

Sources: [skills-ref/CLAUDE.md:3-18](), [skills-ref/.gitignore:14-22]()

## Build Configuration

### Package Configuration

The `pyproject.toml` defines the package structure:

| Configuration | Value | Purpose |
|---------------|-------|---------|
| `name` | `"skills-ref"` | Package name [skills-ref/pyproject.toml:2]() |
| `version` | `"0.1.0"` | Current version [skills-ref/pyproject.toml:3]() |
| `requires-python` | `">=3.11"` | Minimum Python version [skills-ref/pyproject.toml:10]() |
| `build-backend` | `"hatchling.build"` | Build system [skills-ref/pyproject.toml:21]() |

The CLI entry point maps the `skills-ref` command to the `main` function in the `skills_ref.cli` module [skills-ref/pyproject.toml:16-17]().

### Source to Distribution Mapping

Source to Distribution Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space (Source)"
        SRC["src/skills_ref/"]
        CLI_DEF["cli.py:main"]
        PARSER_DEF["parser.py:read_properties"]
        VALIDATOR_DEF["validator.py:validate"]
    end

    subgraph "Code Entity Space (Distribution)"
        DIST["dist/*.whl"]
        EP["skills-ref (Command)"]
    end

    SRC -->|"hatchling.build"| DIST
    CLI_DEF -->|"project.scripts"| EP
    PARSER_DEF -.->|"Internal Logic"| DIST
    VALIDATOR_DEF -.->|"Internal Logic"| DIST
```

Sources: [skills-ref/pyproject.toml:16-24](), [skills-ref/CLAUDE.md:1-18]()

## Tool Execution Environment

All development commands use the `uv run` prefix, which executes commands in the project's virtual environment context. This ensures that development dependencies (`pytest`, `ruff`) are available and isolated from other Python environments.

The pattern `uv run <command>` is used throughout the development workflow:
- `uv run ruff format .` [skills-ref/CLAUDE.md:8]()
- `uv run ruff check --fix .` [skills-ref/CLAUDE.md:9]()
- `uv run pytest` [skills-ref/CLAUDE.md:17]()

This approach eliminates the need to manually activate virtual environments before running development tools.

Sources: [skills-ref/CLAUDE.md:6-17]()

---

# Page: Dependencies and Configuration

# Dependencies and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills-ref/.gitignore](skills-ref/.gitignore)
- [skills-ref/pyproject.toml](skills-ref/pyproject.toml)
- [skills-ref/uv.lock](skills-ref/uv.lock)

</details>



This page documents the dependencies, build artifacts, virtual environment setup, and development tool configurations for the `skills-ref` reference library. It explains how the project manages its Python environment using modern standards and provides technical detail on the underlying configuration files.

## Overview

The `skills-ref` library uses `pyproject.toml` as the primary configuration hub, following PEP 621 for metadata and PEP 517/518 for build systems. It utilizes `uv` for dependency resolution and locking, ensuring reproducible environments across development and CI/CD pipelines.

### Environment and Tooling Architecture

The following diagram bridges the high-level configuration concepts to the specific files and tool entities defined in the codebase.

```mermaid
graph TD
    subgraph "Environment & Locking"
        UV_LOCK["uv.lock"]
        PYPROJECT["pyproject.toml"]
        VENV[".venv/"]
    end

    subgraph "Development Tools"
        PYTEST["pytest (Testing)"]
        RUFF["ruff (Linting/Formatting)"]
        MYPY["mypy (Type Checking)"]
    end

    subgraph "Build Artifacts"
        DIST["dist/ (.whl, .tar.gz)"]
        BUILD["build/"]
        EGG["*.egg-info/"]
    end

    PYPROJECT -->|"Defines dependencies"| UV_LOCK
    UV_LOCK -->|"Syncs environment"| VENV
    PYPROJECT -->|"Configures"| PYTEST
    PYPROJECT -->|"Configures"| RUFF
    VENV -->|"Executes"| PYTEST
    VENV -->|"Executes"| RUFF
    
    subgraph "Ignored Paths (skills-ref/.gitignore)"
        CACHE["__pycache__/"]
        P_CACHE[".pytest_cache/"]
        R_CACHE[".ruff_cache/"]
        M_CACHE[".mypy_cache/"]
    end
```

**Sources:** [skills-ref/pyproject.toml:1-31](), [skills-ref/uv.lock:1-99](), [skills-ref/.gitignore:1-23]()

## Dependency Management

The project distinguishes between runtime dependencies required for the library to function and development dependencies required for contributors. The library targets Python version `3.11` or higher [skills-ref/pyproject.toml:10]().

### Runtime Dependencies
These are required for the `skills-ref` CLI and API to operate.

| Package | Version | Role |
| :--- | :--- | :--- |
| `click` | `>=8.0` | CLI framework for `skills_ref.cli:main` [skills-ref/pyproject.toml:12]() |
| `strictyaml` | `>=1.7.3` | Schema-based YAML parsing for `SKILL.md` frontmatter [skills-ref/pyproject.toml:13]() |

### Development Dependencies
Defined in the `dev` dependency group, these tools are used for maintaining code quality.

| Package | Version | Role |
| :--- | :--- | :--- |
| `pytest` | `>=7.0` | Test runner and suite execution [skills-ref/pyproject.toml:28]() |
| `ruff` | `>=0.8.0` | Unified linter and code formatter [skills-ref/pyproject.toml:29]() |

**Sources:** [skills-ref/pyproject.toml:11-14](), [skills-ref/pyproject.toml:26-30]()

## Virtual Environment and Lockfile

The repository includes a `uv.lock` file, which provides a fully resolved, content-addressed dependency graph. This ensures that every developer works with the exact same versions of transitive dependencies.

### Lockfile Structure
The `uv.lock` file tracks specific versions and hashes for all packages, including:
- **`click`**: Resolved to `8.3.1` [skills-ref/uv.lock:6-7](). On Windows, it includes a dependency on `colorama` [skills-ref/uv.lock:10]().
- **`pytest`**: Resolved to `9.0.1` [skills-ref/uv.lock:63-64]().
- **`ruff`**: Resolved to `0.14.7` [skills-ref/uv.lock:91-92]().
- **Transitive Deps**: Includes `colorama` [skills-ref/uv.lock:18-19](), `iniconfig` [skills-ref/uv.lock:27-28](), `packaging` [skills-ref/uv.lock:36-37](), `pluggy` [skills-ref/uv.lock:45-46](), and `pygments` [skills-ref/uv.lock:54-55]().

### Filesystem Exclusions
To maintain a clean repository, several environment-specific directories are excluded via `.gitignore`.

| Category | Patterns |
| :--- | :--- |
| **Virtual Envs** | `.venv/`, `venv/` [skills-ref/.gitignore:10-11]() |
| **Python Cache** | `__pycache__/`, `*.py[cod]` [skills-ref/.gitignore:2-3]() |
| **Tool Caches** | `.pytest_cache/`, `.mypy_cache/`, `.ruff_cache/` [skills-ref/.gitignore:14-22]() |
| **Build Outputs** | `dist/`, `build/`, `*.egg-info/`, `.eggs/` [skills-ref/.gitignore:4-7]() |

**Sources:** [skills-ref/uv.lock:1-99](), [skills-ref/.gitignore:1-23]()

## Build Configuration

The library uses `hatchling` as the build backend, which handles the creation of distribution archives (wheels and sdists).

### Build Pipeline and Artifact Mapping

This diagram maps the source code entities to the build system components and resulting artifacts.

```mermaid
graph LR
    subgraph "Code Entities"
        SRC["src/skills_ref/"]
        CLI_MAIN["skills_ref.cli:main"]
    end

    subgraph "Build System (Hatchling)"
        BACKEND["hatchling.build"]
        WHEEL_TARGET["[tool.hatch.build.targets.wheel]"]
    end

    subgraph "Artifacts"
        WHL["skills_ref-0.1.0-py3-none-any.whl"]
    end

    SRC --> WHEEL_TARGET
    WHEEL_TARGET --> BACKEND
    BACKEND --> WHL
    CLI_MAIN -->|"Registered as script"| BIN["skills-ref binary"]
```

### Build System Specifications
- **Backend**: `hatchling.build` [skills-ref/pyproject.toml:21]()
- **Source Layout**: The package is explicitly configured to include code from the `src/skills_ref` directory [skills-ref/pyproject.toml:24]().
- **Entry Points**: The CLI command `skills-ref` is mapped to the `main` function in `skills_ref.cli` [skills-ref/pyproject.toml:17]().
- **Metadata**: Project metadata including the version `0.1.0` and Apache-2.0 license are defined in the `[project]` table [skills-ref/pyproject.toml:1-5]().

**Sources:** [skills-ref/pyproject.toml:1-24]()

## Development Tool Configurations

The following tools are configured to manage the `skills-ref` codebase:

### Pytest
- **Requirement**: `pytest>=7.0` [skills-ref/pyproject.toml:28]()
- **Execution**: Runs against the `tests/` directory to validate the reference implementation.
- **Artifacts**: Generates `.pytest_cache/` and `.coverage`, both of which are ignored by Git [skills-ref/.gitignore:14-15]().

### Ruff
- **Requirement**: `ruff>=0.8.0` [skills-ref/pyproject.toml:29]()
- **Role**: Replaces Black, Flake8, and isort for high-speed linting and formatting.
- **Artifacts**: Uses `.ruff_cache/` for incremental analysis, which is ignored by Git [skills-ref/.gitignore:22]().

### Mypy
- **Role**: Static type checking for the `skills_ref` package to ensure type safety across the parser and models.
- **Artifacts**: Uses `.mypy_cache/` for incremental type checking, which is ignored by Git [skills-ref/.gitignore:19]().

**Sources:** [skills-ref/pyproject.toml:26-30](), [skills-ref/.gitignore:14-23]()

---

# Page: Licensing

# Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [skills-ref/LICENSE](skills-ref/LICENSE)

</details>



This page documents the licensing terms for the `skills-ref` reference library and the broader Agent Skills repository. It clarifies the dual-licensing structure used for code versus documentation, and explains how these licenses affect different use cases.

## Licensing Structure

The Agent Skills repository employs a dual-licensing model that separates code from documentation. The `skills-ref` library, as a code component, is licensed under Apache License 2.0, while the repository's documentation content uses CC-BY-4.0.

Title: Repository Licensing Model
```mermaid
graph TD
    subgraph ["Repository: agentskills"]
        CODE["Code Components<br/>Apache 2.0"]
        DOCS["Documentation Content<br/>CC-BY-4.0"]
    end
    
    subgraph ["Code Entities (Apache 2.0)"]
        SKILLS_REF["skills-ref/ directory"]
        SKILLS_REF_LICENSE["skills-ref/LICENSE"]
        ROOT_CODE["Root Scripts/Tools"]
    end
    
    subgraph ["Doc Entities (CC-BY-4.0)"]
        DOCS_CONTENT["Markdown Documentation"]
        SPEC_DOCS["Specification (SKILL.md format)"]
    end
    
    CODE --> SKILLS_REF
    CODE --> ROOT_CODE
    DOCS --> DOCS_CONTENT
    
    SKILLS_REF --> SKILLS_REF_LICENSE
```

**Sources:** [README.md:57-59](), [LICENSE:2-3](), [skills-ref/LICENSE:2-3]()

## skills-ref Library License

The `skills-ref` reference library is licensed under the Apache License 2.0, as specified in [skills-ref/LICENSE:1-130](). This file contains the full text of the Apache License, Version 2.0, January 2004.

### Apache 2.0 Key Provisions

The Apache License 2.0 grants the following permissions for the `skills-ref` library:

| Permission | Description |
|------------|-------------|
| **Use** | Use the software for any purpose ([skills-ref/LICENSE:67-72]()) |
| **Modification** | Create derivative works and modifications ([skills-ref/LICENSE:70-71]()) |
| **Distribution** | Distribute original and modified versions ([skills-ref/LICENSE:90-93]()) |
| **Sublicense** | Grant sublicenses to others ([skills-ref/LICENSE:71-71]()) |
| **Patent Grant** | Receive explicit patent license from contributors ([skills-ref/LICENSE:74-82]()) |

### License Requirements

When using or redistributing `skills-ref`, the Apache 2.0 license requires:

1. **License Inclusion**: Include a copy of the Apache 2.0 license ([skills-ref/LICENSE:95-97]())
2. **Modification Notices**: Mark modified files with prominent notices ([skills-ref/LICENSE:98-99]())
3. **Attribution Retention**: Preserve copyright, patent, trademark, and attribution notices ([skills-ref/LICENSE:101-105]())
4. **NOTICE File**: If present, include attribution notices in distributions ([skills-ref/LICENSE:107-116]())

### Contributor Terms

Contributors to the repository automatically license their contributions under Apache 2.0 unless explicitly stated otherwise. This ensures consistent licensing across all contributions submitted via electronic communication or issue tracking systems ([LICENSE:49-61]()).

**Sources:** [skills-ref/LICENSE:1-130](), [LICENSE:49-61]()

## Documentation License (CC-BY-4.0)

Documentation content, including guides, tutorials, and the specification itself, is licensed under the Creative Commons Attribution 4.0 International License (CC-BY-4.0) ([README.md:59-59]()).

### CC-BY-4.0 Key Provisions

This license permits users to:
- **Share**: Copy and redistribute the material in any medium or format.
- **Adapt**: Remix, transform, and build upon the material for any purpose, even commercially.

### CC-BY-4.0 Requirements
- **Attribution**: You must give appropriate credit, provide a link to the license, and indicate if changes were made.
- **No additional restrictions**: You may not apply legal terms or technological measures that legally restrict others from doing anything the license permits.

**Sources:** [README.md:57-59]()

## License Applicability by Component

The following table clarifies which license applies to different repository components:

| Component | License | File Reference |
|-----------|---------|----------------|
| `skills-ref` CLI/API source | Apache 2.0 | [skills-ref/LICENSE:2-3]() |
| Root repository code | Apache 2.0 | [LICENSE:2-3]() |
| Documentation content | CC-BY-4.0 | [README.md:59-59]() |
| `SKILL.md` specification | CC-BY-4.0 | [README.md:59-59]() |

Title: Component License Mapping
```mermaid
graph LR
    subgraph ["Code Implementation"]
        CLI["skills-ref CLI"]
        API["skills-ref API"]
        ROOT_CODE["Repository Scripts"]
        LICENSE_SR["LICENSE (Apache 2.0)"]
    end
    
    subgraph ["Documentation and Specs"]
        MD_DOCS["Markdown Guides"]
        SPEC["SKILL.md Format Spec"]
        LICENSE_DOC["CC-BY-4.0 Attribution"]
    end
    
    CLI --> LICENSE_SR
    API --> LICENSE_SR
    ROOT_CODE --> LICENSE_SR
    
    MD_DOCS --> LICENSE_DOC
    SPEC --> LICENSE_DOC
```

**Sources:** [README.md:57-59](), [LICENSE:1-3](), [skills-ref/LICENSE:1-3]()

## Patent Provisions

The Apache License 2.0 includes explicit patent grant provisions ([LICENSE:74-88]()). Each contributor grants users a perpetual, worldwide patent license to make, use, and distribute the work. However, if you initiate patent litigation claiming the work infringes your patents, your patent license terminates as of the litigation filing date ([LICENSE:82-88]()).

This patent grant provides legal clarity for users of the code and protects against patent litigation.

**Sources:** [LICENSE:74-88]()

## Disclaimer and Liability

The code (Apache 2.0) is provided "AS IS" without warranties:

- **No Code Warranty**: No warranties of merchantability, fitness, or non-infringement are provided for the software ([LICENSE:144-152]()).
- **Liability Limitation**: Contributors are not liable for damages arising from use, including loss of data or business interruption ([LICENSE:154-164]()).

**Sources:** [LICENSE:144-164]()

---

# Page: Documentation Site

# Documentation Site

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/clients.mdx](docs/clients.mdx)
- [docs/docs.json](docs/docs.json)
- [docs/home.mdx](docs/home.mdx)
- [docs/skill-creation/evaluating-skills.mdx](docs/skill-creation/evaluating-skills.mdx)
- [docs/skill-creation/quickstart.mdx](docs/skill-creation/quickstart.mdx)
- [docs/skill-creation/using-scripts.mdx](docs/skill-creation/using-scripts.mdx)
- [docs/snippets/ClientShowcase.jsx](docs/snippets/ClientShowcase.jsx)
- [docs/snippets/LogoCarousel.jsx](docs/snippets/LogoCarousel.jsx)
- [docs/style.css](docs/style.css)

</details>



## Purpose and Scope

This page provides an overview of the Agent Skills documentation site architecture, built on the [Mintlify](https://mintlify.com) platform. The site serves as the primary technical interface for the Agent Skills specification, offering guides for skill authors, integration instructions for agent developers, and an ecosystem showcase.

For detailed technical documentation of specific site components and styling, see the following child pages:
- [Site Configuration](#6.1) — Overview of `docs.json` settings, navigation, and theme.
- [LogoCarousel Component](#6.2) — Architecture of the animated logo slider on the homepage.
- [ClientShowcase Component](#6.3) — Logic for the searchable client directory.
- [Partner Logo Assets](#6.4) — Organization and naming of the 27+ partner brand assets.
- [Documentation Styling](#6.5) — Custom CSS for section numbering and animations.

## System Architecture

The documentation site is organized into a `docs/` directory containing MDX content, React snippets, and configuration files. It bridges the "Natural Language Space" of user guides with the "Code Entity Space" of the specification and reference implementation.

```mermaid
graph TD
    subgraph "Platform Layer (Mintlify)"
        MINT["mint dev/build"]
        CONFIG["docs.json"]
    end
    
    subgraph "Content Layer (MDX)"
        HOME["home.mdx"]
        SPEC["specification.mdx"]
        CLIENTS["clients.mdx"]
        QUICK["quickstart.mdx"]
    end
    
    subgraph "Component Layer (React Snippets)"
        CAROUSEL["LogoCarousel.jsx"]
        SHOWCASE["ClientShowcase.jsx"]
    end
    
    subgraph "Asset Layer"
        SNIPPETS["/snippets/clients.jsx"]
    end

    CONFIG --> MINT
    HOME --> CAROUSEL
    CLIENTS --> SHOWCASE
    SHOWCASE --> SNIPPETS
    MINT --> HOME
    MINT --> SPEC
    MINT --> CLIENTS
    MINT --> QUICK
```
**Documentation Site Component Hierarchy**

Sources: [docs/docs.json:1-66](), [docs/home.mdx:7-8](), [docs/clients.mdx:6-9](), [CONTRIBUTING.md:57-63]()

## Core Components and Content

The site is defined by its navigation structure and custom interactive elements that demonstrate ecosystem adoption.

### Navigation and Routing
The site structure is defined in `docs.json` under the `navigation` key [docs/docs.json:21-43](). It organizes content into groups for "For skill creators" (Quickstart, Best Practices, etc.) and "For client implementors" [docs/docs.json:26-41](). The configuration also includes a `banner` for Discord announcements [docs/docs.json:11-14]() and `redirects` for legacy paths like `/what-are-skills` [docs/docs.json:56-65]().

### Interactive Snippets
The documentation utilizes React components (stored as `.jsx` snippets) to provide a dynamic experience:
*   **`LogoCarousel`**: An infinitely scrolling horizontal track of partner logos used on the homepage [docs/home.mdx:49](). It uses a Fisher-Yates shuffle to ensure fair exposure [docs/snippets/LogoCarousel.jsx:10-17]().
*   **`ClientShowcase`**: A filterable grid of compatible platforms and tools defined in `ClientShowcase.jsx` [docs/snippets/ClientShowcase.jsx:6-82](). It uses `React.useReducer` to manage "shuffle" and "alpha" sorting modes [docs/snippets/ClientShowcase.jsx:18-24]().
*   **`clients` data**: A centralized registry of ecosystem partners imported by both the showcase and carousel components [docs/home.mdx:7](), [docs/clients.mdx:6]().

Sources: [docs/snippets/LogoCarousel.jsx:5-49](), [docs/snippets/ClientShowcase.jsx:6-24](), [docs/clients.mdx:6-9](), [docs/docs.json:21-65]()

## Information Architecture

The site maps conceptual documentation to specific MDX files and navigation structures.

```mermaid
graph TD
    subgraph "Natural Language Space"
        TUTORIAL["Step-by-step Tutorial"]
        EVALS["Evaluation Framework"]
        ECOSYSTEM["Compatible Platforms"]
        SCRIPTS["Executable Logic"]
    end

    subgraph "Code Entity Space"
        QUICK_MDX["docs/skill-creation/quickstart.mdx"]
        EVAL_MDX["docs/skill-creation/evaluating-skills.mdx"]
        CLIENTS_MDX["docs/clients.mdx"]
        SHOWCASE_JS["docs/snippets/ClientShowcase.jsx"]
        SCRIPT_MDX["docs/skill-creation/using-scripts.mdx"]
    end

    QUICK_MDX -- "implements" --> TUTORIAL
    EVAL_MDX -- "implements" --> EVALS
    CLIENTS_MDX -- "renders" --> SHOWCASE_JS
    SHOWCASE_JS -- "displays" --> ECOSYSTEM
    SCRIPT_MDX -- "implements" --> SCRIPTS
```
**Mapping Conceptual Guides to Code Entities**

Sources: [docs/skill-creation/quickstart.mdx:1-6](), [docs/skill-creation/evaluating-skills.mdx:1-7](), [docs/clients.mdx:1-9](), [docs/skill-creation/using-scripts.mdx:1-7]()

## Development Workflow

The documentation site supports local development and automatic deployment via Mintlify.
*   **Local Preview**: The site can be run locally by installing the Mintlify CLI (`npm i -g mint`) and running `mint dev` from the `docs/` directory [CONTRIBUTING.md:57-63]().
*   **Styling**: Custom styles are managed in `docs/style.css`, which includes logic for automatic section numbering using CSS counters [docs/style.css:15-82]() and animations for the logo carousel [docs/style.css:86-108]().
*   **Adding Ecosystem Partners**: Contributors can add their products by submitting a PR with logo files and updating the `clients` array in `docs/snippets/clients.jsx` [CONTRIBUTING.md:26-37]().
*   **Theme Configuration**: The site's primary theme (`mint`), colors (primary: `#7f7f7f`), and favicon are configured in the root configuration file [docs/docs.json:3-10]().

Sources: [CONTRIBUTING.md:9-10](), [CONTRIBUTING.md:57-63](), [docs/docs.json:3-10](), [docs/style.css:15-108]()

---

# Page: Site Configuration

# Site Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/CLAUDE.md](docs/CLAUDE.md)
- [docs/README.md](docs/README.md)
- [docs/clients.mdx](docs/clients.mdx)
- [docs/docs.json](docs/docs.json)
- [docs/skill-creation/evaluating-skills.mdx](docs/skill-creation/evaluating-skills.mdx)
- [docs/skill-creation/quickstart.mdx](docs/skill-creation/quickstart.mdx)
- [docs/skill-creation/using-scripts.mdx](docs/skill-creation/using-scripts.mdx)
- [docs/snippets/ClientShowcase.jsx](docs/snippets/ClientShowcase.jsx)
- [package.json](package.json)

</details>



This document describes the configuration system for the Agent Skills documentation site, specifically the structure and options available in the `docs.json` file. The documentation site is built with Mintlify and deployed automatically when changes are pushed to the main branch.

## Configuration File Location and Structure

The documentation site is configured through a single JSON file located at [docs/docs.json:1-66](). This file defines all aspects of the site's appearance, navigation, and interactive features. The configuration follows the Mintlify schema, referenced at the top of the file [docs/docs.json:2-2]().

**Sources:** [docs/docs.json:1-66]()

## Core Site Settings

The top-level configuration defines the fundamental properties of the documentation site:

| Field | Value | Purpose |
|-------|-------|---------|
| `$schema` | `"https://mintlify.com/docs.json"` | Schema validation URL for IDE support |
| `theme` | `"mint"` | Mintlify theme variant [docs/docs.json:3-3]() |
| `name` | `"Agent Skills"` | Site title displayed in browser and navigation [docs/docs.json:4-4]() |
| `favicon` | `"/favicon.svg"` | Path to favicon file [docs/docs.json:10-10]() |

These settings establish the site's identity and basic visual framework.

**Sources:** [docs/docs.json:2-10]()

## Visual and Promotional Elements

### Color Configuration
The color palette is defined in the `colors` object and controls the visual appearance across the site [docs/docs.json:5-9]():

```json
"colors": {
  "primary": "#7f7f7f",
  "light": "#bfbfbf",
  "dark": "#404040"
}
```

| Color Key | Hex Value | Usage |
|-----------|-----------|-------|
| `primary` | `#7f7f7f` | Primary UI elements, links, active states |
| `light` | `#bfbfbf` | Light mode accents, hover states |
| `dark` | `#404040` | Dark mode accents, text emphasis |

### Global Banner
The site includes a dismissible announcement banner used to promote community engagement, such as the official Discord server and related GitHub discussions [docs/docs.json:11-14]().

**Sources:** [docs/docs.json:5-14]()

## Navigation and Redirection

### Navigation Bar
The navbar configuration defines the primary navigation elements displayed at the top of every page. The primary navbar element is configured as a GitHub link to the repository [docs/docs.json:15-20]().

### Page Navigation Structure
The site's page hierarchy is defined in the `navigation.pages` array. It supports top-level pages and grouped sections for specific audiences like "skill creators" and "client implementors" [docs/docs.json:21-43]().

```mermaid
graph TB
    "docs.json"["docs.json"]
    "NavPages"["navigation.pages array"]
    
    subgraph "Top Level"
      "Home"["home"]
      "Spec"["specification"]
      "Clients"["clients"]
    end
    
    subgraph "Groups"
      "Creators"["For skill creators"]
      "Implementors"["For client implementors"]
    end
    
    "docs.json" --> "NavPages"
    "NavPages" --> "Home"
    "NavPages" --> "Spec"
    "NavPages" --> "Clients"
    "NavPages" --> "Creators"
    "NavPages" --> "Implementors"
    
    "Creators" --> "Q"["skill-creation/quickstart"]
    "Creators" --> "B"["skill-creation/best-practices"]
    "Creators" --> "O"["skill-creation/optimizing-descriptions"]
    "Creators" --> "E"["skill-creation/evaluating-skills"]
    "Creators" --> "S"["skill-creation/using-scripts"]
    
    "Implementors" --> "A"["client-implementation/adding-skills-support"]
```

**Diagram: Navigation Hierarchy Mapping**

### Redirects
The configuration includes a `redirects` array to handle legacy URLs or aliases. For example, requests to `/integrate-skills` are automatically routed to the technical implementation guide [docs/docs.json:56-65]().

**Sources:** [docs/docs.json:15-43](), [docs/docs.json:56-65]()

## Contextual Integration Options

The `contextual` object defines which external AI tools and platforms are presented to users for interacting with documentation content, such as opening code snippets in specific IDEs or LLM interfaces [docs/docs.json:44-55]().

| Option | Function |
|--------|----------|
| `copy` | Copy code snippets or content to clipboard |
| `view` | View content in different formats |
| `chatgpt` | Open content in ChatGPT |
| `claude` | Open content in Claude |
| `perplexity` | Search content in Perplexity |
| `mcp` | Model Context Protocol integration |
| `cursor` | Open in Cursor IDE |
| `vscode` | Open in VS Code |

**Sources:** [docs/docs.json:44-55]()

## Configuration Flow and Integration

The following diagram illustrates how the `docs.json` configuration integrates with the Mintlify platform and content files to produce the final site.

```mermaid
graph TB
    subgraph "Configuration Layer"
        "DocsJSON"["docs.json"]
        "ThemeConfig"["theme: 'mint'"]
        "ColorsConfig"["colors object"]
        "NavigationConfig"["navigation object"]
        "RedirectsConfig"["redirects object"]
    end
    
    subgraph "Content Layer"
        "QuickstartMDX"["skill-creation/quickstart.mdx"]
        "EvalSkillsMDX"["skill-creation/evaluating-skills.mdx"]
        "ClientShowcaseJSX"["snippets/ClientShowcase.jsx"]
    end
    
    subgraph "Mintlify Platform"
        "MintEngine"["Mintlify Rendering Engine"]
        "RouteGenerator"["Route Generator"]
        "AssetPipeline"["Asset Pipeline"]
    end
    
    subgraph "Output"
        "LocalServer"["http://localhost:3000"]
        "ProductionSite"["Published Site"]
    end
    
    "DocsJSON" --> "MintEngine"
    "QuickstartMDX" --> "MintEngine"
    "EvalSkillsMDX" --> "MintEngine"
    "ClientShowcaseJSX" --> "AssetPipeline"
    
    "ThemeConfig" --> "MintEngine"
    "ColorsConfig" --> "MintEngine"
    "NavigationConfig" --> "RouteGenerator"
    "RedirectsConfig" --> "RouteGenerator"
    
    "MintEngine" --> "LocalServer"
    "RouteGenerator" --> "ProductionSite"
    "AssetPipeline" --> "ProductionSite"
```

**Diagram: Configuration Processing and Site Generation**

The configuration file serves as the central control point. Mintlify reads `docs.json`, resolves all referenced `.mdx` content and `.jsx` snippets, applies theme and color settings, and generates the routing table [docs/docs.json:1-66]().

**Sources:** [docs/docs.json:1-66](), [docs/skill-creation/quickstart.mdx:1-4](), [docs/snippets/ClientShowcase.jsx:6-82]()

## Configuration Modification Workflow

To modify the documentation site configuration:

1. **Edit Configuration**: Modify [docs/docs.json:1-66]() with desired changes.
2. **Local Preview**: Run the development server using `npm run dev` [package.json:5-5]() or `npx mint dev` [docs/README.md:9-11]().
3. **Add New Pages**: Create the `.mdx` file (e.g., [docs/skill-creation/evaluating-skills.mdx:1-5]()) and add its path to the `navigation.pages` array in `docs.json` [docs/docs.json:21-43]().
4. **Deploy**: Changes are automatically deployed upon pushing to the main branch [docs/README.md:15-17]().

**Sources:** [docs/docs.json:1-66](), [docs/skill-creation/evaluating-skills.mdx:1-5](), [package.json:5-5](), [docs/README.md:9-17]()

---

# Page: LogoCarousel Component

# LogoCarousel Component

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/home.mdx](docs/home.mdx)
- [docs/snippets/LogoCarousel.jsx](docs/snippets/LogoCarousel.jsx)
- [docs/style.css](docs/style.css)

</details>



## Purpose and Scope

The `LogoCarousel` component is a specialized React component designed for the Agent Skills documentation site to showcase ecosystem adoption. It presents a continuously scrolling display of partner platforms and tools that support the Agent Skills standard. The component implements a single-track infinite scrolling mechanism, utilizes a Fisher-Yates shuffle for fair exposure, and provides theme-aware rendering for light and dark modes.

**Sources:** [docs/snippets/LogoCarousel.jsx:1-4](), [docs/home.mdx:49-49]()

## Component Architecture

The `LogoCarousel` is implemented as a functional React component that accepts a `clients` array as a prop. It manages the randomization of these clients and calculates dynamic animation timing based on the cumulative width of the logos.

### High-Level Data Flow

```mermaid
graph TD
    subgraph "Data Input"
        clients["clients Prop (Array of Objects)"]
    end

    subgraph "State Management"
        useState["useState(shuffled)"]
        useEffect["useEffect (Mount)"]
        FisherYates["shuffle() Function"]
    end

    subgraph "Layout & Timing Logic"
        doubled["doubled (shuffled + shuffled)"]
        GAP_PX["GAP_PX (48px)"]
        PX_PER_SECOND["PX_PER_SECOND (40)"]
        cycleWidth["cycleWidth (reduce function)"]
        cycleDuration["cycleDuration (cycleWidth / PX_PER_SECOND)"]
    end

    subgraph "Rendering"
        Track["div.logo-carousel-track"]
        LogoComp["Logo Sub-component"]
    end

    clients --> useState
    useEffect --> FisherYates
    FisherYates --> useState
    useState --> doubled
    useState --> cycleWidth
    cycleWidth --> cycleDuration
    doubled --> Track
    cycleDuration --> Track
    Track --> LogoComp
```

**Sources:** [docs/snippets/LogoCarousel.jsx:5-30](), [docs/snippets/LogoCarousel.jsx:40-45]()

## Implementation Details

### Shuffle Algorithm
To ensure "fair exposure" for all partners, the component shuffles the `clients` array on every component mount using the Fisher-Yates (Knuth) shuffle algorithm. This ensures that no single partner consistently appears at the beginning of the track.

| Step | Operation | Code Reference |
| :--- | :--- | :--- |
| 1 | Create a shallow copy of the `items` array | [docs/snippets/LogoCarousel.jsx:11-11]() |
| 2 | Iterate backwards from the last element | [docs/snippets/LogoCarousel.jsx:12-12]() |
| 3 | Pick a random index `j` between 0 and `i` | [docs/snippets/LogoCarousel.jsx:13-13]() |
| 4 | Swap elements at `i` and `j` | [docs/snippets/LogoCarousel.jsx:14-14]() |

**Sources:** [docs/snippets/LogoCarousel.jsx:10-18]()

### Scrolling Mechanism and Timing
The component uses a calculated animation duration to ensure a consistent scrolling speed regardless of the number of logos or their individual widths.

1.  **Infinite Loop**: The shuffled array is doubled (`[...shuffled, ...shuffled]`) [docs/snippets/LogoCarousel.jsx:21-21](). This allows the CSS animation to reset seamlessly.
2.  **Width Calculation**: It calculates the `cycleWidth` by summing the scaled width of each logo (base 150px * `client.scale`) plus a constant `GAP_PX` (48px) [docs/snippets/LogoCarousel.jsx:23-28]().
3.  **Dynamic Duration**: The animation duration is derived by dividing the total width by a constant speed of 40 pixels per second [docs/snippets/LogoCarousel.jsx:24-29]().
4.  **CSS Animation**: The `logo-carousel-track` applies a linear infinite animation named `logo-scroll` [docs/snippets/LogoCarousel.jsx:40-40]().

### Theme-Aware Rendering
The internal `Logo` sub-component handles theme-specific assets. It renders two `<img>` tags for every client, using Tailwind CSS classes to toggle visibility based on the user's system theme.

```mermaid
graph LR
    subgraph "Logo Component Logic"
        direction TB
        ClientData["client Object"]
        LightImg["Light Variant (img)"]
        DarkImg["Dark Variant (img)"]
        
        ClientData --> LightImg
        ClientData --> DarkImg
        
        LightImg --- ClassL["className='block dark:hidden'"]
        DarkImg --- ClassD["className='hidden dark:block'"]
    end
```

**Sources:** [docs/snippets/LogoCarousel.jsx:31-36]()

## Styling and Animations

The visual behavior is defined in the global stylesheet, providing the layout for the carousel and the keyframe definitions for the scroll.

| CSS Selector | Purpose | Code Reference |
| :--- | :--- | :--- |
| `.logo-carousel` | Container with `overflow: hidden` to clip the track. | [docs/style.css:87-90]() |
| `.logo-carousel-track` | Flex container that holds the logos; uses `will-change: transform`. | [docs/style.css:92-98]() |
| `@keyframes logo-scroll` | Translates the track from `0` to `-50%` (minus half the gap). | [docs/style.css:100-103]() |
| `prefers-reduced-motion` | Disables animation for users with motion sensitivity. | [docs/style.css:105-107]() |

**Sources:** [docs/style.css:87-107]()

## Data Structures

### Client Object Schema
The `clients` array passed to the component expects objects with the following structure:

| Field | Type | Description |
| :--- | :--- | :--- |
| `name` | `string` | The display name/alt text for the partner. |
| `url` | `string` | The destination link when the logo is clicked. |
| `lightSrc` | `string` | Path to the logo asset for light mode. |
| `darkSrc` | `string` | Path to the logo asset for dark mode. |
| `scale` | `number` | (Optional) A multiplier for the base 150px width. |

**Sources:** [docs/snippets/LogoCarousel.jsx:25-26](), [docs/snippets/LogoCarousel.jsx:32-34](), [docs/snippets/LogoCarousel.jsx:42-42]()

## Component Layout Structure

The component returns a single track contained within a carousel wrapper.

```mermaid
graph TD
    subgraph "LogoCarousel Return Structure"
        DivOuter["div.logo-carousel"]
        DivTrack["div.logo-carousel-track"]
        MapDoubled["doubled.map()"]
        DivLogoWrap["div (key='client.name-i')"]
        LogoComp["Logo Component"]
        
        DivOuter --> DivTrack
        DivTrack --> MapDoubled
        MapDoubled --> DivLogoWrap
        DivLogoWrap --> LogoComp
    end
```

**Sources:** [docs/snippets/LogoCarousel.jsx:38-48]()

Sources: [docs/snippets/LogoCarousel.jsx:1-49](), [docs/style.css:87-108](), [docs/home.mdx:7-49](), [CONTRIBUTING.md:26-37]()

---

# Page: ClientShowcase Component

# ClientShowcase Component

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/clients.mdx](docs/clients.mdx)
- [docs/docs.json](docs/docs.json)
- [docs/images/logos/zeroclaw/zeroclaw-logo-dark.png](docs/images/logos/zeroclaw/zeroclaw-logo-dark.png)
- [docs/images/logos/zeroclaw/zeroclaw-logo-light.png](docs/images/logos/zeroclaw/zeroclaw-logo-light.png)
- [docs/skill-creation/evaluating-skills.mdx](docs/skill-creation/evaluating-skills.mdx)
- [docs/skill-creation/quickstart.mdx](docs/skill-creation/quickstart.mdx)
- [docs/skill-creation/using-scripts.mdx](docs/skill-creation/using-scripts.mdx)
- [docs/snippets/ClientShowcase.jsx](docs/snippets/ClientShowcase.jsx)
- [docs/snippets/clients.jsx](docs/snippets/clients.jsx)

</details>



The `ClientShowcase` component is a React-based interactive gallery used to display the ecosystem of AI agents and platforms that have implemented support for the Agent Skills standard. It is primarily utilized on the `clients.mdx` page to provide a visual and searchable directory of compatible clients [docs/clients.mdx:1-10]().

## Overview

The component is designed to handle a growing list of partners while ensuring "fairness" in visibility through a default randomized display [docs/snippets/ClientShowcase.jsx:1-5](). It supports two viewing modes: a shuffled (random) order and an alphabetical sort. The component is theme-aware, automatically switching between light and dark mode logo assets based on the user's system or documentation settings.

### Component Architecture

The component follows a unidirectional data flow where the `clients` data array is passed as a prop and managed via a local state reducer [docs/snippets/ClientShowcase.jsx:6-24]().

| Feature | Implementation Detail |
| :--- | :--- |
| **State Management** | `useReducer` for managing display mode and sorted/shuffled data [docs/snippets/ClientShowcase.jsx:18-24](). |
| **Layout** | 2-column responsive grid (`grid-cols-1 md:grid-cols-2`) [docs/snippets/ClientShowcase.jsx:55](). |
| **Randomization** | Fisher-Yates shuffle algorithm [docs/snippets/ClientShowcase.jsx:7-14](). |
| **Theme Support** | CSS-based toggling (`dark:hidden` and `hidden dark:block`) for logos [docs/snippets/ClientShowcase.jsx:28-29](). |

**Sources:**
- [docs/snippets/ClientShowcase.jsx:1-83]()
- [docs/clients.mdx:1-10]()

---

## Data Schema: Client Object

The component consumes an array of objects defined in `docs/snippets/clients.jsx` [docs/snippets/clients.jsx:8](). This centralizes the ecosystem data, allowing for easy updates by contributors.

### Schema Definition

| Property | Type | Description |
| :--- | :--- | :--- |
| `name` | `string` | The display name of the client/platform [docs/snippets/clients.jsx:10](). |
| `description` | `string` | A brief summary of the tool's capabilities [docs/snippets/clients.jsx:11](). |
| `url` | `string` | Primary website link for the tool [docs/snippets/clients.jsx:12](). |
| `lightSrc` | `string` | Path to the logo variant for light backgrounds [docs/snippets/clients.jsx:13](). |
| `darkSrc` | `string` | Path to the logo variant for dark backgrounds [docs/snippets/clients.jsx:14](). |
| `scale` | `number` | (Optional) Multiplier to adjust logo size (default: 1) [docs/snippets/clients.jsx:41](). |
| `instructionsUrl` | `string` | (Optional) Link to documentation on using Skills with this tool [docs/snippets/clients.jsx:15](). |
| `sourceCodeUrl` | `string` | (Optional) Link to the public repository (if open source) [docs/snippets/clients.jsx:24](). |

**Sources:**
- [docs/snippets/clients.jsx:8-143]()
- [docs/snippets/ClientShowcase.jsx:58-76]()

---

## Implementation Details

### State Transitions and Reducer
The component uses `React.useReducer` to synchronize the UI mode (Shuffle vs. Alpha) with the underlying data array.

Title: ClientShowcase State Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User clicks Alphabetical"]
        B["User clicks Shuffle"]
    end

    subgraph "Code Entity Space"
        A --> C["dispatch('alpha')"]
        B --> D["dispatch('shuffle')"]
        
        C --> E["sort(clients)"]
        D --> F["shuffle(arr)"]
        
        E --> G["useReducer State Update"]
        F --> G
        
        G --> H["Component Re-render"]
    end
```
**Sources:**
- [docs/snippets/ClientShowcase.jsx:7-24]()
- [docs/snippets/ClientShowcase.jsx:51-52]()

### Logo Rendering and Scaling
The `Logo` sub-component handles theme switching. It renders two `<img>` tags; one is hidden in dark mode (`dark:hidden`), and the other is hidden in light mode (`hidden dark:block`) using Tailwind CSS utility classes [docs/snippets/ClientShowcase.jsx:28-29]().

The container for the logo uses a fixed height of `80px` and a dynamic width calculated as `150 * (client.scale || 1)` to normalize logos with different aspect ratios [docs/snippets/ClientShowcase.jsx:58]().

**Sources:**
- [docs/snippets/ClientShowcase.jsx:26-31]()
- [docs/snippets/ClientShowcase.jsx:58-60]()

---

## Component Integration

The component is integrated into the documentation site by importing both the raw data and the React component into an MDX file.

Title: Component Integration Map
```mermaid
graph LR
    subgraph "File System"
        DATA["docs/snippets/clients.jsx"]
        COMP["docs/snippets/ClientShowcase.jsx"]
        PAGE["docs/clients.mdx"]
    end

    subgraph "Logic"
        DATA -- "export const clients" --> PAGE
        COMP -- "export const ClientShowcase" --> PAGE
        PAGE -- "render <ClientShowcase clients={clients} />" --> UI["Browser DOM"]
    end
```

### Contribution Workflow
To add a new client to the showcase, contributors follow a three-step process as outlined in the project's documentation comments:
1. Upload logo assets to `/images/logos/[logo-name]/` [docs/snippets/clients.jsx:5]().
2. Add an entry to the `clients` array in `docs/snippets/clients.jsx` [docs/snippets/clients.jsx:8]().
3. Ensure both `lightSrc` and `darkSrc` paths are correctly mapped [docs/snippets/clients.jsx:13-14]().

**Sources:**
- [docs/snippets/clients.jsx:1-8]()
- [docs/clients.mdx:6-9]()
- [docs/snippets/ClientShowcase.jsx:1-6]()

---

# Page: Partner Logo Assets

# Partner Logo Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/images/logos/bub/bub-dark.svg](docs/images/logos/bub/bub-dark.svg)
- [docs/images/logos/bub/bub-light.svg](docs/images/logos/bub/bub-light.svg)
- [docs/images/logos/deepcode/deepcode-logo-dark.svg](docs/images/logos/deepcode/deepcode-logo-dark.svg)
- [docs/images/logos/deepcode/deepcode-logo-light.svg](docs/images/logos/deepcode/deepcode-logo-light.svg)
- [docs/images/logos/pulumi-neo/pulumi-neo-logo-dark.svg](docs/images/logos/pulumi-neo/pulumi-neo-logo-dark.svg)
- [docs/images/logos/pulumi-neo/pulumi-neo-logo-light.svg](docs/images/logos/pulumi-neo/pulumi-neo-logo-light.svg)
- [docs/images/logos/superconductor/superconductor-wordmark-dark.svg](docs/images/logos/superconductor/superconductor-wordmark-dark.svg)
- [docs/images/logos/superconductor/superconductor-wordmark-light.svg](docs/images/logos/superconductor/superconductor-wordmark-light.svg)
- [docs/images/logos/vtcode/vt_code_dark.svg](docs/images/logos/vtcode/vt_code_dark.svg)
- [docs/images/logos/vtcode/vt_code_light.svg](docs/images/logos/vtcode/vt_code_light.svg)
- [docs/images/logos/zeroclaw/zeroclaw-logo-dark.png](docs/images/logos/zeroclaw/zeroclaw-logo-dark.png)
- [docs/images/logos/zeroclaw/zeroclaw-logo-light.png](docs/images/logos/zeroclaw/zeroclaw-logo-light.png)
- [docs/snippets/clients.jsx](docs/snippets/clients.jsx)

</details>



## Purpose and Scope

This document describes the organization, naming conventions, and structure of the 27+ partner logo assets used in the Agent Skills documentation site. These logos represent platforms and tools that support the Agent Skills standard and are displayed in the `LogoCarousel` component on the documentation homepage and the `ClientShowcase` component.

For information about the component architecture that consumes these assets, see [LogoCarousel Component](6.2) and [ClientShowcase Component](6.3).

## Directory Structure

Partner logos are organized in a hierarchical directory structure under `docs/images/logos/` where each product or platform has its own subdirectory containing theme-specific variants.

```text
docs/images/logos/
├── vtcode/
│   ├── vt_code_dark.svg
│   └── vt_code_light.svg
├── bub/
│   ├── bub-dark.svg
│   └── bub-light.svg
├── zeroclaw/
│   ├── zeroclaw-logo-dark.png
│   └── zeroclaw-logo-light.png
├── pulumi-neo/
│   ├── pulumi-neo-logo-dark.svg
│   └── pulumi-neo-logo-light.svg
├── superconductor/
│   ├── superconductor-wordmark-dark.svg
│   └── superconductor-wordmark-light.svg
└── [22+ more product directories]
```

Each product directory typically contains at least two variants: one optimized for light backgrounds (usually featuring dark text/icons) and one for dark backgrounds (usually featuring white or light-colored text/icons).

**Sources:** [docs/images/logos/vtcode/vt_code_light.svg:1-5](), [docs/images/logos/bub/bub-light.svg:1-4](), [docs/images/logos/zeroclaw/zeroclaw-logo-light.png:1-3](), [docs/images/logos/pulumi-neo/pulumi-neo-logo-light.svg:1-6](), [docs/images/logos/superconductor/superconductor-wordmark-light.svg:1-19]()

## Naming Conventions

### Standard Patterns

Logo files follow several naming patterns based on their theme optimization, as defined in the `clients` data structure [docs/snippets/clients.jsx:8-143]().

| Pattern | Description | Examples |
| :--- | :--- | :--- |
| `*-light.svg` | Designed for light backgrounds (dark content) | `bub-light.svg`, `autohand-light.svg` |
| `*-dark.svg` | Designed for dark backgrounds (light content) | `bub-dark.svg`, `autohand-dark.svg` |
| `*-wordmark-light.svg` | Text-based variant for light themes | `superconductor-wordmark-light.svg`, `opencode-wordmark-light.svg` |
| `*-logo-black.png` | Rasterized black variant | `goose-logo-black.png` [docs/snippets/clients.jsx:111]() |
| `*-logo-white.png` | Rasterized white variant | `goose-logo-white.png` [docs/snippets/clients.jsx:112]() |

### File Format Support

The repository utilizes both vector and raster formats, though SVG is preferred for scalability and precision.

- **SVG**: Most common format, ensuring crisp rendering and theme-aware fill adjustments (e.g., `vt_code_dark.svg` [docs/images/logos/vtcode/vt_code_dark.svg:1]()).
- **PNG**: Used for specific partners like ZeroClaw or Goose where vector assets were unavailable (e.g., `zeroclaw-logo-light.png` [docs/snippets/clients.jsx:21]()).

**Sources:** [docs/images/logos/vtcode/vt_code_dark.svg:1](), [docs/snippets/clients.jsx:21-22](), [docs/snippets/clients.jsx:111-112](), [docs/images/logos/superconductor/superconductor-wordmark-dark.svg:1]()

## Implementation Examples

### Theme-Specific Color Values

The light and dark variants adjust the `fill` attributes of SVG paths or text elements to ensure contrast against the documentation background.

#### Light Background Variant (Dark Text)
In `vt_code_light.svg`, the text element uses a black fill (`#000`) to remain visible on the light theme.
**Source:** [docs/images/logos/vtcode/vt_code_light.svg:2]()

#### Dark Background Variant (Light Text)
In `vt_code_dark.svg`, the same text element is switched to a white fill (`#fff`) for the dark theme.
**Source:** [docs/images/logos/vtcode/vt_code_dark.svg:2]()

### Path-Based Fill Management
For complex wordmarks like Pulumi Neo, the SVG paths themselves contain explicit fill values that change per theme.
- `pulumi-neo-logo-light.svg` uses `fill="#5A30C5"` for the primary icon paths [docs/images/logos/pulumi-neo/pulumi-neo-logo-light.svg:3-4]().
- `pulumi-neo-logo-dark.svg` uses `fill="#C3BDFF"` for the same paths to provide better visibility on dark backgrounds [docs/images/logos/pulumi-neo/pulumi-neo-logo-dark.svg:3-4]().
- Both variants use a background `rect` with theme-appropriate colors: `#F5F5FF` for light [docs/images/logos/pulumi-neo/pulumi-neo-logo-light.svg:2]() and `#231F33` for dark [docs/images/logos/pulumi-neo/pulumi-neo-logo-dark.svg:2]().

## Asset Integration Flow

The following diagram illustrates how raw SVG and PNG assets are associated with code entities and rendered in the documentation UI.

### Logo Rendering Pipeline

```mermaid
graph TD
    subgraph "Filesystem Space"
        SVG_L["vt_code_light.svg"]
        SVG_D["vt_code_dark.svg"]
        PNG_Z["zeroclaw-logo-light.png"]
    end

    subgraph "Code Entity Space"
        DATA["clients array in clients.jsx"]
        ENTRY_VT["{ name: 'VT Code', lightSrc: '/images/logos/vtcode/vt_code_light.svg', ... }"]
        COMP["ClientShowcase Component"]
    end

    subgraph "Natural Language / UI Space"
        UI_L["Light Mode UI (dark logos)"]
        UI_D["Dark Mode UI (light logos)"]
    end

    SVG_L -->|Path reference| ENTRY_VT
    SVG_D -->|Path reference| ENTRY_VT
    PNG_Z -->|Path reference| DATA
    DATA -->|Contains| ENTRY_VT
    ENTRY_VT -->|Mapped by| COMP
    
    COMP -->|renders lightSrc| UI_L
    COMP -->|renders darkSrc| UI_D
```

**Sources:** [docs/snippets/clients.jsx:8-143](), [docs/images/logos/vtcode/vt_code_light.svg:1-5](), [docs/images/logos/vtcode/vt_code_dark.svg:1-5]()

### Directory Mapping to Client Metadata

The logos are mapped to client metadata in `docs/snippets/clients.jsx`, which acts as the single source of truth for partner assets.

```mermaid
graph LR
    subgraph "Metadata Entity"
        CLIENT["Object in clients array"]
        NAME["name: 'DeepCode'"]
        DESC["description: '...'"]
    end

    subgraph "Logo Asset Paths"
        DC_L["/images/logos/deepcode/deepcode-logo-light.svg"]
        DC_D["/images/logos/deepcode/deepcode-logo-dark.svg"]
    end

    CLIENT --- NAME
    CLIENT --- DESC
    CLIENT --- DC_L
    CLIENT --- DC_D
```

**Sources:** [docs/snippets/clients.jsx:8-143](), [docs/images/logos/deepcode/deepcode-logo-light.svg:1](), [docs/images/logos/deepcode/deepcode-logo-dark.svg:1]()

## Asset Specifications

### SVG Optimization
Partner logos include XML headers and viewbox definitions to ensure proper scaling.

- **VT Code**: Uses a standard `400x120` viewbox with `SF Pro Display` font styling [docs/images/logos/vtcode/vt_code_dark.svg:1-2]().
- **Bub**: Uses a compact `116x102` viewbox with detailed path definitions for the mascot [docs/images/logos/bub/bub-light.svg:1-3]().
- **DeepCode**: Uses a large `1839.5x1440.97` viewbox for high-fidelity vector detail, utilizing a single class `.cls-1` for brand color management [docs/images/logos/deepcode/deepcode-logo-light.svg:1]().
- **Pulumi Neo**: Uses a square `200x200` viewbox with rounded corners (`rx="16"`) on the background container [docs/images/logos/pulumi-neo/pulumi-neo-logo-light.svg:1-2]().

### Visual Consistency
To maintain a uniform look:
1. **Aspect Ratio**: Most logos are horizontal lockups (e.g., VT Code, Superconductor).
2. **Scaling**: The `clients` metadata can include a `scale` property (e.g., `0.8` for Autohand [docs/snippets/clients.jsx:41](), Mux [docs/snippets/clients.jsx:69](), or Amp [docs/snippets/clients.jsx:87]()) to normalize visual weight across different logo shapes.
3. **Theme Logic**: The documentation site typically swaps the `src` attribute of an `<img>` tag between `lightSrc` and `darkSrc` based on the user's system preference or site toggle.

**Sources:** [docs/images/logos/vtcode/vt_code_dark.svg:1](), [docs/images/logos/bub/bub-light.svg:1](), [docs/images/logos/deepcode/deepcode-logo-light.svg:1](), [docs/snippets/clients.jsx:41](), [docs/snippets/clients.jsx:69](), [docs/snippets/clients.jsx:87]()

---

# Page: Documentation Styling

# Documentation Styling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/home.mdx](docs/home.mdx)
- [docs/snippets/LogoCarousel.jsx](docs/snippets/LogoCarousel.jsx)
- [docs/style.css](docs/style.css)

</details>



This page documents the custom CSS styling implemented for the Agent Skills documentation site. These styles extend the base Mintlify theme to provide specialized functionality such as hierarchical section numbering, animated logo carousels, and theme-aware visual enhancements.

## Overview

The documentation's visual identity and custom behavior are primarily defined in `docs/style.css`. This stylesheet manages:

*   **Auto-numbered Headings**: A dynamic numbering system for `h2` through `h6` elements.
*   **Logo Carousel Animations**: Smooth, infinite-scroll transitions for partner logos.
*   **Typography Hierarchy**: Fine-tuned font weights and monospace configurations.
*   **Theme Integration**: Support for light and dark modes using standard CSS variables and utility classes.

**Sources**: [docs/style.css:1-108]()

## Base Content Styling

The core content area uses the `#content-area` selector to apply foundational typography rules.

### Typography and Hierarchy
The site utilizes a specific monospace stack, prioritizing JetBrains Mono for code blocks and technical identifiers.

| Element | Style Rule | Purpose |
| :--- | :--- | :--- |
| `--font-mono` | `var(--font-jetbrains-mono), ui-monospace, ...` | Sets the global monospace font stack [docs/style.css:2-2](). |
| `h5` | `font-weight: 500` | Medium weight for sub-section headings [docs/style.css:4-6](). |
| `h6` | `font-weight: 400` | Normal weight for the deepest heading level [docs/style.css:8-10](). |

**Sources**: [docs/style.css:1-11]()

## Automatic Section Numbering

The documentation employs a hierarchical numbering system (e.g., 1.1, 1.1.1) implemented entirely in CSS. This system is "opt-in" and only activates when a specific trigger element is present.

### Activation Mechanism
The numbering logic is wrapped in a `:has()` pseudo-class selector. It remains inactive unless the page includes an element with the ID `enable-section-numbers` [docs/style.css:17-21]().

**Heading Numbering Logic Flow**

```mermaid
graph TD
    subgraph "Natural Language Space"
        ["Documentation Page"]
        ["Section Numbering Toggle"]
    end

    subgraph "Code Entity Space"
        CSS_Trigger["#enable-section-numbers"]
        CSS_Logic["body:has(#enable-section-numbers)"]
        CSS_Counter["counter-reset: h2-counter ..."]
        CSS_Pseudo["h2[id]::before { content: counter(h2-counter) }"]
    end

    ["Documentation Page"] --> CSS_Trigger
    ["Section Numbering Toggle"] --> CSS_Trigger
    CSS_Trigger --> CSS_Logic
    CSS_Logic --> CSS_Counter
    CSS_Counter --> CSS_Pseudo
```
**Sources**: [docs/style.css:17-21]()

### Counter Implementation
The system uses five CSS counters: `h2-counter`, `h3-counter`, `h4-counter`, `h5-counter`, and `h6-counter`.

1.  **Initialization**: Counters are reset at the `#content-area` and `#table-of-contents` levels [docs/style.css:22-25]().
2.  **Hierarchical Reset**: When a higher-level heading is encountered, all subordinate counters are reset (e.g., an `h3` resets counters for `h4` through `h6`) [docs/style.css:32-35]().
3.  **Incrementing**: Each heading level increments its specific counter [docs/style.css:50-50]().
4.  **Content Injection**: The `::before` pseudo-element injects the combined counter string (e.g., `counter(h2-counter) "." counter(h3-counter)`) before the heading text [docs/style.css:57-57]().

This logic is mirrored for the Table of Contents (`#table-of-contents`), ensuring that the navigation menu matches the on-page heading numbers [docs/style.css:49-81]().

**Sources**: [docs/style.css:15-82]()

## Logo Carousel Styling

The `LogoCarousel` component relies on specific CSS classes to handle layout and animation. The component logic in `docs/snippets/LogoCarousel.jsx` calculates dynamic durations while `docs/style.css` defines the structural behavior.

### Layout and Track
The carousel consists of a container that clips overflow and an internal "track" that holds the logos in a flex row.

*   **.logo-carousel**: Set to `overflow: hidden` and `width: 100%` [docs/style.css:87-90]().
*   **.logo-carousel-track**: Uses `display: flex` with a `3rem` (48px) gap. The `width` is set to `max-content` to allow the track to extend beyond the viewport for animation [docs/style.css:92-98]().

### Animation: `logo-scroll`
The infinite scroll effect is achieved by translating the track horizontally.

**Logo Animation Data Flow**

```mermaid
graph LR
    subgraph "Natural Language Space"
        ["Partner Logo Strip"]
        ["Smooth Scrolling"]
    end

    subgraph "Code Entity Space"
        CSS_Track[".logo-carousel-track"]
        JS_Duration["cycleDuration = cycleWidth / PX_PER_SECOND"]
        CSS_Anim["@keyframes logo-scroll"]
        CSS_Trans["transform: translateX(calc(-50% - 1.5rem))"]
    end

    ["Partner Logo Strip"] --> CSS_Track
    ["Smooth Scrolling"] --> CSS_Anim
    CSS_Anim --> CSS_Trans
    CSS_Track -- "uses" --> CSS_Anim
    JS_Duration -- "sets style.animation" --> CSS_Track
```

The animation moves the track from `0` to `calc(-50% - 1.5rem)` [docs/style.css:100-103](). This works in tandem with the `LogoCarousel` component, which duplicates the logo set (`doubled` array) to create a seamless loop [docs/snippets/LogoCarousel.jsx:21-46](). The duration is calculated dynamically based on the total width of the logos (`cycleWidth`) and a constant `PX_PER_SECOND` value of 40 [docs/snippets/LogoCarousel.jsx:24-29]().

### Accessibility and Performance
*   **Performance**: The track uses `will-change: transform` to hint to the browser that the element should be promoted to its own compositor layer [docs/style.css:97-97]().
*   **Reduced Motion**: The animation is disabled if the user has requested reduced motion in their system settings via the `@media (prefers-reduced-motion: reduce)` query [docs/style.css:105-107]().

**Sources**: [docs/style.css:86-108](), [docs/snippets/LogoCarousel.jsx:21-49]()

## Theme-Specific Visual Customizations

The documentation site implements theme-aware rendering for graphical assets, particularly for partner logos listed in the ecosystem.

### Image Variants
The `LogoCarousel` component handles light and dark mode logo switching using Tailwind utility classes:
*   **Light Mode**: Images with `dark:hidden` are shown [docs/snippets/LogoCarousel.jsx:33-33]().
*   **Dark Mode**: Images with `hidden dark:block` are shown [docs/snippets/LogoCarousel.jsx:34-34]().

### Visual Constraints
To maintain a clean look, logos in the carousel have specific styling applied via React and CSS:
*   `noZoom` attribute prevents Mintlify's default image zoom behavior [docs/snippets/LogoCarousel.jsx:33-34]().
*   `!my-0` (important margin-y: 0) overrides default Markdown image spacing [docs/snippets/LogoCarousel.jsx:33-34]().
*   `object-contain` ensures logos maintain aspect ratio within their allocated width [docs/snippets/LogoCarousel.jsx:33-34]().
*   Individual logo widths are calculated as `150 * (client.scale || 1)` to allow for per-logo scaling adjustments [docs/snippets/LogoCarousel.jsx:42-42]().
*   The `GAP_PX` constant is set to 48 (matching the `3rem` gap in CSS) to ensure accurate animation duration calculations [docs/snippets/LogoCarousel.jsx:23-28]().

**Sources**: [docs/snippets/LogoCarousel.jsx:23-49](), [docs/style.css:96-96]()

---

# Page: Ecosystem and Adoption

# Ecosystem and Adoption

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/home.mdx](docs/home.mdx)
- [docs/images/logos/zeroclaw/zeroclaw-logo-dark.png](docs/images/logos/zeroclaw/zeroclaw-logo-dark.png)
- [docs/images/logos/zeroclaw/zeroclaw-logo-light.png](docs/images/logos/zeroclaw/zeroclaw-logo-light.png)
- [docs/snippets/LogoCarousel.jsx](docs/snippets/LogoCarousel.jsx)
- [docs/snippets/clients.jsx](docs/snippets/clients.jsx)
- [docs/style.css](docs/style.css)

</details>



## Purpose and Scope

This document provides an overview of the Agent Skills ecosystem, showcasing adoption across 27+ platforms including IDEs, CLIs, and AI agents. It details the value proposition of the open standard and the technical implementation of the ecosystem showcase. For a full catalog of integrated tools, see [Compatible Platforms and Tools](#7.1). For stakeholder benefits, see [Value Propositions](#7.2). For governance and contribution models, see [Open Standard and Governance](#7.3).

## Ecosystem Overview

Agent Skills has achieved broad adoption across the AI development landscape. The ecosystem is categorized into primary segments: IDEs (e.g., VS Code, Cursor), CLI tools (e.g., Claude Code, Gemini CLI), AI Platforms (e.g., OpenHands, Letta), and Development Tools (e.g., GitHub Copilot). 

The ecosystem is technically represented in the codebase through a shared data structure in `docs/snippets/clients.jsx` [docs/snippets/clients.jsx:8-143](), which powers both the animated `LogoCarousel` [docs/snippets/LogoCarousel.jsx:5-49]() on the homepage and the interactive `ClientShowcase` component.

**Sources:** [docs/snippets/clients.jsx:8-143](), [docs/home.mdx:7-49](), [docs/snippets/LogoCarousel.jsx:5-49]()

## Ecosystem Architecture: From Spec to Implementation

The following diagram illustrates how the `SKILL.md` specification bridges the gap between the "Natural Language Space" (instructions) and the "Code Entity Space" (tools and scripts) across various platforms.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"["Natural Language Space"]
        SKILL_MD["SKILL.md Specification"]
        PROMPT["System Prompt Injection"]
    end

    subgraph "CodeEntitySpace"["Code Entity Space (Agent Skills Core)"]
        REF_LIB["skills-ref Library"]
        VALIDATOR["validate() function"]
        PARSER["read_properties() function"]
        PROPERTIES["SkillProperties Class"]
    end

    subgraph "CompatiblePlatforms"["Compatible Platforms (Adoption)"]
        CLAUDE_CODE["'Claude Code'"]
        VS_CODE["'VS Code'"]
        OPEN_HANDS["'OpenHands'"]
        GEMINI_CLI["'Gemini CLI'"]
    end

    SKILL_MD --> PARSER
    PARSER --> PROPERTIES
    PROPERTIES --> VALIDATOR
    VALIDATOR --> REF_LIB
    
    REF_LIB --> PROMPT
    PROMPT --> CLAUDE_CODE
    PROMPT --> VS_CODE
    PROMPT --> OPEN_HANDS
    PROMPT --> GEMINI_CLI
```

**Sources:** [docs/snippets/clients.jsx:18-132](), [docs/home.mdx:10-25]()

## Client Showcase Implementation

The ecosystem is visualized using the `ClientShowcase` and `LogoCarousel` React components. These components manage a list of compatible partners and provide a UI for discovery.

### Technical Data Structure
Each client in the ecosystem is defined by a standard schema in the `clients` array [docs/snippets/clients.jsx:8-143]():
- `name`: Display name of the tool (e.g., "Junie", "ZeroClaw") [docs/snippets/clients.jsx:10-18]().
- `description`: High-level value proposition [docs/snippets/clients.jsx:11-19]().
- `lightSrc` / `darkSrc`: Theme-aware logo paths [docs/snippets/clients.jsx:13-14]().
- `instructionsUrl`: Link to platform-specific setup [docs/snippets/clients.jsx:15-23]().
- `sourceCodeUrl`: Link to open-source implementations (optional) [docs/snippets/clients.jsx:24-33]().

### Component Logic
The `LogoCarousel` component [docs/snippets/LogoCarousel.jsx:5-49]() manages display states, including a "fairness" shuffle using the Fisher-Yates algorithm [docs/snippets/LogoCarousel.jsx:10-17]() to ensure all partners get equal visibility. It uses a CSS animation `logo-scroll` defined in the site's styling [docs/style.css:100-103]() to create a continuous loop.

```mermaid
sequenceDiagram
    participant UI as "LogoCarousel.jsx"
    participant Effect as "useEffect"
    participant Data as "clients.jsx"
    participant Algo as "Fisher-Yates Shuffle"

    UI->>Data: "Import clients array"
    UI->>Effect: "Mount component"
    Effect->>Algo: "Execute shuffle(clients)"
    Algo-->>Effect: "Return randomized array"
    Effect->>UI: "setShuffled(copy)"
    UI->>UI: "Render doubled track for infinite loop"
```

**Sources:** [docs/snippets/clients.jsx:8-143](), [docs/snippets/LogoCarousel.jsx:5-49](), [docs/style.css:87-108]()

## Platform Distribution

The ecosystem currently tracks over 27 integrations. Key highlights include:

| Category | Key Code Entities / Platforms | Primary Integration Path |
| :--- | :--- | :--- |
| **IDEs** | `VS Code`, `Cursor`, `Junie`, `Trae` | Filesystem-based discovery |
| **CLIs** | `Claude Code`, `Gemini CLI`, `Goose`, `Autohand` | Terminal environment / Bash |
| **Platforms** | `OpenHands`, `Letta`, `Mux`, `ZeroClaw` | Tool-based / API integration |
| **Enterprise** | `GitHub Copilot`, `Databricks` | System prompt injection |

**Sources:** [docs/snippets/clients.jsx:8-143](), [docs/home.mdx:10-25]()

## Open Standard and Contribution

Agent Skills is maintained by Anthropic as an open standard [docs/home.mdx:53](). The ecosystem grows through community contributions, specifically via:

1.  **Ecosystem Listings**: Partners can submit PRs to `docs/snippets/clients.jsx` to be featured in the showcase [CONTRIBUTING.md:26-36]().
2.  **AI Disclosure Policy**: All contributions assisted by AI (e.g., `Claude Code`, `ChatGPT`) must be disclosed in the PR [CONTRIBUTING.md:78-86]().
3.  **Governance**: Proposals for spec changes are handled via GitHub Discussions to ensure community alignment before implementation [CONTRIBUTING.md:15-21]().

**Sources:** [CONTRIBUTING.md:1-115](), [docs/snippets/clients.jsx:1-7](), [docs/home.mdx:51-56]()

## Value Proposition Summary

The Agent Skills ecosystem provides a "build once, run anywhere" model for agentic capabilities [docs/home.mdx:31]().
- **For Authors**: Portability across 27+ platforms.
- **For Developers**: Access to a library of pre-validated expert knowledge [docs/home.mdx:29]().
- **For Platforms**: A standardized way to allow users to extend agent capabilities without custom tool development [docs/home.mdx:12]().

For more details, see [Value Propositions](#7.2).

**Sources:** [docs/home.mdx:10-32](), [CONTRIBUTING.md:44-49]()

---

# Page: Compatible Platforms and Tools

# Compatible Platforms and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/images/logos/gemini-cli/gemini-cli-logo_dark.svg](docs/images/logos/gemini-cli/gemini-cli-logo_dark.svg)
- [docs/images/logos/gemini-cli/gemini-cli-logo_light.svg](docs/images/logos/gemini-cli/gemini-cli-logo_light.svg)
- [docs/images/logos/goose/goose-logo-black.png](docs/images/logos/goose/goose-logo-black.png)
- [docs/images/logos/goose/goose-logo-white.png](docs/images/logos/goose/goose-logo-white.png)
- [docs/images/logos/junie/junie-logo-on-dark.svg](docs/images/logos/junie/junie-logo-on-dark.svg)
- [docs/images/logos/junie/junie-logo-on-white.svg](docs/images/logos/junie/junie-logo-on-white.svg)
- [docs/images/logos/openhands/openhands-logo-dark.svg](docs/images/logos/openhands/openhands-logo-dark.svg)
- [docs/images/logos/openhands/openhands-logo-light.svg](docs/images/logos/openhands/openhands-logo-light.svg)
- [docs/images/logos/zeroclaw/zeroclaw-logo-dark.png](docs/images/logos/zeroclaw/zeroclaw-logo-dark.png)
- [docs/images/logos/zeroclaw/zeroclaw-logo-light.png](docs/images/logos/zeroclaw/zeroclaw-logo-light.png)
- [docs/snippets/clients.jsx](docs/snippets/clients.jsx)

</details>



This page catalogs the platforms and tools that have implemented support for Agent Skills. As of the current documentation, over 27 platforms across multiple categories have adopted the Agent Skills standard. This demonstrates the ecosystem's breadth and validates Agent Skills as a viable open standard for extending AI agent capabilities.

## Platform Registry

The following table lists compatible platforms, organized by their primary category. These entries are managed in the central `clients` data structure used by the documentation site [docs/snippets/clients.jsx:8]().

| Platform | Category | URL | Description |
|----------|----------|-----|-------------|
| **Junie** | IDE | [Link](https://junie.jetbrains.com/) | LLM-agnostic coding agent built on IntelliJ Platform [docs/snippets/clients.jsx:11-12](). |
| **ZeroClaw** | Agent Runtime | [Link](https://www.zeroclawlabs.ai/) | Open-source, Rust-first AI agent runtime for local agents [docs/snippets/clients.jsx:18-20](). |
| **Cursor** | IDE | [Link](https://cursor.com/) | AI-first code editor for building features and fixing bugs [docs/snippets/clients.jsx:74-76](). |
| **VS Code** | IDE | [Link](https://code.visualstudio.com/) | Extensible editor with Copilot custom skill support [docs/snippets/clients.jsx:126-128](). |
| **Mux** | IDE | [Link](https://mux.coder.com/) | Parallel coding agents with isolated browser workspaces [docs/snippets/clients.jsx:64-66](). |
| **Gemini CLI** | CLI Tool | [Link](https://geminicli.com) | Open-source agent bringing Gemini to the terminal [docs/snippets/clients.jsx:27-29](). |
| **Autohand Code CLI** | CLI Tool | [Link](https://autohand.ai/) | Autonomous terminal agent using the ReAct pattern [docs/snippets/clients.jsx:36-38](). |
| **OpenCode** | CLI/IDE | [Link](https://opencode.ai/) | Open-source agent for terminal, IDE, or desktop [docs/snippets/clients.jsx:46-48](). |
| **Goose** | CLI Tool | [Link](https://block.github.io/goose/) | Extensible AI agent that executes and tests code [docs/snippets/clients.jsx:108-110](). |
| **Claude Code** | AI Platform | [Link](https://claude.ai/code) | Anthropic's agentic tool for terminal and IDE [docs/snippets/clients.jsx:135-137](). |
| **Claude** | AI Platform | [Link](https://claude.ai/) | Anthropic's AI for complex problem solving and coding [docs/snippets/clients.jsx:143-144](). |
| **OpenHands** | Dev Tool | [Link](https://openhands.dev/) | Open platform for scaling cloud coding agents [docs/snippets/clients.jsx:55-57](). |
| **Letta** | Framework | [Link](https://www.letta.com/) | Platform for building stateful agents with advanced memory [docs/snippets/clients.jsx:91-93](). |
| **Firebender** | Framework | [Link](https://firebender.com/) | Android-native coding agent with emulator integration [docs/snippets/clients.jsx:100-102](). |
| **GitHub Copilot** | Dev Tool | [Link](https://github.com/) | AI pair programmer suggesting lines and functions [docs/snippets/clients.jsx:117-119](). |

Sources: [docs/snippets/clients.jsx:8-144]()

## Ecosystem Distribution

The following diagram visualizes the distribution of the Agent Skills ecosystem across different segments of the developer toolchain.

```mermaid
graph TD
    "AgentSkillsStandard"["Agent Skills Standard"]
    
    subgraph "IDEs_and_Editors"
        "Junie"["Junie"]
        "VSCode"["VS Code"]
        "Cursor"["Cursor"]
        "Mux"["Mux"]
        "Amp"["Amp"]
    end
    
    subgraph "CLI_Tools"
        "GeminiCLI"["Gemini CLI"]
        "AutohandCLI"["Autohand Code CLI"]
        "Goose"["Goose"]
    end
    
    subgraph "AI_Platforms"
        "Claude"["Claude"]
        "ClaudeCode"["Claude Code"]
    end
    
    subgraph "Development_Tools"
        "GitHub"["GitHub Copilot"]
        "OpenCode"["OpenCode"]
        "OpenHands"["OpenHands"]
    end
    
    subgraph "Agent_Runtimes"
        "ZeroClaw"["ZeroClaw"]
        "Letta"["Letta"]
        "Firebender"["Firebender"]
    end
    
    "AgentSkillsStandard" --> "Junie"
    "AgentSkillsStandard" --> "VSCode"
    "AgentSkillsStandard" --> "Cursor"
    "AgentSkillsStandard" --> "Mux"
    "AgentSkillsStandard" --> "Amp"
    
    "AgentSkillsStandard" --> "GeminiCLI"
    "AgentSkillsStandard" --> "AutohandCLI"
    "AgentSkillsStandard" --> "Goose"
    
    "AgentSkillsStandard" --> "Claude"
    "AgentSkillsStandard" --> "ClaudeCode"
    
    "AgentSkillsStandard" --> "GitHub"
    "AgentSkillsStandard" --> "OpenCode"
    "AgentSkillsStandard" --> "OpenHands"
    
    "AgentSkillsStandard" --> "ZeroClaw"
    "AgentSkillsStandard" --> "Letta"
    "AgentSkillsStandard" --> "Firebender"
```

**Figure 1: Agent Skills Ecosystem by Category**

Sources: [docs/snippets/clients.jsx:8-144]()

## Technical Implementation: Data Flow and Assets

The documentation site manages these integrations via a central `clients` array [docs/snippets/clients.jsx:8](). This data structure bridges the gap between the natural language product names and the technical assets (logos) required for rendering.

### Code Entity to Asset Mapping

The following diagram maps specific code entities within the `clients` array to their corresponding filesystem assets.

```mermaid
graph LR
    subgraph "Code_Entities_clients_jsx"
        "E1"["clients[0].name: 'Junie'"]
        "E2"["clients[1].name: 'ZeroClaw'"]
        "E3"["clients[2].name: 'Gemini CLI'"]
        "E4"["clients[13].name: 'VS Code'"]
    end
    
    subgraph "Filesystem_Logo_Assets"
        "A1"["/images/logos/junie/junie-logo-on-dark.svg"]
        "A2"["/images/logos/zeroclaw/zeroclaw-logo-dark.png"]
        "A3"["/images/logos/gemini-cli/gemini-cli-logo_dark.svg"]
        "A4"["/images/logos/vscode/vscode-alt.svg"]
    end
    
    "E1" -- "darkSrc" --> "A1"
    "E2" -- "darkSrc" --> "A2"
    "E3" -- "darkSrc" --> "A3"
    "E4" -- "darkSrc" --> "A4"
```

**Figure 2: Mapping Code Entities to Logo Assets**

Sources: [docs/snippets/clients.jsx:8-141](), [docs/images/logos/junie/junie-logo-on-dark.svg:1-11](), [docs/images/logos/gemini-cli/gemini-cli-logo_dark.svg:1-8](), [docs/images/logos/zeroclaw/zeroclaw-logo-dark.png:1-3]()

## Implementation: Theme-Aware Rendering

Compatible tools require different visual treatments for light and dark modes. The repository stores multiple variants of each logo to support this.

### Asset Structure and Implementation
Logo assets are stored in subdirectories named after the client [docs/snippets/clients.jsx:5](). For example, **OpenHands** includes both `openhands-logo-light.svg` [docs/images/logos/openhands/openhands-logo-light.svg:1]() and `openhands-logo-dark.svg` [docs/images/logos/openhands/openhands-logo-dark.svg:1]().

```mermaid
graph TD
    "ClientObject"["Client Object Entity"]
    "LightMode"["Light Mode Variant"]
    "DarkMode"["Dark Mode Variant"]
    
    "ClientObject" --> "LightMode"
    "ClientObject" --> "DarkMode"
    
    subgraph "OpenHands_Logo_Assets"
        "L1"["openhands-logo-light.svg<br/>fill: 'black'"]
        "D1"["openhands-logo-dark.svg<br/>fill: 'white'"]
    end
    
    "LightMode" --> "L1"
    "DarkMode" --> "D1"
```

**Figure 3: Theme-Aware Asset Selection**

Sources: [docs/images/logos/openhands/openhands-logo-light.svg:2-10](), [docs/images/logos/openhands/openhands-logo-dark.svg:2-10](), [docs/snippets/clients.jsx:58-59]()

## Client Entry Schema

Each entry in the `clients` array [docs/snippets/clients.jsx:8]() must conform to a specific schema to be rendered correctly.

| Field | Type | Description |
|-------|------|-------------|
| `name` | `string` | The display name of the platform (e.g., "Junie" [docs/snippets/clients.jsx:10]()). |
| `description` | `string` | A technical summary of the tool's purpose [docs/snippets/clients.jsx:11](). |
| `url` | `string` | The primary product or project website [docs/snippets/clients.jsx:12](). |
| `lightSrc` | `string` | Path to the light-theme asset [docs/snippets/clients.jsx:13](). |
| `darkSrc` | `string` | Path to the dark-theme asset [docs/snippets/clients.jsx:14](). |
| `instructionsUrl` | `string` | Deep link to the platform's Agent Skills setup guide [docs/snippets/clients.jsx:15](). |
| `sourceCodeUrl` | `string` | (Optional) Link to the implementation's source code [docs/snippets/clients.jsx:24](). |
| `scale` | `number` | (Optional) Visual scaling factor for the logo grid [docs/snippets/clients.jsx:41](). |

### Scaling and Normalization
Some logos, like **Autohand** [docs/snippets/clients.jsx:41]() or **Mux** [docs/snippets/clients.jsx:69](), use a `scale` property to ensure visual consistency within the showcase grid. This metadata allows the UI to normalize different SVG viewbox dimensions.

Sources: [docs/snippets/clients.jsx:8-144]()

---

# Page: Value Propositions

# Value Propositions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/images/logos/zeroclaw/zeroclaw-logo-dark.png](docs/images/logos/zeroclaw/zeroclaw-logo-dark.png)
- [docs/images/logos/zeroclaw/zeroclaw-logo-light.png](docs/images/logos/zeroclaw/zeroclaw-logo-light.png)
- [docs/snippets/clients.jsx](docs/snippets/clients.jsx)

</details>



This document details the value propositions of the Agent Skills format for three primary stakeholder groups: skill authors, agent developers, and teams/enterprises. It explains how specific features of the `SKILL.md` format and ecosystem architecture enable these benefits.

For information about the specific platforms and tools that support Agent Skills, see [7.1. Compatible Platforms and Tools](). For details about the governance and evolution of the standard, see [7.3. Open Standard and Governance]().

---

## Stakeholder Value Model

The Agent Skills format creates value through a three-sided ecosystem where each stakeholder group receives distinct benefits while contributing to the overall network effect.

### Ecosystem Value Flow
Title: "Stakeholder Interaction and Format Benefits"
```mermaid
graph TD
    subgraph Stakeholders["Stakeholders"]
        subgraph SkillAuthors["Skill Authors"]
            BUILD["Build once, deploy everywhere"]
            REUSE["Reusable skill packages"]
            VERSION["Version control compatible"]
        end
        
        subgraph AgentDevs["Agent Developers"]
            EXTENSIBLE["User-extensible agents"]
            NO_TRAIN["No pre-training required"]
            CONTEXT["Efficient context usage"]
        end
        
        subgraph Enterprises["Teams & Enterprises"]
            PORTABLE["Portable knowledge packages"]
            AUDIT["Auditable workflows"]
            STANDARD["Standard format interoperability"]
        end
    end
    
    subgraph Format["SKILL.md Format Specification"]
        YAML["YAML frontmatter metadata"]
        MARKDOWN["Markdown instructions"]
        RESOURCES["Optional resource directories"]
        DISCOVERY["Progressive disclosure model"]
    end
    
    BUILD --> Format
    EXTENSIBLE --> Format
    PORTABLE --> Format
    
    Format --> REUSE
    Format --> NO_TRAIN
    Format --> AUDIT
    
    DISCOVERY --> CONTEXT
    YAML --> VERSION
    STANDARD --> REUSE
```

**Sources:** [README.md:7-12](), [README.md:22-29]()

---

## Skill Authors: Build Once, Deploy Everywhere

Skill authors gain the ability to create capabilities that work across multiple agent platforms without modification [README.md:28-28]().

### Multi-Platform Compatibility

The standardized `SKILL.md` format ensures that a single skill package can be consumed by any agent system that supports the Agent Skills specification [README.md:10-11]().

| Value Proposition | Technical Enabler | Agent System Requirement |
|-------------------|-------------------|--------------------------|
| Write once, run anywhere | Standardized `SKILL.md` format | Parse YAML frontmatter |
| Broad distribution | Large number of AI tools | Implement discovery phase |
| Consistent behavior | Specification-defined semantics | Load instructions on activation |
| Version control friendly | Plain text format | Handle filesystem paths |

### Deployment Architecture
Title: "Skill Distribution to Compatible Clients"
```mermaid
graph LR
    AUTHOR["Skill Author"]
    
    subgraph SkillPackage["Skill Package Folder"]
        SKILL_MD["SKILL.md<br/>metadata + instructions"]
        SCRIPTS["scripts/<br/>Optional executable code"]
        REFS["references/<br/>Optional documentation"]
        ASSETS["assets/<br/>Optional templates"]
    end
    
    AUTHOR -->|"Creates"| SKILL_MD
    SKILL_MD --- SCRIPTS
    SKILL_MD --- REFS
    SKILL_MD --- ASSETS
    
    subgraph Agents["Compatible Agent Systems"]
        IDE["IDE (e.g., Cursor, VS Code)"]
        CLI["CLI (e.g., Claude Code, Gemini CLI)"]
        PLATFORMS["AI Platforms (e.g., Letta, OpenHands)"]
        DEVTOOLS["Development Tools (e.g., Junie)"]
    end
    
    SkillPackage --> IDE
    SkillPackage --> CLI
    SkillPackage --> PLATFORMS
    SkillPackage --> DEVTOOLS
```

**Sources:** [README.md:13-20](), [docs/snippets/clients.jsx:8-144]()

---

## Agent Developers: User-Provided Capabilities

Agent developers benefit from an extensibility mechanism that allows end users to provide new capabilities without requiring model updates or pre-training [README.md:24-25]().

### Zero Pre-Training Extension Model

The Agent Skills format enables capability extension without fine-tuning or complex retrieval-augmented generation (RAG) infrastructure. Agents load skills through a structured lifecycle [README.md:32-40]().

### Code Entity Integration Flow
Title: "Code Entity Mapping for Agent Integration"
```mermaid
graph TD
    subgraph Filesystem["Filesystem Space"]
        DIR["skill-directory/"]
        S_MD["SKILL.md"]
    end

    subgraph CodeSpace["Code Entity Space (Reference Implementation)"]
        PARSER["parser.py"]
        PROPS["SkillProperties class"]
        VALIDATOR["validator.py"]
        PROMPT_GEN["prompt.py"]
    end

    subgraph AgentLogic["Agent Runtime Lifecycle"]
        DISCOVERY["Discovery Phase (Stage 1)"]
        ACTIVATION["Activation Phase (Stage 2)"]
    end

    S_MD -->|"Parsed by"| PARSER
    PARSER -->|"Populates"| PROPS
    PROPS -->|"Verified by"| VALIDATOR
    PROPS -->|"Input to"| PROMPT_GEN
    PROMPT_GEN -->|"Generates XML for"| DISCOVERY
    S_MD -->|"Read full text for"| ACTIVATION
```

**Sources:** [README.md:13-20](), [README.md:32-40]()

### Progressive Disclosure for Context Efficiency

The three-phase progressive disclosure model minimizes context window consumption while maintaining full capability access [README.md:32-40]().

| Phase | Content Loaded | Context Cost | Trigger |
|-------|----------------|--------------|---------|
| **Discovery** | `name`, `description` | Minimal (Metadata only) | Agent startup / scanning [README.md:34-34]() |
| **Activation** | Full `SKILL.md` instructions | Moderate (Instructions) | Task matches description [README.md:36-36]() |
| **Execution** | `scripts/`, `references/`, `assets/` | Variable (On-demand) | Agent follows instructions [README.md:38-40]() |

**Sources:** [README.md:32-40]()

---

## Teams and Enterprises: Portable Knowledge Packages

Teams and enterprises gain the ability to capture and share organizational knowledge in a standardized, portable format [README.md:24-29]().

### Knowledge Portability and Governance

Skills packages encapsulate domain expertise that can be shared across teams and version-controlled like code [README.md:24-26]().

| Use Case | Implementation | Business Value |
|----------|----------------|-------|
| Domain expertise | `SKILL.md` with specialized knowledge | Reusable instructions [README.md:26-26]() |
| Repeatable workflows | `SKILL.md` + procedural instructions | Consistent procedures [README.md:27-27]() |
| Cross-product reuse | Standardized directory structure | Interoperability [README.md:28-28]() |

### Knowledge Capture Workflow
Title: "From Domain Expertise to Portable Skill"
```mermaid
graph TD
    subgraph ExpertSpace["Natural Language Space"]
        EXP["Domain Expert Expertise"]
        PROC["Standard Operating Procedure"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        SKILL_FILE["SKILL.md File"]
        FRONTMATTER["YAML Frontmatter"]
        BODY["Markdown Body"]
        SCRIPTS_DIR["scripts/ directory"]
    end

    EXP -->|"Formalized into"| PROC
    PROC -->|"Written to"| BODY
    PROC -->|"Metadata defined in"| FRONTMATTER
    PROC -->|"Automation scripts in"| SCRIPTS_DIR
    
    subgraph Distribution["Enterprise Distribution"]
        GIT["Git Repository"]
        CI["CI/CD Validation"]
    end

    SKILL_FILE --> GIT
    SCRIPTS_DIR --> GIT
    GIT --> CI
```

**Sources:** [README.md:9-20](), [README.md:22-29]()

---

## Technical Enablers

### Format Features to Value Mapping

| Format Feature | Technical Detail | Value Enabled |
|----------------|------------------|---------------|
| **YAML Frontmatter** | `name`, `description` | Efficient discovery and indexing [README.md:11-11]() |
| **Markdown Body** | Instructions and workflows | Human-readable and AI-executable logic [README.md:11-11]() |
| **Directory Structure** | `scripts/`, `references/`, `assets/` | Full resource bundling for complex tasks [README.md:14-20]() |
| **Open Standard** | Apache 2.0 / CC-BY-4.0 | No vendor lock-in; community-driven [README.md:57-59]() |

### Open Standard Benefits

The open standard nature of Agent Skills, originally developed by Anthropic and open to community contributions, provides transparency and trust for enterprise adoption [README.md:53-56]().

*   **Interoperability**: Build a skill once and use it across any skills-compatible agent [README.md:28-28]().
*   **Permissive Licensing**: Code is under Apache 2.0, documentation under CC-BY-4.0 [README.md:57-59]().
*   **Community Driven**: The standard is open to contributions from the broader ecosystem [README.md:53-56]().

**Sources:** [README.md:53-59]()

---

# Page: Open Standard and Governance

# Open Standard and Governance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/home.mdx](docs/home.mdx)
- [docs/snippets/LogoCarousel.jsx](docs/snippets/LogoCarousel.jsx)
- [docs/style.css](docs/style.css)

</details>



This page explains the open standard nature of Agent Skills, the governance model maintained by Anthropic, and the structured process for community contributions. It details how the ecosystem evolves through public discourse, technical contributions, and a rigorous disclosure policy for AI-assisted work.

## Purpose and Scope

Agent Skills is an open format designed to provide a universal language for extending AI agent capabilities [docs/home.mdx:12-14](). By maintaining the specification as an open standard, the project ensures that skills remain portable across diverse agent platforms, preventing vendor lock-in and fostering a shared library of machine expertise [docs/home.mdx:25-32]().

Sources: [docs/home.mdx:12-32]()

## Governance Model and Anthropic's Role

Agent Skills was originally developed by **Anthropic** and released as an open standard [docs/home.mdx:53-54](). While Anthropic acts as the primary steward and maintainer of the core specification and documentation, the project's evolution is driven by real-world implementation challenges faced by the broader ecosystem [CONTRIBUTING.md:19-20]().

### Maintenance Responsibilities
- **Specification Authority**: Defining the `SKILL.md` format and the three-phase progressive disclosure model (Discovery, Activation, Execution) [docs/home.mdx:33-43]().
- **Reference Implementation**: Maintaining the `skills-ref/` directory and associated tooling [CONTRIBUTING.md:38-40]().
- **Ecosystem Curation**: Reviewing and approving ecosystem listings and partner logos [CONTRIBUTING.md:26-36]().
- **Community Moderation**: Managing GitHub Issues and Discussions to guide the project's roadmap [CONTRIBUTING.md:15-24]().

Sources: [docs/home.mdx:33-54](), [CONTRIBUTING.md:15-40]()

## Community Contribution Model

The project utilizes GitHub as the central hub for governance and collaboration. Contributions are categorized into specific channels to ensure high-signal feedback and maintain a high bar for specification changes [CONTRIBUTING.md:21-22]().

### Feedback Channels

| Channel | Purpose | Source |
| :--- | :--- | :--- |
| **GitHub Issues** | Concrete bug reports in the spec, documentation, or reference library. | [CONTRIBUTING.md:11-14]() |
| **GitHub Discussions** | Feature requests, spec design questions, proposals, and open-ended feedback. | [CONTRIBUTING.md:15-17]() |
| **Pull Requests** | Direct contributions to documentation, ecosystem listings, or bug fixes. | [CONTRIBUTING.md:69-74]() |

### Contribution Workflow

The following diagram illustrates how a community proposal moves from an idea to an integrated part of the standard, bridging the gap between natural language requests and the codebase.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"["Natural Language Space (Community)"]
        IDEA["Feature Idea / Problem"]
        DISC["GitHub Discussions"]
        DISC_URL["github.com/agentskills/agentskills/discussions"]
    end

    subgraph "CodeSpecSpace"["Code & Spec Space (Implementation)"]
        PR["Pull Request"]
        DOCS["docs/ directory"]
        REF["skills-ref/ directory"]
        CLIENTS["docs/snippets/clients.jsx"]
    end

    IDEA --> DISC
    DISC --- DISC_URL
    DISC -- "If validated" --> PR
    PR --> DOCS
    PR --> REF
    PR --> CLIENTS
    
    subgraph "GovernanceGate"["Governance Gate (Anthropic)"]
        REVIEW["Maintainer Review"]
        MERGE["Merge to main branch"]
    end

    DOCS --> REVIEW
    REF --> REVIEW
    CLIENTS --> REVIEW
    REVIEW --> MERGE
```
**Diagram: Contribution Data Flow**
Sources: [CONTRIBUTING.md:9-17](), [CONTRIBUTING.md:69-74](), [README.md:53-56]()

## Ecosystem Listings and Partner Integration

The Agent Skills ecosystem is showcased on the documentation site through partner listings. To be included, products must be publicly available and able to discover and execute skills today [CONTRIBUTING.md:28-29]().

### Submission Requirements
Contributors wishing to add their platform to the ecosystem must submit a Pull Request with:
1.  **Logo Assets**: SVG (preferred) or PNG variants (min 200x200px) for light and dark modes, following the naming convention in `docs/images/logos/` [CONTRIBUTING.md:30-32]().
2.  **A Client Entry**: A structured object added to the array in `docs/snippets/clients.jsx` [CONTRIBUTING.md:33-33]().
3.  **Product Information**: Name, link, and documentation showing the implementation [CONTRIBUTING.md:34-34]().

### Client Data Structure and Rendering
The `clients` array drives UI components like the `LogoCarousel` [docs/home.mdx:49-49](). The `LogoCarousel` component shuffles this list on mount using a Fisher-Yates shuffle algorithm to ensure fair exposure [docs/snippets/LogoCarousel.jsx:9-19]().

```mermaid
graph LR
    subgraph "CodeEntitySpace"["Code Entity Space"]
        C_JSX["docs/snippets/clients.jsx"]
        C_ARRAY["const clients = [...]"]
        SHUFFLE["LogoCarousel.jsx:shuffle()"]
    end

    subgraph "UIComponentSpace"["UI Component Space"]
        CAROUSEL["LogoCarousel.jsx"]
        TRACK["div.logo-carousel-track"]
    end

    C_JSX --> C_ARRAY
    C_ARRAY --> SHUFFLE
    SHUFFLE -- "setShuffled" --> CAROUSEL
    CAROUSEL -- "maps to" --> TRACK
    
    subgraph "Attributes"["Client Attributes"]
        ATTR_NAME["name"]
        ATTR_URL["url"]
        ATTR_LIGHT["lightSrc"]
        ATTR_DARK["darkSrc"]
        ATTR_SCALE["scale"]
    end
    
    C_ARRAY --- ATTR_NAME
    C_ARRAY --- ATTR_URL
    C_ARRAY --- ATTR_LIGHT
    C_ARRAY --- ATTR_DARK
    C_ARRAY --- ATTR_SCALE
```
**Diagram: Ecosystem Data Mapping and UI Logic**
Sources: [docs/home.mdx:7-8](), [CONTRIBUTING.md:30-34](), [docs/snippets/LogoCarousel.jsx:9-28]()

## AI Disclosure Policy

Given the nature of the project, many contributors use AI agents to assist in development. The project enforces a mandatory disclosure policy for such contributions [CONTRIBUTING.md:78-80]().

### Disclosure Rules
- **Mandatory Disclosure**: Any AI assistance (e.g., Claude Code, ChatGPT) must be disclosed in the PR or issue, including the extent of use [CONTRIBUTING.md:81-85]().
- **Exceptions**: Trivial spacing or typo fixes do not require disclosure [CONTRIBUTING.md:87-88]().
- **Human Understanding**: Contributors must personally understand the changes and provide a clear rationale for how they fit within Agent Skills goals [CONTRIBUTING.md:99-106]().
- **Enforcement**: Maintainers reserve the right to close submissions that do not follow the disclosure policy [CONTRIBUTING.md:108-110]().

Sources: [CONTRIBUTING.md:78-111]()

## Licensing and Roadmap

### Licensing Terms
Agent Skills uses a dual-licensing approach to maximize both adoption and contribution:
- **Code & Specification**: Licensed under **Apache License 2.0** [README.md:59-59](). This includes the `skills-ref` library and the format definitions [LICENSE:1-6]().
- **Documentation**: Licensed under **CC-BY-4.0** [README.md:59-59]().

### Ecosystem Evolution Roadmap
The project is currently in an early, focused stage. The roadmap prioritizes:
1.  **Core Stability**: Iterating on the core specification before accepting major architectural changes [CONTRIBUTING.md:47-49]().
2.  **Reference Tooling**: Determining the long-term direction for the `skills-ref` library; code contributions to this library are currently restricted [CONTRIBUTING.md:38-40]().
3.  **Wider Adoption**: Expanding the list of compatible platforms through community-submitted listings [CONTRIBUTING.md:26-29]().

**Currently Not Accepting**:
- **Skill Submissions**: The repository does not currently maintain a directory of community skills [CONTRIBUTING.md:44-46]().
- **Major Architectural Changes**: Large-scale redesigns are considered premature during this iteration phase [CONTRIBUTING.md:47-49]().

Sources: [README.md:58-60](), [CONTRIBUTING.md:38-50](), [LICENSE:1-65]()

---

# Page: Repository Configuration

# Repository Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/hooks/session-start.sh](.claude/hooks/session-start.sh)
- [.claude/settings.json](.claude/settings.json)
- [.gitignore](.gitignore)
- [docs/CLAUDE.md](docs/CLAUDE.md)
- [docs/README.md](docs/README.md)
- [package.json](package.json)

</details>



## Purpose and Scope

This document details the configuration files that govern the Agent Skills repository's development environment, version control behavior, and AI-assisted coding integration. It covers how the repository manages file exclusions to maintain a clean version history and how it leverages Claude Code hooks to automate environment checks and provide project-specific guidance.

For detailed technical breakdowns, see the following child pages:
- **Version Control Configuration**: [Version Control Configuration](#8.1) — Detailed explanation of `.gitignore` patterns at the root and subproject levels.
- **Claude Code Integration**: [Claude Code Integration](#8.2) — Documentation of `.claude/` settings, session-start automation hooks, and the `CLAUDE.md` guidance file.

---

## Overview

The repository configuration is designed to support a polyglot environment involving Python development (for `skills-ref`), Node.js/React development (for the Mintlify documentation site), and AI-assisted workflows. The configuration is split between standard version control rules and tool-specific settings that streamline the contributor experience.

**Sources:** [.gitignore:1-10](), [.claude/settings.json:1-15](), [docs/CLAUDE.md:1-24]()

---

## Configuration Architecture

The following diagram illustrates how different configuration files interact with the developer's environment and the repository's functional areas.

### System Configuration Map

```mermaid
graph TD
    subgraph "Local_Environment"
        ["SHELL"]
        ["IDE"]
        ["CLAUDE_CODE"]
    end

    subgraph "Repository_Config"
        [".gitignore"]
        [".claude/settings.json"]
        [".claude/hooks/session-start.sh"]
        ["docs/CLAUDE.md"]
        ["package.json"]
    end

    subgraph "Functional_Areas"
        ["docs/_(Mintlify)"]
        ["skills-ref/_(Python)"]
    end

    ["IDE"] --> [".gitignore"]
    [".gitignore"] -->|"Excludes .vscode, .idea"| ["docs/_(Mintlify)"]
    [".gitignore"] -->|"Excludes node_modules"| ["docs/_(Mintlify)"]
    
    ["CLAUDE_CODE"] --> [".claude/settings.json"]
    ["CLAUDE_CODE"] --> ["docs/CLAUDE.md"]
    [".claude/settings.json"] -->|"Triggers"| [".claude/hooks/session-start.sh"]
    [".claude/hooks/session-start.sh"] -->|"Checks for 'mint' CLI"| ["docs/_(Mintlify)"]
    ["package.json"] -->|"npm run dev"| ["docs/_(Mintlify)"]
    
    [".gitignore"] -->|"Global Exclusions"| ["skills-ref/_(Python)"]
```
**Diagram: Repository Configuration Interplay**

This diagram bridges the "Natural Language Space" of developer tools to the "Code Entity Space" by showing how specific files like `.claude/settings.json` and `.gitignore` mediate access to project areas.

**Sources:** [.gitignore:1-10](), [.claude/settings.json:1-14](), [.claude/hooks/session-start.sh:1-9](), [docs/CLAUDE.md:1-5](), [package.json:1-7]()

---

## Version Control Strategy

The repository utilizes a standard `.gitignore` file to prevent environment-specific and temporary files from being committed. Key exclusions include:

*   **Operating System Metadata**: Files like `.DS_Store` [[.gitignore:2]]().
*   **IDE Settings**: Directories for IntelliJ/PyCharm (`.idea/`) and VS Code (`.vscode/`) [[.gitignore:5-6]]().
*   **Web Dependencies**: The `node_modules/` directory used by the Mintlify documentation engine [[.gitignore:9]]().

For a full analysis of these exclusions and the layered ignore strategy used in the `skills-ref` subproject, see [Version Control Configuration](#8.1).

**Sources:** [.gitignore:1-10]()

---

## AI Development Integration

The repository includes a `.claude/` directory and a `CLAUDE.md` file to optimize the experience for developers using the Claude Code CLI. This configuration ensures that the AI agent is aware of the project's specific requirements upon starting a session.

### Claude Code Workflow

```mermaid
graph LR
    subgraph "Claude_Code_Session"
        ["SessionStart"]
        ["Read .claude/settings.json"]
        ["Read docs/CLAUDE.md"]
        ["Exec session-start.sh"]
    end

    subgraph "Validation_&_Guidance"
        ["command -v mint"]
        ["npm run dev"]
    end

    ["SessionStart"] --> ["Read .claude/settings.json"]
    ["SessionStart"] --> ["Read docs/CLAUDE.md"]
    ["Read .claude/settings.json"] --> ["Exec session-start.sh"]
    ["Exec session-start.sh"] --> ["command -v mint"]
    ["Read docs/CLAUDE.md"] --> ["npm run dev"]
```
**Diagram: Claude Code Initialization Logic**

The integration uses a `SessionStart` hook [[.claude/settings.json:3]]() to execute a bash script [[.claude/hooks/session-start.sh:1]]() that validates the presence of the Mintlify CLI (`mint`), which is essential for documentation development [[.claude/hooks/session-start.sh:6-8]](). Additionally, `docs/CLAUDE.md` provides Claude with the specific command `npm run dev` to start the local development server [[docs/CLAUDE.md:11-14]]().

For details on configuring these hooks and the underlying JSON schema, see [Claude Code Integration](#8.2).

**Sources:** [.claude/settings.json:1-14](), [.claude/hooks/session-start.sh:1-9](), [docs/CLAUDE.md:1-14]()

---

## Development Environment Settings

The repository configuration assumes a modern development stack:

| Component | Tooling | Configured In |
|-----------|---------|---------------|
| **Documentation** | Mintlify | `docs/CLAUDE.md`, `package.json`, `docs/README.md` |
| **Version Control** | Git | `.gitignore` |
| **AI Assistance** | Claude Code | `.claude/settings.json`, `docs/CLAUDE.md` |
| **Package Management** | npm / pip | `package.json`, root and subproject configs |

The `session-start.sh` hook specifically targets the documentation workflow, providing an asynchronous timeout of 15,000ms to ensure the environment check does not block the developer's start-up unnecessarily [[.claude/hooks/session-start.sh:3]](). Documentation development is further facilitated by a root-level `package.json` script that triggers the Mintlify development server via `npm run dev` [[package.json:4-6]](). Local documentation preview is typically served at `http://localhost:3000` [[docs/CLAUDE.md:16]]().

**Sources:** [.claude/hooks/session-start.sh:3-8](), [.gitignore:9](), [package.json:4-6](), [docs/CLAUDE.md:9-16](), [docs/README.md:7-13]()

---

# Page: Version Control Configuration

# Version Control Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [skills-ref/.gitignore](skills-ref/.gitignore)

</details>



This page documents the version control exclusion strategy for the Agent Skills repository. The project utilizes a hierarchical `.gitignore` structure to manage exclusions at both the global repository level and within the `skills-ref` Python package subdirectory. This ensures that environment-specific files, build artifacts, and sensitive local configurations are not committed to the repository.

## Overview of Exclusions

The repository manages exclusions through two primary files:
1.  **Root `.gitignore`**: Handles general OS-level files, IDE configurations, and documentation-related dependencies. [[.gitignore:1-10]]()
2.  **`skills-ref/.gitignore`**: Handles Python-specific artifacts, virtual environments, and testing/linting caches for the reference implementation. [[skills-ref/.gitignore:1-23]]()

### Exclusion Flow Diagram

The following diagram illustrates how different types of files are filtered out of the version control system based on their origin and purpose, bridging the gap between local environment entities and the code-defined ignore patterns.

**Git Exclusion Data Flow**
```mermaid
graph TD
    subgraph "Local_Environment"
        ["OS Files (.DS_Store)"]
        ["IDE_Files (.vscode/, .idea/)"]
        ["Node_Deps (node_modules/)"]
        ["Py_Cache (__pycache__/, *.py[cod])"]
        ["Build_Art (dist/, build/)"]
        ["Venvs (.venv/, venv/)"]
        ["Test_Cache (.pytest_cache/, .coverage)"]
        ["Lint_Cache (.ruff_cache/, .mypy_cache/)"]
    end

    subgraph "Git_Filters"
        Root_Ignore[".gitignore (Root)"]
        Sub_Ignore["skills-ref/.gitignore"]
    end

    ["OS Files (.DS_Store)"] --> Root_Ignore
    ["IDE_Files (.vscode/, .idea/)"] --> Root_Ignore
    ["Node_Deps (node_modules/)"] --> Root_Ignore

    ["Py_Cache (__pycache__/, *.py[cod])"] --> Sub_Ignore
    ["Build_Art (dist/, build/)"] --> Sub_Ignore
    ["Venvs (.venv/, venv/)"] --> Sub_Ignore
    ["Test_Cache (.pytest_cache/, .coverage)"] --> Sub_Ignore
    ["Lint_Cache (.ruff_cache/, .mypy_cache/)"] --> Sub_Ignore

    Root_Ignore -- "Blocks" --> Git_Index["Git Index (Tracked Files)"]
    Sub_Ignore -- "Blocks" --> Git_Index
```
**Sources:** [[.gitignore:1-10]](), [[skills-ref/.gitignore:1-23]]()

---

## Root Configuration

The root `.gitignore` focuses on general development environment hygiene and dependencies related to the documentation site (which uses Node.js for Mintlify components).

| Category | Patterns | Reason |
| :--- | :--- | :--- |
| **macOS** | `.DS_Store` | Prevents system-specific metadata files from cluttering the repo [[.gitignore:1-2]](). |
| **IDEs** | `.idea/`, `.vscode/` | Excludes project-specific settings for JetBrains and VS Code to allow developers to use their own configurations [[.gitignore:4-6]](). |
| **Dependencies** | `node_modules/` | Excludes external libraries required for the documentation site components [[.gitignore:8-9]](). |

**Sources:** [[.gitignore:1-10]]()

---

## Python Reference Library Configuration

The `skills-ref/` directory contains a Python-based reference implementation. Its local `.gitignore` is specifically tailored to the Python ecosystem, ensuring that transient execution data and build outputs do not enter the source tree.

### Python Runtime and Build Artifacts
To maintain a clean distribution state, the following are excluded:
*   **Bytecode**: `__pycache__/` and `*.py[cod]` are ignored to prevent compiled Python files from being tracked [[skills-ref/.gitignore:1-3]]().
*   **Distribution**: `dist/`, `build/`, `.eggs/`, and `*.egg-info/` are ignored. These are generated during the packaging process [[skills-ref/.gitignore:4-7]]().

### Environment and Tooling Caches
The configuration ensures that local development environments remain isolated:
*   **Virtual Environments**: Both `.venv/` and `venv/` are excluded, enforcing that users create their own isolated environments [[skills-ref/.gitignore:9-11]]().
*   **Testing**: `pytest` artifacts such as `.pytest_cache/` and coverage reports (`.coverage`, `htmlcov/`) are ignored [[skills-ref/.gitignore:13-16]]().
*   **Static Analysis**: Caches for `mypy` (`.mypy_cache/`) and `ruff` (`.ruff_cache/`) are excluded to keep the repository focused on source code rather than tool performance data [[skills-ref/.gitignore:18-22]]().

### Technical Entity Mapping

The following diagram maps the exclusion categories to the specific tools and processes used in the `skills-ref` development workflow.

**Tooling to Exclusion Mapping**
```mermaid
graph LR
    subgraph "Python_Toolchain"
        Interpreter["Python Interpreter"]
        Pytest["pytest"]
        Ruff["ruff"]
        Mypy["mypy"]
        BuildTool["setuptools / build"]
    end

    subgraph "Excluded_Entities"
        PyCache["__pycache__"]
        TestCache[".pytest_cache"]
        RuffCache[".ruff_cache"]
        MypyCache[".mypy_cache"]
        Dist["dist/"]
    end

    Interpreter -->|"Generates"| PyCache
    Pytest -->|"Generates"| TestCache
    Ruff -->|"Generates"| RuffCache
    Mypy -->|"Generates"| MypyCache
    BuildTool -->|"Generates"| Dist

    PyCache -.->|"Ignored by"| Git["skills-ref/.gitignore"]
    TestCache -.->|"Ignored by"| Git
    RuffCache -.->|"Ignored by"| Git
    MypyCache -.->|"Ignored by"| Git
    Dist -.->|"Ignored by"| Git
```
**Sources:** [[skills-ref/.gitignore:1-23]]()

---

## Summary Table of Exclusions

| File/Directory | Location | Context |
| :--- | :--- | :--- |
| `.DS_Store` | Root | macOS Metadata [[.gitignore:2]]() |
| `.idea/`, `.vscode/` | Root | IDE Configuration [[.gitignore:5-6]]() |
| `node_modules/` | Root | Mintlify/React Dependencies [[.gitignore:9]]() |
| `__pycache__/` | `skills-ref/` | Python Bytecode [[skills-ref/.gitignore:2]]() |
| `.venv/`, `venv/` | `skills-ref/` | Python Virtual Environments [[skills-ref/.gitignore:10-11]]() |
| `dist/`, `build/` | `skills-ref/` | Python Package Distribution [[skills-ref/.gitignore:5-6]]() |
| `.pytest_cache/` | `skills-ref/` | Test Runner Cache [[skills-ref/.gitignore:14]]() |
| `.ruff_cache/` | `skills-ref/` | Linting Cache [[skills-ref/.gitignore:22]]() |
| `.mypy_cache/` | `skills-ref/` | Type Checking Cache [[skills-ref/.gitignore:19]]() |

**Sources:** [[.gitignore:1-10]](), [[skills-ref/.gitignore:1-23]]()

---

# Page: Claude Code Integration

# Claude Code Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/hooks/session-start.sh](.claude/hooks/session-start.sh)
- [.claude/settings.json](.claude/settings.json)
- [docs/CLAUDE.md](docs/CLAUDE.md)
- [docs/README.md](docs/README.md)
- [package.json](package.json)

</details>



This page documents the configuration of Claude Code within the `agentskills` repository. The integration is primarily managed through the `.claude/` directory and `docs/CLAUDE.md`, which provide environment-specific settings, automation hooks, and guidance for the Claude Code agent to work effectively with the repository's documentation and skill formats.

## Configuration Overview

Claude Code is configured to execute specific logic upon the initiation of a new session and is provided with specific project context via a markdown guide. This ensures that the environment is validated and that the agent has immediate context regarding the project's dependencies, specifically the Mintlify documentation engine.

### Data Flow: Session Initialization

When a Claude Code session starts, the tool parses the local `.claude/settings.json` file. This file acts as the entry point for session-level automation, directing the agent to execute shell scripts that perform environment checks. Simultaneously, Claude Code reads `docs/CLAUDE.md` to understand the project's purpose and available commands.

**Claude Code Hook Execution Flow**

```mermaid
graph TD
    subgraph "Claude_Code_Environment"
        A["Session Start Event"] --> B["Read .claude/settings.json"]
        B --> C["Trigger SessionStart Hook"]
        A --> H["Read docs/CLAUDE.md"]
    end

    subgraph "Local_Filesystem"
        C --> D[".claude/hooks/session-start.sh"]
        D --> E["Check Mintlify CLI Presence"]
        H --> I["Quick Start Commands"]
    end

    subgraph "Output_Feedback"
        E --> F["Stdout: Async Configuration"]
        E --> G["Stderr/Warning: Missing Dependency"]
        I --> J["npm run dev"]
    end
```

**Sources:** [.claude/settings.json:1-15](), [.claude/hooks/session-start.sh:1-9](), [docs/CLAUDE.md:1-24]()

---

## Settings Definition

The primary configuration file is located at `.claude/settings.json`. It defines the behavior of the agent when interacting with the repository.

| Key | Type | Description |
| :--- | :--- | :--- |
| `hooks` | Object | Root container for all event-driven automation [[.claude/settings.json:2]()] |
| `SessionStart` | Array | A list of actions to perform immediately upon starting a session [[.claude/settings.json:3]()] |
| `type` | String | Defines the execution method (e.g., `command`) [[.claude/settings.json:7]()] |
| `command` | String | The path to the executable script [[.claude/settings.json:8]()] |

**Sources:** [.claude/settings.json:1-15]()

---

## Session Start Hook

The script `.claude/hooks/session-start.sh` is a Bash script responsible for preparing the developer's environment. It performs two primary functions: configuring the agent's response behavior and verifying documentation tooling.

### Async Configuration
The script outputs a JSON object to standard output: `{"async":true,"asyncTimeout":15000}` [[.claude/hooks/session-start.sh:3]()]. This informs Claude Code that the hook should be treated as an asynchronous operation with a 15-second timeout, preventing session initialization from hanging indefinitely if a check takes too long.

### Tooling Validation
Since the `agentskills` repository heavily utilizes Mintlify for its documentation site, the hook checks for the existence of the `mint` command [[.claude/hooks/session-start.sh:6]()].

*   **Logic**: It uses `if ! command -v mint &> /dev/null` to check the system path [[.claude/hooks/session-start.sh:6]()].
*   **Action**: If the command is not found, it prints a warning message to the console providing the installation command: `npm i -g mint` [[.claude/hooks/session-start.sh:7-8]()].

**Hook Implementation Detail**

```mermaid
graph LR
    subgraph "Execution: session-start.sh"
        Start["Start Hook"] --> Config["Echo Async JSON to Stdout"]
        Config --> CheckMint["command -v mint"]
        CheckMint -- "Not Found" --> Warn["Print Install Instructions"]
        CheckMint -- "Found" --> End["Exit 0"]
        Warn --> End
    end

    subgraph "Code_Entities"
        Config -.-> JSON["JSON Config"]
        CheckMint -.-> CLI["Mintlify CLI"]
    end
```

**Sources:** [.claude/hooks/session-start.sh:1-9]()

---

## Agent Guidance (CLAUDE.md)

The `docs/CLAUDE.md` file serves as a specialized instruction manual for Claude Code when it is active in the repository.

### Project Context
It identifies the repository as an open format for teaching AI agents specialized workflows through `SKILL.md` files [[docs/CLAUDE.md:3]()]. It specifically notes that the documentation site in `docs/` is built with Mintlify [[docs/CLAUDE.md:7]()].

### Development Commands
The file provides the standard command for local development:
*   **Local Dev Server**: `npm run dev` [[docs/CLAUDE.md:13]()], which executes the script `cd docs && npx mint dev` as defined in the root `package.json` [[package.json:5]()].
*   **Preview URL**: `http://localhost:3000` [[docs/CLAUDE.md:16]()].

### Documentation Maintenance
Claude is instructed on how to modify the documentation:
*   **Navigation**: Updates must be made in `docs/docs.json` under the `navigation.pages` array [[docs/CLAUDE.md:20]()].
*   **New Pages**: Create a `.mdx` file in `/docs` and add the filename (without extension) to the navigation config [[docs/CLAUDE.md:21]()].
*   **Troubleshooting**: If a page shows a 404 error, the agent is advised to ensure `mint dev` is running from the directory containing `docs.json` [[docs/CLAUDE.md:23]()].

**Sources:** [docs/CLAUDE.md:1-24](), [package.json:1-7](), [docs/README.md:1-18]()

---

# Page: Glossary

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