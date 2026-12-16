<!-- source: DeepWiki mcp.deepwiki.com · repo elementalsouls/Claude-BugHunter · page 1 Overview · fetched 2026-12-01 -->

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

