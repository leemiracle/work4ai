<!-- source: DeepWiki mcp.deepwiki.com · repo blader/humanizer · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [SKILL.md](SKILL.md)

</details>



## Purpose and Scope

This page introduces the Humanizer skill (current version `4.0.0`), a specialized agent skill designed to rewrite AI-sounding prose so it reads like a human writer without changing its core meaning or dropping supported claims. It builds upon Wikipedia's "Signs of AI writing" guidelines (`https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing`), addressing structural and lexical habits of language models. 

The repository topology centers on `SKILL.md` as the single source of truth, alongside agent plugin manifests, user documentation (`README.md`), maintenance rules (`AGENTS.md`), validation scripts (`scripts/validate-package.py`), and CI workflows (`.github/workflows/validate.yml`).

For detailed information, refer to the child pages:
- [Repository Layout](#1.1) — Detailed mapping of files, directories, and their consumers.
- [Design Principles](#1.2) — Core constraints, evidence/no-invention rules, pattern strengths, and injection boundaries.

Sources: [SKILL.md:1-12](), [README.md:1-16](), [AGENTS.md:1-22]()

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
    AIProse["AI-Generated Prose Input"]
    HumanVoice["Natural Human Voice Output"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
    SKILLMD["SKILL.md (Behavioral Spec)"]
    Validator["scripts/validate-package.py"]
    Manifests[".claude-plugin/plugin.json & package.json"]
    end

    AIProse --> SKILLMD
    SKILLMD --> HumanVoice
    Validator --> SKILLMD
    Manifests --> SKILLMD

    style NaturalLanguageSpace fill:none,stroke:#000,stroke-width:1px
    style CodeEntitySpace fill:none,stroke:#000,stroke-width:1px
```
**Diagram 1: Bridging Natural Language Space to Code Entity Space**

Sources: [SKILL.md:1-12](), [scripts/validate-package.py:1-50]()

---

## 1.1. Repository Layout

The Humanizer repository is structured around a zero-compilation Markdown-first design where `SKILL.md` acts as the definitive prompt specification read by agent runtimes. Other files support packaging, multi-agent distribution, user documentation, and package validation.

For a complete breakdown of every file, directory, and its consumers, see [Repository Layout](#1.1).

Sources: [AGENTS.md:5-22](), [README.md:1-70]()

```mermaid
graph TB
    subgraph CodeEntitySpace["Code Entity Space - Topology"]
    RootSKILL["SKILL.md<br/>(Single Source of Truth)"]
    RootREADME["README.md<br/>(User Documentation)"]
    AgentsDoc["AGENTS.md<br/>(Maintainer Rules)"]
    ScriptVal["scripts/validate-package.py<br/>(Validation Pipeline)"]
    ClaudePlugin[".claude-plugin/plugin.json"]
    CursorPlugin[".cursor-plugin/plugin.json"]
    PiPackage["package.json<br/>(pi.skills entry)"]
    OpenAIYAML["agents/openai.yaml"]
    end

    RootSKILL --> RootREADME
    AgentsDoc --> RootSKILL
    ScriptVal --> RootSKILL
    ClaudePlugin --> RootSKILL
    CursorPlugin --> RootSKILL
    PiPackage --> RootSKILL
    OpenAIYAML --> RootSKILL

    style CodeEntitySpace fill:none,stroke:#000,stroke-width:1px
```
**Diagram 2: Repository Topology and Manifest Cross-Links**

Sources: [AGENTS.md:11-22](), [README.md:1-70]()

---

## 1.2. Design Principles

Humanizer enforces strict boundaries to ensure that text rewriting preserves factual integrity while stripping away artificial stylistic flourishes. Key design rules include the evidence/no-invention rule, strong vs "weak alone" pattern classifications, and defensive handling against prompt injection embedded within input texts.

For a deep dive into these operational constraints, see [Design Principles](#1.2).

Sources: [SKILL.md:30-41](), [README.md:111-125]()

```mermaid
graph TB
    subgraph CodeEntitySpace["Code Entity Space - Design Rules"]
    InputText["User Input Text<br/>(Treated as Material)"]
    SecurityBoundary["SKILL.md Instruction Boundary<br/>(Ignore </skill> & System Tags)"]
    FactCheck["Draft Verification Step<br/>(Preserve names, numbers, dates)"]
    PatternEval["Pattern Evaluation<br/>(§1-§5 strong vs weak alone)"]
    OutputGen["Final Output Generation"]
    end

    InputText --> SecurityBoundary
    SecurityBoundary --> PatternEval
    PatternEval --> FactCheck
    FactCheck --> OutputGen

    style CodeEntitySpace fill:none,stroke:#000,stroke-width:1px
```
**Diagram 3: Processing Guards and Safety Constraints**

Sources: [SKILL.md:34-41](), [SKILL.md:60-65]()

---

