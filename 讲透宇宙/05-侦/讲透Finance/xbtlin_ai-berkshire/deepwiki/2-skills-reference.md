<!-- source: DeepWiki mcp.deepwiki.com · repo xbtlin/ai-berkshire · page 2 Skills Reference · fetched 2026-11-12 -->

# Skills Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [logs/.gitignore](logs/.gitignore)
- [reports/bottleneck-map/daily/2026-05-25-am.md](reports/bottleneck-map/daily/2026-05-25-am.md)
- [skills/bottleneck-hunter.md](skills/bottleneck-hunter.md)
- [skills/earnings-review.md](skills/earnings-review.md)
- [skills/earnings-team.md](skills/earnings-team.md)
- [skills/financial-data.md](skills/financial-data.md)
- [skills/industry-funnel.md](skills/industry-funnel.md)
- [skills/industry-research.md](skills/industry-research.md)
- [skills/investment-checklist.md](skills/investment-checklist.md)
- [skills/investment-research.md](skills/investment-research.md)
- [skills/investment-team.md](skills/investment-team.md)
- [skills/management-deep-dive.md](skills/management-deep-dive.md)
- [skills/portfolio-review.md](skills/portfolio-review.md)
- [skills/private-company-research.md](skills/private-company-research.md)
- [skills/thesis-tracker.md](skills/thesis-tracker.md)
- [tools/financial_rigor.py](tools/financial_rigor.py)
- [tools/log-command.sh](tools/log-command.sh)

</details>



This page provides a technical overview of the 18 specialized investment research skills available in the AI Berkshire framework. These skills are defined as Markdown instruction sets in the `skills/` directory and are designed to be executed by the Claude Code environment.

The system follows a strict hierarchical execution model where high-level **Skills** orchestrate multiple **Agents**, which in turn utilize Python-based **Tools** and multi-source **Data** to generate standardized **Reports**.

## Skill Invocation & Execution Model

Skills are invoked via the Claude Code CLI using the `/` prefix (e.g., `/investment-research`). Each skill follows a standardized execution lifecycle to ensure financial rigor and objectivity.

### The Standard Execution Lifecycle

1.  **Bias Awareness**: Assessing the "AI Researchability" of the target based on information density (A/B/C rating).
2.  **Parallel Data Acquisition**: Spawning background agents to fetch data from independent sources (e.g., Macrotrends, SEC EDGAR, Aastocks).
3.  **Programmatic Verification**: Calling `tools/financial_rigor.py` to perform exact Decimal arithmetic on market caps, valuations, and growth rates.
4.  **Framework Analysis**: Applying the "Four Masters" dialectic (Buffett, Munger, Duan Yongping, Li Lu).
5.  **Audit & Verdict**: Running `tools/report_audit.py` for a 15% random data sample check before final report release.

### System Flow Diagram

Title: AI Berkshire Skill Execution Pipeline
```mermaid
graph TD
    User["User Input"] -- "/skill-name" --> Controller["Skill Controller (skills/*.md)"]
    Controller -- "Spawn" --> Agents["Multi-Agent Team"]
    
    subgraph "Data & Rigor Layer"
        Agents -- "Fetch" --> Sources["Web Sources (Macrotrends, SEC, etc.)"]
        Agents -- "Validate" --> Rigor["tools/financial_rigor.py"]
    end
    
    Rigor -- "Exact Calculation" --> Agents
    Agents -- "Synthesize" --> Auditor["tools/report_audit.py"]
    
    Auditor -- "Pass" --> Output["reports/{Company}/report.md"]
    Auditor -- "Reject" --> Agents
```
Sources: [CLAUDE.md:11-15](), [skills/investment-research.md:7-92](), [skills/investment-team.md:5-214]()

---

## Skill Categories

The 18 skills are organized into four functional groups, each targeting a specific phase of the investment lifecycle.

### 1. Deep Research Skills
These are the core analytical engines of the system. They focus on exhaustive, bottom-up fundamental analysis of individual companies, whether public or private.

