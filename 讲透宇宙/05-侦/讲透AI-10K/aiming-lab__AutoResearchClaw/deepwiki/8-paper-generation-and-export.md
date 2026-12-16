<!-- source: DeepWiki mcp.deepwiki.com · repo aiming-lab/AutoResearchClaw · page 8 Paper Generation and Export · fetched 2026-11-19 -->

# Paper Generation and Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [researchclaw/experiment/visualize.py](researchclaw/experiment/visualize.py)
- [researchclaw/literature/novelty.py](researchclaw/literature/novelty.py)
- [researchclaw/pipeline/contracts.py](researchclaw/pipeline/contracts.py)
- [researchclaw/pipeline/executor.py](researchclaw/pipeline/executor.py)
- [researchclaw/pipeline/runner.py](researchclaw/pipeline/runner.py)
- [researchclaw/templates/compiler.py](researchclaw/templates/compiler.py)
- [researchclaw/templates/conference.py](researchclaw/templates/conference.py)
- [researchclaw/templates/converter.py](researchclaw/templates/converter.py)
- [tests/test_decision_agent.py](tests/test_decision_agent.py)
- [tests/test_rc_runner.py](tests/test_rc_runner.py)

</details>



This page provides an overview of how AutoResearchClaw converts research outputs (Markdown drafts, experimental results, citations) into conference-ready LaTeX papers. It covers the architecture of the paper generation pipeline, the template system, the Markdown-to-LaTeX conversion process, and citation verification mechanisms.

