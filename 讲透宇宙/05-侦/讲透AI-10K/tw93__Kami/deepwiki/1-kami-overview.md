<!-- source: DeepWiki mcp.deepwiki.com · repo tw93/Kami · page 1 Kami Overview · fetched 2026-11-19 -->

# Kami Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [SKILL.md](SKILL.md)

</details>



**Kami (紙, かみ)** is a Japanese-inspired aesthetic constraint system and document framework designed to produce high-quality, print-ready professional documents. It is built on the philosophy that "Good content deserves good paper," moving away from generic corporate templates toward a "warm parchment" aesthetic that reads like literature rather than a dashboard [README.md:13-17](), [SKILL.md:8-10]().

Kami is part of the **Kaku·Waza·Kami** trilogy:
*   **Kaku (書く):** Writes the code.
*   **Waza (技):** Drills the habits.
*   **Kami (紙):** Delivers the final documents [README.md:17-17](), [SKILL.md:12-12]().

### System Architecture: Natural Language to Document Space

Kami functions as an AI-orchestrated pipeline. Users provide natural language intent, and AI agents (like Claude Code or Codex) use the Kami skill to map that intent to specific HTML/CSS templates or Python-based slide generators.

**Figure 1: AI Agent Routing Logic**
```mermaid
graph TD
    User["User Intent (Natural Language)"] --> Trigger["SKILL.md Triggers"]
    Trigger --> Profile["Step 0: Load brand.md Profile"]
    Profile --> Lang["Step 1: Language Detection"]
    
    subgraph "Step 2: Document Selection"
        Lang -- "Chinese" --> CN["*.html / slides.py"]
        Lang -- "English" --> EN["*-en.html / slides-en.py"]
        Lang -- "Japanese" --> JP["Best-effort CJK Path"]
    end

    CN --> Build["scripts/build.py"]
    EN --> Build
    JP --> Build
    Build --> PDF["Final PDF (via WeasyPrint)"]
    Build --> PPTX["Final PPTX (via python-pptx)"]

    style PDF stroke-width:2px
    style PPTX stroke-width:2px
```
Sources: [SKILL.md:14-113](), [README.md:80-85]()

---

### Supported Document Types

Kami supports eight core document archetypes. The system automatically selects the correct template family (CN vs. EN) based on the user's input language [SKILL.md:102-113]().

| Document Type | Purpose | Template (CN / EN) |
| :--- | :--- | :--- |
| **One-Pager** | Executive summaries, startup intros | `one-pager.html` / `one-pager-en.html` |
| **Long Doc** | White papers, technical reports | `long-doc.html` / `long-doc-en.html` |
| **Letter** | Formal memos, recommendation letters | `letter.html` / `letter-en.html` |
| **Portfolio** | Project showcases, case studies | `portfolio.html` / `portfolio-en.html` |
| **Resume** | 2-page strict professional CVs | `resume.html` / `resume-en.html` |
| **Slides** | Keynote decks (HTML or PPTX) | `slides.py` / `slides-en.py` |
| **Equity Report** | Investment memos, financial analysis | `equity-report.html` / `equity-report-en.html` |
| **Changelog** | Release notes (Mole format) | `changelog.html` / `changelog-en.html` |

For more details on specific formats, see [Document Templates](#3).

---

### Design Philosophy: The Iron Rules

Kami is defined by a strict set of design tokens and rules that prevent "design drift." It relies on a single chromatic accent color (**Ink Blue**) and a warm **Parchment** canvas [README.md:82-95]().

**Figure 2: Design Token & Code Entity Mapping**
```mermaid
graph LR
    subgraph "Design Tokens"
        P["'--parchment': #f5f4ed"]
        B["'--brand': #1B365D"]
        S["'--serif': Tsanger/Charter/YuMincho"]
    end

    subgraph "Code Entities (HTML/CSS/Scripts)"
        Body["'body' background in templates"]
        Accent["'--brand' variable in 'SKILL.md' Layer C"]
        Build["'scripts/build.py' --check (CSS Invariants)"]
    end

    P --> Body
    B --> Accent
    S --> Build
```
Sources: [README.md:86-96](), [SKILL.md:57-62](), [CLAUDE.md:28-29]()

---

### AI Agent Integration

Kami is designed to be installed as a "skill" for AI agents. It bypasses complex UI interactions by allowing agents to read a `SKILL.md` manifest and a tiered specification system [SKILL.md:1-4]().

*   **Installation:** Use `npx skills add tw93/kami` for Claude Code or generic agents [README.md:50-58]().
*   **Triggers:** Responds to natural requests like "make a one-pager" or "帮我排版一份长文档" [README.md:70-72](), [SKILL.md:3-3]().
*   **Brand Profile:** Supports a local `~/.config/kami/brand.md` for persisting user identity, brand colors, and writing habits [SKILL.md:14-21](), [README.md:74-78]().

For details on setup, see [Getting Started & AI Agent Integration](#1.1).

---

### Repository Structure

The repository is organized to separate design definitions, content standards, and build tooling.

*   **`references/`**: Contains the "source of truth" for `design.md`, `writing.md`, and `production.md` [CLAUDE.md:12-14]().
*   **`assets/templates/`**: Houses the 8 document archetypes in bilingual versions [CLAUDE.md:15-15]().
*   **`scripts/build.py`**: The primary CLI tool for PDF/PPTX generation and design verification [CLAUDE.md:17-17](), [CLAUDE.md:26-32]().

For a full map of the codebase, see [Repository Structure & File Map](#1.2).

---
**Sources:**
* [README.md:1-135]()
* [SKILL.md:1-118]()
* [CLAUDE.md:1-35]()

---

