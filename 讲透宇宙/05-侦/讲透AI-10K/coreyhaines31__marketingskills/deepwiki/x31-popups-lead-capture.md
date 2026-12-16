<!-- source: DeepWiki mcp.deepwiki.com · repo coreyhaines31/marketingskills · extra page Popups & Lead Capture · fetched 2026-11-19 -->

# Popups & Lead Capture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/lead-magnets/SKILL.md](skills/lead-magnets/SKILL.md)
- [skills/lead-magnets/evals/evals.json](skills/lead-magnets/evals/evals.json)
- [skills/lead-magnets/references/content-to-skill-corpus-design.md](skills/lead-magnets/references/content-to-skill-corpus-design.md)
- [skills/lead-magnets/references/content-to-skill-release.md](skills/lead-magnets/references/content-to-skill-release.md)
- [skills/lead-magnets/references/content-to-skill.md](skills/lead-magnets/references/content-to-skill.md)
- [skills/popups/SKILL.md](skills/popups/SKILL.md)

</details>



This page documents the popups (`skills/popups/`) and lead-magnets (`skills/lead-magnets/`) skills, covering overlay triggers, frequency capping, accessibility requirements, lead magnet formats, and content-to-skill packaging references.

## System Overview

The popups and lead capture system bridges strategic content packaging with high-conversion UI touchpoints. It operates via the standard three-tier architecture, beginning by reading `.agents/product-marketing.md` before applying conversion principles.

### Data Flow and Integration

| Step | Action | Entity / Reference |
| :--- | :--- | :--- |
| 1 | **Context Ingestion** | Reads `.agents/product-marketing.md` for ICP and positioning [skills/popups/SKILL.md:14-15](), [skills/lead-magnets/SKILL.md:14-15]() |
| 2 | **Asset Assessment** | Evaluates current lead-gen channels, traffic context, and existing content assets [skills/popups/SKILL.md:17-38](), [skills/lead-magnets/SKILL.md:17-38]() |
| 3 | **Strategy Selection** | Maps business goals to trigger strategies or lead magnet formats [skills/popups/SKILL.md:61-97](), [skills/lead-magnets/SKILL.md:69-84]() |
| 4 | **Implementation** | Generates copy formulas, design specs, frequency rules, or agent skills [skills/popups/SKILL.md:170-251](), [skills/lead-magnets/references/content-to-skill.md:1-91]() |

Sources: [skills/popups/SKILL.md:1-97](), [skills/lead-magnets/SKILL.md:1-88]()

---

## Trigger Logic and Implementation

Choosing the correct trigger mechanism balances conversion rate (CVR) against user bounce rate and annoyance.

### Trigger Matrix

| Trigger Type | Technical Implementation Logic | Best Use Case |
| :--- | :--- | :--- |
| **Time-Based** | Show after 30-60 seconds of active session (avoiding immediate 5s triggers) [skills/popups/SKILL.md:63-66]() | General site visitors |
| **Scroll-Based** | Trigger at 25-50% scroll depth to indicate content engagement [skills/popups/SKILL.md:68-71]() | Blog posts, long-form content |
| **Exit Intent** | Detect cursor movement toward browser chrome or close button [skills/popups/SKILL.md:74-77]() | E-commerce, lead generation |
| **Click-Triggered** | User-initiated (button/link click); has zero annoyance factor [skills/popups/SKILL.md:80-84]() | Lead magnets, gated content |
| **Session-Based** | Trigger after X page views or specific high-intent pages [skills/popups/SKILL.md:86-96]() | Comparison/Pricing pages |

### Trigger Workflow Diagram

```mermaid
graph TD
    subgraph "Natural Language Intent Space"
        NL1["'They are leaving'"]
        NL2["'They are reading'"]
        NL3["'They just arrived'"]
        NL4["'They clicked a button'"]
    end

    subgraph "Code Entity Space: Trigger Strategies (skills/popups/SKILL.md)"
        TS1["'Exit Intent Strategy' [Line 74]"]
        TS2["'Scroll-Based Strategy' [Line 68]"]
        TS3["'Time-Based Strategy' [Line 63]"]
        TS4["'Click-Triggered Strategy' [Line 80]"]
    end

    NL1 --> TS1
    NL2 --> TS2
    NL3 --> TS3
    NL4 --> TS4

    TS1 --> R1["Mobile Alternative: Scroll Up/Back [Line 78]"]
    TS2 --> R2["Typical: 25-50% Depth [Line 69]"]
    TS3 --> R3["Recommended: 30-60s Delay [Line 65]"]
```

