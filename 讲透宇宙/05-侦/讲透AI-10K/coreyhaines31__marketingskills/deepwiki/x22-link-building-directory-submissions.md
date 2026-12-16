<!-- source: DeepWiki mcp.deepwiki.com · repo coreyhaines31/marketingskills · extra page Link Building & Directory Submissions · fetched 2026-11-19 -->

# Link Building & Directory Submissions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/directory-submissions/SKILL.md](skills/directory-submissions/SKILL.md)
- [skills/directory-submissions/evals/evals.json](skills/directory-submissions/evals/evals.json)
- [skills/directory-submissions/references/directory-list.md](skills/directory-submissions/references/directory-list.md)
- [skills/directory-submissions/references/positioning-variations.md](skills/directory-submissions/references/positioning-variations.md)
- [skills/directory-submissions/references/submission-tracker-template.csv](skills/directory-submissions/references/submission-tracker-template.csv)
- [skills/link-building/SKILL.md](skills/link-building/SKILL.md)
- [skills/link-building/evals/evals.json](skills/link-building/evals/evals.json)
- [skills/link-building/references/prospecting-and-outreach.md](skills/link-building/references/prospecting-and-outreach.md)
- [skills/link-building/references/risk-policy.md](skills/link-building/references/risk-policy.md)
- [skills/link-building/references/tactics.md](skills/link-building/references/tactics.md)

</details>



This page documents two related but distinct skills: `link-building` and `directory-submissions`. The `link-building` skill focuses on earning backlinks and third-party mentions to improve search rankings and AI citations. The `directory-submissions` skill, on the other hand, is a foundational layer of distribution, specifically dealing with submitting products to various online directories for backlinks, domain rating, and discovery.

## Link Building

The `link-building` skill is designed to help users earn high-quality links and mentions from trusted sites to improve SEO and AI citations. It emphasizes earning links rather than buying them, adhering strictly to Google's spam policies. [skills/link-building/SKILL.md:1-3]()

### Core Philosophy

Every link placement is judged on two outcomes:
1.  **SEO:** Does it pass authority to a page that needs to rank?
2.  **AI Citations:** Is it a page AI engines cite for the category's prompts? Mentions help even without a direct link. [skills/link-building/SKILL.md:13-15]()

### Workflow and Tactics

The skill follows a structured workflow, starting with confirming that links are indeed the bottleneck, ensuring there's something valuable to link to, and then selecting appropriate tactics.

#### 1. Confirm Links Are the Bottleneck
Before any outreach, the skill ensures that the target page itself is optimized (indexed, matches intent, covers top results). It then performs a page-level link gap analysis, comparing referring domains to the target page against competitors. [skills/link-building/SKILL.md:33-38]()

**Link Gap Analysis**
```mermaid
graph TD
    A[Target Page] --> B{Is Page Indexed & Intent Matched?};
    B -- No --> C[Fix Page (seo-audit)];
    B -- Yes --> D[Compare Referring Domains to Top 3-5 Competitors];
    D -- "Competitors have >2x links" --> E[Authority Gap: Link Building];
    D -- "Similar link counts" --> F[Content/Intent Gap: Fix Page (seo-audit)];
    D -- "Competitors rank with few links" --> G[Low Competition: Improve Content/Internal Links];
    D -- "Domain has few links anywhere" --> H[Foundation Gap: Directories, Partners, Reclamation];
```
Sources: [skills/link-building/SKILL.md:33-46]()

#### 2. Have Something Worth Linking To
Outreach is more effective when there's a valuable asset to link to. Prioritized assets include:
*   Statistics and data roundups, original data, benchmarks.
*   Free tools and calculators.
*   Glossary and definition pages.
*   Templates, checklists, and examples.
*   Integration and partner pages. [skills/link-building/SKILL.md:53-59]()

#### 3. Pick Tactics by Effort and Quality
The skill recommends starting with high-yield, low-effort tactics.

| Tactic | Effort | Typical Quality | Notes |
| :--- | :--- | :--- | :--- |
| **Unlinked mention reclamation** | Low | High | Ask for links where brand is already mentioned. |
| **Partner, integration, customer, vendor pages** | Low | High, relevant | Leverage existing business relationships. |
| **Moved, broken, redirected links** | Low | Varies | Fix 404s and old URLs. |
| **"Best X" list inclusion** | Medium | High for AI citations | Target listicles cited by AI engines. |
| **Resource and tools pages** | Medium | Medium | Curated lists in the niche. |
| **Broken link replacement** | Medium | Medium | Replace dead links on other sites with your assets. |
| **Expert contributions/guest articles** | Medium–high | Varies widely | Editorial sites only, not "write for us" networks. |
| **Podcast guesting** | Medium | Medium, plus AI citations | Handoff to `public-relations`. |
| **Data-led digital PR/journalist requests** | High | Highest ceiling | Handoff to `public-relations`. |
| **Directories and launch sites** | Low | Foundation only | Handoff to `directory-submissions`. |
| **Review platforms** | Medium | High for AI shortlists | Handoff to `referrals`. |
| **Communities and Reddit** | Ongoing | Mentions, rarely links | Handoff to `community-marketing`. |

