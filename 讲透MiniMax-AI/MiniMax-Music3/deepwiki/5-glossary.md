<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-Music3 · page 5 Glossary · fetched 2026-12-14 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [skills/README.md](skills/README.md)
- [skills/music-caption-rewriter/SKILL.md](skills/music-caption-rewriter/SKILL.md)
- [skills/music-caption-rewriter/references/genre-router.md](skills/music-caption-rewriter/references/genre-router.md)
- [skills/music-caption-rewriter/references/index-general-pop-ballad.md](skills/music-caption-rewriter/references/index-general-pop-ballad.md)
- [skills/music-caption-rewriter/templates/acoustic-folk-singer-songwriter_0001.txt](skills/music-caption-rewriter/templates/acoustic-folk-singer-songwriter_0001.txt)

</details>



This page provides definitions for codebase-specific terms, architectural components, and domain concepts used in the **MiniMax Music 3** system and the `music-caption-rewriter` skill. It serves as a technical reference for engineers onboarding to the music generation pipeline and the agent-based prompt engineering workflow.

## Core Model Architecture

The MiniMax Music 3 model utilizes a **Hybrid-LM** architecture that bifurcates the generation process into global semantic modeling and local acoustic modeling [README.md:51-53]().

| Term | Definition | Implementation Detail |
| :--- | :--- | :--- |
| **Global LLM** | An 8B parameter model based on Qwen3-8B [README.md:55-58](). | Models long-range musical structure and predicts the first RVQ codebook frame-by-frame [README.md:55-56](). |
| **Local LLM** | A 0.6B parameter model focused on acoustic detail [README.md:53-57](). | Predicts the remaining seven acoustic codebooks within each frame to restore fine-grained information [README.md:56-57](). |
| **RVQ (Residual Vector Quantization)** | A 8-layer tokenization method for audio [README.md:84-85](). | Layer 1 (semantic) has 16,384 entries; Layers 2-8 (acoustic) have 1,024 entries each [README.md:86-88](). |
| **Flow Matching** | A 2.4B parameter module for hidden-state synthesis [README.md:71-71](). | Processes fused hidden states from both LLMs to generate Flow-VAE latents [README.md:67-73](). |
| **Flow-VAE** | A Variational Autoencoder adapted from MiniMax Speech [README.md:80-80](). | Includes a 123M parameter decoder that produces the final 32 kHz stereo audio [README.md:75-77](). |

### Data Flow: Hidden-State Synthesis
Unlike traditional discrete token decoding, the inference path uses continuous representations to preserve vocal articulation and instrumental texture [README.md:60-63]().

```mermaid
graph TD
    subgraph "LLM_Stage [GPU 0]"
        A["Global_LLM (8B)"] -- "Semantic Tokens (RVQ L1)" --> B["Local_LLM (0.6B)"]
        B -- "Acoustic Tokens (RVQ L2-8)" --> C["Hidden State Fusion"]
    end

    subgraph "Synthesis_Stage [GPU 1]"
        C -- "Fused Continuous States" --> D["Flow_Matching (2.4B)"]
        D -- "Latent Space" --> E["Flow_VAE_Decoder (123M)"]
        E --> F["32 kHz Stereo WAV"]
    end
    
    style A stroke-dasharray: 5 5
    style B stroke-dasharray: 5 5
```
**Sources:** [README.md:55-78](), [README.md:107-111]()

---

## Music 3.0 Structured Caption

The `music-caption-rewriter` skill produces a standardized three-section format designed to maximize the control surface of the MiniMax Music 3 API [skills/README.md:52-60]().

### 1. Global Metadata
Defines the foundational attributes of the track [README.md:45-45]().
*   **Key/Scale:** Musical tonality (e.g., "C major", "G minor") [skills/music-caption-rewriter/templates/acoustic-folk-singer-songwriter_0001.txt:2-2]().
*   **BPM:** Beats Per Minute. Ranges or qualitative descriptions are preferred unless specific [skills/music-caption-rewriter/SKILL.md:132-132]().
*   **Global Emotional Progression:** The overarching mood arc (e.g., "solitary to hopeful") [skills/music-caption-rewriter/templates/acoustic-folk-singer-songwriter_0001.txt:3-3]().

