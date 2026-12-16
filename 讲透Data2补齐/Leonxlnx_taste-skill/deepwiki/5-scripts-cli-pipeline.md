<!-- source: DeepWiki mcp.deepwiki.com · repo Leonxlnx/taste-skill · page 5 Scripts & CLI Pipeline · fetched 2026-11-22 -->

# Scripts & CLI Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)

</details>



The `skills/taste-skill/scripts/` directory houses the command-line interface pipeline for `tasteskill 2.5.0` [CHANGELOG.md:1-10](). These scripts automate the end-to-end build workflow: dealing design tokens and hero layouts, sourcing vetted photographs and brand icons, conditional dealing of shader grounds and creative moments for technical and gaming trades, and driving a real-browser consistency auditor to enforce house rules before handoff [CHANGELOG.md:11-26]().

**Diagram: CLI Pipeline Execution Bridge**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Brief["Client Business Brief & Trade Classification"]
        AestheticReq["Art Direction & Tone Selection"]
    end

    subgraph "Code Entity Space"
        Start["scripts/start.mjs"]
        Photos["scripts/photos.mjs"]
        Icons["scripts/icons.mjs"]
        Effects["scripts/effects.mjs"]
        Moments["scripts/moments.mjs"]
        Consistency["scripts/consistency.mjs"]
        Shoot["scripts/shoot.mjs"]
    end

    Brief --> Start
    AestheticReq --> Start
    Start --> Photos
    Start --> Icons
    Brief --> Effects
    Brief --> Moments
    Photos --> Consistency
    Icons --> Consistency
    Effects --> Consistency
    Moments --> Consistency
    Consistency --> Shoot
```
*Sources: `[CHANGELOG.md:11-26](), [README.md:123-130]()`*

---

## 5.1. start.mjs: Dealing Tokens & Layouts

`node scripts/start.mjs deal --page <kind>` initiates a build by dealing a cohesive palette from `library/palettes.json` and a Google Fonts pairing from `library/type.json` [CHANGELOG.md:17](). It emits the exact `<head>` links and `:root` CSS custom properties, and passes control to `assets/layout/deal.mjs` to establish the hero structure.

For details, see [start.mjs: Dealing Tokens & Layouts](#5.1).

*Sources: `[CHANGELOG.md:13-17]()`*

---

## 5.2. photos.mjs & icons.mjs: Media Sourcing

Zero-dependency media sourcing scripts populate project assets without external API requirements. `scripts/photos.mjs` fetches vetted Unsplash and Wikimedia Commons photographs into `assets/photos/`, applying strict weight budgets, detail slot limits, and credit tracking [CHANGELOG.md:16](). Concurrently, `scripts/icons.mjs` resolves brand marks, file types, and Lucide interface icons into local SVGs under `assets/icons/` [CHANGELOG.md:16]().

For details, see [photos.mjs & icons.mjs: Media Sourcing](#5.2).

*Sources: `[CHANGELOG.md:16]()`*

---

## 5.3. effects.mjs & moments.mjs: Effect Dealing

Shader grounds and creative scroll moments are governed by strict business-kind routing via `scripts/effects.mjs` and `scripts/moments.mjs` [CHANGELOG.md:14](). Technical, software, and gaming pages receive specialized WebGL effects and pointer moments—capped at four simultaneous live WebGL contexts with static fallbacks for mobile viewports and reduced-motion preferences—while non-technical trades receive zero WebGL assets [CHANGELOG.md:14]().

For details, see [effects.mjs & moments.mjs: Effect Dealing](#5.3).

*Sources: `[CHANGELOG.md:14]()`*

---

## 5.4. consistency.mjs: The Real-Browser Checker

`scripts/consistency.mjs` replaces legacy linters with an exhaustive real-browser consistency auditor [CHANGELOG.md:18](). Driving headless Chrome over a local HTTP server across viewports (`1440`, `1024`, `820`, `768`, `390`), it executes over 100 checks covering layout grid alignment, edge constraints, empty grounds, GLSL syntax, WCAG contrast ratios, motion hooks, and reduced-motion compliance [CHANGELOG.md:18]().

For details, see [consistency.mjs: The Real-Browser Checker](#5.4).

*Sources: `[CHANGELOG.md:18]()`*

---

## 5.5. perf.mjs & shoot.mjs

Complementing the validation suite, `scripts/perf.mjs` enforces page weight and speed boundaries as defined in `references/perf.md`, while `scripts/shoot.mjs` captures full-page and per-section screenshot strips for review and documentation galleries [CHANGELOG.md:18]().

For details, see [perf.mjs & shoot.mjs](#5.5).

*Sources: `[CHANGELOG.md:18]()`*

---

