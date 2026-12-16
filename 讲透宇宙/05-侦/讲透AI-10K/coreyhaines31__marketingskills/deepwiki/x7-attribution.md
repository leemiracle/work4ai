<!-- source: DeepWiki mcp.deepwiki.com · repo coreyhaines31/marketingskills · extra page Attribution · fetched 2026-11-19 -->

# Attribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/attribution/SKILL.md](skills/attribution/SKILL.md)
- [skills/attribution/evals/evals.json](skills/attribution/evals/evals.json)
- [skills/attribution/references/attribution-models.md](skills/attribution/references/attribution-models.md)
- [skills/attribution/references/by-business-type.md](skills/attribution/references/by-business-type.md)
- [skills/attribution/references/first-party-tracking.md](skills/attribution/references/first-party-tracking.md)
- [skills/attribution/references/measurement-paradigms.md](skills/attribution/references/measurement-paradigms.md)

</details>


This page documents the `attribution` skill, which helps users understand and implement marketing attribution. It covers various measurement paradigms, attribution models, strategies for first-party tracking, and tailored approaches based on business type. The goal is to provide a comprehensive guide for marketers to accurately assess the impact of their efforts and reconcile data discrepancies across different tools.

The `attribution` skill is designed to address the core challenge of determining which marketing activities lead to conversions and revenue [skills/attribution/SKILL.md:9-10](). It operates on two main pillars:
1.  **Interpretation**: Choosing an attribution model, selecting a measurement approach, and reconciling conflicting data from various tools [skills/attribution/SKILL.md:14-15](). This pillar is relevant for all users, regardless of their engineering capabilities.
2.  **Own your attribution (first-party)**: Instrumenting and stitching attribution directly when the user controls the website or application [skills/attribution/SKILL.md:15-16](). This is the "build track" for users who want to implement custom tracking solutions.

The skill emphasizes that most requests begin with interpretation, with first-party implementation reserved for users who control their own platforms and wish to build custom solutions [skills/attribution/SKILL.md:17-18](). Recommendations are heavily influenced by the business type, sales cycle, and primary conversion goals, often derived from the `.agents/product-marketing.md` context file [skills/attribution/SKILL.md:19]().

## Boundaries
The `attribution` skill explicitly defines what it does *not* cover to avoid overlap with other skills:
*   **General event tracking, tracking plans, UTM setup, GA4/GTM**: These fall under the `analytics` skill. Attribution assumes tracking is already in place, focusing on how touches are linked to conversions and revenue [skills/attribution/SKILL.md:24-25]().
*   **Ad-platform pixels, CAPI, server-side conversion tracking**: These are handled by the `conversion-tracking` skill. Attribution consumes platform-reported numbers and adjusts for bias, rather than setting up pixels [skills/attribution/SKILL.md:26]().
*   **Pipeline stages, lead lifecycle, CRM revenue dashboards**: These are covered by the `revops` skill. Attribution feeds pipeline data but does not define its stages [skills/attribution/SKILL.md:27]().
*   **Measuring AI search visibility**: This is addressed by the `ai-seo` skill. Attribution only notes AI traffic as a blind spot [skills/attribution/SKILL.md:28]().
Sources: [skills/attribution/SKILL.md:22-28]()

## Pillar A — Interpretation

### 1. What attribution can and can't tell you
It's crucial to set realistic expectations about attribution:
*   **Attribution is directional, not truth**: It's a model based on incomplete data, subject to cookie expiration, session fragmentation, offline touches, and cross-device behavior. It should be treated as a strong hint, not a definitive verdict [skills/attribution/SKILL.md:37-38]().
*   **Every model is an opinion**: Different models (e.g., first-touch vs. last-touch) assign credit differently, reflecting varying perspectives on what drives a conversion. Choosing a model means choosing which story to believe [skills/attribution/SKILL.md:39-40]().
*   **The attribution gap is normal**: The sum of conversions reported by individual channels often exceeds the actual number of conversions due to overlapping claims. Real conversions should be counted once, deduplicated against a single source of truth, and platform credit explained separately [skills/attribution/SKILL.md:41-42]().

When a user seeks a single "true" number, the skill reframes the goal as achieving a "defensible, consistent" number and understanding channel trends, acknowledging that an objective truth is elusive [skills/attribution/SKILL.md:43-44]().
Sources: [skills/attribution/SKILL.md:36-44]()

