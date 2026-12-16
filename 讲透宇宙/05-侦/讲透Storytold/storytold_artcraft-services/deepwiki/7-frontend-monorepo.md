<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/artcraft-services · page 7 Frontend Monorepo · fetched 2026-11-16 -->

# Frontend Monorepo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/.gitignore](frontend/.gitignore)
- [frontend/apps/genhub/index.html](frontend/apps/genhub/index.html)
- [frontend/apps/genhub/package.json](frontend/apps/genhub/package.json)
- [frontend/apps/genhub/src/app/app.tsx](frontend/apps/genhub/src/app/app.tsx)
- [frontend/apps/genhub/src/components/ui/button.tsx](frontend/apps/genhub/src/components/ui/button.tsx)
- [frontend/apps/genhub/src/components/ui/select.tsx](frontend/apps/genhub/src/components/ui/select.tsx)
- [frontend/apps/genhub/src/components/ui/tabs.tsx](frontend/apps/genhub/src/components/ui/tabs.tsx)
- [frontend/apps/genhub/src/main.tsx](frontend/apps/genhub/src/main.tsx)
- [frontend/apps/genhub/src/styles.css](frontend/apps/genhub/src/styles.css)
- [frontend/apps/genhub/tsconfig.app.json](frontend/apps/genhub/tsconfig.app.json)
- [frontend/apps/genhub/tsconfig.json](frontend/apps/genhub/tsconfig.json)
- [frontend/apps/genhub/vite.config.ts](frontend/apps/genhub/vite.config.ts)
- [frontend/libs/components/toaster/vite.config.ts](frontend/libs/components/toaster/vite.config.ts)
- [frontend/package-lock.json](frontend/package-lock.json)
- [frontend/package.json](frontend/package.json)
- [frontend/tsconfig.json](frontend/tsconfig.json)

</details>



The frontend workspace for the `artcraft-services` codebase is structured as an Nx and Vite-based monorepo located in the `frontend/` directory. It manages multiple React/Remix/Next.js single-page applications and a rich set of shared component libraries, UI primitives, state stores, and typed API client modules.

For full details on the workspace structure and configuration, refer to the root package configuration [frontend/package.json:1-123]() and the TypeScript project references [frontend/tsconfig.json:1-202]().

