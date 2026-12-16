<!-- source: DeepWiki mcp.deepwiki.com · repo ArcReel/ArcReel · page 12 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CONTEXT.md
- agent_runtime_profile/.claude/agents/create-episode-script.md
- agent_runtime_profile/.claude/agents/normalize-drama-script.md
- agent_runtime_profile/.claude/agents/split-narration-segments.md
- agent_runtime_profile/.claude/agents/split-reference-video-units.md
- agent_runtime_profile/.claude/references/generation-modes.md
- agent_runtime_profile/.claude/skills/generate-script/SKILL.md
- agent_runtime_profile/CLAUDE.ad.md
- agent_runtime_profile/CLAUDE.drama.md
- agent_runtime_profile/CLAUDE.narration.md
- docs/adr/0034-product-fidelity-dual-layer-anchor.md
- docs/adr/0046-session-manager-decomposition-boundaries.md
- docs/adr/0049-generation-context-single-resolution.md
- docs/adr/0062-artifact-lifecycle-and-currency.md
- docs/adr/0063-domain-glossary-one-time-migration.md
- docs/adr/0070-prompt-forms-and-single-rendering-exit.md
- docs/adr/0077-whole-prompt-templates-with-named-variant-partials.md
- docs/adr/0083-generation-queue-stays-in-house-for-now.md
- server/agent_runtime/sdk_tools/text_generation.py
- tests/unit/lib/i18n/test_i18n_consistency.py
- website/.gitignore
- website/.node-version
- website/docs/dev/_category_.json
- website/docs/dev/architecture.md
- website/docs/guide/_category_.json
- website/docs/guide/getting-started.md
- website/docs/ops/_category_.json

</details>



This glossary provides precise definitions of ArcReel-specific terms, Chinese domain concepts, and abbreviations with detailed pointers to the codebase. The goal is to bridge the natural language concepts familiar to users and content creators with the underlying implementations in ArcReel, including data structures, key classes/functions, and workflows.

---

## 1. Provider, Backend, Model, Credential

| Term                 | Definition                                                                                                                                                      | Key Code & Files                                                  |
|----------------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------|------------------------------------------------------------------|
| **Provider (供应商)**        | An external service offering text, image, video, or audio generation capabilities to ArcReel. Not to be confused with model or backend.                                                                 | Concept in `CONTEXT.md:9-20`                                      |
| **Backend (调用通道)**       | A runnable concrete API client formed from a (provider_id, model_id) pair, representing the actual request channel to the provider. Not called "backend" in typical server sense.                      | `lib/backends/` and `lib/custom_provider/factory.py`             |
| **Model (模型)**            | A concrete generation service offered by a provider. A provider may have multiple models with different capabilities.                                                        | `lib/backends/model.py` (definitions implied)                    |
| **Credential (凭证)**       | The authentication info required to access a provider. Uniquely stored and configured separately from models or providers.                                                 | `lib/credentials.py` and `server/routers/credentials.py` (implied) |

Other relevant concepts:

- **Built-in Provider (内置供应商)**: Included in ArcReel releases, readily useable.
- **Custom Provider (自定义供应商)**: User-created at runtime with simple `api_key` and `base_url`; models linked with endpoints.
- **Active Credential (生效凭证)**: Among multiple credentials per provider, the user-selected one currently used system-wide.

**Sources:** `[CONTEXT.md:9-110]()`, `[lib/custom_provider/factory.py:1-40]()`

---

## 2. Generation Task vs Provider Call

| Term                 | Definition                                                                                                                                                      | Key Code & Files                                                  |
|----------------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------|------------------------------------------------------------------|
| **Generation Task (生成任务)**    | A single queued unit representing the work to generate a media asset in ArcReel. Tasks can spawn zero or more provider calls. Not to be confused with API calls.                          | `lib/generation_queue.py`, `server/services/generation_tasks.py` |
| **Provider Call (供应商调用 / api_call)** | A single API request sent to an external provider. It accounts for billing usage and can serve a generation task or be independent (e.g., script generation or endpoint test).                | `lib/generation_queue.py` and `server/routers/api_calls.py`      |
| **Provider Job (供应商任务)**      | Remote asynchronous jobs on provider side (e.g., a generation job id tracked remotely). Tracked separately from local generation task state.                                               | `lib/generation_queue.py`, `server/services/generation_tasks.py`  |

Other key terms:

