<!-- source: DeepWiki mcp.deepwiki.com · repo obra/superpowers · page 8 Creating Skills · fetched 2026-11-19 -->

# Creating Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [skills/brainstorming/visual-companion.md](skills/brainstorming/visual-companion.md)
- [skills/executing-plans/SKILL.md](skills/executing-plans/SKILL.md)
- [skills/writing-skills/SKILL.md](skills/writing-skills/SKILL.md)

</details>



This page serves as a high-level guide to creating new skills in the Superpowers system using a Test-Driven Development (TDD) methodology adapted specifically for documentation. Skills are modular markdown guides discovered and followed by coding agents during execution tasks [skills/writing-skills/SKILL.md:22-26](). 

As a parent page, this document outlines the core aspects of skill authorship. For deep technical details, implementation steps, and specific workflows, refer to the dedicated child pages linked below.

**Sources:** [skills/writing-skills/SKILL.md:1-18]()

---

## Test-Driven Development for Skills

Writing skills follows a strict RED-GREEN-REFACTOR cycle adapted from software engineering [skills/writing-skills/SKILL.md:10-18](). Authors must observe an AI agent failing without the skill (baseline) before writing any documentation, verifying that the introduction of the skill causes the agent to comply [skills/writing-skills/SKILL.md:16-17](). 

For comprehensive coverage of baseline failures, minimal writing, bulletproofing, and wording micro-tests, see [Test-Driven Development for Skills](#8.1).

**Sources:** [skills/writing-skills/SKILL.md:10-45]()

---

## SKILL.md Format and Structure

Skills reside in a flat namespace structure where each skill directory contains a `SKILL.md` file [skills/writing-skills/SKILL.md:76-82](). Each file requires specific YAML frontmatter fields such as `name` and `description`, accompanied by structured overview sections, rationalization tables, and examples [skills/writing-skills/SKILL.md:1-4]().

### Diagram: Skill Natural Language to Code Entity Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        SKILLmd["SKILL.md"]
        Frontmatter["YAMLFrontmatter"]
        Overview["OverviewSection"]
        WhenToUse["WhenToUse"]
    end

    subgraph "CodeEntitySpace"
        SkillDiscoveryAlgorithm["SkillDiscoveryAlgorithm"]
        CSOEngine["CSOEngine"]
        ActivateSkillTool["ActivateSkillTool"]
    end

    Frontmatter -- "name, description" --> SkillDiscoveryAlgorithm
    Frontmatter -- "triggering conditions" --> CSOEngine
    WhenToUse -- "symptoms and triggers" --> CSOEngine
    Overview -- "instructions and examples" --> ActivateSkillTool
```

For complete structural requirements, rationalization tables, and progressive disclosure rules, see [SKILL.md Format and Structure](#8.2).

**Sources:** [skills/writing-skills/SKILL.md:72-100]()

---

## Testing Skills with Pressure Scenarios

To ensure a skill holds up under realistic operating conditions, authors design pressure scenarios that test subagents against common rationalizations, time pressures, and sunk-cost fallacies [skills/writing-skills/SKILL.md:14-16](). 

For details on designing robust pressure tests and executing the subagent methodology, see [Testing Skills with Pressure Scenarios](#8.3).

**Sources:** [skills/writing-skills/SKILL.md:34-43]()

---

## Skill Discovery Optimization (CSO)

Because AI agents pre-load only metadata at session startup, the `description` field in the YAML frontmatter acts as the primary hook for skill discovery [skills/writing-skills/anthropic-best-practices.md:20-20](). Descriptions must strictly outline triggering conditions and symptoms using "Use when..." syntax without summarizing internal workflows [skills/writing-skills/SKILL.md:95-98]().

### Diagram: CSO Natural Language to Code Entity Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        DescriptionField["DescriptionField"]
        TriggeringConditions["TriggeringConditions"]
        KeywordCoverage["KeywordCoverage"]
    end

    subgraph "CodeEntitySpace"
        AgentDiscovery["AgentDiscoveryModule"]
        MetadataPreload["MetadataPreloadCache"]
        TokenBudget["TokenBudgetMonitor"]
    end

    DescriptionField -- "matches criteria" --> AgentDiscovery
    TriggeringConditions -- "evaluates relevance" --> MetadataPreload
    KeywordCoverage -- "fits within limits" --> TokenBudget
```

For detailed description requirements, keyword coverage rules, token efficiency standards, and best practices, see [Skill Discovery Optimization (CSO)](#8.4).

**Sources:** [skills/writing-skills/SKILL.md:93-104](), [skills/writing-skills/anthropic-best-practices.md:20-20]()

---

## Skill Creation Checklist

Creating new skills requires a sequential validation flow, from confirming that a technique is broadly applicable rather than project-specific, to running pressure scenarios and verifying compliance [skills/writing-skills/SKILL.md:49-60]().

For a complete step-by-step checklist to guide your authoring workflow, see [Skill Creation Checklist](#8.5).

**Sources:** [skills/writing-skills/SKILL.md:49-60]()

---

## Contributing Skills

Once tested and refined, skills can be contributed back to the Superpowers core repository [skills/writing-skills/SKILL.md:49-54](). Contributions must follow project coding standards, include validation test results, and adhere to community guidelines [skills/writing-skills/SKILL.md:14-18]().

For fork and branch workflows, pull request templates, and contribution standards, see [Contributing Skills](#8.6).

**Sources:** [skills/writing-skills/SKILL.md:14-18](), [skills/writing-skills/SKILL.md:49-54]()

---

## Child Pages

- [Test-Driven Development for Skills](#8.1) — Explain RED-GREEN-REFACTOR adapted for skill creation: baseline failures, minimal writing, bulletproofing, wording micro-tests
- [SKILL.md Format and Structure](#8.2) — Document SKILL.md structure: frontmatter, required sections, rationalization tables, progressive disclosure
- [Testing Skills with Pressure Scenarios](#8.3) — Explain pressure scenario design and testing-skills-with-subagents methodology
- [Skill Discovery Optimization (CSO)](#8.4) — Document description-field requirements, keyword coverage, token efficiency, and Anthropic best practices
- [Skill Creation Checklist](#8.5) — Step-by-step checklist for creating, testing, and deploying new skills
- [Contributing Skills](#8.6) — Contribution workflow: forking, branching, PR template, issue templates, code of conduct

**Sources:** [skills/writing-skills/SKILL.md:1-192]()

---

