<!-- source: DeepWiki mcp.deepwiki.com · repo coreyhaines31/marketingskills · extra page Paywall & Upgrade CRO · fetched 2026-11-19 -->

# Paywall & Upgrade CRO

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/paywalls/SKILL.md](skills/paywalls/SKILL.md)
- [skills/paywalls/references/experiments.md](skills/paywalls/references/experiments.md)
- [skills/paywalls/references/mobile-subscription-paywalls.md](skills/paywalls/references/mobile-subscription-paywalls.md)

</details>



## Purpose and Scope

The `paywalls` skill is a technical knowledge module designed to optimize in-app upgrade moments. Unlike public-facing pricing pages (handled by the `cro` skill), this skill focuses on the "logged-in" experience where users have already interacted with the product. It specifically addresses conversion from free-to-paid, trial-to-paid, and tier-to-tier upgrades at moments when the user has already experienced product value [skills/paywalls/SKILL.md:1-11]().

**Key Use Cases:**
- **Feature Gates:** Restricting access to specific high-value features with a "Feature Lock" preview [skills/paywalls/SKILL.md:52-58]().
- **Usage Limits:** Prompting upgrades when a user hits a resource cap [skills/paywalls/SKILL.md:59-64]().
- **Trial Expiration:** Managing the transition as a limited-time trial ends with value summaries [skills/paywalls/SKILL.md:65-70]().
- **Mobile App Subscriptions:** Consumer app paywalls, onboarding placement, trial structures, and store fees [skills/paywalls/references/mobile-subscription-paywalls.md:1-15]().

**Sources:** [skills/paywalls/SKILL.md:1-11](), [skills/paywalls/SKILL.md:50-77](), [skills/paywalls/references/mobile-subscription-paywalls.md:1-15]()

---

## Code Entity Mapping

The following diagrams map the natural language concepts used by the agent to the specific code entities and data structures defined in the skill files.

### Upgrade Trigger Logic
This diagram shows how user actions in the natural language space map to specific trigger points and UI templates defined in `skills/paywalls/SKILL.md`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["'I want to use a Pro feature'"]
        B["'I reached my usage limit'"]
        C["'My trial is expiring soon'"]
    end

    subgraph "CodeEntitySpace"
        direction TB
        FG["Feature Gates<br/>(SKILL.md:52-58)"]
        UL["Usage Limits<br/>(SKILL.md:59-64)"]
        TE["Trial Expiration<br/>(SKILL.md:65-70)"]
    end

    A --> FG
    B --> UL
    C --> TE

    subgraph "SystemOutput / UI Templates"
        FL["Feature Lock Paywall<br/>(SKILL.md:99-112)"]
        LL["Usage Limit Paywall<br/>(SKILL.md:114-123)"]
        TP["Trial Expiration Paywall<br/>(SKILL.md:125-138)"]
    end

    FG --> FL
    UL --> LL
    TE --> TP
```
**Sources:** [skills/paywalls/SKILL.md:50-138]()

### Reference File Composition
This diagram shows how the main skill file `SKILL.md` composes with its specialized reference files for mobile apps and A/B testing.

```mermaid
graph LR
    subgraph "Main Module"
        S["skills/paywalls/SKILL.md"]
    end

    subgraph "Reference Files"
        R1["references/mobile-subscription-paywalls.md"]
        R2["references/experiments.md"]
    end

    S -->|"Mobile apps, fees, unit economics"| R1
    S -->|"Comprehensive A/B tests"| R2
