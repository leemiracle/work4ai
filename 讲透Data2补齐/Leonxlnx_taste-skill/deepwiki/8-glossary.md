<!-- source: DeepWiki mcp.deepwiki.com · repo Leonxlnx/taste-skill · page 8 Glossary · fetched 2026-11-22 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [skills/taste-skill/SKILL.md](skills/taste-skill/SKILL.md)

</details>



This glossary defines the codebase-specific terms, architectural patterns, design standards, and domain-specific jargon used across the `taste-skill` repository. It serves as a comprehensive technical reference for developers and AI agents implementing the "Taste Standard" in `tasteskill 2.5.0`.

Sources: [CHANGELOG.md:1-27](), [skills/taste-skill/SKILL.md:1-12]()

---

## 1. Core Concepts & Directives

### Slop & Tells
*   **slop**: Generic, uninspired, predictable, or AI-generated UI patterns that lack human-authored design nuance. `taste-skill` is explicitly built to eliminate slop by enforcing strict layout, typography, and content constraints [README.md:61-62]().
*   **tells**: Specific design patterns or visual clichés that betray AI generation (e.g., em-dashes `—` in copy, pure black backgrounds, generic section numbering eyebrows like `01 / FEATURES`, monospace labels, or unmotivated gradients). The consistency checker flags these automatically [CHANGELOG.md:18](), [skills/taste-skill/SKILL.md:1-12]().

### Architectural Standards
*   **house rules**: The nine non-negotiable architectural mandates defined in `SKILL.md` (e.g., no image captions, never an empty ground, one section per screen, equal edges, hover micro-animations, real photographs, real full-colour icons, effect restrictions, and sanitized address/contact rules) [skills/taste-skill/SKILL.md:23-47]().
*   **one page system**: The shared foundational architecture (`starter.html`, `system.css`, `system.js`, and `assets/layout/`) that every build originates from, ensuring structural consistency instead of open-ended layout generation [CHANGELOG.md:13](), [README.md:123-126]().
*   **one section per screen**: The layout contract requiring the hero to fill the first screen alone, and every subsequent body section and `footer.closing` to occupy exactly one or two full screens at `1440x900` without neighbour tiles peeking in [CHANGELOG.md:13](), [skills/taste-skill/SKILL.md:29-31]().
*   **equal edges**: The strict constraint ensuring left and right content margins align uniformly across every section on the page [CHANGELOG.md:13](), [skills/taste-skill/SKILL.md:32-32]().

### Classification Taxonomy
*   **business kind**: The core classification of the client's commercial domain (`software`, `gaming`, `tech`, `product`, `service`, or `place`) which drives the routing, layout plans, and feature availability [skills/taste-skill/SKILL.md:48-64]().
*   **page type**: The semantic classification declared on `<html data-type>` and `<meta name="page-type">` (e.g., `software`, `product`, `service`, `place`) used by dealer scripts and validators [skills/taste-skill/SKILL.md:50-54]().
*   **site-kind**: The broader technical site category declared via `<meta name="site-kind">` (either `software`, `gaming`, `tech`, or `other`), which dictates whether shader grounds, advanced WebGL effects, and scroll scenes are permitted [CHANGELOG.md:14](), [skills/taste-skill/SKILL.md:50-54]().

### Diagram: Natural Language Space to Code Entity Space (Business Kind & Routing)
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Prompt["User Prompt: 'Build a boutique coffee shop website'"]
        Inference["Inference: Business is local, physical store"]
    end

    subgraph "CodeEntitySpace"
        BK["business-kind: place"]
        MetaDecl["HTML Meta: data-type='place', site-kind='other'"]
        Dealer["Dealer Execution: scripts/start.mjs --page place"]
        Rules["Constraint Enforcement: Zero WebGL, Zero Shaders, Photographs Lead"]

        BK --> MetaDecl
        MetaDecl --> Dealer
        Dealer --> Rules
    end

    Prompt --> Inference
    Inference --> BK
