<!-- source: DeepWiki mcp.deepwiki.com · repo Leonxlnx/taste-skill · page 2 Core Design Doctrine · fetched 2026-11-19 -->

# Core Design Doctrine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [skills/taste-skill/SKILL.md](skills/taste-skill/SKILL.md)

</details>



Overview of the 'Taste Standard' — the shared engineering and aesthetic framework behind every skill in the `taste-skill` repository. The Taste Standard provides a rigorous framework designed to override statistical biases inherent in Large Language Models (LLMs), moving away from generic templates ("slop") toward curated, agency-tier web design at the level of `figma.com` and `x.ai` [skills/taste-skill/SKILL.md:4-18]().

This parent page summarizes the core pillars of the design doctrine and links to its detailed child pages:
- [House Rules & Anti-Patterns](#2.1) — The nine house rules in `SKILL.md` and banned generic-AI patterns enforced by the consistency auditor [skills/taste-skill/SKILL.md:23-47]().
- [Business Kinds & Page Plans](#2.2) — The kind-of-business routing table and per-kind section orders from `references/sections.md` [skills/taste-skill/SKILL.md:48-73]().
- [Typography, Colour & Copy Standards](#2.3) — Google Fonts pairings, palettes from `library/type.json` and `library/palettes.json`, `:root` tokens in `system.css`, and copy constraints [skills/taste-skill/CHANGELOG.md:1-20]().
- [Motion & Micro-Interaction System](#2.4) — The motion layer in `assets/motion/` (`motion.css`, `motion.js`, `meta.json`) and `references/motion.md` [skills/taste-skill/assets/motion/meta.json:1-15]().

Sources: [skills/taste-skill/SKILL.md:4-22](), [skills/taste-skill/CHANGELOG.md:1-25]()

---

## House Rules & Anti-Patterns

The Taste Standard is anchored by nine inviolable house rules defined in `SKILL.md` that dictate structural, visual, and operational constraints [skills/taste-skill/SKILL.md:23-47](). These rules prevent common AI generation defects—such as image captions, empty grounds, multi-section screens, misaligned edges, excessive tilt, and missing brand markers. Banned generic-AI patterns (or "tells") are actively checked by validation scripts [skills/taste-skill/scripts/consistency.mjs:1-50]().

For detailed rules, banned device categories, and proper alternatives, see [House Rules & Anti-Patterns](#2.1).

**Diagram: Natural Language Rules to Code Verification**
```mermaid
graph TD
    subgraph "Natural Language Space"
        N1[""Taste Standard Doctrine""]
        N2[""Nine House Rules""]
    end

    subgraph "Code Entity Space"
        C1[""SKILL.md""] -->|Encodes| R1[""House Rules 1-9""]
        C2[""consistency.mjs""] -->|AuditsVia| R2[""Real-Browser Validation""]
    end

    N1 -->|MandatedBy| C1
    N2 -->|VerifiedBy| C2
```
Sources: [skills/taste-skill/SKILL.md:23-47](), [skills/taste-skill/scripts/consistency.mjs:1-60]()

---

## Business Kinds & Page Plans

Every build starts by classifying the client's business into one of six core kinds: `software`, `gaming`, `tech`, `product`, `service`, or `place` [skills/taste-skill/SKILL.md:48-64](). This classification dictates page routing, metadata declaration (`<html data-type>`, `<meta name="site-kind">`), and the deterministic section order defined in `references/sections.md` [skills/taste-skill/SKILL.md:50-55]().

For detailed breakdowns of routing tables, metadata requirements, and per-kind page plans, see [Business Kinds & Page Plans](#2.2).

Sources: [skills/taste-skill/SKILL.md:48-74]()

---

## Typography, Colour & Copy Standards

Design-system laws combine curated Google Fonts pairings and color palettes dealt via `scripts/start.mjs` from `library/type.json` and `library/palettes.json` [skills/taste-skill/README.md:123-127](). Tokens are injected into the system stylesheet (`system.css`), establishing consistent fluid scales, tonal surface steps, and low-chroma styling. Copy constraints limit word counts per screen to ensure clarity and professional tone (`references/copy.md`) [skills/taste-skill/SKILL.md:100-102]().

For concrete type scales, palette proportions, contrast rules, and copy limits, see [Typography, Colour & Copy Standards](#2.3).

Sources: [skills/taste-skill/README.md:123-127](), [skills/taste-skill/SKILL.md:100-102]()

---

## Motion & Micro-Interaction System

Motion is handled by a dedicated layer located in `assets/motion/` (`motion.css`, `motion.js`, `meta.json`) adhering to rules in `references/motion.md`. It provides subtle, purposeful feedback—such as hover lifts, photo zooms, button press states, underline draws, and card loops—while strictly forbidding disruptive or flashy patterns like 3D tile rotations, carousels, or timed tabs [skills/taste-skill/SKILL.md:33-36]().

For detailed timing curves, motion budgets, and reduced-motion fallbacks, see [Motion & Micro-Interaction System](#2.4).

**Diagram: Motion Philosophy to Code Implementation**
```mermaid
graph LR
    subgraph "Natural Language Space"
        M1[""Motion Discipline""]
        M2[""Hover Micro-Interactions""]
    end

    subgraph "Code Entity Space"
        E1[""assets/motion/motion.css""] -->|Implements| T1[""Transform & Opacity Rules""]
        E2[""assets/motion/motion.js""] -->|Controls| T2[""Card Loops & Press States""]
    end

    M1 -->|EnforcedVia| E1
    M2 -->|ExecutedBy| E2
```
Sources: [skills/taste-skill/SKILL.md:33-36](), [skills/taste-skill/assets/motion/meta.json:1-15]()

---

### Related Child Pages
* [House Rules & Anti-Patterns](#2.1)
* [Business Kinds & Page Plans](#2.2)
* [Typography, Colour & Copy Standards](#2.3)
* [Motion & Micro-Interaction System](#2.4)

---

