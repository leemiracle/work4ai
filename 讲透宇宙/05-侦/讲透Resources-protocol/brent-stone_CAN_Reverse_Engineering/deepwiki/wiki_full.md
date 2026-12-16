# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [Pipeline/.gitignore](Pipeline/.gitignore)
- [Pipeline/FromCanUtilsLog.py](Pipeline/FromCanUtilsLog.py)
- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope
This page covers the initial setup, environment configuration, and execution lifecycle for the CAN reverse-engineering pipeline [README.md:1-21](). It details how to install required Python dependencies [README.md:11-13](), prepare input log files in either the native logger format or standard `can-utils` format [README.md:37-51](), invoke `Main.py` using various command-line arguments, and interpret the resulting serialized data artifacts and graphical outputs [README.md:52-71]().

---

## Prerequisites and Environment Setup
The codebase requires Python 3.6 and depends on standard data science libraries for matrix manipulation, statistical analysis, and plotting [README.md:11-13](). 

Dependencies are specified in `requirements.txt`:
* `scikit-learn`: Used for clustering and machine learning utilities [requirements.txt:1-1]().
* `pandas`: Provides DataFrame data structures for CAN frame handling [requirements.txt:2-2]().
* `matplotlib`: Generates visualization plots, cluster charts, and dendrograms [requirements.txt:3-3]().

Installation can be performed using `pip`:
```bash
pip install -r requirements.txt
```

Sources: [README.md:11-13](), [requirements.txt:1-3]()

---

## Input Data Formats
The pipeline accepts raw Controller Area Network (CAN) logs in multiple formats [README.md:37-51](). Placing a log file into the workspace enables execution across different logging schemas:

1. **Default Logger Format (`loggerProgram0.log`)**: The native format used by the legacy recording harness [README.md:18-19]().
2. **`can-utils` Format**: Standard Linux socketcan log format containing timestamp, interface, arbitration ID, and payload bytes [README.md:37-45]().

Sources: [README.md:18-51]()

---

## Execution and Command-Line Usage
Execution is orchestrated through `Main.py` located in the `Pipeline/` directory [README.md:17-19](). Depending on the input log format, command-line flags control whether preprocessing converts raw `can-utils` logs via `Pipeline/FromCanUtilsLog.py` [README.md:37-51]().

### Command-Line Flag Reference
* **Default execution** (reads `./loggerProgram0.log`) [README.md:49-50]():
  ```bash
  python Main.py
  ```
* **Original format log** [README.md:46-47]():
  ```bash
  python Main.py originalFormat.log
  ```
* **`can-utils` format log** (short flag) [README.md:41-42]():
  ```bash
  python Main.py -c inputFile.log
  ```
* **`can-utils` format log** (long flag) [README.md:43-44]():
  ```bash
  python Main.py --can-utils inputFile.log
  ```

### Log Conversion Implementation
When `--can-utils` or `-c` is passed, the utility function `canUtilsToTSV` in `Pipeline/FromCanUtilsLog.py` parses the log lines using regular expressions, extracting timestamps, arbitration IDs, DLC, and payload bytes into a tab-separated value (TSV) structure [Pipeline/FromCanUtilsLog.py:3-29]():

```python
linePattern = re.compile(r"\((\d+.\d+)\)\s+[^\s]+\s+([0-9A-F#]{3}|[0-9A-F#]{8})#([0-9A-F]+)")
```
This regex matches timestamps like `(1234567890.123456)`, interface names, arbitration IDs (standard 11-bit or extended 29-bit), and hex-encoded data payloads [Pipeline/FromCanUtilsLog.py:7-7]().

Sources: [README.md:37-51](), [Pipeline/FromCanUtilsLog.py:3-29]()

### Diagram: Execution Flow and CLI Routing
```mermaid
graph TD
    A["Main.py"] -->|"--can-utils or -c"| B["canUtilsToTSV"]
    A -->|"Original Format"| C["PreProcessor.py"]
    B -->|"Produces .tsv"| C
    C -->|"DataFrame & ArbID Dict"| D["LexicalAnalysis.py"]
    D -->|"Signal Time Series"| E["SemanticAnalysis.py"]
    E -->|"Correlation Matrix & Clusters"| F["Plotter.py"]
    
    subCode["Code Entities"]
    
    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
```
Sources: [README.md:55-64](), [Pipeline/FromCanUtilsLog.py:3-29]()

---

## Expected Outputs and Artifacts
Upon successful execution, `Main.py` generates several artifacts in local directories [README.md:66-71]() as defined by `Pipeline/.gitignore`:

* **Pickle Files**: Serialized runtime dictionary and Pandas `DataFrame` objects to accelerate repeated runs [README.md:67-67]().
* **Correlation Matrices (`.csv`)**: Plain text CSV files representing the statistical correlation between extracted signal time series [README.md:68-68]().
* **Figures and Dendrograms (`figures/`, `clusters/`, `output/`)**: Visualizations including time-series scatter plots per arbitration ID, cluster membership graphs, and hierarchical clustering dendrograms [README.md:69-70](), [Pipeline/.gitignore:1-4]().

### Directory Artifact Mapping
| Directory / Artifact | Generating Module | Description |
|----------------------|-------------------|-------------|
| `clusters/` | `SemanticAnalysis.py` / `Plotter.py` [README.md:62-64]() | Hierarchical clustering dendrograms and cluster group visualizations [README.md:70-70]() |
| `figures/` | `Plotter.py` [README.md:63-64]() | Scatter plots of signal time series and J1979 decoded parameters [README.md:64-64](), [README.md:69-69]() |
| `output/` | `Main.py` / `PreProcessor.py` [README.md:56-58]() | Serialized pickle caches and CSV correlation matrices [README.md:67-68]() |

Sources: [README.md:56-71](), [Pipeline/.gitignore:1-4]()

### Diagram: Log Transformation and Pipeline Ingestion
```mermaid
graph LR
    Log["RawLogFile"] -->|"CLI Argument Flag"| MainPy["Main.py"]
    MainPy -->|"Can-Utils Format"| TSVConv["canUtilsToTSV"]
    TSVConv -->|"Temp .tsv"| PreProc["PreProcessor.py"]
    MainPy -->|"Native Format"| PreProc
    PreProc -->|"DataFrame"| Serial["PickleCache"]
    
    style Log fill:none,stroke:#000,stroke-width:1px
    style MainPy fill:none,stroke:#000,stroke-width:1px
    style TSVConv fill:none,stroke:#000,stroke-width:1px
    style PreProc fill:none,stroke:#000,stroke-width:1px
    style Serial fill:none,stroke:#000,stroke-width:1px
```
Sources: [README.md:37-58](), [Pipeline/FromCanUtilsLog.py:3-29]()

---

# Page: CAN & OBD-II Domain Background

# CAN & OBD-II Domain Background

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Pipeline/J1979.py](Pipeline/J1979.py)
- [Pipeline_multi-file/OBD2_pids.csv](Pipeline_multi-file/OBD2_pids.csv)
- [loggerProgram0.log](loggerProgram0.log)

</details>



## Purpose and Scope
This page serves as a technical primer on the Controller Area Network (CAN) bus protocol, On-Board Diagnostics (OBD-II / J1979) request-response frameworks, and codebase-specific concepts such as Tokenized Arbitration Network Graphs (TANG). It establishes the underlying domain knowledge required to understand log parsing, signal extraction, and semantic analysis throughout the codebase.

---

## 1. Controller Area Network (CAN) Frame Structure
The CAN bus is a message-based broadcast serial network designed for automotive applications. In the data ingestion layers, logs captured from physical interfaces (or via `can-utils`) adhere to structured row formats containing timestamps, arbitration IDs, Data Length Codes (DLC), and payload bytes.

As illustrated in sample log recordings, lines consist of a delta or absolute timestamp, a hex-encoded arbitration ID, the DLC indicating the number of payload bytes (0 to 8), and the raw byte values [loggerProgram0.log:7-25]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      A["RawCANLogFile"] --> B["TimestampAndArbitrationID"]
    end
    subgraph "CodeEntitySpace"
      B --> C["loggerProgram0.log:7-25"]
      C --> D["J1979.__init__"]
    end
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: Bridge from Natural Language Log Format to Code Entity Space.*

**Sources:** `loggerProgram0.log:7-25`, `Pipeline/J1979.py:5-15`

---

## 2. OBD-II and J1979 Diagnostic Protocols
On-Board Diagnostics (specifically SAE J1979 / ISO 15765-4 ISO-TP) define standardized diagnostic services (UDS). Diagnostic queries are sent to the vehicle using specific request arbitration IDs (such as `0x7DF`), with electronic control units (ECUs) responding on offset IDs (such as `0x7E8`) [Pipeline/J1979.py:12-15]().

The response payload follows a strict multi-byte format:
* **Byte 0 (`b0`)**: Response size in bytes.
* **Byte 1 (`b1`)**: UDS mode + `0x40` (e.g., `0x41` for mode 1 positive responses).
* **Byte 2 (`b2`)**: Parameter ID (PID).
* **Bytes 3-7 (`b3` ... `b7`)**: Encoded sensor data values.

The codebase implements PID decoding logic inside `J1979.process_response_data()` for key parameters like Engine RPM, Speed, and Throttle Position [Pipeline/J1979.py:12-91](). Additionally, multi-file configurations scale this mapping through external CSV definitions [Pipeline_multi-file/OBD2_pids.csv:1-56]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      E["OBD2PIDRequest"] --> F["ISO-TPResponseFrame"]
    end
    subgraph "CodeEntitySpace"
      F --> G["J1979.process_response_data"]
      G --> H["Pipeline_multi-file/OBD2_pids.csv"]
    end
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: Bridge from OBD-II Diagnostic Concept to `J1979` Code Entities.*

**Sources:** `Pipeline/J1979.py:12-91`, `Pipeline_multi-file/OBD2_pids.csv:1-56`

---

## 3. Tokenized Arbitration Network Graph (TANG) Concepts
To reverse-engineer unlabelled CAN logs without explicit DBC (Database CAN) files, the pipeline transitions raw byte streams into lexical tokens. 

1. **Tokenization**: Continuous streams of CAN frames grouped by Arbitration ID are evaluated for bit-level variations across sequential timestamps.
2. **Bit Distance & Grouping**: Signals are hypothesized by grouping bits that mutate synchronously within specific payload offsets.
3. **Graph Construction**: The Tokenized Arbitration Network Graph (TANG) represents relationships and transition matrices among discovered signal tokens, feeding downstream semantic clustering algorithms.

**Sources:** `Pipeline/J1979.py:1-98`, `loggerProgram0.log:1-25`

---

# Page: Single-File Pipeline (Pipeline/)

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

# Page: Data Ingestion and Pre-Processing

# Data Ingestion and Pre-Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Pipeline/FromCanUtilsLog.py](Pipeline/FromCanUtilsLog.py)
- [Pipeline/PreProcessor.py](Pipeline/PreProcessor.py)
- [loggerProgram0.log](loggerProgram0.log)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope
The Data Ingestion and Pre-Processing subsystem is responsible for transforming raw CAN bus capture logs into structured, clean, and queryable Pandas DataFrames, and subsequently serializing or caching the processed state using Python pickles. This page details the implementation of raw log conversion (`Pipeline/FromCanUtilsLog.py`), CSV parsing, type conversion, frame-level cleaning, Arbitration ID validation, and caching routines managed by `Pipeline/PreProcessor.py`.

Sources: `Pipeline/FromCanUtilsLog.py:1-30` [Pipeline/FromCanUtilsLog.py:1-29](), `Pipeline/PreProcessor.py:1-149` [Pipeline/PreProcessor.py:1-148]()

---

## 1. Log Parsing and can-utils TSV Conversion
Raw logger captures (such as `loggerProgram0.log`) record delta timestamps, hexadecimal CAN IDs, Data Length Codes (DLC), and hexadecimal data bytes (`[loggerProgram0.log:7-8]()`). The function `canUtilsToTSV()` in `Pipeline/FromCanUtilsLog.py` ingests these raw log text files and converts them into tab-separated value (TSV) files optimized for downstream ingestion.

```
+-----------------------------------+
| loggerProgram0.log (Raw Text Log) |
+-----------------------------------+
                  |
                  v  read() & linePattern regex match Pipeline/FromCanUtilsLog.py:7
+-----------------------------------+
| canUtilsToTSV(filename)           |
| - Extracts delta time (tokens[0]) |
| - Extracts Arb ID (tokens[1])     |
| - Calculates DLC bytes            |
| - Slices payload data bytes       |
+-----------------------------------+
                  |
                  v  writes output
+-----------------------------------+
| <filename>.tsv                    |
+-----------------------------------+
```
*Figure 1: Natural Language to Code Entity Mapping for Log Conversion via `canUtilsToTSV`.*

