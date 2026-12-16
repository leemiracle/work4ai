<!-- source: DeepWiki mcp.deepwiki.com · repo brent-stone/CAN_Reverse_Engineering · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [Pipeline/Main.py](Pipeline/Main.py)
- [Pipeline_multi-file/Main.py](Pipeline_multi-file/Main.py)
- [README.md](README.md)

</details>



## Purpose and Scope

The `CAN_Reverse_Engineering` repository houses Python and R scripts designed to automate the reverse engineering of Controller Area Network (CAN) payloads and time-series data observed from passenger vehicles [README.md:7]. Developed by Dr. Brent Stone at the Air Force Institute of Technology (AFIT), this codebase implements the methodologies described in the dissertation *"Enabling Auditing and Intrusion Detection for Proprietary Controller Area Networks"* [README.md:7]. 

The repository serves as a research platform for parsing raw CAN logs, performing lexical and semantic analysis to extract discrete signal streams, clustering related signals, correlating proprietary payloads with public OBD-II (SAE J1979) standards, and conducting empirical dynamic modeling (EDM) on vehicle dynamics [README.md:7, README.md:53-71].

For installation instructions, CLI usage, and log formats, see [Getting Started](#1.1). For a conceptual primer on CAN frames, arbitration IDs, and network characteristics, see [CAN & OBD-II Domain Background](#1.2).

Sources: `README.md:1-10`

---

## Repository Layout and Architecture

The codebase is organized into distinct directories, each serving a specific phase of the analysis pipeline or analytical paradigm [README.md:15-34]:

* **`Pipeline/`**: A foundational, single-file implementation of the analysis workflow [README.md:17-19]. Controlled by `Pipeline/Main.py`, it ingests a single CAN log (e.g., `loggerProgram0.log`), performs pre-processing, lexical tokenization, semantic clustering, and artifact serialization [README.md:18, README.md:53-71].
* **`Pipeline_multi-file/`**: An expanded, robust multi-sample pipeline [README.md:22-28]. It uses directory discovery classes like `FileBoi` and sample orchestrators like `Sample` to automate batch processing across multiple vehicle logs categorized by make, model, and year [README.md:22-28, Pipeline_multi-file/Main.py:1-10].
* **`R/`**: An independent suite of R scripts leveraging the `rEDM` package to perform Empirical Dynamic Modeling (EDM) on vehicle time-series data (engine RPM, brake pressure, and vehicle speed) [README.md:29-34].
* **`Example_Pipeline_Output/`**: Contains pre-generated artifacts, correlation matrices, dendrograms, and scatter plots demonstrating expected pipeline execution results [README.md:34].

### Repository Layout Diagram

```mermaid
graph TD
    Root["CAN_Reverse_Engineering Root"] --> Pipeline["Pipeline/"]
    Root --> MultiFile["Pipeline_multi-file/"]
    Root --> RSuite["R/"]
    Root --> Output["Example_Pipeline_Output/"]

    Pipeline --> PMain["Main.py"]
    Pipeline --> PPre["PreProcessor.py"]
    Pipeline --> PLex["LexicalAnalysis.py"]
    Pipeline --> PSem["SemanticAnalysis.py"]
    Pipeline --> PPlot["Plotter.py"]

    MultiFile --> MFMain["Main.py"]
    MultiFile --> MFBoi["FileBoi.py"]
    MultiFile --> MFSample["Sample.py"]

    RSuite --> RScript["CCM_speed_brake_rpm.R"]
    RSuite --> RRun["run_all_xmap.R"]
    RSuite --> RData["city/ & home/ .csv"]

    sub-graph-sources
    classDef default fill:none,stroke:none;
```
*Sources: `README.md:15-34`, `Pipeline/Main.py:1-12`, `Pipeline_multi-file/Main.py:1-4`*

---

## Pipeline Execution Flow

The core Python pipelines follow a sequential multi-stage architecture. Raw CAN frames are ingested, parsed into runtime data structures (`ArbID` objects), lexicalized into binary time series (`Signal` objects), analyzed semantically via correlation matrices and hierarchical clustering, and finally labeled and plotted [README.md:53-71].

### Pipeline Stage Flow Diagram

```mermaid
graph TD
    RawLog["Raw CAN Log (.log / .tsv)"] --> PreProcessor["PreProcessor.py"]
    PreProcessor --> ArbDict["ArbID Dictionary & J1979 PIDs"]
    
    ArbDict --> LexicalAnalysis["LexicalAnalysis.py"]
    LexicalAnalysis --> SignalDict["Signal Dictionary & TANGs"]
    
    SignalDict --> SemanticAnalysis["SemanticAnalysis.py"]
    SemanticAnalysis --> CorrelMatrix["Correlation Matrix & Clusters"]
    
    CorrelMatrix --> Plotter["Plotter.py & PipelineTimer.py"]
    Plotter --> Artifacts["Pickles, CSVs, & Figures"]

    classDef default fill:none,stroke:none;
```
*Sources: `README.md:53-71`, `Pipeline/Main.py:82-140`*

---

## Child Pages

- **[Getting Started](#1.1)** — Detailed instructions on environment requirements, executing `Main.py` with standard or `can-utils` log formats, and expected input/output file structures [README.md:11-51].
- **[CAN & OBD-II Domain Background](#1.2)** — Foundational technical background covering CAN frame architecture, arbitration identifiers, data length codes (DLC), SAE J1979 OBD-II public PIDs, and Time-Series Analysis of Networked Graphics (TANG) concepts [README.md:7].

Sources: `README.md:11-51`

---

