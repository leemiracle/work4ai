<!-- source: DeepWiki mcp.deepwiki.com · repo coreyhaines31/marketingskills · extra page Timeline Analysis, Funnel Hack & Play Routing · fetched 2026-11-19 -->

# Timeline Analysis, Funnel Hack & Play Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/reverse-engineer-marketing/SKILL.md](skills/reverse-engineer-marketing/SKILL.md)
- [skills/reverse-engineer-marketing/evals/evals.json](skills/reverse-engineer-marketing/evals/evals.json)
- [skills/reverse-engineer-marketing/references/content-teardown.md](skills/reverse-engineer-marketing/references/content-teardown.md)
- [skills/reverse-engineer-marketing/references/data-sources.md](skills/reverse-engineer-marketing/references/data-sources.md)
- [skills/reverse-engineer-marketing/references/funnel-hack.md](skills/reverse-engineer-marketing/references/funnel-hack.md)
- [skills/reverse-engineer-marketing/references/go-inside.md](skills/reverse-engineer-marketing/references/go-inside.md)
- [skills/reverse-engineer-marketing/references/hidden-signals.md](skills/reverse-engineer-marketing/references/hidden-signals.md)
- [skills/reverse-engineer-marketing/references/industries/consumer-hardware.md](skills/reverse-engineer-marketing/references/industries/consumer-hardware.md)
- [skills/reverse-engineer-marketing/references/industries/games-pc-console.md](skills/reverse-engineer-marketing/references/industries/games-pc-console.md)
- [skills/reverse-engineer-marketing/references/play-routing.md](skills/reverse-engineer-marketing/references/play-routing.md)
- [skills/reverse-engineer-marketing/references/playbook-template.md](skills/reverse-engineer-marketing/references/playbook-template.md)
- [skills/reverse-engineer-marketing/references/team-voices.md](skills/reverse-engineer-marketing/references/team-voices.md)
- [skills/reverse-engineer-marketing/references/timeline-analysis.md](skills/reverse-engineer-marketing/references/timeline-analysis.md)

</details>



This page details the advanced stages of the `reverse-engineer-marketing` skill, focusing on how to analyze a company's growth timeline, reverse-engineer its sales funnel, and route the findings into actionable marketing plays. It covers the identification of growth inflections, clustering of marketing moves, correlation analysis, in-depth content teardowns, uncovering hidden signals, and the structured process of funnel hacking. Finally, it explains how to translate these insights into concrete, skill-routed marketing plays using a standardized playbook template.

## Timeline Analysis: Inflections, Move Clusters, and Correlation

The core of timeline analysis is identifying when a company experienced significant growth and correlating those periods with specific marketing activities. This process relies on two primary data files: `traffic.csv` and `moves.csv`.

### Inputs for Analysis

The `timeline-analysis.md` reference [skills/reverse-engineer-marketing/references/timeline-analysis.md:13-27]() specifies the structure for these input files:

*   **`moves.csv`**: Contains one row per dated marketing move. Key columns include `date` (YYYY-MM-DD), `channel` (e.g., search, paid, social), `kind` (e.g., launch, ad-start, pricing-change), `move` (description), `reach`, `link` (evidence URL), and `evidence` (Observed or Inferred).
*   **`traffic.csv`**: Records monthly `visits` and `brand_searches` from a single vendor to ensure consistency.

### Script Computations

The `scripts/teardown.mjs moves` command [skills/reverse-engineer-marketing/references/timeline-analysis.md:31-33]() performs the following computations:

1.  **Growth**: Calculates month-over-month percentage change in visits and brand searches.
2.  **Clusters**: Groups moves that occur within 42 days of each other into "clusters." The credit for any subsequent lift is attributed to the entire cluster, not individual moves [skills/reverse-engineer-marketing/references/timeline-analysis.md:36-37](). This helps mitigate the "timing is a lead, not a verdict" principle [skills/reverse-engineer-marketing/SKILL.md:44]().
3.  **Lift per cluster**: Measures the average growth over the three months following a cluster, minus the average of the three months prior. This is calculated separately for visits and brand searches [skills/reverse-engineer-marketing/references/timeline-analysis.md:38-40]().
4.  **Top clusters**: Identifies the three clusters with the largest visit lift [skills/reverse-engineer-marketing/references/timeline-analysis.md:41]().
5.  **Leading channel**: Computes the Spearman rank correlation between a channel's monthly move count and growth (visits/brand searches) in the same month, one month later, and two months later [skills/reverse-engineer-marketing/references/timeline-analysis.md:42-43](). This helps identify channels that consistently precede growth.

The output is a JSON object containing `clusters`, `top`, and `leading` sections, with clusters also written as a CSV [skills/reverse-engineer-marketing/references/timeline-analysis.md:43]().

### Interpreting the Output

When reading the output, it's crucial to:

