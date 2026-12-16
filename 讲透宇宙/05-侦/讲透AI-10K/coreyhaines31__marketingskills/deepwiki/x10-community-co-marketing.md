<!-- source: DeepWiki mcp.deepwiki.com · repo coreyhaines31/marketingskills · extra page Community & Co-Marketing · fetched 2026-11-19 -->

# Community & Co-Marketing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/churn-prevention/SKILL.md](skills/churn-prevention/SKILL.md)
- [skills/churn-prevention/references/dunning-playbook.md](skills/churn-prevention/references/dunning-playbook.md)
- [skills/co-marketing/SKILL.md](skills/co-marketing/SKILL.md)
- [skills/co-marketing/evals/evals.json](skills/co-marketing/evals/evals.json)
- [skills/co-marketing/references/partnership-types.md](skills/co-marketing/references/partnership-types.md)
- [skills/community-marketing/SKILL.md](skills/community-marketing/SKILL.md)
- [skills/community-marketing/evals/evals.json](skills/community-marketing/evals/evals.json)
- [skills/community-marketing/references/community-models.md](skills/community-marketing/references/community-models.md)
- [skills/copywriting/references/copy-frameworks.md](skills/copywriting/references/copy-frameworks.md)
- [skills/onboarding/SKILL.md](skills/onboarding/SKILL.md)
- [skills/onboarding/evals/evals.json](skills/onboarding/evals/evals.json)
- [skills/onboarding/references/activation-models.md](skills/onboarding/references/activation-models.md)
- [skills/onboarding/references/minimum-path-to-value.md](skills/onboarding/references/minimum-path-to-value.md)

</details>



This page documents two distinct but related marketing strategies: community marketing and co-marketing. Community marketing focuses on building and leveraging online communities for product growth and brand loyalty. Co-marketing involves strategic partnerships with other companies to execute joint campaigns and expand reach.

## Community Marketing

The `community-marketing` skill [skills/community-marketing/SKILL.md:2-3]() is designed to help users build, launch, and scale online communities that drive measurable business outcomes through community-led growth. It provides frameworks for platform selection, member onboarding, engagement rituals, and health monitoring across platforms like Discord, Slack, Circle, and Reddit.

### Purpose and Scope

The skill focuses on moving beyond "product-centric" groups toward "identity-centric" communities [skills/community-marketing/SKILL.md:31-40](). It provides a structured approach to:
*   **The Community Flywheel:** Designing loops where member value leads to content creation and discovery [skills/community-marketing/SKILL.md:52-62]().
*   **Launch Playbooks:** Tactical steps for moving from 0 to 100 members [skills/community-marketing/SKILL.md:68-75]().
*   **Engagement Systems:** Creating rituals and identifying power users to sustain activity [skills/community-marketing/SKILL.md:76-83]().
*   **Metrics & Health:** Technical KPIs to measure stickiness and participation quality [skills/community-marketing/SKILL.md:114-129]().
*   **Support Deflection:** Leveraging community knowledge to reduce official support load [skills/community-marketing/SKILL.md:92-98]().

### System Architecture and Logic

The skill operates by analyzing the product context and community stage to recommend specific playbooks. It integrates with other retention and growth skills to ensure the community serves as a defensive moat against churn.

#### The Community Flywheel Model

The core logic of the skill is based on a compounding loop where value flows to members first, who then generate the social proof required to attract new members.

```mermaid
graph TD
    subgraph "The Flywheel [skills/community-marketing/SKILL.md]"
        A["New Member Joins"] --> B["Member Gets Value"]
        B --> C["Member Engages"]
        C --> D["Member Creates Content/Helps Others"]
        D --> E["Discovery/Word of Mouth"]
        E --> A
    end

    subgraph "System Inputs"
        F[".agents/product-marketing.md"] -.-> A
    end

    subgraph "Related Skills"
        G["referrals skill"]
        H["churn-prevention skill"]
    end

    D -.-> G
    B -.-> H
```

**Sources:** [skills/community-marketing/SKILL.md:52-62](), [skills/community-marketing/SKILL.md:14-15]()

#### Code Entity Mapping
This diagram maps the natural language strategies defined in the skill to the underlying system context and related skill entities.

