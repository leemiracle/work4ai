<!-- source: DeepWiki mcp.deepwiki.com · repo coreyhaines31/marketingskills · extra page Signup & Onboarding CRO · fetched 2026-11-19 -->

# Signup & Onboarding CRO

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



## Purpose and Scope

The `onboarding` skill is a specialized technical module designed to optimize post-signup user activation, registration flows, time-to-value, and first-run experiences [skills/onboarding/SKILL.md:1-5](). Its primary objective is guiding users to their "aha moment" rapidly and establishing retention loops [skills/onboarding/SKILL.md:8-10]().

This page details the implementation of activation models, the Minimum Path to Value (MPTV) framework, Hick's Law application, onboarding UI toolkits, and data measurement pipelines.

Sources: [skills/onboarding/SKILL.md:1-10]()

---

## Core Principles of Activation

Effective onboarding systems operate on four structural rules defined in the codebase:

1. **Time-to-Value Is Everything**: Eliminate nonessential steps between registration and core utility [skills/onboarding/SKILL.md:27-28]().
2. **One Goal Per Session**: Direct the initial session toward a single objective, postponing advanced features [skills/onboarding/SKILL.md:30-31]().
3. **Do, Don't Show**: Prioritize interactive execution over passive documentation [skills/onboarding/SKILL.md:33-34]().
4. **Progress Creates Motivation**: Expose visible advancement metrics and milestone celebrations [skills/onboarding/SKILL.md:36-37]().

Underpinning these rules are behavioral science mechanisms: the **Endowed Progress Effect** (starting users with pre-completed progress drives ~40% higher completion), the **Peak-End Rule**, the **Goldilocks Rule**, and the **BJ Fogg Behavior Model** (`Motivation × Ability × Prompt`) [skills/onboarding/SKILL.md:45-48]().

Sources: [skills/onboarding/SKILL.md:25-50]()

---

## Activation Models & Model-Market Fit

Before designing flows, teams must select an activation model that matches their market dynamics per Brian Balfour's Model-Market Fit principle [skills/onboarding/references/activation-models.md:42-45]().

| Model | Mechanics | Tradeoffs |
| :--- | :--- | :--- |
| **Freemium** | Permanent free tier with feature/capacity caps [skills/onboarding/references/activation-models.md:7-9]() | Risk of over-delivering value (Evernote parable) [skills/onboarding/references/activation-models.md:10-12]() |
| **Free Trial** | Full access for a fixed window (3–30 days) [skills/onboarding/references/activation-models.md:13-15]() | Card-vs-no-card friction vs. lead quality trade-offs [skills/onboarding/references/activation-models.md:16-19]() |
| **Paid Trial** | Low-cost entry ($7–$10 for 7 days) [skills/onboarding/references/activation-models.md:22-24]() | Filters tire-kickers while retaining barrier reduction [skills/onboarding/references/activation-models.md:25-27]() |
| **Money-Back Guarantee** | Full upfront charge with a refund window [skills/onboarding/references/activation-models.md:28-30]() | Requires rapid value delivery to prevent refund churn [skills/onboarding/references/activation-models.md:31-33]() |
| **Consultation / White-Glove** | Human-gated access (Superhuman model) [skills/onboarding/references/activation-models.md:34-36]() | High conversion/retention, limited scalability [skills/onboarding/references/activation-models.md:37-38]() |

Sources: [skills/onboarding/references/activation-models.md:1-60]()

---

## Minimum Path to Value (MPTV) & Hick's Law

The Minimum Path to Value (MPTV) defines the absolute shortest sequence of actions required for a user to experience convincing value [skills/onboarding/references/minimum-path-to-value.md:1-6](). 

### Hick's Law and Abandonment Realities
Decision complexity scales with the number of choices presented [skills/onboarding/references/minimum-path-to-value.md:7-11](). Because **40–60% of free trial users abandon products after a single session**, MPTV requires aggressive reduction [skills/onboarding/references/minimum-path-to-value.md:13-21]().