*   **Name every move in top clusters**: The lift is "Observed" (numerical data), but the claim that moves *caused* the lift is "Inferred" [skills/reverse-engineer-marketing/references/timeline-analysis.md:45-46]().
*   **Treat leading channels as leads**: High correlation suggests a channel is "worth testing," but it's not definitive proof due to monthly data and overlapping moves [skills/reverse-engineer-marketing/references/timeline-analysis.md:47-48]().
*   **Compare visits vs. brand searches**:
    *   Brand searches up, visits flat: Demand created, but captured elsewhere (direct, AI answers, word-of-mouth) [skills/reverse-engineer-marketing/references/timeline-analysis.md:49-50]().
    *   Visits up, brand searches flat: Growth likely from non-brand search or paid channels [skills/reverse-engineer-marketing/references/timeline-analysis.md:51]().
    *   Both up: Typical after a launch or viral moment [skills/reverse-engineer-marketing/references/timeline-analysis.md:52]().
*   **Identify high reach, no lift moves**: These are candidates for the "plays-to-skip" list [skills/reverse-engineer-marketing/references/timeline-analysis.md:53-54]().
*   **Consider moves before vs. after inflection**: Moves preceding an inflection are stronger candidates for causation than those that follow, which might be a *result* of growth (e.g., increased budget, hiring) [skills/reverse-engineer-marketing/references/timeline-analysis.md:55-56]().

### Confounders

Always list potential confounders that could also explain growth, such as funding rounds, press waves, category-wide surges, seasonality, or vendor estimate changes [skills/reverse-engineer-marketing/references/timeline-analysis.md:58-62]().

```mermaid
graph TD
    A[Start Timeline Analysis] --> B(Input: moves.csv);
    A --> C(Input: traffic.csv);

    B --> D{scripts/teardown.mjs moves};
    C --> D;

    D --> E[Compute Growth: MoM % change];
    D --> F[Cluster Moves: within 42 days];
    D --> G[Calculate Lift per Cluster: 3 months after vs. 3 months before];
    D --> H[Identify Top Clusters: largest visit lift];
    D --> I[Determine Leading Channel: Spearman correlation];

    E --> J(Output: JSON & CSV);
    F --> J;
    G --> J;
    H --> J;
    I --> J;

    J --> K[Interpret Output: Top Clusters, Leading Channel, Visits vs Brand Searches];
    K --> L[Identify Confounders: Funding, Seasonality, etc.];
    L --> M[Formulate Inferred Claims about Growth Drivers];

    style A fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style J fill:#afa,stroke:#333,stroke-width:2px
```
**Timeline Analysis Data Flow**
Sources: [skills/reverse-engineer-marketing/references/timeline-analysis.md:1-62]()

## Content Teardown

The content teardown (Stage 6) focuses on understanding what makes a company's content successful on a channel-by-channel basis. This involves sampling posts, splitting them into performance thirds, analyzing images, and applying channel-specific checklists to identify patterns [skills/reverse-engineer-marketing/references/content-teardown.md:1-11]().

### Sampling and Scoring

*   **Handles**: Only official accounts linked from the target's site or those linking back to it are considered. Founders' personal accounts are included if linked by the site or press [skills/reverse-engineer-marketing/references/content-teardown.md:15-16]().
*   **Window**: Up to 100 posts from the last 180 days per channel, saved to `teardowns/<target>/<channel>/posts.csv` [skills/reverse-engineer-marketing/references/content-teardown.md:17-18]().
*   **Settle time**: Posts younger than 10 days are skipped as their metrics are still evolving [skills/reverse-engineer-marketing/references/content-teardown.md:19]().
*   **Source**: `ScrapeCreators` or `Apify` social actors are used, with LinkedIn posts read manually [skills/reverse-engineer-marketing/references/content-teardown.md:20-21]().
*   **Scoring**: Each channel has specific metrics for scoring posts (e.g., YouTube by views, TikTok by views with saves/shares as tie-breaks) [skills/reverse-engineer-marketing/references/content-teardown.md:23-30]().

### Splitting into Thirds

Posts within a channel are ranked and split into top, middle, and bottom thirds. The analysis focuses on comparing the top and bottom thirds to highlight contrasts, ignoring the middle. If a channel has fewer than 24 settled posts, no pattern is declared [skills/reverse-engineer-marketing/references/content-teardown.md:31-36]().

### Reading Images

Thumbnails, covers, or first slides of top-third posts and a matching number of bottom-third posts are downloaded and opened. Descriptions are based on direct observation of the image, not captions or titles. Undownloaded images are marked as "not read" [skills/reverse-engineer-marketing/references/content-teardown.md:38-43]().

### Channel Checklists

Specific checklists guide the analysis for each platform:

