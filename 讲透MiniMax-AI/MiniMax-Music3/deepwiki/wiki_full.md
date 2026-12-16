# Page: MiniMax Music 3 — Overview

# MiniMax Music 3 — Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [figures/Music3.png](figures/Music3.png)
- [figures/logo.svg](figures/logo.svg)
- [figures/music3.0-Architecture-Diagram.png](figures/music3.0-Architecture-Diagram.png)

</details>



**MiniMax Music 3** is a high-performance music generation system capable of creating complete, structurally coherent songs up to five minutes in length [README.md:18-20](). The system produces 32 kHz, 16-bit stereo WAV audio featuring expressive vocals and evolving arrangements [README.md:22-22]().

The core innovation of MiniMax Music 3 is its **Hybrid-LM** architecture, which separates long-range musical structure from local acoustic details, and a **Continuous Hidden-State Synthesis** path that preserves richer audio information than discrete tokens alone [README.md:51-63]().

### System Architecture
The generation pipeline follows a hierarchical approach, moving from natural language instructions to discrete semantic tokens, and finally to continuous waveform synthesis.

**High-Level Flow:**
1.  **Input**: The user provides **Lyrics** (with optional section tags like `[Chorus]`) and a **Music Description** [README.md:38-41]().
2.  **Hybrid-LM**:
    *   **Global LLM (8B)**: An 8B parameter model (initialized from Qwen3-8B) that predicts the first RVQ codebook to model long-range semantics [README.md:53-58]().
    *   **Local LLM (0.6B)**: A 0.6B parameter model that predicts the remaining seven acoustic codebooks to restore fine-grained detail [README.md:53-58]().
3.  **Synthesis**: The final hidden states of both LLMs are fused and passed through a **Flow Matching** module (2.4B) and a **Flow-VAE Decoder** (123M) to produce the final audio [README.md:64-80]().

#### Natural Language to Code Entity Mapping
The following diagram illustrates how conceptual components map to specific system entities and deployment configurations.

**System Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Input"
        A["Lyrics & Section Tags"]
        B["Music Description"]
    end

    subgraph "Code Entity Space (Hybrid-LM)"
        C["Global LLM (8B)"]
        D["Local LLM (0.6B)"]
        E["RVQ Tokenizer (8 Layers)"]
        
        C -- "predicts" --> E1["Semantic Codebook (16,384)"]
        D -- "predicts" --> E2["Acoustic Codebooks (7 x 1,024)"]
    end

    subgraph "Synthesis Path"
        F["Hidden-state Fusion"]
        G["Flow Matching (2.4B)"]
        H["Flow-VAE Decoder (123M)"]
    end

    A & B --> C
    C & D --> F
    F --> G --> H
    H --> I["32 kHz Stereo WAV"]
```
Sources: [README.md:51-89]()

### Operational Pipeline
When deployed via the REST API, the system maps these components across multiple GPUs to handle the computational load of the 8B and 2.4B parameter modules.

**Deployment & API Pipeline**
```mermaid
graph LR
    subgraph "API Endpoint: /v1/audio/speech"
        REQ["JSON Request"]
        INS["instructions"]
        INP["input (lyrics)"]
    end

    subgraph "GPU 0: Autoregressive Generation"
        GLB["Qwen3-8B Global LLM"]
        LOC["0.6B Local LLM"]
    end

    subgraph "GPU 1: Waveform Synthesis"
        FM["Flow Matching (2.4B)"]
        VAE["Flow-VAE Decoder"]
    end

    REQ --> INS & INP
    INS & INP --> GLB
    GLB --> LOC
    LOC -- "Fused Hidden States" --> FM
    FM --> VAE
    VAE --> OUT["minimax_music3.wav"]
```
Sources: [README.md:99-129]()

### Structured Control
For precise music generation, the system utilizes a **Structured Caption** format. This format organizes the `instructions` parameter into three distinct categories to ensure the model follows both global style and temporal development [README.md:43-49]().

| Section | Key Elements |
| :--- | :--- |
| **Global Metadata** | Genre, subgenre, BPM, key, scale, emotional progression, and production profile. |
| **Vocal Details** | Gender, timbre, performance style, harmonies, and vocal effects. |
| **Arrangement** | Instruments, groove, percussion, textures, and spatial effects. |

### Navigation
To explore specific areas of the MiniMax Music 3 system, refer to the following pages:

*   **[Model Architecture & Generation Pipeline](#1.1)**: Details on the RVQ tokenization, the training of the Hybrid-LM, and the mathematics of Flow Matching and Flow-VAE synthesis.
*   **[Serving & REST API](#1.2)**: Technical guide for deploying the model using `sgl-omni`, managing multi-GPU environments, and detailed API request/response specifications.
*   **[music-caption-rewriter Skill](#2)**: Documentation for the agent skill that transforms simple user prompts into the high-quality Structured Captions required for optimal generation.
*   **[Genre Reference Library](#3)**: The database of 1,000+ templates and genre routing rules used to provide stylistic consistency.

Sources: [README.md:43-50](), [README.md:91-129]()

---

# Page: Model Architecture & Generation Pipeline

# Model Architecture & Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [figures/Music3.png](figures/Music3.png)
- [figures/music3.0-Architecture-Diagram.png](figures/music3.0-Architecture-Diagram.png)

</details>



The MiniMax Music 3 system is built upon a **Hybrid-LM** architecture that bifurcates music generation into global structural modeling and local acoustic refinement. This hierarchical approach allows the model to maintain long-range coherence for songs up to five minutes in length while preserving high-fidelity stereo audio quality [README.md:18-23]().

## System Architecture Overview

The generation pipeline transitions from discrete semantic tokens to continuous hidden-state synthesis, bypassing the limitations of traditional discrete-only decoders during inference [README.md:84-90]().

### The Hybrid-LM Design
The model consists of two primary Large Language Models (LLMs) working in tandem:
1.  **Global LLM (8B):** Initialized from Qwen3-8B, this model predicts the first Residual Vector Quantization (RVQ) codebook. It is responsible for the song's semantic progression, including melody, rhythm, and structural sections (e.g., Intro, Chorus, Outro) [README.md:53-58]().
2.  **Local LLM (0.6B):** This smaller model predicts the remaining seven acoustic codebooks within each frame to restore fine-grained detail [README.md:53-57]().

### Music Tokenization (RVQ)
The training process utilizes an 8-layer Residual Vector Quantization (RVQ) scheme:
*   **Layer 1 (Semantic):** 16,384 entries capturing core musical structure [README.md:84-86]().
*   **Layers 2-8 (Acoustic):** 1,024 entries per layer capturing residual acoustic details [README.md:87-88]().

### Data Flow: From Lyrics to Audio
The following diagram illustrates the transition from natural language inputs to the final 32 kHz stereo output.

**Figure 1.1.1: Generation Pipeline and Code Entity Mapping**
```mermaid
graph TD
    subgraph "Input Space"
        Lyrics["Lyrics [input]"]
        MusicBrief["Music Description [instructions]"]
    end

    subgraph "Autoregressive Generation (GPU 0)"
        Qwen["Global LLM (Qwen3-8B)"]
        LocalLLM["Local LLM (0.6B)"]
        RVQ["8-Layer RVQ Codebooks"]
    end

    subgraph "Continuous Synthesis (GPU 1)"
        Fusion["Hidden-State Fusion"]
        FlowMatch["Flow Matching (2.4B)"]
        VAE["Flow-VAE Latent Space"]
        Decoder["Flow-VAE Decoder (123M)"]
    end

    Lyrics --> Qwen
    MusicBrief --> Qwen
    Qwen -->|Predicts Codebook 1| RVQ
    Qwen -->|Hidden States| Fusion
    LocalLLM -->|Predicts Codebooks 2-8| RVQ
    LocalLLM -->|Hidden States| Fusion
    Fusion --> FlowMatch
    FlowMatch --> VAE
    VAE --> Decoder
    Decoder --> Audio["32 kHz Stereo WAV"]

    style Qwen stroke-width:2px
    style Decoder stroke-width:2px
```
Sources: [README.md:53-78](), [README.md:109-111](), [README.md:114-129]()

---

## Continuous Hidden-State Synthesis

A key innovation in MiniMax Music 3 is the **Continuous Hidden-State Synthesis** path. Unlike standard LLM-to-Audio pipelines that decode solely from discrete tokens, this system fuses the final hidden states of both the Global and Local LLMs [README.md:60-63]().

### Synthesis Path Components
| Component | Parameter Count | Function |
| :--- | :--- | :--- |
| **Flow Matching** | 2.4B | Models the distribution of audio latents conditioned on fused LLM states [README.md:71](). |
| **Flow-VAE Decoder** | 123M | Decodes latent representations into 32 kHz, 16-bit stereo waveform [README.md:75-77](). |

This path preserves richer acoustic information for vocal articulation and instrumental texture compared to decoding from discrete RVQ tokens [README.md:62-63]().

**Figure 1.1.2: Synthesis Path Detail**
```mermaid
graph LR
    H_Global["Global Hidden States"] --> Fusion["Fusion Module"]
    H_Local["Local Hidden States"] --> Fusion
    Fusion --> FM["Flow Matching (2.4B)"]
    FM --> Latent["Flow-VAE Latent"]
    Latent --> DAV["Flow-VAE Decoder (123M)"]
    DAV --> Output["32 kHz Stereo Audio"]
```
Sources: [README.md:64-78](), [README.md:89-90]()

---

## Operational Constraints & Serving

The model is deployed using `sgl-omni` and requires a multi-GPU setup to handle the split between autoregressive generation and flow-based synthesis [README.md:101-105]().

### Hardware Mapping
| Resource | Task |
| :--- | :--- |
| **GPU 0** | Qwen3-8B execution and 8-codebook RVQ autoregressive generation [README.md:109]() |
| **GPU 1** | Flow Matching (2.4B) and Flow-VAE waveform decoding [README.md:110]() |

### Inference Limits
*   **Audio Length:** Supports up to 5 minutes of continuous audio [README.md:20]().
*   **Token Limit:** Controlled via `max_new_tokens` (e.g., 9000 tokens for long-form generation) [README.md:125]().
*   **Sample Rate:** Fixed at 32 kHz stereo [README.md:77]().

### API Parameters
The model is accessed via the `/v1/audio/speech` endpoint, mapping music-specific inputs to standard speech fields:
*   `input`: Contains the **Lyrics**, including structural tags like `[Chorus]` or `[Bridge]` [README.md:121]().
*   `instructions`: Contains the **Music Description** (Structured Caption) [README.md:122]().
*   `model`: Must be set to `minimax_ttm` [README.md:120]().

Sources: [README.md:99-129]()

---

# Page: Serving & REST API

# Serving & REST API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/minimax_ttm.wav](assets/minimax_ttm.wav)

</details>



This page details the deployment and programmatic interaction with MiniMax Music 3. The system leverages **sgl-omni** for high-performance serving and exposes a RESTful interface compatible with the shared speech API specification.

## Deployment with sgl-omni

MiniMax Music 3 is served using **sgl-omni**, an extension of the SGLang runtime designed for multimodal models. The deployment architecture distributes the generation pipeline across two CUDA GPUs to handle the computational load of the Global/Local LLMs and the subsequent Flow Matching synthesis [README.md:99-105]().

### Hardware Mapping
The inference process is split to optimize memory and compute throughput:
*   **GPU 0**: Executes the **8B Global LLM** (Qwen3-based) and the **0.6B Local LLM**. It handles the autoregressive generation of the eight RVQ codebooks [README.md:107-109]().
*   **GPU 1**: Executes the **2.4B Flow Matching** module and the **123M Flow-VAE Decoder** to perform waveform synthesis from fused hidden states [README.md:110-111]().

### Launch Command
To start the server, navigate to the SGLang-Omni repository and point to the downloaded model weights:
```bash
sgl-omni serve --model-path MiniMaxAI/MiniMax-Music3 --port 8000
```
[README.md:103-105]()

**Sources:** [README.md:99-111]()

## REST API Specification

MiniMax Music 3 utilizes the `/v1/audio/speech` endpoint. While the endpoint name refers to "speech," the model is invoked by specifying `minimax_ttm` (Text-to-Music) as the model parameter [README.md:117-120]().

### Request Parameters

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `model` | String | Must be set to `minimax_ttm` to route to the Music 3 engine [README.md:120-120](). |
| `input` | String | The **Lyrics** of the song. Supports section tags like `[Verse]`, `[Chorus]`, etc [README.md:121-121](). |
| `instructions` | String | The **Music Description** (Structured Caption) defining style, vocals, and arrangement [README.md:122-122](). |
| `response_format` | String | The output container format. Recommended: `wav` [README.md:123-123](). |
| `max_new_tokens` | Integer | Controls generation length. A value of `9000` is typical for full-song generation [README.md:125-125](). |
| `seed` | Integer | Deterministic seed for reproducible generations [README.md:124-124](). |
| `stream` | Boolean | Whether to stream audio chunks. Set to `false` for complete file retrieval [README.md:126-126](). |

### Data Flow Diagram

The following diagram illustrates the transition from the REST request to the internal Hybrid-LM components.

**REST to Model Component Mapping**
```mermaid
graph TD
    subgraph "REST API Space"
        REQ["POST /v1/audio/speech"]
        INP["'input' (Lyrics)"]
        INS["'instructions' (Music Description)"]
    end

    subgraph "Code Entity Space (Hybrid-LM)"
        GLLM["Global LLM (8B)"]
        LLLM["Local LLM (0.6B)"]
        FUSION["Hidden-state Fusion"]
        FLOW["Flow Matching (2.4B)"]
        VAED["Flow-VAE Decoder (123M)"]
    end

    REQ --> INP
    REQ --> INS
    INP --> GLLM
    INS --> GLLM
    GLLM -- "First RVQ Codebook" --> LLLM
    GLLM -- "Hidden States" --> FUSION
    LLLM -- "Acoustic Codebooks & Hidden States" --> FUSION
    FUSION --> FLOW
    FLOW --> VAED
    VAED -- "32 kHz Stereo WAV" --> REQ
