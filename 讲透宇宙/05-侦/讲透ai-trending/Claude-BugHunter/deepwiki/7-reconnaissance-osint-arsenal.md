<!-- source: DeepWiki mcp.deepwiki.com · repo elementalsouls/Claude-BugHunter · page 7 Reconnaissance & OSINT Arsenal · fetched 2026-12-01 -->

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

