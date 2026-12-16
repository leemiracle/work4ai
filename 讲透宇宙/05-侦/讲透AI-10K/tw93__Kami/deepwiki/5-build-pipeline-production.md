<!-- source: DeepWiki mcp.deepwiki.com · repo tw93/Kami · page 5 Build Pipeline & Production · fetched 2026-11-19 -->

# Build Pipeline & Production

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [references/production.md](references/production.md)
- [references/resume-writing.md](references/resume-writing.md)
- [references/stabilizer_profiles.json](references/stabilizer_profiles.json)
- [scripts/build.py](scripts/build.py)
- [scripts/shared.py](scripts/shared.py)
- [scripts/stabilize.py](scripts/stabilize.py)

</details>



The Kami build pipeline provides a unified engineering workflow for transforming HTML and Python templates into professional PDF and PPTX deliverables. This process is centered around `scripts/build.py`, which orchestrates generation, performs static analysis for design violations, and enforces page-count contracts. The pipeline also includes `scripts/stabilize.py` for automated layout normalization.

### System Overview & Entity Map

The following diagram bridges the natural language concepts of the Kami pipeline to the specific code entities that implement them.

**Pipeline Entity Mapping**
```mermaid
graph TD
    subgraph "CLI Tooling"
        B["scripts/build.py"]
        ST["scripts/stabilize.py"]
    end

    subgraph "HTML -> PDF Pipeline"
        W["WeasyPrint Engine"]
        T["assets/templates/*.html"]
        S["styles.css / <style>"]
    end

    subgraph "Python -> PPTX Pipeline"
        P["python-pptx Library"]
        SL["assets/templates/slides.py"]
        SLE["assets/templates/slides-en.py"]
    end

    subgraph "Verification Logic"
        C["--check (CSS Scanner)"]
        SY["--sync (Token Drift)"]
        V["--verify (Page Counter)"]
        STB["--write (Layout Stabilizer)"]
    end

    B -->|Invokes| W
    B -->|Invokes| SL
    B -->|Invokes| SLE
    B -->|Triggers| C
    B -->|Triggers| SY
    B -->|Triggers| V
    ST -->|Triggers| STB
    W -->|Reads| T
    W -->|Applies| S
    SL -->|Generates| OUT1["output.pptx"]
    W -->|Generates| OUT2["examples/*.pdf"]
```
**Sources:** [scripts/build.py:1-17](), [scripts/stabilize.py:1-10](), [references/production.md:7-13](), [references/production.md:156-164]()

---

### The Build Orchestrator (`build.py`)

The `scripts/build.py` script is the primary entry point for production. It manages three distinct target types:
1.  **HTML Targets**: 14 templates (7 CN, 7 EN) with strict page-count limits defined in `HTML_TARGETS` [scripts/build.py:31-50]().
2.  **PPTX Targets**: Python-based slide generators [scripts/build.py:51-54]().
3.  **Diagram Targets**: Specialized HTML snippets for SVG generation [scripts/build.py:57-72]().

#### Key Operations
| Command | Action |
| :--- | :--- |
| `python3 scripts/build.py` | Generates all standard examples into `assets/examples/` [scripts/build.py:5](). |
| `python3 scripts/build.py --check` | Scans CSS for violations like `rgba()` backgrounds or loose line-heights [scripts/build.py:7](). |
| `python3 scripts/build.py --sync` | Compares template `:root` variables against `tokens.json` to prevent drift [scripts/build.py:9](). |
| `python3 scripts/build.py --verify` | Runs a full audit: generation, page-count validation, and font loading checks [scripts/build.py:10](). |
| `python3 scripts/build.py --check-orphans` | Scans PDFs for orphan text (last line ≤ 2 words) [scripts/build.py:13-14](). |

