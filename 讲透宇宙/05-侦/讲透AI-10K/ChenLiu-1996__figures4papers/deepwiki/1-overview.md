<!-- source: DeepWiki mcp.deepwiki.com · repo ChenLiu-1996/figures4papers · page 1 Overview · fetched 2026-11-19 -->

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

