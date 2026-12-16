<!-- source: DeepWiki mcp.deepwiki.com · repo coreyhaines31/marketingskills · extra page Prospecting · fetched 2026-11-19 -->

# Prospecting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/ads/references/abm-playbook.md](skills/ads/references/abm-playbook.md)
- [skills/cold-email/references/deliverability.md](skills/cold-email/references/deliverability.md)
- [skills/cold-email/references/linkedin-outreach.md](skills/cold-email/references/linkedin-outreach.md)
- [skills/cold-email/references/outbound-plays.md](skills/cold-email/references/outbound-plays.md)
- [skills/cold-email/references/reply-handling.md](skills/cold-email/references/reply-handling.md)
- [skills/cro/references/form.md](skills/cro/references/form.md)
- [skills/prospecting/SKILL.md](skills/prospecting/SKILL.md)
- [skills/prospecting/references/account-research.md](skills/prospecting/references/account-research.md)
- [skills/prospecting/references/b2b-prospecting.md](skills/prospecting/references/b2b-prospecting.md)
- [skills/prospecting/references/compliance.md](skills/prospecting/references/compliance.md)
- [skills/prospecting/references/data-sources.md](skills/prospecting/references/data-sources.md)
- [skills/prospecting/references/saas-prospecting.md](skills/prospecting/references/saas-prospecting.md)
- [skills/prospecting/references/signal-plays.md](skills/prospecting/references/signal-plays.md)
- [skills/prospecting/references/sourcing-and-enrichment.md](skills/prospecting/references/sourcing-and-enrichment.md)
- [skills/sales-enablement/references/cold-call-scripts.md](skills/sales-enablement/references/cold-call-scripts.md)

</details>



The **prospecting** skill (updated to v1.5.0) is a knowledge module designed to find, qualify, and build a list of prospects to reach out to, across B2B SaaS, general B2B, or local small businesses. It transforms a high-level Ideal Customer Profile (ICP) into a verified, ready-to-outreach lead sheet across four distinct motions: B2B SaaS, General B2B, Local SMB, and the newly added **Demand-signal discovery** [skills/prospecting/SKILL.md:1-10]().

The skill focuses on the **list-building and qualification phase**. It is explicitly distinguished from the `cold-email` skill (which handles outreach copy, sending setup, LinkedIn, cadences, and replies) and the `competitor-profiling` skill (which performs deep account-level research) [skills/prospecting/SKILL.md:3-3]().

## Prospecting Branches

Prospecting motions differ enough that the workflow forks at intake. The signals for qualification and the primary data sources vary significantly between them [skills/prospecting/SKILL.md:17-32]().

| Branch | Target Audience | Qualification Signals | Primary Data Sources |
| :--- | :--- | :--- | :--- |
| **SaaS** | SaaS / Digital businesses | Tech stack, funding, hiring, product velocity | LinkedIn, BuiltWith, Crunchbase, Apollo, Clay, ProductHunt |
| **B2B** | Services, Mfg, Enterprise | Industry, size, geography, trigger events, vendor changes | Apollo, ZoomInfo, Clay, LinkedIn Sales Nav, industry directories |
| **Local SMB** | Local shops, clinics, etc. | Active status, website quality, proximity, decision-maker access | Google Maps, Yelp, Facebook, local directories, business websites |
| **Demand-signal** | Early-stage / Beta users | Evidence of exact pain/demand/timing signal from public sources | Forums, communities, reviews, GitHub issues, job posts, launch announcements (via `last30days`, `social-fetch`, scraping) |

### 1. B2B SaaS Branch
Qualified by technographic fit (e.g., uses complementary or competing tools) and growth signals (funding rounds, headcount growth, specific role openings, product velocity) [skills/prospecting/references/saas-prospecting.md:7-25](). It includes specialized patterns like **GitHub Prospecting** for dev-tools, where stargazers of competitor repos are treated as high-intent signals [skills/prospecting/references/saas-prospecting.md:63-73]().

