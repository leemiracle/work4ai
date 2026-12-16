<!-- source: DeepWiki mcp.deepwiki.com · repo calcom/cal.diy · page 7 Platform Atoms & Embed System · fetched 2026-11-19 -->

# Platform Atoms & Embed System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/playwright/fixtures/bookings.ts](apps/web/playwright/fixtures/bookings.ts)
- [apps/web/playwright/wipe-my-cal.e2e.ts](apps/web/playwright/wipe-my-cal.e2e.ts)
- [packages/app-store/tsconfig.json](packages/app-store/tsconfig.json)
- [packages/embeds/README.md](packages/embeds/README.md)
- [packages/embeds/embed-core/embed-iframe-init.ts](packages/embeds/embed-core/embed-iframe-init.ts)
- [packages/embeds/embed-core/index.html](packages/embeds/embed-core/index.html)
- [packages/embeds/embed-core/playwright/lib/testUtils.ts](packages/embeds/embed-core/playwright/lib/testUtils.ts)
- [packages/embeds/embed-core/playwright/tests/action-based.e2e.ts](packages/embeds/embed-core/playwright/tests/action-based.e2e.ts)
- [packages/embeds/embed-core/playwright/tests/embed-pages.e2e.ts](packages/embeds/embed-core/playwright/tests/embed-pages.e2e.ts)
- [packages/embeds/embed-core/playwright/tests/inline.e2e.ts](packages/embeds/embed-core/playwright/tests/inline.e2e.ts)
- [packages/embeds/embed-core/playwright/tests/namespacing.e2e.ts](packages/embeds/embed-core/playwright/tests/namespacing.e2e.ts)
- [packages/embeds/embed-core/src/constants.ts](packages/embeds/embed-core/src/constants.ts)
- [packages/embeds/embed-core/src/embed-iframe.ts](packages/embeds/embed-core/src/embed-iframe.ts)
- [packages/embeds/embed-core/src/embed.test.ts](packages/embeds/embed-core/src/embed.test.ts)
- [packages/embeds/embed-core/src/embed.ts](packages/embeds/embed-core/src/embed.ts)
- [packages/embeds/embed-core/src/lib/utils.ts](packages/embeds/embed-core/src/lib/utils.ts)
- [packages/embeds/embed-core/src/sdk-event.ts](packages/embeds/embed-core/src/sdk-event.ts)
- [packages/embeds/embed-core/src/types.ts](packages/embeds/embed-core/src/types.ts)
- [packages/embeds/embed-react/playwright/tests/basic.e2e.ts](packages/embeds/embed-react/playwright/tests/basic.e2e.ts)
- [packages/embeds/embed-react/test/packaged/api.test.ts](packages/embeds/embed-react/test/packaged/api.test.ts)
- [packages/features/auth/tsconfig.json](packages/features/auth/tsconfig.json)
- [packages/features/bookings/Booker/utils/getBookerWrapperClasses.ts](packages/features/bookings/Booker/utils/getBookerWrapperClasses.ts)
- [packages/features/tsconfig.json](packages/features/tsconfig.json)
- [packages/lib/formatCalendarEvent.ts](packages/lib/formatCalendarEvent.ts)
- [packages/lib/getAvatarUrl.ts](packages/lib/getAvatarUrl.ts)
- [packages/platform/atoms/booker-embed/BookerEmbed.tsx](packages/platform/atoms/booker-embed/BookerEmbed.tsx)
- [packages/platform/atoms/cal-provider/BaseCalProvider.tsx](packages/platform/atoms/cal-provider/BaseCalProvider.tsx)
- [packages/platform/atoms/cal-provider/CalProvider.tsx](packages/platform/atoms/cal-provider/CalProvider.tsx)
- [packages/platform/atoms/cal-provider/languages.ts](packages/platform/atoms/cal-provider/languages.ts)
- [packages/platform/atoms/hooks/event-types/public/useAtomGetPublicEvent.tsx](packages/platform/atoms/hooks/event-types/public/useAtomGetPublicEvent.tsx)
- [packages/platform/atoms/hooks/useAtomsContext.ts](packages/platform/atoms/hooks/useAtomsContext.ts)
- [packages/platform/atoms/hooks/useMe.ts](packages/platform/atoms/hooks/useMe.ts)
- [packages/platform/atoms/hooks/useOAuthClient.ts](packages/platform/atoms/hooks/useOAuthClient.ts)
- [packages/platform/atoms/hooks/useOAuthFlow.ts](packages/platform/atoms/hooks/useOAuthFlow.ts)
- [packages/platform/atoms/lib/useLocale.ts](packages/platform/atoms/lib/useLocale.ts)
- [packages/platform/atoms/src/components/atoms-wrapper.tsx](packages/platform/atoms/src/components/atoms-wrapper.tsx)
- [packages/platform/atoms/tsconfig.json](packages/platform/atoms/tsconfig.json)
- [packages/platform/atoms/vite.config.ts](packages/platform/atoms/vite.config.ts)

