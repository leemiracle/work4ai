<!-- source: DeepWiki mcp.deepwiki.com · repo coreyhaines31/marketingskills · extra page Ads Auditing & Payback Economics · fetched 2026-11-19 -->

# Ads Auditing & Payback Economics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/sync-partners.mjs](scripts/sync-partners.mjs)
- [skills/ab-testing/evals/evals.json](skills/ab-testing/evals/evals.json)
- [skills/ads/SKILL.md](skills/ads/SKILL.md)
- [skills/ads/evals/evals.json](skills/ads/evals/evals.json)
- [skills/ads/references/audit-guardrails.md](skills/ads/references/audit-guardrails.md)
- [skills/ads/references/creative-research-automation.md](skills/ads/references/creative-research-automation.md)
- [skills/ads/references/google-ads-audit-checklist.md](skills/ads/references/google-ads-audit-checklist.md)
- [skills/ads/references/payback-period.md](skills/ads/references/payback-period.md)
- [skills/ads/references/reading-google-ads-data.md](skills/ads/references/reading-google-ads-data.md)
- [tools/PARTNERS.md](tools/PARTNERS.md)

</details>



This page details the methodologies and tools used for auditing paid advertising campaigns, specifically focusing on Google Ads, and the economic framework for evaluating ad spend. It covers the scoring semantics for audits, a comprehensive Google Ads ecommerce audit checklist, best practices for interpreting Google Ads data, and the rationale for using gross-margin payback period over LTV:CAC.

## Audit Guardrails and Scoring Semantics

The `ads` skill leverages `audit-guardrails.md` to ensure audits are conducted rigorously and honestly [skills/ads/SKILL.md:58](). This framework prevents confident grading of unverified items and the misinterpretation of heuristics as definitive verdicts [skills/ads/references/audit-guardrails.md:3-4]().

### Scoring Semantics
Every check in an audit must resolve to one of four results:
*   **Pass**: Evidence was observed and is correct.
*   **Fail**: Evidence was observed and is incorrect.
*   **Unknown**: Evidence needed to judge was unavailable.
*   **Not applicable**: The check does not apply to the account.

The core principle is to separate "account health" from "evidence coverage" [skills/ads/references/audit-guardrails.md:16](). An "unknown" result reduces coverage but never health. Similarly, "not applicable" checks affect neither.

### Evidence Coverage
The audit itself is graded by coverage before presenting scores:
*   **80%+ coverage**: Graded, scores are meaningful.
*   **60-79% coverage**: Provisional, every score must be labeled as such, and unverified items listed.
*   **Below 60% coverage**: Insufficient evidence, findings are reported, but no overall health score is presented.

Partial audits remain partial; if a platform or data source is inaccessible, it is excluded from any cross-platform rollup [skills/ads/references/audit-guardrails.md:30-31]().

### Recommendation Safety
Recommendations for changes (bid, budget, targeting, creative, keyword) are conditional and must consider sample size, conversion lag, margin, objective, campaign maturity, and learning-phase state [skills/ads/references/audit-guardrails.md:41-42](). Key prohibitions include:
*   Pausing ads solely due to CPA crossing a fixed multiple without checking sample size and lag [skills/ads/references/audit-guardrails.md:44-45]().
*   Applying a single budget-to-CPA ratio across different objectives [skills/ads/references/audit-guardrails.md:46]().
*   Restructuring campaigns in the learning phase as a reflex [skills/ads/references/audit-guardrails.md:47-48]().
*   Inventing negative keywords without a search-terms report [skills/ads/references/audit-guardrails.md:49-50]().

### Facts, Hypotheses, Missing Data
Every recommendation or diagnosis must conclude with three labeled lists to ensure transparency and prevent misinterpretation of ad data [skills/ads/references/audit-guardrails.md:51-53]():
*   **Facts**: What the data shows, with source and window.
*   **Hypotheses**: Inferences from facts, with confidence levels.
*   **Missing data**: What was unavailable and how it could alter the answer.

When inputs are unavailable, they are explicitly marked `MISSING` [skills/ads/references/audit-guardrails.md:58]().

### Hard Stops
Certain user requests trigger specific refusal responses to maintain data integrity and prevent harmful actions [skills/ads/references/audit-guardrails.md:61-70]():
*   Refusing to sum Meta and Google conversions if attribution windows or definitions differ.
*   Requesting the search terms report instead of providing negative keywords without it.
*   Proposing evidence-based kill rules instead of pausing everything above a fixed CPA.
*   Declining to provide a single account health score with major data gaps.