### 2. General B2B Branch
Focuses on industry, size, geographic fit, and buying signals such as trigger events or vendor changes [skills/prospecting/SKILL.md:24-24]().

### 3. Local SMB Branch
Evaluates businesses based on active business status, website status, proximity, and decision-maker access. A common use case is identifying businesses with "No site found" or "Social only" presence for web agency outreach [skills/prospecting/SKILL.md:25-25]().

### 4. Demand-signal Discovery
This branch is used for finding first customers, design partners, or beta users. Unlike firmographic list-building, it mines public discourse (forums, communities, reviews, GitHub issues, job posts, launch announcements) for evidence of exact pain points [skills/prospecting/SKILL.md:26-26](). It prioritizes **recency** using tools like `last30days` or `social-fetch` to find people describing a problem *now* [skills/prospecting/SKILL.md:26-26]().

Sources: [skills/prospecting/SKILL.md:1-32](), [skills/prospecting/references/saas-prospecting.md:7-25](), [skills/prospecting/references/saas-prospecting.md:63-73]()

## Five-Phase Prospecting Framework

Every prospecting engagement follows the same five phases. Tools and qualification signals change per branch; the phases don't [skills/prospecting/SKILL.md:38-39]():

1.  **Phase 1: Define the ICP**: Gathers firmographic, technographic (for SaaS), buying signals, decision-maker profile, and disqualifiers. Pulls from `product-marketing.md` if available [skills/prospecting/SKILL.md:40-52]().
2.  **Phase 2: Build the candidate list (discovery)**: Sources 2–3x more candidates than requested. Combines 2–3 sources for cross-verification (e.g., Apollo + Clay for SaaS/B2B, Google Maps + Yelp for Local SMB). Emphasizes quality over quantity [skills/prospecting/SKILL.md:54-63]().
3.  **Phase 3: Qualify each candidate**: Scores every candidate against the ICP checklist. Requires **evidence** (source URL or two) for each qualification. Assigns confidence levels (High, Medium, Low). Mandates email deliverability verification before adding to the final list [skills/prospecting/SKILL.md:66-75]().
4.  **Phase 4: Score and prioritize**: Applies a rubric of **Hot**, **Warm**, **Cold** for SaaS, B2B, and Local SMB branches. The Demand-signal branch uses a 0–100 demand-fit score [skills/prospecting/SKILL.md:76-84]().
5.  **Phase 5: Output**: Generates a markdown table or CSV. Always includes a "Top outreach targets" section with specific rationale for the top 3-5 leads [skills/prospecting/SKILL.md:85-94]().

### Data Flow and Tool Integration

The following diagram illustrates how the prospecting skill orchestrates various data sources and tools to produce a qualified list.