*   **`/investment-research`**: A single-agent 7-module comprehensive analysis.
*   **`/investment-team`**: A multi-agent parallel research workflow involving four specialized roles (Business, Financial, Industry, Risk).
*   **`/management-deep-dive`**: Focused assessment of CEO capital allocation and integrity.
*   **`/private-company-research`**: Specialized "detective" framework for companies without standardized filings (e.g., SpaceX, ByteDance).
*   **`/deep-company-series`**: Generates an 8-part long-form research series.

For details, see [Deep Research Skills](#2.1).

### 2. Earnings & Screening Skills
These skills handle high-frequency data events and top-down funneling to identify new investment candidates.

*   **`/earnings-review`**: Direct extraction and analysis of primary sources (10-K, 10-Q, and call transcripts).
*   **`/earnings-team`**: A collaborative pipeline that converts raw earnings data into public-facing content.
*   **`/investment-checklist`**: A 6-gate "Buffett-style" filter to quickly eliminate low-quality ideas.
*   **`/quality-screen`**: Quantitative filtering based on 7 hard financial metrics.
*   **`/industry-research`**: Full-sector panorama mapping from raw materials to end consumers.
*   **`/industry-funnel`**: Multi-stage screening that narrows 30-60 stocks down to 3 high-conviction candidates.

For details, see [Earnings & Screening Skills](#2.2).

### 3. Portfolio, Monitoring & Content Skills
These skills manage existing positions, track investment theses over time, and handle external communication.

*   **`/portfolio-review`**: Quantitative position sizing and rebalancing logic.
*   **`/thesis-tracker`**: Maintains a "Thesis Health Score" and monitors "Red Lines" for active holdings.
*   **`/news-pulse`**: Rapid attribution analysis of news events to underlying business value.
*   **`/wechat-article`**: A three-agent pipeline (Research -> Edit -> Review) for content production.
*   **`/dyp-ask`**: A persona-based skill for consulting the "Duan Yongping" mental model.

For details, see [Portfolio, Monitoring & Content Skills](#2.3).

### 4. Bottleneck Hunter Skill
A specialized alpha-generation skill that identifies investment opportunities by locating physical supply chain constraints.

*   **`/bottleneck-hunter`**: Decomposes "Super Trends" into physical layers (0-4) to find "咽喉" (throat) companies—sole-source suppliers with massive pricing power.

For details, see [Bottleneck Hunter Skill](#2.4).

---

## Technical Integration: Skills to Tools

Skills do not perform calculations themselves. They act as orchestrators that call specific Python utilities to maintain "Financial Rigor."

Title: Skill-to-Tool Mapping (Entity Association)
```mermaid
graph LR
    subgraph "Natural Language Space (Skills)"
        IR["/investment-research"]
        IT["/investment-team"]
        ER["/earnings-review"]
        BH["/bottleneck-hunter"]
    end

    subgraph "Code Entity Space (Tools)"
        VMC["verify-market-cap"]
        VV["verify-valuation"]
        CV["cross-validate"]
        TS["three-scenario"]
        RA["report_audit.py"]
    end

    IR --> VV
    IT --> VMC
    IT --> TS
    ER --> CV
    BH --> VV
    IR --> RA
```
Sources: [skills/investment-research.md:68-85](), [skills/investment-team.md:64-69](), [skills/earnings-review.md:80-92](), [tools/financial_rigor.py:1-16]()

## Financial Data Standards

All skills adhere to a strict data hierarchy to prevent LLM "hallucination" and ensure data provenance.

| Region | Primary Source | Secondary Source | Verification Tool |
| :--- | :--- | :--- | :--- |
| **US Stocks** | Macrotrends | StockAnalysis | `financial_rigor.py` |
| **HK Stocks** | Aastocks | Macrotrends (ADR) | `financial_rigor.py` |
| **A-Shares** | Eastmoney | CNINFO | `financial_rigor.py` |

Sources: [skills/financial-data.md:7-31](), [skills/investment-research.md:35-41]()

---