```
**Sources:** [skills/paywalls/SKILL.md:192-194](), [skills/paywalls/references/mobile-subscription-paywalls.md:1-69](), [skills/paywalls/references/experiments.md:1-168]()

---

## Implementation Detail: The 7-Component Paywall

The skill enforces a standardized structural framework for any upgrade screen generated to ensure conversion elements are not omitted [skills/paywalls/SKILL.md:79-95]().

| Component | Logic / Implementation Requirement | Code Reference |
| :--- | :--- | :--- |
| **Headline** | Must focus on the *benefit* of the upgrade (e.g., "Unlock [Feature] to [Benefit]"). | [skills/paywalls/SKILL.md:81-81]() |
| **Value Demo** | Requires a preview, before/after, or "With Pro you could..." | [skills/paywalls/SKILL.md:83-83]() |
| **Comparison** | Highlight key differences with current plan marked. | [skills/paywalls/SKILL.md:85-85]() |
| **Pricing** | Clear, simple, annual vs. monthly options. | [skills/paywalls/SKILL.md:87-87]() |
| **Social Proof** | Customer quotes or "X teams use this" metrics. | [skills/paywalls/SKILL.md:89-89]() |
| **Primary CTA** | Must be value-oriented (e.g., "Start Getting [Benefit]"). | [skills/paywalls/SKILL.md:91-91]() |
| **Escape Hatch** | A clear "Not now" or "Continue with Free" link to maintain trust. | [skills/paywalls/SKILL.md:93-93]() |

**Sources:** [skills/paywalls/SKILL.md:79-95]()

---

## Mobile Subscription Paywalls Reference

For consumer iOS and Android subscription apps, the mechanics differ from SaaS upgrade screens [skills/paywalls/references/mobile-subscription-paywalls.md:1-4](). 

- **Placement:** Positioned immediately *after* the first personalized result during onboarding (`onboarding → personalized result → paywall`) [skills/paywalls/references/mobile-subscription-paywalls.md:16-18]().
- **Hard Paywall vs. Freemium:** Hard paywalls convert significantly more users in the first 35 days, whereas freemium fits products where the free tier drives viral loops or word of mouth [skills/paywalls/references/mobile-subscription-paywalls.md:20-22]().
- **Plan Presentation:** Lead with the yearly plan using smaller supporting per-week/month text [skills/paywalls/references/mobile-subscription-paywalls.md:24-26]().
- **Unit Economics per Download:** Calculated as `trial start rate × trial-to-paid rate × yearly price × (1 − store fee)` [skills/paywalls/references/mobile-subscription-paywalls.md:50-56]().

**Sources:** [skills/paywalls/references/mobile-subscription-paywalls.md:1-69]()

---

## Paywall Experiment Ideas

Comprehensive A/B testing and experiment ideas are detailed in `skills/paywalls/references/experiments.md`, covering:
- **Trigger & Timing Experiments:** Testing trigger timing, hard vs. soft gates, and exit-intent [skills/paywalls/references/experiments.md:14-30]().
- **Paywall Design Experiments:** Full-screen vs. modal layouts, benefit statements vs. feature lists, and visual previews [skills/paywalls/references/experiments.md:32-55]().
- **Pricing Presentation Experiments:** Price per day framing, plan options, and time-bound discount rules [skills/paywalls/references/experiments.md:57-84]().
- **Copy & Messaging Experiments:** Benefit-focused headlines and CTA wording [skills/paywalls/references/experiments.md:86-109]().

**Sources:** [skills/paywalls/references/experiments.md:1-168]()

---

## Timing, Frequency Rules & Anti-Patterns

- **Timing Constraints:** Show paywalls after value/aha moments, never during initial onboarding or while users are deep in a critical work flow [skills/paywalls/SKILL.md:144-152]().
- **Frequency Capping:** Limit prompts per session and enforce cool-down periods (measured in days, not hours) following a dismissal [skills/paywalls/SKILL.md:154-158]().
- **Dark Patterns Avoided:** Hiding close buttons, guilt-trip copy, and fake countdown timers are strictly prohibited [skills/paywalls/SKILL.md:198-205]().

**Sources:** [skills/paywalls/SKILL.md:142-212]()

---

## Related Skills

- **churn-prevention:** For cancel flows, save offers, and reducing churn post-upgrade [skills/paywalls/SKILL.md:227-227]().
- **cro:** For public pricing page optimization [skills/paywalls/SKILL.md:228-228]().
- **onboarding:** For driving users to their aha moment before the upgrade prompt [skills/paywalls/SKILL.md:229-229]().
- **ab-testing:** For structuring paywall variant experiments [skills/paywalls/SKILL.md:230-230]().

**Sources:** [skills/paywalls/SKILL.md:225-230]()

---