</details>



This section provides a high-level overview of the Cal.diy Platform Atoms and the Embed System. These technologies allow developers to integrate scheduling functionality directly into third-party applications, either as granular React components (Atoms) or as cross-framework iframe-based widgets (Embeds).

## Platform Atoms (@calcom/atoms)

The `@calcom/atoms` package is a collection of customizable UI components designed for React environments. Atoms are built to be platform-agnostic, allowing them to blend into a host application's design system while communicating with the Cal.com API v2.

### Core Components
- **Booker Atom**: A full-featured scheduling interface that handles slot fetching and booking execution via the `BookerPlatformWrapper` [packages/platform/atoms/booker-embed/BookerEmbed.tsx:29-29]().
- **CalProvider**: The essential context provider that manages OAuth client initialization, access tokens, and API versioning [packages/platform/atoms/cal-provider/CalProvider.tsx:60-75]().
- **BaseCalProvider**: Handles the heavy lifting of the Atoms context, including timezone updates via `useTimezone` and internationalization support [packages/platform/atoms/cal-provider/BaseCalProvider.tsx:54-90]().

### Architecture Overview
Atoms are powered by a shared context (`AtomsContext`) and a specialized hook-based state management layer. The `BookerPlatformWrapper` acts as the primary orchestrator, while `useOAuthClient` ensures the platform credentials and organization context are valid [packages/platform/atoms/hooks/useOAuthClient.ts:24-32]().

| Entity | Role | Source |
| :--- | :--- | :--- |
| `CalProvider` | React Query and global configuration wrapper. | [packages/platform/atoms/cal-provider/CalProvider.tsx:60-112]() |
| `BaseCalProvider` | Manages `AtomsContext`, `i18n`, and `useOAuthFlow`. | [packages/platform/atoms/cal-provider/BaseCalProvider.tsx:54-217]() |
| `BookerEmbed` | Pre-configured Booker component for Platform users. | [packages/platform/atoms/booker-embed/BookerEmbed.tsx:18-32]() |
| `useOAuthClient` | Validates `clientId` and fetches organization data. | [packages/platform/atoms/hooks/useOAuthClient.ts:24-72]() |