```mermaid
graph TD
    sub5["NaturalLanguageSpace: Frontend Monorepo Workspace"] --> sub6["CodeEntitySpace: Monorepo Root"]
    sub6 --> workspacePkg["frontend/package.json:1-123"]
    workspacePkg --> tsConfig["frontend/tsconfig.json:1-203"]
    tsConfig --> apiLib["libs/api"]
    tsConfig --> webApp["apps/artcraft-webapp"]
    tsConfig --> genHub["apps/genhub"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: [frontend/package.json:1-123](), [frontend/tsconfig.json:1-202]()

---

## 7.1 artcraft-webapp Application

The primary user-facing single-page application is housed in `apps/artcraft-webapp`. It provides the core application shell, sidebars, navigation bars, media library interfaces, and specialized creation suites (`create-image`, `create-video`, `create-audio`, `create-object`, and `create-world`). Authentication, OAuth flows, and settings modals are also integrated here.

For detailed routing, app shell layout, and generation workflows, see [artcraft-webapp Application](#7.1).

Sources: [frontend/package.json:123](), [frontend/tsconfig.json:49-50]()

---

## 7.2 Shared Component Libraries

The `frontend/libs/components/` directory contains a modular design system and complex UI subsystems. These include standard primitives (buttons, modals, tooltips, popovers, sliders) as well as advanced components like the `PromptBox` suite, gallery virtualized grids, 3D/canvas editing views (`PageScene`, `PageDraw`, `Viewer3D`), and model selectors. The build configuration for these libraries, such as `toaster`, uses Vite with `dts` plugin for type generation [frontend/libs/components/toaster/vite.config.ts:1-63]().

For detailed breakdowns of individual component libraries, see [Shared Component Libraries](#7.2).

Sources: [frontend/tsconfig.json:13-36](), [frontend/tsconfig.json:52-58](), [frontend/tsconfig.json:67-78](), [frontend/libs/components/toaster/vite.config.ts:1-63]()

---

## 7.3 Frontend API Clients

Contained within `libs/api`, the `@storyteller/api` package exposes typed class wrappers and data models for interacting with the backend HTTP services. This layer manages authentication state via `ApiManager`, session headers, host configuration stores (`StorytellerApiHostStore`), and domain-specific clients such as `UsersApi`, `BillingApi`, `OmniGenApi`, `MediaUploadApi`, and `GalleryModalApi`. The `StorytellerApiHostStore` is used in applications like `genhub` to configure API endpoints, especially in development mode [frontend/apps/genhub/src/main.tsx:9-13]().

For more information on the API client classes and Tauri integration wrappers, see [Frontend API Clients](#7.3).

```mermaid
graph TD
    sub7["NaturalLanguageSpace: Frontend API Layer"] --> sub8["CodeEntitySpace: Api Modules"]
    sub8 --> apiMgr["ApiManager"]
    sub8 --> hostStore["StorytellerApiHostStore"]
    sub8 --> usersApi["UsersApi"]
    sub8 --> billingApi["BillingApi"]
    sub8 --> omniGenApi["OmniGenApi"]
    sub8 --> mediaUploadApi["MediaUploadApi"]

    apiMgr --> usersApi
    apiMgr --> billingApi
    apiMgr --> omniGenApi
    apiMgr --> mediaUploadApi
    hostStore -- "Configures" --> apiMgr

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: [frontend/package-lock.json:190-193](), [frontend/tsconfig.json:7-8](), [frontend/apps/genhub/src/main.tsx:9-13]()

---

## 7.4 Marketing Site (artcraft-website-next)

The marketing and public-facing site (`apps/artcraft-website-next`) is built on Next.js. It features the landing page hero, galaxy and wordmark tunables, product release pages, pricing tiers, media sharing endpoints with oEmbed support, tutorials, press kits, and Netlify edge deployment configurations. This application is explicitly excluded from the main workspace glob patterns [frontend/package.json:120-121]().

For detailed architecture of the Next.js marketing application, see [Marketing Site (artcraft-website-next)](#7.4).

Sources: [frontend/package.json:120-121]()

---

## 7.5 Other Frontend Apps: dashboard, genhub, desktop-website

The monorepo includes several supplementary frontend applications:
- **`artcraft-dashboard`**: An administrative SPA for user moderation, platform spend analytics, and staff user profile management. This app is also excluded from the main workspace glob patterns [frontend/package.json:118-119]().
- **`genhub`**: A community gallery and generation showcase application utilizing React, Remix, and Tailwind CSS [frontend/apps/genhub/package.json:1-26] [frontend/apps/genhub/tsconfig.json:1-23]. Its Vite configuration includes `tailwindcss` plugin and `nxViteTsPaths` [frontend/apps/genhub/vite.config.ts:1-42](). It uses UI components like `Tabs` and `Button` from `radix-ui` and `class-variance-authority` [frontend/apps/genhub/src/components/ui/tabs.tsx:1-88](), [frontend/apps/genhub/src/components/ui/button.tsx:1-66]().
- **`artcraft-desktop-website` & `video-info-website`**: Informational landing pages for client desktop software and video asset metadata.

For details on these secondary apps, see [Other Frontend Apps: dashboard, genhub, desktop-website](#7.5).

Sources: [frontend/package.json:118-119](), [frontend/apps/genhub/package.json:1-26](), [frontend/apps/genhub/tsconfig.json:1-22](), [frontend/apps/genhub/vite.config.ts:1-42](), [frontend/apps/genhub/src/components/ui/tabs.tsx:1-88](), [frontend/apps/genhub/src/components/ui/button.tsx:1-66]()

---

