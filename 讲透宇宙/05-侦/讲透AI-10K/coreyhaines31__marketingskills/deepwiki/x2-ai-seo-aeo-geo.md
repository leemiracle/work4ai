<!-- source: DeepWiki mcp.deepwiki.com · repo coreyhaines31/marketingskills · extra page AI SEO (AEO/GEO) · fetched 2026-11-19 -->

# AI SEO (AEO/GEO)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/ad-creative/references/creative-roadmap.md](skills/ad-creative/references/creative-roadmap.md)
- [skills/ad-creative/references/hook-system.md](skills/ad-creative/references/hook-system.md)
- [skills/ads/references/meta-andromeda-playbook.md](skills/ads/references/meta-andromeda-playbook.md)
- [skills/ai-seo/SKILL.md](skills/ai-seo/SKILL.md)
- [skills/ai-seo/evals/evals.json](skills/ai-seo/evals/evals.json)
- [skills/ai-seo/references/agent-defaults.md](skills/ai-seo/references/agent-defaults.md)
- [skills/ai-seo/references/agent-readiness.md](skills/ai-seo/references/agent-readiness.md)
- [skills/ai-seo/references/citations-vs-recommendations.md](skills/ai-seo/references/citations-vs-recommendations.md)
- [skills/ai-seo/references/content-types.md](skills/ai-seo/references/content-types.md)
- [skills/ai-seo/references/format-volatility.md](skills/ai-seo/references/format-volatility.md)
- [skills/ai-seo/references/linkedin-ai-citations.md](skills/ai-seo/references/linkedin-ai-citations.md)
- [skills/ai-seo/references/multilingual-and-commerce.md](skills/ai-seo/references/multilingual-and-commerce.md)
- [skills/ai-seo/references/platform-ranking-factors.md](skills/ai-seo/references/platform-ranking-factors.md)
- [skills/ai-seo/references/positioning-and-consensus.md](skills/ai-seo/references/positioning-and-consensus.md)
- [skills/ai-seo/references/prompt-portfolio.md](skills/ai-seo/references/prompt-portfolio.md)
- [skills/ai-seo/references/youtube-ai-citations.md](skills/ai-seo/references/youtube-ai-citations.md)

</details>



## Purpose and Scope

This page documents the `ai-seo` skill (`[skills/ai-seo/SKILL.md:1-10]()`), which provides expertise in optimizing content for AI search engines, answer engines, and language model citations. The skill covers optimization across Google AI Overviews, ChatGPT, Perplexity, Claude, Gemini, and Microsoft Copilot. 

For traditional technical SEO audits, see [SEO Audit](4.5.1). For structured data implementation, see [Schema Markup](4.5.4). For programmatic generation, see [Programmatic SEO & Site Architecture](4.5.3).

Sources: `[skills/ai-seo/SKILL.md:1-10]()`, `[skills/ai-seo/SKILL.md:58-60]()`

---

## Skill Structure & Reference Architecture

The `ai-seo` skill is structured as a markdown-based knowledge module per the Agent Skills specification (`[skills/ai-seo/SKILL.md:1-6]()`), routing user queries to specialized local reference guides (`[skills/ai-seo/SKILL.md:12-33]()`).

Title: "AI SEO Skill and Reference Routing Architecture"
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["User: 'How do I show up in ChatGPT or Perplexity?'"]
        NL2["User: 'Is our site agent-ready for WebMCP?'"]
    end

    subgraph "Code Entity Space"
        SKILL["skills/ai-seo/SKILL.md"]
        REF_AR["skills/ai-seo/references/agent-readiness.md"]
        REF_PF["skills/ai-seo/references/platform-ranking-factors.md"]
        REF_CR["skills/ai-seo/references/citations-vs-recommendations.md"]
        EVAL["skills/ai-seo/evals/evals.json"]
    end

    NL1 --> SKILL
    NL2 --> SKILL
    SKILL -->|"Routes to"| REF_AR
    SKILL -->|"Routes to"| REF_PF
    SKILL -->|"Routes to"| REF_CR
    SKILL -->|"Validated by"| EVAL
