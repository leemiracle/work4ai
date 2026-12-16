<!-- source: DeepWiki mcp.deepwiki.com · repo Leonxlnx/taste-skill · page 3 The One Page System · fetched 2026-12-01 -->

# The One Page System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)

</details>



This page provides an overview of the shared HTML, CSS, and JavaScript foundation that every `taste-skill` build starts from. The One Page System enforces a strict architectural contract: one section per screen, equal left and right content edges, a fixed navigation header, and a consistent closing footer (`footer.closing`). Every build initializes from a uniform baseline (`starter.html`, `system.css`, and `system.js`) before layering dealt tokens, typography, palettes, and components on top.

For detailed technical breakdowns, see the following child pages:
- [starter.html, system.css & system.js](#3.1)
- [Layout & Hero Dealing](#3.2)
- [Section Library & Page Rhythm](#3.3)

---

## 3.1 starter.html, system.css & system.js

The base template and system stylesheet/script provide the uniform document skeleton required for every generated page. This includes mandatory `<head>` link structures, CSS custom property token roots, a standard section container hierarchy, fixed navigation elements, and the standard closing footer (`footer.closing`). 

Builds layer dealt design tokens, palettes, and layout components on top of this foundation as specified in `references/system.md`. For a thorough exploration of document initialization, CSS variable bindings, and script execution flow, see [starter.html, system.css & system.js](#3.1).

```mermaid
graph TD
    A["Natural Language Brief"] --> B["scripts/start.mjs"]
    B --> C["starter.html"]
    C --> D["system.css"]
    C --> E["system.js"]
    subgraph "Code Entity Space"
        C
        D
        E
    end
```
**Diagram: Initialization Flow from Brief to System Foundation**

Sources:
- `CHANGELOG.md:13-17`()
- `README.md:123-126`()

---

## 3.2 Layout & Hero Dealing

Located under `assets/layout/`, the hero dealing system manages eleven tested hero layouts (`split`, `centred`, `product`, `photo`, `place`, `collage`, `editorial`, `word`, `film`, `statement`, and `triptych`) defined in `heroes.json` and associated `hero-*.html` templates. 

The dealing script `deal.mjs` assigns appropriate hero compositions based on the page kind, while `check.mjs` and `layout-check.js` execute automated stress-testing against edge cases such as excessively long headlines. For complete details on layout contracts, CSS structures, and validation rules, see [Layout & Hero Dealing](#3.2).

```mermaid
graph TD
    A["Page Kind & Brief"] --> B["assets/layout/deal.mjs"]
    B --> C["heroes.json"]
    C --> D["hero-*.html Templates"]
    D --> E["assets/layout/check.mjs"]
    subgraph "Code Entity Space"
        B
        C
        D
        E
    end
```
**Diagram: Hero Layout Dealing and Verification Pipeline**

Sources:
- `CHANGELOG.md:13-13`()
- `README.md:126-126`()

---

## 3.3 Section Library & Page Rhythm

Page composition and section pacing are governed by `references/sections.md` and `sections-library.md`. This library establishes the catalogue of valid section compositions, strict per-kind section ordering rules, variety constraints preventing duplicate structural patterns on a single page, and rhythm checks ensuring the one-section-per-screen layout contract is maintained across viewports.

For comprehensive documentation on section patterns, layout variety rules, and rhythm validation routines, see [Section Library & Page Rhythm](#3.3).

Sources:
- `CHANGELOG.md:13-25`()
- `README.md:125-126`()

---

