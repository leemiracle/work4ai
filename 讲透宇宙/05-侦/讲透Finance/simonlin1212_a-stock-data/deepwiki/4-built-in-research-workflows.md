<!-- source: DeepWiki mcp.deepwiki.com · repo simonlin1212/a-stock-data · page 4 Built-in Research Workflows · fetched 2026-11-12 -->

# Built-in Research Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SKILL.md](SKILL.md)

</details>



This section outlines the orchestrated multi-endpoint pipelines and the underlying valuation framework that transform raw A-share data into actionable investment research. These workflows are designed to be activated by natural language prompts, chaining together multiple data layers—from real-time market quotes to consensus analyst forecasts—to provide comprehensive analysis in seconds.

## Overview of Research Pipelines

The system provides four primary high-level workflows that automate the manual steps typically performed by a research analyst. These pipelines handle data normalization, cross-referencing between providers (e.g., matching Eastmoney reports with Tencent market data), and metric computation.

| Workflow | Objective | Key Endpoints Involved | Est. Latency |
|:---|:---|:---|:---|
| **Single Stock Valuation** | Instant fundamental health check | `tencent_quote`, `ths_consensus_eps`, `full_valuation` | 30s |
| **Batch Comparison** | Side-by-side relative valuation | `tencent_quote` (batch mode), `ths_consensus_eps` | 60s |
| **Thematic Research** | Deep dive into specific sectors/themes | `iwencai_search`, `eastmoney_report_list`, `download_report_pdf` | 120s |
| **New Target Research** | Full-spectrum 360° due diligence | `tencent_quote`, `baidu_concept_blocks`, `dragon_tiger_board`, `margin_trading` | 60s |

For detailed implementation and example prompts, see **[Research Workflow Pipelines](#4.1)**.

### Sources:
- [README.md:146-154]()
- [SKILL.md:66-87]()

---

## The Valuation Framework

The core of the research capability is a quantitative valuation framework that bridges "Natural Language Space" (e.g., "Is this stock cheap?") to "Code Entity Space" through calculated metrics.

### Key Metrics Calculation Logic
1.  **Forward PE (前向市盈率):** Calculated using the real-time price from `tencent_quote` divided by the consensus EPS from `ths_consensus_eps` or `eastmoney_report_list`.
2.  **PEG Ratio:** Computed as `Forward PE / (CAGR * 100)`. Values < 1.0 are flagged as undervalued, while > 1.5 are flagged as potentially overvalued.
3.  **PE Digestion (PE消化年数):** A proprietary calculation estimating how many years of forecasted growth are required to bring the current PE down to a benchmark of 30x.

For the mathematical formulas and the `full_valuation()` function logic, see **[Valuation Framework](#4.2)**.

### Sources:
- [README.md:129-129]()
- [SKILL.md:68-68]()

---

## System Workflow Architecture

The following diagram illustrates how natural language intents are mapped to specific code entities and data flows within the research pipelines.

### Research Intent Mapping
```mermaid
graph TD
    UserIntent["Natural Language Intent (e.g. 'Evaluate 600519')"] -- "Triggers" --> WorkflowManager["Research Workflow Orchestrator"]

    subgraph "Code Entity Space"
        WorkflowManager --> ValFunc["full_valuation() in SKILL.md"]
        WorkflowManager --> SearchFunc["iwencai_search() in SKILL.md"]
        
        ValFunc --> TenAPI["tencent_quote()"]
        ValFunc --> THSAPI["ths_consensus_eps()"]
        
        SearchFunc --> IWC["iwencai OpenAPI"]
        SearchFunc --> PDF["download_report_pdf()"]
    end

    subgraph "Data Sources"
        TenAPI -.-> T["Tencent Finance (HTTP/GBK)"]
        THSAPI -.-> H["THS Basic (HTML Scraping)"]
        IWC -.-> IW["iwencai (X-Claw Auth)"]
        PDF -.-> EM["Eastmoney PDF (Referer Auth)"]
    end

    style ValFunc stroke-width:2px
    style SearchFunc stroke-width:2px
```

### Sources:
- [SKILL.md:204-232]() (Tencent Quote logic)
- [SKILL.md:286-310]() (THS Consensus logic)
- [SKILL.md:144-169]() (Eastmoney Datacenter logic)

---

## Data Integration Flow

This diagram demonstrates the technical bridging between disparate data providers to form a unified research output.

### Multi-Source Data Convergence
```mermaid
sequenceDiagram
    participant U as AI Assistant / User
    participant P as Pipeline (Python/SKILL.md)
    participant T as Tencent Finance
    participant E as Eastmoney/THS
    participant B as Baidu/Signals

    U->>P: "Compare 688017 and 300476"
    P->>T: tencent_quote(['688017', '300476'])
    T-->>P: Returns PE(TTM), Price, Market Cap
    P->>E: ths_consensus_eps(code)
    E-->>P: Returns Analyst Forecasted EPS (Year N+1, N+2)
    P->>B: baidu_concept_blocks(code)
    B-->>P: Returns Industry/Concept Tags
    P->>P: Calculate PEG & PE Digestion
    P-->>U: Unified Comparison Table (Price + Valuation + Concepts)
```

### Sources:
- [SKILL.md:204-211]() (Tencent API call)
- [SKILL.md:286-290]() (THS Consensus call)
- [SKILL.md:435-440]() (Baidu Concept call)
- [README.md:144-144]() (Batch Comparison scenario)

---

## Child Pages

*   **[Research Workflow Pipelines](#4.1)**: Detailed walkthrough of the four main pipelines, including step-by-step code execution order and prompt templates.
*   **[Valuation Framework](#4.2)**: Deep dive into the `full_valuation` function, CAGR estimation logic, and the financial theory behind the PE/PEG/Digestion metrics.

---

