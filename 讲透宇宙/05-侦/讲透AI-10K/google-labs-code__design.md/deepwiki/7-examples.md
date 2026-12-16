<!-- source: DeepWiki mcp.deepwiki.com · repo google-labs-code/design.md · page 7 Examples · fetched 2026-11-19 -->

# Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/atmospheric-glass/DESIGN.md](examples/atmospheric-glass/DESIGN.md)
- [examples/paws-and-paths/DESIGN.md](examples/paws-and-paths/DESIGN.md)
- [examples/totality-festival/DESIGN.md](examples/totality-festival/DESIGN.md)

</details>



The `design.md` repository includes three bundled example design systems. These examples serve as both functional test cases for the CLI and as reference implementations for developers looking to adopt the `DESIGN.md` format. Each example demonstrates a unique aesthetic and technical configuration, showcasing how the format handles different color roles, typography scales, and component token resolutions.

Each example directory typically contains a `DESIGN.md` file, a generated `design_tokens.json` (W3C DTCG format), and a `tailwind.config.js` or CSS-based configuration.

## Example Ecosystem

The following diagram illustrates how the example systems bridge the gap between high-level design concepts (Natural Language Space) and concrete technical artifacts (Code Entity Space).

### Design to Artifact Mapping
```mermaid
graph TD
    subgraph "Natural Language Space (Concepts)"
        A1["'Atmospheric Glass'"]
        A2["'Paws & Paths'"]
        A3["'Totality Festival'"]
    end

    subgraph "Code Entity Space (Files & Tokens)"
        B1["examples/atmospheric-glass/DESIGN.md"]
        B2["examples/paws-and-paths/DESIGN.md"]
        B3["examples/totality-festival/DESIGN.md"]
        
        C1["glass-card-standard"]
        C2["card-profile"]
        C3["card-glass-level-2"]
        
        D1["design_tokens.json"]
        D2["tailwind.config.js"]
    end

    A1 --> B1
    A2 --> B2
    A3 --> B3
    
    B1 --> C1
    B2 --> C2
    B3 --> C3
    
    B1 --> D1
    B1 --> D2
    B2 --> D1
    B3 --> D1
```
Sources: [examples/atmospheric-glass/DESIGN.md:2-142](), [examples/paws-and-paths/DESIGN.md:2-157](), [examples/totality-festival/DESIGN.md:2-146]()

## Bundled Systems

### Atmospheric Glass
Atmospheric Glass is a glassmorphism-driven weather application design system. It demonstrates a "vibrant-minimalist" approach where UI elements act as frosted crystalline lenses over abstract gradients [examples/atmospheric-glass/DESIGN.md:146-148]().

*   **Key Feature:** Extensive use of `rgba` values in component tokens like `glass-card-standard` to simulate transparency [examples/atmospheric-glass/DESIGN.md:99-103]().
*   **Typography:** Uses the **Inter** font family with weights adjusted to counteract background blur [examples/atmospheric-glass/DESIGN.md:53-84](), [examples/atmospheric-glass/DESIGN.md:161-165]().
*   **Color Strategy:** A monochromatic white palette for primary elements (`#ffffff`) with varying alpha channels for luminosity [examples/atmospheric-glass/DESIGN.md:19-28](), [examples/atmospheric-glass/DESIGN.md:152-157]().

For details, see [Atmospheric Glass](#7.1).

### Paws and Paths
Paws and Paths is a warm, friendly design system for a pet care platform. It represents a "Modern Corporate" style with a human-centric twist, utilizing significant whitespace and soft shadows [examples/paws-and-paths/DESIGN.md:161-163]().

*   **Key Feature:** Demonstrates complex token referencing, such as `button-primary` pulling from `{colors.primary}` and `{rounded.lg}` [examples/paws-and-paths/DESIGN.md:112-117]().
*   **Typography:** Utilizes **Plus Jakarta Sans** for its approachable, rounded terminals [examples/paws-and-paths/DESIGN.md:53-94](), [examples/paws-and-paths/DESIGN.md:176-177]().
*   **Spacing:** Follows a strict 8px base scale with semantic naming like `gutter` and `margin` [examples/paws-and-paths/DESIGN.md:102-110]().

For details, see [Paws and Paths](#7.2).

### Totality Festival
Totality Festival is a high-contrast, dark-mode system designed for a solar eclipse music festival. It showcases a "Cosmic Premium" aesthetic blending deep-space obsidian with explosive corona gold [examples/totality-festival/DESIGN.md:150-152]().

*   **Key Feature:** A dual-font strategy using **Space Grotesk** for cinematic headers and **Inter** for utility body text [examples/totality-festival/DESIGN.md:53-87](), [examples/totality-festival/DESIGN.md:167-171]().
*   **Component Tokens:** Includes specialized tokens like `badge-celestial` and `hero-headline` [examples/totality-festival/DESIGN.md:137-145]().
*   **Elevation:** Replaces traditional shadows with light-based layering and `1px` inner strokes [examples/totality-festival/DESIGN.md:182-185]().

For details, see [Totality Festival](#7.3).

## Technical Artifacts

Every example demonstrates the output of the CLI `export` command. The relationship between the source `DESIGN.md` and the generated entities is consistent across all examples:

| Artifact | Source | Role |
| :--- | :--- | :--- |
| `DESIGN.md` | Author-written | Single source of truth (YAML + Markdown) |
| `design_tokens.json` | `export --format dtcg` | Machine-readable W3C tokens for Figma/Style Dictionary |
| `tailwind.config.js` | `export --format tailwind` | Theme extension for Tailwind CSS v3 projects |

### Entity Relationship Diagram
```mermaid
graph LR
    subgraph "Input"
        MD["DESIGN.md"]
    end

    subgraph "CLI Processing"
        LINT["lint()"]
        EXP["export()"]
    end

    subgraph "Output Entities"
        DTCG["design_tokens.json"]
        TW["tailwind.config.js"]
        CSS["tailwind.css (v4)"]
    end

    MD --> LINT
    MD --> EXP
    EXP --> DTCG
    EXP --> TW
    EXP --> CSS
```
Sources: [examples/atmospheric-glass/DESIGN.md:1-142](), [examples/paws-and-paths/DESIGN.md:1-157](), [examples/totality-festival/DESIGN.md:1-146]()

---