### 2. Attribution models
The skill details various attribution models, including classic rule-based models and data-driven approaches, explaining their strengths, weaknesses, and when they might mislead.

| Model | Credit rule | Best for | How it lies |
|---|---|---|---|
| **First-touch** | 100% to the first known touch | Top-of-funnel / demand-gen valuation; short cycles | Ignores everything that closed the deal; over-credits awareness channels |
| **Last-touch** | 100% to the last touch before conversion | Direct-response, quick e-comm | Over-credits bottom-funnel + branded search/direct; ignores what created demand |
| **Last non-direct** | 100% to last touch, skipping "direct" | A cheap fix for direct pollution | Still single-touch; just moves the blind spot |
| **Linear** | Equal credit to every touch | Long, multi-touch journeys where every step matters | Treats a throwaway visit like a demo; flatters high-frequency channels |
| **Time-decay** | More credit to touches nearer conversion | Longer cycles where recency matters | Under-credits the top of funnel; still an assumption, not a measurement |
| **Position-based (U-shaped)** | 40% first, 40% last, 20% middle | B2B with clear "created" + "closed" moments | The 40/40/20 split is arbitrary; middle touches get shortchanged |
| **Data-driven (algorithmic/Shapley)** | Credit from modeled marginal contribution | High-volume accounts with enough conversions | A black box; needs volume; can't see offline/dark touches it was never fed |
Sources: [skills/attribution/SKILL.md:47-57]()

**Platform availability note:** Google Ads and GA4 have retired most rule-based models, now primarily offering data-driven and last-click. The skill emphasizes teaching the full table of models as *concepts* that can be computed on custom data (CRM, warehouse) rather than just Google dropdown options [skills/attribution/SKILL.md:58-59]().

**Rules of thumb:**
*   For long sales cycles, never report a single model in isolation. Show **first-touch and last-touch side by side** as the truth lies between them, and the gap provides insight [skills/attribution/SKILL.md:61-62]().
*   Data-driven attribution requires significant volume (e.g., ~200 conversions and ~2,000 ad interactions in 30 days for Google). Below this threshold, DDA often defaults to last-click priors, appearing as "noise dressed as science" [skills/attribution/SKILL.md:63-64]().
*   Consistency in model choice and pairing it with an out-of-model sanity check (like self-reported attribution) is more important than the specific model itself [skills/attribution/SKILL.md:65-66]().

For detailed math and worked examples of how different models assign credit, refer to `references/attribution-models.md` [skills/attribution/SKILL.md:67]().
Sources: [skills/attribution/SKILL.md:58-67]()

#### Data-driven / algorithmic attribution (Shapley)
Data-driven attribution (DDA), often powered by the Shapley value from cooperative game theory, determines how much each touch changes the probability of conversion [skills/attribution/references/attribution-models.md:47-48](). It compares conversion rates of journeys with a specific touch versus similar journeys without it, across all possible combinations of other touches [skills/attribution/references/attribution-models.md:53-54](). The credit assigned to a touch is its average marginal lift to conversion probability [skills/attribution/references/attribution-models.md:54]().

**When it's worth it:**
*   **Volume**: DDA requires sufficient conversions to be stable. Google Ads recommends around 200 conversions and 2,000 ad interactions in 30 days for quality [skills/attribution/references/attribution-models.md:58-59]().
*   **Mostly digital and tracked journeys**: Shapley can only weigh touches it is fed. Offline events, dark social, and cookie-lost touches are invisible, making DDA confidently wrong for high-word-of-mouth B2B motions [skills/attribution/references/attribution-models.md:60-61]().

**Limitations:**
*   **Black box**: It's difficult to explain why a channel received a specific percentage of credit [skills/attribution/references/attribution-models.md:63]().
*   **Correlation, not causation**: DDA models co-occurrence with conversion, not direct causation. Incrementality testing is needed to validate its claims [skills/attribution/references/attribution-models.md:64]().
*   **Garbage in**: It inherits all blind spots from tracking. If half of journeys are "direct," DDA will confidently split credit on incomplete data [skills/attribution/references/attribution-models.md:65]().
Sources: [skills/attribution/references/attribution-models.md:47-65]()

