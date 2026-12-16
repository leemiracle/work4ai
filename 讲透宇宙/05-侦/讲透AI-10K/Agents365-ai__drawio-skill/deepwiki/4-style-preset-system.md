<!-- source: DeepWiki mcp.deepwiki.com · repo Agents365-ai/drawio-skill · page 4 Style Preset System · fetched 2026-11-19 -->

# Style Preset System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [styles/built-in/corporate.json](styles/built-in/corporate.json)
- [styles/built-in/default.json](styles/built-in/default.json)
- [styles/built-in/handdrawn.json](styles/built-in/handdrawn.json)
- [styles/schema.json](styles/schema.json)

</details>



The Style Preset System provides a decoupled architecture for managing the visual aesthetics of generated diagrams. By separating structural layout logic from visual styling, the system allows users to switch between different "looks" (e.g., corporate vs. hand-drawn) without altering the underlying diagram logic. Presets govern colors, shape vocabularies, typography, and edge behaviors.

## System Architecture

The system resolves presets from three distinct locations: built-in defaults, user-defined overrides in `~/.drawio-skill/styles/`, and styles learned dynamically from existing assets [SKILL.md:74-80](). 

### Preset Resolution Flow
The following diagram illustrates how the system bridges a user's natural language request to the specific JSON configuration file and subsequent XML attributes.

**Natural Language to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserRequest["'Draw a diagram in corporate style'"]
        TriggerMatch["Trigger: 'in the style of <name>'"]
    end

    subgraph "Code Entity Space (Resolution)"
        SKILL_MD["SKILL.md (Step 0.5)"]
        UserDir["~/.drawio-skill/styles/*.json"]
        BuiltInDir["styles/built-in/*.json"]
        
        SKILL_MD -- "Resolves Name" --> UserDir
        SKILL_MD -- "Fallback" --> BuiltInDir
    end

    subgraph "XML Style Application"
        PresetJSON["Preset Object (schema.json)"]
        Palette["palette: { primary: { fillColor, strokeColor } }"]
        Shapes["shapes: { service: 'rounded=0' }"]
        
        PresetJSON --> Palette
        PresetJSON --> Shapes
        Palette -- "Maps to" --> mxCell["mxCell [style='fillColor=#...;strokeColor=#...']"]
    end

    UserRequest --> TriggerMatch
    TriggerMatch --> SKILL_MD
    UserDir --> PresetJSON
    BuiltInDir --> PresetJSON
```
**Sources:** [SKILL.md:74-83](), [styles/schema.json:6-22]()

## Preset Structure

Every style preset must conform to a strict JSON schema that defines five core pillars of visual identity.

| Pillar | Description | Code Reference |
| :--- | :--- | :--- |
| **Palette** | Defines 7 semantic slots (primary, success, warning, accent, danger, neutral, secondary). | [styles/schema.json:23-36]() |
| **Roles** | Maps functional components (service, database, etc.) to palette slots. | [styles/schema.json:37-49]() |
| **Shapes** | Defines the `mxGraph` shape string for specific roles (e.g., `shape=cylinder3`). | [styles/schema.json:50-61]() |
| **Font** | Sets family, size, and title weighting. | [styles/schema.json:62-72]() |
| **Edges** | Configures global routing styles, arrows, and dashing logic. | [styles/schema.json:73-82]() |

**Sources:** [styles/schema.json:1-112]()

## Learning and Extraction

The system includes a "Learn My Style" pipeline that can ingest existing `.drawio` XML files or images to generate new presets. This allows the skill to adapt to a team's existing visual standards by analyzing color frequencies and shape-to-label associations.

**Style Extraction Pipeline**
```mermaid
graph LR
    subgraph "Input Space"
        XML["Existing .drawio XML"]
        IMG["Reference PNG/JPG"]
    end

    subgraph "Extraction Logic (Code Entities)"
        Extractor["Extraction Engine"]
        XMLParser["XML Attribute Tokenizer"]
        VisionAnalysis["HSL Hue Banding & Quantization"]
    end

    subgraph "Output"
        SchemaVal["styles/schema.json Validation"]
        NewPreset["New .json Preset"]
    end

    XML --> XMLParser
    IMG --> VisionAnalysis
    XMLParser --> Extractor
    VisionAnalysis --> Extractor
    Extractor --> SchemaVal
    SchemaVal --> NewPreset
```
**Sources:** [styles/schema.json:14-22](), [SKILL.md:126-135]()

---

## Sub-pages

### [4.1 Built-in Style Presets](#)
Detailed reference for the three shipped presets (`default`, `corporate`, `handdrawn`). Includes palette slot definitions, role-to-palette mappings, and extras like `sketch` mode.
*See: [styles/built-in/default.json](), [styles/built-in/corporate.json](), [styles/built-in/handdrawn.json]()*

### [4.2 Preset Schema & Validation](#)
Technical documentation for `styles/schema.json`. Covers `colorPair` formats, version constraints, and the validation rules applied during generation.
*See: [styles/schema.json]()*

### [4.3 Style Learning & Extraction Pipeline](#)
Deep dive into the extraction path: how the system tokenizes `style=` attributes, performs frequency analysis on palettes, and uses silhouette classification for images.
*See: [SKILL.md:126-145]()*

---

