<!-- source: DeepWiki mcp.deepwiki.com · repo tw93/Kami · page 8 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHEATSHEET.md](CHEATSHEET.md)
- [README.md](README.md)
- [SKILL.md](SKILL.md)
- [assets/templates/changelog-en.html](assets/templates/changelog-en.html)
- [assets/templates/changelog.html](assets/templates/changelog.html)
- [assets/templates/equity-report-en.html](assets/templates/equity-report-en.html)
- [assets/templates/equity-report.html](assets/templates/equity-report.html)
- [references/design.md](references/design.md)
- [references/production.md](references/production.md)
- [references/resume-writing.md](references/resume-writing.md)
- [references/stabilizer_profiles.json](references/stabilizer_profiles.json)
- [scripts/build.py](scripts/build.py)
- [scripts/shared.py](scripts/shared.py)
- [scripts/stabilize.py](scripts/stabilize.py)

</details>



This page provides a comprehensive reference for the technical terms, design vocabulary, and codebase-specific abbreviations used within the Kami system. It is designed to assist onboarding engineers and AI agents in maintaining the aesthetic and structural integrity of generated documents.

## 1. Core Design Terminology

These terms define the visual identity of Kami and are referenced across all CSS and template files.

| Term | Definition | Code Entity / Value |
|:---|:---|:---|
| **Parchment** | The signature warm-cream background color of all Kami documents. Never pure white. | `--parchment: #f5f4ed` [references/design.md:42]() |
| **Ink Blue** | The sole chromatic accent color used for focal points, CTAs, and section markers. | `--brand: #1B365D` [references/design.md:33]() |
| **Warm Gray** | Neutrals with a yellow-brown undertone. Kami forbids cool blue-grays. | `--near-black`, `--dark-warm`, `--olive`, `--stone` [references/design.md:53-58]() |
| **Serif Authority** | The use of Serif fonts (Charter/TsangerJinKai02/YuMincho) to convey formal authority. | `--serif` [references/design.md:92-109]() |
| **Sans Utility** | The use of Sans-serif fonts for functional UI elements like labels and metadata. In Kami, `--sans` usually mirrors `--serif`. | `--sans` [references/design.md:92]() |
| **Whisper Shadow** | A subtle depth effect created via low-opacity `rgba()` shadows. | `.card:hover` [CHEATSHEET.md:161]() |
| **Ring Shadow** | A depth effect using a solid border or tight spread to avoid hard drop shadows. | [references/design.md:19]() |

**Sources:** [references/design.md:1-60](), [CHEATSHEET.md:7-16]()

---

## 2. Document Archetypes

Kami supports eight specific document types, each with a rigid structural contract and page-count expectation.

### The Document Map: Natural Language to Code Entity
The following diagram bridges user intent (Natural Language) to the specific template entities in the codebase.

```mermaid
graph TD
    subgraph "User Intent (Natural Language)"
        A["'Make a resume'"] 
        B["'Write a white paper'"]
        C["'Project proposal'"]
        D["'Formal letter'"]
        E["'Stock analysis'"]
        F["'Release notes'"]
    end

    subgraph "Code Entity Space (Templates)"
        T1["resume.html / resume-en.html"]
        T2["long-doc.html / long-doc-en.html"]
        T3["one-pager.html / one-pager-en.html"]
        T4["letter.html / letter-en.html"]
        T5["equity-report.html / equity-report-en.html"]
        T6["changelog.html / changelog-en.html"]
    end

    subgraph "Build Pipeline (scripts/build.py)"
        BP["HTML_TARGETS"]
    end

    A --> T1
    B --> T2
    C --> T3
    D --> T4
    E --> T5
    F --> T6

    T1 & T2 & T3 & T4 & T5 & T6 --> BP
```
**Sources:** [SKILL.md:104-113](), [scripts/build.py:31-50]()

*   **One-Pager**: A single-page A4 document (400-600 words) using a McKinsey Pyramid structure [SKILL.md:106](), [scripts/build.py:33]().
*   **Long Doc**: A multi-page technical report or white paper with a cover and TOC [SKILL.md:107](), [scripts/build.py:35]().
*   **Resume**: A strictly 2-page document using the Role/Action/Result triad [references/resume-writing.md:7-35](), [scripts/build.py:37]().
*   **Equity Report**: A 2-3 page financial analysis with tickers and risk matrices [SKILL.md:112](), [scripts/build.py:45]().
*   **Changelog**: A 1-2 page release notes document following the `tw93/Mole` format [SKILL.md:113](), [scripts/build.py:48]().
*   **Slides**: 16:9 presentations generated via `slides.py` or `slides-en.py` [scripts/build.py:51-54]().

