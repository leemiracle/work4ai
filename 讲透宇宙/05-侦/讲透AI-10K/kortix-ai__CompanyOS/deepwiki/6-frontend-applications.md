<!-- source: DeepWiki mcp.deepwiki.com · repo kortix-ai/CompanyOS · page 6 Frontend Applications · fetched 2026-11-19 -->

# Frontend Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/next.config.ts](apps/web/next.config.ts)
- [apps/web/src/app/[locale]/(public)/(seo)/legal/page.test.tsx](apps/web/src/app/[locale]/(public)/(seo)/legal/page.test.tsx)
- [apps/web/src/app/[locale]/(public)/(seo)/legal/page.tsx](apps/web/src/app/[locale]/(public)/(seo)/legal/page.tsx)
- [apps/web/src/app/sitemap.ts](apps/web/src/app/sitemap.ts)
- [apps/web/src/features/workspace/command-palette-search.test.ts](apps/web/src/features/workspace/command-palette-search.test.ts)
- [apps/web/src/features/workspace/command-palette-visibility.test.ts](apps/web/src/features/workspace/command-palette-visibility.test.ts)
- [apps/web/src/features/workspace/command-palette-visibility.ts](apps/web/src/features/workspace/command-palette-visibility.ts)
- [apps/web/src/features/workspace/command-palette.test.tsx](apps/web/src/features/workspace/command-palette.test.tsx)
- [apps/web/src/features/workspace/command-palette.tsx](apps/web/src/features/workspace/command-palette.tsx)
- [apps/web/src/features/workspace/settings/settings-panel-body.tsx](apps/web/src/features/workspace/settings/settings-panel-body.tsx)
- [apps/web/src/features/workspace/settings/settings-panel.test.tsx](apps/web/src/features/workspace/settings/settings-panel.test.tsx)
- [apps/web/src/features/workspace/settings/settings-panel.tsx](apps/web/src/features/workspace/settings/settings-panel.tsx)
- [apps/web/src/features/workspace/workspace-palette.test.ts](apps/web/src/features/workspace/workspace-palette.test.ts)
- [apps/web/src/features/workspace/workspace-palette.ts](apps/web/src/features/workspace/workspace-palette.ts)
- [apps/web/src/lib/legal-terms-links.test.ts](apps/web/src/lib/legal-terms-links.test.ts)
- [apps/web/src/lib/legal-terms-redirect.test.ts](apps/web/src/lib/legal-terms-redirect.test.ts)
- [apps/web/src/lib/legal-terms-redirect.ts](apps/web/src/lib/legal-terms-redirect.ts)
- [apps/web/src/lib/menu-registry-destinations.test.ts](apps/web/src/lib/menu-registry-destinations.test.ts)
- [apps/web/src/lib/menu-registry.test.ts](apps/web/src/lib/menu-registry.test.ts)
- [apps/web/src/lib/menu-registry.ts](apps/web/src/lib/menu-registry.ts)
- [apps/web/src/middleware-public-routes.test.ts](apps/web/src/middleware-public-routes.test.ts)
- [apps/web/src/middleware.ts](apps/web/src/middleware.ts)

</details>



## Purpose and Scope

CompanyOS provides multiple frontend entry points and client surfaces tailored to different developer workflows, platforms, and deployment boundaries. These interfaces include a rich web application (`apps/web`), cross-platform mobile client (`apps/mobile`), developer command-line interface (`apps/cli`), and native desktop, terminal (OpenTUI), and browser extension shells (`apps/desktop` / auxiliary tooling). 

This page serves as a high-level architectural overview of the frontend client ecosystem. For deep technical details, implementation specifics, and configuration guides, refer to the individual child pages:
- Web App: For details, see [Web App (apps/web)](#6.1)
- Mobile App: For details, see [Mobile App (apps/mobile)](#6.2)
- CLI: For details, see [CLI (apps/cli)](#6.3)
- Desktop, TUI, Capture & Extensions: For details, see [Desktop, TUI, Capture & Extensions](#6.4)

---

## 6.1 Web App (`apps/web`)

The web application is built on Next.js, serving as the primary control plane, workspace dashboard, chat interface, and administrative UI for CompanyOS. It utilizes a centralized middleware stack (`[apps/web/src/middleware.ts]()`) to handle localized marketing routes, content security policies (CSP), and session identity verification (`[apps/web/src/lib/supabase/middleware-identity.ts]`).

Navigation and command execution are unified via a central menu registry (`[apps/web/src/lib/menu-registry.ts]()`) which exposes items to the Command Palette (`[apps/web/src/features/workspace/command-palette.tsx]()`), sidebars, and settings panels.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Request / URL"] --> B["Middleware Ingress"]
        C["Command Palette Search"] --> D["Menu Registry"]
    end
    subgraph "Code Entity Space"
        B --> E["middleware.ts"]
        E --> F["MARKETING_ROUTES"]
        E --> G["PROTECTED_APP_PREFIXES"]
        D --> H["menu-registry.ts"]
        H --> I["getItemsForSurface()"]
        C --> J["command-palette.tsx"]
    end
```
Sources: `apps/web/src/middleware.ts:44-167`, `apps/web/src/lib/menu-registry.ts:1-186`, `apps/web/src/features/workspace/command-palette.tsx:1-112`

For comprehensive documentation on Next.js app structure, middleware rules, menu registration, and environment configuration, see [Web App (apps/web)](#6.1).

---

## 6.2 Mobile App (`apps/mobile`)

The mobile application is an Expo-based cross-platform client designed for iOS and Android. It mirrors key CompanyOS capabilities by integrating mobile navigation primitives, project file viewers, remote session telemetry, and native billing flows. 

For specifics regarding navigation trees, project clients, and native build profiles, see [Mobile App (apps/mobile)](#6.2).

---

## 6.3 CLI (`apps/cli`)

The command-line interface (`apps/cli`) provides local developer tooling, supporting local workspace initializations, session execution, cloud handoffs (`ship`), and remote connector provisioning. It acts as an autonomous extension of CompanyOS directly within local terminal environments.

For information on command trees, authentication flows, and self-hosting options, see [CLI (apps/cli)](#6.3).

---

## 6.4 Desktop, TUI, Capture & Extensions

CompanyOS supports alternative execution environments and capture interfaces outside traditional web browsers:
- **Desktop Shell**: An Electron-based container (`apps/desktop`) providing native window management and auto-updating protocols.
- **OpenTUI**: A terminal-based user interface client for resource-constrained or terminal-native sessions.
- **Capture & Extensions**: Native capture utilities and browser extension panels (such as the Chrome side panel runtime).

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Terminal Client"] --> B["Electron Desktop App"]
        C["Browser Extension"] --> D["Capture Surface"]
    end
    subgraph "Code Entity Space"
        A --> E["OpenTUI Client"]
        B --> F["apps/desktop Shell"]
        C --> G["Chrome Panel Integration"]
        D --> H["Native Capture Service"]
    end
```
Sources: `apps/web/src/middleware.ts:127-161`, `apps/web/next.config.ts:1-22`

For full details on hardening, terminal rendering engines, capture daemons, and white-label wrappers, see [Desktop, TUI, Capture & Extensions](#6.4).

---