#### Choosing an attribution model
A short decision guide for selecting an attribution model:
*   **Short cycle, few touches, small volume**: Use last non-direct, supplemented by a self-reported survey. Avoid over-modeling [skills/attribution/references/attribution-models.md:69]().
*   **Long B2B cycle, clear created/closed moments**: Position-based as the primary model on custom path data, with first-touch and last-touch shown alongside [skills/attribution/references/attribution-models.md:70]().
*   **High volume, mostly digital, need day-to-day allocation**: Data-driven attribution, periodically validated by incrementality tests [skills/attribution/references/attribution-models.md:71]().
*   **Offline + brand-heavy, significant budget**: Rely on Media Mix Modeling (MMM) and incrementality testing instead of user-level models [skills/attribution/references/attribution-models.md:72]().

The key is to **pick one model, stay consistent, and pair it with an out-of-model check**. Model-switching to favor a channel undermines trust in the entire attribution program [skills/attribution/references/attribution-models.md:74]().
Sources: [skills/attribution/references/attribution-models.md:69-74]()

### 3. The three measurement paradigms
Attribution models allocate credit within tracked data, but they don't explain what would have happened anyway. The skill introduces three measurement paradigms that offer increasing rigor and cost to get closer to causality: Multi-Touch Attribution (MTA), Media Mix Modeling (MMM), and Incrementality (experiments) [skills/attribution/references/measurement-paradigms.md:1-3]().

| | **MTA** (multi-touch) | **MMM** (media mix modeling) | **Incrementality** (experiments) |
|---|---|---|---|
| **Approach** | Bottom-up: stitch user-level touches, apply a model | Top-down: regress outcomes vs. spend/factors over time | Controlled: withhold exposure from a group, measure the difference |
| **Answers** | "Which touchpoints are on converting journeys?" | "What's each channel's aggregate contribution?" | "Did this channel *cause* lift I wouldn't have gotten?" |
| **Granularity** | Per user, per touch | Per channel, per week | Per test (one channel/tactic at a time) |
| **Data needed** | Clean cross-device user-level tracking | 2–3 yrs weekly data + spend variation | Ability to withhold + enough volume for significance |
| **Reacts** | Real-time | Slowly (weeks/quarters) | Per test cycle |
| **Handles offline/brand** | No | Yes | Yes (if you can split exposure) |
| **Privacy-durable** | Weak (cookie/ID loss) | Strong (aggregate) | Strong (aggregate) |
| **Cost/effort** | Low–medium | High | Medium–high |
Sources: [skills/attribution/references/measurement-paradigms.md:7-17]()

#### MTA — multi-touch attribution
MTA is the user-level approach most marketers refer to as "attribution," involving stitching a person's touches and applying a credit model [skills/attribution/references/measurement-paradigms.md:19-20](). It's useful for day-to-day tactical decisions, such as assessing if a campaign appears on converting journeys, and is fast and granular if tracking is in place [skills/attribution/references/measurement-paradigms.md:21-22]().

However, MTA is structurally weakening due to data erosion from cookie limits, iOS ATT, browser consent, and ad blockers [skills/attribution/references/measurement-paradigms.md:23-24](). Click-based paths also introduce bias, as impression channels (social, video) often don't register a stitchable touch, leading MTA to systematically over-weight demand-capture channels (search, email) and under-weight demand-creation [skills/attribution/references/measurement-paradigms.md:25-26](). MTA is considered **incomplete and directionally biased**, not a clean lower bound, and should not be the sole basis for large budget reallocations [skills/attribution/references/measurement-paradigms.md:26-28]().
Sources: [skills/attribution/references/measurement-paradigms.md:19-28]()

#### MMM — media/marketing mix modeling
MMM is a top-down statistical model that explains outcomes (revenue, signups) as a function of channel spend and other factors over time [skills/attribution/references/measurement-paradigms.md:31-32](). It uses aggregate time-series data, making it resilient to privacy changes [skills/attribution/references/measurement-paradigms.md:32]().

**Unique benefits:**
*   **Offline + brand + hard-to-track channels**: MMM can account for TV, podcasts, OOH, PR, and organic channels because it works on aggregate spend and outcomes [skills/attribution/references/measurement-paradigms.md:35-36]().
*   **Diminishing returns / saturation curves**: It can identify when additional spend in a channel stops yielding returns [skills/attribution/references/measurement-paradigms.md:37]().
*   **Portfolio view**: It provides insight into how the entire marketing mix drives outcomes [skills/attribution/references/measurement-paradigms.md:38]().