Sources: `Pipeline/FromCanUtilsLog.py:3-30` [Pipeline/FromCanUtilsLog.py:3-29](), `loggerProgram0.log:7-8` [loggerProgram0.log:7-8]()

---

## 2. DataFrame Cleaning and Parsing via PreProcessor
Once converted to a tabular format, data is ingested into memory using the `PreProcessor` class (`Pipeline/PreProcessor.py:11`). The `import_csv()` method loads the TSV/CSV dataset into a Pandas `DataFrame` while applying type converters to hexadecimal and timestamp fields (`Pipeline/PreProcessor.py:21-50`).

### Converters and Parsing Parameters
- `fix_time(x)`: Strips trailing metadata or abnormal newline characters from timestamp strings, parsing them into standard 64-bit floats (`Pipeline/PreProcessor.py:28-33`).
- `hex2int(x)`: Converts hexadecimal strings (Arbitration IDs, DLCs, and data bytes `b0`–`b7`) into integers (`Pipeline/PreProcessor.py:23-26`).
- `convert_dict`: Maps column vectors (`time`, `id`, `dlc`, `b0` through `b7`) to their respective cleaning functions during CSV loading (`Pipeline/PreProcessor.py:36-37`).
- `read_csv()`: Reads whitespace-delimited logs, skips header metadata rows, assigns column names, and sets the timestamp as the index column (`Pipeline/PreProcessor.py:43-50`).

```
+---------------------------------------------+
| PreProcessor.import_csv()                   |
| - fix_time() parses timestamps              |
| - hex2int() converts hex fields to int      |
| - pd.read_csv() builds raw DataFrame        |
+---------------------------------------------+
                  |
                  v  DataFrame state
+---------------------------------------------+
| Columns: time, id, dlc, b0, b1, ..., b7     |
+---------------------------------------------+
```
*Figure 2: Data Flow through `PreProcessor` CSV ingestion routines.*

Sources: `Pipeline/PreProcessor.py:21-54` [Pipeline/PreProcessor.py:21-54]()

---

## 3. Arbitration ID Filtering and Pickle Caching
The method `generate_arb_id_dictionary()` in `Pipeline/PreProcessor.py` manages sample caching and splits raw bus traffic into isolated Arbitration ID streams and J1979 diagnostic payloads (`Pipeline/PreProcessor.py:69-148`).

```
+-------------------------------------------------+
| generate_arb_id_dictionary()                    |
| - Check if id_output_filename pickle exists     |
| - If exists & not force: load(open(...))        |
| - Else: import_csv() & process unique IDs       |
+-------------------------------------------------+
         |                                   |
         v (If unique ID == 2024 / 0x7E8)    v (If unique ID > 0 & valid DLC)
+-----------------------+         +-------------------------------+
| J1979 Diagnostic Data |         | ArbID Object Construction     |
| - Drop dlc and id     |         | - Validate uniform DLC        |
| - generate_j1979_dict |         | - Drop padding bytes (dlc<8)  |
+-----------------------+         | - Remove duplicate indices    |
                                  | - Generate binary matrix      |
                                  +-------------------------------+
```
*Figure 3: Arbitration ID and J1979 Extraction State Machine.*

### Caching Semantics
To bypass expensive parsing and bit-matrix generation on repeated runs, `PreProcessor` inspects the output pickle paths (`Pipeline/PreProcessor.py:76`). If the serialized dictionary exists and `force=False`, it loads and returns the cached objects directly via `pickle.load()` (`Pipeline/PreProcessor.py:83-85`). If `force=True`, existing pickles are deleted, and re-parsing occurs (`Pipeline/PreProcessor.py:77-81`).

### Filtering and Data Hygiene Rules
1. **J1979 Request/Response Exclusion**: Arbitration ID `0x7DF` (decimal `2015`) requests are skipped (`Pipeline/PreProcessor.py:96-98`). Arbitration ID `0x7E8` (decimal `2024`) responses are routed to `generate_j1979_dictionary()` (`Pipeline/PreProcessor.py:100-108`).
2. **DLC Uniformity Enforcement**: Arbitration IDs whose frames fluctuate in DLC across rows (`nunique() != 1`) are deemed malformed and ignored (`Pipeline/PreProcessor.py:116-119`).
3. **Padding Byte Trimming**: If an Arbitration ID has a DLC less than 8, unused trailing byte columns (`b` + index through `7`) introduced by `can-dump` padding are dropped (`Pipeline/PreProcessor.py:127-130`).
4. **Duplicate Index Removal**: Non-unique timestamp index collisions are resolved using a boolean masking filter (`Pipeline/PreProcessor.py:133-135`).

Sources: `Pipeline/PreProcessor.py:69-148` [Pipeline/PreProcessor.py:69-148]()

---

# Page: Lexical Analysis and Signal Extraction

# Lexical Analysis and Signal Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Pipeline/ArbID.py](Pipeline/ArbID.py)
- [Pipeline/LexicalAnalysis.py](Pipeline/LexicalAnalysis.py)
- [Pipeline/Signal.py](Pipeline/Signal.py)

</details>



## Purpose and Scope
This section covers the lexical analysis pipeline stage (`Pipeline/LexicalAnalysis.py`) and data models (`Pipeline/ArbID.py`, `Pipeline/Signal.py`) responsible for translating raw CAN arbitration ID data payloads into discrete, meaningful numerical signals. The pipeline constructs binary activity matrices, computes Transition and Activity Normalized Graphs (TANG), tokenizes continuous bit fields using bit distance and inversion thresholds, and instantiates `Signal` objects containing normalized time series and calculated Shannon entropy indices.

Sources: `[Pipeline/ArbID.py:1-89]()`, `[Pipeline/LexicalAnalysis.py:1-159]`, `[Pipeline/Signal.py:1-43]()`

---

## ArbID and Signal Data Models
The core abstractions for lexical analysis are the `ArbID` class and the `Signal` class. 

- `ArbID`: Defined in `[Pipeline/ArbID.py:8-28]`, this class encapsulates an individual CAN arbitration identifier (`self.id`), its payload length (`self.dlc`), raw data frames, boolean transformation matrices, transition activity graphs (`self.tang`), transmission frequency metadata, and tokenized bit intervals (`self.tokenization`).
- `Signal`: Defined in `[Pipeline/Signal.py:5-16]`, this class represents an extracted contiguous bit range (sub-field) within a specific arbitration ID. It stores the time series data as a pandas `Series`, Shannon index (`self.shannon_index`), static status flags, and J1979 semantic mappings.

### Data Model Architecture
```mermaid
graph TD
    ArbIDClass["ArbID(arb_id: int)"] -->|contains| OriginalData["original_data: DataFrame"]
    ArbIDClass -->|contains| BooleanMatrix["boolean_matrix: ndarray"]
    ArbIDClass -->|contains| TangGraph["tang: ndarray"]
    ArbIDClass -->|contains| TokenList["tokenization: List[tuple]"]
    TokenList -->|defines bounds| SignalClass["Signal(arb_id, start_index, stop_index)"]
    SignalClass -->|contains| TimeSeries["time_series: Series"]
    SignalClass -->|computes| ShannonIdx["shannon_index: float"]

    classDef default fill:none,stroke:black,stroke-width:1px;
```
Sources: `[Pipeline/ArbID.py:8-28]`, `[Pipeline/Signal.py:5-16]`

---

## Binary Matrix Conversion and TANG Generation
Before lexical tokenization can occur, raw CAN payload bytes must be unpacked into a boolean matrix, from which the Transition and Activity Normalized Graph (TANG) is derived.

### Binary Expansion and XOR Transitions
The method `ArbID.generate_binary_matrix_and_tang` (`[Pipeline/ArbID.py:29-59]()`) executes the following workflow:
1. Iterates through the rows of `self.original_data` and expands each byte cell into an 8-bit binary string (`[Pipeline/ArbID.py:34-45]()`).
2. Populates `self.boolean_matrix` with `uint8` boolean flags (`[Pipeline/ArbID.py:32]()`).
3. Computes row-wise transitions using logical exclusive-or (`logical_xor`) across adjacent matrix rows (`[Pipeline/ArbID.py:52]()`).
4. Sums the transition flags along `axis=0` to create the raw transition frequency array (`self.tang`), normalizing it if maximum transition counts exceed zero (`[Pipeline/ArbID.py:53-56]()`).

### Pipeline Mapping: Natural Language to Code Entity Space
```mermaid
graph TD
    RawCAN[RawCANPayloads] -->|unpack bytes| BoolMatrix["ArbID.boolean_matrix"]
    BoolMatrix -->|logical_xor row-wise| TransitionMatrix[TransitionArray]
    TransitionMatrix -->|sum axis=0| TangGraph["ArbID.tang"]
    TangGraph -->|normalize_strategy| NormalizedTang[NormalizedTANG]

    classDef default fill:none,stroke:black,stroke-width:1px;
```
Sources: `[Pipeline/ArbID.py:29-59]()`

---

## Tokenization by Bit Distance
Tokenization segments the TANG array into contiguous bit boundaries that represent individual CAN signals. This is implemented via `tokenize_dictionary`, `get_composition`, and `merge_tokens` in `[Pipeline/LexicalAnalysis.py:10-130]()`.

### Greedy Composition Extraction
The function `get_composition` (`[Pipeline/LexicalAnalysis.py:35-89]()`) processes the TANG array iteratively:
- **Padding Detection**: Bit positions with transition frequencies $\le 0.000001$ are classified as padding (`[Pipeline/LexicalAnalysis.py:46-47]()`). Unless `include_padding=True`, padding bits break active clusters (`[Pipeline/LexicalAnalysis.py:48-56]()`).
- **Endianness & Inversion Handling**: Evaluates bit position gradients to determine big/little endian status and honors maximum inversion distances (`max_inversion_distance`) to prevent over-segmentation of noisy signals (`[Pipeline/LexicalAnalysis.py:60-72]()`).
- **Token Bounds**: Appends valid tuples `(start_index, stop_index)` to `arb_id.tokenization` (`[Pipeline/LexicalAnalysis.py:52,75,86]()`).

### Token Merging
The function `merge_tokens` (`[Pipeline/LexicalAnalysis.py:91-130]()`) inspects adjacent tokens. If two tokens are adjacent (`last[1] + 1 == token[0]`) and the absolute difference in transition frequency across the boundary is within `max_distance`, the tokens are merged into a single contiguous signal token (`[Pipeline/LexicalAnalysis.py:113-120]()`).

### Lexical Tokenization Flow
```mermaid
graph TD
    TokenizeCall["tokenize_dictionary"] -->|iterates arb_ids| GetComp["get_composition(arb_id, include_padding, max_distance)"]
    GetComp -->|evaluates TANG| CheckPadding{Bit Position <= Padding Threshold?}
    CheckPadding -->|Yes| RecordPadding[Append to arb_id.padding]
    CheckPadding -->|No| CheckEndian[Establish Endianness & Inversion Limits]
    CheckEndian -->|Valid Gradient| ExtendToken[Enlarge Current Token]
    CheckEndian -->|Invalid Gradient| SaveToken[Append Token Tuple to arb_id.tokenization]
    SaveToken --> MergePhase["merge_tokens(arb_id, max_distance)"]

    classDef default fill:none,stroke:black,stroke-width:1px;
```
Sources: `[Pipeline/LexicalAnalysis.py:10-130]()`

---

## Signal Creation and Normalization
Once arbitration IDs are tokenized, `generate_signals` (`[Pipeline/LexicalAnalysis.py:131-159]()`) instantiates `Signal` objects for each token, converts binary sub-matrices back into integer time series, and computes information-theoretic metrics.

### Signal Metadata and Shannon Entropy
For every extracted token, `Signal.normalize_and_set_metadata` (`[Pipeline/Signal.py:17-22]()`) executes:
1. `set_shannon_index()`: Computes Shannon entropy ($SI = -\sum p_i \log_{10}(p_i)$) across value counts in the time series to quantify signal variance (`[Pipeline/Signal.py:23-33]()`).
2. `update_static()`: Marks the signal as non-static if the Shannon index exceeds $0.000001$ (`[Pipeline/Signal.py:34-37]()`).
3. `set_plot_title()`: Generates descriptive titles for instrumentation (`[Pipeline/Signal.py:38-41]()`).
4. `normalize()`: Applies the designated normalization strategy to the time series values (`[Pipeline/Signal.py:42-43]()`).

