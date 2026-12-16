<!-- source: DeepWiki mcp.deepwiki.com · repo ChenLiu-1996/figures4papers · page 3 Project Figure Implementations · fetched 2026-11-19 -->

# Project Figure Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [figure_VIGIL/figures/comparison_posttraining.png](figure_VIGIL/figures/comparison_posttraining.png)
- [figure_VIGIL/plot_posttraining.py](figure_VIGIL/plot_posttraining.py)
- [scientific-figure-making/references/demos.md](scientific-figure-making/references/demos.md)

</details>



This page provides an overview of the various project directories (prefixed with `figure_*`) within the repository. Each directory corresponds to a specific research paper or project and serves as a concrete implementation of the [Scientific Figure-Making Skill Framework](#2). 

These projects demonstrate how the high-level design principles—such as Helvetica typography, semantic color palettes, and print-safe layouts—are applied across diverse research domains ranging from Vision-Language Models to mRNA sequence optimization.

### Project Directory Structure
Each project follows a standardized layout to ensure reproducibility and clarity:
*   **`plot_*.py`**: The main execution scripts that transform raw data into visualizations.
*   **`figures/`**: The output directory for generated artifacts (typically PNG and PDF).
*   **`raw_data.py`** (optional): Scripts or modules dedicated to defining the data arrays used by the plotting logic.

---

## 3.1 figure_VIGIL: Vision-Language Model Evaluation
The VIGIL project evaluates Vision-Language Models (VLMs) across multiple benchmarks. It features complex radar charts for multi-metric comparison and trend lines for post-training analysis.

*   **Key Plot Types**: Radar/Spider charts, Gradient Line plots.
*   **Technical Highlights**: 
    *   `plot_comparison_radar.py` implements a custom polar grid using concentric polygons rather than circles to maintain a sharp, publication-ready look. It handles normalization across diverse benchmarks (POPE, MathVista, MMBench) to fit a unified visual range.
    *   `plot_posttraining.py` utilizes `LineCollection` [figure_VIGIL/plot_posttraining.py:5-5]() to create alpha-gradient curves [figure_VIGIL/plot_posttraining.py:43-51](), visually representing model progression over training steps.

For details, see [figure_VIGIL: Vision-Language Model Evaluation](#3.1).

**Sources**: [figure_VIGIL/plot_posttraining.py:10-27](), [figure_VIGIL/plot_posttraining.py:30-72](), [scientific-figure-making/references/demos.md:16-16]()

---

## 3.2 figure_brainteaser: LLM Reasoning Benchmarks
This project visualizes the performance of Large Language Models (LLMs) like DeepSeek and OpenAI o3 on reasoning tasks. It focuses on breaking down performance by category and analyzing the mechanics of self-correction.

*   **Key Plot Types**: Stacked bar charts, Grouped bar charts with hatch patterns.
*   **Technical Highlights**: 
    *   Extensive use of `hatch` patterns for print-safety in composition breakdowns.
    *   Analysis of "Brute-force" reasoning vs. logical correctness.

For details, see [figure_brainteaser: LLM Reasoning Benchmarks](#3.2).

**Sources**: [README.md:30-31](), [scientific-figure-making/references/demos.md:15-15]()

---

## 3.3 figure_ImmunoStruct: Immunogenicity Prediction
ImmunoStruct implementations focus on high-stakes quantitative comparisons in bioinformatics. The scripts compare the proposed model against baselines like NetMHCpan and BigMHC.

*   **Key Plot Types**: Grouped bars with error bars, Horizontal ablation bars.
*   **Technical Highlights**: 
    *   High-resolution (600 DPI) exports for dense multi-metric panels.
    *   Binary component encoding for ablation studies, decoded via `decode_ablation()` to show the impact of specific data modalities.

For details, see [figure_ImmunoStruct: Immunogenicity Prediction](#3.3).

**Sources**: [README.md:25-26](), [scientific-figure-making/references/demos.md:13-13]()

---

## 3.4 figure_Dispersion: Embedding Dispersion Visualization
This project provides mathematical illustrations of how embeddings move in high-dimensional space. It is the most geometrically complex project in the repository.

*   **Key Plot Types**: 3D Sphere projections, Vector field illustrations.
*   **Technical Highlights**: 
    *   Custom `Arrow3D` class for projecting 3D vectors onto 2D axes.
    *   Implementation of Spherical Linear Interpolation (SLERP) for drawing geodesics on spheres.

For details, see [figure_Dispersion: Embedding Dispersion Visualization](#3.4).

**Sources**: [README.md:51-52](), [scientific-figure-making/references/demos.md:19-19]()

---

## 3.5 figure_RNAGenScape: mRNA Sequence Optimization
RNAGenScape visualizes the "energy landscape" of mRNA sequences and compares generative models (VAE, DDPM, LDM) across optimization metrics.

*   **Key Plot Types**: 3D Surface manifolds, Heatmaps, Optimization sweeps.
*   **Technical Highlights**: 
    *   `plot_manifold.py` uses `ax.plot_surface` with the `coolwarm` colormap to show fitness landscapes.
    *   `plot_sweep.py` tracks property changes over thousands of optimization steps.

For details, see [figure_RNAGenScape: mRNA Sequence Optimization](#3.5).

**Sources**: [README.md:48-49](), [scientific-figure-making/references/demos.md:18-18]()

---

## 3.6 figure_CellSpliceNet: Splice Site Prediction
This project implements performance comparisons for genomic sequence modeling, emphasizing the contribution of different biological modalities (Structure, ROI, Sequence).

*   **Key Plot Types**: Grouped bars, Single-panel ablation.
*   **Technical Highlights**: 
    *   Standardized use of Spearman/Pearson correlation and R² scores.
    *   Ablation charts featuring dashed reference lines for baseline comparison.

For details, see [figure_CellSpliceNet: Splice Site Prediction](#3.6).

**Sources**: [README.md:28-28](), [scientific-figure-making/references/demos.md:14-14]()

---

## 3.7 figure_Cflows: Cellular Flow and Gene Regulatory Networks
Cflows focuses on trajectory inference and regulatory network reconstruction. It includes visualizations of complex mathematical constructs like the Swiss Roll.

*   **Key Plot Types**: Graph Edit Distance (GED) comparisons, Diffusion matrix plots.
*   **Technical Highlights**: 
    *   `diffusion_swiss_roll.py` visualizes matrix transformations in cellular state space.

For details, see [figure_Cflows: Cellular Flow and Gene Regulatory Networks](#3.7).

**Sources**: [scientific-figure-making/references/demos.md:20-20]()

---

## 3.8 figure_ophthal_review: Ophthalmology LLM/VLM Landscape
This project provides a meta-analysis of the research landscape in medical AI, tracking trends and clinical validation stages.

*   **Key Plot Types**: Cumulative trend plots, Annotated heatmaps.
*   **Technical Highlights**: 
    *   `plot_trend.py` uses `mark_events()` and `relativedelta` to annotate specific model release dates (e.g., GPT-4) on a timeline.
    *   `plot_composition.py` uses Seaborn heatmaps with dynamic "n=" labels.

For details, see [figure_ophthal_review: Ophthalmology LLM/VLM Landscape](#3.8).

**Sources**: [README.md:45-46](), [scientific-figure-making/references/demos.md:17-17]()

---

## Code-to-Concept Mapping

The following diagrams illustrate how abstract research concepts are mapped to specific code entities and data structures across the projects.

### Data Flow for Comparative Visualizations
This diagram shows how `raw_data.py` structures (Natural Language Space concepts like "Methods" and "Metrics") are consumed by plotting functions.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Research Benchmarks"]
        B["Proposed Method vs Baselines"]
        C["Performance Metrics"]
    end

    subgraph "Code Entity Space"
        D["data_posttraining dictionary"]
        E["plot_curves() function"]
        F["LineCollection"]
        G["fig.savefig()"]
    end

    A --> D
    B --> D
    C --> D
    D -- "data_posttraining['results']" --> E
    E -- "alpha gradients" --> F
    F --> G
```
**Sources**: [figure_VIGIL/plot_posttraining.py:10-30](), [figure_VIGIL/plot_posttraining.py:50-70]()

### Geometric and Mathematical Plotting Pipeline
This diagram maps mathematical concepts (e.g., Dispersion, Geodesics) to the specialized classes used in the `figure_Dispersion` project.

```mermaid
graph LR
    subgraph "Mathematical Space"
        M1["Angular Spread"]
        M2["3D Repulsion"]
        M3["Shortest Path (Geodesic)"]
    end

    subgraph "Code Entity Space"
        C1["plot_illustration.py"]
        C2["Arrow3D(FancyArrowPatch)"]
        C3["_slerp_arc()"]
        C4["pairwise_sqdist()"]
    end

    M1 --> C1
    M2 --> C4
    M3 --> C3
    C1 --> C2
```
**Sources**: [README.md:51-52](), [scientific-figure-making/references/demos.md:19-19]()

---

