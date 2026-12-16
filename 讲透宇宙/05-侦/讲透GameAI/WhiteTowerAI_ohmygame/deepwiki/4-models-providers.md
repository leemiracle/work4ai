<!-- source: DeepWiki mcp.deepwiki.com · repo WhiteTowerAI/ohmygame · page 4 Models & Providers · fetched 2026-11-12 -->

# Models & Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/assets/pi-model-catalog-refresh.png
- docs/custom-models.md
- src/daemon/model-auth.ts
- src/daemon/model-catalog-refresh.ts
- src/renderer/model-selector.css
- src/renderer/model-selector.tsx
- src/renderer/models-settings.tsx
- src/renderer/provider-models.tsx
- src/renderer/responses-transport-settings.tsx
- test/canvas-text-composer.test.tsx
- test/i18n-ui.test.tsx
- test/model-auth.test.ts
- test/model-selector.test.tsx
- test/provider-detail-ui.test.tsx
- test/responses-transport-settings-ui.test.tsx

</details>



This page provides a high-level overview of the model catalog, provider integration, authentication flows, and generation configuration subsystem in OhMyGame. The models and providers architecture bridges external AI services (language, image, video, 3D, and audio) with the internal agent runtime, canvases, and composers.

Sources: `[src/renderer/models-settings.tsx:1-87](), [docs/custom-models.md:1-25]()`

---

## Model Catalog & Provider Architecture

The model subsystem aggregates built-in model providers managed by the underlying Pi coding agent runtime alongside user-configured custom endpoints. Providers expose specific capabilities such as language generation, image synthesis, video pipelines, 3D asset generation, and text-to-speech audio.

The settings UI is managed by `ModelsSettings` [src/renderer/models-settings.tsx:82-86]() and `ProviderList` [src/renderer/models-settings.tsx:88-137](), which coordinate capability filters, provider toggles, and catalog refreshes. Model lists and visibility states are synchronized via `ProviderModels` [src/renderer/provider-models.tsx:17-40](), allowing granular control over which models appear in active selectors.

### Diagram: Model Catalog and Selection Pipeline

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserChoice["User Model Selection"] --> PickerUI["Model Selector Component"]
    end
    subgraph "Code Entity Space"
        PickerUI --> ModelSelector["ModelSelector (src/renderer/model-selector.tsx)"]
        ModelSelector --> ListModels["listModels (src/renderer/api.ts)"]
        ListModels --> Catalog["ModelCatalogRefresh (src/daemon/model-catalog-refresh.ts)"]
        Catalog --> PiAgent["ModelRuntime (@earendil-works/pi-coding-agent)"]
    end
```
Sources: `[src/renderer/model-selector.tsx:29-56](), [src/renderer/api.ts:1-37]()`

---

## Authentication & Credential Management

Authentication for model providers is coordinated on the daemon side by `ModelAuthManager` [src/daemon/model-auth.ts:37-73](). It wraps provider authentication capabilities from the runtime, managing OAuth login sessions, interactive prompt sequences, and API key validations.

The manager exposes asynchronous operations to start authentication flows (`start`) [src/daemon/model-auth.ts:75-112](), handle interactive user prompts (`respond`) [src/daemon/model-auth.ts:125-134](), and clear stored credentials (`logout`) [src/daemon/model-auth.ts:144-149]().

### Diagram: Provider Authentication Lifecycle

```mermaid
graph TD
    subgraph "Natural Language Space"
        TriggerAuth["Click Sign-In or API Key"] --> AuthDialog["Authentication Dialog UI"]
    end
    subgraph "Code Entity Space"
        AuthDialog --> AuthManager["ModelAuthManager (src/daemon/model-auth.ts)"]
        AuthManager --> RuntimeLogin["ModelRuntime.login (pi-coding-agent)"]
        AuthManager --> AuthOp["AuthOperation (src/daemon/model-auth.ts)"]
    end
```
Sources: `[src/daemon/model-auth.ts:37-112](), [test/model-auth.test.ts:5-20]()`

---

## Model Selection & Reasoning Controls

Model selection across chat composers, canvases, and playtest tools is unified through the `ModelSelector` component [src/renderer/model-selector.tsx:29-56](). It renders grouping by provider, model search filters, and provider-specific logo marks [src/renderer/model-selector.css:5-23]().

For models supporting reasoning or thinking depth (such as Gemini 4 or reasoning-enabled language models), `ModelSelector` provides sub-menus to clamp and select effective reasoning levels (`AGENT_REASONING_LEVELS`) [src/renderer/model-selector.tsx:46-52](). Transport mechanisms can also be configured per provider using `ProviderResponsesTransport` [src/renderer/responses-transport-settings.tsx:7-76](), supporting `auto`, `sse`, and `websocket` modes.

Sources: `[src/renderer/model-selector.tsx:29-81](), [src/renderer/responses-transport-settings.tsx:7-76]()`

---

## Child Pages

For more detailed technical documentation on specific sub-topics, refer to the following child pages:

- **[Model Settings & Custom Providers](#4.1)** — Models settings UI, model selector, custom provider dialogs, provider model discovery, cloud/free models, and responses transport.
- **[Image, Audio & 3D Generation Providers](#4.2)** — Provider image pipelines, OpenAI image models, Meshy/Tripo/Hyper3D 3D providers, audio providers, and generation config.

Sources: `[src/renderer/models-settings.tsx:41-47]()`

---