```
**Sources:** [README.md:51-78](), [README.md:117-128]()

## Implementation Detail: Request Execution

When a request is received, the system processes the `input` and `instructions` through the hierarchical autoregressive pipeline.

### Generation Sequence
1.  **Global Modeling**: The `Global LLM` (initialized from Qwen3-8B) processes the lyrics and instructions to predict the semantic structure (first RVQ codebook) [README.md:53-58]().
2.  **Local Detail**: The `Local LLM` restores the remaining seven acoustic codebooks within each frame [README.md:56-57]().
3.  **Continuous Synthesis**: Instead of using a discrete decoder, the system fuses the final hidden states of both LLMs [README.md:60-64]().
4.  **Waveform Decoding**: The fused states pass through `Flow Matching` and the `Flow-VAE Decoder` to produce the final audio [README.md:71-77]().

**System Component Interaction**
```mermaid
sequenceDiagram
    participant API as "REST API (/v1/audio/speech)"
    participant G as "Global LLM (GPU 0)"
    participant L as "Local LLM (GPU 0)"
    participant F as "Flow Matching & VAE (GPU 1)"

    API->>G: Send Lyrics (input) & Description (instructions)
    loop Autoregressive Generation
        G->>G: Predict Semantic Tokens
        G->>L: Provide Semantic Context
        L->>L: Predict Acoustic Tokens
    end
    G->>F: Forward Hidden States
    L->>F: Forward Hidden States
    F->>F: Flow Matching & VAE Decoding
    F->>API: Return wav audio data
```
**Sources:** [README.md:51-90](), [README.md:107-111]()

## Example Request

```bash
curl http://127.0.0.1:8000/v1/audio/speech \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "minimax_ttm",
    "input": "[Verse]\nMorning light filtering through the pine\n[Chorus]\nSoftly the world begins to breathe",
    "instructions": "A warm acoustic pop song with intimate female vocals, fingerpicked guitar, soft piano, and a gradual emotional build into a wide final chorus.",
    "response_format": "wav",
    "seed": 7,
    "max_new_tokens": 9000,
    "stream": false
  }' \
  --output minimax_music3.wav
```
[README.md:117-129]()

## Output Assets

The API produces high-fidelity audio with the following characteristics:
*   **Sample Rate**: 32 kHz [README.md:22-22]().
*   **Bit Depth**: 16-bit [README.md:22-22]().
*   **Channels**: Stereo [README.md:22-22]().
*   **Reference File**: A sample of the output generated by this system can be found at `assets/minimax_ttm.wav` [assets/minimax_ttm.wav:1-25]().

**Sources:** [README.md:22-22](), [assets/minimax_ttm.wav:1-25]()

---

# Page: music-caption-rewriter Skill

# music-caption-rewriter Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/README.md](skills/README.md)
- [skills/music-caption-rewriter/README.md](skills/music-caption-rewriter/README.md)
- [skills/music-caption-rewriter/SKILL.md](skills/music-caption-rewriter/SKILL.md)
- [skills/music-caption-rewriter/agents/openai.yaml](skills/music-caption-rewriter/agents/openai.yaml)

</details>



The `music-caption-rewriter` is a technical agent skill designed to transform natural-language musical descriptions and tagged lyrics into high-precision **Music 3.0 Structured Captions**. These captions serve as the `instructions` field for the MiniMax Music 3 REST API, enabling granular control over genre, vocal delivery, and section-by-section arrangement [skills/README.md:9-62]().

The skill is built on a "progressive disclosure" architecture, using a static, text-only library of 1,000 templates to synthesize original prompts without the need for external databases or embeddings [skills/music-caption-rewriter/SKILL.md:6-10]().

### Conceptual Architecture
The following diagram illustrates how the skill bridges the gap between a user's abstract musical intent and the structured technical input required by the Music 3.0 model.

**Intent to Structure Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (User Input)"
        A["User Prompt (Caption)"]
        B["Tagged Lyrics [Verse/Chorus]"]
        C["Constraints (e.g., 'no drums')"]
    end

    subgraph "Agent Entity Space (music-caption-rewriter)"
        D["Music Brief Builder"]
        E["Constraint Resolver"]
        F["Genre Router"]
        G["Reference Selector"]
        H["Timeline Planner"]
    end

    subgraph "Code Entity Space (Static Library)"
        I["references/genre-router.md"]
        J["references/index-*.md"]
        K["templates/*.txt"]
    end

    A & B & C --> D
    D --> E
    E --> F
    F --> I
    I --> J
    J --> G
    G --> K
    K --> H
    H --> L["Music 3.0 Structured Caption"]
```
Sources: [skills/music-caption-rewriter/SKILL.md:22-33](), [skills/README.md:64-75]()

---

### Core Components

#### 1. Input Processing & Music Brief
The skill accepts three primary inputs: a required natural-language `Caption`, optional `Lyrics` with bracketed section tags (e.g., `[Chorus]`), and optional `Constraints` [skills/README.md:40-47](). The agent constructs an internal **Music Brief** that classifies data points as `explicit`, `tagged`, `inferred`, or `unspecified` to ensure high-fidelity synthesis [skills/music-caption-rewriter/SKILL.md:37-54]().

#### 2. The Reference Library
The skill relies on a three-tier hierarchy of Markdown and text files:
*   **Genre Router**: Maps user cues to one of 18 style families [skills/README.md:72]().
*   **Family Indexes**: Contains compact "style cards" for quick comparison [skills/README.md:73]().
*   **Template Library**: 1,000 full-length caption templates used as stylistic references [skills/README.md:74]().

