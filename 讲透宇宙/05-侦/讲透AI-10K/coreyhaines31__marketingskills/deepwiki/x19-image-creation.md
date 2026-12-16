<!-- source: DeepWiki mcp.deepwiki.com · repo coreyhaines31/marketingskills · extra page Image Creation · fetched 2026-11-19 -->

# Image Creation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/image/SKILL.md](skills/image/SKILL.md)
- [skills/image/references/ai-image-prompting.md](skills/image/references/ai-image-prompting.md)
- [skills/video/SKILL.md](skills/video/SKILL.md)
- [skills/video/evals/evals.json](skills/video/evals/evals.json)
- [skills/video/references/ai-video-prompting.md](skills/video/references/ai-video-prompting.md)
- [skills/video/references/code-rendered-product-films.md](skills/video/references/code-rendered-product-films.md)
- [tools/integrations/heygen.md](tools/integrations/heygen.md)
- [tools/integrations/hyperframes.md](tools/integrations/hyperframes.md)

</details>



The `image` skill provides a comprehensive framework for creating and optimizing marketing visuals using a combination of AI generation models, professional design tools, and technical optimization techniques [skills/image/SKILL.md:10-11](). It enables the production of blog heroes, social graphics, product mockups, and brand assets while enforcing performance standards like WebP compression [skills/image/SKILL.md:3]().

## Purpose and Scope

This page documents the internal mechanics and operational guidelines of the `image` skill (`skills/image/SKILL.md`) and its associated prompting references (`skills/image/references/ai-image-prompting.md`). It covers model selection criteria, structured prompting formulas, platform-specific aspect ratios, and web optimization practices.

Sources: [skills/image/SKILL.md:1-11](), [skills/image/references/ai-image-prompting.md:1-3]()

---

## System Overview & Context Resolution

When invoked, the skill initializes by checking for product marketing context in `.agents/product-marketing.md` to ensure brand voice, target audience (ICP), and positioning guidelines are integrated prior to asset drafting [skills/image/SKILL.md:14-16](). 

The system routes user intents through a decision tree that evaluates whether a task requires text rendering, multi-image brand consistency, native in-place editing, or bulk generation [skills/image/SKILL.md:68-93]().

```mermaid
graph TD
    "User_Request"["User_Request"] --> "Check_Text_Requirement"["CheckTextRequirement"]
    "Check_Text_Requirement" -- "Yes" --> "Ideogram_3.0"["Ideogram3Engine"]
    "Check_Text_Requirement" -- "No" --> "Check_Consistency"["CheckConsistency"]
    
    "Check_Consistency" -- "Yes" --> "Flux_Model"["FluxReferenceEngine"]
    "Check_Consistency" -- "No" --> "Check_Edit"["CheckEditRequirement"]
    
    "Check_Edit" -- "Yes" --> "Gemini_Nano"["GeminiNanoBananaEngine"]
    "Check_Edit" -- "No" --> "General_Gen"["GPTImageEngine"]

    subgraph "Natural Language Space"
    "User_Request"
    end

    subgraph "Code Entity Space"
    "Ideogram_3.0"
    "Flux_Model"
    "Gemini_Nano"
    "General_Gen"
    end
```

Sources: [skills/image/SKILL.md:14-93](), [skills/image/references/ai-image-prompting.md:129-176]()

---

## AI Generation Model Selection

The skill maintains an active registry of generation engines, mapping platform capabilities against specific marketing requirements [skills/image/SKILL.md:54-65](). Note that legacy DALL-E 3 is fully deprecated, and OpenAI models have transitioned to the `gpt-image-2.5-sunburst` and `gpt-image-2.5-flare` family [skills/image/SKILL.md:66]().

### Model Comparison Matrix

