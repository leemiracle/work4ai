<!-- source: DeepWiki mcp.deepwiki.com · repo ChenLiu-1996/figures4papers · page 5 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [figure_CellSpliceNet/plot_comparison.py](figure_CellSpliceNet/plot_comparison.py)
- [figure_Cflows/plot_comparison_Trajectory.py](figure_Cflows/plot_comparison_Trajectory.py)
- [figure_Dispersion/figures/illustration.png](figure_Dispersion/figures/illustration.png)
- [figure_Dispersion/plot_illustration.py](figure_Dispersion/plot_illustration.py)
- [figure_ImmunoStruct/raw_data.py](figure_ImmunoStruct/raw_data.py)
- [figure_RNAGenScape/plot_sweep.py](figure_RNAGenScape/plot_sweep.py)
- [figure_VIGIL/figures/comparison_posttraining.png](figure_VIGIL/figures/comparison_posttraining.png)
- [figure_VIGIL/figures/comparison_radar.png](figure_VIGIL/figures/comparison_radar.png)
- [figure_VIGIL/plot_comparison_radar.py](figure_VIGIL/plot_comparison_radar.py)
- [figure_VIGIL/plot_posttraining.py](figure_VIGIL/plot_posttraining.py)
- [figure_brainteaser/figures/brute_force.png](figure_brainteaser/figures/brute_force.png)
- [figure_brainteaser/plot_brute_force.py](figure_brainteaser/plot_brute_force.py)
- [figure_brainteaser/plot_rewriting.py](figure_brainteaser/plot_rewriting.py)
- [figure_brainteaser/plot_selfcorrection_math.py](figure_brainteaser/plot_selfcorrection_math.py)
- [figure_ophthal_review/plot_composition.py](figure_ophthal_review/plot_composition.py)
- [figure_ophthal_review/plot_trend.py](figure_ophthal_review/plot_trend.py)
- [scientific-figure-making/SKILL.md](scientific-figure-making/SKILL.md)
- [scientific-figure-making/references/api.md](scientific-figure-making/references/api.md)
- [scientific-figure-making/references/common-patterns.md](scientific-figure-making/references/common-patterns.md)
- [scientific-figure-making/references/design-theory.md](scientific-figure-making/references/design-theory.md)

</details>



This glossary defines technical terms, domain concepts, and implementation-specific jargon used across the `figures4papers` repository. It serves as a reference for the mathematical foundations of specific visualizations and the programmatic conventions governing the codebase.

## Core Framework Concepts

### Publication Style
A specific configuration of Matplotlib `rcParams` designed to meet the aesthetic and technical requirements of top-tier scientific journals (e.g., *Nature*, *ICML*). Key characteristics include minimalist axes (no top/right spines), high-contrast semantic coloring, and vector-friendly typography [scientific-figure-making/references/design-theory.md:7-23]().

### Semantic Palette
A standardized mapping of colors to research roles. Instead of arbitrary color selection, the framework dictates specific hex codes for functional categories [scientific-figure-making/references/api.md:14-25]():
*   **Proposed Method:** Blues (`#0F4D92`, `#3775BA`).
*   **Improvements:** Greens (`#AADCA9`, `#8BCF8B`).
*   **Baselines/Contrasts:** Reds/Pinks (`#E9A6A1`, `#B64342`).
*   **Background/Reference:** Neutrals (`#CFCECE`).

### Figure Lifecycle
The standard execution flow for scripts in this repository. It typically follows:
1.  **Backend Setup:** Setting `matplotlib.use('Agg')` for headless environments [scientific-figure-making/references/api.md:143-143]().
2.  **Global Styling:** Invoking `apply_publication_style()` [scientific-figure-making/references/api.md:52-58]().
3.  **Data Preparation:** Structuring raw metrics into NumPy arrays.
4.  **Plotting:** Using `make_*` helpers or direct Matplotlib calls.
5.  **Finalization:** Calling `finalize_figure()` to export high-DPI (300-600) PNG and PDF versions [scientific-figure-making/references/api.md:68-74]().

**Sources:** [scientific-figure-making/references/api.md:1-153](), [scientific-figure-making/references/design-theory.md:1-139]()

---

## Technical Jargon & Implementation Terms

### 3D Projection & SLERP
Used extensively in geometric visualizations to represent high-dimensional embedding concepts.
*   **Arrow3D:** A custom class extending `FancyArrowPatch` to project 3D coordinate vectors onto a 2D Matplotlib plane using `proj3d.proj_transform` [figure_Dispersion/plot_illustration.py:99-108]().
*   **SLERP (Spherical Linear Interpolation):** A method used to create smooth "geodesic" arcs between two points on a sphere, calculated via the `_slerp_arc` function [figure_Dispersion/plot_illustration.py:50-63]().

