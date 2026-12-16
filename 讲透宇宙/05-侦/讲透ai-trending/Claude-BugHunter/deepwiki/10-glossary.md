<!-- source: DeepWiki mcp.deepwiki.com · repo elementalsouls/Claude-BugHunter · page 10 Glossary · fetched 2026-12-01 -->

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