<!-- source: DeepWiki mcp.deepwiki.com · repo VoltAgent/awesome-openclaw-skills · page 6 Reference · fetched 2026-11-19 -->

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



Reference documentation for tools, file structures, and resources in the OpenClaw ecosystem. This parent page provides a high-level overview of the technical components supporting skill discovery, installation, and security, linking to detailed child pages for comprehensive guidance.

For architectural design patterns, see [Architecture](#2). For quick start guides, see [Getting Started](#3).

---

## 6.1 ClawHub CLI Reference

The command-line interface provides developers and agents with robust tools for managing skill installations and registry synchronization. Commands like `openclaw skills install` and `npx clawhub install` bridge the gap between remote registry slugs on `clawhub.ai` and local filesystem execution [README.md:38-50]().

For detailed command parameters, options, and advanced management tasks, see [ClawHub CLI Reference](#6.1).

**Natural Language Space to Code Entity Space: CLI Execution**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_INSTALL["Install Skill from Registry"]
        NL_NPX["Run Standalone Package"]
    end

    subgraph "Code_Entity_Space"
        CLI_OPENCLAW["'openclaw skills install <skill-slug>'"]
        CLI_NPX["'npx clawhub install <skill-slug>'"]
        CLI_HANDLER["'OpenClaw' Binary & SkillManager"]
    end

    NL_INSTALL --> CLI_OPENCLAW
    NL_NPX --> CLI_NPX
    CLI_OPENCLAW --> CLI_HANDLER
    CLI_NPX --> CLI_HANDLER
```
Sources: [README.md:38-50]()

---

## 6.2 File Structure and Paths

OpenClaw organizes its codebase and runtime environments using a strict tiered hierarchy. Repository layouts encompass configuration folders and categorization directories under `categories/`, while runtime execution relies on prioritized directory locations (`~/.openclaw/skills/` and `<project>/skills/`) [README.md:52-65]().

For comprehensive path specifications, directory trees, and layout conventions, see [File Structure and Paths](#6.2).

**Natural Language Space to Code Entity Space: Filesystem Mapping**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_WORKSPACE["Project-Specific Skill Folder"]
        NL_GLOBAL["Global User Skill Directory"]
    end

    subgraph "Code_Entity_Space"
        WORKSPACE_DIR["'<project>/skills/'"]
        GLOBAL_DIR["'~/.openclaw/skills/'"]
        RUNTIME_LOADER["'OpenClaw Runtime Priority'"]
    end

    NL_WORKSPACE --> WORKSPACE_DIR
    NL_GLOBAL --> GLOBAL_DIR
    WORKSPACE_DIR -->|"Priority 1"| RUNTIME_LOADER
    GLOBAL_DIR -->|"Priority 2"| RUNTIME_LOADER
```
Sources: [README.md:52-65]()

---

## 6.3 Security Tools and Resources

Maintaining a secure agent environment requires defense-in-depth tooling. The ecosystem incorporates automated security validation through VirusTotal partnerships, Snyk scanners, Agent Trust Hub reputations, and specialized auditing skills like `trentclaw` [README.md:115-118](), [README.md:146-155]().

For detailed descriptions of security tools, scanning pipelines, and risk mitigation strategies, see [Security Tools and Resources](#6.3).

**Natural Language Space to Code Entity Space: Security Audit**
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        NL_AUDIT["Audit Local Configuration"]
        NL_SCAN["Scan Skill Code"]
    end

    subgraph "Code_Entity_Space"
        TRENTCLAW["'openclaw skills install trentclaw'"]
        SNYK_SCANNER["'snyk/agent-scan'"]
        VIRUSTOTAL["'VirusTotal' Registry Report"]
    end

    NL_AUDIT --> TRENTCLAW
    NL_SCAN --> SNYK_SCANNER
    NL_SCAN --> VIRUSTOTAL
```
Sources: [README.md:115-118](), [README.md:146-155]()

---

