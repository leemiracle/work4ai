<!-- source: DeepWiki mcp.deepwiki.com · repo tinyhumansai/openhuman · page 8 Local AI, Voice & Desktop Intelligence · fetched 2026-11-19 -->

# Local AI, Voice & Desktop Intelligence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/components/settings/panels/VoicePanel.tsx](app/src/components/settings/panels/VoicePanel.tsx)
- [app/src/components/settings/panels/VoicePanelKeyModal.tsx](app/src/components/settings/panels/VoicePanelKeyModal.tsx)
- [app/src/components/settings/panels/__tests__/VoicePanel.test.tsx](app/src/components/settings/panels/__tests__/VoicePanel.test.tsx)
- [app/src/services/api/__tests__/voiceSettingsApi.test.ts](app/src/services/api/__tests__/voiceSettingsApi.test.ts)
- [app/src/services/api/voiceSettingsApi.ts](app/src/services/api/voiceSettingsApi.ts)
- [app/src/utils/tauriCommands/voice.ts](app/src/utils/tauriCommands/voice.ts)
- [crates/openhuman-core/src/agent/tinyagents/README.md](crates/openhuman-core/src/agent/tinyagents/README.md)
- [crates/openhuman-core/src/inference/README.md](crates/openhuman-core/src/inference/README.md)
- [crates/openhuman-core/src/inference/mod.rs](crates/openhuman-core/src/inference/mod.rs)
- [crates/openhuman-core/src/inference/provider/mod.rs](crates/openhuman-core/src/inference/provider/mod.rs)
- [crates/openhuman-core/src/memory/guard/mod.rs](crates/openhuman-core/src/memory/guard/mod.rs)
- [crates/openhuman-core/src/security/README.md](crates/openhuman-core/src/security/README.md)
- [crates/openhuman-core/src/skills/catalog/README.md](crates/openhuman-core/src/skills/catalog/README.md)
- [crates/openhuman-core/src/web_chat/event_bus.rs](crates/openhuman-core/src/web_chat/event_bus.rs)
- [crates/openhuman-core/src/web_chat/mod.rs](crates/openhuman-core/src/web_chat/mod.rs)
- [crates/openhuman-core/src/web_chat/run_task.rs](crates/openhuman-core/src/web_chat/run_task.rs)
- [crates/openhuman-core/src/web_chat/types.rs](crates/openhuman-core/src/web_chat/types.rs)

</details>



This page provides a high-level overview of OpenHuman's on-device capabilities, focusing on local model runtimes, the voice pipeline for speech-to-text (STT) and text-to-speech (TTS), and desktop intelligence features like accessibility and screen understanding. These components are crucial for enabling privacy-first, offline-capable, and deeply integrated interactions with the user's local environment.

## Local Model Runtime & Model Management

OpenHuman integrates local AI models to perform inference directly on the user's device, reducing latency and ensuring data privacy. This involves managing local model runtimes like Ollama and Piper, detecting device capabilities, and providing a user interface for model selection and installation. The `inference` domain in `crates/openhuman-core/src/inference` is the canonical home for all LLM, STT, TTS, and embedding-related concerns [crates/openhuman-core/src/inference/README.md:1-3](). It handles the detection, spawning, and adoption of local services like `ollama serve` and Piper for TTS [crates/openhuman-core/src/inference/README.md:7-8]().

The system aims for "Zero Config" operation, automatically detecting hardware capabilities via `DeviceProfile` [crates/openhuman-core/src/inference/device.rs]() and applying optimized model presets. The `VoicePanel` in the frontend [app/src/components/settings/panels/VoicePanel.tsx]() provides the user interface for configuring these settings, including Piper installation status and voice presets [app/src/components/settings/panels/VoicePanel.tsx:83-87]().