**Prospecting Data Flow**
```mermaid
graph TD
    subgraph "InputSpace"
        PMC[".agents/product-marketing.md"]
        UserPrompt["User Intent / ICP"]
    end

    subgraph "SkillLogic"
        BranchSelect{"Branch Selection"}
        SaaSBranch["SaaS Branch Logic"]
        B2BBranch["B2B Branch Logic"]
        SMBBranch["Local SMB Branch Logic"]
        DemandBranch["Demand-Signal Branch Logic"]
        ICPDefine["Phase 1: Define ICP"]
        CandidateList["Phase 2: Build Candidate List"]
        QualifyCandidate["Phase 3: Qualify Candidate"]
        ScorePrioritize["Phase 4: Score & Prioritize"]
        OutputFinal["Phase 5: Output"]
    end

    subgraph "DataSourceLayer"
        Apollo["Apollo / ZoomInfo"]
        BuiltWith["BuiltWith / Wappalyzer"]
        Crunchbase["Crunchbase / Pitchbook"]
        Maps["Google Maps / Yelp"]
        Last30["last30days / social-fetch"]
        GH["github-prospects.js CLI"]
        Clay["Clay (Waterfall Enrichment)"]
        HunterSnov["Hunter / Snov (Email Pattern)"]
        Truelist["Truelist (Email Verification)"]
        LinkedInSalesNav["LinkedIn Sales Navigator"]
    end

    PMC --> ICPDefine
    UserPrompt --> ICPDefine
    ICPDefine --> BranchSelect

    BranchSelect --> SaaSBranch
    BranchSelect --> B2BBranch
    BranchSelect --> SMBBranch
    BranchSelect --> DemandBranch

    SaaSBranch --> CandidateList
    B2BBranch --> CandidateList
    SMBBranch --> CandidateList
    DemandBranch --> CandidateList

    CandidateList -- "SaaS/B2B" --> Apollo
    CandidateList -- "SaaS" --> BuiltWith
    CandidateList -- "SaaS" --> Crunchbase
    CandidateList -- "SaaS (Devs)" --> GH
    CandidateList -- "Local SMB" --> Maps
    CandidateList -- "Demand-Signal" --> Last30
    CandidateList -- "Multi-source" --> Clay
    CandidateList -- "Email Pattern" --> HunterSnov
    CandidateList -- "Decision-makers" --> LinkedInSalesNav

    QualifyCandidate -- "Email Verification" --> Truelist

    Apollo --> QualifyCandidate
    BuiltWith --> QualifyCandidate
    Crunchbase --> QualifyCandidate
    Maps --> QualifyCandidate
    Last30 --> QualifyCandidate
    GH --> QualifyCandidate
    Clay --> QualifyCandidate
    HunterSnov --> QualifyCandidate
    LinkedInSalesNav --> QualifyCandidate
    Truelist --> QualifyCandidate

    QualifyCandidate --> ScorePrioritize
    ScorePrioritize --> OutputFinal

    OutputFinal --> FinalList["Qualified Lead Sheet (CSV/MD)"]
```
Sources: [skills/prospecting/SKILL.md:38-94](), [skills/prospecting/references/data-sources.md:7-21](), [skills/prospecting/references/demand-signals.md:45-50]()

## Technical Implementation & Scoring

### Signal Plays and Demand Signals
A list tells you who *could* buy, but a signal tells you who *might* buy now [skills/prospecting/references/signal-plays.md:1-3](). Signals are ranked by their proximity to the product and past customers, from "Your own product usage" (Rank 1) to "Generic third-party intent" (Rank 8) [skills/prospecting/references/signal-plays.md:7-21]().

Signals decay, so freshness windows are critical. For example, a product usage spike requires action within minutes, while a funding announcement has a 30–60 day window [skills/prospecting/references/signal-plays.md:37-49](). Each signal should map to a specific play and opening angle, such as "Sales-assist" for a product limit hit or "Reunion" for a champion job change [skills/prospecting/references/signal-plays.md:53-65]().

**Gap plays** combine a signal (company spending or growing) with a verifiable external gap that the offer fixes. Examples include recent funding with an outdated website, or hiring SDRs but having an unoptimized outbound stack [skills/prospecting/references/signal-plays.md:68-78]().

### Sourcing and Enrichment Playbooks
The skill emphasizes legitimate sourcing methods, explicitly prohibiting bulk scraping of LinkedIn due to ToS violations and GDPR risks [skills/prospecting/references/sourcing-and-enrichment.md:5-6](). The recommended pattern for LinkedIn is to define the audience in Sales Navigator and then pull contacts from a licensed database like Apollo or ZoomInfo [skills/prospecting/references/sourcing-and-enrichment.md:9-10]().

**Waterfall enrichment** is the standard approach: query providers one at a time and stop at the first confident result. Providers are ordered by accuracy for the ICP, then by coverage [skills/prospecting/references/sourcing-and-enrichment.md:28-31](). Clay is a common tool for orchestrating such waterfalls, while aggregators like FullEnrich and LeadMagic offer single API calls [skills/prospecting/references/sourcing-and-enrichment.md:37-38](). A "provider bake-off" is recommended to test accuracy and cost for a specific ICP [skills/prospecting/references/sourcing-and-enrichment.md:40-47]().

