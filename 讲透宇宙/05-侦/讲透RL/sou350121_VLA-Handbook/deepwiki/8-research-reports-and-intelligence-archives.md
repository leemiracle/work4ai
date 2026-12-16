<!-- source: DeepWiki mcp.deepwiki.com · repo sou350121/VLA-Handbook · page 8 Research Reports and Intelligence Archives · fetched 2026-11-13 -->

# Research Reports and Intelligence Archives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [companies/industry_reports/beijing_humanoid_robot_oem_14_ipo_signals_2026.md](companies/industry_reports/beijing_humanoid_robot_oem_14_ipo_signals_2026.md)
- [memory/blog/archives/vla-social-intel/README.md](memory/blog/archives/vla-social-intel/README.md)
- [reports/biweekly/2026-01-15_to_2026-01-28.md](reports/biweekly/2026-01-15_to_2026-01-28.md)
- [reports/biweekly/README.md](reports/biweekly/README.md)
- [reports/cross-domain/README.md](reports/cross-domain/README.md)

</details>



The `reports/` and `memory/` directories serve as the centralized intelligence hub of the VLA-Handbook. This section provides a structured overview of the biweekly technical analysis, daily social signals, and cross-domain strategic reports that track the convergence of Vision-Language-Action models and robotics hardware.

## Intelligence Architecture Overview

The reporting system is divided into high-frequency social monitoring and medium-frequency technical synthesis. This dual-track approach ensures that the handbook captures both immediate community trends and long-term research trajectories.

### Information Flow and Code Entity Mapping

The following diagram illustrates how raw signals from the community and research papers are processed into the structured report entities found in the codebase.

**Intelligence Pipeline: From Signal to Archive**

```mermaid
graph TD
    subgraph "Natural Language Space (Sources)"
        RSS["RSS Feeds"]
        XHS["Xiaohongshu Community"]
        GH["GitHub Issues/Commits"]
    end

    subgraph "Processing Logic (scripts/)"
        Pulsar["Pulsar-KenVersion Engine"]
        S1["vla-rss-collect"]
        S2["run-vla-daily-two-phase"]
    end

    subgraph "Code Entity Space (Storage)"
        D_Intel["memory/blog/archives/vla-social-intel/"]
        X_Intel["memory/blog/archives/xiaohongshu-community/"]
        B_Report["reports/biweekly/"]
        Ref["reflection_*.md"]
    end

    RSS --> S1
    XHS --> S2
    GH --> Pulsar
    S1 --> D_Intel
    S2 --> X_Intel
    Pulsar --> B_Report
    B_Report --> Ref
```

Sources: [reports/biweekly/README.md:14-15](), [memory/blog/archives/vla-social-intel/README.md:1-10]()

---

## Biweekly Technical Reports

The `reports/biweekly/` directory contains deep-dive technical syntheses published every 14 days [reports/biweekly/README.md:1-3](). These reports follow a standardized schema (Parts A-F) to ensure consistency across research domains.

### Standardized Report Schema
Each report is structured to cover the entire VLA stack:
*   **Part A — VLA Models / Training Paradigms**: Analysis of models like `LingBot-VLA` or world model surveys [reports/biweekly/2026-01-15_to_2026-01-28.md:15-31]().
*   **Part B — Dexterous / Tactile / In-Hand**: Hardware and sensing updates such as `DexRobot DexHand021` [reports/biweekly/2026-01-15_to_2026-01-28.md:47-64]().
*   **Part C — Humanoid WBC / System Architecture**: Whole-body control templates like the `S0/S1/S2` hierarchy used in `Figure Helix 02` [reports/biweekly/2026-01-15_to_2026-01-28.md:79-82]().
*   **Part D — Data / Benchmarks / Infrastructure**: New datasets like `VTDexManip` [reports/biweekly/2026-01-15_to_2026-01-28.md:97-100]().
*   **Part E — Failure Modes to Watch**: Identification of emerging risks like "Binary Tactile Threshold Drift" [reports/biweekly/2026-01-15_to_2026-01-28.md:114-118]().
*   **Part F — Future Watchlist**: Signals to track in the next cycle [reports/biweekly/2026-01-15_to_2026-01-28.md:122-128]().

### Prediction Verification System
A unique feature of these reports is the `reflection_*.md` document. This system uses a 3-tier verification status to track the accuracy of previous technical forecasts:
*   ✅ **Verified**: Prediction occurred as expected.
*   ❌ **Failed**: Technical direction diverged.
*   ⏳ **Pending**: Signal is still developing.

For details on the specific technical findings and the WBC hierarchy, see [Biweekly Technical Reports](#8.1).

Sources: [reports/biweekly/README.md:23](), [reports/biweekly/2026-01-15_to_2026-01-28.md:1-130]()

---

## VLA Social Intelligence Archive

The `memory/blog/archives/vla-social-intel/` directory serves as the high-frequency "sensor" of the repository, monitoring daily community activity and social signals [memory/blog/archives/vla-social-intel/README.md:1-10]().

### Manifest-Detail Pattern
The archive uses a structured `README.md` as a manifest (index) that links to date-stamped `.md` files [memory/blog/archives/vla-social-intel/README.md:3-82](). This allows for rapid scanning of the intelligence timeline.

### Binary Signal Classification
To maintain a high signal-to-noise ratio, reports are classified into two primary categories:
1.  **Positive Signal**: Contains specific community developments, product launches, or technical leaks.
2.  **Null Signal**: Marked as "无重大信号" (No significant signals) to indicate that monitoring was active but nothing noteworthy occurred [memory/blog/archives/vla-social-intel/README.md:5-6]().

### Data Entity Relationship

The following diagram shows how the social intelligence archives relate to the industrial monitoring reports.

**Social Intelligence to Industrial Context**

```mermaid
classDiagram
    class SocialIntelArchive {
        +String date
        +String summary
        +checkSignal()
    }
    class XiaohongshuCommunity {
        +URL collection
        +Pipeline pipeline
    }
    class IndustryReport {
        +String company_name
        +String ipo_signal
        +List listed_backers
    }
    
    SocialIntelArchive --> XiaohongshuCommunity : "feeds data"
    XiaohongshuCommunity --> IndustryReport : "identifies trends"
    IndustryReport ..> "companies/industry_reports/" : "stored in"
```

For details on the daily monitoring system and the Xiaohongshu pipeline, see [VLA Social Intelligence Archive](#8.2).

Sources: [memory/blog/archives/vla-social-intel/README.md:1-85](), [companies/industry_reports/beijing_humanoid_robot_oem_14_ipo_signals_2026.md:1-5]()

---

## Cross-Domain Strategic Reports

Located in `reports/cross-domain/`, these reports focus on technical convergence between the VLA/Robotics domain and the broader AI Application ecosystem [reports/cross-domain/README.md:1-3]().

These reports are triggered only when data density across both domains reaches a critical threshold to identify "Cross-Domain Technical Convergence Points" [reports/cross-domain/README.md:3-5](). They analyze how large-scale model infrastructure from the LLM world is being adapted for real-time physical control.

Sources: [reports/cross-domain/README.md:1-6]()

---

