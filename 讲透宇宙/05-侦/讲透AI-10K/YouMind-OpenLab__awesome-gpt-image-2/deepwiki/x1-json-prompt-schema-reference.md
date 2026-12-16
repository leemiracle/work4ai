<!-- source: DeepWiki mcp.deepwiki.com · repo YouMind-OpenLab/awesome-gpt-image-2 · extra page JSON Prompt Schema Reference · fetched 2026-11-19 -->

# JSON Prompt Schema Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README_de-DE.md](README_de-DE.md)
- [README_fr-FR.md](README_fr-FR.md)
- [README_it-IT.md](README_it-IT.md)
- [README_pt-BR.md](README_pt-BR.md)

</details>



This page provides a technical reference for the structured JSON schema used to drive the GPT Image 2 (duct-tape) model. Unlike traditional natural language prompts, this system utilizes a nested JSON structure to achieve pixel-perfect text rendering, complex multi-panel layouts, and sophisticated UI overlays.

## Core Schema Overview

The prompt system transitions from raw strings to structured objects that the model interprets to generate specific visual components.

### Top-Level Keys
- `type`: Defines the overall category or template of the image (e.g., "infographic", "livestream_ui").
- `subject`: The primary entity or scene being depicted.
- `style`: The artistic direction (e.g., "anime", "cyberpunk", "3d_render").
- `layout`: Controls the spatial organization of the canvas.

### Logic Flow: From JSON to Canvas
The following diagram illustrates how the JSON keys map to the internal processing and final image generation.

**Diagram: Schema to Visual Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (JSON)"
        A["JSON Prompt"] --> B["layout"]
        A --> C["ui_overlay"]
        A --> D["character_base"]
        A --> E["sections / panels"]
    end

    subgraph "Code Entity Space (System Logic)"
        B --> F["Canvas Spatial Grid"]
        C --> G["UI Component Layer"]
        D --> H["Consistency Anchor"]
        E --> I["Multi-view Logic"]
    end

    subgraph "Final Image Output"
        F --> J["Pixel-Perfect Layout"]
        G --> K["Text & Icon Rendering"]
        H --> L["Subject Consistency"]
        I --> M["Panel Separation"]
    end
```
**Sources:** [README.md:1-100](), [scripts/sync-approved-to-cms.ts:80-120]()

---

## Layout & Panel Keys

The schema supports complex arrangements including grids, columns, and focal points.

| Key | Description | Implementation Detail |
| :--- | :--- | :--- |
| `centerpiece` | Defines a central high-detail element. | Often used in "Exploded View" or product marketing templates. |
| `sections` | High-level vertical or horizontal divisions. | Used to separate "Header", "Body", and "Footer". |
| `columns` | Vertical divisions within a section. | Common in comparison charts or technical specs. |
| `panels` | Individual content blocks. | Each panel can have its own `sub_subject` and `description`. |
| `grid_panels` | A specific array for 2x2, 3x3, or NxN grids. | Used extensively for character expression sheets (Settei). |

**Sources:** [README.md:120-150](), [scripts/sync-approved-to-cms.ts:150-180]()

---

## UI Overlay & Components

The `ui_overlay` key is a powerful feature for generating realistic mockups for apps and social media.

### `ui_overlay` Sub-keys:
- `top_header`: Contains `title`, `navigation_icons`, and `status_bar` (battery, wifi).
- `viewer_stats`: Numeric data like `view_count`, `likes`, and `uptime`.
- `chat_log`: An array of message objects containing `username`, `message`, and `badge`.
- `product_card`: Used in e-commerce to render a floating or docked card with `price`, `rating`, and `buy_button`.

**Annotated Example: Livestream UI**
```json
{
  "type": "livestream_ui",
  "ui_overlay": {
    "top_header": { "title": "Night City FM", "viewer_count": "12.4k" },
    "chat_log": [
      { "username": "CyberPunk77", "message": "The lighting is insane!" },
      { "username": "NeonGhost", "message": "Where is this located?" }
    ],
    "viewer_stats": { "likes": "50k", "shares": "2.1k" }
  }
}
```
**Sources:** [README.md:200-250](), [scripts/sync-approved-to-cms.ts:200-230]()

---

## Typography & Labels

To achieve the "pixel-perfect text" advertised by the model, the schema uses explicit labeling keys.

- `callout_labels`: An array of objects mapping `target_part` to `label_text`. This is essential for "Exploded View" diagrams.
- `typography`: Defines the font style (e.g., "sans-serif", "bold_display") and primary color palette for text elements.

**Sources:** [README.md:260-280]()

---

## Character Consistency: `character_base`

The `character_base` key serves as the anchor for visual consistency across multiple panels or separate images. It defines the core traits that the model must preserve.

**Diagram: Character Consistency Flow**
```mermaid
graph LR
    subgraph "character_base Definition"
        CB["character_base"] --> Hair["hair_style: 'silver bob'"]
        CB --> Eyes["eyes: 'glowing cyan'"]
        CB --> Outfit["outfit: 'techwear jacket'"]
    end

    subgraph "Application"
        Hair --> P1["Panel 1: Close-up"]
        Hair --> P2["Panel 2: Action Pose"]
        Eyes --> P1
        Eyes --> P2
        Outfit --> P1
        Outfit --> P2
    end
```
**Sources:** [README.md:300-320](), [scripts/sync-approved-to-cms.ts:250-270]()

---

## Implementation in Scripts

The TypeScript automation pipeline handles these JSON structures within the `sync-approved-to-cms.ts` script.

### Key Function: `parseIssue()`
This function extracts the JSON block from the GitHub Issue body. It uses a regular expression to find content between triple backticks and attempts to validate it against the expected schema.

### Key Function: `cleanFieldValue()`
Ensures that string values within the JSON are sanitized before being sent to the Payload CMS, preventing injection or formatting errors in the final README generation.

| Function | File Path | Role |
| :--- | :--- | :--- |
| `parseIssue` | [scripts/sync-approved-to-cms.ts:81-140]() | Parses raw issue text into structured JSON. |
| `cleanFieldValue` | [scripts/sync-approved-to-cms.ts:142-155]() | Sanitizes data for CMS storage. |
| `generateMarkdown` | [scripts/generate-readme.ts:110-200]() | Converts stored JSON back into readable README examples. |

**Sources:** [scripts/sync-approved-to-cms.ts:81-155](), [scripts/generate-readme.ts:110-200]()

---

