<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/era · page 4 ERA Applications in Science · fetched 2026-11-24 -->

# ERA Applications in Science

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The ERA (Empirical Research Assistant) system is designed to accelerate scientific discovery by automating the iterative process of code generation, execution, and evaluation [README.md:13-16](). The `era_applications/` directory serves as a repository of real-world impact, containing documentation and references for eight published or submitted research papers where ERA was applied to complex scientific problems [README.md:76-80]().

These applications demonstrate ERA's ability to move beyond toy benchmarks and produce expert-level empirical software across diverse domains including public health, physics, climate science, and economics.

## Application Domains

The scientific applications of ERA are categorized into three primary domains based on the underlying research goals and methodologies.

### Life Sciences and Health Applications
This category focuses on biological systems and public health infrastructure. ERA has been utilized to improve the accuracy of epidemiological forecasting and to solve complex data integration problems in genomics. Key applications include:
*   **Epidemiology Forecasting:** Real-time weekly hospitalization forecasts for flu, COVID-19, and RSV at the US state level, contributing to the CDC FluSight challenges.
*   **Neuroscience:** Discovering mechanistic models of neural activity within the `simZFish` zebrafish simulator.
*   **Single-Cell Batch Integration:** Achieving superhuman performance in scRNA-seq batch correction, evaluated against Human Cell Atlas metrics.

For technical details and paper references, see [Life Sciences and Health Applications](#4.1).

### Physical Sciences and Engineering Applications
ERA has been applied to fundamental physics problems and engineering optimizations where physics-guided constraints are critical. Key applications include:
*   **Theoretical Physics:** Solving open singularity problems in cosmic strings power spectra using a combination of ERA and Gemini Deepthink.
*   **Climate/CO2 Monitoring:** Developing physics-guided neural networks for high-frequency CO2 monitoring using GOES-East satellite data.
*   **Solar Energy:** Optimizing 3D photovoltaic topographies in collaboration with Google Antigravity.
*   **Hydrology:** Runoff forecasting for California snow-fed river basins to improve water management.

For technical details and paper references, see [Physical Sciences and Engineering Applications](#4.2).

### Economics and Mathematics Applications
These applications leverage ERA's ability to process vast amounts of public data and generate formal logical structures. Key applications include:
*   **Macroeconomics:** Monthly retail sales forecasting utilizing public US economic indicators and Google Trends data.
*   **Combinatorics:** Constructing proofs for Knuth's even-cycle problem, where ERA generates conceptual ideas that are subsequently verified by LLMs.

For technical details and paper references, see [Economics and Mathematics Applications](#4.3).

## System Integration Diagram

The following diagram illustrates how the core ERA components, such as the `FUTS` algorithm and `Sandbox` execution environment, interface with domain-specific scientific problems.

**ERA Scientific Workflow Integration**
```mermaid
graph TD
    subgraph "Natural Language & Domain Space"
        [Scientific_Hypothesis] --> [Problem_Definition]
        [Expert_Knowledge] --> [Problem_Definition]
    end

    subgraph "ERA Core (Code Entity Space)"
        direction TB
        [Problem_Definition] --> [futs.py_search]
        [futs.py_search] --> [llm.py_generate_fn]
        [llm.py_generate_fn] --> [Candidate_Code]
        [Candidate_Code] --> [sandbox.py_execute_fn]
        [sandbox.py_execute_fn] --> [Scientific_Metrics]
        [Scientific_Metrics] -- "Backpropagate Score" --> [futs.py_search]
    end

    subgraph "Scientific Applications (era_applications/)"
        [futs.py_search] -.-> [Epidemiology_Forecasting]
        [futs.py_search] -.-> [Theoretical_Physics]
        [futs.py_search] -.-> [Macroeconomics]
    end
```
Sources: [README.md:13-16](), [README.md:51-66](), [README.md:76-80]()

## Cross-Domain Methodology

While the domains differ, the underlying methodology remains consistent across all applications. ERA utilizes the `Flat UCB Tree Search` (FUTS) to explore the space of possible code solutions [README.md:51-55]().

| Component | Role in Scientific Applications | Implementation Reference |
| :--- | :--- | :--- |
| **`generate_fn`** | Translates scientific intuition and past failures into improved code. | [implementation/futs.py:57-61]() |
| **`execute_fn`** | Validates code against domain-specific datasets (e.g., CDC data, Satellite imagery). | [implementation/futs.py:62-64]() |
| **`FUTS`** | Manages the exploitation-exploration trade-off to find optimal scientific models. | [implementation/futs.py:65-67]() |

**Scientific Data Flow**
```mermaid
sequenceDiagram
    participant S as Scientist (Problem Definition)
    participant E as ERA (futs.py)
    participant L as LLM (llm.py)
    participant X as Sandbox (sandbox.py)

    S->>E: Provide Scientific Task & Data
    loop Search Iterations
        E->>L: Request Code (generate_fn)
        L-->>E: Return Python Script
        E->>X: Run Simulation/Fit (execute_fn)
        X-->>E: Return Metric (e.g., RMSE, Log-Score)
        E->>E: Update Tree (backpropagate_visit)
    end
    E->>S: Return Expert-Level Scientific Code
```
Sources: [README.md:13-16](), [README.md:57-67]()

---
**Next Steps:**
*   For details on medical and biological modeling, see [Life Sciences and Health Applications](#4.1).
*   For details on physics and climate modeling, see [Physical Sciences and Engineering Applications](#4.2).
*   For details on economic forecasting and mathematical proofs, see [Economics and Mathematics Applications](#4.3).

---