*   **YouTube**: Title word count, numbers, questions, thumbnail elements (face, text, product), format (Shorts vs. long-form) [skills/reverse-engineer-marketing/references/content-teardown.md:46-51]().
*   **TikTok**: Cover frame, opening text, format (talking head, screen recording), sound, length, hashtags, rhythm [skills/reverse-engineer-marketing/references/content-teardown.md:53-57]().
*   **Instagram**: Mix of reels/carousels/images, cover/first slide elements, carousel slide count, caption, grid style [skills/reverse-engineer-marketing/references/content-teardown.md:59-64]().
*   **X**: First line, total length, thread vs. single post, media type, account type (founder vs. brand), sharing numbers [skills/reverse-engineer-marketing/references/content-teardown.md:66-71]().
*   **LinkedIn**: Opening lines, format, people vs. product visuals, company vs. employee posts [skills/reverse-engineer-marketing/references/content-teardown.md:73-77]().
*   **Reddit**: Title pattern, subreddits, self vs. link posts, account affiliation [skills/reverse-engineer-marketing/references/content-teardown.md:79-82]().

### Write-Up and Contact Sheets

The write-up for each channel includes:

*   **What the winners share**: 3-5 counted traits, comparing top vs. bottom thirds. Counts are "Observed," reasons are "Inferred" [skills/reverse-engineer-marketing/references/content-teardown.md:87-89]().
*   **House style**: Recurring elements like colors (with hex values), typography, templates, logo placement [skills/reverse-engineer-marketing/references/content-teardown.md:90]().
*   **Formulas**: 2-3 fill-in templates with real examples [skills/reverse-engineer-marketing/references/content-teardown.md:91-92]().
*   **What changed**: Before vs. after inflection points [skills/reverse-engineer-marketing/references/content-teardown.md:93]().

Contact sheets are generated per channel, displaying top and bottom third samples with scores and dates, to visually verify patterns [skills/reverse-engineer-marketing/references/content-teardown.md:96-97]().

## Go-Inside, Hidden Signals, and Team Voices

These stages involve deeper investigation beyond public-facing content and traffic data.

### Going Inside the Product (Stage 3)

This stage involves simulating a customer journey by signing up, experiencing onboarding, monitoring email sequences, testing upgrade/cancel flows, and interacting with sales/support. This is done under strict rules: real identity, user approval for each action, no payment without explicit consent, and respect for terms of service [skills/reverse-engineer-marketing/references/go-inside.md:1-28]().

Key aspects include:

*   **Setup**: Using a dedicated browser profile and email inbox for the teardown [skills/reverse-engineer-marketing/references/go-inside.md:30-34]().
*   **Sign-up and Onboarding**: Screenshotting every step, noting friction points, trial details, onboarding questions, time to value, and activation nudges [skills/reverse-engineer-marketing/references/go-inside.md:36-50]().
*   **Email Sequence**: Logging all emails for 30-60 days, categorizing them by type, and noting timing and offers [skills/reverse-engineer-marketing/references/go-inside.md:52-63]().
*   **Upgrade and Paywall**: Testing free limits and paywall behavior without paying, noting copy, pricing differences, and framing [skills/reverse-engineer-marketing/references/go-inside.md:65-72]().
*   **Cancel Flow**: Initiating a cancellation to observe save offers and confirmation steps [skills/reverse-engineer-marketing/references/go-inside.md:74-76]().
*   **Sales Process**: If approved, booking a demo to record the booking process, pre-call materials, demo content, pricing, and follow-up cadence [skills/reverse-engineer-marketing/references/go-inside.md:78-92]().
*   **Chat and Support Probe**: Asking key questions to bots/support to capture their positioning and objection handling verbatim [skills/reverse-engineer-marketing/references/go-inside.md:94-101]().
*   **Screenshots and Logging**: Naming screenshots systematically and linking all findings to evidence [skills/reverse-engineer-marketing/references/go-inside.md:103-107]().

### Hidden Signals (Stage 5)

This stage uncovers unannounced moves through infrastructure, archives, paid promotion, and off-website growth counters [skills/reverse-engineer-marketing/references/hidden-signals.md:1-11]().

*   **Infrastructure**: Analyzing DNS records (`teardown.mjs dns`), certificate logs (`teardown.mjs subdomains`), page scripts (`teardown.mjs stack`), UTM parameters, and `robots.txt`/`llms.txt` to find new tools, subdomains, and positioning shifts [skills/reverse-engineer-marketing/references/hidden-signals.md:15-24]().
*   **Archives**: Using Wayback Machine and `teardown.mjs` commands (`hero`, `history`, `sitemap-growth`) to track changes in headlines, pricing, sitemap growth, customer logos, case studies, and old landing pages [skills/reverse-engineer-marketing/references/hidden-signals.md:28-36]().
*   **Paid Promotion**: Identifying newsletter sponsorships, podcast ads, YouTube sponsorships, affiliates, coupon/deal sites, conferences, and influencer programs through targeted searches and `ScrapeCreators` [skills/reverse-engineer-marketing/references/hidden-signals.md:40-50]().
*   **Growth Counters off the Website**: Monitoring review counts (G2, Capterra), app store ranks, developer adoption (GitHub stars), browser extension user counts, community sizes (Discord, Reddit), marketplace listings (Zapier, Shopify), open metrics, and AI referral traffic [skills/reverse-engineer-marketing/references/hidden-signals.md:54-67]().
*   **How They See the Market**: Analyzing competitor targeting (vs. pages, paid search), segment targeting, sales team messaging, and co-marketing partners [skills/reverse-engineer-marketing/references/hidden-signals.md:71-77]().

