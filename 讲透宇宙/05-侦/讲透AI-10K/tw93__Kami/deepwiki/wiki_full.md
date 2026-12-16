# Page: Kami Overview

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

# Page: Getting Started & AI Agent Integration

# Getting Started & AI Agent Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SKILL.md](SKILL.md)
- [dist/kami.zip](dist/kami.zip)
- [scripts/package-skill.sh](scripts/package-skill.sh)

</details>



Kami (紙) is the third installment in the Kaku·Waza·Kami trilogy, designed as an aesthetic constraint system for professional documents [README.md:13-18](). Unlike generic document generators, Kami enforces a specific visual identity: a warm parchment canvas (`#f5f4ed`), ink-blue accents (`#1B365D`), and a serif-led typography hierarchy [README.md:80-93]().

This page details how to install Kami as an AI skill, the natural-language triggers that activate its logic, the brand profile system, and the bilingual routing logic.

## AI Skill Installation

Kami is designed to be installed as an AI "skill" or tool, allowing agents like Claude Code or Codex to access templates and build scripts directly.

### CLI Installation
For terminal-based agents, use `npx` to add the skill globally:

| Agent | Command |
| :--- | :--- |
| **Claude Code** | `npx skills add tw93/kami -a claude-code -g -y` |
| **Generic Agents** | `npx skills add tw93/kami -a '*' -g -y` |

Sources: [README.md:48-58]()

### Manual Installation (Claude Desktop)
1. Download the latest `kami.zip` from the GitHub releases [README.md:62]().
2. In Claude Desktop, navigate to **Customize > Skills > "+" > Create skill**.
3. Upload the ZIP file. The skill auto-triggers from natural requests without slash commands [README.md:62-66]().

## Natural Language Triggers

Kami uses a semantic trigger system defined in `SKILL.md` to intercept user requests related to document production and typography [SKILL.md:2-3]().

### Trigger Phrases
*   **English:** `make a one-pager for my startup`, `turn this research into a long doc`, `write a formal letter`, `make a portfolio of my projects`, `build me a resume`, `design a slide deck for my talk` [README.md:70]().
*   **中文:** `帮我做一份一页纸`, `帮我排版一份长文档`, `帮我写一封正式信件`, `帮我做一份作品集`, `帮我做一份简历`, `帮我做一套演讲幻灯片` [README.md:71]().
*   **日本語:** `スタートアップ向けの一枚资料を作って`, `履歴書を作って`, `登壇用スライドを作って` [README.md:72]().

Sources: [README.md:68-73](), [SKILL.md:3]()

## Brand Profile Integration

Kami supports an optional persistent identity via a brand profile. This allows agents to maintain consistency across documents without repetitive prompting.

### Loading Hierarchy
The agent checks for profiles in the following order:
1. `~/.config/kami/brand.md` (XDG-compliant, preferred) [SKILL.md:18]().
2. `~/.kami/brand.md` (Legacy fallback) [SKILL.md:19]().

### Data Application Layers
*   **Layer A (Substitution):** Replaces `{{NAME}}`, `{{EMAIL}}`, `{{GITHUB_URL}}` etc., in HTML templates [SKILL.md:23-39]().
*   **Layer B (Session Defaults):** Fills missing signals like `language`, `page_size`, or `currency_locale` (e.g., `USD` vs `CNY`) [SKILL.md:42-55]().
*   **Layer C (Visuals):** Injects `brand_color` into the CSS `--brand` variable and sets the `logo` path [SKILL.md:57-62]().
*   **Layer D (Habits):** Treats Markdown body text as additional voice/style context [SKILL.md:64-67]().

Sources: [SKILL.md:14-67](), [README.md:74-79]()

## Bilingual Routing Logic

The routing logic dictates how an agent selects the correct template and reference materials based on the user's input language.

### Routing Table
The system prioritizes matching the user's language. English uses dedicated `-en` files, while Chinese and Japanese share the primary templates [SKILL.md:87-98]().

| User Language | HTML Templates | Slides Template |
| :--- | :--- | :--- |
| **Chinese (Primary)** | `*.html` | `scripts/slides.py` |
| **English** | `*-en.html` | `scripts/slides-en.py` |
| **Japanese (Best-effort)**| `*.html` | `scripts/slides.py` |

Sources: [SKILL.md:93-98]()

### Document Type Mapping
The agent maps keywords to eight core document archetypes [SKILL.md:102-113]():

| Document Type | CN Template | EN Template |
| :--- | :--- | :--- |
| **One-Pager** | `one-pager.html` | `one-pager-en.html` |
| **Long Doc** | `long-doc.html` | `long-doc-en.html` |
| **Letter** | `letter.html` | `letter-en.html` |
| **Portfolio** | `portfolio.html` | `portfolio-en.html` |
| **Resume** | `resume.html` | `resume-en.html` |
| **Slides** | `scripts/slides.py` | `scripts/slides-en.py` |
| **Equity Report** | `equity-report.html` | `equity-report-en.html` |
| **Changelog** | `changelog.html` | `changelog-en.html` |

Sources: [SKILL.md:104-113]()

## Data Flow & Implementation

### Natural Language to Template Routing
This diagram illustrates how a user request is parsed and routed to specific file entities.

```mermaid
graph TD
    User["User Prompt"] -- "Natural Language Trigger" --> Skill["SKILL.md Logic"]
    Skill -- "Parse brand.md" --> Profile["Profile Context"]
    Skill -- "Detect Language" --> LangSwitch{"Language?"}
    
    LangSwitch -- "Chinese" --> CN_Route["CN Templates (*.html)"]
    LangSwitch -- "English" --> EN_Route["EN Templates (*-en.html)"]
    
    CN_Route -- "Resume" --> R_CN["resume.html"]
    CN_Route -- "Equity Report" --> E_CN["equity-report.html"]
    
    EN_Route -- "Resume" --> R_EN["resume-en.html"]
    EN_Route -- "Equity Report" --> E_EN["equity-report-en.html"]
    
    Profile -.-> R_CN
    Profile -.-> R_EN

    subgraph "Code Entity Space"
        R_CN
        E_CN
        R_EN
        E_EN
    end
```
Sources: [SKILL.md:14-113](), [README.md:68-79]()

### Skill Execution & Packaging
When the skill is invoked, it interacts with the build scripts and the packaging logic to deliver the final PDF or PPTX.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Input["'Make me a resume'"]
    end

    subgraph "Code Entity Space"
        Agent["AI Agent (Claude/Codex)"]
        BuildScript["scripts/build.py"]
        Packager["scripts/package-skill.sh"]
        Templates["assets/templates/"]
        
        Agent -- "Selects" --> Templates
        Agent -- "Executes" --> BuildScript
        BuildScript -- "Generates" --> PDF["Output PDF"]
        Packager -- "Filters & Zips" --> ZIP["dist/kami.zip"]
    end

    Input --> Agent
```
Sources: [scripts/package-skill.sh:1-37](), [SKILL.md:121-130](), [README.md:62-64]()

---

# Page: Repository Structure & File Map

# Repository Structure & File Map

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHEATSHEET.md](CHEATSHEET.md)
- [CLAUDE.md](CLAUDE.md)
- [references/brand.example.md](references/brand.example.md)
- [references/design.md](references/design.md)
- [references/tokens.json](references/tokens.json)

</details>



This page details the organizational logic of the Kami repository. It describes the role of each directory and top-level file, their change-frequency expectations, and the data flow between the design system tokens and the final document templates.

## High-Level Directory Overview

The repository is organized into four primary zones: **Core Logic** (root), **Templates & Assets** (`assets/`), **Specifications** (`references/`), and **Tooling** (`scripts/`).

| Directory / File | Purpose | Change Frequency |
| :--- | :--- | :--- |
| `SKILL.md` | AI Agent routing logic and operating rules. | Low |
| `CHEATSHEET.md` | Quick design reference and English-only source. | Low |
| `references/` | Source of truth for Design, Writing, and Production. | Low |
| `assets/templates/` | 8 document archetypes in 2 base language families. | Medium |
| `assets/demos/` | Reference demos (PDF/PNG) generated from templates. | Medium |
| `assets/diagrams/` | SVG-based primitives for architecture and flows. | Low |
| `scripts/` | Python build pipeline, stabilizer, and packagers. | Low |
| `dist/kami.zip` | Claude Desktop ZIP artifact for agent installation. | Medium |

Sources: [CLAUDE.md:8-19](), [CHEATSHEET.md:1-3]()

## Core Files & Specifications

### 1. Agent Routing (`SKILL.md`)
The `SKILL.md` file acts as the entry point for AI agents. It defines the natural language triggers that activate the Kami skill and provides the protocol for document generation. It also specifies the expected page counts for each template type [CLAUDE.md:34]().

### 2. The Reference System (`references/`)
This directory contains the "Constitution" of the repository:
*   `design.md`: Defines the "Ten Invariants" (e.g., no pure white, no italics) and technical tokens [references/design.md:9-20]().
*   `writing.md`: Establishes the Role/Action/Result triad and editorial rhythm [CLAUDE.md:13]().
*   `production.md`: Documents technical workarounds for the WeasyPrint PDF engine, such as the "Tag rgba double-rectangle" bug [CLAUDE.md:76]().
*   `tokens.json`: The machine-readable source of truth for the color palette [references/tokens.json:1-11]().
*   `brand.example.md`: A template for user-specific overrides like name, role, and brand colors [references/brand.example.md:12-25]().

### 3. Quick References (`CHEATSHEET.md`)
A compressed summary of design tokens, font stacks, and component classes (e.g., `.card`, `.tag`, `.section-title`) used for rapid updates [CHEATSHEET.md:148-191]().

Sources: [CLAUDE.md:1-18](), [references/design.md:1-22](), [references/tokens.json:1-11]()

## Template & Asset Architecture

### Document Templates (`assets/templates/`)
Kami supports eight document types. Unlike the reference docs which are English-only, templates contain the bilingual logic [CLAUDE.md:21]().

*   **One-Pager & Letter**: Single-page formal documents.
*   **Resume**: Strict 2-page professional profile [CLAUDE.md:34]().
*   **Long Doc**: 7 ± 2 page white papers [CLAUDE.md:34]().
*   **Portfolio**: 6 ± 2 page visual showcases [CLAUDE.md:34]().
*   **Slides**: Landscape presentations (HTML and PPTX) [CLAUDE.md:34]().
*   **Equity Report**: 2-3 page financial analysis [CLAUDE.md:34]().
*   **Changelog**: 1-2 page release notes [CLAUDE.md:34]().

### Visual Demos (`assets/demos/`)
Contains pre-rendered assets that serve as visual benchmarks:
*   `demo-tesla`: Equity report (CN) [CLAUDE.md:44]().
*   `demo-musk-resume`: Resume (EN) [CLAUDE.md:46]().
*   `demo-agent-slides`: Presentation (EN) [CLAUDE.md:47]().

Sources: [CLAUDE.md:34-47](), [references/design.md:120-142]()

## System Data Flow & Entity Mapping

### Natural Language to Code Entity Mapping
This diagram bridges the user's intent to the specific file-system entities used by the AI Agent.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Trigger["'Generate an equity report' / '写研究报告'"]
        Context["Brand Preferences"]
    end

    subgraph "Code Entity Space"
        Router["SKILL.md (Routing Logic)"]
        Brand["references/brand.md (User Overrides)"]
        CN_Temp["assets/templates/equity-report.html"]
        EN_Temp["assets/templates/equity-report-en.html"]
        Style["references/design.md (The 10 Invariants)"]
        BuildScript["scripts/build.py"]
    end

    Trigger --> Router
    Context --> Brand
    Brand -.-> Router
    Router -- "Language: CN" --> CN_Temp
    Router -- "Language: EN" --> EN_Temp
    CN_Temp -.-> Style
    EN_Temp -.-> Style
    CN_Temp --> BuildScript
    EN_Temp --> BuildScript
```
Sources: [CLAUDE.md:10-15](), [references/brand.example.md:27-31]()

### The Build & Verification Pipeline
This diagram tracks the flow of data from raw content to a verified PDF/PPTX deliverable.

```mermaid
graph LR
    subgraph "Input"
        Content["User Content"]
        Tmpl["assets/templates/*.html"]
        Tokens["references/tokens.json"]
    end

    subgraph "Processing (scripts/build.py)"
        Check["--check (Token Drift/CSS)"]
        Stabilize["stabilize.py (Layout Fix)"]
        Render["WeasyPrint (PDF)"]
        PPTXGen["slides.py (PPTX)"]
    end

    subgraph "Output"
        PDF["assets/demos/*.pdf"]
        PNG["assets/demos/*.png (150dpi)"]
        PPTX["assets/demos/*.pptx"]
    end

    Content --> Tmpl
    Tokens --> Check
    Tmpl --> Check
    Check --> Stabilize
    Stabilize --> Render
    Stabilize --> PPTXGen
    Render --> PDF
    Render --> PNG
```
Sources: [CLAUDE.md:26-32](), [CLAUDE.md:49-64]()

## Implementation Details: `scripts/`

The `scripts/` directory contains the engine that maintains repository integrity.

1.  **`build.py`**: The primary CLI. It handles rendering, sets PDF metadata (Author/Producer), and performs verification [CLAUDE.md:27-36]().
    *   `--check`: Scans for CSS invariants (e.g., no `rgba` on tags) and token drift against `tokens.json` [CLAUDE.md:28]().
    *   `--verify`: Audits templates, page counts, and font links [CLAUDE.md:29]().
2.  **`stabilize.py`**: A utility for solving layout overflows by iteratively adjusting gaps and font sizes to meet page-count contracts.
3.  **`package-skill.sh`**: Packages the repository into `dist/kami.zip` for Claude Desktop, notably excluding large font files to keep the size under 5MB [CLAUDE.md:18](), [CLAUDE.md:90]().

Sources: [CLAUDE.md:17-19](), [CLAUDE.md:26-36](), [CLAUDE.md:116-117]()

---

# Page: Design System

# Design System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHEATSHEET.md](CHEATSHEET.md)
- [index-en.html](index-en.html)
- [index.html](index.html)
- [references/design.md](references/design.md)
- [styles.css](styles.css)

</details>



The Kami design system is an aesthetic constraint system optimized for high-quality printed matter and professional documents. Unlike typical UI frameworks that prioritize interaction, Kami focuses on **editorial authority**, **legibility**, and **warmth**. It is built on a foundation of "Parchment and Ink," moving away from the clinical coldness of modern digital interfaces toward a literary, print-first experience.

### The Nine Iron Rules

The system is governed by nine invariants that ensure consistency across all document types.

1.  **Canvas**: Page background is Parchment `#f5f4ed`, never pure white [index.html:96-96]().
2.  **Accent**: Single accent color is Ink Blue `#1B365D`; no second chromatic hue [references/design.md:12-12]().
3.  **Neutrality**: All grays must be warm (yellow-brown undertone); no cool blue-grays [references/design.md:13-13]().
4.  **Bilingual Logic**: English uses Serif for all; Chinese uses Serif for headlines and Sans for body [index.html:99-99]().
5.  **Serif Weight**: Fixed at `500`. Bold (`700+`) is forbidden for Serif fonts [references/design.md:15-15]().
6.  **Line-Height**: Strictly tiered (1.1–1.55). Never exceed `1.6` [references/design.md:16-16]().
7.  **Solid Tags**: Tag backgrounds must use solid hex codes to avoid WeasyPrint rendering bugs [index.html:102-102]().
8.  **Shadow Model**: Only "Ring" or "Whisper" shadows; no hard drop shadows [references/design.md:19-19]().
9.  **No Italics**: The system prohibits `font-style: italic` entirely [references/design.md:20-20]().

### System Architecture: From Intent to Code

The following diagram illustrates how the abstract design manifesto is realized through CSS variables and component classes within the codebase.

**Design-to-Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Intent"
        A["'Warm Literature'"]
        B["'Editorial Restraint'"]
        C["'Print Authority'"]
    end

    subgraph "Code Entity Space (styles.css)"
        direction TB
        D[":root { --parchment; --brand; }"]
        E[".page { font-family: var(--serif); }"]
        F[".card / .btn-primary"]
    end

    A -->|"Sets --parchment"| D
    B -->|"Limits --brand to 5%"| D
    C -->|"Locks weight-500"| E
    D -->|"Provides colors to"| F
    E -->|"Layout constraints for"| F
```
Sources: [references/design.md:3-22](), [styles.css:18-42]()

---

### Core Sub-systems

The Design System is partitioned into four primary areas of concern:

#### 1. Color Palette & Design Tokens
Kami utilizes a restricted palette of "Ink Blue" and warm neutrals. The system defines specific solid hex values for elements like tags to prevent alpha-compositing artifacts during PDF generation (the "double-rectangle" bug).
*   **Primary Accent**: `--brand: #1B365D` [styles.css:25-25]().
*   **Base Surface**: `--parchment: #f5f4ed` [styles.css:19-19]().
*   **Text Hierarchy**: From `--near-black` (`#141413`) to `--stone` (`#6b6a64`) [styles.css:28-31]().