### Benchmark Discipline
Benchmarks are used as comparison evidence, not pass/fail thresholds [skills/ads/references/audit-guardrails.md:71](). When quoting benchmarks, their provenance, cohort fit, and the narrowest defensible comparison must be stated [skills/ads/references/audit-guardrails.md:74-83]().

### Diagram: Audit Guardrails Data Flow
```mermaid
graph TD
    A[User Request: "Audit my Ad Account"] --> B{Load audit-guardrails.md};
    B --> C{Perform Checks (e.g., Google Ads Audit Checklist)};
    C -- For each check --> D{Evaluate Evidence};
    D -- Evidence Available & Correct --> E[Score: Pass];
    D -- Evidence Available & Incorrect --> F[Score: Fail];
    D -- Evidence Unavailable --> G[Score: Unknown];
    D -- Check Not Applicable --> H[Score: Not Applicable];
    E & F & G & H --> I{Aggregate Scores};
    I --> J{Calculate Evidence Coverage};
    J -- Coverage >= 80% --> K[Present Graded Audit];
    J -- 60% <= Coverage < 80% --> L[Present Provisional Audit];
    J -- Coverage < 60% --> M[Present Findings, No Health Score];
    M --> N[Recommendations: Facts, Hypotheses, Missing Data];
    L --> N;
    K --> N;
    N -- Conditional on Sample Size, Lag, etc. --> O[Draft Fixes / Changes];
    O -- Never Invent Negatives --> P[Refuse Harmful Actions (Hard Stops)];
```
Sources: [skills/ads/SKILL.md:58](), [skills/ads/references/audit-guardrails.md:3-87]()

## Google Ads Ecommerce Audit Checklist

The `ads` skill includes a detailed 32-check Google Ads ecommerce audit checklist [skills/ads/SKILL.md:60](). This checklist is designed to identify wasted spend, uncover prospecting opportunities, and surface incremental revenue. Each check is scored using the `audit-guardrails.md` semantics (pass/fail/unknown/not applicable) [skills/ads/references/google-ads-audit-checklist.md:3-5]().

The checklist covers 11 categories:

1.  **Tracking**: Conversion tracking configuration [skills/ads/references/google-ads-audit-checklist.md:11-13]().
2.  **Targeting**: Customer list usage, negative keyword lists [skills/ads/references/google-ads-audit-checklist.md:16-19]().
3.  **Campaign Structure**: Branded vs. non-branded split [skills/ads/references/google-ads-audit-checklist.md:22-24]().
4.  **Merchant Center (GMC)**: Shipping settings, promotions, product feed titles, images, store quality, product ratings, impressions on eligible products [skills/ads/references/google-ads-audit-checklist.md:27-50]().
5.  **Shopping**: Campaign segmentation, budget allocation across products [skills/ads/references/google-ads-audit-checklist.md:53-58]().
6.  **Bidding & Budget**: Bidding strategy for branded and non-branded campaigns, campaign bidding targets, non-branded terms in brand campaigns [skills/ads/references/google-ads-audit-checklist.md:61-73]().
7.  **Search**: New search terms for expansion, ad copy performance, brand keyword match types, brand ad copy quality, Quality Score [skills/ads/references/google-ads-audit-checklist.md:76-93]().
8.  **Performance Max**: PMax signals, PMax budget on Shopping [skills/ads/references/google-ads-audit-checklist.md:96-101]().
9.  **Landing Page**: Comparison page funnel, head-to-head competitor pages, advertorials [skills/ads/references/google-ads-audit-checklist.md:104-110]().
10. **Demand Gen**: Format splits, audience signals [skills/ads/references/google-ads-audit-checklist.md:113-114]().
11. **Account Health**: Change history review, account-level exclusions [skills/ads/references/google-ads-audit-checklist.md:117]().

For each failed item, a draft fix is recommended, not an applied one [skills/ads/references/google-ads-audit-checklist.md:7]().

Sources: [skills/ads/SKILL.md:60](), [skills/ads/references/google-ads-audit-checklist.md:3-117]()

## Reading Google Ads Data

