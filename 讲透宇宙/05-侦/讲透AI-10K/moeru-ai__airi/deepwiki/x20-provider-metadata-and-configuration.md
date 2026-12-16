<!-- source: DeepWiki mcp.deepwiki.com · repo moeru-ai/airi · extra page Provider Metadata and Configuration · fetched 2026-11-19 -->

# Provider Metadata and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/stage-pocket/src/pages/devtools/background-removal.vue](apps/stage-pocket/src/pages/devtools/background-removal.vue)
- [apps/stage-tamagotchi/src/renderer/pages/devtools/updater.vue](apps/stage-tamagotchi/src/renderer/pages/devtools/updater.vue)
- [apps/stage-web/src/pages/devtools/background-removal.vue](apps/stage-web/src/pages/devtools/background-removal.vue)
- [packages/provider-inference/src/providers/local/browser-web-speech-api/index.ts](packages/provider-inference/src/providers/local/browser-web-speech-api/index.ts)
- [packages/stage-pages/README.md](packages/stage-pages/README.md)
- [packages/stage-pages/src/pages/devtools/beat-sync.vue](packages/stage-pages/src/pages/devtools/beat-sync.vue)
- [packages/stage-pages/src/pages/devtools/image.vue](packages/stage-pages/src/pages/devtools/image.vue)
- [packages/stage-pages/src/pages/devtools/markdown-stress.vue](packages/stage-pages/src/pages/devtools/markdown-stress.vue)
- [packages/stage-pages/src/pages/devtools/vibrant.vue](packages/stage-pages/src/pages/devtools/vibrant.vue)
- [packages/stage-pages/src/pages/settings/providers/chat/ollama.vue](packages/stage-pages/src/pages/settings/providers/chat/ollama.vue)
- [packages/stage-pages/src/pages/settings/scene/index.vue](packages/stage-pages/src/pages/settings/scene/index.vue)
- [packages/stage-pages/src/pages/v2/index.vue](packages/stage-pages/src/pages/v2/index.vue)
- [packages/stage-pages/src/pages/v2/settings/providers.browser.test.ts](packages/stage-pages/src/pages/v2/settings/providers.browser.test.ts)
- [packages/stage-pages/src/pages/v2/settings/providers.vue](packages/stage-pages/src/pages/v2/settings/providers.vue)
- [packages/stage-pages/src/pages/v2/settings/providers/edit/[providerId]/index.vue](packages/stage-pages/src/pages/v2/settings/providers/edit/[providerId]/index.vue)
- [packages/stage-ui-live2d/src/components/index.ts](packages/stage-ui-live2d/src/components/index.ts)
- [packages/stage-ui-live2d/src/components/scenes/index.ts](packages/stage-ui-live2d/src/components/scenes/index.ts)
- [packages/stage-ui-live2d/src/components/scenes/live2d/index.ts](packages/stage-ui-live2d/src/components/scenes/live2d/index.ts)
- [packages/stage-ui/src/components/form/checkbox/checkbox.story.vue](packages/stage-ui/src/components/form/checkbox/checkbox.story.vue)
- [packages/stage-ui/src/components/form/field/field-checkbox.story.vue](packages/stage-ui/src/components/form/field/field-checkbox.story.vue)
- [packages/stage-ui/src/components/form/field/field-key-values.story.vue](packages/stage-ui/src/components/form/field/field-key-values.story.vue)
- [packages/stage-ui/src/components/form/field/field-range.story.vue](packages/stage-ui/src/components/form/field/field-range.story.vue)
- [packages/stage-ui/src/components/form/input/input-key-value.story.vue](packages/stage-ui/src/components/form/input/input-key-value.story.vue)
- [packages/stage-ui/src/components/form/input/input.story.vue](packages/stage-ui/src/components/form/input/input.story.vue)
- [packages/stage-ui/src/components/form/range/color-hue-range.story.vue](packages/stage-ui/src/components/form/range/color-hue-range.story.vue)
- [packages/stage-ui/src/components/form/range/range.story.vue](packages/stage-ui/src/components/form/range/range.story.vue)
- [packages/stage-ui/src/components/form/range/round-range.story.vue](packages/stage-ui/src/components/form/range/round-range.story.vue)
- [packages/stage-ui/src/components/layouts/callout.story.vue](packages/stage-ui/src/components/layouts/callout.story.vue)
- [packages/stage-ui/src/components/layouts/index.ts](packages/stage-ui/src/components/layouts/index.ts)
- [packages/stage-ui/src/components/layouts/section.story.vue](packages/stage-ui/src/components/layouts/section.story.vue)
- [packages/stage-ui/src/components/layouts/section.vue](packages/stage-ui/src/components/layouts/section.vue)
- [packages/stage-ui/src/components/scenarios/settings/settings-needs-attention.story.vue](packages/stage-ui/src/components/scenarios/settings/settings-needs-attention.story.vue)
- [packages/stage-ui/src/components/scenarios/settings/settings-needs-attention.vue](packages/stage-ui/src/components/scenarios/settings/settings-needs-attention.vue)
- [packages/stage-ui/src/composables/use-provider-validation.ts](packages/stage-ui/src/composables/use-provider-validation.ts)
- [packages/stage-ui/src/composables/use-settings-needs-attention.test.ts](packages/stage-ui/src/composables/use-settings-needs-attention.test.ts)
- [packages/stage-ui/src/composables/use-settings-needs-attention.ts](packages/stage-ui/src/composables/use-settings-needs-attention.ts)
- [packages/stage-ui/src/libs/providers/providers/aliyun-nls/index.ts](packages/stage-ui/src/libs/providers/providers/aliyun-nls/index.ts)
- [packages/stage-ui/src/libs/providers/providers/kokoro-local/index.test.ts](packages/stage-ui/src/libs/providers/providers/kokoro-local/index.test.ts)
- [packages/stage-ui/src/libs/providers/providers/kokoro-local/index.ts](packages/stage-ui/src/libs/providers/providers/kokoro-local/index.ts)
- [packages/stage-ui/src/libs/providers/providers/local-audio/index.ts](packages/stage-ui/src/libs/providers/providers/local-audio/index.ts)
- [packages/stage-ui/src/libs/providers/providers/official/shared.ts](packages/stage-ui/src/libs/providers/providers/official/shared.ts)
- [packages/stage-ui/src/libs/providers/providers/provider-definitions.test.ts](packages/stage-ui/src/libs/providers/providers/provider-definitions.test.ts)
- [packages/stage-ui/src/libs/providers/types.ts](packages/stage-ui/src/libs/providers/types.ts)
- [packages/stage-ui/src/libs/providers/validators/run.ts](packages/stage-ui/src/libs/providers/validators/run.ts)

