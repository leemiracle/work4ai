<!-- source: DeepWiki mcp.deepwiki.com · repo tw93/Kami · page 3 Document Templates · fetched 2026-11-19 -->

# Document Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [SKILL.md](SKILL.md)
- [assets/templates/changelog-en.html](assets/templates/changelog-en.html)
- [assets/templates/changelog.html](assets/templates/changelog.html)
- [assets/templates/equity-report-en.html](assets/templates/equity-report-en.html)
- [assets/templates/equity-report.html](assets/templates/equity-report.html)
- [assets/templates/long-doc.html](assets/templates/long-doc.html)
- [assets/templates/one-pager-en.html](assets/templates/one-pager-en.html)
- [assets/templates/one-pager.html](assets/templates/one-pager.html)
- [assets/templates/resume.html](assets/templates/resume.html)

</details>



Kami supports eight core document archetypes, each designed with specific structural constraints and communication goals. These templates share a unified design language—warm parchment backgrounds, ink-blue accents, and a serif-led typography hierarchy—but differ in their layout logic and page-count expectations.

The system is fully bilingual, providing mirrored templates for Chinese and English. Chinese variants utilize `TsangerJinKai02` as the primary serif, while English variants use `Charter`.

### Template Routing Logic

The system routes content to specific templates based on user intent and language.

| Document Type | Purpose | CN Template | EN Template |
| :--- | :--- | :--- | :--- |
| **One-Pager** | High-impact 30-second summaries | `one-pager.html` | `one-pager-en.html` |
| **Letter** | Formal memos and correspondence | `letter.html` | `letter-en.html` |
| **Resume** | Strict 2-page professional CV | `resume.html` | `resume-en.html` |
| **Portfolio** | Visual-first project showcases | `portfolio.html` | `portfolio-en.html` |
| **Long Doc** | Deep-dive reports and white papers | `long-doc.html` | `long-doc-en.html` |
| **Slides** | Presentation decks (HTML/PPTX) | `slides.py` | `slides-en.py` |
| **Equity Report** | Financial and investment analysis | `equity-report.html` | `equity-report-en.html` |
| **Changelog** | Version release notes (Mole format) | `changelog.html` | `changelog-en.html` |

**Sources:** [SKILL.md:104-113](), [SKILL.md:93-98](), [CLAUDE.md:15-15]()

---

### Template Architecture & Selection

The following diagram illustrates how the `SKILL.md` router maps natural language requests to specific code entities and their corresponding page-count constraints.

**Template Selection & Constraint Map**
```mermaid
graph TD
    subgraph "Natural Language Triggers"
        A["'做个方案' / 'One-pager'"]
        B["'写封信' / 'Memo'"]
        C["'改简历' / 'CV'"]
        D["'作品集' / 'Case study'"]
        E["'白皮书' / 'Technical report'"]
        F["'PPT' / 'Slides'"]
        G["'研报' / 'Equity report'"]
        H["'更新日志' / 'Changelog'"]
    end

    subgraph "Code Entity Space (Templates)"
        T1["one-pager.html"]
        T2["letter.html"]
        T3["resume.html"]
        T4["portfolio.html"]
        T5["long-doc.html"]
        T6["slides.py (Generator)"]
        T7["equity-report.html"]
        T8["changelog.html"]
    end

    subgraph "Production Constraints (build.py)"
        C1["1 Page Hard Limit"]
        C2["1 Page Hard Limit"]
        C3["2 Pages Strict"]
        C4["6 ± 2 Pages"]
        C5["7 ± 2 Pages"]
        C6["1920x1080 / 16:9"]
        C7["2-3 Pages"]
        C8["1-2 Pages"]
    end

    A --> T1 --> C1
    B --> T2 --> C2
    C --> T3 --> C3
    D --> T4 --> C4
    E --> T5 --> C5
    F --> T6 --> C6
    G --> T7 --> C7
    H --> T8 --> C8
```
**Sources:** [SKILL.md:104-113](), [CLAUDE.md:34-34](), [assets/templates/one-pager.html:6-6]()

---

### One-Pager & Letter Templates
The **One-Pager** is designed for the "30-second grab," utilizing a McKinsey Pyramid structure. It features 3–4 metric cards at the top and limits total word count to 400–600 words. The **Letter** template provides a minimalist, serif-only layout for formal correspondence like resignation letters or recommendation memos, prioritizing generous whitespace (≥10pt paragraph spacing).

For details, see [One-Pager & Letter Templates](#3.1).

**Sources:** [assets/templates/one-pager.html:121-127](), [SKILL.md:106-108]()

---

### Resume & Portfolio Templates
The **Resume** is the most constrained template in the system, enforcing a strict 2-page limit. It requires a Role/Action/Result triad for project descriptions and a 4-card metrics header. The **Portfolio** template shifts focus to visual impact, supporting 6±2 pages of high-resolution imagery and quantifiable project outcomes.

For details, see [Resume & Portfolio Templates](#3.2).

**Sources:** [assets/templates/resume.html:119-146](), [CLAUDE.md:34-34]()

---

### Long Document (White Paper) Template
The **Long Doc** template is intended for technical reports and annual summaries. It follows a structured sequence: Cover, Table of Contents (TOC), Executive Summary, and independent chapters. It utilizes the `<span class='hl'>` tag to create a "highlight rhythm" and implements `break-inside: avoid` to protect figures and cards from awkward page breaks.

For details, see [Long Document (White Paper) Template](#3.3).

**Sources:** [assets/templates/long-doc.html:3-5](), [assets/templates/long-doc.html:141-172]()

---

### Slides Templates (HTML & PPTX)
Kami provides a dual-path slide system. The **HTML Deck** uses a fixed 1920×1080 layout rendered via WeasyPrint for pixel-perfect PDFs. The **Python PPTX Generator** (`slides.py` / `slides-en.py`) allows for native PowerPoint generation using a programmatic API. Both systems support standard layouts including Cover, Metrics, and Code Cards.

For details, see [Slides Templates (HTML Deck & PPTX)](#3.4).

**Sources:** [SKILL.md:111-111](), [CLAUDE.md:17-17]()

---

### Equity Report & Changelog Templates
The **Equity Report** is a specialized financial template featuring ticker headers, price blocks, and financial tables (`.kami-table.financial`). The **Changelog** follows the `tw93/Mole` format, providing structured sections for Breaking Changes, Features, and Fixes in a clean, single-column list.

For details, see [Equity Report & Changelog Templates](#3.5).

**Sources:** [assets/templates/equity-report.html:85-114](), [assets/templates/changelog.html:5-6](), [assets/templates/equity-report.html:234-237]()

---

### Shared Writing & Content Standards

All templates adhere to a core content strategy that prioritizes data over adjectives. The system enforces a specific "Highlight Rhythm" where emphases (using the `--brand` color) are used to draw attention to quantifiable results.

**Content-to-Style Mapping**
```mermaid
graph LR
    subgraph "Writing Principles"
        P1["Data Over Adjectives"]
        P2["Role-Action-Result"]
        P3["Highlight Rhythm"]
    end

    subgraph "Code Implementation"
        S1[".metric-value"]
        S2[".hl { color: var(--brand) }"]
        S3[".proj-row"]
    end

    P1 --> S1
    P1 --> S2
    P2 --> S3
    P3 --> S2
```
**Sources:** [assets/templates/resume.html:130-140](), [assets/templates/resume.html:235-247](), [assets/templates/one-pager.html:181-181]()

---