### Account Research
Research before outreach aims to find a true, specific reason an account should care now, and the person who owns that problem [skills/prospecting/references/account-research.md:1-2](). The depth of research varies by tier:
*   **Tier 1 accounts**: 10–20 minutes per account, resulting in a full brief including fit, signal, likely priority, evidence (with source URLs), decision-maker, angle, and proof [skills/prospecting/references/account-research.md:7-8]().
*   **Tier 2 accounts**: 2–3 minutes per account, plus shared segment research, yielding one sourced hook per contact [skills/prospecting/references/account-research.md:9-9]().
*   **Tier 3 accounts**: No per-account research, relying solely on the segment brief [skills/prospecting/references/account-research.md:10-10]().

Useful facts are prioritized from job posts, company pages, public statements by leaders, company news, filings, and product reviews [skills/prospecting/references/account-research.md:16-24](). Rules for agent research emphasize facts first, angles second, and quoting sources directly [skills/prospecting/references/account-research.md:41-48]().

### Data Sources
A variety of tools are used depending on the prospecting goal:
*   **Initial firmographic list (B2B / SaaS)**: Apollo, ZoomInfo, Clay [skills/prospecting/references/data-sources.md:11-11]().
*   **Decision-maker mapping**: LinkedIn Sales Navigator (manual), Apollo, ZoomInfo [skills/prospecting/references/data-sources.md:12-12]().
*   **Tech stack qualification (SaaS)**: BuiltWith, Wappalyzer [skills/prospecting/references/data-sources.md:13-13]().
*   **Funding signals (SaaS)**: Crunchbase, Pitchbook [skills/prospecting/references/data-sources.md:14-14]().
*   **Email pattern discovery**: Hunter, Snov, Apollo [skills/prospecting/references/data-sources.md:15-15]().
*   **Email deliverability verification**: Truelist, Hunter, NeverBounce, ZeroBounce [skills/prospecting/references/data-sources.md:16-16]().
*   **Visitor identification (warm intent)**: RB2B, Warmly, Vector, Ploy [skills/prospecting/references/data-sources.md:17-17]().
*   **Intent data**: ZoomInfo Intent, 6sense, Bombora [skills/prospecting/references/data-sources.md:18-18]().
*   **Trigger event monitoring**: Google Alerts, Feedly, LinkedIn Sales Nav alerts [skills/prospecting/references/data-sources.md:19-19]().
*   **Local business discovery**: Google Maps (manual), Yelp, Facebook Pages [skills/prospecting/references/data-sources.md:20-20]().

### Verification Logic (Truelist Integration)
The skill mandates using the Truelist API (`/api/v1/verify_inline`) or its MCP server to check `email_state` (ok, risky, invalid) before any lead is finalized [skills/prospecting/references/data-sources.md:121-136](). This prevents bounce rates from exceeding the 2% threshold that damages sender reputation [skills/cold-email/references/deliverability.md:62-62](). Truelist returns `email_state` (ok / email_invalid / risky / unknown / accept_all) and `email_sub_state` (email_ok / is_disposable / is_role / unknown_error / failed_smtp_check) [skills/prospecting/references/data-sources.md:129-130]().

**Entity Mapping: Natural Language to Code**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        A["'Find SaaS prospects'"]
        B["'Verify email deliverability'"]
        C["'Find recent pain signals'"]
        D["'Enrich contacts with waterfall logic'"]
        E["'Research account for outreach'"]
    end

    subgraph "CodeEntitySpace"
        S1["skills/prospecting/references/saas-prospecting.md"]
        T1["tools/integrations/truelist.md"]
        R1["skills/prospecting/references/demand-signals.md"]
        SE1["skills/prospecting/references/sourcing-and-enrichment.md"]
        AR1["skills/prospecting/references/account-research.md"]
        CLAY["tools/integrations/clay.md"]
    end

    A -- "Triggers SaaS Branch" --> S1
    B -- "Requires API/MCP" --> T1
    C -- "Triggers Demand Branch" --> R1
    D -- "Describes Waterfall Logic" --> SE1
    D -- "Clay Integration" --> CLAY
    E -- "Guides Research Process" --> AR1
