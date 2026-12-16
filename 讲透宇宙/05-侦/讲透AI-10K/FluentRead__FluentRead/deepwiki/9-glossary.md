<!-- source: DeepWiki mcp.deepwiki.com · repo FluentRead/FluentRead · page 9 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/.vitepress/config.ts](docs/.vitepress/config.ts)
- [docs/en/guide/image-translation.md](docs/en/guide/image-translation.md)
- [docs/guide/getting-started.md](docs/guide/getting-started.md)
- [docs/guide/image-translation.md](docs/guide/image-translation.md)
- [docs/guide/index.md](docs/guide/index.md)
- [docs/index.md](docs/index.md)
- [docs/testing.md](docs/testing.md)
- [misc/README_ZH.md](misc/README_ZH.md)
- [scripts/run-kofi-tooltip-test.cjs](scripts/run-kofi-tooltip-test.cjs)
- [src/core/config/model.ts](src/core/config/model.ts)
- [src/core/config/scheduling.ts](src/core/config/scheduling.ts)
- [src/core/translation/dom.ts](src/core/translation/dom.ts)
- [src/core/translation/engine.ts](src/core/translation/engine.ts)
- [src/core/translation/layout.ts](src/core/translation/layout.ts)
- [src/core/translation/serialization.ts](src/core/translation/serialization.ts)
- [src/core/translation/text.ts](src/core/translation/text.ts)
- [src/features/image-translation/content/controls.ts](src/features/image-translation/content/controls.ts)
- [tests/configDomainBoundaries.test.ts](tests/configDomainBoundaries.test.ts)
- [tests/imageTranslationFlow.test.ts](tests/imageTranslationFlow.test.ts)
- [tests/translateQueue.test.ts](tests/translateQueue.test.ts)
- [tests/translationCore.test.ts](tests/translationCore.test.ts)

</details>



This wiki page defines technical terms, domain concepts, abbreviations, and codebase-specific jargon used across the FluentRead codebase to assist onboarding engineers and maintainers.

## Core Concepts

### Translation Candidate
A `TranslationCandidate` represents a logical unit of content discovered in the DOM that is eligible for translation. Unlike raw DOM nodes, a candidate encapsulates metadata required for the translation pipeline, including its "kind" (text, attribute, etc.) and its ownership relationship with a specific DOM element.

* **Implementation**: Defined as a type in the translation core [src/core/translation/engine.ts:44-48]().
* **Discovery**: Candidates are identified during DOM traversal via `TranslationCandidateCore` [src/core/translation/engine.ts:165-189]().

Sources: [src/core/translation/engine.ts:44-189]()

### Full-Page Session (`FullPageSession`)
An object managing the lifecycle of a translation operation applied to an entire document. It coordinates intersection observation for lazy translation of off-screen content and mutation observation to handle dynamic DOM updates.

* **Data Structure**: Tracks active discovery steps, in-flight requests, and slot caches to prevent redundant calls.
* **Lifecycle**: Initialized when a user triggers full-page translation via the popup, floating ball, or shortcut.

Sources: [docs/testing.md:42-50]()

### Floating Ball
A draggable UI component injected into the page that provides quick access to full-page translation toggles and settings.

* **Orchestration**: Managed by the content script app composition root [src/core/translation/dom.ts:23-26]().

Sources: [src/core/translation/dom.ts:23-26]()

### Interface Skin / Motif
A predefined visual theme that alters the appearance of FluentRead's user interface, including the popup and settings pages. Skins can change color palettes, background patterns, and overall aesthetic.

* **Implementation**: Defined in `interfaceAppearance.ts` [src/core/config/model.ts:65-79]().
* **Configuration**: Users can select skins in the interface appearance section of the configuration model.

Sources: [src/core/config/model.ts:65-79]()

### Popup Module / Quick Feature
These terms refer to the configurable cards and sections displayed within the extension's popup interface. "Modules" are broader categories, while "quick features" are individual, actionable items within those modules. Users can reorder and hide these elements.

* **Configuration**: Managed via popup module and quick feature normalizers [src/core/config/model.ts:66-78]().

Sources: [src/core/config/model.ts:66-78]()

### Harness
A system, primarily for the DeepSeek Harness feature, that allows users to select text and invoke AI models for various learning assistance tasks like understanding, sentence breakdown, usage examples, and practice.

* **Configuration**: Managed through harness preferences [src/core/config/model.ts:106-106]().

Sources: [src/core/config/model.ts:106-106]()

### Timedtext Bridge
A mechanism specifically for YouTube video subtitle translation. It refers to the interception of YouTube's native subtitle data (`timedtext`) to provide translations, rather than relying on audio analysis or screen scraping.

Sources: [README.md:13-14]()

### Capitulation Registry
A registry used in full-page translation to manage the lifecycle of bilingual artifacts and handle cases where original DOM elements are removed or replaced, ensuring translated content remains stable.

Sources: [docs/testing.md:42-50]()

### Glossary Library
The structured configuration entity that manages multiple built-in and user-defined term libraries (glossaries) used during translation substitution to enforce specific domain translations.

* **Implementation**: Managed via glossary normalization and libraries configuration [src/core/config/model.ts:58-58]().

