<!-- source: DeepWiki mcp.deepwiki.com · repo elementalsouls/Claude-BugHunter · page 8 Triage, Validation & Evidence Hygiene · fetched 2026-12-01 -->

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