```mermaid
graph LR
    subgraph "Skill Configuration"
        Trigger["Trigger Phrases: 'community-led growth', 'ambassador program'"]
        Context["product-marketing.md context check"]
    end

    subgraph "Logic Modules [skills/community-marketing/SKILL.md]"
        Launch["Launch Playbook: 0-100"]
        Growth["Growth Sub-system: Rituals"]
        Ambassador["Ambassador/Advocate Program"]
        Support["Support Deflection Logic"]
        Models["Community Models & Scaling Phases"]
    end

    subgraph "External Integrations"
        Ref["referrals skill"]
        Churn["churn-prevention skill"]
        Research["customer-research skill"]
    end

    Context --> Launch
    Launch --> Growth
    Growth --> Ambassador
    Ambassador --> Ref
    Support --> Churn
    Growth --> Research
    Models --> Growth
```

**Sources:** [skills/community-marketing/SKILL.md:2-3](), [skills/community-marketing/SKILL.md:14-15](), [skills/community-marketing/SKILL.md:68-98](), [skills/community-marketing/SKILL.md:100-109]()

### Implementation Details

#### Community Health Metrics
The skill defines specific technical ratios to monitor the health of the community database and engagement logs.

| Metric | Definition | Target/Healthy Range |
| :--- | :--- | :--- |
| **DAU/MAU Ratio** | Stickiness of the community platform | > 20% |
| **New Member Post Rate** | % of new members posting within 7 days | High (indicates successful onboarding) |
| **Thread Reply Rate** | % of posts receiving at least one reply | High (indicates responsiveness) |
| **Lurker Ratio** | Members joined but inactive for 30+ days | Low (indicates retention) |
| **Non-Staff Content %** | Ratio of member posts vs. company posts | High (indicates organic health) |

**Sources:** [skills/community-marketing/SKILL.md:114-123]()

#### Platform Archetypes
The skill provides a selection guide to match product needs with platform technical constraints.

```mermaid
graph LR
    subgraph "Platform Archetypes [skills/community-marketing/SKILL.md]"
        direction TB
        PLAT_DISCORD["Discord: Real-time/Devs"]
        PLAT_SLACK["Slack: B2B/Professional"]
        PLAT_CIRCLE["Circle: Clean UX/Courses"]
        PLAT_REDDIT["Reddit: High-volume/SEO"]
        PLAT_FORUM["Discourse: Technical/Long-form"]
    end

    subgraph "Trade-offs"
        NOISE["High Noise/Search Friction"]
        LIMITS["History Limits (Free)"]
        OWNERSHIP["Low Ownership/Mod Hard"]
        VELOCITY["Slower Velocity"]
    end

    PLAT_DISCORD --> NOISE
    PLAT_SLACK --> LIMITS
    PLAT_REDDIT --> OWNERSHIP
    PLAT_FORUM --> VELOCITY
```

**Sources:** [skills/community-marketing/SKILL.md:101-111]()

#### Community Models
The `community-marketing` skill references `references/community-models.md` to define four primary community models, each tied to a business goal [skills/community-marketing/SKILL.md:103-105](), [skills/community-marketing/references/community-models.md:9-38]().

1.  **Support-Driven:** Focuses on support deflection, where members resolve each other's problems [skills/community-marketing/references/community-models.md:13-18]().
2.  **Product-Development:** Acts as a feedback engine for feature requests and bug reports [skills/community-marketing/references/community-models.md:19-24]().
3.  **Education/Enablement:** Teaches members to succeed with the product to reduce churn [skills/community-marketing/references/community-models.md:25-30]().
4.  **Founder-Led:** Relies on the founder's personal presence to build trust and word-of-mouth, common in early stages [skills/community-marketing/references/community-models.md:31-36]().

Most communities blend these models, often starting Founder-Led and specializing as they scale [skills/community-marketing/references/community-models.md:37-38]().

#### Scaling Phases
The skill also outlines how the community owner's role shifts across scaling phases [skills/community-marketing/references/community-models.md:52-61]():

*   **Foundation (0–100 members):** Role of **Community Architect**, focusing on relationships and culture.
*   **Systems (100–1,000 members):** Role of **Community Manager**, building rituals, moderation, and onboarding paths.
*   **Scale (1,000+ members):** Role of **Community Enabler**, setting up ambassador programs and sub-communities.

