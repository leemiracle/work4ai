<!-- source: DeepWiki mcp.deepwiki.com · repo career-ops-hq/career-ops · page 6 Interview & Offer Preparation · fetched 2026-11-19 -->

# Interview & Offer Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [invite-match.mjs](invite-match.mjs)
- [modes/_profile.template.md](modes/_profile.template.md)
- [modes/add.md](modes/add.md)
- [modes/interview-prep.md](modes/interview-prep.md)
- [modes/interview/debrief.md](modes/interview/debrief.md)
- [modes/interview/plan.md](modes/interview/plan.md)
- [modes/offer-prep.md](modes/offer-prep.md)
- [modes/pdf/hm-audit.md](modes/pdf/hm-audit.md)
- [modes/upskill.md](modes/upskill.md)
- [templates/restrictive-covenants.yml](templates/restrictive-covenants.yml)
- [tests/invite-match-data-root.test.mjs](tests/invite-match-data-root.test.mjs)
- [tests/merge-tracker-company-suffix.test.mjs](tests/merge-tracker-company-suffix.test.mjs)

</details>



This page covers the post-application lifecycle of a career-ops job search: preparing for structured interviews, reading employment contracts, negotiating offers, identifying aggregate skill gaps from rejection patterns, and assisting with application form filling. These subsystems transform raw data—such as recruiter emails, transcripts, PDFs, and tracker history—into actionable career intelligence [modes/interview-prep.md:1-16](), [modes/offer-prep.md:1-10](), [modes/upskill.md:1-7]().

Sources: [modes/interview-prep.md:1-16](), [modes/offer-prep.md:1-10](), [modes/upskill.md:1-7]()

## 6.1 Interview Preparation Modes
The interview preparation system provides company-specific intelligence and structured session management [modes/interview-prep.md:1-4](). It bridges the gap between a candidate's CV and the specific expectations of a hiring panel using specialized markdown modes and utilities.

*   **Intelligence Gathering:** `modes/interview-prep.md` performs research into company salary ranges (via Levels.fyi/Glassdoor) and interview processes [modes/interview-prep.md:72-79](). It cross-references coffee chat notes to corroborate or contradict job description signals [modes/interview-prep.md:17-39]().
*   **Planning:** `modes/interview/plan.md` builds time-blocked preparation schedules based on identified gaps [modes/interview/plan.md:1-4](). It uses `salary-gap.mjs` to retrieve prior stated compensation to ensure consistency across rounds [modes/interview/plan.md:17]().
*   **Debriefing & Red-Flags:** After an interview, `modes/interview/debrief.md` captures what was asked and updates the central story bank and question bank [modes/interview/debrief.md:1-5](). `invite-match.mjs` matches incoming calendar or rejection emails against tracker entries [invite-match.mjs:3-20]().