The `reading-google-ads-data.md` reference guides the interpretation of Google Ads data to prevent false conclusions [skills/ads/SKILL.md:59](). It highlights common pitfalls and misleading aspects of Google Ads reports.

### What the Data Hides
*   **Search terms are a sample**: Google withholds queries searched by too few people, meaning 50-65% of clicks may have no disclosed search term on low-volume accounts [skills/ads/references/reading-google-ads-data.md:11-13]().
*   **Names describe intentions, not contents**: Campaign and ad group names may not accurately reflect their actual keywords or targeting [skills/ads/references/reading-google-ads-data.md:26-28]().
*   **"Conversions" is several things**: `metrics.conversions` and `metrics.all_conversions` can include various actions. It's crucial to segment by conversion action and check attribution models [skills/ads/references/reading-google-ads-data.md:30-36]().
*   **One ad group can send traffic to several pages**: Ads can have different final URLs, and stale pages may remain in rotation [skills/ads/references/reading-google-ads-data.md:38-40]().
*   **Dates are click dates**: Conversions are attributed back to the originating click date, not the conversion date [skills/ads/references/reading-google-ads-data.md:42-44]().
*   **Identical campaign names are usually experiment arms**: Check `campaign.experiment_type` and `campaign.serving_status` to differentiate [skills/ads/references/reading-google-ads-data.md:46-48]().
*   **Change history is short**: `change_event` covers 30 days, `change_status` covers 90 days, with no API data beyond that [skills/ads/references/reading-google-ads-data.md:50-52]().
*   **Other people are changing the account**: Changes can come from client staff, automated rules, scripts, or other agents. `client_type` in `change_event` indicates the source [skills/ads/references/reading-google-ads-data.md:54-57]().

### The Window is Not the Picture
Performance numbers can vary significantly between recent and lifetime data. It's important to establish how long something has run and avoid pooling data across configuration changes [skills/ads/references/reading-google-ads-data.md:59-64](). Bid strategies in the learning phase should not be judged for performance [skills/ads/references/reading-google-ads-data.md:65-66]().

### Small Numbers
Small sample sizes often lead to false findings. The document provides a table showing what conversion rates can be ruled out with zero conversions at different click volumes, emphasizing that zero conversions on a few clicks proves nothing [skills/ads/references/reading-google-ads-data.md:68-79](). The `break-even CVR` formula (`CPC ÷ target CPA`) helps determine if spend is truly wasted or just unmeasured [skills/ads/references/reading-google-ads-data.md:81-82]().

### Stating Findings
Claims should be categorized as **Verified**, **Inferred**, or **Stale** to ensure accuracy and transparency [skills/ads/references/reading-google-ads-data.md:94-98]().

### Diagram: Google Ads Data Interpretation Flow
```mermaid
graph TD
    A[Raw Google Ads Data] --> B{Identify Data Type};
    B -- Search Terms --> C{Check Disclosed vs. Total Clicks};
    C -- Withheld Queries --> D[Acknowledge Data Gap];
    B -- Campaign/Ad Group Names --> E{Verify Actual Keywords/Targeting};
    E -- Mismatch --> F[Note Potential Mislabeling];
    B -- Conversions --> G{Segment by Action, Check Attribution};
    G -- Mixed Actions/Models --> H[Clarify Conversion Definitions];
    B -- Landing Pages --> I{Verify Serving URLs & Traffic Split};
    I -- Multiple URLs --> J[Analyze Page Performance Individually];
    B -- Dates --> K{Understand Click-Date Attribution};
    K -- Discrepancy with Client --> L[Explain Click vs. Conversion Date];
    B -- Campaign Duplicates --> M{Check Experiment Type & Serving Status};
    M -- Experiment Arm --> N[Distinguish from Active Campaign];
    B -- Change History --> O{Note 30/90 Day Limits};
    O -- Beyond Limit --> P[State Unrecoverable Explanation];
    B -- Account Changes --> Q{Identify Client Type of Change};
    Q -- Automated/API --> R[Report Source, Avoid Guessing];
    B -- Performance Metrics --> S{Consider Time Window & Configuration Changes};
    S -- Short Window/Changes --> T[Avoid Pooling, Quote Recent & Lifetime];
    B -- Low Volume Data --> U{Apply Sample Size Skepticism};
    U -- Zero Conversions --> V[Calculate Break-Even CVR, Estimate Sample Time];
    V --> W[Categorize Findings: Verified, Inferred, Stale];
    W --> X[Report Findings with Caveats];
```
Sources: [skills/ads/SKILL.md:59](), [skills/ads/references/reading-google-ads-data.md:11-101]()

