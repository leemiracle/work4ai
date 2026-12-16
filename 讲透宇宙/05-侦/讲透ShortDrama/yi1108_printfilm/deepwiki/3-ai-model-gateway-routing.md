<!-- source: DeepWiki mcp.deepwiki.com · repo yi1108/printfilm · page 3 AI Model Gateway & Routing · fetched 2026-11-12 -->

# AI Model Gateway & Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- admin/src/components/settings/RoutingSettingsPanel.tsx
- backend/app/services/ark.py
- backend/app/services/logical_model_router.py
- backend/app/services/model_settings.py
- backend/app/services/seedream_text_soften.py
- backend/tests/test_seedream_text_soften.py
- frontend/src/api.ts
- frontend/src/pages/drama/EpisodeEditHeaderControls.tsx
- frontend/src/pages/drama/EpisodeEditPage.tsx

</details>



## Purpose and Scope

The AI Model Gateway & Routing subsystem acts as the unified bridge between PRINTFILM's internal task runner and external upstream AI providers (such as Volcengine Ark, TokenFree New API, and Kie). It handles logical model resolution, provider-agnostic request dispatching, authentication/encryption of sensitive API keys, input prompt safety softening, and fallback mechanisms. 

Because this is a **PARENT page**, this document provides a high-level architectural overview of how model routing and provider clients interact. For deep implementation details, error-handling logic, and configuration specifics, refer to the child pages:
- [ArkGateway & Upstream Clients](#3.1)
- [Logical Model Routing & Catalogs](#3.2)
- [Prompting, Style Lock & Content Safety](#3.3)
- [Text-to-Speech & Voices](#3.4)

Sources: [backend/app/services/ark.py:1-104](), [backend/app/services/logical_model_router.py:1-42]()

---

## 3.1 ArkGateway & Upstream Clients

The platform communicates with Volcengine Ark and compatible OpenAI-format gateways via HTTP clients wrapped inside `backend/app/services/ark.py` and dedicated sub-clients. These clients manage task creation, asynchronous polling, and streaming responses for image generation (Seedream), video generation (Seedance), chat completions, and audio.

To prevent dangling connections or stalled workers, upstream requests utilize tailored read timeouts defined via `_upstream_timeout()` and error translation via `reraise_upstream_timeout()` [backend/app/services/ark.py:85-104](). For details on specific gateway methods, TokenFree image/video/audio clients, task polling loops, and error payloads, see [ArkGateway & Upstream Clients](#3.1).

Sources: [backend/app/services/ark.py:76-104]()

---

## 3.2 Logical Model Routing & Catalogs

Model selection in PRINTFILM is decoupled from concrete upstream provider endpoints via logical models. Users and templates specify a capability and logical model ID (e.g., `video`, `image`), which the `logical_model_router` resolves into concrete upstream routes (`ResolvedModelRoute`) based on active channels and failover priority [backend/app/services/logical_model_router.py:45-115]().

```
+-------------------------------------------------------------+
|               Natural Language / UI Request                 |
|       (e.g. requested_model_id = "seedream-5-0-pro")        |
+------------------------------+------------------------------+
                               |
                               v
+-------------------------------------------------------------+
|         resolve_logical_model_id() [backend/app/.../router.py]|
+------------------------------+------------------------------+
                               |
                               v
+-------------------------------------------------------------+
|        resolve_logical_model_candidates()                   |
|  - Queries get_routing_snapshot() [backend/app/.../model_settings.py]
|  - Evaluates capability & binding priority                  |
+------------------------------+------------------------------+
                               |
                               v
+-------------------------------------------------------------+
|                ResolvedModelRoute Output                    |
|       (channel_id, upstream_model, api_key, protocol)       |
+-------------------------------------------------------------+
```

Admin-configured settings, including provider API keys, are securely encrypted at rest using Fernet encryption (`_fernet()`, `_encrypt_secret()`, `_decrypt_secret()`) within `backend/app/services/model_settings.py` [backend/app/services/model_settings.py:60-85](). For full details on model catalogs, presets, resolutions, and aspect ratio handling, see [Logical Model Routing & Catalogs](#3.2).

Sources: [backend/app/services/logical_model_router.py:45-159](), [backend/app/services/model_settings.py:60-85]()

---

## 3.3 Prompting, Style Lock & Content Safety

Upstream image and video generation providers enforce strict content safety filters (e.g., `InputTextSensitive`). To mitigate false positives without stripping the creative intent or structural format (such as multi-view character setting boards), the platform processes prompts through `backend/app/services/seedream_text_soften.py`.

```
+-------------------------------------------------------------+
|                     Raw User Prompt                         |
|    ("盛唐顶流，白衣佩剑，腰悬酒葫芦，身份：诗仙")           |
+------------------------------+------------------------------+
                               |
                               v
+-------------------------------------------------------------+
|         soften_seedream_input_text()                        |
|       [backend/app/services/seedream_text_soften.py]        |
|  - split_seedream_structure_prompt() preserves prefix       |
|  - _replace_sensitive_terms() substitutes restricted words  |
+------------------------------+------------------------------+
                               |
        +----------------------+----------------------+
        | (Success)                                   | (HTTP 403 / Sensitive Error)
        v                                             v
+-------------------------------+             +-------------------------------+
|     Dispatch to ArkGateway    |             | compact_seedream_prompt_for_retry() |
+-------------------------------+             +-------------------------------+
```

The softening pipeline preserves structural prefixes via `split_seedream_structure_prompt()` and replaces sensitive terms via `_replace_sensitive_terms()` [backend/app/services/seedream_text_soften.py:81-108](). If a generation request fails due to content filters (`_raise_seedream_http_error()`), the task runner falls back to `compact_seedream_prompt_for_retry()` or `style_only_seedream_prompt_for_retry()` [backend/app/services/ark.py:106-141](), [backend/app/services/seedream_text_soften.py:117-149](). For details on style locking, visual prompt assembly, and safety fallbacks, see [Prompting, Style Lock & Content Safety](#3.3).

Sources: [backend/app/services/ark.py:106-141](), [backend/app/services/seedream_text_soften.py:80-149]()

---

## 3.4 Text-to-Speech & Voices

Voice synthesis tasks are handled via Volcengine openspeech TTS integration alongside `edge-tts` fallback routines defined in `backend/app/services/voices.py`. Voice presets map logical voice aliases (such as `narrator_calm` or `warm_storyteller`) to concrete speaker IDs (`edge_tts_voice_for_speaker`) [backend/app/services/voices.py](). For information regarding the voice catalog, reference audio synthesis, and voice prompt bindings, see [Text-to-Speech & Voices](#3.4).

Sources: [backend/app/services/voices.py]()

---