For detailed information about the paper writing stages (16-19), see [Phase G: Paper Writing](#3.6). For information about the quality gate that precedes export, see [Phase H: Finalization](#3.7). This page focuses specifically on the technical implementation of stages 22 (`EXPORT_PUBLISH`) and 23 (`CITATION_VERIFY`), plus the template and conversion infrastructure they depend on.

## Pipeline Context

Paper generation and export occur in **Phase H: Finalization** after the paper has been drafted, reviewed, and revised in Phase G. The process involves two primary stages defined in the pipeline contracts:

| Stage | Name | Purpose | Key Artifacts |
|-------|------|---------|---------------|
| 22 | `EXPORT_PUBLISH` | Convert Markdown draft to LaTeX using conference template | `paper.tex`, `paper.pdf` |
| 23 | `CITATION_VERIFY` | Validate all citations against academic databases | `verification_report.json` |
| — | Deliverables | Package all outputs into `deliverables/` directory | Comprehensive bundle |

The export system reads the `RCConfig` to determine the target conference, author information, and bibliography settings.

**Sources:** [researchclaw/pipeline/contracts.py:179-200](), [researchclaw/pipeline/executor.py:185-186](), [researchclaw/templates/converter.py:1-14]()

## Export Configuration

The export behavior is controlled by configuration settings. The system supports major AI conferences including NeurIPS, ICLR, and ICML through specialized `ConferenceTemplate` instances.

Configuration example (logic handled in `RCConfig`):
```yaml
export:
  target_conference: "neurips_2024"  # or "iclr_2025", "icml_2024"
  authors: "Anonymous"
  bib_file: "references"
```

The system automatically resolves these identifiers to `ConferenceTemplate` instances which manage specific LaTeX requirements like `author_format` (e.g., `icml` author lists) and `bib_style`.

**Sources:** [researchclaw/templates/conference.py:20-35](), [researchclaw/templates/conference.py:168-213](), [researchclaw/templates/converter.py:52-60]()

## System Architecture

The following diagram illustrates the flow from Markdown research artifacts to final LaTeX deliverables, bridging the "Natural Language Space" (Markdown) to "Code Entity Space" (Python classes and functions).

### Export and Verification Flow

```mermaid
graph TB
    subgraph "Natural Language Space (Artifacts)"
        DraftMD["paper_revised.md<br/>(Markdown)"]
        RefsBib["references.bib<br/>(BibTeX)"]
    end
    
    subgraph "Code Entity Space (researchclaw.templates)"
        Converter["markdown_to_latex()<br/>[converter.py]"]
        Template["ConferenceTemplate<br/>[conference.py]"]
        Compiler["compile_latex()<br/>[compiler.py]"]
    end
    
    subgraph "Code Entity Space (researchclaw.literature)"
        Novelty["check_novelty()<br/>[novelty.py]"]
        S2Search["search_papers_multi_query()<br/>[search.py]"]
    end
    
    DraftMD --> Converter
    Template --> Converter
    Converter --> PaperTex["paper.tex"]
    
    PaperTex --> Compiler
    Compiler --> PDF["paper.pdf"]
    
    RefsBib --> Novelty
    Novelty --> S2Search
    S2Search --> VerifiedBib["references_verified.bib"]
    
    subgraph "Deliverables Output"
        DelDir["deliverables/<br/>paper.tex<br/>paper.pdf<br/>references_verified.bib"]
    end
    
    PDF --> DelDir
    VerifiedBib --> DelDir
```

**Sources:** [researchclaw/templates/converter.py:52-127](), [researchclaw/templates/compiler.py:54-161](), [researchclaw/literature/novelty.py:185-250]()

## Conference Template System

The template system provides conference-specific formatting through the `ConferenceTemplate` dataclass.

### Template Registry

AutoResearchClaw maintains a registry of templates for major venues. Each template defines specific LaTeX environments and bibliography styles.

```mermaid
graph LR
    subgraph "ConferenceTemplate Entities [conference.py]"
        N24["NEURIPS_2024<br/>(1 column, plainnat)"]
        I25["ICLR_2025<br/>(1 column, iclr2025_conference)"]
        M24["ICML_2024<br/>(2 columns, icml2024)"]
    end
    
    subgraph "Rendering Logic"
        RP["render_preamble()"]
        RF["render_footer()"]
        GSF["get_style_files()"]
    end
    
    N24 --> RP
    I25 --> RP
    M24 --> RP
```

### Template Properties

Each `ConferenceTemplate` instance in `researchclaw/templates/conference.py` defines:

| Property | Purpose |
|----------|---------|
| `style_package` | The `.sty` file name (e.g., `neurips_2024`). |
| `author_format` | Switch for `icml` (authorlist) vs standard `neurips`/`iclr` (author block) [researchclaw/templates/conference.py:78-90](). |
| `columns` | Determines 1-column vs 2-column layout. |
| `bib_style` | The `.bst` style to use for the bibliography. |

**Sources:** [researchclaw/templates/conference.py:20-35](), [researchclaw/templates/conference.py:126-159](), [researchclaw/templates/conference.py:168-213]()

## Markdown-to-LaTeX Conversion

The `markdown_to_latex` function in `researchclaw/templates/converter.py` handles the conversion of AI-generated Markdown into syntactically correct LaTeX.

### Conversion Pipeline Logic

1.  **Preprocessing**: Handles duplicate tables via `_deduplicate_tables` [researchclaw/templates/converter.py:103]() and rounds raw metrics [researchclaw/templates/converter.py:89]().
2.  **Section Parsing**: Splits content into sections (Abstract, Introduction, etc.) using `_parse_sections` [researchclaw/templates/converter.py:90]().
3.  **Inline Conversion**: Translates formatting while preserving math blocks `\(...\)` and `\[...\]` [researchclaw/templates/converter.py:9]().
4.  **Sanitization**: A final pass `_sanitize_latex_output` [researchclaw/templates/converter.py:135]() fixes common LLM artifacts like unescaped HTML entities (`&nbsp;`) or broken citation markers (`:NOT_IN_BIB`) [researchclaw/templates/converter.py:161-162]().

**Sources:** [researchclaw/templates/converter.py:52-127](), [researchclaw/templates/converter.py:135-195]()

## Automated Compilation and Repair

The system attempts to verify `.tex` files compile using `compile_latex` in `researchclaw/templates/compiler.py`.

### Self-Healing Compilation

If `pdflatex` fails, the system enters a repair loop defined in `fix_common_latex_errors` [researchclaw/templates/compiler.py:164]():
- **Cyrillic Transliteration**: Automatically converts non-Latin author names that crash `pdflatex` using a mapping [researchclaw/templates/compiler.py:26-39]().
- **Table Repair**: Fixes escaped ampersands `\&` inside tabular environments where they should be raw `&` separators [researchclaw/templates/compiler.py:185-189]().
- **Unicode Sanitization**: Strips problematic invisible characters like `U+202F` (NARROW NO-BREAK SPACE) that crash subprocess text decoding [researchclaw/templates/compiler.py:96-100]().

**Sources:** [researchclaw/templates/compiler.py:54-161](), [researchclaw/templates/compiler.py:164-189]()

## Citation Verification and Novelty

Before final export, the system validates the bibliography and checks for research novelty.

### Novelty Checking (Stage 23)
The `check_novelty` function [researchclaw/literature/novelty.py:185]() uses Semantic Scholar and arXiv to:
1.  Extract keywords from the generated hypotheses [researchclaw/literature/novelty.py:218-219]().
2.  Search for existing papers using `search_papers_multi_query` [researchclaw/literature/novelty.py:232]().
3.  Compute a `novelty_score` using Jaccard similarity [researchclaw/literature/novelty.py:150-156]() and title comparison [researchclaw/literature/novelty.py:159-162]().

### Visual Quality and Figures
The export pipeline leverages `researchclaw/experiment/visualize.py` to generate publication-quality charts:
- **Style Injection**: `_setup_academic_style` [researchclaw/experiment/visualize.py:93]() sets LaTeX-compatible fonts (serif) and high DPI (300) [researchclaw/experiment/visualize.py:96-104]().
- **Color Palettes**: Uses Paul Tol colorblind-safe palettes like `_PAUL_TOL_BRIGHT` [researchclaw/experiment/visualize.py:38-46]().

**Sources:** [researchclaw/literature/novelty.py:185-250](), [researchclaw/experiment/visualize.py:93-114](), [researchclaw/pipeline/executor.py:186]()

## Deliverables and Export

For details on the specific conference templates and their requirements, see [Conference Templates](#8.1).
For technical details on the conversion logic, see [Markdown-to-LaTeX Conversion](#8.2).
For the mechanics of the citation validation, see [Citation Verification System](#8.3).

---

