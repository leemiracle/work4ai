<!-- source: DeepWiki mcp.deepwiki.com · repo CamDavidsonPilon/Probabilistic-Programming-and-Bayesian-Methods-for-Hackers · page 12 Styling and Visualization · fetched 2026-11-19 -->

# Styling and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [styles/bmh_matplotlibrc.json](styles/bmh_matplotlibrc.json)
- [styles/custom.css](styles/custom.css)
- [styles/matplotlibrc](styles/matplotlibrc)

</details>



This document covers the styling and visualization configuration systems used throughout the Probabilistic Programming and Bayesian Methods for Hackers codebase. The repository employs custom styling for Jupyter notebooks and standardized visualization settings for Matplotlib to create a consistent, readable learning experience.

## Overview and Purpose

The styling and visualization system serves several key purposes:

1. Providing consistent typography and layout for Jupyter notebooks
2. Enabling clear mathematical notation through MathJax configuration
3. Establishing a unified visual identity for plots and visualizations
4. Enhancing readability of code and text content

For information about specific visualization techniques used in examples, see [Example Applications](#13).

## Styling Architecture

The styling system consists of three main components that work together to create the visual experience of the notebooks.

```mermaid
graph TD
    JN["Jupyter Notebook"]
    CustomCSS["styles/custom.css"]
    MathJaxJS["MathJax Configuration"]
    MPLConfig["Matplotlib Configuration"]
    
    JN -->|applies| CustomCSS
    JN -->|uses| MathJaxJS
    JN -->|renders plots with| MPLConfig
    
    CustomCSS -->|defines| Fonts["Font Settings"]
    CustomCSS -->|controls| Layout["Layout & Margins"]
    CustomCSS -->|embeds| MathJaxJS
    
    MPLConfig -->|includes| BMHJSON["bmh_matplotlibrc.json"]
    MPLConfig -->|includes| MPLRC["matplotlibrc"]
```

Sources: [styles/custom.css](), [styles/bmh_matplotlibrc.json](), [styles/matplotlibrc]()

## Custom CSS Styling

The notebook styling is defined in `custom.css`, which controls the overall look and feel, including fonts, layout, and text rendering.

### Font Configuration

The CSS defines Computer Modern as the primary font family, with specific font files for different styles:

```mermaid
graph TD
    CM["Computer Modern Font Family"]
    CM -->|regular| Regular["cmunss.otf"]
    CM -->|bold| Bold["cmunsx.otf"]
    CM -->|italic| Italic["cmunsi.otf"]
    CM -->|bold italic| BoldItalic["cmunso.otf"]
    
    CodeFont["Source Code Pro"]
    CodeFont -->|used for| CodeMirror["Code Cells"]
```

Sources: [styles/custom.css:2-21](), [styles/custom.css:42-44]()

### Layout Settings

The notebook cells have explicit width settings to ensure consistent layout:

| Element | Width | Margins |
|---------|-------|---------|
| Cell | 800px | 16% left margin |
| Text cell | 800px | Auto left/right margins |

The styling also removes prompt indicators (`In []:` and `Out []:`) to create a cleaner appearance.

Sources: [styles/custom.css:22-26](), [styles/custom.css:34-41](), [styles/custom.css:45-47]()

### Header Styling

Headers receive special styling for visual hierarchy:

| Element | Font | Size | Color | Style |
|---------|------|------|-------|-------|
| H1 | Helvetica | Default | Default | Default |
| H5 | Computer Modern | 22pt | #4057A1 | Italic |

Sources: [styles/custom.css:27-33](), [styles/custom.css:48-56]()

### Special Elements

The CSS also defines a warning class with red text for highlighting critical information.

Sources: [styles/custom.css:58-60]()

## MathJax Configuration

MathJax is configured in the JavaScript section of `custom.css` to properly render mathematical notation.

```mermaid
graph TD
    MathJax["MathJax Configuration"]
    MathJax -->|enables| AMSMath["AMSmath Extension"]
    MathJax -->|configures| InlineMath["Inline Math Delimiters<br>$ $ and \\( \\)"]
    MathJax -->|configures| DisplayMath["Display Math Delimiters<br>$$ $$ and \\[ \\]"]
    MathJax -->|sets| Alignment["Center Alignment"]
    MathJax -->|sets| Margins["4px Margins for Display"]
```

Sources: [styles/custom.css:62-76]()

## Matplotlib Visualization Styling

Matplotlib styling is controlled by two files: `bmh_matplotlibrc.json` and `matplotlibrc`. These files define a consistent visual style for all plots in the notebooks.

### Color Scheme

The color cycle defined in `bmh_matplotlibrc.json` provides a consistent palette for plot elements:

```mermaid
graph LR
    ColorCycle["Color Cycle"]
    ColorCycle -->|primary| Blue["#348ABD"]
    ColorCycle -->|secondary| Red["#A60628"]
    ColorCycle -->|tertiary| Purple["#7A68A6"]
    ColorCycle -->|quaternary| Green["#467821"]
    ColorCycle -->|others| More["Additional Colors..."]
```

Sources: [styles/bmh_matplotlibrc.json:6-14]()

### Plot Element Configuration

The `matplotlibrc` file defines numerous settings for plot elements:

| Element | Setting | Value |
|---------|---------|-------|
| Lines | linewidth | 2.0 |
| Patch | linewidth | 0.5 |
| Axes | facecolor | #eeeeee (light gray) |
| Axes | edgecolor | #bcbcbc (medium gray) |
| Axes | grid | True |
| Legend | fancybox | True |

Sources: [styles/matplotlibrc:61](), [styles/matplotlibrc:78-81](), [styles/matplotlibrc:218-223](), [styles/matplotlibrc:280]()

### Figure Settings

Plot figures have standardized dimensions and resolution settings:

| Setting | Value | Purpose |
|---------|-------|---------|
| Figure size | 11 × 8 inches | Consistent sizing for inline display |
| Figure DPI | 100 | Screen resolution |
| Save DPI | 300 | High resolution for export |

Sources: [styles/matplotlibrc:304-305](), [styles/matplotlibrc:355]()

## Applying Styling in Notebooks

The following diagram illustrates how styling and visualization components are applied to different elements in the Jupyter notebooks:

```mermaid
flowchart TD
    subgraph "Jupyter Notebook"
        MD["Markdown Cell"]
        Code["Code Cell"]
        Plot["Plot Output"]
        MathEq["Math Equation"]
    end
    
    subgraph "Styling Components"
        CSS["custom.css"]
        MathJS["MathJax Config"]
        MPL["Matplotlib Config"]
    end
    
    CSS -->|typography| MD
    CSS -->|code font| Code
    CSS -->|hide prompts| Code
    MathJS -->|render formulas| MathEq
    MPL -->|style visualization| Plot
    
    Code -->|generates| Plot
    MD -->|may contain| MathEq
```

Sources: [styles/custom.css](), [styles/bmh_matplotlibrc.json](), [styles/matplotlibrc]()

## Usage Examples

### Text and Mathematical Expressions

When writing in Jupyter notebook markdown cells, the following styling is applied:

- Computer Modern font at 130% size with 145% line height
- Centered cell content with 800px width
- Mathematical expressions rendered by MathJax:
  - Inline math using `$...$` or `\(...\)`
  - Display math using `$$...$$` or `\[...\]`

### Plot Styling

When creating Matplotlib visualizations, the styling is automatically applied:

1. Light gray background (#eeeeee) for plot areas
2. Medium gray edges (#bcbcbc) for axes
3. Enabled grid lines
4. 2.0 line width for plot lines
5. Consistent color cycle (#348ABD blue, #A60628 red, etc.)

## Implementation Details

### Font Source Configuration

The custom fonts are loaded from a CDN to ensure they're available across different environments. The font files are referenced by absolute URLs in the CSS.

Sources: [styles/custom.css:2-21]()

### MathJax Extensions

The MathJax configuration loads the AMSmath extension to support advanced mathematical notation common in Bayesian methods and statistical formulas.

Sources: [styles/custom.css:64-66]()

### Visualization Export Settings

For saving high-quality figures, the Matplotlib configuration sets a higher DPI (300) for saved figures compared to screen display (100).

Sources: [styles/matplotlibrc:355]()

## Related Files

The styling system is primarily defined in these files:

1. `styles/custom.css` - Jupyter notebook styling and MathJax configuration
2. `styles/bmh_matplotlibrc.json` - Color scheme for Matplotlib
3. `styles/matplotlibrc` - Comprehensive Matplotlib configuration

These files work together to create a consistent, readable presentation for the educational content in the repository.

---

