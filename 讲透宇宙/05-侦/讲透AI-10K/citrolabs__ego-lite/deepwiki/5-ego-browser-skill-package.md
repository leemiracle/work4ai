<!-- source: DeepWiki mcp.deepwiki.com · repo citrolabs/ego-lite · page 5 ego-browser Skill Package · fetched 2026-11-19 -->

# ego-browser Skill Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [install.md](install.md)
- [skills/ego-browser/SKILL.md](skills/ego-browser/SKILL.md)
- [skills/ego-browser/references/install.md](skills/ego-browser/references/install.md)
- [skills/ego-browser/scripts/install.sh](skills/ego-browser/scripts/install.sh)

</details>



The `skills/ego-browser` directory contains the agent-facing "skill" definition for the `ego-lite` project. This package serves as the bridge between an AI Agent (like Claude Code) and the browser automation CLI. It provides the canonical runbook for agents, installation scripts for macOS, and the necessary metadata to integrate with agentic workflows.

### System Overview

The skill package organizes the interaction model into a "Task Space" paradigm, where agents operate in isolated contexts that still inherit the user's authenticated state [skills/ego-browser/SKILL.md:61-62](). The core of this package is `SKILL.md`, which acts as the system prompt and API reference for the agent.

### Entity Relationship: Natural Language to Code

The following diagram illustrates how natural language commands issued by a user or agent map to specific code entities and scripts within the skill package.

**Command Mapping and Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq["'Scrape this page'"]
        InstallReq["'Install ego-browser'"]
    end

    subgraph "Code Entity Space (skills/ego-browser)"
        SkillMD["SKILL.md (Agent Runbook)"]
        InstallSH["scripts/install.sh (Installer)"]
        InstallMD["references/install.md (Guide)"]
    end

    subgraph "CLI Execution"
        Heredoc["'ego-browser nodejs <<EOF'"]
        CLI_Bin["ego-browser CLI"]
    end

    UserReq --> SkillMD
    SkillMD -- "Generates JS via" --> Heredoc
    Heredoc -- "Invokes" --> CLI_Bin
    
    InstallReq --> InstallMD
    InstallMD -- "Directs user to run" --> InstallSH
    InstallSH -- "Downloads/Mounts" --> DMGLite["ego lite.app"]
```
Sources: [skills/ego-browser/SKILL.md:15-29](), [skills/ego-browser/scripts/install.sh:7-13](), [skills/ego-browser/references/install.md:20-32]()

---

### Core Components

The package is structured to handle both the runtime usage of the browser and the initial setup of the environment.

| Component | File Path | Role |
| :--- | :--- | :--- |
| **Agent Runbook** | `SKILL.md` | The primary reference for agents. Defines the `nodejs` heredoc pattern and available helper functions. |
| **Installation Script** | `scripts/install.sh` | A POSIX shell script that automates the download, mounting, and installation of the `ego lite` app bundle. |
| **Onboarding Guide** | `references/install.md` | Human-readable instructions for troubleshooting and manual installation steps. |

#### The Agent Runbook (`SKILL.md`)
This file is the "brain" of the skill. It instructs the agent to use the `Bash` tool to pipe JavaScript into the `ego-browser nodejs` command [skills/ego-browser/SKILL.md:15](). It documents high-level helpers for:
*   **Task Management**: `useOrCreateTaskSpace`, `handOffTaskSpace`, `claimTaskSpace` [skills/ego-browser/SKILL.md:36]().
*   **Navigation**: `openOrReuseTab`, `gotoAndWait`, `switchTab` [skills/ego-browser/SKILL.md:37]().
*   **Observation**: `snapshotText`, `captureScreenshot`, `drainEvents` [skills/ego-browser/SKILL.md:38]().

For a deep dive into the API and execution patterns, see **[SKILL.md: Agent Usage Guide](#5.1)**.

#### Installation and Setup
The skill includes a robust installation strategy for macOS. The `install.sh` script detects the system architecture (`arm64` vs `x64`), downloads the appropriate DMG, and handles the "Gatekeeper" quarantine attribute removal to ensure a smooth first-run experience [skills/ego-browser/scripts/install.sh:33-39](), [skills/ego-browser/scripts/install.sh:70-74]().

**Installation Lifecycle**
```mermaid
sequenceDiagram
    participant A as Agent/User
    participant S as install.sh
    participant OS as macOS (Darwin)
    participant B as ego-browser Binary

    A->>S: Run script
    S->>OS: uname -m (Detect Arch)
    S->>OS: curl (Download DMG)
    S->>OS: hdiutil attach (Mount)
    S->>OS: ditto (Install to /Applications)
    S->>OS: xattr -dr (Strip Quarantine)
    S->>B: exec open (Launch App)
    B-->>A: GUI Onboarding Flow
```
Sources: [skills/ego-browser/scripts/install.sh:33-39](), [skills/ego-browser/scripts/install.sh:157-167](), [skills/ego-browser/scripts/install.sh:179-188](), [skills/ego-browser/scripts/install.sh:231-232]()

For detailed installation procedures and troubleshooting, see **[Installation and Onboarding](#5.2)**.

---

### Child Pages

*   **[SKILL.md: Agent Usage Guide](#5.1)**: Detailed documentation of the agent-facing API, including the `Task Space` lifecycle, control handoff protocols, and element interaction strategies.
*   **[Installation and Onboarding](#5.2)**: Technical breakdown of the macOS installation script, privilege escalation strategies, and the post-install PATH registration process.

Sources: [skills/ego-browser/SKILL.md:1-88](), [skills/ego-browser/scripts/install.sh:1-234](), [skills/ego-browser/references/install.md:1-67]()

---

