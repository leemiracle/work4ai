<!-- source: DeepWiki mcp.deepwiki.com · repo op7418/guizang-ppt-skill · page 6 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SKILL.md](SKILL.md)
- [assets/template.html](assets/template.html)
- [references/checklist.md](references/checklist.md)
- [references/components.md](references/components.md)
- [references/layouts.md](references/layouts.md)
- [references/themes.md](references/themes.md)

</details>



This page defines the technical terms, CSS class hierarchies, and design concepts used in the `guizang-ppt-skill`. It serves as a bridge between the high-level "Electronic Magazine" aesthetic and the specific code entities in `template.html` and the `references/` library.

## 1. Core Design Concepts

These terms define the structural and aesthetic rules that the AI agent must follow during generation.

| Term | Definition | Code Reference |
|:---|:---|:---|
| **Hero Page** | A slide with high visual impact, featuring a thin background mask (12-16% opacity) that allows the WebGL background to be clearly visible. Used for covers and transitions. | `.slide.hero` [assets/template.html:51-53]() |
| **Non-Hero Page** | A content-heavy slide with a thick background mask (78% opacity) to ensure text readability. | `.slide:not(.hero)` [assets/template.html:47-50]() |
| **Theme Rhythm** | The deliberate alternation between `light` and `dark` themes and `hero`/`non-hero` states to prevent visual fatigue. | `references/layouts.md` [references/layouts.md:84-108]() |
| **Pre-flight Check** | The mandatory step of reading the `<style>` block in the target HTML file to ensure all layout classes are defined before populating content. | `SKILL.md` [SKILL.md:130-143]() |
| **Chrome** | The "Magazine Header" containing metadata like section titles and page numbers. | `.chrome` [assets/template.html:60-62]() |
| **Foot** | The "Magazine Footer" containing the deck title and act markers. | `.foot` [assets/template.html:63-65]() |

**Sources:** [SKILL.md:130-143](), [assets/template.html:47-65](), [references/layouts.md:84-108]()

---

## 2. Technical Mapping: Natural Language to Code

The following diagrams map the conceptual requirements provided by a user to the specific code entities used in the implementation.

### 2.1 Aesthetic Mapping
This diagram shows how the "Electronic Magazine" visual style is translated into specific CSS variables and font stacks.

**Title: Aesthetic to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Electronic Ink' Style"]
        B["'Magazine Typography'"]
        C["'WebGL Background'"]
    end

    subgraph "Code Entity Space (template.html)"
        A --> D[":root { --ink, --paper }"]
        B --> E["--serif-zh: Noto Serif SC"]
        B --> F["--sans-zh: Noto Sans SC"]
        B --> G["--mono: IBM Plex Mono"]
        C --> H["canvas#bg-dark"]
        C --> I["canvas#bg-light"]
    end

    D --- J["references/themes.md"]
    E --- K[".display, .h1-zh, .lead"]
    F --- L[".body-zh"]
    G --- M[".kicker, .meta, .chrome"]
```
**Sources:** [assets/template.html:11-38](), [references/themes.md:1-29](), [references/components.md:40-68]()

### 2.2 Component Mapping
This diagram maps common presentation elements to the specific HTML/CSS structures provided in the `references/` library.

**Title: Component to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Req1["'Show 6 Key Metrics'"]
        Req2["'Process Flow'"]
        Req3["'Quote with Image'"]
        Req4["'Section Divider'"]
    end

    subgraph "Code Entity Space (layouts.md & components.md)"
        Req1 --> C1[".grid-6 > .stat-card"]
        Req2 --> C2[".pipeline > .step"]
        Req3 --> C3[".frame.grid-2-7-5 > .callout + .frame-img"]
        Req4 --> C4[".slide.hero.dark > .h-hero"]
    end
```
**Sources:** [references/layouts.md:127-220](), [references/components.md:99-130](), [references/components.md:237-253]()

---

## 3. CSS Class Glossary

