<!-- source: DeepWiki mcp.deepwiki.com · repo Leonxlnx/taste-skill · page 4 Asset Libraries · fetched 2026-11-19 -->

# Asset Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/taste-skill/SKILL.md](skills/taste-skill/SKILL.md)
- [skills/taste-skill/assets/backgrounds/index.json](skills/taste-skill/assets/backgrounds/index.json)
- [skills/taste-skill/assets/components/base.css](skills/taste-skill/assets/components/base.css)

</details>



The `skills/taste-skill/assets/` directory houses approximately 1,600 files [skills/taste-skill/SKILL.md:20-21]() that provide the visual building blocks for the anti-slop frontend Agent Skill. These assets encompass modular components, interactive UI fragments, diagrammatic presets, background grounds, WebGL shader effects, scroll-driven scenes, creative micro-moments, product renders, print visuals, vetted photographs, and real icons. 

Together, these sub-libraries ensure that generated company websites maintain the visual standard of top-tier platforms like `figma.com` and `x.ai` [skills/taste-skill/SKILL.md:16-18] without resorting to generic AI aesthetics or template artifacts.

Sources: `skills/taste-skill/SKILL.md:16-21`

---

```mermaid
graph TD
  UserRequest[""NaturalLanguageBrief"" --> DealLayer
  subgraph CodeEntitySpace ["Code Entity Space"]
    DealLayer[""scripts/start.mjs""] --> CompLib[""assets/components/""]
    DealLayer --> UILib[""assets/ui/ & assets/diagrams/""]
    DealLayer --> BgLib[""assets/backgrounds/""]
    DealLayer --> FxLib[""assets/effects/""]
    DealLayer --> SceneLib[""assets/scenes/""]
    DealLayer --> MomentLib[""assets/moments/""]
    DealLayer --> ObjectLib[""assets/objects/""]
    DealLayer --> MediaLib[""assets/photos/ & assets/icons/""]
  end
  CompLib --> Auditor[""scripts/consistency.mjs""]
  UILib --> Auditor
  BgLib --> Auditor
  FxLib --> Auditor
  SceneLib --> Auditor
  MomentLib --> Auditor
  ObjectLib --> Auditor
  MediaLib --> Auditor
```
*Figure 4.1: Natural language briefs map through dealer scripts into code-backed asset directories, which are then audited by the consistency checker.*

Sources: `skills/taste-skill/SKILL.md:48-71`, `skills/taste-skill/assets/backgrounds/index.json:1-38`

---

## 4.1 fx-* Component Library

The `assets/components/` directory contains modular UI elements prefixed with `cx-` (such as avatar, band, bars, button, chart, dither-object, feature-card, globe, headline, icon-tiles, logos, map, photo, pricing, progress, prompt, search, spotlight, stat, and tabs) [skills/taste-skill/assets/components/base.css:1-23](). Each component is defined by isolated markup (`component.html`), styling (`component.css`), logic (`component.js`), and metadata (`meta.json`). 