### Team Voices

This involves collecting public statements from team members (e.g., founders, product leads) on social media, podcasts, interviews, and company blogs. The goal is to identify claims about growth, strategy, or product direction and compare them against the observed data. This helps to understand their narrative and whether it aligns with actual moves and growth.

```mermaid
graph TD
    A[Start Deep Dive] --> B(Go Inside: Stage 3);
    B --> B1(Sign-up & Onboarding);
    B --> B2(Email Sequence);
    B --> B3(Upgrade & Paywall);
    B --> B4(Cancel Flow);
    B --> B5(Sales Process);
    B --> B6(Chat & Support Probe);

    A --> C(Hidden Signals: Stage 5);
    C --> C1(Infrastructure Analysis);
    C1 --> C1a(DNS Records);
    C1a --> C1b(Certificate Logs);
    C1b --> C1c(Page Scripts);
    C1c --> C1d(UTM Parameters);
    C1d --> C1e(robots.txt/llms.txt);

    C --> C2(Archives Analysis);
    C2 --> C2a(Headline History);
    C2a --> C2b(Pricing History);
    C2b --> C2c(Sitemap Growth);
    C2c --> C2d(Customer Logos);
    C2d --> C2e(Case Studies);
    C2e --> C2f(Old Landing Pages);

    C --> C3(Paid Promotion Footprint);
    C3 --> C3a(Newsletter Sponsorships);
    C3a --> C3b(Podcast Ads);
    C3b --> C3c(YouTube Sponsorships);
    C3c --> C3d(Affiliates);
    C3d --> C3e(Coupon/Deal Sites);
    C3e --> C3f(Conferences/Events);
    C3f --> C3g(Influencer Programs);

    C --> C4(Growth Counters Off-Website);
    C4 --> C4a(Review Counts);
    C4a --> C4b(App Store Ranks);
    C4b --> C4c(Developer Adoption);
    C4c --> C4d(Browser Extensions);
    C4d --> C4e(Community Size);
    C4e --> C4f(Marketplace Listings);
    C4f --> C4g(Open Metrics);
    C4g --> C4h(AI Referral Traffic);

    A --> D(Team Voices);
    D --> D1(Public Statements);
    D1 --> D2(Social Media);
    D2 --> D3(Interviews);
    D3 --> D4(Company Blogs);

    B1 --> E[Consolidate Findings];
    B2 --> E;
    B3 --> E;
    B4 --> E;
    B5 --> E;
    B6 --> E;
    C1e --> E;
    C2f --> E;
    C3g --> E;
    C4h --> E;
    D4 --> E;

    style A fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#afa,stroke:#333,stroke-width:2px
```
**Deep Dive: Go-Inside, Hidden Signals, and Team Voices**
Sources: [skills/reverse-engineer-marketing/references/go-inside.md:1-107](), [skills/reverse-engineer-marketing/references/hidden-signals.md:1-78](), [skills/reverse-engineer-marketing/references/team-voices.md]()

## Funnel Hacking

Funnel Hacking (a specific mode of the `reverse-engineer-marketing` skill) involves mapping every step of a target company's sales funnel, from initial ad exposure to post-purchase follow-up. This is done by actively engaging with the target as a customer, under strict ethical guidelines [skills/reverse-engineer-marketing/SKILL.md:36](), [skills/reverse-engineer-marketing/references/funnel-hack.md:1-4]().

### Before You Buy

Crucial rules must be followed:

*   **Budget**: Set a clear budget with the user for purchases and upsells [skills/reverse-engineer-marketing/references/funnel-hack.md:17]().
*   **Buy to keep**: Purchases are made with the intent to keep, not for refunds, unless a legitimate reason arises under the seller's policy [skills/reverse-engineer-marketing/references/funnel-hack.md:18]().
*   **Real identity**: Use the user's real payment method and name [skills/reverse-engineer-marketing/references/funnel-hack.md:19]().
*   **No exploitation**: Do not exploit bugs or unintended discounts [skills/reverse-engineer-marketing/references/funnel-hack.md:20]().
*   **Entry point**: Select a realistic entry point (e.g., an active ad, lead magnet, homepage) and record it [skills/reverse-engineer-marketing/references/funnel-hack.md:21-22]().

### Mapping the Money Path

Every step is screenshotted and recorded in `teardowns/<target>/funnel/steps.csv` [skills/reverse-engineer-marketing/references/funnel-hack.md:25-27](). This includes:

*   **Ad**: Hook, offer, landing page, UTM parameters [skills/reverse-engineer-marketing/references/funnel-hack.md:30]().
*   **Landing page**: Headline, offer stack, proof, guarantee, CTA, page speed [skills/reverse-engineer-marketing/references/funnel-hack.md:31]().
*   **Opt-in**: Fields, lead magnet, consent language, SMS opt-in [skills/reverse-engineer-marketing/references/funnel-hack.md:32]().
*   **Thank-you page**: Immediate next offer [skills/reverse-engineer-marketing/references/funnel-hack.md:33]().
*   **Checkout**: Order bump, payment options, shipping thresholds, subscribe-and-save, trust badges [skills/reverse-engineer-marketing/references/funnel-hack.md:34]().
*   **Upsells and downsells**: Post-checkout offers, prices, and outcomes of declining [skills/reverse-engineer-marketing/references/funnel-hack.md:35]().
*   **Confirmation**: Post-purchase offers, referral prompts, account creation [skills/reverse-engineer-marketing/references/funnel-hack.md:36]().
*   **Follow-up**: Emails and SMS for 30 days, logged as in `go-inside.md` [skills/reverse-engineer-marketing/references/funnel-hack.md:37]().

Side paths like abandoned carts, abandoned opt-ins, popups, webinar funnels, and quiz funnels are also explored and documented [skills/reverse-engineer-marketing/references/funnel-hack.md:40-47](). Urgency elements (countdown timers, stock scarcity) are tested across multiple sessions to determine if they are genuine or staged [skills/reverse-engineer-marketing/references/funnel-hack.md:49-52]().

### Finding Their Tests

*   **`teardown.mjs experiments <domain>`**: Identifies client-side testing tools and readable experiment names (e.g., `pricing_annual_default_v3`) [skills/reverse-engineer-marketing/references/funnel-hack.md:55-56]().
*   **Variant check**: Loading key pages (landing, pricing, checkout) in fresh sessions to detect A/B tests or personalization [skills/reverse-engineer-marketing/references/funnel-hack.md:57-58]().
*   **Dynamic text**: Testing `?keyword=`, `?utm_term=`, or `?q=` parameters to see if headlines adapt [skills/reverse-engineer-marketing/references/funnel-hack.md:59]().
*   **Geo pricing**: Using country proxies to compare prices across regions [skills/reverse-engineer-marketing/references/funnel-hack.md:60]().

### Reading Their Paid Search

Analyzing search results with ads (via SERP API or manual checks) for various queries:

*   **Brand name**: To see if they protect it and who bids on it [skills/reverse-engineer-marketing/references/funnel-hack.md:66]().
*   **User's brand name**: To detect conquesting and analyze their ad copy [skills/reverse-engineer-marketing/references/funnel-hack.md:67]().
*   **Competitors' names**: To identify their perceived rivals [skills/reverse-engineer-marketing/references/funnel-hack.md:68]().
*   **Category terms**: To understand their ad copy and landing pages for generic searches [skills/reverse-engineer-marketing/references/funnel-hack.md:69]().
*   **"[their brand] alternative", "[their brand] pricing"**: To see how they defend their funnel [skills/reverse-engineer-marketing/references/funnel-hack.md:70]().

Conquesting findings are routed to the `ads` and `competitors` skills [skills/reverse-engineer-marketing/references/funnel-hack.md:71]().

### Building the Swipe File

A `swipe.md` file is created in `teardowns/<target>/funnel/` to collect examples of effective marketing copy and design elements, grouped by type (hooks, headlines, offer stacks, CTAs, email subjects) [skills/reverse-engineer-marketing/references/funnel-hack.md:74-83](). This file is handed to `offers`, `copywriting`, and `emails` skills.

### The Funnel Map Deliverable

The final output is `teardowns/<target>/funnel/map.md`, which includes:

1.  **Diagram**: A visual representation of each step with prices and branches [skills/reverse-engineer-marketing/references/funnel-hack.md:89]().
2.  **Offer stack table**: Details of products, prices, anchors, and appearance points [skills/reverse-engineer-marketing/references/funnel-hack.md:90]().
3.  **Follow-up calendar**: Day-by-day log of emails and SMS [skills/reverse-engineer-marketing/references/funnel-hack.md:91]().
4.  **Tests seen**: Tools, config names, and variants [skills/reverse-engineer-marketing/references/funnel-hack.md:92]().
5.  **Urgency check results** [skills/reverse-engineer-marketing/references/funnel-hack.md:93]().
6.  **What to copy and what not to**: With specific skill routing [skills/reverse-engineer-marketing/references/funnel-hack.md:94-95]().
7.  **Spend**: Total cost and any refunds [skills/reverse-engineer-marketing/references/funnel-hack.md:96]().

## Playbook Template and Routing Results to Execution Skills

The ultimate goal of the `reverse-engineer-marketing` skill is to generate actionable marketing plays. These are structured within a `playbook.md` template and routed to specific execution skills.

### Playbook Template

The `playbook.md` template [skills/reverse-engineer-marketing/references/playbook-template.md:1-108]() provides a comprehensive structure for presenting teardown findings:

