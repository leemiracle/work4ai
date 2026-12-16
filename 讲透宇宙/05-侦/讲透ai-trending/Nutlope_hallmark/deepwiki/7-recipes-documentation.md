<!-- source: DeepWiki mcp.deepwiki.com · repo Nutlope/hallmark · page 7 Recipes & Documentation · fetched 2026-11-19 -->

# Recipes & Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ROADMAP.md](ROADMAP.md)
- [docs/recipes.md](docs/recipes.md)
- [docs/screenshots/hero-anya.jpg](docs/screenshots/hero-anya.jpg)
- [docs/screenshots/hero-bananastudio.jpg](docs/screenshots/hero-bananastudio.jpg)
- [docs/study-examples.md](docs/study-examples.md)
- [site/_tests/verbs/study/input-description.md](site/_tests/verbs/study/input-description.md)
- [site/_tests/verbs/study/notes.md](site/_tests/verbs/study/notes.md)

</details>



This section provides an overview of the `docs/` directory, which serves as the knowledge base for Hallmark's practical applications. It contains the **Recipe Library** (a collection of high-quality prompts) and **Study Examples** (worked cases of design DNA extraction). These assets are used to validate the skill's generation pipeline and populate the marketing site and README with real-world specimens.

For detailed breakdowns of these sub-topics, refer to the following child pages:
- [Recipes (Copy-Paste Prompts)](#7.1)
- [Study Examples & Screenshot Assets](#7.2)

## Documentation Ecosystem

The documentation bridges the gap between abstract design principles and concrete code output. It provides the AI with a "gold standard" for various domains—ranging from technical CLI tools to artisanal bakeries—ensuring the [Design Flow Pipeline](#2.1) produces distinct results rather than generic "AI-slop."

### Conceptual Mapping: Natural Language to Code Entities

The following diagram illustrates how natural language briefs from the `docs/` directory are transformed into specific code structures within the Hallmark system.

**Brief-to-Build Transformation Map**
```mermaid
graph TD
    subgraph "Natural Language Space (docs/)"
        A["Prompt (recipes.md)"] --> B["Inferred Trio (Audience/Use/Tone)"]
        C["Screenshot (study-examples.md)"] --> D["DNA Diagnosis"]
    end

    subgraph "Code Entity Space (skills/hallmark/)"
        B --> E["Macrostructure Selection (macrostructures.md)"]
        B --> F["Theme Selection (themes.md)"]
        D --> G["'studied: yes' Stamp (SKILL.md)"]
        E --> H["output.html"]
        F --> I["output.css"]
        G --> H
    end

    subgraph "Validation Space (site/_tests/)"
        H --> J["01-13 Numbered Tests"]
        I --> J
    end
```
Sources: [docs/recipes.md:1-24](), [docs/study-examples.md:1-5](), [site/_tests/verbs/study/notes.md:42-48]()

---

## Recipes (Copy-Paste Prompts)

The `docs/recipes.md` file contains the canonical library of worked briefs. These recipes are used to verify that the Hallmark skill is correctly installed and that its diversification logic is functioning as intended.

### The Canonical "Try-it" Prompt
The **Coffeebox** recipe is the primary test for new installations. It is designed to steer the AI away from SaaS clichés by requesting a "warm, hand-set, editorial" tone for a coffee subscription service. Success is measured by the skill's ability to select the `Linen` theme and the `Long Document` macrostructure.

### The Eight Numbered Recipes
Hallmark includes eight distinct recipes that exercise different parts of the [Genres & Themes Catalog](#2.2):
1.  **Tide**: Indie podcast (Letter macro, Salon theme).
2.  **Streampipe**: Open-source CLI (Long Document, Terminal theme).
3.  **Maple Street Bread**: Artisan bakery (Catalogue macro, Almanac theme).
4.  **Meridian**: Studio manifesto (Quote-Led macro, Brutal theme).
5.  **Tracejam**: SaaS observability (Workbench macro, Midnight theme).
6.  **Anya**: Fashion lookbook.
7.  **Foundry**: Type foundry.
8.  **Cohort**: Education platform.

For details, see [Recipes (Copy-Paste Prompts)](#7.1).

Sources: [docs/recipes.md:9-24](), [docs/recipes.md:27-111]()

---

## Study Examples & Screenshot Assets

The `docs/study-examples.md` file provides reference cases for the `hallmark study` verb. These examples demonstrate how Hallmark extracts "Structural DNA" (macrostructure, rhythm, and type-pairing roles) from an image without pixel-cloning or violating copyrights.

### DNA Extraction Workflow
When a user provides a screenshot, the `study` verb follows a 10-field schema to diagnose the design. This process is used to generate the `diagnosis.md` and eventually the `output.html` with a `studied: yes` stamp in the CSS header.

**Study Verb Entity Association**
```mermaid
graph LR
    subgraph "Input (User)"
        IMG["Screenshot / URL"]
    end

    subgraph "Logic (hallmark study)"
        RP["Refuse-or-proceed check"]
        VP["Vision Pass (study.md schema)"]
        DR["Diagnosis Report"]
    end

    subgraph "Output (Code)"
        STAMP["/* studied: yes */"]
        CSS["tokens.css (extracted DNA)"]
    end

    IMG --> RP
    RP --> VP
    VP --> DR
    DR --> STAMP
    DR --> CSS
```
Sources: [docs/study-examples.md:1-5](), [site/_tests/verbs/study/notes.md:11-18](), [site/_tests/verbs/study/notes.md:42-48]()

### Screenshot Assets
The `docs/screenshots/` directory contains hero images used in the README and marketing site to showcase Hallmark's capabilities. These include visual representations of themes like `garden`, `cobalt`, `riso`, and `lumen`, as well as custom implementations like `bananastudio` and `hyperlane`.

For details, see [Study Examples & Screenshot Assets](#7.2).

Sources: [docs/study-examples.md:9-41](), [docs/screenshots/hero-anya.jpg:1-5](), [docs/screenshots/hero-bananastudio.jpg:1-5]()

---