Sources: [skills/link-building/SKILL.md:66-80](), [skills/link-building/references/tactics.md:1-106]()

#### 4. Prospect, Qualify, Reach Out
This step involves building a prospect list, qualifying each prospect based on relevance, legitimacy, AI citation potential, and reachability, and then crafting personalized outreach emails. [skills/link-building/SKILL.md:87-88](), [skills/link-building/references/prospecting-and-outreach.md:1-114]()

**Outreach Principles:**
*   Lead with their page, mentioning something specific.
*   One clear ask.
*   Make it easy (exact URL, location).
*   Offer real value (data, fix, quote, free account).
*   Keep it under 100 words.
*   One follow-up only. [skills/link-building/references/prospecting-and-outreach.md:31-39]()

### Risk Policy

The skill strictly adheres to Google's spam policies regarding link building. It explicitly warns against buying or selling links that pass ranking credit, excessive link exchanges, automated link creation, and optimized anchor text in guest posts. [skills/link-building/references/risk-policy.md:5-15]()

**Paid Placements Policy**
```mermaid
graph TD
    A[Paid Placement] --> B{Passes Ranking Credit?};
    B -- Yes --> C{Is rel="sponsored" or "nofollow" used AND disclosed?};
    C -- Yes --> D[Allowed];
    C -- No --> E[Link Spam];
    B -- No --> D;
    E --> F[Decline/Fix];
```
Sources: [skills/link-building/references/risk-policy.md:20-32]()

**Vetting a Link Vendor:**
The skill provides criteria for vetting link building agencies, focusing on whether they sell "do-follow" links, can show real placements, use legitimate sites, allow chosen anchor text, and report on actual rankings/traffic rather than just link counts. [skills/link-building/references/risk-policy.md:35-44]()

Sources:
- [skills/link-building/SKILL.md:1-171]()
- [skills/link-building/references/prospecting-and-outreach.md:1-114]()
- [skills/link-building/references/tactics.md:1-106]()
- [skills/link-building/references/risk-policy.md:1-56]()
- [skills/link-building/evals/evals.json:1-70]()

---

## Directory Submissions

The `directory-submissions` skill documents the process of submitting products to startup, SaaS, AI, agent, MCP, and review directories. Its primary purpose is to build a compounding foundation of backlinks and discovery surface area. This skill distinguishes itself from `launch` (which covers broader launch orchestration) and `programmatic-seo` (which focuses on the landing pages that receive the link equity) by focusing specifically on the directory layer of distribution. [skills/directory-submissions/SKILL.md:3-3]()

### Core Implementation Logic

The skill operates on a "Foundation before Submission" principle. It enforces a strict sequence: building destination pages (competitor alternatives, use-case pages) before submitting to directories to ensure that passed link equity lands on high-converting assets. [skills/directory-submissions/SKILL.md:35-52]()

#### Directory Tiers and Sequencing
Submissions are categorized into multiple tiers, each with specific timing and requirements. The system tracks approximately 100+ directories across these categories. [skills/directory-submissions/references/submission-tracker-template.csv:1-100]()

| Tier | Type | Timing | Key Entities | Typical Count |
| :--- | :--- | :--- | :--- | :--- |
| **Tier 1** | Flagship Launch | Launch Week | Product Hunt, Hacker News, BetaList | ~15 + ~15 (indie) |
| **Tier 2** | Startup/SaaS | Week 1+ Rolling | AlternativeTo, G2, Capterra, SaaSHub | ~50 |
| **Tier 3** | AI Directories | Weeks 1-3 | TAAFT, Futurepedia, Toolify | ~40 |
| **Tier 4** | Agent/MCP | Weeks 1-3 | Official MCP Registry, Glama, APITracker | ~25 |
| **Tier 5** | No-code | Weeks 1-3 | NoCodeFinder, No Code MBA | ~8 |

Sources: [skills/directory-submissions/SKILL.md:90-99](), [skills/directory-submissions/references/directory-list.md:12-151]()

#### Technical Readiness Requirements (Phase 0)
Before any submission, the system validates the "Readiness Assessment" consisting of 9 technical and asset-based checks. Hard blocks include the absence of a pricing page, missing FAQ schema, or lack of structured data (`Organization`, `Product`, `SoftwareApplication`). [skills/directory-submissions/SKILL.md:70-85]()

### Data Flow: From Context to Submission

The skill processes product information through a positioning engine that varies the "Lead Sentence" based on the directory tier to optimize for specific audience intent and avoid duplicate content penalties. [skills/directory-submissions/references/positioning-variations.md:3-19]()

