<!-- source: DeepWiki mcp.deepwiki.com · repo jd-opensource/joyagent-jdgenie · page 4 JoyDataAgent · fetched 2026-11-19 -->

# JoyDataAgent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README_DataAgent.md](README_DataAgent.md)
- [docs/img/birdsql.png](docs/img/birdsql.png)
- [docs/img/data1.png](docs/img/data1.png)
- [docs/img/data2.png](docs/img/data2.png)
- [docs/img/data3.png](docs/img/data3.png)
- [docs/img/data4.png](docs/img/data4.png)
- [docs/img/dataagent.png](docs/img/dataagent.png)
- [docs/img/dataagent_compare.png](docs/img/dataagent_compare.png)

</details>



This page introduces JoyDataAgent, the structured-data analytics subsystem embedded within JoyAgent-JDGenie. It covers the system's four main pillars, how they map to modules in `genie-tool/`, how they are invoked through the multi-agent framework, and where to find detailed documentation for each subsystem.

For the general multi-agent framework that orchestrates tool calls (Planner, Executor, React modes), see [Multi-Agent Framework](#3). For the tool service that hosts these Python modules, see [Tool Service](#8).

---

## What is JoyDataAgent?

JoyDataAgent is a general-purpose structured-data intelligence framework designed for end-to-end data analysis. It extends the base JoyAgent-JDGenie platform with four pillars:

| Pillar | Purpose |
|---|---|
| **DGP Protocol** | Data Governance Protocol — table, field, and field-value design rules plus data lineage via SQL AST parsing |
| **TableRAG + Intelligent Querying** | Two-stage dynamic table/field selection followed by adaptive SQL generation and chart-based visualization |
| **Diagnostic Analysis** | Attribution analysis (trend, anomaly, correlation, causal) and user-defined SOP workflows |
| **Work Recommendations** | Open-ended analytical observations that surface novel insights unavailable in routine reports |

Competing products are typically missing one or more of these pillars (no data governance, no diagnostic analysis, or closed-source). JoyDataAgent is fully open source and achieves **75.74% accuracy on the BirdSQL public test set**, ranking 4th among 84 submissions — ahead of ByteDance DataAgent, IBM, and others. See [Performance and Benchmarking](#4.6) for detail.

Sources: [README_DataAgent.md:1-10]()

---

## Position in the System

JoyDataAgent functionality lives entirely inside `genie-tool/` (the Python service on port 1601). The Spring Boot backend (`genie-backend`) selects and invokes these modules as named tools through its tool dispatch layer.

**JoyDataAgent module locations inside `genie-tool/`**

```mermaid
graph TD
    subgraph "genie-backend (port 8080)"
        BE["GenieController\nbuildToolCollection()"]
        Tools["Tool Dispatcher\n(code_agent, nl2sql, plan_sop, table_rag)"]
    end

    subgraph "genie-tool (port 1601)"
        NL2SQL["nl2sql\nNL2SQLAgent"]
        TRAG["table_rag\nTableRAG"]
        SOP["plan_sop\nPlanSOP"]
        CI["code_interpreter\nCIAgent"]
        RPT["report\nreport()"]
    end

    subgraph "External Storage"
        Qdrant["Qdrant\n(SOP vectors, TableRAG vectors)"]
        ES["Elasticsearch\n(TableRAG keyword index)"]
        SQLite["SQLite\nautobots.db"]
        LLM["LLM API\n(ask_llm / LiteLLMModel)"]
    end

    BE --> Tools
    Tools -->|"HTTP :1601"| NL2SQL
    Tools -->|"HTTP :1601"| TRAG
    Tools -->|"HTTP :1601"| SOP
    Tools -->|"HTTP :1601"| CI
    Tools -->|"HTTP :1601"| RPT

    NL2SQL --> LLM
    NL2SQL --> SQLite
    TRAG --> Qdrant
    TRAG --> ES
    TRAG --> LLM
    SOP --> Qdrant
    SOP --> LLM
    CI --> LLM
```

Sources: [README_DataAgent.md:46-77]()

---

## Four Pillars

### DGP Protocol

The Data Governance Protocol defines how tables and fields should be designed so that the NL2SQL engine can query them reliably. It has three layers, at different maturity levels:

| Layer | Status | Description |
|---|---|---|
| Table/Field/Value design | Complete | Five principles for accuracy, uniqueness, completeness, consistency, and validity |
| Data lineage governance | In progress | SQL AST parsing of warehouse scripts to build a field–table–operator knowledge graph |
| Semantic alignment & pre-weaving | In progress | Semantic normalization, dimension unification, and metric pre-computation to constrain SQL generation |

**Key design rules (from `README_DataAgent.md`):**
- Tables: do not mix detail tables with metric tables; do not mix incremental tables with full tables.
- Fields: avoid ambiguous field names; specify whether a numeric field is a point-in-time or period metric.
- Field values: document enumeration value semantics.

For the full specification, see [DGP Protocol](#4.2).

Sources: [README_DataAgent.md:53-66]()

---

### TableRAG and Intelligent Querying

TableRAG retrieves the relevant tables and fields before generating SQL. It operates in two stages:

1. **Table selection** — vector recall (Qdrant) and keyword recall (Elasticsearch) across table metadata.
2. **Field selection** — fine-grained query decomposition into semantic units, then row/column retrieval per sub-query.

After retrieval, the system generates SQL adaptively based on table type (detail vs. metric, incremental vs. full). Results can be rendered as charts.

For implementation detail, see [TableRAG and Intelligent Querying](#4.3).

Sources: [README_DataAgent.md:68-73]()

---

### NL2SQL Engine

`NL2SQLAgent` (in `genie-tool/nl2sql/`) converts natural-language questions to executable SQL through a three-stage pipeline:

**NL2SQL pipeline**

```mermaid
flowchart LR
    Q["User Question"]
    RW["Stage 1: rewrite_prompt\n(query rewriting)"]
    TH["Stage 2: think_prompt\n(analytical thinking, streaming)"]
    GEN["Stage 3: nl2sql_prompt\n(SQL generation)"]
    CF["ColumnFilterModule\n(prune irrelevant columns)"]
    SQL["Executable SQL"]
    Q --> RW --> TH --> GEN
    CF -.->|"column pruning"| GEN
    GEN --> SQL
```

The `asyncio.Queue` interface streams intermediate `think_prompt` output to the frontend in real time. Dialect support (MySQL, PostgreSQL, etc.) is configurable. For full documentation, see [NL2SQL Engine](#4.4).

Sources: [README_DataAgent.md:68-73]()

---

### Diagnostic Analysis

Diagnostic analysis goes beyond simple querying by applying analytical methods to identify *why* a metric changed:

| Tool | Description |
|---|---|
| Trend analysis | Detects directional changes over time |
| Anomaly analysis | Identifies outliers or sudden deviations |
| Correlation analysis | Finds co-moving metrics |
| Causal analysis | Infers causal relationships between variables |

In addition, **SOPPlan** mode allows users to pre-define analysis workflows (Standard Operating Procedures). When a user query closely matches a stored SOP (recalled via Qdrant vector similarity), the system switches from the default `COMMON_MODE` into `SOPPlan` mode, executing the predefined procedure rather than generating a new plan from scratch. Similarity thresholds govern mode selection: `HIGH_MODE`, `COMMON_MODE`, and `NO_SOP_MODE`.

`PlanSOP` (in `genie-tool/plan_sop/`) handles SOP recall and mode selection. For detail, see [Diagnostic Analysis](#4.5) and [Plan SOP Tool](#6.7).

Sources: [README_DataAgent.md:74-77]()

---

## End-to-End Data Query Flow

**From user question to analytical result**

```mermaid
flowchart TD
    Browser["Browser\n(dataAgent mode)"]
    BE["GenieController\n(genie-backend)"]
    AgentMode{"Agent Mode\nSelection"}
    PlanEx["Plan and Executor\nor React Mode"]
    SOPCheck["PlanSOP.sop_choose()\n(Qdrant similarity recall)"]
    SOPMode["SOPPlan Mode\n(predefined workflow)"]
    CommonMode["COMMON_MODE\n(dynamic plan)"]
    TRAG["table_rag\n(TableRAG: 2-stage)"]
    NL2SQL["nl2sql\n(NL2SQLAgent: 3-stage)"]
    CI["code_interpreter\n(CIAgent: execute + visualize)"]
    RPT["report\n(HTML/chart output)"]
    Stream["SSE Stream → Browser"]

    Browser -->|"queryAgentStreamIncr"| BE
    BE --> AgentMode
    AgentMode --> PlanEx
    PlanEx --> SOPCheck
    SOPCheck -->|"High similarity"| SOPMode
    SOPCheck -->|"Low similarity"| CommonMode
    SOPMode --> TRAG
    CommonMode --> TRAG
    TRAG --> NL2SQL
    NL2SQL --> CI
    CI --> RPT
    RPT --> Stream
```

Sources: [README_DataAgent.md:46-77]()

---

## Competitive Positioning

According to the project documentation, at the time of release, no other open-source data agent combined all four pillars (data governance, intelligent querying, diagnostic analysis, work recommendations):

| Capability | JoyDataAgent | Typical Competitor |
|---|---|---|
| Data governance (DGP) | ✓ | Often absent |
| Intelligent querying (NL2SQL) | ✓ | Usually present |
| Diagnostic analysis | ✓ | Often absent |
| Open source | ✓ | Often closed |
| BirdSQL test accuracy | 75.74% (rank 4/84) | ByteDance, IBM: lower |

Sources: [README_DataAgent.md:1-8](), [README_DataAgent.md:40-43]()

---

## Child Pages

| Page | Content |
|---|---|
| [DataAgent Overview](#4.1) | Four pillars in detail, multi-agent modes, BirdSQL ranking |
| [DGP Protocol](#4.2) | Table/field design principles, lineage governance, semantic alignment |
| [TableRAG and Intelligent Querying](#4.3) | Two-stage retrieval, query decomposition, adaptive SQL, visualization |
| [NL2SQL Engine](#4.4) | `NL2SQLAgent`, `rewrite_prompt`, `think_prompt`, `nl2sql_prompt`, `ColumnFilterModule`, streaming |
| [Diagnostic Analysis](#4.5) | Attribution tools, `SOPPlan`, `PlanSOP`, Qdrant-based SOP recall, mode selection |
| [Performance and Benchmarking](#4.6) | BirdSQL 75.74% result, comparison with ByteDance DataAgent and IBM |

---