| Model | Primary Strength | API Endpoint / Interface | Text Capability |
| :--- | :--- | :--- | :--- |
| **Gemini (Nano Banana)** | All-around, native editing, multi-image ref | `ai.google.dev/gemini-api` [skills/image/SKILL.md:58]() | Good |
| **Flux (BFL)** | Photorealism, brand consistency | `docs.bfl.ai` [skills/image/SKILL.md:59]() | Limited |
| **Ideogram 3.0** | Typography & Branded graphics | `developer.ideogram.ai` [skills/image/SKILL.md:60]() | Best |
| **GPT Image** | General purpose, native ChatGPT | `platform.openai.com` [skills/image/SKILL.md:61]() | Decent |
| **Recraft V3** | Vector & Illustrative assets | `recraft.ai/docs` [skills/image/SKILL.md:63]() | Strong |

Sources: [skills/image/SKILL.md:54-66]()

---

## Prompting Formula & Execution

Effective generation relies on a deterministic prompting structure to minimize hallucinations and stylistic drift [skills/image/SKILL.md:97-103]().

```
[Subject] + [Setting/Context] + [Visual Style] + [Lighting] + [Composition] + [Technical Specs]
```

### Execution Pipeline

```mermaid
sequenceDiagram
    participant U as "User"
    participant S as "ImageSkill[skills/image/SKILL.md]"
    participant PMC as "ProductMarketingContext[.agents/product-marketing.md]"
    participant AI as "AIEngine[ai-image-prompting.md]"
    participant OPT as "OptimizationPipeline[sharp/webp]"

    U->>S: "Generate blog hero"
    S->>PMC: Read brand guidelines
    S->>AI: Build prompt via [Subject+Setting+Style+Lighting]
    AI-->>S: Return raw asset buffer
    S->>OPT: Convert format & compress
    OPT-->>S: Output WebP asset
    S-->>U: Deliver final visual
```

Sources: [skills/image/SKILL.md:14-33](), [skills/image/references/ai-image-prompting.md:9-13](), [skills/image/references/ai-image-prompting.md:194-204]()

---

## Aspect Ratios & Platform Specifications

Visual assets must adhere to exact canvas bounds depending on their destination placement [skills/image/references/ai-image-prompting.md:155-166]().

| Placement | Aspect Ratio | Target Dimensions (px) |
| :--- | :--- | :--- |
| **Blog Hero / OG Image** | 1.91:1 | 1200 x 630 [skills/image/references/ai-image-prompting.md:23]() |
| **Social Media Square** | 1:1 | 1080 x 1080 [skills/image/references/ai-image-prompting.md:32]() |
| **TikTok / Reels / Shorts** | 9:16 | 1080 x 1920 [skills/image/references/ai-image-prompting.md:162]() |
| **Profile Banner (X)** | 3:1 | 1500 x 500 [skills/image/references/ai-image-prompting.md:48]() |
| **Product Hunt Gallery** | 1.67:1 | 1270 x 760 [skills/image/references/ai-image-prompting.md:56]() |

Sources: [skills/image/references/ai-image-prompting.md:23-56](), [skills/image/references/ai-image-prompting.md:155-166]()

---

## OG Image Generation & Web Optimization

To ensure optimal web performance and search engine presentation, the system applies strict post-generation transformation rules:
1. **Format Standardization**: Convert raster outputs to **WebP** for 25-34% reduction in file size compared to equivalent JPEGs [skills/image/SKILL.md:3]().
2. **Open Graph Compliance**: Enforce strict `1200x630` boundary constraints for social sharing cards [skills/image/references/ai-image-prompting.md:23]().
3. **Automated Compression**: Integrate with asset optimization libraries such as `sharp` or `imagemin` within deployment pipelines [skills/image/SKILL.md:10-11]().

Sources: [skills/image/SKILL.md:3](), [skills/image/SKILL.md:10-11](), [skills/image/references/ai-image-prompting.md:23]()

---

## Related Skills

- **ad-creative**: Manages specialized paid ad creative specifications and programmatic ad variants [skills/image/SKILL.md:3]().
- **video**: Handles motion production, programmatic video (`Hyperframes` / `Remotion`), and AI generation models [skills/image/SKILL.md:3](), [skills/video/SKILL.md:3]().
- **social**: Governs content distribution strategy, posting cadence, and channel-specific formatting [skills/image/SKILL.md:3]().

Sources: [skills/image/SKILL.md:3](), [skills/video/SKILL.md:3]()

---