#### Directory Submission Pipeline
The following diagram illustrates how the `directory-submissions` skill transforms `product-marketing-context.md` into tier-specific submissions using the `positioning-variations.md` templates.

**Directory Submission Pipeline**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        PMC[".agents/product-marketing.md"]
        UserGoal["User Intent: 'Submit to AI directories'"]
    end

    subgraph "SkillLogic"
        Skill["skills/directory-submissions/SKILL.md"]
        Readiness["Step 1: Readiness Assessment"]
        TierSelect["Step 2: Choose the Tiers"]
        VarGen["Step 3: Prepare Asset Variations"]
    end

    subgraph "ReferenceAssets"
        DirList["skills/directory-submissions/references/directory-list.md"]
        PosVar["skills/directory-submissions/references/positioning-variations.md"]
        Tracker["skills/directory-submissions/references/submission-tracker-template.csv"]
    end

    PMC --> Skill
    UserGoal --> Skill
    Skill --> Readiness
    Readiness -- "Pass" --> TierSelect
    TierSelect --> DirList
    TierSelect --> VarGen
    VarGen --> PosVar
    VarGen --> Tracker
```
Sources: [skills/directory-submissions/SKILL.md:68-106](), [skills/directory-submissions/references/directory-list.md:1-10]()

### Positioning Engine

The positioning engine uses specific lead sentence patterns defined in `references/positioning-variations.md` to match the mental model of the directory's users.

| Directory Category | Lead Sentence Pattern | Audience Driver |
| :--- | :--- | :--- |
| **AI Directories** | "[Product] uses [AI capability] to [outcome]." | Explicit AI tool search |
| **Agent/MCP** | "[Product] is an MCP-native / agent-native [category]." | Niche technical moat |
| **SaaS/Review** | "[Product] is the [differentiator] alternative to [competitors]." | Comparison intent |
| **Dev Tools** | "[Product] is a [technical category] with [differentiator]." | Technical substance |
| **No-Code** | "[Product] lets you build [output] without code." | Speed over depth |

Sources: [skills/directory-submissions/references/positioning-variations.md:9-19](), [skills/directory-submissions/SKILL.md:56-64]()

#### Positioning Data Mapping
This diagram maps the template variables used in the positioning library to the expected data fields in the marketing context.

**Positioning Data Mapping**
```mermaid
classDiagram
    class PositioningVariations {
        +String lead_sentence_pattern
        +String tagline_template
        +String long_description_template
        +generate_variant(tier)
    }
    class DirectoryList {
        +Int DomainRating
        +Boolean Dofollow
        +String URL
        +Tier tier_assignment
    }
    class SubmissionTracker {
        +CSV template
        +track_status()
    }

    PositioningVariations --|> DirectoryList : "Applied to"
    DirectoryList --|> SubmissionTracker : "Populates"
    
    note for PositioningVariations "Templates from\nskills/directory-submissions/references/positioning-variations.md"
    note for DirectoryList "Catalog from\nskills/directory-submissions/references/directory-list.md"
    note for SubmissionTracker "Schema from\nskills/directory-submissions/references/submission-tracker-template.csv"
```
Sources: [skills/directory-submissions/references/positioning-variations.md:23-147](), [skills/directory-submissions/references/directory-list.md:16-100]()

### Backlink Strategy

The skill prioritizes `dofollow` links from high Domain Rating (DR) sites to increase the site's authority. AI-referred traffic from these directories is noted to convert **6–27× higher** than traditional search. [skills/directory-submissions/SKILL.md:23-25]()

1.  **Tier 1 & 2 (DR 70-93):** Product Hunt (DR 91), G2 (DR 92), Capterra (DR 93). These provide the strongest authority signals. [skills/directory-submissions/references/directory-list.md:18-47]()
2.  **Tier 3 (AI Focus):** There's An AI For That (DR 76), Futurepedia (DR 70), and Toolify.ai (DR 71). These drive high-intent AI traffic. [skills/directory-submissions/references/directory-list.md:107-110]()
3.  **Tier 4 (MCP/Agent Moat):** Submitting to the Official MCP Registry, Glama.ai, and APITracker to capture the emerging AI agent ecosystem. [skills/directory-submissions/references/directory-list.md:144-147]()

#### Submission Tracker
Submissions are tracked using `references/submission-tracker-template.csv`, which includes fields for:
*   `Dofollow` status
*   `DR` (Domain Rating)
*   `Positioning Variant Used`
*   `Backlink Verified` status
*   `Live URL`

[skills/directory-submissions/references/submission-tracker-template.csv:1-10]()

Sources:
- [skills/directory-submissions/SKILL.md:1-106]()
- [skills/directory-submissions/references/directory-list.md:1-155]()
- [skills/directory-submissions/references/positioning-variations.md:1-180]()
- [skills/directory-submissions/references/submission-tracker-template.csv:1-81]()
- [skills/directory-submissions/evals/evals.json:1-80]()

---

