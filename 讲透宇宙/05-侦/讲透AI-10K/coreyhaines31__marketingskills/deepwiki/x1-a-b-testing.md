<!-- source: DeepWiki mcp.deepwiki.com · repo coreyhaines31/marketingskills · extra page A/B Testing · fetched 2026-11-19 -->

# A/B Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/ab-testing/SKILL.md](skills/ab-testing/SKILL.md)
- [skills/ab-testing/evals/evals.json](skills/ab-testing/evals/evals.json)
- [skills/ab-testing/references/sample-size-guide.md](skills/ab-testing/references/sample-size-guide.md)
- [skills/ads/SKILL.md](skills/ads/SKILL.md)
- [skills/ads/evals/evals.json](skills/ads/evals/evals.json)
- [skills/ads/references/audit-guardrails.md](skills/ads/references/audit-guardrails.md)
- [skills/ads/references/google-ads-audit-checklist.md](skills/ads/references/google-ads-audit-checklist.md)
- [skills/ads/references/payback-period.md](skills/ads/references/payback-period.md)

</details>



This document covers the `ab-testing` skill, which provides AI agents with knowledge for planning, designing, and implementing A/B tests and optimization experiments. This skill focuses on experiment design methodology, statistical considerations, and implementation patterns for conversion rate optimization.