For deep technical details, implementation steps, and command references, see [Interview Preparation Modes](#6.1).

### Interview System Flow
The following diagram illustrates how interview sessions are planned and analyzed using code entities and natural language inputs.

```mermaid
graph TD
    subgraph "Natural Language Space"
        JD["Job Description Text"]
        Transcript["Session Transcript Text"]
    end

    subgraph "Code Entity Space"
        PLAN["modes/interview/plan.md"]
        DEBRIEF["modes/interview/debrief.md"]
        REDFLAG["modes/interview-redflag.md"]
        MATCH["invite-match.mjs"]
        PROT["templates/protected-grounds.yml"]
    end

    JD --> PLAN
    Transcript --> DEBRIEF
    DEBRIEF -->|"Saves sessions"| REDFLAG
    REDFLAG -->|"Reads jurisdiction data"| PROT
    JD -.->|"Fuzzy match invite"| MATCH
```
**Sources:** [modes/interview/plan.md:1-17](), [modes/interview/debrief.md:1-12](), [modes/interview-redflag.md:9-19](), [invite-match.mjs:3-20]()

Sources: [modes/interview-prep.md:1-79](), [modes/interview/plan.md:1-19](), [modes/interview/debrief.md:1-12](), [invite-match.mjs:3-34]()

## 6.2 Offer Negotiation & Upskill Analysis
Once an offer is received or an evaluation cycle concludes, the system pivots to contract analysis, compensation tracking, and aggregate skill gap detection [modes/offer-prep.md:1-5](), [modes/upskill.md:1-7]().

*   **Offer Preparation:** `modes/offer-prep.md` acts as a contract reading companion. It operates under strict "no-research" and "no-verdict" guards, routing legal questions to the user's lawyer [modes/offer-prep.md:11-30](). It utilizes `templates/restrictive-covenants.yml` to provide verified statutory context for non-compete clauses [templates/restrictive-covenants.yml:1-8]().
*   **Compensation Analysis:** `salary-gap.mjs` tracks desired, advertised, actual, and stated compensation observations across the pipeline [salary-gap.mjs:3-10]().
*   **Upskill Analysis:** `upskill.mjs` and `modes/upskill.md` aggregate skill gaps from all rejected or low-fit reports in the tracker [modes/upskill.md:3-7](). They generate gap heatmaps and web-searched learning plans for high-priority skills [modes/upskill.md:57-78]().

For detailed workflows, schema definitions, and script execution, see [Offer Negotiation & Upskill Analysis](#6.2).

### Offer & Upskill Data Pipeline
This diagram maps the compensation observations, restrictive covenant templates, and upskill gap analysis components.

```mermaid
graph LR
    subgraph "System Inputs"
        REPORTS["reports/*.md"]
        OBS["data/salary-observations.tsv"]
        COV["templates/restrictive-covenants.yml"]
    end

    subgraph "Logic & Analysis"
        SALARY["salary-gap.mjs"]
        OFFER["modes/offer-prep.md"]
        UPSKILL["upskill.mjs"]
    end

    subgraph "Outputs"
        HEATMAP["Skill-Gap Heatmap"]
        STATED["Stated Comp Log"]
    end

    REPORTS --> UPSKILL
    UPSKILL --> HEATMAP
    OBS --> SALARY
    SALARY --> STATED
    COV --> OFFER
    STATED -.->|"Reference"| OFFER
```
**Sources:** [salary-gap.mjs:3-10](), [modes/upskill.md:13-19](), [modes/offer-prep.md:74-80](), [templates/restrictive-covenants.yml:1-9]()

Sources: [modes/offer-prep.md:1-46](), [templates/restrictive-covenants.yml:1-59](), [salary-gap.mjs:1-28](), [modes/upskill.md:1-11]()

## 6.3 Application Form Filling (Apply Mode)
The `apply` mode assists in the transition from evaluation to application submission by managing artifacts, answering knockout questions, and interacting with Applicant Tracking Systems (ATS) [modes/apply.md]().

*   **Guardrails:** `modes/apply.md` enforces the "Never-Submits" rule—the system prepares form answers and payloads but never clicks the final submission button, strictly maintaining human-in-the-loop control.
*   **Artifact Preparation:** Scripts like `prepare-application.mjs` and `application-answers.mjs` organize answers to common form fields and candidate questions.
*   **Hiring Manager Audit:** As part of the PDF and tailoring workflow, `modes/pdf/hm-audit.md` dispatches an adversarial reviewer subagent to assess whether tailored CV bullets will pass human screening [modes/pdf/hm-audit.md:7-17]().

For implementation details, ATS autofill strategies, and configuration rules, see [Application Form Filling (Apply Mode)](#6.3).

Sources: [modes/apply.md](), [modes/pdf/hm-audit.md:1-17]()

---

### Subsystem Summary

| Mode / Script | Key File | Primary Responsibility |
| :--- | :--- | :--- |
| **Interview Prep** | `modes/interview-prep.md` | Researching company culture and interview processes [modes/interview-prep.md:1-16]() |
| **Interview Plan** | `modes/interview/plan.md` | Creating time-blocked study schedules [modes/interview/plan.md:3-4]() |
| **Invite Matcher** | `invite-match.mjs` | Fuzzy matching recruiter emails to tracker rows [invite-match.mjs:3-20]() |
| **Offer Prep** | `modes/offer-prep.md` | Plain-English contract reading and clause walkthroughs [modes/offer-prep.md:1-10]() |
| **Salary Gap** | `salary-gap.mjs` | Tracking compensation observations across funnel stages [salary-gap.mjs:3-10]() |
| **Upskill** | `modes/upskill.md` | Identifying aggregate missing skills from rejection history [modes/upskill.md:3-7]() |
| **HM Audit** | `modes/pdf/hm-audit.md` | Adversarial CV review subagent pass [modes/pdf/hm-audit.md:7-17]() |

**Sources:** [modes/interview-prep.md:1-16](), [modes/interview/plan.md:3-4](), [invite-match.mjs:3-20](), [modes/offer-prep.md:1-10](), [salary-gap.mjs:3-10](), [modes/upskill.md:3-7](), [modes/pdf/hm-audit.md:7-17]()

---