*   **In Short**: A summary of the curve, top growth clusters, biggest gap for the user, and a recommended play to start immediately [skills/reverse-engineer-marketing/references/playbook-template.md:13-18]().
*   **The Curve and the Moves**: A chart or table showing the traffic curve with pinned marketing moves [skills/reverse-engineer-marketing/references/playbook-template.md:21-26]().
*   **The Funnel**: A table mapping the target's actions across acquisition, activation, revenue, referral, retention, and hiring stages [skills/reverse-engineer-marketing/references/playbook-template.md:29-36]().
*   **Inside the Product**: Details from the "going inside" stage, including sign-up, first result, email sequences, upgrade walls, cancel flows, sales processes, and chat probes [skills/reverse-engineer-marketing/references/playbook-template.md:39-48]().
*   **What the Team Says**: Public claims by the target's team, compared against data [skills/reverse-engineer-marketing/references/playbook-template.md:51-54]().
*   **Hidden Signals**: Infrastructure, positioning shifts, page rollouts, paid promotion, and off-website growth counters [skills/reverse-engineer-marketing/references/playbook-template.md:57-62]().
*   **Content**: Channel-specific analysis of winning traits, house style, and content formulas [skills/reverse-engineer-marketing/references/playbook-template.md:65-70]().
*   **Your Gap**: A comparison table between the target and the user's company across funnel stages [skills/reverse-engineer-marketing/references/playbook-template.md:73-76]().
*   **Plays**: Detailed actionable recommendations, each with evidence, gap addressed, skill for execution, sustaining loop, effort, first result, metric to watch, and a paste-ready prompt [skills/reverse-engineer-marketing/references/playbook-template.md:79-87]().
*   **Plays to Skip**: Explanations for why certain plays are not suitable [skills/reverse-engineer-marketing/references/playbook-template.md:90-91]().
*   **14-Day Start**: A short-term action plan [skills/reverse-engineer-marketing/references/playbook-template.md:94-98]().
*   **Method Notes**: Documentation of sources, unavailable data, accounts created, inferred claims, and data cost [skills/reverse-engineer-marketing/references/playbook-template.md:101-107]().

### Play Routing

Every play is routed to a specific skill for execution and, if applicable, a `marketing-loops` loop for sustained effort [skills/reverse-engineer-marketing/references/play-routing.md:1-4](). The `play-routing.md` reference provides a comprehensive table for this:

