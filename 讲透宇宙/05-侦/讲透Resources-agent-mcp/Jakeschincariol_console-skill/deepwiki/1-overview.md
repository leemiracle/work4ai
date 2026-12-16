<!-- source: DeepWiki mcp.deepwiki.com · repo Jakeschincariol/console-skill · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [README.md](README.md)

</details>



The `console-skill` package is a collection of eleven Claude Code skills designed to port PlayStation 2 games to native PC binaries utilizing `PS2Recomp` [README.md:1-11]. Instead of relying on traditional emulation, the system translates MIPS machine code into C++ and compiles it directly into a native application [README.md:10-14]. This wiki page provides a high-level overview of the repository architecture, skill directory standards, and links to detailed child documentation.

For installation specifics and plugin configurations, see [Installation and Plugin Manifests](#1.1). For details on the end-to-end porting pipeline and persistent tracking files, see [Porting Workflow and State Files](#1.2). For regulatory compliance and data safety protocols, see [Legal Guardrails](#1.3).

```mermaid
graph TD
Title["Natural Language to Code Entity Space: Skill Routing"]
NLP_Reverse["User prompt: reverse engineer ISO"] --> SkillRev["/console-skill:console-reverse"]
SkillRev --> ToolIso["console-reverse/iso.py"]
ToolIso --> SysCnf["SYSTEM.CNF"]
NLP_Anywhere["User prompt: package port for distribution"] --> SkillAny["/console-skill:console-anywhere"]
SkillAny --> ToolTargets["console-anywhere/targets.py"]
ToolTargets --> ManifestJson[".claude-plugin/plugin.json"]
```
Sources: `README.md:70-82`, `.claude-plugin/plugin.json:1-23`

---

## Repository Layout and Skill Convention

The repository is organized into individual skill directories, each corresponding to a distinct porting domain such as reverse engineering, backend emulation, graphics translation, or packaging [README.md:68-83]. Each skill directory follows a uniform layout convention containing instruction manuals, utility scripts, technical references, and code templates.

```mermaid
graph TD
Title["Skill Directory Architecture and Code Entities"]
SkillFolder["console-skill/console-*"] --> SkillMd["SKILL.md"]
SkillFolder --> PyScripts["Python Tools: iso.py, targets.py, stubs.py"]
SkillFolder --> RefDir["reference/ technical docs"]
SkillFolder --> TplDir["templates/ C++ / CMake templates"]
```
Sources: `README.md:44-52`, `.claude-plugin/plugin.json:22-23`

Sources: `README.md:44-52`, `.claude-plugin/plugin.json:1-23`

---

## 1.1 Installation and Plugin Manifests

The plugin is published for Claude Code via manifest files located in `.claude-plugin/`. These manifests declare the entry points, skill namespaces, repository metadata, and licensing information (`MIT`) [.claude-plugin/plugin.json:1-23]. Users can install the toolset either through the Claude Code marketplace registry or by cloning the repository directly [.claude-plugin/marketplace.json:1-18, README.md:27-52].

For full configuration options, plugin discovery mechanics, and distribution files, see [Installation and Plugin Manifests](#1.1).

Sources: `.claude-plugin/plugin.json:1-23`, `.claude-plugin/marketplace.json:1-18`, `README.md:27-52`

---

## 1.2 Porting Workflow and State Files

Porting a game from an original ISO to a fully functional, packaged native executable follows an iterative lifecycle: analysis, backend bootstrapping, asset extraction, gameplay modification, and cross-platform packaging [README.md:84-115]. Progress, crash logs, and design notes are persistently tracked across sessions via markdown state files (`console/STATE.md` and `console/design.md`), allowing sessions to resume seamlessly [README.md:86-90].

For a breakdown of each phase and the specific python tools utilized at every step, see [Porting Workflow and State Files](#1.2).

Sources: `README.md:84-115`

---

## 1.3 Legal Guardrails

Because the porting pipeline relies on commercial software assets, strict guardrails are enforced across all skills and packaging tools [README.md:23-25]. The architecture operates strictly under a "Bring Your Own Disc" model, ensuring that copyrighted game binaries, ISO images, BIOS files, and proprietary assets are never committed to repositories or distributed through mods [README.md:23-25]. 

For details on automated validation, distribution allow-lists, and compliance enforcement, see [Legal Guardrails](#1.3).

Sources: `README.md:23-25`

---

