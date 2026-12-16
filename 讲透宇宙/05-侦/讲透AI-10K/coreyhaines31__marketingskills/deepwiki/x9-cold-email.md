<!-- source: DeepWiki mcp.deepwiki.com · repo coreyhaines31/marketingskills · extra page Cold Email · fetched 2026-11-19 -->

# Cold Email

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/cold-email/SKILL.md](skills/cold-email/SKILL.md)
- [skills/cold-email/references/benchmarks.md](skills/cold-email/references/benchmarks.md)
- [skills/cold-email/references/follow-up-sequences.md](skills/cold-email/references/follow-up-sequences.md)
- [skills/cold-email/references/frameworks.md](skills/cold-email/references/frameworks.md)
- [skills/cold-email/references/linkedin-outreach.md](skills/cold-email/references/linkedin-outreach.md)
- [skills/cold-email/references/multichannel-cadence.md](skills/cold-email/references/multichannel-cadence.md)
- [skills/cold-email/references/outbound-plays.md](skills/cold-email/references/outbound-plays.md)
- [skills/cold-email/references/personalization.md](skills/cold-email/references/personalization.md)
- [skills/cold-email/references/reply-handling.md](skills/cold-email/references/reply-handling.md)
- [skills/cold-email/references/subject-lines.md](skills/cold-email/references/subject-lines.md)
- [skills/prospecting/SKILL.md](skills/prospecting/SKILL.md)
- [skills/prospecting/references/account-research.md](skills/prospecting/references/account-research.md)
- [skills/prospecting/references/signal-plays.md](skills/prospecting/references/signal-plays.md)
- [skills/prospecting/references/sourcing-and-enrichment.md](skills/prospecting/references/sourcing-and-enrichment.md)
- [skills/revops/SKILL.md](skills/revops/SKILL.md)
- [skills/revops/references/automation-playbooks.md](skills/revops/references/automation-playbooks.md)
- [skills/revops/references/lifecycle-definitions.md](skills/revops/references/lifecycle-definitions.md)
- [skills/sales-enablement/SKILL.md](skills/sales-enablement/SKILL.md)
- [skills/sales-enablement/references/cold-call-scripts.md](skills/sales-enablement/references/cold-call-scripts.md)

</details>



## Purpose and Scope

The `cold-email` skill provides AI agents with expert knowledge for writing B2B cold outreach emails, managing follow-up sequences, establishing deliverability safeguards, coordinating multichannel cadences, and handling replies. 

The skill is optimized for B2B sales development representatives (SDRs), founders, and technical marketers. It emphasizes human-sounding, peer-level copy over template-based approaches, supported by performance benchmarks, structured frameworks, and rigorous sending infrastructure.

For prospecting list building and verification, see [Prospecting](4.9.3). For lifecycle email automation, see [Email Sequences](4.4.2). For call scripts and sales collateral, see [Sales Enablement](4.9.1).

Sources: [skills/cold-email/SKILL.md:1-6](), [skills/prospecting/SKILL.md:1-3](), [skills/sales-enablement/SKILL.md:1-3]()

---

## System Architecture & Data Flow

The `cold-email` skill operates as part of the outreach ecosystem, bridging natural language generation with execution and tracking tools.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace (Skills)"
        COLD["cold-email skill (SKILL.md)" ]
        PMC[".agents/product-marketing.md" ]
        PROSPECTING["prospecting skill (SKILL.md)" ]
    end

    subgraph "KnowledgeReferenceSpace (Data)"
        PERS["personalization.md (4-Level System)" ]
        SUBJ["subject-lines.md (2-4 Word Rule)" ]
        FOLLOW["follow-up-sequences.md (Angle Rotation)" ]
        FRAME["frameworks.md (11 Copy Patterns)" ]
    end

    subgraph "CodeEntitySpace (Tools)"
        RESEND["tools/resend.js (send, domains)" ]
        SG["tools/sendgrid.js (send, campaigns)" ]
        APOLLO["tools/apollo.js (enrichment)" ]
        LEMLIST["lemlist CLI (sequencing)" ]
    end

    COLD -->|"Reads product context"| PMC
    COLD -.->|"References"| PERS
    COLD -.->|"References"| SUBJ
    COLD -.->|"References"| FOLLOW
    COLD -.->|"References"| FRAME

    COLD -->|"Formats payload for"| RESEND
    COLD -->|"Formats payload for"| SG
    COLD -->|"Executes sequence via"| LEMLIST
    PROSPECTING -->|"Feeds verified leads"| COLD
    APOLLO -->|"Provides data to"| PROSPECTING