```
Sources: [CHANGELOG.md:13-14](), [skills/taste-skill/SKILL.md:48-71]()

---

## 2. Engine & Mechanics

### Generation & Dealing
*   **dealing**: The automated programmatic selection and assignment of design tokens, palettes, typography pairings, hero layouts, grounds, and moments by CLI scripts (such as `scripts/start.mjs` and `assets/layout/deal.mjs`) [CHANGELOG.md:13](), [CHANGELOG.md:17]().
*   **hero layout**: One of the eleven tested hero configurations (`split`, `centred`, `product`, `photo`, `place`, `collage`, `editorial`, `word`, `film`, `statement`, `triptych`) dealt into the hero section and verified against max-headline stress tests [CHANGELOG.md:13]().

### Visual Assets & Grounds
*   **ground**: The background surface or canvas styling beneath content. `assets/backgrounds/` provides contrast-verified CSS grounds, governed by the rule that an empty ground is never shipped [CHANGELOG.md:17](), [skills/taste-skill/SKILL.md:29-29]().
*   **effect**: A WebGL or advanced CSS shader background (e.g., `ascii-shade`, `aurora-curtains`, `caustics`) sourced from `assets/effects/`. Restricted strictly to tech, gaming, and software pages under a strict WebGL context cap [CHANGELOG.md:14]().
*   **moment**: A micro-interaction or scroll-driven animation module (e.g., `headline-arrives`, `counter-rolls`, `cursor-spotlight`) managed by `assets/moments/` and dealt per page kind [CHANGELOG.md:14](), [CHANGELOG.md:17]().
*   **scene**: A complex, pinned GSAP ScrollTrigger stage (e.g., `descend-through-weather`, `fly-into-the-shape`, `powers-of-ten-pullback`) housed under `assets/scenes/` for award-site visual narratives [CHANGELOG.md:14]().
*   **object/product render**: A studio still or 3D render generated from a JSON parts spec (`assets/objects/product-render`) used as a primary visual when a physical hardware product lacks photographs [CHANGELOG.md:19]().
*   **app-frame**: A full-width software interface container (`assets/ui/`) featuring an app window with a list pane and active view (e.g., diff reviews, inbox threads) used on software pages [CHANGELOG.md:22]().

Sources: [CHANGELOG.md:13-22](), [skills/taste-skill/SKILL.md:48-71]()

---

## 3. Components & UI Elements

### Component Architecture
*   **fx component**: An interactive modular widget (`assets/components/`) such as an avatar, band, bars, chart, feature card, globe, headline, icon tiles, logos, map, pricing, or tabs, each containing its own component markup, styling, and metadata [CHANGELOG.md:15]().
*   **UI fragment**: A real product interface mockup (`assets/ui/`) representing functional software widgets (chat streams, diff reviews, pipeline boards, terminal runs, calendars) [CHANGELOG.md:15]().
*   **lit feature card**: A structured container panel (`assets/ui/cards.css`, `assets/ui/ui.js`) used to stage UI fragments with clean borders, headers, and micro-interactions [CHANGELOG.md:15]().

Sources: [CHANGELOG.md:15]()

---

## 4. Verification & Runtime Configuration

### Quality Assurance & Auditing
*   **consistency check FAIL/WARN/PASS**: The binary and graded outcomes produced by `scripts/consistency.mjs`, which runs over 100 headless Chrome checks across viewports `1440`, `1024`, `820`, `768`, and `390` to audit visual emptiness, GLSL syntax, WCAG contrast, grid alignment, and rule compliance [CHANGELOG.md:18]().
*   **WebGL context cap**: The hard architectural limit capping active WebGL contexts at a maximum of four simultaneously across a page to prevent browser context exhaustion [CHANGELOG.md:14]().
*   **reduced motion**: The accessibility fallback state where complex animations, scroll scenes, and shader loops are disabled or degraded to simple colour transitions in compliance with `prefers-reduced-motion` [CHANGELOG.md:14](), [CHANGELOG.md:23]().

### Distribution & Metadata
*   **install name**: The unique identifier (`design-taste-frontend`) used by agent package managers (`npx skills add`, Claude Code, and Codex plugin marketplaces) to reference and install the skill [README.md:81](), [README.md:95]().
*   **skill frontmatter**: The YAML block at the top of `SKILL.md` defining the skill name, description, and operational boundaries for coding agents [skills/taste-skill/SKILL.md:1-12]().

### Diagram: Verification Pipeline (`consistency.mjs`)
```mermaid
graph TD
    subgraph "ExecutionSpace"
    LocalServer["Local HTTP Server"]
    HeadlessChrome["Headless Chrome (CDP)"]
    Auditor["scripts/consistency.mjs"]
    end

    subgraph "EvaluationSpace"
    Viewports["Viewports: 1440, 1024, 820, 768, 390"]
    Checks["100+ Audits: Emptiness, GLSL, Contrast, Grid, Edges"]
    Result{{"Outcome"}}
    end

    subgraph "ReportSpace"
    PASS["PASS: Zero Violations"]
    WARN["WARN: Non-Critical Flag"]
    FAIL["FAIL: Build Rejected / Exit 1"]
    end

    LocalServer --> HeadlessChrome
    HeadlessChrome --> Auditor
    Auditor --> Viewports
    Viewports --> Checks
    Checks --> Result
    Result --> PASS
    Result --> WARN
    Result --> FAIL