For details, see [Color Palette & Design Tokens](#2.1).

#### 2. Typography System
The typography is "Serif-led," prioritizing fonts like Charter and TsangerJinKai02. It uses a `pt` (point) based scale for print and a `px` scale for screen, maintaining a fixed weight-500 for headings to preserve the "literary" feel.
*   **Headlines**: Serif, 500 weight, 1.1–1.3 line-height [references/design.md:159-159]().
*   **Body**: 10pt (print) / 14px (screen), 1.5–1.55 line-height [styles.css:119-120]().

For details, see [Typography System](#2.2).

#### 3. Spacing, Radii & Shadow Model
The system operates on a **4pt base grid**. Spacing follows a semantic scale from `xs` (2-3pt) to `3xl` (80-120pt). Depth is achieved through "Ring Shadows" (thin borders) or "Whisper Shadows" rather than traditional heavy drop shadows.
*   **Radii**: Progressive scale from 4pt (tight) to 32pt (hero) [references/design.md:239-239]().
*   **Shadows**: Ring shadow via `--border` or whisper shadow for cards [CHEATSHEET.md:150-163]().

For details, see [Spacing, Radii & Shadow Model](#2.3).

#### 4. CSS Component Library
A standardized set of utility classes and components that implement the manifesto rules. These include cards, metrics, and tags that are reused across all templates (Resume, One-Pager, etc.).
*   **Components**: `.card`, `.btn-primary`, `.tag`, `.section-title`, `.metrics` [CHEATSHEET.md:150-205]().

For details, see [CSS Component Library](#2.4).

---

### Component Relationship Diagram

This diagram shows how specific CSS classes defined in `styles.css` relate to the structural elements of the Kami document archetypes.

**Component Entity Map**
```mermaid
graph LR
    subgraph "Structural Classes (styles.css)"
        PAGE[".page"]
        SEC[".section-head"]
        GRID[".demo-grid / .body-grid"]
    end

    subgraph "Content Classes (styles.css)"
        CARD[".card / .demo-card"]
        TAG[".tag"]
        METRIC[".metrics / .hero-tokens"]
    end

    PAGE --> SEC
    PAGE --> GRID
    GRID --> CARD
    CARD --> TAG
    CARD --> METRIC
    SEC -->|".section-title"| TEXT["Typography Tokens"]
```
Sources: [index.html:43-71](), [styles.css:136-245]()

### Related Pages
*   [Color Palette & Design Tokens](#2.1)
*   [Typography System](#2.2)
*   [Spacing, Radii & Shadow Model](#2.3)
*   [CSS Component Library](#2.4)

---

# Page: Color Palette & Design Tokens

# Color Palette & Design Tokens

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHEATSHEET.md](CHEATSHEET.md)
- [index-en.html](index-en.html)
- [index-ja.html](index-ja.html)
- [index-zh.html](index-zh.html)
- [index.html](index.html)
- [references/design.md](references/design.md)
- [references/tokens.json](references/tokens.json)

</details>



This section provides a deep dive into the Kami design system's color architecture. Kami's aesthetic is defined by a "warm parchment canvas" and "ink-blue accents," strictly avoiding cool grays and hard drop shadows to maintain a literature-like quality for print and digital documents [references/design.md:3-7]().

## Canonical Color Tokens

The system is built on a foundation of warm neutrals and a single chromatic accent. These are defined as CSS variables in the root scope and mirrored in a JSON source of truth for cross-tooling synchronization [styles.css:44-68](), [references/tokens.json:1-10]().

### 1. Brand & Accent
Kami uses a single chromatic color to maintain restraint.
*   **`--brand` (`#1B365D`)**: Ink Blue. Used for CTAs, accents, and section-title indicators. It must cover $\le 5\%$ of the document surface area [references/design.md:31-37]().
*   **`--brand-light` (`#2D5A8A`)**: A brighter variant used for links on dark surfaces [references/design.md:34-34]().

### 2. Surface & Canvas
The system explicitly bans pure white (`#ffffff`) to avoid the "dashboard" look [references/design.md:48-49]().
*   **`--parchment` (`#f5f4ed`)**: The primary page background [references/tokens.json:2-2]().
*   **`--ivory` (`#faf9f5`)**: Used for cards or lifted containers to provide subtle depth [references/tokens.json:3-3]().
*   **`--warm-sand` (`#e8e6dc`)**: Interactive surfaces like buttons [references/design.md:44-44]().
*   **`--deep-dark` (`#141413`)**: Dark-theme page background with a slight olive undertone [references/design.md:46-46]().

### 3. Warm Gray Scale (The Ink)
Every gray in Kami has a yellow-brown undertone. In RGB terms, $R \approx G > B$ [references/design.md:61-63]().
*   **`--near-black` (`#141413`)**: Primary text; a warm olive-black [references/tokens.json:5-5]().
*   **`--dark-warm` (`#3d3d3a`)**: Secondary text and table headers [references/tokens.json:6-6]().
*   **`--olive` (`#504e49`)**: Subtext, captions, and descriptions [references/tokens.json:8-8]().
*   **`--stone` (`#6b6a64`)**: Metadata and dates [references/tokens.json:9-9]().

### 4. Borders & Shadows
*   **`--border` (`#e8e6dc`)**: Primary section dividers and card borders [references/design.md:66-67]().
*   **`--border-soft` (`#e5e3d8`)**: Subtle row separators [references/design.md:68-68]().
*   **Ring/Whisper Shadow**: Depth is achieved through subtle rings rather than hard drop shadows [references/design.md:19-19]().

Sources: [references/design.md:1-70](), [references/tokens.json:1-11](), [CHEATSHEET.md:32-47]().

---

## Data Flow: Source of Truth

The `tokens.json` file serves as the machine-readable source of truth. The `build.py` script uses this to verify that the CSS definitions haven't drifted and to synchronize colors with the Python-based PPTX generator.

### Token Synchronization Logic
Title: Color Token Synchronization Flow
```mermaid
graph TD
    subgraph "SourceOfTruth"
        T["tokens.json"]
    end

    subgraph "StyleImplementation"
        CSS["styles.css (:root)"]
    end

    subgraph "GeneratorLogic"
        PY["scripts/build.py"]
        SL["slides.py (PPTX)"]
    end

    T -- "Verification Sync" --> PY
    PY -- "Scan for Drift" --> CSS
    T -- "Import Constants" --> SL
    CSS -- "Render PDF" --> WP["WeasyPrint"]
```
Sources: [references/tokens.json:1-11](), [index.html:34-39](), [CHEATSHEET.md:1-10]().

---

## WeasyPrint Compatibility & Solid Hex Conversion

A critical technical constraint in Kami is the **prohibition of RGBA for backgrounds**, specifically for tags and badges. WeasyPrint's rendering engine often produces a "double rectangle" artifact when alpha-compositing padding areas against glyph areas [references/design.md:71-74]().

To solve this, Kami uses a "Tint-Strip" lookup system. These are solid hex colors calculated by overlaying `--brand` (`#1B365D`) at various opacities over the `--parchment` (`#f5f4ed`) background.

### RGBA-to-Solid-Hex Lookup Table
| Desired Alpha | Solid Hex | Usage |
| :--- | :--- | :--- |
| 0.08 | `#EEF2F7` | Subtle highlight / Default Tag |
| 0.14 | `#E4ECF5` | Secondary tags |
| **0.18** | **`#E4ECF5`** | **Standard Tag Background** |
| 0.22 | `#D0DCE9` | Active state |
| 0.30 | `#D6E1EE` | High-contrast tag |

Sources: [references/design.md:75-84](), [CHEATSHEET.md:49-60]().

---

## Implementation in CSS Components

The color tokens are applied through a hierarchy of utility classes and component definitions.

### Component to Token Mapping
Title: Component-Token Association Map
```mermaid
graph LR
    subgraph "Tokens"
        B["--brand"]
        P["--parchment"]
        I["--ivory"]
        NB["--near-black"]
        BD["--border"]
    end

    subgraph "CSSClasses"
        BP[".btn-primary"]
        C[".card"]
        T[".tag"]
        ST[".section-title"]
        KT[".kami-table"]
    end

    B --> BP
    B --> ST
    P --> C
    I --> C
    NB --> KT
    BD --> KT
    
    subgraph "SolidTintLogic"
        HEX["#EEF2F7"]
    end
    HEX --> T
```
Sources: [CHEATSHEET.md:150-210](), [references/design.md:30-70]().

### Key Code Entities
*   **`--brand`**: Applied to `.section-title` via `border-left` to create the signature Kami indicator [CHEATSHEET.md:182-190]().
*   **`.tag`**: Hardcodes `#EEF2F7` instead of using `rgba` to bypass WeasyPrint rendering bugs [CHEATSHEET.md:168-177]().
*   **`.card`**: Combines `var(--ivory)` for the background and `var(--border-cream)` for the subtle edge [CHEATSHEET.md:153-156]().
*   **`@page`**: Uses `var(--parchment)` to ensure the background color bleeds to the edge of the printed A4 sheet [references/design.md:11-11]().

Sources: [CHEATSHEET.md:148-210](), [references/design.md:9-20]().

---

# Page: Typography System

# Typography System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHEATSHEET.md](CHEATSHEET.md)
- [assets/fonts/JetBrainsMono.woff2](assets/fonts/JetBrainsMono.woff2)
- [assets/fonts/TsangerJinKai02-W04.ttf](assets/fonts/TsangerJinKai02-W04.ttf)
- [assets/fonts/TsangerJinKai02-W05.ttf](assets/fonts/TsangerJinKai02-W05.ttf)
- [references/design.md](references/design.md)
- [styles.css](styles.css)

</details>



The Kami typography system is a strict aesthetic constraint model designed to bridge the gap between high-end print literature and digital document production. It moves away from standard UI-centric typography (which often favors loose line-heights and cool-gray tones) toward a "warm paper and ink" feel, utilizing a specific hierarchy of serif, sans-serif, and monospaced fonts.

## 1. Font Stacks and Choices

Kami utilizes specific typefaces to handle distinct semantic roles within a document. These are mapped to three primary CSS variables: `--serif`, `--sans`, and `--mono` [styles.css:39-41]().

### 1.1 The Primary Fonts
*   **TsangerJinKai02 (仓耳今楷)**: The authoritative serif for Chinese characters. It provides a "literary" feel and is the primary choice for CJK serif contexts [styles.css:10-15](), [references/design.md:99]().
*   **Newsreader / Charter / Georgia**: The primary English serif stack. Newsreader and Charter are favored for their high legibility in printed text [references/design.md:95](), [styles.css:39]().
*   **Inter**: While not explicitly defined as a separate variable, the system logic often maps `--sans` to the same stack as `--serif` to maintain a unified "one serif per page" rule [references/design.md:92](), [styles.css:40]().
*   **JetBrains Mono**: The monospaced choice for code blocks and technical metadata, providing a clear distinction for "system-level" information [styles.css:2-8](), [styles.css:41]().

### 1.2 Font Fallback Chain
To ensure consistent rendering across environments (web vs. PDF generation via WeasyPrint), Kami defines deep fallback chains [styles.css:39-41]():

| Stack | Primary | Secondary | System Fallbacks |
| :--- | :--- | :--- | :--- |
| **Serif (EN)** | Charter | Georgia | Palatino, serif [styles.css:39]() |
| **Serif (ZH)** | TsangerJinKai02 | Source Han Serif SC | Noto Serif CJK SC, Songti SC, serif [styles.css:45]() |
| **Serif (JA)** | YuMincho | Yu Mincho | Hiragino Mincho ProN, Noto Serif CJK JP [styles.css:50]() |
| **Mono** | JetBrains Mono | Fira Code | SF Mono, Consolas, Monaco, monospace [styles.css:41]() |

Sources: [styles.css:2-53](), [references/design.md:89-116](), [CHEATSHEET.md:81-116]()

## 2. Implementation Architecture

The typography system is implemented via CSS Custom Properties and specific `@font-face` declarations that allow the `build.py` script to generate consistent PDFs.

### Font Logic and Entity Mapping
The following diagram illustrates how abstract design roles map to specific CSS variables and font files.

**Diagram: Typography Role to Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Role_Auth["Authority / Titles"]
        Role_Body["Content / Readability"]
        Role_Meta["Labels / Metadata"]
        Role_Code["Technical Data"]
    end

    subgraph "CSS Entity Space (styles.css)"
        VAR_SERIF["--serif"]
        VAR_SANS["--sans"]
        VAR_MONO["--mono"]
    end

    subgraph "Asset Space (assets/fonts/)"
        F_TJK["TsangerJinKai02-W04.ttf"]
        F_TJK5["TsangerJinKai02-W05.ttf"]
        F_JBM["JetBrainsMono.woff2"]
    end

    Role_Auth --> VAR_SERIF
    Role_Body --> VAR_SERIF
    Role_Meta --> VAR_SANS
    Role_Code --> VAR_MONO

    VAR_SERIF --> F_TJK
    VAR_SERIF --> F_TJK5
    VAR_SANS --> VAR_SERIF
    VAR_MONO --> F_JBM
```
Sources: [styles.css:2-42](), [references/design.md:89-116](), [CHEATSHEET.md:81-116]()

## 3. The Weight-500 Serif Rule

A core "Iron Rule" of Kami is that **Serif weight is locked at 500; no bold is permitted** [references/design.md:15](), [CHEATSHEET.md:11](). 
*   **Prohibition of Bold**: Standard `font-weight: 700` is avoided to prevent "clunky" synthesized bolding in print engines like WeasyPrint [references/design.md:148-150]().
*   **W04 and W05 Assets**: The system uses specific font weights: 400 (W04) for body and 500 (W05) for headings [references/design.md:142-143]().
*   **Italic Ban**: No italics are allowed anywhere in the system; `font-style: italic` is forbidden [references/design.md:20]().

## 4. Line-Height Tiers

Kami rejects the loose line-heights (1.6+) common in modern web design, favoring tighter, print-inspired leading [references/design.md:164-166]().

| Tier | Value | Application |
| :--- | :--- | :--- |
| **Tight Headline** | 1.10 – 1.30 | Display, H1, H2 [references/design.md:159]() |
| **Dense Body** | 1.40 – 1.45 | Resume, One-Pager [references/design.md:160]() |
| **Reading Body** | 1.50 – 1.55 | Long-doc chapters, Letters [references/design.md:161]() |

Sources: [references/design.md:157-162](), [styles.css:120](), [CHEATSHEET.md:64-75]()

## 5. Print-to-Screen Mapping (pt vs. px)

Kami uses a dual-unit system. Documents intended for PDF generation via WeasyPrint use `pt` (points) to ensure physical accuracy on A4 paper, while the CSS for screen viewing uses `px` [references/design.md:120-138]().

**The Mapping Logic**
*   **Standard Scaling**: Screen (px) ≈ pt × 1.33 [references/design.md:137](), [CHEATSHEET.md:78]().
*   **Minimum Floor**: Web text must be ≥ 12px; PDF text must be ≥ 9pt [references/design.md:138]().

**Core Hierarchy (A4 Print Baseline)**
| Role | Size (pt) | Weight | Line-Height |
| :--- | :--- | :--- | :--- |
| **Display** | 36 | 500 | 1.10 [CHEATSHEET.md:66]() |
| **H1 Section** | 22 | 500 | 1.20 [CHEATSHEET.md:67]() |
| **Body** | 10 | 400 | 1.55 [CHEATSHEET.md:71]() |
| **Label** | 9 | 600 | 1.35 [CHEATSHEET.md:74]() |

Sources: [references/design.md:124-135](), [CHEATSHEET.md:64-75]()

## 6. Data Flow: From CSS to PDF

The typography system is processed by `build.py` which invokes WeasyPrint. The CSS file defines the visual rules, but the Python layer ensures the font assets are correctly linked and validated.

**Diagram: Typography Rendering Pipeline**
```mermaid
graph LR
    subgraph "Input Layer"
        HTML["Template HTML"]
        CSS["styles.css"]
        FONTS["Asset Fonts"]
    end

    subgraph "Processing (scripts/build.py)"
        SCAN["CSS Violation Scanner"]
        WP["WeasyPrint Engine"]
    end

    subgraph "Output"
        PDF["Final A4 PDF"]
    end

    CSS -- "defines --serif/--sans" --> SCAN
    SCAN -- "checks line-height/weight" --> WP
    HTML -- "content" --> WP
    FONTS -- "embedded via @font-face" --> WP
    WP --> PDF
```
Sources: [styles.css:2-15](), [references/design.md:89-116](), [CHEATSHEET.md:81-116]()

---

# Page: Spacing, Radii & Shadow Model

# Spacing, Radii & Shadow Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHEATSHEET.md](CHEATSHEET.md)
- [index-en.html](index-en.html)
- [index.html](index.html)
- [references/design.md](references/design.md)
- [styles.css](styles.css)

</details>



This section documents the spatial and depth logic of the Kami design system. Kami utilizes a strict **4pt base grid** to maintain alignment across print and digital surfaces, a **progressive radii hierarchy** to define container importance, and a restricted **shadow model** that bans traditional drop shadows in favor of Ring and Whisper variants for a cleaner, editorial aesthetic.

## 1. The 4pt Base Grid

Kami's layout is governed by a 4pt (4px on screen) base unit [CHEATSHEET.md:118-118](). All margins, paddings, and component heights must be multiples of this unit to ensure visual rhythm.

### Spacing Scale

| Tier | Value | Usage Context |
| :--- | :--- | :--- |
| **xs** | 2-3pt | Inline adjacent elements (e.g., icon next to text) [CHEATSHEET.md:123-123]() |
| **sm** | 4-5pt | Tag padding, dense resume layouts [CHEATSHEET.md:124-124]() |
| **md** | 8-10pt | Standard component interior padding [CHEATSHEET.md:125-125]() |
| **lg** | 16-20pt | Gaps between components or card padding [CHEATSHEET.md:126-126]() |
| **xl** | 24-32pt | Section title margins and header spacing [CHEATSHEET.md:127-127]() |
| **2xl** | 40-60pt | Gaps between major sections [CHEATSHEET.md:128-128]() |
| **3xl** | 80-120pt | Chapter breaks in Long Documents [CHEATSHEET.md:129-129]() |

**Sources:** [CHEATSHEET.md:118-130](), [references/design.md:182-190]()

### Page Margin Profiles (A4)

The system applies specific margin profiles based on the document's information density. Higher density documents (Resumes) use smaller margins to maximize content area, while formal documents (Letters) use generous whitespace [references/design.md:135-141]().

| Document Type | T · R · B · L | Source |
| :--- | :--- | :--- |
| **Resume** | 11 · 13 · 11 · 13 mm | [CHEATSHEET.md:137-137]() |
| **One-Pager** | 15 · 18 · 15 · 18 mm | [CHEATSHEET.md:138-138]() |
| **Long Doc** | 20 · 22 · 22 · 22 mm | [CHEATSHEET.md:139-139]() |
| **Letter** | 25 mm all sides | [CHEATSHEET.md:140-140]() |
| **Portfolio** | 12 · 15 · 12 · 15 mm | [CHEATSHEET.md:141-141]() |

**Sources:** [CHEATSHEET.md:132-142](), [references/design.md:135-141]()

---

## 2. Radii Hierarchy

Kami uses a progressive corner radius system to signal the "elevation" and "importance" of a container. Sharp corners are reserved for the page itself, while rounded corners define interactive or distinct elements [CHEATSHEET.md:144-146]().

### Radii Tiers

| Value | Name | Application |
| :--- | :--- | :--- |
| **2pt** | Micro | Tag borders [CHEATSHEET.md:173-173]() |
| **4pt** | Tight | Language switch buttons [styles.css:78-79]() |
| **8pt** | Standard | Default `.card` [CHEATSHEET.md:156-156]() |
| **16pt** | Featured | Featured cards and callouts |
| **32pt** | Hero | Large hero sections or main landing containers [CHEATSHEET.md:146-146]() |

### Implementation in CSS
The default `.card` uses `border-radius: 8pt` [CHEATSHEET.md:156-156](), while `.lang-switch` links use `4px` [styles.css:78-79](). Section titles use a `1.5pt` radius on their signature left bar [CHEATSHEET.md:188-188]().

**Sources:** [CHEATSHEET.md:144-146](), [styles.css:78-79](), [CHEATSHEET.md:188-188]()

---

## 3. Shadow & Depth Model

Kami explicitly **bans hard drop shadows** [index.html:103-103](). Depth is achieved through two specific techniques: **Ring Shadows** (for interactive states) and **Whisper Shadows** (for soft elevation).

### The Shadow Types

1.  **Ring Shadow**: Uses `box-shadow` with a 0-spread but a defined stroke-like appearance. It is primarily used for buttons and focus states to simulate depth without blur.
2.  **Whisper Shadow**: A high-blur, low-opacity shadow (`rgba(0,0,0,0.05)`) that provides a "lifted" effect on hover [CHEATSHEET.md:161-161]().

### Data Flow: Shadow to Code Entity
This diagram maps the natural language shadow concepts to the CSS implementations in the codebase.

Title: Shadow System Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Ring Shadow"]
        B["Whisper Shadow"]
    end

    subgraph "Code Entity Space (styles.css & CHEATSHEET.md)"
        C["border: 1px solid var(--border-soft)"]
        D[".card:hover"]
        E[".lang-switch a"]
        F[".btn-primary"]
    end

    A -->|Static Border| C
    A -->|Implementation| E
    A -->|Implementation| F
    B -->|Implementation| D
    D -->|Uses| H["box-shadow: 0 4pt 24pt rgba(0,0,0,0.05)"]
```
**Sources:** [styles.css:73-73](), [CHEATSHEET.md:161-161](), [references/design.md:19-19]()

---

## 4. Technical Implementation & Constraints

### Coordinate System Mapping
Because Kami targets both Screen (HTML) and Print (PDF), the spacing system must translate between `pt` and `px`.

Title: Spacing Unit Transformation
```mermaid
graph LR
    subgraph "Input Logic"
        Base["4pt Base Grid"]
    end

    subgraph "Output Contexts"
        PDF["PDF (WeasyPrint)"]
        Web["Web/Screen"]
        Slides["Slides (styles.css)"]
    end

    Base -->|Direct Mapping| PDF
    Base -->|pt * 1.33| Web
    Base -->|pt * 1.6| Slides

    PDF -->|"@page { margin: 14mm 16mm }"| Layout1["Print Layout"]
    Web -->|".page { padding: 88px 64px }"| Layout2["Web Layout"]
    Slides -->|"--slide-pad: 80px"| Layout3["PPTX/Slide Layout"]
```
**Sources:** [styles.css:37-37](), [styles.css:105-105](), [styles.css:139-139](), [CHEATSHEET.md:78-78]()

### Key CSS Definitions
*   **Slide Padding**: Defined as `--slide-pad: 80px` [styles.css:37-37]().
*   **Web Page Padding**: Set at `88px 64px 120px` [styles.css:139-139]().
*   **Print Margins**: Set via `@page` at `14mm 16mm` [styles.css:105-105]().

### The "No-Italic" Rule
To maintain editorial authority, `font-style: italic` is strictly prohibited [references/design.md:20-20](). Emphasis is instead achieved through the `--brand` color or layout rhythm [index.html:97-97]().

**Sources:** [styles.css:37-139](), [references/design.md:20-20](), [index.html:94-104]()

---

# Page: CSS Component Library

# CSS Component Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [index-en.html](index-en.html)
- [index-ja.html](index-ja.html)
- [index-zh.html](index-zh.html)
- [index.html](index.html)
- [styles.css](styles.css)

</details>



The Kami CSS Component Library provides a set of highly constrained, reusable classes designed for professional document layout. It emphasizes a "warm restraint" aesthetic, favoring serif-led hierarchies and specific geometric rules over standard UI patterns.

## 1. Core Component Logic

Kami components are built around the "Parchment and Ink" philosophy. Most components use the `--brand` color (#1B365D) sparingly to maintain focus without overwhelming the reader.

### Component Association Map
This diagram maps natural language document elements to their corresponding CSS classes and variable definitions.

Title: Component Entity Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Call to Action"]
        B["Data Point"]
        C["Chapter Header"]
        D["Categorization"]
        E["Visual Container"]
    end

    subgraph "CodeEntitySpace(styles.css)"
        A --> BTN[".btn-primary / .btn-secondary"]
        B --> METRIC[".metric / .metric-value"]
        C --> TITLE[".section-title"]
        D --> TAG[".tag / .tag-calm"]
        E --> CARD[".card / .card-featured"]
    end

    BTN --- VAR1["--brand"]
    METRIC --- VAR2["--serif"]
    TITLE --- VAR3["border-left: 2.5pt"]
    TAG --- VAR4["solid hex (no rgba)"]
```
Sources: [styles.css:18-42](), [index.html:108-113]()

---

## 2. Interactive & Metadata Components

### 2.1 Buttons
Kami defines three distinct button tiers. Unlike web UI, these are optimized for visual weight on a printed page.

| Class | Background | Text Color | Usage |
| :--- | :--- | :--- | :--- |
| `.btn-primary` | `--brand` (#1B365D) | `--ivory` | Primary CTA or major action |
| `.btn-secondary` | `--warm-sand` (#E8E6DC) | `--near-black` | Secondary actions |
| `.btn-ghost` | `transparent` | `--olive` | Tertiary actions or metadata links |

Sources: [styles.css:19-35](), [index.html:120-125]()

### 2.2 Tags and Labels
Tags must use **solid hex backgrounds**. A known anti-pattern is using `rgba()` for tag backgrounds, which causes a "double-rectangle" rendering bug in WeasyPrint [index.html:102-102]().

*   `.tag`: Default variant, using solid background colors mapped to the tint-strip system.
*   `.tag.calm`: Muted variant for secondary metadata.
*   `.tag.standard`: High-contrast variant for primary categories.
*   `.tag.brush`: Decorative variant used in portfolio contexts for technology stacks.

Sources: [index.html:102-103](), [styles.css:126-132]()

---

## 3. Layout & Content Components

### 3.1 Cards
Cards are the primary container for grouping related information.

*   `.card`: Uses `--ivory` background with a soft border.
*   `.card-featured`: Denotes importance, often used for highlighting key achievements or primary services.
*   `.demo-card`: Specific variant for showcasing visual outputs in the gallery [index.html:50-69]().

### 3.2 Typography Blocks
*   `.section-title`: Features the signature serif stack at a larger scale (`32px` on screen) with specific letter-spacing adjustments for English vs CJK [styles.css:228-237]().
*   `.quote`: A blockquote variant often utilizing a brand-colored vertical line and `--olive` text for attribution.
*   `.dash`: A horizontal divider used to separate content without breaking the page flow.

### 3.3 Metrics
Metrics are used extensively in Resumes and One-Pagers to highlight quantifiable results.

Title: Metric Component Structure
```mermaid
graph LR
    subgraph "Container:.metric"
        V[".metric-value"]
        L[".metric-label"]
    end
    V --- F1["font-family: var(--serif)"]
    V --- F2["color: var(--brand)"]
    V --- F3["font-variant-numeric: tabular-nums"]
    L --- F4["color: var(--olive)"]
    L --- F5["font-size: 13px"]
```
Sources: [styles.css:155-165](), [index.html:34-39]()

---

## 4. Special Sections and Anti-Patterns

### 4.1 Dark Mode (.sd-alt)
The `.sd-alt` class (or `.dark` utility) is used for "Showcase" sections where a dark background is desired. This is typically used in Portfolios to create a rhythmic break.

*   **Background**: Switches to `--deep-dark` (#141413) [styles.css:23]().
*   **Text**: Transitions to lighter warm neutrals to maintain contrast on dark surfaces.

### 4.2 Code Blocks
The `.code` class (and `<pre>` tags) uses a specialized environment:
*   **Background**: Often uses a slightly different neutral or parchment variant.
*   **Font**: `--mono` ("JetBrains Mono") [styles.css:41]().
*   **Syntax**: Uses specific spans like `<span class="c">` for comments [index.html:80-84]().

### 4.3 Anti-Pattern Classes
Kami includes explicit classes to visualize design violations during development:
*   `.anti`: Applied to containers violating the 4pt grid or color constraints.
*   `.no`: Red-tinted markers for prohibited elements (e.g., cool grays, synthetic bold).
*   `.yes`: Green-tinted markers for compliant implementations.

Sources: [index.html:95-104](), [styles.css:110-113]()

---

## 5. Implementation Details

### Data Flow: Tokens to Components
Components do not use hardcoded values. They reference CSS variables defined in the `:root` selector [styles.css:18-42]().

Title: CSS Token Pipeline
```mermaid
graph TD
    T["tokens.json"] -- "build.py sync" --> CSS_VAR[":root variables"]
    CSS_VAR -- "--brand" --> BTN[".btn-primary"]
    CSS_VAR -- "--parchment" --> BODY["body"]
    CSS_VAR -- "--serif" --> TITLE[".section-title"]
    
    subgraph "styles.css"
        CSS_VAR
        BTN
        BODY
        TITLE
    end
```
Sources: [styles.css:18-42](), [index.html:34-39]()

### Print Compatibility
Components include specific `@media print` logic to ensure background colors and borders render correctly in WeasyPrint:
*   `print-color-adjust: exact` is forced on `body` [styles.css:107]().
*   `break-inside: avoid` is applied to headers and cards to prevent orphaned text [styles.css:110]().
*   `background: #f5f4ed` is explicitly set for the `@page` size [styles.css:105]().

Sources: [styles.css:104-114]()

---

# Page: Document Templates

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

# Page: One-Pager & Letter Templates

# One-Pager & Letter Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/templates/letter-en.html](assets/templates/letter-en.html)
- [assets/templates/letter.html](assets/templates/letter.html)
- [assets/templates/one-pager-en.html](assets/templates/one-pager-en.html)
- [assets/templates/one-pager.html](assets/templates/one-pager.html)
- [references/diagrams.md](references/diagrams.md)
- [references/writing.md](references/writing.md)

</details>



This page documents the technical implementation and content standards for the **One-Pager** and **Letter/Memo** document archetypes in the Kami design system. These formats are optimized for high-density, single-page communication where clarity and professional "editorial" aesthetics are paramount.

## 1. One-Pager Archetype

The One-Pager is a high-stakes proposal or executive summary designed to be consumed in under 30 seconds [references/writing.md:60-60](). It adheres to a strict 1-page A4 constraint and utilizes a structure focused on headlines and data density.

### 1.1 Layout Structure & Metrics
The One-Pager features a distinct header with a brand-colored left border and a horizontal metrics baseline [assets/templates/one-pager.html:77-127]().

| Component | Constraint / Rule |
| :--- | :--- |
| **Page Limit** | Exactly 1 page A4 [assets/templates/one-pager.html:6-6]() |
| **Word Count** | English: 200-350 words; Chinese: 400-600 characters [references/writing.md:70-70]() |
| **Metrics** | 3–4 cards; numbers first; horizontal baseline [references/writing.md:64-64]() [assets/templates/one-pager.html:121-127]() |
| **Headlines** | Must work as a standalone outline [references/writing.md:71-71]() |

### 1.2 Technical Implementation (CN vs EN)
The templates utilize CSS variables for the parchment palette and specific font stacks for bilingual support. The English variant defaults to `Charter` or `Georgia` [assets/templates/one-pager-en.html:40-41](), while the Chinese variant uses `TsangerJinKai02` [assets/templates/one-pager.html:54-54]().

**Data Flow & Rendering Logic:**
Title: One-Pager Rendering Pipeline
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UserIntent: 'Write a proposal'"] --> B["AIAgentSelection"]
    end

    subgraph "CodeEntitySpace"
        B -- "Chinese" --> C["assets/templates/one-pager.html"]
        B -- "English" --> D["assets/templates/one-pager-en.html"]
        
        C --> E["CSS_Variables: --parchment, --brand"]
        D --> E
        
        E --> F["WeasyPrint_Engine"]
        F --> G["out.pdf (1-page A4)"]
    end
```
Sources: [assets/templates/one-pager.html:5-5](), [assets/templates/one-pager.html:35-56](), [assets/templates/one-pager-en.html:20-43]()

### 1.3 Key CSS Components
- **`.header`**: Uses `border-left: 2.5pt solid var(--brand)` and `display: flex` to align the title block and meta information [assets/templates/one-pager.html:77-86]().
- **`.metrics`**: Implements `align-items: baseline` to ensure numerical values (20pt/22pt) and labels (9pt) sit on a shared line [assets/templates/one-pager.html:121-151](), [assets/templates/one-pager-en.html:103-133]().
- **`.callout`**: A transparent note block with a brand-colored left bar (`border-left: 1.8pt solid var(--brand)`), avoiding the "boxed-in" container look [assets/templates/one-pager.html:254-263]().
- **`.timeline`**: A horizontal step system (`.tl-step`) for visualizing roadmap or history [assets/templates/one-pager.html:210-237]().

---

## 2. Letter & Memo Archetype

The Letter template is a minimalist, serif-heavy format intended for formal correspondence such as resignation letters, recommendations, or formal memos [references/writing.md:110-114]().

### 2.1 Design Philosophy
The Letter archetype prioritizes "editorial" breathing room. It uses a larger base font size (11.5pt) and generous margins (25mm) compared to the dense One-Pager [assets/templates/letter.html:36-37, 64-65]().

**Entity Relationship:**
Title: Letter & Memo Class Structure
```mermaid
classDiagram
    class LetterBody {
        +String salutation
        +List body_paragraphs
        +String closing
        +String signature
    }
    class LetterHead {
        +String sender_name
        +String sender_address
        +String date
    }
    class MemoVariant {
        +font_family: var(--sans)
        +text_indent: 0
    }
    LetterBody --|> MemoVariant : "Applies body.memo class"
```
Sources: [assets/templates/letter.html:202-207](), [assets/templates/letter-en.html:183-188]()

### 2.2 Content Blocks
1.  **Letterhead**: Right-aligned sender information [assets/templates/letter.html:70-87]().
2.  **Subject Block**: Marked with a `Re` or `关于` label and a brand-colored accent [assets/templates/letter-en.html:102-123]().
3.  **Body Content**: 3–5 paragraphs [references/writing.md:98-98](). The Chinese variant uses `text-indent: 2em` [assets/templates/letter.html:154-154](), while the English variant defaults to no indent unless the `.indent` class is used [assets/templates/letter-en.html:136-137]().
4.  **Closing & Signature**: Includes a 30pt gap for a physical or digital signature [assets/templates/letter.html:165-182]().

### 2.3 The Memo Variant
By applying the `body.memo` class, the template shifts from a serif-led letter to a sans-serif internal memo.
- **Font**: Switches to `--sans` [assets/templates/letter.html:202-203]().
- **Indentation**: All `text-indent` is removed for a modern, flat look [assets/templates/letter-en.html:188-188]().

---

## 3. Writing Standards

Both templates follow the Kami "Content Strategy" to ensure professional quality.

### 3.1 Structure for One-Pagers
The content must follow this specific flow [references/writing.md:62-67]():
1.  **Headline**: Serif display + one-line subtitle.
2.  **Metrics**: 3-4 cards, numbers first.
3.  **Core Argument**: 1-2 paragraphs of lead text.
4.  **Key Evidence**: 3-5 short bullets using the `ul.dash` class [assets/templates/one-pager.html:191-208]().

### 3.2 High-light Rhythm
Emphasis must be used sparingly to guide the eye without creating visual noise.
- **Rule**: Data must fill 30%+ of the body in One-Pagers [references/writing.md:72-72]().
- **Style**: Highlight key data or conclusions with `<span class="hl">` [references/writing.md:88-88]().
- **Restriction**: If brand color is unknown, keep it Kami ink-blue (`#1B365D`) rather than inventing a new color [references/writing.md:51-51]().

### 3.3 Diagram Integration
While One-Pagers are text-dense, diagrams can be embedded using the `<figure>` pattern.
- **Selection**: Use **Architecture** for system components or **Flowchart** for decision branches [references/diagrams.md:13-14]().
- **Focal Rule**: Only 1-2 elements per diagram should use the brand color (`#1B365D`) to maintain the focal signal [references/diagrams.md:49-49]().

Sources: [references/writing.md:1-163](), [assets/templates/one-pager.html:1-270](), [assets/templates/letter.html:1-240](), [references/diagrams.md:1-112]()

---

# Page: Resume & Portfolio Templates

# Resume & Portfolio Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/templates/portfolio-en.html](assets/templates/portfolio-en.html)
- [assets/templates/portfolio.html](assets/templates/portfolio.html)
- [assets/templates/resume-en.html](assets/templates/resume-en.html)
- [assets/templates/resume.html](assets/templates/resume.html)
- [references/resume-writing.md](references/resume-writing.md)
- [scripts/build.py](scripts/build.py)

</details>



This section covers the two most structured document types in the Kami ecosystem: the **Resume** and the **Portfolio**. Both templates enforce strict page-count contracts and specific content hierarchies designed to prioritize quantifiable impact and visual clarity over descriptive prose.

## 1. Resume Template

The Resume is the most constrained document type in Kami. It is designed to produce a professional, data-driven two-page A4 document [scripts/build.py:37-43]().

### 1.1 Layout Structure & Metrics Header
The layout utilizes a distinctive metrics header to provide an immediate quantitative summary of a career [assets/templates/resume.html:119-120]().

*   **Header**: Contains name, alias, contact info, and role. It uses a `2.5pt` brand-colored left border to anchor the identity [assets/templates/resume-en.html:63-71]().
*   **Metrics 4-Card System**:
    *   Uses `.metrics` container with `display: flex` and `gap: 6mm` [assets/templates/resume.html:120]().
    *   **Horizontal Layout**: Default for 2-3 short metrics [references/resume-writing.md:41]().
    *   **Vertical Layout**: Triggered via `.metrics--stack` for longer labels or 3+ metrics [assets/templates/resume.html:148-154](), [references/resume-writing.md:43-46]().
*   **Timeline**: A horizontal summary using `.tl-step` to show career judgment shifts rather than just chronology [assets/templates/resume.html:193-212](), [references/resume-writing.md:82]().

### 1.2 The Role/Action/Result Triad
Every project listed in the resume must follow a strict three-part narrative structure implemented via `display: table` rows for precise alignment [assets/templates/resume.html:235-247]().

| Component | Code Entity | Writing Requirement |
| :--- | :--- | :--- |
| **Role** | `.proj-role` | Specific title or function within the project [assets/templates/resume.html:230-234](). |
| **Action** | `.proj-label` | Decisions and techniques applied (max 80 chars CN / 55 words EN) [references/resume-writing.md:16-24](). |
| **Result** | `.proj-text .hl` | Quantified outcomes highlighted with `--brand` color [assets/templates/resume-en.html:226](), [references/resume-writing.md:31]().

### 1.3 Technical Implementation & Density
The resume uses `break-before: page` on the `.page-break` class to force the transition to the second page [assets/templates/resume-en.html:229](). For high-density content, the `resume--dense` class on `<body>` adjusts font sizes and margins to fit up to 5 projects on the first page [references/resume-writing.md:128-132]().

**Resume Entity Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Career Metrics"]
        B["Project Experience"]
        C["Technical Skills"]
    end

    subgraph "Code Entity Space (resume.html)"
        A --> D[".metrics > .metric"]
        D --> D1[".metric-value"]
        D --> D2[".metric-label"]
        
        B --> E[".project"]
        E --> E1[".proj-head"]
        E --> E2[".proj-lines > .proj-row"]
        
        C --> F[".skill-row"]
        F --> F1[".skill-label"]
        F --> F2[".skill-tags > .tag"]
    end
```
**Sources:** [assets/templates/resume.html:119-247](), [assets/templates/resume-en.html:63-229](), [references/resume-writing.md:9-132]()

---

## 2. Portfolio Template

The Portfolio template is designed for visual storytelling across 6±2 pages [assets/templates/portfolio.html:1-7](). It shifts focus from text-heavy descriptions to "Hero Images" and quantifiable project outcomes.

### 2.1 Page Architecture
The portfolio follows a specific sequence of sections:
1.  **Cover**: Large typography (`64pt` in EN, `58pt` in CN) for the name and a high-level tagline [assets/templates/portfolio-en.html:85-98](), [assets/templates/portfolio.html:103-117]().
2.  **About**: A half-page introduction with a `34pt` title and a two-column body [assets/templates/portfolio-en.html:133-156]().
3.  **Project Pages**: 1-2 pages per project featuring a large hero image [assets/templates/portfolio.html:184-187]().
4.  **Contact**: Closing page with final call-to-action [assets/templates/portfolio.html:314-319]().

### 2.2 Visual Components
*   **Hero Image (`.project-hero`)**: A 110mm tall container for project visuals, using `object-fit: cover` to ensure high-quality display [assets/templates/portfolio.html:257-274]().
*   **Project Tags**: Technology stacks are represented as `.tag` components using Monospace fonts (in English) or Serif (in Chinese) [assets/templates/portfolio-en.html:231-241](), [assets/templates/portfolio.html:247-254]().
*   **Results Metrics**: A dedicated `.project-results` row at the bottom of project pages to anchor visuals in data [assets/templates/portfolio-en.html:281-291]().

**Portfolio Content Flow**

```mermaid
graph LR
    subgraph "Project Page Layout"
        direction TB
        H[".project-header"]
        T[".project-tags"]
        I[".project-hero (Visuals)"]
        B[".project-body (3-Column Text)"]
        R[".project-results (Metrics)"]
        
        H --> T --> I --> B --> R
    end
```
**Sources:** [assets/templates/portfolio.html:82-319](), [assets/templates/portfolio-en.html:63-291](), [scripts/build.py:36-42]()

---

## 3. Style & Enforcement Rules

### 3.1 Page Margin Profiles
Kami uses specific `@page` margin profiles to optimize for print and PDF viewing.

| Template | Margin (Top/Right/Bottom/Left) | Background |
| :--- | :--- | :--- |
| **Resume (CN)** | `9mm 13mm 9mm 13mm` [assets/templates/resume.html:31]() | `#f5f4ed` |
| **Resume (EN)** | `11mm 13mm 11mm 13mm` [assets/templates/resume-en.html:16]() | `#f5f4ed` |
| **Portfolio** | `12mm 15mm 12mm 15mm` [assets/templates/portfolio.html:37]() | `#f5f4ed` |

### 3.2 Highlight Rhythm
Both templates enforce the "Highlight Rhythm" rule:
*   **Constraint**: Maximum two `.hl` spans across all three rows of one project [references/resume-writing.md:67]().
*   **Target**: Only quantifiable numbers or distinctive nouns are wrapped in `.hl` [references/resume-writing.md:68-69]().
*   **Visual Rule**: Highlights use `color: var(--brand)` but avoid bolding adjectives like "significantly" [assets/templates/resume.html:190](), [references/resume-writing.md:72]().

### 3.3 Page Count Enforcement
*   **Resume**: Hard limit of 2 pages enforced by `build.py` [scripts/build.py:37-43]().
*   **Portfolio**: Target of 6±2 pages. Each project is strictly 1-2 pages [assets/templates/portfolio.html:6]().

**Sources:** [assets/templates/resume.html:29-33](), [assets/templates/portfolio.html:35-39](), [references/resume-writing.md:62-78](), [scripts/build.py:31-50]()

---

# Page: Long Document (White Paper) Template

# Long Document (White Paper) Template

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/templates/long-doc-en.html](assets/templates/long-doc-en.html)
- [assets/templates/long-doc.html](assets/templates/long-doc.html)
- [references/diagrams.md](references/diagrams.md)
- [references/writing.md](references/writing.md)

</details>



The Long Document (White Paper) template is designed for multi-page A4 reports, technical white papers, and annual summaries that exceed the capacity of a One-Pager. It enforces a structured flow of 7±2 pages, moving from high-level executive summaries to detailed technical body chapters and appendices.

## 1. Document Structure & Flow

The template follows a strict editorial sequence to ensure professional delivery and readability. It is implemented in `assets/templates/long-doc.html` (CN) and `assets/templates/long-doc-en.html` (EN).

| Sequence | Section | Technical Implementation | Purpose |
| :--- | :--- | :--- | :--- |
| 1 | **Cover** | `.cover` class with `break-after: page` | Title, subtitle, author, and date. |
| 2 | **TOC** | `.toc` class with `break-after: page` | Navigation via `.toc-item` flex rows. |
| 3 | **Executive Summary** | `.lead` or `.takeaway` components | 1-page summary with 3-5 key takeaways. |
| 4 | **Body Chapters** | `h1` (Chapter) + `h2`/`h3` (Sections) | Independent essays per chapter. |
| 5 | **Appendix** | `.appendix` or `.reference` sections | Supporting data and citations. |

### Logic Flow Diagram
The following diagram illustrates how content is routed through the Long Document structure, mapping natural language concepts to specific CSS classes and HTML structures.

"Long Document Data Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        [Title/Meta] --> COVER["Cover Page"]
        [Outline] --> TOC["Table of Contents"]
        [Core_Insights] --> EXEC["Executive Summary"]
        [Detailed_Content] --> BODY["Body Chapters"]
    end

    subgraph "Code Entity Space (long-doc.html)"
        COVER --> C_CSS[".cover"]
        TOC --> T_CSS[".toc-item"]
        EXEC --> E_CSS[".lead"]
        BODY --> B_CSS["h1, h2, .chapter-num"]
    end

    C_CSS --> WP["WeasyPrint PDF Engine"]
    T_CSS --> WP
    E_CSS --> WP
    B_CSS --> WP
```
Sources: [assets/templates/long-doc.html:97-104](), [assets/templates/long-doc.html:141-141](), [references/writing.md:78-83]()

---

## 2. Content & Writing Standards

The Long Document format shifts from the "30-second scan" of a One-Pager to a "deep read" model, requiring specific structural elements to manage reader fatigue.

### Thesis Paragraphs
Every chapter must open with a "claim paragraph" (立论段). This consists of 2-3 sentences that summarize the primary argument of the chapter before diving into evidence [references/writing.md:86-86]().

### Highlight Rhythm (`<span class='hl'>`)
To maintain the "Parchment & Ink-Blue" aesthetic without overwhelming the reader:
*   **Limit**: Highlights should be used for key data or conclusions only [references/writing.md:88-88]().
*   **Target**: Use `<span class="hl">` to draw attention to numbers or distinctive phrases [references/writing.md:88-88]().
*   **Weight**: Boldness is achieved via `font-weight: 500` rather than the standard 700 to avoid visual "clumping" [assets/templates/long-doc.html:25-32]().

### Number Formatting
Precision and consistency are required for all technical data. The template enforces `font-variant-numeric: tabular-nums` in metadata and TOC areas to ensure alignment [assets/templates/long-doc.html:171-171](), [assets/templates/long-doc-en.html:119-119]().

Sources: [references/writing.md:85-90](), [assets/templates/long-doc.html:229-230]()

---

## 3. Visual Components & Layout Protection

Long documents require robust CSS to handle page breaks and visual variety across multiple pages.

### Page Break Protection
To prevent orphans and widows in technical sections, the following classes utilize `break-inside: avoid`:
*   **Quotes**: `.quote` and `blockquote` [assets/templates/long-doc.html:248-248]().
*   **Code Blocks**: `pre` containers [assets/templates/long-doc.html:279-279]().
*   **Tables**: Standard `table` and `.kami-table` elements [assets/templates/long-doc.html:291-291]().
*   **Headings**: `h1`, `h2`, and `h3` use `break-after: avoid` to stay attached to their following paragraphs [assets/templates/long-doc.html:184-184](), [assets/templates/long-doc.html:193-193]().

### Figure Embedding
Diagrams are embedded using the `<figure>` and `<figcaption>` pattern. Kami utilizes inline SVGs rather than external images to maintain the 4-divisible coordinate grid and color token consistency [references/diagrams.md:5-5]().

"Figure Embedding Structure"
```mermaid
graph LR
    subgraph "Natural Language Space"
        CAP["Editorial Caption"]
        IMG["Visual Evidence"]
    end

    subgraph "Code Entity Space"
        FIG["&lt;figure&gt;"]
        SVG["&lt;svg&gt;"]
        FCP["&lt;figcaption&gt;"]
    end

    IMG --> SVG
    CAP --> FCP
    SVG --> FIG
    FCP --> FIG
```
Sources: [references/diagrams.md:63-70](), [assets/templates/long-doc.html:314-325]()

---

## 4. Technical Implementation (CSS Tokens)

The template uses a fixed palette to ensure WeasyPrint compatibility. The color system is defined in the `:root` of the template files.

| Token | Hex Value | Role |
| :--- | :--- | :--- |
| `--parchment` | `#f5f4ed` | Document Background [assets/templates/long-doc.html:64-64]() |
| `--brand` | `#1B365D` | Headings, Highlights, Borders [assets/templates/long-doc.html:70-70]() |
| `--near-black`| `#141413` | Body Text [assets/templates/long-doc.html:66-66]() |
| `--olive` | `#504e49` | Secondary Text / Quotes [assets/templates/long-doc.html:68-68]() |
| `--ivory` | `#faf9f5` | Code/Table Backgrounds [assets/templates/long-doc.html:65-65]() |

### Typography Stack
The document uses a serif-first approach for the editorial feel, with specific font-face declarations for weights.
*   **CN Serif**: `TsangerJinKai02` (Kai) is used for both body and headings [assets/templates/long-doc.html:74-74]().
*   **EN Serif**: `Charter`, `Georgia`, and `Palatino` are the preferred stack [assets/templates/long-doc-en.html:58-59]().
*   **Mono**: `JetBrains Mono` is the primary mono font, with a CJK fallback chain to prevent missing glyphs in Chinese code comments [assets/templates/long-doc.html:262-265]().

Sources: [assets/templates/long-doc.html:17-32](), [assets/templates/long-doc.html:63-76](), [assets/templates/long-doc-en.html:46-63]()

---

# Page: Slides Templates (HTML Deck & PPTX)

# Slides Templates (HTML Deck & PPTX)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [assets/templates/slides-en.py](assets/templates/slides-en.py)
- [assets/templates/slides.py](assets/templates/slides.py)
- [references/production.md](references/production.md)

</details>



The Kami slides system provides a unified design language across two distinct technical implementations: a high-fidelity **HTML/CSS slide deck** optimized for PDF export via WeasyPrint, and a **Python-based PPTX generator** for editable presentations. Both formats adhere to the "Parchment & Ink Blue" aesthetic, utilizing fixed 1920×1080 (16:9) proportions and a constrained set of 8 standard layouts.

## 1. HTML Slide Deck (Web-to-PDF)

The HTML slide deck is designed as a sequence of full-page containers. It leverages CSS Paged Media to ensure each slide is rendered as a discrete page in a landscape A4 PDF [assets/demos/demo-agent-slides.html:56-60]().

### Layout & Scaling Rules
Unlike fluid web documents, Kami slides use a fixed-geometry approach to maintain visual rhythm [references/design.md:204-217]():
*   **Dimensions**: 297mm × 210mm (A4 Landscape) [assets/demos/demo-agent-slides.html:86-87]().
*   **Scaling Factor**: Macro scales (font-size, padding) are multiplied by ~1.6x compared to print templates, while micro scales (letter-spacing, borders) are reduced by ~0.6x to prevent "visual fragmentation" on screens [references/design.md:214-217]().
*   **Padding**: A baseline `padding-top` of 72-80px is used, which is tighter than the 96-120px used in A4 vertical documents [references/design.md:213]().

### Key CSS Classes
The framework provides specific classes for slide construction [assets/demos/demo-agent-slides.html:85-273]():

| Class | Purpose | Implementation Details |
| :--- | :--- | :--- |
| `.slide` | Root container | `display: flex; flex-direction: column; break-after: page;` |
| `.cover` | Title slide | `display: grid; grid-template-columns: 1fr 1fr;` |
| `.body-grid` | Content layout | 2-column grid with 28pt gap for text/diagram splits. |
| `.metrics` | Data showcase | Flex row with `border-top: 0.3pt dotted`. |
| `.code-card` | Syntax display | Uses `--mono` font stack and `--ivory` background. |
| `.eyebrow` | Meta-label | 9pt Mono, 2.5pt letter-spacing, uppercase. |

**Sources:** [references/design.md:204-217](), [assets/demos/demo-agent-slides.html:56-125](), [assets/demos/demo-agent-slides.html:174-273]()

---

## 2. Python PPTX Generator

The `slides.py` (Chinese/Japanese) and `slides-en.py` (English) scripts provide a programmatic way to generate `.pptx` files using the `python-pptx` library. They replicate the design system tokens in the Office Open XML environment.

### Data Flow: Script to Presentation
The following diagram illustrates how the Python helpers map design tokens to PPTX entities.

**Presentation Generation Pipeline**
```mermaid
graph TD
    subgraph "Logic Layer (slides.py / slides-en.py)"
        INIT["Presentation()"]
        BLANK["blank_slide()"]
        HELP["Helper Functions"]
    end

    subgraph "Entity Mapping"
        HELP -->|"add_text()"| TXT["pptx.shapes.add_textbox"]
        HELP -->|"add_line()"| LINE["pptx.shapes.add_connector"]
        HELP -->|"add_card()"| CARD["pptx.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE)"]
    end

    subgraph "Design Tokens"
        PARCH["PARCHMENT (RGBColor)"] --> BLANK
        BRAND["BRAND (RGBColor)"] --> LINE
        SERIF["SERIF (Font Name)"] --> TXT
    end

    TXT & LINE & CARD --> OUT[".pptx File"]
```
**Sources:** [assets/templates/slides.py:15-104](), [assets/templates/slides-en.py:15-99]()

### The python-pptx API Wrapper
The generator abstracts complex `python-pptx` operations into four primary primitives [assets/templates/slides.py:51-104]():

1.  **`blank_slide(prs, bg_color)`**: Initializes a slide using `slide_layouts[6]` (Blank) and injects a full-width rectangle to simulate the `PARCHMENT` background [assets/templates/slides.py:56-65]().
2.  **`add_text(slide, text, ...)`**: Handles font assignment, size in `Pt`, and vertical anchoring (`MSO_ANCHOR.TOP/MIDDLE`) [assets/templates/slides.py:68-88]().
3.  **`add_line(slide, ...)`**: Draws a horizontal `BRAND` colored connector with a specified `weight_pt` [assets/templates/slides.py:91-96]().
4.  **`add_card(slide, ...)`**: Creates a `ROUNDED_RECTANGLE` with `IVORY` fill and a thin `BORDER`, disabling the default Office shadow [assets/templates/slides.py:99-109]().

---

## 3. Standard Slide Layouts

Kami defines 8 canonical layouts implemented as functions in both `slides.py` and `slides-en.py`.

| Function | Description | Key Elements |
| :--- | :--- | :--- |
| `cover_slide` | Presentation entry | 44pt/48pt Serif title, brand short-line, 13pt meta [assets/templates/slides.py:116-136](). |
| `toc_slide` | Table of Contents | Numbered list (01, 02...) using `BRAND` color for indices [assets/templates/slides.py:139-156](). |
| `chapter_slide` | Section divider | High-contrast `BRAND` background with `WHITE` text [assets/templates/slides.py:159-169](). |
| `content_slide` | Standard body | Eyebrow label, 32pt/34pt Serif title, 18pt Sans body [assets/templates/slides.py:172-193](). |
| `metrics_slide` | Data dashboard | Dynamic centering logic for N cards based on `SLIDE_W` [assets/templates/slides.py:196-229](). |
| `quote_slide` | Emphasis | Large 30pt/32pt Serif text with smart quote marks [assets/templates/slides-en.py:202-216](). |
| `comparison_slide`| Pro/Con or A/B | Two `add_card` containers side-by-side [assets/templates/slides-en.py:219-242](). |
| `ending_slide` | Conclusion | Centered "Thank You" with contact info [assets/templates/slides-en.py:245-257](). |

### Metrics Scaling Logic
The `metrics_slide` function calculates card positioning dynamically to ensure visual balance regardless of the number of metrics [assets/templates/slides.py:209-213]():
1.  **Card Width**: Fixed at 2.8 Inches (`card_w`).
2.  **Gap**: Fixed at 0.3 Inches (`gap`).
3.  **Total Width**: `card_w * n + gap * (n - 1)`.
4.  **Start Position**: `(SLIDE_W - total_w) / 2`.

**Layout Entity Association**
```mermaid
classDiagram
    class PresentationScript {
        +cover_slide()
        +toc_slide()
        +chapter_slide()
        +content_slide()
        +metrics_slide()
    }
    class PPTX_Entities {
        +RECTANGLE (Background)
        +TEXTBOX (Titles/Body)
        +CONNECTOR (Separators)
        +ROUNDED_RECTANGLE (Cards)
    }
    PresentationScript --> PPTX_Entities : uses helpers to create
```
**Sources:** [assets/templates/slides.py:196-229](), [assets/templates/slides-en.py:42-43]()

---

## 4. Implementation Details

### Font Fallback System
Because PPTX files are often viewed on machines without Kami's custom fonts, the scripts define a fallback chain [assets/templates/slides.py:38-45]():
*   **English**: `Charter` -> `Georgia` -> `Palatino` [assets/templates/slides-en.py:39-40]().
*   **Chinese**: `Source Han Serif SC` [assets/templates/slides.py:41]().
*   **Japanese**: `YuMincho` [assets/templates/slides.py:42]().

### Color Tokens (RGB Mapping)
The scripts translate CSS variables into `RGBColor` objects for `python-pptx` [assets/templates/slides.py:26-36]():
*   `PARCHMENT`: `0xf5, 0xf4, 0xed`
*   `BRAND`: `0x1B, 0x36, 0x5D`
*   `NEAR_BLACK`: `0x14, 0x14, 0x13`
*   `IVORY`: `0xfa, 0xf9, 0xf5`

**Sources:** [assets/templates/slides.py:25-45](), [assets/templates/slides-en.py:25-40](), [references/production.md:174-185]()

---

# Page: Equity Report & Changelog Templates

# Equity Report & Changelog Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [assets/demos/equity-report-en.png](assets/demos/equity-report-en.png)
- [assets/templates/changelog-en.html](assets/templates/changelog-en.html)
- [assets/templates/changelog.html](assets/templates/changelog.html)
- [assets/templates/equity-report-en.html](assets/templates/equity-report-en.html)
- [assets/templates/equity-report.html](assets/templates/equity-report.html)

</details>



This section covers two specialized document archetypes in the Kami system: the **Equity Report** and the **Changelog**. While sharing the core Parchment design system, these templates introduce specific data-dense components like financial grids, risk matrices, and version-tracking layouts.

## 1. Equity Report Template

The Equity Report is a 2–3 page document designed for financial analysis, valuation, and investment memos. It prioritizes data density and numerical clarity through specialized CSS classes for financial tables and ticker headers.

### 1.1 Header & Metric Components
The header utilizes a `.report-header` container [assets/templates/equity-report.html:85-93]() which implements a left-border brand accent. It splits content into a `.ticker-block` (identity) and a `.price-block` (real-time data) [assets/templates/equity-report.html:94-118]().

Key sub-components include:
- **Ticker Header**: Uses `.ticker-name` (24pt-26pt serif) and `.ticker-eyebrow` (9pt brand-colored uppercase text) [assets/templates/equity-report-en.html:82-99]().
- **Metrics Grid**: A horizontal flex container (`.metrics`) that displays key ratios (e.g., P/E, Market Cap). It uses `font-variant-numeric: tabular-nums` to ensure decimal alignment [assets/templates/equity-report.html:142-169]().

### 1.2 Financial Tables (`.kami-table.financial`)
The financial table component is designed for multi-year projections. It extends the base `.kami-table` with specific alignment rules.

| Class | Function |
| :--- | :--- |
| `.kami-table.financial` | Right-aligns all columns except the first for numerical scanning [assets/templates/equity-report.html:234-237](). |
| `.kami-table.compact` | Reduces padding and font size to 8pt for dense balance sheets [assets/templates/equity-report.html:232-233](). |
| `.total` | Applies a top border and bold weight to signify row summation [assets/templates/equity-report.html:241-244](). |

### 1.3 Risk Matrix & Analyst Box
Unique to this format are the qualitative analysis components:
- **`.risk-grid`**: (Defined in extended styles) Typically used to categorize risks by impact and probability.
- **`.callout`**: An ivory-backed box with a brand-colored left border used for investment theses or "Bottom Line" summaries [assets/templates/equity-report.html:246-254]().

**Sources:** `assets/templates/equity-report.html`, `assets/templates/equity-report-en.html`

---

## 2. Changelog Template

The Changelog follows the **tw93/Mole** release note format. It is optimized for 1–2 pages and uses a centered hierarchy for version announcements.

### 2.1 Structural Hierarchy
The document is divided into four primary sections:
1.  **Version Header**: Centered logo, version number, and a one-line tagline [assets/templates/changelog.html:76-109]().
2.  **Change Lists**: Organized by `### Breaking Changes`, `### Features`, and `### Fixes` [assets/templates/changelog.html:219-236]().
3.  **Acknowledgements**: A `.thanks` box for contributor credit [assets/templates/changelog.html:176-185]().
4.  **Footer**: Project metadata and URL [assets/templates/changelog.html:195-203]().

### 2.2 Specialized Components
- **`.tag.breaking`**: A specific variant of the `.tag` component with a warm background (`#f0e0d8`) and brownish text (`#8b4513`) to highlight destructive updates [assets/templates/changelog.html:159-163]().
- **`ol.changes`**: An ordered list with brand-colored markers and increased line-height (1.55) for readability [assets/templates/changelog.html:135-146]().

**Sources:** `assets/templates/changelog.html`, `assets/templates/changelog-en.html`

---

## 3. Implementation Logic

### 3.1 Data Flow & Placeholder Injection
Both templates use double-curly brace placeholders (e.g., `{{COMPANY_NAME}}`, `{{VERSION}}`) which are processed by `scripts/build.py`.

**Template Processing Diagram**
Title: "Data Injection to Document Pipeline"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Agent/User Input"] -- "JSON Context" --> B["Template Engine"]
    end

    subgraph "Code Entity Space"
        B -- "Injects into" --> C["assets/templates/equity-report.html"]
        B -- "Injects into" --> D["assets/templates/changelog.html"]
        C & D -- "Render via" --> E["WeasyPrint"]
        E -- "Output" --> F["dist/target.pdf"]
    end
    
    style C stroke-width:2px
    style D stroke-width:2px
```
Sources: `CLAUDE.md:36-37`, `scripts/build.py:30-31`

### 3.2 Component Class Mapping
This diagram bridges the visual document sections to the CSS classes defined in the templates.

Title: "Component to CSS Entity Mapping"
```mermaid
graph LR
    subgraph "Visual Document Section"
        V1["Stock Ticker Header"]
        V2["Financial Data Grid"]
        V3["Release Note Tag"]
        V4["Contributor Box"]
    end

    subgraph "CSS Entity Space"
        V1 --> C1[".report-header"]
        V2 --> C2[".kami-table.financial"]
        V3 --> C3[".tag.breaking"]
        V4 --> C4[".thanks"]
    end
```
Sources: `assets/templates/equity-report.html:85-244`, `assets/templates/changelog.html:159-176`

---

## 4. Technical Constraints & Verification

| Metric | Equity Report | Changelog |
| :--- | :--- | :--- |
| **Page Count** | 2–3 Pages [CLAUDE.md:34]() | 1–2 Pages [CLAUDE.md:34]() |
| **Primary Font** | TsangerJinKai02 (CN) / Charter (EN) | TsangerJinKai02 (CN) / Charter (EN) |
| **Line Height** | 1.5 [assets/templates/equity-report.html:77]() | 1.55 [assets/templates/changelog.html:68]() |
| **Margins** | 16mm Top, 18mm Sides [assets/templates/equity-report.html:36]() | 20mm Top, 22mm Sides [assets/templates/changelog.html:37]() |

### 4.1 Build Rules
The `scripts/build.py` script enforces specific rules for these templates:
1.  **Release Note Format**: Release notes must follow the dual-language structure (EN followed by CN) as specified in the Change Rules [CLAUDE.md:99-107]().
2.  **Tabular Numbers**: Both templates enforce `font-variant-numeric: tabular-nums` for all financial data and version dates to prevent "jitter" in vertical alignment [assets/templates/equity-report.html:125-131]().

**Sources:** `CLAUDE.md`, `assets/templates/equity-report.html`, `assets/templates/changelog.html`

---

# Page: Diagram Sub-system

# Diagram Sub-system

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [assets/diagrams/architecture.html](assets/diagrams/architecture.html)
- [references/diagrams.md](references/diagrams.md)
- [references/writing.md](references/writing.md)

</details>



The Kami diagram sub-system is a minimalist, inline-SVG approach to technical visualization. It deliberately avoids heavy JavaScript libraries like Mermaid.js or D3 in favor of raw, semantic SVG blocks that inherit the document's design tokens (Parchment, Ink-Blue, and Warm Grays) [[references/diagrams.md:3-5]]().

This system provides a standardized set of diagram archetypes designed to enhance long-form technical documents, portfolios, and slide decks without introducing a second design language [[references/diagrams.md:3-3]]().

### Diagram Architecture Overview

The sub-system bridges the gap between natural language descriptions and structured visual logic by providing templates that map directly to the design system's CSS variables.

**System Logic Bridge**
```mermaid
graph TD
  subgraph "Natural Language Space"
    [writing.md] --> |"Claim Paragraph"| [LogicSelection]
    [LogicSelection] --> |"Focal Rule"| [VisualFocal]
  end

  subgraph "Code Entity Space"
    [VisualFocal] --> |"Embed SVG"| [architecture.html]
    [VisualFocal] --> |"Embed SVG"| [flowchart.html]
    [VisualFocal] --> |"Embed SVG"| [quadrant.html]
  end

  [architecture.html] --> |"figure/figcaption"| [long-doc.html]
  [flowchart.html] --> |"figure/figcaption"| [portfolio.html]
```
Sources: [[references/diagrams.md:11-15]](), [[references/diagrams.md:52-60]](), [[references/writing.md:86-88]]()

---

## Core Principles

### 1. Complexity Budget
Kami enforces a **target density of 4/10**. Diagrams are intended to be technically complete but immediately readable without a legend [[references/diagrams.md:41-42]]().
- **Node Limit**: If a diagram exceeds 9 nodes, it must be split into two separate figures [[references/diagrams.md:44-44]]().
- **Focal Rule**: Exactly 1–2 elements should use the focal brand colors (`#1B365D` stroke and `#EEF2F7` fill). All other elements must remain neutral [[references/diagrams.md:49-50]]().

### 2. Implementation Strategy
Every diagram is a **self-contained HTML + inline SVG** block [[references/diagrams.md:5-5]](). 
- **No Build Step**: Diagrams are edited directly in the SVG code.
- **Embedding**: Users extract only the `<svg>` block from the template and wrap it in a `<figure>` element within the target document [[references/diagrams.md:59-69]]().

Sources: [[references/diagrams.md:40-51]](), [[references/diagrams.md:59-69]]()

---

## Diagram Types

Kami supports 14 diagram types, though Architecture, Flowchart, and Quadrant serve as the primary structural primitives [[references/diagrams.md:11-26]]().

| Type | Purpose | Code Template |
| :--- | :--- | :--- |
| **Architecture** | System components and connections | `assets/diagrams/architecture.html` |
| **Flowchart** | Decision branches and logic | `assets/diagrams/flowchart.html` |
| **Quadrant** | Two-axis positioning and prioritization | `assets/diagrams/quadrant.html` |

For a guide on choosing the right format and applying the Focal Rule, see [Diagram Types & Selection Guide (#4.1)]().

**Code Entity Relationship**
```mermaid
graph LR
  subgraph "Diagram Templates"
    [architecture.html]
    [flowchart.html]
    [quadrant.html]
  end

  subgraph "Design Tokens"
    [tokens.json] --> |"Fill/Stroke"| [architecture.html]
    [tokens.json] --> |"Typography"| [flowchart.html]
  end

  [architecture.html] --> |"rect/text"| [SVG_ViewBox]
  [flowchart.html] --> |"path/polygon"| [SVG_ViewBox]
```
Sources: [[references/diagrams.md:11-15]](), [[assets/diagrams/architecture.html:15-28]](), [[assets/diagrams/flowchart.html:15-28]]()

---

## Geometry & Embedding Pipeline

The system relies on strict geometric rules to avoid "AI-slop" (the appearance of imprecise, machine-generated layouts).

- **The 4-Divisible Rule**: All coordinates, widths, and gaps must be divisible by 4 [[references/diagrams.md:78-78]]().
- **Standardized Nodes**: Nodes are restricted to specific widths (128, 144, or 160) and heights (32 for pills, 64 for standard blocks) [[references/diagrams.md:79-80]]().
- **Arrow Construction**: Kami uses manual chevron paths (`M2 1 L8 5 L2 9`) instead of SVG markers, as WeasyPrint does not support `orient="auto"` for markers [[references/diagrams.md:86-86]]().

For detailed technical specifications on Q-curve construction, node tiers, and the WeasyPrint pipeline, see [SVG Geometry Rules & Embedding Pipeline (#4.2)]().

Sources: [[references/diagrams.md:74-86]]()

---

# Page: Diagram Types & Selection Guide

# Diagram Types & Selection Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/diagrams/architecture.html](assets/diagrams/architecture.html)
- [assets/diagrams/bar-chart.html](assets/diagrams/bar-chart.html)
- [assets/diagrams/candlestick.html](assets/diagrams/candlestick.html)
- [assets/diagrams/donut-chart.html](assets/diagrams/donut-chart.html)
- [assets/diagrams/flowchart.html](assets/diagrams/flowchart.html)
- [assets/diagrams/layer-stack.html](assets/diagrams/layer-stack.html)
- [assets/diagrams/line-chart.html](assets/diagrams/line-chart.html)
- [assets/diagrams/quadrant.html](assets/diagrams/quadrant.html)
- [assets/diagrams/state-machine.html](assets/diagrams/state-machine.html)
- [assets/diagrams/swimlane.html](assets/diagrams/swimlane.html)
- [assets/diagrams/timeline.html](assets/diagrams/timeline.html)
- [assets/diagrams/tree.html](assets/diagrams/tree.html)
- [assets/diagrams/venn.html](assets/diagrams/venn.html)
- [assets/diagrams/waterfall.html](assets/diagrams/waterfall.html)

</details>



Kami utilizes a constrained inline-SVG diagramming system designed to integrate seamlessly with technical documents (Long-Doc, Portfolio, and Slides). Rather than supporting dozens of formats, Kami focuses on specific universal archetypes that share the core design tokens of the system: Parchment, Ink-Blue, and Warm Grays.

## 1. Selection Framework

The decision to include a diagram must be based on signal density. If a well-written paragraph teaches the reader the same amount, the diagram should be omitted [assets/diagrams/flowchart.html:5-6](). Kami provides templates for both structural logic and data visualization.

### Structural & Logic Diagrams
| Diagram Type | Best Use Case | Source Template |
| :--- | :--- | :--- |
| **Architecture** | System components, data flow, and infrastructure connections. | [assets/diagrams/architecture.html:1-7]() |
| **Flowchart** | Decision logic, branching paths ("if A then B"), and process steps. | [assets/diagrams/flowchart.html:1-7]() |
| **Quadrant** | Prioritization (Impact/Effort), positioning, or competitive analysis. | [assets/diagrams/quadrant.html:1-6]() |
| **Layer Stack** | Vertical system hierarchies, OSI models, or software stacks. | [assets/diagrams/layer-stack.html:1-6]() |
| **State Machine** | Finite states and directed transitions for component lifecycles. | [assets/diagrams/state-machine.html:1-6]() |
| **Swimlane** | Process flow across different responsibility lanes (Client/Server/DB). | [assets/diagrams/swimlane.html:1-6]() |
| **Tree** | Organizational hierarchies or file structures with orthogonal connectors. | [assets/diagrams/tree.html:1-6]() |
| **Venn** | Overlapping set relationships and shared intersections. | [assets/diagrams/venn.html:1-6]() |
| **Timeline** | Project milestones and chronological events. | [assets/diagrams/timeline.html:1-6]() |

### Data Visualization Diagrams
| Chart Type | Best Use Case | Source Template |
| :--- | :--- | :--- |
| **Donut Chart** | Proportional distribution (up to 6 segments). | [assets/diagrams/donut-chart.html:1-6]() |
| **Bar Chart** | Categorical comparisons (up to 8 categories × 3 series). | [assets/diagrams/bar-chart.html:1-7]() |
| **Line Chart** | Time-series trends or ordered data points. | [assets/diagrams/line-chart.html:1-7]() |

Sources: [assets/diagrams/architecture.html:1-7](), [assets/diagrams/flowchart.html:1-7](), [assets/diagrams/quadrant.html:1-6](), [assets/diagrams/layer-stack.html:1-6](), [assets/diagrams/state-machine.html:1-6](), [assets/diagrams/swimlane.html:1-6](), [assets/diagrams/tree.html:1-6](), [assets/diagrams/venn.html:1-6](), [assets/diagrams/donut-chart.html:1-6](), [assets/diagrams/bar-chart.html:1-7](), [assets/diagrams/line-chart.html:1-7]()

## 2. Complexity Budget & Focal Rule

Kami diagrams target a **complexity density of 4/10**.

*   **Node Limit:** Diagrams should remain minimalist. For example, the Donut Chart is capped at 6 segments [assets/diagrams/donut-chart.html:5-5](), and the Bar Chart is capped at 8 categories [assets/diagrams/bar-chart.html:5-5]().
*   **Focal Rule:** Only 1–2 elements per diagram should use the brand color (`--brand` stroke and `--brand-tint` fill). All other elements must remain neutral [assets/diagrams/architecture.html:4-5]().
*   **Color Mapping:** Focal elements use `#1B365D` (brand) and `#EEF2F7` (brand-tint) [assets/diagrams/architecture.html:21-22](). Neutral elements use `#504e49` (olive) or `#6b6a64` (stone) [assets/diagrams/architecture.html:19-20]().

Sources: [assets/diagrams/architecture.html:4-5](), [assets/diagrams/donut-chart.html:5-5](), [assets/diagrams/bar-chart.html:5-5](), [assets/diagrams/architecture.html:19-22]()

## 3. Implementation & Data Flow

Diagrams are implemented as self-contained HTML files containing inline SVGs. These SVGs use a `viewBox` (typically `960 460` or `680 420`) to maintain scaling [assets/diagrams/architecture.html:78-78](), [assets/diagrams/line-chart.html:89-89]().

### From Concept to Code Entity

Title: Diagram Implementation Flow
```mermaid
graph LR
  subgraph "Natural Language Space"
    [User_Intent] --> [Selection_Logic]
  end

  subgraph "Code Entity Space"
    [Selection_Logic] -- "System Architecture" --> ARCH["assets/diagrams/architecture.html"]
    [Selection_Logic] -- "Decision Logic" --> FLOW["assets/diagrams/flowchart.html"]
    [Selection_Logic] -- "Data Distribution" --> DONUT["assets/diagrams/donut-chart.html"]
    
    ARCH -- "Extract <svg>" --> FIG["long-doc.html <figure>"]
    FLOW -- "Extract <svg>" --> FIG
    DONUT -- "Extract <svg>" --> FIG
  end
```
Sources: [assets/diagrams/architecture.html:5-6](), [assets/diagrams/flowchart.html:4-6](), [assets/diagrams/donut-chart.html:6-6]()

## 4. Technical Geometry & Token Map

To prevent "AI-slop" (low-precision, generic outputs), all SVG elements follow a strict token map and coordinate system.

### Kami Token Map for SVGs
| SVG Role | CSS Token / Value | Code Reference |
| :--- | :--- | :--- |
| Canvas Background | `--parchment` (#f5f4ed) | [assets/diagrams/architecture.html:91-91]() |
| Focal Fill | `--brand-tint` (#EEF2F7) | [assets/diagrams/architecture.html:129-129]() |
| Focal Stroke | `--brand` (#1B365D) | [assets/diagrams/architecture.html:129-129]() |
| Neutral Text | `--olive` (#504e49) | [assets/diagrams/architecture.html:102-102]() |
| Grid/Dots | `rgba(20,20,19,0.08)` | [assets/diagrams/architecture.html:81-81]() |

### Critical Construction Rules
*   **Node Dimensions:** Standard nodes are often 144x64 or 160x64 [assets/diagrams/architecture.html:122-128]().
*   **Arrowheads:** Defined in `<defs>` using `<marker>`. Standard arrows use `#504e49`, while focal arrows use `#1B365D` [assets/diagrams/architecture.html:83-88]().
*   **Typography:** Technical labels use a monospaced stack including `JetBrains Mono` [assets/diagrams/architecture.html:27-27]().

Title: SVG Component Mapping
```mermaid
graph TD
  subgraph "SVG Structure"
    RECT["<rect> Node"]
    TEXT["<text> Label"]
    PATH["<path> Arrow"]
  end

  subgraph "Kami Styles"
    RECT -- "fill: #EEF2F7" --> T1["Focal Fill"]
    TEXT -- "font-family: var(--mono)" --> T2["Technical Label"]
    PATH -- "stroke: #1B365D" --> T3["Focal Connector"]
  end

  subgraph "Anti-Slop Logic"
    T1 --> GRID["4-divisible Coordinates"]
    T2 --> GRID
    T3 --> GRID
  end
```
Sources: [assets/diagrams/architecture.html:27-27](), [assets/diagrams/architecture.html:81-88](), [assets/diagrams/architecture.html:122-129]()

## 5. Anti-Slop & Quality Rules

Avoid these patterns to maintain the Kami aesthetic:
1.  **No Gradients:** Backgrounds and fills must be solid or use defined opacity [assets/diagrams/architecture.html:91-92]().
2.  **Radius Limits:** Standard `rx` for rectangles is 6 [assets/diagrams/architecture.html:114-114](). Pill shapes use `rx="16"` for a 32px height [assets/diagrams/flowchart.html:116-116]().
3.  **No Filled Triangles for Paths:** While markers are used for simple arrows [assets/diagrams/flowchart.html:80-85](), complex paths like loops should use Quadratic Bézier `Q` curves or orthogonal polylines [assets/diagrams/state-machine.html:88-88](), [assets/diagrams/swimlane.html:126-126]().
4.  **Text Masking:** Arrow labels must have a background `<rect>` (usually `#f5f4ed`) to prevent lines from bleeding through text [assets/diagrams/architecture.html:101-102]().

Sources: [assets/diagrams/architecture.html:91-92](), [assets/diagrams/architecture.html:101-102](), [assets/diagrams/architecture.html:114-114](), [assets/diagrams/flowchart.html:116-116](), [assets/diagrams/state-machine.html:88-88](), [assets/diagrams/swimlane.html:126-126]()

---

# Page: SVG Geometry Rules & Embedding Pipeline

# SVG Geometry Rules & Embedding Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [assets/diagrams/architecture.html](assets/diagrams/architecture.html)
- [assets/diagrams/donut-chart.html](assets/diagrams/donut-chart.html)
- [assets/diagrams/flowchart.html](assets/diagrams/flowchart.html)
- [references/diagrams.md](references/diagrams.md)
- [references/writing.md](references/writing.md)

</details>



This section defines the technical constraints and implementation details for the Kami inline-SVG diagramming system. Unlike traditional diagramming tools, Kami uses a code-first approach to SVG authoring that ensures visual consistency with the broader design system while bypassing the limitations of rendering engines like WeasyPrint.

## 1. Geometric Constraints & Grid System

To prevent "AI-slop" (layouts that look "close enough" but lack mathematical precision), all SVG elements must adhere to a strict 4-divisible coordinate grid. This ensures that every node, line, and gap aligns perfectly across different diagram types [references/diagrams.md:78-78]().

### Standard Node Dimensions
Rather than tailoring each node to its text content, Kami enforces three standard width tiers and two height tiers to maintain rhythmic consistency [references/diagrams.md:79-80]().

| Dimension Type | Permitted Values (px) | Context |
| :--- | :--- | :--- |
| **Node Width** | 128, 144, 160 | Standard architectural/flowchart nodes |
| **Node Width (Small)** | 2 tiers (e.g., 80, 96) | Compact diagrams (viewBox width < 360) |
| **Node Height** | 32 | Pill-style tags (e.g., Start/End nodes) |
| **Node Height** | 64 | Standard functional blocks |

### Text Alignment & Safe Zones
The `y` coordinate in an SVG `<text>` element refers to the **baseline**. To prevent character clipping (e.g., "TOOLS" rendering as "TOULS"), the `y` value must be calculated with a safe zone [references/diagrams.md:83-83]().

*   **Rule**: `y` coordinate ≥ `font-size` × 1.2.
*   **Font Sizes**: 7 (small mono label), 9 (sublabel mono), 12 (name sans) [references/diagrams.md:81-81]().
*   **Alignment**: Arrow endpoints must land exactly on node edges (e.g., `box.x + box.w`) rather than approximate positions [references/diagrams.md:82-82]().

Sources: [references/diagrams.md:78-83]()

## 2. Advanced Path Construction

### Quadratic Bézier (Q-curve) Loops
For circular flows (e.g., state machines or cyclic processes), Kami uses Quadratic Bézier curves. To achieve a clean quarter-circle look with pure horizontal/vertical tangents, the control point must sit at the **outer intersection of the two adjacent tangent axes**, not at the node's corner [references/diagrams.md:84-84]().

#### Diagram: Q-Curve Construction Logic
```mermaid
graph TD
    subgraph "Construction Logic (e.g. PLAN to ACT)"
    NodeA["[PLAN] (Top Node)"] -- "Departure: Right-edge Midpoint" --> CP["[Control Point] (ACT.x + ACT.w/2, PLAN.y + PLAN.h/2)"]
    CP -- "Arrival: Top-edge Midpoint" --> NodeB["[ACT] (Right Node)"]
    end
    
    style CP stroke-dasharray: 5 5
```
Sources: [references/diagrams.md:84-84]()

### The WeasyPrint Marker Workaround
WeasyPrint has a known limitation where the SVG `<marker orient="auto">` attribute is not supported; all markers render at 0° (pointing right) regardless of line direction [CLAUDE.md:81-81]().

**Implementation Rule**: For production-grade PDFs, arrowheads must be manually drawn as chevron paths or specific polygons at the end of lines [references/diagrams.md:86-86]().
*   **Path Data**: `M2 1 L8 5 L2 9` (Chevron style) [references/diagrams.md:86-86]().
*   **Style**: `fill="none"`, `stroke-width="1.5"`, `stroke-linecap="round"` [references/diagrams.md:86-86]().
*   **Fallback**: While templates like `architecture.html` use `<marker>` for web preview [assets/diagrams/architecture.html:83-88](), the `build.py` pipeline and visual audit require manual chevron construction for complex directional paths [CLAUDE.md:81-81]().

Sources: [references/diagrams.md:86-86](), [CLAUDE.md:81-81](), [assets/diagrams/architecture.html:83-88]()

## 3. Embedding Pipeline

Diagrams follow a specific lifecycle: they are authored as standalone templates and then extracted into document structures.

### The `<figure>` Pattern
In the `long-doc.html` and `portfolio.html` templates, diagrams are wrapped in a `<figure>` element to provide semantic grouping and standardized captioning [references/diagrams.md:61-70]().

#### Diagram: Data Flow from Template to Document
```mermaid
sequenceDiagram
    participant T as "assets/diagrams/architecture.html"
    participant S as "SVG Block"
    participant D as "assets/templates/long-doc.html"
    participant B as "scripts/build.py"

    T->>S: Authoring & coordinate validation (4-divisible grid)
    S->>D: Extract <svg> block into <figure> element
    D->>D: Add <figcaption> with serif editorial caption
    D->>B: Execute build command
    B->>B: verify_templates() & check_invariants()
```

### Color Token Mapping
Diagrams must use the shared Kami token map to ensure they match the document's parchment and ink-blue palette [references/diagrams.md:90-110]().

| SVG Role | CSS/Kami Token | Hex Value |
| :--- | :--- | :--- |
| **Canvas** | `--parchment` | `#f5f4ed` |
| **Focal Fill** | `--brand-tint` | `#EEF2F7` |
| **Focal Stroke** | `--brand` | `#1B365D` |
| **Standard Node Stroke**| `--near-black` | `#141413` |
| **External Node Fill** | `olive 8%` | `rgba(94,93,89,0.08)` |

Sources: [references/diagrams.md:59-70](), [references/diagrams.md:90-110](), [assets/diagrams/flowchart.html:15-28]()

## 4. AI-Slop Anti-Patterns
The following behaviors are strictly prohibited during the SVG authoring process to maintain the "editorial schematic" aesthetic:

1.  **Gradients & Rounded-2xl**: Kami forbids gradients and excessively large border radii (rounded-2xl) [references/diagrams.md:123-123]().
2.  **Closed Loop Visibility**: Closed loops must include a dashed framing ring drawn *below* the nodes to guide the eye [references/diagrams.md:85-85]().
3.  **Filled Triangles**: Arrowheads should be open chevrons, not filled triangles, to maintain an editorial look [references/diagrams.md:86-86]().
4.  **Shadow Overuse**: Hard drop shadows are banned; use only the permitted Ring or Whisper shadow models [CLAUDE.md:77-77]().

Sources: [references/diagrams.md:85-86](), [references/diagrams.md:123-123](), [CLAUDE.md:77-77]()

---

# Page: Build Pipeline & Production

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

# Page: build.py CLI Reference

# build.py CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [references/production.md](references/production.md)
- [references/resume-writing.md](references/resume-writing.md)
- [scripts/build.py](scripts/build.py)

</details>



The `scripts/build.py` utility is the central automation engine for the Kami project. It manages the production of PDF documents via WeasyPrint, PowerPoint decks via `python-pptx`, and enforces design system integrity through static analysis of CSS and token synchronization.

## CLI Usage Modes

The script supports multiple operational modes, ranging from simple document generation to rigorous design verification.

### 1. Default Build-All
Running the script without arguments generates the full suite of Kami examples. This includes all HTML templates (CN/EN variants), standalone diagrams, and PowerPoint decks [scripts/build.py:5]().
```bash
python3 scripts/build.py
```

### 2. Single Target Build
You can build a specific document by passing its name as an argument. This mode also prints font embedding information using `pdffonts` if available [scripts/build.py:6]().
```bash
python3 scripts/build.py resume
```

### 3. CSS Violation Scanner (`--check`)
Scans all HTML templates for violations of the "Nine Iron Rules" of Kami design. It specifically looks for forbidden CSS patterns like `rgba()` backgrounds and cold grays [scripts/build.py:7-8]().
```bash
python3 scripts/build.py --check
```

### 4. Token Drift Sync (`--sync`)
Compares the `:root` CSS variables defined in HTML templates against the canonical `references/tokens.json` source of truth [scripts/build.py:9](). It flags any variables that exist in both places but have mismatched values [scripts/build.py:343-377]().

### 5. Full Verification (`--verify`)
A high-integrity check used before releases. It performs the following sequence [scripts/build.py:10]():
1. Verifies source file existence.
2. Scans for unreplaced `{{...}}` placeholders.
3. Renders the PDF.
4. Validates the page count against the template's contract.
5. Sets PDF metadata (Author/Producer/Creator) [scripts/build.py:103-148]().

### 6. Specialized Checks
- `--check-orphans`: Scans PDFs for orphan text (last line of a paragraph containing $\le$ 2 words) [scripts/build.py:13-14]().
- `--check-rhythm`: Warns on monotonous slide sequences in PowerPoint targets [scripts/build.py:15-16]().
- `--check-placeholders`: Scans a specific filled HTML file for unreplaced double-curly braces [scripts/build.py:12]().

**Sources:** [scripts/build.py:1-17](), [scripts/build.py:103-148](), [scripts/build.py:343-377]()

---

## Target Configurations

The build system relies on two primary dictionaries to map friendly names to source files and constraints.

### HTML_TARGETS
Maps a target name to a tuple of `(source_filename, max_pages)`. A `max_pages` value of `0` indicates no hard page limit [scripts/build.py:31-50]().

| Target Name | Source File | Page Limit |
| :--- | :--- | :--- |
| `one-pager` | `one-pager.html` | 1 |
| `letter` | `letter.html` | 1 |
| `resume` | `resume.html` | 2 |
| `equity-report`| `equity-report.html`| 3 |
| `long-doc` | `long-doc.html` | 0 (7±2 recommended) |
| `portfolio` | `portfolio.html` | 0 (6±2 recommended) |

### PPTX_TARGETS
Maps target names to the Python scripts responsible for generating PowerPoint files [scripts/build.py:51-54]().
* `slides`: `slides.py` (Chinese)
* `slides-en`: `slides-en.py` (English)

**Sources:** [scripts/build.py:31-54](), [CLAUDE.md:34]()

---

## CSS Violation Scanner Rules

The `--check` command implements a static analysis scanner to prevent "design slop" that WeasyPrint might struggle to render or that violates the Kami aesthetic [scripts/build.py:213-247]().

| Rule ID | Violation | Technical Reason |
| :--- | :--- | :--- |
| `rgba-background` | Use of `rgba()` in `background` | WeasyPrint bug: renders double-rectangles for transparent tags [CLAUDE.md:76](). |
| `cool-gray` | Gray hex codes with blue/cold undertones | Violates "Nine Iron Rules": all grays must be warm-toned [scripts/shared.py:16](). |
| `line-height-too-loose` | `line-height` > 1.55 | Breaks the "Parchment" density aesthetic [references/resume-writing.md:152](). |
| `arrow-unicode-in-en` | Use of `→` or `⇒` in English templates | English templates must use SVG-based arrows or standard punctuation for professional typesetting. |

**Sources:** [scripts/build.py:213-247](), [CLAUDE.md:76-83](), [references/resume-writing.md:147-155]()

---

## Implementation Architecture

The following diagrams illustrate how `build.py` interacts with the codebase and the data flow during a build.

### Build Logic Flow
This diagram shows the relationship between the CLI entry point and the internal build functions.

```mermaid
graph TD
    subgraph "CLI_Entry_Space"
        START["scripts/build.py"] -->|parse_args| OP_MODE{"Operation Mode"}
    end

    subgraph "Code_Entity_Space"
        OP_MODE -->|default| ALL["build_all()"]
        OP_MODE -->|name| SINGLE["build_html()"]
        OP_MODE -->|--check| CHECK["check_css_rules()"]
        
        ALL --> B_HTML["build_html()"]
        ALL --> B_PPTX["build_slides()"]
        
        B_HTML --> WEASY["weasyprint.HTML"]
        B_HTML --> PDFR["pypdf.PdfReader"]
        B_HTML --> META["set_pdf_metadata()"]
        
        B_PPTX --> SUBP["subprocess.run(python3)"]
    end

    subgraph "Data_Space"
        WEASY -->|writes| PDF["assets/examples/*.pdf"]
        SUBP -->|executes| SL_PY["assets/templates/slides.py"]
        SL_PY -->|writes| PPTX["assets/examples/*.pptx"]
        META -->|git_config| AUTH["infer_author()"]
    end
```
**Sources:** [scripts/build.py:77-183](), [scripts/build.py:185-211]()

### Token Synchronization & Verification
This diagram maps the validation logic from the design system's source of truth to the template implementation.

```mermaid
graph LR
    subgraph "Source_of_Truth"
        TOKENS["references/tokens.json"]
    end

    subgraph "Logic_Entities"
        SYNC["sync_check()"]
        RB_REGEX["ROOT_BLOCK regex"]
        CV_REGEX["CSS_VAR regex"]
    end

    subgraph "Templates"
        HTML["assets/templates/*.html"]
    end

    TOKENS -->|canonical values| SYNC
    HTML -->|raw text| SYNC
    SYNC --> RB_REGEX
    RB_REGEX -->|extracts :root| CV_REGEX
    CV_REGEX -->|finds --vars| SYNC
    SYNC -->|reports| DRIFT["Token Drift Error"]
```
**Sources:** [scripts/build.py:343-377]()

---

## Technical Data Flow

### PDF Generation Lifecycle (`build_html`)
1. **Dependency Check**: Verifies `weasyprint` and `pypdf` are installed [scripts/build.py:152-157]().
2. **Base URL Resolution**: Sets `base_url` to the template directory so `@font-face` and local assets resolve correctly [scripts/build.py:169]().
3. **Metadata Inference**: `infer_author()` attempts to get the author name from `git config user.name` or the `KAMI_AUTHOR` environment variable [scripts/build.py:77-101]().
4. **Post-Processing**: `set_pdf_metadata()` uses `pypdf` to replace `{{AUTHOR}}` placeholders in the PDF metadata and set `Producer`/`Creator` to "Kami" [scripts/build.py:103-148]().
5. **Page Count Contract**: `pypdf.PdfReader` counts pages and compares against `HTML_TARGETS`. If `n > max_pages`, the build returns `False` [scripts/build.py:175-180]().

### PPTX Generation Lifecycle (`build_slides`)
1. **Subprocess Execution**: `build.py` runs the slide script (e.g., `slides.py`) as a separate process using `sys.executable` [scripts/build.py:197-202]().
2. **Working Directory**: The `cwd` is set to `assets/templates/` to ensure the script finds local assets [scripts/build.py:199]().
3. **Artifact Relocation**: The slide scripts output a generic `output.pptx`, which `build.py` renames and moves to the `assets/examples/` directory [scripts/build.py:207-211]().

**Sources:** [scripts/build.py:77-211](), [CLAUDE.md:36]()

---

# Page: WeasyPrint Rendering & Known Gotchas

# 5.2 WeasyPrint Rendering & Known Gotchas

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [references/production.md](references/production.md)
- [references/resume-writing.md](references/resume-writing.md)
- [scripts/build.py](scripts/build.py)

</details>



This page documents the technical pipeline for converting Kami's HTML/CSS templates into production-grade PDF documents using **WeasyPrint**. It covers the rendering lifecycle, specific `@page` configurations, and a comprehensive catalog of known rendering bugs and their architectural workarounds.

## 1. The HTML→PDF Pipeline

Kami treats HTML not as a browser-based UI, but as a structured source for a paged media engine. The pipeline transitions from semantic HTML and CSS variables into a fixed-coordinate PDF format.

### 1.1 Rendering Lifecycle
The production process follows a strict three-step validation loop to ensure visual and structural integrity. This is encapsulated in `scripts/build.py` [scripts/build.py:5-16]().

1.  **Generation**: WeasyPrint parses the HTML and linked assets (fonts/CSS). The Working Directory (CWD) is critical here; it must be the directory containing the font files to satisfy relative `@font-face` paths [references/production.md:27-32]().
2.  **Page-Count Validation**: Using `pypdf`, the system counts the resulting pages against the template's contract (e.g., Resume must be exactly 2 pages) [scripts/build.py:175-182]().
3.  **Visual Audit (300 DPI)**: For high-fidelity verification, the PDF is rasterized to PNG to check for sub-pixel rendering artifacts or "ghost" lines [CLAUDE.md:49-54]().

### 1.2 Pipeline Architecture
The following diagram illustrates the data flow from raw assets to the final verified PDF.

**Figure 1: Kami PDF Generation Workflow**
```mermaid
graph TD
    subgraph "Input Space"
        A["HTML Template"]
        B["tokens.json"]
        C["Local Fonts (.ttf)"]
    end

    subgraph "Processing Space (scripts/build.py)"
        D["weasyprint.HTML"]
        E["pypdf.PdfReader"]
        F["pdftoppm (CLI)"]
    end

    subgraph "Verification Space"
        G["Page Count Contract Check"]
        H["Font Fallback Audit"]
        I["Visual Inspection (150-300 DPI)"]
    end

    A & B & C --> D
    D -->|"write_pdf()"| E
    E --> G
    D --> H
    D --> F --> I
```
**Sources:** [references/production.md:7-33](), [scripts/build.py:150-182](), [CLAUDE.md:26-31]()

---

## 2. Page Specification & Layout Logic

Kami uses standard CSS Paged Media rules to define the physical boundaries of the document.

### 2.1 @page Rules
The `@page` block controls the physical dimensions and background bleed. Backgrounds are set on the `@page` level to ensure color extends to the very edge of the paper, preventing white "printed edges" [references/production.md:86-91]().

*   **Size**: Fixed to `A4` (210mm x 297mm) [references/production.md:87]().
*   **Margins**: Defined per document type (e.g., One-Pager: 1 page, Resume: 2 pages) [scripts/build.py:31-50]().
*   **Margin Boxes**: Used for dynamic page numbering and metadata [references/production.md:96-105]().

### 2.2 Page Numbering Implementation
Kami utilizes the `counter(page)` function within CSS margin boxes to automate headers and footers [references/production.md:97-100]().

```css
@page {
  @top-right {
    content: counter(page);
    font-family: serif; font-size: 9pt; color: #6b6a64;
  }
}
@page:first {
  @top-right { content: ""; } /* Hide on cover page */
}
```
**Sources:** [references/production.md:95-111](), [scripts/build.py:171-174]()

---

## 3. High-Risk Bugs & "Gotchas"

WeasyPrint, while powerful, has specific rendering quirks that differ from modern browsers. Kami enforces "Defensive CSS" to mitigate these seven high-risk issues [CLAUDE.md:72-84]().

### 3.1 Tag RGBA Double-Rectangle
*   **Bug**: Using `rgba()` for background colors on elements with `border-radius` causes WeasyPrint to render two overlapping rectangles, creating a dark "ghost" border [CLAUDE.md:76]().
*   **Fix**: Always use solid hex codes for backgrounds.

### 3.2 Thin-Border Double-Ring
*   **Bug**: Borders thinner than `1pt` combined with `border-radius` can trigger a "double ring" artifact [CLAUDE.md:77]().
*   **Fix**: Maintain a minimum border width or use standard radii.

### 3.3 Resume 2-Page Overflow
*   **Bug**: Tiny changes in `line-height`, `font-size`, or font fallbacks can push a 2-page resume into a 3rd page [CLAUDE.md:78]().
*   **Fix**: Use `scripts/build.py --verify` to catch overflows early [scripts/build.py:10-11]().

### 3.4 Flexbox Break-Inside Failure
*   **Bug**: `break-inside: avoid` often fails when applied directly to a flex child [CLAUDE.md:79]().
*   **Fix**: Wrap the flex child in a `display: block` container to enforce page-break protection.

### 3.5 100vh Unreliability
*   **Bug**: `100vh` is calculated inconsistently in paged media [CLAUDE.md:80]().
*   **Fix**: Use explicit millimeter values (e.g., `height: 297mm`) for full-page elements.

### 3.6 SVG Marker orient="auto"
*   **Bug**: WeasyPrint does not support the `orient="auto"` attribute for SVG markers (arrows) [CLAUDE.md:81]().
*   **Fix**: Draw arrowheads manually as paths within the SVG.

### 3.7 Max-Width on Content Text
*   **Bug**: Applying `max-width` to section body text can cause awkward gaps in printed layouts [CLAUDE.md:82]().
*   **Fix**: Content should fill the `.page` container unless it is a specific component like a colophon.

### Summary of Known Pitfalls

| Bug Category | Code Symptom | Required Workaround |
| :--- | :--- | :--- |
| **Color** | `background: rgba(...)` | Use solid hex backgrounds [CLAUDE.md:76]() |
| **Layout** | `height: 100vh` | Use explicit `mm` values [CLAUDE.md:80]() |
| **Typography** | Font Fallback | Re-run page-count check [references/production.md:66]() |
| **SVG** | `orient="auto"` | Draw arrowheads manually [CLAUDE.md:81]() |
| **Page Breaks** | Flex `break-inside` | Use block wrapper [CLAUDE.md:79]() |

**Sources:** [CLAUDE.md:72-84](), [references/production.md:66-68](), [scripts/build.py:177-180]()

---

## 4. Code Entity Mapping

This diagram maps the high-level rendering concepts to the specific files and functions within the Kami codebase.

**Figure 2: Rendering Logic to Code Entity Map**
```mermaid
graph LR
    subgraph "Design System"
        T["tokens.json"] --> CSS["styles.css"]
    end

    subgraph "Rendering Engine"
        CSS --> WP["weasyprint.HTML.write_pdf()"]
        HTML["*.html Templates"] --> WP
    end

    subgraph "Validation Logic (build.py)"
        WP --> PC["build_html()"]
        WP --> META["set_pdf_metadata()"]
        WP --> CHK["--check flag"]
    end

    subgraph "Entities"
        PC --- PDF["pypdf.PdfReader"]
        CHK --- SCAN["Regex Violation Scanner"]
    end
```
**Sources:** [scripts/build.py:103-148](), [scripts/build.py:150-182](), [CLAUDE.md:26-31]()

---

# Page: PPTX Generation Pipeline

# PPTX Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/templates/slides-en.py](assets/templates/slides-en.py)
- [assets/templates/slides.py](assets/templates/slides.py)
- [references/production.md](references/production.md)

</details>



The PPTX Generation Pipeline in Kami translates the Parchment design system into Microsoft PowerPoint format using the `python-pptx` library. This pipeline ensures that presentations maintain the same aesthetic rigor as PDF documents while optimizing for screen readability and 16:9 projection environments.

## System Architecture

The pipeline is implemented in two primary scripts: `assets/templates/slides.py` (Chinese/Bilingual) and `assets/templates/slides-en.py` (English). These scripts define the canvas size, color palette, and structural helpers required to build compliant decks.

### PPTX Generation Workflow
"This diagram illustrates the data flow from initialization to the final saved presentation."

```mermaid
graph TD
    ["Start"] --> ["Presentation()"]
    ["Presentation()"] --> ["Set Canvas (13.33 x 7.5 Inches)"]
    ["Set Canvas (13.33 x 7.5 Inches)"] --> ["blank_slide() Initialization"]
    ["blank_slide() Initialization"] --> ["Layout Selection (8 Standard Layouts)"]
    ["Layout Selection (8 Standard Layouts)"] --> ["Helper Injection (add_text, add_line, add_card)"]
    ["Helper Injection (add_text, add_line, add_card)"] --> ["prs.save('output.pptx')"]

    subgraph "Code Entities"
    ["Presentation()"]
    ["blank_slide()"]
    ["add_text()"]
    ["add_line()"]
    ["add_card()"]
    end
```
**Sources:** [assets/templates/slides.py:15-110](), [references/production.md:156-186]()

## Core Implementation Details

### Presentation Initialization
The pipeline defaults to a **16:9 Widescreen** aspect ratio, defined as 13.33 x 7.5 inches [assets/templates/slides.py:48-49](). Unlike standard PowerPoint templates, Kami initializes with a blank layout (`prs.slide_layouts[6]`) to prevent default styling interference [assets/templates/slides.py:58]().

### Background Injection
Because the Parchment design system requires a specific background color (`#f5f4ed`), every slide begins with a `blank_slide()` call. This function injects a full-screen `MSO_SHAPE.RECTANGLE` filled with the `PARCHMENT` color token to ensure the aesthetic remains consistent even when the slide is resized or printed [assets/templates/slides.py:56-65]().

### Helper Functions
The pipeline uses three primary helpers to maintain layout consistency:
*   `add_text()`: Handles text frame creation, word wrapping, and font application [assets/templates/slides.py:68-88]().
*   `add_line()`: Used for brand-colored accent lines (typically 1pt or 1.5pt) [assets/templates/slides.py:91-96]().
*   `add_card()`: Creates `ROUNDED_RECTANGLE` shapes for data metrics or callouts [assets/templates/slides.py:99-109]().

**Sources:** [assets/templates/slides.py:48-109](), [references/production.md:168-186]()

## Standard Slide Layouts

Kami enforces standard layouts to ensure information density remains "one core message per slide" [references/production.md:158]().

| Layout | Function Name | Key Visual Features |
| :--- | :--- | :--- |
| **Cover** | `cover_slide` | Centered 44pt Serif title, brand line, subtitle [assets/templates/slides.py:116-136]() |
| **TOC** | `toc_slide` | Numbered list with `01` style `BRAND` color digits [assets/templates/slides.py:139-156]() |
| **Chapter** | `chapter_slide` | Full `BRAND` blue background, white text [assets/templates/slides.py:159-169]() |
| **Content** | `content_slide` | Eyebrow (stone), Title (serif), Body (sans) [assets/templates/slides.py:172-193]() |
| **Metrics** | `metrics_slide` | Dynamic centering of metric cards [assets/templates/slides.py:196-224]() |
| **Quote** | `quote_slide` | Centered serif quote with curly braces [assets/templates/slides-en.py:202-214]() |

**Sources:** [assets/templates/slides.py:116-224](), [references/production.md:204-215]()

## Dynamic Metric Card Centering

The `metrics_slide` function calculates the horizontal starting position (`start`) based on the number of metrics provided. This ensures that the group remains perfectly centered on the 13.33" canvas [assets/templates/slides.py:209-213]().

```python
n = len(metrics)
card_w = Inches(2.8)
gap = Inches(0.3)
total_w = card_w * n + gap * (n - 1)
start = (SLIDE_W - total_w) / 2 # Dynamic centering logic
```
**Sources:** [assets/templates/slides.py:209-213]()

## Typography & Scaling Rules

Kami applies a specific scaling logic when moving from Print (PDF) to Screen (PPTX). While the font stacks remain identical (Serif for titles, Sans for body), the sizes are significantly increased for projection.

### Font Size Mapping
"This diagram maps the scaling from Print/Document space to Slide/Projection space."

```mermaid
graph LR
    subgraph "Print Space (PDF)"
    ["P_Body (10pt)"]
    ["P_Title (18pt)"]
    ["P_Metric (24pt)"]
    end

    subgraph "Slide Space (PPTX)"
    ["S_Body (18pt)"]
    ["S_Title (44pt)"]
    ["S_Metric (56pt)"]
    end

    ["P_Body (10pt)"] -- "Scale Up" --> ["S_Body (18pt)"]
    ["P_Title (18pt)"] -- "Scale Up" --> ["S_Title (44pt)"]
    ["P_Metric (24pt)"] -- "Scale Up" --> ["S_Metric (56pt)"]
```

### Design Constraints
1.  **Font Scaling**: Titles scale from ~18pt in print to 44pt-48pt on slides [assets/templates/slides.py:122](), [assets/templates/slides-en.py:110](). Body text scales from 10pt to 18pt [assets/templates/slides.py:186]().
2.  **Font Fallbacks**: The system uses `Charter` for English [assets/templates/slides-en.py:39]() and `Source Han Serif SC` for Chinese [assets/templates/slides.py:41](). PowerPoint falls back silently if the primary face is not installed [assets/templates/slides-en.py:37-38]().
3.  **Letter-Spacing**: In the English pipeline, the `letter-spacing` rules applied in CSS are visually adjusted (halved) for large-scale projection to maintain legibility [assets/templates/slides-en.py:13]().

**Sources:** [references/production.md:188-198](), [assets/templates/slides.py:38-46](), [assets/templates/slides-en.py:37-43]()

---

# Page: Layout Stabilizer (stabilize.py)

# Layout Stabilizer (stabilize.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [references/production.md](references/production.md)
- [references/stabilizer_profiles.json](references/stabilizer_profiles.json)
- [references/tokens.json](references/tokens.json)
- [scripts/shared.py](scripts/shared.py)
- [scripts/stabilize.py](scripts/stabilize.py)

</details>



The Layout Stabilizer is a deterministic normalization and overflow-solving utility located in `scripts/stabilize.py`. Its primary purpose is to ensure that documents adhere to the Kami design system's technical constraints and enforce strict page-count contracts (e.g., a Resume must be exactly 2 pages) by iteratively adjusting CSS layout parameters.

### Core Functions and Data Flow

The stabilizer operates on HTML templates by extracting the `<style>` block, applying normalization passes, and optionally running an "Overflow Solver" loop that uses WeasyPrint to calculate page counts in real-time.

#### System Architecture: Stabilizer Pipeline

```mermaid
graph TD
    subgraph "Input Space"
        HTML["Template HTML"]
        Tokens["tokens.json"]
        Profiles["stabilizer_profiles.json"]
    end

    subgraph "Normalization Passes"
        NT["normalize_tokens()"]
        NR["normalize_rgba()"]
        NCG["normalize_cool_grays()"]
    end

    subgraph "Overflow Solver Loop"
        WC["WeasyPrint Count"]
        Tighten["Tighten Loop"]
        Iterate{{"Page Count > Max?"}}
    end

    HTML --> NT
    Tokens --> NT
    NT --> NR
    NR --> NCG
    NCG --> Iterate
    Iterate -- "Yes" --> Tighten
    Tighten --> WC
    WC --> Iterate
    Iterate -- "No/Success" --> Output["Stabilized HTML"]

    style Iterate stroke-width:2px
```
**Sources:** [scripts/stabilize.py:1-10](), [scripts/stabilize.py:168-171](), [scripts/stabilize.py:30-41]()

---

### Normalization Passes

Before attempting to solve layout overflows, `stabilize.py` performs three deterministic normalization passes to enforce the "Nine Iron Rules" of the design system.

1.  **`normalize_tokens`**: Synchronizes `:root` CSS variables with the canonical values in `references/tokens.json` [scripts/stabilize.py:168-192]().
2.  **`normalize_rgba`**: Converts `rgba()` values into solid hex codes by blending them against the `--parchment` background (`#f5f4ed`). This ensures compatibility with WeasyPrint's rendering engine [scripts/stabilize.py:195-208](), [scripts/stabilize.py:158-165]().
3.  **`normalize_cool_grays`**: Scans for hex codes in the `COOL_GRAY_BLOCKLIST` (e.g., `#666`, Tailwind neutrals) and converts them to the nearest warm-toned equivalent defined in the Kami palette [scripts/stabilize.py:228-251](), [scripts/shared.py:13-25]().

---

### The Iterative Overflow Solver

If a document exceeds its defined page-count contract, the stabilizer enters an iterative tightening loop. It follows a specific hierarchy of adjustments defined in `references/stabilizer_profiles.json` to minimize the impact on readability.

#### Tightening Hierarchy

The solver executes steps in the following order until the target page count is met or `max_iterations` is reached:

| Priority | Action | Parameter | Step Size |
| :--- | :--- | :--- | :--- |
| 1 | **Section Compression** | `section { margin-bottom }` | `-1.0pt` |
| 2 | **Line Tightening** | `body { line-height }` | `-0.02` |
| 3 | **Font Scaling** | `body { font-size }` | `-0.2pt` |
| 4 | **Margin Reduction** | `@page { margin }` | `-1.0mm` |

**Sources:** [references/stabilizer_profiles.json:22-29](), [scripts/stabilize.py:330-360]()

#### Code Entity Mapping: Solver Logic

```mermaid
graph LR
    subgraph "Code Entity Space"
        S_PY["scripts/stabilize.py"]
        ST_PROF["stabilizer_profiles.json"]
        HTML_T["HTML_TARGETS"]
    end

    subgraph "Natural Language Logic"
        LOOP["Iterative Loop"]
        LIMITS["Min/Max Constraints"]
        CONTRACT["Page Count Contract"]
    end

    S_PY -- "defines" --> HTML_T
    HTML_T -- "maps to" --> CONTRACT
    ST_PROF -- "configures" --> LIMITS
    S_PY -- "implements" --> LOOP
    LOOP -- "respects" --> LIMITS
    LOOP -- "aims for" --> CONTRACT
```
**Sources:** [scripts/stabilize.py:30-41](), [scripts/stabilize.py:306-315](), [references/stabilizer_profiles.json:2-30]()

---

### Configuration Schema (`stabilizer_profiles.json`)

The `stabilizer_profiles.json` file provides the bounds for the solver. Each target (e.g., `resume`, `one-pager`) can override global defaults to maintain its specific typographic character.

*   **`line_height` / `body_font_size_pt`**: Defines the `min` and `max` values the solver is allowed to use [references/stabilizer_profiles.json:3-14]().
*   **`overflow_solver`**:
    *   `enabled`: Boolean to toggle the solver [references/stabilizer_profiles.json:23]().
    *   `max_iterations`: Hard limit to prevent infinite loops (default 40) [references/stabilizer_profiles.json:24]().
    *   `*_step`: The amount to decrement the value per iteration [references/stabilizer_profiles.json:25-28]().

---

### CLI Reference and Integration

The stabilizer is used both as a standalone utility for template maintenance and as a critical check in the build pipeline.

#### CLI Flags
*   `--write`: Overwrites the source HTML files with stabilized versions [scripts/stabilize.py:9]().
*   `--out-dir`: Specifies a directory for output (defaults to `dist/stabilized`) [scripts/stabilize.py:27]().
*   `--report`: Generates a JSON report of all changes and solver steps [scripts/stabilize.py:8]().
*   `--strict`: Fails the process if any target cannot meet its page-count contract [scripts/stabilize.py:9]().

#### Build Pipeline Integration
The stabilizer enforces the "Page Count Contract." For example, if a `resume-en` is detected as 3 pages, the build pipeline triggers `stabilize.py` to compress it back to the required 2 pages [scripts/stabilize.py:40](), [references/production.md:66-67]().

**Sources:** [scripts/stabilize.py:7-10](), [scripts/stabilize.py:446-465](), [references/production.md:66-67]()

---

# Page: Content & Writing Standards

# Content & Writing Standards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [references/diagrams.md](references/diagrams.md)
- [references/writing.md](references/writing.md)

</details>



The Kami framework is built on the philosophy that good typography with poor content is merely "polished mediocrity" [references/writing.md:3-3](). This page outlines the core writing strategy, document-specific content rules, and the editorial rhythm required to maintain the "Kami style."

## Core Content Principles

Kami enforces shared principles across all document types to ensure clarity, authority, and professional judgment.

### 1. Data Over Adjectives
Avoid subjective descriptors like "significant growth" or "fast performance." Every sentence must survive the question: "How much, specifically?" [references/writing.md:9-14](). If a specific number or delta cannot be provided, the statement should be removed rather than fluffed with adjectives.

### 2. Judgment Over Execution
Kami content moves beyond task lists. While junior writing focuses on "what" and mid-level on "how," senior-level content in Kami must emphasize **why** a decision was made and how that judgment was proven correct [references/writing.md:16-22]().

### 3. Distinctive Phrasing
Avoid industry clichés and jargon such as "leverage," "unlock," or "digital transformation paradigms" [references/writing.md:23-28](). Distinctive, original phrasing is more memorable and signals a thinking individual rather than a generic template.

### 4. Honest Boundaries & Sources
Precision is favored over fabrication. If an exact figure is unknown, an honest magnitude is preferred over false precision [references/writing.md:30-34](). Furthermore, Kami prioritizes official sources (docs, press releases, filings) over generic media or LLM hallucinations [references/writing.md:36-38]().

---

## The Writing-to-Code Bridge

The writing standards are not just abstract rules; they are enforced by specific code entities and CSS classes. The following diagram illustrates how natural language concepts map to technical implementations within the repository.

**Writing Logic to Entity Mapping**

```mermaid
graph TD
    subgraph ["Natural Language Space"]
        ["A_Data"] --> ["Quantifiable Metrics"]
        ["B_Judgment"] --> ["Thesis/Claim Paragraphs"]
        ["C_Emphasis"] --> ["Visual Rhythm"]
    end

    subgraph ["Code Entity Space"]
        ["Quantifiable Metrics"] --> ["Metric_Cards"]
        ["Thesis/Claim Paragraphs"] --> ["Section_Heads"]
        ["Visual Rhythm"] --> ["HL_Span"]
    end

    ["Metric_Cards"] --- ["div.metrics in templates"]
    ["Section_Heads"] --- ["h2, h3 in templates"]
    ["HL_Span"] --- ["span.hl { color: var(--brand) }"]

    style ["Metric_Cards"] stroke-width:2px
    style ["Section_Heads"] stroke-width:2px
    style ["HL_Span"] stroke-width:2px
```
Sources: [references/writing.md:64-64](), [references/writing.md:88-88](), [references/writing.md:150-150]()

---

## Document-Specific Strategies

Kami provides specific content frameworks for different archetypes. For full details, see **[Writing Rules by Document Type](#6.1)**.

| Document Type | Primary Goal | Target Metric |
| :--- | :--- | :--- |
| **One-Pager** | 30-second comprehension | 400–600 CN characters / 200-350 EN words [references/writing.md:70-70]() |
| **Long Doc** | Independent chapter thesis | Every chapter opens with a "claim paragraph" [references/writing.md:86-86]() |
| **Letter** | Editorial/Formal tone | Paragraph spacing ≥ 10pt [references/writing.md:107-107]() |
| **Portfolio** | Visual-first outcomes | Every outcome must be quantifiable [references/writing.md:134-134]() |
| **Resume** | Role/Action/Impact triad | Strictly 2 A4 pages [references/writing.md:144-144]() |
| **Equity Report** | Investment Thesis | Parallel logic: Bull/Bear cases [SKILL.md:112-112]() |
| **Changelog** | Release Clarity | tw93/Mole format [SKILL.md:113-113]() |

---

## Editorial Style & Emphasis Rhythm

Kami utilizes a specific "Emphasis Rhythm" to guide the reader's eye without cluttering the page. For technical implementation details, see **[Editorial Style & Emphasis Rhythm](#6.2)**.

### Emphasis Rules
*   **No Bold**: Do not use `font-weight: bold`. It breaks the single-weight design language. Use `<span class="hl">` which applies `color: var(--brand)` (Ink Blue) instead [references/writing.md:182-182]().
*   **Density**: Limit to ≤ 2 emphasized items per line [references/writing.md:173-173]().
*   **Targets**: Only emphasize quantifiable numbers or distinctive phrases; never adjectives [references/writing.md:174-175]().

### Number Formatting Standards
Consistent formatting is required to maintain professional polish:
*   **Thousands**: Use commas (e.g., `5,000+`) [references/writing.md:179-179]().
*   **Percentages**: No space before the symbol (e.g., `90%`) [references/writing.md:180-180]().
*   **Arrows**: Use the `->` character sequence rather than the Unicode `→` in English contexts to avoid rendering inconsistencies [references/writing.md:183-183]().

---

## Editorial Checklist

Before a document is considered "production-ready," it must pass the following audit:

1.  **Jargon Purge**: Remove "leverage," "unlock," or "pioneer" [references/writing.md:195-195]().
2.  **Claim Check**: Does every paragraph's first sentence stand alone as a claim? [references/writing.md:196-196]().
3.  **Emphasis Audit**: Are brand-colored spans limited to numbers and unique phrases? [references/writing.md:199-200]().
4.  **Constraint Check**: Does the page count match the template (e.g., Resume is exactly 2 pages)? [references/writing.md:203-203]().

**Content Validation Pipeline**

```mermaid
graph LR
    ["Draft"] --> ["A_Jargon_Scan"]
    ["A_Jargon_Scan"] --> ["B_Data_Verification"]
    ["B_Data_Verification"] --> ["C_Emphasis_Check"]
    ["C_Emphasis_Check"] --> ["D_Build_Verification"]
    
    subgraph ["scripts/build.py"]
        ["D_Build_Verification"] --> ["CSS Violation Scanner"]
        ["D_Build_Verification"] --> ["Page Count Check"]
    end
```
Sources: [references/writing.md:191-204](), [SKILL.md:102-113]()

---
**Child Pages:**
*   [Writing Rules by Document Type](#6.1)
*   [Editorial Style & Emphasis Rhythm](#6.2)

Sources: [references/writing.md:1-204](), [SKILL.md:1-118](), [references/diagrams.md:9-27]()

---

# Page: Writing Rules by Document Type

# Writing Rules by Document Type

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/templates/changelog-en.html](assets/templates/changelog-en.html)
- [assets/templates/changelog.html](assets/templates/changelog.html)
- [assets/templates/equity-report-en.html](assets/templates/equity-report-en.html)
- [assets/templates/equity-report.html](assets/templates/equity-report.html)
- [references/diagrams.md](references/diagrams.md)
- [references/resume-writing.md](references/resume-writing.md)
- [references/writing.md](references/writing.md)
- [scripts/build.py](scripts/build.py)

</details>



This page defines the content specifications and structural constraints for the primary document archetypes supported by Kami. Each format is governed by a "Content Strategy" that couples layout constraints with specific writing styles to ensure high-density information delivery.

## Core Writing Principles

Regardless of the document type, all Kami content must adhere to four foundational principles defined in the strategy framework:

1.  **Data over Adjectives**: Replace qualitative descriptors (e.g., "significant growth") with specific numbers and deltas [references/writing.md:9-14]().
2.  **Judgment over Execution**: Senior-level writing focuses on "why" a decision was made and what was predicted correctly, rather than just listing tasks [references/writing.md:16-22]().
3.  **Distinctive Phrasing**: Avoid industry clichés (e.g., "digital transformation"). Use unique vocabulary to create memory points [references/writing.md:23-28]().
4.  **Honest Boundaries**: Explicitly attribute collaborators and use magnitudes (e.g., "nearly 10M") if exact numbers are unavailable [references/writing.md:30-34]().

---

## Per-Format Specifications

### 1. One-Pager (Strategy & Executive Report)
The One-Pager is designed for 30-second readability using the McKinsey Pyramid Principle (conclusion first, evidence below) [references/writing.md:60-61]().

*   **Word Count**: 400–600 characters (CN) / 200–350 words (EN) [references/writing.md:70]().
*   **Structure**: Headline (Serif display), Metrics (3-4 cards), Core Argument (1-2 paragraphs), and Roadmap (3-5 bullets) [references/writing.md:62-67]().
*   **Readability**: Every section headline must be able to stand alone as a summary [references/writing.md:71]().
*   **Data Density**: Numbers must comprise at least 30% of the body text [references/writing.md:72]().

### 2. Long Document (White Paper / Technical Report)
Designed for deep dives where chapters can stand as independent essays [references/writing.md:82]().

*   **Thesis Paragraphs**: Every chapter must open with a "claim paragraph" (2-3 sentences) summarizing the argument [references/writing.md:86]().
*   **Visual Rhythm**: Long paragraphs (>5 lines) must be broken up by callouts, quotes, or figures to reduce eye fatigue [references/writing.md:87]().
*   **Emphasis**: Use `<span class="hl">` for key data and conclusions [references/writing.md:88]().
*   **Components**: Includes a cover, TOC, Executive Summary (with 3-5 takeaways), and Appendices [references/writing.md:78-83]().

### 3. Letter (Formal Memo / Statement)
A minimalist, serif-heavy format for serious reading [references/writing.md:92-101]().

*   **Typography**: Uses 11-12pt Serif for an editorial feel [references/writing.md:106]().
*   **Spacing**: Paragraph spacing must be ≥ 10pt [references/writing.md:107]().
*   **Structure**: Letterhead, date (right-aligned), salutation, and 3–5 body paragraphs [references/writing.md:94-101]().

### 4. Portfolio (Project Showcase)
A visual-first format where text supports quantifiable outcomes [references/writing.md:132-134]().

*   **Hierarchy**: Visuals first, text supports [references/writing.md:133]().
*   **Project Rule**: 1–2 pages per project with hero images [references/writing.md:124-128]().
*   **Tech Stack**: Do not list every tech stack; a mono tag row is sufficient [references/writing.md:137]().

### 5. Resume (Professional Profile)
The most constrained format in the Kami ecosystem [references/writing.md:139-141]().

*   **Hard Limits**: Strictly 2 A4 pages [references/writing.md:144](), enforced by `HTML_TARGETS` [scripts/build.py:37-43]().
*   **RAR Triad**: Every project entry must follow the **Role / Action / Impact** structure [references/resume-writing.md:7-33]().
*   **Metrics 4-Card System**: The header must contain 4 cards: 1 for Time, 1 for Scale, and 2 for Results [references/writing.md:158-162]().

### 6. Equity Report (Investment Analysis)
A financial-first format for stock or valuation analysis [assets/templates/equity-report.html:3-5]().

*   **Financial Tables**: Uses `.kami-table.financial` for right-aligned tabular numbers [assets/templates/equity-report.html:234-237]().
*   **Risk Matrix**: Includes a `.risk-grid` and `.analyst-box` for investment judgment [assets/templates/equity-report.html:276-295]().
*   **Visuals**: High-density metrics row followed by SVG chart placeholders [assets/templates/equity-report.html:142-170]().

### 7. Changelog (Release Notes)
Follows the `tw93/Mole` format with parallel EN/CN lists [assets/templates/changelog.html:3-7]().

*   **Structure**: Version header, Breaking Changes (with `.tag.breaking`), Features, and Fixes [assets/templates/changelog.html:209-237]().
*   **Acknowledgements**: Includes a `.thanks` section for contributors [assets/templates/changelog.html:176-193]().

---

## Data Flow: Content to Code Entities

The following diagram maps the natural language requirements defined in `writing.md` to the specific HTML classes and components used in the codebase.

**Writing Strategy to CSS/HTML Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (writing.md)"
        [Data_Over_Adjectives] --> [Metrics_4_Card]
        [Thesis_Paragraphs] --> [Claim_Sentence]
        [Visual_Rhythm] --> [Callouts_Figures]
        [Emphasis_Rhythm] --> [Quantifiable_HL]
    end

    subgraph "Code Entity Space (styles.css / templates)"
        [Metrics_4_Card] -- "implements" --> .metrics["div.metrics"]
        [Claim_Sentence] -- "styles" --> .section-title["h2 / .section-title"]
        [Callouts_Figures] -- "wraps" --> figure_tag["figure > figcaption"]
        [Quantifiable_HL] -- "colors" --> .hl_span["span.hl { color: var(--brand) }"]
    end

    style .hl_span stroke-width:2px
    style .metrics stroke-width:2px
```
Sources: [references/writing.md:9-14](), [references/writing.md:64](), [references/writing.md:88](), [assets/templates/equity-report.html:142-150]()

---

## Document Structure Implementation

Kami enforces structure through a combination of CSS layout rules and the `build.py` verification script.

**Document Archetype Implementation Flow**
```mermaid
graph LR
    [User_Content] --> [Template_Selector]
    
    subgraph "Template Processing"
        [Template_Selector] --> OnePager["one-pager.html (1-page limit)"]
        [Template_Selector] --> Resume["resume.html (2-page limit)"]
        [Template_Selector] --> EquityReport["equity-report.html (3-page limit)"]
    end

    OnePager --> BuildScript["scripts/build.py --verify"]
    Resume --> BuildScript
    EquityReport --> BuildScript

    subgraph "Verification Logic"
        BuildScript --> PageCount["Page Count Check (PdfReader)"]
        BuildScript --> CSSScan["CSS Violation Scanner (--check)"]
        BuildScript --> Metadata["PDF Metadata Injection"]
    end

    PageCount --> PDF["Final PDF (WeasyPrint)"]
```
Sources: [scripts/build.py:31-50](), [scripts/build.py:150-182](), [references/writing.md:144]()

---

## Formatting and Emphasis Rules

Kami uses a strict coupling between layout and content to prevent "AI-slop".

| Element | Rule | Code Implementation |
| :--- | :--- | :--- |
| **Numbers** | Use thousands separators and tabular-nums for financial data [assets/templates/equity-report.html:125](). | `font-variant-numeric: tabular-nums` |
| **Emphasis** | Maximum 2 per line. Never use bold; use `--brand` color [references/resume-writing.md:64-70](). | `<span class="hl">` |
| **RAR Bullets** | Fixed character/word targets for Role/Action/Impact [references/resume-writing.md:11-26](). | Manual audit via Checklist |
| **Paragraphs** | No paragraph should exceed 5 lines [references/writing.md:87](). | CSS `line-height` & Audit |

### Metric Card Selection
For Resumes and One-Pagers, the 4-card system must follow the **1:1:2** rule [references/writing.md:158-162]():
1.  **Time**: 1 card for years of experience or consistency.
2.  **Scale**: 1 card for team size, user count, or scope.
3.  **Results**: 2 cards for quantifiable external proof.

Sources: [references/writing.md:139-163](), [references/resume-writing.md:7-33](), [assets/templates/equity-report.html:234-237]()

---

# Page: Editorial Style & Emphasis Rhythm

# Editorial Style & Emphasis Rhythm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHEATSHEET.md](CHEATSHEET.md)
- [references/design.md](references/design.md)
- [references/diagrams.md](references/diagrams.md)
- [references/writing.md](references/writing.md)

</details>



This page defines the linguistic and visual rhythm standards for Kami documents. It covers the transition from "Natural Language Space" (writing principles) to "Code Entity Space" (CSS classes and HTML structures), focusing on the **Unique Expression** principle, **Honest Boundaries** in data, and the strict **Highlight Rhythm** enforced through specific design tokens.

## 1. Core Writing Principles

Kami moves away from generic industry jargon to favor precision and personal judgment. This strategy is codified in the content strategy guidelines to ensure documents feel like "literature, not a dashboard" [references/design.md:5-7]().

### 1.1 Unique Expression vs. Jargon
Authors must avoid "industry clichés" and "AI-slop" that dilute the authority of the document [references/writing.md:23-28]().
- **Avoid**: "Embrace the AI era," "Digital transformation paradigms," "Leverage," "Unlock" [references/writing.md:25-25]().
- **Adopt**: Say it in your own words; a line you invented beats a line borrowed from an earnings call [references/writing.md:27-28]().

### 1.2 Honest Boundaries & Precision
Data precision must reflect actual knowledge. If the exact number is unknown, write a vague but honest magnitude rather than inventing false precision [references/writing.md:30-34]().

| Scenario | Preferred Format | Prohibited Format |
| :--- | :--- | :--- |
| Large Numbers | `5,000+` (with comma separator) | `5000+` |
| Uncertain Values | `~$10M` or "Magnitude of millions" | `9,876,543` (False precision) |
| Percentages | `90%` (No space before %) | `90 %` |
| Dates (Tight space) | `2026.04` | `April 2026` |
| Conflicts | List the conflict and ask the user | Choosing one arbitrarily |

**Sources:** [references/writing.md:30-43](), [references/design.md:132-135]()

---

## 2. High-light Rhythm Implementation

The visual rhythm of a Kami document is controlled by the frequency and styling of emphasized text. This is a technical constraint designed to prevent "visual noise" and maintain the single-weight Serif authority [references/design.md:5-7]().

### 2.1 The Emphasis Constraint
- **Quantity**: Maximum of **2 emphases per line** to maintain readability [references/writing.md:88-88]().
- **Target**: Only **quantifiable numbers** or **distinctive phrases** should be highlighted [references/writing.md:88-88]().
- **Prohibition**: Never highlight generic adjectives or industry buzzwords [references/writing.md:25-26]().

### 2.2 Technical Implementation: Color over Weight
Kami prohibits the use of `font-weight: bold` (700) or `font-style: italic` for emphasis [references/design.md:15-20](). Instead, emphasis is achieved using the `--brand` color token applied to a specific span.

**Emphasis Data Flow:**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Writer identifies Key Metric/Phrase"]
    end

    subgraph "Code Entity Space"
        B["HTML: <span class='hl'>...</span>"]
        C["CSS: .hl { color: var(--brand); }"]
        D["Design Token: --brand (#1B365D)"]
        E["Design Token: --brand-tint (#EEF2F7)"]
    end

    A --> B
    B --> C
    C --> D
    B -.->|"Optional Background"| E
    
    style B stroke-width:2px
    style C stroke-width:2px
```

**Sources:** [references/design.md:15-20](), [references/design.md:32-35](), [references/writing.md:88-88]()

---

## 3. Visual & Textual Association

The following diagram maps the editorial requirements to the specific CSS and HTML entities used within the Kami repository to enforce the "Nine Iron Rules" [references/design.md:9-20]().

**System Entity Mapping: Editorial to Code**
```mermaid
graph LR
    subgraph "Editorial Requirement"
        R1["Highlight Rhythm"]
        R2["Single Weight Serif"]
        R3["Warm Tone Constraint"]
        R4["No Italics"]
    end

    subgraph "Code Entity (CSS/HTML)"
        E1["span.hl"]
        E2["font-weight: 500"]
        E3["--near-black (#141413)"]
        E4["--brand (#1B365D)"]
        E5["font-style: normal !important"]
    end

    R1 -- "Enforced by" --> E1
    R1 -- "Uses" --> E4
    R2 -- "Fixed in" --> E2
    R3 -- "Applied to" --> E3
    R4 -- "Global rule" --> E5

    E1 -- "Color mapping" --> E4
```

**Sources:** [references/design.md:32-33](), [references/design.md:54-55](), [references/design.md:149-151](), [references/design.md:20-20]()

---

## 4. Writing Checklist (Pre-Delivery Audit)

Before any document is finalized or passed to the `build.py` pipeline, it must pass the following audit to ensure compliance with the Kami quality bar [references/writing.md:165-168]().

1.  **Jargon Purge**: Remove "leverage," "pioneer," "empower," and other "slop" [references/writing.md:23-28]().
2.  **Claim Verification**: Does every chapter/section open with a "claim paragraph" (2-3 sentences summarizing the argument)? [references/writing.md:86-86]().
3.  **Data Integrity**: Are all numbers verifiable? If only the magnitude is known, is it written as such rather than faked? [references/writing.md:40-43]().
4.  **Emphasis Audit**:
    - Are there ≤ 2 highlights per line? [references/writing.md:88-88]()
    - Is `font-weight: bold` absent in favor of `500` weight or `--brand` color? [references/design.md:15-15]()
    - Are highlights strictly numbers or unique phrases? [references/writing.md:88-88]()
5.  **Structural Uniformity**: Are long paragraphs (>5 lines) broken up by callouts, quotes, or figures? [references/writing.md:87-87]().
6.  **Page Count Contract**:
    - **Resume**: Strictly 2 pages [references/writing.md:144-144]().
    - **One-Pager**: 400–600 characters (CN) / 200-350 words (EN) [references/writing.md:70-70]().
    - **Long Doc**: 7±2 pages [references/writing.md:76-76]().

**Sources:** [references/writing.md:165-178](), [references/writing.md:70-90](), [references/design.md:9-20]()

---

# Page: Demo Gallery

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

# Page: Document Demos (Resume, Equity Report, Portfolio)

# Document Demos (Resume, Equity Report, Portfolio)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/demos/demo-kaku.html](assets/demos/demo-kaku.html)
- [assets/demos/demo-kaku.pdf](assets/demos/demo-kaku.pdf)
- [assets/demos/demo-kaku.png](assets/demos/demo-kaku.png)
- [assets/demos/demo-musk-resume.html](assets/demos/demo-musk-resume.html)
- [assets/demos/demo-musk-resume.pdf](assets/demos/demo-musk-resume.pdf)
- [assets/demos/demo-tesla.html](assets/demos/demo-tesla.html)
- [assets/demos/demo-tesla.pdf](assets/demos/demo-tesla.pdf)
- [assets/demos/equity-report-en.png](assets/demos/equity-report-en.png)

</details>



This page provides a technical breakdown of the reference demonstrations bundled with Kami. These demos serve as both a visual showcase of the Design System and as functional boilerplate for generating high-quality PDFs using the Kami build pipeline.

## Overview of Bundled Demos

Kami includes three primary document demos located in `assets/demos/`. Each demo targets a specific use case, layout constraint, and content density requirement.

| Demo Name | File Path | Target Format | Key Characteristics |
| :--- | :--- | :--- | :--- |
| **Elon Musk Resume** | `demo-musk-resume.html` | Resume (2-Page) | Role/Action/Result triad, 4-card metrics, timeline. |
| **Tesla Q1 2026 Report** | `demo-tesla.html` | Equity Report | Financial metrics, ticker header, risk matrix, CJK support. |
| **Kaku Portfolio** | `demo-kaku.html` | Portfolio (7-Page) | Visual-first, terminal aesthetic, JP/CJK path. |

Sources: `assets/demos/demo-musk-resume.html` [1-5](), `assets/demos/demo-tesla.html` [1-13](), `assets/demos/demo-kaku.html` [1-6]()

---

## 1. Resume Demo (demo-musk-resume)

The `demo-musk-resume.html` demonstrates the strict 2-page Resume format. It utilizes the `Charter` and `Palatino` typography stacks to create a professional, high-density information environment.

### Implementation Details
- **Page Logic**: Uses `@page` with an 11mm/13mm margin profile [assets/demos/demo-musk-resume.html:9-13]().
- **Metrics System**: Implements the `.metrics` flex container with `.metric-value` and `.metric-label` pairs to highlight quantifiable achievements [assets/demos/demo-musk-resume.html:97-121]().
- **Project Structure**: Uses a `display: table` layout for project bullet points to ensure precise alignment between labels (e.g., "ROLE", "RESULT") and content text [assets/demos/demo-musk-resume.html:193-206]().
- **Open Source Grid**: Showcases a two-column `.os-grid` with dotted borders for repository lists [assets/demos/demo-musk-resume.html:222-247]().

### Data Flow & Layout
The layout is designed to prevent orphans and widows in a print context using `break-inside: avoid` on timeline steps and project blocks [assets/demos/demo-musk-resume.html:152-152](), [assets/demos/demo-musk-resume.html:172-172]().

**Resume Layout Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Personal Brand"]
        B["Key Metrics"]
        C["Work History"]
        D["OS Projects"]
    end

    subgraph "Code Entity Space (demo-musk-resume.html)"
        A1[".header > .name"]
        B1[".metrics > .metric"]
        C1[".timeline > .tl-step"]
        C2[".project > .proj-row"]
        D1[".os-grid > .os-item"]
    end

    A --> A1
    B --> B1
    C --> C1
    C --> C2
    D --> D1
```
Sources: `assets/demos/demo-musk-resume.html` [54-75](), [97-105](), [151-152](), [193-194](), [222-227]()

---

## 2. Equity Report Demo (demo-tesla)

The `demo-tesla.html` illustrates the "Equity Report" pattern, a specialized financial analysis format. It showcases CJK (Chinese) typesetting and financial data presentation.

### Design Patterns
- **Ticker Header**: Uses `.report-header` with a `.ticker-block` and `.price-block` to display market data (Price, Change, Date) [assets/demos/demo-tesla.html:79-132]().
- **Financial Table**: Implements `table.financial` with `font-variant-numeric: tabular-nums` to ensure decimal alignment in balance sheets [assets/demos/demo-tesla.html:212-213]().
- **Risk Matrix**: Uses a `.risk-grid` (2-column grid) with `.risk-item` cards to categorize qualitative threats [assets/demos/demo-tesla.html:240-262]().
- **Analyst Box**: A contained `.analyst-box` for summary judgments and price targets [assets/demos/demo-tesla.html:265-270]().

### Implementation Constraints
- **CJK Typography**: Loads `TsangerJinKai02` via `@font-face` for high-fidelity Chinese serif rendering [assets/demos/demo-tesla.html:15-28]().
- **Page Numbering**: Uses CSS Counters in the `@bottom-center` margin box for automated "Page X of Y" styling [assets/demos/demo-tesla.html:35-41]().

Sources: `assets/demos/demo-tesla.html` [15-28](), [35-41](), [79-87](), [212-212](), [240-245]()

---

## 3. Portfolio Demo (demo-kaku)

`demo-kaku.html` showcases the Portfolio archetype. It is a multi-page, visual-heavy document designed for technical project case studies, specifically targeting Japanese (`lang="ja"`) typesetting.

### Structure & Flow
1.  **Cover Page**: A full-bleed (`margin: 0`) first page with high-impact typography (`.cover-name` at 64pt) [assets/demos/demo-kaku.html:32-34](), [assets/demos/demo-kaku.html:97-104]().
2.  **Feature Cards**: A `.feature-grid` (2-column) using `.feature-card` elements to describe technical capabilities [assets/demos/demo-kaku.html:168-180]().
3.  **Performance Comparison**: Uses `.perf-table` to contrast technical benchmarks (e.g., Kaku vs. iTerm2) [assets/demos/demo-kaku.html:229-257]().
4.  **Installation Guide**: A `.install-steps` section using large brand-colored numbers (`.install-num`) for process flow [assets/demos/demo-kaku.html:259-287]().

### Technical Features
- **Japanese Serif Stack**: Defines `--jp-serif` with fallbacks for YuMincho, Hiragino, and Noto Serif [assets/demos/demo-kaku.html:50-51]().
- **Terminal Aesthetic**: Uses `code` blocks with `.tag-bg` and `--brand` colors to maintain a developer-centric visual theme [assets/demos/demo-kaku.html:67-74]().

**Portfolio Component Mapping**

```mermaid
graph LR
    subgraph "Natural Language Space"
        I1["Project Identity"]
        I2["Feature Highlights"]
        I3["Benchmark Data"]
        I4["Step-by-Step Guide"]
    end

    subgraph "Code Entity Space (demo-kaku.html)"
        C1[".cover > .cover-name"]
        C2[".feature-grid > .feature-card"]
        C3[".perf-table"]
        C4[".install-step > .install-num"]
    end

    subgraph "Rendering Output"
        R1["Portfolio PDF"]
    end

    I1 --> C1
    I2 --> C2
    I3 --> C3
    I4 --> C4
    C1 & C2 & C3 & C4 --> R1
```
Sources: `assets/demos/demo-kaku.html` [77-104](), [168-180](), [229-232](), [262-275]()

---

## Usage as Starting Points

These demos are intended to be copied and modified. To create a new document based on a demo:

1.  **Duplicate** the desired `.html` file in `assets/demos/`.
2.  **Modify Content**: Replace the placeholder text while maintaining the class structure (e.g., keep `.metric` inside `.metrics`).
3.  **Run Build**: Use the Kami build script to generate the PDF and verify page counts.

```bash
# Example: Generating the Tesla demo PDF via CLI
python3 scripts/build.py --single assets/demos/demo-tesla.html
```

Sources: `assets/demos/demo-tesla.html` [1-5]()

---

# Page: Agent Slides Demo

# Agent Slides Demo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/demos/demo-agent-slides.html](assets/demos/demo-agent-slides.html)
- [assets/demos/demo-agent-slides.pdf](assets/demos/demo-agent-slides.pdf)
- [assets/demos/demo-agent-slides.png](assets/demos/demo-agent-slides.png)

</details>



The **Agent Slides Demo** (`demo-agent-slides.html`) is a technical showcase within the Kami framework. It serves a dual purpose: it provides a deep-dive presentation on **Agent Engineering** (distilled from "Things You Don't Know About Agents") while simultaneously demonstrating the full capabilities of the Kami HTML slide system [assets/demos/demo-agent-slides.html:2-7]().

## Presentation Architecture

The demo utilizes a fixed-layout approach optimized for high-fidelity technical presentations. It is configured for **A4 Landscape** output [assets/demos/demo-agent-slides.html:17-21]().

### Visual Specification
The slide deck implements the core Kami design tokens, utilizing a specific color palette and typography stack to maintain a "Parchment and Ink" aesthetic.

| Token | Value | Role |
| :--- | :--- | :--- |
| `--parchment` | `#f5f4ed` | Primary slide background [assets/demos/demo-agent-slides.html:26]() |
| `--brand` | `#1B365D` | Accent color for highlights and diagrams [assets/demos/demo-agent-slides.html:32]() |
| `--serif` | Charter, Georgia, Palatino | Primary body and title font [assets/demos/demo-agent-slides.html:36]() |
| `--mono` | JetBrains Mono | Metadata, page numbers, and code [assets/demos/demo-agent-slides.html:38]() |

### Layout Classes
The demo showcases several specialized CSS classes for slide content:
*   `.slide`: The base container with `297mm` x `210mm` dimensions and `break-after: page` for PDF generation [assets/demos/demo-agent-slides.html:46-55]().
*   `.body-grid`: A two-column layout for balancing text and diagrams [assets/demos/demo-agent-slides.html:153-157]().
*   `.claim`: Large-format serif text used for high-impact technical statements [assets/demos/demo-agent-slides.html:163-169]().
*   `.metrics`: A horizontal flex container for quantitative data points [assets/demos/demo-agent-slides.html:206-212]().
*   `.code-card`: A specialized container for code snippets with ivory background and mono font [assets/demos/demo-agent-slides.html:269-280]().

**Sources:** [assets/demos/demo-agent-slides.html:17-55](), [assets/demos/demo-agent-slides.html:153-283]()

---

## Technical Content: Agent Engineering

The demo explores the transition from simple LLM wrappers to sophisticated **Agentic Systems**. It details the structural requirements for building reliable autonomous software.

### The Agent Loop (PLAN/ACT/OBSERVE/REFLECT)
The demo defines the fundamental execution cycle of an agent. Unlike a linear prompt-response, the Agent Loop is iterative, requiring a feedback mechanism where the agent observes the environment's response to its actions before reflecting and planning the next step.

### Memory Tiers
The presentation categorizes agent memory into four distinct technical tiers:
1.  **Working Memory**: The current context window (Short-term).
2.  **Procedural Memory**: Hard-coded skills, tools, and system prompts.
3.  **Episodic Memory**: History of past interactions and successful "trajectories."
4.  **Semantic Memory**: Long-term knowledge base (RAG/Vector DB).

### The Harness Concept & ACI
A key technical concept introduced is the **Agent Harness**. This refers to the "sandbox" or environment where the agent operates. It emphasizes **ACI (Agent-Computer Interface)**—designing APIs and documentation specifically for machine consumption (e.g., JSON-heavy, strictly typed) rather than human readability.

---

## Data Flow & Implementation

The following diagram bridges the conceptual "Natural Language Space" of the presentation with the "Code Entity Space" of the Kami slide framework.

### Slide Structure Mapping
Title: Mapping Content to CSS Entities
```mermaid
graph TD
    subgraph "Natural Language Space (Content)"
        A["Title & Subtitle"]
        B["Key Argument / Thesis"]
        C["Technical Bullet Points"]
        D["Quantitative Data"]
        E["Code Snippets"]
    end

    subgraph "Code Entity Space (HTML/CSS)"
        A --> F[".cover h1" & ".cover .sub"]
        B --> G[".claim"]
        C --> H["ul.pts li"]
        D --> I[".metric .v" & ".metric .l"]
        E --> J[".code-card"]
    end

    F -.-> K["assets/demos/demo-agent-slides.html:104-119"]
    G -.-> L["assets/demos/demo-agent-slides.html:163-170"]
    H -.-> M["assets/demos/demo-agent-slides.html:175-190"]
    I -.-> N["assets/demos/demo-agent-slides.html:219-233"]
    J -.-> O["assets/demos/demo-agent-slides.html:269-283"]
```
**Sources:** [assets/demos/demo-agent-slides.html:104-283]()

### Component Interaction Diagram
This diagram illustrates how the CSS components interact to form a single slide page.

Title: Component Layout Hierarchy
```mermaid
graph LR
    subgraph "Slide Container [.slide]"
        Header[".slide-head"]
        Content[".body-grid"]
        Footer["Footer Elements"]
    end

    Header --> Title[".slide-title"]
    Header --> Eyebrow[".eyebrow"]
    
    Content --> LeftCol["Text / .claim"]
    Content --> RightCol[".diagram-col"]
    Content --> Metrics[".metrics"]
    
    Footer --> PageNum[".page-num"]
    Footer --> Mark[".footer-mark"]

    style Header stroke-dasharray: 5 5
    style Content stroke-dasharray: 5 5
    style Footer stroke-dasharray: 5 5
```
**Sources:** [assets/demos/demo-agent-slides.html:46-86](), [assets/demos/demo-agent-slides.html:135-157](), [assets/demos/demo-agent-slides.html:206-242]()

---

## Critical Concepts Covered

### Context Rot & Layered Loading
The demo discusses the technical challenge of **Context Rot**—where the agent loses focus or performance degrades as the conversation history grows. It proposes **Layered Loading** (dynamically loading only relevant fragments of memory or tool definitions) as a mitigation strategy to keep the prompt concise.

### The "Nine Iron Rules" in Practice
While the content is about agents, the file itself adheres to the Kami "Nine Iron Rules" for design:
*   **No Bold**: Emphases use the `.hl` class which applies `--brand` color instead of `font-weight: bold` [assets/demos/demo-agent-slides.html:170](), [assets/demos/demo-agent-slides.html:190]().
*   **Fixed Typography**: Strictly uses the defined serif/sans/mono stacks [assets/demos/demo-agent-slides.html:36-38]().
*   **Grid Alignment**: Uses a grid-based layout for covers (`grid-template-columns: 1fr 1fr`) and content slides to ensure visual stability [assets/demos/demo-agent-slides.html:90-92]().
*   **Minimalist Decoration**: Replaces heavy borders with a single brand-colored left bar in `.callout` [assets/demos/demo-agent-slides.html:193-196]().

**Sources:** [assets/demos/demo-agent-slides.html:25-39](), [assets/demos/demo-agent-slides.html:90-92](), [assets/demos/demo-agent-slides.html:170-203]()

---

# Page: Glossary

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