### Execution Playbooks

#### Launch Playbook (0-100 Members)
1.  **Manual Recruitment:** Identify 20–50 founding members via 1:1 DMs [skills/community-marketing/SKILL.md:70]().
2.  **Culture Setting:** Define community guidelines that describe the "vibe," modeling great participation [skills/community-marketing/SKILL.md:71]().
3.  **Conversation Seeding:** Pre-populate channels with 5–10 posts (questions, wins, resources) [skills/community-marketing/SKILL.md:72]().
4.  **Social Proof Acquisition:** Respond to every post and welcome members by name to buy social proof [skills/community-marketing/SKILL.md:73]().

#### Growth and Onboarding Sub-system
The skill emphasizes the "New Member Journey" to prevent drop-off:
*   **Pinned Welcome Posts:** Orientation for new arrivals [skills/community-marketing/SKILL.md:79]().
*   **#introduce-yourself Channels:** Low-friction first engagement [skills/community-marketing/SKILL.md:79]().
*   **Community Rituals:** Recurring threads (e.g., "Weekly Wins", "What are you working on?") to build habit [skills/community-marketing/SKILL.md:81]().
*   **Power User Investment:** Identify the 1% of members generating 90% of value for moderator roles or early access [skills/community-marketing/SKILL.md:82]().

#### Ambassador Program Design
To scale growth, the skill provides a framework for advocate programs:
*   **Identification:** Use reviews and social mentions to find candidates who recommend the product unprompted [skills/community-marketing/SKILL.md:86]().
*   **Personalized Outreach:** 1:1 recruitment instead of generic forms [skills/community-marketing/SKILL.md:87]().
*   **Meaningful Benefits:** Offer status, swag, or revenue share rather than just "feature access" [skills/community-marketing/SKILL.md:88]().
*   **Enablement:** Provide referral links and shareable assets [skills/community-marketing/SKILL.md:89]().

#### Support Deflection & Retention
The skill includes a subsystem for community-led support:
*   **Knowledge Base Generation:** Converting top community questions into searchable documentation [skills/community-marketing/SKILL.md:94]().
*   **Expert Recognition:** Using badges and leaderboards to reward members who help others [skills/community-marketing/SKILL.md:95]().
*   **Sentiment Monitoring:** Weekly checks for complaints that serve as early churn signals [skills/community-marketing/SKILL.md:97]().

### Skill Integration

The `community-marketing` skill is designed to work in tandem with other modules in the `marketingskills` repository:

*   **Referral Programs:** Community power users are the primary candidates for the `referrals` skill [skills/community-marketing/SKILL.md:89]().
*   **Churn Prevention:** High DAU/MAU in the community is a leading indicator of retention, and community-led support deflects tickets [skills/community-marketing/SKILL.md:92-97]().
*   **Customer Research:** Community discussions serve as a primary data source for the `customer-research` skill, providing voice-of-customer (VoC) data.

**Sources:** [skills/community-marketing/SKILL.md:84-97](), [skills/community-marketing/SKILL.md:118]()

## Co-Marketing

The `co-marketing` skill [skills/co-marketing/SKILL.md:2-3]() focuses on helping SaaS companies identify ideal partners and brainstorm high-impact joint campaigns. It covers partner identification, partnership types, and various co-marketing campaign formats.

### Purpose and Scope

The `co-marketing` skill is used for:
*   Finding potential co-marketing partners [skills/co-marketing/SKILL.md:17]().
*   Brainstorming campaign ideas with specific partners [skills/co-marketing/SKILL.md:18]().
*   Planning joint launches or promotions [skills/co-marketing/SKILL.md:19]().
*   Evaluating partnership fit [skills/co-marketing/SKILL.md:20]().
*   Structuring co-marketing agreements [skills/co-marketing/SKILL.md:21]().

### Partner Identification Framework

The skill outlines a framework for identifying suitable co-marketing partners [skills/co-marketing/SKILL.md:25-26]():

