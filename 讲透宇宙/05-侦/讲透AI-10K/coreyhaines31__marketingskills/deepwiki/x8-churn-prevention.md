<!-- source: DeepWiki mcp.deepwiki.com · repo coreyhaines31/marketingskills · extra page Churn Prevention · fetched 2026-11-19 -->

# Churn Prevention

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/churn-prevention/SKILL.md](skills/churn-prevention/SKILL.md)
- [skills/churn-prevention/references/dunning-playbook.md](skills/churn-prevention/references/dunning-playbook.md)
- [skills/co-marketing/SKILL.md](skills/co-marketing/SKILL.md)
- [skills/co-marketing/evals/evals.json](skills/co-marketing/evals/evals.json)
- [skills/co-marketing/references/partnership-types.md](skills/co-marketing/references/partnership-types.md)
- [skills/onboarding/SKILL.md](skills/onboarding/SKILL.md)
- [skills/onboarding/evals/evals.json](skills/onboarding/evals/evals.json)
- [skills/onboarding/references/activation-models.md](skills/onboarding/references/activation-models.md)
- [skills/onboarding/references/minimum-path-to-value.md](skills/onboarding/references/minimum-path-to-value.md)

</details>



This page documents the `churn-prevention` skill, a comprehensive knowledge module designed to help AI agents and operators reduce both voluntary churn (customers choosing to cancel) and involuntary churn (failed payments). It details cancel flow architectures, exit survey structures, dynamic save offers, dunning playbooks, and proactive retention mechanisms.

**Sources:** [skills/churn-prevention/SKILL.md:1-10]()

---

## Skill Architecture & Code Mapping

The `churn-prevention` skill is structured as a main execution module backed by specialized technical references. The diagram below bridges natural language churn prevention concepts to their underlying code and reference entities in the repository.

Title: Churn Prevention Natural Language to Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_CANCEL[""Cancel Flow & Save Offers""]
        NL_DUNNING[""Failed Payment Recovery""]
        NL_CONTEXT[""Context Gathering""]
    end

    subgraph "Code Entity Space"
        SKILL_MD[""skills/churn-prevention/SKILL.md""]
        DUNNING_MD[""skills/churn-prevention/references/dunning-playbook.md""]
        CONTEXT_SEC[""SKILL.md Context Section (Lines 12-41)""]
        CANCEL_SEC[""SKILL.md Cancel Flow Section (Lines 63-164)""]
        DUNNING_REF[""Dunning Timeline & Rules (Lines 16-132)""]
    end

    NL_CONTEXT --> CONTEXT_SEC
    NL_CANCEL --> CANCEL_SEC
    NL_DUNNING --> DUNNING_REF
    
    CONTEXT_SEC --> SKILL_MD
    CANCEL_SEC --> SKILL_MD
    DUNNING_REF --> DUNNING_MD
```

| Component | Code Entity Path | Role & Implementation Details |
|-----------|------------------|------------------------------|
| Main Skill Module | [skills/churn-prevention/SKILL.md:1-434]() | Defines agent prompt persona, initial context requirements, and core voluntary churn workflows. |
| Dunning Playbook | [skills/churn-prevention/references/dunning-playbook.md:1-416]() | Comprehensive technical guide for payment retries, card updaters, and dunning email sequences. |

**Sources:** [skills/churn-prevention/SKILL.md:1-434](), [skills/churn-prevention/references/dunning-playbook.md:1-416]()

---

## Churn Type Classification & Data Flow

Subscription churn is bifurcated into two distinct operational problems requiring separate technical interventions. Voluntary churn represents user-driven cancellation (50-70% of total churn), while involuntary churn represents technical payment failures (30-50%).

Title: Churn Taxonomy and Resolution Data Flow
```mermaid
graph TD
    CHURN_START[""Customer Churn Event""] --> CHECK_TYPE{""Determine Churn Type""}

    CHECK_TYPE -->|"Voluntary (50-70%)"| VOL_FLOW[""skills/churn-prevention/SKILL.md""]
    CHECK_TYPE -->|"Involuntary (30-50%)"| INVOL_FLOW[""skills/churn-prevention/references/dunning-playbook.md""]

    VOL_FLOW --> SURVEY[""Exit Survey Trigger (SKILL.md:89)""]
    SURVEY --> DYNAMIC_OFFER[""Dynamic Save Offer Mapping (SKILL.md:112)""]
    DYNAMIC_OFFER -->|Accepted| SAVE[""Subscription Saved""]
    DYNAMIC_OFFER -->|Declined| CONFIRM[""End-of-Period Cancellation (SKILL.md:82)""]

    INVOL_FLOW --> RETRY_LOGIC[""Smart Retry Execution (dunning-playbook.md:94)""]
    RETRY_LOGIC -->|Recovered| ACTIVE[""Account Restored""]
    RETRY_LOGIC -->|Exhausted| DUNNING_EMAIL[""Dunning Sequence Completion (dunning-playbook.md:134)""]
    DUNNING_EMAIL --> PAUSE[""Grace Period Ends / Account Paused (dunning-playbook.md:25)""]