Sources: [src/core/config/model.ts:58-58]()

---

## Translation Pipeline Terms

### Translation Slot Cache
A session-scoped cache that maps source text slots to their translation results, preventing re-translating identical prose if host frameworks remount DOM nodes during layout shifts.

* **Configuration**: Governed by translation cache limits [src/core/config/model.ts:50-53]().

Sources: [src/core/config/model.ts:50-53]()

### Sentinel / Slot
In batch translation, "slots" refer to individual segments of text extracted from the DOM. "Sentinels" are markers used to maintain the order of these segments when sending requests to providers that do not natively support array-based batching.

Sources: [src/core/translation/dom.ts:31-32]()

### Free Translation Fallback
A built-in reliability mechanism that chains multiple free machine translation providers (e.g. Microsoft, DeepLX, Google) when the primary free service fails.

* **Implementation**: Configured via free translation order and timeout normalizers [src/core/config/model.ts:32-35]().

Sources: [src/core/config/model.ts:32-35]()

---

## Technical Infrastructure

### WXT (Web Extension Toolbox)
The build framework used to develop FluentRead, handling Manifest V3 packaging, entrypoint orchestration, and cross-browser (Chrome/Firefox) compatibility.

Sources: [README.md:51-58]()

### Offscreen Document
A hidden document context used to perform tasks requiring a full DOM environment or specific APIs unavailable in Service Workers, such as Tesseract.js OCR or audio playback.

Sources: [README.md:81-82]()

### Config Normalization (`normalizeConfig`)
A pipeline that sanitizes user configuration, ensuring data types are correct and migrating legacy settings to new formats.

* **Implementation**: Central configuration validator and normalizer [src/core/config/model.ts:1-161]().

Sources: [src/core/config/model.ts:1-161]()

---

## Data Flow Diagrams

### Translation Request Flow
This diagram maps the natural language intent of translating a page or segment to the specific code entities involved in discovery, queuing, and background dispatch.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserIntent["User requests webpage translation"]
    end

    subgraph "CodeEntitySpaceContent"
        TransCore["TranslationCandidateCore discover()"]
        Engine["src/core/translation/engine.ts"]
        DomGuard["evaluateHardGuard()"]
    end

    subgraph "CodeEntitySpaceBackground"
        BackgroundEntry["entrypoints/background.ts"]
        TranslationBroker["Translation Broker Service"]
        ProviderAdapter["Provider Adapter src/providers/translation"]
    end

    UserIntent --> TransCore
    TransCore --> Engine
    Engine --> DomGuard
    Engine -- "Runtime Message" --> BackgroundEntry
    BackgroundEntry --> TranslationBroker
    TranslationBroker --> ProviderAdapter
```

Sources: [src/core/translation/engine.ts:165-189](), [src/core/translation/dom.ts:13-17]()

### Configuration & Model Resolution
This diagram shows how user-selected services and settings are normalized into structured configuration objects and model resolution pipelines.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        UserConfig["User adjusts service or model settings"]
    end

    subgraph "CodeEntitySpaceConfig"
        ConfigModel["src/core/config/model.ts"]
        NormalizeConfig["normalizeConfig()"]
        Catalog["src/core/config/catalog.ts"]
        ResolveModel["resolveConfiguredModel()"]
    end

    subgraph "CodeEntitySpaceProviders"
        ServiceRegistry["services and servicesType"]
    end

    UserConfig --> NormalizeConfig
    NormalizeConfig --> ConfigModel
    ConfigModel --> Catalog
    Catalog --> ResolveModel
    ResolveModel --> ServiceRegistry
```

Sources: [src/core/config/model.ts:10-18](), [tests/configDomainBoundaries.test.ts:86-118]()

---

## Domain Vocabulary

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **Bilingual Style** | The visual layout of translated text (e.g., original alongside translation or translation only). | [README.md:21-23]() |
| **Always Translate** | A per-site rule triggering full-page translation automatically upon page load. | [src/core/config/model.ts:86-88]() |
| **Pre-translation Window** | The time before a video subtitle is displayed that the system starts fetching its translation. | [src/core/config/model.ts:108-111]() |
| **Token Plan** | A billing method for Chinese AI providers (MiMo/MiniMax) using pre-purchased tokens. | [src/core/config/model.ts:19-19]() |
| **Vocabulary Book** | A feature to save starred words from selection cards to local IndexedDB for review. | [README.md:23-23]() |

Sources: [README.md:21-23](), [src/core/config/model.ts:19-111]()

---

## Common Abbreviations

| Abbreviation | Full Term | Context |
| :--- | :--- | :--- |
| **MT** | Machine Translation | Traditional cloud translation services (Google, Microsoft, DeepL). |
| **TTS** | Text-to-Speech | Used for word pronunciation in selection and reading cards. |
| **OCR** | Optical Character Recognition | Used in image and area translation via Tesseract.js. |
| **CSP** | Content Security Policy | Security rules defined in the extension build manifests. |
| **IPA** | International Phonetic Alphabet | Phonetic transcription metadata in dictionary lookups. |
| **RDP** | Remote Debugging Protocol | Used in automated browser persistence and regression testing. |

Sources: [README.md:23-27](), [docs/testing.md:14-16]()