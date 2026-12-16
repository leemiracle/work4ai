<!-- source: DeepWiki mcp.deepwiki.com · repo github/awesome-copilot · page 3 Agent Skills · fetched 2026-11-19 -->

# Agent Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/plugin/marketplace.json](.github/plugin/marketplace.json)
- [docs/README.agents.md](docs/README.agents.md)
- [docs/README.plugins.md](docs/README.plugins.md)
- [docs/README.skills.md](docs/README.skills.md)
- [plugins/external.json](plugins/external.json)
- [skills/sponsor-finder/SKILL.md](skills/sponsor-finder/SKILL.md)
- [website/src/content/docs/learning-hub/agentic-workflows.md](website/src/content/docs/learning-hub/agentic-workflows.md)
- [website/src/content/docs/learning-hub/agents-and-subagents.md](website/src/content/docs/learning-hub/agents-and-subagents.md)
- [website/src/content/docs/learning-hub/automating-with-hooks.md](website/src/content/docs/learning-hub/automating-with-hooks.md)
- [website/src/content/docs/learning-hub/before-after-customization-examples.md](website/src/content/docs/learning-hub/before-after-customization-examples.md)
- [website/src/content/docs/learning-hub/building-custom-agents.md](website/src/content/docs/learning-hub/building-custom-agents.md)
- [website/src/content/docs/learning-hub/copilot-configuration-basics.md](website/src/content/docs/learning-hub/copilot-configuration-basics.md)
- [website/src/content/docs/learning-hub/creating-effective-skills.md](website/src/content/docs/learning-hub/creating-effective-skills.md)
- [website/src/content/docs/learning-hub/defining-custom-instructions.md](website/src/content/docs/learning-hub/defining-custom-instructions.md)
- [website/src/content/docs/learning-hub/github-copilot-terminology-glossary.md](website/src/content/docs/learning-hub/github-copilot-terminology-glossary.md)
- [website/src/content/docs/learning-hub/installing-and-using-plugins.md](website/src/content/docs/learning-hub/installing-and-using-plugins.md)
- [website/src/content/docs/learning-hub/understanding-copilot-context.md](website/src/content/docs/learning-hub/understanding-copilot-context.md)
- [website/src/content/docs/learning-hub/understanding-mcp-servers.md](website/src/content/docs/learning-hub/understanding-mcp-servers.md)
- [website/src/content/docs/learning-hub/using-copilot-coding-agent.md](website/src/content/docs/learning-hub/using-copilot-coding-agent.md)
- [website/src/content/docs/learning-hub/what-are-agents-skills-instructions.md](website/src/content/docs/learning-hub/what-are-agents-skills-instructions.md)

</details>



Agent Skills are self-contained capability packages that extend GitHub Copilot's functionality through structured instructions and bundled resources. Based on the [Agent Skills specification](https://agentskills.io/specification), each skill consists of a `SKILL.md` file containing agent instructions, optionally accompanied by templates, scripts, or reference documentation that agents can utilize when performing specialized tasks [docs/README.skills.md:1-5]().

Skills implement a pattern of **progressive disclosure**: they are loaded on-demand only when needed for specific workflows, rather than being part of the persistent system prompt [docs/README.skills.md:17-21]().

## Architecture Overview

Skills occupy a unique position in the customization hierarchy by supporting bundled assets alongside instructions. Unlike instructions that automatically apply to file patterns, skills are explicitly invoked or discovered by agents for specific tasks [website/src/content/docs/learning-hub/creating-effective-skills.md:38-49]().

### Skill Directory Structure

Skills are organized as folders within the `skills/` directory. Each folder must contain a `SKILL.md` file and may include subdirectories for specialized assets [website/src/content/docs/learning-hub/creating-effective-skills.md:87-101]().

```mermaid
graph TB
    SkillFolder["skills/{skill-name}/"]
    SkillMD["SKILL.md<br/>(Required instruction file)"]
    ReferencesFolder["references/<br/>(Optional documentation)"]
    ScriptsFolder["scripts/<br/>(Optional helper scripts)"]
    TemplatesFolder["templates/<br/>(Optional code templates)"]
    
    SkillFolder --> SkillMD
    SkillFolder --> ReferencesFolder
    SkillFolder --> ScriptsFolder
    SkillFolder --> TemplatesFolder
    
    ReferencesFolder --> RefDoc1["testing-patterns.md"]
    ScriptsFolder --> Script1["setup-test-env.sh"]
    TemplatesFolder --> Template1["test-template.ts"]
```