```

**Skill Integration**: The skill triggers on mentions of "cold email," "outbound," "follow-up sequence," "deliverability," or "inbox warmup" [skills/cold-email/SKILL.md:3-3](). It automatically inspects `.agents/product-marketing.md` for core messaging context before drafting [skills/cold-email/SKILL.md:14-15]().

Sources: [skills/cold-email/SKILL.md:1-6](), [skills/cold-email/SKILL.md:12-15](), [skills/prospecting/SKILL.md:1-6]()

---

## The Personalization System

Outreach personalization is structured into a 4-level system documented in `personalization.md`, balancing research investment against operational scale.

| Level | Type | Implementation | Impact |
| :--- | :--- | :--- | :--- |
| **Level 1** | Basic | Merge tags: `{{firstName}}`, `{{company}}`, `{{jobTitle}}` | Minimal lift (~5%) |
| **Level 2** | Industry | Segment-specific pain points and trends | Scalable baseline |
| **Level 3** | Role-level | Challenges specific to seniority (e.g., Head of Sales) | High relevance |
| **Level 4** | Individual | Timely observations (funding, posts, tech changes) | 50–250% lift |

Sources: [skills/cold-email/SKILL.md:39-43](), [skills/prospecting/references/account-research.md:1-12]()

---

## Subject Line Optimization

Subject lines are governed by the **Internal Camouflage Principle**, where external outreach mimics internal colleague communication [skills/cold-email/references/subject-lines.md:12-14]().

### Technical Constraints and Rules
*   **Length**: 2–4 words. 2-word subjects yield higher open rates than longer variants [skills/cold-email/references/subject-lines.md:5-9]().
*   **Casing**: All-lowercase is preferred to enhance perceived personal provenance [skills/cold-email/references/subject-lines.md:18-21]().
*   **Punctuation & Emojis**: Forbidden. Avoid exclamation marks, question marks, and emojis to maintain B2B professionalism [skills/cold-email/references/subject-lines.md:34-46]().
*   **Personalization**: Avoid `{{firstName}}` in subject lines, which reduces reply rates by 12% [skills/cold-email/references/subject-lines.md:26-28](). Use context instead (`{{painPoint}}`, `{{competitor}}`) [skills/cold-email/references/subject-lines.md:28-28]().

Sources: [skills/cold-email/references/subject-lines.md:1-53]()

---

## Follow-Up Sequence Architecture

Sequences span 3–5 total emails, increasing time gaps between touches while rotating angles to deliver fresh value [skills/cold-email/references/follow-up-sequences.md:1-40]().

```mermaid
graph TD
    T1["InitialEmail: Day 0 (Hook + Value + CTA)"]
    T2["FollowUp1: Day 3 (New Insight/Stat)"]
    T3["FollowUp2: Day 7-8 (Social Proof/Case Study)"]
    T4["FollowUp3: Day 14 (Industry Trend/Resource)"]
    T5["FollowUp4: Day 21-28 (Breakup Email)"]

    T1 --> T2 --> T3 --> T4 --> T5
    
    subgraph "BreakupLogic"
        B1["Acknowledge silence"]
        B2["Validate lack of interest"]
        B3["Final touch notice"]
        B4["1-2-3 zero-friction choice"]
    end
    
    T5 --- B1
```

**The Breakup Email**: Employs loss aversion and the 1-2-3 zero-friction response format (reply with 1 for interested, 2 for later, 3 for stop) [skills/cold-email/references/follow-up-sequences.md:42-65]().

Sources: [skills/cold-email/references/follow-up-sequences.md:1-81]()

---

## Deliverability & Infrastructure Guardrails

Copy performance is secondary to inbox placement. The skill enforces strict infrastructure rules before any campaign launch:

*   **Secondary Domains**: Send exclusively from secondary domains (never the primary corporate domain), fully configured with SPF, DKIM, and DMARC, and warmed for 3–4 weeks [skills/cold-email/SKILL.md:115-116]().
*   **List Verification**: Verify all contacts immediately before upload. Maintain hard bounce rates under 2% (ideally under 1%) with automated stop-loss thresholds [skills/prospecting/references/sourcing-and-enrichment.md:49-74]().
*   **Tracking Control**: Turn off automated open and click tracking to prevent ISP filtering; measure success entirely via reply rates [skills/cold-email/SKILL.md:118-118]().
*   **Compliance**: Include a plain-text opt-out line and physical postal address in every message [skills/cold-email/SKILL.md:119-119]().

Sources: [skills/cold-email/SKILL.md:113-122](), [skills/prospecting/references/sourcing-and-enrichment.md:49-74]()

---

## Multichannel Cadence & Outbound Plays

Modern outbound orchestrates multiple touchpoints across email, phone, and social channels, governed by strict cross-channel suppression rules.

### Multichannel Cadence Rules
*   **Cross-Channel Coordination**: Combine email, LinkedIn connection requests, engagement drops, and phone calls into tiered cadences [skills/cold-email/SKILL.md:125-130]().
*   **Immediate Suppression**: If a prospect replies on *any* channel, all automated sequences across all channels halt instantly [skills/cold-email/SKILL.md:11-11]().

### Outbound Plays
*   **Product-Led Outbound**: Targets free trial users who hit usage limits or team invite milestones [skills/prospecting/references/signal-plays.md:13-17]().
*   **Problem-Led Outbound**: Pairs observable growth signals (funding, hiring) with verified infrastructure gaps (e.g., missing tracking pixels or outdated tech stacks) [skills/prospecting/references/signal-plays.md:68-78]().
*   **Founder-Led Outreach**: Emphasizes peer-level communication and direct insight sharing for early-stage validation and design partners [skills/prospecting/SKILL.md:10-26]().

Sources: [skills/cold-email/SKILL.md:125-130](), [skills/prospecting/references/signal-plays.md:1-78]()

---

## Reply Handling

When replies arrive, routing and categorization dictate conversion velocity:

*   **Positive Replies**: Transition immediately to a meeting scheduling CTA or direct handoff to an Account Executive, removing the contact from all automation [skills/revops/SKILL.md:52-60]().
*   **Objections**: Route through objection-handling documentation (pricing, timing, competition) to address concerns constructively without arguing [skills/sales-enablement/SKILL.md:124-135]().
*   **Negative / Opt-Out**: Instantly add to the global suppression list across all communication channels [skills/prospecting/references/sourcing-and-enrichment.md:75-86]().

Sources: [skills/sales-enablement/SKILL.md:124-135](), [skills/revops/SKILL.md:52-60](), [skills/prospecting/references/sourcing-and-enrichment.md:75-86]()

---

