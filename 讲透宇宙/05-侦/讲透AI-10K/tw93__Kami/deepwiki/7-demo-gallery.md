<!-- source: DeepWiki mcp.deepwiki.com · repo tw93/Kami · page 7 Demo Gallery · fetched 2026-11-19 -->

# Demo Gallery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [assets/demos/demo-agent-slides.png](assets/demos/demo-agent-slides.png)
- [assets/demos/demo-kaku.html](assets/demos/demo-kaku.html)
- [assets/demos/demo-kaku.pdf](assets/demos/demo-kaku.pdf)
- [assets/demos/demo-kaku.png](assets/demos/demo-kaku.png)
- [assets/demos/demo-musk-resume.png](assets/demos/demo-musk-resume.png)
- [assets/demos/demo-tesla.png](assets/demos/demo-tesla.png)

</details>



The **Demo Gallery** provides a suite of reference documents that showcase the aesthetic and structural capabilities of the Kami design system. These files serve both as visual benchmarks for the "Parchment" aesthetic and as functional starting points for AI agents or developers to clone and modify.

The demos are located in the `assets/demos/` directory and cover the primary document archetypes supported by the system: Resumes, Equity Reports, Portfolios, and Slide Decks.

### Gallery Overview

| Demo File | Language | Format | Key Features Demonstrated |
| :--- | :--- | :--- | :--- |
| `demo-musk-resume.html` | EN | Resume | 2-page constraint, 4-card metrics, timeline, Role/Action/Result triad. |
| `demo-tesla.html` | CN | Equity Report | Financial analysis, risk matrix, ticker header, financial tables. |
| `demo-kaku.html` | JP | Portfolio | Best-effort Japanese CJK mapping, terminal emulator showcase. |
| `demo-agent-slides.html`| EN | Slides | 1920x1080 landscape, technical diagrams, technical content. |

Sources: [CLAUDE.md:40-47](), [assets/demos/demo-kaku.html:1-7]()

---

### Technical Architecture of Demos

The demos bridge the gap between high-level design constraints (Natural Language Space) and concrete CSS/HTML implementation (Code Entity Space). Each demo is a self-contained HTML file that uses the standard Kami token set and follows strict page-count contracts.

**Demo Generation Workflow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["SKILL.md Rules"] --> B["Template Choice"]
        B --> C["assets/templates/"]
    end

    subgraph "Code Entity Space"
        C --> D["assets/demos/*.html"]
        D --> E["scripts/build.py"]
        E --> F["WeasyPrint Engine"]
        F --> G["Final PDF (assets/demos/*.pdf)"]
        G --> H["PNG Preview (150dpi)"]
    end

    style D stroke-width:4px
```
Sources: [CLAUDE.md:8-19](), [CLAUDE.md:27-32](), [CLAUDE.md:49-54]()

---

### Document Demos (Resume, Equity Report, Portfolio)

These demos illustrate the core professional document types. They adhere strictly to the "Nine Iron Rules" of Kami, such as the prohibition of `font-weight: bold` in favor of the `--brand` color and the use of the 4pt base grid.

*   **`demo-musk-resume`**: A two-page English resume. It demonstrates the strict 2-page constraint [CLAUDE.md:34-34]() and the use of Charter serif for English templates [CLAUDE.md:113-113]().
*   **`demo-tesla`**: A Chinese Equity Report for Tesla Q1 2026. It showcases the specialized `.kami-table.financial` and risk matrix components.
*   **`demo-kaku`**: A Japanese portfolio for a terminal emulator. It demonstrates the best-effort CJK font fallback chain, prioritizing `YuMincho` [assets/demos/demo-kaku.html:50-51]().

For details, see [Document Demos (Resume, Equity Report, Portfolio)](#7.1).

Sources: [CLAUDE.md:44-46](), [assets/demos/demo-kaku.html:50-61]()

---

### Agent Slides Demo

The `demo-agent-slides.html` is a specialized technical presentation. It serves a dual purpose: it provides a deep dive into "Agent Engineering" while simultaneously acting as the primary live showcase of the Kami slide framework.

**Key Technical Concepts Showcased:**
*   **Slide Geometry**: Fixed layout designed for 1920x1080 screen display, rendered to landscape A4 for PDF.
*   **Technical Content**: Covers the Agent Loop (PLAN/ACT/OBSERVE/REFLECT) and the four memory tiers (Working, Procedural, Episodic, Semantic).
*   **Visual Standards**: Demonstrates the halving of letter-spacing when scaling from print to slide formats.

For details, see [Agent Slides Demo](#7.2).

Sources: [CLAUDE.md:47-47](), [CLAUDE.md:56-64]()

---

### Regeneration and Verification

To ensure demos remain synchronized with the design system, they can be regenerated and verified using `scripts/build.py`. This process checks for "token drift" against the design system's source of truth.

**System Verification Flow**
```mermaid
graph LR
    "HTML Source" -- "scripts/build.py --check" --> "CSS Scanner"
    "CSS Scanner" -- "Validates" --> "tokens.json"
    "CSS Scanner" -- "Verifies" --> "Page Count Contract"
    "Page Count Contract" -- "Triggers" --> "WeasyPrint"
    "WeasyPrint" -- "Outputs" --> "demo-*.pdf"
```

To regenerate all outputs and verify invariants:
```bash
python3 scripts/build.py          # build all outputs
python3 scripts/build.py --check  # scan CSS invariants and token drift
python3 scripts/build.py --verify # verify templates, page counts, and fonts
```

Sources: [CLAUDE.md:26-32](), [CLAUDE.md:68-70]()

---