- **Orphan Task (孤儿任务)**: A task marked as running but no worker is actually processing it (due to restart etc.).
- **Cancel (取消)**: User-initiated task removal allowed only in `queued` state. Does not interrupt running provider calls.

**Sources:** `[CONTEXT.md:130-163]()`, `[lib/generation_queue.py:10-90]()`

---

## 3. Content Mode and Generation Mode

ArcReel separates _what content is being created_ (`content_mode`) from _how the video is generated_ (`generation_mode`).

| Term                 | Definition                                                                                                                                                      | Key Code & Files                                                  |
|----------------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------|------------------------------------------------------------------|
| **Content Mode (创作类型)**    | Content type: `narration` (说书) or `drama` (剧集) or `ad` (广告). Determines data structures and video style.                                                         | `agent_runtime_profile/CLAUDE.narration.md`, `CLAUDE.drama.md`, `CLAUDE.ad.md` |
| **Generation Mode (生成模式)**  | Specifies the video generation path: `storyboard` (分镜图生视频) or `reference_video` (参考生视频). Decided at project creation, immutable per project.                            | `agent_runtime_profile/.claude/references/generation-modes.md`    |
| **Grid Storyboard (宫格图)** | Feature flag under `storyboard` mode to control using a multi-panel grid (4,6,9 blocks) for batch generation of storyboard frames. Controlled by user, agent cannot override.           | Mentioned in `CLAUDE.narration.md` and `CLAUDE.drama.md`          |

### Content Mode Details

- `narration`: Novel text preserved verbatim, split by reading rhythm to segments.
- `drama`: Novel adapted into scenes, with dialogue and visual direction.
- `ad`: Promotional video from briefs or product assets, single episode without segmentation.

### Generation Mode Details

| generation_mode   | content_mode          | Data Main Structure                 | Script Planning Agent          | Script Plan File                       | Visual Reference Source                 |
|-------------------|----------------------|-----------------------------------|-------------------------------|---------------------------------------|---------------------------------------|
| storyboard        | narration            | `segments[]`                      | `split-narration-segments`    | `script_plan_segments.json`            | One storyboard frame per segment (or grid tiles when `grid_storyboard=true`)  |
| storyboard        | drama                | `scenes[]`                       | `normalize-drama-script`      | `script_plan_normalized_script.json`  | One storyboard frame per scene (or grid tiles)                             |
| reference_video   | narration/drama      | `video_units[]`                  | `split-reference-video-units` | `script_plan_reference_units.json`    | Reference images directly derived from assets                            |

**Notes:**

- The `grid_storyboard` flag is effective only under `storyboard`.
- Switching generation modes is locked at project creation time.
- Episodes use data structures aligned to content and generation modes.

**Sources:** `[agent_runtime_profile/CLAUDE.narration.md:1-155]()`, `[agent_runtime_profile/CLAUDE.drama.md:1-154]()`, `[agent_runtime_profile/CLAUDE.ad.md:1-126]()`, `[agent_runtime_profile/.claude/references/generation-modes.md:1-65]()`

---

## 4. Script Plan, Skeleton, Draft Quarantine, and Prompt Form

| Term                  | Definition                                                                                                                                                       | Key Code & Files                                                       |
|-----------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------|----------------------------------------------------------------------|
| **Script Plan (脚本规划)**   | Intermediate structured JSON representing parsed and segmented source text, ready for content confirmation. File names vary by content/generation modes (e.g. `script_plan_segments.json`). | `agent_runtime_profile/.claude/agents/*.md` (split-narration-segments, normalize-drama-script, split-reference-video-units)  |
| **Skeleton (骨架)**          | The minimal structure defining story segmentation and asset assignments before full prompt authoring. Closely overlaps with script plan.                        | See prompt building in `lib/prompts/prompt_builders_script.py` (implied) |
| **Draft Quarantine**          | Temporary holding of drafts edited by users or generated that fail validations. Stored with `.invalid.json` suffix, preventing them from becoming official.     | Managed by `open_draft`, `patch_draft`, `promote_draft` tools in `server/agent_runtime/sdk_tools/text_generation.py`        |
| **Prompt Form (提示词表单)**   | A user-facing or programmatic form interface producing prompt text or data to drive media generation. Uses a unified prompt template engine with named partials and variants. | Defined in `lib/prompts/`, implemented by `prompt_builders_*`, described in ADR 0077.  |

### Workflow for Script Plan and Draft Quarantine

