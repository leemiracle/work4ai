<!-- source: DeepWiki mcp.deepwiki.com · repo akfamily/akquant · page 12 Appendix · fetched 2026-11-12 -->

# Appendix

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/index.md](docs/en/index.md)
- [docs/zh/index.md](docs/zh/index.md)
- [mkdocs.yml](mkdocs.yml)

</details>



This page serves as the parent overview for the AKQuant framework appendix, providing supplementary reference material including system performance characteristics and external resources. For deep technical details, refer to the child pages [Performance Characteristics](#12.1) and [Learning Path and External Resources](#12.2).

Sources: [docs/en/index.md:13-16](), [docs/zh/index.md:13-17]()

---

## 12.1 Performance Characteristics

AKQuant is designed around a hybrid architecture that pairs a high-performance Rust core with a flexible Python interface [docs/en/index.md:13-15](). CPU-bound operations such as event matching, portfolio bookkeeping, and risk interception are executed within the Rust runtime, while Python orchestrates strategy callbacks and high-level workflows. Data ingestion leverages zero-copy buffer sharing (`add_arrays`) to bind NumPy arrays directly into Rust structures, avoiding serialization penalties [docs/en/index.md:15-15](). 

For detailed profiling metrics, benchmark runner scripts, and noise-gate harness configurations, see [Performance Characteristics](#12.1).

Title: Bridge: Performance & Data Path Architecture
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        S1["StrategyExecution"]
        D1["DataIngestion"]
        R1["RiskInterception"]
    end

    subgraph "CodeEntitySpace"
        PY["Strategy.on_bar (docs/zh/index.md:51-60)"]
        AR["add_arrays (docs/en/index.md:15-15)"]
        RM["RiskManager (docs/en/index.md:26-28)"]
        HB["HistoryBuffer (docs/en/index.md:15-15)"]
    end

    S1 --> PY
    D1 --> AR
    R1 --> RM
    AR --> HB
```

Sources: [docs/en/index.md:13-30](), [docs/zh/index.md:13-17]()

---

## 12.2 Learning Path and External Resources

The AKQuant framework integrates tightly with the broader Python data and quantitative ecosystem, utilizing libraries like Polars for columnar factor calculations and PyO3 for FFI bridging [docs/en/index.md:13-58](). The documentation structure maps directly to structured textbook chapters, implementation roadmaps, and data providers such as AKShare for Chinese market instruments [docs/zh/index.md:18-20]().

For a complete breakdown of textbook references, installation links, PyPI packages, and related libraries, see [Learning Path and External Resources](#12.2).

Title: Bridge: Technology Stack & External Integration
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        L1["DataAcquisition"]
        L2["ColumnarComputing"]
        L3["FFIBridge"]
    end

    subgraph "CodeEntitySpace"
        AS["akshare (docs/zh/index.md:165-165)"]
        PL["Polars (docs/en/index.md:54-58)"]
        PO["PyO3 (docs/en/index.md:13-13)"]
    end

    L1 --> AS
    L2 --> PL
    L3 --> PO
```

Sources: [docs/en/index.md:13-58](), [docs/zh/index.md:160-170]()

---

