<!-- source: DeepWiki mcp.deepwiki.com · repo krillinai/OpenCreator · page 4 Web Frontend (apps/web) · fetched 2026-11-17 -->

# Web Frontend (apps/web)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/src/app/AppController.tsx](apps/web/src/app/AppController.tsx)
- [apps/web/src/components/timeline/Timeline.tsx](apps/web/src/components/timeline/Timeline.tsx)
- [apps/web/src/features/conversation/CreatorDashboard.tsx](apps/web/src/features/conversation/CreatorDashboard.tsx)
- [apps/web/src/features/settings/OpenCreatorSettingsView.tsx](apps/web/src/features/settings/OpenCreatorSettingsView.tsx)
- [apps/web/src/i18n/LanguageProvider.tsx](apps/web/src/i18n/LanguageProvider.tsx)
- [apps/web/src/styles/app-css.test.ts](apps/web/src/styles/app-css.test.ts)

</details>



This page provides an overview of `apps/web`, the React 18 + Vite Single Page Application (SPA) that acts as the primary operator control panel for OpenCreator. The frontend provides a responsive interface built around an application shell, specialized feature modules, service adapters, and an internationalization layer. It communicates with the local daemon via REST and Server-Sent Events (SSE) while supporting both web browser and Electron desktop runtime environments.

For detailed information on specific subsystems, refer to the child pages:
- [Creator Workspaces UI](#4.1)
- [Projects Library & Styling](#4.2)
- [Settings, Connections & Runtime Components UI](#4.3)
- [Host Bridge & Internationalization](#4.4)

---

## 4.1 Creator Workspaces UI

The Creator Workspaces UI manages the interactive creation hub where users select templates, configure inputs, and monitor generation pipelines. It centers around `CreatorDashboard` [apps/web/src/features/conversation/CreatorDashboard.tsx:65-72]() which presents categorizations such as recommended, recent, video, and image modules [apps/web/src/features/conversation/CreatorDashboard.tsx:44-61]().

Per-template workspaces handle specialized workflows including video translation, video download, generation, cover creation, smart dubbing, auto-clip, and text publishing (Xiaohongshu and WeChat articles). These views integrate with the collaboration panel, composer, and session store to manage active run states and artifacts.

For full implementation details, see [Creator Workspaces UI](#4.1).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Dashboard["Creator Dashboard"]
        VideoModules["Video Workspaces"]
        ImageModules["Image Workspaces"]
    end

    subgraph "CodeEntitySpace"
        CD["CreatorDashboard.tsx:CreatorDashboard"]
        CW["creator-workspace.ts:creatorWorkspaceForTemplate"]
        AC["AppController.tsx"]
    end

    Dashboard --> CD
    VideoModules --> CW
    ImageModules --> CW
    CD --> AC
    CW --> AC
```

**Sources:** [apps/web/src/features/conversation/CreatorDashboard.tsx:29-72](), [apps/web/src/app/AppController.tsx:40-48]()

---

## 4.2 Projects Library & Styling

The Projects Library subsystem manages persistent user projects, job history, and asset filtering heuristics. It renders project listings, handles batch deletions, and organizes generated media covers. The styling architecture relies on design tokens [apps/styles/tokens.css]() and a central stylesheet at `src/styles/app.css`, paired with modular CSS files for individual features (such as `skill-market.css`, `schedules-view.css`, and `settings-management.css`) [apps/web/src/styles/app-css.test.ts:7-11]().

Visual contracts and layout properties are rigorously tested to ensure strict adherence to neutral theme tokens, typography scale limits, and compact desktop control dimensions [apps/web/src/styles/app-css.test.ts:38-138]().

For full implementation details, see [Projects Library & Styling](#4.2).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ProjectLibrary["Projects Library & Filtering"]
        CSSArchitecture["CSS Architecture & Tokens"]
    end

    subgraph "CodeEntitySpace"
        PM["project-model.ts:OpenCreatorProject"]
        PS["project-service.ts"]
        AppCss["app.css"]
        TokensCss["tokens.css"]
    end

    ProjectLibrary --> PM
    ProjectLibrary --> PS
    CSSArchitecture --> AppCss
    CSSArchitecture --> TokensCss
```

**Sources:** [apps/web/src/styles/app-css.test.ts:1-138]()

---

## 4.3 Settings, Connections & Runtime Components UI

The Settings and Runtime Components UI offers comprehensive configuration panels for AI service providers, creator-services integration, runtime component updates (such as `yt-dlp`), and connection diagnostics [apps/web/src/features/settings/OpenCreatorSettingsView.tsx:36-76](). Managed through `OpenCreatorSettingsView`, users can configure general preferences, memory scopes, profiles, and API connections.

The underlying connection service monitors daemon reachability and maintains synchronization between the web frontend and local runtime services.

For full implementation details, see [Settings, Connections & Runtime Components UI](#4.3).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        SettingsView["Settings View & Tabs"]
        ComponentUpdates["Runtime Component Updates"]
    end

    subgraph "CodeEntitySpace"
        OSV["OpenCreatorSettingsView.tsx:OpenCreatorSettingsView"]
        RCV["RuntimeComponentsSettingsView.tsx"]
        CSS["creator-services-service.ts"]
    end

    SettingsView --> OSV
    ComponentUpdates --> RCV
    OSV --> CSS
```

**Sources:** [apps/web/src/features/settings/OpenCreatorSettingsView.tsx:1-76]()

---

## 4.4 Host Bridge & Internationalization

To bridge the gap between browser execution and the Electron desktop container, `apps/web` utilizes a host abstraction layer (`web/src/host`) that encapsulates environment-specific APIs (such as `browser-bridge.ts` and the desktop bridge). 

Internationalization is driven by `LanguageProvider` and `language.js`, which handle language preference persistence, system detection, and dynamic message resolution for supported locales (`zh-CN`, `en-US`, `sv`) [apps/web/src/i18n/LanguageProvider.tsx:1-62]().

For full implementation details, see [Host Bridge & Internationalization](#4.4).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        HostAbstraction["Host Bridge Abstraction"]
        Localization["Localization & Language Provider"]
    end

    subgraph "CodeEntitySpace"
        BB["browser-bridge.ts"]
        LP["LanguageProvider.tsx:LanguageProvider"]
        LM["language.js:resolveAppLanguage"]
    end

    HostAbstraction --> BB
    Localization --> LP
    LP --> LM
```

**Sources:** [apps/web/src/i18n/LanguageProvider.tsx:1-62](), [apps/web/src/app/AppController.tsx:114-116]()

---

