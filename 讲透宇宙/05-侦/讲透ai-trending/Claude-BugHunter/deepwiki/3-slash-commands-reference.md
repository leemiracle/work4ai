<!-- source: DeepWiki mcp.deepwiki.com · repo elementalsouls/Claude-BugHunter · page 3 Slash Commands Reference · fetched 2026-12-01 -->

# Slash Commands Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALL.md](INSTALL.md)
- [README.md](README.md)
- [USAGE.md](USAGE.md)
- [scripts/install-community-skills.sh](scripts/install-community-skills.sh)
- [skills/evidence-hygiene/SKILL.md](skills/evidence-hygiene/SKILL.md)
- [skills/offensive-osint/SKILL.md](skills/offensive-osint/SKILL.md)

</details>



This page provides a high-level overview of the 15 custom slash commands registered by the `claude-bughunter` bundle. These commands extend the Claude Code CLI, transforming it from a general-purpose assistant into a specialized offensive security workbench.

The commands are registered during the installation process [README.md:46-47]() and are located in the `~/.claude/commands/` directory [INSTALL.md:46-46](). They are designed to support a non-linear hunting workflow across 6 distinct phases [README.md:24-24]().

### Command Category Overview

The 15 commands are logically grouped into three functional categories that align with the engagement lifecycle:

1.  **Core Workflow Commands**: Used for target intake, infrastructure reconnaissance, and initial attack surface mapping.
2.  **Validation & Reporting Commands**: Used to filter findings through the "7-Question Gate," build exploit chains, and generate platform-specific reports.
3.  **Auxiliary Commands**: Supporting utilities for autonomous operation, intelligence gathering, and session state management.

### System Mapping: Commands to Code Entities

The following diagram bridges the natural language slash commands to the underlying script logic and skill definitions they invoke.

**Slash Command to Skill/Script Mapping**
```mermaid
graph TD
    subgraph "Claude Code Interface"
        CMD_HUNT["/hunt"]
        CMD_RECON["/recon"]
        CMD_TRIAGE["/triage"]
        CMD_REPORT["/report"]
        CMD_INTEL["/intel"]
    end

    subgraph "Core Logic (Scripts/CLI)"
        HUNT_SH["hunt.sh"]
        CBH_RECON["cbh recon"]
        CBH_TRIAGE["cbh triage"]
        LEARN_PY["learn.py"]
    end

    subgraph "Methodology (Skills)"
        SKILL_BB["bug-bounty"]
        SKILL_TRIAGE["triage-validation"]
        SKILL_METHOD["bb-methodology"]
    end

    CMD_HUNT --> HUNT_SH
    CMD_RECON --> CBH_RECON
    CMD_TRIAGE --> CBH_TRIAGE
    CMD_TRIAGE --> SKILL_TRIAGE
    CMD_REPORT --> SKILL_BB
    CMD_INTEL --> LEARN_PY
    HUNT_SH --> SKILL_METHOD
```
Sources: [README.md:58-115](), [INSTALL.md:44-47](), [USAGE.md:15-20]()

---

### 3.1 Core Workflow Commands
**Commands: `/hunt`, `/recon`, `/scope`, `/surface`**

These commands initiate the engagement and define the operational boundaries. The `/hunt` command acts as the primary dispatcher, scaffolding the local environment by creating an engagement folder with a `CLAUDE.md` context file and necessary subdirectories (`findings/`, `evidence/`, etc.) [INSTALL.md:151-156]().

*   **/hunt**: Scaffolds a new engagement and sets the mode (Bug Bounty vs. Red Team).
*   **/recon**: Invokes the `cbh recon` pipeline for subdomain enumeration and live-host probing.
*   **/scope**: Standardizes the intake of program rules and out-of-scope assets.
*   **/surface**: Analyzes large host lists (5+) to generate a "kill-list" of high-priority targets.

For details, see [Core Workflow Commands: /hunt, /recon, /scope, /surface](#3.1).

---

### 3.2 Validation & Reporting Commands
**Commands: `/triage`, `/validate`, `/report`, `/chain`**

These commands manage the finding lifecycle, ensuring that only high-quality, impactful vulnerabilities are submitted. They are heavily integrated with the `triage-validation` skill, which enforces the "7-Question Gate" [README.md:20-20](). This gate requires concrete evidence of impact and checks findings against a "NEVER SUBMIT LIST" to avoid reputation damage [USAGE.md:103-107]().

*   **/triage / /validate**: Runs the critical-thinking framework to determine if a finding is a PASS, KILL, or DOWNGRADE [USAGE.md:141-147]().
*   **/report**: Generates formatted reports for platforms like HackerOne, Bugcrowd, Intigriti, and Immunefi [README.md:39-39]().
*   **/chain**: Assists in linking multiple low-impact signals into a single high-severity exploit chain.

For details, see [Validation & Reporting Commands: /triage, /validate, /report, /chain](#3.2).

---

### 3.3 Auxiliary Commands
**Commands: `/autopilot`, `/intel`, `/token-scan`, `/web3-audit`, `/remember`, `/pickup`, `/memory-gc`**

Auxiliary commands provide specialized capabilities and session maintenance. The `/intel` command, for example, fetches CVE data and HackerOne intelligence via the `learn.py` utility to inform current hunt patterns [README.md:19-19]().

*   **/autopilot**: Enables an autonomous hunt loop with defined checkpoints.
*   **/intel**: Fetches real-world exploit references and CVE details.
*   **/token-scan**: Scans for secrets using a 48-pattern regex catalog [skills/offensive-osint/SKILL.md:99-99]().
*   **/remember / /pickup**: Manages session state, allowing Claude to persist context across shell restarts.

For details, see [Auxiliary Commands: /autopilot, /intel, /token-scan, /web3-audit, /remember, /pickup, /memory-gc](#3.3).

---

### Command Interaction Flow

The following diagram illustrates how commands transition data between different phases of an engagement.

**Engagement Command Pipeline**
```mermaid
stateDiagram-v2
    [*] --> SCOPE_PHASE: /scope
    SCOPE_PHASE --> RECON_PHASE: /recon
    RECON_PHASE --> HUNT_PHASE: /hunt
    HUNT_PHASE --> TRIAGE_PHASE: /triage
    TRIAGE_PHASE --> REPORT_PHASE: /report
    
    TRIAGE_PHASE --> HUNT_PHASE: /chain (Escalation)
    HUNT_PHASE --> HUNT_PHASE: /intel (Research)
    
    REPORT_PHASE --> [*]
```
Sources: [README.md:58-115](), [USAGE.md:78-102]()

---