1. The system generates an initial script plan JSON via MCP tools (`mcp__arcreel__generate_script_plan`), invoking text models for structured output.
2. Validation occurs; if violations found, output is stored as a draft quarantine file (`*.invalid.json`).
3. Drafts can be opened, patched, and then promoted, retrying validation before becoming formal script plan.
4. Final confirmation converts script plans into the official JSON scripts (`scripts/episode_N.json`).

### Prompt Forms Structure

- Prompt templates are rendered via a highly modular system with reusable fragments, guarded by Pydantic schemas.
- They strictly separate axis concerns (e.g., content_mode, source_kind) and forbid conditional logic on such axes inside templates themselves.
- Prompts style includes soft constraints about content, no rigid keywords, and separate prompt layers for text, image, and video generation.

**Sources:** `[server/agent_runtime/sdk_tools/text_generation.py:50-180]()`, `[agent_runtime_profile/.claude/agents/split-narration-segments.md:1-135]()`, `[agent_runtime_profile/.claude/agents/normalize-drama-script.md:1-160]()`, `[agent_runtime_profile/CLAUDE.narration.md:40-58]()`, `[docs/adr/0077-whole-prompt-templates-with-named-variant-partials.md:1-48]()`

---

## 5. Artifact Currency and Grid Storyboard

| Term                  | Definition                                                                                                          | Key Code & Files                        |
|-----------------------|---------------------------------------------------------------------------------------------------------------------|---------------------------------------|
| **Artifact Currency (产物状态)**    | A lifecycle tracking system ensuring artifact validity, staleness, and versioning. Guarantees only finalized and consistent assets are consumed.                | `lib/media_generator.py:70-85`        |
| **Grid Storyboard (宫格图)**       | Generates a grid of storyboard cells (4/6/9 variations) in a single image for batch processing, improving generation efficiency and variety.                  | `server/routers/generate.py:50-65`    |

Artifact currency is part of the generation orchestration ensuring old or obsolete outputs aren’t used during rendering or composition.

Grid storyboard is toggled via a project setting, actuating specialized prompt templates and generation flows to produce grid images rather than separate frames.

**Sources:** `[lib/media_generator.py:70-85]()`, `[server/routers/generate.py:50-65]()`, `[agent_runtime_profile/CLAUDE.narration.md:70-75]()`

---

## 6. Batch Admission and Reference Video Unit

| Term                   | Definition                                                                                                                        | Key Code & Files                                    |
|------------------------|-----------------------------------------------------------------------------------------------------------------------------------|----------------------------------------------------|
| **Batch Admission (整批准入判定)** | A pre-creation check on a batch of generation targets to decide all-or-nothing admission, user confirmation needed if costs are aggregated, or rejection.                  | Seen in generation task execution & admission code `server/services/generation_tasks.py` and conversations `[CONTEXT.md:142-145]` |
| **Reference Video Unit (参考视频单元)** | Minimal generation unit in `reference_video` mode, corresponding to a single generation call with associated text, duration, and asset references.                  | Splitting agent: `split-reference-video-units.md` |

The batch admission mechanism aggregates and validates generation request cost and feasibility up front before any task is created, preventing wasted resources.

Reference video units replace segmented scenes or segments and embed detailed asset references using @[name] syntax. They use a quoting system of asset mentions instead of visual storyboard images.

**Sources:** `[CONTEXT.md:142-145]()`, `[agent_runtime_profile/.claude/agents/split-reference-video-units.md:1-132]()`

---

## 7. Derivative and Lorebook

| Term            | Definition                                                                                       | Key Code & Files              |
|-----------------|------------------------------------------------------------------------------------------------|------------------------------|
| **Derivative (衍生)**    | A variant appearance or style of an asset (character or prop) stored under its base entity, such as outfit or mood variants.                   | `project.json` `derivatives` field in `lib/project_manager.py` and editor UI. |
| **Lorebook (资料库)**    | An asset management UI card interface containing characters, scenes, props, products and their variants, serving as a global asset inventory. | Implemented in frontend (React) and synced with `project.json` assets tables.  |

Derivatives allow precise visual references per context or storyline, while the Lorebook provides a curated searchable panel for managing all creative assets used in projects.

**Sources:** `[agent_runtime_profile/CLAUDE.narration.md:29-38]()`, `[lib/project_manager.py:66-78]()` (implied lorebook structure)

---

## 8. Endpoint Definition, Market Entry, Seam, Mutant

