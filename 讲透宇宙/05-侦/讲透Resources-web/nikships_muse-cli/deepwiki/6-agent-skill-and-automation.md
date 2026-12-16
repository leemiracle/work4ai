<!-- source: DeepWiki mcp.deepwiki.com · repo nikships/muse-cli · page 6 Agent Skill and Automation · fetched 2026-11-16 -->

# Agent Skill and Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/muse-cli/SKILL.md](skills/muse-cli/SKILL.md)

</details>



This page provides a high-level overview of using `muse-cli` from autonomous agents and scripted pipelines. The agent skill enables AI agents to drive a personal `muse.ai` agent directly from the terminal, handle authentication across different operating systems, and perform everyday read/write tasks without manual browser interaction. 

For deep technical details, see the child pages:
- [SKILL.md Reference](#6.1) — Contents and conventions of `skills/muse-cli/SKILL.md`, read-only vs write commands, agent guidance.
- [Skill Deployment and Self-Update](#6.2) — `skill.py` installation into `~/.agents/skills`, `update.py` daily PyPI check, `muse-cli update --skill`.

---

## Agent Integration Overview

Autonomous agents can bootstrap `muse-cli` on a bare machine using isolated Python environments (`uv` or `pipx`) and interact with the personal gateway via JSON-outputting CLI commands. Agents must strictly adhere to headless execution guidelines, avoiding interactive terminal components entirely.

```mermaid
graph TD
    AgentSpace["AgentExecutionSpace"] -->|Installs| CLIInstall["uv tool install muse-cli"]
    CLIInstall -->|DeploysSkill| SkillDir["~/.agents/skills/muse-cli"]
    AgentSpace -->|ExecutesReadWrite| CLICommands["muse-cli status / threads / send"]
    CLICommands -->|ReadsCookies| AuthStore["~/.config/muse-cli/cookies.txt"]
    
    subgraph CodeSpace
        CLICommands -->|MappedIn| SkillDoc["skills/muse-cli/SKILL.md:6-164"]
    end
```
*Diagram: Bridging Agent Execution Space to CLI Code Entities.*

Sources: `skills/muse-cli/SKILL.md:6-164`

---

## 6.1. SKILL.md Reference

The `skills/muse-cli/SKILL.md` file serves as the canonical instruction manual for autonomous agents encountering a bare machine [skills/muse-cli/SKILL.md:6-10](). It defines strict behavioral boundaries, specifying that agents must interact via structured, JSON-outputting commands while strictly prohibiting interactive elements like the full-screen terminal app or plain chat REPL [skills/muse-cli/SKILL.md:12-16]().

The skill outlines a four-tier authentication sequence depending on the operating system (macOS Keychain Safe Storage, Node-based `agent-browser`, Chrome remote debugging, or manual cookie file placement) [skills/muse-cli/SKILL.md:35-155](). For comprehensive documentation on parsing rules, read-only vs. write command classifications, and recovery workflows, see [SKILL.md Reference](#6.1).

Sources: `skills/muse-cli/SKILL.md:6-155`

---

## 6.2. Skill Deployment and Self-Update

Deploying `muse-cli` involves installing the package from PyPI while simultaneously provisioning the skill bundle into the agent's local registry directory (`~/.agents/skills`) [skills/muse-cli/SKILL.md:21-25](). Automated pipelines and daemons utilize self-update routines, such as daily PyPI version checks and explicit CLI update flags, to ensure credentials, gateway protocol definitions, and skill schemas remain synchronized.

```mermaid
graph TD
    Installer["install.sh"] -->|Runs| UvInstall["uv tool install muse-cli"]
    Installer -->|CopiesSkill| TargetDir["~/.agents/skills/muse-cli"]
    
    subgraph AutomationScripts
        UpdatePy["update.py"] -->|ChecksPyPI| VersionCheck["muse-cli update --skill"]
    end
    
    TargetDir -->|MaintainedBy| UpdatePy
```
*Diagram: Skill Deployment and Update Pathways.*

Sources: `skills/muse-cli/SKILL.md:21-28`

For full details on installation bootstrapping scripts, daily version checking logic in `update.py`, and target environment mappings, see [Skill Deployment and Self-Update](#6.2).

---