**Costs and weaknesses:**
*   Requires **2–3 years of weekly data** and **real variation in spend** to learn channel effects [skills/attribution/references/measurement-paradigms.md:40-41]().
*   **Correlational and slow**: It reacts in quarters, not days, and cannot inform tomorrow's campaign decisions [skills/attribution/references/measurement-paradigms.md:42]().
*   **Sensitive to specification**: It's a complex modeling exercise where "garbage controls, garbage coefficients" can lead to inaccurate results [skills/attribution/references/measurement-paradigms.md:43]().

MMM is best used for annual/quarterly budget allocation across significant, multi-channel (especially offline-inclusive) spend, with coefficients validated by incrementality tests [skills/attribution/references/measurement-paradigms.md:44-45]().
Sources: [skills/attribution/references/measurement-paradigms.md:31-45]()

#### Incrementality — the experiments
Incrementality is the only paradigm that directly measures *causality* [skills/attribution/references/measurement-paradigms.md:47](). It involves splitting an audience into an **exposed** group and a **withheld/control** group, with the difference in outcomes representing the **incremental lift** caused by the channel [skills/attribution/references/measurement-paradigms.md:48-49]().

**Common designs:**
*   **Geo holdout / geo-lift**: Running a channel in some regions while withholding it from comparable ones to compare outcomes [skills/attribution/references/measurement-paradigms.md:51-52]().
*   **PSA tests**: Showing a public-service ad to the control group instead of the actual ad, isolating the ad's effect from audience-quality bias [skills/attribution/references/measurement-paradigms.md:53-54]().
*   **Ghost ads**: The platform runs the auction but withholds the ad from the control group, logging the impression that *would* have served. This is a cleaner and cheaper alternative to PSA tests [skills/attribution/references/measurement-paradigms.md:55-56]().
*   **Intent-to-treat analysis**: Comparing outcomes based on random assignment to groups, regardless of actual ad exposure, to preserve randomized comparison [skills/attribution/references/measurement-paradigms.md:57-58]().
*   **On-off (pulse) tests**: Switching a channel off for a defined period to examine total outcomes, ideally with randomized regions or time blocks to account for seasonality [skills/attribution/references/measurement-paradigms.md:59-60]().
*   **Holdout audiences**: Withholding a random percentage of an audience from retargeting or email programs to measure true lift [skills/attribution/references/measurement-paradigms.md:61]().

**How to *read* a test:**
*   **Lift = exposed rate − control rate**: The incremental lift is the difference in conversion rates between the exposed and control groups. This highlights that reported ROAS often overstates actual impact by counting conversions that would have happened anyway [skills/attribution/references/measurement-paradigms.md:62]().
Sources: [skills/attribution/references/measurement-paradigms.md:47-62]()

### 4. Approaches by business type
Attribution strategies vary significantly based on business models. The skill outlines playbooks for B2B SaaS and Ecommerce/DTC, and how to blend them for PLG-with-sales models [skills/attribution/references/by-business-type.md:1-3]().

#### B2B SaaS (long cycle, sales-assisted)
**Problem shape**: Journeys are long (weeks to months), involve multiple stakeholders, and include untracked offline touches. Deal values are high, and volume is low, making averages noisy [skills/attribution/references/by-business-type.md:9-10](). Single-touch models are misleading here [skills/attribution/references/by-business-type.md:11-12]().

**Playbook**:
1.  **Source of truth = the CRM**: Revenue is real in the CRM; analytics tools explain where deals originated. Attribution feeds the "source" dimension into `revops` [skills/attribution/references/by-business-type.md:15-16]().
2.  **Models: first-touch + position-based, shown together**: First-touch values demand creation, while position-based credits the "created" and "closed" bookends. Last-touch alone can defund the top of the funnel [skills/attribution/references/by-business-type.md:17-18]().
3.  **Self-reported attribution is crucial**: Asking "How did you first hear about us?" on demo requests or signup forms, and during sales calls, captures untracked word-of-mouth and dark social [skills/attribution/references/by-business-type.md:19-20]().
4.  **Attribute to pipeline stages**: Focus on what drives *qualified pipeline* and *closed revenue*, not just form fills. A channel that fills forms but doesn't close deals is a trap [skills/attribution/references/by-business-type.md:21-22]().
5.  **MTA is weak; incrementality is valuable but awkward**: Low volume makes DDA unreliable and geo-tests difficult. Use **on/off tests** for major programs and rely on self-reported + first-touch for others [skills/attribution/references/by-business-type.md:23-24]().
6.  **Account-level, not just lead-level**: Roll up touches to the *account* level, as individuals at a company may use mixed personal and work emails. This provides a clearer signal for sales reps [skills/attribution/references/by-business-type.md:25-28]().

