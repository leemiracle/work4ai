<!-- source: DeepWiki mcp.deepwiki.com · repo elementalsouls/Claude-BugHunter · page 2 System Architecture · fetched 2026-12-01 -->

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