For details, see [Local Model Runtime & Model Management](#8.1).

### Local Inference Architecture

The `inference` domain unifies various inference concerns, including local runtime management, provider routing, and voice inference.

**Local Inference Domain Overview**
```mermaid
graph TD
    subgraph "crates/openhuman-core/src/inference"
        A[("mod.rs")] --> B(local/)
        A --> C(provider/)
        A --> D(voice/)
        A --> E(http/)
        A --> F(embeddings/)
        A --> G(tokenjuice/)
    end

    B -- "Ollama / LM Studio / Piper runtime management" --> H(LocalAiStatus)
    C -- "Native chat models, cloud/local routing, auth" --> I(ChatModel)
    D -- "Transcription (STT) and TTS inference" --> J(VoiceStatus)
    E -- "OpenAI-compatible /v1/chat/completions endpoint" --> K(HTTP API)
    F -- "Embedding provider selection and RPC" --> L(LocalAiEmbeddingResult)
    G -- "tinyjuice token-compression module" --> M(TokenJuice)

    H -- "RPC: inference.local_ai_status" --> N(Frontend UI)
    J -- "RPC: inference.voice_status" --> N
    I -- "Used by tinyagents" --> O(Agent System)
```
Sources: [crates/openhuman-core/src/inference/mod.rs:1-17](), [crates/openhuman-core/src/inference/README.md:1-3]()

## Voice: STT, TTS, Dictation & Realtime Sessions

The voice pipeline enables natural language interaction with OpenHuman, encompassing Speech-to-Text (STT), Text-to-Speech (TTS), dictation, and real-time voice sessions. The `voice` domain in `crates/openhuman-core/src/voice` handles audio I/O and the voice RPC surface, while the inference implementations for STT and TTS are part of the `inference` domain [crates/openhuman-core/src/inference/mod.rs:8-10]().

The frontend `VoicePanel` [app/src/components/settings/panels/VoicePanel.tsx]() allows users to configure voice settings, including selecting STT and TTS providers, managing API keys for external services, and installing local TTS engines like Piper [app/src/components/settings/panels/VoicePanel.tsx:74-77](). It also displays the installation status of local voice components [app/src/components/settings/panels/VoicePanel.tsx:83]().

For details, see [Voice: STT, TTS, Dictation & Realtime Sessions](#8.2).

### Voice Pipeline Components

The voice system integrates various components for processing speech input and generating speech output.

**Voice Pipeline Overview**
```mermaid
graph TD
    subgraph "Frontend (React)"
        A[("VoicePanel.tsx")] --> B(openhumanVoiceSetProviders)
        A --> C(openhumanVoiceStatus)
        A --> D(installPiper)
        A --> E(VoicePanelKeyModal.tsx)
    end

    subgraph "Rust Core (openhuman-core)"
        B -- "RPC: openhuman.voice_set_providers" --> F(voice/ops.rs)
        C -- "RPC: openhuman.voice_status" --> F
        D -- "RPC: openhuman.voice_install_piper" --> G(inference/local/piper.rs)
        F -- "Configures" --> H(VoiceServerSettings)
        F -- "Reports" --> I(VoiceStatus)
        G -- "Manages" --> J(Piper Binary)
    end

    subgraph "External Services / Local Binaries"
        H -- "STT Engine (e.g., ElevenLabs, OpenAI)" --> K(Cloud STT API)
        H -- "TTS Provider (e.g., Piper, ElevenLabs)" --> L(TTS Engine)
        J -- "Local TTS" --> L
    end

    E -- "Manages API Keys" --> M(authStoreProviderCredentials)
    M -- "Shared with LLM providers" --> N(Credential Store)
```
Sources: [app/src/components/settings/panels/VoicePanel.tsx:21-28](), [app/src/components/settings/panels/VoicePanel.tsx:83-87](), [app/src/components/settings/panels/VoicePanelKeyModal.tsx:1-4](), [app/src/services/api/voiceSettingsApi.ts:1-10](), [app/src/utils/tauriCommands/voice.ts:70-72]()

## Desktop Accessibility & Screen Intelligence

OpenHuman extends its capabilities to interact with the desktop environment, providing accessibility features and screen intelligence. This involves helpers for interacting with the operating system's UI, managing permissions, and capturing application state. The `crates/openhuman-core/src/desktop` module contains these accessibility helpers, which can include functionalities like focusing elements, pasting text, and performing other UI actions.

The `SecurityPolicy` [crates/openhuman-core/src/security/policy/types.rs]() and `ApprovalGate` [crates/openhuman-core/src/security/approval/gate.rs]() are critical here, ensuring that any desktop interaction is governed by user-defined autonomy levels and explicit approvals, especially for actions that involve sensitive data or system control [crates/openhuman-core/src/security/README.md:1-3]().

For details, see [Desktop Accessibility & Screen Intelligence](#8.3).

### Desktop Interaction & Security

Desktop intelligence features are tightly coupled with the security subsystem to ensure user control and privacy.

**Desktop Intelligence & Security Integration**
```mermaid
graph TD
    subgraph "crates/openhuman-core"
        A[("desktop/mod.rs")] --> B(accessibility_helpers)
        A --> C(app_state_snapshots)
        A --> D(overlay_management)
        A --> E(screen_intelligence)
    end

    subgraph "Security Domain"
        F[("security/policy/mod.rs")] --> G(SecurityPolicy)
        H[("security/approval/mod.rs")] --> I(ApprovalGate)
        J[("security/credentials/mod.rs")] --> K(CredentialStore)
    end

    B -- "UI Automation" --> L(OS Accessibility APIs)
    C -- "Application Context" --> E
    E -- "Visual Data" --> M(Vision Models)
    G -- "Enforces Rules" --> B
    G -- "Enforces Rules" --> C
    I -- "User Consent" --> B
    I -- "User Consent" --> C
    K -- "Secure Storage" --> M
```
Sources: [crates/openhuman-core/src/security/README.md:1-3](), [crates/openhuman-core/src/memory/guard/mod.rs:24-33]()

---

