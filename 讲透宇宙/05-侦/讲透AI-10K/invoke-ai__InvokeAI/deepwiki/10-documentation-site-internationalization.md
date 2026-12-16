<!-- source: DeepWiki mcp.deepwiki.com · repo invoke-ai/InvokeAI · page 10 Documentation Site & Internationalization · fetched 2026-11-19 -->

# Documentation Site & Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/README.md](docker/README.md)
- [docs/README.md](docs/README.md)
- [docs/src/content/docs/configuration/02.docker.mdx](docs/src/content/docs/configuration/02.docker.mdx)
- [invokeai/frontend/webv2/performance/architecture-baseline.json](invokeai/frontend/webv2/performance/architecture-baseline.json)
- [invokeai/frontend/webv2/performance/browser-baseline.json](invokeai/frontend/webv2/performance/browser-baseline.json)
- [invokeai/frontend/webv2/public/locales/en.json](invokeai/frontend/webv2/public/locales/en.json)
- [invokeai/frontend/webv2/src/platform/ui/theme/recipes.ts](invokeai/frontend/webv2/src/platform/ui/theme/recipes.ts)
- [invokeai/frontend/webv2/src/workbench/canvas-engine/ARCHITECTURE.md](invokeai/frontend/webv2/src/workbench/canvas-engine/ARCHITECTURE.md)
- [invokeai/frontend/webv2/src/workbench/canvas-engine/capabilities.ts](invokeai/frontend/webv2/src/workbench/canvas-engine/capabilities.ts)
- [invokeai/frontend/webv2/src/workbench/palette/docsSearchIndex.json](invokeai/frontend/webv2/src/workbench/palette/docsSearchIndex.json)
- [invokeai/frontend/webv2/src/workbench/widgets/canvas/engineStoreHooks.ts](invokeai/frontend/webv2/src/workbench/widgets/canvas/engineStoreHooks.ts)
- [invokeai/frontend/webv2/src/workbench/widgets/layers/LayersTree.browser.test.tsx](invokeai/frontend/webv2/src/workbench/widgets/layers/LayersTree.browser.test.tsx)
- [invokeai/frontend/webv2/vite.config.mts](invokeai/frontend/webv2/vite.config.mts)

</details>



This parent section provides an overview of the Astro and Starlight-based documentation site, generated documentation artifacts, the in-app documentation search index, and the internationalization (i18n) infrastructure powering the InvokeAI frontend workbench. 

InvokeAI maintains both its public user manuals and its application-integrated help systems through these subsystems. For comprehensive technical details, consult the child pages:
- For content organization, generated settings, link checking, and the in-app search index, see [Docs Site Structure & Generated Content](#10.1).
- For translation bundle layouts, `react-i18next` integration, and localization conventions, see [Localization](#10.2).

## Documentation Site & Search Integration Architecture

The public documentation site is compiled using Astro Starlight from Markdown and MDX sources located in the repository `docs/` directory [docs/README.md:1](). Concurrently, the frontend workbench embeds a subset of this documentation metadata through a pre-generated search index (`docsSearchIndex.json`) [invokeai/frontend/webv2/src/workbench/palette/docsSearchIndex.json:1](), enabling users to query help topics directly from the command palette.

### Diagram: Documentation and Search Index Bridge

```mermaid
graph TD
    subgraph "NaturalLanguageSpace" ["Documentation Source Space"]
        MarkdownFiles["docs/content/docs/**/*.mdx"]
        ConfigYaml["docs/config/locales.mjs"]
    end

    subgraph "CodeEntitySpace" ["Astro & Workbench Code Entities"]
        StarlightCompiler["Astro Starlight Build Engine"]
        SearchIndexJson["invokeai/frontend/webv2/src/workbench/palette/docsSearchIndex.json"]
        CommandPalette["CommandPalette Component"]
    end

    MarkdownFiles --> StarlightCompiler
    ConfigYaml --> StarlightCompiler
    MarkdownFiles --> SearchIndexJson
    SearchIndexJson --> CommandPalette
```

Sources: [docs/README.md:1](), [invokeai/frontend/webv2/src/workbench/palette/docsSearchIndex.json:1]()

For details on configuration and build pipelines, see [Docs Site Structure & Generated Content](#10.1).

## Internationalization & Localization Architecture

The InvokeAI web workbench implements runtime internationalization via `react-i18next` [invokeai/frontend/webv2/src/workbench/widgets/layers/LayersTree.browser.test.tsx:35](). Translation bundles are structured hierarchically under public asset directories, with English acting as the absolute source of truth (`en.json`) [invokeai/frontend/webv2/public/locales/en.json:1]().

### Diagram: Translation Bundle and Runtime Bridge

```mermaid
graph TD
    subgraph "NaturalLanguageSpace" ["Translation Content Space"]
        EnglishSource["invokeai/frontend/webv2/public/locales/en.json"]
        CrowdinSync["Crowdin Localization Workflow"]
    end

    subgraph "CodeEntitySpace" ["Runtime i18n Entities"]
        I18nextInstance["createInstance() i18n"]
        InitReactI18next["initReactI18next Provider"]
        UseTranslationHook["useTranslation() hook"]
        ReactComponents["UI Components & Widgets"]
    end

    EnglishSource --> CrowdinSync
    CrowdinSync --> EnglishSource
    EnglishSource --> I18nextInstance
    I18nextInstance --> InitReactI18next
    InitReactI18next --> UseTranslationHook
    UseTranslationHook --> ReactComponents
```

Sources: [invokeai/frontend/webv2/public/locales/en.json:1](), [invokeai/frontend/webv2/src/workbench/widgets/layers/LayersTree.browser.test.tsx:35](), [docs/README.md:13]()

For details on translation keys, pluralization rules, and contributor workflows, see [Localization](#10.2).

---

