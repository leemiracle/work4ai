<!-- source: DeepWiki mcp.deepwiki.com · repo brent-stone/CAN_Reverse_Engineering · page 6 Glossary · fetched 2026-11-16 -->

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