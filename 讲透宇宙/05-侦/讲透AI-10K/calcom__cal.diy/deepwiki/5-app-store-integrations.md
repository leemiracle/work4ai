<!-- source: DeepWiki mcp.deepwiki.com · repo calcom/cal.diy · page 5 App Store & Integrations · fetched 2026-11-19 -->

# App Store & Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/app-store-cli/src/build.ts](packages/app-store-cli/src/build.ts)
- [packages/app-store/_utils/getAnalytics.ts](packages/app-store/_utils/getAnalytics.ts)
- [packages/app-store/analytics.services.generated.ts](packages/app-store/analytics.services.generated.ts)
- [packages/app-store/apps.browser.generated.tsx](packages/app-store/apps.browser.generated.tsx)
- [packages/app-store/apps.keys-schemas.generated.ts](packages/app-store/apps.keys-schemas.generated.ts)
- [packages/app-store/apps.metadata.generated.ts](packages/app-store/apps.metadata.generated.ts)
- [packages/app-store/apps.schemas.generated.ts](packages/app-store/apps.schemas.generated.ts)
- [packages/app-store/apps.server.generated.ts](packages/app-store/apps.server.generated.ts)
- [packages/app-store/bookerApps.metadata.generated.ts](packages/app-store/bookerApps.metadata.generated.ts)
- [packages/app-store/calendar.services.generated.ts](packages/app-store/calendar.services.generated.ts)
- [packages/app-store/databuddy/DESCRIPTION.md](packages/app-store/databuddy/DESCRIPTION.md)
- [packages/app-store/databuddy/api/add.ts](packages/app-store/databuddy/api/add.ts)
- [packages/app-store/databuddy/api/index.ts](packages/app-store/databuddy/api/index.ts)
- [packages/app-store/databuddy/components/EventTypeAppCardInterface.tsx](packages/app-store/databuddy/components/EventTypeAppCardInterface.tsx)
- [packages/app-store/databuddy/components/EventTypeAppSettingsInterface.tsx](packages/app-store/databuddy/components/EventTypeAppSettingsInterface.tsx)
- [packages/app-store/dub/api/add.ts](packages/app-store/dub/api/add.ts)
- [packages/app-store/dub/lib/AnalyticsService.ts](packages/app-store/dub/lib/AnalyticsService.ts)
- [packages/app-store/dub/lib/index.ts](packages/app-store/dub/lib/index.ts)
- [packages/app-store/dub/zod.ts](packages/app-store/dub/zod.ts)
- [packages/app-store/googlevideo/zod.ts](packages/app-store/googlevideo/zod.ts)
- [packages/app-store/payment.services.generated.ts](packages/app-store/payment.services.generated.ts)
- [packages/app-store/redirect-apps.generated.ts](packages/app-store/redirect-apps.generated.ts)
- [packages/app-store/video.adapters.generated.ts](packages/app-store/video.adapters.generated.ts)
- [packages/types/AppMetaSchema.ts](packages/types/AppMetaSchema.ts)
- [setupVitest.ts](setupVitest.ts)

</details>



The Cal.diy App Store provides a flexible and extensible way to integrate with various third-party services, enhancing the core scheduling functionality. This page offers a high-level overview of the App Store's architecture, its code-generation system, and the different categories of integrations available. Detailed information for each integration category is provided in dedicated child pages.

## App Store Architecture & Build Pipeline

The App Store leverages a convention-over-configuration plugin system, allowing developers to easily add new integrations. Each app resides in its own directory within `packages/app-store/`, containing essential files like `config.json` for metadata, `zod.ts` for schema validation, an `api/` directory for server-side logic, and `components/` for UI elements.

A crucial part of this architecture is the `app-store-cli` build step [packages/app-store-cli/src/build.ts:45-46](). This CLI tool automatically scans the app directories and generates several `*.generated.ts` files, such as `apps.metadata.generated.ts` [packages/app-store/apps.metadata.generated.ts:1-116](), `apps.server.generated.ts` [packages/app-store/apps.server.generated.ts:1-91](), `apps.browser.generated.tsx` [packages/app-store/apps.browser.generated.tsx:1-71](), `apps.schemas.generated.ts` [packages/app-store/apps.schemas.generated.ts:1-107](), and `apps.keys-schemas.generated.ts` [packages/app-store/apps.keys-schemas.generated.ts:1-107](). These generated files consolidate app metadata, API handlers, and UI components, making them easily discoverable and usable throughout the application. For instance, `apiHandlers` [packages/app-store/apps.server.generated.ts:5-90]() provides a gateway to server-side API logic for each app.

The system also handles OAuth state encoding and utilizes an `AppDeclarativeHandler` for managing app lifecycle events.