```

| Churn Type | Underlying Cause | Primary Resolution Mechanism | Code Reference |
|------------|------------------|------------------------------|----------------|
| **Voluntary** | Price, low usage, missing features, switching | Cancel flows, exit surveys, dynamic save offers | [skills/churn-prevention/SKILL.md:46-52]() |
| **Involuntary** | Expired cards, insufficient funds, gateway errors | Dunning emails, smart retries, card updaters | [skills/churn-prevention/SKILL.md:46-52](), [skills/churn-prevention/references/dunning-playbook.md:7-13]() |

**Sources:** [skills/churn-prevention/SKILL.md:46-54](), [skills/churn-prevention/references/dunning-playbook.md:7-13]()

---

## Voluntary Churn: Cancel Flow Design

The skill enforces a strict five-step cancel flow sequence designed to intercept departing users, gather feedback, and present relevant save offers before confirming cancellation.

### Cancel Sequence
1. **Trigger**: Customer clicks "Cancel subscription" in account settings [skills/churn-prevention/SKILL.md:73]().
2. **Exit Survey**: Single-question survey capturing cancellation intent (5-8 reason options max) [skills/churn-prevention/SKILL.md:76]().
3. **Dynamic Save Offer**: Targeted intervention matching the stated cancellation reason [skills/churn-prevention/SKILL.md:79]().
4. **Confirmation**: Clear messaging regarding end-of-billing-period access [skills/churn-prevention/SKILL.md:82]().
5. **Post-Cancel**: Setting expectations and initiating win-back automations [skills/churn-prevention/SKILL.md:85]().

### Reason-to-Offer Mapping
The skill dictates that save offers must directly address the root cause reported in the exit survey [skills/churn-prevention/SKILL.md:112-113]().

| Cancel Reason | Primary Offer | Fallback Offer |
|---------------|---------------|----------------|
| Too expensive | Discount (20-30% for 2-3 months) | Downgrade to lower plan [skills/churn-prevention/SKILL.md:118]() |
| Not using it enough | Pause (1-3 months) | Free onboarding session [skills/churn-prevention/SKILL.md:119]() |
| Missing feature | Roadmap preview + timeline | Workaround guide [skills/churn-prevention/SKILL.md:120]() |
| Technical issues | Escalate to support immediately | Credit + priority fix [skills/churn-prevention/SKILL.md:122]() |

**Sources:** [skills/churn-prevention/SKILL.md:63-125]()

---

## Involuntary Churn: Dunning Playbook

Failed payments account for 30–50% of subscription churn, but carry high recovery rates (50–60%) when properly orchestrated via [skills/churn-prevention/references/dunning-playbook.md:9-12]().

### Dunning Timeline & Schedule
The dunning playbook outlines a structured timeline from pre-dunning through grace period expiration:
* **Day -30 to -7**: Pre-dunning card expiry notifications [skills/churn-prevention/references/dunning-playbook.md:19]().
* **Day 0**: Payment failure event triggers Smart Retry #1 and Email #1 [skills/churn-prevention/references/dunning-playbook.md:20]().
* **Day 1–3**: Smart Retry #2 and Email #2 [skills/churn-prevention/references/dunning-playbook.md:21]().
* **Day 5–7**: Smart Retry #4 and Email #3 [skills/churn-prevention/references/dunning-playbook.md:23]().
* **Day 10**: Final retry and final warning email [skills/churn-prevention/references/dunning-playbook.md:24]().
* **Day 10–14**: Grace period ends; account paused or restricted [skills/churn-prevention/references/dunning-playbook.md:25]().

### Decline Classification & Retry Logic
Decline codes are classified into soft (retryable) and hard (requires card update) errors [skills/churn-prevention/references/dunning-playbook.md:96-107]().

| Decline Code / Type | Meaning | Action / Retry Policy |
|---------------------|---------|------------------------|
| `insufficient_funds` | Soft decline (temporary balance issue) | Retry in 2-3 days [skills/churn-prevention/references/dunning-playbook.md:100]() |
| `expired_card` | Hard decline | No retry; prompt customer for new card [skills/churn-prevention/references/dunning-playbook.md:103]() |
| `stolen_card` | Hard decline | No retry; prompt customer for new card [skills/churn-prevention/references/dunning-playbook.md:104]() |
| `processing_error` | Soft decline (gateway issue) | Retry within 24 hours [skills/churn-prevention/references/dunning-playbook.md:102]() |

**Sources:** [skills/churn-prevention/references/dunning-playbook.md:1-125]()

---

## Technical Tooling & Integration

The skill references several platforms and built-in gateway features required to automate retention and recovery workflows.

| Category | Tools / Providers | Integration Purpose |
|----------|-------------------|---------------------|
| **Billing & Gateways** | `Stripe`, `Chargebee`, `Paddle`, `Recurly` | Automated smart retries, webhook listeners, and Card Updater services (VAU, ABU) [skills/churn-prevention/references/dunning-playbook.md:61-75]() |
| **Cancel Flow SaaS** | `Churnkey`, `ProsperStack`, `Raaft` | No-code or embedded exit surveys and dynamic save offer engines [skills/churn-prevention/SKILL.md:29]() |
| **Analytics Tracking** | `PostHog`, `Mixpanel`, `Segment` | Monitoring usage drop-offs, tracking health scores, and triggering proactive interventions |

**Sources:** [skills/churn-prevention/SKILL.md:29](), [skills/churn-prevention/references/dunning-playbook.md:61-75]()

---

## Related Skills

* **Email Sequences**: Referenced for post-cancel win-back sequences and lifecycle nurturing [skills/churn-prevention/SKILL.md:3]().
* **Paywall & Upgrade CRO**: Referenced for in-app upgrade moments and feature gating [skills/churn-prevention/SKILL.md:3]().
* **Pricing Strategy**: Coordinates on plan packaging, tier structures, and discount boundaries.
* **Revenue Operations (RevOps)**: Aligns on lead lifecycle definitions and routing high-value churn alerts.

**Sources:** [skills/churn-prevention/SKILL.md:1-434]()

---