```
Sources: [CHANGELOG.md:18]()

---

## Summary Glossary Table

| Term | Category | Definition | Code Pointer |
| :--- | :--- | :--- | :--- |
| **slop** | Core Concept | Generic, predictable AI-generated UI patterns. | [README.md:61-62]() |
| **tells** | Core Concept | Visual markers betraying AI generation (em-dashes, pure black, `01` eyebrows). | [skills/taste-skill/SKILL.md:1-12]() |
| **house rules** | Core Concept | The nine non-negotiable architectural mandates in `SKILL.md`. | [skills/taste-skill/SKILL.md:23-47]() |
| **business kind** | Taxonomy | Commercial domain classification (`software`, `gaming`, `tech`, `product`, `service`, `place`). | [skills/taste-skill/SKILL.md:48-64]() |
| **page type** | Taxonomy | Semantic classification declared on `<html data-type>` and meta tags. | [skills/taste-skill/SKILL.md:50-54]() |
| **site-kind** | Taxonomy | Technical site category determining effect eligibility (`software`, `gaming`, `tech`, `other`). | [skills/taste-skill/SKILL.md:50-54]() |
| **one page system** | Architecture | Shared foundation (`starter.html`, `system.css`, `system.js`) for all builds. | [CHANGELOG.md:13]() |
| **one section per screen** | Layout Contract | Hero on first screen; sections exactly 1–2 screens tall at `1440x900`. | [skills/taste-skill/SKILL.md:29-31]() |
| **equal edges** | Layout Contract | Uniform left and right content margins across all page sections. | [skills/taste-skill/SKILL.md:32-32]() |
| **dealing** | Engine | Programmatic assignment of tokens, palettes, fonts, and layouts by CLI scripts. | [CHANGELOG.md:13](), [CHANGELOG.md:17]() |
| **hero layout** | Engine | One of eleven tested hero configurations (`split`, `centred`, `product`, etc.). | [CHANGELOG.md:13]() |
| **ground** | Visual Asset | Contrast-verified background surface beneath content (`assets/backgrounds/`). | [CHANGELOG.md:17]() |
| **effect** | Engine | WebGL/CSS shader background restricted to tech/gaming/software pages. | [CHANGELOG.md:14]() |
| **moment** | Engine | Micro-interaction or scroll-driven animation module (`assets/moments/`). | [CHANGELOG.md:14]() |
| **scene** | Engine | Pinned GSAP ScrollTrigger stage for award-site visual narratives (`assets/scenes/`). | [CHANGELOG.md:14]() |
| **object/product render** | Visual Asset | Studio still or 3D render generated from JSON parts spec (`assets/objects/`). | [CHANGELOG.md:19]() |
| **app-frame** | Architecture | Full-width software interface container with list pane and active view. | [CHANGELOG.md:22]() |
| **fx component** | Component | Modular interactive widget (`assets/components/`) with markup, CSS, and JS. | [CHANGELOG.md:15]() |
| **UI fragment** | Component | Real product interface mockup (`assets/ui/`) representing functional software widgets. | [CHANGELOG.md:15]() |
| **lit feature card** | Component | Structured container panel (`assets/ui/cards.css`) staging UI fragments. | [CHANGELOG.md:15]() |
| **consistency check** | Verification | Automated headless browser audit (`scripts/consistency.mjs`) enforcing 100+ rules. | [CHANGELOG.md:18]() |
| **WebGL context cap** | Runtime | Hard architectural limit capping active WebGL contexts at four simultaneously. | [CHANGELOG.md:14]() |
| **reduced motion** | Accessibility | Fallback state degrading complex animations and shaders under `prefers-reduced-motion`. | [CHANGELOG.md:14](), [CHANGELOG.md:23]() |
| **install name** | Distribution | Unique identifier (`design-taste-frontend`) for agent package manager installations. | [README.md:81]() |
| **skill frontmatter** | Distribution | YAML configuration block at the top of `SKILL.md` defining agent instructions. | [skills/taste-skill/SKILL.md:1-12]() |

Sources: [README.md:61-81](), [CHANGELOG.md:13-23](), [skills/taste-skill/SKILL.md:1-64]()