## Gross-Margin Payback Period Instead of LTV:CAC

The `payback-period.md` reference advocates for using Gross-Margin Payback Period over LTV:CAC for evaluating ad channel affordability [skills/ads/SKILL.md:50]().

### Why LTV:CAC is Useless
LTV:CAC is considered a destructive metric due to four key flaws [skills/ads/references/payback-period.md:7-12]():
1.  **Assumes all customers churn**: LTV bakes in an eventual death for every account, underpricing compounding customers.
2.  **Assumes churn is evenly timed**: Churn is front-loaded, especially in the first 3 months, which blended LTV hides.
3.  **Hides per-plan variance**: Averaging ARPU across different plans (e.g., $9/mo vs. $999/mo) leads to misleading conclusions.
4.  **Ignores revenue delay**: LTV:CAC treats acquisition and revenue as simultaneous, ignoring the cash flow gap from trials or long sales cycles.

A "healthy" 3:1 LTV:CAC can mask channels that lead to bankruptcy because it doesn't account for *when* cash returns [skills/ads/references/payback-period.md:14]().

### The Replacement: Payback Period
The recommended replacement is **Gross-Margin Payback Period**, calculated as `CAC / (monthly ARPU × gross margin)` [skills/ads/references/payback-period.md:18](). This ratio is in months and assumes steady monthly gross profit. A 3–12 month target is a planning reference, chosen based on cash runway, margins, and cohort recovery [skills/ads/references/payback-period.md:20]().

**Worked Example**: The document provides an example where a $300 CAC yields vastly different payback periods for $9, $99, and $999 ARPU plans, highlighting that affordability varies significantly by plan even with the same CAC [skills/ads/references/payback-period.md:26-33]().

### Cohort Recovery
To account for when churn happens, cumulative gross profit per original acquired customer is used to find the first month where it covers CAC [skills/ads/references/payback-period.md:39-40]():
`Cumulative recovery through month n = sum(ARPU_t × gross_margin_t × retained_fraction_t)`

This method provides a more accurate recovery path than a single year-end retention percentage [skills/ads/references/payback-period.md:41-54]().

### Using Payback Period as the Channel Gate
1.  Compute CAC for the channel (all-in).
2.  Compute gross-margin payback and check the measured cohort recovery path, including revenue collection timing.
3.  Compare recovery with runway and the chosen target (3–12 months).
4.  Re-run monthly, as CAC drifts up with scale.

This integrates with breakeven CPL/CPC math from `b2b-paid-playbook.md`, where breakeven defines the maximum payable per lead, and payback defines how long cash is tied up [skills/ads/references/payback-period.md:63-64]().

### Adjacent Rules
*   **OOH without social amplification is a waste of money**: Out-of-home advertising only pays back when engineered for social amplification [skills/ads/references/payback-period.md:66-68]().
*   **Narrative momentum in ad copy**: Strong ads carry a story forward, building tension towards the CTA. This should be paired with testing one variable at a time [skills/ads/references/payback-period.md:69-70]().

### Diagram: Payback Period Decision Flow
```mermaid
graph TD
    A[Channel Decision: "Can I afford this?"] --> B{Reject LTV:CAC};
    B -- Flaws: Churn Assumption, Timing, Variance, Delay --> C[Calculate Gross-Margin Payback Period];
    C -- Formula: CAC / (Monthly ARPU * Gross Margin) --> D{Analyze Per-Plan/Per-Cohort};
    D -- Example: $9 vs $999 ARPU --> E[Compute Cohort Recovery];
    E -- Cumulative Gross Profit vs. CAC --> F{Compare Recovery to Target (3-12 Months)};
    F -- Consider Cash Runway & Margins --> G{Decision: Fund Channel?};
    G -- Yes --> H[Monitor Monthly: CAC Drifts];
    G -- No --> I[Re-evaluate Channel Strategy];
    H --> J[Integrate with Breakeven CPL/CPC];
    J --> K[Consider OOH + Social Amplification];
    J --> L[Optimize Ad Creative for Narrative Momentum];
```
Sources: [skills/ads/SKILL.md:50](), [skills/ads/references/payback-period.md:7-70]()

---

