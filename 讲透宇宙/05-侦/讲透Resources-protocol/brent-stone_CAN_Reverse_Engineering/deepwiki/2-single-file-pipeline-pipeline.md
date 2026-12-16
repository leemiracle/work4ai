<!-- source: DeepWiki mcp.deepwiki.com · repo brent-stone/CAN_Reverse_Engineering · page 2 Single-File Pipeline (Pipeline/) · fetched 2026-11-16 -->

# Single-File Pipeline (Pipeline/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Pipeline/Main.py](Pipeline/Main.py)

</details>



## Purpose and Scope

The `Pipeline/` directory houses the core single-log orchestration engine for the CAN reverse-engineering framework. The primary entry point is `Pipeline/Main.py`, which coordinates the sequential transformation of raw Controller Area Network (CAN) logs into structured time-series data, discrete bit-level tokens, extracted signals, semantic clusters, and diagnostic visualizations. 

This page provides a high-level overview of the pipeline stages implemented in `Pipeline/Main.py`. For deep technical details, implementations, and algorithms, refer to the child pages linked below.

```mermaid
graph TD
    subgraph "Pipeline Orchestration"
        A["Main.py Entry Point"] --> B["PreProcessor: generate_arb_id_dictionary"]
        B --> C["LexicalAnalysis: tokenize_dictionary & generate_signals"]
        C --> D["SemanticAnalysis: greedy_signal_clustering & label_propagation"]
        D --> E["Plotter & PipelineTimer"]
    end
```
Sources: [Pipeline/Main.py:1-138]()

---

## 2.1. Data Ingestion and Pre-Processing

The first stage of the single-file pipeline handles raw log ingestion, format conversion (via Linux `can-utils` TSV parsers), DataFrame cleaning, arbitration ID frequency analysis, and serialization caching using Python's `pickle` module. 

The `PreProcessor` class processes input logs to separate general CAN bus traffic from OBD-II request-response frames (J1979). For detailed log parsing mechanisms, normalization strategies, and caching semantics, see [Data Ingestion and Pre-Processing](#2.1).

```mermaid
graph LR
    subgraph "Ingestion Flow"
        F1["loggerProgram0.log"] --> F2["canUtilsToTSV"]
        F2 --> F3["PreProcessor"]
        F3 --> F4["pickleArbIDs.p / pickleJ1979.p"]
    end
```
Sources: [Pipeline/Main.py:27-32](), [Pipeline/Main.py:83-90]()

---

## 2.2. Lexical Analysis and Signal Extraction

Once pre-processing establishes structured arbitration ID dictionaries, the pipeline executes lexical analysis. This stage tokenizes CAN payload changes based on bit-distance thresholds, constructs Transmission Arbitration Network Graphs (TANG), and extracts discrete telemetry signals from continuous bit streams.

Functions such as `tokenize_dictionary` and `generate_signals` transform raw byte arrays into discrete symbol sequences. For information on tokenization parameters, data models, and signal creation logic, see [Lexical Analysis and Signal Extraction](#2.2).

```mermaid
graph LR
    subgraph "Lexical Flow"
        L1["id_dictionary"] --> L2["tokenize_dictionary"]
        L2 --> L3["generate_signals"]
        L3 --> L4["signal_dictionary / pickleSignals.p"]
    end
```
Sources: [Pipeline/Main.py:97-107]()

---

## 2.3. Semantic Analysis and Clustering

The semantic analysis stage evaluates relationships across extracted signals to identify correlated groupings, functional subsystems, and standardized OBD-II diagnostic parameters. This involves subset selection, correlation matrix computation, greedy signal clustering, and label propagation.

Key orchestration functions include `subset_selection`, `subset_correlation`, `greedy_signal_clustering`, `label_propagation`, and `j1979_signal_labeling`. For detailed algorithms on correlation thresholds and J1979 PID matching, see [Semantic Analysis and Clustering](#2.3).

```mermaid
graph LR
    subgraph "Semantic Flow"
        S1["signal_dictionary"] --> S2["subset_selection & subset_correlation"]
        S2 --> S3["greedy_signal_clustering"]
        S3 --> S4["label_propagation & j1979_signal_labeling"]
    end
```
Sources: [Pipeline/Main.py:113-137]()

---

## 2.4. Plotting and Instrumentation

The final stage of the single-file pipeline generates diagnostic plots and records execution performance metrics. The `Plotter` module produces figures organized by arbitration ID, cluster membership, and J1979 PIDs. Concurrently, `PipelineTimer` instruments execution duration across all pipeline boundaries.

Core plotting routines include `plot_j1979`, `plot_signals_by_arb_id`, and `plot_signals_by_cluster`. For visualization artifacts and profiling details, see [Plotting and Instrumentation](#2.4).

```mermaid
graph LR
    subgraph "Instrument Flow"
        I1["signal_dictionary & cluster_dict"] --> I2["plot_signals_by_cluster & plot_j1979"]
        I2 --> I3["PipelineTimer / pickleTimer.p"]
    end
```
Sources: [Pipeline/Main.py:92](), [Pipeline/Main.py:108-109](), [Pipeline/Main.py:138]()

---

