<!-- source: DeepWiki mcp.deepwiki.com · repo Anil-matcha/Open-Generative-AI · page 8 Prompt Engineering Utilities · fetched 2026-11-12 -->

# Prompt Engineering Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/studio/src/components/CinemaStudio.jsx
- src/components/CinemaStudio.js
- src/lib/promptUtils.js
- src/styles/global.css

</details>



The `promptUtils.js` module serves as the translation layer between high-level cinematic parameters and natural language prompts. It provides the structured data and logic necessary to transform user-selected camera rigs into the descriptive strings required by generative models, specifically the `nano-banana-pro` model used in Cinema Studio.

## Overview of Prompting Strategies

The utility module categorizes prompt construction into two main approaches:
1.  **General Enhancement**: A collection of tags and quick-start presets used across the Image and Video studios to improve output quality.
2.  **Layered Cinematic Prompting**: A specialized strategy that maps physical camera properties (sensor size, lens glass, focal length, and f-stop) to descriptive language.

### Code-to-Language Mapping
The following diagram illustrates how the `CinemaStudio.js` state maps through `promptUtils.js` to create the final prompt sent to the API.

**Cinema Studio Prompt Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NP["'shot on a modular 8k digital cinema camera'"]
        LP["'using a vintage prime lens at 35mm'"]
        AP["'shallow depth of field, creamy bokeh'"]
    end

    subgraph "Code Entity Space (promptUtils.js)"
        CM["CAMERA_MAP"]
        LM["LENS_MAP"]
        FP["FOCAL_PERSPECTIVE"]
        AE["APERTURE_EFFECT"]
        BNBP["buildNanoBananaPrompt()"]
    end

    subgraph "UI State (CinemaStudio.js)"
        CS["currentSettings.camera"]
        LS["currentSettings.lens"]
        FS["currentSettings.focal"]
        AS["currentSettings.aperture"]
    end

    CS --> CM
    LS --> LM
    FS --> FP
    AS --> AE

    CM --> BNBP
    LM --> BNBP
    FP --> BNBP
    AE --> BNBP

    BNBP --> NP
    BNBP --> LP
    BNBP --> AP
```
Sources: [src/lib/promptUtils.js:19-55](), [src/components/CinemaStudio.js:12-20]()

---

## Cinematic Lookup Tables

The module exports several constant objects that translate technical camera specifications into descriptive phrases. These are consumed by the `CameraControls` component to render the UI and by the prompt builder to generate the final string.

| Table Name | Purpose | Example Mapping |
|:---|:---|:---|
| `CAMERA_MAP` | Maps UI names to sensor/body descriptions | `"Modular 8K Digital"` → `"modular 8K digital cinema camera"` |
| `LENS_MAP` | Maps lens types to glass characteristics | `"Vintage Prime"` → `"vintage prime lens"` |
| `FOCAL_PERSPECTIVE` | Maps numeric focal lengths to visual perspective | `35` → `"natural cinematic perspective"` |
| `APERTURE_EFFECT` | Maps f-stops to depth of field descriptions | `"f/1.4"` → `"shallow depth of field, creamy bokeh"` |

Sources: [src/lib/promptUtils.js:19-55](), [packages/studio/src/components/CinemaStudio.jsx:27-48]()

---

## Layered Prompting Strategy

The core logic for Cinema Studio resides in the `buildNanoBananaPrompt` function. This function implements a "layered" strategy where the user's base description is augmented with technical metadata and hardcoded quality tags.

**Prompt Construction Flow**
```mermaid
graph LR
    subgraph "Input"
        B["Base Prompt"]
    end

    subgraph "Transformation (buildNanoBananaPrompt)"
        T1["Camera Body Layer"]
        T2["Lens & Focal Layer"]
        T3["Aperture & Bokeh Layer"]
        T4["Quality & Lighting Tags"]
    end

    subgraph "Output"
        Final["Final Compiled Prompt"]
    end

    B --> T1
    T1 --> T2
    T2 --> T3
    T3 --> T4
    T4 --> Final
```

For a detailed breakdown of how these layers are concatenated and the specific quality tags used (such as "natural color science" and "8K resolution"), see [Cinema Prompt Builder](#8.1).

Sources: [src/lib/promptUtils.js:66-92](), [packages/studio/src/components/CinemaStudio.jsx:138-166]()

---

## General Utilities

Beyond cinema-specific logic, the module contains general-purpose structures for the broader application:

*   **`ENHANCE_TAGS`**: Categories of keywords (Quality, Lighting, Mood, Style) used to programmatically "enhance" simple user prompts [src/lib/promptUtils.js:1-6]().
*   **`QUICK_PROMPTS`**: A registry of preset prompts for common use cases like "Portrait", "Sci-Fi", and "Architecture", providing users with high-quality starting points [src/lib/promptUtils.js:8-17]().

---

## Child Pages

- [Cinema Prompt Builder](#8.1) — Deep dive into `buildNanoBananaPrompt`: how camera body, lens type, focal length, and aperture selections are translated into natural language prompt segments, the hardcoded quality tags, and the nano-banana-pro model contract.
- [Cinema Asset Library](#8.2) — Documents the `public/assets/cinema/` directory: the 20 WebP preview images for camera bodies, lenses, and aperture settings used by `CameraControls.js` to render visual selectors in the Cinema Studio overlay. For mapping of these assets, see `ASSET_URLS` in [packages/studio/src/components/CinemaStudio.jsx:107-129]().

---