```mermaid
graph TD
    A[Teardown Finding] --> B{Play Routing Table};

    subgraph B "Play Routing Table (skills/reverse-engineer-marketing/references/play-routing.md)"
        B1["Page family carrying non-brand traffic"] --> S1[programmatic-seo];
        B2["Comparison or alternative pages ranking"] --> S2[competitors];
        B3["Glossary, guides, or blog driving traffic"] --> S3[content-strategy, copywriting];
        B4["Named and cited first in AI answers"] --> S4[ai-seo];
        B5["Links from many domains to one asset"] --> S5[link-building];
        B6["Free tool or calculator earning traffic"] --> S6[free-tools];
        B7["Long-running ads on a network"] --> S7[ads, ad-creative];
        B8["Founder posts with numbers driving reach"] --> S8[social];
        B9["Content format/formula winning on a channel"] --> S9[social, video];
        B10["Creators teaching the product"] --> S10[influencer-marketing];
        B11["Launch, launch week, or Product Hunt spike"] --> S11[launch];
        B12["Press or podcast runs"] --> S12[public-relations];
        B13["Community threads driving signups"] --> S13[community-marketing];
        B14["'Made with' badge or shared output loop"] --> S14[referrals, signup];
        B15["Affiliate or referral program"] --> S15[referrals];
        B16["Directory and marketplace listings"] --> S16[directory-submissions];
        B17["Fast first result, light sign-up"] --> S17[signup, onboarding];
        B18["Pricing or packaging change lined up with growth"] --> S18[pricing];
        B19["Trial or credit model that converts"] --> S19[paywalls];
        B20["Partner or integration listings"] --> S20[co-marketing];
        B21["Lifecycle email or in-app nudges"] --> S21[emails];
        B22["Lead magnet or gated asset"] --> S22[lead-magnets];
        B23["Outbound to a defined account list"] --> S23[prospecting, cold-email];
        B24["Onboarding email sequence that converts"] --> S24[emails];
        B25["Save offers in the cancel flow"] --> S25[churn-prevention];
        B26["Fast, well-run sales process"] --> S26[sales-enablement, revops];
        B27["Positioning shift before growth"] --> S27[product-marketing, copywriting];
        B28["Newsletter, podcast, or YouTube sponsorships"] --> S28[influencer-marketing];
        B29["Coupon or lifetime-deal distribution"] --> S29[offers];
        B30["Events, virtual events, or conference sponsorships"] --> S30[events];
        B31["Review campaign"] --> S31[referrals];
        B32["Marketplace or integration listing"] --> S32[co-marketing, directory-submissions];
        B33["Order bump, upsell, or downsell sequence"] --> S33[offers, cro];
        B34["Abandoned-cart or abandoned-opt-in flow"] --> S34[emails, sms];
        B35["Quiz or webinar funnel"] --> S35[lead-magnets, events];
        B36["Conquesting ads on competitor names"] --> S36[ads, competitors];
        B37["Industry-specific play from an industry pack"] --> S37[Industry-specific skill];
    end

    S1 --> L1[Programmatic-SEO quality loop];
    S2 --> L2[Keyword-gap loop];
    S3 --> L3[Content-calendar refill loop];
    S4 --> L4[AI-answer check loop];
    S5 --> L5[Backlink-prospecting loop];
    S6 --> L6[One-off build];
    S7 --> L7[Daily-creative-drop loop, Ad-fatigue loop];
    S8 --> L8[Content-repurposing loop];
    S9 --> L9[Niche-outlier loop];
    S10 --> L10[Creator-scouting loop];
    S11 --> L11[Launch-reaction loop];
    S12 --> L12[Newsjacking loop];
    S13 --> L13[Community-engagement loop];
    S14 --> L14[Referral-nudge loop];
    S15 --> L15[Referral-nudge loop];
    S16 --> L16[Directory-submission loop];
    S17 --> L17[Onboarding drop-off loop];
    S18 --> L18[Pricing-page-experiment loop];
    S19 --> L19[Trial-conversion loop];
    S20 --> L20[Partner-pipeline loop];
    S21 --> L21[Lifecycle-email-refresh loop];
    S22 --> L22[Lead-capture-asset loop];
    S23 --> L23[Signal-sweep loop];
    S24 --> L24[Lifecycle-email-refresh loop];
    S25 --> L25[Churn-signal loop];
    S26 --> L26[One-off build];
    S27 --> L27[Claim-drift loop];
    S28 --> L28[Creator-scouting loop];
    S29 --> L29[One-off test];
    S30 --> L30[Per event];
    S31 --> L31[Review-site-management loop];
    S32 --> L32[Partner-pipeline loop];
    S33 --> L33[Pricing-page-experiment loop];
    S34 --> L34[Lifecycle-email-refresh loop];
    S35 --> L35[Lead-capture-asset loop];
    S36 --> L36[Paid-search query-mining loop];
    S37 --> L37[Loop from pack, if any];

    style B fill:#f9f,stroke:#333,stroke-width:2px
    style S1 fill:#ace,stroke:#333,stroke-width:2px
    style S2 fill:#ace,stroke:#333,stroke-width:2px
    style S3 fill:#ace,stroke:#333,stroke-width:2px
    style S4 fill:#ace,stroke:#333,stroke-width:2px
    style S5 fill:#ace,stroke:#333,stroke-width:2px
    style S6 fill:#ace,stroke:#333,stroke-width:2px
    style S7 fill:#ace,stroke:#333,stroke-width:2px
    style S8 fill:#ace,stroke:#333,stroke-width:2px
    style S9 fill:#ace,stroke:#333,stroke-width:2px
    style S10 fill:#ace,stroke:#333,stroke-width:2px
    style S11 fill:#ace,stroke:#333,stroke-width:2px
    style S12 fill:#ace,stroke:#333,stroke-width:2px
    style S13 fill:#ace,stroke:#333,stroke-width:2px
    style S14 fill:#ace,stroke:#333,stroke-width:2px
    style S15 fill:#ace,stroke:#333,stroke-width:2px
    style S16 fill:#ace,stroke:#333,stroke-width:2px
    style S17 fill:#ace,stroke:#333,stroke-width:2px
    style S18 fill:#ace,stroke:#333,stroke-width:2px
    style S19 fill:#ace,stroke:#333,stroke-width:2px
    style S20 fill:#ace,stroke:#333,stroke-width:2px
    style S21 fill:#ace,stroke:#333,stroke-width:2px
    style S22 fill:#ace,stroke:#333,stroke-width:2px
    style S23 fill:#ace,stroke:#333,stroke-width:2px
    style S24 fill:#ace,stroke:#333,stroke-width:2px
    style S25 fill:#ace,stroke:#333,stroke-width:2px
    style S26 fill:#ace,stroke:#333,stroke-width:2px
    style S27 fill:#ace,stroke:#333,stroke-width:2px
    style S28 fill:#ace,stroke:#333,stroke-width:2px
    style S29 fill:#ace,stroke:#333,stroke-width:2px
    style S30 fill:#ace,stroke:#333,stroke-width:2px
    style S31 fill:#ace,stroke:#333,stroke-width:2px
    style S32 fill:#ace,stroke:#333,stroke-width:2px
    style S33 fill:#ace,stroke:#333,stroke-width:2px
    style S34 fill:#ace,stroke:#333,stroke-width:2px
    style S35 fill:#ace,stroke:#333,stroke-width:2px
    style S36 fill:#ace,stroke:#333,stroke-width:2px
    style S37 fill:#ace,stroke:#333,stroke-width:2px
    style L1 fill:#afa,stroke:#333,stroke-width:2px
    style L2 fill:#afa,stroke:#333,stroke-width:2px
    style L3 fill:#afa,stroke:#333,stroke-width:2px
    style L4 fill:#afa,stroke:#333,stroke-width:2px
    style L5 fill:#afa,stroke:#333,stroke-width:2px
    style L6 fill:#afa,stroke:#333,stroke-width:2px
    style L7 fill:#afa,stroke:#333,stroke-width:2px
    style L8 fill:#afa,stroke:#333,stroke-width:2px
    style L9 fill:#afa,stroke:#333,stroke-width:2px
    style L10 fill:#afa,stroke:#333,stroke-width:2px
    style L11 fill:#afa,stroke:#333,stroke-width:2px
    style L12 fill:#afa,stroke:#333,stroke-width:2px
    style L13 fill:#afa,stroke:#333,stroke-width:2px
    style L14 fill:#afa,stroke:#333,stroke-width:2px
    style L15 fill:#afa,stroke:#333,stroke-width:2px
    style L16 fill:#afa,stroke:#333,stroke-width:2px
    style L17 fill:#afa,stroke:#333,stroke-width:2px
    style L18 fill:#afa,stroke:#333,stroke-width:2px
    style L19 fill:#afa,stroke:#333,stroke-width:2px
    style L20 fill:#afa,stroke:#333,stroke-width:2px
    style L21 fill:#afa,stroke:#333,stroke-width:2px
    style L22 fill:#afa,stroke:#333,stroke-width:2px
    style L23 fill:#afa,stroke:#333,stroke-width:2px
    style L24 fill:#afa,stroke:#333,stroke-width:2px
    style L25 fill:#afa,stroke:#333,stroke-width:2px
    style L26 fill:#afa,stroke:#333,stroke-width:2px
    style L27 fill:#afa,stroke:#333,stroke-width:2px
    style L28 fill:#afa,stroke:#333,stroke-width:2px
    style L29 fill:#afa,stroke:#333,stroke-width:2px
    style L30 fill:#afa,stroke:#333,stroke-width:2px
    style L31 fill:#afa,stroke:#333,stroke-width:2px
    style L32 fill:#afa,stroke:#333,stroke-width:2px
    style L33 fill:#afa,stroke:#333,stroke-width:2px
    style L34 fill:#afa,stroke:#333,stroke-width:2px
    style L35 fill:#afa,stroke:#333,stroke-width:2px
    style L36 fill:#afa,stroke:#333,stroke-width:2px
    style L37 fill:#afa,stroke:#333,stroke-width:2px
```
**Play Routing to Skills and Loops**
Sources: [skills/reverse-engineer-marketing/references/play-routing.md:14-52]()

