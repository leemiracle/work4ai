<!-- source: DeepWiki mcp.deepwiki.com · repo YouMind-OpenLab/awesome-gpt-image-2 · page 2 Prompt Library · fetched 2026-11-19 -->

# Prompt Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_fr-FR.md](README_fr-FR.md)
- [README_it-IT.md](README_it-IT.md)

</details>



The Prompt Library is a curated repository of creative and technical instructions designed specifically for OpenAI's **GPT Image 2** model. It serves as a comprehensive resource for high-fidelity image generation, leveraging the model's advanced capabilities in text rendering, layout control, and style consistency [README.md:15-17]().

This library is not merely a list of text strings; it is a structured database synchronized between GitHub and a web-based gallery to provide both developer-friendly access and consumer-grade browsing [README.md:33-44]().

## Prompt Categorization System

To manage the vast collection of prompts, the library utilizes a three-axis taxonomy. This system ensures that users can locate prompts based on their specific intent, aesthetic preference, or primary subject matter.

*   **Use Cases**: Functional applications such as `ecommerce-main-image`, `youtube-thumbnail`, or `app-web-design` [README.md:48-58]().
*   **Styles**: Artistic directions ranging from `anime-manga` and `cyberpunk-sci-fi` to `pixel-art` and `3d-render` [README.md:59-75]().
*   **Subjects**: The core entities of the image, including `portrait-selfie`, `architecture-interior`, and `diagram-chart` [README.md:76-89]().

Each category maps to a unique slug used for filtering in the web gallery (e.g., `?categories=infographic-edu-visual`) [README.md:51]().

For details on the full taxonomy and URL mapping, see [Prompt Categorization System](#2.1).

## Prompt Engineering Patterns

The library showcases sophisticated prompt engineering techniques that go beyond simple natural language descriptions. These patterns enable precise control over the generated output through structured data and modular logic.

### Structural Logic Overview
The following diagram illustrates how natural language requirements are transformed into structured code entities within the prompt library ecosystem.

**Natural Language to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Visual Layout Requirements"]
        B["Dynamic User Input"]
        C["Visual Anchoring"]
    end

    subgraph "Code Entity Space"
        A --> D["JSON Schema (ui_overlay, grid_panels)"]
        B --> E["Raycast Dynamic Arguments {argument}"]
        C --> F["REFERENCE_0 Anchor"]
    end

    D --> G["Payload CMS Prompt Model"]
    E --> H["Raycast Friendly Badge"]
    F --> G
```
Sources: [README.md:2.2](), [README.md:41-43]()

Key patterns include:
*   **JSON-based Prompts**: Using structured keys like `ui_overlay`, `layout`, and `sections` to define complex UI mockups or infographics.
*   **Image Anchoring**: Utilizing `REFERENCE_0` to maintain character or object consistency across multiple generations.
*   **Raycast Integration**: Parameterized prompts using `{argument name=''}` syntax for rapid iteration within the Raycast tool.

For deep dives into these techniques and the JSON schema, see [Prompt Engineering Patterns](#2.2).

## Featured Prompt Showcase

The **Featured Prompts** section represents the "gold standard" of the library. These are hand-picked examples that demonstrate the peak capabilities of GPT Image 2, particularly in areas where traditional diffusion models struggle, such as complex text layout and multi-panel consistency.

**Entity Relationship: Prompt Metadata to Gallery**
```mermaid
graph LR
    subgraph "Payload CMS (Backend)"
        P["Prompt Object"]
        P --> F["featured: true"]
        P --> S["sourceMedia (Images)"]
        P --> C["imageCategories (Slugs)"]
    end

    subgraph "GitHub README (Frontend)"
        R["README.md"]
        R --> B["Featured Badge"]
        R --> L["Category Links"]
    end

    P -- "sync-approved-to-cms.ts" --> R
```
Sources: [README.md:46-91](), [README.md:12]()

Notable featured types include:
*   **Exploded Views**: Technical product breakdowns with accurate labeling.
*   **Settei/Genga Sheets**: Character design sheets for animation.
*   **Livestream UI Mockups**: Complex overlays including chat logs and viewer stats.

For a gallery of these high-impact examples, see [Featured Prompt Showcase](#2.3).

---
**Sources:**
- [README.md:15-17]() (Scope and purpose)
- [README.md:33-44]() (Gallery vs README features)
- [README.md:48-91]() (Categorization system and slugs)
- [README_fr-FR.md:48-91]() (Localized category mapping example)

---

