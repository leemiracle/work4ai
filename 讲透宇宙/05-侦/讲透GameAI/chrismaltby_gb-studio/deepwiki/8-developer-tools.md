<!-- source: DeepWiki mcp.deepwiki.com · repo chrismaltby/gb-studio · page 8 Developer Tools · fetched 2026-11-12 -->

# Developer Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/chores.yml
- .github/workflows/main.yml
- .github/workflows/web.yml
- .nvmrc
- LICENSE
- README.md
- gbstudio.gif
- src/apps/gb-studio/forge.config.js
- src/assets/app/icon/128x128.png
- src/assets/app/icon/16x16.png
- src/assets/app/icon/256x256.png
- src/assets/app/icon/32x32.png
- src/assets/app/icon/48x48.png
- src/assets/app/icon/512x512.png

</details>



This page provides an overview of tools, workflows, and extension points available for developers working with or extending GB Studio. These utilities allow programmatic building, internationalization, UI customization, plugin integration, testing, and automated maintenance. 

For deep technical details on specific sub-topics, see the respective child pages:
- [CLI Tools](#8.1)
- [Internationalization](#8.2)
- [UI Theming](#8.3)
- [Plugin System](#8.4)
- [Testing & CI](#8.5)
- [Credits & Contributors Pipeline](#8.6)

## Overview & Development Setup

GB Studio is structured as an Electron application paired with build-time compilation tools (`gb-studio-cli`, `fetchDependencies.ts`). Setting up a local development environment requires Node.js 24 LTS as specified in `[.nvmrc:1]`, corepack, and fetching platform-specific tool binaries (such as GBDK and GBVM) via `npm run fetch-deps` [README.md:25-42]().

Title: "Developer Tools and Code Entities"
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        Dev["Developer Workspace"]
        CLI["CLI Commands"]
        L10N["Localization Files"]
        CI["CI Workflows"]
    end

    subgraph "Code Entity Space"
        PackageJson["package.json"]
        NvmRc[".nvmrc"]
        FetchDeps["src/scripts/fetchDependencies.ts"]
        LangDir["src/lang/"]
        Workflows[".github/workflows/main.yml"]
    end

    Dev --> NvmRc
    Dev --> PackageJson
    CLI --> FetchDeps
    L10N --> LangDir
    CI --> Workflows
```
Sources: [README.md:25-47](), [.nvmrc:1](), [.github/workflows/main.yml:1-41]()

## CLI Tools

The command-line interface (`gb-studio-cli`) enables programmatic building, packaging, and exporting of `.gbsproj` projects without needing the graphical editor UI [README.md:49-59](). It supports target exports for GBDK source trees, standalone Game Boy ROMs (`make:rom`), Analogue Pocket assets (`make:pocket`), and web browser bundles (`make:web`) [README.md:70-106]().

For detailed documentation on commands, webpack configurations, and helper scripts, see [CLI Tools](#8.1).

Sources: [README.md:49-115]()

## Internationalization

GB Studio supports multi-language UI translation through structured JSON locale dictionaries located in the `src/lang/` directory [README.md:138-141](). The system handles right-to-left (RTL) layout flags, key section organization, and provides helper scripts to scan for missing translation keys against the English base dictionary [README.md:142-148]().

For detailed information on the translation system, initialization, and character encodings, see [Internationalization](#8.2).

Sources: [README.md:138-148]()

## UI Theming

The application layout is styled using a centralized theme system supporting light and dark modes, high-contrast options, and platform-specific window variants. Styles and UI primitives coordinate with a dynamic theme provider to maintain visual consistency across all editor windows.

For detailed documentation on themes, global styles, and component styling, see [UI Theming](#8.3).

Sources: [src/apps/gb-studio/forge.config.js:93-160]()

## Plugin System

GB Studio features an extensible plugin architecture allowing developers to inject custom script events, UI panes, custom export formats, and compiler engine extensions. Plugins can be loaded at the global user level or scoped locally to specific projects via the plugin manager UI.

For comprehensive documentation on the plugin manager, repository structures, and engine plugins, see [Plugin System](#8.4).

Sources: [src/apps/gb-studio/forge.config.js:153-160]()

## Testing & CI

Automated validation relies on Jest test suites, component snapshots, and isolated fixture projects stored under `test/projects`. Continuous integration is governed by GitHub Actions workflows defined in `.github/workflows/` which handle cross-platform compilation, test execution, and release artifact generation [.github/workflows/main.yml:1-190]().

Title: "CI Pipeline and Workflow Entities"
```mermaid
flowchart TD
    subgraph "CI Pipeline"
        Trigger["GitHub Push / Schedule"]
        TestJob["Test Job (ubuntu-latest)"]
        DeployJob["Matrix Build Job"]
    end

    subgraph "Code Entities"
        MainYml[".github/workflows/main.yml"]
        WebYml[".github/workflows/web.yml"]
        ChoresYml[".github/workflows/chores.yml"]
        JestConfig["jest.config.js"]
    end

    Trigger --> MainYml
    Trigger --> WebYml
    Trigger --> ChoresYml
    MainYml --> TestJob
    TestJob --> JestConfig
    TestJob --> DeployJob
```
For complete details on Jest configurations, mock strategies, and CI pipelines, see [Testing & CI](#8.5).

Sources: [.github/workflows/main.yml:1-190](), [.github/workflows/web.yml:1-74](), [.github/workflows/chores.yml:1-65]()

## Credits & Contributors Pipeline

GB Studio maintains up-to-date acknowledgments of community contributors and Patreon supporters via automated sync scripts. Data files (`contributors.json` and `patrons.json`) are synchronized against GitHub and Patreon APIs during scheduled nightly chores or pre-release pipeline steps [.github/workflows/chores.yml:30-49]().

For detailed information on the data structures and fetch scripts, see [Credits & Contributors Pipeline](#8.6).

Sources: [.github/workflows/main.yml:98-107](), [.github/workflows/chores.yml:30-49]()

---