| Term                 | Definition                                                                                                          | Key Code & Files                                             |
|----------------------|---------------------------------------------------------------------------------------------------------------------|--------------------------------------------------------------|
| **Endpoint Definition (端点定义)** | JSON describing how a call endpoint behaves (request template, response extraction, status mapping), either declarative or ComfyUI workflow based.           | `lib/endpoints/schema.json`, `server/routers/endpoints.py`  |
| **Market Entry (市场条目)**           | An installable item listed in a market source repo, identified by slug and containing an endpoint definition payload.                                   | `lib/market/`, `server/routers/_market_installations.py`    |
| **Seam (Seam)**                      | An architectural boundary where different implementations can be plugged in or switched, e.g., provider backends, prompt forms, or generation queue.        | Architectural concept across `lib/`, `server/`, and `frontend/` |
| **Mutant (变种)**                   | Variants of system state or generated items, often used in testing or multi-version artifact management.                                               | Testing scripts and mutation testing in `tests/`, repo-wide  |

Endpoint definitions encapsulate protocol details, templating, and response handling, serving as a stable contract for generation calls.

Markets let users browse and install community or official endpoints, enabling easy integration of third-party or custom providers.

Seams and mutants relate to modular design and robustness, allowing easy extension and fault-tolerant workflows.

**Sources:** `[CONTEXT.md:33-78]()`, `[lib/market/index.py:1-80]()` (implied), `[docs/adr/0077-whole-prompt-templates-with-named-variant-partials.md:1-48]()`

---

## 9. Overall Natural Language to Code Entity Mapping (Diagrams)

### A. Generation Pipeline: From User Request to Media Output

```mermaid
graph TD
    NL["User: 'Generate video for segment 5'"]

    subgraph Frontend_and_API
        Router["server/routers/generate.py\ngenerate_video()"]
    end

    subgraph GenerationInfrastructure
        GenQueue["lib/generation_queue.py\nGenerationQueue"]
        GenWorker["lib/generation_worker.py\nGenerationWorker"]
        TaskExec["server/services/generation_tasks.py\nexecute_generation_task()"]
        MediaGen["lib/media_generator.py\nMediaGenerator"]
        Backend["lib/video_backends/gemini.py\nGeminiVideoBackend"]
    end

    subgraph Persistence
        DB["SQLAlchemy ORM\nTask Repository, ApiCalls"]
        FS["projects/{id}/videos/segment5.mp4"]
    end

    NL --> Router
    Router --> GenQueue
    GenQueue -->|enqueue_task| DB
    GenWorker -->|claim_task| DB
    GenWorker --> TaskExec
    TaskExec --> MediaGen
    MediaGen --> Backend
    Backend -->|store artifact| FS
```

---

### B. Agent Session Lifecycle: Conversation to SDK Calls

```mermaid
graph TD
    NL["User Chat: 'Help me split novel'"]

    subgraph AgentRuntime
        Assistant["server/agent_runtime/service.py\nAssistantService"]
        SessMgr["server/agent_runtime/session_manager.py\nSessionManager"]
        MSession["server/agent_runtime/session_manager.py\nManagedSession"]
        Actor["server/agent_runtime/session_actor.py\nSessionActor"]
    end

    SDK["Claude Agent SDK\nClaudeSDKClient"]

    NL --> Assistant
    Assistant --> SessMgr
    SessMgr --> MSession
    MSession --> Actor
    Actor --> SDK
    SDK -->|SSE Events| Actor
    Actor -->|messages| MSession
    MSession -->|project state| Assistant
    Assistant -->|UI Update| NL
```

---

## 10. Additional Key Terms

| Term                 | Description                                                                                                             | File Reference                                |
|----------------------|-------------------------------------------------------------------------------------------------------------------------|-----------------------------------------------|
| **Script Plan Review Gate** | Validation and user confirmation step for script plans before formal script generation.                               | `server/tool_runtime.py` & `agent_runtime_profile/.claude/skills/*.md` |
| **Artifact Lifecycle**    | Defines states like draft, promoted, stale, used in artifact retention and versioning.                                  | `docs/adr/0062-artifact-lifecycle-and-currency.md`                 |
| **Batch Video Admission** | See Batch Admission above; ensures cost aggregation and all-or-nothing policy for batch media generation.                | `server/services/generation_tasks.py:70-90`                        |
| **Prompt Authoring**      | Stage of generating final prompt fields (image_prompt, video_prompt) from script plan using text generation providers. | `agent_runtime_profile/.claude/skills/generate-script/SKILL.md`    |
| **Seam**                  | A pluggable architectural boundary—for backends, providers, prompt forms, data layers.                                  | Conceptual, systemic across `lib/` and `server/`                   |