### Legend-Only Axis
A layout pattern where a specific subplot in a `GridSpec` is cleared of all data using `ax.set_axis_off()` to serve as a dedicated container for a global legend [scientific-figure-making/references/common-patterns.md:17-25]().

### Print-Safe Encoding
Techniques to ensure figures remain interpretable in grayscale. This includes using `edgecolor='black'` for bars and applying distinct `hatch` patterns (e.g., `'/'`, `'\\'`, `'x'`) to differentiate overlapping series [scientific-figure-making/references/common-patterns.md:47-54](), [figure_brainteaser/plot_brute_force.py:24-24]().

### Data-to-Code Mapping
The following diagram illustrates how abstract figure requirements are mapped to specific code entities and API functions.

**Figure Implementation Workflow**
```mermaid
graph TD
    subgraph "Natural Language Requirement"
        A["'Make a 3-panel bar chart for the paper'"]
        B["'Use the project's blue/red theme'"]
        C["'Export for high-quality print'"]
    end

    subgraph "Code Entity Space"
        A --> D["create_subplots(1, 3)"]
        D --> E["make_grouped_bar(ax, ...)"]
        B --> F["PALETTE['blue_main']"]
        B --> G["PALETTE['red_strong']"]
        E --> H["apply_publication_style()"]
        C --> I["finalize_figure(dpi=300, formats=['pdf', 'png'])"]
    end

    style D fill:none,stroke-dasharray: 5 5
    style E fill:none,stroke-dasharray: 5 5
    style F fill:none,stroke-dasharray: 5 5
    style I fill:none,stroke-dasharray: 5 5
```
**Sources:** [scientific-figure-making/references/api.md:50-128](), [scientific-figure-making/references/common-patterns.md:1-67]()

---

## Domain Concepts

### Ablation Horizontal Bars
A visualization style used in projects like `ImmunoStruct` where components of a model are represented by binary blocks. The function `decode_ablation()` (implied in project scripts) converts binary presence/absence into visual bar segments.

### Lambertian Shading
A technique used in 2D plots to simulate 3D volume (like spheres or ellipsoids). It calculates pixel intensity based on the dot product of a surface normal and a `light_dir` vector [figure_Dispersion/plot_illustration.py:128-136]().

### Event Annotation
A pattern for marking specific dates (e.g., model release dates) on a trend line. It uses `mark_events()` to calculate vertical offsets (`dy`) and draw arrows with labels [figure_ophthal_review/plot_trend.py:52-72]().

### System Architecture: Logic to Plotting
This diagram shows the relationship between data structures and the specialized plotting functions used in the repository.

**Data Flow Architecture**
```mermaid
graph LR
    subgraph "Data Sources"
        DS_DATA["DATA dict"]
        DS_NP["np.ndarray"]
    end

    subgraph "Logic & Processing"
        PROC_MARK["mark_events()"]
        PROC_DIST["pairwise_sqdist()"]
        PROC_SLERP["_slerp_arc()"]
    end

    subgraph "Plotting Helpers"
        HELP_BAR["make_grouped_bar()"]
        HELP_HEAT["make_heatmap()"]
        HELP_3D["Arrow3D"]
    end

    DS_DATA --> PROC_MARK
    DS_NP --> PROC_DIST
    PROC_DIST --> HELP_BAR
    DS_NP --> PROC_SLERP
    PROC_SLERP --> HELP_3D
    DS_DATA --> HELP_HEAT
```
**Sources:** [figure_ophthal_review/plot_trend.py:8-42](), [figure_Dispersion/plot_illustration.py:12-15](), [scientific-figure-making/references/api.md:78-128]()

---

## Glossary Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **DPI** | Dots Per Inch; repository standard is 300 for general use and 600 for dense bars. | [scientific-figure-making/references/design-theory.md:26-28]() |
| **GridSpec** | Matplotlib engine for complex multi-panel layouts. | [figure_brainteaser/plot_brute_force.py:115-115]() |
| **Hatch** | Texture patterns used inside bars/areas for print-safe differentiation. | [figure_brainteaser/plot_brute_force.py:125-125]() |
| **Path Effects** | Used to add outlines (strokes) to text inside bars to ensure readability against colored backgrounds. | [figure_brainteaser/plot_brute_force.py:140-143]() |
| **relativedelta** | Used for precise date arithmetic when plotting time-series trends. | [figure_ophthal_review/plot_trend.py:5-5]() |
| **tight_layout** | A command to automatically adjust subplot parameters so that the labels do not overlap. | [scientific-figure-making/references/design-theory.md:30-31]() |
| **usetex** | Flag to enable LaTeX rendering for mathematical labels. | [scientific-figure-making/references/api.md:39-39]() |

**Sources:** [scientific-figure-making/references/api.md:1-153](), [scientific-figure-making/references/design-theory.md:1-139](), [figure_brainteaser/plot_brute_force.py:1-163]()