Sources: [website/src/content/docs/learning-hub/creating-effective-skills.md:87-101](), [docs/README.skills.md:12-16]()

### Skill Discovery and Invocation

Skills are discovered by agents through a metadata registry generated from the `SKILL.md` frontmatter. Agents can find and invoke skills automatically when the user's intent matches the skill's `description` [website/src/content/docs/learning-hub/creating-effective-skills.md:113-137]().

```mermaid
sequenceDiagram
    participant User
    participant Agent as "GitHub Copilot Agent"
    participant Registry as "Skill Registry<br/>(marketplace.json)"
    participant SkillFS as "Skill Folder<br/>(SKILL.md + Assets)"
    
    User->>Agent: "Find sponsors for this repo"
    Agent->>Registry: Search skills for 'sponsor'
    Registry-->>Agent: Match: sponsor-finder
    Agent->>SkillFS: Load SKILL.md instructions
    SkillFS-->>Agent: Return instructions & asset paths
    Agent->>SkillFS: Execute bundled scripts/templates
    Agent->>User: Provide specialized output
```

For more details on discovery and /commands, see [Skills Architecture and Discovery](#3.1).

Sources: [docs/README.skills.md:22-27](), [website/src/content/docs/learning-hub/creating-effective-skills.md:32-37](), [.github/plugin/marketplace.json:1-12]()

## SKILL.md and Asset Bundling

The `SKILL.md` file serves as the entry point for the skill. It uses YAML frontmatter to define the skill's identity and natural language instructions to define its behavior [website/src/content/docs/learning-hub/creating-effective-skills.md:50-54]().

### Metadata and Instructions
- **Frontmatter**: Must include `name` (kebab-case) and `description` (10-1024 characters). It can also include an `argument-hint` to guide user input in the slash-command UI [website/src/content/docs/learning-hub/creating-effective-skills.md:117-156]().
- **Assets**: Skills can bundle scripts, templates, and reference data. These are referenced directly in the `SKILL.md` instructions using relative paths [website/src/content/docs/learning-hub/creating-effective-skills.md:103-112]().

For the full schema and bundling best practices, see [SKILL.md Format and Asset Bundling](#3.2).

## Core Skill Examples

The repository contains diverse skills ranging from documentation helpers to complex data processing workflows.

### Sponsor Finder Skill
A sophisticated skill that identifies and verifies sponsorship opportunities for a project's dependency tree [docs/README.skills.md:195]().
For a deep dive into this workflow, see [Sponsor Finder Skill](#3.3).

### Fabric Lakehouse Skill
A specialized skill for data engineering within Microsoft Fabric, handling Delta tables and PySpark operations [docs/README.skills.md:118]().
For comprehensive documentation, see [Fabric Lakehouse Skill](#3.5).

### Specialized Domain Skills
Other examples include:
- **agent-governance**: Patterns for safety and trust controls in AI systems [docs/README.skills.md:37]().
- **add-educational-comments**: Automatically adds pedagogical documentation to code [docs/README.skills.md:35]().
- **acreadiness-assess**: Runs AI readiness audits on repositories [docs/README.skills.md:31]().

For more examples, see [Specialized Skills Examples](#3.4).

## Relationship to Other Primitives

Skills are frequently bundled with other resources to provide a complete experience:
- **Agents**: Agents can explicitly list compatible skills in their frontmatter to facilitate discovery [website/src/content/docs/learning-hub/creating-effective-skills.md:33-35]().
- **Plugins**: Act as the distribution vehicle, bundling skills with related agents and hooks [website/src/content/docs/learning-hub/installing-and-using-plugins.md:25-38]().
- **Hooks**: Hooks provide deterministic automation (like linting) that can complement the generative tasks performed by skills [website/src/content/docs/learning-hub/automating-with-hooks.md:35-46]().

For details on how skills are packaged, see [Plugin System](#8).

---
Sources:
- [docs/README.skills.md:1-27]()
- [website/src/content/docs/learning-hub/creating-effective-skills.md:1-156]()
- [website/src/content/docs/learning-hub/installing-and-using-plugins.md:21-38]()
- [.github/plugin/marketplace.json:1-12]()

---