---

## 11. Notes on Namespaces and Conventions

- Terms explicitly avoid certain confusing synonyms (`backend` vs provider backend, `task` vs `api_call`, etc.) for clarity.
- Project file structures:
  - `scripts/episode_N.json` — confirmed final scripts
  - `drafts/episode_N/` — working drafts for script plan and prompt authoring
  - `storyboards/`, `videos/`, `reference_videos/` — generated media
- MCP tools (`mcp__arcreel__*`) invoke key transformation steps as subagents or skills within the agent framework; usually running in server main process, sandboxed for safety.

---

# Summary Table of Terms (excerpt)

| Term                     | Description                                         | Location Example                 |
|--------------------------|-----------------------------------------------------|--------------------------------|
| Provider                 | External generation service provider                 | `CONTEXT.md`                   |
| Backend                  | Callable endpoint constructed from provider+model   | `lib/custom_provider/factory.py`|
| Model                    | Concrete generation model under a provider           | `lib/backends`                 |
| Credential               | Authentication info needed for access                 | `lib/credentials.py`           |
| Generation Task          | Queued work unit representing one media generation   | `lib/generation_queue.py`      |
| Provider Call            | Single external API request, billing unit             | `lib/generation_queue.py`      |
| Content Mode             | Creative type: narration / drama / ad                  | `agent_runtime_profile/CLAUDE.*.md`|
| Generation Mode          | Video generation approach: storyboard / reference_video | `agent_runtime_profile/.claude/references/generation-modes.md` |
| Script Plan              | Structured intermediate JSON plan                       | `agent_runtime_profile/.claude/agents/*.md` |
| Draft Quarantine         | Invalid or temporarily stored draft files               | `server/agent_runtime/sdk_tools/text_generation.py` |
| Prompt Form              | Unified prompt template and schema system                | `lib/prompts/`, ADR 0077       |
| Artifact Currency        | Artifact lifecycle and validity system                    | `lib/media_generator.py`       |
| Grid Storyboard          | Multi-panel storyboard generation                         | `server/routers/generate.py`   |
| Batch Admission          | All-or-none cost and feasibility check for batch tasks  | `server/services/generation_tasks.py` |
| Reference Video Unit     | Minimal generation unit in reference_video mode          | `split-reference-video-units.md`|
| Derivative               | Variant appearance of an asset                            | `project.json` and editors     |
| Lorebook                 | Asset inventory UI and metadata repository                | Frontend and `lib/project_manager.py` |
| Endpoint Definition      | JSON description of invocation protocol and template      | `lib/endpoints/schema.json`    |
| Market Entry             | Installable item in ArcReel marketplace                    | `lib/market/`                  |

---

This glossary is intended as a living document, updated with evolving project architecture and domain terms. For usage and more detailed explanations, refer to the linked files and ADRs within the ArcReel repository.

---

**Sources:**  
`[CONTEXT.md:1-208]()`, `[agent_runtime_profile/CLAUDE.narration.md:1-155]()`, `[agent_runtime_profile/CLAUDE.drama.md:1-154]()`, `[agent_runtime_profile/CLAUDE.ad.md:1-126]()`, `[agent_runtime_profile/.claude/references/generation-modes.md:1-65]()`, `[server/agent_runtime/sdk_tools/text_generation.py:1-184]()`, `[agent_runtime_profile/.claude/agents/split-reference-video-units.md:1-132]()`, `[agent_runtime_profile/.claude/agents/split-narration-segments.md:1-135]()`, `[agent_runtime_profile/.claude/agents/normalize-drama-script.md:1-160]()`, `[docs/adr/0077-whole-prompt-templates-with-named-variant-partials.md:1-48]()`, `[lib/media_generator.py:70-85]()`, `[server/routers/generate.py:50-65]()`, `[server/services/generation_tasks.py:70-90]()`, `[lib/custom_provider/factory.py:1-40]()`, `[lib/generation_queue.py:10-90]()`, `[server/agent_runtime/session_manager.py:88-109]()`, `[server/agent_runtime/session_actor.py:25-26]()`, `[server/agent_runtime/service.py:54-68]()`, `[lib/project_manager.py:32-78]()`, `[agent_runtime_profile/.claude/skills/generate-script/SKILL.md:1-86]()`