Sources: `[Pipeline/LexicalAnalysis.py:131-159]()`, `[Pipeline/Signal.py:1-43]()`

---

# Page: Semantic Analysis and Clustering

# Semantic Analysis and Clustering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Pipeline/J1979.py](Pipeline/J1979.py)
- [Pipeline/SemanticAnalysis.py](Pipeline/SemanticAnalysis.py)

</details>



## Purpose and Scope
The semantic analysis and clustering stage bridges lexical signal extraction with high-level behavioral interpretation. Operating on the extracted `Signal` objects produced during lexical analysis, this phase executes Shannon index-based subset selection, constructs cross-signal correlation matrices, applies greedy signal clustering with support for fuzzy labeling, and integrates J1979 OBD-II diagnostic ground-truth labels. 

The primary implementation resides in `Pipeline/SemanticAnalysis.py` and `Pipeline/J1979.py`.

---

## 1. Subset Selection and Shannon Index Filtering
To reduce computational complexity when evaluating large numbers of CAN signals, `subset_selection` filters out static signals and retains a percentage of dynamic signals with the highest information entropy, as measured by their Shannon index (`Pipeline/SemanticAnalysis.py:11-76`()).

### Key Implementation Details
* **Filtering Static Signals**: Iterates through all signals across all arbitration IDs in `signal_dict`, ignoring any signal where `signal.static` is `True` (`Pipeline/SemanticAnalysis.py:27-32`()).
* **Sorting by Shannon Index**: Constructs a temporary `DataFrame` containing `arb_id`, `start_index`, `stop_index`, and `Shannon_Index`, sorts descending by `Shannon_Index`, and selects the top fraction specified by `subset_size` (default `0.25`) (`Pipeline/SemanticAnalysis.py:34-47`()).
* **Re-indexing**: Re-indexes subset signals against the time series with the largest observed sample set, producing a unified `subset_df` (`Pipeline/SemanticAnalysis.py:52-73`()).

### Diagram: Subset Selection Data Flow
```mermaid
graph TD
    A["signal_dict"] --> B["subset_selection"]
    B --> C["FilterStaticSignals"]
    C --> D["SortByShannonIndex"]
    D --> E["SelectTopFraction"]
    E --> F["ReindexTimeSeries"]
    F --> G["subset_df"]

    sub-section-sources
    classDef default fill:none,stroke:black,stroke-width:1px;
```
*Sources: `Pipeline/SemanticAnalysis.py:11-76`()*

---

## 2. Correlation Matrices and Caching
Once a subset of high-entropy signals is selected, relationships between signals are quantified using Pearson correlation coefficients (`Pipeline/SemanticAnalysis.py:79-90`()).

### Key Implementation Details
* **Caching**: `subset_correlation` checks if a cached CSV correlation file exists. If `force=False`, it reads the matrix from disk and restores tuple-based column and index identifiers using `ast.literal_eval` (`Pipeline/SemanticAnalysis.py:82-87`()).
* **Computation**: If no cache is present or `force=True`, it computes the correlation matrix directly via `subset.corr()` (`Pipeline/SemanticAnalysis.py:89`()).

```python
# Example snippet of correlation matrix loading with literal_eval
return read_csv(csv_correlation_filename, index_col=0).rename(index=literal_eval, columns=literal_eval)
```
*Sources: `Pipeline/SemanticAnalysis.py:79-90`()*

---

## 3. Greedy Signal Clustering
The `greedy_signal_clustering` function groups correlated signals into behavioral clusters based on a configurable correlation threshold (`Pipeline/SemanticAnalysis.py:92-140`).

### Key Implementation Details
* **Thresholding**: Iterates through the correlation matrix, rounding coefficients to 2 decimal places, and evaluates whether `result >= correlation_threshold` (`Pipeline/SemanticAnalysis.py:101-110`()).
* **Fuzzy Labeling**: Tracks previously clustered signals in `previously_clustered_signals`. If enabled, signals can belong to multiple clusters if they exhibit strong correlations across different distinct behavioral domains (`Pipeline/SemanticAnalysis.py:97-140`).
* **Cluster Dictionary**: Populates and returns `cluster_dict`, mapping cluster integer labels to lists of signal tuple identifiers (`arb_id`, `start_index`, `stop_index`) (`Pipeline/SemanticAnalysis.py:98`()).

### Diagram: Greedy Clustering and Code Entities
```mermaid
graph TD
    A["subset_correlation"] --> B["greedy_signal_clustering"]
    B --> C["CheckThreshold"]
    C --> D["EvaluateUnlabeledSignals"]
    C --> E["EvaluateLabeledSignals"]
    D --> F["CreateNewCluster"]
    E --> G["AppendToExistingCluster"]
    G --> H["FuzzyLabelPropagation"]

    sub-section-sources
    classDef default fill:none,stroke:black,stroke-width:1px;
```
*Sources: `Pipeline/SemanticAnalysis.py:92-140`()*

---

## 4. J1979 Ground-Truth Labeling
The `J1979` class decodes standard OBD-II PIDs collected via ISO-TP Universal Diagnostic Services (UDS) requests on arbitration ID `0x7DF` with responses on `0x7E8` (`Pipeline/J1979.py:5-97`()). These decoded time series act as ground-truth labels for validating discovered clusters.

### Supported J1979 PIDs
| PID (Decimal) | PID (Hex) | Title | Conversion Formula / Datatype |
|--------------|-----------|-------|-------------------------------|
| `12` | `0x0C` | Engine RPM | `(256 * b3 + b4) / 4` (`float16`) |
| `13` | `0x0D` | Speed km/h | `b3` (`uint8`) |
| `17` | `0x11` | Throttle % | `100 * b3 / 255` (`uint8`) |
| `97` | `0x61` | Demand Torque % | `b3 - 125` (`int8`) |
| `98` | `0x62` | Actual Torque % | `b3 - 125` (`int8`) |
| `99` | `0x63` | Reference Torque Nm | `256 * b3 + b4` (`uint16`) |
| `142` | `0x8E` | Engine Friction Torque % | `b3 - 125` (`int8`) |

*Sources: `Pipeline/J1979.py:5-97`()*

---

# Page: Plotting and Instrumentation

# Plotting and Instrumentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Pipeline/PipelineTimer.py](Pipeline/PipelineTimer.py)
- [Pipeline/Plotter.py](Pipeline/Plotter.py)

</details>



The purpose of this page is to detail the figure generation routines responsible for rendering time-series plots alongside Transition Aggregation N-Gram (TANG) profiles and cluster groupings, as well as the profiling instrumentation hooks provided by `PipelineTimer`.

---

## 1. Overview of Plotting and Instrumentation

The visualization and profiling subsystem handles two primary concerns within the single-file pipeline:
- **Plotter Figure Generation (`Pipeline/Plotter.py`)**: Produces diagnostic visual artifacts categorized by Arbitration ID (`figures/`), semantic clusters (`clusters/`), and J1979/OBD-II parameters (`j1979/`) [Pipeline/Plotter.py:14-16]().
- **Pipeline Profiling (`Pipeline/PipelineTimer.py`)**: Tracks execution duration across pre-processing, lexical analysis, semantic analysis, and plotting routines [Pipeline/PipelineTimer.py:5-37]().

```
+-----------------------------------------------------------------+
|                        Pipeline Execution                       |
+-----------------------------------------------------------------+
                                 |
         +-----------------------+-----------------------+
         v                                               v
+-------------------------------+               +---------------------------------+
|     Pipeline/Plotter.py       |               |    Pipeline/PipelineTimer.py    |
|  - plot_signals_by_arb_id()   |               |  - start_function_time()        |
|  - plot_signals_by_cluster()  |               |  - set_can_csv_to_df()          |
+-------------------------------+               +---------------------------------+
```
Sources: [Pipeline/Plotter.py:1-155](), [Pipeline/PipelineTimer.py:5-149]()

---

## 2. Plotting Implementation (`Pipeline/Plotter.py`)

The plotter module uses `matplotlib` to export high-resolution (`300` DPI) figures [Pipeline/Plotter.py:11] in either PNG or EPS formats [Pipeline/Plotter.py:9-10]. It supports conditional execution via a `force` flag that determines whether existing output directories (`figures/`, `clusters/`) should be overwritten or skipped [Pipeline/Plotter.py:19-25, 107-112].

### Signal Plotting by Arbitration ID
The function `plot_signals_by_arb_id()` iterates through the arbitration ID dictionary, filtering out static signals [Pipeline/Plotter.py:29-38]. For each non-static Arbitration ID, it builds a multi-panel subplot layout containing:
1. One row per non-static extracted signal showing its time-series response [Pipeline/Plotter.py:35-64].
2. A bottom panel displaying the Min-Max Normalized Transition Aggregation N-Gram (TANG) entropy gradient [Pipeline/Plotter.py:65-78], where non-zero entropy bit positions are rendered as black circles (`o`) and zero-entropy bits as grey triangles (`^`) [Pipeline/Plotter.py:73-78].
3. Dashed vertical boundary lines indicating sub-flow transitions [Pipeline/Plotter.py:62-63].

```mermaid
graph TD
    A["plot_signals_by_arb_id()"] --> B{Folder Exists?}
    B -->|Yes & Force=False| C["Skip Plotting"]
    B -->|No or Force=True| D["Iterate signal_dict"]
    D --> E["Filter Static Signals"]
    E --> F["Generate Subplots (Signals + TANG)"]
    F --> G["Render TANG Entropy Gradient"]
    G --> H["Save Figure to figures/"]
```
Sources: [Pipeline/Plotter.py:19-97]()

### Cluster Plotting
The function `plot_signals_by_cluster()` groups time-series signals belonging to the same semantic cluster into vertical stack layouts [Pipeline/Plotter.py:102-155]. If J1979 semantic labels are enabled (`use_j1979_tags=True`), subplot titles are appended with the matched PID title and Pearson Correlation Coefficient (PCC) [Pipeline/Plotter.py:105, 138-140].

```mermaid
graph TD
    A["plot_signals_by_cluster()"] --> B["Iterate cluster_dict"]
    B --> C["Create Multi-row Subplot Layout"]
    C --> D["Iterate Signals in Cluster"]
    D --> E{J1979 Tags Enabled?}
    E -->|Yes| F["Format Title with PCC Score"]
    E -->|No| G["Format Standard Plot Title"]
    F & G --> H["Plot Time Series"]
    H --> I["Save Figure to clusters/"]
```
Sources: [Pipeline/Plotter.py:102-155]()

---

## 3. Profiling Instrumentation (`Pipeline/PipelineTimer.py`)

The `PipelineTimer` class measures elapsed execution times across pipeline stages [Pipeline/PipelineTimer.py:5-37]. It maintains separate accumulators and iteration lists for pre-processing, lexical analysis, semantic analysis, and plotting phases [Pipeline/PipelineTimer.py:13-37].

### Timing Hooks and Lifecycle
Timers are controlled using start hooks (`start_function_time()`, `start_iteration_time()`) [Pipeline/PipelineTimer.py:38-48] and set hooks (e.g., `set_can_csv_to_df()`, `set_tokenization()`, `set_label_propagation()`) which compute elapsed intervals and optionally print verbose status messages [Pipeline/PipelineTimer.py:53-150].

```mermaid
graph LR
    A["start_function_time()"] --> B["Execute Operation"]
    B --> C["set_*_time()"]
    C --> D["Compute elapsed = time() - function_time"]
    D --> E{Verbose Enabled?}
    E -->|Yes| F["Print Timing Metric"]
    E -->|No| G["Store Metric in State"]
```
Sources: [Pipeline/PipelineTimer.py:38-149]()

---

## 4. Summary of Configuration Parameters

| Parameter Name | Default Value | Code Location | Description |
|----------------|---------------|---------------|-------------|
| `figure_format` | `"png"` | [Pipeline/Plotter.py:9-10]() | Output image file format (`png` or `eps`) |
| `figure_dpi` | `300` | [Pipeline/Plotter.py:11]() | Rasterization resolution for saved figures |
| `figure_transp` | `False` | [Pipeline/Plotter.py:12]() | Transparency flag for figure backgrounds |
| `arb_id_folder` | `'figures'` | [Pipeline/Plotter.py:14]() | Directory path for arbitration ID figures |
| `cluster_folder`| `'clusters'` | [Pipeline/Plotter.py:15]() | Directory path for cluster figures |
| `j1979_folder` | `'j1979'` | [Pipeline/Plotter.py:16]() | Directory path for J1979 diagnostic plots |

