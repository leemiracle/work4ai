<!-- source: DeepWiki mcp.deepwiki.com · repo jtydhr88/screenwriting-skills · page 2 Plugin Packaging and Repository Infrastructure · fetched 2026-11-12 -->

# Plugin Packaging and Repository Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- plugins/screenwriting/.claude-plugin/plugin.json
- tools/check-skills.py

</details>



This page provides a high-level overview of how the `screenwriting-skills` repository is structured, packaged for agent runtimes (Claude Code and Codex), and verified through automated tooling. The repository standardizes 26 dramaturgical skills so they can be consumed uniformly across different agent implementations. 

For deep technical specifications, refer to the child pages:
- [Manifests and Marketplace Configuration](#2.1)
- [Skill Authoring Conventions and Validation](#2.2)

## Packaging and Multi-Runtime Architecture

The repository wraps its skill library into a distributable package defined by root-level manifest structures. The primary integration point for Claude Code and Codex environments is located at `[plugins/screenwriting/.claude-plugin/plugin.json:1-29]()`. This file establishes metadata such as the plugin name `screenwriting`, version `2.0.0`, licensing (`MIT`), and a relative pointer to the skill set via `"skills": "./skills"` [plugins/screenwriting/.claude-plugin/plugin.json:28-28]().

The following diagram bridges the conceptual packaging requirements of agent runtimes to the concrete file entities in the repository:

```mermaid
graph TD
    Runtime["AgentRuntimeEnvironment"] -->|Loads| Manifest["plugins/screenwriting/.claude-plugin/plugin.json"]
    Manifest -->|DefinesName| NameProp["name: screenwriting"]
    Manifest -->|DefinesSkillsPointer| SkillsPointer["skills: ./skills"]
    SkillsPointer -->|ResolvesTo| SkillDirectory["plugins/screenwriting/skills/"]

    subgraph "Code Entity Space"
        Manifest
        NameProp
        SkillsPointer
        SkillDirectory
    end
```

Sources: `[plugins/screenwriting/.claude-plugin/plugin.json:1-29]()`

For detailed information regarding schema variants, marketplace definitions, and policy parameters, see [Manifests and Marketplace Configuration](#2.1).

---

## Validation Pipeline and Quality Control

To maintain consistency across all 26 skills and prevent runtime parsing errors in agent clients, the repository utilizes a zero-dependency validation script, `[tools/check-skills.py:1-69]()`. This script enforces structural rules on every `SKILL.md` file and verifies internal documentation references. 

The validation engine reads frontmatter properties, checks description length limits (hard limit of 1024 characters for Codex compatibility) [tools/check-skills.py:10-10](), verifies the presence of required "Use when" clauses [tools/check-skills.py:12-12](), and executes `check_links()` [tools/check-skills.py:26-34]() to ensure no dead markdown links exist within skill documentation [tools/check-skills.py:13-13]().

The following diagram illustrates how conceptual quality assurance rules map to the validation execution code:

```mermaid
graph TD
    ValidationConcept["StructuralQualityRules"] -->|ImplementedBy| CheckerScript["tools/check-skills.py"]
    CheckerScript -->|Scans| GlobScan["glob.glob(SKILL.md)"]
    CheckerScript -->|ValidatesFrontmatter| FrontmatterCheck["re.match(^---\\n...\\n---\\n)"]
    CheckerScript -->|ValidatesLinks| LinkCheckFunction["check_links(md_path)"]

    subgraph "Code Entity Space"
        CheckerScript
        GlobScan
        FrontmatterCheck
        LinkCheckFunction
    end
```

Sources: `[tools/check-skills.py:1-69]()`

For detailed rules on frontmatter formatting, reference file splitting conventions, and repository metadata files (`LICENSE`, `NOTICE`, `.gitattributes`), see [Skill Authoring Conventions and Validation](#2.2).

---