---

## 3. Technical & Implementation Jargon

### Build & Rendering Terms
*   **WeasyPrint**: The primary engine used to convert Kami's HTML/CSS into high-fidelity PDFs [references/production.md:7-25]().
*   **python-pptx**: The library used in `slides.py` and `slides-en.py` to programmatically generate PowerPoint files [references/production.md:163]().
*   **Solid Hex Conversion**: The requirement to use solid hex codes for tag backgrounds instead of `rgba()` to avoid a WeasyPrint rendering bug where padding and glyph areas overlap [references/design.md:71-83]().
*   **Stabilizer**: The `scripts/stabilize.py` utility that normalizes CSS tokens and iteratively adjusts layout (font-size, margins) to solve page overflow [scripts/stabilize.py:1-10]().
*   **Page-Count Contract**: The strict enforcement of page limits (e.g., 2 pages for resumes) verified by `scripts/build.py` [scripts/build.py:30-50]().

### Writing & Logic Terms
*   **Brand Profile**: A user-specific configuration file (`~/.config/kami/brand.md`) containing YAML frontmatter for personal details and Markdown for habit notes [SKILL.md:16-21]().
*   **Placeholder Substitution**: The process of replacing `{{NAME}}`, `{{AUTHOR}}`, etc., in templates with values from the brand profile [SKILL.md:23-40]().
*   **Role/Action/Result (RAR)**: The required structure for resume bullets to ensure quantified impact [references/resume-writing.md:7-35]().
*   **Highlight Rhythm**: The constraint of using `.hl` sparingly (≤ 2 per line) to maintain editorial focus [references/resume-writing.md:62-76]().

---

## 4. System Architecture & Data Flow

This diagram illustrates how content flows from a user's raw input through the Kami transformation layers to reach the final production output.

```mermaid
graph LR
    subgraph "Input Layer"
        U["User Prompt / Markdown"]
        B["brand.md (Profile)"]
    end

    subgraph "Transformation (AI Agent / SKILL.md)"
        L["Layer A: Placeholder Sub"]
        C["Layer B: Session Defaults"]
        V["Layer C: Visual Customization"]
    end

    subgraph "Refinement (Scripts)"
        STB["stabilize.py (CSS Normalization)"]
    end

    subgraph "Production (build.py)"
        WP["WeasyPrint (PDF)"]
        PP["python-pptx (PPTX)"]
    end

    U & B --> L
    L --> C
    C --> V
    V --> STB
    STB --> WP
    STB --> PP
```
**Sources:** [SKILL.md:14-67](), [scripts/build.py:1-17](), [scripts/stabilize.py:1-10]()

---

## 5. CSS Utility Classes Reference

Specific classes used within templates to enforce the design system.

| Class | Usage | Implementation Detail |
|:---|:---|:---|
| `.hl` | High-light | Applies `--brand` color and `font-weight: 500`. Forbidden to use `italic` [references/design.md:82](). |
| `.metrics` | Data Row | A flex container for displaying key figures in resumes or equity reports [references/resume-writing.md:37-58](). |
| `.section-title` | Header | Includes a 2.5pt solid `--brand` left border as a signature [CHEATSHEET.md:182-191](). |
| `.kami-table` | Table | Standardized table with `border-collapse` and `9.5pt` font [CHEATSHEET.md:199-202](). |
| `.tag` | Badge | Must use solid hex (e.g., `#E4ECF5`) to prevent alpha-compositing bugs [references/design.md:71-83](). |
| `.callout` | Emphasis | A box with `.ivory` background and `--brand` left border for key notes [assets/templates/equity-report.html:246-254](). |
| `.ticker-block` | Finance | Specific to equity reports, contains company name and ticker symbol [assets/templates/equity-report.html:94-114](). |

**Sources:** [references/design.md:71-83](), [CHEATSHEET.md:148-205](), [assets/templates/equity-report.html:84-254](), [references/resume-writing.md:37-76]()