#### 1. Audience Overlap Analysis
Ideal partners share the same audience but do not compete for the same budget [skills/co-marketing/SKILL.md:29]().
*   **Characteristics:** Same buyer persona, different problem solved; adjacent in workflow; similar company stage; complementary [skills/co-marketing/SKILL.md:31-34]().
*   **Identification Questions:** What tools do customers use? What do they use before/after the product? Who else sells to the ICP? Which integrations are requested? [skills/co-marketing/SKILL.md:37-40]()

#### 2. Partner Scoring Criteria
Potential partners are rated (1-5) on several criteria [skills/co-marketing/SKILL.md:43-54]():
*   **Audience fit:** How closely their audience matches the ICP.
*   **Audience size:** Their reach.
*   **Brand alignment:** Association pride.
*   **Engagement quality:** Active, engaged audience.
*   **Reciprocity potential:** Ability to offer equal value.
*   **Ease of execution:** Presence of a partnerships team, history of co-marketing.

#### 3. Where to Find Partners
*   **Integration ecosystem:** Existing partners, same app marketplace category, platforms the product plugs into [skills/co-marketing/SKILL.md:58-60]().
*   **Adjacent categories:** Tools solving problems before or after yours, or used by the same role in different workflows [skills/co-marketing/SKILL.md:63-65]().
*   **Community signals:** Sponsors of similar podcasts/newsletters, exhibitors at conferences, active in same communities, content shared by audience [skills/co-marketing/SKILL.md:68-71]().
*   **Data sources:** Crossbeam/Reveal for account overlap, customer surveys, G2/Capterra, job postings [skills/co-marketing/SKILL.md:74-78]().

**Sources:** [skills/co-marketing/SKILL.md:25-79]()

### Partnership Types

The `co-marketing` skill categorizes partnerships into five types, with co-marketing being one of them [skills/co-marketing/SKILL.md:82-92](). This taxonomy helps route requests to the appropriate strategy.

```mermaid
graph TD
    A[Partnership Types] --> B{Integrations}
    A --> C{Reseller}
    A --> D{Affiliate}
    A --> E{Co-marketing}
    A --> F{App Store / Marketplace}

    B -- "Retention, Expansion" --> G[Native, Zapier, API-first, Embedded]
    C -- "Distribution, Services Revenue" --> H[20-40% LTV, 2-3x Services]
    D -- "Low-risk, Pay-for-performance" --> I[Commission on Referrals]
    E -- "Borrowed Audience, Brand Halo" --> J[Joint Content/Campaigns]
    F -- "Built-in Distribution" --> K[Platform Ecosystem Listing]
```

**Sources:** [skills/co-marketing/SKILL.md:82-92](), [skills/co-marketing/references/partnership-types.md:9-15]()

#### 1. Integrations
Integrations are foundational, making products sticky and unlocking expansion [skills/co-marketing/references/partnership-types.md:19-20]().
*   **Four ways to build:** Native, Platform via Zapier/Make, API-first, Embedded [skills/co-marketing/references/partnership-types.md:22-25]().
*   **Calendly's staged ladder:** Integrations built in order of buyer intent (Calendar → Sales stack → Marketing stack) [skills/co-marketing/references/partnership-types.md:28-33]().
*   **Marketplace strategy:** Optimize listings like app store optimization (ASO) [skills/co-marketing/references/partnership-types.md:35-37]().
*   **Importance:** 83% of enterprise buyers cite integrations as a purchase factor [skills/co-marketing/references/partnership-types.md:39]().

#### 2. Reseller Programs
Partners sell your product and layer their own services [skills/co-marketing/references/partnership-types.md:43-44]().
*   **Economics:** Resellers earn 20–40% of LTV on software, plus 2–3x in services [skills/co-marketing/references/partnership-types.md:46-47]().
*   **HubSpot's playbook:** Turned marketing agencies into resellers by improving their business [skills/co-marketing/references/partnership-types.md:49-52]().
*   **Enablement:** Key to success, including onboarding, certification, sales collateral, and co-selling support [skills/co-marketing/references/partnership-types.md:54-56]().