For details on the library structure and routing logic, see [Genre Reference Library](#3).

#### 3. Processing Pipeline
The agent follows a strict execution order:
1.  **Routing**: Identifies the primary style family via `genre-router.md`.
2.  **Selection**: Picks up to three templates to serve as `Foundation`, `Modifier`, and `Arrangement` references [skills/music-caption-rewriter/SKILL.md:98-103]().
3.  **Synthesis**: Generates a new caption, prioritizing explicit user constraints over reference defaults [skills/music-caption-rewriter/SKILL.md:55-70]().

For details, see [Skill Workflow & Processing Pipeline](#2.1).

---

### System Integration
The skill is designed for use within AI coding agents like Claude Code, Cursor, or Codex. It uses the `agents/openai.yaml` metadata file to define its identity and default behavior [skills/music-caption-rewriter/agents/openai.yaml:1-4]().

**Skill Invocation & Data Flow**
```mermaid
graph LR
    subgraph "Agent Environment"
        CLI["npx skills CLI"]
        SKILL["$music-caption-rewriter"]
        CONF["agents/openai.yaml"]
    end

    subgraph "External API"
        API["/v1/audio/speech"]
    end

    CLI -- "installs to" --> SKILL
    SKILL -- "produces 'instructions'" --> API
    B["User Lyrics"] -- "passed to 'input'" --> API
```
Sources: [skills/README.md:13-21](), [skills/README.md:62](), [skills/music-caption-rewriter/agents/openai.yaml:1-5]()

---

### Output Specification
The final output is a **Music 3.0 Structured Caption** containing exactly three sections:
*   **Global Metadata**: Genre, tempo, and production profile.
*   **Vocal Details**: Timbre, delivery, and harmony configuration.
*   **Arrangement**: A section-by-section timeline of instrument lifecycles.

For details, see [Output Format: Music 3.0 Structured Caption](#2.2).

### Installation & Usage
The skill can be installed via the `skills` CLI or manually by copying the `music-caption-rewriter` folder into the agent's local skills directory [skills/README.md:11-39]().

For details, see [Agent Integration & Installation](#2.3).

---
**Sources:**
*   [skills/README.md:1-96]()
*   [skills/music-caption-rewriter/README.md:1-96]()
*   [skills/music-caption-rewriter/SKILL.md:1-148]()
*   [skills/music-caption-rewriter/agents/openai.yaml:1-5]()

---

# Page: Skill Workflow & Processing Pipeline

# Skill Workflow & Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/README.md](skills/README.md)
- [skills/music-caption-rewriter/SKILL.md](skills/music-caption-rewriter/SKILL.md)

</details>



The `music-caption-rewriter` skill is a structured instruction set designed to transform natural language music descriptions and tagged lyrics into high-precision **Music 3.0 Structured Captions**. It operates as a deterministic pipeline within a coding agent, utilizing a static, text-based reference library to ensure musical accuracy and stylistic variety without external API calls or embeddings.

## High-Level Workflow Overview

The skill follows a strict eight-stage execution path. It employs **progressive disclosure** to minimize context window usage: the agent first identifies a style family, then compares compact cards, and finally reads only the specific templates required for synthesis [skills/music-caption-rewriter/SKILL.md:22-33]().

### Natural Language to Code Entity Mapping
The following diagram maps user-facing concepts to the specific file entities and internal logic structures defined in the codebase.

**Diagram: Pipeline Data Flow & Entity Mapping**
```mermaid
graph TD
    subgraph "Input Space"
        UserPrompt["User Prompt (Caption + Lyrics)"]
    end

    subgraph "Logic Space (SKILL.md)"
        Brief["Music Brief (Internal State)"]
        ConstraintRes["Constraint Resolver"]
        TimelinePlanner["Timeline Planner"]
    end

    subgraph "Reference Space (Code Entities)"
        Router["references/genre-router.md"]
        Index["references/index-*.md"]
        Template["templates/*.txt"]
    end

    UserPrompt --> Brief
    Brief --> ConstraintRes
    ConstraintRes --> Router
    Router -- "Selects Family" --> Index
    Index -- "Selects up to 3 Roles" --> Template
    Template --> TimelinePlanner
    TimelinePlanner -- "Renders" --> FinalOutput["Music 3.0 Structured Caption"]
```
**Sources:** [skills/music-caption-rewriter/SKILL.md:22-33](), [skills/README.md:68-75]()

---

## 1. Building the Music Brief
The pipeline begins by extracting musical intent into a private **Music Brief**. This internal representation categorizes values as `explicit`, `tagged`, `inferred`, or `unspecified` [skills/music-caption-rewriter/SKILL.md:37-49]().

*   **Genre & Mood:** Macro genre, subgenres, and emotional arc.
*   **Vocal Profile:** Gender, register, timbre, and delivery.
*   **Structure:** Section tags (e.g., `[Verse]`, `[Chorus]`) extracted from the `Lyrics` input.
*   **Production:** Spatial character and core instrument palette.

**Sources:** [skills/music-caption-rewriter/SKILL.md:37-54]()

## 2. Constraint Resolution & Precedence
When inputs conflict, the skill applies a fixed precedence hierarchy to ensure the user's explicit intent is preserved over template defaults [skills/music-caption-rewriter/SKILL.md:55-64]().

| Precedence | Level | Source |
| :--- | :--- | :--- |
| 1 (Highest) | **Explicit** | Direct user requirements and exclusions. |
| 2 | **Tagged** | Section-local directives within bracketed lyric tags. |
| 3 | **Strong Inference** | Implications from the user's natural language Caption. |
| 4 | **Reference** | Characteristics inherited from selected templates. |
| 5 (Lowest) | **Default** | Conservative musical defaults (e.g., 4/4 time). |

**Sources:** [skills/music-caption-rewriter/SKILL.md:57-63]()

## 3. Reference Selection & Roles
The agent performs a multi-step lookup to find the best musical "DNA" for the new caption. It assigns specific **Roles** to selected references to prevent stylistic muddiness [skills/music-caption-rewriter/SKILL.md:98-105]().

### Progressive Disclosure Routing
1.  **Genre Router:** Maps cues to one of 18 style families [skills/music-caption-rewriter/SKILL.md:73-80]().
2.  **Family Index:** The agent reads the specific `index-*.md` file and compares compact style cards based on genre compatibility, groove, and instrumentation [skills/music-caption-rewriter/SKILL.md:86-97]().
3.  **Template Retrieval:** Only the selected full templates are read from the `templates/` directory [skills/music-caption-rewriter/SKILL.md:31-31]().

### Reference Roles
*   **Foundation:** Provides the core identity, groove, and songwriting language [skills/music-caption-rewriter/SKILL.md:100-100]().
*   **Modifier:** Used for secondary genres, specific vocal character, or cultural color [skills/music-caption-rewriter/SKILL.md:101-102]().
*   **Arrangement:** Informs the energy contour, transitions, and section development [skills/music-caption-rewriter/SKILL.md:102-103]().

**Sources:** [skills/music-caption-rewriter/SKILL.md:71-105]()

---

## 4. Timeline Planning & Rendering
The skill synthesizes the final output by planning a section-by-section timeline. It ensures instrument lifecycles are continuous and transitions are musically plausible [skills/music-caption-rewriter/SKILL.md:114-123]().

**Diagram: Synthesis & Rendering Logic**
```mermaid
flowchart TD
    subgraph "Timeline Planning"
        T1["Map [Tags] to Sections"]
        T2["Apply Energy Arc"]
        T3["Define Instrument Lifecycles"]
    end

    subgraph "Output Rendering (The Contract)"
        R1["### Global Metadata"]
        R2["### Vocal Details"]
        R3["### Arrangement"]
    end

    T1 --> T2 --> T3
    T3 --> R1
    R1 --> R2
    R2 --> R3
```

### The Output Contract
The skill must return exactly three sections in English (unless otherwise requested) [skills/music-caption-rewriter/SKILL.md:124-129]():
1.  **Global Metadata:** Genre, tempo (qualitative or BPM), and production profile [skills/music-caption-rewriter/SKILL.md:130-133]().
2.  **Vocal Details:** Timbre, delivery, and backing configurations. If instrumental, identifies the lead melodic texture [skills/music-caption-rewriter/SKILL.md:134-141]().
3.  **Arrangement:** A detailed timeline (250–450 words) describing groove development and transitions [skills/music-caption-rewriter/SKILL.md:142-147]().

**Sources:** [skills/music-caption-rewriter/SKILL.md:114-147]()

## 5. Validation Checklist
Before returning the result, the agent validates the output against these safety and quality rules:
*   **No Reproduction:** Lyric text must not be quoted or paraphrased [skills/music-caption-rewriter/SKILL.md:20-20]().
*   **No Synthesis Leakage:** Do not copy distinctive phrases or the complete structure of a template [skills/music-caption-rewriter/SKILL.md:112-112]().
*   **Preservation:** Explicit exclusions (e.g., "no drums") must be strictly honored [skills/music-caption-rewriter/SKILL.md:69-69]().
*   **Formatting:** The output must be valid Markdown or the requested JSON/JSONL structure [skills/music-caption-rewriter/SKILL.md:154-156]().

**Sources:** [skills/music-caption-rewriter/SKILL.md:20-20](), [skills/music-caption-rewriter/SKILL.md:69-69](), [skills/music-caption-rewriter/SKILL.md:112-112](), [skills/music-caption-rewriter/SKILL.md:154-156]()

---

# Page: Output Format: Music 3.0 Structured Caption

# Output Format: Music 3.0 Structured Caption

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/README.md](skills/README.md)
- [skills/music-caption-rewriter/SKILL.md](skills/music-caption-rewriter/SKILL.md)
- [skills/music-caption-rewriter/templates/acoustic-folk-singer-songwriter_0001.txt](skills/music-caption-rewriter/templates/acoustic-folk-singer-songwriter_0001.txt)

</details>



This page specifies the **Music 3.0 Structured Caption** format, the standard output produced by the `music-caption-rewriter` skill. This format is designed to provide high-precision instructions for the MiniMax Music 3 generation API, ensuring that global characteristics, vocal performances, and temporal arrangements are explicitly defined to guide the model's synthesis process.

## Purpose and Scope

The Structured Caption serves as the bridge between a user's natural language intent and the technical requirements of the MiniMax Music 3 model. By enforcing a three-section structure, the skill ensures that the generated audio adheres to specific genre constraints, vocal timbres, and a coherent section-by-section timeline. This format is typically passed into the `instructions` field of the generation API [skills/music-caption-rewriter/SKILL.md:62-63]().

## Structured Caption Architecture

The output is strictly organized into three top-level headings. The skill is instructed to return exactly these three sections in the following order [skills/music-caption-rewriter/SKILL.md:128-129]():

### 1. Global Metadata
This section defines the high-level musical DNA of the track.
*   **Fields**: Genre and subgenres, tempo (BPM or qualitative), emotional progression, and production profile [skills/music-caption-rewriter/SKILL.md:132-133]().
*   **Word Count**: Part of the overall 250–450 word target [skills/music-caption-rewriter/SKILL.md:146]().
*   **Constraint Handling**: Uses exact BPM only when explicitly requested; otherwise, it employs qualitative ranges (e.g., "up-tempo," "moderate") [skills/music-caption-rewriter/SKILL.md:132-133]().

### 2. Vocal Details
This section specifies the human (or lead) element of the composition.
*   **Vocal Tracks**: Describes lead configuration, timbre, register, delivery, and backing harmonies [skills/music-caption-rewriter/SKILL.md:136-137]().
*   **Instrumental Mode**: If the track is instrumental, this section identifies the instrument or texture carrying the lead melody [skills/music-caption-rewriter/SKILL.md:138-139]().
*   **Restrictions**: Prohibited from reproducing or paraphrasing lyrics; focuses purely on the sonic quality of the voice [skills/music-caption-rewriter/SKILL.md:140]().

### 3. Arrangement
This section provides a temporal map of the song's progression.
*   **Timeline**: A section-by-section breakdown (e.g., Intro → Verse → Chorus) [skills/music-caption-rewriter/SKILL.md:118-119]().
*   **Lifecycle**: Details when instruments enter, exit, or change their behavior [skills/music-caption-rewriter/SKILL.md:144-145]().
*   **Groove**: Describes the evolution of the rhythm and energy contour [skills/music-caption-rewriter/SKILL.md:122-123]().

---

### Data Flow: Brief to Structured Caption
The following diagram illustrates how the `music-caption-rewriter` transforms raw inputs into the structured format by mapping user intent to specific code-defined sections.

**Caption Synthesis Pipeline**
```mermaid
graph TD
    subgraph "Input Space"
        A["User Caption"]
        B["Tagged Lyrics"]
        C["Constraints"]
    end

    subgraph "Skill Processing (SKILL.md)"
        D["Build Music Brief"]
        E["Resolve Constraints"]
        F["Route & Select References"]
        G["Plan Timeline"]
    end

    subgraph "Output Format (Music 3.0)"
        H["### Global Metadata"]
        I["### Vocal Details"]
        J["### Arrangement"]
    end

    A --> D
    B --> D
    C --> E
    D --> E
    E --> F
    F --> G
    G --> H
    G --> I
    G --> J
```
**Sources:** [skills/music-caption-rewriter/SKILL.md:24-33](), [skills/music-caption-rewriter/SKILL.md:128-145]()

---

## Machine-Readable Modes (JSON/JSONL)

While the default output is Markdown-formatted text, the skill supports `JSON` or `JSONL` modes upon request [skills/music-caption-rewriter/SKILL.md:60]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `global_metadata` | String | Encapsulates genre, tempo, and production profile. |
| `vocal_details` | String | Encapsulates timbre, delivery, and harmony. |
| `arrangement` | String | The section-by-section musical timeline. |

---

## Annotated Example: Acoustic Folk
The following example demonstrates how a template from the library is structured. Note the specific field identifiers used in the reference templates.

**Template Reference Structure**
```mermaid
graph LR
    subgraph "Template Entity (templates/*.txt)"
        T1["Basic Attributes"]
        T2["Global Emotional Progression"]
        T3["Sonics & Production Profile"]
        T4["Vocal Gender & Timbre"]
        T5["Vocal Style"]
        T6["Instrument Lifecycle"]
        T7["Groove & Foundation"]
    end

    subgraph "Final Output Section"
        S1["Global Metadata"]
        S2["Vocal Details"]
        S3["Arrangement"]
    end

    T1 --> S1
    T2 --> S1
    T3 --> S1
    T4 --> S2
    T5 --> S2
    T6 --> S3
    T7 --> S3
```
**Sources:** [skills/music-caption-rewriter/templates/acoustic-folk-singer-songwriter_0001.txt:1-16]()

### Example Content
*Source: [skills/music-caption-rewriter/templates/acoustic-folk-singer-songwriter_0001.txt:1-16]()*

*   **Global Metadata**: "Basic Attributes: bpm is 128. key is C, and scale is minor. Acoustic Folk / Singer-Songwriter... The soundstage is narrow and centered, emphasizing intimacy over width."
*   **Vocal Details**: "Singer A (Male). The vocalist possesses a textured, slightly raspy baritone... The performance is characterized by a storytelling delivery."
*   **Arrangement**: "Primary: A steel-string acoustic guitar serves as the sole harmonic and rhythmic foundation... The rhythmic pulse is generated entirely by percussive elements of the guitar."

## Word-Count and Language Guidance
*   **Default Length**: 250–450 English words [skills/music-caption-rewriter/SKILL.md:146]().
*   **Language**: English by default, unless the user explicitly requests another language [skills/music-caption-rewriter/SKILL.md:126]().
*   **Prohibitions**: The output must not include song titles, track IDs, or internal reasoning/diagnostics [skills/music-caption-rewriter/SKILL.md:148]().

**Sources:**
* [skills/README.md:52-60]()
* [skills/music-caption-rewriter/SKILL.md:12-21]()
* [skills/music-caption-rewriter/SKILL.md:124-148]()
* [skills/music-caption-rewriter/templates/acoustic-folk-singer-songwriter_0001.txt:1-16]()

---

# Page: Agent Integration & Installation

# Agent Integration & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/README.md](skills/README.md)
- [skills/music-caption-rewriter/README.md](skills/music-caption-rewriter/README.md)
- [skills/music-caption-rewriter/agents/openai.yaml](skills/music-caption-rewriter/agents/openai.yaml)

</details>



The `music-caption-rewriter` skill is a self-contained, plain-text instruction pack designed to extend AI coding agents with MiniMax Music 3 capabilities. It operates without external APIs, runtime dependencies, or model weights, relying instead on a static reference library and progressive disclosure routing [skills/README.md:1-4]().

## Installation Methods

There are two primary ways to integrate the skill into an agentic environment: the automated CLI method and the manual file system method.

### 1. Automated Installation (Recommended)
The `skills` CLI provides a standardized way to fetch and register the skill within your agent's environment.

```bash
npx skills add MiniMax-AI/MiniMax-Music3 --skill music-caption-rewriter
```
*   **Action**: Downloads the skill folder into the agent's local skill repository [skills/README.md:18-19]().
*   **Result**: The skill becomes available globally via the `$music-caption-rewriter` handle [skills/README.md:21]().

### 2. Manual Installation
For environments where the CLI is not available, the `skills/music-caption-rewriter` directory can be copied manually. The agent locates the skill by the specific folder name [skills/README.md:38]().

| Agent | Installation Path |
| :--- | :--- |
| **Claude Code** | `~/.claude/skills/music-caption-rewriter` |
| **Cursor** | `.cursor/skills/music-caption-rewriter` |
| **Codex** | `~/.codex/skills/music-caption-rewriter` |

**Sources:** [skills/README.md:23-36](), [skills/README.md:38-39]()

---

## Agent Metadata & Configuration

The skill includes a metadata file that defines its identity and default behavior within agent interfaces. This file is located at `agents/openai.yaml` [skills/README.md:70]().

### Metadata Structure (`agents/openai.yaml`)
This file informs the agent's UI how to display and initiate the skill.

| Field | Value | Description |
| :--- | :--- | :--- |
| `display_name` | "Music Caption Rewriter" | The name shown in the agent's tool list [skills/music-caption-rewriter/agents/openai.yaml:2](). |
| `short_description` | "Rewrite music prompts..." | A brief summary of the skill's function [skills/music-caption-rewriter/agents/openai.yaml:3](). |
| `default_prompt` | `Use $music-caption-rewriter...` | The pre-configured instruction used when the skill is invoked [skills/music-caption-rewriter/agents/openai.yaml:4](). |

**Sources:** [skills/music-caption-rewriter/agents/openai.yaml:1-5]()

---

## Invocation & Data Flow

When an agent encounters the `$music-caption-rewriter` token, it triggers the workflow defined in `SKILL.md`. The process involves mapping natural language inputs to the static code entities within the `references/` and `templates/` directories.

### Logic Flow: Natural Language to Code Entity
The following diagram illustrates how user input (Natural Language Space) is processed by the agent to select specific files (Code Entity Space).

**Entity Mapping Diagram**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Prompt (Genre/Mood/Lyrics)"]
        Brief["Music Brief"]
    end

    subgraph "Code Entity Space"
        Router["references/genre-router.md"]
        Index["references/index-*.md (18 Families)"]
        Template["templates/*.txt (1,000 Templates)"]
    end

    UserPrompt -->|Step 1: Parse| Brief
    Brief -->|Step 2: Route| Router
    Router -->|Step 3: Select Family| Index
    Index -->|Step 4: Select IDs| Template
    Template -->|Step 5: Synthesize| Output["Music 3.0 Structured Caption"]
```
**Sources:** [skills/README.md:65-78](), [skills/README.md:84-89]()

### Invocation Syntax
The skill requires a natural language description and supports optional lyrics and constraints.

*   **Caption (Required)**: A description of the song's atmosphere and vocals [skills/README.md:44]().
*   **Lyrics (Optional)**: Text containing bracketed section tags like `[Verse]` or `[Chorus]` [skills/README.md:45]().
*   **Constraints (Optional)**: Specific output formats (e.g., JSON) or length requirements [skills/README.md:46]().

---

## Implementation Detail: Progressive Disclosure

The skill implementation utilizes a "Progressive Disclosure" architecture. This prevents the agent's context window from being overwhelmed by the 1,000+ templates in the library.

**Data Flow Diagram**
```mermaid
sequenceDiagram
    participant A as Agent (Claude/Cursor)
    participant R as references/genre-router.md
    participant I as references/index-[family].md
    participant T as templates/[style-id].txt

    A->>R: Read Router (Identify Family)
    R-->>A: Return Family Path (e.g., index-pop-ballad.md)
    A->>I: Read Index (Select Reference IDs)
    I-->>A: Return Style Cards (IDs: pop_001, ballad_005)
    A->>T: Read Specific Templates
    T-->>A: Return Full Structured Captions
    A->>A: Synthesize Final Caption
```

### Key Components
1.  **`references/genre-router.md`**: The entry point that maps cues to one of 18 style families [skills/README.md:72]().
2.  **`references/index-*.md`**: Contains compact "Style Cards" (ID, tempo, mood, palette) [skills/README.md:73]().
3.  **`templates/`**: The final destination containing full, section-aware captions [skills/README.md:74]().

**Sources:** [skills/README.md:65-78](), [skills/README.md:82-89]()

---

# Page: Genre Reference Library

# Genre Reference Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/README.md](skills/README.md)
- [skills/music-caption-rewriter/references/genre-router.md](skills/music-caption-rewriter/references/genre-router.md)
- [skills/music-caption-rewriter/references/index-general-pop-ballad.md](skills/music-caption-rewriter/references/index-general-pop-ballad.md)

</details>



The **Genre Reference Library** is a static, text-based repository that powers the `music-caption-rewriter` skill. It provides the structured knowledge required to transform natural language music descriptions into precise **Music 3.0 Structured Captions**. 

The library is designed around a **Progressive Disclosure Architecture**. Rather than loading all data at once, the agent navigates three distinct layers of increasing detail. This ensures efficiency and high-fidelity mapping while remaining 100% text-based—avoiding the need for external databases or embeddings [skills/README.md:91-93]().

### The Three-Layer Architecture

The library organizes musical knowledge into a hierarchy that moves from broad genre categories to specific arrangement templates.

| Layer | Component | Scope | Primary File(s) |
| :--- | :--- | :--- | :--- |
| **1: Entry** | **Genre Router** | 18 Style Families & Routing Logic | `references/genre-router.md` |
| **2: Index** | **Family Indexes** | ~1,000 Style Cards across 18 files | `references/index-*.md` |
| **3: Template** | **Caption Library** | 1,000 Full-length Structured Captions | `templates/*.txt` |

### System Logic Flow

The following diagram illustrates how the skill traverses the reference library from a user's initial "Music Brief" to the final selection of code-like templates.

**Diagram: Reference Disclosure Pipeline**
```mermaid
graph TD
    UserBrief["User Music Brief (NL)"] --> Router["genre-router.md (Logic Layer)"]
    
    subgraph "Layer 1: Routing"
    Router --> |"Normalize Aliases"| FamilySelect{"Select Style Family"}
    end

    subgraph "Layer 2: Indexing"
    FamilySelect --> |"Primary Route"| IndexFile["index-[family].md"]
    IndexFile --> |"Match Attributes"| StyleCard["Style Card (ID, Tempo, Palette)"]
    end

    subgraph "Layer 3: Templates"
    StyleCard --> |"Fetch ID"| FinalTemplate["templates/[style-id].txt"]
    end

    FinalTemplate --> |"Synthesize"| Output["Music 3.0 Structured Caption"]
```
**Sources:** [skills/README.md:64-77](), [skills/music-caption-rewriter/references/genre-router.md:1-12]()

---

### 3.1 Genre Router
The `genre-router.md` serves as the entry point for all requests. It contains a mapping table that links natural language keywords (e.g., "Mandopop," "Trap," "Lo-fi") to one of the 18 style families. It also provides critical disambiguation rules to prevent the agent from misidentifying genres based on vague mood adjectives like "epic" or "emotional" [skills/music-caption-rewriter/references/genre-router.md:12-16]().

For details on alias normalization and fusion rules, see **[Genre Router](#3.1)**.

### 3.2 Style Family Indexes
Once a family is selected, the agent opens the corresponding `index-[family].md` file. Each index contains a collection of **Style Cards**. These cards act as metadata summaries, allowing the agent to compare the user's requested tempo, mood, and instrumentation against available templates without opening every full text file [skills/music-caption-rewriter/references/index-general-pop-ballad.md:3-5]().

For details on the 18 families and the structure of Style Cards, see **[Style Family Indexes](#3.2)**.

### 3.3 Caption Template Library
The final layer consists of 1,000 `.txt` files located in the `templates/` directory. Each template is a complete, high-quality Music 3.0 caption. The agent uses these as "ground truth" references to synthesize a unique output for the user. Templates are named following a strict `style-subgenre_NNNN.txt` convention to ensure maintainability [skills/README.md:94-96]().

For details on template internal structure and the maintenance protocol, see **[Caption Template Library](#3.3)**.

---

### Mapping Natural Language to Code Entities

The library acts as a bridge between the user's creative intent and the specific IDs used by the generation system. The diagram below shows how natural language inputs are resolved into specific file entities within the repository.

**Diagram: Entity Resolution Map**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Input1["'C-Pop Ballad'"]
        Input2["'120 BPM'"]
    end

    subgraph "Code Entity Space (Skill Library)"
        RouterEnt["references/genre-router.md"]
        IndexEnt["references/index-east-asian-ballad-heritage.md"]
        TemplateEnt["templates/east-asian-ballad_0001.txt"]
    end

    Input1 --> RouterEnt
    RouterEnt --> IndexEnt
    Input2 -.-> IndexEnt
    IndexEnt --> |"Matches ID"| TemplateEnt
```
**Sources:** [skills/README.md:81-89](), [skills/music-caption-rewriter/references/genre-router.md:18-19](), [skills/music-caption-rewriter/references/index-general-pop-ballad.md:7-12]()

---

# Page: Genre Router

# Genre Router

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/music-caption-rewriter/SKILL.md](skills/music-caption-rewriter/SKILL.md)
- [skills/music-caption-rewriter/references/genre-router.md](skills/music-caption-rewriter/references/genre-router.md)

</details>



The **Genre Router** serves as the primary entry point and first disclosure layer for the `music-caption-rewriter` skill. Its purpose is to map natural language music descriptions—often containing ambiguous, multi-lingual, or purely emotive terms—into a specific set of 18 style families. By providing normalization rules, disambiguation logic, and fusion protocols, it ensures the agent only reads the most relevant index files, maintaining efficiency and musical accuracy [skills/music-caption-rewriter/references/genre-router.md:1-5]().

## Routing Architecture

The router operates on a "Progressive Disclosure" principle. Instead of scanning all 1,000 templates, the system uses the `genre-router.md` to identify the most relevant "Family Indexes" [skills/music-caption-rewriter/SKILL.md:71-83]().

### Data Flow: From Brief to Reference
The following diagram illustrates how the `music-caption-rewriter` skill processes input to reach a specific genre family.

**Genre Routing Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["User Input (Caption/Lyrics)"]
    end

    subgraph "music-caption-rewriter Skill"
        Brief["Build Music Brief"]
        Router["Genre Router Logic"]
        Aliases["Alias Normalization Table"]
    end

    subgraph "Code Entity Space (references/)"
        GR_MD["genre-router.md"]
        Primary["Primary Family Index (e.g., index-metal-heavy-rock.md)"]
        Secondary["Secondary Family Index (Optional)"]
    end

    Input --> Brief
    Brief --> Router
    Router --> Aliases
    Aliases -- "Match Found" --> GR_MD
    GR_MD -- "Select Primary" --> Primary
    GR_MD -- "Select Secondary (Fusion)" --> Secondary
```
**Sources:** [skills/music-caption-rewriter/SKILL.md:26-33](), [skills/music-caption-rewriter/references/genre-router.md:3-12]()

---

## Family Routing Table

The core of the router is a mapping of 18 families. Each family includes "Positive Cues" for matching and "Disambiguation" rules to prevent incorrect routing [skills/music-caption-rewriter/references/genre-router.md:16-35]().

| Route ID | Key Positive Cues | Disambiguation Rule |
| :--- | :--- | :--- |
| `east-asian-modern` | Mandopop, C-pop, J-pop (Electronic/R&B/Rock) | Use `heritage` family for acoustic/orchestral writing. |
| `east-asian-ballad-heritage` | Mandopop/Cantopop ballad, guofeng pop | Add `roots` only if traditional instruments are central. |
| `modern-rnb-neo-soul` | Contemporary R&B, Neo-soul, Trap soul | Classic soul belongs to `soul-blues-gospel`. |
| `cinematic-orchestral-epic` | Film score, trailer, symphonic, choral | "Cinematic" alone is a modifier, not a primary genre. |
| `hip-hop-rap` | Hip-hop, Trap, Drill, Lo-fi hip-hop | R&B singing over trap drums uses `modern-rnb` as primary. |
| `metal-heavy-rock` | Metalcore, Power metal, Hard rock | Pop rock/Alternative belongs to `pop-alternative-rock`. |
| `roots-traditional-global` | Traditional folk, Celtic, Reggae, Global fusion | Guofeng pop stays in East Asian families if pop-focused. |
| `general-pop-ballad` | Generic pop, broadly emotional song | **Fallback:** Use only when no specific genre is supported. |

**Sources:** [skills/music-caption-rewriter/references/genre-router.md:18-35]()

---

## Normalization & Alias Rules

To handle multi-lingual inputs and varied spellings, the router applies a normalization layer before selecting a family [skills/music-caption-rewriter/references/genre-router.md:37-52]().

*   **Chinese Aliases:** `华语流行` (Mandopop), `国风流行` (East Asian pop), `史诗感` (Epic - Modifier).
*   **Spelling Normalization:** Standardizes `Hip Hop` to `Hip-Hop`, `R'n'B` to `R&B`.
*   **Modifier Logic:** Terms like `emotional`, `dark`, and `modern` are treated as modifiers. They should not trigger a primary route unless no other genre evidence exists [skills/music-caption-rewriter/references/genre-router.md:12, 48-50]().

**Sources:** [skills/music-caption-rewriter/references/genre-router.md:39-52]()

---

## Fusion & Fallback Logic

### Fusion Routing
When a user requests a hybrid style (e.g., "Metalcore with Chinese traditional instruments"), the skill follows the **Fusion Rules** [skills/music-caption-rewriter/references/genre-router.md:54-69]():
1.  **Primary Route:** Determined by the main genre (`metal-heavy-rock`).
2.  **Secondary Route:** Determined by the influence (`roots-traditional-global`).
3.  **Constraint:** Read at most **two** family indexes. If a third style is mentioned, it is used only as a ranking cue within the existing indexes [skills/music-caption-rewriter/references/genre-router.md:58]().

### Fallback Mechanism
If no genre is specified, the router follows a strict fallback hierarchy [skills/music-caption-rewriter/references/genre-router.md:70-78]():
1.  **Groove Evidence:** Use cues like `swing`, `trap`, or `four-on-the-floor`.
2.  **Instrumentation:** Use lead instruments (e.g., `distorted guitar` → `metal-heavy-rock`).
3.  **Default:** If all else fails, route to `general-pop-ballad` [skills/music-caption-rewriter/references/genre-router.md:32, 77]().

**Sources:** [skills/music-caption-rewriter/references/genre-router.md:56-61](), [skills/music-caption-rewriter/references/genre-router.md:72-78]()

---

## Implementation Diagram

The following diagram maps the logical routing rules to the internal processing steps of the `music-caption-rewriter` skill.

**Routing Logic Implementation**
```mermaid
flowchart TD
    Start["Input Received"] --> Parse["Build Music Brief (SKILL.md:37)"]
    Parse --> CheckGenre{"Genre Explicit?"}
    
    CheckGenre -- "Yes" --> Normalize["Apply Alias Table (genre-router.md:37)"]
    CheckGenre -- "No" --> Infer["Infer from Groove/Instruments (genre-router.md:72)"]
    
    Normalize --> SelectPrimary["Select Primary Family Index"]
    Infer --> SelectPrimary
    
    SelectPrimary --> CheckFusion{"Fusion Requested?"}
    CheckFusion -- "Yes" --> SelectSecondary["Select Secondary Family Index (Max 2 total)"]
    CheckFusion -- "No" --> Proceed["Proceed to Reference Selection"]
    
    SelectSecondary --> Proceed
    
    subgraph "File Access"
        Proceed --> ReadIndex["Read index-*.md (SKILL.md:82)"]
    end
```
**Sources:** [skills/music-caption-rewriter/SKILL.md:71-84](), [skills/music-caption-rewriter/references/genre-router.md:7-12](), [skills/music-caption-rewriter/references/genre-router.md:72-78]()

---

# Page: Style Family Indexes

# Style Family Indexes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/music-caption-rewriter/references/index-cinematic-orchestral-epic.md](skills/music-caption-rewriter/references/index-cinematic-orchestral-epic.md)
- [skills/music-caption-rewriter/references/index-cinematic-pop-ballad.md](skills/music-caption-rewriter/references/index-cinematic-pop-ballad.md)
- [skills/music-caption-rewriter/references/index-club-edm-house-trance.md](skills/music-caption-rewriter/references/index-club-edm-house-trance.md)
- [skills/music-caption-rewriter/references/index-contemporary-folk-acoustic.md](skills/music-caption-rewriter/references/index-contemporary-folk-acoustic.md)
- [skills/music-caption-rewriter/references/index-country-americana.md](skills/music-caption-rewriter/references/index-country-americana.md)
- [skills/music-caption-rewriter/references/index-dance-pop-disco-funk.md](skills/music-caption-rewriter/references/index-dance-pop-disco-funk.md)
- [skills/music-caption-rewriter/references/index-east-asian-ballad-heritage.md](skills/music-caption-rewriter/references/index-east-asian-ballad-heritage.md)
- [skills/music-caption-rewriter/references/index-east-asian-modern.md](skills/music-caption-rewriter/references/index-east-asian-modern.md)
- [skills/music-caption-rewriter/references/index-electronic-synth-ambient-pop.md](skills/music-caption-rewriter/references/index-electronic-synth-ambient-pop.md)
- [skills/music-caption-rewriter/references/index-general-pop-ballad.md](skills/music-caption-rewriter/references/index-general-pop-ballad.md)
- [skills/music-caption-rewriter/references/index-hip-hop-rap.md](skills/music-caption-rewriter/references/index-hip-hop-rap.md)
- [skills/music-caption-rewriter/references/index-jazz-swing-big-band.md](skills/music-caption-rewriter/references/index-jazz-swing-big-band.md)
- [skills/music-caption-rewriter/references/index-metal-heavy-rock.md](skills/music-caption-rewriter/references/index-metal-heavy-rock.md)
- [skills/music-caption-rewriter/references/index-modern-rnb-neo-soul.md](skills/music-caption-rewriter/references/index-modern-rnb-neo-soul.md)
- [skills/music-caption-rewriter/references/index-pop-alternative-rock.md](skills/music-caption-rewriter/references/index-pop-alternative-rock.md)
- [skills/music-caption-rewriter/references/index-roots-traditional-global.md](skills/music-caption-rewriter/references/index-roots-traditional-global.md)
- [skills/music-caption-rewriter/references/index-soul-blues-gospel.md](skills/music-caption-rewriter/references/index-soul-blues-gospel.md)
- [skills/music-caption-rewriter/references/index-traditional-vocal-stage.md](skills/music-caption-rewriter/references/index-traditional-vocal-stage.md)

</details>



The **Style Family Indexes** consist of 18 Markdown files located in the `references/` directory. These files serve as the middle tier of the progressive disclosure architecture, bridging the high-level [Genre Router](3.1) and the 1,000+ detailed [Caption Templates](3.3). Each index contains a collection of "compact style cards" formatted as a table, allowing the agent to evaluate dozens of musical subgenres without loading full template text into the context window.

## Index Structure & Data Schema

Each family index follows a standardized table format. This structure is designed for rapid scanning by the LLM to find the best match for a user's "Music Brief."

| Field | Description |
|:---|:---|
| **ID** | The unique identifier and filename of the target template (e.g., `c-pop-ballad_0001`). |
| **Style** | The human-readable name of the specific subgenre or fusion style. |
| **Secondary Routes** | Cross-references to other family indexes for multi-genre or fusion requests. |
| **Tempo / Key** | Technical metadata including BPM and musical key (e.g., `128 BPM; F minor`). |
| **Mood Arc** | A 1-2 sentence description of the song's emotional progression and opening atmosphere. |
| **Vocal Cue** | Specifications for the performer(s), including gender, ensemble type, and timbre. |
| **Core Palette** | The foundational instrumentation and harmonic anchors used throughout the track. |
| **Template Path** | The relative path to the full `.txt` caption file in the `templates/` directory. |

**Sources:** [skills/music-caption-rewriter/references/index-cinematic-orchestral-epic.md:5-7](), [skills/music-caption-rewriter/references/index-east-asian-ballad-heritage.md:5-7]()

## The 18 Style Families

The library is partitioned into 18 families to manage token limits and ensure high-precision retrieval.

| Family Index File | Scope & Disambiguation |
|:---|:---|
| `index-cinematic-orchestral-epic.md` | Soundtracks, trailers, and large-scale symphonic works. |
| `index-cinematic-pop-ballad.md` | Emotive, "big" pop productions with orchestral backing. |
| `index-club-edm-house-trance.md` | High-energy electronic dance music and festival genres. |
| `index-contemporary-folk-acoustic.md` | Modern singer-songwriter, indie folk, and unplugged styles. |
| `index-country-americana.md` | Traditional and modern country, bluegrass, and roots music. |
| `index-dance-pop-disco-funk.md` | Groovy, rhythmic pop and retro-inspired dance tracks. |
| `index-east-asian-ballad-heritage.md` | Traditional C-Pop, Enka influences, and cultural ballads. |
| `index-east-asian-modern.md` | Modern C-Pop, K-Pop/J-Pop styles, and modern fusion. |
| `index-electronic-synth-ambient-pop.md` | Atmospheric, synth-heavy, and experimental electronic pop. |
| `index-general-pop-ballad.md` | Standard Western pop, radio ballads, and children's music. |
| `index-hip-hop-rap.md` | Trap, Boom Bap, Melodic Rap, and Emo Rap. |
| `index-jazz-swing-big-band.md` | Traditional jazz, theatrical swing, and lounge styles. |
| `index-metal-heavy-rock.md` | High-gain guitars, aggressive drums, and metal subgenres. |
| `index-modern-rnb-neo-soul.md` | Contemporary R&B, soul-pop, and smooth neo-soul. |
| `index-pop-alternative-rock.md` | Indie rock, Britpop, and mainstream alternative styles. |
| `index-roots-traditional-global.md` | World music, ethnic instruments, and folk traditions. |
| `index-soul-blues-gospel.md` | Traditional soul, electric blues, and choir-led gospel. |
| `index-traditional-vocal-stage.md` | Musical theatre, cabaret, and classical vocal performances. |

**Sources:** [skills/music-caption-rewriter/references/index-cinematic-orchestral-epic.md:1-3](), [skills/music-caption-rewriter/references/index-east-asian-modern.md:1-3](), [skills/music-caption-rewriter/references/index-jazz-swing-big-band.md:1-3]()

## Technical Implementation & Data Flow

The `music-caption-rewriter` skill uses these indexes to perform a "Filtered Search." Instead of searching all 1,000 templates, it uses the `genre-router.md` to identify 1-2 relevant family indexes and then parses these tables.

### Logic Flow: Natural Language to Template ID

The following diagram illustrates how the system maps a user's natural language request to a specific `Template ID` using the Index layer.

**Style Selection Logic**
```mermaid
graph TD
    UserRequest["User: 'A sad Chinese ballad with piano'"] --> Router["genre-router.md"]
    Router --> FamilyMatch["Target: index-east-asian-ballad-heritage.md"]
    
    subgraph IndexLayer ["Style Family Index (index-*.md)"]
        FamilyMatch --> TableScan["Scan Table: Style / Mood / Palette"]
        TableScan --> Match1["c-pop-ballad_0001 (Guitar-based)"]
        TableScan --> Match2["c-pop-ballad_0002 (Piano-based)"]
        Match2 -.-> Selection["Selected ID: c-pop-ballad_0002"]
    end
    
    Selection --> TemplateLoad["Load: templates/c-pop-ballad_0002.txt"]
```
**Sources:** [skills/music-caption-rewriter/references/index-east-asian-ballad-heritage.md:8-9](), [skills/music-caption-rewriter/references/index-cinematic-pop-ballad.md:3]()

### Cross-Index Routing (Secondary Routes)

Many styles are hybrid. The `Secondary routes` column informs the agent if it should look into another family index to find a better fit for a fusion request. For example, a "Cinematic Electronic" track might be indexed in `cinematic-orchestral-epic.md` but point to `electronic-synth-ambient-pop` for more specialized electronic options.

**Fusion Routing Logic**
```mermaid
graph LR
    subgraph FamilyA ["index-cinematic-orchestral-epic.md"]
        ID1["choral-ambient-new-age_0001"]
        Route1["Secondary: electronic-synth-ambient-pop"]
    end

    subgraph FamilyB ["index-electronic-synth-ambient-pop.md"]
        ID2["ambient-pop-cinematic-ballad_0001"]
    end

    UserQuery["'Epic cinematic with synth pads'"] --> FamilyA
    FamilyA -- "Check Secondary Route" --> FamilyB
    FamilyB --> FinalMatch["Match: ID1 or ID2 based on Tempo/Mood"]
```
**Sources:** [skills/music-caption-rewriter/references/index-cinematic-orchestral-epic.md:7](), [skills/music-caption-rewriter/references/index-electronic-synth-ambient-pop.md:9]()

## Disambiguation Notes

*   **C-Pop Placement:** Modern, high-energy C-Pop is found in `index-east-asian-modern.md` [index-east-asian-modern.md:7-10](), while traditional or emotional ballads are in `index-east-asian-ballad-heritage.md` [index-east-asian-ballad-heritage.md:7-11]().
*   **Orchestral vs. Pop Ballad:** If the focus is on a massive symphonic build, use `index-cinematic-orchestral-epic.md` [index-cinematic-orchestral-epic.md:17-20](). If the focus is on the vocal performance with a cinematic "sheen," use `index-cinematic-pop-ballad.md` [index-cinematic-pop-ballad.md:20-22]().
*   **Electronic Hierarchy:** High-BPM dance floor tracks (House, Techno) reside in `index-club-edm-house-trance.md` [index-club-edm-house-trance.md:11-13](), whereas slower, texture-focused tracks are in `index-electronic-synth-ambient-pop.md` [index-electronic-synth-ambient-pop.md:7-13]().

**Sources:** [skills/music-caption-rewriter/references/index-cinematic-orchestral-epic.md:1-21](), [skills/music-caption-rewriter/references/index-east-asian-modern.md:1-23](), [skills/music-caption-rewriter/references/index-club-edm-house-trance.md:1-22]()

---

# Page: Caption Template Library

# Caption Template Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/music-caption-rewriter/templates/a-cappella-choral-folk_0001.txt](skills/music-caption-rewriter/templates/a-cappella-choral-folk_0001.txt)
- [skills/music-caption-rewriter/templates/a-cappella-choral-pop_0001.txt](skills/music-caption-rewriter/templates/a-cappella-choral-pop_0001.txt)
- [skills/music-caption-rewriter/templates/a-cappella-folk_0001.txt](skills/music-caption-rewriter/templates/a-cappella-folk_0001.txt)
- [skills/music-caption-rewriter/templates/a-cappella-musical-theatre_0001.txt](skills/music-caption-rewriter/templates/a-cappella-musical-theatre_0001.txt)
- [skills/music-caption-rewriter/templates/acoustic-blues-folk_0001.txt](skills/music-caption-rewriter/templates/acoustic-blues-folk_0001.txt)
- [skills/music-caption-rewriter/templates/acoustic-folk-mandopop-ballad_0001.txt](skills/music-caption-rewriter/templates/acoustic-folk-mandopop-ballad_0001.txt)
- [skills/music-caption-rewriter/templates/acoustic-folk-singer-songwriter_0001.txt](skills/music-caption-rewriter/templates/acoustic-folk-singer-songwriter_0001.txt)
- [skills/music-caption-rewriter/templates/acoustic-folk-singer-songwriter_0002.txt](skills/music-caption-rewriter/templates/acoustic-folk-singer-songwriter_0002.txt)
- [skills/music-caption-rewriter/templates/acoustic-folk-singer-songwriter_0003.txt](skills/music-caption-rewriter/templates/acoustic-folk-singer-songwriter_0003.txt)
- [skills/music-caption-rewriter/templates/acoustic-folk-singer-songwriter_0004.txt](skills/music-caption-rewriter/templates/acoustic-folk-singer-songwriter_0004.txt)
- [skills/music-caption-rewriter/templates/acoustic-pop-folk-ballad_0001.txt](skills/music-caption-rewriter/templates/acoustic-pop-folk-ballad_0001.txt)
- [skills/music-caption-rewriter/templates/acoustic-pop-singer-songwriter_0001.txt](skills/music-caption-rewriter/templates/acoustic-pop-singer-songwriter_0001.txt)
- [skills/music-caption-rewriter/templates/acoustic-soul-folk-ballad_0001.txt](skills/music-caption-rewriter/templates/acoustic-soul-folk-ballad_0001.txt)
- [skills/music-caption-rewriter/templates/adult-contemporary-pop-ballad_0001.txt](skills/music-caption-rewriter/templates/adult-contemporary-pop-ballad_0001.txt)
- [skills/music-caption-rewriter/templates/alternative-hip-hop-cinematic-pop_0001.txt](skills/music-caption-rewriter/templates/alternative-hip-hop-cinematic-pop_0001.txt)
- [skills/music-caption-rewriter/templates/alternative-hip-hop-dark-trap_0001.txt](skills/music-caption-rewriter/templates/alternative-hip-hop-dark-trap_0001.txt)
- [skills/music-caption-rewriter/templates/alternative-hip-hop-emo-rap_0001.txt](skills/music-caption-rewriter/templates/alternative-hip-hop-emo-rap_0001.txt)
- [skills/music-caption-rewriter/templates/alternative-hip-hop-experimental-electronic_0001.txt](skills/music-caption-rewriter/templates/alternative-hip-hop-experimental-electronic_0001.txt)
- [skills/music-caption-rewriter/templates/alternative-hip-hop-indie-pop_0001.txt](skills/music-caption-rewriter/templates/alternative-hip-hop-indie-pop_0001.txt)
- [skills/music-caption-rewriter/templates/alternative-hip-hop-theatrical-rap_0001.txt](skills/music-caption-rewriter/templates/alternative-hip-hop-theatrical-rap_0001.txt)
- [skills/music-caption-rewriter/templates/alternative-metal-electronic-rock_0001.txt](skills/music-caption-rewriter/templates/alternative-metal-electronic-rock_0001.txt)
- [skills/music-caption-rewriter/templates/alternative-metal-hard-rock_0001.txt](skills/music-caption-rewriter/templates/alternative-metal-hard-rock_0001.txt)
- [skills/music-caption-rewriter/templates/alternative-metal-hard-rock_0002.txt](skills/music-caption-rewriter/templates/alternative-metal-hard-rock_0002.txt)
- [skills/music-caption-rewriter/templates/alternative-metal-industrial-rock_0001.txt](skills/music-caption-rewriter/templates/alternative-metal-industrial-rock_0001.txt)
- [skills/music-caption-rewriter/templates/alternative-metal-nu-metal_0001.txt](skills/music-caption-rewriter/templates/alternative-metal-nu-metal_0001.txt)
- [skills/music-caption-rewriter/templates/alternative-metal-post-grunge_0001.txt](skills/music-caption-rewriter/templates/alternative-metal-post-grunge_0001.txt)
- [skills/music-caption-rewriter/templates/alternative-metal-post-hardcore_0001.txt](skills/music-caption-rewriter/templates/alternative-metal-post-hardcore_0001.txt)
- [skills/music-caption-rewriter/templates/alternative-metal-post-hardcore_0002.txt](skills/music-caption-rewriter/templates/alternative-metal-post-hardcore_0002.txt)
- [skills/music-caption-rewriter/templates/alternative-metal-post-hardcore_0003.txt](skills/music-caption-rewriter/templates/alternative-metal-post-hardcore_0003.txt)
- [skills/music-caption-rewriter/templates/alternative-randb-ambient-pop_0001.txt](skills/music-caption-rewriter/templates/alternative-randb-ambient-pop_0001.txt)
- [skills/music-caption-rewriter/templates/alternative-randb-ambient-pop_0002.txt](skills/music-caption-rewriter/templates/alternative-randb-ambient-pop_0002.txt)
- [skills/music-caption-rewriter/templates/alternative-randb-ambient-soul_0001.txt](skills/music-caption-rewriter/templates/alternative-randb-ambient-soul_0001.txt)
- [skills/music-caption-rewriter/templates/alternative-randb-ambient-soul_0002.txt](skills/music-caption-rewriter/templates/alternative-randb-ambient-soul_0002.txt)
- [skills/music-caption-rewriter/templates/alternative-randb-cinematic-soul_0001.txt](skills/music-caption-rewriter/templates/alternative-randb-cinematic-soul_0001.txt)
- [skills/music-caption-rewriter/templates/alternative-randb-electronic-pop_0001.txt](skills/music-caption-rewriter/templates/alternative-randb-electronic-pop_0001.txt)
- [skills/music-caption-rewriter/templates/alternative-randb-electronic-soul_0001.txt](skills/music-caption-rewriter/templates/alternative-randb-electronic-soul_0001.txt)
- [skills/music-caption-rewriter/templates/alternative-randb-lo-fi-hip-hop_0001.txt](skills/music-caption-rewriter/templates/alternative-randb-lo-fi-hip-hop_0001.txt)
- [skills/music-caption-rewriter/templates/alternative-randb-melodic-hip-hop_0001.txt](skills/music-caption-rewriter/templates/alternative-randb-melodic-hip-hop_0001.txt)
- [skills/music-caption-rewriter/templates/alternative-rock-arena-rock_0001.txt](skills/music-caption-rewriter/templates/alternative-rock-arena-rock_0001.txt)
- [skills/music-caption-rewriter/templates/alternative-rock-arena-rock_0002.txt](skills/music-caption-rewriter/templates/alternative-rock-arena-rock_0002.txt)
- [skills/music-caption-rewriter/templates/alternative-rock-arena-rock_0003.txt](skills/music-caption-rewriter/templates/alternative-rock-arena-rock_0003.txt)
- [skills/music-caption-rewriter/templates/alternative-rock-arena-rock_0004.txt](skills/music-caption-rewriter/templates/alternative-rock-arena-rock_0004.txt)
- [skills/music-caption-rewriter/templates/alternative-rock-arena-rock_0005.txt](skills/music-caption-rewriter/templates/alternative-rock-arena-rock_0005.txt)
- [skills/music-caption-rewriter/templates/alternative-rock-blues-rock_0001.txt](skills/music-caption-rewriter/templates/alternative-rock-blues-rock_0001.txt)
- [skills/music-caption-rewriter/templates/alternative-rock-christian-rock_0001.txt](skills/music-caption-rewriter/templates/alternative-rock-christian-rock_0001.txt)
- [skills/music-caption-rewriter/templates/alternative-rock-contemporary-christian-music_0001.txt](skills/music-caption-rewriter/templates/alternative-rock-contemporary-christian-music_0001.txt)
- [skills/music-caption-rewriter/templates/alternative-rock-folk-rock_0001.txt](skills/music-caption-rewriter/templates/alternative-rock-folk-rock_0001.txt)
- [skills/music-caption-rewriter/templates/alternative-rock-industrial-rock_0001.txt](skills/music-caption-rewriter/templates/alternative-rock-industrial-rock_0001.txt)
- [skills/music-caption-rewriter/templates/alternative-rock-nu-metal_0001.txt](skills/music-caption-rewriter/templates/alternative-rock-nu-metal_0001.txt)
- [skills/music-caption-rewriter/templates/alternative-rock-pop-rock_0001.txt](skills/music-caption-rewriter/templates/alternative-rock-pop-rock_0001.txt)
- [skills/music-caption-rewriter/templates/alternative-rock-pop-rock_0002.txt](skills/music-caption-rewriter/templates/alternative-rock-pop-rock_0002.txt)
- [skills/music-caption-rewriter/templates/alternative-rock-pop-rock_0003.txt](skills/music-caption-rewriter/templates/alternative-rock-pop-rock_0003.txt)
- [skills/music-caption-rewriter/templates/alternative-rock-post-grunge_0001.txt](skills/music-caption-rewriter/templates/alternative-rock-post-grunge_0001.txt)
- [skills/music-caption-rewriter/templates/alternative-rock-post-grunge_0002.txt](skills/music-caption-rewriter/templates/alternative-rock-post-grunge_0002.txt)
- [skills/music-caption-rewriter/templates/alternative-rock-post-hardcore_0001.txt](skills/music-caption-rewriter/templates/alternative-rock-post-hardcore_0001.txt)
- [skills/music-caption-rewriter/templates/alternative-rock-post-hardcore_0002.txt](skills/music-caption-rewriter/templates/alternative-rock-post-hardcore_0002.txt)
- [skills/music-caption-rewriter/templates/ambient-ethereal-folk_0001.txt](skills/music-caption-rewriter/templates/ambient-ethereal-folk_0001.txt)
- [skills/music-caption-rewriter/templates/ambient-ethereal-wave_0001.txt](skills/music-caption-rewriter/templates/ambient-ethereal-wave_0001.txt)
- [skills/music-caption-rewriter/templates/ambient-pop-cinematic-ballad_0001.txt](skills/music-caption-rewriter/templates/ambient-pop-cinematic-ballad_0001.txt)
- [skills/music-caption-rewriter/templates/ambient-pop-cinematic-electronic_0001.txt](skills/music-caption-rewriter/templates/ambient-pop-cinematic-electronic_0001.txt)
- [skills/music-caption-rewriter/templates/ambient-pop-ethereal-ballad_0001.txt](skills/music-caption-rewriter/templates/ambient-pop-ethereal-ballad_0001.txt)
- [skills/music-caption-rewriter/templates/ambient-pop-ethereal-ballad_0002.txt](skills/music-caption-rewriter/templates/ambient-pop-ethereal-ballad_0002.txt)
- [skills/music-caption-rewriter/templates/ambient-pop-ethereal-electronic_0001.txt](skills/music-caption-rewriter/templates/ambient-pop-ethereal-electronic_0001.txt)
- [skills/music-caption-rewriter/templates/ambient-pop-ethereal-wave_0001.txt](skills/music-caption-rewriter/templates/ambient-pop-ethereal-wave_0001.txt)
- [skills/music-caption-rewriter/templates/ambient-pop-ethereal-wave_0002.txt](skills/music-caption-rewriter/templates/ambient-pop-ethereal-wave_0002.txt)
- [skills/music-caption-rewriter/templates/ambient-pop-new-age_0001.txt](skills/music-caption-rewriter/templates/ambient-pop-new-age_0001.txt)
- [skills/music-caption-rewriter/templates/americana-blues-rock_0001.txt](skills/music-caption-rewriter/templates/americana-blues-rock_0001.txt)
- [skills/music-caption-rewriter/templates/americana-folk-ballad_0001.txt](skills/music-caption-rewriter/templates/americana-folk-ballad_0001.txt)
- [skills/music-caption-rewriter/templates/americana-folk-country_0001.txt](skills/music-caption-rewriter/templates/americana-folk-country_0001.txt)
- [skills/music-caption-rewriter/templates/americana-folk-country_0002.txt](skills/music-caption-rewriter/templates/americana-folk-country_0002.txt)

</details>



The **Caption Template Library** is a curated collection of approximately 1,000 high-fidelity music descriptions located in the `skills/music-caption-rewriter/templates/` directory. These templates serve as the "ground truth" for the `music-caption-rewriter` skill, providing the structural and linguistic depth required to steer the MiniMax Music 3 model. Rather than being copied directly, these templates act as few-shot references that the agent synthesizes to meet specific user instructions.

## Naming Convention and Storage

Templates are stored as flat `.txt` files. The filenames follow a strict hierarchical naming convention that allows the agent to locate relevant styles based on the routing logic defined in the **Style Family Indexes** (see Section 3.2).

**Format:** `style-subgenre_NNNN.txt`
*   **Style/Family**: The primary genre family (e.g., `alternative-rock`, `a-cappella`).
*   **Subgenre**: A specific stylistic variation or fusion (e.g., `arena-rock`, `choral-folk`).
*   **Sequence Number (`NNNN`)**: A four-digit identifier (e.g., `0001`) to allow for multiple variations of the same subgenre.

| Example Filename | Genre Family | Subgenre |
| :--- | :--- | :--- |
| `a-cappella-choral-folk_0001.txt` | A Cappella | Choral Folk |
| `acoustic-folk-singer-songwriter_0002.txt` | Acoustic | Folk / Singer-Songwriter |
| `alternative-metal-nu-metal_0001.txt` | Alternative Metal | Nu Metal |

**Sources:** `skills/music-caption-rewriter/templates/` [1-16]()

## Internal Template Structure

Every template follows a standardized three-section schema. This structure ensures that the generated output for the MiniMax Music 3 API contains all necessary parameters for high-quality audio synthesis.

### 1. Global Metadata
This section defines the foundational constraints of the track.
*   **Basic Attributes**: Includes `bpm`, `key`, `scale`, and the specific genre tags.
*   **Global Emotional Progression**: Describes the narrative arc (e.g., "opens with a solitary, ethereal atmosphere... swells into a profound communal melancholy") [skills/music-caption-rewriter/templates/a-cappella-choral-folk_0001.txt:3-3]().
*   **Application Scenarios & Imagery**: Provides context for the AI to understand the intended "vibe" (e.g., "A candlelit vigil") [skills/music-caption-rewriter/templates/a-cappella-choral-folk_0001.txt:4-4]().
*   **Sonics & Production Profile**: Technical details regarding soundstage width, frequency response, and dynamic aesthetic [skills/music-caption-rewriter/templates/a-cappella-choral-pop_0001.txt:5-5]().

### 2. Vocal Details
Crucial for the Music 3.0 model, this section specifies the human element.
*   **Vocal Gender & Timbre**: Identifies the singer (e.g., "Singer A (Male)") and their vocal qualities like "gravelly baritone" or "clear, resonant tenor" [skills/music-caption-rewriter/templates/acoustic-blues-folk_0001.txt:7-7]().
*   **Vocal Style**: The delivery method, such as "storytelling," "legato choral style," or "Sprechgesang" [skills/music-caption-rewriter/templates/a-cappella-musical-theatre_0001.txt:8-8]().
*   **Harmony/Backing Vocals**: Describes the arrangement of support voices, from "dense, multi-part harmonies" to "monophonic vocal lines" [skills/music-caption-rewriter/templates/acoustic-blues-folk_0001.txt:9-9]().
*   **Vocal FX**: Processing details like "lush hall reverb," "subtle delay," or "pitch-correction" [skills/music-caption-rewriter/templates/a-cappella-choral-pop_0001.txt:10-10]().

### 3. Arrangement
Describes the instrumental lifecycle and rhythmic foundation.
*   **Instrument Lifecycle**: Distinguishes between **Primary** (continuous) and **Secondary** (intermittent) layers [skills/music-caption-rewriter/templates/acoustic-folk-singer-songwriter_0001.txt:12-14]().
*   **Groove & Foundation**: Explains how the rhythm is established, especially in non-percussive tracks (e.g., "rhythmic phrasing of the vocal lines") [skills/music-caption-rewriter/templates/a-cappella-choral-folk_0001.txt:15-15]().
*   **Embellishments & Spatial FX**: Details transitional elements like "reverse-reverb effects" or "ambient forest noises" [skills/music-caption-rewriter/templates/a-cappella-musical-theatre_0001.txt:16-16]().

**Sources:** `skills/music-caption-rewriter/templates/a-cappella-choral-folk_0001.txt` [1-16](), `skills/music-caption-rewriter/templates/a-cappella-musical-theatre_0001.txt` [1-16]()

## Data Flow: From Template to Prompt

The following diagram illustrates how a static template file is transformed into a dynamic prompt for the MiniMax Music 3 model.

### Template Transformation Pipeline
```mermaid
graph TD
    UserQuery["User Query (e.g., 'A sad acoustic song')"] --> Router["genre-router.md"]
    Router --> FamilyIndex["index-acoustic.md"]
    FamilyIndex --> TemplateFile["templates/acoustic-folk-singer-songwriter_0001.txt"]
    
    subgraph "Skill Synthesis (music-caption-rewriter)"
        TemplateFile --> Extractor["Extract Structural Cues"]
        UserQuery --> ConstraintResolver["Override BPM/Key/Mood"]
        Extractor --> Rewriter["LLM Synthesis Logic"]
        ConstraintResolver --> Rewriter
    end
    
    Rewriter --> FinalCaption["Structured Music 3.0 Caption"]
    FinalCaption --> Music3API["/v1/audio/speech (Music 3.0)"]
```
**Sources:** `skills/music-caption-rewriter/templates/` [1-16](), `references/genre-router.md` [1-10]()

## Implementation: Template Mapping

The library maps specific musical concepts to technical descriptions. The table below demonstrates how different templates handle the `Arrangement` section based on genre constraints.

| Subgenre | Primary Instrument | Groove Mechanism | Spatial FX |
| :--- | :--- | :--- | :--- |
| **A Cappella** | Solo Human Voice | Vocal percussion / Syllable articulation | Cathedral-like reverb, wide stereo [a-cappella-choral-folk_0001.txt:13-16]() |
| **Acoustic Blues** | Fingerstyle Guitar | Syncopated fingerpicking pulse | Dry, intimate "room-tone" [acoustic-blues-folk_0001.txt:13-16]() |
| **Pop Ballad** | Steel-string Guitar | Brushed drum kit (Kick/Snare) | Reverse reverb swells [acoustic-pop-singer-songwriter_0001.txt:13-16]() |

**Sources:** `skills/music-caption-rewriter/templates/a-cappella-choral-folk_0001.txt` [13-16](), `skills/music-caption-rewriter/templates/acoustic-blues-folk_0001.txt` [13-16](), `skills/music-caption-rewriter/templates/acoustic-pop-singer-songwriter_0001.txt` [13-16]()

## Maintenance Protocol: Adding New Templates

To maintain the integrity of the `music-caption-rewriter` skill, new templates must adhere to the following protocol:

1.  **Selection**: Ensure the subgenre does not already have a high-quality representative.
2.  **Naming**: Follow `family-subgenre_NNNN.txt`. Increment `NNNN` if the subgenre exists.
3.  **Content Integrity**:
    *   **BPM/Key**: Must be musically plausible for the genre.
    *   **No Copy-Paste**: Descriptions must be unique to avoid model "overfitting" on specific phrases.
    *   **Structure**: Must contain all three headers (`Global Metadata`, `Vocal Details`, `Arrangement`).
4.  **Index Update**: The new template path must be added to the corresponding `references/index-*.md` file under the appropriate `Style Card`.

### Entity Relationship Diagram
```mermaid
erDiagram
    GENRE-ROUTER ||--o{ FAMILY-INDEX : "routes to"
    FAMILY-INDEX ||--o{ STYLE-CARD : "contains"
    STYLE-CARD ||--|| CAPTION-TEMPLATE : "links to path"
    
    CAPTION-TEMPLATE {
        string path "templates/style-sub_NNNN.txt"
        string section1 "Global Metadata"
        string section2 "Vocal Details"
        string section3 "Arrangement"
    }
```
**Sources:** `skills/music-caption-rewriter/templates/` [1-16](), `references/genre-router.md` [1-10]()

---

# Page: Repository Assets & Configuration

# Repository Assets & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [assets/minimax_ttm.wav](assets/minimax_ttm.wav)
- [figures/Music3.png](figures/Music3.png)
- [figures/logo.svg](figures/logo.svg)

</details>



This page provides a high-level overview of the non-code assets and configuration files within the MiniMax-Music3 repository. These include visual architecture diagrams, branding assets, reference audio samples, and essential Git configurations that ensure the integrity of binary data.

## Visual & Audio Assets

The repository contains visual documentation and audio samples that represent the system's output and internal logic. These assets are primarily located in the `figures/` and `assets/` directories.

*   **Architecture Diagrams**: High-resolution PNG files illustrating the Hybrid-LM design, including the Global/Local LLM interaction and the Flow-VAE decoder pipeline.
*   **Branding**: The official UNIMAX logo provided in SVG format, utilizing specific geometry and gradient paths.
*   **Audio Reference**: A sample `.wav` file (`minimax_ttm.wav`) that serves as a quality benchmark for the Text-to-Music (TTM) generation capabilities.

For details on file paths, logo geometry, and audio specifications, see [Visual & Audio Assets](#4.1).

### Asset System Mapping
The following diagram bridges the visual assets to their respective roles in the documentation and project identity.

```mermaid
graph TD
    subgraph "Visual & Audio Space"
        A["minimax_ttm.wav"]
        B["Music3.png"]
        C["logo.svg"]
    end

    subgraph "Code & Project Entities"
        D["Reference Audio Sample"]
        E["Architecture Figure"]
        F["UNIMAX Branding"]
    end

    A --- D
    B --- E
    C --- F
```
**Sources:**
- `assets/minimax_ttm.wav:1-5`()
- `figures/Music3.png:1-10`()
- `figures/logo.svg:1-9`()

## Git Configuration

The repository utilizes specific Git configuration files to manage how different file types are handled by version control, ensuring that binary audio files are not corrupted by line-ending conversions and that local system noise is excluded.

*   **Binary Integrity**: The `.gitattributes` file is configured to treat `.wav` files as strictly binary. This disables filters, diffing, and text-based merging, which is critical for maintaining the `RIFF/WAVE` header structure required for playback.
*   **Environment Cleanliness**: The `.gitignore` file manages repository hygiene by excluding platform-specific metadata like `.DS_Store`.

For details on the specific Git flags used, see [Git Configuration](#4.2).

### Configuration Entity Mapping
This diagram associates Git configuration files with the specific behaviors they enforce within the repository environment.

```mermaid
graph LR
    subgraph "Configuration Files"
        G[".gitattributes"]
        H[".gitignore"]
    end

    subgraph "Enforced Behaviors"
        I["-filter -diff -merge -text"]
        J[".DS_Store Exclusion"]
    end

    G --> I
    H --> J
```
**Sources:**
- `.gitattributes:1-1`()
- `.gitignore:1-1`()

## Asset Summary Table

| Asset Category | File Path | Purpose |
| :--- | :--- | :--- |
| **Audio** | `assets/minimax_ttm.wav` | Reference output for TTM generation [assets/minimax_ttm.wav:1-2]() |
| **Diagrams** | `figures/Music3.png` | Architecture visualization [figures/Music3.png:1-3]() |
| **Branding** | `figures/logo.svg` | UNIMAX vector logo [figures/logo.svg:1-2]() |
| **Git Config** | `.gitattributes` | Binary handling for audio [ .gitattributes:1-1]() |
| **Git Config** | `.gitignore` | Exclusion of OS-specific files [ .gitignore:1-1]() |

---
*Next Page: [Visual & Audio Assets](#4.1)*

---

# Page: Visual & Audio Assets

# Visual & Audio Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/minimax_ttm.wav](assets/minimax_ttm.wav)
- [figures/Music3.png](figures/Music3.png)
- [figures/logo.svg](figures/logo.svg)
- [figures/music3.0-Architecture-Diagram.png](figures/music3.0-Architecture-Diagram.png)

</details>



This page documents the visual and audio assets stored within the `figures/` and `assets/` directories of the MiniMax-Music3 repository. These assets provide the structural definitions of the model architecture, branding identity, and audio performance benchmarks required for technical validation and integration.

## Architecture Diagrams

The repository contains two primary architectural diagrams that visualize the Hybrid-LM design, the tokenization process, and the flow-matching synthesis pipeline.

### Music3.0 Architecture Overview
The `figures/music3.0-Architecture-Diagram.png` provides a high-level view of the end-to-end generation process, starting from text/audio prompts through the dual-LLM stage to the final Flow-VAE decoding.

**Key Components Visualized:**
*   **Prompt Processing:** Handling of text instructions and reference audio.
*   **Hybrid-LM Stage:** Interaction between the 8B Global LLM and the 0.6B Local LLM.
*   **RVQ Tokenization:** Representation of audio as discrete Residual Vector Quantization tokens.
*   **Flow Matching & Flow-VAE:** The transition from discrete tokens to continuous hidden states and finally to the 44.1kHz audio waveform.

### System Flow Diagram
The `figures/Music3.png` diagram focuses on the data flow between the Natural Language Space (user prompts) and the Code Entity Space (model components).

**Code Entity Mapping:**
| System Name | Code/Component Role |
| :--- | :--- |
| **Global LLM** | 8B parameter model handling long-range semantic structure. |
| **Local LLM** | 0.6B parameter model predicting fine-grained acoustic details. |
| **Flow-VAE** | High-fidelity decoder converting latent states to PCM audio. |
| **RVQ Tokens** | Discrete audio representation used by the LLM stages. |

**Sources:**
*   [figures/music3.0-Architecture-Diagram.png:1-10]()
*   [figures/Music3.png:1-10]()

---

## Branding Assets (UNIMAX Logo)

The `figures/logo.svg` file defines the visual identity for the UNIMAX platform, which hosts the MiniMax Music 3.0 model. The SVG is structured for high-resolution scaling and web integration.

### SVG Implementation Details
*   **Dimensions:** 144x48 pixels [figures/logo.svg:1-1]()
*   **Geometry:** The logo consists of a stylized icon and a wordmark.
*   **Gradient:** The icon utilizes a linear gradient named `paint0_linear_17_483` [figures/logo.svg:2-2]().
*   **Wordmark:** The text "UNIMAX" is rendered using precise vector paths for each character (`U`, `N`, `I`, `M`, `A`, `X`) [figures/logo.svg:3-9]().

**Sources:**
*   [figures/logo.svg:1-10]()

---

## Reference Audio Sample

The repository includes a reference audio file, `assets/minimax_ttm.wav`, which serves as a benchmark for the model's Text-to-Music (TTM) capabilities.

### Technical Specifications
*   **Format:** RIFF WAVE [assets/minimax_ttm.wav:1-1]()
*   **Role:** This file represents a "Golden Sample" generated by the Music 3.0 pipeline. It is used to verify that the environment setup (including Flow-VAE and the Hybrid-LM) is producing audio that matches the expected quality and style characteristics of the MiniMax model.
*   **Integration:** In testing scenarios, this file is often compared against local generation outputs to ensure parity in sample rate (44.1kHz) and bit depth.

**Sources:**
*   [assets/minimax_ttm.wav:1-5]()

---

## Data Flow & Entity Mapping

The following diagrams illustrate how the visual and audio assets relate to the underlying code execution and model components.

### Diagram 1: Prompt to Waveform Pipeline
This diagram maps the conceptual generation stages to the specific model entities described in the architecture figures.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Prompt / Instructions"] --> B["music-caption-rewriter"]
        B --> C["Structured Caption"]
    end

    subgraph "Code Entity Space"
        C --> D["Global LLM (8B)"]
        D --> E["Local LLM (0.6B)"]
        E --> F["RVQ Token Predictor"]
        F --> G["Flow Matching Module"]
        G --> H["Flow-VAE Decoder"]
    end

    subgraph "Asset Space"
        H --> I["Output .wav (e.g., minimax_ttm.wav)"]
        J["Music3.png"] -.-> D
        J -.-> H
    end
```

### Diagram 2: Asset Directory Structure
This diagram shows the relationship between the repository's physical assets and the documentation of the system architecture.

```mermaid
graph LR
    subgraph "Repository Root"
        subgraph "figures/"
            F1["music3.0-Architecture-Diagram.png"]
            F2["Music3.png"]
            F3["logo.svg"]
        end
        subgraph "assets/"
            A1["minimax_ttm.wav"]
        end
    end

    F1 -->|"Visualizes"| M1["Hybrid-LM Logic"]
    F2 -->|"Maps"| M2["System Data Flow"]
    A1 -->|"Benchmarks"| M3["Model Output Quality"]
    F3 -->|"Branding"| M4["UNIMAX Platform"]
```

**Sources:**
*   [figures/music3.0-Architecture-Diagram.png:1-10]()
*   [figures/Music3.png:1-10]()
*   [assets/minimax_ttm.wav:1-5]()
*   [figures/logo.svg:1-10]()

---

# Page: Git Configuration

# Git Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)

</details>



This page documents the repository's Git configuration files, specifically focusing on how the environment manages binary audio assets and operating system metadata. Proper configuration of these files ensures the integrity of the high-fidelity audio samples used to demonstrate the MiniMax Music 3 model's output capabilities.

## Audio Asset Integrity (.gitattributes)

The repository includes a `.gitattributes` file that explicitly defines how Git should handle Waveform Audio File Format (`.wav`) files. Because the repository contains reference audio samples such as `assets/minimax_ttm.wav`, it is critical that these files are treated as immutable binary blobs rather than text-based source code.

### Implementation Details
The configuration for `*.wav` files uses a specific set of attribute negations to prevent Git from attempting any form of transformation or analysis that could corrupt the audio data.

| Attribute | Setting | Technical Purpose |
| :--- | :--- | :--- |
| `text` | `-text` | Disables end-of-line (EOL) normalization. Prevents Git from converting `LF` to `CRLF` or vice-versa, which would destroy the binary structure of a `.wav` header. |
| `diff` | `-diff` | Instructs Git not to attempt generating a textual diff for these files. This improves performance and prevents terminal pollution when running `git diff`. |
| `merge` | `-merge` | Prevents Git from attempting to auto-merge conflicts within audio files. Binary conflicts must be resolved manually by choosing one version over the other. |
| `filter` | `-filter` | Disables any configured clean/smudge filters (such as keyword expansion), ensuring the file on disk exactly matches the file in the index. |

**Sources:**
- [.gitattributes:1-1]()

### Data Flow: Git Operations on Audio Assets

The following diagram illustrates how the `.gitattributes` settings intercept standard Git workflows to protect the `assets/minimax_ttm.wav` file.

**Audio Binary Protection Flow**
```mermaid
graph TD
    subgraph "Git_Core_Logic"
        [".gitattributes_Parser"] --> ["Attribute_Check"]
    end

    subgraph "File_System"
        ["assets/minimax_ttm.wav"]
    end

    ["Attribute_Check"] -- "Match *.wav" --> ["Disable_EOL_Conversion"]
    ["Attribute_Check"] -- "Match *.wav" --> ["Disable_Diff_Engine"]
    ["Attribute_Check"] -- "Match *.wav" --> ["Disable_Merge_Logic"]

    ["Disable_EOL_Conversion"] --> ["Binary_Integrity_Preserved"]
    ["Binary_Integrity_Preserved"] --> ["Git_Object_Store"]

    style ["Binary_Integrity_Preserved"] stroke-width:2px
```
**Sources:**
- [.gitattributes:1-1]()

## Environment Exclusions (.gitignore)

The `.gitignore` file is configured to maintain a clean repository state by excluding metadata files generated by the macOS operating system.

### Excluded Entities
The current configuration targets specific system artifacts:

1.  **.DS_Store**: These files are created by the macOS Finder to store custom attributes of a folder (such as icon positions or background images). Excluding these prevents noise in pull requests and ensures that developer-specific UI preferences do not leak into the shared codebase.

**Sources:**
- [.gitignore:1-2]()

### Mapping System Metadata to Repository State

This diagram shows how the `.gitignore` logic prevents local OS artifacts from entering the code entity space of the MiniMax Music 3 project.

**Exclusion Logic Mapping**
```mermaid
graph LR
    subgraph "Local_Environment"
        ["OS_Artifacts"] -- ".DS_Store" --> ["Ignored_by_Git"]
    end

    subgraph "Code_Entity_Space"
        ["Skill_Logic"] -- "music-caption-rewriter" --> ["Tracked_Files"]
        ["Assets"] -- "minimax_ttm.wav" --> ["Tracked_Files"]
        ["Docs"] -- "genre-router.md" --> ["Tracked_Files"]
    end

    ["Ignored_by_Git"] -.-> ["Git_Commit_History"]
    ["Tracked_Files"] ===> ["Git_Commit_History"]
```
**Sources:**
- [.gitignore:1-1]()
- [.gitattributes:1-1]()

---

# Page: Glossary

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