```
Sources: [skills/prospecting/references/demand-signals.md:64-76](), [skills/prospecting/references/data-sources.md:121-136](), [skills/prospecting/SKILL.md:76-81](), [skills/prospecting/references/signal-plays.md:1-78](), [skills/prospecting/references/sourcing-and-enrichment.md:5-47](), [skills/prospecting/references/account-research.md:1-48]()

## Compliance Posture

The prospecting skill enforces strict compliance guardrails to protect the user's reputation and legal standing [skills/prospecting/SKILL.md:96-107]():

*   **CAN-SPAM (US)**: Regulates the cold email *send*, not the list build, but requires identifying the source of every email, honoring opt-out requests, and including a physical postal address [skills/prospecting/references/compliance.md:9-17]().
*   **GDPR (EU/UK)**: The strictest framework. Requires a lawful basis (typically "legitimate interest" for B2B), capturing source + date + lawful basis, honoring DSARs, and including a privacy notice/opt-out in the first outreach [skills/prospecting/references/compliance.md:23-49](). Germany has stricter rules requiring prior consent for B2B email [skills/prospecting/references/compliance.md:54-55]().
*   **PECR (UK)**: Sets email rules on top of UK GDPR. Corporate subscribers can be cold-emailed, but sole traders and partnerships need consent [skills/prospecting/references/compliance.md:66-71]().
*   **Spam Act (Australia)**: Consent-based, with inferred consent possible for publicly published business addresses. Address-harvesting software is prohibited [skills/prospecting/references/compliance.md:75-78]().
*   **CASL (Canada)**: Stricter than CAN-SPAM, requiring express or implied consent. Publicly published business addresses can be a defensible basis for cold prospecting [skills/prospecting/references/compliance.md:82-88]().
*   **Platform Terms of Service**:
    *   **LinkedIn**: Sales Navigator is fine as a research tool, but **bulk scraping is an explicit ToS violation** with permanent account ban risk [skills/prospecting/references/data-sources.md:144-153](). LinkedIn actively enforces against scrapers and automation vendors [skills/prospecting/references/compliance.md:96-98](). LinkedIn messages, InMail, and connection requests are personal data subject to GDPR/PECR [skills/prospecting/references/compliance.md:101-102](). Third-party automation tools violate LinkedIn's User Agreement [skills/cold-email/references/linkedin-outreach.md:66-66]().
    *   **Google Maps**: ToS prohibits bulk extraction or productizing Maps data. Browser-assisted research is acceptable, and the Places API is the compliant programmatic way to pull business data [skills/prospecting/references/compliance.md:104-108]().
*   **No Sensitive Traits**: Explicitly prohibits targeting based on protected/sensitive traits (health, finances, politics, religion, family) even when public [skills/prospecting/references/account-research.md:49-49]().
*   **Source Lineage**: Every contact must carry the source (provider or URL), collection date, lawful basis (for EU/UK), and last verification date/result. This answers "where did you get my email?" and enables data deletion requests [skills/prospecting/references/sourcing-and-enrichment.md:87-89]().

Sources: [skills/prospecting/SKILL.md:96-107](), [skills/prospecting/references/compliance.md:1-108](), [skills/prospecting/references/data-sources.md:144-153](), [skills/cold-email/references/linkedin-outreach.md:66-66](), [skills/prospecting/references/account-research.md:49-49](), [skills/prospecting/references/sourcing-and-enrichment.md:87-89]()

---

