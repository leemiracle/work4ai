<!-- source: DeepWiki mcp.deepwiki.com · repo obra/superpowers · page 3 Core Concepts · fetched 2026-11-19 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/using-superpowers/SKILL.md](skills/using-superpowers/SKILL.md)
- [skills/using-superpowers/references/antigravity-tools.md](skills/using-superpowers/references/antigravity-tools.md)
- [skills/using-superpowers/references/claude-code-tools.md](skills/using-superpowers/references/claude-code-tools.md)
- [skills/using-superpowers/references/codex-tools.md](skills/using-superpowers/references/codex-tools.md)
- [skills/using-superpowers/references/gemini-tools.md](skills/using-superpowers/references/gemini-tools.md)
- [skills/using-superpowers/references/pi-tools.md](skills/using-superpowers/references/pi-tools.md)

</details>



## Purpose and Scope

This page explains the fundamental concepts that underpin the Superpowers system: what skills are, how they are structured, and the mandatory protocols that ensure AI agents follow them across various platforms. As a parent page, it provides a high-level overview of skill mechanics, discovery, and prioritization. For comprehensive technical details, see the respective child pages linked below.

Sources: [skills/using-superpowers/SKILL.md:1-65]()

## What Are Skills

Skills are reusable, modular units of AI guidance that provide structured workflows for coding agents [skills/using-superpowers/SKILL.md:1-4](). Unlike static prompts, skills are dynamic instructions that agents discover and invoke via specific tools based on the current task. They represent the core logic of the Superpowers methodology, transforming an AI from a simple code generator into a disciplined engineering partner. Every skill is defined in a `SKILL.md` file combining YAML frontmatter for discovery and Markdown content for execution.

For details, see [What Are Skills](#3.1).

Sources: [skills/using-superpowers/SKILL.md:1-65]()

## The Mandatory Skill Check Protocol

Superpowers is built on a strict "Mandatory, not Suggested" philosophy enforced by the `using-superpowers` meta-skill [skills/using-superpowers/SKILL.md:2-3](). Under the 1% rule, if there is even a 1% chance a skill might apply, the agent must invoke it before taking any action or responding, including asking clarifying questions [skills/using-superpowers/SKILL.md:10-20](). Rationalization tables explicitly counter common excuses agents use to bypass skill execution [skills/using-superpowers/SKILL.md:33-51]().

For details, see [The Mandatory Skill Check Protocol](#3.2).

Sources: [skills/using-superpowers/SKILL.md:10-51]()

## Finding and Invoking Skills

Agents discover and execute skills by matching natural language context against frontmatter descriptions stored within skill directories. 

Title: Skill Discovery and Invocation Logic
```mermaid
graph TD
    UserMsg["User_Natural_Language_Prompt"] --> CheckProto["Mandatory_Skill_Check_Protocol"]
    CheckProto -->|"Rule_1_Percent"| MatchDesc["Match_Frontmatter_Description"]
    MatchDesc --> InvokeSkill["Invoke_Skill_Tool"]

    subgraph CodeEntitySpace
        CheckProto -.-> UsingSuperpowersFile["skills/using-superpowers/SKILL.md"]
        MatchDesc -.-> FrontmatterParse["YAML_Frontmatter_Parsing"]
        InvokeSkill -.-> SkillToolAPI["skills/using-superpowers/references/claude-code-tools.md"]
    end
```
Sources: [skills/using-superpowers/SKILL.md:1-25](), [skills/using-superpowers/references/claude-code-tools.md:1-10]()

For details, see [Finding and Invoking Skills](#3.3).

## Skill Priority and Overriding

When multiple skills apply, the system enforces a strict resolution hierarchy, prioritizing process skills over implementation skills to establish strategy before execution [skills/using-superpowers/SKILL.md:26-32]().

Title: Workflow Tier Hierarchy
```mermaid
graph LR
    TaskReq["User_Task_Request"] --> ProcessTier["Process_Tier"]
    ProcessTier --> ImplTier["Implementation_Tier"]

    subgraph CodeEntitySpace
        ProcessTier -.-> BrainstormFile["skills/using-superpowers/SKILL.md"]
        ImplTier -.-> ImplFiles["skills/using-superpowers/references/codex-tools.md"]
    end
```
Sources: [skills/using-superpowers/SKILL.md:26-32](), [skills/using-superpowers/references/codex-tools.md:1-20]()

For details, see [Skill Priority and Overriding](#3.4).

---