These components inherit global design tokens from system stylesheets and are unified via base styles [skills/taste-skill/assets/components/base.css:1-23]() and shared runtime logic (`shared.js`). Developers and agents can browse and test these elements interactively using `index.html` and the lab gallery (`_lab.html`). For complete implementation details, see [fx-* Component Library](#4.1).

Sources: `skills/taste-skill/assets/components/base.css:1-23`

---

## 4.2 Real UI Fragments & Diagrams

To demonstrate software applications, developer tools, and technical concepts convincingly, `assets/ui/` provides high-fidelity interface fragments (including chat interfaces, code diff reviews, pipeline boards, terminal runs, calendars, file trees, search panels, stats, and application windows) staged inside lit feature cards via `cards.css` and `ui.js`. 

Complementing the UI fragments, `assets/diagrams/` (`diagram.css`, `diagram.js`, `mount.js`, `presets.json`) provides hub-and-branch node-and-line visuals with animated pulses to represent workflows and architectures. For guidelines and specs, consult references `cards.md` and `diagrams.md`, or see [Real UI Fragments & Diagrams](#4.2).

Sources: `skills/taste-skill/assets/components/base.css:1-47`

---

## 4.3 Backgrounds & Grounds

The `assets/backgrounds/` directory manages section and page grounds via `backgrounds.css`, `backgrounds.js`, `index.json` [skills/taste-skill/assets/backgrounds/index.json:1-38](), and `pick.mjs`. These grounds ensure that pages never ship with an empty background, adhering to the core rule that every visual must render correctly across viewports [skills/taste-skill/SKILL.md:29-30]. 

The system provides soft color washes, hard bands, grid textures, and photo scrims while maintaining strict contrast ratios (7:1 for ink, 4.5:1 for muted text) as verified by `check.mjs` and `check.html`. For deep-dive rules on ground assignment and lighting, see [Backgrounds & Grounds](#4.3).

Sources: `skills/taste-skill/assets/backgrounds/index.json:1-38`

---

## 4.4 Shader Effects Library

`assets/effects/` hosts approximately 25 WebGL and CSS visual shaders—including ascii-shade, aurora-curtains, bayer-dither, caustics, contour-lines, god-rays, halftone-screen, prism-dispersion, and silk-folds. Managed via `fx.js`, `pick.js`, and `index.json`, these effects are strictly gated by business kind: shader effects are reserved exclusively for technical, AI, developer, fintech, and gaming pages, while physical or local service pages rely purely on photography [skills/taste-skill/SKILL.md:43-44]. 

Furthermore, performance is guarded by a strict four-context WebGL cap and static fallbacks for reduced-motion users. For integration rules, see [Shader Effects Library](#4.4).

Sources: `skills/taste-skill/SKILL.md:43-44`, `skills/taste-skill/assets/backgrounds/index.json:1-3`

---

## 4.5 Scroll Scenes Engine

The scroll scenes engine in `assets/scenes/` (`scenes.js`, `scenes.css`, `lib.js`, `print.js`) drives immersive narrative sequences such as `descend-through-weather`, `fly-into-the-shape`, `powers-of-ten-pullback`, and `letter-physics`. Built around a pinned GSAP ScrollTrigger stage with optional Lenis smooth scrolling, these scenes are cataloged in `index.json` and adhere to strict hold-state photography rules across desktop, mobile, and reduced-motion environments. For architectural details, see [Scroll Scenes Engine](#4.5).

Sources: `skills/taste-skill/SKILL.md:42-44`

---

## 4.6 Creative Moments

`assets/moments/` provides micro-interaction modules (`moments.js`, `lib.js`) including `headline-arrives`, `counter-rolls`, `cursor-spotlight`, `liquid-type`, `marquee-row`, `pinned-chapters`, and `word-rotate`. 

Registered in `index.json` and previewed via `gallery.html`, these moments are automatically dealt by `scripts/moments.mjs` based on the active page type and business kind, injecting dynamic polish without compromising legibility. For usage limits and patterns, see [Creative Moments](#4.6).

Sources: `skills/taste-skill/SKILL.md:42-44`

---

## 4.7 Objects, Product Renders & Print Visuals

When a physical product lacks real photographs, `assets/objects/` supplies studio stills, product-render and product-turntable visuals, dither/halftone/engraving photo treatments, exploded-layers, and split-reveals. 

It also includes `_print-core` fallback print visuals (`print-cup`, `print-lamp`, `print-wheel`, `print-globe`, `print-cards`) to guarantee high-end presentation for hardware and manufactured goods [skills/taste-skill/SKILL.md:89-90]. For specifications on object staging, see [Objects, Product Renders & Print Visuals](#4.7).

Sources: `skills/taste-skill/SKILL.md:89-90`

---

## 4.8 Photos & Icons

`assets/photos/` and `assets/icons/` manage the repository's media assets, backed by reference guides (`photos.md`, `icons.md`). Vetted Unsplash and Wikimedia photographs are subject to strict image weight budgets and aggregated footer credit lines [skills/taste-skill/SKILL.md:27-28]. 

Interface elements leverage localized SVGs resolving real brand marks, file types, and Lucide icons rather than generic drawn placeholders [skills/taste-skill/SKILL.md:39-40]. For sourcing scripts and guidelines, see [Photos & Icons](#4.8).

Sources: `skills/taste-skill/SKILL.md:27-28`, `skills/taste-skill/SKILL.md:39-40`

---