Sources: [skills/popups/SKILL.md:61-97]()

---

## Popup Types & Technical Constraints

### Frequency Capping & Rules
To prevent fatigue, the system enforces strict capping:
* **Session Limits**: Maximum once per session [skills/popups/SKILL.md:234]().
* **Persistence**: Use `localStorage` or cookies to remember dismissals for 7–30 days [skills/popups/SKILL.md:235-236]().
* **Mobile Optimization**: On mobile devices where exit-intent cannot be tracked via hover, bottom slide-ups and touch-friendly targets (44px+) are utilized [skills/popups/SKILL.md:190-196]().

Sources: [skills/popups/SKILL.md:190-196](), [skills/popups/SKILL.md:231-236]()

---

## Lead Magnet Formats & Strategy

The `lead-magnets` skill classifies offers by effort, time to create, and funnel stage [skills/lead-magnets/SKILL.md:69-84]().

### Lead Magnet Matrix

| Type | Best For | Effort | Time to Create | Reference |
| :--- | :--- | :--- | :--- | :--- |
| **Checklist** | Quick wins, process steps | Low | 1-2 hours | [skills/lead-magnets/SKILL.md:73]() |
| **Cheat sheet** | Reference material, shortcuts | Low | 2-4 hours | [skills/lead-magnets/SKILL.md:74]() |
| **Template** (doc/spreadsheet/Notion) | Repeatable processes, workflows | Low-Med | 2-8 hours | [skills/lead-magnets/SKILL.md:75]() |
| **Swipe file** | Inspiration, examples | Medium | 4-8 hours | [skills/lead-magnets/SKILL.md:76]() |
| **Ebook/guide** | Deep education, authority | High | 1-3 weeks | [skills/lead-magnets/SKILL.md:77]() |
| **Mini-course** (email/video) | Education + nurture/personality | Med-High | 1-4 weeks | [skills/lead-magnets/SKILL.md:78-79]() |

Sources: [skills/lead-magnets/SKILL.md:69-84]()

---

## Content-to-Skill Lead Magnets

An advanced lead magnet format supported by the repository is packaging an owned course, webinar series, podcast, or newsletter archive as an installable agent skill (`skills/lead-magnets/references/content-to-skill.md`) [skills/lead-magnets/references/content-to-skill.md:1-3]().

### Content-to-Skill Architecture

```mermaid
graph TD
    subgraph "Source Material"
        SR["Source Register [content-to-skill-corpus-design.md:3]"]
        TR["Transcripts / Audio / Video [content-to-skill.md:4]"]
    end

    subgraph "Two-Layer Agent Skill Artifact"
        LL["Lesson Layer: Frameworks & Tactics [content-to-skill.md:39]"]
        RL["Reference Layer: Verbatim Excerpts & Locators [content-to-skill.md:40]"]
    end

    subgraph "Distribution & Evaluation"
        PK["Target Packaging: ZIP / Claude Upload [content-to-skill-release.md:23-26]"]
        EV["Pilot Evaluation Protocol [content-to-skill-release.md:33-48]"]
    end

    SR --> TR
    TR --> LL
    TR --> RL
    LL --> PK
    RL --> PK
    PK --> EV
```

Key files involved in content-to-skill packaging:
* `skills/lead-magnets/references/content-to-skill.md` — Core guide for transforming static content into executable agent skills [skills/lead-magnets/references/content-to-skill.md:1-91]().
* `skills/lead-magnets/references/content-to-skill-corpus-design.md` — Source register and claim record specification [skills/lead-magnets/references/content-to-skill-corpus-design.md:1-89]().
* `skills/lead-magnets/references/content-to-skill-release.md` — Local artifact layout, packaging rules, and pilot evaluation rubric [skills/lead-magnets/references/content-to-skill-release.md:1-71]().

Sources: [skills/lead-magnets/references/content-to-skill.md:1-91](), [skills/lead-magnets/references/content-to-skill-corpus-design.md:1-89](), [skills/lead-magnets/references/content-to-skill-release.md:1-71]()

---