**Tooling**: CRM (HubSpot/Salesforce), product analytics with user/account UUID identification (see `first-party-tracking.md`), self-reported fields in CRM, and RB2B-style de-anonymization [skills/attribution/references/by-business-type.md:30-31]().

**B2B trap**: Branded search and direct traffic appear as strong "channels" but are where demand created elsewhere cashes out. Segment branded vs. non-branded search and treat large direct shares as evidence of effective, but under-measured, top-of-funnel efforts [skills/attribution/references/by-business-type.md:33-34]().
Sources: [skills/attribution/references/by-business-type.md:7-34]()

#### Ecommerce / DTC (short cycle, self-serve)
**Problem shape**: Journeys are fast (minutes to days), high-volume, and mostly digital. Budget is concentrated in paid social, search, email, and SMS. The main issue is **platform over-attribution**, where Meta and Google claim the same sales [skills/attribution/references/by-business-type.md:28-31]().

**Playbook**:
1.  **Source of truth = your store/backend**: The count of actual orders from Shopify or your payment system is the definitive source. Platform-reported conversions are deduplicated against this total [skills/attribution/references/by-business-type.md:36-37]().
2.  **Distrust platform ROAS**: Post-iOS ATT, platforms model and estimate conversions, leading to inflated reported ROAS. Use it for in-platform optimization but not for cross-channel budget decisions [skills/attribution/references/by-business-type.md:38-39]().
3.  **Last-touch is defensible for quick-turn, impulse SKUs**: For low-consideration purchases, the closing click is often the most significant. It becomes problematic for higher Average Order Value (AOV) items, where it over-credits retargeting and branded search [skills/attribution/references/by-business-type.md:40-41]().
4.  **MMM once spend is material**: For significant spend across multiple channels (paid social, search, offline), MMM helps allocate budget by seeing untrackable channels and saturation curves. For smaller budgets, good UTMs and surveys are more effective [skills/attribution/references/by-business-type.md:42-43]().
5.  **Incrementality on biggest channels**: Geo-holdouts and on/off tests are valuable for retargeting, branded search, and Meta prospecting, which platforms tend to flatter. Incremental CPA (spend ÷ *incremental* orders) should drive budget decisions [skills/attribution/references/by-business-type.md:44-45]().
6.  **Post-purchase survey**: A one-question "How did you hear about us?" on the order confirmation page reveals the impact of dark social, organic TikTok, and word-of-mouth, which often convert as "direct" or branded search [skills/attribution/references/by-business-type.md:46-47]().

**Tooling**: Store/backend as truth, platform pixels + CAPI (setup via `conversion-tracking`), Supermetrics/Coupler for data consolidation, a post-purchase survey app, and MMM tooling for large spends [skills/attribution/references/by-business-type.md:49-50]().

**DTC trap**: Summing platform-reported conversions. If platforms claim more conversions than actual orders, the true number is the actual orders, with overlap allocated via incrementality, not by trusting platform claims [skills/attribution/references/by-business-type.md:51-52]().
Sources: [skills/attribution/references/by-business-type.md:36-52]()

#### Blended / PLG-with-sales
Many modern SaaS businesses combine self-serve signups with sales-assisted motions. The playbook blends the DTC approach for the self-serve funnel and the B2B approach for the sales-assisted funnel [skills/attribution/references/by-business-type.md:49-52]().
Sources: [skills/attribution/references/by-business-type.md:49-52]()

## Pillar B — Own your attribution (first-party)
This pillar focuses on instrumenting and stitching attribution directly when the user controls the site/app. This is the "build track" and is distilled from production builds, remaining tool-agnostic [skills/attribution/references/first-party-tracking.md:1-3](). The core method involves closing the `identify()` gap to join conversions to anonymous browsing history [skills/attribution/references/first-party-tracking.md:9-10]().

