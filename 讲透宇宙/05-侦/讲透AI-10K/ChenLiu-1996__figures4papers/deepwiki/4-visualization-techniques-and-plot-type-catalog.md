<!-- source: DeepWiki mcp.deepwiki.com · repo ChenLiu-1996/figures4papers · page 4 Visualization Techniques and Plot Type Catalog · fetched 2026-11-19 -->

# Visualization Techniques and Plot Type Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scientific-figure-making/references/api.md](scientific-figure-making/references/api.md)
- [scientific-figure-making/references/common-patterns.md](scientific-figure-making/references/common-patterns.md)
- [scientific-figure-making/references/tutorials.md](scientific-figure-making/references/tutorials.md)

</details>



This page serves as a high-level reference for the visualization techniques implemented across the `figures4papers` repository. It categorizes specific Matplotlib patterns and plot types, providing a bridge between the abstract design requirements defined in the [Scientific Figure-Making Skill Framework](#2) and the concrete project implementations.

The repository uses a standardized API for styling and layout, ensuring that diverse plot types—ranging from 3D energy landscapes to 2D benchmark radars—maintain a consistent publication-ready aesthetic.

### Visualization Workflow and Entity Mapping

The following diagram illustrates how natural language visualization requirements are mapped to specific code entities and helpers defined in the [api.md](scientific-figure-making/references/api.md:1-153)() and [common-patterns.md](scientific-figure-making/references/common-patterns.md:1-75)().

**Requirement to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Requirements"
        R1["'Make it look like a paper'"]
        R2["'Compare multiple metrics'"]
        R3["'Show training progress'"]
        R4["'Visualize 2D correlations'"]
        R5["'Save for high-res print'"]
    end

    subgraph "Code Entity Space (Matplotlib Helpers)"
        E1["apply_publication_style()"]
        E2["make_grouped_bar()"]
        E3["make_trend()"]
        E4["make_heatmap()"]
        E5["finalize_figure()"]
    end

    R1 --> E1
    R2 --> E2
    R3 --> E3
    R4 --> E4
    R5 --> E5

    style E1 stroke-dasharray: 5 5
    style E2 stroke-dasharray: 5 5
    style E3 stroke-dasharray: 5 5
    style E4 stroke-dasharray: 5 5
    style E5 stroke-dasharray: 5 5
```
**Sources:** [scientific-figure-making/references/api.md:50-112](), [scientific-figure-making/references/tutorials.md:9-45]()

---

## 4.1 Bar Charts: Grouped, Stacked, and Ablation Patterns
Bar charts are the primary vehicle for quantitative comparison across the repository. Techniques include standard grouped bars with error bars, stacked bars for probability distributions, and specialized ablation bars.

*   **Grouped Bars:** Used for multi-metric comparisons (e.g., AUROC, AUPRC) across different models.
*   **Ablation Patterns:** Horizontal bars with binary component decoding or single-panel bars with dashed baseline references and reduction arrows.
*   **Print-Safety:** Implementation of `edgecolor` and `hatch` patterns to ensure distinguishability in grayscale.

For details, see [Bar Charts: Grouped, Stacked, and Ablation Patterns](#4.1).

**Sources:** [scientific-figure-making/references/common-patterns.md:47-54](), [scientific-figure-making/references/api.md:80-95]()

---

## 4.2 Line and Trend Plots: Curves, Fills, and Event Annotations
Trend plots visualize temporal or iterative data, such as training curves or longitudinal publication counts.

*   **Alpha Gradients:** Use of `LineCollection` to show post-training evolution.
*   **Area Charts:** `fill_between` with hatch patterns for methodological contributions.
*   **Event Marking:** Integration of `mark_events()` with `relativedelta` for annotating specific milestones (e.g., model release dates).

For details, see [Line and Trend Plots: Curves, Fills, and Event Annotations](#4.2).

**Sources:** [scientific-figure-making/references/api.md:97-103](), [scientific-figure-making/references/tutorials.md:49-84]()

---

## 4.3 Radar and Polar Charts
Radar (spider) charts are used for multi-dimensional model evaluation across diverse benchmarks (e.g., POPE, MathVista).

*   **Custom Grids:** Suppression of default polar spines in favor of concentric polygon rendering.
*   **Normalization:** Per-spoke normalization logic to map disparate metric scales to a uniform display range.
*   **Closed Polygons:** Geometric construction to ensure the plot area is fully enclosed even with NaN data gaps.

For details, see [Radar and Polar Charts](#4.3).

**Sources:** [scientific-figure-making/references/tutorials.md:121-121]()

---

## 4.4 Heatmaps and 2D Matrix Visualizations
Heatmaps are employed for correlation matrices and clinical workflow distributions.

*   **Annotated Cells:** Dynamic "n=" label enrichment and cell-specific text annotations.
*   **Lambertian Shading:** Specialized use of `imshow` with light-source calculations to render 3D-like spheres and ellipsoids in 2D space.
*   **Color Mapping:** Standardized use of `magma` or semantic `PALETTE` colors for intensity representation.

For details, see [Heatmaps and 2D Matrix Visualizations](#4.4).

**Sources:** [scientific-figure-making/references/api.md:105-111](), [scientific-figure-making/references/api.md:121-127]()

---

## 4.5 3D and Geometric Visualizations
Advanced geometric visualizations represent mathematical concepts, manifolds, and repulsion forces.

*   **Surface Manifolds:** `ax.plot_surface()` with `coolwarm` colormaps for energy landscapes.
*   **Vector Projections:** Custom `Arrow3D` classes extending `FancyArrowPatch` for projecting 3D vectors onto 2D axes.
*   **Geodesics:** Implementation of SLERP (Spherical Linear Interpolation) for drawing arcs on spherical surfaces.

For details, see [3D and Geometric Visualizations](#4.5).

**Sources:** [scientific-figure-making/references/api.md:121-127]()

---

### Technique Implementation Logic

The following diagram shows how the `FigureStyle` configuration flows into different specialized plotting functions to produce consistent outputs.

**Style and Technique Flow**
```mermaid
graph LR
    subgraph "Configuration"
        STYLE["FigureStyle (DataClass)"]
        PALETTE["PALETTE (Colors)"]
    end

    subgraph "Specialized Techniques"
        BAR["make_grouped_bar()"]
        TREND["make_trend()"]
        RADAR["Custom Radar Logic"]
        GEOM["3D/Geometric Logic"]
    end

    STYLE --> BAR
    STYLE --> TREND
    STYLE --> RADAR
    STYLE --> GEOM

    PALETTE --> BAR
    PALETTE --> TREND
    
    BAR --> OUT["finalize_figure()"]
    TREND --> OUT
    RADAR --> OUT
    GEOM --> OUT
```
**Sources:** [scientific-figure-making/references/api.md:32-74](), [scientific-figure-making/references/common-patterns.md:56-66]()

---

