<!-- source: DeepWiki mcp.deepwiki.com · repo coreyhaines31/marketingskills · extra page Public Relations · fetched 2026-11-19 -->

# Public Relations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/public-relations/SKILL.md](skills/public-relations/SKILL.md)
- [skills/public-relations/evals/evals.json](skills/public-relations/evals/evals.json)
- [skills/public-relations/references/crisis-communications.md](skills/public-relations/references/crisis-communications.md)
- [skills/public-relations/references/statement-templates.md](skills/public-relations/references/statement-templates.md)
- [skills/public-relations/references/story-angles.md](skills/public-relations/references/story-angles.md)

</details>



## Purpose and Scope

The `public-relations` wiki page documents the `skills/public-relations` module, an AI agent skill focused on earned media, press coverage, journalist outreach, story architecture, and crisis communications for software and AI products [skills/public-relations/SKILL.md:1-6](). It details the mechanics of newsjacking, proactive journalist pitching, story angle taxonomies, podcast guest preparation, and reactive crisis response workflows backed by standardized statement templates.

Sources: [skills/public-relations/SKILL.md:1-6]()

---

## Core Architecture & The PR Mix

The public relations engine operates across four primary operational modes, balancing proactive authority-building with reactive speed [skills/public-relations/SKILL.md:43-52](). The core philosophy emphasizes that earned media acts as a distribution multiplier rather than a direct conversion engine—driving long-term brand legitimacy, search authority, and AI-citation surface area [skills/public-relations/SKILL.md:21-26]().

### Four PR Operational Modes

| Mode | Implementation Focus | Effort Profile | Speed to Coverage |
| :--- | :--- | :--- | :--- |
| **Reactive (Newsjacking)** | Injecting brand POV into trending news cycles | Low–Medium | Hours to Days |
| **Proactive (Pitching)** | Curated media list building and original stories | High | 2–8 Weeks |
| **Inbound (Press Requests)** | Responding to HARO, Qwoted, and Featured queries | Low | Days to Weeks |
| **Owned (Press Page)** | Maintaining a structured press kit and newsroom | One-time setup | N/A |

Sources: [skills/public-relations/SKILL.md:43-52]()

---

## Story Angles & Data Stories

Every pitchable earned-media story must bend toward one of three fundamental shapes rather than focusing purely on product features [skills/public-relations/references/story-angles.md:15-17](). 

### The Three Story Angles
1. **Founding Story**: Focuses on origin, public build milestones, and revenue transparency (exemplified by public building challenges like Pieter Levels' "12 startups in 12 months") [skills/public-relations/references/story-angles.md:19-25]().
2. **David vs Goliath**: Leverages underdog status against a dominant market incumbent (exemplified by Superhuman vs Gmail) [skills/public-relations/references/story-angles.md:27-33]().
3. **Have an Enemy**: Takes a principled stand against a *broken system or industry norm*, never against a named competitor (exemplified by HEY vs Apple App Store policies) [skills/public-relations/references/story-angles.md:35-43]().

### Newsworthy Data Stories and the PR Flywheel
Proprietary datasets packaged as industry benchmarks represent the most reliably pitchable asset class, compounding across AI search answer engines over time [skills/public-relations/references/story-angles.md:47-52](). The **PR Flywheel** repurposes a single core asset (such as a data report or founding POV) across multiple channels: X/LinkedIn threads, blog articles, guest posts, podcast appearances, and durable video content [skills/public-relations/references/story-angles.md:71-87]().

Sources: [skills/public-relations/references/story-angles.md:1-87]()

---

## Crisis Communications & Statement Templates

When incidents occur (data breaches, outages, viral complaints, or executive controversies), reactive PR shifts the objective from earning coverage to rapid, accurate containment [skills/public-relations/references/crisis-communications.md:1-5]().

### Severity Tiers & The First 60 Minutes
Incidents are categorized into four severity tiers ranging from Contained (Tier 1) to Severe/Data Breach (Tier 4) [skills/public-relations/references/crisis-communications.md:47-57](). The first 60 minutes require confirming facts with technical leads, assessing the tier (bringing in legal counsel immediately for Tier 4), designating a sole spokesperson, publishing a holding statement, notifying internal staff, and committing to a public update schedule [skills/public-relations/references/crisis-communications.md:58-66]().

### Statement Templates
Standardized templates govern holding statements, full incident reports, data breach notifications, product outages, customer harm apologies, billing error corrections, and public postmortems located in `references/statement-templates.md` [skills/public-relations/references/statement-templates.md:1-145]().

Sources: [skills/public-relations/references/crisis-communications.md:1-113](), [skills/public-relations/references/statement-templates.md:1-145]()

---

## System to Code Entity Mapping

The following diagrams illustrate the bridge between natural language public relations concepts and the underlying file entities within the repository.

### Diagram 1: PR Skill File Architecture
```mermaid
graph TD
    A["NaturalLanguagePRQuery"] --> B["skills/public-relations/SKILL.md"]
    B --> C["references/story-angles.md"]
    B --> D["references/newsjacking.md"]
    B --> E["references/journalist-pitching.md"]
    B --> F["references/press-platforms.md"]
    B --> G["references/podcast-guest-prep.md"]
    B --> H["references/crisis-communications.md"]
    H --> I["references/statement-templates.md"]
    B --> J["evals/evals.json"]
```
Sources: [skills/public-relations/SKILL.md:1-107](), [skills/public-relations/evals/evals.json:1-36]()

### Diagram 2: Crisis Management Data Flow
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        X1["Data Breach Report"] --> X2["Severity Assessment"]
        X2 --> X3["Legal Counsel Review"]
    end
    subgraph "CodeEntitySpace"
        X2 --> Y1["skills/public-relations/references/crisis-communications.md"]
        Y1 --> Y2["skills/public-relations/references/statement-templates.md"]
        Y2 --> Y3["HoldingStatementOutput"]
    end
```
Sources: [skills/public-relations/references/crisis-communications.md:31-38](), [skills/public-relations/references/statement-templates.md:16-28]()

---