### 3.1 Typography Hierarchy
These classes enforce the "Serif for emphasis, Sans for density" rule.

| Class | Purpose | Implementation Details |
|:---|:---|:---|
| `.h-hero` | Largest title (10vw) | Serif English/Chinese, used in Hero slides. [assets/template.html:76-77]() |
| `.h-xl` | Large title (6-7vw) | Serif, used for major content headers. [references/checklist.md:104-104]() |
| `.lead` | Intro paragraph | Serif, 1.9vw, lower opacity (0.85). [assets/template.html:83-83]() |
| `.body-zh` | Main body text | **Non-serif**, 1.22vw, line-height 1.75. [assets/template.html:81-81]() |
| `.kicker` | Pre-title hook | Mono, 12px, uppercase, 0.3em letter spacing. [assets/template.html:75-75]() |

### 3.2 Layout & Grid System
The system uses a 12-column-equivalent grid for complex layouts.

| Class | Implementation | Use Case |
|:---|:---|:---|
| `.grid-2-7-5` | `grid-template-columns: 7fr 5fr` | Left text (wide), Right image (narrow). [assets/template.html:108-108]() |
| `.grid-2-8-4` | `grid-template-columns: 8fr 4fr` | Extreme focus on left content. [assets/template.html:109-109]() |
| `.grid-6` | `repeat(3, 1fr)` x `repeat(2, 1fr)` | 3x2 Matrix for `.stat-card`. [assets/template.html:94-94]() |
| `.frame-img` | `overflow: hidden` | Container for images; uses `object-fit: cover`. [assets/template.html:112-115]() |

**Sources:** [assets/template.html:70-115](), [references/components.md:40-68]()

---

## 4. State Management (Navigation JS)

The PPT state is managed by a global variable and a transition function in `template.html`.

### 4.1 Key Entities
*   `cur`: Integer tracking the current slide index (0-based). [assets/template.html:252-252]()
*   `go(n)`: The core navigation function. It updates `cur`, applies `transform: translateX` to `#deck`, and toggles the `light-bg` class on `body`. [assets/template.html:262-276]()
*   `wheelAcc`: An accumulator for mouse wheel events to prevent rapid slide skipping (debounce logic). [assets/template.html:253-253]()

### 4.2 Theme Switching Logic
The `go(n)` function inspects the `classList` of the target slide. If the slide contains `light`, it adds `light-bg` to the body, which triggers the WebGL canvas transition via CSS:

```mermaid
sequenceDiagram
    participant JS as go(n)
    participant Body as body.classList
    participant CanvasD as canvas#bg-dark
    participant CanvasL as canvas#bg-light

    JS->>Body: add/remove "light-bg"
    alt light-bg added
        Body-->>CanvasD: opacity: 0 (transition 1.2s)
        Body-->>CanvasL: opacity: 1 (transition 1.2s)
    else light-bg removed
        Body-->>CanvasD: opacity: 1
        Body-->>CanvasL: opacity: 0
    end
```
**Sources:** [assets/template.html:33-38](), [assets/template.html:262-276]()

---

## 5. Theme Variables (CSS Custom Properties)

Every theme defined in `references/themes.md` must provide exactly these six variables to be compatible with the system.

| Variable | Description | Use Case |
|:---|:---|:---|
| `--ink` | Primary foreground color | Text, icons, borders in `light` mode. |
| `--ink-rgb` | RGB triplet of `--ink` | Used for `rgba()` backgrounds and masks. |
| `--paper` | Primary background color | Page background in `light` mode. |
| `--paper-rgb` | RGB triplet of `--paper` | Used for `rgba()` masks on `light` slides. |
| `--paper-tint` | Secondary background | Subtle backgrounds for cards or tags. |
| `--ink-tint` | Secondary foreground | Subtle text or borders in `dark` mode. |

**Sources:** [assets/template.html:11-21](), [references/themes.md:22-29]()