For information about event tracking and analytics instrumentation that supports A/B tests, see [Analytics Tracking](#4.7.1). For applying optimization insights to reduce customer churn, see [Churn Prevention](#4.3.1).

Sources: [skills/ab-testing/SKILL.md:1-3]()

## Skill Overview

The `ab-testing` skill (implemented as `skills/ab-testing/`) is a markdown-based knowledge module that guides AI agents through the process of designing and implementing optimization experiments. It is automatically invoked when users request help with:

- Planning or designing A/B tests or experiments.
- Building a growth experimentation program.
- Determining statistical significance and sample size requirements.
- Interpreting experiment results using metrics like p-values and confidence intervals.
- Prioritizing experiments using frameworks like ICE (Impact, Confidence, Ease) scoring.

**Skill Metadata:**

| Property | Value |
|----------|-------|
| Skill Name | `ab-testing` |
| Version | 2.0.4 |
| Category | Analytics, Tracking & Measurement |
| Implementation | Markdown Skill |

The skill is triggered when the user wants to plan, design, or implement an A/B test or experiment, or build a growth experimentation program. Also use when the user mentions "A/B test," "split test," "experiment," "test this change," "variant copy," "multivariate test," "hypothesis," "should I test this," "which version is better," "test two versions," "statistical significance," "how long should I run this test," "growth experiments," "experiment velocity," "experiment backlog," "ICE score," "experimentation program," or "experiment playbook." Use this whenever someone is comparing two approaches and wants to measure which performs better, or when they want to build a systematic experimentation practice. For tracking implementation, see analytics. For page-level conversion optimization, see cro. [skills/ab-testing/SKILL.md:3]()

Sources: [skills/ab-testing/SKILL.md:1-6]()

## Position in System Architecture

The `ab-testing` skill acts as the bridge between optimization strategy (like `cro`, `signup`, or `onboarding`) and technical execution (like `analytics`). It provides the statistical rigor required before using CLI tools to track experiment exposures.

### Technical Integration Map

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        PROMPT["'Setup an A/B test for<br/>my signup page'"]
    end

    subgraph "Skill_Knowledge_Space"
        ABTEST["ab-testing skill<br/>skills/ab-testing/SKILL.md"]
        CRO["cro skill<br/>skills/cro/SKILL.md"]
        ANALYTICS_SKILL["analytics skill<br/>skills/analytics/SKILL.md"]
    end
    
    subgraph "CLI_Tool_Entity_Space"
        GA4_CLI["ga4.js<br/>tools/clis/ga4.js"]
        MIXPANEL_CLI["mixpanel.js<br/>tools/clis/mixpanel.js"]
        AMPLITUDE_CLI["amplitude.js<br/>tools/clis/amplitude.js"]
    end
    
    PROMPT --> ABTEST
    ABTEST -.->|"Uses insights from"| CRO
    ABTEST -->|"References for tracking"| ANALYTICS_SKILL
    ANALYTICS_SKILL -->|"Integrates with"| GA4_CLI
    ANALYTICS_SKILL -->|"Integrates with"| MIXPANEL_CLI
    ANALYTICS_SKILL -->|"Integrates with"| AMPLITUDE_CLI
    
    subgraph "Analytics_Functions"
        TRACK_EVENT["trackEvent()"]
        QUERY_DATA["queryData()"]
    end
    
    GA4_CLI --> TRACK_EVENT
    MIXPANEL_CLI --> TRACK_EVENT
    AMPLITUDE_CLI --> TRACK_EVENT
    GA4_CLI --> QUERY_DATA
    MIXPANEL_CLI --> QUERY_DATA
    AMPLITUDE_CLI --> QUERY_DATA
```

Sources: [skills/ab-testing/SKILL.md:3]()

## Experiment Lifecycle Workflow

The skill follows a cross-functional workflow where `copywriting` or `cro` skills generate the content for variants, which are then structured into an experiment by `ab-testing`.

```mermaid
graph TB
    START["User Request:<br/>'Test this new headline'"]
    
    START --> CONTEXT["Gather Context<br/>Check .agents/product-marketing.md"]
    
    CONTEXT --> HYPOTHESIS["Define Hypothesis<br/>Because [observation/data],<br/>we believe [change]<br/>will cause [expected outcome]<br/>for [audience].<br/>We'll know this is true when [metrics]."]
    
    HYPOTHESIS --> VARIANTS["Design Variants<br/>Control vs. Treatment"]
    
    VARIANTS --> METRICS["Select Metrics"]
    
    METRICS --> PRIMARY["Primary Metric:<br/>Goal tied to hypothesis"]
    METRICS --> SECONDARY["Secondary Metrics:<br/>Context"]
    METRICS --> GUARDRAIL["Guardrail Metrics:<br/>Prevent harm"]
    
    PRIMARY --> IMPLEMENT["Implementation<br/>(Client-Side or Server-Side)"]
    
    subgraph "CLI_Execution"
        GA4_TRACK["ga4.js track<br/>--event-name experiment_started"]
        MIXPANEL_TRACK["mixpanel.js track<br/>--properties variation_id"]
    end
    
    IMPLEMENT --> GA4_TRACK
    IMPLEMENT --> MIXPANEL_TRACK
    
    GA4_TRACK --> RUN["Run Test<br/>(Avoid Peeking)"]
    
    RUN --> ANALYZE["Analyze Results<br/>(e.g., ga4.js reports)"]
    
    ANALYZE --> DECISION{"Statistical<br/>Decision"}
    
    DECISION -->|"Winner"| ROLLOUT["Rollout Change<br/>(Update site/copy)"]
    DECISION -->|"Loser"| LEARN["Document Learnings<br/>(Update product-marketing.md)"]
```

Sources: [skills/ab-testing/SKILL.md:1-45]()

## Hypothesis Design

A core principle of effective A/B testing is starting with a clear hypothesis. The `ab-testing` skill emphasizes a structured framework for hypothesis design to ensure tests are purposeful and measurable. [skills/ab-testing/SKILL.md:27-30]()

### Hypothesis Framework Structure

The recommended structure for a hypothesis is:
```
Because [observation/data],
we believe [change]
will cause [expected outcome]
for [audience].
We'll know this is true when [metrics].
```
[skills/ab-testing/SKILL.md:50-57]()

### Example

**Weak**: "Changing the button color might increase clicks." [skills/ab-testing/SKILL.md:61]()

**Strong**: "Because users report difficulty finding the CTA (per heatmaps and feedback), we believe making the button larger and using contrasting color will increase CTA clicks by 15%+ for new visitors. We'll measure click-through rate from page view to signup start." [skills/ab-testing/SKILL.md:63-64]()

Sources: [skills/ab-testing/SKILL.md:27-30](), [skills/ab-testing/SKILL.md:48-64]()

## Sample Size Guide

Determining the correct sample size is crucial for statistical rigor and avoiding false positives or negatives. The `ab-testing` skill provides quick reference tables and guidance on calculating test duration. [skills/ab-testing/SKILL.md:36-37](), [skills/ab-testing/SKILL.md:79]()

### Required Inputs for Sample Size Calculation

1.  **Baseline conversion rate**: Your current rate. [skills/ab-testing/references/sample-size-guide.md:20]()
2.  **Minimum detectable effect (MDE)**: Smallest change worth detecting. [skills/ab-testing/references/sample-size-guide.md:21]()
3.  **Statistical significance level**: Usually α = 0.05 (5%). [skills/ab-testing/references/sample-size-guide.md:22]()
4.  **Statistical power**: Usually 80% (β = 0.20). [skills/ab-testing/references/sample-size-guide.md:23]()

### Quick Reference Tables

The skill provides tables for common baseline conversion rates and desired lifts, assuming α = 0.05 (two-sided) and 80% power. [skills/ab-testing/SKILL.md:90-91](), [skills/ab-testing/references/sample-size-guide.md:42]()

**Example: Baseline Conversion Rate: 3%** [skills/ab-testing/references/sample-size-guide.md:54]()

| Lift to Detect | Sample per Variant | Total Sample |
|----------------|--------------------|--------------|
| 5% (3% → 3.15%) | 210,000            | 420,000      |
| 10% (3% → 3.3%) | 53,000             | 106,000      |
| 20% (3% → 3.6%) | 14,000             | 28,000       |
| 50% (3% → 4.5%) | 2,500              | 5,000        |
| 100% (3% → 6%) | 750                | 1,500        |

Sources: [skills/ab-testing/SKILL.md:79-91](), [skills/ab-testing/references/sample-size-guide.md:1-83]()

### Duration Calculator

The duration of a test depends on the required sample size, number of variants, daily traffic, and exposure percentage. [skills/ab-testing/references/sample-size-guide.md:96-106]()

```
Duration (days) = (Sample per variant × Number of variants) / (Daily traffic × % exposed)
```
[skills/ab-testing/references/sample-size-guide.md:100-101]()

**Minimum Duration Rules:**
Even with sufficient sample size, tests should run for at least:
- **1 full week**: To capture day-of-week variation. [skills/ab-testing/references/sample-size-guide.md:134]()
- **2 business cycles**: If B2B (weekday vs. weekend patterns). [skills/ab-testing/references/sample-size-guide.md:135]()
- **Through paydays**: If e-commerce (beginning/end of month). [skills/ab-testing/references/sample-size-guide.md:136]()

Sources: [skills/ab-testing/references/sample-size-guide.md:96-144]()

## Anti-Peeking Safeguards

The "peeking problem" is a critical statistical pitfall in A/B testing. The `ab-testing` skill explicitly warns against looking at results before reaching the predetermined sample size and stopping early, as this leads to false positives and incorrect decisions. [skills/ab-testing/SKILL.md:38-39](), [skills/ab-testing/SKILL.md:193-195]()

### The Peeking Problem Explained

When an experimenter frequently checks the results of an A/B test and stops it as soon as statistical significance is observed, the actual Type I error rate (false positive rate) becomes much higher than the nominal significance level (e.g., 5%). This is because with repeated "looks" at the data, there's an increased chance of randomly observing a significant result even if no true difference exists between the variants.

The skill recommends:
- **Pre-commit to sample size**: Calculate the required sample size before starting the test and run the test until that sample size is reached, regardless of early results. [skills/ab-testing/SKILL.md:176]()
- **Trust the process**: Adhere to the methodology to ensure valid results. [skills/ab-testing/SKILL.md:195]()
- **Avoid early stopping**: Unless using specific sequential testing methods designed to account for multiple comparisons, do not stop a test early. [skills/ab-testing/SKILL.md:189]()

Sources: [skills/ab-testing/SKILL.md:38-39](), [skills/ab-testing/SKILL.md:188-195](), [skills/ab-testing/evals/evals.json:36-46]()

## Metrics Selection

The skill guides the selection of metrics into three tiers to ensure comprehensive evaluation of test outcomes. [skills/ab-testing/SKILL.md:100-101]()

### Primary Metric
- A single metric that matters most. [skills/ab-testing/SKILL.md:103]()
- Directly tied to the hypothesis. [skills/ab-testing/SKILL.md:104]()
- What will be used to call the test. [skills/ab-testing/SKILL.md:105]()

### Secondary Metrics
- Support primary metric interpretation. [skills/ab-testing/SKILL.md:108]()
- Explain why/how the change worked. [skills/ab-testing/SKILL.md:109]()

### Guardrail Metrics
- Metrics that should not get worse. [skills/ab-testing/SKILL.md:112]()
- If significantly negative, the test should be stopped. [skills/ab-testing/SKILL.md:113]()

### Example: Pricing Page Test
- **Primary**: Plan selection rate. [skills/ab-testing/SKILL.md:116]()
- **Secondary**: Time on page, plan distribution. [skills/ab-testing/SKILL.md:117]()
- **Guardrail**: Support tickets, refund rate. [skills/ab-testing/SKILL.md:118]()

Sources: [skills/ab-testing/SKILL.md:100-119]()

## Integration with Context

The skill prioritizes existing knowledge by checking for the `.agents/product-marketing.md` file (or legacy filenames) to understand the product, audience, and positioning before designing experiments. [skills/ab-testing/SKILL.md:14-16]()

```mermaid
graph LR
    subgraph "Context_Space"
        PMC[".agents/product-marketing.md"]
        AUDIENCE["Target Audience"]
        GOALS["Business Goals"]
        LEARNINGS["Learnings Ledger<br/>(from past tests)"]
    end
    
    subgraph "Code_Entity_Space"
        AB_TESTING_SKILL["skills/ab-testing/SKILL.md"]
        ADS_SKILL["skills/ads/SKILL.md"]
        CRO_SKILL["skills/cro/SKILL.md"]
    end
    
    PMC --> AB_TESTING_SKILL
    PMC --> ADS_SKILL
    PMC --> CRO_SKILL
    
    AB_TESTING_SKILL --> AUDIENCE
    AB_TESTING_SKILL --> GOALS
    AB_TESTING_SKILL --> LEARNINGS
    
    style PMC fill:#f9f,stroke:#333,stroke-width:2px
    style AB_TESTING_SKILL fill:#ccf,stroke:#333,stroke-width:2px
```

By reading the context first, the AI avoids asking repetitive questions about the product category or target audience during the experiment setup phase. It also checks the "Learnings" section of the product marketing context to avoid re-testing angles, audiences, or offers that have already been evaluated. [skills/ab-testing/SKILL.md:14-16](), [skills/ads/SKILL.md:16-17]()

Sources: [skills/ab-testing/SKILL.md:14-16](), [skills/ads/SKILL.md:16-17]()

---