### Step 0 — Audit before you build
Before building, audit existing attribution to avoid rebuilding what already works. Check if person profiles carry `$initial_utm_source` or `$initial_referring_domain`, if conversion events break down cleanly by channel, how identity is keyed (email vs. UUID), and if cross-subdomain stitching works [skills/attribution/references/first-party-tracking.md:22-28](). Only instrument genuinely un-joined conversions [skills/attribution/references/first-party-tracking.md:29]().
Sources: [skills/attribution/references/first-party-tracking.md:21-29]()

### Step 1 — Identify at each real conversion
At every conversion moment, call `identify()` with a stable ID and set person properties. This is when the person is created and their first-touch properties are stamped, firing on form success, signup, or first purchase [skills/attribution/references/first-party-tracking.md:33-46]().

```js
// Normalize before use as a distinct_id — analytics tools match exact strings,
// so "Corey@x.com" and "corey@x.com" split into two people otherwise.
export function identifyUser(email) {
  const normalized = email.trim().toLowerCase();
  window.posthog?.identify(normalized, { email: normalized });
}
```
Sources: [skills/attribution/references/first-party-tracking.md:33-46]()

### Step 2 — Stitch conversions on a domain you don't own
When conversions occur on a third-party domain (e.g., SavvyCal, Calendly), the anonymous ID needs to be "smuggled" through the tool's metadata passthrough and then merged back in the webhook [skills/attribution/references/first-party-tracking.md:48-50]().

#### 2a — Capture-phase link decorator
A document-level listener rewrites outbound booking links at click time, appending the anonymous distinct ID to the URL via a `metadata[ph_distinct_id]` parameter. This covers all CTAs without per-link edits [skills/attribution/references/first-party-tracking.md:52-77]().

```js
// Refresh anonymous metadata on each SavvyCal activation; clear stale IDs.
function decorate(e) {
  const anchor = e.target?.closest?.("a[href]");
  if (!(anchor instanceof HTMLAnchorElement)) return;

  let url;
  try { url = new URL(anchor.href); } catch { return; }
  const host = url.hostname;
  if (host !== "savvycal.com" && !host.endsWith(".savvycal.com")) return;

  const distinctId = getPostHogDistinctId();   // anonymous-only — see guard
  if (distinctId) {
    url.searchParams.set("metadata[ph_distinct_id]", distinctId);
  } else {
    // The same anchor may have been decorated before identify() or reset().
    url.searchParams.delete("metadata[ph_distinct_id]");
  }
  anchor.href = url.toString();
}
document.addEventListener("click", decorate, true);    // capture phase
document.addEventListener("auxclick", decorate, true);
```
For inline embeds, the ID is passed in the embed's metadata config [skills/attribution/references/first-party-tracking.md:78-82]().
Sources: [skills/attribution/references/first-party-tracking.md:52-82]()

#### 2b — Read the anonymous id safely
The `getPostHogDistinctId()` function safely retrieves the anonymous distinct ID, preferring the loaded SDK but falling back to the tool's cookie if the SDK is not yet loaded [skills/attribution/references/first-party-tracking.md:84-108](). It includes a guard (`isAnonymousDistinctId`) to ensure only anonymous IDs are returned.

```js
export function getPostHogDistinctId() {
  if (typeof window === "undefined") return null;

  // Prefer the loaded SDK.
  try {
    if (window.posthog?.__loaded) {
      const id = window.posthog.get_distinct_id();
      if (id) return isAnonymousDistinctId(id) ? id : null;
    }
  } catch {}

  // Fall back to PostHog's cookie before the SDK finishes loading.
  try {
    const prefix = `ph_${POSTHOG_API_KEY}_posthog=`;
    const cookie = document.cookie.split(/;\s*/).find(c => c.startsWith(prefix));
    if (!cookie) return null;
    const parsed = JSON.parse(decodeURIComponent(cookie.slice(prefix.length)));
    return typeof parsed.distinct_id === "string" && isAnonymousDistinctId(parsed.distinct_id)
      ? parsed.distinct_id : null;
  } catch { return null; }
}
```
Sources: [skills/attribution/references/first-party-tracking.md:84-108]()

#### 2c — Merge in the webhook
The third-party tool's webhook (e.g., `booking.created`) returns the smuggled metadata. This triggers an identity merge (`$identify`) and a conversion event to the analytics ingestion endpoint. The `userId` (email) is normalized to ensure consistent identity [skills/attribution/references/first-party-tracking.md:111-135]().

