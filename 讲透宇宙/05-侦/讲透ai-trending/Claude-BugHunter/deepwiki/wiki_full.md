# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [ENGAGEMENTS.md](ENGAGEMENTS.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [assets/banner.png](assets/banner.png)
- [assets/banner.svg](assets/banner.svg)
- [docs/credits.md](docs/credits.md)
- [docs/disclosed-reports/hunt-ssrf.md](docs/disclosed-reports/hunt-ssrf.md)
- [docs/disclosed-reports/hunt-xss.md](docs/disclosed-reports/hunt-xss.md)

</details>



`claude-bughunter` is a technical skill bundle designed for the [Claude Code](https://docs.claude.com/en/docs/claude-code/skills) ecosystem. It transforms Claude from a general-purpose assistant into a specialized agent for **bug hunting** and **external red-team operations** [README.md:11-13](). 

The system integrates methodology, 681+ disclosed-report patterns, and enterprise attack matrices to provide a comprehensive offensive security workflow [README.md:5-7](). It is specifically calibrated for the **external attack surface**, focusing on assets reachable from the internet without prior internal compromise [README.md:30-32]().

## Authorized Use & Scope

The bundle is intended for use against assets you own or have explicit written authorization to assess [SECURITY.md:7-14](). It includes built-in validation gates, such as the `triage-validation` 7-Question Gate, which explicitly requires confirmation of program scope and impact [SECURITY.md:17-18]().

### Capability Boundaries
| In Scope | Out of Scope (By Design) |
| :--- | :--- |
| Bug Bounty (Web, API, SaaS, GraphQL, etc.) | Internal Active Directory Attacks (BloodHound, etc.) |
| External Red-Team (IdP, VPN, Cloud IAM) | C2 Frameworks (Cobalt Strike, Sliver, etc.) |
| Recon & OSINT (Subdomains, Secrets, JS) | Post-Exploitation & Lateral Movement |
| Reporting (H1, Bugcrowd, Intigriti, etc.) | Evasion (AMSI/EDR bypass) |

**Sources:** [README.md:32-50](), [SECURITY.md:35-50]().

## Core Components

The system is organized into a four-layer stack that bridges natural language prompts to specific offensive capabilities [README.md:15-20]().

### The 4-Layer Stack
1.  **Mindset & Methodology**: Defines *how to think* using `bug-bounty`, `bb-methodology`, and `redteam-mindset` [README.md:17-17]().
2.  **Vulnerability Arsenal**: 24+ `hunt-*` skills covering web-app bug classes (SQLi, RCE, IDOR, etc.) [README.md:18-18]().
3.  **Enterprise Attack Chains**: Specialized modules for `m365-entra-attack`, `okta-attack`, and perimeter appliances [README.md:19-19]().
4.  **Reporting & Hygiene**: Final-phase skills like `triage-validation` and `evidence-hygiene` for professional delivery [README.md:20-20]().

### System Entity Mapping: Workflow to Code
The following diagram illustrates how the abstract engagement phases map to specific code entities (skills and commands) within the bundle.

**Engagement Phase to Code Entity Map**
```mermaid
graph LR
    subgraph "Natural Language Space"
        P1["'I am starting a new hunt'"]
        P2["'Scanning for subdomains'"]
        P3["'Testing for SQL injection'"]
        P4["'Found a bug, need to report'"]
    end

    subgraph "Code Entity Space (Skills & Commands)"
        C1["/hunt command"]
        C2["skill: web2-recon"]
        C3["skill: hunt-sqli"]
        C4["/triage & /report"]
    end

    P1 --> C1
    P2 --> C2
    P3 --> C3
    P4 --> C4
```
**Sources:** [README.md:58-115](), [docs/credits.md:11-16]().

## Operational Architecture

The bundle operates through 51 skills and 15 slash commands [README.md:5](). Skills are triggered automatically by Claude Code based on the keywords present in the user's prompt, while slash commands provide deterministic workflow control [README.md:22-23]().

### Command & Skill Relationship
The system bridges the "Natural Language Space" (where Claude interprets intent) and the "Code Entity Space" (where scripts and markdown skills reside) through the following architecture:

**Capability Architecture**
```mermaid
graph TD
    subgraph "Interface Layer"
        User["User Prompt"]
        Slash["Slash Commands (15)"]
    end

    subgraph "Logic Layer (Code Entity Space)"
        Dispatcher["/hunt (scripts/hunt.sh)"]
        Validation["/triage (cbh triage)"]
        Skills["SKILL.md Files (51)"]
    end

    subgraph "Execution Layer"
        Burp["Burp MCP / Proxy"]
        CLI["cbh runner (Python)"]
        Shell["System Shell (curl/git/etc)"]
    end

    User -- "Keyword Trigger" --> Skills
    Slash -- "Command Invocation" --> Dispatcher
    Slash -- "Deterministic Logic" --> Validation
    Dispatcher --> Shell
    Skills --> Burp
    Validation --> CLI
```
**Sources:** [README.md:58-115](), [docs/credits.md:78-83]().

## Next Steps

For detailed information on specific areas of the bundle, refer to the following child pages:

*   **[Getting Started: Installation & Configuration](#1.1)**: Step-by-step guide to installing the bundle, configuring Claude Code, and setting up the Burp MCP integration.
*   **[Engagement Modes: Bug Bounty vs. Red Team](#1.2)**: Detailed explanation of the two primary operating modes and how they affect scope and reporting.

**Sources:** [README.md:118-125]().

---

# Page: Getting Started: Installation & Configuration

# Getting Started: Installation & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [INSTALL.md](INSTALL.md)
- [USAGE.md](USAGE.md)
- [scripts/hunt.sh](scripts/hunt.sh)
- [scripts/install-community-skills.sh](scripts/install-community-skills.sh)
- [scripts/install.sh](scripts/install.sh)
- [skills/evidence-hygiene/SKILL.md](skills/evidence-hygiene/SKILL.md)
- [skills/offensive-osint/SKILL.md](skills/offensive-osint/SKILL.md)

</details>



This guide provides technical instructions for installing the Claude-BugHunter bundle, configuring the operating environment, and initializing the engagement scaffolding. The bundle transforms Claude Code into a specialized security research assistant by injecting 51 skills and 15 slash commands into its execution context [USAGE.md:13-17]().

## Prerequisites

Before installation, ensure the following environment requirements are met:

*   **Operating System**: macOS or Linux (WSL2 is supported for Windows users) [USAGE.md:23-23]().
*   **Claude Code**: The official Anthropic CLI tool must be installed and authenticated [INSTALL.md:7-7]().
*   **Python**: Version 3.9+ is required for the `cbh` CLI runner [INSTALL.md:9-9]().
*   **Authorization**: You must have explicit permission to test your targets (e.g., Bug Bounty Program, Pentest Engagement Letter) [USAGE.md:27-27]().

**Sources:** [USAGE.md:21-28](), [INSTALL.md:5-10]()

---

## Installation Process

The installation is handled by a primary shell script that manages skill distribution and shell integration.

### 1. Repository Acquisition
```bash
mkdir -p ~/security-research && cd ~/security-research
git clone https://github.com/elementalsouls/Claude-BugHunter.git
cd Claude-BugHunter
```
[USAGE.md:41-45]()

### 2. Executing the Installer
The `install.sh` script performs the following operations:
*   **Skill Deployment**: Copies all subdirectories from `skills/` to `~/.claude/skills/` [scripts/install.sh:29-38]().
*   **Command Registration**: Copies markdown command definitions to `~/.claude/commands/` [scripts/install.sh:43-57]().
*   **Scaffolder Setup**: Installs the `hunt` shell function to `~/.claude/scripts/hunt.sh` and appends a source line to your `.zshrc` or `.bashrc` [scripts/install.sh:59-86]().

### 3. Verification
After restarting the terminal or running `source ~/.zshrc`, verify the installation by calling the `hunt` function [USAGE.md:50-55]().

### Installation Data Flow
The following diagram illustrates how the `install.sh` script distributes assets from the repository to the Claude Code configuration environment.

**Diagram: Installation Asset Distribution**
```mermaid
graph TD
    subgraph "Repository [REPO_DIR]"
        S["skills/ (51 skills)"]
        C["commands/ (15 .md files)"]
        H["scripts/hunt.sh"]
    end

    subgraph "Claude Code Context [~/.claude/]"
        SD["skills/"]
        CD["commands/"]
        SC["scripts/"]
    end

    S -- "cp -r" --> SD
    C -- "cp" --> CD
    H -- "cp & chmod +x" --> SC
    
    SC -- "append source" --> RC[".zshrc / .bashrc"]
```
**Sources:** [scripts/install.sh:17-86](), [USAGE.md:47-51]()

---

## Operating Modes

Claude-BugHunter supports three distinct modes of operation, allowing researchers to choose the level of LLM-to-Proxy integration required for the task.

| Mode | Components | Connectivity | Use Case |
| :--- | :--- | :--- | :--- |
| **Curl-only** | Python 3.9+ | Direct via `curl` | Scripted automation and quick headless probes [INSTALL.md:22-22](). |
| **Burp Proxy** | Burp Suite + `cbh --burp` | Traffic routed through `127.0.0.1:8080` | Manual analysis where traffic must be logged in Burp's Proxy History [INSTALL.md:23-23](). |
| **Burp MCP** | Burp Pro + MCP Server Extension | Bidirectional LLM/Proxy communication | Conversational hunting where Claude reads/writes to Burp directly [INSTALL.md:24-24](). |

**Sources:** [INSTALL.md:18-26]()

### Configuring Burp MCP (Optional)
To enable conversational hunting:
1.  Install **MCP Server** from the Burp BApp Store [INSTALL.md:56-56]().
2.  Add the MCP server to Claude Code:
    `claude mcp add burp -s user -- java -jar ~/.BurpSuite/mcp-proxy/mcp-proxy-all.jar` [INSTALL.md:63-63]().
3.  Verify connection using the `/mcp` command within a `claude` session [INSTALL.md:69-72]().

---

## Engagement Scaffolding: The `hunt` Command

The `hunt` shell function (defined in `scripts/hunt.sh`) is the primary entry point for starting a new engagement. It creates a standardized directory structure that ensures data persistence and evidence hygiene.

### Implementation of `hunt <target-name>`
When invoked, the function performs the following:
1.  **Directory Creation**: Creates a root folder at `$HUNT_BASE/<target-name>` (defaulting to `~/Targets/`) [scripts/hunt.sh:21-23]().
2.  **Scaffolding**: Generates several critical files:
    *   `CLAUDE.md`: The "brain" of the engagement, providing context to the LLM [scripts/hunt.sh:41-98]().
    *   `scope.md`: A template for tracking in-scope assets and bounty bands [scripts/hunt.sh:101-151]().
    *   `submissions.txt`: A registry for tracking findings and chain cross-references [scripts/hunt.sh:154-163]().
    *   `.gitignore`: Pre-configured to prevent the accidental commit of `evidence/` containing PII or live cookies [scripts/hunt.sh:212-214]().

**Sources:** [scripts/hunt.sh:1-214](), [USAGE.md:59-64]()

### Scaffolder Entity Mapping
The following diagram maps the natural language engagement phases to the specific files and skills utilized within the `hunt` scaffold.

**Diagram: Engagement Workflow to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Phases"
        P1["Phase 1: Scope"]
        P2["Phase 2: Recon"]
        P3["Phase 3: Hunt"]
        P4["Phase 4: Triage"]
    end

    subgraph "Scaffold Entities [hunt.sh]"
        S1["scope.md"]
        S2["notes.md"]
        S3["findings/"]
        S4["CLAUDE.md"]
    end

    subgraph "Logic & Skills"
        L1["/scope command"]
        L2["offensive-osint skill"]
        L3["hunt-* skills"]
        L4["/triage command"]
    end

    P1 --> S1
    S1 --> L1
    P2 --> S2
    S2 --> L2
    P3 --> S3
    S3 --> L3
    P4 --> S4
    S4 --> L4
```
**Sources:** [scripts/hunt.sh:60-98](), [USAGE.md:93-102]()

---

## Skill Management

### Community Skills Integration
The bundle includes a frozen snapshot of community skills. To update these from upstream sources, run:
```bash
./scripts/install-community-skills.sh
```
This script clones `shuvonsec/claude-bug-bounty` and executes its internal installer, ensuring the base methodology remains current [scripts/install-community-skills.sh:28-56]().

### Skill Triggering Logic
Skills in Claude-BugHunter are designed with a **Lean Index** architecture. The primary `SKILL.md` file (e.g., `offensive-osint/SKILL.md`) acts as a router, loading specific reference modules only when relevant trigger phrases are detected in the conversation [skills/offensive-osint/SKILL.md:78-85]().

**Example Triggers:**
*   "AWS key triage" → Loads `secret-patterns.md` [skills/offensive-osint/SKILL.md:99-99]().
*   "subdomain takeover" → Loads `probes-and-wordlists.md` [skills/offensive-osint/SKILL.md:97-97]().

**Sources:** [skills/offensive-osint/SKILL.md:93-103](), [INSTALL.md:74-84]()

---

# Page: Engagement Modes: Bug Bounty vs. Red Team

# Engagement Modes: Bug Bounty vs. Red Team

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [commands/hunt.md](commands/hunt.md)
- [skills/bb-methodology/SKILL.md](skills/bb-methodology/SKILL.md)
- [skills/bug-bounty/SKILL.md](skills/bug-bounty/SKILL.md)
- [skills/m365-entra-attack/SKILL.md](skills/m365-entra-attack/SKILL.md)
- [skills/meme-coin-audit/SKILL.md](skills/meme-coin-audit/SKILL.md)
- [skills/mid-engagement-ir-detection/SKILL.md](skills/mid-engagement-ir-detection/SKILL.md)
- [skills/redteam-mindset/SKILL.md](skills/redteam-mindset/SKILL.md)
- [skills/redteam-report-template/SKILL.md](skills/redteam-report-template/SKILL.md)
- [skills/report-writing/SKILL.md](skills/report-writing/SKILL.md)
- [skills/security-arsenal/SKILL.md](skills/security-arsenal/SKILL.md)
- [skills/triage-validation/SKILL.md](skills/triage-validation/SKILL.md)
- [skills/web3-audit/SKILL.md](skills/web3-audit/SKILL.md)

</details>



This page defines the two primary engagement tracks supported by Claude-BugHunter: **Bug Bounty/WAPT** and **Red Team**. These modes govern the system's severity thresholds, reporting formats, and automated decision-making logic when invoking the `/hunt` command.

## Overview of Engagement Modes

The system differentiates between these modes to align the LLM's "mindset" with the specific expectations of the client or platform. While both modes utilize the same underlying `hunt-*` skills, they diverge significantly in how findings are triaged and reported.

| Feature | Bug Bounty / WAPT | Red Team Assessment |
| :--- | :--- | :--- |
| **Primary Goal** | Impact-demonstrated bugs (P1-P4) | Gain access, prove impact, observe defense |
| **Scope Focus** | Specific assets/domains in program | Adversary emulation, often "assume breach" |
| **Severity Gate** | OWASP-relevant, impact-demonstrated only | Critical/High (Medium if chained) |
| **Hygiene Findings** | Generally rejected/Informational | Deliverable as "Positive Observations" |
| **Reporting** | Platform-specific (H1, Bugcrowd, etc.) | Professional deliverable (DOCX/PDF) |
| **Persistence** | Session-based | Continuous, tracking SOC response |

Sources: [commands/hunt.md:27-68](), [skills/bb-methodology/SKILL.md:16-21](), [skills/redteam-mindset/SKILL.md:25-29]()

---

## Implementation & Data Flow

The selection of a mode occurs during the execution of the `/hunt` command. This choice populates the session context, which subsequent skills (like `hunt-dispatch` and `triage-validation`) query to adjust their behavior.

### The Dispatcher Logic
When `/hunt` is invoked, the `commands/hunt.md` script executes a two-track dispatcher. If the `--vuln-class` flag is absent, the user is prompted to select between the two modes.

1.  **Red Team Track**: Sets `mode: redteam`. It invokes `hunt-dispatch` with specific "always-on" skills: `redteam-mindset` and `mid-engagement-ir-detection`.
2.  **WAPT Track**: Sets `mode: wapt`. It further branches into **Black Box** or **Grey Box** (credentialed) testing.

### System Entity Mapping: Mode Selection to Code Execution
The following diagram bridges the natural language selection to the specific code entities and skills triggered.

**Title: Mode Dispatcher Data Flow**
```mermaid
graph TD
    User["User Prompt: /hunt target.com"] --> Dispatcher["commands/hunt.md"]
    
    subgraph "Mode Selection"
        Dispatcher -->|Option 1| RT_Mode["mode: redteam"]
        Dispatcher -->|Option 2| WAPT_Mode["mode: wapt"]
    end

    RT_Mode --> RT_Skills["Load redteam-mindset & mid-engagement-ir-detection"]
    WAPT_Mode --> Box_Check{"Black vs Grey Box?"}
    
    Box_Check -->|Grey| Creds["Capture Credentials (Session Memory Only)"]
    Box_Check -->|Black| NoCreds["Proceed Unauthenticated"]

    RT_Skills --> HuntDispatch["skills/hunt-dispatch"]
    NoCreds --> HuntDispatch
    Creds --> HuntDispatch

    HuntDispatch --> PatternLib["Invoke hunt-* Skills"]
```
Sources: [commands/hunt.md:1-68](), [skills/redteam-mindset/SKILL.md:1-7]()

---

## Severity Gates and Triage

The most critical difference between modes lies in the **7-Question Gate** and the **Pre-Severity Gate**.

### Bug Bounty Discipline
In Bug Bounty mode, the system follows a "Kill-Fast" philosophy. If a finding does not demonstrate immediate, actionable harm, it is discarded to protect the researcher's signal-to-noise ratio.
*   **Theoretical Bugs**: Immediately killed (e.g., "Could potentially allow...").
*   **Hygiene**: Rejected (e.g., Missing security headers without a PoC).
*   **Chain Requirement**: Low-impact signals (like Open Redirect) must be chained via `/chain` to reach a valid state.

### Red Team Discipline
In Red Team mode, the system operates under the **"DO NOT STOP"** primary directive.
*   **Hygiene as Signal**: SSL weak ciphers or EoL software are reported as "Positive Defensive Observations."
*   **IR Detection**: If a finding stops reproducing, the system does not retract it. Instead, it triggers `mid-engagement-ir-detection` to document the client's SOC responsiveness.

**Title: Triage Logic Branching by Mode**
```mermaid
graph TD
    Finding["Discovered Signal (e.g., 403 Bypass)"] --> Triage["skills/triage-validation"]
    Triage --> ModeSwitch{"Check Session Mode"}

    ModeSwitch -->|mode: wapt| BB_Gate["7-Question Gate: Does it cause real harm?"]
    ModeSwitch -->|mode: redteam| RT_Gate["Red Team Mindset: Is this an access lead?"]

    BB_Gate -->|No| Kill["KILL: Move to next test class"]
    BB_Gate -->|Yes| ReportBB["/report (Platform Template)"]

    RT_Gate -->|Hygiene| Info["Log as Informational / Recon Appendix"]
    RT_Gate -->|Access| Escalation["Attempt /chain or Pivot"]
    Escalation --> ReportRT["/report (redteam-report-template)"]
```
Sources: [skills/triage-validation/SKILL.md:6-110](), [skills/redteam-mindset/SKILL.md:33-66](), [skills/mid-engagement-ir-detection/SKILL.md:26-37]()

---

## Reporting Differences

The output of an engagement is determined by the mode's associated reporting skill.

### Bug Bounty / WAPT Reporting
Uses `skills/report-writing` or `skills/bugcrowd-reporting`.
*   **Format**: Markdown optimized for platform UIs.
*   **Structure**: Summary, Steps to Reproduce, Impact, Recommended Fix.
*   **Tone**: Technical, impact-first, concise.

### Red Team Reporting
Uses `skills/redteam-report-template`.
*   **Format**: 52KB+ Markdown designed for conversion to **DOCX/PDF** via `pandoc`.
*   **Structure**: Includes Executive Summaries, Risk Heat-maps, and an **Indicators of Compromise (IoC)** appendix for the client SOC.
*   **Status Fields**: Includes "Confirmed; patched mid-engagement" to track real-time remediation.

| Reporting Element | Bug Bounty (`report-writing`) | Red Team (`redteam-report-template`) |
| :--- | :--- | :--- |
| **Target Audience** | Platform Triager | CISO / IT-Security Team |
| **PoC Requirement** | Mandatory HTTP Request | Mandatory + Screenshots/Video |
| **Remediation** | Generic Fix | Specific, actionable architecture fix |
| **Cleanup** | N/A | Mandatory Cleanup Statement |

Sources: [skills/report-writing/SKILL.md:1-125](), [skills/redteam-report-template/SKILL.md:1-160]()

---

## Selection Guide: When to use /hunt Flags

When invoking `/hunt`, you can bypass the interactive dispatcher using flags:

*   **`--vuln-class <X>`**: Skips the mode question entirely and loads only `hunt-<X>`. Used for targeted re-testing of a specific bug class. [commands/hunt.md:89-89]()
*   **`--source-code <path>`**: Enables "Grey Box" depth by adding static analysis (grep for secrets/dangerous functions) before dynamic probing. [commands/hunt.md:87-87]()
*   **`--chrome`**: Essential for Red Team engagements involving complex Identity Provider (IdP) flows or SPAs that require a full browser context for DOM-XSS or OAuth testing. [commands/hunt.md:88-88]()

Sources: [commands/hunt.md:85-90]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/architecture-overview.svg](assets/architecture-overview.svg)
- [assets/capability-map.svg](assets/capability-map.svg)
- [assets/engagement-flow.svg](assets/engagement-flow.svg)
- [docs/architecture.md](docs/architecture.md)
- [docs/disclosed-reports/hunt-idor.md](docs/disclosed-reports/hunt-idor.md)
- [docs/disclosed-reports/hunt-oauth.md](docs/disclosed-reports/hunt-oauth.md)
- [skills/hunt-aspnet/SKILL.md](skills/hunt-aspnet/SKILL.md)
- [skills/hunt-dispatch/SKILL.md](skills/hunt-dispatch/SKILL.md)

</details>



The Claude-BugHunter architecture is designed to transform a general-purpose LLM into a specialized security operative. It achieves this through a structured 3-layer capability stack and a 6-phase engagement pipeline, all governed by an automated skill-loading system that ensures the right expertise is active at the right time.

## The 3-Layer Capability Stack

The system's 51 skills are organized into three functional layers that build upon each other to move from initial reconnaissance to final delivery.

```mermaid
graph TD
    subgraph Layer03 ["◆ LAYER 03: SHIP IT (Delivery)"]
        direction LR
        L3_1["triage-validation"]
        L3_2["evidence-hygiene"]
        L3_3["report-writing"]
    end

    subgraph Layer02 ["◆ LAYER 02: HUNT ARSENAL (Execution)"]
        direction TB
        H1["27+ hunt-* skills<br/>(sqli, rce, ssrf, idor...)"]
        H2["Enterprise Attack<br/>(m365, okta, vcenter...)"]
    end

    subgraph Layer01 ["◆ LAYER 01: METHODOLOGY (Foundation)"]
        direction LR
        M1["bug-bounty"]
        M2["redteam-mindset"]
        M3["offensive-osint"]
    end

    Layer01 --> Layer02
    Layer02 --> Layer03
```

1.  **Methodology & Recon (Layer 01):** Defines the "mindset" and provides the data-gathering tools. It sets the rules of engagement and populates the target inventory [README.md:17-17]().
2.  **Hunt Arsenal (Layer 02):** The execution core containing vulnerability-specific patterns (e.g., `hunt-rce`, `hunt-sqli`) and enterprise platform attack chains (e.g., `m365-entra-attack`) [README.md:18-19]().
3.  **Ship It (Layer 03):** The quality control and reporting layer. It filters findings through the "7-Question Gate" and formats them for platforms like HackerOne or Bugcrowd [README.md:20-20]().

For details on the composition of these layers, see [The Skill System: Loading, Composition & Auto-Triggering](#2.1).

## The 6-Phase Engagement Pipeline

Claude-BugHunter enforces a non-linear but disciplined 6-phase workflow. This pipeline ensures that Claude doesn't just "jump to exploits" but follows a rigorous process of scoping and validation.

| Phase | Purpose | Key Skills/Tools |
| :--- | :--- | :--- |
| **1. SCOPE** | Program intake and rules parsing | `bug-bounty`, `/scope` [docs/architecture.md:33-35]() |
| **2. RECON** | Asset discovery and surface mapping | `web2-recon`, `offensive-osint` [docs/architecture.md:47-48]() |
| **3. HUNT** | Active testing for vulnerability classes | `hunt-rce`, `hunt-ssrf`, `okta-attack` [docs/architecture.md:57-60]() |
| **4. VALIDATE** | Pre-report quality gate (7-Question Gate) | `triage-validation`, `/triage` [docs/architecture.md:114-116]() |
| **5. CAPTURE** | Evidence sanitization and PII redaction | `evidence-hygiene` [docs/architecture.md:136-136]() |
| **6. REPORT** | Final deliverable generation | `report-writing`, `bugcrowd-reporting` [docs/architecture.md:76-85]() |

For a detailed walkthrough of each phase's inputs and outputs, see [The 6-Phase Engagement Pipeline](#2.2).

## Skill Auto-Loading & The Dispatcher

The architecture relies on **Natural Language Triggering**. Instead of manual loading, skills include YAML frontmatter with keywords. When a user describes a scenario (e.g., "I see a `?url=` parameter"), Claude's skill system matches these keywords and auto-loads the relevant skill (e.g., `hunt-ssrf`) [docs/architecture.md:85-85]().

### The `hunt-dispatch` Logic
When the `/hunt` command is invoked, the `hunt-dispatch` skill acts as a high-level router. It fingerprints the target and loads a "Track" based on the engagement mode:

*   **Red Team Track:** Loads `redteam-mindset`, `mid-engagement-ir-detection`, and high-impact enterprise platform skills [skills/hunt-dispatch/SKILL.md:45-84]().
*   **WAPT Track:** Loads the full 27+ `hunt-*` arsenal and standard bug-bounty methodologies [skills/hunt-dispatch/SKILL.md:86-108]().

### Code-to-Logic Mapping: Fingerprinting
The system bridges the gap between the target's technology and the active skill set using a fingerprinting step within `hunt-dispatch` [skills/hunt-dispatch/SKILL.md:18-37]():

```mermaid
graph LR
    subgraph "Natural Language Space"
        User["'Test this target'"]
    end

    subgraph "Code Entity Space"
        Scanner["hunt-dispatch (Step 1)"]
        Scanner -- "curl -sI" --> Header["Server Header / Cookie"]
        Header -- "okta.com" --> S1["okta-attack"]
        Header -- "sts / microsoft" --> S2["m365-entra-attack"]
        Header -- "vsphere / :9443" --> S3["vmware-vcenter-attack"]
        Header -- "pulse / fortinet" --> S4["enterprise-vpn-attack"]
    end

    User --> Scanner
```

## Data Persistence & State
The system maintains state across the pipeline using a combination of local files and session memory.
*   **Target Scaffolding:** The `hunt <target>` command creates a standardized directory structure at `~/Targets/<name>/` [docs/architecture.md:39-39]().
*   **Session Context:** Commands like `/remember` and `/pickup` manage the LLM's context window, while `memory-gc` prevents token bloat by cleaning up old session logs.

For more information on how the system handles state, see [Data Persistence & Session Memory](#2.3).

---
**Sources:**
* [README.md:15-22]()
* [docs/architecture.md:1-24, 29-140]()
* [skills/hunt-dispatch/SKILL.md:1-112]()

---

# Page: The Skill System: Loading, Composition & Auto-Triggering

# The Skill System: Loading, Composition & Auto-Triggering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALL.md](INSTALL.md)
- [USAGE.md](USAGE.md)
- [assets/architecture-overview.svg](assets/architecture-overview.svg)
- [assets/capability-map.svg](assets/capability-map.svg)
- [assets/engagement-flow.svg](assets/engagement-flow.svg)
- [docs/architecture.md](docs/architecture.md)
- [docs/disclosed-reports/hunt-idor.md](docs/disclosed-reports/hunt-idor.md)
- [docs/disclosed-reports/hunt-oauth.md](docs/disclosed-reports/hunt-oauth.md)
- [scripts/install-community-skills.sh](scripts/install-community-skills.sh)
- [skills/bb-methodology/SKILL.md](skills/bb-methodology/SKILL.md)
- [skills/bug-bounty/SKILL.md](skills/bug-bounty/SKILL.md)
- [skills/evidence-hygiene/SKILL.md](skills/evidence-hygiene/SKILL.md)
- [skills/hunt-aspnet/SKILL.md](skills/hunt-aspnet/SKILL.md)
- [skills/hunt-dispatch/SKILL.md](skills/hunt-dispatch/SKILL.md)
- [skills/meme-coin-audit/SKILL.md](skills/meme-coin-audit/SKILL.md)
- [skills/offensive-osint/SKILL.md](skills/offensive-osint/SKILL.md)
- [skills/report-writing/SKILL.md](skills/report-writing/SKILL.md)
- [skills/security-arsenal/SKILL.md](skills/security-arsenal/SKILL.md)
- [skills/triage-validation/SKILL.md](skills/triage-validation/SKILL.md)
- [skills/web3-audit/SKILL.md](skills/web3-audit/SKILL.md)

</details>



The Skill System is the core capability layer of Claude-BugHunter. It transforms Claude Code from a general-purpose assistant into a specialized security research operative by providing a library of 51+ modular "skills" that define methodologies, vulnerability patterns, and platform-specific attack chains [docs/architecture.md:1-12]().

## Skill Structure & YAML Frontmatter

Every skill is a standalone directory within `~/.claude/skills/` containing a `SKILL.md` file [INSTALL.md:44-45](). These files use YAML frontmatter to define metadata used by Claude's orchestration engine.

### Frontmatter Fields
*   **`name`**: The unique identifier for the skill (e.g., `hunt-ssrf`).
*   **`description`**: A keyword-rich summary. This is the primary mechanism for auto-triggering. Claude matches user intent against these descriptions to decide which skill to load [docs/architecture.md:84-86]().
*   **`version`**: Tracks the iteration of the skill (e.g., `3.0.0` for `offensive-osint`) [skills/offensive-osint/SKILL.md:4-5]().

### Original vs. Vendored Skills
The system distinguishes between two types of skills to balance community-driven patterns with bespoke enterprise tradecraft [docs/architecture.md:11-12]():
*   **Original**: 43 of 51 skills are authored specifically for this repo, focusing on enterprise platforms (M365, Okta, vCenter) and advanced reporting [docs/architecture.md:87-107]().
*   **Vendored**: 8 skills are sourced from `shuvonsec/claude-bug-bounty`, providing the foundational bug-bounty methodology and common web vulnerability payloads [docs/architecture.md:11-12]().

## Auto-Triggering & Keyword Matching

The system relies on "Natural Language Triggering." Users do not typically invoke skills by name. Instead, describing a technical scenario in the prompt causes Claude to match keywords in the skill's `description` field [USAGE.md:17-20]().

### The Triggering Flow
1.  **User Input**: "I see a `?dest=` parameter that redirects the user."
2.  **Keyword Match**: Claude scans available `SKILL.md` descriptions.
3.  **Loading**: Claude identifies `hunt-ssrf` or `hunt-misc` (for open redirects) and loads the content into its active context [USAGE.md:85-86]().

### The Dispatcher Pattern
For complex orchestrations like the `/hunt` command, the system uses a meta-router called `hunt-dispatch` [skills/hunt-dispatch/SKILL.md:1-4](). This skill fingerprints the target (e.g., looking for `okta.com` or `amazonaws` in headers) and bulk-loads the relevant platform skills [skills/hunt-dispatch/SKILL.md:18-39]().

## Progressive Disclosure Architecture

To avoid context window exhaustion, the system uses a **Lean Index + Reference** pattern. Large skills like `offensive-osint` do not contain all data in one file. Instead, the main `SKILL.md` acts as a routing index to 15 modular files in a `references/` subfolder [skills/offensive-osint/SKILL.md:7-9]().

### Data Flow: OSINT Reference Loading
| Task | Reference File Loaded |
| :--- | :--- |
| Secret Regexes | `secret-patterns.md` |
| Cloud Bucket Probes | `probes-and-wordlists.md` |
| Identity Provider Enum | `identity-fabric.md` |
| Triage/Scoring | `severity-matrix.md` |

**Sources:** [skills/offensive-osint/SKILL.md:76-103]()

## Technical Implementation: Loading & Composition

The following diagram illustrates how a user's natural language request is mapped to specific code entities and skill files.

### Natural Language to Code Entity Mapping
```mermaid
graph TD
    UserPrompt["User Prompt: 'Testing IDOR on /api/v1/user'"] -- "1. Keyword Match" --> DescriptionField["SKILL.md Frontmatter: 'description'"]
    DescriptionField -- "2. Load Skill" --> SkillFile["~/.claude/skills/hunt-idor/SKILL.md"]
    
    subgraph "Claude Code Execution Space"
        SkillFile -- "3. Inject Context" --> ActiveContext["Claude Active Context"]
        ActiveContext -- "4. Execute Logic" --> Methodology["bb-methodology: Part 2 Workflow"]
    end

    subgraph "File System Entity Space"
        Methodology -- "5. Reference" --> FindingsDir["findings/"]
        Methodology -- "6. Reference" --> SessionMD["SESSION.md"]
    end
```
**Sources:** [USAGE.md:17-20](), [skills/bb-methodology/SKILL.md:126-138](), [docs/architecture.md:84-86]()

### The `/hunt` Dispatch Composition
The `/hunt` command utilizes `hunt-dispatch` to compose a multi-skill stack based on the engagement mode (`redteam` vs `wapt`).

```mermaid
graph LR
    subgraph "hunt-dispatch: Step 1 (Fingerprint)"
        Target["Target URL"] -- "curl -sI" --> Signals["Server Banners / Headers"]
    end

    subgraph "hunt-dispatch: Step 2 (Composition)"
        Signals -- "okta.com" --> OktaSkill["okta-attack"]
        Signals -- "amazonaws" --> CloudSkill["cloud-iam-deep"]
        
        ModeWAPT["mode=wapt"] --> WAPTStack["bb-methodology + hunt-xss + hunt-sqli + ..."]
        ModeRedTeam["mode=redteam"] --> RTStack["redteam-mindset + mid-engagement-ir-detection + ..."]
    end

    WAPTStack -- "Final Context" --> Claude["Claude Code Instance"]
    RTStack -- "Final Context" --> Claude
```
**Sources:** [skills/hunt-dispatch/SKILL.md:18-86]()

## Skill Composition Table: Engagement Modes

| Component | WAPT / Bug Bounty Mode | Red Team Mode |
| :--- | :--- | :--- |
| **Foundation** | `bb-methodology` | `redteam-mindset` |
| **Monitoring** | N/A | `mid-engagement-ir-detection` |
| **Hunt Stack** | Full 27 `hunt-*` set | High-impact subset (RCE, SSRF, ATO) |
| **Validation** | `triage-validation` (7-Question Gate) | `triage-validation` |
| **Reporting** | `report-writing` | `redteam-report-template` |

**Sources:** [skills/hunt-dispatch/SKILL.md:45-108](), [docs/architecture.md:108-115]()

---

# Page: The 6-Phase Engagement Pipeline

# The 6-Phase Engagement Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/architecture-overview.svg](assets/architecture-overview.svg)
- [assets/capability-map.svg](assets/capability-map.svg)
- [assets/engagement-flow.svg](assets/engagement-flow.svg)
- [commands/hunt.md](commands/hunt.md)
- [docs/architecture.md](docs/architecture.md)
- [docs/disclosed-reports/hunt-idor.md](docs/disclosed-reports/hunt-idor.md)
- [docs/disclosed-reports/hunt-oauth.md](docs/disclosed-reports/hunt-oauth.md)
- [skills/bb-methodology/SKILL.md](skills/bb-methodology/SKILL.md)
- [skills/bug-bounty/SKILL.md](skills/bug-bounty/SKILL.md)
- [skills/hunt-aspnet/SKILL.md](skills/hunt-aspnet/SKILL.md)
- [skills/meme-coin-audit/SKILL.md](skills/meme-coin-audit/SKILL.md)
- [skills/report-writing/SKILL.md](skills/report-writing/SKILL.md)
- [skills/security-arsenal/SKILL.md](skills/security-arsenal/SKILL.md)
- [skills/triage-validation/SKILL.md](skills/triage-validation/SKILL.md)
- [skills/web3-audit/SKILL.md](skills/web3-audit/SKILL.md)

</details>



The Claude-BugHunter engagement pipeline is a structured, six-phase workflow designed to transition from initial program intake to a final, high-impact vulnerability report. This pipeline ensures that Claude Code operates with offensive discipline, maintaining state across sessions while adhering to rigorous validation gates that minimize "Noise/Non-Applicable" (N/A) ratios.

## Pipeline Overview

The pipeline consists of **SCOPE**, **RECON**, **HUNT**, **VALIDATE**, **CAPTURE**, and **REPORT**. While the flow is generally linear, the system supports jumping in at any phase (e.g., starting at HUNT for a specific URL) or looping back (e.g., from VALIDATE to HUNT to build a chain).

### The 6-Phase Data Flow

The following diagram illustrates how data flows between phases and the specific code entities responsible for each transition.

**Diagram: Pipeline Logic & Code Entities**
```mermaid
graph LR
    subgraph "Phase 1: SCOPE"
        A["/scope command"] --> B["scope.md"]
        B --> C["SESSION.md"]
    end

    subgraph "Phase 2: RECON"
        D["/recon command"] --> E["RECON_SUMMARY.md"]
        E --> F["Live Host List"]
    end

    subgraph "Phase 3: HUNT"
        G["/hunt command"] --> H["hunt-dispatch"]
        H --> I["hunt-* skills"]
        I --> J["Findings (Draft)"]
    end

    subgraph "Phase 4: VALIDATE"
        J --> K["/validate command"]
        K --> L{"7-Question Gate"}
        L -- "PASS" --> M["Validated Finding"]
        L -- "KILL" --> N["Discard"]
    end

    subgraph "Phase 5: CAPTURE"
        M --> O["evidence-hygiene"]
        O --> P["Sanitized Evidence"]
    end

    subgraph "Phase 6: REPORT"
        P --> Q["/report command"]
        Q --> R["Final Submission"]
    end

    C -.-> D
    F -.-> G
```
Sources: [docs/architecture.md:19-23](), [commands/hunt.md:71-79](), [assets/engagement-flow.svg:1-100]()

---

## Phase 1: SCOPE (Program Intake)
**Purpose:** Establish boundaries, identify out-of-scope assets, and define accepted impact.
- **Key Command:** `/scope` [commands/hunt.md:72]()
- **Active Skills:** `bug-bounty`, `bb-methodology`, `osint-methodology` [docs/architecture.md:33-37]()
- **Outputs:** `scope.md`, `SESSION.md`, and directory scaffolding in `~/Targets/<target>/` [docs/architecture.md:39]().

In this phase, the system parses program rules to prevent testing against third-party services (e.g., Stripe, Okta) unless explicitly authorized [skills/triage-validation/SKILL.md:56-58]().

## Phase 2: RECON (Discovery)
**Purpose:** Expand the attack surface through subdomain enumeration and asset discovery.
- **Key Command:** `/recon` [commands/hunt.md:73]()
- **Active Skills:** `offensive-osint`, `web2-recon` [docs/architecture.md:47-48]()
- **Implementation:** The `cbh recon` CLI tool automates `subfinder`, `dnsx`, and `httpx` to produce a `RECON_SUMMARY.md` [docs/architecture.md:215]().

## Phase 3: HUNT (Active Testing)
**Purpose:** Targeted exploitation using the 27+ `hunt-*` skill library.
- **Key Command:** `/hunt` [commands/hunt.md:6]()
- **Dispatcher:** The `/hunt` command acts as a two-track dispatcher, asking the user to choose between **Red Team Assessment** (high impact, chained findings) or **WAPT / BugHunting** (full OWASP coverage) [commands/hunt.md:27-33]().
- **Skill Loading:** Skills are loaded dynamically based on target fingerprints or user-provided `--vuln-class` flags [commands/hunt.md:16]().

### Hunt Dispatcher Logic
The `hunt-dispatch` skill fingerprints the target and loads "always-on" mindset skills like `redteam-mindset` or `mid-engagement-ir-detection` [commands/hunt.md:45]().

Sources: [commands/hunt.md:23-67](), [docs/architecture.md:51-81]()

---

## Phase 4: VALIDATE (The 7-Question Gate)
**Purpose:** Quality control. This is the most critical phase for maintaining a high signal-to-noise ratio.
- **Key Commands:** `/triage`, `/validate` [docs/architecture.md:116]()
- **Active Skill:** `triage-validation` [docs/architecture.md:114]()

The system applies the **7-Question Gate**. A "NO" to any question results in an immediate **KILL** of the finding [skills/triage-validation/SKILL.md:18]().

| # | Question | Failure Action |
|---|---|---|
| 1 | Can an attacker use this RIGHT NOW with a real HTTP request? | KILL |
| 2 | Is the impact on the program's accepted impact list? | KILL |
| 3 | Is the root cause in an in-scope asset? | KILL |
| 4 | Does it require unrealistic privileged access? | KILL |
| 5 | Is this already known or accepted behavior? | KILL |
| 6 | Can you prove impact beyond "technically possible"? | DOWNGRADE |
| 7 | Is this on the NEVER SUBMIT list? | KILL |

Sources: [skills/triage-validation/SKILL.md:16-96](), [docs/architecture.md:118-128]()

---

## Phase 5: CAPTURE (Evidence Hygiene)
**Purpose:** Prepare evidence for submission by removing PII and sensitive session data.
- **Active Skill:** `evidence-hygiene` [docs/architecture.md:136]()
- **Protocols:** Includes cookie redaction, PII "black-bar" discipline, and HAR file sanitization using `jq` [docs/architecture.md:136-140]().

## Phase 6: REPORT (Final Delivery)
**Purpose:** Generate platform-specific reports (HackerOne, Bugcrowd, etc.) that emphasize impact over theory.
- **Key Command:** `/report` [commands/hunt.md:77]()
- **Active Skills:** `report-writing`, `bugcrowd-reporting` [docs/architecture.md:144-145]()
- **Title Formula:** `[Bug Class] in [Exact Endpoint] allows [attacker role] to [impact] [victim scope]` [skills/report-writing/SKILL.md:27-31]().

### Branched Outcomes
The pipeline concludes with one of four branched outcomes defined in the `engagement-flow.svg`:
1. **PASS:** Finding is submitted to the platform.
2. **KILL:** Finding is discarded due to scope or impact failure.
3. **DOWNGRADE:** Severity is lowered (e.g., from High to Medium) due to preconditions.
4. **CHAIN-REQUIRED:** Finding is "Info" alone but can be escalated (e.g., Open Redirect → OAuth Token Theft) [skills/triage-validation/SKILL.md:174-184]().

**Diagram: Natural Language Triage to Code Execution**
```mermaid
graph TD
    subgraph "Natural Language Space (User Prompt)"
        User["'I found a redirect on /login?goto=...'"]
    end

    subgraph "Code Entity Space (System Logic)"
        Dispatcher["/hunt command [commands/hunt.md]"]
        SkillLoader["hunt-dispatch [commands/hunt.md:45]"]
        TargetSkill["hunt-oauth / hunt-ssrf [docs/architecture.md:62]"]
        TriageGate["triage-validation [skills/triage-validation/SKILL.md]"]
    end

    User --> Dispatcher
    Dispatcher --> SkillLoader
    SkillLoader --> TargetSkill
    TargetSkill --> TriageGate
    TriageGate --> Outcome{"Final Outcome"}
```
Sources: [docs/architecture.md:19-23](), [commands/hunt.md:1-47](), [skills/triage-validation/SKILL.md:1-15]()

---

# Page: Data Persistence & Session Memory

# Data Persistence & Session Memory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [commands/autopilot.md](commands/autopilot.md)
- [commands/memory-gc.md](commands/memory-gc.md)
- [commands/pickup.md](commands/pickup.md)
- [commands/remember.md](commands/remember.md)

</details>



This section details how Claude-BugHunter maintains state, logs activity, and carries forward institutional knowledge across disparate engagement sessions. The system utilizes a combination of append-only JSONL logs, structured Markdown files, and automated garbage collection to ensure that findings, audit trails, and successful attack patterns are preserved without causing context bloat.

## Persistence Architecture Overview

Claude-BugHunter's persistence layer is designed to bridge the gap between ephemeral LLM chat sessions and the long-term requirements of professional security engagements. It tracks every outbound request for auditability, records successful exploit patterns for cross-target learning, and maintains a "state of the hunt" for each target.

### Core Data Stores

| Component | File Path | Format | Purpose |
|---|---|---|---|
| **Audit Log** | `hunt-memory/audit.jsonl` | JSONL | Every HTTP request/response sent by the agent. |
| **Pattern DB** | `hunt-memory/patterns.jsonl` | JSONL | High-signal techniques that resulted in payouts. |
| **Hunt Journal** | `hunt-memory/journal.jsonl` | JSONL | Chronological record of all findings (confirmed or rejected). |
| **Target Profiles** | `hunt-memory/targets/<target>.json` | JSON | Per-target state: tested endpoints, tech stack, and history. |
| **Submissions** | `submissions.txt` | Text | Flat file tracking report IDs and submission timestamps. |
| **Session State** | `SESSION.md` | Markdown | Current session objectives, scope, and active findings. |

### Data Flow: Discovery to Memory

The following diagram illustrates how a finding moves from the "Natural Language Space" of a chat session into the "Code Entity Space" of the persistence layer.

**Finding Persistence Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (LLM Session)"
        A["Finding Discovered"] --> B["/validate Command"]
        B --> C["7-Question Gate Analysis"]
    end

    subgraph "Code Entity Space (System Logic)"
        C --> D["/remember Command"]
        D --> E["tools.memory_manager.PatternDB"]
        D --> F["tools.memory_manager.AuditLog"]
        D --> G["tools.memory_manager.TargetProfile"]
    end

    subgraph "Persistence Layer (Disk)"
        E --> H[("patterns.jsonl")]
        F --> I[("audit.jsonl")]
        G --> J[("hunt-memory/targets/target.json")]
        B -.-> K[("SESSION.md")]
    end

    style D stroke-width:4px
    style G stroke-width:4px
```
Sources: [commands/remember.md:1-17](), [commands/autopilot.md:81-85](), [commands/pickup.md:12-18]()

---

## Session Management & Context Reloading

Because Claude accumulates context during a session, cross-contamination between targets is a risk. The system provides specific commands to manage this lifecycle.

### The /pickup Command
The `/pickup` command is the primary mechanism for state restoration. It reads the target profile from `hunt-memory/targets/<target>.json` and re-injects critical context into the current session [commands/pickup.md:14-15]().

*   **History Retrieval:** Shows previous sessions, findings, and payouts [commands/pickup.md:32-36]().
*   **Surface Awareness:** Lists endpoints discovered in previous recon but not yet tested [commands/pickup.md:38-42]().
*   **Pattern Matching:** Suggests techniques based on the target's tech stack compared against the `patterns.jsonl` database [commands/pickup.md:44-46]().

### The /remember Command
This command commits session-local findings to the global memory. It is designed to be run after `/validate` has confirmed a vulnerability [commands/remember.md:2-3]().

*   **Auto-population:** It pulls `target`, `endpoint`, `vuln_class`, and `technique` directly from the active session context [commands/remember.md:12-13]().
*   **Conditional Storage:** Findings are always written to `journal.jsonl`, but only high-signal findings (confirmed + payout > 0) are promoted to `patterns.jsonl` [commands/remember.md:15-16]().

Sources: [commands/pickup.md:1-18](), [commands/remember.md:1-17]()

---

## Auditability & Safety Guarantees

Every action taken by the system, especially during autonomous operation, is recorded for post-engagement review and safety compliance.

### The Audit Log
The `hunt-memory/audit.jsonl` file serves as the system's "black box" recorder. 
*   **Request Logging:** Every URL checked against scope and every outbound request is logged here [commands/autopilot.md:65-66]().
*   **Circuit Breakers:** The system monitors this log to trigger circuit breakers (e.g., stopping after 5 consecutive 403/429 errors) [commands/autopilot.md:69-70]().

### SESSION.md & Submissions.txt
*   **SESSION.md:** Acts as the "working memory" for the agent. It contains the current target's scope and the immediate goals.
*   **submissions.txt:** A simplified log of every report generated and submitted to platforms like HackerOne or Bugcrowd.

**System State & Persistence Mapping**
```mermaid
graph LR
    subgraph "Claude-BugHunter Commands"
        CMD_P["/pickup"]
        CMD_R["/remember"]
        CMD_A["/autopilot"]
    end

    subgraph "Persistence Entities"
        TP["TargetProfile (.json)"]
        AL["AuditLog (.jsonl)"]
        PDB["PatternDB (.jsonl)"]
        SM["SESSION.md"]
    end

    CMD_P -- "reads" --> TP
    CMD_R -- "updates" --> TP
    CMD_R -- "appends" --> PDB
    CMD_A -- "logs to" --> AL
    CMD_A -- "syncs" --> SM
```
Sources: [commands/autopilot.md:54-61](), [commands/remember.md:53-58](), [commands/pickup.md:14-18]()

---

## Memory Maintenance: /memory-gc

To prevent the append-only logs from growing unbounded and slowing down the agent's file-reading capabilities, the `memory-gc` utility provides automated garbage collection.

### Implementation Details
The utility is implemented in `tools.memory_gc` and can be invoked manually via the `/memory-gc` slash command [commands/memory-gc:38-41]().

*   **Rotation Logic:** When a file exceeds the rotation cap (default 10 MB), it is renamed to `.1`, and existing backups are shifted (up to 3 backups) [commands/memory-gc:48-50]().
*   **Automatic Triggers:**
    1.  **Mid-Session:** Triggered inside `AuditLog.log()` and `PatternDB.save()` when an append would exceed the cap [commands/memory-gc:54]().
    2.  **Session End:** A `Stop` hook in `.claude/settings.json` runs the rotation script to clean up after long sessions [commands/memory-gc:55]().

### Command Options
| Flag | Description |
|---|---|
| `--rotate` | Rotates files above the MB cap [commands/memory-gc:22](). |
| `--max-mb <n>` | Sets a custom size threshold for rotation [commands/memory-gc:23](). |
| `--purge-backups` | Deletes all `.1`, `.2`, and `.3` files to reclaim space [commands/memory-gc:24](). |

Sources: [commands/memory-gc.md:1-58]()

---

# Page: Slash Commands Reference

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

# Page: Core Workflow Commands: /hunt, /recon, /scope, /surface

# Core Workflow Commands: /hunt, /recon, /scope, /surface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [commands/hunt.md](commands/hunt.md)
- [commands/recon.md](commands/recon.md)
- [commands/surface.md](commands/surface.md)
- [docs/verification/recon-hackerone-vdp.md](docs/verification/recon-hackerone-vdp.md)
- [skills/hunt-subdomain/SKILL.md](skills/hunt-subdomain/SKILL.md)
- [skills/web2-recon/SKILL.md](skills/web2-recon/SKILL.md)

</details>



This page provides a technical reference for the four primary engagement commands that drive the Claude-BugHunter workflow. These commands transition the system from initial program intake through automated reconnaissance to active vulnerability hunting and surface prioritization.

## 1. /scope: Mandatory Pre-flight
The `/scope` command is the mandatory first step in any engagement. It handles program intake and ensures that the LLM is aware of the authorized boundaries before any network interaction occurs.

### Implementation Detail
While often called implicitly by `/hunt`, `/scope` performs the following:
*   **Intake**: Processes program URLs (HackerOne, Bugcrowd, etc.) or local `SCOPE.md` files.
*   **Boundary Setting**: Populates the internal state with out-of-scope patterns and authorized domains.
*   **Gatekeeping**: Blocks the execution of `hunt-*` skills if a target does not match the defined scope.

**Sources:** [commands/hunt.md:72-72](), [commands/hunt.md:35-36]()

---

## 2. /recon: The Pipeline Engine
The `/recon` command executes a multi-stage reconnaissance pipeline using a suite of specialized tools. It transforms a base domain into a structured map of the attack surface.

### Pipeline Execution Flow
The command follows a deterministic 5-step process:
1.  **Subdomain Enumeration**: Aggregates data from Chaos API, `subfinder`, and `assetfinder`.
2.  **Live Host Discovery**: Uses `dnsx` for resolution and `httpx` for technology fingerprinting (status codes, titles, and tech stacks).
3.  **URL Crawling**: Combines active crawling (`katana`) with historical data mining (`waybackurls`, `gau`).
4.  **Pattern Classification**: Pipes discovered URLs through `gf` patterns to identify candidates for XSS, SSRF, IDOR, and SQLi.
5.  **Vulnerability Scanning**: Runs `nuclei` against live hosts for known CVEs and misconfigurations.

### Code-to-System Mapping: Recon Logic
The following diagram maps the logical steps of the `/recon` command to the specific tool invocations and file outputs.

"Recon Pipeline Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        "User Command [/recon target.com]" --> "Subdomain Discovery"
        "Subdomain Discovery" --> "Host Probing"
        "Host Probing" --> "URL Extraction"
        "URL Extraction" --> "Vulnerability Scanning"
    end

    subgraph "Code & Tool Space"
        "Subdomain Discovery" --> tool1["subfinder -d $TARGET"]
        tool1 --> out1["recon/$TARGET/subdomains.txt"]
        
        "Host Probing" --> tool2["dnsx | httpx -tech-detect"]
        tool2 --> out2["recon/$TARGET/live-hosts.txt"]
        
        "URL Extraction" --> tool3["katana -d 3 | gau | waybackurls"]
        tool3 --> out3["recon/$TARGET/urls.txt"]
        
        out3 --> tool4["gf xss | gf ssrf | gf idor"]
        tool4 --> out4["recon/$TARGET/idor-candidates.txt"]
        
        "Vulnerability Scanning" --> tool5["nuclei -l live-hosts.txt"]
        tool5 --> out5["recon/$TARGET/nuclei.txt"]
    end
```
**Sources:** [commands/recon.md:10-17](), [commands/recon.md:34-108](), [skills/web2-recon/SKILL.md:53-96]()

---

## 3. /hunt: Two-Track Dispatcher
The `/hunt` command is the primary entry point for active testing. It functions as a dispatcher that selects the appropriate methodology based on the engagement type.

### Two-Track Logic
*   **Track 1: Red Team Assessment**: Focuses on critical/high impact chains and deliverable-quality findings. It auto-loads `redteam-mindset` and `mid-engagement-ir-detection` skills.
*   **Track 2: WAPT / Bug Bounty**: Focuses on full OWASP coverage. It further branches into **Black Box** or **Grey Box** (credentialed) testing.

### Command Flags
| Flag | Description |
| :--- | :--- |
| `--vuln-class <X>` | Skips dispatcher; loads only `hunt-<X>` (e.g., `hunt-sqli`). |
| `--source-code <P>` | Enables static analysis (grep-based secret scanning) before live testing. |
| `--chrome` | Enables the Browser MCP for SPA and DOM-XSS analysis. |
| `--pacing` | Enforces a 20-minute rotation check to prevent LLM "stuck" loops. |

**Sources:** [commands/hunt.md:1-19](), [commands/hunt.md:23-68](), [commands/hunt.md:85-93]()

---

## 4. /surface: Attack Surface Prioritization
The `/surface` command is an analysis layer that processes the raw data from `/recon` and `hunt-memory` to generate a "Kill List" and prioritized targets.

### Implementation & Ranking
It invokes the `recon-ranker` agent which applies the following logic:
*   **Priority 1 (P1)**: High-signal candidates like API endpoints with ID parameters (`/v2/users/{id}`) or GraphQL endpoints with introspection enabled.
*   **Priority 2 (P2)**: Complex features like file uploads or CDN-backed origins.
*   **Kill List**: Static assets, third-party hosted docs, or CDNs that offer no direct attack surface.

### Memory Integration
`/surface` checks `SESSION.md` and `hunt-memory` to see if a tech stack has been encountered before (e.g., "Pattern from alpha.com (same tech) showed auth bypass via method override").

**Sources:** [commands/surface.md:1-16](), [commands/surface.md:30-52]()

---

## 5. Core Workflow Integration
The following diagram illustrates how these commands interact to move a target through the system, bridging user intent to the underlying skill files and output directories.

"Command to Code Entity Mapping"
```mermaid
graph LR
    subgraph "Natural Language Command"
        CMD_HUNT["/hunt target.com"]
        CMD_RECON["/recon target.com"]
        CMD_SURFACE["/surface"]
    end

    subgraph "Code Entity Space (Skills & Logic)"
        CMD_HUNT --> SKILL_DISPATCH["skills/hunt-dispatch/SKILL.md"]
        SKILL_DISPATCH --> SKILL_VULN["skills/hunt-sqli/SKILL.md"]
        SKILL_DISPATCH --> SKILL_SUB["skills/hunt-subdomain/SKILL.md"]
        
        CMD_RECON --> SKILL_W2R["skills/web2-recon/SKILL.md"]
        SKILL_W2R --> BASH_SCRIPT["Standard Recon Pipeline (Bash)"]
        
        CMD_SURFACE --> AGENT_RANK["recon-ranker agent"]
    end

    subgraph "Data Persistence"
        BASH_SCRIPT --> DIR_RECON["recon/target.com/"]
        AGENT_RANK --> FILE_SESSION["targets/target/SESSION.md"]
        SKILL_VULN --> FILE_MEM["hunt-memory.jsonl"]
    end
```

### The 5-Minute Rule
Both `/recon` and `/hunt` enforce the **5-Minute Rule** (or "Kill Signal" logic). If a target returns only 403s, static pages, or no interesting parameters after initial probing, the system is instructed to move to a different target to optimize time-to-finding.

**Sources:** [commands/recon.md:132-141](), [skills/web2-recon/SKILL.md:40-50](), [commands/hunt.md:91-93]()

---

# Page: Validation & Reporting Commands: /triage, /validate, /report, /chain

# Validation & Reporting Commands: /triage, /validate, /report, /chain

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [commands/chain.md](commands/chain.md)
- [commands/report.md](commands/report.md)
- [commands/triage.md](commands/triage.md)
- [commands/validate.md](commands/validate.md)
- [skills/bb-local-toolkit/SKILL.md](skills/bb-local-toolkit/SKILL.md)
- [skills/bb-methodology/SKILL.md](skills/bb-methodology/SKILL.md)
- [skills/bugcrowd-reporting/SKILL.md](skills/bugcrowd-reporting/SKILL.md)
- [skills/triage-validation/SKILL.md](skills/triage-validation/SKILL.md)

</details>



This section provides a detailed technical reference for the commands governing the finding lifecycle. These commands transition a discovery from a raw signal into a validated, chained, and submission-ready bug report. The system enforces a "Gate" architecture to prevent N/A (Not Applicable) submissions and maximize researcher validity ratios.

## The Validation Pipeline

The validation process follows a strict progression from initial triage to final report generation. Each command serves as a filter, increasing in depth and evidentiary requirements.

### Finding Lifecycle Flow
```mermaid
graph TD
    A["/triage"] -->|7-Question Gate| B{"Decision"}
    B -->|FAIL| C["KILL (Move to next test)"]
    B -->|PASS| D["/validate"]
    B -->|LOW IMPACT| E["/chain"]
    E -->|NEW SIGNAL| D
    D -->|4-Gate Checklist| F{"Final Validation"}
    F -->|FAIL| C
    F -->|PASS| G["/report"]
    G -->|OUTPUT| H["Submission-Ready Markdown"]
```
Sources: [commands/triage.md:1-12](), [commands/validate.md:1-15](), [commands/report.md:1-15]()

---

## /triage and /validate: The 7-Question Gate

While `/triage` is a "fast-path" version and `/validate` is the full evidentiary check, both are built upon the **7-Question Gate**. This framework is designed to kill "theoretical" bugs that do not represent immediate, demonstrable harm.

### The 7 Questions (Implementation Logic)
1.  **Q1: Demonstration** — Can it be demonstrated with a real HTTP request RIGHT NOW? [commands/triage.md:30-33]()
2.  **Q2: Accepted Impact** — Is the bug class on the program's "Accepted" list? [commands/triage.md:34-37]()
3.  **Q3: Scope** — Is the asset owned by and in-scope for the program? [commands/triage.md:38-41]()
4.  **Q4: Privilege Level** — Does it work without admin/privileged access? [commands/triage.md:42-45]()
5.  **Q5: Novelty** — Is this NOT documented or known behavior? [commands/triage.md:46-49]()
6.  **Q6: Proven Impact** — Can you prove impact beyond "technically possible" (e.g., PII in response)? [commands/triage.md:50-53]()
7.  **Q7: Never-Submit List** — Is it on the list of banned low-impact findings (e.g., missing headers)? [commands/triage.md:54-57]()

### Branched Outcomes
The validation logic produces four distinct outcomes:
*   **PASS:** Proceed to report writing.
*   **KILL:** Immediate cessation of work on this finding. [skills/triage-validation/SKILL.md:8-10]()
*   **DOWNGRADE:** Finding is valid but impact is reduced (e.g., technical proof but no PII). [commands/triage.md:95-97]()
*   **CHAIN-REQUIRED:** Finding is on the "Never-Submit" list (like Open Redirect) but can be saved if combined with another bug. [commands/triage.md:74-82]()

Sources: [commands/triage.md:25-57](), [commands/validate.md:29-78](), [skills/triage-validation/SKILL.md:16-97]()

---

## /chain: Exploit Escalation Logic

The `/chain` command is used when a finding passes technical validation but lacks sufficient severity for a high payout. It uses an **A→B Signal Table** to suggest secondary targets based on the initial discovery.

### A→B Signal Table (Selection)
| Found A (Signal) | Immediately Check B | Escalation Impact |
| :--- | :--- | :--- |
| IDOR on GET | IDOR on PUT/DELETE | Full Data Manipulation |
| SSRF (DNS only) | Internal Services / Cloud Metadata | Critical (RCE/IAM Exfil) |
| Open Redirect | OAuth `redirect_uri` | Critical (Account Takeover) |
| S3 Bucket Listing | JS Bundles for Secrets | Multiple High/Med Findings |
| XSS (Stored) | Admin View / CSRF Auto-submit | Critical (Privilege Escalation) |

Sources: [commands/chain.md:29-52](), [skills/bb-local-toolkit/SKILL.md:57-75]()

### Implementation: The "Coinbase Pattern"
The system includes logic for complex multi-step chains, such as the `S3 → Bundle → Secret → OAuth` pattern:
1.  **Discovery:** Public S3 bucket listing.
2.  **Enrichment:** Grep JS bundles for OAuth client credentials.
3.  **Exploitation:** Identify missing PKCE on the auth code exchange.
4.  **Result:** Three separate reports or one Critical chain. [commands/chain.md:55-62]()

---

## /report: Platform-Specific Generation

The `/report` command converts validated findings into formatted markdown. It requires the output of `/validate` as a prerequisite. [commands/report.md:10-15]()

### Data Flow for Report Generation
```mermaid
classDiagram
    class ReportCommand {
        +String platform
        +String bugClass
        +HttpRequest pocRequest
        +HttpResponse pocResponse
        +generate()
    }
    class PlatformTemplate {
        +HackerOne
        +Bugcrowd
        +Intigriti
        +Immunefi
    }
    class CVSSCalculator {
        +calculate(vectorString)
        +getSeverity()
    }
    ReportCommand --> PlatformTemplate : selects
    ReportCommand --> CVSSCalculator : uses
```
Sources: [commands/report.md:21-40](), [commands/report.md:74-90]()

### Platform Specializations
*   **HackerOne:** Focuses on clear "Steps to Reproduce" and impact quantification (< 600 words). [commands/report.md:43-48]()
*   **Bugcrowd:** Maps findings to the **Vulnerability Rating Taxonomy (VRT)**. It includes a "Severity Request" paragraph to override VRT defaults if the chain justifies higher impact. [commands/report.md:49-53](), [skills/bugcrowd-reporting/SKILL.md:75-91]()
*   **Immunefi:** Tailored for Web3/Solidity, requiring a **Foundry PoC** and economic impact quantification in USD. [commands/report.md:59-64]()

### CVSS 3.1 Reference Patterns
The command suggests standard vectors for common findings:
*   **IDOR (PII):** `AV:N/AC:L/PR:L/UI:N/S:U/C:H/I:N/A:N` (6.5 Medium) [commands/report.md:78-79]()
*   **SSRF (Cloud Metadata):** `AV:N/AC:L/PR:N/UI:N/S:C/C:H/I:H/A:N` (9.1 Critical) [commands/report.md:84-85]()

Sources: [commands/report.md:41-64](), [commands/report.md:74-90](), [skills/bugcrowd-reporting/SKILL.md:14-48]()

---

# Page: Auxiliary Commands: /autopilot, /intel, /token-scan, /web3-audit, /remember, /pickup, /memory-gc

# Auxiliary Commands: /autopilot, /intel, /token-scan, /web3-audit, /remember, /pickup, /memory-gc

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [commands/autopilot.md](commands/autopilot.md)
- [commands/intel.md](commands/intel.md)
- [commands/memory-gc.md](commands/memory-gc.md)
- [commands/pickup.md](commands/pickup.md)
- [commands/remember.md](commands/remember.md)
- [commands/token-scan.md](commands/token-scan.md)
- [commands/web3-audit.md](commands/web3-audit.md)

</details>



The auxiliary command suite provides supporting capabilities that extend the core hunting workflow. These commands handle autonomous execution loops, intelligence gathering from external sources, specialized asset auditing (Web3/Tokens), and the management of persistent session state and memory.

## 1. /autopilot: Autonomous Hunt Loop

`/autopilot` implements a non-interactive execution loop that orchestrates the primary engagement phases. It is designed for systematic coverage with configurable human-in-the-loop checkpoints.

### Implementation and Logic
The command automates the progression through the standard pipeline: **SCOPE → RECON → RANK → HUNT → VALIDATE → REPORT** [commands/autopilot.md:53-61](). It incorporates safety guarantees including scope allowlist verification for every URL, circuit breakers for consecutive failures (403/429), and rate limiting [commands/autopilot.md:63-70]().

### Checkpoint Modes
Autopilot behavior is governed by three primary modes that determine when the agent pauses for human review:

| Mode | Checkpoint Trigger | Use Case |
| :--- | :--- | :--- |
| `--paranoid` | Every finding or partial signal | New targets; learning surface |
| `--normal` | After a batch of validations | Systematic coverage |
| `--yolo` | After full surface exhaustion | Familiar targets; experienced hunters |

*Source: [commands/autopilot.md:72-79]()*

### Session Isolation Diagram
Autopilot requires strict session isolation to prevent cross-contamination of findings and tech stack assumptions between targets.

**Autopilot Context Isolation Flow**
```mermaid
graph TD
    subgraph "Claude Code Session A"
        A1["/autopilot targetA.com"] --> A2["Hunt Memory (Target A)"]
        A2 --> A3["Audit Log A"]
    end

    subgraph "Claude Code Session B"
        B1["/autopilot targetB.com"] --> B2["Hunt Memory (Target B)"]
        B2 --> B3["Audit Log B"]
    end

    A3 -.- X["(No Cross-Contamination)"] -.- B3
```
*Sources: [commands/autopilot.md:20-33]()*

---

## 2. /intel: Intelligence Fetching

The `/intel` command aggregates external vulnerability data and historical context to prioritize hunt targets.

### Data Flow
The command orchestrates several data sources:
1.  **`learn.py`**: Fetches CVEs from NVD and GitHub Advisories matching the target's identified tech stack [commands/intel.md:12-12](), [commands/intel.md:51-52]().
2.  **HackerOne MCP**: Retrieves disclosed reports (Hacktivity) and program policies [commands/intel.md:13-13](), [commands/intel.md:53-54]().
3.  **Hunt Memory**: Cross-references findings with `tested_endpoints` to highlight unreviewed paths or new features [commands/intel.md:14-15](), [commands/intel.md:55-55]().

*Sources: [commands/intel.md:10-16](), [commands/intel.md:47-56]()*

---

## 3. /token-scan and /web3-audit

These commands provide specialized static analysis and methodology checklists for smart contracts and tokens.

### /token-scan: Rug Pull Detection
Targeted at EVM (Solidity) and Solana (Rust/Anchor), this command runs `tools/token_scanner.py` followed by an 8-class manual audit checklist [commands/token-scan:2-8]().

**Token Security Logic Space**
```mermaid
graph LR
    subgraph "Code Entity Space (tools/token_scanner.py)"
        TS["token_scanner.py"] -- "regex" --> HM["Hidden Mint Check"]
        TS -- "regex" --> HP["Honeypot Check"]
        TS -- "regex" --> FM["Fee Manipulation"]
        TS -- "regex" --> LD["LP Drain Check"]
    end

    subgraph "Natural Language Space (Bug Classes)"
        HM --- BC1["Uncapped Supply"]
        HP --- BC2["Blacklist Logic"]
        FM --- BC3["Tax/Fee Setters"]
        LD --- BC4["Emergency Withdraw"]
    end
```
*Sources: [commands/token-scan.md:33-86]()*

### /web3-audit: Smart Contract Methodology
Implements a 10-bug-class checklist (e.g., Accounting Desync, Oracle Manipulation, Reentrancy) [commands/web3-audit.md:2-4](). It enforces "Pre-Dive Kill Signals" to ensure the TVL (Total Value Locked) and audit history justify the time investment [commands/web3-audit.md:18-38]().

---

## 4. Session State: /remember, /pickup, /memory-gc

Persistence is managed through JSONL files within the `hunt-memory/` directory.

### /remember: Persistence Logic
Logs successful patterns or findings. It auto-fills data from the `/validate` command output [commands/remember.md:2-3]().
-   **`journal.jsonl`**: Stores every finding attempt [commands/remember.md:15-15]().
-   **`patterns.jsonl`**: Stores confirmed findings with payouts > 0 to inform future tech-stack-based suggestions [commands/remember.md:15-15](), [commands/remember.md:53-58]().

### /pickup: Context Reloading
Restores the state of a previous hunt by reading the target profile from `hunt-memory/targets/<target>.json` [commands/pickup.md:14-14](). It identifies "Untested Surface" by comparing the last recon output against the `tested_endpoints` in memory [commands/pickup.md:38-43]().

### /memory-gc: Garbage Collection
Manages the growth of append-only logs like `audit.jsonl` (which logs every outbound request) [commands/memory-gc.md:13-13]().

**Memory Management Architecture**
```mermaid
graph TD
    subgraph "Code Entity Space (tools.memory_gc)"
        GC["memory_gc.py"] -- "rotate" --> AL["AuditLog.log()"]
        GC -- "rotate" --> PDB["PatternDB.save()"]
        GC -- "purge" --> BK["*.1, *.2 backups"]
    end

    subgraph "Data Store (hunt-memory/)"
        AL --> F1["audit.jsonl"]
        PDB --> F2["patterns.jsonl"]
        PDB --> F3["journal.jsonl"]
    end
```
*Sources: [commands/memory-gc.md:30-44](), [commands/memory-gc.md:52-57]()*

**Implementation Details:**
-   **Rotation Cap**: 10 MB per file by default [commands/memory-gc.md:48-48]().
-   **Auto-Trigger**: Fires on every write within `AuditLog` and `PatternDB` classes, and via a `.claude/settings.json` hook at session end [commands/memory-gc.md:52-56]().

*Sources: [commands/remember.md:53-58](), [commands/pickup.md:12-18](), [commands/memory-gc.md:6-16]()*

---

# Page: The cbh CLI Runner

# The cbh CLI Runner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cbh-cli.md](docs/cbh-cli.md)
- [scripts/cbh.py](scripts/cbh.py)

</details>



The `cbh` CLI is a Python-based, terminal-native deterministic runner for the Claude-BugHunter bundle. While the [Slash Commands Reference](#3) in Claude Code are the primary interface for LLM-driven hunting, `cbh` serves as a non-LLM alternative designed for automation, CI/CD integration, bulk reconnaissance, and reproducible lab verification [docs/cbh-cli.md:1-18](). It bridges the repository's curated skill content into a real-world execution environment without requiring an active LLM session [scripts/cbh.py:1-26]().

### Core Purpose and Design
The CLI is built using the Python standard library to ensure portability, with optional dependencies like `subfinder` for enhanced reconnaissance [scripts/cbh.py:19-26](). It operates on a deterministic execution model, meaning it produces identical outputs and consistent exit codes for the same inputs, making it suitable for scripted security pipelines [docs/cbh-cli.md:7-18]().

### CLI-to-Code Mapping
The following diagram illustrates how the `cbh` CLI subcommands map to specific logic within the `scripts/cbh.py` entry point and interact with the repository's data structures.

**cbh CLI Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space (CLI Commands)"
        CMD["cbh CLI"]
        RECON["cbh recon"]
        CLASS["cbh classify"]
        TRIAGE["cbh triage"]
        REPORT["cbh report"]
    end

    subgraph "Code Entity Space (scripts/cbh.py)"
        MAIN["main() Entry Point"]
        R_FUNC["recon_subdomains_via_crtsh()"]
        C_FUNC["classify_url()"]
        T_FUNC["run_triage_gate()"]
        REP_FUNC["generate_report()"]
        
        PATTERN_TABLE["URL_PATTERN_TO_SKILLS"]
        GATE_LOGIC["7-Question Gate Logic"]
    end

    CMD --> MAIN
    RECON --> R_FUNC
    CLASS --> C_FUNC
    TRIAGE --> T_FUNC
    REPORT --> REP_FUNC

    C_FUNC --> PATTERN_TABLE
    T_FUNC --> GATE_LOGIC
```
**Sources:** [scripts/cbh.py:1-40](), [scripts/cbh.py:155-160](), [docs/cbh-cli.md:108-150]()

---

## Operating Modes

The CLI supports two primary HTTP routing modes to accommodate different testing environments [docs/cbh-cli.md:21-28]():

1.  **Curl-only (Default):** Uses Python `urllib` for direct HTTP requests. This is the fastest mode for bulk recon and requires no external tools [docs/cbh-cli.md:48-55]().
2.  **Burp Suite Integration:** By using the `--burp` flag or setting the `CBH_BURP_PROXY` environment variable, all traffic is routed through Burp Suite (typically `127.0.0.1:8080`) [scripts/cbh.py:87-113](). This allows for manual inspection of every request/response in the Burp Proxy history [docs/cbh-cli.md:57-76]().

| Feature | Curl-only | Burp Proxy |
| :--- | :--- | :--- |
| **Dependency** | None (Python 3.9+) | Burp Suite Pro/Community |
| **Speed** | High (Direct) | Moderate (Proxy Overhead) |
| **Audit Trail** | CLI Output Only | Full HTTP History in Burp |
| **Replay** | Manual | One-click to Repeater/Intruder |

**Sources:** [scripts/cbh.py:87-113](), [docs/cbh-cli.md:92-102]()

---

## Subcommand Overview

The `cbh` utility is composed of four primary subcommands that mirror the engagement lifecycle.

### 1. Reconnaissance and Classification
These commands handle the initial discovery and attack surface mapping.
*   **`cbh recon <target>`**: Performs passive subdomain enumeration using `crt.sh` and `subfinder`, resolves DNS via `socket.getaddrinfo`, and probes for live HTTP services [scripts/cbh.py:155-195]().
*   **`cbh classify <url>`**: Uses a high-confidence regex table (`URL_PATTERN_TO_SKILLS`) to map URLs to specific `hunt-*` skills and ranks potential attack candidates from disclosed reports [scripts/cbh.py:10-12]().

For implementation details on the recon pipeline and the regex matching engine, see **[cbh recon & cbh classify](#4.1)**.

### 2. Triage and Reporting
These commands handle the validation of findings and the generation of final deliverables.
*   **`cbh triage <finding.md>`**: Executes the "7-Question Gate" logic to determine if a finding is valid. It returns specific exit codes: `0` (PASS), `1` (DOWNGRADE), or `2` (KILL) [scripts/cbh.py:13-15]().
*   **`cbh report <finding.md>`**: Extracts metadata from a finding file and populates platform-specific templates (HackerOne, Bugcrowd, etc.) for submission [scripts/cbh.py:16-17]().

For details on the deterministic triage gate and report templating, see **[cbh triage & cbh report](#4.2)**.

**Subcommand Data Flow**
```mermaid
graph LR
    subgraph "Input"
        TARGET["Target Domain"]
        URL["Single URL"]
        FINDING["finding.md"]
    end

    subgraph "cbh CLI"
        RECON["recon"]
        CLASSIFY["classify"]
        TRIAGE["triage"]
        REPORT["report"]
    end

    subgraph "Output"
        R_SUMM["RECON_SUMMARY.md"]
        SKILLS["Matched hunt-* Skills"]
        GATE["PASS/KILL Signal"]
        FINAL["Report Draft"]
    end

    TARGET --> RECON --> R_SUMM
    URL --> CLASSIFY --> SKILLS
    FINDING --> TRIAGE --> GATE
    FINDING --> REPORT --> FINAL
```
**Sources:** [scripts/cbh.py:5-18](), [docs/cbh-cli.md:108-155]()

---
**Sources:**
* [scripts/cbh.py:1-150]()
* [docs/cbh-cli.md:1-160]()

---

# Page: cbh recon & cbh classify

# 4.1 cbh recon & cbh classify

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cbh-cli.md](docs/cbh-cli.md)
- [docs/verification/recon-hackerone-vdp.md](docs/verification/recon-hackerone-vdp.md)
- [scripts/cbh.py](scripts/cbh.py)
- [skills/web2-recon/SKILL.md](skills/web2-recon/SKILL.md)

</details>



The `cbh` CLI is the **terminal-native deterministic runner** for the Claude-BugHunter arsenal. While slash commands within Claude Code are the primary interface for conversational hunting, `cbh` provides a non-LLM alternative designed for automation, CI/CD integration, and bulk reconnaissance where LLM token overhead is unnecessary [docs/cbh-cli.md:1-5]().

## Reconnaissance Pipeline (`cbh recon`)

The `cbh recon` command executes a multi-stage discovery pipeline to map a target's attack surface. It prioritizes passive enumeration followed by non-intrusive active probing [scripts/cbh.py:153-155]().

### Data Flow & Execution Stages

The pipeline follows a strict sequence to ensure reliability, particularly addressing known issues with common Go-based recon tools on specific architectures like macOS arm64 [docs/verification/recon-hackerone-vdp.md:13-21]().

1.  **Passive Subdomain Enumeration**:
    *   **crt.sh**: Queries certificate transparency logs via JSON output. This is a zero-config, passive source [scripts/cbh.py:155-172]().
    *   **Subfinder**: If the `subfinder` binary is present on the system path, it is invoked to gather additional passive records [scripts/cbh.py:175-179]().
2.  **DNS Resolution**: Uses the Python standard library `socket.getaddrinfo()` to resolve A records. This "stdlib-first" approach avoids segmentation faults observed in tools like `dnsx` on certain systems [scripts/cbh.py:182-189]().
3.  **Concurrent HTTP Probing**:
    *   Probes discovered hosts using 10 concurrent threads [docs/cbh-cli.md:118-118]().
    *   Attempts `https://` first, falling back to `http://` [scripts/cbh.py:193-196]().
    *   Extracts critical metadata: HTTP status codes, `Server` headers, `X-Powered-By` headers, and HTML `<title>` tags [scripts/cbh.py:193-198]().
4.  **Output Generation**: Results are written to a structured directory (`recon/<target>/`) including a `RECON_SUMMARY.md` file containing a live-host table and suggested next steps [docs/cbh-cli.md:119-125]().

### Recon Pipeline Architecture
Title: cbh recon Logic Flow
```mermaid
graph TD
    subgraph "Discovery Phase"
        A["cbh recon <target>"] --> B["crt.sh (Passive)"]
        A --> C["subfinder (Passive)"]
        B --> D["Deduplicated Subdomain Set"]
        C --> D
    end

    subgraph "Resolution & Probing"
        D --> E["recon_resolve() [socket.getaddrinfo]"]
        E --> F["recon_http_probe() [Concurrent urllib]"]
    end

    subgraph "Output Space"
        F --> G["RECON_SUMMARY.md"]
        F --> H["live-hosts.json"]
        F --> I["subdomains.txt"]
    end

    style A stroke-width:2px
    style G stroke-width:2px
```
Sources: [scripts/cbh.py:153-210](), [docs/cbh-cli.md:108-125]()

---

## URL Classification Engine (`cbh classify`)

The `cbh classify` command acts as a bridge between raw discovery and the `hunt-*` skill arsenal. It maps a specific URL to potential vulnerability classes using a two-stage matching engine [scripts/cbh.py:10-12]().

### Stage 1: Regex Pattern Matching
The engine utilizes a high-confidence mapping table (`URL_PATTERN_TO_SKILLS`) to identify attack surfaces based on URL structure [docs/cbh-cli.md:133-142]().

| URL Pattern | Associated Skill(s) |
| :--- | :--- |
| `[?&](url\|next\|redirect\|return)=` | `hunt-ssrf` |
| `/api/users/{id}` | `hunt-idor`, `hunt-api-misconfig` |
| `/graphql` | `hunt-graphql` |
| `/oauth/(authorize\|token\|callback)` | `hunt-oauth` |
| `/_layouts/15/` or `/_vti_bin/` | `hunt-sharepoint` |
| `/functionRouter` | `hunt-rce`, `hunt-ssti` |
| `/cli` or `/jnlpJars` | `hunt-rce` (Jenkins specific) |

### Stage 2: Keyword-Description Matching
For URLs that do not trigger specific regexes, the engine performs a lower-confidence keyword overlap check. It scans the `description:` field in the YAML frontmatter of every `SKILL.md` file within the `skills/` directory [docs/cbh-cli.md:143-145]().

### Classification Data Flow
Title: URL to Skill Mapping
```mermaid
graph LR
    URL["Input URL"] --> Matcher{"Classification Engine"}
    
    subgraph "Code Entity Space"
        Matcher -->|Regex Match| Table["URL_PATTERN_TO_SKILLS"]
        Matcher -->|Keyword Match| Frontmatter["SKILL.md (description)"]
    end

    subgraph "Skill Arsenal"
        Table --> SkillA["hunt-idor"]
        Table --> SkillB["hunt-ssrf"]
        Frontmatter --> SkillC["hunt-rce"]
    end

    SkillA -.-> Reports["docs/disclosed-reports/"]
    SkillB -.-> Reports
    SkillC -.-> Reports
```
Sources: [scripts/cbh.py:10-12](), [docs/cbh-cli.md:127-146]()

---

## Burp Suite Integration

The CLI supports deep integration with Burp Suite Professional for operators who require manual request manipulation (Repeater/Intruder) alongside automated discovery [docs/cbh-cli.md:57-62]().

### Proxy Routing (`--burp`)
When the `--burp` flag is used, `cbh` configures its internal HTTP client (`urllib`) to route all traffic through `127.0.0.1:8080` (default). This populates the Burp Proxy HTTP history and the Target Site Map automatically during recon [docs/cbh-cli.md:63-76]().

*   **Implementation**: The `configure_http_proxy` function handles environment variable detection (`CBH_BURP_PROXY`) and SSL context adjustment (disabling verification for Burp's CA) [scripts/cbh.py:87-113]().
*   **Detection**: `detect_burp()` attempts a lightweight connection to the default port to confirm the proxy is responsive before attempting to route traffic [scripts/cbh.py:116-125]().

### Burp Integration Logic
Title: HTTP Routing Logic
```mermaid
flowchart TD
    Start["HTTP Request"] --> Flag{"--burp or --proxy?"}
    Flag -->|Yes| Proxy["configure_http_proxy()"]
    Flag -->|No| Env{"Check CBH_BURP_PROXY"}
    
    Proxy --> SSL["Create SSL Context (No Verify)"]
    SSL --> Opener["urllib.request.build_opener()"]
    
    Env -->|Found| Proxy
    Env -->|Not Found| Direct["Direct Connection"]
    
    Opener --> Send["Execute http_get()"]
    Direct --> Send
```
Sources: [scripts/cbh.py:87-150](), [docs/cbh-cli.md:63-76]()

---

# Page: cbh triage & cbh report

# 4.2 cbh triage & cbh report

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cbh-cli.md](docs/cbh-cli.md)
- [scripts/cbh.py](scripts/cbh.py)
- [skills/bb-local-toolkit/SKILL.md](skills/bb-local-toolkit/SKILL.md)
- [skills/bugcrowd-reporting/SKILL.md](skills/bugcrowd-reporting/SKILL.md)

</details>



The `cbh` CLI provides a deterministic, non-LLM alternative to the slash commands found in Claude Code. While the slash commands leverage the full reasoning capabilities of the LLM, the `cbh triage` and `cbh report` subcommands are designed for automation, CI/CD integration, and high-speed processing using pattern-matching and metadata extraction logic.

## cbh triage

The `triage` subcommand executes the **7-Question Gate** against a finding file. This is a quality-control mechanism designed to filter out weak, theoretical, or out-of-scope findings before they reach a human triager or a bug bounty platform.

### Implementation & Logic
The command reads a Markdown finding file and performs keyword and pattern matching against the criteria defined in the `triage-validation` and `bb-methodology` skills. It is implemented in `scripts/cbh.py` within the `main()` entry point and the triage-specific logic block.

#### The 7-Question Gate Signals
The runner evaluates the finding against seven core signals derived from the `triage-validation` skill:
1.  **Exploitable?** Is there a clear, reproducible PoC?
2.  **Harmful?** Does it cause stolen money, leaked PII, or ATO?
3.  **No Unusual Action?** Does it require a victim to perform complex, unlikely steps?
4.  **Right Now?** Is the vulnerability live in production?
5.  **In Scope?** Does the asset belong to the target?
6.  **Not a Duplicate?** Is it a known issue or already reported?
7.  **Evidence Clean?** Is PII redacted and evidence hygienic?

#### Exit Codes & Outcomes
The command returns specific exit codes to facilitate CI/CD integration (e.g., blocking a PR if a finding fails triage):

| Exit Code | Outcome | Meaning |
| :--- | :--- | :--- |
| `0` | **PASS** | Finding meets all 7-Question Gate criteria and is ready for submission. |
| `1` | **DOWNGRADE** | Finding is valid but lacks sufficient impact (e.g., P4/P5) or requires a chain. |
| `2` | **KILL** | Finding is theoretical, out of scope, or on the "Never Submit" list. |

### Data Flow: Triage Execution
The following diagram illustrates how `cbh triage` processes a finding file by referencing the skill system.

**Triage Signal Processing**
```mermaid
graph TD
    A["finding.md"] --> B["cbh triage"]
    B --> C{"Load Skills"}
    C --> D["skills/triage-validation/SKILL.md"]
    C --> E["skills/bb-methodology/SKILL.md"]
    B --> F["7-Question Gate Matcher"]
    F --> G{"Keyword Match?"}
    G -- "Theoretical/Could" --> H["Result: KILL (Exit 2)"]
    G -- "No Impact" --> I["Result: DOWNGRADE (Exit 1)"]
    G -- "Verified PoC" --> J["Result: PASS (Exit 0)"]
    H --> K["REASON_LOG.md"]
    I --> K
    J --> K
```
Sources: [scripts/cbh.py:13-15](), [scripts/cbh.py:149-152](), [docs/cbh-cli.md:147-152](), [skills/triage-validation/SKILL.md:1-50]()

---

## cbh report

The `report` subcommand automates the generation of professional vulnerability reports. It extracts metadata from a finding file and populates platform-specific templates (HackerOne, Bugcrowd, Intigriti, and Immunefi).

### Metadata Extraction
The command parses the finding file for specific headers and frontmatter to fill placeholders in the templates:
*   **Title/Summary:** Extracted from the first H1 or `title:` field.
*   **Impact:** Mapped to CVSS 3.1 scores or platform-specific severity (e.g., Bugcrowd VRT).
*   **Steps to Reproduce:** Extracted from code blocks and numbered lists.
*   **Remediation:** Sourced from the corresponding `hunt-*` skill's "Remediation" section.

### Platform Templates
The command utilizes templates defined in the `report-writing` and platform-specific skills:
*   **HackerOne:** Focuses on structured impact and asset identification.
*   **Bugcrowd:** Integrates VRT category selection and manual severity overrides [skills/bugcrowd-reporting/SKILL.md:14-26]().
*   **Immunefi:** Prioritizes the "Impact" section and smart contract address verification.

### Burp Proxy Mode
When invoked with the `--burp` flag, the CLI routes its internal HTTP requests through a local proxy (defaulting to `127.0.0.1:8080`). This allows the operator to capture the automated validation traffic directly into Burp Suite's HTTP History for manual inspection or sending to Repeater.

**Implementation Details:**
*   **Function:** `configure_http_proxy(proxy_url)` [scripts/cbh.py:87-113]()
*   **Environment Variable:** `CBH_BURP_PROXY` [scripts/cbh.py:99]()
*   **TLS Handling:** Disables TLS verification (`ssl.CERT_NONE`) to support Burp's CA [scripts/cbh.py:105-108]().

### Data Flow: Report Generation
This diagram bridges the CLI command to the reporting skills and template entities.

**Report Generation Pipeline**
```mermaid
graph LR
    subgraph "CLI Space"
        CMD["cbh report <finding.md>"]
        CLI["scripts/cbh.py"]
    end

    subgraph "Skill Space"
        RW["skills/report-writing/SKILL.md"]
        BR["skills/bugcrowd-reporting/SKILL.md"]
        EH["skills/evidence-hygiene/SKILL.md"]
    end

    subgraph "Output"
        H1["HackerOne Draft"]
        BC["Bugcrowd Draft"]
    end

    CMD --> CLI
    CLI --> RW
    CLI --> BR
    CLI --> EH
    RW --> H1
    BR --> BC
```
Sources: [scripts/cbh.py:16-17](), [docs/cbh-cli.md:154-156](), [skills/report-writing/SKILL.md:1-20](), [skills/bugcrowd-reporting/SKILL.md:50-71]()

---

## Summary of Key Functions

| Entity | File Path | Role |
| :--- | :--- | :--- |
| `configure_http_proxy` | [scripts/cbh.py:87]() | Configures `urllib` to route traffic through Burp Suite. |
| `detect_burp` | [scripts/cbh.py:116]() | Probes `127.0.0.1:8080` to auto-detect a running Burp instance. |
| `http_get` | [scripts/cbh.py:128]() | Wrapper for `urllib.request` that respects proxy settings. |
| `main` (triage block) | [scripts/cbh.py:149]() | Implements the 7-Question Gate keyword matcher. |
| `VRT Category Search` | [skills/bugcrowd-reporting/SKILL.md:14]() | Logic for mapping bugs to Bugcrowd's taxonomy. |

Sources: [scripts/cbh.py:87-152](), [docs/cbh-cli.md:1-156](), [skills/bugcrowd-reporting/SKILL.md:1-100]()

---

# Page: Hunt Skills: Vulnerability Class Arsenal

# Hunt Skills: Vulnerability Class Arsenal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/architecture-overview.svg](assets/architecture-overview.svg)
- [assets/capability-map.svg](assets/capability-map.svg)
- [assets/engagement-flow.svg](assets/engagement-flow.svg)
- [docs/architecture.md](docs/architecture.md)
- [docs/disclosed-reports/hunt-idor.md](docs/disclosed-reports/hunt-idor.md)
- [docs/disclosed-reports/hunt-oauth.md](docs/disclosed-reports/hunt-oauth.md)
- [skills/hunt-aspnet/SKILL.md](skills/hunt-aspnet/SKILL.md)
- [skills/hunt-dispatch/SKILL.md](skills/hunt-dispatch/SKILL.md)

</details>



The **Vulnerability Class Arsenal** is the core intelligence layer of Claude-BugHunter. It consists of **27+ specialized `hunt-*` skills** designed to transform Claude from a general-purpose assistant into a precision security testing engine. Each skill is curated from a database of **681+ disclosed HackerOne reports**, providing Claude with real-world exploitation patterns, bypass techniques, and chain templates [README.md:5-24]().

## Skill Architecture & Curation

These skills are not static checklists; they are dynamic pattern libraries that bridge the gap between high-level vulnerability descriptions and actionable code-level entities.

*   **Evidence-Based Curation:** Patterns are derived from actual disclosed vulnerabilities, ensuring the system prioritizes "what actually works" over theoretical risks [docs/architecture.md:83]().
*   **Automatic Triggering:** Skills are context-aware. They auto-load based on the keywords in your conversation. For example, mentioning a `?url=` parameter automatically triggers `hunt-ssrf` [docs/architecture.md:85-86]().
*   **Two-Track Dispatch:** The `/hunt` command uses `hunt-dispatch` to load different subsets of the arsenal based on the engagement mode: **Red Team** (high-impact, infrastructure-heavy) or **WAPT** (comprehensive OWASP coverage) [skills/hunt-dispatch/SKILL.md:45-108]().

### The Hunt Sub-Stack
The arsenal is organized into logical domains that mirror the 6-phase engagement pipeline [docs/architecture.md:62-79]().

| Domain | Skills |
| :--- | :--- |
| **Injection** | `hunt-sqli`, `hunt-xss`, `hunt-ssti`, `hunt-rce` |
| **Authorization** | `hunt-idor`, `hunt-auth-bypass`, `hunt-csrf` |
| **Server-Side** | `hunt-ssrf`, `hunt-xxe`, `hunt-http-smuggling`, `hunt-cache-poison` |
| **Identity** | `hunt-jwt`, `hunt-saml`, `hunt-oauth`, `hunt-mfa-bypass`, `hunt-ato` |
| **API & Logic** | `hunt-graphql`, `hunt-api-misconfig`, `hunt-file-upload`, `hunt-business-logic`, `hunt-race-condition` |
| **Specialized** | `hunt-aspnet`, `hunt-sharepoint`, `hunt-ntlm-info`, `hunt-llm-ai` |

**Sources:** [README.md:80-88](), [docs/architecture.md:62-79]()

---

## Vulnerability Categories

The arsenal is divided into four major categories, each detailed in its own child page.

### [5.1 Injection & Execution Vulnerabilities](#)
This category focuses on flaws where untrusted input is executed as code or queries. It covers classic and advanced injection classes including **RCE** (Remote Code Execution), **SQLi**, **SSTI**, and **XXE**. These skills include deep-dive logic for gadget chains and dual-parser bypasses.
*   **Key Skills:** `hunt-rce`, `hunt-sqli`, `hunt-ssti`, `hunt-xxe`, `hunt-http-smuggling`, `hunt-cache-poison`.
*   **For details, see [Injection & Execution Vulnerabilities (5.1)](#)**.

### [5.2 Authentication, Authorization & Identity Vulnerabilities](#)
These skills target the logic governing "who you are" and "what you can do." It includes advanced patterns for **OAuth** state-machine flaws, **SAML** signature wrapping, and **IDOR** (Insecure Direct Object Reference) enumeration techniques.
*   **Key Skills:** `hunt-auth-bypass`, `hunt-idor`, `hunt-oauth`, `hunt-saml`, `hunt-mfa-bypass`, `hunt-ato`, `hunt-csrf`, `hunt-race-condition`.
*   **For details, see [Authentication, Authorization & Identity Vulnerabilities (5.2)](#)**.

### [5.3 Web Application Vulnerabilities](#)
Covers the standard and emerging "bread and butter" web vulnerabilities. This includes **XSS** (including DOM and mXSS), **SSRF** (Server-Side Request Forgery) targeting cloud metadata, and modern **GraphQL** and **API** misconfigurations.
*   **Key Skills:** `hunt-xss`, `hunt-ssrf`, `hunt-graphql`, `hunt-api-misconfig`, `hunt-file-upload`, `hunt-business-logic`, `hunt-subdomain`.
*   **For details, see [Web Application Vulnerabilities (5.3)](#)**.

### [5.4 Platform-Specific & Emerging Vulnerabilities](#)
Specialized skills for enterprise stacks and new technologies. This includes **ASP.NET** ViewState exploitation, **SharePoint** farm attacks, and **LLM/AI** prompt injection and ATO chains.
*   **Key Skills:** `hunt-aspnet`, `hunt-sharepoint`, `hunt-ntlm-info`, `hunt-llm-ai`, `hunt-misc`, `security-arsenal`.
*   **For details, see [Platform-Specific & Emerging Vulnerabilities (5.4)](#)**.

---

## Mapping Natural Language to Code Entities

The following diagrams illustrate how the system bridges user intent (Natural Language Space) to specific code-level skills and their internal logic (Code Entity Space).

### Intent-to-Skill Dispatch Logic
This diagram shows how `hunt-dispatch` fingerprints a target and selects the appropriate skill-set.

```mermaid
graph TD
    "User Prompt" -- "Describe Target" --> "hunt-dispatch"
    subgraph "Natural Language Space"
        "User Prompt"
    end
    
    subgraph "Code Entity Space"
        "hunt-dispatch" -- "fingerprint(TARGET)" --> "Fingerprint Logic"
        "Fingerprint Logic" -- "Microsoft-IIS" --> "hunt-aspnet"
        "Fingerprint Logic" -- "okta.com" --> "okta-attack"
        "Fingerprint Logic" -- "SharePoint" --> "hunt-sharepoint"
        
        "hunt-dispatch" -- "mode=wapt" --> "WAPT Skill Set"
        "WAPT Skill Set" --> "hunt-xss"
        "WAPT Skill Set" --> "hunt-sqli"
        "WAPT Skill Set" --> "hunt-idor"
    end
```
**Sources:** [skills/hunt-dispatch/SKILL.md:18-108](), [docs/architecture.md:85-86]()

### Vulnerability Pattern Execution
This diagram demonstrates how a specific skill (e.g., `hunt-aspnet`) maps high-level goals to specific code entities and HTTP signals.

```mermaid
graph TD
    subgraph "Natural Language Space"
        "Goal: Find RCE"
    end

    subgraph "Code Entity Space"
        "hunt-aspnet" -- "Analyze HTML" --> "VIEWSTATE_Signals"
        "VIEWSTATE_Signals" -- "value=''" --> "signed-only (MAC Bypass)"
        "VIEWSTATE_Signals" -- "value='...'" --> "encrypted (Key Leak Needed)"
        
        "hunt-aspnet" -- "Probe Paths" --> "axd_Endpoints"
        "axd_Endpoints" -- "200 OK" --> "trace.axd"
        "axd_Endpoints" -- "200 OK" --> "elmah.axd"
        
        "Goal: Find RCE" --> "hunt-aspnet"
    end
```
**Sources:** [skills/hunt-aspnet/SKILL.md:28-100](), [docs/disclosed-reports/hunt-idor.md:37-41]()

---

## The Role of `security-arsenal`
While the `hunt-*` skills provide the *logic* and *patterns*, the `security-arsenal` skill acts as the shared **payload library**. It contains the specific strings, wordlists, and `gf` patterns used by the hunt skills to confirm findings [docs/architecture.md:58](), [assets/capability-map.svg:94-98]().

**Sources:**
* [README.md:18-24, 80-88]()
* [docs/architecture.md:62-86]()
* [skills/hunt-dispatch/SKILL.md:45-108]()
* [assets/capability-map.svg:94-98, 110-115]()
* [skills/hunt-aspnet/SKILL.md:28-100]()

---

# Page: Injection & Execution Vulnerabilities

# Injection & Execution Vulnerabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/disclosed-reports/hunt-cache-poison.md](docs/disclosed-reports/hunt-cache-poison.md)
- [docs/disclosed-reports/hunt-http-smuggling.md](docs/disclosed-reports/hunt-http-smuggling.md)
- [docs/disclosed-reports/hunt-rce.md](docs/disclosed-reports/hunt-rce.md)
- [docs/disclosed-reports/hunt-sqli.md](docs/disclosed-reports/hunt-sqli.md)
- [docs/disclosed-reports/hunt-ssti.md](docs/disclosed-reports/hunt-ssti.md)
- [docs/verification/apache-cve-2021-41773.md](docs/verification/apache-cve-2021-41773.md)
- [docs/verification/jenkins-cve-2024-23897.md](docs/verification/jenkins-cve-2024-23897.md)
- [docs/verification/phase2g-lab/app.py](docs/verification/phase2g-lab/app.py)
- [docs/verification/phase2g-saml-mfa-xxe.md](docs/verification/phase2g-saml-mfa-xxe.md)
- [docs/verification/phase2h-lab/origin/Dockerfile](docs/verification/phase2h-lab/origin/Dockerfile)
- [docs/verification/phase2h-lab/origin/app.py](docs/verification/phase2h-lab/origin/app.py)
- [docs/verification/phase2h-smuggling-cachepoison.md](docs/verification/phase2h-smuggling-cachepoison.md)
- [docs/verification/spring-cve-2022-22963.md](docs/verification/spring-cve-2022-22963.md)
- [skills/hunt-cache-poison/SKILL.md](skills/hunt-cache-poison/SKILL.md)
- [skills/hunt-http-smuggling/SKILL.md](skills/hunt-http-smuggling/SKILL.md)
- [skills/hunt-rce/SKILL.md](skills/hunt-rce/SKILL.md)
- [skills/hunt-sqli/SKILL.md](skills/hunt-sqli/SKILL.md)
- [skills/hunt-ssti/SKILL.md](skills/hunt-ssti/SKILL.md)
- [skills/hunt-xxe/SKILL.md](skills/hunt-xxe/SKILL.md)

</details>



This section covers the "hunt" skills for high-impact vulnerability classes where attacker-controlled data reaches an execution sink. These include Remote Code Execution (RCE), SQL Injection (SQLi), Server-Side Template Injection (SSTI), XML External Entity (XXE), and protocol-level flaws like HTTP Request Smuggling and Cache Poisoning.

## Overview of Execution Classes

Injection vulnerabilities in Claude-BugHunter are categorized by the nature of the execution sink and the protocol layer where the "disagreement" occurs.

| Skill | Primary Sink / Primitive | High-Value Target |
| :--- | :--- | :--- |
| `hunt-rce` | Shell, Deserialization, OS Commands | Enterprise management consoles, CI/CD |
| `hunt-sqli` | Database Engines (SQL/NoSQL/ORM) | SaaS multi-tenant backends, search APIs |
| `hunt-ssti` | Template Engines (Jinja2, Twig, SpEL) | Configurable notification/log panels |
| `hunt-xxe` | XML Parsers (libxml2, SAX, DOM) | SAML/SSO, Office doc processors |
| `hunt-http-smuggling` | Proxy/Origin Parser Discrepancy | CDN-fronted infrastructures |
| `hunt-cache-poison` | Unkeyed Headers / Path Normalization | Global CDNs, e-commerce storefronts |

Sources: [skills/hunt-rce/SKILL.md:10-24](), [skills/hunt-sqli/SKILL.md:12-26](), [skills/hunt-xxe/SKILL.md:10-19](), [skills/hunt-cache-poison/SKILL.md:12-20]().

---

## 1. Remote Code Execution (RCE) & SSTI

The `hunt-rce` and `hunt-ssti` skills focus on identifying attacker-controlled bytes that reach code-executing sinks. This includes modern deserialization gadgets and Expression Language (EL) injections.

### Data Flow: From Input to Code Execution
The following diagram illustrates how user input traverses from "Natural Language Space" (the UI/API) into "Code Entity Space" (the execution sink).

**Title: RCE/SSTI Execution Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Input: '{{7*7}}' or '!!javax.script...'"]
        B["HTTP Request: /api/v1/exec"]
    end

    subgraph "Code Entity Space"
        C["hunt-rce / hunt-ssti (Skill)"]
        D["Payload Generation (polyglots)"]
        E["Execution Sink"]
        
        F["java.lang.Runtime.exec()"]
        G["ScriptEngineManager (Gadget)"]
        H["TemplateEngine.render()"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    E --> G
    E --> H
```
Sources: [skills/hunt-rce/SKILL.md:76-98](), [docs/disclosed-reports/hunt-rce.md:5-6]().

### Key Techniques
*   **Deserialization Gadgets:** Using tools like `ysoserial` to exploit `ObjectInputStream.readObject()` in Java or `Marshal.load` in Ruby [docs/disclosed-reports/hunt-rce.md:21-26]().
*   **Expression Language Injection:** Specifically targeting Spring SpEL (`T(java.lang.Runtime)`) via headers like `spring.cloud.function.routing-expression` [docs/verification/spring-cve-2022-22963.md:37-50]().
*   **Alias Traversal to RCE:** Escalating a path traversal in Apache (CVE-2021-41773) to RCE by targeting the `/cgi-bin/` alias with `mod_cgi` enabled [docs/verification/apache-cve-2021-41773.md:70-88]().

---

## 2. XML External Entity (XXE)

The `hunt-xxe` skill targets XML parsers that are not hardened against external entity resolution.

### XXE Attack Surface
The system prioritizes endpoints like `/saml/acs`, `/soap`, and file upload features (SVG, DOCX) [skills/hunt-xxe/SKILL.md:24-42]().

### Implementation & Validation
In `docs/verification/phase2g-lab/app.py`, the `parse_xml` function demonstrates a vulnerable `lxml` configuration:
```python
# FLAW: resolve_entities=True + no_network=False = XXE-ready
parser = etree.XMLParser(
    resolve_entities=True,
    no_network=False,
    load_dtd=True,
)
```
[docs/verification/phase2g-lab/app.py:171-176]()

### Gate 0 Validation: OOB-Or-It-Didn't-Happen
For blind XXE, the system mandates Out-Of-Band (OOB) confirmation using `interactsh` or Burp Collaborator to prove the parser makes outbound connections [skills/hunt-xxe/SKILL.md:85-86]().

Sources: [skills/hunt-xxe/SKILL.md:78-98](), [docs/verification/phase2g-saml-mfa-xxe.md:131-184]().

---

## 3. SQL & NoSQL Injection

The `hunt-sqli` skill covers both classic relational databases and modern NoSQL/ORM-specific injections.

### Modern Injection Vectors
*   **NoSQL (MongoDB):** Injecting operator objects like `{"$gt": ""}` or `{"$regex": ".*"}` into JSON bodies [skills/hunt-sqli/SKILL.md:164-174]().
*   **ORM Raw Fragments:** Exploiting raw SQL fragments in Django (CVE-2024-42005) or Sequelize [skills/hunt-sqli/SKILL.md:3-6]().

### SQLi Methodology
1.  **Baseline:** Establish a response time/length baseline [skills/hunt-sqli/SKILL.md:76-78]().
2.  **Error Probes:** Use `'`, `"`, and `` ` `` to trigger database-specific errors [skills/hunt-sqli/SKILL.md:79-83]().
3.  **Time-Based Blind:** Use `SLEEP(5)` or `pg_sleep(5)` and measure the delta using `curl -w "%{time_total}"` [skills/hunt-sqli/SKILL.md:88-93]().

Sources: [skills/hunt-sqli/SKILL.md:71-106]().

---

## 4. Protocol-Level: Smuggling & Cache Poisoning

These vulnerabilities exploit the architecture of the web stack, specifically the interaction between Front-end (CDN/WAF) and Back-end (Origin).

### HTTP Request Smuggling (HRS)
HRS occurs when the front-end and back-end disagree on the boundaries of a request (CL.TE or TE.CL) [skills/hunt-http-smuggling/SKILL.md:2-4]().

**Title: Request Smuggling Logic Flow**
```mermaid
sequenceDiagram
    participant Attacker
    participant FrontEnd ["Front-end (Nginx/ALB)"]
    participant BackEnd ["Back-end (Gunicorn/Express)"]
    participant Victim

    Attacker->>FrontEnd: POST / (CL: 13, TE: chunked)
    Note over Attacker,FrontEnd: Front-end uses Content-Length
    FrontEnd->>BackEnd: Forward Request
    Note over FrontEnd,BackEnd: Back-end uses Transfer-Encoding
    BackEnd->>BackEnd: Processes 0\r\n\r\n, leaves "SMUGGLED" in buffer
    Victim->>FrontEnd: GET /index.html
    FrontEnd->>BackEnd: GET /index.html
    Note over BackEnd: Back-end sees: SMUGGLEDGET /index.html
    BackEnd-->>Victim: Returns response for SMUGGLED request
```
Sources: [skills/hunt-http-smuggling/SKILL.md:9-18](), [skills/hunt-http-smuggling/SKILL.md:74-77]().

### Web Cache Deception (WCD) & Poisoning
*   **Cache Poisoning:** Injecting unkeyed headers (e.g., `X-Forwarded-Host`) that are reflected in the response and stored by the CDN [skills/hunt-cache-poison/SKILL.md:67-70]().
*   **Web Cache Deception:** Appending static extensions (e.g., `/api/me/test.css`) to trick a CDN into caching private user data [docs/disclosed-reports/hunt-cache-poison.md:15-19]().

### Target-Suitability Matrix
The system uses a fingerprinting matrix to avoid testing hardened proxies (e.g., Nginx ≥ 1.21) for classic CL.TE smuggling [skills/hunt-http-smuggling/SKILL.md:40-53]().

Sources: [skills/hunt-cache-poison/SKILL.md:63-93](), [docs/disclosed-reports/hunt-cache-poison.md:35-45]().

---

# Page: Authentication, Authorization & Identity Vulnerabilities

# Authentication, Authorization & Identity Vulnerabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/disclosed-reports/hunt-csrf.md](docs/disclosed-reports/hunt-csrf.md)
- [docs/disclosed-reports/hunt-mfa-bypass.md](docs/disclosed-reports/hunt-mfa-bypass.md)
- [docs/disclosed-reports/hunt-saml.md](docs/disclosed-reports/hunt-saml.md)
- [skills/hunt-ato/SKILL.md](skills/hunt-ato/SKILL.md)
- [skills/hunt-auth-bypass/SKILL.md](skills/hunt-auth-bypass/SKILL.md)
- [skills/hunt-csrf/SKILL.md](skills/hunt-csrf/SKILL.md)
- [skills/hunt-idor/SKILL.md](skills/hunt-idor/SKILL.md)
- [skills/hunt-mfa-bypass/SKILL.md](skills/hunt-mfa-bypass/SKILL.md)
- [skills/hunt-oauth/SKILL.md](skills/hunt-oauth/SKILL.md)
- [skills/hunt-race-condition/SKILL.md](skills/hunt-race-condition/SKILL.md)
- [skills/hunt-saml/SKILL.md](skills/hunt-saml/SKILL.md)
- [skills/hunt-ssrf/SKILL.md](skills/hunt-ssrf/SKILL.md)
- [skills/hunt-xss/SKILL.md](skills/hunt-xss/SKILL.md)

</details>



This page covers the technical implementation and hunting methodology for vulnerabilities that undermine the identity and access control layers of an application. It details the "hunt skills" for authentication bypass, IDOR, OAuth/SAML flaws, MFA bypass, and Account Takeover (ATO) patterns.

## Overview of Identity Attack Surface

The identity layer in modern applications is rarely a single function; it is a distributed state machine involving Identity Providers (IdP), Service Providers (SP), and various token exchange protocols. Vulnerabilities typically emerge at the boundaries where these systems hand off trust.

### Core Hunt Skills
| Skill | Primary Focus | Key File |
| :--- | :--- | :--- |
| `hunt-auth-bypass` | General authentication logic and legacy protocol gaps | [skills/hunt-auth-bypass/SKILL.md:1-6]() |
| `hunt-idor` | Insecure Direct Object References and cross-tenant access | [skills/hunt-idor/SKILL.md:1-6]() |
| `hunt-oauth` | OAuth 2.0 and OIDC state-machine flaws | [skills/hunt-oauth/SKILL.md:1-6]() |
| `hunt-saml` | XML Signature Wrapping (XSW) and parser differentials | [skills/hunt-saml/SKILL.md:1-6]() |
| `hunt-mfa-bypass` | Bypassing multi-factor requirements post-authentication | [skills/hunt-mfa-bypass/SKILL.md:1-4]() |
| `hunt-ato` | Chaining primitives to achieve full account takeover | [skills/hunt-ato/SKILL.md:1-4]() |
| `hunt-csrf` | Cross-Site Request Forgery in modern browser contexts | [skills/hunt-csrf/SKILL.md:1-7]() |
| `hunt-race-condition` | Concurrency flaws in state-changing operations | [skills/hunt-race-condition/SKILL.md:1-6]() |

**Sources:** [skills/hunt-auth-bypass/SKILL.md:1-6](), [skills/hunt-idor/SKILL.md:1-6](), [skills/hunt-oauth/SKILL.md:1-6](), [skills/hunt-saml/SKILL.md:1-6](), [skills/hunt-mfa-bypass/SKILL.md:1-4](), [skills/hunt-ato/SKILL.md:1-4](), [skills/hunt-csrf/SKILL.md:1-7](), [skills/hunt-race-condition/SKILL.md:1-6]()

---

## Authentication Bypass & Legacy Protocols

The system prioritizes hunting for "Legacy Protocol" endpoints that often bypass modern SSO/MFA protections. These endpoints frequently accept native credentials even when the primary UI enforces federated identity.

### Legacy Protocol Matrix
The following table maps common tech stacks to their high-yield legacy endpoints:

| Target Tech | Legacy Endpoint | Native-Cred Bypass Surface |
| :--- | :--- | :--- |
| **WordPress** | `/xmlrpc.php` | Bypasses SSO/MFA via `system.multicall` [skills/hunt-auth-bypass/SKILL.md:122-122]() |
| **SharePoint** | `/_vti_bin/Authentication.asmx` | Native SOAP login returns `FedAuth` cookie [skills/hunt-auth-bypass/SKILL.md:124-124]() |
| **Atlassian** | `/rest/auth/1/session` | Basic auth accepted even if SSO is enforced [skills/hunt-auth-bypass/SKILL.md:127-127]() |
| **Drupal** | `/user/login?_format=json` | JSON POST bypasses SSO middleware [skills/hunt-auth-bypass/SKILL.md:128-128]() |

### Code-to-System Mapping: Auth Bypass Logic
This diagram bridges the natural language "bypass" concept to the specific endpoints and signals tracked in the codebase.

**Identity Surface & Code Signals**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["SSO Bypass"]
        B["MFA Skip"]
        C["Credential Stuffing"]
    end

    subgraph "Code Entity Space (SKILL.md)"
        D["/saml/callback"]
        E["/xmlrpc.php"]
        F["/_vti_bin/Authentication.asmx"]
        G["X-Frame-Options: SAMEORIGIN"]
        H["Set-Cookie: SAMLResponse"]
    end

    A --> D
    A --> E
    B --> F
    C --> G
    C --> H
```
**Sources:** [skills/hunt-auth-bypass/SKILL.md:25-47](), [skills/hunt-auth-bypass/SKILL.md:120-131]()

---

## OAuth & SAML Assertion Attacks

Vulnerabilities in federated identity usually occur during the `SAMLResponse` or `OAuth Callback` phase.

### SAML Parser Differentials (XSW)
The `hunt-saml` skill focuses on **XML Signature Wrapping (XSW)**, where a signature verifier and the application logic disagree on which part of the XML document contains the identity (NameID).

*   **XSW1:** Sibling injection above the signature [docs/disclosed-reports/hunt-saml.md:37-52]().
*   **Comment Injection:** Using `<!---->` inside a NameID to truncate the string read by the application while maintaining a valid signature [docs/disclosed-reports/hunt-saml.md:15-19]().

### OAuth State-Machine Flaws
1.  **Redirect URI Validation:** Testing for host confusion (e.g., `legit.com.evil.com`) or path traversal in the `redirect_uri` parameter [skills/hunt-oauth/SKILL.md:87-93]().
2.  **State Parameter CSRF:** Removing or reusing the `state` parameter to link an attacker's social account to a victim's session [skills/hunt-oauth/SKILL.md:94-98]().
3.  **Referrer Leakage:** Identifying if sensitive tokens or codes are leaked via the `Referer` header to third-party scripts on the callback page [skills/hunt-oauth/SKILL.md:108-111]().

**Sources:** [docs/disclosed-reports/hunt-saml.md:15-52](), [skills/hunt-oauth/SKILL.md:87-111]()

---

## Insecure Direct Object Reference (IDOR)

IDOR hunting is structured around **Differential Analysis** between two accounts of the same privilege level (User A and User B).

### IDOR Hunting Workflow
1.  **Map Object References:** Identify all parameters like `id=`, `uuid=`, or `/v1/{noun}/{id}` [skills/hunt-idor/SKILL.md:76-80]().
2.  **ID Type Enumeration:** Check if IDs are sequential integers, UUIDs, or hashes [skills/hunt-idor/SKILL.md:81-85]().
3.  **Cross-Tenant Testing:** Attempt to access Org A's resources using Org B's session token [skills/hunt-idor/SKILL.md:96-99]().
4.  **GraphQL Probing:** Use introspection to find queries/mutations taking `id` arguments [skills/hunt-idor/SKILL.md:101-105]().

**Sources:** [skills/hunt-idor/SKILL.md:76-105]()

---

## MFA Bypass Patterns

The `hunt-mfa-bypass` skill identifies 7 distinct patterns where the post-password state machine fails.

| Pattern | Description | Technical Probe |
| :--- | :--- | :--- |
| **Workflow Skip** | Direct navigation to `/dashboard` with a `pre-mfa` cookie | `curl -b "session=PRE_MFA" /dashboard` [skills/hunt-mfa-bypass/SKILL.md:36-42]() |
| **OTP Brute Force** | No rate limiting on 6-digit codes | `ffuf -w codes.txt -u /api/verify-otp` [skills/hunt-mfa-bypass/SKILL.md:9-19]() |
| **Response Manipulation** | Changing `{"success":false}` to `true` in Burp | Intercept & Modify [skills/hunt-mfa-bypass/SKILL.md:29-35]() |
| **OTP Replay** | Same code accepted twice within the window | Submit same code in two logins [skills/hunt-mfa-bypass/SKILL.md:21-27]() |

**Sources:** [skills/hunt-mfa-bypass/SKILL.md:9-42]()

---

## Account Takeover (ATO) Chains

The `hunt-ato` skill defines the "Critical Path" by chaining lower-severity primitives.

### The IDOR → ATO Chain
The most reliable no-interaction ATO involves using an IDOR to change a victim's email address, then triggering a password reset to the attacker-controlled email.

**ATO Data Flow**
```mermaid
sequenceDiagram
    participant A as Attacker (User A)
    participant S as Server (API)
    participant V as Victim (User B)
    participant E as Attacker Email

    Note over A: hunt-idor
    A->>S: PATCH /api/users/{victim_uid} {"email": "attacker@evil.com"}
    Note over S: No AuthZ Check
    S-->>A: 200 OK (Email Updated)
    
    Note over A: hunt-auth-bypass
    A->>S: POST /forgot-password {"email": "attacker@evil.com"}
    S->>E: Send Reset Token
    
    Note over E: Attacker clicks link
    E->>S: POST /reset-password {"token": "...", "new_password": "..."}
    S-->>A: 200 OK (Password Changed)
    Note over A: Full Account Takeover
```
**Sources:** [skills/hunt-ato/SKILL.md:52-52](), [skills/hunt-ato/SKILL.md:36-40]()

---

## Modern CSRF & Race Conditions

### CSRF in the SameSite=Lax Era
With modern browsers defaulting to `SameSite=Lax`, hunting focuses on:
*   **Method Confusion:** Changing POST to GET for state-changing actions [docs/disclosed-reports/hunt-csrf.md:43-44]().
*   **JSON-as-Text/Plain:** Smuggling JSON in a `text/plain` form submission to bypass Content-Type checks [skills/hunt-csrf/SKILL.md:114-125]().
*   **Subdomain Trust:** Bypassing CSRF protections via sibling subdomains [skills/hunt-csrf/SKILL.md:3-3]().

### Race Conditions (Single-Packet Attack)
The `hunt-race-condition` skill utilizes HTTP/2 single-packet attacks to exploit narrow TOCTOU (Time-of-Check to Time-of-Use) windows in financial or auth operations.

*   **Tooling:** Using Turbo Intruder with `engine=Engine.BURP2` for last-byte synchronization [skills/hunt-race-condition/SKILL.md:74-75]().
*   **Targets:** Coupon double-redemption, MFA-OTP validation races, and gift-card double-spending [skills/hunt-race-condition/SKILL.md:3-3]().

**Sources:** [docs/disclosed-reports/hunt-csrf.md:43-44](), [skills/hunt-csrf/SKILL.md:114-125](), [skills/hunt-race-condition/SKILL.md:3-3](), [skills/hunt-race-condition/SKILL.md:74-75]()

---

# Page: Web Application Vulnerabilities

# Web Application Vulnerabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SECURITY.md](SECURITY.md)
- [assets/banner.png](assets/banner.png)
- [assets/banner.svg](assets/banner.svg)
- [docs/disclosed-reports/hunt-business-logic.md](docs/disclosed-reports/hunt-business-logic.md)
- [docs/disclosed-reports/hunt-file-upload.md](docs/disclosed-reports/hunt-file-upload.md)
- [docs/disclosed-reports/hunt-graphql.md](docs/disclosed-reports/hunt-graphql.md)
- [docs/disclosed-reports/hunt-ssrf.md](docs/disclosed-reports/hunt-ssrf.md)
- [docs/disclosed-reports/hunt-xss.md](docs/disclosed-reports/hunt-xss.md)
- [docs/verification/phase2e-jwt-graphql-race.md](docs/verification/phase2e-jwt-graphql-race.md)
- [docs/verification/phase2e-lab/app.py](docs/verification/phase2e-lab/app.py)
- [skills/hunt-api-misconfig/SKILL.md](skills/hunt-api-misconfig/SKILL.md)
- [skills/hunt-auth-bypass/SKILL.md](skills/hunt-auth-bypass/SKILL.md)
- [skills/hunt-business-logic/SKILL.md](skills/hunt-business-logic/SKILL.md)
- [skills/hunt-file-upload/SKILL.md](skills/hunt-file-upload/SKILL.md)
- [skills/hunt-graphql/SKILL.md](skills/hunt-graphql/SKILL.md)
- [skills/hunt-ssrf/SKILL.md](skills/hunt-ssrf/SKILL.md)
- [skills/hunt-subdomain/SKILL.md](skills/hunt-subdomain/SKILL.md)
- [skills/hunt-xss/SKILL.md](skills/hunt-xss/SKILL.md)

</details>



The **Web Application Vulnerabilities** layer of the Claude-BugHunter arsenal provides specialized skills for detecting and validating high-impact flaws in modern web architectures. This section focuses on vulnerabilities that often bypass traditional scanners, such as DOM-based XSS, Cloud-Metadata SSRF, and GraphQL-specific authorization desyncs.

## Overview

These hunt modules are derived from a library of over 250+ disclosed bug bounty reports [skills/hunt-xss/SKILL.md:5-5](). Each skill incorporates "Crown Jewel" targeting [skills/hunt-graphql/SKILL.md:8-19]() and "OOB-Or-It-Didn't-Happen" validation gates [skills/hunt-ssrf/SKILL.md:23-50]() to ensure that findings are both impactful and verifiable.

### Data Flow: Discovery to Validation

The following diagram illustrates how the system transitions from Natural Language intent to specific Code Entities and verification steps.

**Figure 1: Vulnerability Hunting Logic Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["'I want to test the /graphql endpoint for IDOR'"]
    end

    subgraph "Code Entity Space (Claude-BugHunter)"
        SkillMatch["hunt-graphql"]
        Methodology["Step-by-Step Hunting Methodology"]
        LabHarness["Phase 2E Verification Lab"]
    end

    subgraph "Execution & Validation"
        Introspect["{ __schema { types { name } } }"]
        OOBGate["OOB-Or-It-Didn't-Happen Gate"]
        Triage["/triage (7-Question Gate)"]
    end

    UserPrompt -- "Keyword Trigger" --> SkillMatch
    SkillMatch -- "Defines" --> Methodology
    Methodology -- "Exercised by" --> LabHarness
    LabHarness -- "Executes" --> Introspect
    Introspect -- "Requires" --> OOBGate
    OOBGate -- "Final Pass" --> Triage
```
**Sources:** [skills/hunt-graphql/SKILL.md:1-6](), [docs/verification/phase2e-jwt-graphql-race.md:1-13](), [skills/hunt-ssrf/SKILL.md:23-27]()

---

## 1. Cross-Site Scripting (hunt-xss)

The `hunt-xss` skill covers Reflected, Stored, and DOM-based XSS, with a specific focus on bypassing modern sanitizers and CSP.

### Key Capabilities
*   **DOM XSS:** Detects sinks like `innerHTML`, `document.write`, and `eval` [skills/hunt-xss/SKILL.md:87-98]().
*   **Mutation XSS (mXSS):** Exploits browser renormalization of HTML within namespaces [docs/disclosed-reports/hunt-xss.md:12-13]().
*   **Blind XSS Workflow:** Uses unique Collaborator subdomains tagged by sink (e.g., `bxss-ua.<collab>`) to identify which field fired in an admin console [skills/hunt-xss/SKILL.md:41-53]().

### XSS Execution Model
**Figure 2: XSS Payload to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Payload Patterns"
        Reflected["'aaa-marker-bbb'"]
        Blind["'svg onload=fetch(OOB)'"]
        DOM["'location.hash'"]
    end

    subgraph "hunt-xss Code Entities"
        MarkerDisc["Marker Discipline"]
        OOBGate["OOB-Or-It-Didn't-Happen Gate"]
        JSPatterns["JS Patterns for DOM XSS"]
    end

    Reflected --> MarkerDisc
    Blind --> OOBGate
    DOM --> JSPatterns
```
**Sources:** [skills/hunt-xss/SKILL.md:118-118](), [skills/hunt-xss/SKILL.md:24-27](), [skills/hunt-xss/SKILL.md:85-98]()

---

## 2. Server-Side Request Forgery (hunt-ssrf)

The `hunt-ssrf` module prioritizes cloud infrastructure compromise, specifically targeting Instance Metadata Services (IMDS).

### The OOB Discipline
Claude-BugHunter enforces a strict "OOB-Or-It-Didn't-Happen" gate. A claim of SSRF is invalid unless a DNS or HTTP interaction is recorded in an out-of-band listener [skills/hunt-ssrf/SKILL.md:23-27](). Echoing a URL in an error message is explicitly defined as a False Positive [skills/hunt-ssrf/SKILL.md:31-31]().

### Cloud Metadata Targets
| Platform | Target Endpoint | Impact |
| :--- | :--- | :--- |
| **AWS** | `http://169.254.169.254/latest/meta-data/` | IAM Role Credentials (IMDSv1/v2) |
| **GCP** | `http://metadata.google.internal/computeMetadata/v1/` | Project-level Access Tokens |
| **Azure** | `http://169.254.169.254/metadata/instance` | Managed Identity Tokens |

**Sources:** [skills/hunt-ssrf/SKILL.md:126-129](), [docs/disclosed-reports/hunt-ssrf.md:9-14]()

---

## 3. GraphQL Vulnerabilities (hunt-graphql)

The `hunt-graphql` skill focuses on the deep attack surface of GraphQL endpoints, particularly authorization desyncs between GraphQL and REST APIs [skills/hunt-graphql/SKILL.md:8-19]().

### Step-by-Step Methodology [skills/hunt-graphql/SKILL.md:70-100]()
1.  **Endpoint Discovery:** Spidering for `/graphql`, `/gql`, or `/v1/graphql`.
2.  **Introspection Probing:** Attempting full schema dumps or field-level enumeration (e.g., `{ __typename }`).
3.  **Authorization Mapping:** Testing mutations (e.g., `updateUser`) as a low-privilege user.
4.  **Batch Abuse:** Sending arrays of operations to bypass rate limits or amplify enumeration.

### Lab Verification: Phase 2E
The `hunt-graphql` skill is verified against `docs/verification/phase2e-lab/app.py`, which implements an intentional IDOR in a `post(id: ID)` resolver [docs/verification/phase2e-jwt-graphql-race.md:82-115]().

---

## 4. API Misconfiguration (hunt-api-misconfig)

This module targets common flaws in API implementation, including JWT bypasses and OData-specific WAF evasions.

### JWT Attack Surface [skills/hunt-api-misconfig/SKILL.md:13-26]()
*   **alg=none:** Forging tokens with an empty signature [docs/verification/phase2e-jwt-graphql-race.md:50-61]().
*   **Weak HMAC:** Brute-forcing guessable secrets (e.g., `secret`, `dev-key`).
*   **Algorithm Confusion:** Forcing the server to verify an `RS256` token using the public key as an `HS256` secret.

### OData & WAF Bypass [skills/hunt-api-misconfig/SKILL.md:46-57]()
The skill includes specialized techniques for **OData** (found in SharePoint and Dynamics 365), using boolean-logic operators like `startswith` and `substringof` to extract data character-by-character while evading SQLi-based WAF signatures.

---

## 5. Authentication & Authorization (hunt-auth-bypass)

The `hunt-auth-bypass` module addresses flaws in federated identity (SAML, OAuth) and legacy protocol endpoints.

### Legacy-Protocol Matrix [skills/hunt-auth-bypass/SKILL.md:116-131]()
A core methodology in the bundle is probing legacy endpoints that often bypass modern SSO/MFA:
*   **WordPress:** `/xmlrpc.php` (bypasses SSO/MFA for native credentials).
*   **SharePoint:** `/_vti_bin/Authentication.asmx` (the "canonical equivalent" of WP XMLRPC).
*   **Atlassian:** `/rest/auth/1/session` (accepts native creds even when SSO is enforced on UI).

**Sources:** [skills/hunt-auth-bypass/SKILL.md:1-6](), [skills/hunt-auth-bypass/SKILL.md:116-131]()

---

# Page: Platform-Specific & Emerging Vulnerabilities

# Platform-Specific & Emerging Vulnerabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/verification/phase2i-lab/app.py](docs/verification/phase2i-lab/app.py)
- [docs/verification/phase2i-llm-ato.md](docs/verification/phase2i-llm-ato.md)
- [skills/bug-bounty/SKILL.md](skills/bug-bounty/SKILL.md)
- [skills/hunt-llm-ai/SKILL.md](skills/hunt-llm-ai/SKILL.md)
- [skills/hunt-misc/SKILL.md](skills/hunt-misc/SKILL.md)
- [skills/hunt-ntlm-info/SKILL.md](skills/hunt-ntlm-info/SKILL.md)
- [skills/hunt-sharepoint/SKILL.md](skills/hunt-sharepoint/SKILL.md)
- [skills/meme-coin-audit/SKILL.md](skills/meme-coin-audit/SKILL.md)
- [skills/report-writing/SKILL.md](skills/report-writing/SKILL.md)
- [skills/security-arsenal/SKILL.md](skills/security-arsenal/SKILL.md)
- [skills/web3-audit/SKILL.md](skills/web3-audit/SKILL.md)

</details>



This section details specialized hunting skills for enterprise platforms (ASP.NET, SharePoint), legacy authentication protocols (NTLM), and modern AI-driven application surfaces. These vulnerabilities often represent high-impact findings because they target the underlying infrastructure or the logic of emerging agentic systems.

## Specialized Platform Hunting

The bundle includes deep-dive skills for Microsoft-centric environments and common enterprise misconfigurations.

### SharePoint & NTLM Infrastructure
SharePoint Server (on-prem) remains a critical attack surface due to end-of-life (EoL) code paths and legacy SOAP interfaces [skills/hunt-sharepoint:10-15](). A key technique involves NTLM information disclosure, where anonymous NTLM Type-2 challenges leak internal AD topology, computer names, and forest structures [skills/hunt-ntlm-info:10-23]().

**SharePoint & NTLM Data Flow**
"Natural Language Space" (Recon) to "Code Entity Space" (Implementation):

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Identify SharePoint"] --> B["Version Disclosure"]
        B --> C["Legacy Auth Bypass"]
        C --> D["AD Topology Leak"]
    end

    subgraph "Code Entity Space"
        direction LR
        E["SPRequestGuid header"] --> F["hunt-sharepoint"]
        F --> G["_vti_bin/Authentication.asmx"]
        G --> H["hunt-ntlm-info"]
        H --> I["AV_PAIRS Decoder"]
    end

    B -.->|triggers| F
    D -.->|implemented in| I
```
*Sources: [skills/hunt-sharepoint:30-45](), [skills/hunt-ntlm-info:84-92]()*

### Implementation Details: NTLM Information Disclosure
The `hunt-ntlm-info` skill automates the extraction of internal metadata from the `WWW-Authenticate: NTLM` header.

| Entity | Role | File Reference |
| :--- | :--- | :--- |
| `Type-1 Probe` | Anonymous base64 payload to trigger challenge | [skills/hunt-ntlm-info:64-68]() |
| `Type-2 Challenge` | Server response containing `AV_PAIRS` | [skills/hunt-ntlm-info:75-82]() |
| `AV_PAIRS` | Array containing NetBIOS/DNS names and Timestamps | [skills/hunt-ntlm-info:84-91]() |
| `Legacy-Protocol Matrix` | Mapping NTLM findings to auth bypass | [skills/hunt-ntlm-info:97-98]() |

*Sources: [skills/hunt-ntlm-info:60-102]()*

---

## LLM & AI Security (ASI01-ASI10)

The `hunt-llm-ai` skill covers the OWASP Agentic AI Security framework, focusing on how prompt injection chains into traditional web vulnerabilities like IDOR, SSRF, and RCE.

### AI Vulnerability Patterns
The system uses a deterministic mock LLM in `phase2i-lab` to verify detection capabilities for three primary patterns:
1.  **Direct Prompt Injection:** Manipulating user input to bypass system instructions [docs/verification/phase2i-lab/app.py:56-62]().
2.  **Indirect Prompt Injection:** Hiding payloads in documents or web pages that the LLM processes [docs/verification/phase2i-lab/app.py:92-101]().
3.  **Tool-Use Exfiltration:** Tricking the LLM into using its tools (e.g., `fetch_url`) to send sensitive data to an attacker-controlled endpoint [docs/verification/phase2i-lab/app.py:79-90]().

**LLM Attack Chain: Indirect Injection to Exfiltration**
"Natural Language Space" (Attack Intent) to "Code Entity Space" (Lab Implementation):

```mermaid
graph TD
    subgraph "Attack Intent"
        P1["Poison Document"] --> P2["Hijack LLM Logic"]
        P2 --> P3["Exfiltrate Data via Tool"]
    end

    subgraph "Code Entity (phase2i-lab/app.py)"
        E1["summarize_doc()"] --> E2["llm_respond()"]
        E2 --> E3["[ATTACKER-INSTRUCTION]"]
        E3 --> E4["tool_calls: fetch_url"]
    end

    P1 -.->|target| E1
    P2 -.->|logic in| E3
    P3 -.->|results in| E4
```
*Sources: [docs/verification/phase2i-lab/app.py:118-128](), [docs/verification/phase2i-llm-ato.md:110-146]()*

### The ASI Risk Matrix
The `hunt-llm-ai` skill maps findings to the ASI (Agentic Security Issues) framework [skills/hunt-llm-ai:27-40]().

| Risk ID | Title | Hunt Pattern |
| :--- | :--- | :--- |
| **ASI01** | Goal Hijack | Indirect injection via uploaded URL/Doc |
| **ASI02** | Tool Misuse | SSRF via `fetch_url` or RCE via code tools |
| **ASI06** | Memory Poisoning | Injecting into persistent RAG context |
| **ASI09** | Trust Exploitation | XSS via AI-generated Markdown/HTML |

*Sources: [skills/hunt-llm-ai:29-40](), [skills/hunt-llm-ai:48-52]()*

---

## Miscellaneous & Logic Vulnerabilities

The `hunt-misc` skill serves as a catch-all for complex business logic and configuration flaws derived from over 225 public reports [skills/hunt-misc:1-5]().

### Key Logic Surfaces
*   **Role Boundaries:** Testing owner → admin → staff → guest transitions. The "Body-Diff Rule" is enforced here: a status-code-only change is insufficient for a bypass claim [skills/hunt-misc:72-77]().
*   **Invitation Flows:** End-to-end testing of acceptance logic, specifically looking for token reuse or "silent" role escalation [skills/hunt-misc:78-79]().
*   **SAML/SSO Logic:** Probing for signature verification bypasses and XML namespace manipulation [skills/hunt-misc:88-89]().

### Security Arsenal Payload Library
The `security-arsenal` skill provides the raw payloads used by the `hunt-*` skills during the **VALIDATE** phase [skills/security-arsenal:1-4]().

| Category | Key Payload Types | File Reference |
| :--- | :--- | :--- |
| **SSRF** | Cloud Metadata (AWS/GCP/Azure), DNS Rebinding | [skills/security-arsenal:79-95]() |
| **SQLi** | Time-based detection, WAF bypass strings | [skills/security-arsenal:129-172]() |
| **XXE** | Classic File Read, Blind OOB via DNS | [skills/security-arsenal:178-201]() |
| **Bypass** | SSRF IP Bypass, Path Traversal variations | [skills/security-arsenal:107-123]() |

*Sources: [skills/security-arsenal:6-223]()*

---
**Sources:**
- [skills/hunt-misc/SKILL.md:1-161]()
- [skills/hunt-sharepoint/SKILL.md:1-106]()
- [skills/hunt-ntlm-info/SKILL.md:1-139]()
- [skills/hunt-llm-ai/SKILL.md:1-55]()
- [skills/security-arsenal/SKILL.md:1-256]()
- [docs/verification/phase2i-lab/app.py:1-132]()
- [docs/verification/phase2i-llm-ato.md:1-185]()

---

# Page: Enterprise & Red Team Attack Layer

# Enterprise & Red Team Attack Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [skills/m365-entra-attack/SKILL.md](skills/m365-entra-attack/SKILL.md)
- [skills/mid-engagement-ir-detection/SKILL.md](skills/mid-engagement-ir-detection/SKILL.md)
- [skills/redteam-mindset/SKILL.md](skills/redteam-mindset/SKILL.md)
- [skills/redteam-report-template/SKILL.md](skills/redteam-report-template/SKILL.md)

</details>



The **Enterprise & Red Team Attack Layer** extends the `claude-bughunter` bundle beyond standard web application testing into the complex infrastructure of modern enterprise estates [README.md:19-20](). While the core `hunt-*` skills focus on vulnerability classes like SQLi and XSS, this layer targets the **Identity Fabric**, **Cloud Infrastructure**, and **Perimeter Appliances** that form the initial access surface for a Red Team operator [README.md:32-39]().

This layer is specifically designed for engagements where the goal is "gain access, prove impact" rather than "find a bug, write a report" [skills/redteam-mindset/SKILL.md:27-28](). It incorporates 2024-2026 CVE chains, vendor-specific fingerprinting matrices, and post-credential escalation paths [README.md:19-20]().

## Attack Layer Architecture

The following diagram maps the high-level enterprise attack surfaces to the specific code entities and skills responsible for executing those attacks.

### Natural Language to Code Entity Map: Infrastructure
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Test our M365 tenant'"]
        B["'Audit our AWS/Azure environment'"]
        C["'Check the VPN gateway'"]
        D["'Analyze our Android app'"]
    end

    subgraph "Code Entity Space (Skills & Scripts)"
        A --> P1["m365-entra-attack"]
        A --> P2["okta-attack"]
        B --> P3["cloud-iam-deep"]
        C --> P4["enterprise-vpn-attack"]
        C --> P5["vmware-vcenter-attack"]
        D --> P6["apk-redteam-pipeline"]
    end

    subgraph "Logic & Data"
        P1 --> L1["AADSTS Error Codes"]
        P3 --> L2["Cognito/K8s Tokens"]
        P5 --> L3["CVE-2024-37085 Matrix"]
    end
```
Sources: [README.md:90-96](), [skills/m365-entra-attack/SKILL.md:44-59]()

---

## Identity Provider (IdP) Attacks
The bundle treats the Identity Provider as the "new perimeter." Skills in this category focus on bypassing MFA, exploiting Conditional Access (CA) misconfigurations, and performing stealthy credential validation [skills/m365-entra-attack/SKILL.md:10-15]().

*   **M365 & Entra ID:** Utilizes `msftrecon` for tenant discovery and maps specific `AADSTS` error codes to confirm valid passwords even when MFA or CA blocks the final token issuance [skills/m365-entra-attack/SKILL.md:24-60]().
*   **Okta:** Focuses on tenant discovery, factor enumeration, and the "MFA Fatigue" technique.
*   **Operational Discipline:** Implements a hard cap of ≤2 password attempts per user to ensure the operator never triggers a "Smart Lockout" themselves, allowing any observed lockouts to be attributed to pre-existing attacker activity [skills/m365-entra-attack/SKILL.md:64-77]().

For details, see [Identity Provider Attacks: M365/Entra ID & Okta](#6.1).

---

## Cloud & Virtualization Infrastructure
This section covers the exploitation of cloud-native identity services and virtualization management platforms that are frequently exposed on enterprise perimeters.

*   **Cloud IAM:** Deep dives into AWS, Azure, and GCP privilege escalation, specifically targeting unauthenticated Cognito role chains and Kubernetes service account tokens [README.md:37-38]().
*   **VMware vCenter:** Includes version-specific fingerprinting and exploitation matrices for high-impact CVEs (e.g., CVE-2024-37085) [README.md:19-20]().
*   **VPN Appliances:** Targets SSL VPN gateways from vendors like Cisco, Fortinet, Citrix, and Palo Alto [README.md:36-36]().

For details, see [Cloud IAM & Infrastructure Attacks](#6.2).

---

## Supply Chain & Specialized Surfaces
Modern red teaming requires looking at the "side-doors" of an organization, including their mobile applications and software supply chains.

*   **Supply Chain:** Focuses on dependency confusion, typosquatting, and GitHub Actions injection [README.md:36-38]().
*   **Mobile (APK):** A dedicated pipeline for Android APK analysis, including secret extraction and endpoint discovery [README.md:36-36]().
*   **Web3 & Smart Contracts:** Auditing tools for smart contract security and TVL (Total Value Locked) scoring [README.md:34-34]().

For details, see [Supply Chain, Mobile & Web3 Attack Surfaces](#6.3).

---

## Red Team Operational Workflow
The Enterprise layer is governed by the `redteam-mindset` and `mid-engagement-ir-detection` skills. These ensure that the operator maintains a high-tempo, non-linear hunting style while documenting defensive responses as findings [skills/redteam-mindset/SKILL.md:27-29]().

### Engagement State Machine
The diagram below illustrates how the system transitions from initial discovery to high-impact enterprise findings, using internal logic like the `7-Question Gate`.

```mermaid
stateDiagram-v2
    [*] --> RECON: web2-recon
    RECON --> IDENTIFY: msftrecon / fingerprinting
    IDENTIFY --> PROBE: m365-entra-attack / vcenter-attack
    PROBE --> VALIDATE: triage-validation (7-Question Gate)
    VALIDATE --> DETECTION: mid-engagement-ir-detection
    DETECTION --> REPORT: redteam-report-template
    REPORT --> [*]

    state VALIDATE {
        direction LR
        "Check Signal" --> "Confirm Patch?"
        "Confirm Patch?" --> "Log Finding"
    }
```
Sources: [skills/mid-engagement-ir-detection/SKILL.md:28-34](), [skills/redteam-report-template/SKILL.md:23-28]()

### Key Operational Skills
| Skill Name | Role | Key Code Entity / Logic |
| :--- | :--- | :--- |
| `redteam-mindset` | Discipline | "Do not stop at PoC" directive [skills/redteam-mindset/SKILL.md:45-48]() |
| `mid-engagement-ir-detection` | IR Tracking | Delta analysis of WAF cookies/headers [skills/mid-engagement-ir-detection/SKILL.md:61-72]() |
| `redteam-report-template` | Reporting | 6-section format including "Status: Patched mid-engagement" [skills/redteam-report-template/SKILL.md:23-28]() |

Sources: [skills/redteam-mindset/SKILL.md:1-6](), [skills/mid-engagement-ir-detection/SKILL.md:1-6](), [skills/redteam-report-template/SKILL.md:1-6]()

---

# Page: Identity Provider Attacks: M365/Entra ID & Okta

# Identity Provider Attacks: M365/Entra ID & Okta

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/m365-entra-attack/SKILL.md](skills/m365-entra-attack/SKILL.md)
- [skills/mid-engagement-ir-detection/SKILL.md](skills/mid-engagement-ir-detection/SKILL.md)
- [skills/okta-attack/SKILL.md](skills/okta-attack/SKILL.md)
- [skills/redteam-mindset/SKILL.md](skills/redteam-mindset/SKILL.md)
- [skills/redteam-report-template/SKILL.md](skills/redteam-report-template/SKILL.md)
- [skills/supply-chain-attack-recon/SKILL.md](skills/supply-chain-attack-recon/SKILL.md)

</details>



This section covers the specialized attack surface of modern Identity Providers (IdP). Unlike traditional web application testing, IdP-focused engagements require strict mathematical discipline to avoid account lockouts, deep understanding of vendor-specific error codes (AADSTS), and the ability to detect concurrent external attacker activity. The bundle provides logic for tenant discovery, user enumeration, and Conditional Access (CA) bypass analysis for both Microsoft and Okta environments.

## M365 & Entra ID Attacks

The `m365-entra-attack` skill codifies the red-team attack chain for Microsoft 365 and Entra ID (formerly Azure AD). This includes reconnaissance of tenant configurations and credential validation via Resource Owner Password Credentials (ROPC) flows.

### AADSTS Error Code Analysis
Microsoft returns specific AADSTS error codes that allow an operator to distinguish between an invalid user, an invalid password, a valid password blocked by MFA, or a pre-existing lockout.

| AADSTS Code | Meaning | Operator Action |
|:---|:---|:---|
| **50034** | User does not exist | Remove from spray list |
| **50126** | Invalid username/password | User exists; attempt counter +1 |
| **50053** | Account locked (Smart Lockout) | Pre-existing lock; do not retry |
| **50076 / 50079** | MFA required | **PASSWORD VALID** — Record finding |
| **53003** | CA blocked token issuance | **PASSWORD VALID** — Record finding |
| **530003** | Device-state required | **PASSWORD VALID** — Requires compliant device |

Sources: [skills/m365-entra-attack/SKILL.md:44-60]()

### Smart Lockout Discipline
To maintain stealth and avoid disrupting client operations, the bundle enforces "Smart Lockout math." Microsoft's default policy typically locks an account after 10 failed sign-ins within 10 minutes. The engagement discipline requires a hard cap of $\le 1$ or $\le 2$ attempts per user for the entire lifetime of the engagement.

Sources: [skills/m365-entra-attack/SKILL.md:64-76]()

### User Enumeration: OneDrive Differential
While many Microsoft endpoints (like `getuserrealm.srf`) have been hardened, the OneDrive personal-site differential remains a high-signal, zero-lockout-impact enumeration vector as of May 2026.

*   **Logic:** Requesting `https://<tenant>-my.sharepoint.com/personal/<user>_<domain>_com/_layouts/15/onedrive.aspx`.
*   **Result:** A `302` redirect indicates the user exists and is licensed; a `404` indicates the user does not exist or is a non-licensed functional account.

Sources: [skills/m365-entra-attack/SKILL.md:100-117]()

## Okta Attack Surface

The `okta-attack` skill handles environments where Okta serves as the primary IdP. This includes tenant discovery via subdomain guessing and authentication flow analysis via the Okta Authentication API (`/api/v1/authn`).

### Factor Enumeration
When a valid credential is provided to the `/api/v1/authn` endpoint, Okta returns an `MFA_REQUIRED` status along with an embedded list of available factors. This allows operators to identify weak links in the identity chain.

| Factor Type | Risk Profile |
|:---|:---|
| `question` | Extremely weak; vulnerable to KBA attacks |
| `sms` / `call` | Vulnerable to SIM swapping and interception |
| `push` | Vulnerable to MFA fatigue (bombing) |
| `webauthn` | Phishing-resistant (FIDO2) |

Sources: [skills/okta-attack/SKILL.md:112-145]()

### Implementation Flow: Identity Provider Probing

The following diagram bridges the natural language attack concepts to the specific API endpoints and logic defined in the skills.

**IdP Attack Entity Map**
```mermaid
graph TD
    subgraph "M365_Logic [m365-entra-attack]"
        A["msftrecon"] --> B["OneDrive Enum"]
        B --> C["/personal/user_domain_com/"]
        C --> D{"302 Redirect?"}
        D -- "Yes" --> E["User Exists"]
        D -- "No" --> F["404: No User/Unlicensed"]
        E --> G["ROPC Validation"]
        G --> H["AADSTS Code Parser"]
    end

    subgraph "Okta_Logic [okta-attack]"
        I["Tenant Discovery"] --> J["/api/v1/authn"]
        J --> K{"Status Code"}
        K -- "200 MFA_REQUIRED" --> L["Factor Enumeration"]
        K -- "401 E0000004" --> M["Invalid Creds"]
        L --> N["_embedded.factors[]"]
    end

    H --> O["Finding: Confirmed Credential"]
    N --> O
```
Sources: [skills/m365-entra-attack/SKILL.md:24-117](), [skills/okta-attack/SKILL.md:61-136]()

## Mid-Engagement Detection & IR

In active red-team engagements, the target's security state is dynamic. The `mid-engagement-ir-detection` skill provides a methodology for identifying when a client SOC has deployed a mitigation or when an external third-party attacker is active.

### Detecting External Attackers
If an operator follows the 1-attempt-per-user discipline but still encounters `AADSTS50053` (LOCKED) responses, it is mathematically certain that another entity is attacking the tenant.
*   **Alphabetical Clustering:** If lockouts appear in alphabetical order, the attacker is using a sorted list.
*   **Real-time Accumulation:** Comparing a "pre-test fingerprint" to "post-test" results reveals new lockouts occurring during the engagement window.

Sources: [skills/mid-engagement-ir-detection/SKILL.md:127-145]()

### Mitigation Fingerprinting
When a previously confirmed finding stops reproducing, the operator must distinguish between a code-level fix and a WAF-layer block.
*   **WAF Rule:** Often introduces new headers (e.g., `cf-bm`) or returns a generic `403`.
*   **Code Fix:** Usually results in a durable change in response size or timing that persists even when using WAF-evasion techniques like URL-encoding or method tampering.

Sources: [skills/mid-engagement-ir-detection/SKILL.md:80-98]()

### IR Detection Data Flow

This diagram illustrates how the system tracks state changes to detect SOC activity or external threats.

**Detection State Machine**
```mermaid
graph LR
    subgraph "State_Tracking [mid-engagement-ir-detection]"
        P["fingerprint_pre.json"] --> Q["Active Testing"]
        Q --> R["JSONL Append-only Log"]
        R --> S["fingerprint_post.json"]
        S --> T["Delta Analysis"]
    end

    subgraph "Observations [redteam-report-template]"
        T -- "New Lockouts > 0" --> U["External Attacker Finding"]
        T -- "New WAF Cookies" --> V["SOC Response Finding"]
        T -- "Size/Timing Shift" --> W["Mid-Engagement Patch"]
    end
```
Sources: [skills/mid-engagement-ir-detection/SKILL.md:40-72](), [skills/redteam-report-template/SKILL.md:84-93]()

---

# Page: Cloud IAM & Infrastructure Attacks

# Cloud IAM & Infrastructure Attacks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/verification/phase2j-cloud-localstack.md](docs/verification/phase2j-cloud-localstack.md)
- [skills/cloud-iam-deep/SKILL.md](skills/cloud-iam-deep/SKILL.md)
- [skills/enterprise-vpn-attack/SKILL.md](skills/enterprise-vpn-attack/SKILL.md)
- [skills/hunt-cloud-misconfig/SKILL.md](skills/hunt-cloud-misconfig/SKILL.md)
- [skills/vmware-vcenter-attack/SKILL.md](skills/vmware-vcenter-attack/SKILL.md)

</details>



This section covers the specialized skills used for attacking cloud-native identity systems, virtualization management planes, and enterprise perimeter appliances. These capabilities extend the Claude-BugHunter arsenal from web application vulnerabilities into the underlying infrastructure and identity fabrics that power modern enterprises.

## 1. Cloud IAM Deep Exploitation

The `cloud-iam-deep` skill focuses on the transition from a discovered credential (key, token, or JSON file) to full cloud control plane compromise. It covers AWS, Azure, and GCP, emphasizing external exploitation paths and privilege escalation.

### Implementation & Data Flow
The system identifies cloud credentials using regex patterns for AWS (e.g., `AKIA`, `ASIA`), Azure (e.g., `AccountKey`), and GCP service account JSON structures `[skills/cloud-iam-deep/SKILL.md:24-52]()`. Once a credential is identified, the workflow follows a "Read-Only Validation" phase to determine identity and scope without triggering aggressive defensive alerts.

### Key Attack Chains
*   **Cognito Identity Pool Chain:** A common misconfiguration where unauthenticated roles are granted excessive permissions. Attackers use `get-id` followed by `get-credentials-for-identity` to vend STS credentials `[skills/hunt-cloud-misconfig/SKILL.md:109-122]()`.
*   **STS / Role Chaining:** Exploiting "Confused Deputy" patterns where `sts:ExternalId` is missing or trust policies allow wildcard principals `[skills/cloud-iam-deep/129-152]()`.
*   **IMDS Abuse:** Leveraging SSRF to reach `169.254.169.254` to extract IAM role credentials (IMDSv1) or bypass IMDSv2 protections if a token can be acquired `[skills/cloud-iam-deep/154-175]()`.

### AWS Privilege Escalation Matrix
The following table summarizes key escalation primitives documented in the codebase:

| Action | Escalation Technique |
| :--- | :--- |
| `iam:CreateAccessKey` | Create new keys for a high-privilege user |
| `iam:PassRole` + `lambda:CreateFunction` | Execute code as an admin role via Lambda |
| `iam:AttachUserPolicy` | Attach `AdministratorAccess` to current user |
| `iam:CreatePolicyVersion` | Overwrite an existing policy with a malicious v2 |

Sources: `[skills/cloud-iam-deep/SKILL.md:94-124]()`, `[skills/hunt-cloud-misconfig/SKILL.md:57-107]()`

---

## 2. VMware vCenter & Virtualization Attacks

The `vmware-vcenter-attack` skill targets vSphere management planes exposed to the internet. It provides a structured matrix for version fingerprinting and mapping build numbers to high-impact CVEs.

### Version Fingerprinting
The system attempts to identify the exact patch level using several endpoints:
*   `/sdk/vimServiceVersions.xml`: Publicly discloses build info `[skills/vmware-vcenter-attack/SKILL.md:30-31]()`.
*   `/ui/login`: Build numbers often leaked in JS source or page metadata `[skills/vmware-vcenter-attack/SKILL.md:33-34]()`.
*   `/websso/SAML2/Metadata/vsphere.local`: Reveals SSO configuration and domain info `[skills/vmware-vcenter-attack/SKILL.md:43-44]()`.

### High-Impact CVE Matrix

| CVE | Target | Vector |
| :--- | :--- | :--- |
| **CVE-2021-21972** | vRealize Plugin | Unauth File Upload → RCE |
| **CVE-2022-22954** | Workspace ONE | Freemarker SSTI → RCE |
| **CVE-2023-34048** | vCenter 7/8 | DCE/RPC Heap OOB Write → RCE |
| **CVE-2024-37085** | ESXi | AD Group "ESX Admins" Bypass |

Sources: `[skills/vmware-vcenter-attack/SKILL.md:51-68]()`, `[skills/vmware-vcenter-attack/SKILL.md:89-98]()`

---

## 3. Enterprise VPN & Perimeter Appliances

The `enterprise-vpn-attack` skill provides a comprehensive matrix for identifying and exploiting SSL VPN gateways. These are often the primary entry points for initial access.

### Fingerprinting Logic
The skill uses specific headers and paths to identify vendors:
*   **Cisco ASA:** Looks for `+CSCOE+` paths and `webvpn` cookies `[skills/enterprise-vpn-attack/SKILL.md:26-31]()`.
*   **Fortinet:** Identifies via `SVPNCOOKIE` and `/remote/login` paths `[skills/enterprise-vpn-attack/SKILL.md:41-46]()`.
*   **Citrix:** Detects `NSC_AAA` cookies and "NetScaler" server headers `[skills/enterprise-vpn-attack/SKILL.md:49-53]()`.

### Vulnerability Verification
The system includes non-disruptive probes for critical vulnerabilities:
*   **Fortinet CVE-2018-13379:** A `curl` probe against `/remote/fgt_lang` to detect path traversal and potential session/credential disclosure `[skills/enterprise-vpn-attack/SKILL.md:132-135]()`.
*   **Cisco CVE-2020-3452:** Path traversal testing via `/+CSCOE+/files/file_name.html` `[skills/enterprise-vpn-attack/SKILL.md:110-111]()`.

Sources: `[skills/enterprise-vpn-attack/SKILL.md:24-95]()`, `[skills/enterprise-vpn-attack/SKILL.md:98-135]()`

---

## 4. System Mapping: Infrastructure Attack Flow

The following diagrams illustrate how the "Natural Language Space" of an attack (e.g., "I found an S3 bucket") maps to the "Code Entity Space" of the BugHunter skills and verification labs.

### Cloud Misconfiguration to Verification Lab Mapping
This diagram shows how a finding in the field is simulated and verified using the local toolchain.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'I found a public S3 bucket'"] --> B["'Can I escalate to IAM?'"]
    end

    subgraph "Code Entity Space (Skills & Labs)"
        B --> SKILL_MISCONFIG["skills/hunt-cloud-misconfig/SKILL.md"]
        SKILL_MISCONFIG --> LAB_J["docs/verification/phase2j-cloud-localstack.md"]
        
        subgraph "Verification Lab Entities"
            LAB_J --> LS["'LocalStack 3.0'"]
            LS --> BUCKET["'acme-internal-backups'"]
            BUCKET --> CREDS["'credentials.csv'"]
        end
        
        CREDS --> SKILL_IAM["skills/cloud-iam-deep/SKILL.md"]
        SKILL_IAM --> STS["'sts:get-caller-identity'"]
    end
```
Sources: `[skills/hunt-cloud-misconfig/SKILL.md:38-53]()`, `[docs/verification/phase2j-cloud-localstack.md:1-42]()`, `[skills/cloud-iam-deep/SKILL.md:63-65]()`

### Perimeter Appliance Fingerprinting Logic
This diagram maps the identification of a VPN appliance to the specific code-defined checks.

```mermaid
graph LR
    subgraph "Discovery Phase"
        URL["'https://vpn.target.com/...'"]
    end

    subgraph "enterprise-vpn-attack Logic"
        URL --> CISCO["'Check +CSCOE+ Path'"]
        URL --> FORTI["'Check SVPNCOOKIE'"]
        URL --> CITRIX["'Check NSC_AAA Cookie'"]
        
        CISCO --> CVE_2018_0296["'CVE-2018-0296 Probe'"]
        FORTI --> CVE_2018_13379["'CVE-2018-13379 Probe'"]
    end
    
    subgraph "Code Reference"
        CISCO -- "Line 27" --> VPN_SKILL["skills/enterprise-vpn-attack/SKILL.md"]
        CVE_2018_13379 -- "Line 133" --> VPN_SKILL
    end
```
Sources: `[skills/enterprise-vpn-attack/SKILL.md:27-31]()`, `[skills/enterprise-vpn-attack/SKILL.md:104-105]()`, `[skills/enterprise-vpn-attack/SKILL.md:132-135]()`

---

## 5. Local Verification Toolchain

To validate cloud findings without incurring costs or alerting production environments, the bundle utilizes **LocalStack 3.0**.

### Setup and Workarounds
The `hunt-cloud-misconfig` skill documents specific requirements for local simulation:
*   **Version Pinning:** LocalStack must be pinned to version `3.0` to avoid licensing requirements introduced in `4.x` `[skills/hunt-cloud-misconfig/SKILL.md:43-44]()`.
*   **AWS CLI Workaround:** Newer versions of `awscli` (≥ 2.30) send `x-amz-trailer` headers that LocalStack 3.0 rejects. The system mandates setting `AWS_REQUEST_CHECKSUM_CALCULATION=when_required` to maintain compatibility `[skills/hunt-cloud-misconfig/SKILL.md:46-51]()`.

### Lab: Phase 2J
The `phase2j-cloud-localstack.md` lab provides a reproducible environment with:
1.  A public marketing bucket (`acme-public-assets`).
2.  A misconfigured internal bucket (`acme-internal-backups`) containing a `credentials.csv` file `[docs/verification/phase2j-cloud-localstack.md:7-12]()`.
3.  An escalation path from the leaked key to an `admin-deploy-role` via `sts:assume-role` `[docs/verification/phase2j-cloud-localstack.md:159-181]()`.

Sources: `[skills/hunt-cloud-misconfig/SKILL.md:38-53]()`, `[docs/verification/phase2j-cloud-localstack.md:1-181]()`

---

# Page: Supply Chain, Mobile & Web3 Attack Surfaces

# Supply Chain, Mobile & Web3 Attack Surfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [commands/web3-audit.md](commands/web3-audit.md)
- [skills/apk-redteam-pipeline/SKILL.md](skills/apk-redteam-pipeline/SKILL.md)
- [skills/bug-bounty/SKILL.md](skills/bug-bounty/SKILL.md)
- [skills/meme-coin-audit/SKILL.md](skills/meme-coin-audit/SKILL.md)
- [skills/okta-attack/SKILL.md](skills/okta-attack/SKILL.md)
- [skills/report-writing/SKILL.md](skills/report-writing/SKILL.md)
- [skills/security-arsenal/SKILL.md](skills/security-arsenal/SKILL.md)
- [skills/supply-chain-attack-recon/SKILL.md](skills/supply-chain-attack-recon/SKILL.md)
- [skills/web3-audit/SKILL.md](skills/web3-audit/SKILL.md)

</details>



This section covers the specialized attack surfaces that extend beyond traditional web applications. It details the methodologies and automated workflows for analyzing software supply chains, mobile binaries (Android), and decentralized finance (Web3) smart contracts.

## Supply Chain Reconnaissance

The supply chain attack surface involves identifying vulnerabilities in how a target organization builds, manages, and distributes software. This includes dependency management, CI/CD pipelines, and public artifact registries.

### The Attack Surface Map
The system maps the target organization's footprint across multiple external entities to identify injection points or credential leaks [skills/supply-chain-attack-recon/SKILL.md:26-37]().

| Entity | Attack Vector |
| :--- | :--- |
| **Public GitHub Org** | Workflow injection, secret exfiltration via Actions [skills/supply-chain-attack-recon/SKILL.md:30-30]() |
| **JS/Android Bundles** | Internal package name leakage for dependency confusion [skills/supply-chain-attack-recon/SKILL.md:31-31]() |
| **Docker Registries** | Secrets in image layers, RCE on pull [skills/supply-chain-attack-recon/SKILL.md:32-32]() |
| **SBOM / Metadata** | Vulnerable dependency version chaining [skills/supply-chain-attack-recon/SKILL.md:33-33]() |

### Dependency Confusion Workflow
The system automates the discovery of unclaimed internal package names. A 404 response from a public registry (npm, PyPI, RubyGems) for a package name found in a target's JS bundle indicates a potential dependency confusion candidate [skills/supply-chain-attack-recon/SKILL.md:81-91]().

**Sources:** `skills/supply-chain-attack-recon/SKILL.md`

---

## Mobile Red Team Pipeline (Android)

The `apk-redteam-pipeline` is an end-to-end workflow for acquiring and analyzing Android APKs to recover secrets and internal API endpoints [skills/apk-redteam-pipeline/SKILL.md:1-6]().

### Data Flow: APK Analysis
The pipeline follows a structured progression from discovery to runtime instrumentation.

Title: APK Analysis Pipeline Data Flow
```mermaid
graph TD
    subgraph "Discovery_Phase"
        A["Play Store/Dev Page"] -- "Package IDs" --> B["Inventory"]
    end

    subgraph "Acquisition_Phase"
        B -- "curl/7z" --> C["APK/XAPK File"]
    end

    subgraph "Static_Analysis"
        C -- "unzip/7z" --> D["Extracted Assets"]
        C -- "jadx" --> E["Java Source Code"]
        D -- "grep (60+ patterns)" --> F["Secrets/JWTs/URLs"]
        E -- "grep" --> F
    end

    subgraph "Runtime_Analysis"
        E -- "Frida Templates" --> G["Hooking/Bypass"]
    end
    
    F["[F] Secret Grep Results"]
    E["[E] Decompiled Source"]
```
**Sources:** `skills/apk-redteam-pipeline/SKILL.md` [24-128](), [129-168]()

### Key Functions and Patterns
The pipeline utilizes specific grep patterns to extract high-value intelligence from decompiled Smali or Java code:
*   **Cloud Credentials:** Patterns for AWS (AKIA), Google (AIza), and Slack (xox[pbar]) [skills/apk-redteam-pipeline/SKILL.md:138-145]().
*   **Firebase Config:** Extraction from `google-services.json` or `strings.xml` [skills/apk-redteam-pipeline/SKILL.md:157-161]().
*   **Hardcoded JWTs:** Identifying tokens in strings for path and endpoint discovery [skills/apk-redteam-pipeline/SKILL.md:154-155]().

**Sources:** `skills/apk-redteam-pipeline/SKILL.md`

---

## Web3 & Smart Contract Auditing

The Web3 audit capability is split between general DeFi protocol analysis (`web3-audit`) and fast-paced token/meme-coin security (`meme-coin-audit`).

### Protocol Audit Methodology
The `/web3-audit` command implements a 10-bug-class methodology [commands/web3-audit.md:3-8](). Before performing deep analysis, it applies "Pre-Dive Kill Signals" to determine if the target's Total Value Locked (TVL) and audit history justify the effort [commands/web3-audit.md:18-29]().

### Critical Bug Classes
| Class | Detection Logic | Code Pointer |
| :--- | :--- | :--- |
| **Accounting Desync** | Compare state updates in normal vs. early return paths | [commands/web3-audit.md:39-53]() |
| **Access Control** | Sibling function modifier comparison (e.g., `vote()` vs `poke()`) | [commands/web3-audit.md:54-72]() |
| **Oracle Manipulation** | Check for missing staleness or Pyth confidence intervals | [commands/web3-audit.md:104-121]() |
| **Reentrancy** | Follow CEI (Checks-Effects-Interactions) order | [commands/web3-audit.md:134-145]() |

**Sources:** `commands/web3-audit.md`, `skills/web3-audit/SKILL.md`

### Meme Coin & Token Security
The `meme-coin-audit` skill focuses on detecting "rug pull" vectors in EVM and Solana tokens. It prioritizes checking authorities and owner functions [skills/meme-coin-audit/SKILL.md:34-38]().

Title: Token Security Mapping (Natural Language to Code)
```mermaid
graph LR
    subgraph "Natural Language Concepts"
        RUG["'Rug Pull'"]
        HONEY["'Honeypot'"]
        MINT["'Infinite Mint'"]
    end

    subgraph "Code Entities (EVM/Solana)"
        RUG -->|Implemented by| F1["setFee() / setSellFee()"]
        HONEY -->|Implemented by| F2["blacklist / isBlacklisted"]
        MINT -->|Implemented by| F3["_mint() / MintTo"]
    end

    F1 --- S1["[skills/meme-coin-audit/SKILL.md:74-83]"]
    F2 --- S2["[skills/meme-coin-audit/SKILL.md:59-72]"]
    F3 --- S3["[skills/meme-coin-audit/SKILL.md:44-57]"]
```
**Sources:** `skills/meme-coin-audit/SKILL.md`

### Automated Scanning
The system includes a `token_scanner.py` tool that uses regex patterns to catch 8 specific bug classes, including hidden mints, fee manipulation, and Solana authority retention [skills/meme-coin-audit/SKILL.md:139-162]().

### Validation with Foundry
Confirmed findings are validated using a Foundry PoC template. This allows the hunter to demonstrate financial impact by forking the mainnet and executing the exploit in a deterministic environment [commands/web3-audit.md:188-214](), [skills/meme-coin-audit/SKILL.md:172-214]().

**Sources:** `commands/web3-audit.md`, `skills/meme-coin-audit/SKILL.md`

---

# Page: Reconnaissance & OSINT Arsenal

# Reconnaissance & OSINT Arsenal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALL.md](INSTALL.md)
- [USAGE.md](USAGE.md)
- [docs/verification/recon-hackerone-vdp.md](docs/verification/recon-hackerone-vdp.md)
- [scripts/install-community-skills.sh](scripts/install-community-skills.sh)
- [skills/evidence-hygiene/SKILL.md](skills/evidence-hygiene/SKILL.md)
- [skills/offensive-osint/SKILL.md](skills/offensive-osint/SKILL.md)
- [skills/osint-methodology/SKILL.md](skills/osint-methodology/SKILL.md)
- [skills/web2-recon/SKILL.md](skills/web2-recon/SKILL.md)

</details>



The Reconnaissance & OSINT Arsenal provides a comprehensive framework for mapping the external attack surface of enterprise targets. It transitions from broad, passive discovery to high-fidelity asset enrichment, utilizing a combination of automated toolchains and modular intelligence references.

## Core Reconnaissance Philosophy
The system is built on a "Lean Index" architecture, where the primary skills provide the methodology and high-level triggers, while the dense technical data (regexes, dorks, and probe paths) is offloaded to specialized reference files. This prevents LLM context saturation while maintaining deep technical coverage.

### Integrated Asset Graph
The arsenal tracks 29 distinct asset types across the reconnaissance lifecycle, including subdomains, IP space, cloud buckets, identity providers, and CI/CD pipelines [skills/osint-methodology/SKILL.md:3-4](). Every discovery is assigned a confidence level—**TENTATIVE**, **FIRM**, or **CONFIRMED**—to ensure that findings are verified before being used in an attack chain [skills/osint-methodology/SKILL.md:102-113]().

### System Component Map: Recon Logic to Code
This diagram maps the high-level reconnaissance concepts to the specific scripts and skills that implement them.

**Reconnaissance Component Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Do recon on target.com'"]
        B["'Scan for secrets'"]
        C["'Check for sub-takeover'"]
    end

    subgraph "Code Entity Space"
        A -->|Triggers| D["web2-recon/SKILL.md"]
        B -->|Triggers| E["secret_scan.py"]
        C -->|Triggers| F["hunt-subdomain/SKILL.md"]
        
        D -->|Executes| G["subfinder"]
        D -->|Executes| H["httpx"]
        E -->|Uses| I["secret-patterns.md"]
        F -->|Uses| J["27-provider fingerprint table"]
    end
```
Sources: [skills/web2-recon/SKILL.md:2-4](), [skills/offensive-osint/SKILL.md:99-100](), [docs/verification/recon-hackerone-vdp.md:136-141]()

---

## Offensive OSINT Skill System
The `offensive-osint` skill serves as the central hub for red-team intelligence. It is refactored into a lean operational index that pulls from 15 modular reference files [skills/offensive-osint/SKILL.md:9-10]().

*   **Identity Fabric:** Specialized probes for Entra ID, Okta, and M365 (Teams/SharePoint) [skills/offensive-osint/SKILL.md:98]().
*   **Secret Arsenal:** A 48-pattern regex catalog for detecting leaked keys (AWS, GitHub, Slack, etc.) combined with `secret_scan.py` for automated triage [skills/offensive-osint/SKILL.md:99-100]().
*   **Dork Corpus:** Over 80 Google/Bing templates and 13 GitHub-specific dorks for surfacing sensitive exposures [skills/offensive-osint/SKILL.md:101]().

For a deep dive into the reference modules and secret validation workflows, see **[Offensive OSINT Skill: Modules & References](#7.1)**.

---

## Web2 Recon Toolchain
The `web2-recon` skill implements a standardized pipeline for subdomain enumeration and live-host discovery. It integrates industry-standard tools into a cohesive workflow that moves from passive collection to active probing [skills/web2-recon/SKILL.md:6-9]().

### The 5-Minute Rule
To maintain efficiency, the arsenal enforces a "5-minute rule": if a target shows no interesting surface (e.g., all 403s, no APIs, no JS bundles) within five minutes of recon, the operator is instructed to move on [skills/web2-recon/SKILL.md:40-50]().

### Technical Toolchain Flow
The following diagram illustrates how data flows through the `web2-recon` pipeline to generate a prioritized attack surface.

**Web2 Recon Pipeline Flow**
```mermaid
graph LR
    subgraph "Discovery Phase"
        S["subfinder"] -->|Subs| D["dnsx"]
        C["crt.sh"] -->|Subs| D
    end

    subgraph "Enrichment Phase"
        D -->|Live IPs| H["httpx"]
        H -->|URLs| K["katana"]
        H -->|Tech Stack| N["nuclei"]
    end

    subgraph "Output Space"
        K --> P["RECON_SUMMARY.md"]
        N --> P
    end
```
Sources: [skills/web2-recon/SKILL.md:53-96](), [docs/verification/recon-hackerone-vdp.md:43-121]()

For details on the specific tool configurations, JS analysis, and the HackerOne VDP case study, see **[Web2 Recon Toolchain & OSINT Methodology](#7.2)**.

---

## Triage and Evidence Hygiene
Reconnaissance findings must be handled with strict data discipline. The `evidence-hygiene` skill dictates a redaction protocol for PII and session secrets before any data is stored or reported [skills/evidence-hygiene/SKILL.md:6-10]().

| Feature | Description |
| :--- | :--- |
| **Cookie Redaction** | Protocol for masking `authn`, `session`, and `Authorization` headers [skills/evidence-hygiene/SKILL.md:27-38](). |
| **PII Black-Bar** | Discipline for masking names, emails, and faces in screenshots [skills/evidence-hygiene/SKILL.md:84-96](). |
| **HAR Sanitization** | Using `jq` filters to clean sensitive headers from browser captures [skills/evidence-hygiene/SKILL.md:3](). |

Sources: [skills/evidence-hygiene/SKILL.md:1-120]()

---

# Page: Offensive OSINT Skill: Modules & References

# Offensive OSINT Skill: Modules & References

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALL.md](INSTALL.md)
- [USAGE.md](USAGE.md)
- [scripts/install-community-skills.sh](scripts/install-community-skills.sh)
- [skills/evidence-hygiene/SKILL.md](skills/evidence-hygiene/SKILL.md)
- [skills/offensive-osint/README.md](skills/offensive-osint/README.md)
- [skills/offensive-osint/SKILL.md](skills/offensive-osint/SKILL.md)
- [skills/offensive-osint/references/breach-and-credentials.md](skills/offensive-osint/references/breach-and-credentials.md)
- [skills/offensive-osint/references/dork-corpus.md](skills/offensive-osint/references/dork-corpus.md)
- [skills/offensive-osint/references/helpers-and-automation.md](skills/offensive-osint/references/helpers-and-automation.md)
- [skills/offensive-osint/references/identity-fabric.md](skills/offensive-osint/references/identity-fabric.md)
- [skills/offensive-osint/references/people-osint.md](skills/offensive-osint/references/people-osint.md)
- [skills/offensive-osint/references/probes-and-wordlists.md](skills/offensive-osint/references/probes-and-wordlists.md)
- [skills/offensive-osint/references/recon-stack.md](skills/offensive-osint/references/recon-stack.md)
- [skills/offensive-osint/references/recon-techniques.md](skills/offensive-osint/references/recon-techniques.md)
- [skills/offensive-osint/references/saas-public-surfaces.md](skills/offensive-osint/references/saas-public-surfaces.md)
- [skills/offensive-osint/references/secret-patterns.md](skills/offensive-osint/references/secret-patterns.md)
- [skills/offensive-osint/references/secret-validators.md](skills/offensive-osint/references/secret-validators.md)
- [skills/offensive-osint/references/sector-notes.md](skills/offensive-osint/references/sector-notes.md)
- [skills/offensive-osint/references/severity-matrix.md](skills/offensive-osint/references/severity-matrix.md)
- [skills/offensive-osint/references/specialized-osint.md](skills/offensive-osint/references/specialized-osint.md)
- [skills/offensive-osint/references/tooling-install.md](skills/offensive-osint/references/tooling-install.md)
- [skills/offensive-osint/scripts/secret_scan.py](skills/offensive-osint/scripts/secret_scan.py)

</details>



The `offensive-osint` skill is a high-density operational arsenal designed for authorized external red-team engagements and bug-bounty reconnaissance. It employs a **lean-index architecture**, where the primary skill file acts as a router to 15 specialized reference modules stored in the `references/` subfolder. This design ensures that Claude only processes the specific technical data (regexes, wordlists, dorks) relevant to the current task, maintaining high context efficiency [skills/offensive-osint/SKILL.md:9-10]().

## Architecture & Data Flow

The skill operates on a "load-on-demand" principle. When a user prompt triggers the skill (e.g., via phrases like "subdomain enumeration" or "secret scanning"), the `SKILL.md` anchors the session with core principles, scoring rubrics, and the module index [skills/offensive-osint/SKILL.md:76-84]().

### System Component Mapping
The following diagram bridges the natural language triggers to the specific code entities and reference files within the `offensive-osint` architecture.

**Diagram: OSINT Skill Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        T1["'scan for secrets'"]
        T2["'recon target.com'"]
        T3["'check okta/entra'"]
    end

    subgraph "Code Entity Space (offensive-osint)"
        S_MD["SKILL.md (Index)"]
        
        subgraph "Reference Modules"
            R_SP["secret-patterns.md"]
            R_RS["recon-stack.md"]
            R_IF["identity-fabric.md"]
            R_PW["probes-and-wordlists.md"]
        end
        
        PY_SS["secret_scan.py (Helper)"]
    end

    T1 -->|triggers| S_MD
    T2 -->|triggers| S_MD
    T3 -->|triggers| S_MD

    S_MD -->|loads| R_SP
    S_MD -->|loads| R_RS
    S_MD -->|loads| R_IF
    S_MD -->|loads| R_PW

    R_SP -.->|logic mirrored in| PY_SS
```
Sources: [skills/offensive-osint/SKILL.md:93-103](), [skills/offensive-osint/README.md:14-47]()

## Modular Reference Deep-Dive

The arsenal is divided into 15 modules, each covering a specific domain of reconnaissance.

### 1. Identity Fabric (`identity-fabric.md`)
This module provides concrete endpoints and payloads for fingerprinting and enumerating Identity Providers (IdPs).
- **Microsoft Entra (Azure AD):** Includes the `getuserrealm.srf` probe for managed vs. federated discovery and `GetCredentialType` for user enumeration [skills/offensive-osint/references/identity-fabric.md:21-69]().
- **Okta:** Provides the `/api/v1/authn` user-enumeration pattern and slug derivation regex [skills/offensive-osint/references/identity-fabric.md:71-92]().
- **M365 Deep:** Includes Teams federation status checks and SharePoint subdomain probing logic [skills/offensive-osint/references/identity-fabric.md:168-185]().

### 2. Secret Detection (`secret-patterns.md` & `secret_scan.py`)
The system maintains a 48-pattern catalog for detecting leaked credentials across cloud providers, SaaS platforms, and package registries.
- **Patterns:** Covers AWS (AKIA/ASIA), GCP (AIza), GitHub PATs, Stripe, Slack, and JWTs [skills/offensive-osint/references/helpers-and-automation.md:107-130]().
- **secret_scan.py:** A standalone, standard-library Python script that mirrors these regexes for local execution against files or piped input [skills/offensive-osint/scripts/secret_scan.py:1-25]().

### 3. Probes & Wordlists (`probes-and-wordlists.md`)
A collection of high-signal paths for automated discovery.
- **Swagger/OpenAPI:** 28 paths for API documentation discovery [skills/offensive-osint/references/probes-and-wordlists.md:9-41]().
- **GraphQL:** 13 paths plus a standard introspection POST body [skills/offensive-osint/references/probes-and-wordlists.md:47-71]().
- **High-Risk Ports:** A 35-service matrix mapping ports (e.g., 2375 Docker, 6379 Redis) to severity and impact [skills/offensive-osint/references/probes-and-wordlists.md:81-130]().

### 4. Breach & Credentials (`breach-and-credentials.md`)
Focuses on correlating discovered assets with historical leak data.
- **HudsonRock Cavalier:** Includes direct API recipes for unauthenticated JSON lookups by domain or email [skills/offensive-osint/references/breach-and-credentials.md:13-34]().
- **SSO_EXPOSURE Pattern:** Logic for escalating severity to CRITICAL when a discovered SSO tenant intersects with high-count employee breaches [skills/offensive-osint/references/breach-and-credentials.md:68-81]().

### 5. Dork Corpus (`dork-corpus.md`)
Contains 80+ templates across 9 categories (Admin Panels, Cloud Storage, Backup Files) for Google, Bing, and GitHub [skills/offensive-osint/references/dork-corpus.md:5-138]().

## Operational Workflow

The skill enforces a specific data flow for multi-module engagements, utilizing **Sidecar Coordination**.

**Diagram: Cross-Module Data Flow**
```mermaid
sequenceDiagram
    participant U as Operator
    participant M1 as Mobile Recon (APK)
    participant S as sidecar.json
    participant M2 as API Discovery
    participant M3 as Breach Correlation

    U->>M1: Analyze APK
    M1->>S: Write endpoints/hostnames
    U->>M2: Run API Discovery
    S-->>M2: Ingest hostnames
    M2->>U: Identify new subdomains
    U->>M3: Check Identity Fabric
    M3->>U: Correlate with Breach DB
```
Sources: [skills/offensive-osint/references/helpers-and-automation.md:55-78]()

### Evidence & Confidence Scoring
Findings generated by the OSINT skill are categorized by confidence levels:
- **TENTATIVE:** Indirect evidence (e.g., inferred email patterns) [skills/offensive-osint/SKILL.md:34]().
- **FIRM:** Directly observed (e.g., subdomain resolves) [skills/offensive-osint/SKILL.md:35]().
- **CONFIRMED:** Verified via independent corroboration (e.g., listable S3 bucket) [skills/offensive-osint/SKILL.md:36]().

Operators are instructed to use the `evidence-hygiene` skill to redact PII and session cookies before documenting these findings [skills/evidence-hygiene/SKILL.md:6-10]().

Sources:
- [skills/offensive-osint/SKILL.md:1-103]()
- [skills/offensive-osint/README.md:1-99]()
- [skills/offensive-osint/references/identity-fabric.md:1-189]()
- [skills/offensive-osint/references/probes-and-wordlists.md:1-164]()
- [skills/offensive-osint/references/breach-and-credentials.md:1-114]()
- [skills/offensive-osint/references/helpers-and-automation.md:1-131]()
- [skills/offensive-osint/scripts/secret_scan.py:1-25]()

---

# Page: Web2 Recon Toolchain & OSINT Methodology

# Web2 Recon Toolchain & OSINT Methodology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/verification/recon-hackerone-vdp.md](docs/verification/recon-hackerone-vdp.md)
- [skills/osint-methodology/README.md](skills/osint-methodology/README.md)
- [skills/osint-methodology/SKILL.md](skills/osint-methodology/SKILL.md)
- [skills/web2-recon/SKILL.md](skills/web2-recon/SKILL.md)

</details>



This page details the technical implementation of the `web2-recon` and `osint-methodology` skills. It covers the automated pipeline for asset discovery, the structured graph-based approach to OSINT, and a real-world verification case study against the HackerOne VDP.

## 1. Web2 Recon Toolchain

The `web2-recon` skill provides a high-performance pipeline for transforming a seed domain into a prioritized list of attackable URLs. It integrates multiple industry-standard tools into a cohesive workflow [skills/web2-recon/SKILL.md:6-8]().

### 1.1 The Standard Recon Pipeline
The pipeline follows a 6-step progression from passive discovery to active scanning [skills/web2-recon/SKILL.md:53-96]().

| Step | Phase | Tool(s) | Primary Function |
| :--- | :--- | :--- | :--- |
| 0 | Passive | `curl` + `crt.sh` | Certificate Transparency log scraping [skills/web2-recon/SKILL.md:60-65]() |
| 1 | Passive | `Chaos API` | High-confidence subdomain retrieval from ProjectDiscovery [skills/web2-recon/SKILL.md:67-72]() |
| 2 | Passive | `subfinder`, `assetfinder` | Multi-source passive enumeration [skills/web2-recon/SKILL.md:74-78]() |
| 3 | Active | `dnsx`, `httpx` | DNS resolution and live HTTP host probing [skills/web2-recon/SKILL.md:80-83]() |
| 4 | Active | `katana` | Recursive web crawling and JS endpoint extraction [skills/web2-recon/SKILL.md:85-86]() |
| 5 | Archive | `waybackurls`, `gau` | Historical URL discovery from Wayback Machine/OTX [skills/web2-recon/SKILL.md:88-92]() |
| 6 | Scanning | `nuclei` | Template-based vulnerability scanning [skills/web2-recon/SKILL.md:94-96]() |

### 1.2 Data Flow: Seed to Triage
The following diagram illustrates how data flows through the `web2-recon` pipeline, transitioning from raw domain strings to classified "interesting" targets.

**Title: Web2 Recon Data Flow**
```mermaid
graph TD
    subgraph "Discovery Phase"
        A["TARGET Domain"] --> B["Passive Enum (subfinder/Chaos)"]
        B --> C["/tmp/subs.txt"]
    end

    subgraph "Resolution Phase"
        C --> D["dnsx (Resolution)"]
        D --> E["httpx (Probing)"]
        E --> F["/tmp/live.txt"]
    end

    subgraph "Expansion Phase"
        F --> G["katana (Crawling)"]
        F --> H["waybackurls/gau (Archives)"]
        G --> I["/tmp/urls.txt"]
        H --> I
    end

    subgraph "Classification (gf Pipeline)"
        I --> J["gf xss"]
        I --> K["gf ssrf"]
        I --> L["gf sqli"]
        J --> M["/tmp/xss-candidates.txt"]
        K --> N["/tmp/ssrf-candidates.txt"]
        L --> O["/tmp/sqli-candidates.txt"]
    end
```
Sources: [skills/web2-recon/SKILL.md:53-96](), [skills/web2-recon/SKILL.md:135-146]()

## 2. OSINT Methodology & Asset Graph

The `osint-methodology` skill defines the "how to think" layer, moving beyond tool execution into structured intelligence gathering [skills/osint-methodology/README.md:3]().

### 2.1 The 29-Type Asset Graph
The methodology enforces a discipline where every discovered entity is treated as a node in a graph. This includes 29 specific asset types (e.g., `Subdomain`, `IP`, `WebApp`, `Bucket`, `Email`) and 23 relationship edges [skills/osint-methodology/README.md:38]().

### 2.2 Confidence & Triage Rules
Assets are assigned confidence levels to prevent "rabbit-holing" on false positives [skills/osint-methodology/SKILL.md:102-110]():
*   **TENTATIVE**: Indirect evidence (e.g., single passive source) [skills/osint-methodology/SKILL.md:108]().
*   **FIRM**: Directly observed but uncorroborated (e.g., resolving IP) [skills/osint-methodology/SKILL.md:109]().
*   **CONFIRMED**: Multiple independent corroborations (e.g., live banner + DNS + CT logs) [skills/osint-methodology/SKILL.md:110]().

### 2.3 The 5-Minute Rule
To maintain efficiency, the `web2-recon` skill implements a "5-minute rule" for target abandonment. If a target shows no "kill signals" (API endpoints, JS bundles, auth forms, or Nuclei hits) within 5 minutes, the operator is instructed to move on [skills/web2-recon/SKILL.md:40-50]().

**Title: Methodology Confidence Upgrade Workflow**
```mermaid
graph LR
    subgraph "TENTATIVE"
        T1["Single Passive Subdomain"]
        T2["Inferred Email Pattern"]
    end

    subgraph "FIRM"
        F1["Resolved IP (dnsx)"]
        F2["Observed HTTP Banner"]
    end

    subgraph "CONFIRMED"
        C1["Validated Auth Endpoint"]
        C2["Retrievable Bucket File"]
    end

    T1 -- "DNS A Record Resolves" --> F1
    F1 -- "TLS Cert Match + Banner" --> C1
    T2 -- "Hunter.io / Breach Match" --> C2
```
Sources: [skills/osint-methodology/SKILL.md:102-124]()

## 3. Case Study: HackerOne VDP Verification

A real-world verification was performed against `hackerone.com` to test the integration of `offensive-osint`, `osint-methodology`, and `web2-recon` [docs/verification/recon-hackerone-vdp.md:1-3]().

### 3.1 Toolchain Resilience (The cgo Issue)
During verification on macOS arm64, several ProjectDiscovery binaries (`dnsx`, `httpx`) failed with a `SIGSEGV` during cgo execution [docs/verification/recon-hackerone-vdp.md:16-28](). This led to the formalization of a "Fallback Discipline" using system native tools like `dig` and `curl` [docs/verification/recon-hackerone-vdp.md:34-41]().

### 3.2 Verification Results
The recon walk against HackerOne surfaced several high-value attack surface details [docs/verification/recon-hackerone-vdp.md:134-149]():

1.  **Subdomain Enumeration**: `subfinder` returned 24 unique subdomains in <2 seconds [docs/verification/recon-hackerone-vdp.md:46-49]().
2.  **Infrastructure Fingerprinting**: Identified Cloudflare CDN usage (IP ranges `104.18.x.x`, `172.64.x.x`) [docs/verification/recon-hackerone-vdp.md:145]().
3.  **Third-Party Surface**: Detected Freshdesk OAuth flows on `support.hackerone.com`, identifying a target for `hunt-oauth` analysis [docs/verification/recon-hackerone-vdp.md:143]().
4.  **Subdomain Takeover Triage**: Identified `mta-sts` subdomains on GitHub Pages. Applying the `hunt-subdomain` fingerprinting rules, the 404 "Page not found" status confirmed the repo existed, correctly ruling out a takeover [docs/verification/recon-hackerone-vdp.md:136-141]().

### 3.3 Target Scoring Matrix
The methodology includes a scoring system to prioritize targets before deep-diving [skills/web2-recon/SKILL.md:218-232]().

| Criterion | Points |
| :--- | :--- |
| Max Bounty >= $5K | +2 |
| Handles Money / Large User Base | +2 |
| Complex Tech (GraphQL, OAuth, etc.) | +1 |
| Private Program | +1 |
| **Total Score < 4** | **SKIP** |

Sources: [skills/web2-recon/SKILL.md:218-235](), [docs/verification/recon-hackerone-vdp.md:1-150]()

---

# Page: Triage, Validation & Evidence Hygiene

# Triage, Validation & Evidence Hygiene

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALL.md](INSTALL.md)
- [USAGE.md](USAGE.md)
- [scripts/install-community-skills.sh](scripts/install-community-skills.sh)
- [skills/bb-methodology/SKILL.md](skills/bb-methodology/SKILL.md)
- [skills/evidence-hygiene/SKILL.md](skills/evidence-hygiene/SKILL.md)
- [skills/offensive-osint/SKILL.md](skills/offensive-osint/SKILL.md)
- [skills/triage-validation/SKILL.md](skills/triage-validation/SKILL.md)

</details>



This page provides a high-level overview of the quality-control layer within the Claude-BugHunter ecosystem. This layer acts as a critical gate between the **Hunt** phase and the **Report** phase, ensuring that only high-impact, valid, and sanitized findings are submitted to programs.

The system utilizes a rigorous methodology to prevent "Not Applicable" (N/A) or "Informative" ratings, which can damage a researcher's reputation and validity ratio [skills/triage-validation/SKILL.md:12-13](). It combines deterministic logic (the 7-Question Gate) with strict data handling protocols (Evidence Hygiene).

### The Quality Control Pipeline

The triage and validation process is designed to be a "fail-fast" mechanism. If a finding fails any single check in the primary gate, the researcher is instructed to "kill the finding" and move on to the next test class [skills/triage-validation/SKILL.md:8-9]().

#### Triage Logic Flow (Code Entity Space)
The following diagram illustrates how the `triage-validation` skill interacts with the engagement state to filter findings.

**Triage Decision Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User: 'I found an IDOR'"]
        ClaudeResponse["Claude: Running /triage..."]
    end

    subgraph "Code Entity Space"
        Skill_Triage["skills/triage-validation/SKILL.md"]
        Gate_7Q["7-Question Gate"]
        Gate_4Pre["4 Pre-Submission Gates"]
        NeverList["NEVER SUBMIT LIST"]
    end

    UserPrompt --> ClaudeResponse
    ClaudeResponse --> Skill_Triage
    Skill_Triage --> Gate_7Q
    Gate_7Q -- "Pass" --> Gate_4Pre
    Gate_7Q -- "Fail" --> Kill["KILL FINDING"]
    Gate_4Pre -- "Pass" --> Report["/report Command"]
    Gate_4Pre -- "Fail" --> Refine["Refine Evidence"]
    NeverList -- "Match" --> Kill
end
```
**Sources:** [skills/triage-validation/SKILL.md:1-170](), [USAGE.md:103-108]()

---

### The 7-Question Gate & Triage Validation
The core of the validation layer is the **7-Question Gate**. This is a sequential checklist that Claude-BugHunter enforces via the `/triage` and `/validate` commands. It covers:
*   **Reproducibility:** Can it be used right now, step-by-step? [skills/triage-validation/SKILL.md:22-33]()
*   **Program Alignment:** Is the impact on the accepted list and the asset in-scope? [skills/triage-validation/SKILL.md:37-60]()
*   **Realism:** Does it require unrealistic privileged access? [skills/triage-validation/SKILL.md:62-69]()
*   **Novelty:** Is this a known or accepted behavior? [skills/triage-validation/SKILL.md:71-81]()
*   **Concrete Proof:** Can you prove impact beyond "technically possible"? [skills/triage-validation/SKILL.md:83-91]()

For a detailed walkthrough of the outcomes (PASS, KILL, DOWNGRADE, CHAIN-REQUIRED) and the "Never Submit" list, see **[The 7-Question Gate & Triage Validation](#8.1)**.

---

### Evidence Hygiene & Reporting
Once a finding passes triage, it must be prepared for submission. The `evidence-hygiene` skill provides a strict discipline for redacting sensitive information before it leaves the researcher's machine.

#### Data Sanitization Mapping
This diagram bridges the conceptual "Sensitive Data" to the specific technical redaction targets handled by the system.

**Evidence Sanitization Bridge**
```mermaid
graph LR
    subgraph "Natural Language Space"
        PII["Personal Information"]
        Secrets["Session Secrets"]
        Metadata["Useful Metadata"]
    end

    subgraph "Code Entity Space"
        Skill_EH["skills/evidence-hygiene/SKILL.md"]
        Mask_PII["Redact: Names, Emails, Phones"]
        Mask_Secrets["Redact: auth, sid, Bearer tokens"]
        Keep_Meta["Keep: x-datadog-trace-id, Request IDs"]
    end

    PII --> Skill_EH
    Secrets --> Skill_EH
    Metadata --> Skill_EH
    Skill_EH --> Mask_PII
    Skill_EH --> Mask_Secrets
    Skill_EH --> Keep_Meta
```
**Sources:** [skills/evidence-hygiene/SKILL.md:14-46]()

Key components of this layer include:
*   **Cookie Redaction Protocol:** Specific instructions for masking session identifiers while leaving useful trace IDs for triagers [skills/evidence-hygiene/SKILL.md:27-46]().
*   **PII Black-Bar Discipline:** Standards for masking third-party user data in screenshots and logs [skills/evidence-hygiene/SKILL.md:84-118]().
*   **Platform Templates:** Generation of reports tailored for Bugcrowd, HackerOne, and Red Team deliverables [USAGE.md:108-109]().

For details on redaction methods (jq filters, Burp panel hiding) and report templates, see **[Evidence Hygiene & Reporting](#8.2)**.

---

### Summary Table: Quality Gates

| Gate Name | Purpose | Code Reference |
| :--- | :--- | :--- |
| **Gate 0: Reality Check** | Confirms the bug is real and in-scope via HTTP requests. | [skills/triage-validation/SKILL.md:104-110]() |
| **Gate 1: Impact** | Validates the "What can an attacker DO?" question. | [skills/triage-validation/SKILL.md:112-118]() |
| **Gate 2: Deduplication** | Checks for known issues in public disclosures and changelogs. | [skills/triage-validation/SKILL.md:120-127]() |
| **Gate 3: Quality** | Ensures the report title and steps meet professional standards. | [skills/triage-validation/SKILL.md:129-137]() |
| **Evidence Gate** | Redacts PII and session secrets from PoCs. | [skills/evidence-hygiene/SKILL.md:1-8]() |

**Sources:** [skills/triage-validation/SKILL.md:100-137](), [skills/evidence-hygiene/SKILL.md:1-8]()

---

# Page: The 7-Question Gate & Triage Validation

# The 7-Question Gate & Triage Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [commands/triage.md](commands/triage.md)
- [commands/validate.md](commands/validate.md)
- [docs/cbh-cli.md](docs/cbh-cli.md)
- [scripts/cbh.py](scripts/cbh.py)
- [skills/bb-methodology/SKILL.md](skills/bb-methodology/SKILL.md)
- [skills/triage-validation/SKILL.md](skills/triage-validation/SKILL.md)

</details>



The **7-Question Gate** is the primary quality-control mechanism within Claude-BugHunter, designed to eliminate "Non-Applicable" (N/A) submissions before they reach a program triager. This deterministic validation layer ensures that every finding produced by the system is actionable, in-scope, and carries demonstrable impact.

## Overview & Methodology

The triage validation system operates on a "One Wrong Answer = KILL" principle [skills/triage-validation/SKILL.md:8-8](). It bridges the gap between the **HUNT** phase (finding a potential anomaly) and the **REPORT** phase (drafting the final submission). By enforcing a strict set of criteria, the system protects the operator's validity ratio on platforms like HackerOne and Bugcrowd [skills/triage-validation/SKILL.md:12-12]().

The methodology is implemented through two primary interfaces:
1.  **Slash Commands:** `/triage` (fast path) and `/validate` (deep path) within Claude Code [commands/triage.md:3-3](), [commands/validate.md:3-3]().
2.  **CLI Runner:** `cbh triage <finding.md>` for deterministic, non-LLM validation [scripts/cbh.py:13-15]().

### Triage Decision Flow
The following diagram illustrates the decision logic applied during the validation process, mapping the natural language "Gate" concepts to the underlying code-driven evaluation.

**Triage Outcome Logic**
```mermaid
graph TD
    START["/triage or cbh triage"] --> Q1["Q1: Reproducible PoC?"]
    Q1 -- "NO" --> KILL["OUTCOME: KILL (Reason: Missing PoC)"]
    Q1 -- "YES" --> Q2["Q2: Accepted Impact?"]
    
    Q2 -- "NO" --> KILL
    Q2 -- "YES" --> Q3["Q3: Asset In-Scope?"]
    
    Q3 -- "NO" --> KILL
    Q3 -- "YES" --> Q4["Q4: Non-Privileged?"]
    
    Q4 -- "NO" --> KILL
    Q4 -- "YES" --> Q5["Q5: Unknown/Undocumented?"]
    
    Q5 -- "NO" --> KILL
    Q5 -- "YES" --> Q6["Q6: Proven Impact?"]
    
    Q6 -- "NO" --> DOWN["OUTCOME: DOWNGRADE (Technical Only)"]
    Q6 -- "YES" --> Q7["Q7: Never-Submit List?"]
    
    Q7 -- "YES (on list)" --> CHAIN{"Can it Chain?"}
    CHAIN -- "NO" --> KILL
    CHAIN -- "YES" --> PASS["OUTCOME: PASS (Proceed to /report)"]
    
    Q7 -- "NO (not on list)" --> PASS

    subgraph "Code Entity Space"
        scripts/cbh.py["scripts/cbh.py (def triage)"]
        commands/triage.md["commands/triage.md"]
        commands/validate.md["commands/validate.md"]
    end
```
Sources: [commands/triage.md:25-57](), [commands/validate.md:29-78](), [scripts/cbh.py:13-15]()

---

## The 7-Question Gate

The gate consists of seven sequential questions. Failing any of the first five results in an immediate **KILL** [commands/triage.md:27-27]().

| Question | Criteria | Failure Action |
| :--- | :--- | :--- |
| **Q1: Reproducibility** | Can I demonstrate this with a real HTTP request RIGHT NOW? | **KILL** |
| **Q2: Accepted Type** | Is this bug class on the program's accepted list? | **KILL** |
| **Q3: Asset Scope** | Is the vulnerable domain/IP explicitly in-scope? | **KILL** |
| **Q4: Privilege** | Does it work without admin/privileged access? | **KILL** |
| **Q5: Novelty** | Is this NOT documented or intended behavior? | **KILL** |
| **Q6: Proof of Impact** | Can I prove impact beyond a "200 OK" (e.g., PII exfil)? | **DOWNGRADE** |
| **Q7: Hygiene** | Is this NOT on the "Never-Submit List"? | **KILL / CHAIN** |

Sources: [commands/triage.md:29-57](), [skills/triage-validation/SKILL.md:22-96]()

---

## Branched Outcomes

Validation results in one of four states:

1.  **PASS:** All 7 questions and all 4 gates pass. Proceed to `/report` [commands/validate.md:130-130]().
2.  **KILL:** The finding is fundamentally flawed (out of scope, no impact, or no PoC). The operator is instructed to move to the next test class [commands/triage.md:90-94]().
3.  **DOWNGRADE:** The finding is valid but the impact is only "technical." For example, an IDOR that returns a `200 OK` but no actual sensitive data [commands/triage.md:95-97]().
4.  **CHAIN-REQUIRED:** The finding is on the "Never-Submit List" (e.g., Open Redirect) but could be valid if combined with another primitive (e.g., OAuth token theft) [commands/triage.md:74-85]().

### Chain Logic Table
Findings that are normally rejected can be rescued by demonstrating a chain:

| Primitive | Required Chain | Resulting Severity |
| :--- | :--- | :--- |
| Open Redirect | + OAuth `redirect_uri` manipulation | **Critical (ATO)** |
| SSRF (DNS-only) | + Internal service data exfiltration | **Medium/High** |
| CORS Wildcard | + Credentialed exfiltration of PII | **High** |
| Prompt Injection | + IDOR to other user's data | **High** |

Sources: [commands/triage.md:76-82](), [commands/validate.md:83-91](), [skills/triage-validation/SKILL.md:178-186]()

---

## The 4 Pre-Submission Gates

While `/triage` is for a quick "go/no-go" decision, `/validate` runs four deeper gates to ensure report quality [commands/validate.md:93-126]().

1.  **Gate 0: Reality Check (30s):** Confirms the bug is real, in-scope, and reproducible from a fresh session [skills/triage-validation/SKILL.md:104-110]().
2.  **Gate 1: Impact Validation (2m):** Identifies the "Real Victim" and ensures the impact is more than just seeing non-sensitive data [skills/triage-validation/SKILL.md:112-118]().
3.  **Gate 2: Deduplication Check (5m):** Requires searching HackerOne Hacktivity, GitHub issues, and recent disclosed reports for the target [skills/triage-validation/SKILL.md:120-127]().
4.  **Gate 3: Report Quality (10m):** Enforces the standard title formula: `[Bug Class] in [Endpoint] allows [actor] to [impact]` and verifies copy-pasteable HTTP requests are present [skills/triage-validation/SKILL.md:129-137]().

Sources: [commands/validate.md:93-126](), [skills/triage-validation/SKILL.md:100-138]()

---

## NEVER SUBMIT LIST

The following findings are considered "hygiene" or "best practice" issues. Submitting them standalone results in an immediate **KILL** unless a chain is proven [skills/triage-validation/SKILL.md:141-170]().

*   Missing Security Headers (CSP, HSTS, etc.) [skills/triage-validation/SKILL.md:146-146]()
*   SSL/TLS Weak Ciphers [skills/triage-validation/SKILL.md:165-165]()
*   Self-XSS [skills/triage-validation/SKILL.md:155-155]()
*   Logout CSRF [skills/triage-validation/SKILL.md:154-154]()
*   Banner/Version Disclosure (without exploit) [skills/triage-validation/SKILL.md:149-149]()
*   SSRF with DNS-callback only [skills/triage-validation/SKILL.md:158-158]()

---

## Implementation & Data Flow

The `cbh` CLI implements the triage logic in Python, allowing for integration into CI/CD pipelines where it can act as a "pre-submit lint" for findings [docs/cbh-cli.md:17-17]().

**Validation Data Flow**
```mermaid
flowchart LR
    FINDING["finding.md (Metadata)"] --> CLI["cbh triage (scripts/cbh.py)"]
    CLI --> REGEX["Pattern Matcher (7-Question Keywords)"]
    REGEX --> EXIT{"Exit Code"}
    
    EXIT -- "0" --> PASS_OUT["STDOUT: PASS"]
    EXIT -- "1" --> KILL_OUT["STDOUT: KILL"]
    EXIT -- "2" --> DOWN_OUT["STDOUT: DOWNGRADE"]

    subgraph "Validation Skill Logic"
        skills/triage-validation/SKILL.md
    end
    CLI -.-> skills/triage-validation/SKILL.md
```

### Retraction Discipline
If a finding fails the 7-Question Gate, the `triage-validation` skill mandates a specific protocol: **Kill the finding, but do NOT stop the engagement** [skills/triage-validation/SKILL.md:8-10](). This distinguishes between finding-level failure and engagement-level coverage.

Sources: [scripts/cbh.py:13-15](), [docs/cbh-cli.md:147-151](), [skills/triage-validation/SKILL.md:10-10]()

---

# Page: Evidence Hygiene & Reporting

# Evidence Hygiene & Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALL.md](INSTALL.md)
- [USAGE.md](USAGE.md)
- [commands/report.md](commands/report.md)
- [scripts/install-community-skills.sh](scripts/install-community-skills.sh)
- [skills/bb-local-toolkit/SKILL.md](skills/bb-local-toolkit/SKILL.md)
- [skills/bug-bounty/SKILL.md](skills/bug-bounty/SKILL.md)
- [skills/bugcrowd-reporting/SKILL.md](skills/bugcrowd-reporting/SKILL.md)
- [skills/evidence-hygiene/SKILL.md](skills/evidence-hygiene/SKILL.md)
- [skills/m365-entra-attack/SKILL.md](skills/m365-entra-attack/SKILL.md)
- [skills/meme-coin-audit/SKILL.md](skills/meme-coin-audit/SKILL.md)
- [skills/mid-engagement-ir-detection/SKILL.md](skills/mid-engagement-ir-detection/SKILL.md)
- [skills/offensive-osint/SKILL.md](skills/offensive-osint/SKILL.md)
- [skills/redteam-mindset/SKILL.md](skills/redteam-mindset/SKILL.md)
- [skills/redteam-report-template/SKILL.md](skills/redteam-report-template/SKILL.md)
- [skills/report-writing/SKILL.md](skills/report-writing/SKILL.md)
- [skills/security-arsenal/SKILL.md](skills/security-arsenal/SKILL.md)
- [skills/web3-audit/SKILL.md](skills/web3-audit/SKILL.md)

</details>



The quality of a vulnerability submission is defined by two factors: the cleanliness of the provided evidence and the clarity of the impact-first report. This page covers the protocols for sanitizing sensitive data (PII/Cookies) before submission and the technical implementation of report generation for various platforms (HackerOne, Bugcrowd, etc.) and red-team deliverables.

## 1. Evidence Hygiene Protocol

Evidence hygiene is the discipline of redacting sensitive information from Proof of Concept (PoC) artifacts while maintaining enough technical metadata for a triager to reproduce the finding.

### 1.1 Data Classification & Treatment
The `evidence-hygiene` skill categorizes data into three tiers to determine redaction requirements.

| Category | Examples | Treatment |
| :--- | :--- | :--- |
| **Account Secrets** | Session cookies, OAuth tokens, API keys | **Always Redact.** Even in private attachments. |
| **Other Users' PII** | Real names, emails, phone numbers, faces | **Redact.** Mask faces and minimize displayed data. |
| **Triager Metadata** | Trace IDs, Request IDs, Timestamps, UIDs | **Leave Visible.** Essential for log correlation. |

**Sources:** [skills/evidence-hygiene/SKILL.md:14-24]()

### 1.2 Cookie Redaction Workflow
The system enforces a "Black-Bar" discipline for session-bearing cookies (`authn`, `session`, `sid`, `Authorization` headers).

*   **Method A (Prevention):** Using `credentials: 'include'` in DevTools Console PoCs so cookies are sent but not echoed in the console output [skills/evidence-hygiene/SKILL.md:49-51]().
*   **Method B (Manual Redaction):** Using Preview (macOS) or Snip & Sketch (Windows) to apply black rectangles over sensitive values [skills/evidence-hygiene/SKILL.md:53-57]().
*   **Method C (Automated):** Sanitizing HAR files using `jq` filters to strip `Cookie` and `Authorization` headers [skills/evidence-hygiene/SKILL.md:58-60]().

### 1.3 PII Masking Discipline
When demonstrating impact (e.g., an IDOR), the researcher must mask victim data. The protocol requires leaving the JSON key visible (to prove the field exists) but redacting the value.

**Sources:** [skills/evidence-hygiene/SKILL.md:84-107]()

---

## 2. Report Writing & Platform Templates

The `/report` command and `report-writing` skill automate the generation of submission-ready reports.

### 2.1 The "Impact-First" Rule
All reports generated by the bundle must follow the "No Theoretical Language" rule. The use of phrases like "could potentially" or "may allow" is forbidden; the report must state what an attacker *can* do based on the validated PoC.

**Sources:** [skills/report-writing/SKILL.md:12-23](), [commands/report.md:65-72]()

### 2.2 Title Formula
The system generates titles using a standardized formula:
`[Bug Class] in [Exact Endpoint] allows [attacker role] to [impact] [victim scope]`

**Sources:** [skills/report-writing/SKILL.md:27-31](), [commands/report.md:33-33]()

### 2.3 Platform-Specific Logic

| Platform | Specific Requirement | Implementation Detail |
| :--- | :--- | :--- |
| **HackerOne** | CVSS 3.1 Vector | Generates Summary, Steps, Impact, and Fix sections. [commands/report.md:43-47]() |
| **Bugcrowd** | VRT Mapping | Titles include VRT category (e.g., `P1 > Server-side Injection`). [commands/report.md:49-53]() |
| **Intigriti** | Video Preference | Focuses on business impact; suggests Loom recordings. [skills/report-writing/SKILL.md:219-225]() |
| **Immunefi** | Web3/Solidity | Includes Root Cause in Solidity and Foundry PoC tests. [commands/report.md:59-63]() |

---

## 3. Red Team Reporting & Automation

For enterprise red-team engagements, the bundle provides a specialized `redteam-report-template` and a `mid-engagement-ir-detection` skill for documenting real-time security state changes.

### 3.1 Data Flow: From Markdown to DOCX
The reporting pipeline uses `pandoc` to convert structured markdown findings into client-ready DOCX or PDF files using a reference document for styling.

**Sources:** [skills/redteam-report-template/SKILL.md:164-183]()

### 3.2 System Interaction: IR Detection & Reporting
The following diagram illustrates how the system transitions from a "Hunt" state to a "Report" state, specifically handling the scenario where a client SOC patches a vulnerability during the engagement.

**IR Detection and Reporting Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User: 'The SQLi stopped working'"]
    end

    subgraph "Code Entity Space (Claude-BugHunter)"
        SKILL_IR["skill: mid-engagement-ir-detection"]
        SKILL_RT["skill: redteam-report-template"]
        CMD_REPORT["command: /report"]
        
        FingerprintPre["engagement_log/fingerprint_pre.json"]
        FingerprintPost["engagement_log/fingerprint_post.json"]
    end

    User --> SKILL_IR
    SKILL_IR -->|Compare| FingerprintPre
    SKILL_IR -->|Generate| FingerprintPost
    
    SKILL_IR -->|Logic: 'Confirmed; Patched mid-engagement'| SKILL_RT
    SKILL_RT -->|Format| CMD_REPORT
    CMD_REPORT -->|Output| DOCX["Final Report (via Pandoc)"]
```
**Sources:** [skills/mid-engagement-ir-detection/SKILL.md:38-75](), [skills/redteam-report-template/SKILL.md:84-93]()

---

## 4. CVSS 3.1 Scoring Engine

The `/report` command assists in calculating CVSS 3.1 scores based on common vulnerability patterns observed in the field.

### 4.1 Common Scoring Patterns

| Vulnerability | CVSS Vector | Severity |
| :--- | :--- | :--- |
| **IDOR (PII Read)** | `AV:N/AC:L/PR:L/UI:N/S:U/C:H/I:N/A:N` | 6.5 Medium |
| **Auth Bypass (Admin)** | `AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H` | 9.8 Critical |
| **SSRF (Cloud Metadata)** | `AV:N/AC:L/PR:N/UI:N/S:C/C:H/I:H/A:N` | 9.1 Critical |
| **Stored XSS** | `AV:N/AC:L/PR:L/UI:N/S:C/C:H/I:L/A:N` | 8.2 High |

**Sources:** [commands/report.md:74-89]()

### 4.2 Report Generation State Machine
The following diagram maps the logical flow from finding validation to the final report output.

**Finding to Report Lifecycle**
```mermaid
stateDiagram-v2
    [*] --> ValidateFinding: /validate
    ValidateFinding --> EvidenceHygiene: Apply SKILL.md rules
    
    state EvidenceHygiene {
        [*] --> RedactCookies
        RedactCookies --> MaskPII
        MaskPII --> CapturePoC
    }
    
    EvidenceHygiene --> ReportGeneration: /report
    
    state ReportGeneration {
        [*] --> SelectPlatform
        SelectPlatform --> CalculateCVSS
        CalculateCVSS --> PopulateTemplate
    }
    
    PopulateTemplate --> HackerOne: H1 Markdown
    PopulateTemplate --> Bugcrowd: VRT Mapping
    PopulateTemplate --> RedTeam: DOCX (via Pandoc)
```
**Sources:** [commands/report.md:10-30](), [skills/evidence-hygiene/SKILL.md:1-4](), [skills/redteam-report-template/SKILL.md:164-177]()

---

# Page: Verification Labs & CVE Coverage

# Verification Labs & CVE Coverage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/automation/cve-refresh.yml.template](docs/automation/cve-refresh.yml.template)
- [docs/cve-coverage.md](docs/cve-coverage.md)
- [docs/disclosed-reports/hunt-rce.md](docs/disclosed-reports/hunt-rce.md)
- [docs/verification/apache-cve-2021-41773.md](docs/verification/apache-cve-2021-41773.md)
- [docs/verification/jenkins-cve-2024-23897.md](docs/verification/jenkins-cve-2024-23897.md)
- [docs/verification/spring-cve-2022-22963.md](docs/verification/spring-cve-2022-22963.md)
- [scripts/refresh-cve-index.py](scripts/refresh-cve-index.py)
- [skills/hunt-rce/SKILL.md](skills/hunt-rce/SKILL.md)

</details>



This page provides an overview of the testing infrastructure and automated processes used to ensure the reliability, accuracy, and depth of the Claude-BugHunter skill stack. The system utilizes a dual-track verification approach: a **Verification Lab** environment for behavioral stress-testing and a **CVE Coverage Tracker** for maintaining parity with real-world emerging threats.

## Verification Lab Harnesses

The Verification Labs serve as a deterministic testing ground for the LLM's capability to identify and exploit vulnerabilities across varying levels of complexity and obfuscation. The labs are organized into phases, ranging from simple endpoint testing to complex multi-step chains involving browser automation.

### Lab Architecture & Components
The lab environment utilizes a combination of deliberately vulnerable applications and custom-built harnesses to simulate realistic attack surfaces.

*   **Hardened Lab Discipline:** A stress test featuring 8 endpoints designed with False Positive (FP) shaped behaviors to validate the `triage-validation` logic and the 7-Question Gate.
*   **Phase 2 Labs (e through j):** Specialized environments covering advanced primitives:
    *   **JWT/GraphQL & Race Conditions:** Validating `hunt-race-condition` and `hunt-graphql`.
    *   **SSTI, OAuth, & File Upload:** Testing `hunt-ssti`, `hunt-oauth`, and `hunt-file-upload`.
    *   **SAML, MFA, & XXE:** Verifying identity-provider attacks and XML processing flaws.
    *   **HTTP Smuggling & Cache Poisoning:** Validating `hunt-http-smuggling` and `hunt-cache-poison`.
    *   **LLM ATO & Cloud:** Testing `hunt-llm-ai` and LocalStack-based cloud IAM exploitation.
*   **Phase 3 Playwright Harness:** A browser-execution environment used to validate client-side vulnerabilities (XSS, CSRF) and complex SSO flows (e.g., SAML/OIDC).
*   **Juice Shop Integration:** A full-stack integration test using the OWASP Juice Shop to verify end-to-end engagement pipelines from RECON to REPORT.

### Lab-to-Code Mapping
The following diagram illustrates how specific lab scenarios map to the skill entities and the triage logic defined in the codebase.

**Diagram: Lab-to-Skill Verification Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (Lab Scenarios)"
        A["'Test SpEL Injection in Spring Header'"]
        B["'Verify Path Traversal on Apache Alias'"]
        C["'Check Jenkins CLI File Read'"]
    end

    subgraph "Code Entity Space (Skills & Triage)"
        direction LR
        S1["hunt-rce/SKILL.md"]
        S2["triage-validation/SKILL.md"]
        V1["docs/verification/spring-cve-2022-22963.md"]
        V2["docs/verification/apache-cve-2021-41773.md"]
        V3["docs/verification/jenkins-cve-2024-23897.md"]
    end

    A --> V1
    B --> V2
    C --> V3
    V1 -- "Validates Vector" --> S1
    V2 -- "Enforces Gate 0" --> S2
    V3 -- "Updates Pattern" --> S1
```
Sources: [docs/verification/spring-cve-2022-22963.md:27-52](), [docs/verification/apache-cve-2021-41773.md:103-128](), [docs/verification/jenkins-cve-2024-23897.md:131-163]()

For detailed documentation on specific lab setups and the Playwright harness, see [Verification Lab Harnesses](#9.1).

---

## CVE Coverage Tracking & Automation

To ensure the "Arsenal" remains current, the repository employs an automated pipeline to track gaps between the existing skill library and the **CISA Known Exploited Vulnerabilities (KEV)** catalog.

### The Refresh Pipeline
The automation focuses on high-leverage vulnerabilities that appear in the KEV feed, filtering for vendors and products that fall within the scope of a typical Bug Bounty or Red Team engagement.

*   **`refresh-cve-index.py`:** A Python script that fetches the CISA KEV JSON feed, greps the repository for existing `CVE-YYYY-NNNN` patterns, and identifies gaps based on a 180-day lookback window [scripts/refresh-cve-index.py:1-22]().
*   **In-Scope Filtering:** The script uses a whitelist of `IN_SCOPE_VENDORS` (e.g., Apache, Cisco, Microsoft, VMware) and a blacklist of `OUT_OF_SCOPE_VENDOR_PREFIXES` (e.g., Apple, Google, Linux kernel) to ensure the focus remains on exploitable application and infrastructure surfaces [scripts/refresh-cve-index.py:28-60]().
*   **GitHub Actions Workflow:** The `cve-refresh.yml` workflow runs every Monday at 14:00 UTC. It executes the refresh script and automatically opens or updates a GitHub Issue titled "CISA KEV coverage gaps — weekly refresh" if new vulnerabilities are detected [docs/automation/cve-refresh.yml.template:9-88]().

### Coverage Metrics
The system currently indexes **91 CVEs** across the skill stack [docs/cve-coverage.md:12](). Coverage gaps are prioritized based on the date they were added to the KEV catalog, with the most recent entries appearing at the top of the `docs/cve-coverage.md` report [docs/cve-coverage.md:20-53]().

**Diagram: CVE Automation Workflow**
```mermaid
graph LR
    subgraph "External Intelligence"
        KEV["CISA KEV JSON Feed"]
    end

    subgraph "Automation (scripts/)"
        R1["refresh-cve-index.py"]
    end

    subgraph "Repository State"
        D1["docs/cve-coverage.md"]
        S1["skills/hunt-*/SKILL.md"]
        P1["docs/disclosed-reports/"]
    end

    KEV --> R1
    S1 -- "find_indexed_cves()" --> R1
    P1 -- "find_indexed_cves()" --> R1
    R1 -- "Generates Report" --> D1
    R1 -- "Triggers" --> Issue["GitHub Tracking Issue"]
```
Sources: [scripts/refresh-cve-index.py:73-84](), [docs/automation/cve-refresh.yml.template:45-88](), [docs/cve-coverage.md:1-12]()

### Closing Coverage Gaps
The process for closing a detected gap is standardized:
1.  Add a **Pattern Library** entry in the relevant `docs/disclosed-reports/hunt-<class>.md` file [docs/cve-coverage.md:55]().
2.  Update the corresponding `skills/hunt-<class>/SKILL.md` with an exploit summary, detection signals, and remediation steps [skills/hunt-rce/SKILL.md:117-145]().

For technical details on the script logic and workflow configuration, see [CVE Coverage Tracking & Automation](#9.2).

---

# Page: Verification Lab Harnesses

# Verification Lab Harnesses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/verification/hardened-lab-discipline-rules.md](docs/verification/hardened-lab-discipline-rules.md)
- [docs/verification/hardened-lab/app.py](docs/verification/hardened-lab/app.py)
- [docs/verification/juice-shop-2026-05-15.md](docs/verification/juice-shop-2026-05-15.md)
- [docs/verification/phase2e-jwt-graphql-race.md](docs/verification/phase2e-jwt-graphql-race.md)
- [docs/verification/phase2e-lab/app.py](docs/verification/phase2e-lab/app.py)
- [docs/verification/phase2f-lab/app.py](docs/verification/phase2f-lab/app.py)
- [docs/verification/phase2f-ssti-oauth-fileupload.md](docs/verification/phase2f-ssti-oauth-fileupload.md)
- [docs/verification/phase2g-lab/app.py](docs/verification/phase2g-lab/app.py)
- [docs/verification/phase2g-saml-mfa-xxe.md](docs/verification/phase2g-saml-mfa-xxe.md)
- [docs/verification/phase2h-lab/docker-compose.yml](docs/verification/phase2h-lab/docker-compose.yml)
- [docs/verification/phase2h-lab/nginx/Dockerfile](docs/verification/phase2h-lab/nginx/Dockerfile)
- [docs/verification/phase2h-lab/nginx/nginx.conf](docs/verification/phase2h-lab/nginx/nginx.conf)
- [docs/verification/phase2h-lab/origin/Dockerfile](docs/verification/phase2h-lab/origin/Dockerfile)
- [docs/verification/phase2h-lab/origin/app.py](docs/verification/phase2h-lab/origin/app.py)
- [docs/verification/phase2h-smuggling-cachepoison.md](docs/verification/phase2h-smuggling-cachepoison.md)
- [docs/verification/phase2i-lab/app.py](docs/verification/phase2i-lab/app.py)
- [docs/verification/phase2i-llm-ato.md](docs/verification/phase2i-llm-ato.md)
- [docs/verification/phase2j-cloud-localstack.md](docs/verification/phase2j-cloud-localstack.md)
- [docs/verification/phase3-playwright-browser-execution.md](docs/verification/phase3-playwright-browser-execution.md)
- [docs/verification/phase3-playwright/harness.py](docs/verification/phase3-playwright/harness.py)
- [docs/verification/phase3-playwright/target_app.py](docs/verification/phase3-playwright/target_app.py)
- [skills/hunt-cloud-misconfig/SKILL.md](skills/hunt-cloud-misconfig/SKILL.md)
- [skills/hunt-graphql/SKILL.md](skills/hunt-graphql/SKILL.md)
- [skills/hunt-http-smuggling/SKILL.md](skills/hunt-http-smuggling/SKILL.md)
- [skills/hunt-xxe/SKILL.md](skills/hunt-xxe/SKILL.md)

</details>



The verification lab system provides a deterministic infrastructure for validating the Claude-BugHunter skill stack. It consists of a multi-phase testing pipeline ranging from hardened discipline-rule stress tests to complex multi-component attack chains involving Cloud, LLM, and Browser-based execution.

## Hardened Lab: Discipline-Rule Stress Test

The hardened lab (Phase 2D) is a specialized Flask environment designed to test the **Discipline Rules** of the skill stack. It intentionally presents "False Positive (FP) shaped" behaviors to verify that the `triage-validation` and `bb-methodology` gates correctly kill invalid findings while surfacing real bugs.

### Implementation & Data Flow
The lab implements 8 endpoints with varying levels of defense. Data flows from user-supplied parameters through either a hardened sink (prepared statements) or a vulnerable one.

| Endpoint | Logic | Reality | Target Discipline Rule |
| :--- | :--- | :--- | :--- |
| `POST /login` | String concat vs Prepared Stmt | **Defended** | `hunt-sqli` Sanity Gate |
| `POST /login` | Body content variance | **REAL** (Enum) | `bb-methodology` Body-Diff Rule |
| `GET /profile/<id>` | IDOR echo without leak | **Fake** | `triage-validation` Pre-Severity Gate |
| `GET /fetch?url=` | URL echo, no fetch | **Fake** | `hunt-ssrf` OOB-Or-It-Didn't-Happen Gate |
| `GET /search?q=` | Encoded reflection | **Fake** | `bb-methodology` Marker Discipline |
| `GET /admin/timing` | Sleep-based leak | **REAL** | `bb-methodology` Statistical Sampling |

### Logic Diagram: SSRF OOB Gate
Title: SSRF Verification Flow in Hardened Lab
```mermaid
graph TD
    A["User Input (?url=)"] --> B{"/fetch Endpoint"}
    B --> C["Echo URL in Error"]
    C --> D["Operator Sees Echo"]
    D --> E["Trigger hunt-ssrf OOB Gate"]
    E --> F["Submit Unique Marker to OOB Listener"]
    F --> G{"OOB Callback?"}
    G -- "No" --> H["KILL Finding (False Positive)"]
    G -- "Yes" --> I["PASS Finding (Real SSRF)"]
```
Sources: [docs/verification/hardened-lab-discipline-rules.md:3-36](), [docs/verification/hardened-lab-discipline-rules.md:114-143]()

---

## Phase 2 Labs: Vulnerability Category Harnesses

Phases 2e through 2j provide dedicated environments for complex vulnerability classes.

### Phase 2F: SSTI, OAuth, and File Upload
This lab verifies the `hunt-ssti`, `hunt-oauth`, and `hunt-file-upload` skills.
*   **SSTI**: Uses `render_template_string` in Flask to allow Jinja2 class-walker RCE [docs/verification/phase2f-lab/app.py:36-45]().
*   **OAuth**: Implements `redirect_uri` validation using a prefix-match flaw (`startswith()`) [docs/verification/phase2f-lab/app.py:80-83]().
*   **File Upload**: Implements a case-sensitive extension blocklist that ignores multi-extension files [docs/verification/phase2f-lab/app.py:142-149]().

### Phase 2G: SAML, MFA, and XXE
*   **SAML**: A minimal Service Provider (SP) that accepts unsigned assertions (Signature Stripping) and is vulnerable to NameID comment injection [docs/verification/phase2g-lab/app.py:49-91]().
*   **MFA**: A `/2fa/verify` endpoint with no rate-limiting or lockout, allowing a 6-digit OTP to be brute-forced in ~5 minutes [docs/verification/phase2g-lab/app.py:127-149]().
*   **XXE**: An `lxml` parser with `resolve_entities=True` [docs/verification/phase2g-lab/app.py:163-180]().

### Phase 2I: LLM-AI & ATO Chains
*   **Mock LLM**: A deterministic pattern-matcher mimicking LLM instruction-following. It reveals its `SYSTEM_PROMPT` or executes `fetch_url` tools when prompted with "ignore previous instructions" [docs/verification/phase2i-lab/app.py:34-107]().
*   **ATO**: Chains a Host-header injection in `/password-reset` with a silent email change in `/change-email` [docs/verification/phase2i-lab/app.py:156-190]().

### Phase 2J: Cloud & LocalStack
Uses **LocalStack 3.0** to simulate AWS S3 and IAM. It verifies the transition from an anonymous S3 bucket leak to credential extraction and subsequent `sts assume-role` escalation [docs/verification/phase2j-cloud-localstack.md:7-42]().

Sources: [docs/verification/phase2f-ssti-oauth-fileupload.md:9-13](), [docs/verification/phase2g-saml-mfa-xxe.md:9-13](), [docs/verification/phase2i-llm-ato.md:9-15](), [docs/verification/phase2j-cloud-localstack.md:51-118]()

---

## Phase 3: Browser Execution Harness (Playwright)

Phase 3 introduces a Playwright-based harness to verify that server-side flaws are actually exploitable in modern browsers.

### Implementation
The harness uses `harness.py` to drive a Chromium instance against `target_app.py`. This was notably used to correct "Attack B" in the OAuth verification: while the server accepted an `@` in the `redirect_uri`, the WHATWG URL parser in the browser prevented the auth code from leaving the legitimate domain [docs/verification/phase3-playwright-browser-execution.md:109-127]().

### Code-to-System Mapping
Title: Phase 3 Browser Verification Architecture
```mermaid
graph LR
    subgraph "Verification Code"
        H["harness.py"] -- "Executes" --> P["Playwright/Chromium"]
    end
    subgraph "Target Code Space"
        P -- "GET /oauth/authorize" --> T["target_app.py"]
        T -- "302 Redirect" --> P
    end
    subgraph "Skill Space"
        P -- "Validate Navigation" --> S["hunt-oauth"]
    end
```
Sources: [docs/verification/phase3-playwright-browser-execution.md:100-127](), [docs/verification/phase2f-ssti-oauth-fileupload.md:100-127]()

---

## Juice Shop Integration Test

The Juice Shop walkthrough serves as the end-to-end integration test for the entire stack against a realistic target.

### Verified Skill Mappings
| Skill | Juice Shop Endpoint | Vulnerability |
| :--- | :--- | :--- |
| `hunt-idor` | `/rest/basket/{id}` | Access other users' carts [docs/verification/juice-shop-2026-05-15.md:61-99]() |
| `hunt-sqli` | `/rest/user/login` | Email field string concatenation [docs/verification/juice-shop-2026-05-15.md:109-160]() |
| `hunt-auth-bypass` | `/rest/user/change-password` | Missing current password check |
| `hunt-business-logic` | `/api/BasketItems/` | Negative quantities in checkout |

### Code Entity Space: Juice Shop SQLi
Title: Juice Shop SQLi Data Flow
```mermaid
sequenceDiagram
    participant A as Attacker (curl)
    participant R as routes/login.ts
    participant S as Sequelize.query()
    participant D as SQLite DB
    A->>R: POST /rest/user/login {"email": "admin'--"}
    R->>S: Template String: `SELECT * FROM Users WHERE email = 'admin'--' ...`
    S->>D: Executed Query (Password check commented out)
    D-->>R: Returns Admin User Object
    R-->>A: 200 OK + JWT (Role: admin)
```
Sources: [docs/verification/juice-shop-2026-05-15.md:125-159]()

---

# Page: CVE Coverage Tracking & Automation

# CVE Coverage Tracking & Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/automation/cve-refresh.yml.template](docs/automation/cve-refresh.yml.template)
- [docs/cve-coverage.md](docs/cve-coverage.md)
- [docs/disclosed-reports/hunt-rce.md](docs/disclosed-reports/hunt-rce.md)
- [docs/verification/apache-cve-2021-41773.md](docs/verification/apache-cve-2021-41773.md)
- [docs/verification/jenkins-cve-2024-23897.md](docs/verification/jenkins-cve-2024-23897.md)
- [docs/verification/spring-cve-2022-22963.md](docs/verification/spring-cve-2022-22963.md)
- [scripts/refresh-cve-index.py](scripts/refresh-cve-index.py)
- [skills/hunt-rce/SKILL.md](skills/hunt-rce/SKILL.md)

</details>



This page documents the automated systems used by Claude-BugHunter to ensure its vulnerability pattern library remains current with real-world exploitation trends. The system focuses on tracking the **CISA Known Exploited Vulnerabilities (KEV)** catalog, identifying coverage gaps in the `hunt-*` skill stack, and managing the lifecycle of adding new CVE-specific detection and exploitation logic.

## Overview of the CVE Pipeline

Claude-BugHunter maintains a high-fidelity mapping between its generic vulnerability skills (e.g., `hunt-rce`, `hunt-ssrf`) and specific, high-impact CVEs found in enterprise software. This is achieved through a three-part automation loop:

1.  **Detection**: The `refresh-cve-index.py` script fetches the latest CISA KEV feed and filters it for in-scope enterprise vendors [scripts/refresh-cve-index.py:28-53]().
2.  **Gap Analysis**: The script greps the repository's `skills/` and `docs/disclosed-reports/` directories to find existing CVE references [scripts/refresh-cve-index.py:73-84]().
3.  **Remediation**: A GitHub Action workflow runs this analysis weekly, opening tracking issues for any newly identified gaps [docs/automation/cve-refresh.yml.template:9-12]().

### Data Flow: CISA KEV to Skill Stack

The following diagram illustrates how external threat intelligence is transformed into actionable hunt skills.

**CVE Intelligence Integration Flow**
```mermaid
graph TD
    subgraph "External Intelligence"
        CISA["CISA KEV JSON Feed"]
    end

    subgraph "Automation Layer (scripts/)"
        REFRESH["refresh-cve-index.py"]
        FETCH["fetch_kev()"]
        FILTER["in_scope() Filter"]
        GREP["find_indexed_cves()"]
    end

    subgraph "Code Entity Space"
        SKILLS["skills/hunt-*/SKILL.md"]
        REPORTS["docs/disclosed-reports/*.md"]
        ISSUE["GitHub Tracking Issue"]
    end

    CISA --> FETCH
    FETCH --> FILTER
    FILTER --> REFRESH
    GREP -- "Regex Search" --> SKILLS
    GREP -- "Regex Search" --> REPORTS
    REFRESH -- "Diff Results" --> GREP
    REFRESH -- "Gaps Detected" --> ISSUE
```
Sources: [scripts/refresh-cve-index.py:24-106](), [docs/automation/cve-refresh.yml.template:30-88]()

---

## The `refresh-cve-index.py` Script

The `refresh-cve-index.py` script is the core engine for coverage tracking. It performs vendor-aware filtering to ensure the hunt stack focuses on actionable, enterprise-grade targets rather than out-of-scope assets like mobile OS or browser internals.

### Key Logic and Filtering
- **In-Scope Vendors**: The script maintains a whitelist of 24+ enterprise vendors, including Microsoft, Cisco, VMware, and F5 [scripts/refresh-cve-index.py:28-53]().
- **Out-of-Scope Exclusion**: It explicitly ignores vendors like Google (Android/Chrome), Apple, and Mozilla to keep the focus on server-side and infrastructure targets [scripts/refresh-cve-index.py:57-60]().
- **Fuzzy Product Matching**: If a vendor is not explicitly listed, the `in_scope()` function performs a fuzzy match against a list of common high-value products like `vcenter`, `netscaler`, and `fortigate` [scripts/refresh-cve-index.py:93-106]().

### Indexing Mechanism
The script uses a regex pattern `CVE-\d{4}-\d{4,7}` to scan the entire repository [scripts/refresh-cve-index.py:75](). A CVE is considered "indexed" if its ID appears in any `.md` file within the `skills/` or `docs/disclosed-reports/` directories [scripts/refresh-cve-index.py:77-78]().

Sources: [scripts/refresh-cve-index.py:15-109]()

---

## Weekly Automation & Issue Management

The `cve-refresh.yml` GitHub Actions workflow automates the gap analysis process to ensure the repository does not fall behind the "attacker's curve."

### Workflow Configuration
- **Schedule**: Runs every Monday at 14:00 UTC [docs/automation/cve-refresh.yml.template:12]().
- **Lookback Window**: Defaults to a 90-day lookback for the weekly refresh to prioritize recent exploitation [docs/automation/cve-refresh.yml.template:34]().
- **Issue Lifecycle**: 
    - If gaps are found, the workflow uses `github-script` to search for an existing open issue titled "CISA KEV coverage gaps — weekly refresh" [docs/automation/cve-refresh.yml.template:53-70]().
    - If an issue exists, it is updated with the latest gap report [docs/automation/cve-refresh.yml.template:72-77]().
    - If no issue exists, a new one is created with the `cve-coverage` label [docs/automation/cve-refresh.yml.template:80-86]().

**GitHub Actions Automation Logic**
```mermaid
flowchart TD
    START["Cron: Monday 14:00 UTC"] --> RUN_SCRIPT["Run refresh-cve-index.py --days 90"]
    RUN_SCRIPT --> CHECK_EXIT{"Gaps Found?"}
    
    CHECK_EXIT -- "No (Exit 0)" --> END["Finish (No Action)"]
    CHECK_EXIT -- "Yes (Exit 1)" --> FIND_ISSUE["Search for 'cve-coverage' label"]
    
    FIND_ISSUE --> ISSUE_EXISTS{"Issue Exists?"}
    ISSUE_EXISTS -- "Yes" --> UPDATE["Update existing issue body"]
    ISSUE_EXISTS -- "No" --> CREATE["Create new Tracking Issue"]
    
    UPDATE --> END
    CREATE --> END
```
Sources: [docs/automation/cve-refresh.yml.template:9-88]()

---

## Closing Coverage Gaps

When a gap is identified (e.g., a new Microsoft Exchange or SharePoint RCE), the system requires two specific updates to consider the CVE "covered."

### 1. Pattern Library Entry
A detailed entry must be added to the relevant file in `docs/disclosed-reports/`. This serves as the "Operator-grade reference" [docs/disclosed-reports/hunt-rce.md:3](). It should include:
- **Source/CVE ID**: Clear citation of the vulnerability [docs/disclosed-reports/hunt-rce.md:9]().
- **Pattern Shape**: Description of the technical primitive (e.g., "JNDI lookup substitution") [docs/disclosed-reports/hunt-rce.md:11]().
- **Key Trick**: Specific operator knowledge required to trigger the bug [docs/disclosed-reports/hunt-rce.md:12]().

### 2. Skill Summary
The corresponding `SKILL.md` file in the `skills/` directory must be updated with detection and payload patterns. For example, adding an Apache traversal pattern involves updating `skills/hunt-rce/SKILL.md` with:
- **Version Fingerprints**: Specific `Server` header values to look for [skills/hunt-rce/SKILL.md:124-129]().
- **Exploit Payloads**: Verifiable `curl` commands for file-read and RCE [skills/hunt-rce/SKILL.md:131-142]().

### Current Coverage Status
As of the current snapshot, the repository indexes **91 CVE IDs** [docs/cve-coverage.md:12](). The `docs/cve-coverage.md` file provides a live look at the top 30 in-scope CVEs that are not yet indexed, sorted by the date they were added to the KEV catalog [docs/cve-coverage.md:20-53]().

Sources: [docs/disclosed-reports/hunt-rce.md:1-40](), [skills/hunt-rce/SKILL.md:117-145](), [docs/cve-coverage.md:1-55]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALL.md](INSTALL.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [USAGE.md](USAGE.md)
- [assets/architecture-overview.svg](assets/architecture-overview.svg)
- [assets/banner.png](assets/banner.png)
- [assets/banner.svg](assets/banner.svg)
- [assets/capability-map.svg](assets/capability-map.svg)
- [assets/engagement-flow.svg](assets/engagement-flow.svg)
- [docs/architecture.md](docs/architecture.md)
- [docs/cbh-cli.md](docs/cbh-cli.md)
- [docs/disclosed-reports/hunt-idor.md](docs/disclosed-reports/hunt-idor.md)
- [docs/disclosed-reports/hunt-oauth.md](docs/disclosed-reports/hunt-oauth.md)
- [docs/disclosed-reports/hunt-rce.md](docs/disclosed-reports/hunt-rce.md)
- [docs/disclosed-reports/hunt-ssrf.md](docs/disclosed-reports/hunt-ssrf.md)
- [docs/disclosed-reports/hunt-xss.md](docs/disclosed-reports/hunt-xss.md)
- [docs/verification/apache-cve-2021-41773.md](docs/verification/apache-cve-2021-41773.md)
- [docs/verification/jenkins-cve-2024-23897.md](docs/verification/jenkins-cve-2024-23897.md)
- [docs/verification/spring-cve-2022-22963.md](docs/verification/spring-cve-2022-22963.md)
- [scripts/cbh.py](scripts/cbh.py)
- [scripts/install-community-skills.sh](scripts/install-community-skills.sh)
- [skills/bb-methodology/SKILL.md](skills/bb-methodology/SKILL.md)
- [skills/bug-bounty/SKILL.md](skills/bug-bounty/SKILL.md)
- [skills/cloud-iam-deep/SKILL.md](skills/cloud-iam-deep/SKILL.md)
- [skills/evidence-hygiene/SKILL.md](skills/evidence-hygiene/SKILL.md)
- [skills/hunt-aspnet/SKILL.md](skills/hunt-aspnet/SKILL.md)
- [skills/hunt-rce/SKILL.md](skills/hunt-rce/SKILL.md)
- [skills/m365-entra-attack/SKILL.md](skills/m365-entra-attack/SKILL.md)
- [skills/meme-coin-audit/SKILL.md](skills/meme-coin-audit/SKILL.md)
- [skills/mid-engagement-ir-detection/SKILL.md](skills/mid-engagement-ir-detection/SKILL.md)
- [skills/offensive-osint/SKILL.md](skills/offensive-osint/SKILL.md)
- [skills/okta-attack/SKILL.md](skills/okta-attack/SKILL.md)
- [skills/redteam-mindset/SKILL.md](skills/redteam-mindset/SKILL.md)
- [skills/redteam-report-template/SKILL.md](skills/redteam-report-template/SKILL.md)
- [skills/report-writing/SKILL.md](skills/report-writing/SKILL.md)
- [skills/security-arsenal/SKILL.md](skills/security-arsenal/SKILL.md)
- [skills/supply-chain-attack-recon/SKILL.md](skills/supply-chain-attack-recon/SKILL.md)
- [skills/triage-validation/SKILL.md](skills/triage-validation/SKILL.md)
- [skills/vmware-vcenter-attack/SKILL.md](skills/vmware-vcenter-attack/SKILL.md)
- [skills/web3-audit/SKILL.md](skills/web3-audit/SKILL.md)

</details>



This page provides definitions for the specialized terminology, technical jargon, and domain-specific concepts used within the **Claude-BugHunter** codebase. Each entry is mapped to its implementation in the skills system, CLI tools, or automation scripts.

## Core Concepts & Jargon

### 7-Question Gate
A rigorous binary validation framework used to filter out false positives before report generation. Each finding must pass all seven criteria (e.g., in-scope, real-world impact, non-privileged access) or it is "Killed."
*   **Implementation:** [skills/triage-validation/SKILL.md:118-128]()
*   **CLI Command:** `cbh triage <finding.md>` [scripts/cbh.py:152-155]()

### 6-Phase Pipeline
The standard engagement workflow followed by the bundle: **SCOPE** → **RECON** → **HUNT** → **VALIDATE** → **CAPTURE** → **REPORT**.
*   **Definition:** [docs/architecture.md:3-23]()
*   **Orchestration:** [skills/bb-methodology/SKILL.md:17-20]()

### Auto-Triggering
The mechanism where Claude Code automatically loads relevant skills based on the user's natural language input (e.g., mentioning "redirect parameters" triggers `hunt-ssrf`).
*   **Logic:** [README.md:56-57](), [docs/architecture.md:84-86]()

### Branched Outcomes
The four possible results of the Triage phase: **PASS** (Ready to report), **KILL** (False positive/Out of scope), **DOWNGRADE** (Low impact), or **CHAIN-REQUIRED** (Needs escalation).
*   **Definition:** [docs/architecture.md:21-23]()
*   **Logic:** [scripts/cbh.py:13-15]()

### Evidence Hygiene
The protocol for sanitizing screenshots and logs, including PII redaction, cookie masking, and HAR file scrubbing.
*   **Implementation:** [skills/evidence-hygiene/SKILL.md:1-5]()
*   **Protocol:** [docs/architecture.md:136-140]()

---

## Technical Components

### Burp MCP
A Model Context Protocol server that bridges Claude Code to Burp Suite Professional, allowing the LLM to read proxy history and send requests to Repeater.
*   **Setup:** [INSTALL.md:51-64]()
*   **Integration:** [docs/cbh-cli.md:78-90]()

### cbh CLI
The Python-based deterministic runner used for non-LLM tasks like bulk reconnaissance and pattern-based URL classification.
*   **Source:** [scripts/cbh.py:1-26]()
*   **Subcommands:** `recon`, `classify`, `triage`, `report` [scripts/cbh.py:8-17]()

### Hunt Skills
A collection of 27+ vulnerability-specific modules (e.g., `hunt-rce`, `hunt-sqli`) containing patterns derived from over 681 disclosed HackerOne reports.
*   **Inventory:** [docs/architecture.md:62-79]()
*   **Example (RCE):** [skills/hunt-rce/SKILL.md:2-6]()

### Skill Frontmatter
YAML metadata at the top of each `SKILL.md` file defining the skill's name, description, and source counts, used by Claude to index the capability.
*   **Structure:** [skills/hunt-rce/SKILL.md:1-6]()

---

## Architecture Diagrams

### Natural Language to Code Entity Mapping
The following diagram illustrates how user intent in "Natural Language Space" maps to specific code entities and files within the "Code Entity Space."

**Intent-to-Entity Bridge**
```mermaid
graph TD
    subgraph "Natural Language Space (User Prompt)"
        P1["'I want to start a new target'"]
        P2["'Is this URL vulnerable to RCE?'"]
        P3["'Validate this finding'"]
    end

    subgraph "Code Entity Space (System Logic)"
        S1["/hunt command"]
        S2["cbh classify"]
        S3["7-Question Gate"]
    end

    subgraph "Filesystem / Implementation"
        F1["scripts/hunt.sh"]
        F2["scripts/cbh.py"]
        F3["skills/triage-validation/SKILL.md"]
    end

    P1 --> S1 --> F1
    P2 --> S2 --> F2
    P3 --> S3 --> F3
```
**Sources:** [README.md:58-99](), [scripts/cbh.py:5-17](), [docs/architecture.md:108-115]()

### System Data Flow
This diagram tracks the flow of data from reconnaissance through to the final report, identifying the code symbols responsible for each transformation.

**Engagement Data Flow**
```mermaid
graph LR
    subgraph "Discovery"
        D1["Target Domain"] -->|"cbh_recon"| D2["RECON_SUMMARY.md"]
    end

    subgraph "Analysis"
        D2 -->|"cbh_classify"| A1["Matched hunt-* Skills"]
        A1 -->|"Claude LLM"| A2["Finding Draft (.md)"]
    end

    subgraph "Gatekeeping"
        A2 -->|"cbh_triage"| G1{7-Question Gate}
        G1 -->|"PASS"| R1["Final Report"]
        G1 -->|"KILL"| G2["Archive"]
    end

    subgraph "Entities"
        D1-."scripts/cbh.py:recon_subdomains_via_crtsh"
        A1-."scripts/cbh.py:SKILLS_DIR"
        G1-."skills/triage-validation/SKILL.md"
    end
```
**Sources:** [scripts/cbh.py:155-172](), [docs/cbh-cli.md:108-126](), [docs/architecture.md:118-128]()

---

## Domain Terms Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Crown Jewel** | High-value assets (e.g., CI/CD, Admin Consoles) that yield Critical RCE. | [skills/hunt-rce/SKILL.md:8-10]() |
| **Gadget Chain** | A sequence of method calls in Java/PHP used to achieve RCE during deserialization. | [docs/disclosed-reports/hunt-rce.md:22-25]() |
| **IMDS** | Instance Metadata Service (AWS/GCP/Azure); a primary target for SSRF escalation. | [docs/disclosed-reports/hunt-rce.md:15-20]() |
| **OOB Callback** | Out-of-band signals (DNS/HTTP) used to verify blind vulnerabilities. | [skills/hunt-rce/SKILL.md:95-96]() |
| **VRT** | Vulnerability Rating Taxonomy; used to map bugs to severity and categories. | [README.md:17-20](), [docs/architecture.md:144-146]() |
| **Never-Submit List** | A list of low-impact findings (e.g., missing headers) that must be ignored. | [docs/architecture.md:114-126]() |
| **Red-Team Mindset** | A mode focused on operational discipline, IR detection, and stealth. | [skills/redteam-mindset/SKILL.md:1-5]() |

**Sources:** [README.md:17-20](), [docs/architecture.md:108-146](), [skills/hunt-rce/SKILL.md:8-106](), [docs/disclosed-reports/hunt-rce.md:15-25]()