</details>



This document covers the provider metadata structure, credential management, and validation system that enables AIRI to support over 40 AI service providers across chat (LLM), speech synthesis (TTS), and transcription (STT) categories. The metadata system defines provider capabilities, manages credentials, handles validation, attribute filtering, and provides runtime information essential for model and voice selection.

---

## 1. Provider Metadata Architecture & Registry

The provider system is built around a centralized metadata registry, attribute resolution, and a validation system powered by `useProviderValidation` (`packages/stage-ui/src/composables/use-provider-validation.ts`) [packages/stage-ui/src/composables/use-provider-validation.ts:30-47](). It connects high-level user configuration with low-level provider SDK implementations (such as `xsAI` or local execution runtimes) [packages/stage-ui/src/libs/providers/types.ts:6-13]().

### Natural Language to Code Entity Mapping (Metadata & UI)

The conceptual flow from user-facing provider filters and UI forms maps directly to precise code modules implementing metadata and validation logic.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        N1["ProviderCatalogueFilters"] --> N2["CredentialValidationPipeline"]
        N2 --> N3["DynamicUIFormGeneration"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        C1["resolveProviderAttributes"] --> C2["useProviderValidation"]
        C2 --> C3["createProviderConfig"]
        C4["selectProviderMetadata"] --> C3
    end

    N1 -.-> C1
    N2 -.-> C2
    N3 -.-> C3
```
*Figure 1: Mapping of provider metadata concerns from natural language domain concepts to code entities controlling attributes, validation, and UI.*

Sources: [packages/stage-ui/src/composables/use-provider-validation.ts:30-47](), [packages/stage-pages/src/pages/v2/settings/providers/edit/[providerId]/index.vue:56-80]()

---

## 2. ProviderDefinition and Instance

A `ProviderDefinition` specifies static metadata and factory methods for service providers [packages/stage-ui/src/libs/providers/types.ts:10-13](). This definition underlies provider registration, configuration schema generation, validation procedures, and runtime instance creation.

### Class Hierarchy of Provider Entities

```mermaid
classDiagram
    class ProviderDefinition {
        +string id
        +string name
        +string[] tasks
        +createProviderConfig(ctx) ZodSchema
        +createProvider(config) ProviderInstance
        +ProviderExtraMethods extraMethods
        +ProviderValidators validators
        +isAvailableBy() Promise~boolean~
    }
    
    ProviderDefinition <|-- ProviderInstance
    
    class ProviderExtraMethods {
        +listModels(config, provider)
        +listVoices(config, provider, model)
        +voiceCatalogConfig(config) Record~string, unknown~
    }
    
    ProviderDefinition --> ProviderExtraMethods
```
*Figure 2: ProviderDefinition owning metadata, factory methods, validations, and extra capabilities.*

### Important Fields in `ProviderDefinition`

| Field | Type | Purpose |
|-------|------|---------|
| `id` | `string` | Unique stable ID such as `'openai'`, `'elevenlabs'`. Identifies a provider in the registry and config stores [packages/stage-ui/src/libs/providers/types.ts:10-13](). |
| `tasks` | `string[]` | Provider capability categories, e.g., `'chat'`, `'text-to-speech'`, `'speech-to-text'` [packages/stage-ui/src/libs/providers/types.ts:10-13](). |
| `createProviderConfig` | `Function` | Factory producing a Zod validation schema for provider configuration, enriched with UI metadata [packages/stage-pages/src/pages/v2/settings/providers/edit/[providerId]/index.vue:69-74](). |
| `createProvider` | `Function` | Factory method that creates a runtime provider instance wrapping protocol SDKs [packages/stage-ui/src/libs/providers/types.ts:10-13](). |
| `validators` | `Object` | Functions implementing validation steps, connectivity checks, and config correctness verification [packages/stage-ui/src/libs/providers/providers/kokoro-local/index.ts:124-146](). |
| `isAvailableBy` | `Function` | Optional environment availability check, e.g., browser compatibility or platform resource checks [packages/stage-ui/src/libs/providers/providers/provider-definitions.test.ts:40-42](). |

Sources: [packages/stage-ui/src/libs/providers/types.ts:6-13](), [packages/stage-ui/src/libs/providers/providers/kokoro-local/index.ts:124-146](), [packages/stage-ui/src/libs/providers/providers/provider-definitions.test.ts:40-42]()

---

## 3. Provider Attributes and Filtering

The system resolves provider attributes to support UI filtering and categorization such as pricing tiers (`pricing`), deployment type (`deployment`), and recommendation status (`beginnerRecommended`) [packages/stage-ui/src/libs/providers/types.ts:10-13]().

### Natural Language to Code Entity Mapping (Attributes & Filtering)

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        NL1["PricingCategoryFilter"] --> NL2["DeploymentTypeFilter"]
        NL2 --> NL3["BeginnerRecommendedBadge"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        CE1["ProviderPricingAndDeployment"] --> CE2["providerAttributesByIdLookup"]
        CE2 --> CE3["resolveProviderAttributes"]
    end

    NL1 -.-> CE1
    NL2 -.-> CE2
    NL3 -.-> CE3
```
*Figure 3: Bridging natural language filter dimensions to attribute lookup structures and resolution functions.*

### Attribute Resolution Workflow

Provider attributes are fetched via lookup tables and merged dynamically when listing providers for UI presentation or filtering [packages/stage-pages/src/pages/v2/settings/providers.vue:23-34]().

```mermaid
graph TD
    subgraph UI ["ProviderCatalogueFilterUI"]
        UIFilter["FilterByPricingOrDeployment"]
    end
    subgraph Code ["AttributeResolutionEntities"]
        AttrResolver["resolveProviderAttributes"]
        AttrTable["providerAttributesByIdTable"]
        CompactFunc["compactProviderAttributes"]
    end

    UIFilter --> AttrResolver
    AttrResolver --> AttrTable
    AttrTable --> CompactFunc
    CompactFunc --> AttrResolver
```
*Figure 4: Flow for constructing and applying provider attribute filters.*

Sources: [packages/stage-ui/src/libs/providers/types.ts:6-13](), [packages/stage-pages/src/pages/v2/settings/providers.vue:23-34]()

---

## 4. Provider Configuration and Dynamic UI Form Generation

Each provider declares its configuration schema using the `Zod` library alongside custom metadata. This allows the settings UI to dynamically render fields, labels, descriptions, and apply validation rules [packages/stage-pages/src/pages/v2/settings/providers/edit/[providerId]/index.vue:139-160]().

### UI Form Generation Pipeline

The settings page loads and processes the provider config schema for UI rendering via `computedAsync` [packages/stage-pages/src/pages/v2/settings/providers/edit/[providerId]/index.vue:56-80]():

- **Schema Loading**: Calls `createProviderConfig()` on the `ProviderDefinition` instance [packages/stage-pages/src/pages/v2/settings/providers/edit/[providerId]/index.vue:69-74](). This returns a Zod schema reflecting configurable options (credential fields, base URLs, thinking modes, etc.).
- **Field Mapping**: Extracts schema shape from Zod and enriches fields with metadata (`labelLocalized`, `descriptionLocalized`, `placeholderLocalized`) [packages/stage-pages/src/pages/v2/settings/providers/edit/[providerId]/index.vue:139-160]().
- **Draft State**: Uses `useCloned` to isolate editing from store state to avoid uncommitted changes leaking [packages/stage-pages/src/pages/v2/settings/providers/edit/[providerId]/index.vue:42-44]().
- **Validation**: Errors loading or schema mismatches are caught to show user-friendly feedback [packages/stage-pages/src/pages/v2/settings/providers/edit/[providerId]/index.vue:75-80]().

```mermaid
sequenceDiagram
    participant EditPage as ProviderEditForm
    participant SchemaLoader as createProviderConfig
    participant ZodSchema as ZodSchemaInstance
    participant UIForm as DynamicFormRenderer

    EditPage->>SchemaLoader: Request provider config schema
    SchemaLoader->>ZodSchema: Generate schema + metadata
    ZodSchema-->>EditPage: Return Zod schema
    EditPage->>UIForm: Generate form fields from schema shape & metadata
    UIForm-->>EditPage: Render dynamic UI inputs
```
*Figure 5: Dynamic provider configuration UI flow via Zod schema.*

Sources: [packages/stage-pages/src/pages/v2/settings/providers/edit/[providerId]/index.vue:42-160]()

---

## 5. Validation and Credential Management

Provider configuration validation confirms correctness and connectivity before marking a provider as usable (`configured`) [packages/stage-ui/src/composables/use-provider-validation.ts:130-138](). AIRI uses a staged validation lifecycle driven by the `useProviderValidation()` composable [packages/stage-ui/src/composables/use-provider-validation.ts:30-31]().

### Validation Process

```mermaid
sequenceDiagram
    participant UI as ProviderSettingPage
    participant Validation as useProviderValidation
    participant ProviderStore as useProviderStore
    participant ConfigStore as useProviderConfigStore

    UI->>Validation: User triggers validateConfiguration()
    Validation->>Validation: cloneDeep config to remove Vue reactivity
    Validation->>ProviderStore: validateProviderConfig(providerId, config)
    ProviderStore->>ProviderStore: Run validators (e.g., ping check)
    ProviderStore-->>Validation: Return validationResult (valid, reason)
    Validation->>ConfigStore: setProviderStatus(providerId, status)
    ConfigStore-->>UI: Reactive status update -> UI feedback
```
*Figure 6: Provider validation lifecycle integrating cloning, store updates, and UI status.*

### Key Validation Features

- **Deep Cloning Inputs**: `configToValidate()` uses `cloneDeep` (from `es-toolkit`) to strip reactive Vue proxies from arguments, ensuring compatibility with IPC and serialization [packages/stage-ui/src/composables/use-provider-validation.ts:108-116]().
- **Manual and Automatic Checks**: Settings pages skip costly checks (such as chat ping tests) during automatic validation cycles to avoid unexpected API billing. Users can manually trigger full connection tests via `runManualTest()` [packages/stage-ui/src/composables/use-provider-validation.ts:154-198]().
- **Validation States**: Providers transition through validation states including unconfigured, validating, `configured`, `invalid`, and bypassed [packages/stage-ui/src/composables/use-provider-validation.ts:81-84]().

Sources: [packages/stage-ui/src/composables/use-provider-validation.ts:30-198]()

---

## 6. Credential Management and Provider State Stores

Credentials and provider configuration are stored centrally in `useProviderConfigStore` [packages/stage-ui/src/composables/use-provider-validation.ts:34](). It manages local config persistence, synchronization with remote replicas, and lifecycle state. 

The `useProviderStore` holds executable instances of providers that interface with AI APIs via SDKs, caching model lists and managing validation states [packages/stage-ui/src/composables/use-provider-validation.ts:33]().

### Stores Overview

| Store | Role |
|-------|------|
| `useProviderConfigStore` | Holds persistent provider configs (`InferenceServiceProvider`), including credentials, status, and sync state across sessions [packages/stage-ui/src/composables/use-provider-validation.ts:34](). Manages synchronization with backend services via RPC and local storage. |
| `useProviderStore` | Manages runtime provider instances wrapping SDKs/functions, tracks model lists, and exposes validator evaluation methods [packages/stage-ui/src/composables/use-provider-validation.ts:33](). |

### Credentials and Configuration Flow

```mermaid
flowchart LR
    UserInput["User edits provider credentials"]
    ConfigStore["useProviderConfigStore: Persist config & credentials"]
    ProviderStore["useProviderStore: Initialize provider instance"]
    Validator["ValidationPipeline: validate config & connectivity"]

    UserInput --> ConfigStore
    ConfigStore --> ProviderStore
    ProviderStore --> Validator
    Validator --> ConfigStore
```
*Figure 7: Data flow for credential updates, persistence, and validation state changes.*

Sources: [packages/stage-ui/src/composables/use-provider-validation.ts:33-40]()

---

## 7. Specialized Provider Behaviors and Examples

### Local Inference and Speech Catalogs (`kokoro-local`)

Local providers such as `kokoro-local` demonstrate advanced metadata handling and dynamic resource loading:
- **WebGPU Capability Checks**: They detect WebGPU support and device quantization parameters dynamically via `getWebGpuState()` [packages/stage-ui/src/libs/providers/providers/kokoro-local/index.ts:31-37]().
- **Extra Methods**: Implement `loadModel`, `listModels`, and `listVoices` directly on the provider definition, allowing runtime model downloads with progress hooks [packages/stage-ui/src/libs/providers/providers/kokoro-local/index.ts:147-179]().

### Official Server-Scoping (`official-provider`)
Official providers attach authentication tokens (`getAuthToken()`) and target the AIRI backend server endpoints (`/api/v1/openai/` or `/api/v1/`) via request interceptors like `withCredentials()` [packages/stage-ui/src/libs/providers/providers/official/shared.ts:11-34]().

Sources: [packages/stage-ui/src/libs/providers/providers/kokoro-local/index.ts:31-179](), [packages/stage-ui/src/libs/providers/providers/official/shared.ts:11-34]()

---

## References to Key Code Files

- Validation Composable: [packages/stage-ui/src/composables/use-provider-validation.ts:30-198]()
- Provider Edit Page: [packages/stage-pages/src/pages/v2/settings/providers/edit/[providerId]/index.vue:42-160]()
- Provider Types: [packages/stage-ui/src/libs/providers/types.ts:6-13]()
- Kokoro Local Provider Definition: [packages/stage-ui/src/libs/providers/providers/kokoro-local/index.ts:75-194]()
- Official Provider Shared Helpers: [packages/stage-ui/src/libs/providers/providers/official/shared.ts:11-52]()

---