For technical implementation details, state machine transitions, and Vite build configurations, see **[Platform Atoms: Booker, Availability & Calendar Components](#7.1)**.

---

## Embed System

The Embed System provides a way to integrate scheduling into any website using a few lines of JavaScript. It is designed to be framework-agnostic and performant, utilizing iframes to ensure CSS and JS isolation.

### Three-Layer Architecture
1.  **embed-snippet**: A tiny loader script (often manually placed in HTML `<head>`) that initializes the `window.Cal` queue and fetches the core library [packages/embeds/embed-core/index.html:52-85]().
2.  **embed-core**: The vanilla JavaScript engine (`embed.ts`) responsible for managing iframe lifecycles, `ModalBox` elements, and `postMessage` communication [packages/embeds/embed-core/src/embed.ts:44-46]().
3.  **embed-react**: A React-specific wrapper providing a declarative component for integration in modern web apps.

### Integration Flow
The following diagram illustrates how the Embed System bridges the Host Page environment with the Cal application via the Core Library.

**Embed Communication Diagram**
```mermaid
graph TD
    subgraph "Host_Page_Space"
        Snippet["embed-snippet"] -- "Injects script" --> Core["embed-core (embed.ts)"]
        Core -- "Defines" --> Namespace["window.Cal Namespace"]
        Namespace -- "Calls .inline() or .modal()" --> UI["ModalBox / Inline Element"]
    end

    subgraph "Code_Entity_Space"
        UI -- "Creates" --> Iframe["HTMLIFrameElement"]
        Iframe -- "Loads /embed path" --> WebApp["apps/web (Booking Page)"]
        WebApp -- "postMessage (sdkActionManager)" --> Core
        Core -- "Executes Callback" --> HostApp["Host Application Logic"]
    end

    subgraph "State_Management"
        Core -- "Syncs" --> EmbedStore["embedStore (embed-iframe.ts)"]
    end
```
Sources: [packages/embeds/embed-core/src/embed.ts:22-24](), [packages/embeds/embed-core/src/embed-iframe.ts:7-12](), [packages/embeds/embed-core/index.html:52-85]()

### Key Capabilities
- **Namespace Support**: Allows multiple instances of Cal embeds on a single page using `Cal.ns` to avoid collisions [packages/embeds/embed-core/index.html:72-79]().
- **Dynamic Configuration**: Supports passing `ui.color-scheme`, `layout`, and `config` overrides during initialization [packages/embeds/embed-core/src/embed.ts:160-168]().
- **Prerendering**: Optimizes performance by pre-loading iframes before they are displayed to the user [packages/embeds/embed-core/src/embed.ts:60-67]().

For details on the loader, the vanilla JS engine, and E2E testing for embeds, see **[Embed System (embed-core, embed-react, embed-snippet)](#7.2)**.

---

## Relationship Between Atoms and Embeds

While both systems serve the goal of integration, they target different use cases:

| Feature | Platform Atoms | Embed System |
| :--- | :--- | :--- |
| **Technology** | React / Vite | Vanilla JS / Iframe |
| **Customization** | Deep (Native UI components) | Medium (CSS Vars & Config) |
| **Isolation** | Shared JS Context | Isolated Iframe Context |
| **Auth Pattern** | Managed User Access Tokens | Public Links / Session Cookies |
| **Best For** | SaaS Product Integration | Marketing Sites & Popups |

**Platform Integration Hierarchy**
```mermaid
graph BT
    subgraph "Core_Services"
        API["API v2 (NestJS)"]
        TRPC["tRPC Router"]
    end

    subgraph "Component_Layer"
        Atoms["@calcom/atoms"] -- "REST API Calls" --> API
        Web["apps/web (Next.js)"] -- "tRPC Calls" --> TRPC
    end

    subgraph "Distribution_Layer"
        Embed["embed-core"] -- "Wraps /embed route" --> Web
        HostReact["Custom React App"] -- "Imports" --> Atoms
    end
```
Sources: [packages/platform/atoms/booker-embed/BookerEmbed.tsx:22-30](), [packages/embeds/embed-core/src/embed.ts:42-46](), [packages/platform/atoms/cal-provider/CalProvider.tsx:47-51]()

Sources:
- [packages/platform/atoms/cal-provider/CalProvider.tsx:60-112]()
- [packages/platform/atoms/cal-provider/BaseCalProvider.tsx:54-217]()
- [packages/embeds/embed-core/src/embed.ts:1-100]()
- [packages/embeds/embed-core/src/embed-iframe.ts:1-100]()
- [packages/embeds/embed-core/index.html:52-85]()
- [packages/platform/atoms/booker-embed/BookerEmbed.tsx:1-32]()
- [packages/platform/atoms/hooks/useOAuthClient.ts:24-72]()

---

