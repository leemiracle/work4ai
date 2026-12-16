<!-- source: DeepWiki mcp.deepwiki.com · repo THU-MAIC/OpenMAIC · page 8 Configuration Reference · fetched 2026-11-19 -->

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [components/settings/index.tsx](components/settings/index.tsx)
- [lib/server/provider-config.ts](lib/server/provider-config.ts)
- [lib/store/settings.ts](lib/store/settings.ts)
- [tests/server/provider-config.test.ts](tests/server/provider-config.test.ts)

</details>



This page provides a high-level overview of the configuration system in OpenMAIC, outlining how server-side credentials, capability slots, feature flags, and user preferences are managed and resolved. For in-depth technical specifications, refer to the child pages linked throughout this section.

## Configuration Architecture & Resolution Flow

OpenMAIC employs a multi-layered configuration strategy combining YAML configuration files, environment variables, server-side credential sealing, and a client-side Zustand store (`lib/store/settings.ts`) [lib/store/settings.ts:10-17](). Server-side configuration is managed via `server-providers.yml` and environment variables parsed by `lib/server/provider-config.ts` [lib/server/provider-config.ts:15-17](), ensuring that sensitive credentials never leave the server node. Client preferences and token plans are synchronized dynamically through API endpoints and persisted via KVStore.

Title: Configuration Layer Bridge
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NC1["UserPreferencesAndPlayback"]
        NC2["ServerModelCredentials"]
        NC3["CapabilitySlotRouting"]
    end

    subgraph "Code_Entity_Space"
        CE1["SettingsState (lib/store/settings.ts)"]
        CE2["ServerProviderEntry (lib/server/provider-config.ts)"]
        CE3["ModelCapabilitySlots (lib/config/model-slots.ts)"]
    end

    NC1 --> CE1
    NC2 --> CE2
    NC3 --> CE3
```
Sources: [lib/store/settings.ts:10-17](), [lib/server/provider-config.ts:15-17](), [.env.example:7-12]()

---

## LLM Provider Configuration

LLM providers are registered through strict provider-prefixed model mappings. The system resolves provider API keys, base URLs, and authorized model pins (`*_MODELS`) defined in environment variables or `server-providers.yml` [lib/server/provider-config.ts:38-53](). Server-managed credentials take precedence over client-supplied overrides, preventing unauthorized access.

For detailed documentation on the `PROVIDERS` registry, provider prefixes, `.env.local` versus `openmaic.yml` resolution, model allowlists, and reasoning parameter setup, see [LLM Provider Configuration](#8.1).

Sources: [lib/server/provider-config.ts:38-53](), [.env.example:31-46]()

---

## PDF Provider Settings

PDF processing and text extraction rely on pluggable backends such as `unpdf` for local lightweight parsing and `mineru` (or `mineru-cloud`) for advanced layout and structural analysis [lib/server/provider-config.ts:124-128](). These providers are configured through environment variables or server provider configurations.

To learn more about engine features, connectivity probing, and verification endpoints, see [PDF Provider Settings](#8.2).

Sources: [lib/server/provider-config.ts:124-128](), [tests/server/provider-config.test.ts:43-46]()

---

## Media Provider Configuration

Media generation capabilities—including image generation, text-to-speech (TTS), automatic speech recognition (ASR), and video synthesis—are governed by modular provider adapters. Administrators can configure API keys, base URLs, and model lists, or apply fleet-wide force-disable switches via capability sections (`tts`, `asr`, `image`, `video`, `webSearch`) [lib/server/provider-config.ts:175-206]().

For detailed instructions on image generation models, voice cloning targets, audio player pooling, and force-disable switches, see [Media Provider Configuration](#8.3).

Sources: [lib/server/provider-config.ts:175-206](), [.env.example:130-149]()

---

## User Profile & Preferences

User preferences, layout dimensions, playback speeds, narration voice picks, and speech input languages are managed via `SettingsState` in `lib/store/settings.ts` [lib/store/settings.ts:90-142](). These settings persist locally and synchronize across sessions using the `@openmaic/storage` KVStore under the `account` scope.

Title: User Preferences Mapping
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        NLP1["PlaybackSpeedTier"]
        NLP2["NarrationVoiceOverride"]
        NLP3["UIWorkspaceDimensions"]
    end

    subgraph "Code_Entity_Space"
        CEP1["PLAYBACK_SPEEDS (lib/store/settings.ts)"]
        CEP2["agentVoiceOverrides (lib/store/settings.ts)"]
        CEP3["chatAreaWidth (lib/store/settings.ts)"]
    end

    NLP1 --> CEP1
    NLP2 --> CEP2
    NLP3 --> CEP3
```
For deeper insights into migrations, default fallback strategies, and KV persistence, see [User Profile & Preferences](#8.4).

Sources: [lib/store/settings.ts:41-43](), [lib/store/settings.ts:90-142]()

---

## Feature Flags

Experimental features, debugging panels, and advanced generation runtimes are controlled through feature flags defined in `lib/config/feature-flags.ts`. These flags gate features such as the Pi chat runtime, agent workbench capabilities, and enhanced video export pipelines.

For a complete catalog of flags and instructions on enabling experimental modes, see [Feature Flags](#8.5).

Sources: [components/settings/index.tsx:58-62]()

---

## openmaic.yml Slots & Token Plans

OpenMAIC utilizes a capability slot model (`llm`, `agent`, `course.outline`, `image`, `video`, `tts`, `asr`, `webSearch`, `sandbox`) configured within `openmaic.yml`. This abstracts specific model instances into architectural capability slots alongside Token Plan presets.

For detailed coverage of preset identifiers, workspace model-config storage, and reset semantics, see [openmaic.yml Slots & Token Plans](#8.6).

Sources: [.env.example:7-18](), [lib/server/provider-config.ts:1-12]()

---