```js
// Normalize the booking email the same way the app does (Step 1), or the
// booking person will split from the app-side identity for the same user.
const userId = email.trim().toLowerCase();

const events = [];
if (anonId) {
  events.push({
    event: "$identify",
    distinct_id: userId,                                  // the known person
    properties: { $anon_distinct_id: anonId, $set: { email: userId, name } },  // merge the journey
  });
}
events.push({
  event: "discovery_call_booked",
  distinct_id: userId,
  properties: { booking_id, journey_linked: Boolean(anonId) },  // track the fallback rate
});

// Run after the booking's business-critical work; analytics must not fail it.
try {
```
Sources: [skills/attribution/references/first-party-tracking.md:111-135]()

### Diagram: First-Party Attribution Data Flow
```mermaid
graph TD
    A[Anonymous Visitor] --> B{Marketing Site};
    B -- "1. Browse, generate anon_uuid" --> C[Browser (PostHog SDK)];
    C -- "2. User clicks SavvyCal link" --> D{Link Decorator (JS)};
    D -- "3. Appends metadata[ph_distinct_id]=anon_uuid" --> E[Outbound SavvyCal Link];
    E --> F[Third-Party Domain (SavvyCal.com)];
    F -- "4. User books call, provides email" --> G[SavvyCal Backend];
    G -- "5. booking.created webhook (includes metadata)" --> H[Your Backend (Webhook Handler)];
    H -- "6. Normalize email, extract anon_uuid" --> I{Identify & Merge Logic};
    I -- "7. Fire $identify event (distinct_id=email, $anon_distinct_id=anon_uuid)" --> J[Analytics Ingestion Endpoint];
    I -- "8. Fire conversion event (e.g., discovery_call_booked)" --> J;
    J --> K[Product Analytics Tool (e.g., PostHog)];
    K -- "9. Merges anonymous history to identified person" --> L[Identified Person Profile];
    L --> M[Attribution Reports];

    subgraph "Marketing Site (Your Control)"
        B
        C
        D
        E
    end

    subgraph "Third-Party Service"
        F
        G
    end

    subgraph "Your Backend"
        H
        I
    end

    subgraph "Analytics System"
        J
        K
        L
        M
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#f9f,stroke:#333,stroke-width:2px
    style J fill:#f9f,stroke:#333,stroke-width:2px
    style K fill:#f9f,stroke:#333,stroke-width:2px
    style L fill:#f9f,stroke:#333,stroke-width:2px
    style M fill:#f9f,stroke:#333,stroke-width:2px
```
Sources: [skills/attribution/references/first-party-tracking.md:1-135]()

### Diagram: Code Entity to Natural Language Mapping for First-Party Tracking
```mermaid
graph TD
    subgraph "Natural Language Concepts"
        NL1["Anonymous Visitor"]
        NL2["Identify at Conversion"]
        NL3["Stitch Third-Party Conversions"]
        NL4["Link Decorator"]
        NL5["Read Anonymous ID"]
        NL6["Webhook Merge"]
        NL7["Identified Person Profile"]
    end

    subgraph "Code Entities (skills/attribution/references/first-party-tracking.md)"
        CE1["`window.posthog?.identify(normalized, { email: normalized })`"]
        CE2["`decorate(e)` function"]
        CE3["`document.addEventListener('click', decorate, true)`"]
        CE4["`getPostHogDistinctId()` function"]
        CE5["`url.searchParams.set('metadata[ph_distinct_id]', distinctId)`"]
        CE6["`event: '$identify'`"]
        CE7["`event: 'discovery_call_booked'`"]
        CE8["`distinct_id: userId`"]
        CE9["`$anon_distinct_id: anonId`"]
    end

    NL1 --> CE4;
    NL2 --> CE1;
    NL3 --> CE2;
    NL3 --> CE4;
    NL3 --> CE6;
    NL4 --> CE2;
    NL4 --> CE3;
    NL4 --> CE5;
    NL5 --> CE4;
    NL6 --> CE6;
    NL6 --> CE7;
    NL6 --> CE8;
    NL6 --> CE9;
    NL7 --> CE1;
    NL7 --> CE6;
```
Sources: [skills/attribution/references/first-party-tracking.md:39-42](), [skills/attribution/references/first-party-tracking.md:57-77](), [skills/attribution/references/first-party-tracking.md:88-108](), [skills/attribution/references/first-party-tracking.md:121-132]()

---

