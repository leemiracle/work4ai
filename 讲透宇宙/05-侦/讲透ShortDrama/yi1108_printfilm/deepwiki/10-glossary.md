<!-- source: DeepWiki mcp.deepwiki.com · repo yi1108/printfilm · page 10 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- admin/src/lib/tokenfreeRecommendedModels.ts
- backend/app/api/drama/episodes.py
- backend/app/services/ark.py
- backend/app/services/billing/pricing.py
- backend/app/services/drama/access.py
- backend/app/services/drama/jobs.py
- backend/app/services/ffmpeg_compose.py
- backend/app/services/seedance_segments.py
- backend/app/services/seedream_text_soften.py
- backend/app/services/tokenfree_pricing.py
- backend/tests/test_seedance_segments.py
- backend/tests/test_seedream_text_soften.py
- backend/tests/test_tokenfree_pricing.py
- docs/BILLING.md
- frontend/src/components/drama/DramaGenTaskDetail.tsx
- frontend/src/i18n/locales/en/shell.ts
- frontend/src/i18n/locales/zh/shell.ts
- frontend/src/lib/dramaGenError.ts
- frontend/src/pages/drama/canvas/CanvasAssetNode.tsx
- frontend/src/pages/drama/canvas/CanvasStore.tsx
- frontend/src/pages/drama/canvas/canvas.css
- frontend/src/styles/printfilm.css

</details>



### Purpose and Scope
This document defines the core domain terms, architectural concepts, models, and subsystem identifiers used across the `PRINTFILM` codebase. It serves as a technical reference linking high-level natural language terminology to specific code entities, database models, and service modules.

---

## 1. Core Product & Pipeline Domain Terms

### Kepu (AI Short Video Pipeline)
`Kepu` refers to the template-driven, science/marketing short-video pipeline. It transforms a user topic or script into a storyboard, generates images and videos per shot, and composes them via FFmpeg into a polished video with auto-synced narration [README.md:8-8(), README.md:45-52()].
* **Code Entities**: Defined in [backend/app/services/seedance_segments.py:1-5]() and composed in [backend/app/services/ark.py:1-3]().

### Drama (AI 漫剧 - Serialized Comic Drama)
`Drama` is the multi-episode narrative pipeline designed for serialized comic dramas. It manages projects, episodes, fragments (shots), and a centralized asset library (characters, scenes, props) with a React Flow canvas editor [README.md:36-44(), backend/app/models_drama.py:1-24()].
* **Code Entities**: Routers and services located in [backend/app/api/drama/episodes.py:1-100]() and [backend/app/services/drama/jobs.py:1-56()].

### segment_script
A structured script format used in multi-shot generation. Each shot contains production cues, narration, and `@duration:N` beats that dictate clip length and pacing [backend/app/services/seedance_segments.py:1-5()].
* **Code Entities**: Parsed and expanded via `prepare_fragment_content` in [backend/app/backend/app/services/drama/build_fragments.py]() and `build_seedance_prompt`.

### Style Lock
A mechanism to maintain visual consistency across distinct shots and generated assets. It applies rigorous prompt prefixes (e.g., turnaround board templates, subject style tags) and text softeners to prevent drift [backend/app/services/ark.py:144-189(), backend/app/services/seedream_text_soften.py:1-5()].
* **Code Entities**: `soften_seedream_input_text` and `compact_seedream_prompt_for_retry` in [backend/app/services/seedream_text_soften.py:100-123()].

### Tail-Frame Link
The practice of passing the ending frame (last frame URL) of a preceding shot as an image input prompt (i2v) to the subsequent shot to ensure visual continuity in motion sequences.
* **Code Entities**: Managed via `ensure_fragment_last_frame_url` and `read_fragment_last_frame_url` in [backend/app/api/drama/episodes.py:53-56()].

