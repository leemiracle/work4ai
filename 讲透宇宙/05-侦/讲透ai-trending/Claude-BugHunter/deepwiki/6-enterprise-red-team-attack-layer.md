<!-- source: DeepWiki mcp.deepwiki.com · repo elementalsouls/Claude-BugHunter · page 6 Enterprise & Red Team Attack Layer · fetched 2026-12-01 -->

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

