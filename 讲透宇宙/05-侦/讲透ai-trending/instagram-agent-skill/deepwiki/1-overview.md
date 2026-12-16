<!-- source: DeepWiki mcp.deepwiki.com · repo Jakeschincariol/instagram-agent-skill · page 1 Overview · fetched 2026-12-01 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [README.md](README.md)

</details>



The `instagram-agent` pack is a collection of 13 Claude skills paired with local Python utilities designed to run an Instagram account locally [.claude-plugin/plugin.json:2-3, README.md:1-4]. It operates entirely without posting APIs or external server dependencies; content is drafted, linted, scored, and humanized locally before a human user approves it for publishing [README.md:3-4, README.md:18]. 

The system bridges natural language instruction with deterministic Python scripts (`hookscore.py`, `beats.py`, `caption.py`) to enforce constraints like feed truncation windows, pacing limits, and AI-fingerprint decontamination [README.md:73-150].

Sources: [.claude-plugin/plugin.json:1-13](), [README.md:1-18]()

---

## Architecture Overview

```mermaid
graph TD
    User["UserNaturalLanguageInput"] --> Claude["ClaudePluginEnvironment"]
    Claude --> PluginManifest["plugin.json"]
    Claude --> VoiceTpl["voice.md"]
    Claude --> SkillDir["SkillDirectories (ig-reel, ig-caption, etc.)"]
    SkillDir --> PythonUtil["Local Python Utilities (hookscore.py, beats.py, caption.py)"]
    PythonUtil --> Output["Validated Draft / Scorecard"]
    Output --> ApprovalGate["Human Approval Gate (No Auto-Post)"]

    classDef default stroke:#000,fill:none;
```
*Figure 1: High-level execution flow from user prompt through plugin manifests, skill execution, local Python linting utilities, and the human approval gate.*

Sources: [.claude-plugin/plugin.json:1-13](), [README.md:18-54]()

---

## 1.1 Installation and Plugin Manifests

The plugin registers itself within the Claude environment through declarative metadata files [.claude-plugin/plugin.json:1-13]. Versioning, licensing (`MIT`), and author details are governed by `.claude-plugin/plugin.json`, allowing integration via Claude plugin marketplaces or manual local directory symlinks [README.md:37-43]. 

For comprehensive details on manifest configuration schema, repository ignore rules (`.gitignore`), and global versus project-local installation workflows, see [Installation and Plugin Manifests](#1.1).

Sources: [.claude-plugin/plugin.json:1-13](), [README.md:30-48]()

---

## 1.2 Skill Architecture and Conventions

Each skill within the 13-part suite follows a standardized layout consisting of a primary instruction file (`SKILL.md`), supporting JSON configuration data (such as hook formulas or rubrics), and specialized Python execution scripts [README.md:55-72]. Slash-command routing invokes these environments, which uniformly integrate a shared voice template (`templates/voice.md`) to maintain consistent stylistic tone across disparate generation tasks [README.md:49-54].

For detailed documentation on directory topology, slash-command execution pipelines, approval gate mechanics, and voice template configuration, see [Skill Architecture and Conventions](#1.2).

Sources: [README.md:49-72]()

---