### 2. Vocal Details
Specifications for vocal performance or melodic leads in instrumental tracks [README.md:46-46]().
*   **Vocal Timbre:** The "color" or quality of the voice (e.g., "textured, slightly raspy baritone") [skills/music-caption-rewriter/templates/acoustic-folk-singer-songwriter_0001.txt:7-7]().
*   **Vocal FX:** Restrained processing directives like "short-room reverb" [skills/music-caption-rewriter/templates/acoustic-folk-singer-songwriter_0001.txt:10-10]().

### 3. Arrangement
A section-by-section timeline of the song's evolution [README.md:47-47]().
*   **Instrument Lifecycle:** Description of when primary and secondary instruments enter or exit [skills/music-caption-rewriter/templates/acoustic-folk-singer-songwriter_0001.txt:12-14]().
*   **Groove & Foundation:** The rhythmic pulse and its development across the timeline [skills/music-caption-rewriter/templates/acoustic-folk-singer-songwriter_0001.txt:15-15]().

**Sources:** [README.md:43-49](), [skills/music-caption-rewriter/SKILL.md:128-146](), [skills/music-caption-rewriter/templates/acoustic-folk-singer-songwriter_0001.txt:1-16]()

---

## Skill Logic & Progressive Disclosure

The `music-caption-rewriter` skill uses a static, text-based library to assist the agent in generating captions without needing external databases [skills/README.md:93-93]().

| Entity | Role in Codebase | Location |
| :--- | :--- | :--- |
| **Music Brief** | A private internal representation of the user's intent used by the agent to resolve constraints [skills/music-caption-rewriter/SKILL.md:37-49](). | Logic defined in `SKILL.md` |
| **Genre Router** | The entry point for mapping user keywords to one of 18 style families [skills/music-caption-rewriter/SKILL.md:28-28](). | `references/genre-router.md` |
| **Style Family Index** | A collection of "compact style cards" containing metadata and template paths [skills/README.md:73-73](). | `references/index-*.md` |
| **Foundation** | The reference selected to provide the primary musical identity and groove [skills/music-caption-rewriter/SKILL.md:100-100](). | Selection logic in `SKILL.md` |
| **Modifier** | A reference used for secondary genres, cultural colors, or production textures [skills/music-caption-rewriter/SKILL.md:101-101](). | Selection logic in `SKILL.md` |

### Progressive Disclosure Workflow
This diagram maps the natural language intent to the specific file entities the agent interacts with during the `music-caption-rewriter` execution.

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserIntent["'A dark techno track with a Chinese flute'"]
    end

    subgraph "Code Entity Space"
        Router["genre-router.md"]
        FamilyIndex["index-club-edm-house-trance.md"]
        TemplateFile["templates/techno-dark_0001.txt"]
        Output["Structured Caption Output"]
    end

    UserIntent -- "1. Parse Brief" --> Router
    Router -- "2. Primary Family" --> FamilyIndex
    FamilyIndex -- "3. Select Card" --> TemplateFile
    TemplateFile -- "4. Synthesis" --> Output

    style Router stroke-width:2px
    style FamilyIndex stroke-width:2px
    style TemplateFile stroke-width:2px
```
**Sources:** [skills/music-caption-rewriter/SKILL.md:22-35](), [skills/music-caption-rewriter/references/genre-router.md:1-12](), [skills/music-caption-rewriter/references/index-general-pop-ballad.md:5-7]()

---

## Technical Terms & Abbreviations

*   **API Endpoint:** `/v1/audio/speech`. The shared interface used to generate music by passing lyrics in `input` and captions in `instructions` [README.md:114-117]().
*   **sgl-omni:** The serving engine (`sgl-omni serve`) used to host the MiniMax Music 3 model [README.md:101-104]().
*   **Max New Tokens:** An API parameter (default ~9000) that determines the generated audio length [README.md:125-125]().
*   **Section Tags:** Bracketed directives in lyrics (e.g., `[Intro]`, `[Chorus]`) that the model uses for structural guidance [README.md:40-40]().
*   **Progressive Disclosure:** A design pattern where the agent only reads specific files (Router -> Index -> Template) to avoid context window overflow [skills/music-caption-rewriter/SKILL.md:71-83]().

**Sources:** [README.md:101-129](), [skills/music-caption-rewriter/SKILL.md:8-10]()