For a deep dive into the plugin system, directory structure, code generation, and core components, see [App Store Architecture & Build Pipeline](#5.1).

### App Store Code Generation Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        InputConfig["Integration Requirements (Metadata, UI, API)"]
    end

    subgraph "Code Entity Space: Input"
        Dir["packages/app-store/<app-name>/"]
        Config["config.json / _metadata.ts"]
        Zod["zod.ts (appDataSchema)"]
        API["api/ (index.ts)"]
        Comp["components/"]
    end

    subgraph "Code Entity Space: Build System"
        CLI["app-store-cli build.ts"]
        GenMeta["apps.metadata.generated.ts"]
        GenServer["apps.server.generated.ts (apiHandlers)"]
        GenBrowser["apps.browser.generated.tsx (InstallAppButtonMap)"]
        GenSchemas["apps.schemas.generated.ts (appDataSchemas)"]
    end

    InputConfig --> Dir
    Dir --> Config
    Dir --> Zod
    Dir --> API
    Dir --> Comp

    Config & Zod & API & Comp --> CLI
    CLI --> GenMeta
    CLI --> GenServer
    CLI --> GenBrowser
    CLI --> GenSchemas

    GenMeta --> Frontend["App Store Gallery UI"]
    GenServer --> Backend["Next.js /api/integrations/ handlers"]
    GenBrowser --> Booker["Booker UI Components"]
```
Sources: [packages/app-store-cli/src/build.ts:45-112](), [packages/app-store/apps.server.generated.ts:5-90](), [packages/app-store/apps.browser.generated.tsx:6-54](), [packages/app-store/apps.schemas.generated.ts:55-106]()

## Integration Categories

The App Store categorizes integrations to manage different types of external services. These categories are defined in app metadata and dictate how the application interacts with the plugin.

Each app's metadata, defined in `config.json` or `_metadata.ts` [packages/app-store-cli/src/build.ts:82-98](), specifies its properties like `type`, `name`, `description`, and `logo`. The `app-store-cli` aggregates these into `appStoreMetadata` [packages/app-store/apps.metadata.generated.ts:116]().

| Category | Primary Interface/Map | Key Examples |
| :--- | :--- | :--- |
| **Calendar** | `CalendarServiceMap` | Google, Office 365, Apple, CalDAV |
| **Video** | `VideoApiAdapterMap` | Zoom, Daily.co, Google Meet, Webex |
| **Analytics** | `AnalyticsServiceMap` | Dub, GA4, Fathom, Plausible |
| **Payment** | `PaymentServiceMap` | Stripe, PayPal, HitPay |
| **CRM** | `CrmServiceMap` | Salesforce, HubSpot, Pipedrive |

### App Metadata Logic

```mermaid
graph LR
    subgraph "App Definition"
        C["config.json"] -- "Parsed by" --> S["AppMetaSchema"]
        M["_metadata.ts"] -- "Exported as" --> ME["metadata object"]
    end

    subgraph "Build Process"
        CLI["app-store-cli/src/build.ts"]
        CLI -- "forEachAppDir" --> Process["generateFiles()"]
    end

    C --> CLI
    M --> CLI
    Process --> Out["apps.metadata.generated.ts"]
    Process --> OutB["bookerApps.metadata.generated.ts"]

    style Out stroke-width:2px
    style OutB stroke-width:2px
```
Sources: [packages/app-store-cli/src/build.ts:80-112](), [packages/app-store/apps.metadata.generated.ts:116-119](), [packages/app-store/bookerApps.metadata.generated.ts:50-96]()

## Calendar Integrations

Calendar integrations are fundamental to Cal.diy's functionality, allowing users to connect their external calendars to manage availability and create events. The system provides a unified `Calendar` interface, with various provider implementations mapped in `CalendarServiceMap` [packages/app-store/calendar.services.generated.ts:5-20]().

These integrations handle OAuth callback flows for secure authentication and persist credentials for ongoing access. The system supports a wide range of providers including Google Calendar, Office 365, Exchange, and niche providers like Lark or Feishu [packages/app-store/apps.metadata.generated.ts:37,56]().

For details on calendar integrations, including OAuth flows and credential management, see [Calendar Integrations](#5.2).

## Video Conferencing Integrations

Video conferencing integrations enable users to automatically generate meeting links for their scheduled events. The `VideoApiAdapter` interface defines the contract for these integrations, with implementations for popular services mapped in `VideoApiAdapterMap` [packages/app-store/video.adapters.generated.ts:5-21]().

Notable integrations include Daily.co (the native Cal Video solution), Zoom, and Office 365 Video [packages/app-store/apps.metadata.generated.ts:21,70,115](). The system ensures that if `NEXT_PUBLIC_IS_E2E` is enabled, adapters are bypassed for testing stability [packages/app-store/video.adapters.generated.ts:6-8]().

For a comprehensive overview of video conferencing integrations, including the `VideoApiAdapter` and specific provider details, see [Video Conferencing Integrations](#5.3).

## CRM & Payment Integrations

CRM and payment integrations extend Cal.diy's capabilities to manage customer relationships and handle financial transactions.

The `CrmService` interface defines operations for CRM systems, with implementations for Salesforce and HubSpot [packages/app-store/apps.metadata.generated.ts:49,82](). These integrations typically support functionalities like contact lookup and writing event data back to CRM objects.

The `PaymentService` interface handles payment processing, with implementations for Stripe and PayPal [packages/app-store/apps.metadata.generated.ts:71,89](). The payment flow supports different strategies, such as `ON_BOOKING` (payment at the time of booking) and `HOLD` (payment authorization).

For more information on CRM and payment integrations, including service interfaces and payment flows, see [CRM & Payment Integrations](#5.4).

---