#### 3. Affiliate Programs
Pay-for-performance reach where affiliates earn commission on conversions [skills/co-marketing/references/partnership-types.md:60-61]().
*   **Power law:** ~20% of affiliates drive ~80% of revenue; invest disproportionately in super-promoters [skills/co-marketing/references/partnership-types.md:68-70]().
*   **Buyout clauses:** Pay future commissions as a lump sum (e.g., ~12x monthly commission) for super-promoters [skills/co-marketing/references/partnership-types.md:72-74]().
*   **Mechanics:** Commission structures, cookie windows, fraud, and tooling are covered in the `referrals` skill [skills/co-marketing/references/partnership-types.md:76-77]().

#### 4. Co-marketing
Joint campaigns with non-competing peers who share your audience [skills/co-marketing/references/partnership-types.md:80-81]().
*   **Permissionless co-marketing:** Building assets around bigger brands without formal contracts (e.g., Notion templates for Airbnb) [skills/co-marketing/references/partnership-types.md:83-86]().
*   **Content ecosystems:** Leveraging existing platforms with your target audience (e.g., Gong on SaaStr) [skills/co-marketing/references/partnership-types.md:88-90]().

#### 5. App Store / Marketplace
Listing products within a platform's ecosystem to inherit its distribution [skills/co-marketing/references/partnership-types.md:93-94]().
*   **Examples:** Grammarly's Chrome Web Store extension for user acquisition [skills/co-marketing/references/partnership-types.md:96-97]().
*   **Fees:** Model marketplace fees (15–30%) as recurring distribution costs, not one-time acquisition costs [skills/co-marketing/references/partnership-types.md:98-100]().
*   **Platform focus:** Go all-in on one platform if it maps to your ICP (e.g., Arrows with HubSpot) [skills/co-marketing/references/partnership-types.md:100]().

**Sources:** [skills/co-marketing/references/partnership-types.md:1-100]()

### Co-Marketing Campaign Types

The skill categorizes co-marketing campaigns into several types [skills/co-marketing/SKILL.md:103-104]():

#### Content Partnerships
| Format | Effort | Lead Sharing | Best For |
|---|---|---|---|
| **Co-authored blog post** | Low | Shared byline, link exchange | Thought leadership, SEO |
| **Joint ebook/guide** | Medium | Gated, split leads | Lead gen, deeper topic |
| **Research report** | High | Gated, split leads | Authority, PR |
| **Guest newsletter swap** | Low | Each keeps own leads | Audience exposure |
| **Podcast guest exchange** | Low | Each keeps own leads | Relationship building |

#### Webinars & Events
| Format | Effort | Best For |
|---|---|---|
| **Joint webinar** | Medium | Lead gen, product education |
| **Virtual summit panel** | Medium | Multi-partner exposure |
| **Co-hosted workshop** | High | Hands-on education, deeper engagement |
| **Conference booth sharing** | Medium | Cost splitting, audience overlap |
| **Joint happy hour/dinner** | Low | Relationship building at events |

#### Product & Integration Marketing
| Format | Effort | Best For |
|---|---|---|
| **Integration launch** | Medium | Existing integration partners |
| **Joint case study** | Medium | Shared customers |
| **"Better together" landing page** | Low | Integration discovery |
| **Bundle or discount** | Medium | Conversion boost, cross-sell |
| **In-app cross-promotion** | Medium | User activation |

#### Community & Social
| Format | Effort | Best For |
|---|---|---|
| **Social media takeover** | Low | Audience exposure |
| **Joint giveaway/contest** | Low | List building, engagement |
| **Slack/Discord community collab** | Low | Community building |
| **Joint AMA or Twitter Space** | Low | Thought leadership |

**Sources:** [skills/co-marketing/SKILL.md:105-142]()

### Brainstorming Partner Campaigns

When brainstorming with a specific partner, the skill suggests considering [skills/co-marketing/SKILL.md:146-147]():

#### 1. Shared Audience Moments
*   Trigger events relevant to both audiences [skills/co-marketing/SKILL.md:150]().
*   Seasonal moments aligning with both products [skills/co-marketing/SKILL.md:151]().
*   Industry trends affecting both customer bases [skills/co-marketing/SKILL.md:152]().

#### 2. Combined Value Propositions
*   What customers can achieve with both tools that they cannot with one [skills/co-marketing/SKILL.md:155-156]().

**Sources:** [skills/co-marketing/SKILL.md:146-157]()

---

