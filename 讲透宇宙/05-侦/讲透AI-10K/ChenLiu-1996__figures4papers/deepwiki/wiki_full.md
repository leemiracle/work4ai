# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [figure_VIGIL/figures/comparison_posttraining.png](figure_VIGIL/figures/comparison_posttraining.png)
- [figure_VIGIL/plot_posttraining.py](figure_VIGIL/plot_posttraining.py)
- [scientific-figure-making/SKILL.md](scientific-figure-making/SKILL.md)
- [scientific-figure-making/references/demos.md](scientific-figure-making/references/demos.md)

</details>



The `figures4papers` repository is a centralized framework and collection of Python scripts designed to generate publication-ready scientific figures. Created by [Chen Liu](https://chenliu-1996.github.io/), these scripts produce high-quality visualizations—including bar plots, trend lines, heatmaps, and 3D illustrations—that have appeared in top-tier venues such as *Nature Machine Intelligence*, *ICML*, and *NeurIPS* [README.md:1-17]().

The repository serves two primary roles:
1.  **A Template Library**: Providing project-specific implementations (`figure_*/`) that demonstrate how to handle real-world scientific data and complex Matplotlib layouts.
2.  **An AI-Ready Skill**: Offering a "Scientific Figure-Making" skill framework (`scientific-figure-making/`) that can be integrated into AI coding agents (like Cursor or Claude Code) to enforce consistent styling and export standards [README.md:64-81]().

## Repository Structure

The codebase is organized into three main pillars: the core skill framework, project-specific implementation folders, and shared assets.

| Directory | Purpose |
|:---|:---|
| `scientific-figure-making/` | The **Skill Framework**. Contains the "source of truth" for design theory, API conventions, and common patterns [README.md:71-79](). |
| `figure_*/` | **Project Folders**. Each contains data-driven scripts (e.g., `plot_*.py`) and an output `figures/` directory [README.md:66](). |
| `assets/` | **Static Assets**. Stores demo figures and non-Python-native schematics [README.md:54-60](). |

For a detailed breakdown of the file organization and script lifecycles, see **[Repository Structure and Conventions](#1.1)**.

### Natural Language to Code Mapping: Skill Framework
This diagram maps the conceptual design principles to the specific files in the `scientific-figure-making/` directory that define them.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Publication Style Guide"]
        B["API & Constants"]
        C["Layout Patterns"]
        D["Agent Integration"]
    end

    subgraph "Code Entity Space"
        A --> F1["scientific-figure-making/references/design-theory.md"]
        B --> F2["scientific-figure-making/references/api.md"]
        C --> F3["scientific-figure-making/references/common-patterns.md"]
        D --> F4["scientific-figure-making/SKILL.md"]
    end
```
Sources: [README.md:71-79](), [scientific-figure-making/SKILL.md:31-38]()

## Project Implementations

The repository contains numerous projects, each implementing the core style for different research domains. These serve as the "canonical demos" for the framework [scientific-figure-making/references/demos.md:3-9]().

*   **VLM Evaluation (`figure_VIGIL`)**: Radar charts and post-training trend lines with alpha-gradient segments [figure_VIGIL/plot_posttraining.py:47-51]().
*   **Reasoning Benchmarks (`figure_brainteaser`)**: Stacked bar charts with hatch patterns for composition breakdown [README.md:30-31]().
*   **Biological Sequences (`figure_ImmunoStruct`, `figure_RNAGenScape`, `figure_CellSpliceNet`)**: Multi-metric bar comparisons, energy landscapes, and ablation studies [README.md:25-29]().
*   **Mathematical Visualizations (`figure_Dispersion`)**: 3D sphere projections and SLERP-based geodesic arcs [README.md:51-53]().

### Natural Language to Code Mapping: Implementation Patterns
This diagram maps common visualization requests to the specific project scripts that implement those patterns.

```mermaid
graph TD
    subgraph "Natural Language Space"
        P1["Grouped Bars with Errors"]
        P2["Trend Lines with Alphas"]
        P3["3D Surface Manifolds"]
        P4["Radar Comparison"]
    end

    subgraph "Code Entity Space"
        P1 --> S1["figure_ImmunoStruct/plot_bars.py"]
        P2 --> S2["figure_VIGIL/plot_posttraining.py"]
        P3 --> S3["figure_RNAGenScape/plot_manifold.py"]
        P4 --> S4["figure_VIGIL/plot_comparison_radar.py"]
    end
```
Sources: [scientific-figure-making/references/demos.md:11-20](), [figure_VIGIL/plot_posttraining.py:30-52]()

## Navigating the Wiki

This wiki is structured to guide both human contributors and AI agents through the figure-making process:

1.  **[Repository Structure and Conventions](#1.1)**: Start here to understand where to place your scripts and how to name your outputs.
2.  **[Getting Started: Running a Figure Script](#1.2)**: A guide for setting up the environment and executing your first plot.
3.  **[Scientific Figure-Making Skill Framework](#2)**: Detailed documentation on the styling rules (e.g., Helvetica fonts, no top/right spines) and helper functions.
4.  **[Project Figure Implementations](#3)**: Deep dives into the logic behind specific research projects.
5.  **[Visualization Techniques and Plot Type Catalog](#4)**: A reference guide for finding specific Matplotlib implementations (e.g., "How do I add hatch patterns to bars?").

For instructions on how to use this repository as a skill in tools like Cursor or Claude Code via symlinking, refer to the **[Getting Started: Running a Figure Script](#1.2)** page or the main **[SKILL.md](scientific-figure-making/SKILL.md)** file [README.md:112-125]().

Sources: [README.md:64-81](), [scientific-figure-making/SKILL.md:1-11](), [scientific-figure-making/references/demos.md:1-22]()

---

# Page: Repository Structure and Conventions

# Repository Structure and Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [assets/Dispersion_motivation.png](assets/Dispersion_motivation.png)
- [assets/ImmunoStruct_schematic.png](assets/ImmunoStruct_schematic.png)
- [assets/RNAGenScape_schematic.png](assets/RNAGenScape_schematic.png)
- [figure_Cflows/diffusion_swiss_roll.py](figure_Cflows/diffusion_swiss_roll.py)
- [figure_VIGIL/figures/comparison_posttraining.png](figure_VIGIL/figures/comparison_posttraining.png)
- [figure_VIGIL/plot_posttraining.py](figure_VIGIL/plot_posttraining.py)

</details>



This page details the organizational standards and implementation lifecycle of the `figures4papers` repository. It serves as a technical reference for developers and AI coding agents to ensure consistency across diverse scientific visualization projects.

## Directory Layout

The repository is organized into three primary top-level components, separating the general skill framework from project-specific implementations and external assets.

| Directory | Purpose | Key Contents |
| :--- | :--- | :--- |
| `scientific-figure-making/` | The **Skill Framework**. Contains documentation-first specifications and reference standards. | `SKILL.md`, `references/` |
| `figure_*/` | **Project Directories**. Each folder represents a specific research paper or project. | `plot_*.py`, `data_*.py`, `figures/` |
| `assets/` | **External Artifacts**. Static images or schematics not generated end-to-end in Python. | PNG/JPG schematics |

### Project-Specific Structure (`figure_*/`)
Each project directory follows a strict convention to maintain portability and clarity:
*   **Scripts**: Named `plot_<description>.py` (e.g., `plot_comparison.py`).
*   **Data**: Often abstracted into `raw_data.py` or defined as dictionaries within the plot script.
*   **Output**: All generated figures must be exported to a local `figures/` subdirectory within the project folder.

Sources: [README.md:64-79](), [README.md:104-106]()

---

## Standard Script Lifecycle

All plotting scripts in this repository follow a unified execution flow. This ensures that styling is applied globally and that figures are exported in consistent formats.

### 1. Data Definition
Data is typically structured as Python dictionaries or NumPy arrays. In complex cases, data is loaded from `raw_data.py`.
*   **Code Entity**: `data_posttraining` in [figure_VIGIL/plot_posttraining.py:10-27]().

### 2. Global Styling
Styling is initialized within the `if __name__ == '__main__':` block or via a dedicated helper. This step configures Matplotlib `rcParams` to adhere to publication standards (e.g., Helvetica fonts, spine removal).
*   **Key Parameters**: `font.family`, `axes.spines.top`, `axes.linewidth`.
*   **Code Entity**: [figure_VIGIL/plot_posttraining.py:75-81]().

### 3. Plotting Logic
The core visualization logic is encapsulated in functions (e.g., `plot_curves()`). This involves creating figures, subplots, and adding specialized collections like `LineCollection`.
*   **Code Entity**: `plot_curves()` in [figure_VIGIL/plot_posttraining.py:30-72]().

### 4. Export and Cleanup
Figures are exported to the `figures/` directory in both PNG (for quick preview) and PDF/SVG (for vector-quality publication).
*   **Code Entity**: `fig.savefig()` and `plt.close(fig)` in [figure_VIGIL/plot_posttraining.py:69-71]().

### Data Flow Diagram

The following diagram maps the conceptual "Natural Language" requirements to the "Code Entities" that handle them.

**Figure Generation Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Use publication style'"]
        B["'Define the dataset'"]
        C["'Generate the visualization'"]
        D["'Save to output folder'"]
    end

    subgraph "Code Entity Space"
        A1["plt.rcParams['font.family'] = 'helvetica'"]
        B1["data_posttraining = {...}"]
        C1["plot_curves(data_posttraining)"]
        D1["fig.savefig('./figures/output.png')"]
    end

    A --> A1
    B --> B1
    C --> C1
    D --> D1

    A1 -.-> C1
    B1 --> C1
    C1 --> D1
```
Sources: [figure_VIGIL/plot_posttraining.py:10-82](), [README.md:98-108]()

---

## Implementation Conventions

### Naming and Organization
The repository enforces a "one script, one figure" or "one script, one panel-set" rule. This minimizes merge conflicts and allows for granular updates.

| Convention | Code Implementation Example |
| :--- | :--- |
| **Output Directory** | `os.makedirs('./figures/', exist_ok=True)` |
| **Script Prefix** | `plot_posttraining.py`, `plot_comparison_radar.py` |
| **Styling Entry** | `if __name__ == '__main__':` configuration of `plt.rcParams` |
| **Backend** | `matplotlib.use('Agg')` (implied for headless environments) |

### System Component Mapping

This diagram bridges the organizational concepts to the physical file structure.

**System Structure Mapping**
```mermaid
graph LR
    subgraph "Logical System"
        Style["Style Framework"]
        Project["Project Implementation"]
        Artifacts["Figure Artifacts"]
    end

    subgraph "Code Entities (Files/Dirs)"
        SFM["scientific-figure-making/"]
        FIG["figure_VIGIL/"]
        PNG["figure_VIGIL/figures/*.png"]
        SCRIPT["plot_posttraining.py"]
    end

    Style --> SFM
    Project --> FIG
    FIG --> SCRIPT
    Artifacts --> PNG
    SCRIPT -- "exports to" --> PNG
```
Sources: [README.md:66-79](), [figure_VIGIL/plot_posttraining.py:69-70]()

### Key Functions and Classes
While many scripts use standard Matplotlib calls, certain advanced entities are recurring:
*   `LineCollection`: Used for creating gradients or multi-colored segments in trend lines. [figure_VIGIL/plot_posttraining.py:5-51]()
*   `gridspec`: Utilized for complex multi-panel layouts. [figure_VIGIL/plot_posttraining.py:4]()
*   `Line2D`: Used for manual legend handle construction to ensure custom markers match line styles. [figure_VIGIL/plot_posttraining.py:55-57]()

Sources: [figure_VIGIL/plot_posttraining.py:1-83](), [figure_Cflows/diffusion_swiss_roll.py:48-97](), [README.md:1-110]()

---

# Page: Getting Started: Running a Figure Script

# Getting Started: Running a Figure Script

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [figure_Cflows/diffusion_swiss_roll.py](figure_Cflows/diffusion_swiss_roll.py)
- [figure_VIGIL/figures/comparison_posttraining.png](figure_VIGIL/figures/comparison_posttraining.png)
- [figure_VIGIL/plot_posttraining.py](figure_VIGIL/plot_posttraining.py)
- [scientific-figure-making/references/tutorials.md](scientific-figure-making/references/tutorials.md)

</details>



This page provides a step-by-step guide for new contributors to set up their environment and execute figure generation scripts within the `figures4papers` repository. The repository is designed as a collection of standalone or semi-standalone scripts organized by project, following a unified design language for scientific publication.

## Environment Setup and Installation

To begin, clone the repository and install the necessary Python dependencies. The framework primarily relies on `matplotlib` for rendering, with `numpy` and `scipy` used for data manipulation and geometric calculations.

1. **Clone the repository**:
   ```bash
   git clone https://github.com/ChenLiu-1996/figures4papers.git
   cd figures4papers
   ```

2. **Install Dependencies**:
   Ensure you have a Python environment (3.8+) active.
   ```bash
   pip install numpy matplotlib scipy seaborn
   ```

3. **Headless Execution**:
   When running scripts on a server or in an automated CI/CD pipeline without a display, it is critical to use a non-interactive backend. As specified in the tutorials, you should set `matplotlib.use('Agg')` before importing `pyplot` [scientific-figure-making/references/tutorials.md:5-5]().

Sources: [README.md:14-17](), [scientific-figure-making/references/tutorials.md:3-5]()

## Executing a Figure Script

Each project directory (prefixed with `figure_`) contains one or more `plot_*.py` scripts. These scripts are designed to be executed from the root of the repository or from within their specific directory, provided the output paths are handled.

### Standard Execution Flow
The following diagram illustrates the data flow and execution lifecycle of a typical plotting script, such as `plot_posttraining.py`.

**Figure Script Lifecycle**
```mermaid
graph TD
    subgraph "Data Preparation"
        A["Define data_dict"] --> B["Set plt.rcParams"]
    end

    subgraph "Execution: plot_curves()"
        B --> C["plt.figure()"]
        C --> D["LineCollection / ax.plot()"]
        D --> E["ax.legend()"]
        E --> F["ax.set_xlabel / ylabel"]
    end

    subgraph "Output Generation"
        F --> G["os.makedirs('./figures/')"]
        G --> H["fig.savefig()"]
    end

    style A fill:none,stroke-width:2px
    style H fill:none,stroke-width:4px
```
Sources: [figure_VIGIL/plot_posttraining.py:10-82](), [scientific-figure-making/references/tutorials.md:9-20]()

### Example: Running VIGIL Post-Training Plot
To generate the post-training trend figure for the VIGIL project:
1. Navigate to the project folder: `cd figure_VIGIL`
2. Run the script: `python plot_posttraining.py`
3. The script will:
    - Configure global styles using `plt.rcParams` (Helvetica font, spines removed) [figure_VIGIL/plot_posttraining.py:76-80]().
    - Process the `data_posttraining` dictionary [figure_VIGIL/plot_posttraining.py:10-27]().
    - Create a `LineCollection` with alpha gradients to show training progress [figure_VIGIL/plot_posttraining.py:43-51]().
    - Save the output to `./figures/comparison_posttraining.png` [figure_VIGIL/plot_posttraining.py:69-70]().

Sources: [figure_VIGIL/plot_posttraining.py:1-83]()

## Finding and Verifying Outputs

By convention, all scripts export their results to a `figures/` subdirectory relative to the script's location [README.md:66-66]().

| Output Format | Purpose | Specification |
| :--- | :--- | :--- |
| **PNG** | Web sharing and quick preview | 300 DPI standard [figure_VIGIL/plot_posttraining.py:70-70]() |
| **PDF** | Publication submission (Vector) | Preserves text as paths [scientific-figure-making/references/tutorials.md:20-20]() |

### Output Directory Structure
The repository structure ensures that generated artifacts do not clutter the source code. Note that `**/*.npy` and other data artifacts are ignored by `.gitignore` to keep the repo lightweight [/.gitignore:11-15]().

**Entity Mapping: Code to Filesystem**
```mermaid
graph LR
    subgraph "Code Entities"
        P["plot_curves()"]
        F["finalize_figure()"]
        D["data_posttraining"]
    end

    subgraph "Filesystem Space"
        S["figure_VIGIL/plot_posttraining.py"]
        O["figure_VIGIL/figures/"]
        IMG["comparison_posttraining.png"]
    end

    P -- "Defined in" --> S
    F -- "Creates/Saves to" --> O
    D -- "Hardcoded in" --> S
    O -- "Contains" --> IMG
```
Sources: [README.md:66-79](), [figure_VIGIL/plot_posttraining.py:69-70](), [scientific-figure-making/references/tutorials.md:3-5]()

## Troubleshooting
- **Missing Fonts**: If `helvetica` is not found on your system, Matplotlib will fallback to sans-serif. For publication-quality, ensure Helvetica or an equivalent (like Arial) is installed [figure_VIGIL/plot_posttraining.py:76-76]().
- **Path Errors**: Most scripts use relative paths like `./figures/`. Ensure you run the script from the directory where the script resides or verify the `os.makedirs` call [figure_VIGIL/plot_posttraining.py:69-69]().

Sources: [figure_VIGIL/plot_posttraining.py:60-80](), [scientific-figure-making/references/tutorials.md:5-5]()

---

# Page: Scientific Figure-Making Skill Framework

# Scientific Figure-Making Skill Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scientific-figure-making/SKILL.md](scientific-figure-making/SKILL.md)
- [scientific-figure-making/references/demos.md](scientific-figure-making/references/demos.md)

</details>



The `scientific-figure-making/` directory serves as a documentation-first specification and a "skill" definition for both human developers and AI coding agents (such as Cursor or Claude Code). It establishes a rigorous standard for producing publication-ready Matplotlib figures that match the visual identity of the `figures4papers` repository. 

This framework ensures that every `figure_*` project—regardless of the underlying research domain—adheres to a consistent set of typography, color palettes, and layout constraints suitable for top-tier academic journals and conferences.

### System Architecture and Routing

The framework is anchored by `SKILL.md`, which acts as the entry point and routing logic for the system. It defines the boundaries of the framework: it is strictly optimized for static, vector-ready Matplotlib outputs and explicitly excludes interactive web visualizations (Plotly, Altair) or purely exploratory data analysis (EDA).

For AI agents, this directory is often symlinked or indexed to provide context on how to write `plot_*.py` scripts that follow the repository's "house style" [scientific-figure-making/SKILL.md:1-11]().

### Framework Components

The framework is divided into several reference documents that govern different aspects of the figure-making lifecycle:

| Component | Role | Key Code Entities |
| :--- | :--- | :--- |
| **SKILL Entrypoint** | Defines when to apply the framework and its constraints. | `SKILL.md` |
| **API Reference** | Standardizes function signatures and color constants. | `FigureStyle`, `PALETTE`, `apply_publication_style()` |
| **Design Theory** | Establishes the visual language (fonts, spines, export). | `Helvetica`, `PDF/SVG`, `DPI=300/600` |
| **Common Patterns** | Provides reusable layout and legend strategies. | `GridSpec`, `ax.set_axis_off()`, `hatch` patterns |

### Conceptual to Code Mapping

The following diagram bridges the high-level design requirements (Natural Language Space) to the specific implementation files and functions (Code Entity Space) found within the `scientific-figure-making/` directory.

**Figure 1: Documentation and API Routing**
```mermaid
graph TD
    subgraph "Natural Language Space (Requirements)"
        A["'Make a publication-ready bar chart'"]
        B["'Use the repo's color scheme'"]
        C["'Export for a journal paper'"]
    end

    subgraph "Code Entity Space (Implementation)"
        direction TB
        S["SKILL.md (Entrypoint)"]
        API["references/api.md (Functions)"]
        DT["references/design-theory.md (Styles)"]
        CP["references/common-patterns.md (Layouts)"]
        
        STYLE["FigureStyle (Dataclass)"]
        P["PALETTE (Constants)"]
        PUB["apply_publication_style()"]
    end

    A --> S
    B --> API
    C --> DT
    
    S --> API
    S --> DT
    S --> CP
    
    API --> STYLE
    API --> P
    DT --> PUB
```
Sources: [scientific-figure-making/SKILL.md:32-38](), [scientific-figure-making/references/api.md:1-20]()

### Skill Integration with Project Demos

The framework is not just theoretical; it is derived from and applied to the various `figure_*` projects in the repository. The `references/demos.md` file maps specific visualization types to their canonical implementations in the codebase, allowing developers to find "source of truth" examples for complex plots like radar charts or 3D manifolds.

**Figure 2: Framework to Project Mapping**
```mermaid
graph LR
    subgraph "Skill Framework (Rules)"
        R["references/api.md"]
        D["references/design-theory.md"]
    end

    subgraph "Project Implementations (Examples)"
        VIGIL["figure_VIGIL/ (Radar/Trends)"]
        IS["figure_ImmunoStruct/ (Bars)"]
        DISP["figure_Dispersion/ (3D/Spheres)"]
        RNA["figure_RNAGenScape/ (Heatmaps)"]
    end

    R -.-> VIGIL
    R -.-> IS
    D -.-> DISP
    D -.-> RNA
```
Sources: [scientific-figure-making/references/demos.md:11-20]()

---

## Child Pages

### [2.1. SKILL.md: Agent Integration and Routing](#)
Details the `SKILL.md` entrypoint: when to apply the Matplotlib-based workflow vs. interactive tools, symlink installation for AI agents, and the constraint-based design philosophy (no EDA-only or Illustrator-first workflows).
For details, see [SKILL.md: Agent Integration and Routing](#2.1).

### [2.2. API Reference: Core Functions and PALETTE](#)
Documents the programmatic API: `FigureStyle` dataclass, `apply_publication_style()`, `create_subplots()`, and the semantic `PALETTE` color constants used to maintain consistency across different plot types.
For details, see [API Reference: Core Functions and PALETTE](#2.2).

### [2.3. Design Theory: Typography, Color, and Export Policy](#)
Covers the core design principles: Helvetica font hierarchy, axes cleanup (removing top/right spines), semantic color mapping (blues for proposed methods, reds for baselines), and vector export standards.
For details, see [Design Theory: Typography, Color, and Export Policy](#2.3).

### [2.4. Common Patterns: Layouts, Legends, and Print Safety](#)
Documents reusable layout patterns: ultra-wide aspect ratios for multi-metric panels, dedicated legend-only axes, and print-safe bar separation using `edgecolor` and `hatch` patterns.
For details, see [Common Patterns: Layouts, Legends, and Print Safety](#2.4).

---

# Page: SKILL.md: Agent Integration and Routing

# SKILL.md: Agent Integration and Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scientific-figure-making/SKILL.md](scientific-figure-making/SKILL.md)

</details>



The `SKILL.md` file serves as the primary entrypoint and behavioral specification for the `scientific-figure-making` framework. It defines the operational boundaries for AI coding agents (such as Cursor or Claude Code) and human developers, ensuring that figure generation adheres to the repository's strict publication-ready standards while preventing the use of incompatible visualization tools.

## Purpose and Scope

The `SKILL.md` document is designed to act as a "routing layer" [scientific-figure-making/SKILL.md:1-11](). It defines a specialized skill set focused on creating publication-ready Matplotlib figures for academic papers, slides, and reports [scientific-figure-making/SKILL.md:4-7](). 

The scope is strictly limited to static, high-fidelity visualizations. It mandates the use of the repository's house style, which includes specific typography, color palettes, and vector export conventions [scientific-figure-making/SKILL.md:6-7]().

## Agent Integration and Symlink Installation

For AI agents to effectively use this framework, the `scientific-figure-making/` directory acts as a "Skill" or "MCDotfile" repository. 
- **Symlink Installation**: Agents like Cursor or Claude Code are typically configured to read `.md` files in a project's root or a dedicated `.cursor/rules` or `skills/` directory. By symlinking `scientific-figure-making/SKILL.md` into the agent's configuration path, the agent becomes aware of the routing logic and the location of the `references/` directory.
- **Lazy Loading**: The framework enforces a "load-on-demand" policy. Agents are instructed not to preload every reference file but to start with the `SKILL.md` table and follow links into specific documentation only as needed [scientific-figure-making/SKILL.md:15-16]().

### Agent Routing Logic

The following diagram illustrates how the `SKILL.md` entrypoint routes tasks between the framework and external tools.

**Task Routing and Workflow Selection**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["User Request: 'Make a figure for my paper'"]
    end

    subgraph "Code Entity Space: SKILL.md Routing"
        SKILL["SKILL.md Entrypoint"]
        PubReady{"Is it for Publication?"}
        ToolCheck{"Tooling Preference?"}
        
        MPL_Workflow["scientific-figure-making Framework"]
        External_Tool["External / EDA Workflow"]
    end

    Input --> SKILL
    SKILL --> PubReady
    
    PubReady -- "Yes (Paper/Slide/Report)" --> ToolCheck
    PubReady -- "No (EDA Only)" --> External_Tool
    
    ToolCheck -- "Matplotlib" --> MPL_Workflow
    ToolCheck -- "Interactive (Plotly/Altair)" --> External_Tool
    ToolCheck -- "Manual (Illustrator/Figma)" --> External_Tool

    MPL_Workflow --> API["references/api.md"]
    MPL_Workflow --> Design["references/design-theory.md"]
    MPL_Workflow --> Patterns["references/common-patterns.md"]
```
Sources: [scientific-figure-making/SKILL.md:1-10](), [scientific-figure-making/SKILL.md:17-28]()

## Constraint-Based Design Philosophy

The framework operates on a set of negative constraints to maintain the integrity of the publication pipeline. These constraints prevent "tooling drift" and ensure that all figures remain reproducible via Python scripts.

### When to Apply the Framework
The Matplotlib-based workflow is triggered when the following conditions are met:
- **Publication Target**: The output is intended for a formal academic paper or report [scientific-figure-making/SKILL.md:19]().
- **Standard Plot Types**: The request involves grouped bars, trend lines, heatmaps, or multi-panel grids [scientific-figure-making/SKILL.md:20]().
- **Export Requirements**: High-DPI (300+) or vector formats (PDF/SVG) are required [scientific-figure-making/SKILL.md:20]().

### Prohibited Workflows
The framework explicitly rejects the following scenarios:
- **Interactive/Web Visualization**: Tools like `Plotly`, `Altair`, or `Bokeh` are out of scope [scientific-figure-making/SKILL.md:25]().
- **EDA-only**: Purely exploratory data analysis where `seaborn` or `pandas.plot()` defaults are sufficient [scientific-figure-making/SKILL.md:26]().
- **Illustrator-First**: Workflows that rely on manual layout in Adobe Illustrator or Figma instead of programmatic Matplotlib code [scientific-figure-making/SKILL.md:28]().
- **Non-Standard Domains**: Primary workflows for 3D or GIS mapping that do not align with the core scientific plotting focus [scientific-figure-making/SKILL.md:27]().

Sources: [scientific-figure-making/SKILL.md:17-28]()

## Reference Architecture

`SKILL.md` provides a mapping of specific tasks to the relevant documentation within the `references/` directory. This allows agents to navigate the codebase efficiently.

| Task / Context | Reference File | Code Entity / Content |
| :--- | :--- | :--- |
| **End-to-end implementation** | `references/tutorials.md` | Walkthroughs for bars, trends, and heatmaps [scientific-figure-making/SKILL.md:34]() |
| **Function calls & Colors** | `references/api.md` | `PALETTE`, `apply_publication_style()`, validation rules [scientific-figure-making/SKILL.md:35]() |
| **Layout & Legends** | `references/common-patterns.md` | Legend panels, print-safe hatches, multi-panel coordination [scientific-figure-making/SKILL.md:36]() |
| **Style & Typography** | `references/design-theory.md` | Helvetica hierarchy, spine removal, export DPI [scientific-figure-making/SKILL.md:37]() |
| **Existing Examples** | `references/demos.md` | Links to `figure_*` project scripts [scientific-figure-making/SKILL.md:38]() |

### Data Flow from Skill to Implementation

The following diagram maps the conceptual "Skill" to the physical file structure and code entities used during a figure-making session.

**Skill-to-Code Mapping**
```mermaid
graph LR
    subgraph "Skill Configuration"
        SKILL_FILE["SKILL.md"]
    end

    subgraph "Reference Entities"
        API_MD["references/api.md"]
        STYLE["FigureStyle (Dataclass)"]
        PALETTE["PALETTE (Dict)"]
        FUNC["apply_publication_style()"]
    end

    subgraph "Implementation (Project Space)"
        PLOT_SCRIPT["figure_*/plot_*.py"]
        DATA["raw_data.py"]
        OUTPUT["figures/*.pdf"]
    end

    SKILL_FILE -- "Directs to" --> API_MD
    API_MD -- "Defines" --> STYLE
    API_MD -- "Defines" --> PALETTE
    API_MD -- "Defines" --> FUNC

    PLOT_SCRIPT -- "Imports" --> PALETTE
    PLOT_SCRIPT -- "Calls" --> FUNC
    PLOT_SCRIPT -- "Uses" --> DATA
    PLOT_SCRIPT -- "Exports" --> OUTPUT
```
Sources: [scientific-figure-making/SKILL.md:31-39](), [scientific-figure-making/references/api.md:1-20]() (implied)

---

# Page: API Reference: Core Functions and PALETTE

# API Reference: Core Functions and PALETTE

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scientific-figure-making/references/api.md](scientific-figure-making/references/api.md)

</details>



This page provides a technical reference for the programmatic API and semantic color constants defined in the `figures4papers` framework. These tools are designed to standardize the creation of publication-quality scientific figures, ensuring consistent typography, color usage, and export settings across different research projects.

## Semantic Color System: PALETTE

The framework uses a semantic color mapping system. Instead of arbitrary color selection, developers should use the `PALETTE` constants to maintain visual consistency across papers.

### PALETTE Constants
The `PALETTE` dictionary defines specific hex codes for different roles in a figure.

| Constant | Hex Code | Semantic Usage |
| :--- | :--- | :--- |
| `blue_main` | `#0F4D92` | Primary proposed method / key results. |
| `blue_secondary`| `#3775BA` | Secondary proposed variants. |
| `green_1` to `3` | `#DDF3DE` to `#8BCF8B` | Improvements, gains, or positive deltas. |
| `red_1` to `strong`| `#F6CFCB` to `#B64342` | Baselines, contrasts, or errors. |
| `neutral` | `#CFCECE` | Background elements or reference data. |
| `highlight` | `#FFD700` | Specific points of interest. |
| `teal` / `violet` | `#42949E` / `#9A4D8E` | Distinct secondary categories. |

`DEFAULT_COLORS` provides an ordered fallback list: `[blue_main, green_3, red_strong, teal, violet, neutral]` [scientific-figure-making/references/api.md:14-28]().

**Sources:**
- [scientific-figure-making/references/api.md:9-30]()

---

## Core Data Structures and Styling

The framework centers around the `FigureStyle` dataclass and the global styling engine.

### FigureStyle Dataclass
A frozen dataclass used to encapsulate visual parameters [scientific-figure-making/references/api.md:35-41]().

*   `font_size`: Base size for text. Use `24` for large panels and `15-16` for compact plots [scientific-figure-making/references/api.md:43]().
*   `axes_linewidth`: Thickness of the axes spines [scientific-figure-making/references/api.md:44]().
*   `use_tex`: Boolean to enable LaTeX rendering (requires local TeX installation) [scientific-figure-making/references/api.md:45]().
*   `font_family`: A tuple of fallback fonts, defaulting to `("DejaVu Sans", "Helvetica", "Arial", "sans-serif")` [scientific-figure-making/references/api.md:40]().

### Global Styling Functions
*   **`apply_publication_style(style=None)`**: Configures `matplotlib.rcParams`. It disables top and right spines, sets frameless legends, and optimizes vector export options [scientific-figure-making/references/api.md:52-54]().
*   **`create_subplots(nrows=1, ncols=1, figsize=None, **kwargs)`**: A wrapper around `plt.subplots` that returns a figure and a flattened 1D array of Axes for easier iteration [scientific-figure-making/references/api.md:60-62]().
*   **`finalize_figure(fig, out_path, ...)`**: Handles the export pipeline. It creates parent directories automatically, supports multiple formats (PDF, SVG, PNG, etc.), and applies standard padding [scientific-figure-making/references/api.md:68-70]().

**Sources:**
- [scientific-figure-making/references/api.md:32-75]()

---

## Plotting Helpers

The API provides high-level helpers to generate standard scientific plot types with integrated styling.

### Bar and Trend Visualization
*   **`make_grouped_bar(ax, categories, series, labels, ...)`**: Renders grouped bar charts. It requires `len(categories)` to match the number of columns in the `series` arrays [scientific-figure-making/references/api.md:80-82]().
*   **`annotate_bars(ax, bars, fmt='{:.2f}', ...)`**: Adds text labels above bars within a `BarContainer` [scientific-figure-making/references/api.md:88-90]().
*   **`make_trend(ax, x, y_series, labels, ...)`**: Plots multiple line series. Includes a `show_shadow` parameter to toggle uncertainty bands (fills) [scientific-figure-making/references/api.md:97-99]().

### Specialized Visualizations
*   **`make_heatmap(ax, matrix, ...)`**: Generates a 2D heatmap with optional cell annotations and colorbar labeling [scientific-figure-making/references/api.md:105-107]().
*   **`make_scatter(ax, x, y, ...)`**: Plots a single-series scatter plot with standardized alpha and sizing [scientific-figure-making/references/api.md:113-115]().
*   **`make_sphere_illustration(ax, ...)`**: A geometric helper that renders a shaded 2D disk using Lambertian-style shading to simulate a 3D sphere for conceptual diagrams [scientific-figure-making/references/api.md:121-123]().

### API Entity Mapping: Natural Language to Code
This diagram maps common visualization requirements to the specific API entities defined in the framework.

**Entity Relationship Diagram**
```mermaid
graph TD
    subgraph "Natural Language Requirements"
        Req1["'Apply paper styles'"]
        Req2["'Create 2x2 grid'"]
        Req3["'Save as PDF/PNG'"]
        Req4["'Plot grouped bars'"]
        Req5["'Show 3D concept'"]
    end

    subgraph "Code Entity Space (api.md)"
        FStyle["FigureStyle (dataclass)"]
        Apply["apply_publication_style()"]
        Subplots["create_subplots()"]
        Finalize["finalize_figure()"]
        GBar["make_grouped_bar()"]
        Sphere["make_sphere_illustration()"]
        Palette["PALETTE (dict)"]
    end

    Req1 --> Apply
    Apply -.-> FStyle
    Req2 --> Subplots
    Req3 --> Finalize
    Req4 --> GBar
    GBar -.-> Palette
    Req5 --> Sphere
```
**Sources:**
- [scientific-figure-making/references/api.md:32-127]()

---

## Data Flow and Lifecycle

The lifecycle of a figure follows a strict pipeline to ensure validation and style consistency.

**Figure Generation Lifecycle**
```mermaid
sequenceDiagram
    participant S as Script (plot_*.py)
    participant A as API Style Engine
    participant P as Plot Helpers
    participant M as Matplotlib Backend

    S->>A: apply_publication_style(FigureStyle)
    A->>M: Update rcParams (spines, fonts, DPI)
    S->>A: create_subplots(nrows, ncols)
    A->>M: plt.subplots()
    M-->>S: return (fig, axes_array)
    
    S->>P: make_grouped_bar(ax, data, PALETTE['blue_main'])
    P->>P: Convert sequences to numpy
    P->>P: Validate dimensions (len(cats) == series.cols)
    P->>M: ax.bar(...)
    
    S->>A: finalize_figure(fig, 'output/path')
    A->>M: fig.savefig(formats=['pdf', 'png'])
    M-->>S: Return saved Path list
```

### Validation Rules
The API enforces several constraints during data flow:
1.  **Numpy Conversion**: All numeric sequences are automatically converted to `numpy` arrays [scientific-figure-making/references/api.md:133]().
2.  **Dimension Matching**: `make_trend` requires each series to match the length of the `x` axis [scientific-figure-making/references/api.md:135]().
3.  **Format Whitelist**: `finalize_figure` only supports specific extensions: `pdf, svg, eps, png, jpg, jpeg, tif, tiff` [scientific-figure-making/references/api.md:136]().

**Sources:**
- [scientific-figure-making/references/api.md:52-70]()
- [scientific-figure-making/references/api.md:131-138]()

---

# Page: Design Theory: Typography, Color, and Export Policy

# Design Theory: Typography, Color, and Export Policy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scientific-figure-making/references/api.md](scientific-figure-making/references/api.md)
- [scientific-figure-making/references/design-theory.md](scientific-figure-making/references/design-theory.md)

</details>



This page details the design principles and technical specifications governing the visual identity of figures produced by this repository. These standards ensure that all outputs—ranging from simple trend lines to complex 3D illustrations—maintain a consistent, publication-ready aesthetic suitable for high-impact scientific journals.

## Typography and Font Hierarchy

The repository enforces a minimalist, sans-serif typographic style. The primary objective is readability across different zoom levels and print media.

### Font Family and Selection
*   **Primary Font:** Helvetica is the preferred font family [scientific-figure-making/references/design-theory.md:9-10]().
*   **Fallback Stack:** To ensure portability across systems (e.g., Linux servers vs. macOS workstations), the `FigureStyle` class and `apply_publication_style` function use a fallback sequence: `["Arial", "Helvetica", "DejaVu Sans", "sans-serif"]` [scientific-figure-making/references/api.md:40-40](), [scientific-figure-making/references/design-theory.md:95-95]().
*   **LaTeX Integration:** For math-heavy labels, `text.usetex = True` is supported and utilized in approximately 25% of the repository's scripts [scientific-figure-making/references/design-theory.md:19-20]().

### Size Hierarchy
The repository distinguishes between two main figure types to determine font and line weights:

| Figure Type | Font Size (`font.size`) | Spine Width (`axes.linewidth`) |
| :--- | :--- | :--- |
| **Large-panel Bar Charts** | 24pt | 3.0 |
| **Compact Analytic Plots** | 15-16pt | 2.0 - 2.5 |

Sources: [scientific-figure-making/references/api.md:43-44](), [scientific-figure-making/references/design-theory.md:13-15]()

## Semantic Color Mapping

The `PALETTE` constant defines a semantic color system where colors represent the role of the data rather than just aesthetic preference [scientific-figure-making/references/api.md:9-11]().

### The PALETTE Mapping
*   **Proposed Methods (Blues):** `#0F4D92` (Main) and `#3775BA` (Secondary). Used for the primary contribution of the paper [scientific-figure-making/references/api.md:15-16](), [scientific-figure-making/references/design-theory.md:51-51]().
*   **Improvements/Positives (Greens):** `#DDF3DE`, `#AADCA9`, `#8BCF8B`. Used for incremental gains or related positive results [scientific-figure-making/references/api.md:17-17](), [scientific-figure-making/references/design-theory.md:52-52]().
*   **Baselines/Contrasts (Reds):** `#F6CFCB`, `#E9A6A1`, `#B64342`. Used for alternative methods, baselines, or contrasting data [scientific-figure-making/references/api.md:18-18](), [scientific-figure-making/references/design-theory.md:53-53]().
*   **Background/Neutral (Grays):** `#CFCECE`. Used for background categories or reference levels [scientific-figure-making/references/api.md:19-19](), [scientific-figure-making/references/design-theory.md:54-54]().

### Color Logic Flow
The following diagram illustrates how data roles are mapped to specific hex codes in the `PALETTE` dictionary.

**Data Role to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        P["Proposed Method"]
        I["Improvement"]
        B["Baseline"]
        N["Neutral Context"]
    end

    subgraph "Code Entity Space (PALETTE)"
        blue_main["PALETTE['blue_main'] (#0F4D92)"]
        green_3["PALETTE['green_3'] (#8BCF8B)"]
        red_strong["PALETTE['red_strong'] (#B64342)"]
        neutral["PALETTE['neutral'] (#CFCECE)"]
    end

    P --> blue_main
    I --> green_3
    B --> red_strong
    N --> neutral
```
Sources: [scientific-figure-making/references/api.md:14-24](), [scientific-figure-making/references/design-theory.md:36-55]()

## Axes Cleanup and Layout

A core tenet of the design theory is the removal of non-data ink to reduce cognitive load.

*   **Spine Removal:** Top and right spines are disabled by default (`axes.spines.right = False`, `axes.spines.top = False`) [scientific-figure-making/references/design-theory.md:17-18]().
*   **Legend Framing:** Legends are rendered without frames (`legend.frameon = False`) to prevent overlapping with data points [scientific-figure-making/references/design-theory.md:100-100]().
*   **Finalization:** The `finalize_figure()` function applies `tight_layout` with a default padding of `0.05` to `2.0` depending on complexity [scientific-figure-making/references/api.md:68-68](), [scientific-figure-making/references/design-theory.md:30-31]().

## Export Policy and DPI Standards

The repository prioritizes vector formats for scalability and high-DPI rasters for quick previews and dense panels.

### Format and Resolution
*   **Vector Policy:** PDF and SVG are the preferred formats for final paper submission to ensure text remains editable and shapes remain sharp [scientific-figure-making/references/api.md:70-70]().
*   **Editable Text:** `svg.fonttype = 'none'` is set to ensure that text in SVG exports is preserved as text objects rather than paths [scientific-figure-making/references/design-theory.md:22-22]().
*   **DPI Standards:**
    *   **300 DPI:** Standard for most plots and illustrations [scientific-figure-making/references/design-theory.md:27-27]().
    *   **600 DPI:** Mandatory for dense bar panels (e.g., `figure_ImmunoStruct`) where fine details or annotations are required [scientific-figure-making/references/design-theory.md:28-28]().

### Export Implementation Flow
The following diagram maps the logical export process to the `finalize_figure` implementation.

**Export Logic and DPI Selection**
```mermaid
graph TD
    Start["Call finalize_figure()"] --> CheckDPI{"Check Plot Type"}
    
    CheckDPI -- "Standard Plot" --> DPI300["dpi=300"]
    CheckDPI -- "Dense Bar Panel" --> DPI600["dpi=600 (e.g. ImmunoStruct)"]
    
    DPI300 --> FormatSelect{"Select Formats"}
    DPI600 --> FormatSelect
    
    FormatSelect -- "Vector" --> PDF["Export .pdf / .svg"]
    FormatSelect -- "Raster" --> PNG["Export .png"]
    
    PDF --> Save["Create Parent Dirs & Save"]
    PNG --> Save
    
    subgraph "API Implementation"
        finalize_figure["finalize_figure(fig, out_path, formats, dpi)"]
    end
    
    Save -.-> finalize_figure
```
Sources: [scientific-figure-making/references/api.md:68-74](), [scientific-figure-making/references/design-theory.md:24-33]()

## Print Safety and Encoding
Beyond color, the design theory incorporates redundant encoding for grayscale accessibility:
1.  **Edge Treatment:** Bars utilize black edges (`edgecolor='black'`) with a `linewidth` of 1.5 to 3.0 to provide sharp separation [scientific-figure-making/references/design-theory.md:72-72]().
2.  **Hatch Patterns:** Slashes, dots, or backslashes are used for subtype overlays, allowing different categories to be distinguished even if the hue is identical in grayscale [scientific-figure-making/references/design-theory.md:74-74]().
3.  **Alpha Gradients:** In ablation studies, `alpha` levels (0.2 to 1.0) represent the "completeness" of a method using a single primary color [scientific-figure-making/references/design-theory.md:73-73]().

Sources: [scientific-figure-making/references/design-theory.md:68-75]()

---

# Page: Common Patterns: Layouts, Legends, and Print Safety

# Common Patterns: Layouts, Legends, and Print Safety

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scientific-figure-making/references/common-patterns.md](scientific-figure-making/references/common-patterns.md)
- [scientific-figure-making/references/tutorials.md](scientific-figure-making/references/tutorials.md)

</details>



This page documents the reusable architectural and design patterns used across the `figures4papers` repository. These patterns ensure that figures remain legible in high-density multi-panel layouts, maintain clarity in grayscale print environments, and adhere to the semantic styling required for top-tier scientific publications.

## Multi-Panel Coordination and Layouts

The repository favors a structured approach to multi-panel figures, often utilizing `GridSpec` or standard `plt.subplots` with specific aspect ratio constraints.

### Ultra-Wide Aspect Ratios
For figures comparing 3-4 metrics or containing many categorical groups in a single row, an ultra-wide canvas is standard [scientific-figure-making/references/common-patterns.md:7-9]().
*   **Dimensions:** Common ratios include `figsize=(45, 12)` or `(28, 6)`, typically maintaining a width 3-4x the height [scientific-figure-making/references/common-patterns.md:11-12]().
*   **Purpose:** This prevents vertical crowding of labels and allows for a natural left-to-right scan of comparative data [scientific-figure-making/references/common-patterns.md:13-13]().

### Dedicated Legend-Only Axes
To prevent legends from obscuring data in dense plots, the "Legend Panel" pattern is employed [scientific-figure-making/references/common-patterns.md:17-19]().

**Implementation Logic:**
1.  Reserve an extra subplot in the grid (e.g., the last index of a 1x3 or 2x2 grid) [scientific-figure-making/references/tutorials.md:55-55]().
2.  Disable all axis decorators using `ax.set_axis_off()` [scientific-figure-making/references/tutorials.md:80-80]().
3.  Extract handles and labels from a data-bearing axis using `get_legend_handles_labels()` and render them on the blank axis [scientific-figure-making/references/tutorials.md:79-81]().

### Layout and Legend Flow
The following diagram illustrates the data flow from plotting axes to the dedicated legend panel.

**Figure Layout and Legend Coordination**
```mermaid
graph TD
    subgraph "Figure Construction"
        GS["GridSpec / subplots(1, 3)"] --> AX0["axes[0]: Data Plot"]
        GS --> AX1["axes[1]: Data Plot"]
        GS --> AX2["axes[2]: Legend Panel"]
    end

    AX0 -->|"get_legend_handles_labels()"| H["Handles & Labels"]
    AX2 -->|"set_axis_off()"| BLANK["Blank Canvas"]
    H -->|"ax.legend(handles, labels)"| AX2
    
    style AX2 stroke-dasharray: 5 5
```
Sources: [scientific-figure-making/references/tutorials.md:67-83](), [scientific-figure-making/references/common-patterns.md:21-25]()

---

## Data Presentation Patterns

### Dynamic Y-Axis Scaling
To highlight significant differences that might be "squashed" by a zero-baseline, axes are dynamically scaled to the relevant data range [scientific-figure-making/references/common-patterns.md:38-40]().
*   **Pattern:** Set limits using `data.min() - margin` to `data.max() + margin` [scientific-figure-making/references/common-patterns.md:42-42]().
*   **Constraint:** Avoid fixed 0-100 scales if all data points reside between 85-95; use a tight range like 80-100 instead [scientific-figure-making/references/common-patterns.md:43-43]().

### Categorical Axis Optimization
When categorical labels (e.g., method names) are already present in a shared legend, x-axis tick labels are often suppressed to reduce visual clutter [scientific-figure-making/references/common-patterns.md:29-31]().
*   **Implementation:** Use `ax.set_xticks([])` or pass empty lists to tick setters [scientific-figure-making/references/common-patterns.md:33-33]().

---

## Print Safety and Accessibility

Scientific figures must remain interpretable when printed in grayscale or viewed by readers with color vision deficiencies.

### Print-Safe Bar Separation
Bars are distinguished by more than just their `facecolor` [scientific-figure-making/references/common-patterns.md:47-49]().
*   **Edge Separation:** Explicit `edgecolor='black'` and `linewidth` between 1.5 and 3.0 are applied to every bar [scientific-figure-making/references/common-patterns.md:51-51]().
*   **Hatch Patterns:** Ablation studies or subgroups utilize hatching (e.g., `'/'`, `'\\'`, `'.'`) to maintain identity in grayscale [scientific-figure-making/references/common-patterns.md:52-52]().

### Semantic Color Mapping
The `PALETTE` constant (defined in the API reference) is used to map colors to experimental roles consistently [scientific-figure-making/references/common-patterns.md:56-58]().

| Category | Color Mapping | Purpose |
| :--- | :--- | :--- |
| **Proposed** | `PALETTE["blue_main"]` | Primary method or key result [scientific-figure-making/references/common-patterns.md:60-60]() |
| **Improvement**| `PALETTE["green_3"]` | Positive variants or enhancements [scientific-figure-making/references/common-patterns.md:61-61]() |
| **Baseline** | `PALETTE["red_strong"]` | Comparisons, contrasts, or alternatives [scientific-figure-making/references/common-patterns.md:62-62]() |
| **Reference** | Neutral / Grey | Background categories or theoretical limits [scientific-figure-making/references/common-patterns.md:63-63]() |

**Print Safety Entity Mapping**
```mermaid
graph LR
    subgraph "Code Entities"
        P["PALETTE"]
        MB["make_grouped_bar()"]
        AB["annotate_bars()"]
    end

    subgraph "Visual Implementation"
        EC["edgecolor='black'"]
        LW["linewidth=2.0"]
        HT["hatch=['/', '\\\\', '.']"]
    end

    MB -->|"uses"| P
    MB -->|"applies"| EC
    MB -->|"applies"| LW
    MB -->|"optionally applies"| HT
```
Sources: [scientific-figure-making/references/common-patterns.md:47-66](), [scientific-figure-making/references/tutorials.md:38-42]()

---

## Implementation Reference

| Pattern | Key Code Symbols | Reference File |
| :--- | :--- | :--- |
| **Legend Panel** | `ax.set_axis_off()`, `ax.legend()` | [scientific-figure-making/references/tutorials.md:78-81]() |
| **Grouped Bar** | `make_grouped_bar()`, `PALETTE` | [scientific-figure-making/references/tutorials.md:38-42]() |
| **Trend Lines** | `make_trend()`, `create_subplots()` | [scientific-figure-making/references/tutorials.md:73-75]() |
| **Finalization** | `finalize_figure(fig, path, dpi=300)` | [scientific-figure-making/references/tutorials.md:44-44]() |

Sources: [scientific-figure-making/references/tutorials.md:1-136](), [scientific-figure-making/references/common-patterns.md:1-75]()

---

# Page: Project Figure Implementations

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

# Page: figure_VIGIL: Vision-Language Model Evaluation

# figure_VIGIL: Vision-Language Model Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [figure_VIGIL/figures/comparison_posttraining.png](figure_VIGIL/figures/comparison_posttraining.png)
- [figure_VIGIL/figures/comparison_radar.png](figure_VIGIL/figures/comparison_radar.png)
- [figure_VIGIL/plot_comparison_radar.py](figure_VIGIL/plot_comparison_radar.py)
- [figure_VIGIL/plot_posttraining.py](figure_VIGIL/plot_posttraining.py)

</details>



The `figure_VIGIL` project provides visualization tools for evaluating Vision-Language Models (VLMs) across various benchmarks. It focuses on two primary visualization types: a complex radar (spider) chart for multi-benchmark performance comparison and a trend line plot for post-training performance analysis.

## 1. Radar Chart: Multi-Benchmark Comparison

The script `plot_comparison_radar.py` implements a custom radar chart to compare methods like DPO, DA-DPO, and VIGIL across several vision-dependent benchmarks including POPE, MathVista, and MMBench [figure_VIGIL/plot_comparison_radar.py:6-31]().

### 1.1 Implementation Details
The radar chart uses a `polar` projection [figure_VIGIL/plot_comparison_radar.py:61]() but suppresses standard polar spines and grids to render a custom concentric polygon grid [figure_VIGIL/plot_comparison_radar.py:100-103]().

**Key Features:**
*   **Per-Spoke Normalization:** Each benchmark (spoke) has a unique range of values defined in `benchmark_radii` [figure_VIGIL/plot_comparison_radar.py:49-53](). Data is normalized to a fixed display range of 45–90 [figure_VIGIL/plot_comparison_radar.py:90]().
*   **Custom Grid Rendering:** Instead of circular grids, the script draws concentric polygons connecting the benchmark-specific tick values across all spokes [figure_VIGIL/plot_comparison_radar.py:111-127]().
*   **NaN Handling:** If a value is missing (`NaN`), the script fills it with the mean of the other values in the array or zero if all are missing [figure_VIGIL/plot_comparison_radar.py:76-80]().
*   **Label Offsets:** Benchmark labels are dynamically offset based on their angular position to prevent overlap [figure_VIGIL/plot_comparison_radar.py:153-156]().

### 1.2 Data Schema
The `data_comparison` dictionary structures the input for the radar plot.

| Key | Type | Description |
| :--- | :--- | :--- |
| `methods` | `list[str]` | Names of the models/methods being compared [figure_VIGIL/plot_comparison_radar.py:7-11](). |
| `colors` | `list[str]` | Hex color codes mapped to methods [figure_VIGIL/plot_comparison_radar.py:12-16](). |
| `results` | `dict` | Mapping of "Model Name\nBenchmark" to a `np.array` of scores [figure_VIGIL/plot_comparison_radar.py:17-30](). |

**Sources:** [figure_VIGIL/plot_comparison_radar.py:6-31](), [figure_VIGIL/plot_comparison_radar.py:39-163]()

## 2. Post-Training Trend Lines

The `plot_posttraining.py` script visualizes the performance improvement of models over the course of post-training steps. It utilizes advanced Matplotlib collections to create gradient effects on trend lines.

### 2.1 Gradient Line Implementation
To emphasize the progression of training, the script uses `LineCollection` to render lines with an alpha gradient [figure_VIGIL/plot_posttraining.py:5-6]().

*   **Segment Creation:** Each line is broken into segments between data points [figure_VIGIL/plot_posttraining.py:44-45]().
*   **Alpha Gradients:** A linear space of alpha values (from 0.3 to 0.9) is applied to the segments, making the line appear more solid as training progresses [figure_VIGIL/plot_posttraining.py:47-51]().
*   **Baseline Reference:** A horizontal dashed line represents the "SFT only" (Supervised Fine-Tuning) baseline [figure_VIGIL/plot_posttraining.py:40]().

### 2.2 System Architecture: Trend Plotting

The following diagram illustrates the flow from raw data to the specialized `LineCollection` rendering.

**VIGIL Trend Visualization Flow**
```mermaid
graph TD
    subgraph "Data Space"
        D["data_posttraining"] --> |"steps"| X["x_pos (np.arange)"]
        D --> |"results"| Y["y (Performance)"]
    end

    subgraph "Rendering Logic (plot_curves)"
        X & Y --> SEG["np.stack segments"]
        ALPHA["np.linspace(0.3, 0.9)"] --> LC["LineCollection"]
        SEG --> LC
        LC --> AX["ax.add_collection"]
        BASE["results[0][0]"] --> HL["ax.axhline (Baseline)"]
    end

    subgraph "Output"
        AX & HL --> FIG["comparison_posttraining.png"]
    end
```
**Sources:** [figure_VIGIL/plot_posttraining.py:10-27](), [figure_VIGIL/plot_posttraining.py:30-72]()

## 3. Code Entity Mapping

This section bridges the logical benchmark concepts to the specific implementation entities within the scripts.

**Radar Plot Entity Mapping**
```mermaid
classDiagram
    class DataSchema {
        +list methods
        +list colors
        +dict results
    }
    class PlottingLogic {
        +plot_radar(data)
        +_task_suffix(name)
        +limits_for_benchmark(bench)
    }
    class PolarCustomization {
        +ax.set_theta_zero_location('N')
        +ax.plot(angles_closed, contour_val)
        +ax.text(angle, display_r, lbl)
    }

    DataSchema --|> PlottingLogic : "Input"
    PlottingLogic --> PolarCustomization : "Uses"
```

| Natural Language Concept | Code Entity | File |
| :--- | :--- | :--- |
| Normalization Range | `45` to `90` | [figure_VIGIL/plot_comparison_radar.py:90]() |
| Benchmark Categories | `benchmark_radii` | [figure_VIGIL/plot_comparison_radar.py:49]() |
| Model Colors | `data_comparison['colors']` | [figure_VIGIL/plot_comparison_radar.py:12]() |
| Gradient Segments | `LineCollection(segments)` | [figure_VIGIL/plot_posttraining.py:50]() |
| Legend Handling | `Line2D` handles | [figure_VIGIL/plot_posttraining.py:55-57]() |

**Sources:** [figure_VIGIL/plot_comparison_radar.py:6-163](), [figure_VIGIL/plot_posttraining.py:10-72]()

---

# Page: figure_brainteaser: LLM Reasoning Benchmarks

# figure_brainteaser: LLM Reasoning Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [figure_brainteaser/figures/brute_force.png](figure_brainteaser/figures/brute_force.png)
- [figure_brainteaser/figures/correctness_by_category.png](figure_brainteaser/figures/correctness_by_category.png)
- [figure_brainteaser/figures/correctness_by_subcategory.png](figure_brainteaser/figures/correctness_by_subcategory.png)
- [figure_brainteaser/figures/rewriting.png](figure_brainteaser/figures/rewriting.png)
- [figure_brainteaser/figures/selfcorrection_math.png](figure_brainteaser/figures/selfcorrection_math.png)
- [figure_brainteaser/plot_brute_force.py](figure_brainteaser/plot_brute_force.py)
- [figure_brainteaser/plot_correctness_by_category.py](figure_brainteaser/plot_correctness_by_category.py)
- [figure_brainteaser/plot_correctness_by_subcategory.py](figure_brainteaser/plot_correctness_by_subcategory.py)
- [figure_brainteaser/plot_rewriting.py](figure_brainteaser/plot_rewriting.py)
- [figure_brainteaser/plot_selfcorrection_math.py](figure_brainteaser/plot_selfcorrection_math.py)

</details>



The `figure_brainteaser` project documents the evaluation of Large Language Model (LLM) reasoning capabilities across mathematical and logical domains. It features a suite of plotting scripts that analyze model performance (DeepSeek, Gemini, OpenAI o3) through various lenses: correctness by category, brute-force reasoning probabilities, self-correction dynamics, and the impact of prompt rewriting.

## Overview and Implementation

The project utilizes `matplotlib.gridspec` for complex multi-panel layouts and implements print-safe visualization techniques, such as hatch patterns for bar charts and `path_effects` for high-contrast text overlays within bars.

### Data Flow and Layout Strategy

The scripts follow a consistent lifecycle:
1.  **Data Definition**: Hardcoded dictionaries (e.g., `data_brute_force_math`, `data_math_by_category`) store method names, hex colors, and result matrices.
2.  **Global Styling**: Standardized `rcParams` for Helvetica typography and axis spine removal [figure_brainteaser/plot_brute_force.py:107-111]().
3.  **GridSpec Layout**: Large-scale figures (up to 96 inches wide) are partitioned into subplots using `gridspec.GridSpec` [figure_brainteaser/plot_correctness_by_subcategory.py:78-80]().
4.  **Legend Extraction**: Dedicated axes are often used to display legends by plotting invisible bars and calling `ax.set_axis_off()` [figure_brainteaser/plot_rewriting.py:82-100]().

### Component Architecture

The following diagram bridges the logical reasoning benchmarks to the specific code entities responsible for their visualization.

**Reasoning Benchmark Visualization Bridge**
```mermaid
graph TD
    subgraph "Natural Language Reasoning Concepts"
        A["Correctness by Domain"]
        B["Brute Force Probabilities"]
        C["Self-Correction Analysis"]
        D["Rewriting Impact"]
    end

    subgraph "Code Entity Space (figure_brainteaser/)"
        A1["plot_correctness_by_category.py"]
        A2["plot_correctness_by_subcategory.py"]
        B1["plot_brute_force.py"]
        C1["plot_selfcorrection_math.py"]
        D1["plot_rewriting.py"]
    end

    subgraph "Plotting Techniques"
        T1["GridSpec Layouts"]
        T2["Hatch Patterns"]
        T3["path_effects.Stroke"]
        T4["ax.set_axis_off() Legend"]
    end

    A --> A1
    A --> A2
    B --> B1
    C --> C1
    D --> D1

    A1 & A2 & B1 & C1 & D1 --> T1
    B1 & D1 --> T2
    B1 --> T3
    C1 & D1 --> T4
```
Sources: [figure_brainteaser/plot_brute_force.py:1-5](), [figure_brainteaser/plot_correctness_by_subcategory.py:1-4](), [figure_brainteaser/plot_selfcorrection_math.py:1-4](), [figure_brainteaser/plot_rewriting.py:1-4]()

---

## Plotting Scripts

### 1. Brute Force Analysis (`plot_brute_force.py`)
This script visualizes the probability of "brute force" reasoning across different prompt types (CoT, Math, Hint, Math+Hint). It employs a stacked bar chart where each bar represents a model's performance, further divided into subtypes like "Only Model brute force" or "Both brute force" [figure_brainteaser/plot_brute_force.py:20-23]().

**Key Features:**
*   **Hatch-based Separation**: Uses different hatch styles (`/`, `\`, `x`) to distinguish stacked segments for print safety [figure_brainteaser/plot_brute_force.py:24]().
*   **In-Bar Annotations**: Uses `path_effects.Stroke` to create a black outline around yellow text, ensuring readability against varied bar colors [figure_brainteaser/plot_brute_force.py:140-143]().

### 2. Correctness by Category and Subcategory
These scripts decompose model performance across specific domains (e.g., Geometry, Number Theory, Logic) and sub-domains (e.g., 0D, 1D, Liars, Communication).

*   **`plot_correctness_by_category.py`**: A 2x4 grid comparing Math and Logic domains [figure_brainteaser/plot_correctness_by_category.py:81]().
*   **`plot_correctness_by_subcategory.py`**: An ultra-wide 2x13 grid providing granular performance data [figure_brainteaser/plot_correctness_by_subcategory.py:80]().

### 3. Self-Correction Analysis (`plot_selfcorrection_math.py`)
Analyzes how models respond to corrections, distinguishing between **LLM-correcting-LLM** (e.g., Fault denial, Valid correction) and **LLM-correcting-human** (e.g., False confession, Justified denial) [figure_brainteaser/plot_selfcorrection_math.py:15-19, 37-39]().

### 4. Rewriting Impact (`plot_rewriting.py`)
Evaluates the delta in performance before and after prompt rewriting. It tracks the flow of results, such as `correct -> incorrect` vs. `incorrect -> correct` [figure_brainteaser/plot_rewriting.py:14]().

---

## Implementation Details

### Stacked Bar Logic
The brute force script calculates the bottom of each bar segment using `np.cumsum` to ensure accurate stacking of probabilities.

**Stacked Bar Construction**
```mermaid
sequenceDiagram
    participant S as plot_brute_force.py
    participant D as data_brute_force_math
    participant A as Axes

    S->>D: Get base segment (subtype 0)
    S->>A: ax.bar(..., hatch=hatch_styles[0])
    loop for subtype_idx 1 to 3
        S->>D: Get current segment data
        S->>D: Calculate bottom via np.cumsum(data, axis=1)
        S->>A: ax.bar(..., bottom=calculated_bottom, hatch=hatch_styles[subtype_idx])
    end
    S->>A: ax.text(..., path_effects=[Stroke, Normal])
```
Sources: [figure_brainteaser/plot_brute_force.py:120-157]()

### Summary of Plot Parameters

| Script | Layout (Rows x Cols) | Key Metrics | Visual Features |
| :--- | :--- | :--- | :--- |
| `plot_brute_force.py` | 2 x 5 | Probability (0.0 - 1.0) | Stacked bars, hatches, path effects |
| `plot_correctness_by_category.py` | 2 x 4 | Probability | Grouped bars, empty-ax legend |
| `plot_correctness_by_subcategory.py` | 2 x 13 | Probability | Ultra-wide aspect ratio |
| `plot_selfcorrection_math.py` | 2 x 5 | Probability | LLM vs. Human correction panels |
| `plot_rewriting.py` | 2 x 2 | Probability | Multi-hatch legend, Before/After bars |

Sources: [figure_brainteaser/plot_brute_force.py:115](), [figure_brainteaser/plot_correctness_by_category.py:81](), [figure_brainteaser/plot_correctness_by_subcategory.py:80](), [figure_brainteaser/plot_selfcorrection_math.py:57](), [figure_brainteaser/plot_rewriting.py:33]()

---

# Page: figure_ImmunoStruct: Immunogenicity Prediction

# figure_ImmunoStruct: Immunogenicity Prediction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/ImmunoStruct_contrastive.png](assets/ImmunoStruct_contrastive.png)
- [assets/ImmunoStruct_results_IEDB.png](assets/ImmunoStruct_results_IEDB.png)
- [figure_ImmunoStruct/figures/bars_ablation_IEDB.png](figure_ImmunoStruct/figures/bars_ablation_IEDB.png)
- [figure_ImmunoStruct/figures/bars_comparison_IEDB.png](figure_ImmunoStruct/figures/bars_comparison_IEDB.png)
- [figure_ImmunoStruct/plot_bars.py](figure_ImmunoStruct/plot_bars.py)
- [figure_ImmunoStruct/raw_data.py](figure_ImmunoStruct/raw_data.py)

</details>



The `figure_ImmunoStruct` project documents the performance and ablation studies of the **ImmunoStruct** model, a deep learning framework for predicting the immunogenicity of peptide-MHC complexes. The visualizations compare ImmunoStruct against established baselines (e.g., Prime-2.1, NetMHCpan, BigMHC) across IEDB and Cancer datasets using metrics such as AUROC, AUPRC, and Mean PPVn.

## Data Schema and Source Metrics

Data for all ImmunoStruct figures is centralized in `figure_ImmunoStruct/raw_data.py`. The data is structured into four primary dictionaries: `data_comparison_IEDB`, `data_ablation_IEDB`, `data_comparison_Cancer`, and `data_ablation_Cancer` [figure_ImmunoStruct/raw_data.py:4-125]().

### Key Data Structures
| Variable | Description | Metrics Tracked |
| :--- | :--- | :--- |
| `data_comparison_*` | Benchmarking vs. baselines (NetMHCpan, BigMHC, etc.) | AUROC, AUPRC, Mean PPVn |
| `data_ablation_IEDB` | Performance across 12 architectural combinations | AUROC, AUPRC, Mean PPVn |
| `data_ablation_Cancer` | Impact of Transfer Learning and Contrastive Learning | AUROC, AUPRC, Mean PPVn |

The metrics include mean values and standard deviations, often normalized by the square root of the number of runs (e.g., `np.sqrt(5)`) to represent standard error [figure_ImmunoStruct/raw_data.py:21-30]().

Sources: [figure_ImmunoStruct/raw_data.py:1-126]()

## Implementation: plot_bars.py

The script `figure_ImmunoStruct/plot_bars.py` generates high-resolution (600 DPI) bar charts. It follows a modular layout strategy using Matplotlib's `add_subplot` to create multi-panel figures for different metrics.

### Ablation Component Decoding
Ablation studies use a binary string encoding (e.g., `'11111'`) to represent the presence or absence of specific model components: **Structure**, **Sequence**, **Bchems**, **MMA**, and **Transfer Learning** [figure_ImmunoStruct/raw_data.py:34-36](). The function `decode_ablation()` parses these strings to generate human-readable labels for the y-axis of horizontal bar charts.

```mermaid
graph TD
    subgraph "Decoding Logic"
    A["Binary Code (e.g., '10001')"] --> B["decode_ablation()"]
    C["Component List"] --> B
    B --> D["'Structure + Transfer Learning'"]
    end
    
    subgraph "Code Entities"
    B["plot_bars.py: decode_ablation()"]
    C["raw_data.py: data_ablation_IEDB['components']"]
    end
```
Sources: [figure_ImmunoStruct/plot_bars.py:7-18](), [figure_ImmunoStruct/raw_data.py:34-36]()

### Figure Generation Flow

The plotting lifecycle involves setting global publication styles (Helvetica font, 24pt size, removed top/right spines) and executing three distinct plotting blocks [figure_ImmunoStruct/plot_bars.py:22-27]().

1.  **IEDB Comparison**: A 4-column layout where the first three columns show vertical bars for AUROC, AUPRC, and Mean PPVn. The 4th column is used exclusively for the legend [figure_ImmunoStruct/plot_bars.py:29-65]().
2.  **IEDB Ablation**: A 3-column layout using horizontal bars (`barh`). It applies a color gradient based on alpha transparency to distinguish between the 12 ablation variants [figure_ImmunoStruct/plot_bars.py:74-125]().
3.  **Cancer Comparison & Ablation**: Similar to IEDB, but includes specific baselines like `NeoaPred` [figure_ImmunoStruct/raw_data.py:71-73]() and focuses on the contribution of contrastive learning [figure_ImmunoStruct/plot_bars.py:174-183]().

### Visual Entities and Code Mapping

```mermaid
graph LR
    subgraph "Visual Elements"
    V1["Grouped Bars"]
    V2["Error Bars (yerr/xerr)"]
    V3["Color Palette"]
    V4["Decoded Labels"]
    end

    subgraph "Code Implementation"
    V1 --- C1["ax.bar() / ax.barh()"]
    V2 --- C2["data_dict['std']"]
    V3 --- C3["data_dict['colors']"]
    V4 --- C4["decode_ablation()"]
    end

    C1 --> P["plot_bars.py:32, 77"]
    C2 --> P
    C3 --> P
    C4 --> P
```
Sources: [figure_ImmunoStruct/plot_bars.py:31-65](), [figure_ImmunoStruct/plot_bars.py:76-125](), [figure_ImmunoStruct/raw_data.py:4-31]()

## Key Functions and Parameters

### `decode_ablation(data_dict)`
Iterates through binary strings in `data_dict['ablations']`. If a character is `'1'`, the corresponding component name from `data_dict['components']` is appended to a list and joined with `" + "` [figure_ImmunoStruct/plot_bars.py:7-18]().

### Plotting Parameters
*   **DPI**: Set to `600` for all exports to ensure publication quality [figure_ImmunoStruct/plot_bars.py:70, 124, 169]().
*   **Colors**: Semantic coloring is used. The proposed method (ImmunoStruct) is consistently assigned `#3775BA` (Blue) [figure_ImmunoStruct/raw_data.py:7, 73]().
*   **Error Bars**: Implementation uses `capsize=5` for standard error visualization [figure_ImmunoStruct/plot_bars.py:35, 82, 134]().
*   **Layout**: `fig.tight_layout(pad=2)` is used to prevent overlap between subplots and axis labels [figure_ImmunoStruct/plot_bars.py:67, 122, 166]().

Sources: [figure_ImmunoStruct/plot_bars.py:7-170](), [figure_ImmunoStruct/raw_data.py:4-125]()

---

# Page: figure_Dispersion: Embedding Dispersion Visualization

# figure_Dispersion: Embedding Dispersion Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/Dispersion_motivation.png](assets/Dispersion_motivation.png)
- [assets/Dispersion_observation.png](assets/Dispersion_observation.png)
- [assets/Dispersion_observation_distillation.png](assets/Dispersion_observation_distillation.png)
- [figure_Dispersion/figures/illustration.png](figure_Dispersion/figures/illustration.png)
- [figure_Dispersion/plot_idea.py](figure_Dispersion/plot_idea.py)
- [figure_Dispersion/plot_illustration.py](figure_Dispersion/plot_illustration.py)

</details>



The `figure_Dispersion` project provides mathematical and conceptual visualizations of embedding space properties, specifically focusing on dispersion mechanisms like angular spread, decorrelation, and repulsion forces. These scripts generate high-quality 3D and 2D illustrations used to explain how latent representations can be regularized or transformed.

## Overview of Scripts

The project consists of two primary plotting scripts:
1.  **plot_illustration.py**: A technical four-panel figure demonstrating mathematical operations on a sphere and in 3D space, including SLERP geodesics and 3D repulsion fields [figure_Dispersion/plot_illustration.py:1-262]().
2.  **plot_idea.py**: A conceptual figure illustrating the distribution of points within a unit ball under different constraints [figure_Dispersion/plot_idea.py:1-77]().

---

## Technical Implementation: plot_illustration.py

This script implements complex geometric visualizations using custom 3D projection classes and spherical trigonometry.

### Core Mathematical Functions
*   **`pairwise_sqdist(X)`**: Computes the squared Euclidean distance matrix for a set of points $X$ using the expansion $\|x-y\|^2 = \|x\|^2 + \|y\|^2 - 2x^Ty$ [figure_Dispersion/plot_illustration.py:12-15]().
*   **`_slerp_arc(p, q, n)`**: Implements Spherical Linear Interpolation (SLERP) to find $n$ points along the great-circle arc between two vectors $p$ and $q$ on a unit sphere [figure_Dispersion/plot_illustration.py:50-63]().
*   **`_to3d_xy(xy)`**: Projects 2D points onto the surface of a 3D unit sphere by calculating the $z$ component as $\sqrt{1 - x^2 - y^2}$ [figure_Dispersion/plot_illustration.py:42-48]().

### Visualization Components
*   **`Arrow3D`**: A custom extension of `matplotlib.patches.FancyArrowPatch` that handles 3D-to-2D coordinate projection using `proj3d.proj_transform`, allowing for consistent arrowheads in 3D plots [figure_Dispersion/plot_illustration.py:99-108]().
*   **`draw_geodesic()`**: Renders a curved path on a sphere between two points. It uses `_slerp_arc` for the path and `FancyArrowPatch` for the terminal arrowheads [figure_Dispersion/plot_illustration.py:65-97]().
*   **Lambertian Shading**: Both `plot_decorrelation` and `plot_idea` simulate 3D lighting by calculating the dot product between surface normals and a static light direction vector [figure_Dispersion/plot_illustration.py:128-133](), [figure_Dispersion/plot_idea.py:31-34]().

### Data Flow: Repulsion Force Calculation
The `plot_repulsion` function visualizes how points in 3D space exert "repel" forces on one another.

| Step | Operation | Code Reference |
| :--- | :--- | :--- |
| 1 | Generate random 3D points | [figure_Dispersion/plot_illustration.py:218-219]() |
| 2 | Compute pairwise squared distances | [figure_Dispersion/plot_illustration.py:221]() |
| 3 | Calculate force vectors | [figure_Dispersion/plot_illustration.py:224-226]() |
| 4 | Normalize and scale vectors | [figure_Dispersion/plot_illustration.py:227]() |
| 5 | Render via `Arrow3D` | [figure_Dispersion/plot_illustration.py:230-234]() |

**Sources:** [figure_Dispersion/plot_illustration.py:12-234](), [figure_Dispersion/plot_idea.py:8-50]()

---

## System Architecture Diagrams

### Mathematical Geometry Pipeline
This diagram bridges the natural language concept of "Drawing a Geodesic" to the specific code entities involved in the spherical projection.

```mermaid
graph TD
    subgraph "Input Space"
        A2D["2D Coordinates (a2d, b2d)"]
    end

    subgraph "Projection Logic"
        A2D --> T3D["_to3d_xy()"]
        T3D --> Sphere["Unit Sphere Surface"]
    end

    subgraph "Interpolation"
        Sphere --> SLERP["_slerp_arc()"]
        SLERP --> ArcPoints["n=200 points on Great Circle"]
    end

    subgraph "Rendering"
        ArcPoints --> Plot["ax.plot()"]
        ArcPoints --> FancyArrow["FancyArrowPatch"]
        FancyArrow --> Final["draw_geodesic() Result"]
    end
```
**Sources:** [figure_Dispersion/plot_illustration.py:42-97]()

### Repulsion Force Visualization Pipeline
This diagram maps the physics-based "Repulsion" concept to the `pairwise_sqdist` implementation.

```mermaid
graph LR
    subgraph "Data Generation"
        Init["Random X (N, 3)"]
    end

    subgraph "Distance Computation"
        Init --> PDist["pairwise_sqdist(X)"]
        PDist --> Diff["X[:, None] - X[None, :]"]
    end

    subgraph "Force Physics"
        Diff --> InvSq["Force ∝ 1/dist^2"]
        InvSq --> SumForces["np.sum(forces, axis=1)"]
    end

    subgraph "3D Display"
        SumForces --> Scale["safe_scale()"]
        Scale --> Render["Arrow3D Class"]
    end
```
**Sources:** [figure_Dispersion/plot_illustration.py:12-20](), [figure_Dispersion/plot_illustration.py:221-234]()

---

## Key Function Reference

### plot_illustration.py Helpers

| Function | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `nice_axes` | Custom 3D axis styling | Uses `ax.quiver` for x, y, z arrows and hides standard panes [21-40](). |
| `safe_scale` | Vector normalization | Prevents division by zero using `EPSILON` [17-19](). |
| `plot_decorrelation` | Ellipsoid-to-Sphere mapping | Uses `imshow` with custom `mask_e` and `mask_s` [110-168](). |
| `plot_orthogonal` | Orthogonality visualization | Renders 3D vectors and their projections [240-262](). |

### plot_idea.py Helpers

| Function | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `sample_points_in_ball` | Data generation | Samples $r$ via $\sqrt{U(0, 0.95)}$ to ensure uniform area density [8-13](). |
| `plot_ball_with_points` | Conceptual rendering | Renders a shaded circle with dashed lines to the origin [15-50](). |

**Sources:** [figure_Dispersion/plot_illustration.py:17-262](), [figure_Dispersion/plot_idea.py:8-50]()

---

# Page: figure_RNAGenScape: mRNA Sequence Optimization

# figure_RNAGenScape: mRNA Sequence Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/RNAGenScape_schematic.png](assets/RNAGenScape_schematic.png)
- [figure_Cflows/figures/diffusion_swiss_roll.png](figure_Cflows/figures/diffusion_swiss_roll.png)
- [figure_Cflows/figures/fig2_comparison_GeneRegulatory.pdf](figure_Cflows/figures/fig2_comparison_GeneRegulatory.pdf)
- [figure_Cflows/figures/fig2_comparison_GeneRegulatory.png](figure_Cflows/figures/fig2_comparison_GeneRegulatory.png)
- [figure_RNAGenScape/figures/results_sweep.png](figure_RNAGenScape/figures/results_sweep.png)
- [figure_RNAGenScape/plot_comparison.py](figure_RNAGenScape/plot_comparison.py)
- [figure_RNAGenScape/plot_hole_manifold.py](figure_RNAGenScape/plot_hole_manifold.py)
- [figure_RNAGenScape/plot_manifold.py](figure_RNAGenScape/plot_manifold.py)
- [figure_RNAGenScape/plot_sweep.py](figure_RNAGenScape/plot_sweep.py)

</details>



## Overview
The `figure_RNAGenScape` project documents the visualization suite for the RNAGenScape paper, focusing on the optimization of mRNA sequences. The scripts generate 3D energy landscapes, comparative performance metrics across multiple baselines (VAE, DDPM, LDM, etc.), and optimization sweep trends. These visualizations demonstrate how RNAGenScape navigates the sequence-property manifold compared to traditional generative models and property optimization methods.

## Energy Landscape Visualization
The repository provides two primary scripts for visualizing the sequence-property manifold as a 3D surface.

### Smooth Manifold Surface
`plot_manifold.py` generates a 3D surface plot representing a multi-well energy landscape. The surface is defined by a sum of Gaussian exponentials to create various "peaks" and "valleys" representing sequence properties [figure_RNAGenScape/plot_manifold.py:6-15]().

**Implementation Details:**
- **Coordinate Generation:** Uses `np.meshgrid` to create a grid across the [-3, 3] range [figure_RNAGenScape/plot_manifold.py:19-21]().
- **Surface Rendering:** Employs `ax.plot_surface` with the `coolwarm` colormap and `antialiased=True` for smooth shading [figure_RNAGenScape/plot_manifold.py:31-38]().
- **Aesthetics:** Removes all axis ticks, panes, and lines to provide a clean, abstract representation of the manifold [figure_RNAGenScape/plot_manifold.py:47-55]().

### Manifold with Gaps
`plot_hole_manifold.py` extends the surface visualization to illustrate "holes" or "gray patches" in the manifold, representing regions of sequence space that are invalid or poorly modeled.

**Implementation Details:**
- **Patch Generation:** Randomly samples 30 patch centers while ensuring they do not overlap with the primary peak (the optimization target) using a `r_forbid` radius [figure_RNAGenScape/plot_hole_manifold.py:26-46]().
- **Masking:** Creates a boolean mask where sequence coordinates fall within a radius `r` of any patch center [figure_RNAGenScape/plot_hole_manifold.py:48-50]().
- **Custom Colormap:** Defines a `softgreen` linear segmented colormap [figure_RNAGenScape/plot_hole_manifold.py:52-54]().
- **Facecolor Mapping:** Manually assigns colors to surface faces, setting masked "hole" regions to a semi-transparent gray `[0.7, 0.7, 0.7, 0.5]` [figure_RNAGenScape/plot_hole_manifold.py:57-59]().

### Data Flow: Manifold Generation
```mermaid
graph TD
    subgraph "Geometry Engine"
        A["np.linspace"] --> B["np.meshgrid"]
        B --> C["function(x, y)"]
        C --> D["Z (Energy/Property)"]
    end

    subgraph "Visual Mapping"
        D --> E{"Plot Type"}
        E -- "Smooth" --> F["plot_surface(cmap='coolwarm')"]
        E -- "Holes" --> G["Manual facecolors with Mask"]
    end

    subgraph "Output"
        F --> H["manifold.png"]
        G --> I["manifold_holes.png"]
    end
```
Sources: [figure_RNAGenScape/plot_manifold.py:6-61](), [figure_RNAGenScape/plot_hole_manifold.py:6-82]()

## Comparative Performance Analysis
`plot_comparison.py` handles multi-metric comparisons between RNAGenScape and thirteen baselines, including VAE, DDPM, LDM, FM, DiffAb, IgLM, and various NOS (Neural Optimization Search) variants [figure_RNAGenScape/plot_comparison.py:8-15]().

### Inference Throughput
The script calculates and plots inference speed as samples per millisecond.
- **Scaling:** Uses a logarithmic scale (`ax.set_yscale('log')`) to handle the vast difference in throughput between simple generative models and complex optimization methods [figure_RNAGenScape/plot_comparison.py:101]().
- **Annotations:** Values are explicitly annotated on top of bars for readability [figure_RNAGenScape/plot_comparison.py:106-107]().

### Dataset Comparisons (OpenVaccine & Zebrafish)
The performance metrics include:
- **Median Delta Change:** The property improvement relative to the starting sequence [figure_RNAGenScape/plot_comparison.py:24-25]().
- **Success Rate (Percentage Improved):** The fraction of optimized sequences that outperformed the baseline [figure_RNAGenScape/plot_comparison.py:26-27]().

### Comparison Logic and Visuals
```mermaid
graph LR
    subgraph "Baselines"
        B1["Generative: VAE, DDPM, LDM, FM"]
        B2["Antibody/RNA: DiffAb, IgLM"]
        B3["Optimization: NOS, OAE+MCMC"]
    end

    subgraph "plot_comparison.py"
        P1["results_inference"]
        P2["results_openvaccine_*"]
        P3["results_zebrafish_*"]
        
        P1 --> BarSpeed["Throughput Bar Chart"]
        P2 & P3 --> Heatmap["Property Improvement Heatmap"]
    end

    BarSpeed --> Out1["results_comparison_speed.png"]
    Heatmap --> Out2["results_comparison_properties.png"]
```
Sources: [figure_RNAGenScape/plot_comparison.py:7-111]()

## Optimization Sweep Trends
`plot_sweep.py` visualizes the trajectory of property improvement over optimization steps. It compares the dynamics of increasing vs. decreasing a target property [figure_RNAGenScape/plot_sweep.py:17-24]().

### Key Plot Components
- **Subplots:** Two panels representing "Median change in property" and "Success rate" [figure_RNAGenScape/plot_sweep.py:38-41]().
- **Trend Lines:** Plotted for optimization steps `[1, 5, 10, 20, 40]` [figure_RNAGenScape/plot_sweep.py:36]().
- **Semantic Coloring:** 
    - **Increase Property:** Pink (`#ea84dd`) [figure_RNAGenScape/plot_sweep.py:58]().
    - **Decrease Property:** Dark Blue (`#0f4d92`) [figure_RNAGenScape/plot_sweep.py:65]().
- **Styling:** Uses Helvetica font, LaTeX rendering, and removes top/right spines for publication readiness [figure_RNAGenScape/plot_sweep.py:28-33]().

### Sweep Logic Diagram
```mermaid
graph TD
    subgraph "Data Structures"
        Inc["results_increase"]
        Dec["results_decrease"]
        Steps["x_values: [1, 5, 10, 20, 40]"]
    end

    subgraph "Plotting Loop"
        L1["ax.plot(Increase)"]
        L2["ax.plot(Decrease)"]
        L1 --> Style1["Color: #ea84dd, Marker: 'o'"]
        L2 --> Style2["Color: #0f4d92, Marker: 'o'"]
    end

    subgraph "Finalization"
        F1["MaxNLocator(nbins=5)"]
        F2["ax.legend(frameon=False)"]
        F1 & F2 --> Save["results_sweep.png"]
    end

    Inc & Dec & Steps --> Plotting
```
Sources: [figure_RNAGenScape/plot_sweep.py:17-77]()

## Technical Implementation Summary

| Script | Plot Type | Key Matplotlib Features | Primary Output |
|:---|:---|:---|:---|
| `plot_manifold.py` | 3D Surface | `plot_surface`, `coolwarm` cmap, `view_init` | `manifold.png` |
| `plot_hole_manifold.py` | 3D Surface | Manual `facecolors`, `LinearSegmentedColormap` | `manifold_holes.png` |
| `plot_comparison.py` | Bar/Heatmap | `ax.bar`, `ax.imshow`, `log` scale | `results_comparison_speed.png` |
| `plot_sweep.py` | Line/Trend | `ax.plot`, `MaxNLocator`, `tight_layout` | `results_sweep.png` |

Sources: [figure_RNAGenScape/plot_manifold.py:1-61](), [figure_RNAGenScape/plot_hole_manifold.py:1-83](), [figure_RNAGenScape/plot_comparison.py:1-112](), [figure_RNAGenScape/plot_sweep.py:1-78]()

---

# Page: figure_CellSpliceNet: Splice Site Prediction

# figure_CellSpliceNet: Splice Site Prediction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [figure_CellSpliceNet/figures/ablation.png](figure_CellSpliceNet/figures/ablation.png)
- [figure_CellSpliceNet/figures/comparison.png](figure_CellSpliceNet/figures/comparison.png)
- [figure_CellSpliceNet/plot_ablation.py](figure_CellSpliceNet/plot_ablation.py)
- [figure_CellSpliceNet/plot_comparison.py](figure_CellSpliceNet/plot_comparison.py)

</details>



The `figure_CellSpliceNet` project documents the performance and architectural ablation of **CellSpliceNet**, a multimodal deep learning model designed for splice site prediction. The visualizations focus on benchmarking against state-of-the-art models (including large language models like ESM2) and quantifying the contribution of specific biological modalities such as gene expression and protein structure.

## Overview of Figure Scripts

The project consists of two primary plotting scripts:
1.  `plot_comparison.py`: Generates a multi-panel grouped bar chart comparing CellSpliceNet against six baselines across three statistical metrics.
2.  `plot_ablation.py`: Generates a single-panel bar chart demonstrating the impact of removing specific data modalities, featuring automated reduction annotations.

### Data Flow and System Architecture

The following diagram illustrates the relationship between the data structures and the plotting logic used to generate the figures.

**CellSpliceNet Visualization Pipeline**
```mermaid
graph TD
    subgraph "Data Space"
        D1["data_ablation (Comparison)"]
        D2["data_ablation (Ablation)"]
    end

    subgraph "Logic Space"
        F1["is_dark()"]
        F2["ax.bar() with mean/std"]
        F3["ax.annotate() Reductions"]
    end

    subgraph "Output Space"
        O1["comparison.png (3-panel)"]
        O2["ablation.png (1-panel)"]
    end

    D1 -->|Iterates metrics| F2
    F2 --> F1
    F1 -->|Sets text color| O1
    
    D2 --> F2
    F2 --> F3
    F3 -->|Draws arrows/labels| O2
```
**Sources:** [figure_CellSpliceNet/plot_comparison.py:7-51](), [figure_CellSpliceNet/plot_ablation.py:7-17]()

---

## 3.6.1 Model Comparison (`plot_comparison.py`)

This script evaluates CellSpliceNet against several baseline architectures: **ViT**, **SpliceFinder**, **Pangolin**, **SpliceTransformer**, **SpliceAI**, and **ESM2** [figure_CellSpliceNet/plot_comparison.py:8-16]().

### Implementation Details
*   **Metrics:** The script plots three subplots for **Spearman correlation**, **Pearson correlation**, and **R² score** [figure_CellSpliceNet/plot_comparison.py:18]().
*   **Statistical Representation:** Each method is represented by a bar showing the `mean` across 3 runs, with vertical error bars representing the `std` [figure_CellSpliceNet/plot_comparison.py:80-86]().
*   **Layout:** Uses `gridspec.GridSpec(1, 3)` for a wide horizontal layout (45x12 inches) [figure_CellSpliceNet/plot_comparison.py:70-72]().
*   **Dynamic Styling:** The `is_dark()` function calculates the luminance of the bar color to determine if the value label text should be white or black for readability [figure_CellSpliceNet/plot_comparison.py:53-60]().

| Metric | CellSpliceNet (Mean) | ESM2 (Mean) |
| :--- | :--- | :--- |
| Spearman | 0.88 | ~0.60 |
| Pearson | 0.88 | ~0.61 |
| R² Score | 0.77 | ~0.37 |

**Sources:** [figure_CellSpliceNet/plot_comparison.py:23-50](), [figure_CellSpliceNet/plot_comparison.py:91-94]()

---

## 3.6.2 Ablation Study (`plot_ablation.py`)

The ablation script quantifies the performance drop when specific modalities are removed from the full CellSpliceNet model. The modalities tested include **Expression**, **Structure**, **ROI** (Region of Interest), and **Sequence** [figure_CellSpliceNet/plot_ablation.py:9-13]().

### Visual Annotations
The script implements a "baseline-reference" pattern to emphasize performance degradation:
1.  **Dashed Baseline:** A horizontal line (`ax.axhline`) is drawn at the level of the full CellSpliceNet result (0.88) [figure_CellSpliceNet/plot_ablation.py:53-54]().
2.  **Reduction Arrows:** For every ablation variant, a red arrow (`ax.annotate`) is drawn from the baseline down to the top of the bar [figure_CellSpliceNet/plot_ablation.py:66-67]().
3.  **Delta Labels:** The numerical reduction (e.g., `-0.04`) is printed in red text above the arrow [figure_CellSpliceNet/plot_ablation.py:70-71]().

**Ablation Mapping**
```mermaid
graph LR
    Full["CellSpliceNet (0.88)"]
    Exp["No Expression (0.84)"]
    Str["No Structure (0.82)"]
    ROI["No ROI (0.81)"]
    Seq["No Sequence (0.74)"]

    Full -.->|"-0.04"| Exp
    Full -.->|"-0.06"| Str
    Full -.->|"-0.07"| ROI
    Full -.->|"-0.14"| Seq
```
**Sources:** [figure_CellSpliceNet/plot_ablation.py:16](), [figure_CellSpliceNet/plot_ablation.py:57-71]()

---

## Technical Reference

### Key Functions

| Function | File | Description |
| :--- | :--- | :--- |
| `is_dark(color_in_hex)` | [plot_comparison.py:53]() | Calculates luminance using formula `0.299*R + 0.587*G + 0.114*B` to determine text contrast. |
| `GridSpec(1, 3)` | [plot_comparison.py:72]() | Defines the three-panel layout for metric comparison. |
| `ax.bar()` | [plot_ablation.py:40]() | Renders the primary data bars using the semantic colors defined in `data_ablation['colors']`. |
| `ax.annotate()` | [plot_ablation.py:66]() | Draws the red arrows indicating performance reduction in the ablation study. |

### Global Styling Constants
*   **Font:** Helvetica [figure_CellSpliceNet/plot_comparison.py:64]().
*   **Colors:** Proposed method (CellSpliceNet) uses dark blue (`#0F4D92`), while baselines use a gradient of light reds/pinks [figure_CellSpliceNet/plot_comparison.py:17]().
*   **Export:** 300 DPI PNG saved to `./figures/` [figure_CellSpliceNet/plot_comparison.py:108]().

**Sources:** [figure_CellSpliceNet/plot_comparison.py:64-70](), [figure_CellSpliceNet/plot_ablation.py:15]()

---

# Page: figure_Cflows: Cellular Flow and Gene Regulatory Networks

# figure_Cflows: Cellular Flow and Gene Regulatory Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [figure_Cflows/diffusion_swiss_roll.py](figure_Cflows/diffusion_swiss_roll.py)
- [figure_Cflows/figures/diffusion_swiss_roll.png](figure_Cflows/figures/diffusion_swiss_roll.png)
- [figure_Cflows/figures/fig2_comparison_GeneRegulatory.pdf](figure_Cflows/figures/fig2_comparison_GeneRegulatory.pdf)
- [figure_Cflows/figures/fig2_comparison_GeneRegulatory.png](figure_Cflows/figures/fig2_comparison_GeneRegulatory.png)
- [figure_Cflows/figures/fig2_comparison_Trajectory.png](figure_Cflows/figures/fig2_comparison_Trajectory.png)
- [figure_Cflows/plot_comparison_Ablation.py](figure_Cflows/plot_comparison_Ablation.py)
- [figure_Cflows/plot_comparison_GeneRegulatory.py](figure_Cflows/plot_comparison_GeneRegulatory.py)
- [figure_Cflows/plot_comparison_Trajectory.py](figure_Cflows/plot_comparison_Trajectory.py)
- [figure_RNAGenScape/plot_manifold.py](figure_RNAGenScape/plot_manifold.py)

</details>



The `figure_Cflows` project documents the performance and theoretical foundations of **BEMIOflow** (and its derivative components like **GC**) for modeling cellular dynamics and gene regulatory networks (GRNs). The scripts in this directory generate comparative benchmarks against trajectory inference methods, gene regulatory inference baselines, ablation studies, and manifold visualizations.

## Implementation Overview

The project consists of four primary scripts that utilize grouped bar charts with error bars and manifold visualizations to present scientific results.

### Core Components and Data Flow

The data flow follows a standard pattern: hardcoded dictionary definitions (`data_comparison_*`) are processed through Matplotlib's `bar` or `imshow` functions, followed by style applications consistent with publication standards (Helvetica fonts, spine removal).

| Script | Visualization Type | Key Metrics |
| :--- | :--- | :--- |
| `plot_comparison_Trajectory.py` | Multi-panel Grouped Bar | PHATE Space RMSE, Gene Space RMSE, Interpolation EMD |
| `plot_comparison_GeneRegulatory.py` | Grouped Bar w/ Error Bars | Graph Edit Distance (GED) |
| `plot_comparison_Ablation.py` | Ablation Bar Chart | RMSE, MAE, PCC, SCC |
| `diffusion_swiss_roll.py` | Matrix & Scatter Plot | Diffusion transition probabilities |

### System Architecture Diagram

This diagram maps the logical data structures in the scripts to their resulting figure panels.

```mermaid
graph TD
    subgraph "Data Space (Python Dictionaries)"
        D1["data_comparison_Trajectory"]
        D2["data_comparison_GeneRegulatory"]
        D3["data_comparison_Ablation"]
    end

    subgraph "Processing Logic"
        P1["plot_comparison_Trajectory.py"]
        P2["plot_comparison_GeneRegulatory.py"]
        P3["plot_comparison_Ablation.py"]
        P4["diffusion_swiss_roll.py"]
    end

    subgraph "Code Entities"
        F1["fig2_comparison_Trajectory.png"]
        F2["fig2_comparison_GeneRegulatory.png"]
        F3["figX_comparison_Ablation.png"]
        F4["diffusion_swiss_roll.png"]
    end

    D1 --> P1
    D2 --> P2
    D3 --> P3
    
    P1 --> F1
    P2 --> F2
    P3 --> F3
    P4 --> F4

    style D1 stroke-dasharray: 5 5
    style D2 stroke-dasharray: 5 5
    style D3 stroke-dasharray: 5 5
```
**Sources:** [figure_Cflows/plot_comparison_Trajectory.py:6-28](), [figure_Cflows/plot_comparison_GeneRegulatory.py:6-31](), [figure_Cflows/plot_comparison_Ablation.py:6-22]()

---

## Comparative Benchmarking

### Trajectory Inference (`plot_comparison_Trajectory.py`)
This script compares **BEMIOflow** against `TrajectoryNet`, `OT-CFM`, and `SB-CFM` [figure_Cflows/plot_comparison_Trajectory.py:7-7](). 

*   **Datasets:** Evaluated across `Bifurcation`, `Cycle`, and `Unidirectional` topologies [figure_Cflows/plot_comparison_Trajectory.py:10-10]().
*   **Layout:** Uses a `1x4` subplot grid where the first three panels represent metrics and the final panel is a dedicated legend-only axis [figure_Cflows/plot_comparison_Trajectory.py:42-65]().
*   **Scaling:** Metric values for PHATE Space and Interpolation EMD are scaled by `1e-3` and `1e-2` respectively before plotting [figure_Cflows/plot_comparison_Trajectory.py:13-25]().

### Gene Regulatory Network Inference (`plot_comparison_GeneRegulatory.py`)
This script evaluates the **GC (ours)** method against 8 baselines (e.g., `NRI`, `DCRNN`, `GTS`) using **Graph Edit Distance** [figure_Cflows/plot_comparison_GeneRegulatory.py:7-9]().

*   **Implementation:** Bars include standard deviation (`yerr`) with a `capsize=8` [figure_Cflows/plot_comparison_GeneRegulatory.py:50-51]().
*   **Legend Strategy:** The legend is formatted with `ncols=2` to accommodate the large number of compared methods [figure_Cflows/plot_comparison_GeneRegulatory.py:66-66]().

**Sources:** [figure_Cflows/plot_comparison_Trajectory.py:31-74](), [figure_Cflows/plot_comparison_GeneRegulatory.py:34-74]()

---

## Ablation and Theoretical Analysis

### Ablation Study (`plot_comparison_Ablation.py`)
Evaluates the contribution of growth and energy components in the `Cflows` framework [figure_Cflows/plot_comparison_Ablation.py:7-7]().
*   **Metrics:** RMSE, MAE, Pearson Correlation (PCC), and Spearman Correlation (SCC) [figure_Cflows/plot_comparison_Ablation.py:9-9]().
*   **Visual Pattern:** Uses a `1x5` layout with the 5th panel serving as the legend [figure_Cflows/plot_comparison_Ablation.py:36-55]().

### Swiss Roll Diffusion (`diffusion_swiss_roll.py`)
Visualizes the transition matrix $P$ of a diffusion process on a manifold.

```mermaid
graph LR
    subgraph "Function: compute_diffusion_matrix"
        A["Ambient Points (x, z)"] --> B["pdist (Spatial)"]
        C["Manifold Parameter (t)"] --> D["t_distances"]
        B & D --> E["Combined Distances"]
        E --> F["Gaussian Kernel"]
        F --> G["Row Normalization"]
        G --> H["Transition Matrix P"]
    end
```

*   **Implementation:** The script generates a 2D Swiss Roll, sorts points by the manifold parameter `t` for matrix clarity, and computes transition probabilities using a Gaussian kernel [figure_Cflows/diffusion_swiss_roll.py:18-46]().
*   **Visualization:** 
    1.  `ax1.imshow(P)`: Displays the sparse transition matrix [figure_Cflows/diffusion_swiss_roll.py:59-59]().
    2.  `ax2.plot()`: Draws connectivity lines between points where the `alpha` (opacity) is determined by the transition probability `prob` [figure_Cflows/diffusion_swiss_roll.py:80-81]().

**Sources:** [figure_Cflows/plot_comparison_Ablation.py:25-64](), [figure_Cflows/diffusion_swiss_roll.py:6-97]()

---

## Technical Styling and Export

All scripts adhere to the repository's publication-quality standards:
*   **Typography:** Helvetica font family with specific sizes for labels (36pt) and legends (30pt) [figure_Cflows/plot_comparison_Trajectory.py:32-33, 61-66]().
*   **Axes:** Removal of top and right spines; axis linewidth set to 3 for visibility [figure_Cflows/plot_comparison_Trajectory.py:34-36]().
*   **Scientific Notation:** Y-axes use `scilimits=(0, 0)` for consistent scientific formatting [figure_Cflows/plot_comparison_Trajectory.py:63-63]().
*   **Export:** Figures are exported simultaneously as high-resolution PNG (300 DPI) and vector PDF [figure_Cflows/plot_comparison_Trajectory.py:72-73]().

**Sources:** [figure_Cflows/plot_comparison_Trajectory.py:31-74](), [figure_Cflows/plot_comparison_GeneRegulatory.py:34-74]()

---

# Page: figure_ophthal_review: Ophthalmology LLM/VLM Landscape

# figure_ophthal_review: Ophthalmology LLM/VLM Landscape

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [figure_ophthal_review/figures/composition_heatmap.png](figure_ophthal_review/figures/composition_heatmap.png)
- [figure_ophthal_review/figures/trend_by_month.png](figure_ophthal_review/figures/trend_by_month.png)
- [figure_ophthal_review/plot_composition.py](figure_ophthal_review/plot_composition.py)
- [figure_ophthal_review/plot_trend.py](figure_ophthal_review/plot_trend.py)

</details>



The `figure_ophthal_review` project documents the evolving landscape of Large Language Models (LLMs) and Vision-Language Models (VLMs) within the domain of ophthalmology. It provides a temporal view of publication trends and a categorical breakdown of research distribution across clinical workflows and validation stages.

## Overview of Scripts

The project consists of two primary plotting scripts:
1.  **`plot_trend.py`**: Generates a two-panel cumulative trend line chart showing the growth of text-only vs. multimodal research, annotated with major AI model release milestones [figure_ophthal_review/plot_trend.py:74-121]().
2.  **`plot_composition.py`**: Generates a categorical heatmap visualizing the density of research across clinical subcategories and validation stages, featuring dynamic $n=$ sample size annotations [figure_ophthal_review/plot_composition.py:33-77]().

---

## Temporal Trend Analysis (`plot_trend.py`)

This script visualizes the cumulative growth of ophthalmology-related AI publications. It distinguishes between "Methodological Contributions" and "Evaluation/Application" for both text-only LLMs and multimodal VLMs.

### Implementation Details
The script uses `numpy.cumsum` to transform monthly publication counts into a cumulative trend [figure_ophthal_review/plot_trend.py:89-94](). It utilizes `fill_between` to create area charts, with specific hatching patterns (`\\\\\\` and `///`) to distinguish multimodal data in the second panel [figure_ophthal_review/plot_trend.py:103-110]().

### Model Release Annotations
A key feature is the `mark_events()` function, which places annotations at specific points on the timeline corresponding to model releases (e.g., GPT-4, Llama 3, Gemini).

**Key Functions:**
*   `month_year_list()`: Generates a list of strings in `YYYY-MM` format using `dateutil.relativedelta` to handle monthly increments [figure_ophthal_review/plot_trend.py:44-50]().
*   `mark_events()`: Maps event dates to the x-axis indices and calculates vertical offsets for labels. It uses a custom `*` notation in the data dictionary to dynamically shift labels upward to avoid overlap [figure_ophthal_review/plot_trend.py:52-72]().

### Event Annotation Logic
| Feature | Implementation |
| :--- | :--- |
| **X-Axis Mapping** | `x_idx = {t: i for i, t in enumerate(time_arr)}` [figure_ophthal_review/plot_trend.py:53]() |
| **Label Offset** | `(1 + 0.8 * label.count('*')) * dy` [figure_ophthal_review/plot_trend.py:65]() |
| **Arrow Styling** | `FancyArrowPatch` via `arrowprops` with `mutation_scale=15` [figure_ophthal_review/plot_trend.py:69-70]() |

### Data Flow: Trend Visualization
The following diagram illustrates how raw publication counts are transformed into the annotated trend figure.

```mermaid
graph TD
    subgraph "Data Space"
        D["DATA['pub_by_month']"]
        E["DATA['dates_llm/vlm']"]
    end

    subgraph "Processing: plot_curve()"
        F1["month_year_list()"]
        F2["np.cumsum()"]
        F3["mark_events()"]
    end

    subgraph "Code Entities"
        C1["ax.fill_between()"]
        C2["ax.annotate()"]
        C3["relativedelta"]
    end

    D --> F2
    F2 --> C1
    F1 --> F3
    E --> F3
    F3 --> C2
    F1 -.-> C3
```
Sources: [figure_ophthal_review/plot_trend.py:8-42](), [figure_ophthal_review/plot_trend.py:44-72](), [figure_ophthal_review/plot_trend.py:88-114]()

---

## Research Composition Heatmap (`plot_composition.py`)

This script provides a structural overview of where research effort is concentrated within the ophthalmology LLM landscape.

### Heatmap Configuration
The script uses `seaborn.heatmap` to visualize a 2D matrix where:
*   **Rows**: Represent clinical subcategories (e.g., Screening, Patient QA, Exam Taking) [figure_ophthal_review/plot_composition.py:14-30]().
*   **Columns**: Represent clinical validation stages (from Benchmark to Clinical Trial) [figure_ophthal_review/plot_composition.py:8-11]().

### Dynamic Label Enrichment
The script dynamically calculates the total count ($n$) for each row and column and appends this information to the axis labels before rendering.

```python
# Example of dynamic label enrichment
for loc, item in enumerate(subcategory_arr):
    item += '\n' + rf'($n={value_arr[loc, :].sum()}$)'
    subcategory_arr[loc] = item
```
Sources: [figure_ophthal_review/plot_composition.py:57-63]()

### Visual Parameters
*   **Colormap**: `Reds` [figure_ophthal_review/plot_composition.py:65]().
*   **Annotations**: Integer counts (`fmt='d'`) inside cells [figure_ophthal_review/plot_composition.py:65]().
*   **Grid**: White `linewidths=1` to separate cells clearly [figure_ophthal_review/plot_composition.py:66]().

### Data Flow: Composition Heatmap
The diagram shows the transformation of nested dictionary data into a structured heatmap with enriched labels.

```mermaid
graph TD
    subgraph "Input: DATA['pub_by_category']"
        S1["Clinical Workflow"]
        S2["Patient Support"]
        S3["Education"]
    end

    subgraph "Logic: plot_heatmap()"
        L1["Iterate Categories"]
        L2["np.stack(value_arr)"]
        L3["Calculate Row/Col Sums"]
        L4["Enrich Label Strings"]
    end

    subgraph "Output: Matplotlib/Seaborn"
        O1["sns.heatmap()"]
        O2["ax.set_yticklabels()"]
        O3["cbar.set_ticks()"]
    end

    S1 & S2 & S3 --> L1
    L1 --> L2
    L2 --> L3
    L3 --> L4
    L2 --> O1
    L4 --> O2
```
Sources: [figure_ophthal_review/plot_composition.py:7-31](), [figure_ophthal_review/plot_composition.py:48-73]()

---

## Summary of Plotting Techniques

| Script | Plot Type | Key Technique | File Pointer |
| :--- | :--- | :--- | :--- |
| `plot_trend.py` | Stacked Area / Line | `ax.fill_between` with `hatch` | [plot_trend.py:103-110]() |
| `plot_trend.py` | Annotated Timeline | `mark_events` with `relativedelta` | [plot_trend.py:52-72]() |
| `plot_composition.py` | Heatmap | `sns.heatmap` with `annot=True` | [plot_composition.py:65-66]() |
| `plot_composition.py` | Categorical Axis | Dynamic string enrichment for $n=$ labels | [plot_composition.py:57-63]() |

Sources: [figure_ophthal_review/plot_trend.py:1-125](), [figure_ophthal_review/plot_composition.py:1-81]()

---

# Page: Visualization Techniques and Plot Type Catalog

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

# Page: Bar Charts: Grouped, Stacked, and Ablation Patterns

# Bar Charts: Grouped, Stacked, and Ablation Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [figure_CellSpliceNet/plot_ablation.py](figure_CellSpliceNet/plot_ablation.py)
- [figure_ImmunoStruct/plot_bars.py](figure_ImmunoStruct/plot_bars.py)
- [figure_brainteaser/figures/brute_force.png](figure_brainteaser/figures/brute_force.png)
- [figure_brainteaser/figures/correctness_by_category.png](figure_brainteaser/figures/correctness_by_category.png)
- [figure_brainteaser/figures/correctness_by_subcategory.png](figure_brainteaser/figures/correctness_by_subcategory.png)
- [figure_brainteaser/plot_brute_force.py](figure_brainteaser/plot_brute_force.py)
- [figure_brainteaser/plot_correctness_by_category.py](figure_brainteaser/plot_correctness_by_category.py)
- [figure_brainteaser/plot_correctness_by_subcategory.py](figure_brainteaser/plot_correctness_by_subcategory.py)
- [figure_brainteaser/plot_rewriting.py](figure_brainteaser/plot_rewriting.py)
- [figure_brainteaser/plot_selfcorrection_math.py](figure_brainteaser/plot_selfcorrection_math.py)
- [scientific-figure-making/references/common-patterns.md](scientific-figure-making/references/common-patterns.md)

</details>



This page documents the various bar chart implementations within the `figures4papers` repository. These patterns range from standard grouped bars with error metrics to complex ablation studies using binary decoding and visual delta annotations. All implementations adhere to the publication-quality standards of the repository, including high DPI exports, print-safe hatch patterns, and dedicated legend subplots.

## Core Bar Chart Variants

The repository utilizes several distinct bar chart architectures to represent different scientific data structures.

### 1. Grouped Bars with Error Bars
This is the most common pattern, used for comparing multiple methods across several metrics. It typically features `ax.bar` with `yerr` for standard deviation and `capsize` for visual clarity [figure_ImmunoStruct/plot_bars.py:32-37]().

**Key Characteristics:**
*   **Ultra-wide Aspect Ratios:** Figures often use a width 3-4× the height (e.g., `figsize=(28, 6)`) to prevent vertical crowding of labels [scientific-figure-making/references/common-patterns.md:7-13]().
*   **Metric-Specific Y-Limits:** Axes are tightened to the relevant data range (e.g., `[0.5, 0.9]`) to highlight performance differences [figure_ImmunoStruct/plot_bars.py:40]().
*   **Tick Management:** X-ticks are often suppressed (`ax.set_xticks([])`) when method identities are provided by a shared legend [scientific-figure-making/references/common-patterns.md:29-34]().

### 2. Stacked Bars with Hatch Patterns
Used in the `brainteaser` project to show composition (e.g., "brute force" probabilities), these charts stack components using the `bottom` parameter in `ax.bar` [figure_brainteaser/plot_brute_force.py:147-157]().

**Key Characteristics:**
*   **Print Safety:** Different categories use distinct `hatch` styles (e.g., `'/'`, `'\\'`, `'x'`) and black `edgecolor` to ensure they remain distinguishable in grayscale [scientific-figure-making/references/common-patterns.md:47-53]().
*   **In-Bar Annotations:** Values are sometimes rendered directly inside bars using `ax.text` with `path_effects.Stroke` to ensure legibility against colored backgrounds [figure_brainteaser/plot_brute_force.py:130-144]().

### 3. Horizontal Ablation Bars
In the `ImmunoStruct` project, horizontal bars (`ax.barh`) are used to display the impact of removing specific model components [figure_ImmunoStruct/plot_bars.py:77-83]().

**Key Characteristics:**
*   **Binary Component Decoding:** Model variants are defined by binary strings (e.g., `'110'`) which are converted to human-readable labels via `decode_ablation()` [figure_ImmunoStruct/plot_bars.py:7-18]().
*   **Alpha Gradients:** A single base color is often used with varying alpha levels (e.g., `np.linspace(0.2, 1.0, 12)`) to represent increasing complexity or component inclusion [figure_ImmunoStruct/plot_bars.py:80]().

### 4. Single-Panel Ablation with Reductions
The `CellSpliceNet` implementation provides a specialized ablation view that visualizes the "drop" in performance relative to a baseline [figure_CellSpliceNet/plot_ablation.py:7-17]().

**Key Characteristics:**
*   **Dashed Baseline:** A horizontal reference line (`ax.axhline`) marks the performance of the full model [figure_CellSpliceNet/plot_ablation.py:53-54]().
*   **Reduction Arrows:** Red arrows (`ax.annotate` with `arrowstyle='->'`) point from the baseline down to the top of the ablated bar [figure_CellSpliceNet/plot_ablation.py:66-67]().
*   **Delta Labels:** Negative values (e.g., `-0.04`) are printed above the arrows to quantify the performance loss [figure_CellSpliceNet/plot_ablation.py:70-71]().

---

## Data Flow and Implementation

The following diagram illustrates the relationship between data structures and the Matplotlib entities used to render them.

### Data-to-Bar Mapping
| Data Source | Plotting Entity | Visual Mapping |
| :--- | :--- | :--- |
| `data['mean']` | `ax.bar(height=...)` | Primary bar height |
| `data['std']` | `ax.bar(yerr=...)` | Error bar whiskers |
| `data['colors']` | `ax.bar(color=...)` | Method-specific color coding |
| `data['hatch_styles']` | `ax.bar(hatch=...)` | Print-safe category texture |

### System Entity Diagram: Bar Generation Pipeline
Title: Bar Chart Generation Pipeline
```mermaid
graph TD
    subgraph "Data Space"
        RAW["Raw Data (raw_data.py)"]
        ABL["Ablation Codes ('101')"]
    end

    subgraph "Logic Space"
        DECODE["decode_ablation()"]
        C_LUM["is_dark() Luminance Check"]
    end

    subgraph "Code Entity Space (plot_*.py)"
        FIG["plt.figure"]
        GS["gridspec.GridSpec"]
        AX["ax = fig.add_subplot"]
        BAR["ax.bar / ax.barh"]
        LEG["ax.set_axis_off() Legend Panel"]
    end

    RAW --> AX
    ABL --> DECODE
    DECODE --> AX
    GS --> AX
    AX --> BAR
    BAR --> C_LUM
    C_LUM --> |"Determines"| TEXT["ax.text(color='white'/'black')"]
    AX --> LEG
```
Sources: [figure_ImmunoStruct/plot_bars.py:7-18](), [figure_CellSpliceNet/plot_ablation.py:19-26](), [figure_brainteaser/plot_brute_force.py:113-118]()

---

## Layout and Legend Patterns

### Dedicated Legend Panels
A recurring pattern across the repository is the use of a "ghost" axis to house a shared legend. This prevents the legend from overlapping data in multi-panel figures.

1.  Create a subplot in the `GridSpec` specifically for the legend (e.g., the last panel in a row) [figure_ImmunoStruct/plot_bars.py:63-64]().
2.  Disable the axis visibility using `ax.set_axis_off()` [scientific-figure-making/references/common-patterns.md:23]().
3.  Gather handles and labels from a data axis using `ax.get_legend_handles_labels()` [figure_ImmunoStruct/plot_bars.py:137]().
4.  Render the legend on the off-axis using `ax.legend(handles, labels)` [figure_brainteaser/plot_selfcorrection_math.py:91-93]().

### Multi-Panel Coordination
The `brainteaser` project uses `gridspec.GridSpec` to manage complex layouts, such as a 2x5 grid where the first 4 panels of each row are data and the 5th is a legend or summary [figure_brainteaser/plot_brute_force.py:115-118]().

### Layout Coordination Diagram
Title: Multi-Panel Grid and Legend Coordination
```mermaid
flowchart LR
    subgraph "GridSpec Layout"
        direction TB
        P1["Panel 1 (Data)"]
        P2["Panel 2 (Data)"]
        P3["Panel 3 (Data)"]
        L1["Panel 4 (ax.set_axis_off)"]
    end

    subgraph "Legend Logic"
        H["handles, labels = P1.get_legend_handles_labels()"]
        DRAW["L1.legend(handles, labels)"]
    end

    P1 -.-> H
    H --> DRAW
```
Sources: [figure_ImmunoStruct/plot_bars.py:130-164](), [figure_brainteaser/plot_selfcorrection_math.py:57-93](), [scientific-figure-making/references/common-patterns.md:17-25]()

---

## Summary of Key Functions

| Function/Variable | Location | Role |
| :--- | :--- | :--- |
| `decode_ablation()` | `figure_ImmunoStruct/plot_bars.py:7` | Converts binary strings into component lists (e.g., '110' -> 'A + B'). |
| `is_dark()` | `figure_CellSpliceNet/plot_ablation.py:19` | Calculates luminance of a hex color to toggle white/black text for bar labels. |
| `ax.bar(..., bottom=...)` | `figure_brainteaser/plot_brute_force.py:153` | Used to create stacked bars by cumulatively summing previous category heights. |
| `ax.axhline(..., linestyle='--')` | `figure_CellSpliceNet/plot_ablation.py:54` | Draws the baseline reference for ablation comparison. |
| `ax.set_axis_off()` | `scientific-figure-making/references/common-patterns.md:23` | Cleans a subplot area to be used exclusively for legends. |

Sources: [figure_ImmunoStruct/plot_bars.py:7-18](), [figure_CellSpliceNet/plot_ablation.py:19-26](), [figure_brainteaser/plot_brute_force.py:147-157](), [scientific-figure-making/references/common-patterns.md:17-25]()

---

# Page: Line and Trend Plots: Curves, Fills, and Event Annotations

# Line and Trend Plots: Curves, Fills, and Event Annotations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [figure_RNAGenScape/plot_sweep.py](figure_RNAGenScape/plot_sweep.py)
- [figure_VIGIL/figures/comparison_posttraining.png](figure_VIGIL/figures/comparison_posttraining.png)
- [figure_VIGIL/plot_posttraining.py](figure_VIGIL/plot_posttraining.py)
- [figure_ophthal_review/plot_composition.py](figure_ophthal_review/plot_composition.py)
- [figure_ophthal_review/plot_trend.py](figure_ophthal_review/plot_trend.py)
- [scientific-figure-making/references/tutorials.md](scientific-figure-making/references/tutorials.md)

</details>



This page documents techniques for visualizing temporal and sequential data using line plots, cumulative area charts, and event-based annotations. These methods are primarily used to show model training progress, longitudinal research trends, and optimization trajectories.

## Gradient Line Curves (VIGIL)

In the VIGIL project, post-training performance is visualized using a `LineCollection` with alpha gradients to signify the progression of steps. This approach provides a more sophisticated visual cue for "flow" than standard uniform lines.

### Implementation: LineCollection with Alpha Gradients
The script `plot_posttraining.py` avoids `ax.plot()` for the primary curves to implement per-segment transparency.

1.  **Segment Construction**: The code converts (x, y) coordinates into a series of segments using `np.column_stack` and `np.stack` [[figure_VIGIL/plot_posttraining.py:44-45]]().
2.  **Alpha Mapping**: A linear space of alpha values is generated, ranging from 0.3 to 0.9 [[figure_VIGIL/plot_posttraining.py:47]]().
3.  **Color Assignment**: RGBA tuples are constructed by combining the base method color with the calculated alpha for each segment [[figure_VIGIL/plot_posttraining.py:48-49]]().
4.  **Collection Rendering**: The `LineCollection` is added to the axis with `capstyle='round'` for smooth segment joins [[figure_VIGIL/plot_posttraining.py:50-51]]().

### Legend Construction
Since `LineCollection` does not natively support standard legend labels, custom `Line2D` handles are created manually to match the visual style of the curves (including a dashed line for the SFT baseline) [[figure_VIGIL/plot_posttraining.py:54-58]]().

**Sources:**
- `figure_VIGIL/plot_posttraining.py` [[10-83]]()

---

## Cumulative Trend Plots and Event Annotations (ophthal_review)

The `ophthal_review` project tracks the growth of LLM and VLM publications. It utilizes cumulative summation and area fills to distinguish between methodological and evaluation contributions.

### Cumulative Area Charts
The data is processed using `np.cumsum()` to show growth over time [[figure_ophthal_review/plot_trend.py:89-94]]().
*   **Fill Patterns**: `ax.fill_between` is used with `hatch` patterns (e.g., `'///'` and `'\\\\'`) to make the chart readable in black-and-white print [[figure_ophthal_review/plot_trend.py:104-108]]().
*   **Visual Refinement**: A secondary `fill_between` call with `facecolor='none'` and `edgecolor='white'` is used to "erase" the hatch borders, creating a cleaner look [[figure_ophthal_review/plot_trend.py:105-110]]().

### Event Annotation Pipeline
The `mark_events()` function provides a standardized way to label specific model releases (e.g., GPT-4, Llama) along a curve.

| Component | Logic |
| :--- | :--- |
| **Coordinate Mapping** | Maps date strings (e.g., "2023-03") to integer indices in the time array [[figure_ophthal_review/plot_trend.py:53-61]](). |
| **Vertical Stacking** | Uses a custom `*` notation in the label string to dynamically increase the annotation height, preventing label overlap [[figure_ophthal_review/plot_trend.py:17-22, 65]](). |
| **Relative Timing** | Uses `relativedelta` from `dateutil` to generate a continuous list of month-year strings for the x-axis [[figure_ophthal_review/plot_trend.py:44-50]](). |

### Code Entity Space: Event Annotation Flow
Title: Event Annotation Data Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        E["Model Release Events"]
        T["Timeline (Months)"]
    end

    subgraph "Code Entity Space"
        DATA_DATES["DATA['dates_llm']"]
        MYL["month_year_list()"]
        ME["mark_events()"]
        AX["matplotlib.axes.Axes"]
    end

    E --> DATA_DATES
    T --> MYL
    MYL --> ME
    DATA_DATES --> ME
    ME -->|ax.annotate| AX
```

**Sources:**
- `figure_ophthal_review/plot_trend.py` [[8-121]]()

---

## Optimization Sweep Trends (RNAGenScape)

The `RNAGenScape` optimization sweep uses standard line plots to show the relationship between optimization steps and sequence properties.

### Key Features
*   **Logarithmic-like Spacing**: The x-axis values `[1, 5, 10, 20, 40]` represent non-linear steps, which are plotted on a categorical-style axis using `ax.set_xticks(x_values)` [[figure_RNAGenScape/plot_sweep.py:36, 68]]().
*   **Dual-Direction Trends**: The script plots two series: `results_increase` (pink `#ea84dd`) and `results_decrease` (blue `#0f4d92`), representing different optimization objectives [[figure_RNAGenScape/plot_sweep.py:52-65]]().
*   **Tick Optimization**: Uses `MaxNLocator(nbins=5)` to ensure the y-axis does not become cluttered with labels during the sweep [[figure_RNAGenScape/plot_sweep.py:71]]().

**Sources:**
- `figure_RNAGenScape/plot_sweep.py` [[17-78]]()

---

## Technical Summary of Techniques

| Technique | Project | Key Function/Class | Purpose |
| :--- | :--- | :--- | :--- |
| **Alpha Gradients** | VIGIL | `LineCollection` | Visualizing post-training step progression. |
| **Hatched Fills** | ophthal_review | `ax.fill_between(..., hatch='///')` | Distinguishing categories in cumulative plots. |
| **Dynamic Stacking** | ophthal_review | `mark_events()` | Preventing overlap in temporal annotations. |
| **Step Sweeps** | RNAGenScape | `ax.plot(..., marker='o')` | Evaluating optimization convergence. |

### Code Entity Space: Plotting Logic Mapping
Title: Plotting Logic Mapping
```mermaid
graph LR
    subgraph "Visualization Goal"
        G1["Training Progress"]
        G2["Research Growth"]
        G3["Hyperparameter Sweep"]
    end

    subgraph "Code Implementation"
        F1["figure_VIGIL/plot_posttraining.py"]
        F2["figure_ophthal_review/plot_trend.py"]
        F3["figure_RNAGenScape/plot_sweep.py"]
    end

    subgraph "Matplotlib Entities"
        E1["LineCollection"]
        E2["ax.fill_between"]
        E3["ax.annotate"]
        E4["MaxNLocator"]
    end

    G1 --> F1 --> E1
    G2 --> F2 --> E2
    G2 --> F2 --> E3
    G3 --> F3 --> E4
```

**Sources:**
- `figure_VIGIL/plot_posttraining.py` [[30-72]]()
- `figure_ophthal_review/plot_trend.py` [[52-72, 84-121]]()
- `figure_RNAGenScape/plot_sweep.py` [[39-75]]()
- `scientific-figure-making/references/tutorials.md` [[49-86]]()

---

# Page: Radar and Polar Charts

# Radar and Polar Charts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [figure_VIGIL/figures/comparison_radar.png](figure_VIGIL/figures/comparison_radar.png)
- [figure_VIGIL/plot_comparison_radar.py](figure_VIGIL/plot_comparison_radar.py)

</details>



The radar chart implementation in the `figures4papers` repository, specifically within the VIGIL project, provides a specialized solution for comparing multiple models across heterogeneous benchmarks. Unlike standard polar plots where all axes share a single scale, this implementation supports **per-spoke normalization**, allowing benchmarks with different value ranges (e.g., 30–60 vs. 75–91) to be visualized on a single unified polygon grid.

## Implementation Overview

The primary implementation resides in `figure_VIGIL/plot_comparison_radar.py`. It utilizes a Matplotlib polar projection but suppresses default spines and grids in favor of custom-rendered concentric polygons.

### Data Flow and Normalization

The script processes a dictionary `data_comparison` containing method names, colors, and a results mapping where keys are subtask names (e.g., "Model\nBenchmark") and values are NumPy arrays of scores [figure_VIGIL/plot_comparison_radar.py:6-31]().

The core logic involves mapping raw benchmark scores to a fixed display radius range of **45 to 90** [figure_VIGIL/plot_comparison_radar.py:98](). This is achieved via the following formula:

$$R_{display} = 45 + 45 \times \text{clip}\left(\frac{V_{raw} - R_{min}}{R_{max} - R_{min}}, 0, 1\right)$$

Where $R_{min}$ and $R_{max}$ are defined per-benchmark in the `benchmark_radii` configuration [figure_VIGIL/plot_comparison_radar.py:49-53]().

### Visual Entity Mapping

The following diagram illustrates how natural language chart components map to specific code entities and variables within `plot_radar`.

**Radar Chart Component Mapping**
```mermaid
graph TD
    subgraph "Visual Space"
        A["Polygon Vertices"]
        B["Concentric Grid"]
        C["Radial Spokes"]
        D["Per-Spoke Ticks"]
    end

    subgraph "Code Space (plot_radar)"
        A1["normalized (array)"]
        B1["contour_closed (array)"]
        C1["angles (linspace)"]
        D1["benchmark_radii (dict)"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1

    A1 -->|Formula| D1
    B1 -->|Calculated from| D1
    C1 -->|Defines| angles_closed
```
Sources: [figure_VIGIL/plot_comparison_radar.py:39-163]()

## Key Technical Features

### 1. Per-Spoke Normalization and Grid Rendering
Standard Matplotlib polar plots use circular grids. To create a "spider" or "radar" aesthetic, this script:
*   Disables the default grid and spines: `ax.grid(False)` and `spine.set_visible(False)` [figure_VIGIL/plot_comparison_radar.py:100-103]().
*   Calculates `contour_closed` polygons for each level defined in `benchmark_radii` [figure_VIGIL/plot_comparison_radar.py:111-127]().
*   Draws radial lines from the inner display limit (45) to the outer limit (90) for every subtask angle [figure_VIGIL/plot_comparison_radar.py:107-108]().

### 2. Closed Polygon Construction and NaN Handling
To ensure the radar area is fully enclosed, the script appends the first element of the angle and value arrays to the end of the sequence before plotting [figure_VIGIL/plot_comparison_radar.py:72, 92]().

If a model is missing data for a specific benchmark (NaN), the script performs gap-filling:
*   If all values for a method are NaN, it defaults to 0.0.
*   Otherwise, it fills NaNs with the `nanmean` of the existing values for that specific method [figure_VIGIL/plot_comparison_radar.py:76-80]().

### 3. Label Offset and Rotation Logic
Labeling in polar space requires dynamic adjustment to prevent overlapping:
*   **Subtask Labels**: Positioned at `r_max_disp + offset`, where the offset is dynamically scaled using `np.abs(np.sin(angle))` to push labels further away at the "sides" of the chart [figure_VIGIL/plot_comparison_radar.py:152-156]().
*   **Radius Ticks**: Each spoke displays its own benchmark-specific values. These labels are rotated to match the angle of the spoke using `np.degrees(angle)` and `rotation_mode='anchor'` [figure_VIGIL/plot_comparison_radar.py:146-150]().

## Configuration Schema

The `benchmark_radii` dictionary is the central configuration for the chart's scale. Each key corresponds to a benchmark name (extracted via `_task_suffix`) [figure_VIGIL/plot_comparison_radar.py:34-36]().

| Benchmark | Radii Ticks (Raw Values) | Description |
| :--- | :--- | :--- |
| `POPE$_{Adv}$` | `[75, 80, 85, 91]` | High-accuracy range for hallucination eval. |
| `MathVista` | `[30, 40, 50, 61]` | Lower-bound range for math reasoning. |
| `MMBench` | `[40, 55, 70, 85]` | Broad-spectrum evaluation range. |

Sources: [figure_VIGIL/plot_comparison_radar.py:49-53]()

## Data Transformation Pipeline

The following diagram tracks the transformation of raw scores into the final rendered polygon.

**Data Flow: From Raw Scores to Polygon**
```mermaid
flowchart LR
    subgraph Input ["Input Data"]
        raw["data_comparison['results']"]
    end

    subgraph Proc ["Processing Loop (for m in n_methods)"]
        nan["NaN Gap-Filling (nanmean)"]
        norm["Per-Spoke Normalization (45-90)"]
        close["Append Start to End (angles_closed)"]
    end

    subgraph Render ["Matplotlib Rendering"]
        plt["ax.plot() / ax.fill()"]
        scat["ax.scatter() (Vertices)"]
    end

    raw --> nan
    nan --> norm
    norm --> close
    close --> plt
    norm --> scat
```
Sources: [figure_VIGIL/plot_comparison_radar.py:74-96]()

---

# Page: Heatmaps and 2D Matrix Visualizations

# Heatmaps and 2D Matrix Visualizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [figure_Dispersion/figures/illustration.png](figure_Dispersion/figures/illustration.png)
- [figure_Dispersion/plot_illustration.py](figure_Dispersion/plot_illustration.py)
- [figure_ophthal_review/plot_composition.py](figure_ophthal_review/plot_composition.py)
- [figure_ophthal_review/plot_trend.py](figure_ophthal_review/plot_trend.py)
- [scientific-figure-making/references/api.md](scientific-figure-making/references/api.md)

</details>



This page documents the techniques used in the `figures4papers` repository for representing 2D data matrices. It covers standard statistical heatmaps with dynamic labeling, the core API for matrix visualization, and advanced pseudo-3D rendering of spheres and ellipsoids using 2D intensity maps and Lambertian shading.

## Statistical Heatmaps and Dynamic Labeling

The repository utilizes `seaborn` for statistical heatmaps, specifically in the `figure_ophthal_review` project to visualize the distribution of research across clinical stages and workflows. A key feature of this implementation is the dynamic enrichment of axis labels with sample counts ($n=$).

### Data Flow and Label Enrichment
In `figure_ophthal_review/plot_composition.py`, the data is structured as a nested dictionary mapping categories to subcategories and their respective counts across clinical stages [figure_ophthal_review/plot_composition.py:7-31]().

The implementation follows these steps:
1.  **Matrix Construction**: Subcategory values are stacked into a 2D NumPy array `value_arr` [figure_ophthal_review/plot_composition.py:56-56]().
2.  **Dynamic Labeling**: The script iterates through the rows (subcategories) and columns (clinical stages), calculating the sum for each and appending a LaTeX-formatted string (e.g., `($n=25$)`) to the labels [figure_ophthal_review/plot_composition.py:57-63]().
3.  **Heatmap Rendering**: `sns.heatmap` is called with `annot=True` and `fmt='d'` to display the raw counts within each cell [figure_ophthal_review/plot_composition.py:65-66]().

### Visual Logic: Natural Language to Code Entity
The following diagram bridges the conceptual requirements of a research distribution heatmap to the specific code entities in the `ophthal_review` project.

**Heatmap Composition Mapping**
```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["Research Categories"]
        B["Clinical Validation Stages"]
        C["Sample Size Totals"]
        D["Cell Intensity"]
    end

    subgraph "Code Entity Space (plot_composition.py)"
        A --> E["subcategory_arr"]
        B --> F["stage_arr"]
        C --> G["value_arr.sum(axis=0/1)"]
        D --> H["cmap='Reds'"]
        
        E --> I["ax.set_yticklabels()"]
        F --> J["ax.set_xticklabels()"]
        G --> K["LaTeX f-string enrichment"]
    end
```
Sources: [figure_ophthal_review/plot_composition.py:45-73]()

---

## The `make_heatmap()` API Helper

The `scientific-figure-making` skill framework provides a standardized helper function, `make_heatmap()`, to ensure consistency across different projects.

### Function Signature
Defined in the API reference [scientific-figure-making/references/api.md:105-111](), the function abstracts the boilerplate required for publication-quality heatmaps.

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `ax` | `matplotlib.axes.Axes` | The target axes for rendering. |
| `matrix` | `np.ndarray` | The 2D data to visualize. |
| `x_labels` | `list[str]` | Labels for the x-axis (optional). |
| `y_labels` | `list[str]` | Labels for the y-axis (optional). |
| `cmap` | `str` | Colormap (defaults to `'magma'`). |
| `cbar_label` | `str` | Label for the colorbar (optional). |
| `annotate` | `bool` | Whether to print values inside cells. |

Sources: [scientific-figure-making/references/api.md:105-111]()

---

## Pseudo-3D Sphere and Ellipsoid Rendering

In `figure_Dispersion/plot_illustration.py`, the repository demonstrates a sophisticated use of `imshow()` to render 3D geometric primitives (spheres and ellipsoids) on a 2D plane using Lambertian shading. This technique is used to illustrate embedding dispersion mechanisms [figure_Dispersion/plot_illustration.py:110-168]().

### Lambertian Shading Implementation
The shading mimics how a 3D surface reflects light. The intensity of a pixel is determined by the cosine of the angle between the surface normal ($\hat{n}$) and the light direction vector ($\hat{L}$).

1.  **Grid Generation**: A meshgrid $(x, y)$ is created [figure_Dispersion/plot_illustration.py:115-117]().
2.  **Z-Depth Calculation**: For a unit sphere, $z = \sqrt{1 - x^2 - y^2}$ [figure_Dispersion/plot_illustration.py:119-122]().
3.  **Normal Vectors**: The unit normal vector at each point is calculated as $\hat{n} = [nx, ny, nz]$ [figure_Dispersion/plot_illustration.py:124-126]().
4.  **Intensity Mapping**: Intensity is calculated via the dot product: $I = \max(0, \hat{n} \cdot \hat{L})$ [figure_Dispersion/plot_illustration.py:130-130]().
5.  **Visualization**: The resulting intensity matrix is displayed using `ax.imshow()` with a grayscale or themed colormap [figure_Dispersion/plot_illustration.py:134-136]().

### Ellipsoid Transformation
To render an ellipsoid, the coordinate system is scaled by $(a, b, c)$ and rotated by $\theta$ before the depth and normal calculations [figure_Dispersion/plot_illustration.py:138-157]().

**Geometric Rendering Pipeline**
```mermaid
graph LR
    subgraph "Input Space"
        L["light_dir vector"]
        G["Meshgrid (x, y)"]
    end

    subgraph "Geometry Logic (plot_illustration.py)"
        G --> Z["Calculate z-depth"]
        Z --> N["Compute Normals (nx, ny, nz)"]
        N --> D["Dot Product (n · L)"]
    end

    subgraph "Output Space"
        D --> I["Intensity Matrix"]
        I --> IM["ax.imshow()"]
    end
```
Sources: [figure_Dispersion/plot_illustration.py:115-136](), [scientific-figure-making/references/api.md:121-127]()

### API Helper: `make_sphere_illustration()`
The framework encapsulates this logic into a reusable helper for conceptual diagrams, allowing users to specify light direction and resolution [scientific-figure-making/references/api.md:121-127]().

Sources: [figure_Dispersion/plot_illustration.py:110-168](), [scientific-figure-making/references/api.md:121-127]()

---

# Page: 3D and Geometric Visualizations

# 3D and Geometric Visualizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [figure_Cflows/diffusion_swiss_roll.py](figure_Cflows/diffusion_swiss_roll.py)
- [figure_Cflows/figures/diffusion_swiss_roll.png](figure_Cflows/figures/diffusion_swiss_roll.png)
- [figure_Cflows/figures/fig2_comparison_GeneRegulatory.pdf](figure_Cflows/figures/fig2_comparison_GeneRegulatory.pdf)
- [figure_Cflows/figures/fig2_comparison_GeneRegulatory.png](figure_Cflows/figures/fig2_comparison_GeneRegulatory.png)
- [figure_Dispersion/figures/illustration.png](figure_Dispersion/figures/illustration.png)
- [figure_Dispersion/plot_illustration.py](figure_Dispersion/plot_illustration.py)
- [figure_RNAGenScape/plot_manifold.py](figure_RNAGenScape/plot_manifold.py)

</details>



This section covers the implementation of complex geometric and 3D visualizations across the repository. These techniques are primarily used to illustrate high-dimensional mathematical concepts (e.g., embedding dispersion, energy landscapes) or to visualize structured connectivity in low-dimensional manifolds (e.g., Swiss Roll diffusion).

## Energy Landscape Manifolds (RNAGenScape)

In the `RNAGenScape` project, energy landscapes are visualized as 3D manifolds where local minima represent optimized mRNA sequences. The implementation uses `ax.plot_surface` with a custom multi-well function to simulate the landscape.

### Implementation Details
*   **Coordinate Generation**: A 2D grid is created using `np.meshgrid` across a defined range (e.g., -3 to 3) [figure_RNAGenScape/plot_manifold.py:18-21]().
*   **Surface Function**: The `function(x, y)` generates a multi-well "energy" surface by summing multiple inverted Gaussian distributions [figure_RNAGenScape/plot_manifold.py:6-15]().
*   **Styling**:
    *   **Colormap**: The `coolwarm` colormap is applied to map surface height to color [figure_RNAGenScape/plot_manifold.py:33]().
    *   **Smooth Shading**: Set `antialiased=True` and `edgecolor='none'` for a continuous, professional look [figure_RNAGenScape/plot_manifold.py:34-36]().
    *   **Transparency**: An `alpha` of 0.95 is used to provide depth without losing surface detail [figure_RNAGenScape/plot_manifold.py:37]().
*   **Axis Cleanup**: Standard publication styling for 3D involves hiding panes and lines using `ax.xaxis.pane.set_visible(False)` and setting line colors to transparent [figure_RNAGenScape/plot_manifold.py:50-55]().

**Sources:**
[figure_RNAGenScape/plot_manifold.py:6-61]()

---

## Swiss Roll Diffusion Matrices (Cflows)

The `Cflows` project visualizes how diffusion matrices capture manifold structure. This is demonstrated by mapping transition probabilities onto a 2D "Swiss Roll" dataset.

### Data Flow and Processing
1.  **Generation**: Points are generated using a spiral parameter $t$ [figure_Cflows/diffusion_swiss_roll.py:6-15]().
2.  **Transition Matrix**: A diffusion matrix $P$ is computed using a Gaussian kernel based on both ambient spatial distances and manifold parameter distances [figure_Cflows/diffusion_swiss_roll.py:18-46]().
3.  **Connectivity Visualization**:
    *   Points are plotted using `ax.scatter` colored by their manifold position [figure_Cflows/diffusion_swiss_roll.py:84-85]().
    *   Connections between points are drawn as line segments where the `alpha` (opacity) is proportional to the transition probability in the matrix [figure_Cflows/diffusion_swiss_roll.py:70-81]().

### Natural Language to Code Entity Space: Cflows
| System Concept | Code Entity | File |
| :--- | :--- | :--- |
| Spiral Manifold | `generate_swiss_roll_2d` | [figure_Cflows/diffusion_swiss_roll.py:6]() |
| Transition Probabilities | `compute_diffusion_matrix` | [figure_Cflows/diffusion_swiss_roll.py:18]() |
| Connectivity Alpha | `prob * 2` | [figure_Cflows/diffusion_swiss_roll.py:81]() |

**Sources:**
[figure_Cflows/diffusion_swiss_roll.py:6-97]()

---

## Advanced Geometric Primitives (Dispersion)

The `Dispersion` project utilizes custom geometric classes and spherical trigonometry to illustrate embedding regularizations.

### Arrow3D: 3D-to-2D Projection
Standard Matplotlib arrows do not project correctly in 3D space when the view is rotated. The `Arrow3D` class extends `FancyArrowPatch` to handle dynamic 3D-to-2D projection.

| Method | Role | Implementation |
| :--- | :--- | :--- |
| `__init__` | Storage | Stores `xs`, `ys`, `zs` coordinates [figure_Dispersion/plot_illustration.py:100-102](). |
| `do_3d_projection` | Transformation | Uses `proj3d.proj_transform` to project 3D vertices into 2D display space based on the current axis projection [figure_Dispersion/plot_illustration.py:104-108](). |

### SLERP Geodesics
To draw "straight" lines on the surface of a sphere (geodesics), the repository implements **Spherical Linear Interpolation (SLERP)**.

*   **`_slerp_arc(p, q, n)`**: Computes $n$ points along the great-circle arc between two unit vectors $p$ and $q$ using the formula: $\text{arc} = \frac{\sin((1-t)\theta)}{\sin(\theta)}p + \frac{\sin(t\theta)}{\sin(\theta)}q$ [figure_Dispersion/plot_illustration.py:50-63]().
*   **`draw_geodesic`**: Wraps the SLERP calculation and renders it as a Matplotlib `plot`. It includes logic to shorten the arc for arrowhead placement using `FancyArrowPatch` [figure_Dispersion/plot_illustration.py:65-97]().

### Lambertian Shading
For 2D plots that require a 3D "feel" (like the sphere/ellipsoid in the Dispersion project), the code implements manual Lambertian shading via `imshow`.
*   **Intensity Calculation**: Computed as the dot product between the surface normal $(nx, ny, nz)$ and a defined `light_dir` [figure_Dispersion/plot_illustration.py:128-130]().
*   **Rendering**: The intensity is mapped to a grayscale or colored colormap and displayed using `ax.imshow` [figure_Dispersion/plot_illustration.py:134-136]().

### Natural Language to Code Entity Space: Dispersion
```mermaid
graph TD
    subgraph "Mathematical Concept"
        A["Great Circle Arc"]
        B["3D Vector Projection"]
        C["Surface Lighting"]
    end

    subgraph "Code Implementation"
        A1["_slerp_arc()"]
        A2["draw_geodesic()"]
        B1["Arrow3D Class"]
        B2["proj3d.proj_transform()"]
        C1["intensity calculation"]
        C2["ax.imshow()"]
    end

    A --> A1
    A1 --> A2
    B --> B1
    B1 --> B2
    C --> C1
    C1 --> C2
```

**Sources:**
[figure_Dispersion/plot_illustration.py:50-168]()

---

## Force Field Visualizations

The `l2-repel` mechanism is visualized by calculating pairwise repulsion forces.

*   **`pairwise_sqdist(X)`**: Efficiently calculates the squared Euclidean distance matrix using the expansion $(X-Y)^2 = X^2 + Y^2 - 2XY$ [figure_Dispersion/plot_illustration.py:12-15]().
*   **Repulsion Logic**: Vectors are scaled based on their norm using `safe_scale` to prevent numerical instability at the origin [figure_Dispersion/plot_illustration.py:17-19]().

**Sources:**
[figure_Dispersion/plot_illustration.py:12-19]()

---

# Page: Glossary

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