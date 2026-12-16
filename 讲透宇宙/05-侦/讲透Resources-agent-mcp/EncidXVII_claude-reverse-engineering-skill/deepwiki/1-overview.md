<!-- source: DeepWiki mcp.deepwiki.com · repo EncidXVII/claude-reverse-engineering-skill · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [llms.txt](llms.txt)
- [skills/reverse-engineering/SKILL.md](skills/reverse-engineering/SKILL.md)

</details>



The `claude-reverse-engineering-skill` repository provides an open-standard [Agent Skill](https://agentskills.io) designed to equip AI coding agents (such as Claude Code, Codex, Cursor, Gemini CLI, and GitHub Copilot) with a structured reverse-engineering workflow [README.md:1-20](). Rather than relying solely on generic reasoning or external utilities, the skill packages self-contained, standard-library Python scripts for artifact triage, mobile/platform metadata inspection, endpoint extraction, and headless disassembler integration alongside a library of on-demand domain playbooks [README.md:20, 44-49]().

## Core Design Principles

The architecture of the skill adheres to three main principles:

1. **Triage-First:** Before performing deep analysis or decompilation, the agent executes zero-dependency triage scripts to inspect magic bytes, real file headers, container layouts, entropy, and cryptographic constants [README.md:46](). This avoids speculative guesswork and directs the agent straight to the correct domain reference playbook [skills/reverse-engineering/SKILL.md:76-83]().
2. **Headless-by-Design:** Because AI agents operate via non-interactive shells, the skill avoids graphical interfaces. It bundles automation routines such as Ghidra headless export scripts (`scripts/ghidra/DecompileExport.java`) and CLI wrappers for tools like `jadx`, `rizin`, `Frida`, and debuggers [README.md:47]().
3. **Local-Only and Zero-Dependency:** The analysis scripts require only Python 3.8+ from the standard library (`-I` isolated mode execution), eliminating complex build steps, external pip packages, or external network calls during analysis [README.md:44](), [skills/reverse-engineering/SKILL.md:18]().

```mermaid
graph TD
    UserReq[""User Request: Decompile/Analyze Target""] --> Skill[""SKILL.md: reverse-engineering""]
    Skill --> Check[""scripts/check_tools.py""]
    Skill --> Triage[""scripts/triage.py""]
    Skill --> Inspect[""scripts/app_inspect.py""]
    Triage --> Routing[""Route Key / Target Type""]
    Routing --> Playbooks[""references/ Domain Playbooks""]
    
    sub:sources[""Sources: README.md:44-53, skills/reverse-engineering/SKILL.md:67-90""]
```
Sources: [README.md:44-53](), [skills/reverse-engineering/SKILL.md:67-90]()

## Repository Layout and Execution Flow

The codebase is organized around a core skill definition (`SKILL.md`), standalone utility scripts (`scripts/`), and on-demand reference playbooks (`references/`). When an agent receives an analysis prompt, it assesses the environment, fingerprints the target binary, and extracts code structures or endpoints for grounded reporting.

```mermaid
graph TD
    Root[""claude-reverse-engineering-skill""] --> SkillDir[""skills/reverse-engineering/""]
    SkillDir --> SkillFile[""SKILL.md (Routing & Workflow)""]
    SkillDir --> ScriptDir[""scripts/""]
    SkillDir --> RefDir[""references/""]
    
    ScriptDir --> T[""triage.py""]
    ScriptDir --> AI[""app_inspect.py""]
    ScriptDir --> EE[""extract_endpoints.py""]
    ScriptDir --> CT[""check_tools.py""]
    ScriptDir --> GH[""ghidra/DecompileExport.java""]
    
    RefDir --> RE[""native-binaries.md / android.md / malware-analysis.md …""]

    sub:sources[""Sources: README.md:18-23, skills/reverse-engineering/SKILL.md:1-25""]
```
Sources: [README.md:18-23](), [skills/reverse-engineering/SKILL.md:1-25]()

## Child Pages

For detailed information regarding installation methods, manifest configurations, runtime safety boundaries, and privacy guarantees, refer to the child documentation:

- **[Installation and Distribution](#1.1)** — Covers installation channels including the Claude Code plugin marketplace, `npx skills add`, and manual deployment. Details plugin manifests (`plugin.json`, `marketplace.json`), versioning requirements, and licensing [README.md:44](), [llms.txt:7-13]().
- **[Safety, Scope and Privacy](#1.2)** — Details sandbox isolation rules, untrusted-string-as-data ingestion guidelines to prevent prompt injection, the declined-task scope policy for malicious requests, and zero-telemetry local execution guarantees [README.md:50](), [skills/reverse-engineering/SKILL.md:41-64]().

Sources: [README.md:44-50](), [skills/reverse-engineering/SKILL.md:41-64](), [llms.txt:7-13]()

---