Each play's prompt is carefully crafted to include:

1.  **The skill**: Explicitly names the skill to be used (e.g., "Use the `programmatic-seo` skill.") [skills/reverse-engineer-marketing/references/play-routing.md:62]().
2.  **The evidence**: What the target did and a link to the evidence [skills/reverse-engineer-marketing/references/play-routing.md:63]().
3.  **The user's version**: How the user should adapt the play, scaled to their context [skills/reverse-engineer-marketing/references/play-routing.md:64]().
4.  **The formula or house style**: For content-related plays [skills/reverse-engineer-marketing/references/play-routing.md:65]().
5.  **The metric**: What to track and when to check it [skills/reverse-engineer-marketing/references/play-routing.md:66]().

An example prompt demonstrates this structure:
`Use the programmatic-seo skill. Acme's /templates/* family (480 pages, observed in their sitemap, 2026-10-30) carried about 41% of their non-brand search traffic, and it existed four months before their growth inflection. We have 12 template pages. Plan a template page family for our invoicing product: the template types our customers search for, the page structure, the data each page needs, and internal links from our pricing and features pages. Start with the 20 highest-volume template keywords. Track impressions for /templates/ in Search Console weekly, and check at 60 days.` [skills/reverse-engineer-marketing/references/play-routing.md:70]()

Plays that depend on unique advantages of the target (e.g., funding, audience, founder fame) are listed as "Plays to Skip" [skills/reverse-engineer-marketing/references/playbook-template.md:90-91]().

Sources:
- [skills/reverse-engineer-marketing/SKILL.md:36]()
- [skills/reverse-engineer-marketing/references/content-teardown.md:1-97]()
- [skills/reverse-engineer-marketing/references/data-sources.md:1-100]()
- [skills/reverse-engineer-marketing/references/funnel-hack.md:1-96]()
- [skills/reverse-engineer-marketing/references/go-inside.md:1-107]()
- [skills/reverse-engineer-marketing/references/hidden-signals.md:1-78]()
- [skills/reverse-engineer-marketing/references/industries/consumer-hardware.md:1-87]()
- [skills/reverse-engineer-marketing/references/industries/games-pc-console.md:1-83]()
- [skills/reverse-engineer-marketing/references/play-routing.md:1-70]()
- [skills/reverse-engineer-marketing/references/playbook-template.md:1-133]()
- [skills/reverse-engineer-marketing/references/team-voices.md]()
- [skills/reverse-engineer-marketing/references/timeline-analysis.md:1-62]()

---

