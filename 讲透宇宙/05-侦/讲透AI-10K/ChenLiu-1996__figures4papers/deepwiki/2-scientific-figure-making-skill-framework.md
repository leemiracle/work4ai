<!-- source: DeepWiki mcp.deepwiki.com · repo ChenLiu-1996/figures4papers · page 2 Scientific Figure-Making Skill Framework · fetched 2026-11-19 -->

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