For a complete breakdown of scanner rules and CLI flags, see [build.py CLI Reference](#5.1).

**Sources:** [scripts/build.py:1-72](), [scripts/build.py:150-182]()

---

### Layout Stabilizer (`stabilize.py`)

The `scripts/stabilize.py` utility provides deterministic normalization and automated overflow solving. It integrates with `references/stabilizer_profiles.json` to define safe bounds for typography and spacing adjustments [scripts/stabilize.py:26-41]().

**Stabilization Logic**
```mermaid
graph TD
    subgraph "Normalization Pass"
        N1["normalize_tokens"]
        N2["normalize_rgba"]
        N3["normalize_cool_grays"]
    end

    subgraph "Overflow Solver (Iterative)"
        S1["Tighten section-gap"]
        S2["Tighten body line-height"]
        S3["Tighten body font-size"]
        S4["Tighten page margins"]
    end

    Input["HTML Template"] --> N1
    N1 --> N2
    N2 --> N3
    N3 -->|If Page Count > Max| S1
    S1 -->|Check| S2
    S2 -->|Check| S3
    S3 -->|Check| S4
    S4 --> Output["Stabilized HTML"]
```
**Sources:** [scripts/stabilize.py:168-208](), [scripts/stabilize.py:321-360](), [references/stabilizer_profiles.json:22-29]()

For configuration details and the tightening loop logic, see [Layout Stabilizer (stabilize.py)](#5.4).

---

### HTML to PDF Pipeline

Kami utilizes **WeasyPrint** for high-fidelity PDF rendering. Unlike browser-based engines, WeasyPrint supports advanced CSS Paged Media features such as `@page` rules for margins, background bleeds, and margin-box counters [references/production.md:83-111]().

**Production Workflow**
```mermaid
sequenceDiagram
    participant D as Developer
    participant B as build.py
    participant W as WeasyPrint
    participant P as PyPDF
    
    D->>B: python3 scripts/build.py --verify [target]
    B->>W: HTML(source).write_pdf(output)
    W->>W: Resolve @font-face (Relative Paths)
    B->>P: PdfReader(output).pages
    P-->>B: Page Count
    B->>B: Check against max_pages contract
    B->>B: Set PDF Metadata (Author/Producer)
    B-->>D: Result (OK/ERROR)
```
**Sources:** [scripts/build.py:150-182](), [scripts/build.py:103-148](), [references/production.md:20-32]()

**Critical Constraints:**
*   **CWD Sensitivity**: Fonts must be resolved relative to the HTML file [references/production.md:27-32]().
*   **Font Fallback**: Swapping fonts often changes text geometry, requiring a re-verification of the page-count contract [references/production.md:66-67]().

For rendering limitations and CSS workarounds, see [WeasyPrint Rendering & Known Gotchas](#5.2).

---

### PPTX Generation Pipeline

Presentations are generated programmatically via `python-pptx` in `slides.py` and `slides-en.py`. This ensures pixel-perfect alignment of metric cards and brand elements [references/production.md:156-158]().

**Key Pipeline Features:**
*   **Standardized Layouts**: 8 layout functions (Cover, Chapter, Data, etc.) ensure visual consistency [references/production.md:204-213]().
*   **Type Scaling**: Font sizes are significantly increased for projection (e.g., 48pt Display Titles) [references/production.md:188-199]().
*   **Design Token Parity**: The Python scripts use `RGBColor` objects mapped 1:1 to the CSS design tokens [references/production.md:172-186]().

For implementation details on layout helpers and centering logic, see [PPTX Generation Pipeline](#5.3).

**Sources:** [references/production.md:156-213](), [scripts/build.py:185-212]()

---

### Verification & Quality Control

Production is not complete until a multi-step validation loop is satisfied:
1.  **Generation**: The file is successfully written to disk.
2.  **Contract Audit**: The page count matches the template specification (e.g., Resume must be exactly 2 pages) [CLAUDE.md:34-34]().
3.  **Metadata Injection**: PDF metadata (`/Author`, `/Producer`, `/Creator`) is correctly set [scripts/build.py:103-148]().
4.  **Visual Audit**: Optional high-resolution PNG inspection at 150 DPI using `pdftoppm` to catch subtle rendering artifacts [CLAUDE.md:49-64]().

**Sources:** [scripts/build.py:150-182](), [CLAUDE.md:24-37]()

---

