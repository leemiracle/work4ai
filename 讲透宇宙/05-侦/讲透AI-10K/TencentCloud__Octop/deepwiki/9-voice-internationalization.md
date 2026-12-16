<!-- source: DeepWiki mcp.deepwiki.com · repo TencentCloud/Octop · page 9 Voice & Internationalization · fetched 2026-11-19 -->

# Voice & Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [dashboard/src/api/modules/voice.ts](dashboard/src/api/modules/voice.ts)
- [dashboard/src/locales/en.json](dashboard/src/locales/en.json)
- [dashboard/src/locales/zh.json](dashboard/src/locales/zh.json)
- [dashboard/src/pages/Agent/Skills/components/parseSkillZip.test.ts](dashboard/src/pages/Agent/Skills/components/parseSkillZip.test.ts)
- [dashboard/src/pages/Agent/Skills/components/parseSkillZip.ts](dashboard/src/pages/Agent/Skills/components/parseSkillZip.ts)
- [dashboard/src/pages/Settings/Voice/index.tsx](dashboard/src/pages/Settings/Voice/index.tsx)
- [pyproject.toml](pyproject.toml)
- [src/octop/__init__.py](src/octop/__init__.py)
- [src/octop/api/routers/skills.py](src/octop/api/routers/skills.py)
- [src/octop/api/routers/voice.py](src/octop/api/routers/voice.py)
- [src/octop/cli/support/offline_ops.py](src/octop/cli/support/offline_ops.py)
- [src/octop/i18n/domains/stream.py](src/octop/i18n/domains/stream.py)
- [src/octop/i18n/domains/voice.py](src/octop/i18n/domains/voice.py)
- [src/octop/i18n/en.json](src/octop/i18n/en.json)
- [src/octop/i18n/zh.json](src/octop/i18n/zh.json)
- [src/octop/infra/agents/manager.py](src/octop/infra/agents/manager.py)
- [src/octop/infra/errors.py](src/octop/infra/errors.py)
- [src/octop/infra/skills/skill_package_store.py](src/octop/infra/skills/skill_package_store.py)
- [src/octop/infra/skills/skill_packages.py](src/octop/infra/skills/skill_packages.py)
- [src/octop/infra/voice/adapters.py](src/octop/infra/voice/adapters.py)
- [src/octop/infra/voice/manager.py](src/octop/infra/voice/manager.py)
- [tests/integration/test_skills_api.py](tests/integration/test_skills_api.py)
- [tests/integration/test_voice_probe_http.py](tests/integration/test_voice_probe_http.py)
- [tests/live/conftest.py](tests/live/conftest.py)
- [tests/unit/agents/test_agent_manager.py](tests/unit/agents/test_agent_manager.py)
- [tests/unit/agents/test_skill_package_store.py](tests/unit/agents/test_skill_package_store.py)
- [tests/unit/agents/test_skill_packages.py](tests/unit/agents/test_skill_packages.py)
- [tests/unit/i18n/test_stream.py](tests/unit/i18n/test_stream.py)
- [tests/unit/test_voice_manager.py](tests/unit/test_voice_manager.py)
- [tests/unit/test_voice_probe.py](tests/unit/test_voice_probe.py)
- [tests/unit/test_voice_stt_probe.py](tests/unit/test_voice_stt_probe.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope
This page documents Octop's voice interaction subsystem—managing Speech-to-Text (STT) and Text-to-Speech (TTS) providers, probing mechanisms, fallback strategies between browser-native speech APIs and server-side model endpoints, and the `VoiceSettingsPanel` UI—alongside the dual-layer internationalization (i18n) framework that handles JSON locale bundles, backend domain modules, and `Accept-Language` resolution.

---

## Voice Subsystem

The voice subsystem provides multimodal interaction via audio transcription and synthesis. It uses a hybrid resolution strategy: attempting browser-native `SpeechRecognition` or `MediaRecorder` capture first, and falling back to server-side provider adapters (`openai`, `tencent`, `mimo`, `edge-tts`) managed by `VoiceManager` [src/octop/infra/voice/manager.py]() and exposed through `VoiceRouter` [src/octop/api/routers/voice.py]().

### Data Flow: Voice Input (STT) & Probes

The `useVoiceInput` hook coordinates recording and fallback transcription [dashboard/src/hooks/useVoiceInput.ts](). When a user records audio, the client checks whether to use browser STT or upload an audio `Blob` to `/voice/stt` [dashboard/src/api/modules/voice.ts]().

```mermaid
graph TD
    subgraph "Client Space (Browser / React)"
        A["useVoiceInput"] --> B{"Browser Config / Support"}
        B -- "browser" --> C["transcribeWithBrowser()"]
        B -- "server" --> D["MediaRecorder Blob"]
        D --> E["voiceApi.transcribe()"]
    end

    subgraph "Server Space (FastAPI & Harness)"
        E --> F["VoiceRouter (src/octop/api/routers/voice.py)"]
        F --> G["VoiceManager (src/octop/infra/voice/manager.py)"]
        G --> H["VoiceProviderRepo"]
        G --> I["adapters.transcribe_openai() / tencent() / mimo()"]
        I --> G
    end

    G --> F
    F --> E
    E --> J["ChatInput Component"]
    C --> J
```
Sources: [dashboard/src/hooks/useVoiceInput.ts](), [dashboard/src/api/modules/voice.ts](), [src/octop/api/routers/voice.py](), [src/octop/infra/voice/manager.py](), [src/octop/infra/voice/adapters.py]().

### Voice Configuration & UI Panels

* **VoiceSettingsPanel**: Allows administrators and users to configure active STT/TTS providers, adjust presets (`tencent`, `openai`, `edge`), and test credentials via real probe calls [dashboard/src/pages/Settings/Voice/index.tsx]().
* **VoiceManager**: Implemented in `src/octop/infra/voice/manager.py`, it validates active configurations against `VoiceProviderRepo` and coordinates credential validation [src/octop/infra/voice/manager.py]().
* **Probes**: Unlike one-way mock checks, voice probes perform real identification or synthesis calls against provider APIs, mapping failures to localized error categories via `src/octop/i18n/domains/voice.py` [src/octop/i18n/domains/voice.py]().

---

## Internationalization (i18n) Framework

Octop implements a bilingual localization framework. The backend provides structured, localized error envelopes and slash command responses, while the frontend (`react-i18next`) manages component-level strings, appearance options, and setup wizard steps.

### Frontend i18n & Locale Bundles

Frontend strings reside in JSON bundles under `dashboard/src/locales/` (`en.json` [dashboard/src/locales/en.json](), `zh.json` [dashboard/src/locales/zh.json]()). Components consume these bundles via the `useTranslation()` hook.

### Backend Domain Modules & Error Envelopes

The Python backend structures localization across domain packages (`src/octop/i18n/domains/`) and maps internal exceptions through `OctopError` [src/octop/infra/errors.py]() and `ErrorCode` [src/octop/infra/errors.py:13-141]().

```mermaid
sequenceDiagram
    participant C as "Client Request"
    participant R as "FastAPI Router"
    participant S as "Service / Harness Layer"
    participant E as "OctopError (src/octop/infra/errors.py)"
    participant I18N as "i18n Resolver (src/octop/i18n/__init__.py)"

    C->>R: HTTP Request (with Accept-Language: zh-CN)
    R->>S: Invoke service logic
    S->>E: raise OctopError(ErrorCode.VOICE_BROWSER_ONLY)
    E->>I18N: error_message("apiErrors.VOICE_BROWSER_ONLY", locale="zh")
    I18N-->>E: Localized string ("语音输入仅在浏览器中可用。")
    E-->>R: FastAPI Exception Handler (to_envelope)
    R-->>C: HTTP 400 JSON { "error": { "code": "VOICE_BROWSER_ONLY", "message": "语音输入仅在浏览器中可用。" } }
```
Sources: [src/octop/infra/errors.py](), [src/octop/i18n/__init__.py](), [dashboard/src/locales/zh.json](), [dashboard/src/locales/en.json]().

### Stream Error Localization
Model stream failures and token limit anomalies are classified by `classify_stream_error_message` [src/octop/i18n/domains/stream.py]() and translated via `format_stream_error` to provide actionable guidance in chat streams [tests/unit/i18n/test_stream.py]().

Sources: [src/octop/i18n/domains/stream.py](), [tests/unit/i18n/test_stream.py]().

---