### The Inventory-Remove-Reconstruct Process
1. **Take Inventory**: List every screen, field, click, and permission prompt between signup and core value [skills/onboarding/references/minimum-path-to-value.md:26-27]().
2. **Remove the Nonessential**: Treat all steps as guilty until proven essential for first-session value [skills/onboarding/references/minimum-path-to-value.md:28-29]().
3. **Reconstruct**: Sequence survivors in value-first order and iterate based on drop-off analytics [skills/onboarding/references/minimum-path-to-value.md:30-31]().

Sources: [skills/onboarding/references/minimum-path-to-value.md:1-49]()

---

## Onboarding Toolkit & UI Patterns

Onboarding systems are constructed from modular components:

* **Checklists**: Ordered items (limited to 3–7) ordered by increasing commitment, leveraging pre-completed initial states [skills/onboarding/SKILL.md:55-65]()
* **Empty States**: Guided first-action interfaces or sample data views replacing blank canvas paralysis [skills/onboarding/SKILL.md:66]().
* **Guided Tours & Tooltips**: Contextual, on-demand UI hints bounded to 3–5 steps max [skills/onboarding/SKILL.md:58-60]().

Sources: [skills/onboarding/SKILL.md:51-68]()

---

## Data Flow and Measurement

Measuring activation requires separating early event predictors from long-term cohort retention windows [skills/onboarding/SKILL.md:72-87]().

### Natural Language to Code Entity Space: Activation Funnel
This diagram maps high-level user drop-off complaints to instrumentation code entities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_SETUP_FAIL["\"'Nobody completes setup'\""]
        NL_NOT_ACTIVATING["\"'Users sign up but don't use the product'\""]
    end

    subgraph "Code Entity Space: skills/onboarding/SKILL.md"
        EV_SIGNUP["\"signup_completed\""]
        EV_STEP1["\"onboarding_step_completed\""]
        EV_AHA["\"feature_used_aha_moment\""]
        EV_RETENTION["\"day_30_retention_cohort\""]
    end

    NL_SETUP_FAIL -->|Triggers| EV_SIGNUP
    NL_NOT_ACTIVATING -->|Analyzes| EV_AHA
    EV_SIGNUP -->|Drop-off Tracking| EV_STEP1
    EV_STEP1 -->|Progression| EV_AHA
    EV_AHA -->|Outcome Metric| EV_RETENTION
```

Sources: [skills/onboarding/SKILL.md:72-99](), [skills/onboarding/evals/evals.json:1-19]()

---

## System Integration and Skill Relationships

The onboarding skill coordinates with downstream monetization and lifecycle modules [skills/onboarding/SKILL.md:3-5]().

### Natural Language to Code Entity Space: Skill Orchestration

```mermaid
graph LR
    subgraph "Natural Language Space"
        NL_REG["\"'Signup form has 8 fields and drop-offs are high'\""]
        NL_STALL["\"'Users sign up but never come back'\""]
    end

    subgraph "Code Entity Space: skills/"
        SK_SIGNUP["\"skills/signup/SKILL.md\""]
        SK_ONBOARD["\"skills/onboarding/SKILL.md\""]
        SK_EMAILS["\"skills/emails/SKILL.md\""]
        SK_PAYWALL["\"skills/paywalls/SKILL.md\""]
    end

    NL_REG -->|Delegates Form Issues| SK_SIGNUP
    NL_STALL -->|Triggers Post-Signup Analysis| SK_ONBOARD
    SK_SIGNUP -->|Handoff Registration Data| SK_ONBOARD
    SK_ONBOARD -->|Activation Complete| SK_PAYWALL
    SK_ONBOARD -->|Stalled User Recovery| SK_EMAILS
```

Sources: [skills/onboarding/SKILL.md:3-5](), [skills/onboarding/evals/evals.json:37-50]()

---