Sources: [Pipeline/Plotter.py:9-16]()

---

# Page: Multi-File Pipeline (Pipeline_multi-file/)

# Multi-File Pipeline (Pipeline_multi-file/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Pipeline_multi-file/Main.py](Pipeline_multi-file/Main.py)
- [Pipeline_multi-file/Sample.py](Pipeline_multi-file/Sample.py)

</details>



The multi-file pipeline (`Pipeline_multi-file/`) extends the single-file architecture to support automated, batch-oriented processing across multiple vehicle makes, models, years, and recording sessions. Instead of manually configuring a single log file, the pipeline uses automated directory discovery via `FileBoi` and sample-level lifecycle management via `Sample` to systematically ingest, pre-process, lexically analyze, semantically cluster, and validate CAN bus logs at scale.

For details on the child components of this pipeline, refer to the following child pages:
- [Sample Orchestration and FileBoi Discovery](#3.1)
- [Multi-File Pre-Processing and J1979 Decoding](#3.2)
- [Analysis Modules (Lexical, Semantic, Plotting)](#3.3)
- [Validation and Threshold Search](#3.4)

---

## High-Level Pipeline Architecture

The execution flow of the multi-file pipeline coordinates file discovery, vehicle directory structuring, pre-processing, lexical tokenization, semantic correlation, and signal clustering.

```mermaid
graph TD
    sub5["Pipeline_multi-file/Main.py"]
    sub_boi["FileBoi.go_fetch"] --> sub_sample["Sample.__init__"]
    sub_sample --> sub_prep["Sample.pre_process"]
    sub_prep --> sub_proc["PreProcessor"]
    sub_prep --> sub_pid["PreProcessor.import_pid_dict"]
    sub_sample --> sub_tok["Sample.tokenize_dictionary"]
    sub_tok --> sub_sig["Sample.generate_signals"]
    sub_sig --> sub_corr["Sample.generate_correlation_matrix"]
    sub_corr --> sub_clust["Sample.cluster_signals"]
```
Sources: `[Pipeline_multi-file/Main.py:1-38]()`, `[Pipeline_multi-file/Sample.py:75-129]()`

---

## 3.1. Sample Orchestration and FileBoi Discovery

The multi-file pipeline automates sample loading by scanning directory structures arranged by vehicle make, model, and year. The `FileBoi` class handles file discovery, returning structured collections of samples `[Pipeline_multi-file/Main.py:9-10]()`. Each sample is wrapped in a `Sample` instance `[Pipeline_multi-file/Sample.py:75-97]()`, which manages its own output directory hierarchy (`output/make_model_year/sample_index/`) `[Pipeline_multi-file/Sample.py:82-83, 98-108]()` and orchestrates execution hooks for pre-processing, analysis, and validation.

For details, see [Sample Orchestration and FileBoi Discovery](#3.1).

Sources: `[Pipeline_multi-file/Sample.py:75-114]`, `[Pipeline_multi-file/Main.py:9-12]()`

---

## 3.2. Multi-File Pre-Processing and J1979 Decoding

Pre-processing in the multi-file context involves ingesting raw log data or converted tab-delimited files, parsing arbitration IDs, evaluating transmission frequencies, and integrating OBD-II PID dictionaries (`OBD2_pids.csv`) `[Pipeline_multi-file/Sample.py:115-125]()`. The `PreProcessor` class decodes J1979 parameter IDs using standardized class formulas to map CAN signals to known diagnostic standards.

For details, see [Multi-File Pre-Processing and J1979 Decoding](#3.2).

Sources: `[Pipeline_multi-file/Sample.py:115-129]()`

---

## 3.3. Analysis Modules (Lexical, Semantic, Plotting)

Once pre-processing completes, the pipeline executes multi-file variants of lexical tokenization (`tokenize_dictionary`, `generate_signals`) `[Pipeline_multi-file/Main.py:26-27]()`, semantic analysis (correlation matrices and agglomerative clustering) `[Pipeline_multi-file/Main.py:32-35]()`, and plotting routines. Execution times and profiling metrics are tracked throughout via `PipelineTimer` `[Pipeline_multi-file/Sample.py:8, 72]()`.

For details, see [Analysis Modules (Lexical, Semantic, Plotting)](#3.3).

Sources: `[Pipeline_multi-file/Main.py:24-38]`, `[Pipeline_multi-file/Sample.py:3-8]()`

---

## 3.4. Validation and Threshold Search

To ensure robustness across diverse vehicle datasets, the multi-file pipeline incorporates validation mechanisms via the `Validator` class `[Pipeline_multi-file/Sample.py:96]`. This includes k-fold cross-validation routines designed to search for optimal tokenization inversion thresholds and evaluate consistency metrics using entropy optimization techniques like `maximize_sum_shannon`.

For details, see [Validation and Threshold Search](#3.4).

Sources: `[Pipeline_multi-file/Sample.py:95-96]()`

---

# Page: Sample Orchestration and FileBoi Discovery

# Sample Orchestration and FileBoi Discovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Pipeline_multi-file/FileBoi.py](Pipeline_multi-file/FileBoi.py)
- [Pipeline_multi-file/Sample.py](Pipeline_multi-file/Sample.py)

</details>



## Purpose and Scope
This page details the multi-file pipeline's orchestration mechanism, focusing on automated log discovery and sample lifecycle management. Specifically, it covers how `FileBoi` discovers raw CAN capture files across nested vehicle directory structures (`Captures/`), and how the `Sample` class manages metadata, initialization, and isolated output directory hierarchies for downstream pre-processing and analysis.

---

## Directory Hierarchy and Capture Layout

The multi-file pipeline expects a rigid directory layout for raw data ingestion. The root `Captures/` directory sits two levels above the execution scripts and follows a Make / Model / Year nesting structure.

```
.
+-- Captures
|   +-- Make x_0
|   |   +-- Model y_0
|   |   |   +-- ModelYear z_0
|   |   |   |   +-- Samples
|   |   |   |   |   +-- loggerProgram0.log
|   |   |   |   |   +-- loggerProgram1.log
|   +-- Make x_1.... etc.
+-- Pipeline_multi-file
|   +-- FileBoi.py
|   +-- Sample.py
```

`FileBoi.go_fetch()` navigates upward from the script execution path (`../../`) to locate the `Captures` folder [Pipeline_multi-file/FileBoi.py:31-40](). It then performs a top-down recursive directory walk (`os.walk`) to infer vehicle metadata from the directory path components before evaluating file matches [Pipeline_multi-file/FileBoi.py:47-73]().

### Sources
- [Pipeline_multi-file/FileBoi.py:31-74]()

---

## FileBoi Log Discovery Implementation

The `FileBoi` class automates the discovery of all log files across every vehicle captured in the dataset. Its core method, `go_fetch(kfold_n: int = 5)`, initializes the scanning process and returns a dictionary mapping vehicle tuples `(make, model, year)` to lists of initialized `Sample` instances [Pipeline_multi-file/FileBoi.py:11-76]().

```mermaid
graph TD
    A["ScriptExecution"] --> B["FileBoi.__init__"]
    B --> C["FileBoi.go_fetch"]
    C --> D["os.walk(root_dir)"]
    D --> E{"len(subdirList) == 0?"}
    E -- Yes --> F["Extract Make, Model, Year from current_vehicle"]
    F --> G["Iterate fileList"]
    G --> H["re.match('loggerProgram[\d]+.log', file)"]
    H -- Match Found --> I["Instantiate Sample(make, model, year, sample_index, sample_path, kfold_n)"]
    I --> J["Append to sample_dict[(make, model, year)]"]
    E -- No --> K["Track Directory Path Component"]
    K --> D

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Control flow of `FileBoi.go_fetch` discovering logs and instantiating `Sample` objects.*

### Regex Matching and Sample Indexing
During the directory walk, any leaf directory containing files is checked against a regular expression [Pipeline_multi-file/FileBoi.py:49-62]():
- Pattern: `loggerProgram[\d]+.log`

When a match is found, `go_fetch` assigns a zero-based string index (`sample_index`) determined by the current length of the sample list for that specific vehicle configuration, then instantiates a `Sample` object [Pipeline_multi-file/FileBoi.py:65-68]().

### Sources
- [Pipeline_multi-file/FileBoi.py:9-76]()

---

## Sample Lifecycle and Directory Management

The `Sample` class represents an individual CAN capture session, maintaining its unique metadata, paths, configuration flags, and an instance of the `Validator` class [Pipeline_multi-file/FileBoi.py:75-76]().

```mermaid
graph TD
    A["Sample.__init__"] --> B["Store Metadata: make, model, year, path"]
    B --> C["Initialize Validator(use_j1979, kfold_n)"]
    C --> D["Sample.pre_process"]
    D --> E["Sample.make_and_move_to_vehicle_directory"]
    E --> F["Create/Enter ./output/make_model_year/sample_index/"]
    F --> G["PreProcessor.PreProcessor"]
    G --> H["Sample.move_back_to_parent_directory"]
    H --> I["Return to root of output tree"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Lifecycle and directory navigation flow during `Sample.pre_process`.*

### Output Directory Hierarchy
To prevent write collisions across multiple samples and vehicle models, `Sample` creates an isolated nested output path using `make_and_move_to_vehicle_directory()` [Pipeline_multi-file/Sample.py:98-109]():
1. Checks for or creates the base `output/` directory [Pipeline_multi-file/Sample.py:100-101]().
2. Creates and changes into `output_vehicle_dir` (`make_model_year`) [Pipeline_multi-file/Sample.py:103-105]().
3. Creates and changes into `output_sample_dir` (`sample_index`) [Pipeline_multi-file/Sample.py:106-108]().

Conversely, `move_back_to_parent_directory()` handles clean traversal back to the root output boundary via `../../../` [Pipeline_multi-file/Sample.py:110-113]().

### Pre-Processing Orchestration Hook
The `pre_process()` method integrates directory isolation with the `PreProcessor` class. It initializes pre-processing, imports OBD-II PIDs from `OBD2_pids.csv`, and generates the Arb ID and J1979 dictionaries while respecting pickling flags (`dump_to_pickle`) [Pipeline_multi-file/Sample.py:115-143]().

### Sources
- [Pipeline_multi-file/Sample.py:75-143]()

---

# Page: Multi-File Pre-Processing and J1979 Decoding

# Multi-File Pre-Processing and J1979 Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Pipeline_multi-file/J1979.py](Pipeline_multi-file/J1979.py)
- [Pipeline_multi-file/OBD2_pids.csv](Pipeline_multi-file/OBD2_pids.csv)
- [Pipeline_multi-file/PreProcessor.py](Pipeline_multi-file/PreProcessor.py)

</details>



## Purpose and Scope
This section covers the multi-file pre-processing architecture and J1979 (OBD-II) decoding subsystems within the multi-file pipeline (`Pipeline_multi-file/`). The pre-processing layer is responsible for ingesting raw tab-delimited CAN bus logs, parsing hex-encoded timestamps and message fields into structured pandas DataFrames, importing standardized OBD-II PID definitions, evaluating parameterized diagnostic formulas, and managing cached serialized state using pickle files.

Sources: `Pipeline_multi-file/PreProcessor.py:11-21` [Pipeline_multi-file/PreProcessor.py:11-21]()

---

## Tab-Delimited Ingestion and Data Cleansing
The `PreProcessor` class (`Pipeline_multi-file/PreProcessor.py:11-153`) manages raw data ingestion via `PreProcessor.import_csv()` [Pipeline_multi-file/PreProcessor.py:22-53](). Raw log files exported from capture hardware are formatted as tab-delimited text files containing timestamps, arbitration IDs, Data Length Codes (DLC), and up to 8 payload data bytes (`b0` through `b7`).

Data ingestion applies custom converter functions to transform raw string tokens:
* `hex2int`: Converts hexadecimal string tokens (e.g., ID and DLC fields) into integer representations, returning `0` on empty strings [Pipeline_multi-file/PreProcessor.py:24-27]().
* `fix_time`: Parses floating-point timestamp strings, safely recovering from trailing newline truncation artifacts common when capture devices are abruptly powered down [Pipeline_multi-file/PreProcessor.py:29-35]().

The pandas `read_csv` function skips the initial 7 header rows, applies the conversion dictionary across named columns (`time`, `id`, `dlc`, `b0`–`b7`), and sets the DataFrame index using the timestamp column [Pipeline_multi-file/PreProcessor.py:44-50]().

```mermaid
graph TD
    A["RawLogFile.txt"] -->|read_csv| B["PreProcessor.import_csv"]
    B -->|hex2int| C["Integer ArbID & DLC"]
    B -->|fix_time| D["Cleaned Timestamp Index"]
    B -->|ColumnMapping| E["DataFrame Databunch"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
```
Sources: `Pipeline_multi-file/PreProcessor.py:22-53` [Pipeline_multi-file/PreProcessor.py:22-53]()

---

## PID Dictionary Import and `OBD2_pids.csv` Schema
Standardized OBD-II parameters are loaded using `PreProcessor.import_pid_dict()` [Pipeline_multi-file/PreProcessor.py:58-84](). This method ingests `Pipeline_multi-file/OBD2_pids.csv` [Pipeline_multi-file/OBD2_pids.csv:1-56](), which defines standard J1979 diagnostic service formulas.

### Schema Definition
The CSV schema consists of three comma-delimited columns:
1. `pid`: Integer representation of the OBD-II Parameter ID (e.g., `12` for Engine RPM) [Pipeline_multi-file/OBD2_pids.csv:9]().
2. `title`: Human-readable string descriptor of the PID (e.g., `"Engine RPM"`) [Pipeline_multi-file/OBD2_pids.csv:9]().
3. `formula`: Python expression string utilizing payload byte variables `A`, `B`, `C`, and `D` [Pipeline_multi-file/OBD2_pids.csv:1-56]().

During import, the formula string is wrapped inside a dynamic lambda generator (`lambda A, B, C, D: eval(fx)`) [Pipeline_multi-file/PreProcessor.py:68-70](). This allows raw OBD-II response bytes to be evaluated mathematically on the fly (e.g., PID 12 uses `((256 * A) + B)/4`) [Pipeline_multi-file/OBD2_pids.csv:9]().

```mermaid
graph TD
    A["OBD2_pids.csv"] -->|import_pid_dict| B["PreProcessor"]
    B -->|FormulaString| C["LambdaGenerator"]
    C -->|eval| D["ExecutableFormulaFunction"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
```
Sources: `Pipeline_multi-file/PreProcessor.py:58-84` [Pipeline_multi-file/PreProcessor.py:58-84](), `Pipeline_multi-file/OBD2_pids.csv:1-57` [Pipeline_multi-file/OBD2_pids.csv:1-56]()

---

## J1979 Class and Formula Evaluation
When OBD-II diagnostic responses are identified on the CAN bus, they are processed by the `J1979` class (`Pipeline_multi-file/J1979.py:5-26`). 

The `PreProcessor.generate_j1979_dictionary()` method groups response records by service/PID byte (`b2`) and instantiates `J1979` objects for each unique diagnostic parameter [Pipeline_multi-file/PreProcessor.py:86-92]().

Inside `J1979.process_response_data()` [Pipeline_multi-file/PreProcessor.py:12-25](), payload bytes are mapped to standard variables:
* `A` corresponds to `b3` [Pipeline_multi-file/J1979.py:13]()
* `B` corresponds to `b4` [Pipeline_multi-file/J1979.py:14]()
* `C` corresponds to `b5` [Pipeline_multi-file/J1979.py:15]()
* `D` corresponds to `b6` [Pipeline_multi-file/J1979.py:16]()

The pre-compiled formula from `pid_dict` is evaluated against these Series vectors. If an unhandled PID is encountered, a `ValueError` is raised prompting the expansion of `OBD2_pids.csv` [Pipeline_multi-file/J1979.py:22-25]().

```mermaid
graph TD
    A["J1979Dataframe"] -->|groupby b2| B["J1979.__init__"]
    B -->|process_response_data| C["MapBytesToVariables"]
    C -->|A=b3, B=b4, C=b5, D=b6| D["EvaluateFormula"]
    D -->|Series| E["DecodedJ1979Signal"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
```
Sources: `Pipeline_multi-file/J1979.py:5-26` [Pipeline_multi-file/J1979.py:5-25](), `Pipeline_multi-file/PreProcessor.py:86-92` [Pipeline_multi-file/PreProcessor.py:86-92]()

---

## Arb ID Dictionary Generation and Caching
The master orchestration of pre-processing occurs in `PreProcessor.generate_arb_id_dictionary()` [Pipeline_multi-file/PreProcessor.py:94-153](). This method controls whether to load serialized dictionaries from disk or re-parse raw log files.

### Caching Semantics
* If `force=True` or serialized pickle files do not exist, `PreProcessor.import_csv()` is executed [Pipeline_multi-file/PreProcessor.py:105-111]().
* If serialized files exist, `load()` deserializes `id_dictionary` and `j1979_dictionary` directly, bypassing raw log parsing [Pipeline_multi-file/PreProcessor.py:112-120]().

### Special Arbitration ID Handling
During iteration over unique arbitration IDs (`Series.unique(self.data['id'])`) [Pipeline_multi-file/PreProcessor.py:126]():
* `ID 2015` (`0x7DF`): OBD-II functional request broadcast ID. Ignored during standard signal extraction [Pipeline_multi-file/PreProcessor.py:128-130]().
* `ID 2024` (`0x7E8`): OBD-II ECU response ID (when `use_j1979` is enabled). Triggers `generate_j1979_dictionary()` [Pipeline_multi-file/PreProcessor.py:131-138]().
* Standard IDs (`arb_id > 0`): Validated for consistent DLC length before instantiating `ArbID` objects [Pipeline_multi-file/PreProcessor.py:139-152]().

```mermaid
graph TD
    A["generate_arb_id_dictionary"] --> B{Force or Missing Cache?}
    B -->|Yes| C["import_csv"]
    B -->|No| D["Load Pickled Dictionaries"]
    C --> E["Iterate Unique Arb IDs"]
    E --> F{ArbID Type?}
    F -->|2015 0x7DF| G["Ignore Request Broadcast"]
    F -->|2024 0x7E8| H["Generate J1979 Dictionary"]
    F -->|Standard ID| I["Validate DLC & Instantiate ArbID"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
```
Sources: `Pipeline_multi-file/PreProcessor.py:94-153` [Pipeline_multi-file/PreProcessor.py:94-153]()

---

# Page: Analysis Modules (Lexical, Semantic, Plotting)

# Analysis Modules (Lexical, Semantic, Plotting)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Pipeline_multi-file/ArbID.py](Pipeline_multi-file/ArbID.py)
- [Pipeline_multi-file/LexicalAnalysis.py](Pipeline_multi-file/LexicalAnalysis.py)
- [Pipeline_multi-file/PipelineTimer.py](Pipeline_multi-file/PipelineTimer.py)
- [Pipeline_multi-file/Plotter.py](Pipeline_multi-file/Plotter.py)
- [Pipeline_multi-file/SemanticAnalysis.py](Pipeline_multi-file/SemanticAnalysis.py)
- [Pipeline_multi-file/Signal.py](Pipeline_multi-file/Signal.py)

</details>



## Purpose and Scope
This section covers the multi-file analysis stages implemented in `Pipeline_multi-file/`. Specifically, it details lexical analysis (tokenization via Transition Aggregation N-Gram or TANG vectors, and token merging), semantic analysis (subset selection, correlation matrix generation, and agglomerative hierarchical clustering), plotting and figure export (`Plotter.py`), and pipeline instrumentation via `PipelineTimer.py`.

---

## Lexical Analysis and Tokenization
Lexical analysis converts raw bit-level transition metrics into discrete signal tokens representing potential bit fields (signals) within CAN payloads.

### Key Functions and Data Flow
- **`tokenize_dictionary`**: Iterates over arbitration IDs in the dictionary, skipping static IDs, and invokes composition generation and token merging `[Pipeline_multi-file/LexicalAnalysis.py:11-32]()`.
- **`get_composition_just_tang`**: Scans the TANG array (`ArbID.tang`) to identify contiguous regions of bit activity based on transition frequency and endianness rules `[Pipeline_multi-file/LexicalAnalysis.py:36-90]()`.
- **`merge_tokens_just_composition`**: Merges adjacent tokens if their boundary transition frequencies fall within `max_distance` `[Pipeline_multi-file/LexicalAnalysis.py:98-130]()`.
- **`generate_signals`**: Instantiates `Signal` objects for each token, calculating statistics such as the Shannon Index `[Pipeline_multi-file/Signal.py:23-32]()`.

```mermaid
graph TD
    A["ArbID Dictionary"] --> B["tokenize_dictionary"]
    B --> C["get_composition_just_tang"]
    C --> D["merge_tokens"]
    D --> E["generate_signals"]
    E --> F["Signal Objects & Time Series"]

    sub-sections:
    - "Pipeline_multi-file/LexicalAnalysis.py:11-32"
    - "Pipeline_multi-file/LexicalAnalysis.py:36-90"
    - "Pipeline_multi-file/LexicalAnalysis.py:98-130"
    - "Pipeline_multi-file/Signal.py:23-32"
```
Sources: `Pipeline_multi-file/LexicalAnalysis.py`, `Pipeline_multi-file/Signal.py`, `Pipeline_multi-file/ArbID.py`

---

## Semantic Analysis, Correlation, and Clustering
Semantic analysis determines relationships between extracted signals across different arbitration IDs using correlation matrices and hierarchical clustering.

### Key Functions
- **`subset_selection`**: Filters non-static signals by sorting on their `shannon_index` and selecting a top percentage (`subset_size`) `[Pipeline_multi-file/SemanticAnalysis.py:93-149]()`.
- **`generate_correlation_matrix`**: Re-indexes non-static signals to a shared time index and computes pairwise Pearson correlation coefficients `[Pipeline_multi-file/SemanticAnalysis.py:13-60]()`.
- **`signal_clustering`**: Converts correlation matrices into distance matrices, computes a hierarchical linkage matrix using `scipy.cluster.hierarchy.linkage`, and forms flat clusters using `fcluster` `[Pipeline_multi-file/SemanticAnalysis.py:62-90]()`.

```mermaid
graph TD
    A["Signal Dictionary"] --> B["subset_selection"]
    B --> C["generate_correlation_matrix"]
    C --> D["signal_clustering"]
    D --> E["Cluster Dictionary & Linkage Matrix Z"]

    sub-sections:
    - "Pipeline_multi-file/SemanticAnalysis.py:13-60"
    - "Pipeline_multi-file/SemanticAnalysis.py:62-90"
    - "Pipeline_multi-file/SemanticAnalysis.py:93-149"
```
Sources: `Pipeline_multi-file/SemanticAnalysis.py`

---

## Plotting and Instrumentation
The plotting and profiling modules generate visual artifacts for analysis and measure execution duration across pipeline stages.

### Plotter (`Plotter.py`)
- **`plot_signals_by_arb_id`**: Plots time series subplots for each signal alongside the bottom TANG vector with padding indicators `[Pipeline_multi-file/Plotter.py:21-102]()`.
- **`plot_signals_by_cluster`**: Groups signals by cluster ID and plots their synchronized time series together with optional J1979/OBD-II labels `[Pipeline_multi-file/Plotter.py:105-149]()`.

### Pipeline Timer (`PipelineTimer.py`)
- **`PipelineTimer`**: Tracks timing metrics for ingestion, pre-processing, tokenization, signal generation, subset selection, and plotting operations `[Pipeline_multi-file/PipelineTimer.py:5-149]()`.

```mermaid
graph TD
    A["Pipeline Data Models"] --> B["plot_signals_by_arb_id"]
    A --> C["plot_signals_by_cluster"]
    B --> D["figures/ directory (PNG/EPS)"]
    C --> E["clusters/ directory (PNG/EPS)"]
    F["PipelineTimer"] --> G["Execution Duration Metrics"]

    sub-sections:
    - "Pipeline_multi-file/Plotter.py:21-102"
    - "Pipeline_multi-file/Plotter.py:105-149"
    - "Pipeline_multi-file/PipelineTimer.py:5-150"
```
Sources: `Pipeline_multi-file/Plotter.py`, `Pipeline_multi-file/PipelineTimer.py`

---

# Page: Validation and Threshold Search

# Validation and Threshold Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Pipeline_multi-file/Validator.py](Pipeline_multi-file/Validator.py)
- [Pipeline_multi-file/maximize_sum_shannon.py](Pipeline_multi-file/maximize_sum_shannon.py)

</details>



## Purpose and Scope
This section covers the validation mechanisms, cross-validation parameter searches, and entropy-based optimization routines used in the multi-file CAN analysis pipeline (`Pipeline_multi-file/`). Specifically, it details how `Validator.py` applies $k$-fold cross-validation to discover optimal lexical tokenization thresholds (inversion and merge distances) and how `maximize_sum_shannon.py` evaluates information density using Shannon entropy over binary payload representations.

Sources: `[Pipeline_multi-file/Validator.py:1-105]()`, `[Pipeline_multi-file/maximize_sum_shannon.py:1-81]()`

---

## 1. K-Fold Cross-Validation Architecture (`Validator.py`)

The `Validator` class orchestrates $k$-fold cross-validation to search for optimal lexical tokenization thresholds across observed CAN payloads for each Arbitration ID (`ArbID`). 

### Key Classes and Methods
* `Validator.__init__()`: Initializes the validation run, accepting configuration flags such as `use_j1979` and the fold count `fold_n` (default: `5`) [Pipeline_multi-file/Validator.py:60-65]().
* `Validator.k_fold_lex_threshold_selection()`: Iterates over non-static, non-short `ArbID` objects, splits their boolean payload matrices using `KFold` from `scikit-learn`, generates training and testing TANG representations, and evaluates score grids [Pipeline_multi-file/Validator.py:78-105]().
* `Validator.set_lex_threshold_parameters()`: Extracts the optimal inversion and merge distance coordinates from `sample.avg_score_matrix` using `argmax()` and `unravel_index()` [Pipeline_multi-file/Validator.py:67-76]().

```mermaid
graph TD
    A["ValidatorInit"] --> B["k_fold_lex_threshold_selection"]
    B --> C["KFoldSplit"]
    C --> D["GenerateTrainTestTANG"]
    D --> E["EvaluateGridScores"]
    E --> F["set_lex_threshold_parameters"]
    F --> G["OptimalThresholdsSet"]

    subgraph "Code Entities"
    A["Validator.__init__"]
    B["Validator.k_fold_lex_threshold_selection"]
    C["sklearn.model_selection.KFold"]
    D["ArbID.generate_tang"]
    E["train_test_alignment_score"]
    F["Validator.set_lex_threshold_parameters"]
    end
```
Sources: `[Pipeline_multi-file/Validator.py:60-105]()`

---

## 2. Alignment Scoring and Border Consistency

To score how well tokenization boundaries generalize from training data to test data, the pipeline constructs alignment metrics based on token border matches.

### Alignment Functions
* `alignment_score(mismatch, bit_width)`: Computes a score between `0` (all mismatch) and `1` (all match) using the formula `1 - mismatch / (bit_width - 1)` [Pipeline_multi-file/Validator.py:12-15]().
* `borders(token, last_index)`: Determines structural boundary indices for a given token tuple [Pipeline_multi-file/Validator.py:18-27]().
* `train_test_alignment_score(tang_a, tang_b, max_inversion, max_merge)`: Compares training and testing TANGs by extracting composition tokens, determining border sets, computing the symmetric difference (mismatch set), and evaluating the final alignment score [Pipeline_multi-file/Validator.py:30-57]().

Sources: `[Pipeline_multi-file/Validator.py:12-57]()`

---

## 3. Shannon Entropy Optimization (`maximize_sum_shannon.py`)

The `maximize_sum_shannon.py` module provides helper utilities to evaluate information distribution and bit-level variability within signal fields using Shannon entropy.

### Key Functions
* `shannon_index(X: Series)`: Calculates the Shannon index $H = -\sum p_i \log_{10}(p_i)$ for a given pandas `Series` of integer values [Pipeline_multi-file/maximize_sum_shannon.py:6-15]().
* `make_binary_matrix(X: Series)`: Converts a pandas `Series` of integers into an $N \times 8$ binary boolean matrix using 64-bit unsigned integers (`uint64`) [Pipeline_multi-file/maximize_sum_shannon.py:18-30]().
* `binary_to_int(X: ndarray, tokens: list)`: Converts binary slicing windows back into integer pandas `Series` based on defined token boundaries [Pipeline_multi-file/maximize_sum_shannon.py:33-46]().

```mermaid
graph TD
    A["InputSeries"] --> B["make_binary_matrix"]
    B --> C["BinaryNDArray"]
    C --> D["binary_to_int"]
    D --> E["TokenizedSeriesDict"]
    E --> F["shannon_index"]
    F --> G["EntropySumOptimization"]

    subgraph "Code Entities"
    A["Series"]
    B["make_binary_matrix"]
    C["numpy.ndarray"]
    D["binary_to_int"]
    E["dict"]
    F["shannon_index"]
    G["sum_shannon"]
    end
```
Sources: `[Pipeline_multi-file/maximize_sum_shannon.py:1-46]()`

---

# Page: Outputs and Artifacts

# Outputs and Artifacts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Example_Pipeline_Output/Make_Model_Year/0/pickleArbIDs.txt](Example_Pipeline_Output/Make_Model_Year/0/pickleArbIDs.txt)

</details>



## Purpose and Scope

This page provides a high-level overview of the output artifacts generated by the CAN reverse-engineering pipelines (`Pipeline/` and `Pipeline_multi-file/`), including serialized state objects, numerical summaries, and visualization exports organized under `Example_Pipeline_Output/`. 

As a parent page, this document outlines the structure of the pipeline output tree and categorizes the generated artifacts. For granular specifications of data schemas, caching mechanics, and visual interpretation, consult the child pages:
- For serialized data structures, see [Serialized State (Pickles and CSVs)](#4.1).
- For visualization layouts and clustering graphics, see [Figures, Clusters, and Dendrograms](#4.2).

Sources: `[Example_Pipeline_Output/Make_Model_Year/0/pickleArbIDs.txt:1-1]()`

---

## Pipeline Output Directory Structure

The pipelines structure their output artifacts hierarchically by vehicle metadata (make, model, year) and sample index, separating raw serialized states from human-readable figures and analytical matrices. Large binary payloads (such as comprehensive arbitration ID pickle dumps exceeding 10MB) are managed via local caching conventions or stubbed out as documented in `[Example_Pipeline_Output/Make_Model_Year/0/pickleArbIDs.txt:1-1]()`.

```mermaid
graph TD
    Root["Example_Pipeline_Output"] --> MMY["Make_Model_Year"]
    MMY --> Sample["0/"]
    Sample --> Pickles["pickleArbIDs.txt & .p Files"]
    Sample --> CSVs["CSVs & Correlation Matrices"]
    Sample --> Figs["Per-Arb-ID Figures & Dendrograms"]

    sub-class1["Plotter / PipelineTimer"] -.-> Figs
    sub-class2["DataFrame / Pickle Serialization"] -.-> Pickles
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Diagram 1: Natural Language to Code Space mapping for the output artifact generation flow.*

Sources: `[Example_Pipeline_Output/Make_Model_Year/0/pickleArbIDs.txt:1-1]()`

---

## 4.1 Serialized State (Pickles and CSVs)

The pipeline preserves intermediate analytical states to accelerate iterative analysis and debugging. This includes Python `pickle` files (`.p`) capturing complex object graphs (such as extracted arbitration ID models, signal collections, and linkage matrices) alongside tabular CSV exports containing correlation scores, cluster assignments, and J1979 OBD-II label mappings.

For details on individual pickle schemas, data frame structures, and caching semantics, see [Serialized State (Pickles and CSVs)](#4.1).

```mermaid
graph LR
    PipelineRun["Pipeline Execution"] --> Serialize["Pickle Serialization"]
    Serialize --> PickleFiles["pickleArbIDs.txt / .p"]
    PipelineRun --> Export["Tabular Export"]
    Export --> CSVFiles["OBD2_pids.csv & Matrices"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Diagram 2: Serialization and tabular export pathways.*

Sources: `[Example_Pipeline_Output/Make_Model_Year/0/pickleArbIDs.txt:1-1]()`

---

## 4.2 Figures, Clusters, and Dendrograms

To assist human analysts in validating reverse-engineered signals, the plotting components generate comprehensive visual artifacts. These include time-series traces grouped by arbitration ID, agglomerative clustering dendrograms reflecting bit-level distance metrics, and correlation heatmaps.

For a detailed walkthrough on how to interpret these visual diagnostic plots, see [Figures, Clusters, and Dendrograms](#4.2).

Sources: `[Example_Pipeline_Output/Make_Model_Year/0/pickleArbIDs.txt:1-1]()`

---

# Page: Serialized State (Pickles and CSVs)

# Serialized State (Pickles and CSVs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Example_Pipeline_Output/Make_Model_Year/0/pickleClusters.p](Example_Pipeline_Output/Make_Model_Year/0/pickleClusters.p)
- [Example_Pipeline_Output/Make_Model_Year/0/pickleLinkage.p](Example_Pipeline_Output/Make_Model_Year/0/pickleLinkage.p)
- [Example_Pipeline_Output/Make_Model_Year/0/pickleSubset.p](Example_Pipeline_Output/Make_Model_Year/0/pickleSubset.p)
- [Example_Pipeline_Output/Make_Model_Year/0/pickleSummaryStats.p](Example_Pipeline_Output/Make_Model_Year/0/pickleSummaryStats.p)
- [Example_Pipeline_Output/Make_Model_Year/0/subset_correlation_matrix.csv](Example_Pipeline_Output/Make_Model_Year/0/subset_correlation_matrix.csv)

</details>



## Purpose and Scope
This page provides a comprehensive catalog and technical reference for the serialized artifacts produced during the execution of the CAN reverse-engineering pipeline. These artifacts—persisted as Python `pickle` binary dumps (`.p`) and tabular CSV files (`.csv`)—capture intermediate and final analytical states, including arbitration ID metadata, extracted signal tokens, clustering structures, agglomerative linkage matrices, and statistical summaries. Understanding these structures enables downstream evaluation, visualization, and offline inspection without re-running computationally expensive lexical and semantic analysis stages.

Sources: `Example_Pipeline_Output/Make_Model_Year/0/pickleSummaryStats.p`, `Example_Pipeline_Output/Make_Model_Year/0/pickleClusters.p`, `Example_Pipeline_Output/Make_Model_Year/0/pickleLinkage.p`, `Example_Pipeline_Output/Make_Model_Year/0/pickleSubset.p`, `Example_Pipeline_Output/Make_Model_Year/0/subset_correlation_matrix.csv`

---

## Catalog of Pickle Artifacts

The pipeline serializes complex runtime data structures using Python's `pickle` module alongside `numpy` array serialization routines. The primary pickle files stored within output sample directories include:

### 1. `pickleSummaryStats.p`
* **Description**: Serializes an instance of the `SampleStats` class (`[Example_Pipeline_Output/Make_Model_Year/0/pickleSummaryStats.p:1-2]()`). This object aggregates dataset-wide metrics and configuration summaries.
* **Key Attributes**:
  * `total_payloads`: Integer count of processed CAN frames.
  * `total_arb_id`: Total unique arbitration IDs discovered.
  * `total_static_arb_id` & `total_short_arb_id`: Breakdown of frame behavioral classifications.
  * `list_of_shannon_index` & `dict_of_shannon_index`: Entropy calculations tracking information density across signals and clusters.
  * `total_clusters`, `avg_cluster_size`, `total_singleton_clusters`: Clustering topology metrics.

### 2. `pickleClusters.p`
* **Description**: Contains NumPy-backed array structures representing the mapping of extracted signals to computed semantic clusters (`[Example_Pipeline_Output/Make_Model_Year/0/pickleClusters.p:1-7]`).
* **Data Organization**: Stores integer-encoded cluster identifiers mapped against signal tuples `(arb_id, start_bit, end_bit)`, facilitating fast O(1) membership lookups during plotting and instrumentation phases.

### 3. `pickleLinkage.p`
* **Description**: Serializes the hierarchical agglomerative clustering linkage matrix computed during semantic analysis (`[Example_Pipeline_Output/Make_Model_Year/0/pickleLinkage.p:1-9]`).
* **Format**: Structured as a standard SciPy hierarchical linkage `ndarray` of shape `(N-1, 4)` containing merge operations, distances, and cluster sizes using float64 precision (`[Example_Pipeline_Output/Make_Model_Year/0/pickleLinkage.p:5-8]`).

### 4. `pickleSubset.p`
* **Description**: Preserves the selected subset of signals evaluated during correlation filtering (`[Example_Pipeline_Output/Make_Model_Year/0/pickleSubset.p:1-7]`). It mirrors the internal filtering state used to generate reduced correlation matrices.

```mermaid
graph TD
    PipelineRun[Python Pipeline Execution] --> SS[SampleStats Instance]
    PipelineRun --> CL[Clusters Mapping Array]
    PipelineRun --> LK[Linkage Matrix ndarray]
    PipelineRun --> SB[Subset State Buffer]
    
    SS --> |"serialized as"| P1["pickleSummaryStats.p"]
    CL --> |"serialized as"| P2["pickleClusters.p"]
    LK --> |"serialized as"| P3["pickleLinkage.p"]
    SB --> |"serialized as"| P4["pickleSubset.p"]
```
Sources: `Example_Pipeline_Output/Make_Model_Year/0/pickleSummaryStats.p`, `Example_Pipeline_Output/Make_Model_Year/0/pickleClusters.p`, `Example_Pipeline_Output/Make_Model_Year/0/pickleLinkage.p`, `Example_Pipeline_Output/Make_Model_Year/0/pickleSubset.p`

---

## Catalog of CSV Artifacts

In addition to binary pickles, the pipeline exports human-readable tabular summaries for external tooling and spreadsheet inspection.

### `subset_correlation_matrix.csv`
* **Description**: Represents the pairwise correlation coefficients between distinct signal token intervals.
* **Structure**: 
  * **Headers**: Formatted as string tuples representing `(ArbitrationID, StartBit, EndBit)` (e.g., `"(249, 0, 15)"`, `"(409, 2, 47)"`) (`[Example_Pipeline_Output/Make_Model_Year/0/subset_correlation_matrix.csv:1-1]()`).
  * **Rows**: Symmetrical matrix containing floating-point Pearson correlation coefficients ranging from `-1.0` to `1.0` (`[Example_Pipeline_Output/Make_Model_Year/0/subset_correlation_matrix.csv:2-5]()`).

| Feature Tuple | `(249, 0, 15)` | `(249, 16, 39)` | `(249, 40, 55)` | Data Type |
| :--- | :--- | :--- | :--- | :--- |
| `(249, 0, 15)` | `1.0` | `0.115` | `0.032` | `float64` |
| `(249, 16, 39)` | `0.115` | `1.0` | `-0.125` | `float64` |
| `(249, 40, 55)` | `0.032` | `-0.125` | `1.0` | `float64` |

Sources: `Example_Pipeline_Output/Make_Model_Year/0/subset_correlation_matrix.csv`

---

## Caching Semantics and Data Flow

The caching architecture is designed to bypass expensive log-parsing, bit-distance tokenization, and multi-variate correlation calculations across recurring pipeline invocations.

```mermaid
graph TD
    RawLog[Raw CAN Log File] --> Parser[Log Parser Engine]
    Parser --> CacheCheck{Pickles Exist?}
    
    CacheCheck -- Yes --> LoadPickles[Load pickleSummaryStats.p & pickleClusters.p]
    CacheCheck -- No --> Compute[Compute Tokens & Linkages]
    
    Compute --> SavePickles[Dump State to pickle*.p & CSV]
    LoadPickles --> Downstream[Plotting and Analysis Modules]
    SavePickles --> Downstream
```
Sources: `Example_Pipeline_Output/Make_Model_Year/0/pickleSummaryStats.p`, `Example_Pipeline_Output/Make_Model_Year/0/pickleClusters.p`, `Example_Pipeline_Output/Make_Model_Year/0/pickleLinkage.p`, `Example_Pipeline_Output/Make_Model_Year/0/subset_correlation_matrix.csv`

---

# Page: Figures, Clusters, and Dendrograms

# Figures, Clusters, and Dendrograms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Example_Pipeline_Output/Make_Model_Year/0/clusters/cluster_10.png](Example_Pipeline_Output/Make_Model_Year/0/clusters/cluster_10.png)
- [Example_Pipeline_Output/Make_Model_Year/0/dendrogram_0.png](Example_Pipeline_Output/Make_Model_Year/0/dendrogram_0.png)
- [Example_Pipeline_Output/Make_Model_Year/0/figures/0x110.png](Example_Pipeline_Output/Make_Model_Year/0/figures/0x110.png)

</details>



## Purpose and Scope
This section details how to interpret the graphical artifacts generated by the reverse-engineering pipeline and stored within `Example_Pipeline_Output/` [Example_Pipeline_Output/Make_Model_Year/0/figures/0x110.png:1-1956](). The visualization suite produces three primary categories of plots per vehicle profile: per-arbitration ID time-series figures, semantic cluster plots, and hierarchical clustering dendrograms. These visual representations allow developers and analysts to validate signal extraction, inspect bit-level token distances, and verify cluster boundaries.

Sources:
- `Example_Pipeline_Output/Make_Model_Year/0/figures/0x110.png` [Example_Pipeline_Output/Make_Model_Year/0/figures/0x110.png:1-1956]()
- `Example_Pipeline_Output/Make_Model_Year/0/clusters/cluster_10.png` [Example_Pipeline_Output/Make_Model_Year/0/clusters/cluster_10.png:1-36]()
- `Example_Pipeline_Output/Make_Model_Year/0/dendrogram_0.png` [Example_Pipeline_Output/Make_Model_Year/0/dendrogram_0.png:1-38]()

---

## Per-Arbitration ID Figures (`figures/*.png`)

Per-arbitration ID plots (e.g., `figures/0x110.png`) depict the parsed time-series activity and extracted signal values for a specific CAN arbitration identifier [Example_Pipeline_Output/Make_Model_Year/0/figures/0x110.png:1-1956](). 

### Key Characteristics
- **X-Axis:** Represents message timestamps or sequential frame indices within the parsed log file.
- **Y-Axis:** Represents normalized or raw numeric values extracted from specific byte ranges (signals) within the CAN data payload (DLC 0–8).
- **Usage:** Analysts use these figures to confirm whether a candidate signal exhibits periodic pulsing, correlates with physical events (such as vehicle speed or engine RPM), or remains static.

```mermaid
graph TD
    sub-click["Per-Arb-ID Plot Generation"]
    A["RawCANLogs"] --> B["DataIngestionAndPreProcessing"]
    B --> C["LexicalAnalysisAndSignalExtraction"]
    C --> D["PlotterFigureGeneration"]
    D --> E["ExamplePipelineOutputFigures0x110png"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources:
- `Example_Pipeline_Output/Make_Model_Year/0/figures/0x110.png` [Example_Pipeline_Output/Make_Model_Year/0/figures/0x110.png:1-1956]()

---

## Cluster Plots (`clusters/*.png`)

Cluster plots (e.g., `clusters/cluster_10.png`) visualize the grouping outcomes produced by the semantic analysis and greedy clustering or label propagation stages [Example_Pipeline_Output/Make_Model_Year/0/clusters/cluster_10.png:1-36]().

### Key Characteristics
- **Groupings:** Each cluster plot displays signals or arbitration IDs that share high correlation coefficients or token distance similarities.
- **Visual Layout:** Multi-dimensional projections or correlation heatmaps are rendered using `matplotlib` to highlight intra-cluster cohesion and inter-cluster separation.
- **Usage:** Validates whether functionally related signals (e.g., wheel speeds or door sensors) successfully aggregate into the same cluster index.

```mermaid
graph TD
    sub-cluster["Cluster Visualization Flow"]
    F["CorrelationMatrices"] --> G["SemanticAnalysisAndClustering"]
    G --> H["GreedyClusteringAndLabelPropagation"]
    H --> I["ClusterPlotterModule"]
    I --> J["ExamplePipelineOutputClustersCluster10png"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources:
- `Example_Pipeline_Output/Make_Model_Year/0/clusters/cluster_10.png` [Example_Pipeline_Output/Make_Model_Year/0/clusters/cluster_10.png:1-36]()

---

## Dendrograms (`dendrogram_*.png`)

Dendrogram artifacts (e.g., `dendrogram_0.png`) illustrate the hierarchical tree structure resulting from agglomerative clustering applied to bit-distance tokens or signal feature vectors [Example_Pipeline_Output/Make_Model_Year/0/dendrogram_0.png:1-38]().

### Key Characteristics
- **Tree Structure:** Branch lengths reflect the distance or dissimilarity metric between merged clusters or individual signals.
- **Cutoff Thresholds:** Horizontal dashed lines or color transitions indicate where the tree was severed to form distinct operational clusters.
- **Usage:** Evaluates the hierarchical relationships between unknown CAN signals and helps tune distance metrics for multi-file validation searches.

```mermaid
graph TD
    sub-dendro["Dendrogram Generation Flow"]
    K["TokenDistanceFeatureVectors"] --> L["AgglomerativeClusteringEngine"]
    L --> M["LinkageMatrixCalculation"]
    M --> N["ScipyDendrogramRenderer"]
    N --> O["ExamplePipelineOutputDendrogram0png"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources:
- `Example_Pipeline_Output/Make_Model_Year/0/dendrogram_0.png` [Example_Pipeline_Output/Make_Model_Year/0/dendrogram_0.png:1-38]()

---

## Artifact Generation Pipeline Mapping

The mapping between natural language visualization concepts and internal codebase entities responsible for generating these figures is structured as follows:

```mermaid
graph TD
    sub-mapping["Natural Language to Code Entity Mapping"]
    NL_FIG["Per-Arb-ID Figures"] --> CODE_FIG["plotter.py:plot_arb_id()"]
    NL_CLUST["Cluster Plots"] --> CODE_CLUST["semantic.py:generate_cluster_plots()"]
    NL_DEND["Dendrograms"] --> CODE_DEND["clustering.py:render_dendrogram()"]
    CODE_FIG --> OUT["Example_Pipeline_Output/"]
    CODE_CLUST --> OUT
    CODE_DEND --> OUT

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources:
- `Example_Pipeline_Output/Make_Model_Year/0/figures/0x110.png` [Example_Pipeline_Output/Make_Model_Year/0/figures/0x110.png:1-1956]()
- `Example_Pipeline_Output/Make_Model_Year/0/clusters/cluster_10.png` [Example_Pipeline_Output/Make_Model_Year/0/clusters/cluster_10.png:1-36]()
- `Example_Pipeline_Output/Make_Model_Year/0/dendrogram_0.png` [Example_Pipeline_Output/Make_Model_Year/0/dendrogram_0.png:1-38]()

---

# Page: R Empirical Dynamic Modeling Suite

# R Empirical Dynamic Modeling Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



The R Empirical Dynamic Modeling Suite provides an independent R-based analysis framework leveraging the `rEDM` package [README.md:30]() to perform Empirical Dynamic Modeling (EDM) and Convergent Cross Mapping (CCM) on vehicle time series data. While the primary pipeline relies on Python for lexical and semantic feature extraction from CAN logs, this R suite investigates non-linear causal relationships among engine RPM, brake pressure, and vehicle speed time series under different driving conditions [README.md:29-34]().

For detailed technical breakdowns, see the child pages:
- **CCM and Cross-Map Scripts** ([CCM and Cross-Map Scripts](#5.1)) — Covers `CCM_speed_brake_rpm.R`, `run_all_xmap.R`, `speed_xmap_rpm.R`, plotting scripts, and serialized state files.
- **R Data Sets and Command Lists** ([R Data Sets and Command Lists](#5.2)) — Covers CSV inputs for brake, RPM, and speed, the `city/` and `home/` driving subsets, and `commands_list*.txt` execution recipes.

```mermaid
graph TD
    A["RScriptsFolder"] --> B["DataSubsets"]
    A --> C["CrossMappingScripts"]
    A --> D["ExecutionRecipes"]
    
    B --> B1["CityDataCSV"]
    B --> B2["HomeDataCSV"]
    
    C --> C1["CCMSpeedBrakeRpm"]
    C --> C2["SpeedXMapRpm"]
    C --> C3["RunAllXMap"]
    
    D --> D1["CommandsListTxt"]
    
    C1 --> E["EDMAnalysisOutputs"]
    C2 --> E
    C3 --> E
    E --> E1["RdaStateFiles"]
    E --> E2["PdfGraphicalOutputs"]

    style A fill:none,stroke:none
    style B fill:none,stroke:none
    style C fill:none,stroke:none
    style D fill:none,stroke:none
    style E fill:none,stroke:none
```
*Sources: [README.md:29-34]()*

## Overview of R-Based Causal Analysis

The suite processes pre-extracted time series data representing core vehicle dynamics—specifically engine revolutions per minute (RPM), vehicle speed, and brake pressure [README.md:32](). By applying state-space reconstruction methods provided by the `rEDM` library, analysts can identify causal links between variables that traditional linear correlation matrices might miss. 

The analysis directory contains structured subsets representing distinct driving profiles (such as urban commuting via `city/` and residential routing via `home/`) [README.md:32](). Execution recipes are provided via sequential command lists (`commands_list*.txt`), allowing users to reproduce the state reconstructions, cross-mapping analyses, and PDF graphical reports [README.md:30-34]().

*Sources: [README.md:29-34]()*

---

# Page: CCM and Cross-Map Scripts

# CCM and Cross-Map Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope
This section covers the Empirical Dynamic Modeling (EDM) and Convergent Cross Mapping (CCM) suite implemented in R, focusing on scripts such as `CCM_speed_brake_rpm.R`, `run_all_xmap.R`, `speed_xmap_rpm.R`, associated causal plotting routines, and serialized `.Rda` state files [README.md:29-34](). These scripts analyze dynamic relationships—specifically between engine RPM, brake pressure, and vehicle speed time series—using state-space reconstruction techniques provided by the `rEDM` package [README.md:30-32]().

Sources: `README.md:29-34`

---

## R Empirical Dynamic Modeling Suite Overview
The R script suite operates independently of the Python processing pipelines, leveraging time-series data collected during various driving conditions (such as subsets categorized under `city/` and `home/` directories) [README.md:29-34](). The core objective is to detect causal links between vehicular signals using non-linear state space reconstruction rather than traditional linear correlation [README.md:29-34]().

```mermaid
graph TD
    A["CityAndHomeCSVs"] -->|LoadTimeSeries| B["CCMSpeedBrakeRpmScript"]
    B -->|ExecuteCrossMapping| C["RunAllXmapScript"]
    C -->|ComputeEmbedding| D["SpeedXmapRpmScript"]
    D -->|GenerateVisualizations| E["PlotCausalOntoRoutines"]
    E -->|PersistState| F["RdaStateFiles"]

    classDef default fill:none,stroke:none;
```
*Figure 1: Natural Language Space to Code Entity Space mapping for the EDM R analysis suite.*

Sources: `README.md:29-34`

---

## Core Script Modules and Responsibilities
The R analysis environment relies on several interdependent scripts and command lists to execute embedding, simplex forecasting, and cross-mapping analysis [README.md:29-34]().

### Script Architecture
* **`CCM_speed_brake_rpm.R`**: Performs pairwise convergent cross-mapping between vehicle speed, brake pressure, and engine RPM time series to determine directional causality [README.md:29-34]().
* **`run_all_xmap.R`**: Orchestrates batch execution of cross-mapping routines across multiple driving logs and parameter configurations [README.md:29-34]().
* **`speed_xmap_rpm.R`**: Focuses specifically on the cross-mapping dynamics between vehicle speed and engine RPM, evaluating shadow manifold reconstructions [README.md:29-34]().
* **`plot_causal_onto_*`**: Generates graphical PDF outputs illustrating causal relationships, library lengths, and skill metrics ($rho$) [README.md:34]().

```mermaid
graph TD
    Sub1["city_and_home_subsets"] --> Sub2["commands_list_txt"]
    Sub2 --> Sub3["CCM_speed_brake_rpm_R"]
    Sub3 --> Sub4["run_all_xmap_R"]
    Sub4 --> Sub5["speed_xmap_rpm_R"]
    Sub5 --> Sub6["plot_causal_onto_outputs"]

    classDef default fill:none,stroke:none;
```
*Figure 2: Execution workflow linking command lists to specific R analysis scripts and output generation.*

Sources: `README.md:29-34`

---

## State Files and Artifacts (`.Rda`)
During execution, the R scripts serialize intermediate and final workspace environments into `.Rda` state files [README.md:34](). These files preserve reconstructed state-space manifolds, embedding dimensions ($E$), time lags ($\tau$), and cross-mapping correlation scores without requiring full re-computation of the `rEDM` algorithms [README.md:30-34]().

* **Artifact Persistence**: Stores computed simplex projection models and cross-mapping convergence curves [README.md:34]().
* **Graphical Outputs**: Generates `.pdf` visualizations displaying the convergence of cross-mapping skill as a function of library length [README.md:34]().

Sources: `README.md:29-34`

---

# Page: R Data Sets and Command Lists

# R Data Sets and Command Lists

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This section details the empirical data sets, directory organization, and execution recipes utilized by the R Empirical Dynamic Modeling (EDM) suite within the `CAN_Reverse_Engineering` repository. Specifically, it covers the time-series CSV inputs representing vehicle brake pressure, engine RPM, and vehicle speed, the partitioned environment subsets (`city/` and `home/`), and the batch execution instructions defined in `commands_list*.txt`. These scripts rely on the `rEDM` package to perform state-space reconstruction and causal analysis on CAN bus metrics [README.md:29-34]().

Sources: `README.md:29-34`

---

## Data Sets and Directory Layout

The R suite processes time-series data captured from vehicle operations under distinct driving environments. The repository organizes these empirical inputs into specific subdirectories (`city/` and `home/`), each containing comma-separated value (`.csv`) files alongside environment-specific execution recipes [README.md:32]().

### Data Input Structure

| Data Series / File Class | Target Metric | Description | Source Path / Context |
| :--- | :--- | :--- | :--- |
| `brake` | Brake Pressure / Activation | Time-series measurements of braking state or pressure. | `city/`, `home/` CSV inputs [README.md:32]() |
| `rpm` | Engine Revolutions Per Minute | Time-series measurements of engine rotation speed. | `city/`, `home/` CSV inputs [README.md:32]() |
| `speed` | Vehicle Ground Speed | Time-series measurements of vehicle forward velocity. | `city/`, `home/` CSV inputs [README.md:32]() |
| `commands_list*.txt` | Execution Recipe | Sequential R commands for data loading, EDM, and plotting. | Root R Scripts folder [README.md:30-32]() |
| `.Rda` | Serialized R State | Saved R workspace environments containing computed cross-map states. | R Scripts output [README.md:34]() |

Sources: `README.md:29-34`

---

## Execution Recipes (`commands_list*.txt`)

The `commands_list.txt` and environment-specific `commands_list_####.txt` files provide step-by-step recipes designed to be executed directly within an R environment utilizing the `rEDM` package [README.md:30-32](). 

### Typical Command Sequence Operations
1. **Environment Initialization**: Loading the `rEDM` library and setting working directories.
2. **Data Ingestion**: Reading individual CSV files (`brake`, `rpm`, `speed`) into data frames using base R or `read.csv()`.
3. **Embedding Dimension Selection**: Performing simplex projections (`simplex()`) to determine optimal embedding dimensions ($E$) for each time series.
4. **Convergent Cross-Mapping (CCM)**: Executing `block_lnlp()` or `ccm()` to evaluate causal relationships between variables (e.g., speed forcing RPM or vice versa).
5. **State Serialization**: Saving computed workspaces to `.Rda` files and exporting visualizations to `.pdf` format [README.md:34]().

Sources: `README.md:29-34`

---

## Data-to-Artifact Mapping (Natural Language to Code Space Bridge)

The following diagram maps high-level driving data subsets and natural language concepts to specific file paths, variables, and R workspace artifacts used in the EDM suite.

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        CityDriving["City Driving Conditions"]
        HomeCommute["Home Commute Conditions"]
        CausalMetrics["Brake, RPM, & Speed Metrics"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        CityDir["city/ Directory"]
        HomeDir["home/ Directory"]
        CityCSV["city/commands_list_####.txt"]
        HomeCSV["home/commands_list_####.txt"]
        DataCSV["input_timeseries.csv"]
        RdaArtifact[".Rda Workspace State"]
        PdfOutput[".pdf Graphical Output"]
    end

    CityDriving --> CityDir
    HomeCommute --> HomeDir
    CityDir --> CityCSV
    HomeDir --> HomeCSV
    CausalMetrics --> DataCSV
    CityCSV --> RdaArtifact
    HomeCSV --> RdaArtifact
    DataCSV --> RdaArtifact
    RdaArtifact --> PdfOutput
```

Sources: `README.md:29-34`

---

## Execution Flow for R Command Lists

The sequence below illustrates how an operator loads the provided data sets using the batch instructions found in `commands_list*.txt` to drive the `rEDM` functions.

```mermaid
sequenceDiagram
    autonumber
    participant User as "Operator"
    participant REnv as "R_Environment"
    participant CmdList as "commands_list_####.txt"
    participant DataSets as "city/ and home/ CSVs"
    participant EDM as "rEDM_Package"
    participant Output as ".Rda and .pdf Artifacts"

    User->>REnv: "Initialize R session"
    User->>CmdList: "Execute recipe commands"
    CmdList->>DataSets: "Read brake, rpm, speed CSVs"
    DataSets-->>REnv: "Load Data Frames"
    REnv->>EDM: "Call simplex() & block_lnlp()"
    EDM-->>REnv: "Compute manifold reconstructions"
    REnv->>Output: "Save workspace (.Rda) & plots (.pdf)"
```

Sources: `README.md:29-34`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [Pipeline/Plotter.py](Pipeline/Plotter.py)
- [Pipeline_multi-file/OBD2_pids.csv](Pipeline_multi-file/OBD2_pids.csv)
- [README.md](README.md)

</details>



### Purpose and Scope
This page defines key terms from the Controller Area Network (CAN) and OBD-II domains, as well as specialized abstractions, classes, and pipeline components implemented across the Python (`Pipeline/`, `Pipeline_multi-file/`) and R (`R/`) research codebase. It establishes explicit links between natural language protocol concepts and their programmatic representations.

Sources: [`README.md:1-51`]()

---

## 1. Domain and Protocol Terminology

### Arbitration ID (ArbID)
The unique identifier broadcast in the header of a CAN frame (11-bit standard or 29-bit extended) that determines message priority on the bus and identifies the data source or parameter group. In the codebase, this is encapsulated by the `ArbID` class (`README.md:58`).

### Data Length Code (DLC)
A 4-bit field in the CAN frame specifying the number of data bytes present in the payload (ranging from 0 to 8 bytes in classic CAN).

### SAE J1979 / OBD-II PIDs
Standardized diagnostic parameters (Parameter IDs) defined by SAE J1979 for querying vehicle health, sensor values, and engine states. The codebase detects and decodes these using `J1979.py` and formula maps stored in `OBD2_pids.csv` (`README.md:58`, [`Pipeline_multi-file/OBD2_pids.csv:1-57`]()).

Sources: [`README.md:51-60`](), [`Pipeline_multi-file/OBD2_pids.csv:1-57`]()

---

## 2. Codebase-Specific Abstractions and Artifacts

### Transition Aggregation N-Gram (TANG)
A profile computed across an arbitration ID's payload bytes that measures bit-level entropy and transition frequencies. It identifies static bits, padding, and dynamic signal boundaries within raw CAN payloads [Pipeline/Plotter.py:67-78]().

### Signal
An individual extracted time series representing a dynamic variable (e.g., vehicle speed, engine RPM, pedal position) derived from specific bit positions or byte ranges within a single `ArbID` time stream [README.md:59]().

### FileBoi
An automation helper component in the multi-file pipeline responsible for walking directory structures organized by vehicle make, model, and year, and discovering raw `.log` data samples [README.md:73-74]().

### PipelineTimer
An instrumentation utility class used throughout the single and multi-file pipelines to profile execution duration for ingestion, lexical analysis, clustering, and plot rendering [Pipeline/Plotter.py:6]().

Sources: [`README.md:58-74`](), [`Pipeline/Plotter.py:1-78`]()

---

## 3. Protocol-to-Code Mapping Diagrams

The following diagrams bridge natural language protocol concepts to their concrete code entities across the system architecture.

Title: "Protocol Domain to Python Class Entity Mapping"
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        CAN_ID["Arbitration ID"]
        DiagnosticPID["OBD-II / SAE J1979 PID"]
        PayloadSignal["Extracted Signal Time Series"]
        BitEntropy["Payload Bit Entropy"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        ArbIDClass["ArbID.py:ArbID"]
        J1979Module["J1979.py:J1979"]
        SignalClass["Signal.py:Signal"]
        TANGMatrix["ArbID.tang (NumPy ndarray)"]
    end

    CAN_ID --> ArbIDClass
    DiagnosticPID --> J1979Module
    PayloadSignal --> SignalClass
    BitEntropy --> TANGMatrix
```
Sources: [`README.md:55-65`]()

Title: "Analytical Abstraction to Pipeline Module Mapping"
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Analytical Concept Space"]
        LogParsing["Log Ingestion & Parsing"]
        Tokenization["Bit Distance Tokenization"]
        Clustering["Hierarchical Signal Clustering"]
        Visualization["Figure Rendering"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        PreProcessor["PreProcessor.py"]
        LexicalAnalysis["LexicalAnalysis.py"]
        SemanticAnalysis["SemanticAnalysis.py"]
        Plotter["Plotter.py"]
    end

    LogParsing --> PreProcessor
    Tokenization --> LexicalAnalysis
    Clustering --> SemanticAnalysis
    Visualization --> Plotter
```
Sources: [`README.md:55-70`]()