### Character Bible (Asset Library)
The centralized repository of reusable entities (characters, scenes, props) bound to a drama project, ensuring consistent visual representations via generated reference images and metadata [README.md:36-44(), backend/app/models_drama.py:19-24()].
* **Code Entities**: `DramaAsset` and `DramaFragmentAssetRef` models in [backend/app/models_drama.py:18-24()].

### Ken Burns Effect
A panning and zooming visual effect applied dynamically to static images during FFmpeg composition to simulate motion when video generation is bypassed (`image_text` mode) [README.md:49-52(), backend/app/services/ffmpeg_compose.py:1-1()].
* **Code Entities**: Implemented in [backend/app/services/ffmpeg_compose.py]().

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        A["Kepu Short Video"]
        B["Drama Comic Series"]
        C["Style Lock"]
        D["Tail-Frame Link"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        E["backend/app/services/seedance_segments.py"]
        F["backend/app/models_drama.py"]
        G["backend/app/services/seedream_text_soften.py"]
        H["backend/app/api/drama/episodes.py::ensure_fragment_last_frame_url"]
    end

    A --> E
    B --> F
    C --> G
    D --> H

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: [README.md:36-52](), [backend/app/services/seedance_segments.py:1-5](), [backend/app/models_drama.py:18-24](), [backend/app/services/seedream_text_soften.py:1-5](), [backend/app/api/drama/episodes.py:53-56]()*

---

## 2. AI Model & Gateway Domain Terms

### Seedream
Volcengine’s image generation model family (e.g., `seedream-5-0-pro`) utilized for rendering character turnaround boards, background scenes, and individual keyframes [README.md:184-185(), backend/app/services/ark.py:1-3()].
* **Code Entities**: Handled in [backend/app/services/ark.py:106-141()] and text-softened in [backend/app/services/seedream_text_soften.py:1-5()].

### Seedance
Volcengine’s video generation model family (e.g., `seedance-2-5`) characterized by native audio/speech synchronization capabilities, producing clips with embedded dialogue or narration [README.md:68-68(), README.md:186-186()].
* **Code Entities**: Configured in [backend/app/services/seedance_segments.py:1-5()] and orchestrated via [backend/app/services/ark.py:1-3()].

### TokenFree
The upstream New API gateway proxy (`https://www.tokenfree.com/v1`) that normalizes OpenAI-compatible chat, image, video, and audio requests across multiple underlying AI providers [README.md:88-88(), README.md:161-163()].
* **Code Entities**: Pricing and metadata resolution in [backend/app/services/tokenfree_pricing.py:1-15()].

### Ark
The Volcengine underlying platform and direct HTTP gateway client used when bypassing proxy layers for native Ark endpoints [backend/app/services/ark.py:1-3()].
* **Code Entities**: `ArkGateway` and timeout/error handlers defined in [backend/app/services/ark.py:85-141()].

### Logical Model
An abstract platform-level model identifier (e.g., `model_image`, `model_video`) mapped dynamically to physical upstream model deployments via routing configuration [backend/app/services/ark.py:22-27()].
* **Code Entities**: Resolved via `resolve_logical_model` in [backend/app/services/logical_model_router.py]().

### OSS / TOS
Cloud Object Storage services (Alibaba Cloud OSS or Volcengine TOS) used for persisting generated media assets, audio chunks, and composite video outputs.
* **Code Entities**: Storage client utility wrapper in [backend/app/services/storage.py:67-67()].

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        I["Seedream Image Gen"]
        J["Seedance Video Gen"]
        K["TokenFree Gateway"]
        L["Logical Model"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        M["backend/app/services/ark.py::_raise_seedream_http_error"]
        N["backend/app/services/seedance_segments.py"]
        O["backend/app/services/tokenfree_pricing.py"]
        P["backend/app/services/logical_model_router.py::resolve_logical_model"]
    end

    I --> M
    J --> N
    K --> O
    L --> P

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: [README.md:88-88](), [backend/app/services/ark.py:22-141](), [backend/app/services/seedance_segments.py:1-5](), [backend/app/services/tokenfree_pricing.py:1-15]() *

---

## 3. Billing, Tasks & Financial Domain Terms

### Fen
The foundational financial currency unit throughout the database and ledger, measured in hundredths of a Chinese Yuan (100 Fen = 1 Yuan) [docs/BILLING.md:7-7()].

### TaskRun
An in-process execution unit managed by the platform task platform. It encapsulates a specific job type (`task_type`), domain (`kepu`, `drama`, `studio`, `api`), target bindings, and lifecycle status without requiring external brokers like Celery [docs/BILLING.md:9-9(), backend/app/models_tasks.py:1-1()].
* **Code Entities**: Created and managed in `app.services.tasks.service` [backend/app/services/drama/jobs.py:187-207()].

### usage_events
Detailed billing consumption records tied to a `task_run_id`. Each event records the domain, capability (`llm`, `image`, `video`, `tts`), token counts or usage quotas, and settlement status [docs/BILLING.md:70-79()].

### Wallet Ledger
The immutable financial ledger (`wallet_ledger`) recording all balance adjustments, pre-authorization freezes, settlements, and refunds referencing specific task runs [docs/BILLING.md:89-89()].

### ePay
The third-party payment gateway integration (`pay.gitcc.com`) utilized for QR code scanning and asynchronous payment notifications (Webhooks) [docs/BILLING.md:8-8(), docs/BILLING.md:134-150()].

### NIO Phase (Kepu Phases)
The sequential execution stages of a Kepu short video project pipeline: Scripting (`script`), Asset Generation (`assets`), Video Generation (`videos`), and Composition (`compose`) [docs/BILLING.md:122-125()].

```mermaid
sequenceDiagram
    participant Client
    participant TaskRuntime as TaskPlatform (TaskRun)
    participant Billing as Billing Service
    participant Wallet as Wallet Ledger

    Client->>TaskRuntime: create_task()
    TaskRuntime->>Billing: freeze_for_task(task_run_id)
    Billing->>Wallet: balance -= estimate, frozen += estimate
    Note over TaskRuntime: Execute AI Capability (LLM / Video / Image)
    TaskRuntime->>Billing: record_line(billing_key, usage)
    TaskRuntime->>Billing: settle_task(task_run_id)
    Billing->>Wallet: Deduct actual fee, unfreeze remainder
```
*Sources: [docs/BILLING.md:54-67](), [backend/app/models_tasks.py](), [backend/app/services/drama/jobs.py:187-207()]*

---

## Summary Reference Table

| Term | Domain | Code Reference | Description |
| :--- | :--- | :--- | :--- |
| **Kepu** | Short Video | [README.md:45-52]() | Template-driven science/marketing video pipeline. |
| **Drama** | Comic Series | [backend/app/models_drama.py:1-24]() | Serialized multi-episode comic drama subsystem. |
| **Seedream** | AI Model | [backend/app/services/ark.py:106-141]() | Volcengine image generation model family. |
| **Seedance** | AI Model | [backend/app/services/seedance_segments.py:1-5]() | Volcengine video generation model with native audio. |
| **TokenFree** | Gateway | [backend/app/services/tokenfree_pricing.py:1-15]() | Upstream New API OpenAI-compatible gateway proxy. |
| **TaskRun** | Task Platform | [backend/app/models_tasks.py]() | In-process execution record for tracking job lifecycles. |
| **Fen** | Billing | [docs/BILLING.md:7-7()] | Base monetary unit representing 0.01 CNY. |
| **usage_events** | Billing | [docs/BILLING.md:70-79()] | Detailed token/quota consumption event rows. |

*Sources: [README.md:45-52](), [backend/app/models_drama.py:1-24](), [backend/app/services/ark.py:106-141](), [backend/app/services/seedance_segments.py:1-5](), [backend/app/services/tokenfree_pricing.py:1-15](), [docs/BILLING.md:7-79()]*