```
Sources: `[skills/ai-seo/SKILL.md:1-33]`, `[skills/ai-seo/evals/evals.json:1-18]`

---

## Platform Ranking Factors & Sources

Each AI search platform utilizes distinct search backends, indexing strategies, and ranking models (`[skills/ai-seo/references/platform-ranking-factors.md:1-3]()`). 

| Platform | Search Backend | Primary Ranking Signals | Unique Differentiator |
|----------|---------------|-------------------------|----------------------|
| **Google AI Overviews** | Google Index | E-E-A-T, schema markup, organic rank correlation | High overlap with organic search; extracts passages from top results (`[skills/ai-seo/references/platform-ranking-factors.md:23-38]()`) |
| **ChatGPT** | Bing-based index | Referring domains, content-answer fit | Strong correlation with domain authority; freshness multipliers (`[skills/ai-seo/references/platform-ranking-factors.md:43-61]()`) |
| **Perplexity** | Multi-index + Reranking | FAQ schema, PDFs, publishing velocity | Time-decay algorithm favoring fresh publishers (`[skills/ai-seo/references/platform-ranking-factors.md:66-70]()`) |
| **Microsoft Copilot** | Bing Index | Authority, page speed, entity definitions | Integrated entity graph signals (`[skills/ai-seo/references/platform-ranking-factors.md:1-77]()`) |

Sources: `[skills/ai-seo/SKILL.md:41-78]()`, `[skills/ai-seo/references/platform-ranking-factors.md:1-102]()`

---

## Agent Readiness, WebMCP, and Agent Defaults

AI visibility requires not only extractable content but also complete access for automated agents (`[skills/ai-seo/references/agent-readiness.md:1-4]`). The **AgentReady** standard (`[agentready.org]`, established October 2026) categorizes requirements into find, read, and act tiers (`[skills/ai-seo/references/agent-readiness.md:16-18]()`).

- **Access (Find):** Core content must reside in the initial HTML response (most agents do not execute client-side JavaScript) (`[skills/ai-seo/references/agent-readiness.md:40-40]()`). Bot protection firewalls must allow verified search bots (`OAI-SearchBot`, `PerplexityBot`, `Claude-SearchBot`) (`[skills/ai-seo/references/agent-readiness.md:41-41]()`).
- **Discovery:** Maintain a deliberate `robots.txt` stance (`[skills/ai-seo/references/agent-readiness.md:47-47]()`), valid sitemaps (`[skills/ai-seo/references/agent-readiness.md:49-49]()`), and clean link structures pointing to machine-readable files (`[skills/ai-seo/references/agent-readiness.md:50-50]()`).
- **Agent Defaults:** For technical products, coding agents (like Claude Code) choose default tools and dependencies during tasks (`[skills/ai-seo/references/agent-defaults.md:1-5]()`). Optimization requires task-shaped documentation pages, plain-text pricing sheets, and frictionless setup commands (`[skills/ai-seo/references/agent-defaults.md:24-35]()`).

Sources: `[skills/ai-seo/references/agent-readiness.md:1-53]()`, `[skills/ai-seo/references/agent-defaults.md:1-65]()`

---

## Open Knowledge Format (OKF) & Machine-Readable Files

To support autonomous consumption, modern architectures implement machine-readable documentation bundles (`[skills/ai-seo/references/okf.md:1-13]()`).

1. **`llms.txt`**: A concise signpost file placed at the domain root summarizing core documentation paths and endpoints (`[skills/ai-seo/references/agent-readiness.md:51-51]()`).
2. **`llms-full.txt`**: A comprehensive single-file compilation of site content, allowing agents to ingest the entire corpus in one retrieval request (`[skills/ai-seo/references/agent-readiness.md:52-52]()`).
3. **Open Knowledge Format (OKF)**: Standardized markdown bundles organized hierarchically for ingestion by AI catalogs and knowledge repositories (`[skills/ai-seo/references/platform-ranking-factors.md:39-40]()`).

Sources: `[skills/ai-seo/references/platform-ranking-factors.md:39-40]()`, `[skills/ai-seo/references/agent-readiness.md:51-53]()`

---

## Citations vs. Recommendations: The Visibility Ladder

Model citation and brand recommendation are distinct phenomena (`[skills/ai-seo/references/citations-vs-recommendations.md:1-3]()`). 

### The Four Rungs of the Visibility Ladder
- **1. Retrieved:** The model fetches the page during background vector or web search (`[skills/ai-seo/references/citations-vs-recommendations.md:15-15]()`).
- **2. Cited:** The URL is explicitly listed as a source link in the answer output (`[skills/ai-seo/references/citations-vs-recommendations.md:16-16]()`).
- **3. Mentioned:** The brand name appears directly within the generated prose (`[skills/ai-seo/references/citations-vs-recommendations.md:17-17]()`).
- **4. Recommended:** The product is endorsed on the buyer's active shortlist, driven primarily by aggregate web consensus rather than on-page markup (`[skills/ai-seo/references/citations-vs-recommendations.md:18-20]()`).

### The Self-Promotional Listicle Risk
For emerging brands, publishing self-ranked "Best [Category]" guides often results in the model citing the research while recommending established market leaders instead (`[skills/ai-seo/references/citations-vs-recommendations.md:28-35]()`).

Sources: `[skills/ai-seo/references/citations-vs-recommendations.md:1-66]()`

---

## Prompt Portfolio & Testing Methodology

Evaluating AI visibility requires structured prompt portfolio design rather than isolated keyword checks (`[skills/ai-seo/references/prompt-portfolio.md:1-7]()`).

- **Portfolio Construction:** Group prompts into *Stable Core* (trend measurement), *Exploratory* (emerging search intent), and *Diagnostic Controls* (baseline validation) (`[skills/ai-seo/references/prompt-portfolio.md:35-42]()`).
- **Multi-Turn Conversations:** Because commercial purchasing queries involve sequential dialogue, testing must incorporate multi-turn follow-ups (defining needs, building shortlists, comparing, and validating risks) (`[skills/ai-seo/references/prompt-portfolio.md:76-91]()`).
- **Statistical Rigor:** Run each prompt 3–5 times per platform in fresh sessions to calculate reliable citation rates (`[skills/ai-seo/references/format-volatility.md:80-89]()`).

Sources: `[skills/ai-seo/references/prompt-portfolio.md:1-92]`, `[skills/ai-seo/references/format-volatility.md:80-95]`

---

## Format Volatility, Multilingual, and Commerce Surfaces

- **Format Volatility:** Major updates (such as ChatGPT's 5.6 release) have demonstrated a sharp demotion of aggregator formats like "Top 10" listicles and generic comparison pages in favor of official primary-source documentation and owned product pages (`[skills/ai-seo/references/format-volatility.md:7-29]()`).
- **Multilingual AEO:** Query language drastically alters citation mix; configurations must be tested and reported separately per language and regional market (`[skills/ai-seo/references/multilingual-and-commerce.md:5-19]()`).
- **AI Shopping Surfaces:** Product feeds, canonical merchant attributes, and structured catalog data govern visibility in dedicated shopping agents (`[skills/ai-seo/references/multilingual-and-commerce.md:21-51]()`).

Sources: `[skills/ai-seo/references/format-volatility.md:1-95]`, `[skills/ai-seo/references/multilingual-and-commerce.md:1-56]`

---

## Implementation Tools & Measurement Data Flow

AI visibility performance is monitored and audited via zero-dependency CLI integrations and programmatic tracking tools (`[skills/ai-seo/SKILL.md:218-228]()`).

Title: "AI SEO Monitoring Data Flow and Tool Execution"
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_QUERY["User requests AI visibility audit"]
    end

    subgraph "Code Entity Space"
        SKILL_FILE["skills/ai-seo/SKILL.md"]
        CLI_GSC["tools/gsc.js"]
        CLI_SEMRUSH["tools/semrush.js"]
        CLI_AHREFS["tools/ahrefs.js"]
        CLI_GA4["tools/ga4.js"]
        EVAL_FILE["skills/ai-seo/evals/evals.json"]
    end

    NL_QUERY --> SKILL_FILE
    SKILL_FILE -->|"Executes search analysis"| CLI_GSC
    SKILL_FILE -->|"Queries keyword rank"| CLI_SEMRUSH
    SKILL_FILE -->|"Fetches backlinks"| CLI_AHREFS
    SKILL_FILE -->|"Monitors referral traffic"| CLI_GA4
    SKILL_FILE -->|"Validates assertions"| EVAL_FILE
```
Sources: `[skills/ai-seo/SKILL.md:218-228]`, `[skills/ai-seo/evals/evals.json:1-18]`

| Tool Module | Path | Role in AI SEO |
|---|---|---|
| `semrush` | `tools/semrush.js` | Track AI Overview keyword appearances and competitor metrics (`[skills/ai-seo/SKILL.md:221-221]()`) |
| `ahrefs` | `tools/ahrefs.js` | Analyze referring domain profiles and backlink distribution (`[skills/ai-seo/SKILL.md:222-222]()`) |
| `gsc` | `tools/gsc.js` | Inspect URL indexability and traditional organic baseline (`[skills/ai-seo/SKILL.md:223-223]()`) |
| `ga4` | `tools/ga4.js` | Monitor residual referral traffic and branded search spikes (`[skills/ai-seo/SKILL.md:224-224]()`) |

Sources: `[skills/ai-seo/SKILL.md:218-228]`, `[skills/ai-seo/evals/evals.json:1-18]`

---

